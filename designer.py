from PIL import Image, ImageTk
import numpy as np
import tkinter as tk
import math
import meshmaker
from copy import copy
from functools import partial
from tkinter import filedialog
from tkinter.messagebox import showerror as _showerror, showwarning as _showwarning

def showerror(title, message):
    _showerror(title, message, parent=designer)
def showwarning(title, message):
    _showwarning(title, message, parent=designer)

class Point:
    def __init__(self, name, position):
        validate(position)
        self.p = position
        self.name = name
        pass
    def __call__(self):
        return evaluate(self.p)
    def is_it(self, name):
        return name == self.name

class Line:
    def __init__(self, position1, position2):
        validate(position1)
        validate(position2)
        self.p1 = position1
        self.p2 = position2
    def __call__(self):
        return evaluate(self.p1), evaluate(self.p2)

class Arc:
    def __init__(self, center, position1, position2, diameter, big_arc):
        validate(center)
        validate(position1)
        validate(position2)
        self.c = center
        self.p1 = position1
        self.p2 = position2
        self.ba = big_arc
        self.d = float(diameter)
    def __call__(self):
        return evaluate(self.c), evaluate(self.p1), evaluate(self.p2), self.d, self.ba

class Separator:
    def __init__(self):
        pass

class Rotate:
    def __init__(self, deg):
        self.deg = deg
    def __call__(self):
        return self.deg

class CopyRotate:
    def __init__(self, deg):
        self.deg = deg
    def __call__(self):
        return self.deg

class CutAtCircle:
    def __init__(self, d):
        self.d = d
    def __call__(self):
        return self.d

class Move:
    def __init__(self, distance):
        validate(distance)
        self.dis = distance
    def __call__(self):
        return evaluate(self.dis)

raw = np.full((500, 500, 3), 2 ** 8 - 1, dtype=np.uint8)
image: ImageTk.PhotoImage = None #type: ignore
the_label: tk.Label = None #type: ignore
designer: tk.Toplevel = None #type: ignore
cmd_in: tk.Entry = None #type: ignore
px, py = [], []

def init_designer():
    global designer, the_label, cmd_in, image, raw, image, px, py, elements
    raw = np.full((500, 500, 3), 2 ** 8 - 1, dtype=np.uint8)
    image = None #type: ignore
    the_label = None #type: ignore
    designer = None #type: ignore
    cmd_in = None #type: ignore
    px, py = [], []
    elements = []
    designer = tk.Toplevel()
    designer.wm_title("VAWTSoftware Profile Designer")
    image = ImageTk.PhotoImage(Image.fromarray(raw, 'RGB'))
    the_label = tk.Label(designer, image=image)
    the_label.grid(column=0, row=0)
    frame = tk.Frame(designer)
    frame.grid(column=0, row=1)
    cmd_in = tk.Entry(frame, width=56)
    cmd_in.grid(column=0, row=1)
    run = tk.Button(frame, text='Run', command=run_cmd)
    run.grid(column=1, row=1)
    turn = tk.Button(designer, text='Turn into a turbine', command=turn_into_profiles)
    turn.grid(column=0, row=2)

elements = []

def validate(position: str):
    if position.startswith('(') and position.endswith(')'):
        clean = position.replace('(', '').replace(')', '').split(',')
        x = float(clean[0])
        y = float(clean[1])
        if x < -1 or x > 1:
            showerror('Position error', 'The value for the X coordonate inputted is outside of the design area. (-1 <= X <= 1)')
        elif y < -1 or y > 1:
            showerror('Position error', 'The value for the Y coordonate inputted is outside of the design area. (-1 <= Y <= 1)')
        else:
            return True
    if position.startswith('.'):
        clean = position.replace('.', '')
        found = False
        for element in elements:
            if type(element) == Point and element.is_it(clean):
                found = True
                break
        if not found:
            showerror('Point error', f'There is no point called {clean} in the current design.')
        else:
            return True
    showerror('Arguments error', 'Invalid or incorrectly formatted value entered.')
    raise Exception('Invalid or incorrectly formatted value entered.')

def evaluate(position: str):
    x, y = 0, 0
    if position.startswith('(') and position.endswith(')'):
        clean = position.replace('(', '').replace(')', '').split(',')
        x = float(clean[0])
        y = -float(clean[1])
    if position.startswith('.'):
        clean = position.replace('.', '')
        for element in elements:
            if type(element) == Point and element.is_it(clean):
                x, y = element()
    return x, y

def draw_with_meshmaker(element):
    px, py = [], []
    if type(element) == Line:
        px, py = meshmaker.make_line(element()[0][1], element()[0][0], element()[1][1], element()[1][0])
    elif type(element) == Arc:
        px, py = meshmaker.make_arc(-element()[0][1], -element()[0][0], element()[3], -element()[1][1], -element()[1][0], -element()[2][1], -element()[2][0], element()[4])
    return px, py

def run_cmd():
    try:
        global px, py
        cmd = cmd_in.get()
        parts = cmd.split(' ')
        match parts[0]:
            case 'point':
                if len(parts) == 3:
                    elements.append(Point(parts[1], parts[2]))
                    draw_point(elements[-1])
                    cmd_in.delete(0, tk.END)
                else:
                    showwarning('Designer', 'Invalid syntax.')
            case 'line':
                if len(parts) == 3:
                    elements.append(Line(parts[1], parts[2]))
                    pxt, pyt = draw_with_meshmaker(elements[-1])
                    px += pxt
                    py += pyt
                    redraw_all()
                    cmd_in.delete(0, tk.END)
                else:
                    showwarning('Designer', 'Invalid syntax.')
            case 'arc':
                if len(parts) == 6:
                    elements.append(Arc(parts[1], parts[3], parts[4], parts[2], parts[5].lower() == 'yes'))
                    redraw_all()
                    cmd_in.delete(0, tk.END)
                else:
                    showwarning('Designer', 'Invalid syntax.')
            case 'sep':
                elements.append(Separator())
                cmd_in.delete(0, tk.END)
            case 'copy-rotate':
                if len(parts) == 2:
                    elements.append(CopyRotate(float(parts[1])))
                    redraw_all()
                    cmd_in.delete(0, tk.END)
                else:
                    showwarning('Designer', 'Invalid syntax.')
            case 'cut-at-circle':
                if len(parts) == 2:
                    elements.append(CutAtCircle(float(parts[1])))
                    redraw_all()
                    cmd_in.delete(0, tk.END)
                else:
                    showwarning('Designer', 'Invalid syntax.')
            case 'rotate':
                if len(parts) == 2:
                    elements.append(Rotate(float(parts[1])))
                    redraw_all()
                    cmd_in.delete(0, tk.END)
                else:
                    showwarning('Designer', 'Invalid syntax.')
            case 'rotate-point':
                if len(parts) == 3:
                    for i in elements:
                        if type(i) == Point:
                            if i.is_it(parts[1]):
                                nx, ny = meshmaker.rotate_point(*i(), float(parts[2]))
                                i.p = f'({str(nx)},{str(ny)})'
                    redraw_all()
                    cmd_in.delete(0, tk.END)
                else:
                    showwarning('Designer', 'Invalid syntax.')
            case 'undo':
                elements.pop()
                redraw_all()
                cmd_in.delete(0, tk.END)
            case 'move':
                if len(parts) == 2:
                    elements.append(Move(parts[1]))
                    redraw_all()
                    cmd_in.delete(0, tk.END)
                else:
                    showwarning('Designer', 'Invalid syntax.')
            case 'move-point':
                    if len(parts) == 3:
                        validate(parts[2])
                        for i in elements:
                            if type(i) == Point:
                                if i.is_it(parts[1]):
                                    x, y = evaluate(parts[2])
                                    y = -y
                                    nx, ny = i()[0] + x, i()[0] + y
                                    if nx < -1 or nx > 1:
                                        showerror('Plane error', 'Cannot move point past plane limits.')
                                        raise Exception('Cannot move point past plane limits.')
                                    if ny < -1 or ny > 1:
                                        showerror('Plane error', 'Cannot move point past plane limits.')
                                        raise Exception('Cannot move point past plane limits.')
                                    i.p = f'({str(nx)},{str(ny)})'
                        redraw_all()
                        cmd_in.delete(0, tk.END)
                    else:
                        showwarning('Designer', 'Invalid syntax.')
            case _:
                showwarning('Designer', 'Invalid command.')
    except Exception as e:
        showwarning('Designer', 'Command failed to run. (are all arguments valid?)')
        print(e)
    update()

def draw_point(point: Point):
    global raw
    for x in range(-3, 4):
        for y in range(-3, 4):
            xc, yc = convert_pos_to_screen(point()[0], point()[1])

            if xc + x > 499:
                xc = 499
            else:
                xc += x
            
            if yc + y > 499:
                yc = 499
            else:
                yc += y

            if xc + x < 0:
                xc = 0
            if yc + y < 0:
                yc = 0

            raw[yc][xc] = [0] * 3

def redraw_all():
    global raw
    raw = np.full((500, 500, 3), 2 ** 8 - 1, dtype=np.uint8)
    redraw_all_with_meshmaker()
    for i in range(len(px)):
        x, y = convert_pos_to_screen(px[i], py[i])
        raw[x][y] = [0] * 3
    for i in elements:
        if type(i) == Point:
            draw_point(i)
    update()

def redraw_all_with_meshmaker():
    global px, py
    profiles = [[[], []]]
    error = False
    erroree = None
    for i in elements:
        if type(i) == Line or type(i) == Arc:
            px, py = draw_with_meshmaker(i)
            profiles[-1][0] += px
            profiles[-1][1] += py
        elif type(i) == Separator:
            profiles.append([[], []])
        elif type(i) == Rotate:
            xp, yp = profiles[-1]
            xp, yp = meshmaker.rotate_profile_around_origin(xp, yp, i())
            profiles[-1][0], profiles[-1][1] = xp, yp
        elif type(i) == CopyRotate:
            profiles.append([*meshmaker.rotate_profile_around_origin(profiles[-1][0], profiles[-1][1], i())])
        elif type(i) == CutAtCircle:
            for j in range(len(profiles)):
                px, py = profiles[j][0], profiles[j][1]
                for l in range(len(px)-1, -1, -1):
                    if math.sqrt(px[l] ** 2 + py[l] ** 2) * 2 > i():
                        profiles[j][0].pop(l)
                        profiles[j][1].pop(l)
        elif type(i) == Move:
            xp, yp = profiles[-1]
            y, x = i()
            for j in range(len(xp)):
                xp[j] += x
                if xp[j] > 1 or xp[j] < -1:
                    showerror('Plane error', 'Cannot move elements past plane limits.')
                    error = True
                    break
                yp[j] += y
                if yp[j] > 1 or yp[j] < -1:
                    showerror('Plane error', 'Cannot move elements past plane limits.')
                    error = True
                    break
            if error:
                erroree = i
                break
            else:
                profiles[-1] = [xp, yp]
    if error:
        elements.remove(erroree)
        redraw_all_with_meshmaker()
    px.clear()
    py.clear()
    for i in profiles:
        px += i[0]
        py += i[1]
        

def convert_pos_to_screen(x, y):
    xc, yc = mapp(x, -1, 1, 0, 500), mapp(y, -1, 1, 0, 500)
    if xc > 499:
        xc = 499
    if yc > 499:
        yc = 499
    if xc < 0:
        xc = 0
    if yc < 0:
        yc = 0
    return xc, yc

def update():
    global image
    image = ImageTk.PhotoImage(Image.fromarray(raw))
    the_label.config(image=image)

def mapp(x, in_min, in_max, out_min, out_max):
    return int((x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min)

def sweep(start, end, fraction):
    return (end - start) * fraction + start

perimg = None

def turn_into_profiles():
    global perimg
    profiles = []
    pxp, pyp = [], []

    def distance(x1, y1, x2, y2):
        x = abs(x1-x2)
        y = abs(y1-y2)
        return math.sqrt(x**2 + y**2)
    
    code = 'from copy import copy\nprofiles = [[[],[]]]\n'
    meshmaker.lower_resolution()
    first = True
    for i in elements:
        if type(i) == Line:
            x1, y1 = i()[0]
            x2, y2 = i()[1]
            xp, yp = meshmaker.make_line(y1, x1, y2, x2)
            if first:
                first = False
            else:
                if distance(xp[0], yp[0], pxp[-1], pyp[-1]) > distance(xp[-1], yp[-1], pxp[-1], pyp[-1]):
                    xp.reverse()
                    yp.reverse()
            pxp += xp
            pyp += yp
            code += f'''xp, yp = meshmaker.make_line({x1}, {y1}, {x2}, {y2})
profiles[-1][0] += xp
profiles[-1][1] += yp\n'''
        elif type(i) == Arc:
            x, y = i()[0]
            x1, y1 = i()[1]
            x2, y2 = i()[2]
            d = i()[3]
            ba = i()[4]
            xp, yp = meshmaker.make_arc(-y, -x, d, -y1, -x1, -y2, -x2, ba)
            if first:
                first = False
            else:
                if distance(xp[0], yp[0], pxp[-1], pyp[-1]) > distance(xp[-1], yp[-1], pxp[-1], pyp[-1]):
                    xp.reverse()
                    yp.reverse()
            pxp += xp
            pyp += yp
            code += f'''xp, yp = meshmaker.make_arc({x}, {y}, {d}, {x1}, {y1}, {x2}, {y2}, {ba})
profiles[-1][0] += xp
profiles[-1][1] += yp\n'''
        elif type(i) == Separator:
            profiles.append((copy(pxp), copy(pyp)))
            pxp.clear()
            pyp.clear()
            code += f'profiles.append([[],[]])\n'
        elif type(i) == CopyRotate:
            profiles.append((copy(pxp), copy(pyp)))
            pxp.clear()
            pyp.clear()
            pxp, pyp = meshmaker.rotate_profile_around_origin(profiles[-1][0], profiles[-1][1], i())
            code += f'''profiles.append(copy(profiles[-1]))
xp, yp = meshmaker.meshmaker.rotate_profile_around_origin(*profiles[-1], {i()})
profiles[-1][0] += xp
profiles[-1][1] += yp\n'''
        elif type(i) == CutAtCircle:
            for j in range(len(profiles)):
                px, py = profiles[j][0], profiles[j][1]
                for l in range(len(px)-1, -1, -1):
                    if math.sqrt(px[l] ** 2 + py[l] ** 2) * 2 > i():
                        profiles[j][0].pop(l)
                        profiles[j][1].pop(l)
            for l in range(len(pxp)-1, -1, -1):
                if math.sqrt(pxp[l] ** 2 + pyp[l] ** 2) * 2 > i():
                    pxp.pop(l)
                    pyp.pop(l)
            code += '''for j in range(len(profiles)):
    px, py = profiles[j][0], profiles[j][1]
    for l in range(len(px)-1, -1, -1):
        if math.sqrt(px[l] ** 2 + py[l] ** 2) * 2 > i():
            profiles[j][0].pop(l)
            profiles[j][1].pop(l)\n'''
        elif type(i) == Rotate:
            pxp, pyp = meshmaker.rotate_profile_around_origin(pxp, pyp, i())
            code += f'''xp, yp = meshmaker.rotate_profile_around_origin(*profiles[-1])
profiles[-1] = [copy(xp), copy(yp)]\n'''
        elif type(i) == Move:
            y, x = i()
            for i in range(len(pxp)):
                pxp[i] += x
                pyp[i] += y
            code += f"""xp, yp = profiles[-1]
for i in range(len(xp)):
    xp[i] += {x}
    yp[i] += {y}
profiles[-1] = [xp, yp]"""

    profiles.append((pxp, pyp))

    showwindow = tk.Toplevel()
    r = np.full((500, 500, 3), 2 ** 8 - 1, dtype=np.uint8)
    for j in profiles:
        for i in range(len(j[0])):
            x = j[0][i]
            y = j[1][i]
            xp, yp = convert_pos_to_screen(x, y)
            r[xp][yp] = [0] * 3
    img = ImageTk.PhotoImage(Image.fromarray(r))
    perimg = img
    label = tk.Label(showwindow, image=perimg)
    label.pack()
    label2 = tk.Label(showwindow, text="Done! The resulting profile can now be turned into a 3D model.")
    label2.pack()
    frame = tk.Frame(showwindow)
    frame.pack()
    button1 = tk.Button(frame, text="Make 3D", command=partial(make_3d, profiles))
    button1.grid(column=0, row=0)
    meshmaker.raise_resolution()
    #button2 = tk.Button(frame, text="Copy code to clipboard", command=partial(designer.clipboard_append, code))
    #button2.grid(column=1, row=0)

def make_3d(profiles):
    askwindow = tk.Toplevel()
    
    wl_label = tk.Label(askwindow, text='Height (m):')
    wl_text = tk.Entry(askwindow)
    wl_label.pack()
    wl_text.pack()

    ha_label = tk.Label(askwindow, text='Top rotation angle (deg):')
    ha_text = tk.Entry(askwindow)
    ha_text.insert(tk.END, '0')
    ha_label.pack()
    ha_text.pack()

    done_var = tk.IntVar(askwindow)
    done_check = tk.Checkbutton(askwindow, variable=done_var, onvalue=1, offvalue=0, text='Done')
    done_check.pack()

    while done_var.get() != 1 and askwindow.winfo_exists():
        askwindow.update()
    try:
        height = float(wl_text.get())
        helicalization = float(ha_text.get())
    except:
        showerror('Error', 'Height or top rotation angle value is invalid.')
        raise Exception("Height or rotation angle value is invalid.")
    askwindow.destroy()

    filename = filedialog.asksaveasfilename(initialdir = "/",
                                      title = "Save 3D model",
                                      filetypes = (('STL 3D model', '.stl'), ))
    if type(filename) != tuple and filename != '':
        triangles = []
        meshmaker.lower_resolution()
        if helicalization == 0:
            for i in profiles:
                triangles += meshmaker.fill(i[0], i[1], height)
                triangles += meshmaker.fill(i[0], i[1], 0)
                triangles += meshmaker.extrude(i[0], i[1], 0, height)
        else:
            for i in profiles:
                triangles += meshmaker.fill(*meshmaker.rotate_profile_around_origin(i[0], i[1], helicalization), height)
                triangles += meshmaker.fill(i[0], i[1], 0)
                triangles += meshmaker.helix_extrude(i[0], i[1], helicalization, height, 0)
        meshmaker.raise_resolution()
        meshmaker.export_mesh(filename, meshmaker.convert_to_mesh(triangles))