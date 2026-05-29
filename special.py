import tkinter as tk
import formulas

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
    
    d = (turbine.d / 2) / (turbine.specific['beta'] + 1)
    e = d * turbine.specific['beta']

    tk.Label(twindow, text=f'\nd - Vane diameter (m): {round(d, 4)}').pack()
    tk.Label(twindow, text=f'e - Vane spacing (m): {round(e, 4)}').pack()
    print(e/d)

lookup = {'regular_savonius': {'name': 'Regular Savonius', 'Cp': (0.15, 0.25), 'func': regular_savonius_display}}