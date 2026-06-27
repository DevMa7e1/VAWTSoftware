import tkinter as tk
import tkinter.messagebox as msg
from functools import partial
from special import *
import designer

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

    model_button = tk.Button(twindow, text='Generate 3D model', command=partial(make_3d_model, index))
    model_button.pack()

    specific_button = tk.Button(twindow, text='Modify turbine specific parameters', command=partial(tspec_params, index))
    specific_button.pack()

def make_3d_model(index: int):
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
    top_check = tk.Checkbutton(askwindow, variable=top_var, onvalue=1, offvalue=0, text='Close top')
    top_check.pack()

    bottom_var = tk.IntVar(askwindow)
    bottom_check = tk.Checkbutton(askwindow, variable=bottom_var, onvalue=1, offvalue=0, text='Close bottom')
    bottom_check.pack()

    done_var = tk.IntVar(askwindow)
    done_check = tk.Checkbutton(askwindow, variable=done_var, onvalue=1, offvalue=0, text='Done')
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
        lookup[turbines[index].kind]['func_3d'](turbines[index], top, bottom, helicalization, thickness, filename)
def tspec_params(index: int):
    swindow = tk.Toplevel()
    swindow.wm_title(f'Turbine no. {index+1} parameters')
    entries = lookup[turbines[index].kind]['spec'](swindow, turbines[index])

    done_var = tk.IntVar(swindow)
    done_check = tk.Checkbutton(swindow, variable=done_var, onvalue=1, offvalue=0, text='Done')
    done_check.pack()

    while done_var.get() != 1:
        swindow.update()
    try:
        for entry in entries:
            turbines[index].specific[entry[1]] = float(entry[0].get())
    except:
        showerror('Error', 'Values entered are invalid.')
    swindow.destroy()

button = tk.Button(root, text="Create new...", command=new_turbine)
button.grid(row=0, column=0)
button2 = tk.Button(root, text="Designer", command=designer.init_designer)
button2.grid(row=0, column=1)

root.mainloop()