"""FreeSurfer/SynthSeg aseg labels only; unknown mask labels remain generic."""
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
    return {"id":int(label), "name":name, "group":group, "color":PALETTE[label % len(PALETTE)]}
