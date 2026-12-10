"""Local single-user Trame/VTK application. Never expose to a network."""
import asyncio
import sys
from threading import Event
import numpy as np
import vtk
from trame.app import get_server
from trame.ui.vuetify3 import SinglePageLayout
from trame.widgets import html, vtk as vtk_widgets, vuetify3 as v
from neurobrain.pipeline import prepare, prepare_demo
from neurobrain.slices import slice_png, window_bounds
from neurobrain.segmentation import Cancelled
from neurobrain.labels import hierarchy

def bounded(value, low, high, default):
    try:
        number = float(value)
        if np.isfinite(number):
            return min(high, max(low, number))
    except (TypeError, ValueError, OverflowError):
        pass
    return default


def main(*, open_browser=True):
    if len(sys.argv)>1:
        raise SystemExit("Uruchom bez argumentów; import ścieżki w przeglądarce.")
    server = get_server(client_type="vue3")
    state, ctrl = server.state, server.controller
    renderer = vtk.vtkRenderer()
    renderer.SetBackground(.10,.12,.15)
    window = vtk.vtkRenderWindow()
    window.SetOffScreenRendering(1)
    window.AddRenderer(renderer)
    actors, dataset = {}, {}
    cancel = Event()
    running = False
    state.update(dict(source="", mask="", cpu=True, robust=False, parc=False, confirm=False, aseg=False,
        busy=False, status="Wskaż lokalny plik lub katalog MRI", structures=[], selected=[], groups=[], search="",
        atlas_mode=False, atlas_template="", atlas_mask="", atlas_lut="", atlas_confirm=False, provenance="",
        opacity=1.0, alpha=.35, qc="Brak wyniku", ix=0, iy=0, iz=0, nx=0, ny=0, nz=0, sx="", sy="", sz="", position=""))

    def refresh():
        if not dataset:
            return
        data, labels = dataset["data"], dataset["labels"]
        selection = state.selected if isinstance(state.selected, list) else []
        ids = tuple(label for label in actors if label in selection)
        colors = {item["id"]:item["color"] for item in dataset["items"] if item["id"] in ids}
        alpha = bounded(state.alpha, 0, 1, .35)
        indices = [int(bounded(value, 0, n-1, n//2))
                   for value, n in zip((state.ix,state.iy,state.iz), data.shape)]
        for axis, key, idx in zip(range(3), ("sx","sy","sz"), indices):
            signature = (idx, ids, alpha)
            if dataset["cache"].get(key) != signature:
                state[key] = slice_png(data, labels, axis, idx, colors, alpha,
                                       bounds=dataset["bounds"], spacing=dataset["spacing"])
                dataset["cache"][key] = signature
        position = dataset["affine"] @ np.array([*indices,1])
        state.position = "RAS mm: "+", ".join(f"{p:.1f}" for p in position[:3])

    @state.change("ix","iy","iz","selected","opacity","alpha")
    def update(**_):
        selection = state.selected if isinstance(state.selected, list) else []
        opacity = bounded(state.opacity, 0, 1, 1)
        for label,actor in actors.items():
            actor.SetVisibility(label in selection)
            actor.GetProperty().SetOpacity(opacity)
        refresh()
        if actors:
            ctrl.view_update()

    def select_all():
        state.selected = list(actors)

    def isolate_group(group):
        state.selected = [s["id"] for s in dataset.get("items", []) if s["group"] == group]

    def isolate_ids(ids):
        if isinstance(ids, list):
            state.selected = [label for label in actors if label in ids]

    def toggle_ids(ids):
        if not isinstance(ids, list):
            return
        current = set(label for label in actors if label in (state.selected or []))
        target = set(label for label in actors if label in ids)
        state.selected = sorted(current - target if target <= current else current | target)

    def reset_camera():
        renderer.ResetCamera()
        ctrl.view_update()
        ctrl.view_reset()

    def cancel_job():
        if running:
            cancel.set()
            state.status = "Anulowanie…"

    def clear_session():
        if running:
            return
        renderer.RemoveAllViewProps()
        actors.clear()
        dataset.clear()
        with state:
            state.structures, state.selected, state.groups = [], [], []
            state.search = ""
            state.sx = state.sy = state.sz = state.position = ""
            state.source = state.mask = ""
            state.atlas_template = state.atlas_mask = state.atlas_lut = state.provenance = ""
            state.atlas_mode = state.atlas_confirm = False
            state.ix = state.iy = state.iz = state.nx = state.ny = state.nz = 0
            state.qc = "Brak wyniku"
            state.status = "Sesja wyczyszczona"
        ctrl.view_update()

    async def run_job(*, demo=False):
        nonlocal running
        if running:
            return
        running = True
        cancel.clear()
        state.busy=True
        state.status="Przetwarzanie lokalne: import, segmentacja, geometria…"
        state.flush()
        try:
            report = {}
            use_atlas = not demo and state.atlas_mode is True
            if use_atlas and (not state.atlas_template or not state.atlas_mask or state.atlas_confirm is not True):
                raise ValueError("Brak wymaganych pól atlasu")
            if demo:
                scene = await asyncio.to_thread(prepare_demo, cancel=cancel)
                report["provenance"] = "synthetic_demo"
            else:
                scene = await asyncio.to_thread(
                    prepare,state.source,"" if use_atlas else state.mask,cpu=state.cpu is True,robust=state.robust is True,parc=state.parc is True,
                    confirm_alignment=state.confirm is True,aseg=state.aseg is True,
                    cancel=cancel,report=report,
                    atlas_template=state.atlas_template if use_atlas else "",
                    atlas_mask=state.atlas_mask if use_atlas else "",
                    atlas_lut=state.atlas_lut if use_atlas else "", atlas_confirm=state.atlas_confirm is True)
            data, labels, affine, items, meshes = scene
            if cancel.is_set():
                raise Cancelled("Anulowano zadanie")
            bounds = await asyncio.to_thread(window_bounds, data)
            if cancel.is_set():
                raise Cancelled("Anulowano zadanie")
            new_actors = {}
            for item in items:
                label = item["id"]
                mapper = vtk.vtkPolyDataMapper()
                mapper.SetInputData(meshes[label])
                mapper.ScalarVisibilityOff()
                actor = vtk.vtkActor()
                actor.SetMapper(mapper)
                color = item["color"]
                actor.GetProperty().SetColor(*(int(color[i:i+2],16)/255 for i in (1,3,5)))
                new_actors[label]=actor
            renderer.RemoveAllViewProps()
            actors.clear()
            actors.update(new_actors)
            for actor in actors.values():
                renderer.AddActor(actor)
            dataset.update(data=data,labels=labels,affine=affine,items=items,
                           bounds=bounds,spacing=np.linalg.norm(affine[:3,:3],axis=0),cache={})
            with state:
                state.structures=items
                state.groups=hierarchy(items)
                state.search=""
                state.selected=list(actors)
                state.nx,state.ny,state.nz=[n-1 for n in data.shape]
                state.ix,state.iy,state.iz=[n//2 for n in data.shape]
                state.opacity=1.
                scores = report.get("qc", {})
                state.qc = ("QC silnika (bez progu akceptacji): " +
                            ", ".join(f"{key}: {value:.3f}" for key,value in scores.items())
                            if scores else "QC: brak dostępnych ocen silnika")
                state.provenance = {"registered_atlas": "Atlas po rejestracji — nie segmentacja osobnicza. Objętości i pola dotyczą zdeformowanych ROI.", "model_prediction": "Predykcja modelu", "imported_mask": "Maska importowana", "synthetic_demo": "Syntetyczny fantom geometryczny. Bez danych MRI i bez segmentacji."}.get(report.get("provenance"), "")
                if use_atlas:
                    lost = report.get("lost_labels", [])
                    state.qc = "ANTsPy SyN: wymagane wzrokowe QC; utracone ID: " + (", ".join(map(str, lost)) if lost else "brak")
                state.status = (f"Demo: {len(items)} etykiety." if demo else
                                f"Gotowe: {len(items)} etykiet. Wynik wymaga kontroli neuroanatomicznej.")
            refresh()
            reset_camera()
        except Cancelled:
            state.status = "Anulowano zadanie"
        except (ValueError,RuntimeError):
            state.status="Błąd przetwarzania: sprawdź wejście, zgodność przestrzeni, limity i narzędzia."
        except Exception:
            state.status="Błąd pliku lub środowiska. Sprawdź format, uprawnienia i zależności."
        finally:
            running = False
            state.busy=False
            state.flush()

    async def run_demo():
        await run_job(demo=True)

    with SinglePageLayout(server) as layout:
        layout.title.set_text("NeuroBrain VTK | Badania, nie diagnostyka")
        with layout.content:
            with v.VContainer(fluid=True):
                v.VTextField(label="Lokalna ścieżka MRI (.nii/.nii.gz lub katalog DICOM)",v_model=("source",),disabled=("busy",))
                v.VCheckbox(label="Tryb atlasu (ANTsPy)",v_model=("atlas_mode",),disabled=("busy",))
                with html.Div(v_show=("atlas_mode",)):
                    v.VTextField(label="Obraz referencyjny atlasu T1",v_model=("atlas_template",),disabled=("busy",))
                    v.VTextField(label="Maska atlasu NIfTI",v_model=("atlas_mask",),disabled=("busy",))
                    v.VTextField(label="Słownik atlasu JSON (opcjonalny)",v_model=("atlas_lut",),disabled=("busy",))
                    v.VCheckbox(label="Potwierdzam zgodną parę atlas/template i prawo do użycia",v_model=("atlas_confirm",),disabled=("busy",))
                    html.Div("Atlas po rejestracji nie stanowi segmentacji indywidualnej. Oceń zgodność na przekrojach.")
                v.VTextField(label="Opcjonalna maska NIfTI (puste = SynthSeg)",v_model=("mask",),disabled=("busy || atlas_mode",))
                with v.VRow(dense=True):
                    with v.VCol():
                        v.VCheckbox(label="CPU",v_model=("cpu",),disabled=("busy || atlas_mode",))
                    with v.VCol():
                        v.VCheckbox(label="Robust",v_model=("robust",),disabled=("busy || atlas_mode",))
                    with v.VCol():
                        v.VCheckbox(label="Potwierdzam wspólną przestrzeń maski",v_model=("confirm",),disabled=("busy || atlas_mode",))
                    with v.VCol():
                        v.VCheckbox(label="Maska z etykietami FreeSurfer aseg/aparc",v_model=("aseg",),disabled=("busy || atlas_mode",))
                v.VCheckbox(label="Parcelacja korowa SynthSeg (opcja --parc)",v_model=("parc",),disabled=("busy || atlas_mode",))
                v.VBtn("Otwórz demo syntetyczne",click=run_demo,disabled=("busy",))
                v.VBtn("Import / segmentacja",click=run_job,disabled=("busy",))
                v.VBtn("Anuluj",click=cancel_job,disabled=("!busy",))
                v.VBtn("Wyczyść sesję",click=clear_session,disabled=("busy",))
                v.VProgressLinear(indeterminate=True,v_show=("busy",))
                html.Div("{{ status }}")
                html.Div("{{ provenance }}")
                html.Div("{{ qc }}")
                with v.VRow():
                    with v.VCol(cols=4):
                        v.VBtn("Wszystkie",click=select_all)
                        v.VBtn("Lewa",click=(isolate_group,"['Lewa']"))
                        v.VBtn("Prawa",click=(isolate_group,"['Prawa']"))
                        v.VTextField(label="Szukaj struktury PL/EN lub ID",v_model=("search",),clearable=True,density="compact",hide_details=True)
                        with html.Div(style="max-height: 220px; overflow:auto"):
                            with html.Div(v_for="group in groups",key="group.name"):
                                with html.Details(open=True):
                                    html.Summary("{{ group.name }}")
                                    v.VBtn("Izoluj grupę",click=(isolate_ids,"[group.ids]"),size="x-small")
                                    v.VBtn("Przełącz grupę",click=(toggle_ids,"[group.ids]"),size="x-small")
                                    with html.Div(v_for="region in group.regions",key="region.name",style="padding-left:12px"):
                                        html.Span("{{ region.name }} ")
                                        v.VBtn("Izoluj",click=(isolate_ids,"[region.ids]"),size="x-small")
                                        v.VBtn("Przełącz",click=(toggle_ids,"[region.ids]"),size="x-small")
                        v.VSlider(label="Przezroczystość",v_model=("opacity",),min=0,max=1,step=.05)
                        with html.Div(style="max-height: 480px; overflow:auto"):
                            with html.Div(v_for="item in structures",key="item.id",v_show=("!search || (item.name + ' ' + item.id + ' ' + item.region).toLowerCase().includes(String(search).toLowerCase())",)):
                                html.Small("{{ item.region }} | {{ item.scheme }} | ID {{ item.id }}")
                                v.VCheckbox(v_model=("selected",),value=("item.id",),label=("item.name",),color=("item.color",),density="compact",hide_details=True)
                                html.Small("{{ item.volume_mm3.toFixed(1) }} mm³ | {{ item.surface_mm2.toFixed(1) }} mm²")
                    with v.VCol(cols=8):
                        v.VBtn("Reset widoku",click=reset_camera)
                        with html.Div(style="height: 480px"):
                            view = vtk_widgets.VtkLocalView(window)
                            ctrl.view_update=view.update
                            ctrl.view_reset=view.reset_camera
                html.Div("{{ position }}")
                v.VSlider(label="Nakładka maski",v_model=("alpha",),min=0,max=1,step=.05)
                with v.VRow():
                    for name,idx,maximum,image in [("Strzałkowy | lewo P, prawo A; góra S, dół I","ix","nx","sx"),("Czołowy | lewo L, prawo R; góra S, dół I","iy","ny","sy"),("Osiowy | lewo L, prawo R; góra A, dół P","iz","nz","sz")]:
                        with v.VCol(cols=4):
                            html.Div(name+" (RAS)")
                            html.Img(src=(image,),style="width:100%;max-height:320px;object-fit:contain")
                            v.VSlider(v_model=(idx,),min=0,max=(maximum,),step=1)
    server.start(host="127.0.0.1",port=8080,open_browser=open_browser)

if __name__=="__main__":
    main()
