import tkinter as tk
import tkinter.messagebox as msg
from functools import partial
from special import *

root = tk.Tk()

root.wm_title('VAWTSoftware')

extoin_lookup = {}
for i in lookup.keys():
    extoin_lookup[lookup[i]['name']] = i

turbines = []

def newt_func(input_h: tk.Entry, input_d: tk.Entry, dvar: tk.StringVar, nwindow: tk.Toplevel):
    global row, column
    try:
        h = float(input_h.get())
        d = float(input_d.get())
        kind = extoin_lookup[dvar.get()]
        turbines.append(Turbine(h, d, kind))
        nwindow.destroy()
        new_button = tk.Button(root, text= f'{dvar.get()} - {len(turbines)}', command=partial(turbine_data, len(turbines)-1))
        new_button.grid(row=row, column=column)
        column += 1
        if column >= 3:
            row += 1
            column = 0
    except:
        msg.showerror('Error', 'Make sure that all inputs that require numbers have valid values.')

row, column = 2, 0

def new_turbine():
    nwindow = tk.Toplevel()
    nwindow.wm_title('Create a new turbine')

    label1 = tk.Label(nwindow, text='Height (m)')
    label1.pack()
    h_input = tk.Entry(nwindow)
    h_input.pack()

    label2 = tk.Label(nwindow, text='Diameter (m)')
    label2.pack()
    d_input = tk.Entry(nwindow)
    d_input.pack()

    dvar = tk.StringVar()
    dropdown = tk.OptionMenu(nwindow, dvar, *list(extoin_lookup.keys()))
    dropdown.pack()

    create = tk.Button(nwindow, text='Create', command=partial(newt_func, h_input, d_input, dvar, nwindow))
    create.pack()

def turbine_data(index: int):
    twindow = tk.Toplevel()
    twindow.wm_title(f'Turbine no. {index+1}: VAWTSoftware')

    lookup[turbines[index].kind]['func'](turbines[index], twindow)

    model_button = tk.Button(twindow, text='Generate 3D model', command=partial(lookup[turbines[index].kind]['func_3d'], turbines[index]))
    model_button.pack()

button = tk.Button(root, text="Create new...", command=new_turbine)
button.grid(row=0, column=0)

root.mainloop()