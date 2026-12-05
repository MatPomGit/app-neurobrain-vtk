"""Local single-user Trame/VTK application. Never expose to a network."""
import asyncio
import sys
import numpy as np
import vtk
from trame.app import get_server
from trame.ui.vuetify3 import SinglePageLayout
from trame.widgets import html, vtk as vtk_widgets, vuetify3 as v
from neurobrain.pipeline import prepare
from neurobrain.slices import slice_png

def main():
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
    state.update(dict(source="", mask="", cpu=True, robust=False, confirm=False, aseg=False,
        busy=False, status="Wskaż lokalny plik lub katalog MRI", structures=[], selected=[],
        opacity=1.0, ix=0, iy=0, iz=0, nx=0, ny=0, nz=0, sx="", sy="", sz="", position=""))

    def refresh():
        if not dataset:
            return
        colors = {item["id"]:item["color"] for item in state.structures if item["id"] in state.selected}
        data, labels = dataset["data"], dataset["labels"]
        for axis,key,idx in [(0,"sx",state.ix),(1,"sy",state.iy),(2,"sz",state.iz)]:
            state[key] = slice_png(data,labels,axis,int(idx),colors)
        position = dataset["affine"] @ np.array([state.ix,state.iy,state.iz,1])
        state.position = "RAS mm: "+", ".join(f"{p:.1f}" for p in position[:3])

    @state.change("ix","iy","iz","selected","opacity")
    def update(**_):
        for label,actor in actors.items():
            actor.SetVisibility(label in state.selected)
            actor.GetProperty().SetOpacity(float(state.opacity))
        refresh()
        if actors:
            ctrl.view_update()

    def select_all():
        state.selected = list(actors)

    def isolate_group(group):
        state.selected = [s["id"] for s in state.structures if s["group"] == group]

    def reset_camera():
        renderer.ResetCamera()
        ctrl.view_update()
        ctrl.view_reset()

    async def run_job():
        if state.busy:
            return
        state.busy=True
        state.status="Przetwarzanie lokalne: import, segmentacja, geometria…"
        state.flush()
        try:
            data,labels,affine,items,meshes = await asyncio.to_thread(
                prepare,state.source,state.mask,cpu=state.cpu,robust=state.robust,
                confirm_alignment=state.confirm,aseg=state.aseg)
            renderer.RemoveAllViewProps()
            actors.clear()
            for item in items:
                label = item["id"]
                mapper = vtk.vtkPolyDataMapper()
                mapper.SetInputData(meshes[label])
                mapper.ScalarVisibilityOff()
                actor = vtk.vtkActor()
                actor.SetMapper(mapper)
                color = item["color"]
                actor.GetProperty().SetColor(*(int(color[i:i+2],16)/255 for i in (1,3,5)))
                renderer.AddActor(actor)
                actors[label]=actor
            dataset.update(data=data,labels=labels,affine=affine)
            with state:
                state.structures=items
                state.selected=list(actors)
                state.nx,state.ny,state.nz=[n-1 for n in data.shape]
                state.ix,state.iy,state.iz=[n//2 for n in data.shape]
                state.opacity=1.
                state.status=f"Gotowe: {len(items)} etykiet. Wynik wymaga kontroli neuroanatomicznej."
            refresh()
            reset_camera()
        except (ValueError,RuntimeError) as exc:
            state.status="Błąd przetwarzania: "+str(exc)
        except Exception:
            state.status="Błąd pliku lub środowiska. Sprawdź format, uprawnienia i zależności."
        finally:
            state.busy=False
            state.flush()

    with SinglePageLayout(server) as layout:
        layout.title.set_text("NeuroBrain VTK | Badania, nie diagnostyka")
        with layout.content:
            with v.VContainer(fluid=True):
                v.VTextField(label="Lokalna ścieżka MRI (.nii/.nii.gz lub katalog DICOM)",v_model=("source",),disabled=("busy",))
                v.VTextField(label="Opcjonalna maska NIfTI (puste = SynthSeg)",v_model=("mask",),disabled=("busy",))
                with v.VRow(dense=True):
                    with v.VCol():
                        v.VCheckbox(label="CPU",v_model=("cpu",),disabled=("busy",))
                    with v.VCol():
                        v.VCheckbox(label="Robust",v_model=("robust",),disabled=("busy",))
                    with v.VCol():
                        v.VCheckbox(label="Potwierdzam wspólną przestrzeń maski",v_model=("confirm",),disabled=("busy",))
                    with v.VCol():
                        v.VCheckbox(label="Maska z etykietami FreeSurfer aseg",v_model=("aseg",),disabled=("busy",))
                v.VBtn("Import / segmentacja",click=run_job,disabled=("busy",))
                v.VProgressLinear(indeterminate=True,v_show=("busy",))
                html.Div("{{ status }}")
                with v.VRow():
                    with v.VCol(cols=4):
                        v.VBtn("Wszystkie",click=select_all)
                        v.VBtn("Lewa",click=(isolate_group,"['Lewa']"))
                        v.VBtn("Prawa",click=(isolate_group,"['Prawa']"))
                        v.VSlider(label="Przezroczystość",v_model=("opacity",),min=0,max=1,step=.05)
                        with html.Div(style="max-height: 480px; overflow:auto"):
                            with html.Div(v_for="item in structures",key="item.id"):
                                v.VCheckbox(v_model=("selected",),value=("item.id",),label=("item.name",),color=("item.color",),density="compact",hide_details=True)
                                html.Small("{{ item.volume_mm3.toFixed(1) }} mm³ | {{ item.surface_mm2.toFixed(1) }} mm²")
                    with v.VCol(cols=8):
                        v.VBtn("Reset widoku",click=reset_camera)
                        with html.Div(style="height: 480px"):
                            view = vtk_widgets.VtkLocalView(window)
                            ctrl.view_update=view.update
                            ctrl.view_reset=view.reset_camera
                html.Div("{{ position }}")
                with v.VRow():
                    for name,idx,maximum,image in [("Strzałkowy","ix","nx","sx"),("Czołowy","iy","ny","sy"),("Osiowy","iz","nz","sz")]:
                        with v.VCol(cols=4):
                            html.Div(name+" (RAS)")
                            html.Img(src=(image,),style="width:100%;max-height:320px;object-fit:contain")
                            v.VSlider(v_model=(idx,),min=0,max=(maximum,),step=1)
    server.start(host="127.0.0.1",port=8080,open_browser=True)

if __name__=="__main__":
    main()
