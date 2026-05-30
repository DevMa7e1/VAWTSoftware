import numpy as np
import matplotlib.pyplot as plt
import math

from stl import mesh

resXY = 0.01
resZ = 0.01

def sweep(start, finish, amount):
    return start + (finish-start) * amount

def make_ring(x, y, d):
    xp = []
    yp = []
    for i in range(0, int(d/resXY), 1):
        xp.append(x + math.cos(((i * resXY) / d) * math.pi * 2) * d / 2)
        yp.append(y + math.sin(((i * resXY) / d) * math.pi * 2) * d / 2)
    
    m = np.zeros(2*len(xp)-1, dtype=mesh.Mesh.dtype)
    for i in range(len(xp)-1):
        px = (xp[i], xp[i+1])
        py = (yp[i], yp[i+1])
        m['vectors'][i*2] = np.array([ [px[0], py[0], 0],
                         [px[1], py[1], 0],
                         [px[0], py[0], 1] ])

        m['vectors'][i*2+1] = np.array([ [px[0], py[0], 1],
                         [px[1], py[1], 1],
                         [px[1], py[1], 0] ])
    ms: mesh.Mesh = mesh.Mesh(m) # type: ignore
    ms.save('ring.stl')


make_ring(0, 0, 100)