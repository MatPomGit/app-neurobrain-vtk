"""FreeSurfer aseg and aparc cortical IDs; unknown labels stay generic."""
from colorsys import hsv_to_rgb
PALETTE = ("#56B4E9", "#E69F00", "#009E73", "#CC79A7", "#D55E00", "#F0E442", "#0072B2", "#AAAAAA")
PAIRS = [
    (2,41,"Istota biała","Cerebral white matter"),
    (3,42,"Kora mózgowa","Cerebral cortex"),
    (4,43,"Komora boczna","Lateral ventricle"),
    (5,44,"Róg dolny komory bocznej","Inferior lateral ventricle"),
    (7,46,"Istota biała móżdżku","Cerebellar white matter"),
    (8,47,"Kora móżdżku","Cerebellar cortex"),
    (10,49,"Wzgórze","Thalamus"),
    (11,50,"Jądro ogoniaste","Caudate"),
    (12,51,"Skorupa","Putamen"),
    (13,52,"Gałka blada","Pallidum"),
    (17,53,"Hipokamp","Hippocampus"),
    (18,54,"Ciało migdałowate","Amygdala"),
    (26,58,"Jądro półleżące","Accumbens"),
    (28,60,"Brzuszne międzymózgowie","Ventral diencephalon"),
]
MID = {14:("Komora trzecia","Third ventricle"),15:("Komora czwarta","Fourth ventricle"),
       16:("Pień mózgu","Brainstem"),24:("Płyn mózgowo-rdzeniowy","CSF")}
# IDs follow FreeSurfer aparc convention; locally authored bilingual names.
# Lobar grouping is a display convention, not a separate segmentation.
CORTEX = {
    1: ("Brzegi bruzdy skroniowej górnej", "Banks of superior temporal sulcus", "Skroniowy"),
    2: ("Tylna część przedniego zakrętu obręczy", "Caudal anterior cingulate", "Obręcz"),
    3: ("Tylna część zakrętu czołowego środkowego", "Caudal middle frontal", "Czołowy"),
    5: ("Klin", "Cuneus", "Potyliczny"),
    6: ("Kora śródwęchowa", "Entorhinal cortex", "Skroniowy"),
    7: ("Zakręt wrzecionowaty", "Fusiform gyrus", "Skroniowy"),
    8: ("Płacik ciemieniowy dolny", "Inferior parietal", "Ciemieniowy"),
    9: ("Zakręt skroniowy dolny", "Inferior temporal", "Skroniowy"),
    10: ("Cieśń zakrętu obręczy", "Isthmus cingulate", "Obręcz"),
    11: ("Kora potyliczna boczna", "Lateral occipital", "Potyliczny"),
    12: ("Kora oczodołowo-czołowa boczna", "Lateral orbitofrontal", "Czołowy"),
    13: ("Zakręt językowaty", "Lingual gyrus", "Potyliczny"),
    14: ("Kora oczodołowo-czołowa przyśrodkowa", "Medial orbitofrontal", "Czołowy"),
    15: ("Zakręt skroniowy środkowy", "Middle temporal", "Skroniowy"),
    16: ("Zakręt przyhipokampowy", "Parahippocampal gyrus", "Skroniowy"),
    17: ("Płacik okołośrodkowy", "Paracentral lobule", "Okołośrodkowy"),
    18: ("Część wieczkowa", "Pars opercularis", "Czołowy"),
    19: ("Część oczodołowa", "Pars orbitalis", "Czołowy"),
    20: ("Część trójkątna", "Pars triangularis", "Czołowy"),
    21: ("Kora okołostrogowa", "Pericalcarine cortex", "Potyliczny"),
    22: ("Zakręt zaśrodkowy", "Postcentral gyrus", "Ciemieniowy"),
    23: ("Tylny zakręt obręczy", "Posterior cingulate", "Obręcz"),
    24: ("Zakręt przedśrodkowy", "Precentral gyrus", "Czołowy"),
    25: ("Przedklinek", "Precuneus", "Ciemieniowy"),
    26: ("Przednia część przedniego zakrętu obręczy", "Rostral anterior cingulate", "Obręcz"),
    27: ("Przednia część zakrętu czołowego środkowego", "Rostral middle frontal", "Czołowy"),
    28: ("Zakręt czołowy górny", "Superior frontal", "Czołowy"),
    29: ("Płacik ciemieniowy górny", "Superior parietal", "Ciemieniowy"),
    30: ("Zakręt skroniowy górny", "Superior temporal", "Skroniowy"),
    31: ("Zakręt nadbrzeżny", "Supramarginal gyrus", "Ciemieniowy"),
    32: ("Biegun czołowy", "Frontal pole", "Czołowy"),
    33: ("Biegun skroniowy", "Temporal pole", "Skroniowy"),
    34: ("Zakręty skroniowe poprzeczne", "Transverse temporal", "Skroniowy"),
    35: ("Wyspa", "Insula", "Wyspa"),
}
LUT_VERSION = "aparc-display-1"
def cortical_label(label):
    side, index = divmod(int(label), 1000)
    return (side, index) if side in (1, 2) and index in CORTEX else None

def structure(label, aseg=False):
    name, group = f"Etykieta {label} / Label {label}", "Inne"
    if aseg:
        for left,right,pl,en in PAIRS:
            if label in (left,right):
                side = label == left
                group = "Lewa" if side else "Prawa"
                name = f"{pl} ({group}) / {'Left' if side else 'Right'} {en}"
                break
        if label in MID:
            name = " / ".join(MID[label])
            group = "Pośrodkowe"
    region = "Inne"
    scheme = "aseg" if aseg and group != "Inne" else "unknown"
    color = PALETTE[label % len(PALETTE)]
    cortical = cortical_label(label) if aseg else None
    if cortical:
        side, index = cortical
        pl, en, region = CORTEX[index]
        group = "Lewa" if side == 1 else "Prawa"
        name = f"{pl} ({group}) / {'Left' if side == 1 else 'Right'} {en}"
        scheme = "aparc"
        rgb = hsv_to_rgb((index * .61803398875) % 1, .60 if side == 1 else .78, .92)
        color = "#" + "".join(f"{round(c*255):02X}" for c in rgb)
    elif scheme == "aseg":
        if label in (2, 41):
            region = "Istota biała"
        elif label in (3, 42):
            region = "Kora niepodzielona"
        elif label in (7, 8, 46, 47):
            region = "Móżdżek"
        elif label in (4, 5, 14, 15, 43, 44, 24):
            region = "Komory i PMR"
        elif label == 16:
            region = "Pień mózgu"
        else:
            region = "Podkorowe"
    return {"id":int(label), "name":name, "group":group, "region":region,
            "scheme":scheme, "color":color}

def hierarchy(items):
    groups = {}
    for item in items:
        groups.setdefault(item["group"], {}).setdefault(item["region"], []).append(item["id"])
    return [{"name": group, "ids": [i for ids in regions.values() for i in ids],
             "regions": [{"name": name, "ids": ids} for name, ids in sorted(regions.items())]}
            for group, regions in sorted(groups.items())]

