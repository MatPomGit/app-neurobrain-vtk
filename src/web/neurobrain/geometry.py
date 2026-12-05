"""Independent label meshes in world coordinates; no smoothing of measurement mesh."""
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk

def mesh_for_label(data, affine, label):
    indices = np.where(data == label)
    if not indices[0].size or label == 0:
        raise ValueError("Pusta etykieta")
    low = np.array([a.min() for a in indices])
    high = np.array([a.max()+1 for a in indices])
    region = tuple(slice(a,b) for a,b in zip(low,high))
    binary = np.pad((data[region] == label).astype(np.uint8), 1)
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
