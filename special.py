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

def regular_savonius_model(turbine: Turbine):
    askwindow = tk.Toplevel()
    
    wl_label = tk.Label(askwindow, text='Wall thickness (m):')
    wl_text = tk.Entry(askwindow)
    wl_label.pack()
    wl_text.pack()

    ha_label = tk.Label(askwindow, text='Top rotation angle (deg):')
    ha_text = tk.Entry(askwindow)
    ha_text.insert(tk.END, '0')
    ha_label.pack()
    ha_text.pack()

    top_var = tk.IntVar(askwindow)
    top_check = tk.Checkbutton(askwindow, variable=top_var, onvalue=1, offvalue=0, text='Add a top plate')
    top_check.pack()

    bottom_var = tk.IntVar(askwindow)
    bottom_check = tk.Checkbutton(askwindow, variable=bottom_var, onvalue=1, offvalue=0, text='Add a bottom plate')
    bottom_check.pack()

    done_var = tk.IntVar(askwindow)
    done_check = tk.Checkbutton(askwindow, variable=done_var, onvalue=1, offvalue=1, text='Done')
    done_check.pack()

    while done_var.get() != 1:
        askwindow.update()
    try:
        top = top_var.get() == 1
        bottom = bottom_var.get() == 1
        thickness = float(wl_text.get())
        helicalization = float(ha_text.get())
    except:
        showerror('Error', 'Wall thickness or top rotation angle value is invalid.')
        raise Exception("Wall thickness or rotation angle value is invalid.")
    askwindow.destroy()

    filename = tkinter.filedialog.asksaveasfilename(initialdir = "/",
                                      title = "Save 3D model",
                                      filetypes = (('STL 3D model', '.stl'), ))
    if type(filename) != tuple and filename != '':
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
        mesh = meshmaker.convert_to_ndarray(a)
        meshmaker.export_mesh(filename, mesh)


lookup = {'regular_savonius': {'name': 'Regular Savonius', 'Cp': (0.15, 0.25), 'func': regular_savonius_display, 'func_3d': regular_savonius_model}}