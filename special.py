import tkinter as tk
import tkinter.filedialog
import formulas
import meshmaker
from tkinter.messagebox import showerror

class Turbine:
    def __init__(self, h: float, d: float, kind: str) -> None:
        self.h = h
        self.d = d
        self.kind = kind
        self.Cp = lookup[self.kind]['Cp']
        self.specific = {}
    def power_output(self, v: float):
        return (formulas.power_output(self.h, self.d, v, self.Cp[0]), formulas.power_output(self.h, self.d, v, self.Cp[1]))

def regular_savonius_display(turbine: Turbine, twindow: tk.Toplevel):
    tk.Label(twindow, text=f'Height: {turbine.h} m', justify='left').pack()
    tk.Label(twindow, text=f'Diameter: {turbine.d} m', justify='left').pack()
    tk.Label(twindow, text=f'Power coefficient: {turbine.Cp[0]} - {turbine.Cp[1]}', justify='left').pack()
    tk.Label(twindow, text=f'Estimated power output @ 12 m/s: {round(turbine.power_output(12)[0], 2)}W - {round(turbine.power_output(12)[1], 2)}W', justify='left').pack()

    if 'beta' not in turbine.specific.keys():
        turbine.specific['beta'] = 0.24
    
    d = turbine.d / (2 - turbine.specific['beta'])
    e = 2 * d - turbine.d

    tk.Label(twindow, text=f'\nd - Vane diameter (m): {round(d, 4)}').pack()
    tk.Label(twindow, text=f'e - Vane spacing (m): {round(e, 4)}').pack()

def regular_savonius_model(turbine: Turbine, top, bottom, helicalization, thickness, filename):
    d = turbine.d / (2 - turbine.specific['beta'])
    e = 2 * d - turbine.d
    meshes = []
    if helicalization == 0:
        x1, y1 = meshmaker.make_arc(-(d / 2 - e / 2), 0, d, -d + e / 2, 0, e / 2, 0)
        x2, y2 = meshmaker.make_arc(-(d / 2 - e / 2), 0, d + thickness*2, -d + e / 2 - thickness, 0, e / 2 + thickness, 0)
        xp, yp = meshmaker.stitch(x1, y1, x2, y2)
        meshes.append(meshmaker.fill(xp, yp, 0))
        meshes.append(meshmaker.fill(xp, yp, turbine.h))
        meshes.append(meshmaker.extrude(xp, yp, 0, turbine.h))
        x1, y1 = meshmaker.make_arc(d / 2 - e / 2, 0, d, d - e / 2, 0, -e / 2, 0)
        x2, y2 = meshmaker.make_arc(d / 2 - e / 2, 0, d + thickness * 2, d - e / 2 + thickness, 0, -e / 2 - thickness, 0)
        xp, yp = meshmaker.stitch(x1, y1, x2, y2)
        meshes.append(meshmaker.fill(xp, yp, 0))
        meshes.append(meshmaker.fill(xp, yp, turbine.h))
        meshes.append(meshmaker.extrude(xp, yp, 0, turbine.h))
    else:
        x1, y1 = meshmaker.make_arc(-(d / 2 - e / 2), 0, d, -d + e / 2, 0, e / 2, 0)
        x2, y2 = meshmaker.make_arc(-(d / 2 - e / 2), 0, d + thickness*2, -d + e / 2 - thickness, 0, e / 2 + thickness, 0)
        xp, yp = meshmaker.stitch(x1, y1, x2, y2)
        meshes.append(meshmaker.fill(xp, yp, 0))
        meshes.append(meshmaker.fill(*meshmaker.rotate_profile_around_origin(xp, yp, helicalization), turbine.h))
        meshes.append(meshmaker.helix_extrude(xp, yp, helicalization, turbine.h))
        x1, y1 = meshmaker.make_arc(d / 2 - e / 2, 0, d, d - e / 2, 0, -e / 2, 0)
        x2, y2 = meshmaker.make_arc(d / 2 - e / 2, 0, d + thickness * 2, d - e / 2 + thickness, 0, -e / 2 - thickness, 0)
        xp, yp = meshmaker.stitch(x1, y1, x2, y2)
        meshes.append(meshmaker.fill(xp, yp, 0))
        meshes.append(meshmaker.fill(*meshmaker.rotate_profile_around_origin(xp, yp, helicalization), turbine.h))
        meshes.append(meshmaker.helix_extrude(xp, yp, helicalization, turbine.h))
    if top:
        meshes.append(meshmaker.extrude(*meshmaker.make_arc(0, 0, turbine.d+thickness*2, -turbine.d / 2 - thickness, 0, -turbine.d/2 - thickness, 0), turbine.h, thickness))
        meshes.append(meshmaker.fill(*meshmaker.make_arc(0, 0, turbine.d+thickness*2, -turbine.d / 2 - thickness, 0, -turbine.d/2 - thickness, 0), turbine.h))
        meshes.append(meshmaker.fill(*meshmaker.make_arc(0, 0, turbine.d+thickness*2, -turbine.d / 2 - thickness, 0, -turbine.d/2 - thickness, 0), turbine.h+thickness))
    if bottom:
        meshes.append(meshmaker.extrude(*meshmaker.make_arc(0, 0, turbine.d+thickness*2, -turbine.d / 2 - thickness, 0, -turbine.d/2 - thickness, 0), -thickness, thickness))
        meshes.append(meshmaker.fill(*meshmaker.make_arc(0, 0, turbine.d+thickness*2, -turbine.d / 2 - thickness, 0, -turbine.d/2 - thickness, 0), -thickness))
        meshes.append(meshmaker.fill(*meshmaker.make_arc(0, 0, turbine.d+thickness*2, -turbine.d / 2 - thickness, 0, -turbine.d/2 - thickness, 0), 0))
    a = []
    for i in meshes:
        a += i
    mesh = meshmaker.convert_to_mesh(a)
    meshmaker.export_mesh(filename, mesh)

def regular_savonius_spec(swindow, turbine: Turbine):
    entries = []
    tk.Label(swindow, text="Beta (0.0 - 1.0):").pack()
    entries.append((tk.Entry(swindow), 'beta'))
    entries[-1][0].insert(tk.END, str(turbine.specific['beta']))
    entries[-1][0].pack()
    return entries

lookup = {'regular_savonius': {'name': 'Regular Savonius', 'Cp': (0.15, 0.25), 'func': regular_savonius_display, 'func_3d': regular_savonius_model, 'spec': regular_savonius_spec}}