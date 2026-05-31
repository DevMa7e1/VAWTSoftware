import tkinter as tk
import tkinter.filedialog
import formulas
import meshmaker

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
    filename = tkinter.filedialog.asksaveasfilename(initialdir = "/",
                                          title = "Save 3D model",
                                          filetypes = (('STL 3D model', '.stl'), ))
    if type(filename) != tuple and filename != '':
        d = turbine.d / (2 - turbine.specific['beta'])
        e = 2 * d - turbine.d

        m1 = meshmaker.triangulate(*meshmaker.make_arc(-(d / 2 - e / 2), 0, d, -d + e / 2, 0, e / 2, 0), turbine.h)
        m2 = meshmaker.triangulate(*meshmaker.make_arc(d / 2 - e / 2, 0, d, d - e / 2, 0, -e / 2, 0), turbine.h)

        meshmaker.export_mesh(filename, m1, m2)


lookup = {'regular_savonius': {'name': 'Regular Savonius', 'Cp': (0.15, 0.25), 'func': regular_savonius_display, 'func_3d': regular_savonius_model}}