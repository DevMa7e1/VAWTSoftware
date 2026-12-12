import numpy as np
import math
import stl
from vtkmodules.vtkFiltersGeneral import vtkContourTriangulator
from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonDataModel import vtkPolyData, vtkCellArray
from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData, vtkPolyLine
from PyQt6.QtWidgets import QWidget, QMessageBox, QLabel, QHBoxLayout, QApplication

res_general = 0.001

def sweep(start, finish, amount):
    return start + (finish-start) * amount

def make_arc(x, y, d, x1, y1, x2, y2, big_arc = False, inside: bool = True):
    xp = []
    yp = []
    if round(abs(x-x1)**2 + abs(y-y1)**2, 14) != round((d / 2)**2, 14):
        print(abs(x-x1)**2 + abs(y-y1)**2, (d / 2)**2)
        raise Exception("Point @ (x1, y1) is not on the circumference of the arc's circle.")
    if round(abs(x-x2)**2 + abs(y-y2)**2, 14) != round((d / 2)**2, 14):
        print(abs(x-x2)**2 + abs(y-y2)**2, (d / 2)**2)
        raise Exception("Point @ (x2, y2) is not on the circumference of the arc's circle.")

    r = d / 2
    distance_points = math.sqrt(abs( (x1 - x) - (x2 - x)) ** 2 + abs((y1 - y) - (y2 - y)) ** 2)
    angle_points = math.acos(round((r ** 2 + r ** 2 - distance_points ** 2) / (2 * r * r), 14)) / math.pi / 2

    distance_start = math.sqrt(abs(-r - (x1 - x)) ** 2 + abs(y1 - y) ** 2)
    angle_start = math.acos((r ** 2 + r ** 2 - distance_start ** 2) / (2 * r * r)) / math.pi / 2
    scenario = False
    if x1 == x2 and y1 == y2:
        angle_start = 0
        angle_points = 1
        scenario = True
    if big_arc and not scenario:
            angle_points = 1 - angle_points
    res = angle_points / (d * math.pi / res_general)
    for i in np.arange(angle_start, angle_start+angle_points, res):
        xval = -(x + math.cos(i * math.pi * 2) * r)
        yval = -(y + math.sin(i * math.pi * 2) * r)
        xp.append(xval)
        yp.append(yval)
    if scenario:
        xp.append(xp[0])
        yp.append(yp[0])
    return (xp, yp)

def convert_to_mesh(triangles):
    msh: stl.mesh.Mesh = stl.mesh.Mesh(np.zeros([len(triangles)], dtype=stl.mesh.Mesh.dtype)) #type: ignore
    j = 0
    triangles = np.array(triangles)
    for i in triangles:
        for p in range(3):
            msh.vectors[j][p] = np.round(i[p,:] * 1000, 4)
        j += 1
    msh.update_normals()
    return msh

def point_to_point(xp1, yp1, xp2, yp2, z, height):
    triangles = []
    if len(xp1) != len(xp2) or len(yp1) != len(yp2) or len(xp1) != len(yp2):
        raise Exception("Cannot create a point to point triangle mesh if the two profiles have a different quantity of points.")
    for i in range(len(xp1)-1):
        x11, y11, z11 = xp1[i], yp1[i], z
        x12, y12, z12 = xp1[i+1], yp1[i+1], z
        x21, y21, z21 = xp2[i], yp2[i], z + height
        x22, y22, z22 = xp2[i+1], yp2[i+1], z + height
        triangles.append([ [x11, y11, z11],
                        [x12, y12, z12],
                        [x22, y22, z22]])
        triangles.append([ [x11, y11, z11],
                        [x22, y22, z22],
                        [x21, y21, z21]])
    return triangles

def helix_extrude(xp, yp, angle, height, zstart = 0):
    triangles = []
    resolution = res_general
    for i in np.arange(0, 1, resolution):
        z_bottom = zstart + height * i
        z_top = zstart + height * (i + resolution)
        angle_start = i * angle
        angle_end = (i + resolution) * angle
        xp1, yp1 = rotate_profile_around_origin(xp, yp, angle_start)
        xp2, yp2 = rotate_profile_around_origin(xp, yp, angle_end)
        triangles += point_to_point(xp1, yp1, xp2, yp2, z_bottom, z_top - z_bottom)
    return triangles

def rotate_profile_around_origin(xp, yp, angle):
    xpn, ypn = [], []
    angle = angle / 180 * math.pi
    for i in range(len(xp)):
        x = xp[i] * math.cos(angle) - yp[i] * math.sin(angle)
        y = yp[i] * math.cos(angle) + xp[i] * math.sin(angle)
        xpn.append(x)
        ypn.append(y)
    return xpn, ypn

def rotate_triangles_around_origin(triangles, angle):
    angle = angle / 180 * math.pi
    for index in range(len(triangles)):
        triangle = triangles[index]
        for i in range(3):
            point = triangle[i]
            x = point[0] * math.cos(angle) - point[1] * math.sin(angle)
            y = point[1] * math.cos(angle) + point[0] * math.sin(angle)
            triangles[index][i] = (x, y, triangles[index][i][2])
    return triangles

def rotate_point(x, y, angle):
    angle = angle / 180 * math.pi
    nx = x * math.cos(angle) - y * math.sin(angle)
    ny = y * math.cos(angle) + x * math.sin(angle)
    return nx, ny

def extrude(xp, yp, z, height):
    triangles = []
    for i in range(len(xp)-1):
        px = [xp[i], xp[i+1]]
        py = [yp[i], yp[i+1]]
        triangles.append([ [px[0], py[0], z],
                        [px[0], py[0], z+height],
                        [px[1], py[1], z+height]])

        triangles.append([ [px[0], py[0], z],
                        [px[1], py[1], z+height],
                        [px[1], py[1], z] ])

    return triangles
def make_points_3d(xp, yp, z):
    return (xp, yp, [z] * len(xp))

def fill(x, y, z):
    points = vtkPoints()
    for i in range(len(x)):
        points.InsertNextPoint(x[i], y[i], 0)
    polyLine = vtkPolyLine()
    polyLine.GetPointIds().SetNumberOfIds(len(x))
    for i in range(0, len(x)):
        polyLine.GetPointIds().SetId(i, i)
    cells = vtkCellArray()
    cells.InsertNextCell(polyLine)
    polyData = vtkPolyData()
    polyData.SetPoints(points)
    polyData.SetLines(cells)
    ct = vtkContourTriangulator()
    ct.SetInputData(polyData)
    ct.Update()
    data: vtkPolyData = ct.GetOutput()
    polys = data.GetPolys()
    pts: vtkPoints = data.GetPoints()
    triangles = []
    for i in range(polys.GetNumberOfCells()):
        ps0 = polys.GetCellPointAtId(i, 0)
        ps1 = polys.GetCellPointAtId(i, 1)
        ps2 = polys.GetCellPointAtId(i, 2)
        triangles.append([ [pts.GetPoint(ps0)[0], pts.GetPoint(ps0)[1], z],
                                [pts.GetPoint(ps1)[0], pts.GetPoint(ps1)[1], z],
                                [pts.GetPoint(ps2)[0], pts.GetPoint(ps2)[1], z] ])
    return triangles
    

def make_line(x1, y1, x2, y2):
    xp = []
    yp = []
    for i in np.arange(0, 1, res_general):
        xp.append(sweep(x1, x2, i))
        yp.append(sweep(y1, y2, i))
    return (xp, yp)

def stitch(xp1, yp1, xp2, yp2):
    xp = []
    yp = []
    for i in xp1:
        xp.append(i)
    for i in yp1:
        yp.append(i)

    for i in xp2[::-1]:
        xp.append(i)
    for i in yp2[::-1]:
        yp.append(i)
    xp.append(xp[0])
    yp.append(yp[0])
    return xp, yp

def export_mesh(name, msh: stl.mesh.Mesh):
    t = QWidget()
    t.setWindowTitle('Please wait for the mesh to generate...')
    box = QHBoxLayout()
    t.setLayout(box)
    l = QLabel(t)
    l.setText('Please wait for the mesh to generate...')
    box.addWidget(l)
    t.show()
    t.repaint()
    QApplication.processEvents()

    msh.save(name, update_normals=True)
    t.destroy()
    QMessageBox.information(None, "Success", "Mesh exported.")

def lower_resolution(res: float):
    global res_general
    res_general = 0.01 * res

def raise_resolution(res: float):
    global res_general
    res_general = 0.001 * res

def lower_resolution_extreme(res: float):
    global res_general
    res_general = 0.1 * res