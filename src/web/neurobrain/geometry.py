"""Independent label meshes in world coordinates; no smoothing of measurement mesh."""
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk

def mesh_for_label(data, affine, label):
    selected = data == label
    if not selected.any() or label == 0:
        raise ValueError("Pusta etykieta")
    bounds = [np.flatnonzero(selected.any(axis=tuple(a for a in range(3) if a != axis)))
              for axis in range(3)]
    low = np.array([a[0] for a in bounds])
    high = np.array([a[-1]+1 for a in bounds])
    region = tuple(slice(a,b) for a,b in zip(low,high))
    binary = np.pad(selected[region].astype(np.uint8), 1)
    del selected
    # A conservative bound before VTK allocates surface data.
    crossings = sum(np.count_nonzero(np.diff(binary, axis=axis)) for axis in range(3))
    if crossings > 750_000:
        raise ValueError("Zbyt złożona powierzchnia etykiety")
    image = vtk.vtkImageData()
    image.SetDimensions(*binary.shape)
    image.SetOrigin(*(low-1).astype(float))
    image.GetPointData().SetScalars(numpy_to_vtk(binary.ravel(order="F"), deep=True))
    contour = vtk.vtkFlyingEdges3D()
    contour.SetInputData(image)
    contour.SetValue(0, .5)
    matrix = vtk.vtkMatrix4x4()
    for i in range(4):
        for j in range(4):
            matrix.SetElement(i,j,float(affine[i,j]))
    transform = vtk.vtkTransform()
    transform.SetMatrix(matrix)
    world = vtk.vtkTransformPolyDataFilter()
    world.SetTransform(transform)
    world.SetInputConnection(contour.GetOutputPort())
    normals = vtk.vtkPolyDataNormals()
    normals.SetInputConnection(world.GetOutputPort())
    normals.ConsistencyOn()
    normals.AutoOrientNormalsOn()
    normals.SplittingOff()
    normals.Update()
    mesh = vtk.vtkPolyData()
    mesh.DeepCopy(normals.GetOutput())
    if not mesh.GetNumberOfCells():
        raise ValueError("Nie utworzono powierzchni")
    return mesh

def surface_area(mesh):
    mass = vtk.vtkMassProperties()
    mass.SetInputData(mesh)
    return float(mass.GetSurfaceArea())

def render_mesh(mesh, limit=120000):
    if mesh.GetNumberOfPolys() <= limit:
        return mesh
    reduction = vtk.vtkDecimatePro()
    reduction.SetInputData(mesh)
    reduction.SetTargetReduction(1-limit/mesh.GetNumberOfPolys())
    reduction.PreserveTopologyOn()
    reduction.Update()
    result = vtk.vtkPolyData()
    result.DeepCopy(reduction.GetOutput())
    return result
