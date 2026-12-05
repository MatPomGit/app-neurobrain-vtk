| [Panel](https://github.com/holoviz/panel) | naukowe GUI, widgety VTK; dodatkowy ekosystem | aktywny, dobre Python API | CPU + GPU klienta, zależnie od widgetu | BSD-3-Clause | nie |
| [NiceGUI](https://github.com/zauberzeug/nicegui) | proste GUI Python; wymaga dodatkowego komponentu MRI/3D | aktywny, dobra dokumentacja | CPU + GPU klienta | MIT | nie |
| [FastAPI](https://github.com/fastapi/fastapi) | REST/OpenAPI i backend, nie renderer ani UI | aktywny, dojrzały, dobre API | CPU, narzut sieci lokalnej | MIT | nie, Trame wystarczy |

Dokładność neuroanatomiczna nie jest własnością frameworku UI; kontrolować wierność wyświetlania, współrzędne, precision GPU i brak zamiany stron. Złożoność sceny, rozdzielczość tekstur i wielkość danych wpływają na opóźnienie. Nie porównywać czasu renderowania z czasem segmentacji.

## Decyzje architektoniczne (ADR)

- ADR-01: lokalny monolit z workerem procesowym, bez osobnego REST, Redis, Celery i DB.
- ADR-02: jeden silnik produkcyjny SynthSeg z FreeSurfer, uruchamiany przez adapter CLI; niezależne środowisko i weryfikacja licencji/weights; nie instalować starego stosu TensorFlow w środowisku aplikacji. Jeśli T01 nie potwierdzi legalnego i stabilnego CPU/GPU, zamiana na FastSurfer `--seg_only`; nie dostarczać obu.
- ADR-03: jedna geometria VTK/PyVista, Trimesh tylko dla GLB/glTF. Maska jest źródłem objętości, pełna siatka źródłem pola, LOD wyłącznie do prezentacji.
- ADR-04: Trame + VTK.js, prototyp local view z testem pick/clip i MPR w T01/T02; remote view jako ewentualna zamiana w obrębie Trame.
- ADR-05: przestrzeń natywna, RAS mm; warstwy atlasowe osobno; ANTsPy tylko dla atlasów po MVP.
- ADR-06: Python 3.12 kandydat, Linux x86_64; pin dopiero po odtwarzalnym teście instalacji. Wersje modeli/atlasów i ich SHA256 oraz tekst licencji w lokalnym rejestrze zasobów.

## Literatura i dokumentacja

- Billot, B., et al. (2023). SynthSeg: Segmentation of brain MRI scans of any contrast and resolution without retraining. *Medical Image Analysis, 86*, 102789. https://doi.org/10.1016/j.media.2023.102789
- Billot, B., et al. (2023). Robust machine learning segmentation for large-scale analysis of heterogeneous clinical brain MRI datasets. *PNAS*. https://pubmed.ncbi.nlm.nih.gov/36802420/
- Henschel, L., et al. (2020). FastSurfer: A fast and accurate deep learning based neuroimaging pipeline. *NeuroImage, 219*, 117012. https://doi.org/10.1016/j.neuroimage.2020.117012
- Isensee, F., et al. (2021). nnU-Net: a self-configuring method for deep learning-based biomedical image segmentation. *Nature Methods, 18*, 203–211. https://doi.org/10.1038/s41592-020-01008-z
- Dokumentacja [SynthSeg](https://surfer.nmr.mgh.harvard.edu/fswiki/SynthSeg), [FastSurfer installation](https://deep-mi.org/FastSurfer/stable/overview/INSTALL.html), [opis czasu FastSurfer](https://helmholtz.software/software/fastsurfer), [Trame VTK](https://trame.readthedocs.io/en/latest/trame.widgets.vtk.html), [PyVista/Trame](https://tutorial.pyvista.org/tutorial/09_trame/a_getting_started.html), [PyVista glTF](https://docs.pyvista.org/api/plotting/_autosummary/pyvista.plotter.export_gltf).
- Linki w tabelach prowadzą do dokumentacji i repozytoriów pierwotnych. Przegląd wykonano 2026-12-05; nie sprawdzono binarnie instalacji, dokładnych wersji wszystkich zależności ani pełnych warunków redystrybucji checkpointów. Te bramki są obowiązkowe przed implementacją i wydaniem (ROADMAP).
