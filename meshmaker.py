import numpy as np
import matplotlib.pyplot as plt
import math
from stl import mesh

res_general = 0.01
resZ = 0.01

def sweep(start, finish, amount):
    return start + (finish-start) * amount

def make_arc(x, y, d, x1, y1, x2, y2, big_arc = False):
    xp = []
    yp = []
    if abs(x-x1)**2 + abs(y-y1)**2 != (d / 2)**2:
        print(abs(x-x1)**2 + abs(y-y1)**2, (d / 2)**2)
        raise Exception("Point @ (x1, y1) is not on the circumference of the arc's circle.")
    if abs(x-x2)**2 + abs(y-y2)**2 != (d / 2)**2:
        print(abs(x-x2)**2 + abs(y-y2)**2, (d / 2)**2)
        raise Exception("Point @ (x2, y2) is not on the circumference of the arc's circle.")

    r = d / 2
    distance_points = math.sqrt(abs( (x1 - x) - (x2 - x)) ** 2 + abs((y1 - y) - (y2 - y)) ** 2)
    angle_points = math.acos((r ** 2 + r ** 2 - distance_points ** 2) / (2 * r * r)) / math.pi / 2
    if big_arc:
        angle_points = 1 - angle_points

    distance_start = math.sqrt(abs(-r - (x1 - x)) ** 2 + abs(y1 - y) ** 2)
    angle_start = math.acos((r ** 2 + r ** 2 - distance_start ** 2) / (2 * r * r)) / math.pi / 2

    if angle_start == angle_points and angle_points == 0:
        angle_start = 0
        angle_points = 1
    for i in np.arange(angle_start, angle_start+angle_points, res_general):
        xval = -(x + math.cos(i * math.pi * 2) * r)
        yval = -(y + math.sin(i * math.pi * 2) * r)
        xp.append(xval)
        yp.append(yval)
    return (xp, yp)

def triangulate(xp, yp, height):
    m = np.zeros(2*len(xp)-1, dtype=mesh.Mesh.dtype)
    for i in range(len(xp)-1):
        px = (xp[i], xp[i+1])
        py = (yp[i], yp[i+1])
        m['vectors'][i*2] = np.array([ [px[0]*1000, py[0]*1000, 0],
                                [px[1]*1000, py[1]*1000, 0],
                                [px[0]*1000, py[0]*1000, height*1000] ])

        m['vectors'][i*2+1] = np.array([ [px[0]*1000, py[0]*1000, height*1000],
                                  [px[1]*1000, py[1]*1000, height*1000],
                                  [px[1]*1000, py[1]*1000, 0] ])
    return m

def make_line(x1, y1, x2, y2):
    xp = []
    yp = []
    for i in np.arange(0, 1, res_general):
        xp.append(sweep(x1, x2, i))
        yp.append(sweep(y1, y2, i))
    return (xp, yp)

def export_mesh(name, *meshes: np.ndarray):
    total = 0
    for i in meshes:
        total += len(i)
    m = np.zeros(total, dtype=mesh.Mesh.dtype)
    i = 0
    for msh in meshes:
        for t in msh['vectors']:
            m['vectors'][i] = t
            i += 1
    mesh.Mesh(m).save(name+'.stl') #type: ignore

def plot_points(xp, yp):
    plt.plot(xp, yp)
    plt.show()