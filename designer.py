from PIL import Image, ImageTk
import numpy as np
import tkinter as tk
import math
import meshmaker
from copy import copy

class Point:
    def __init__(self, name, position):
        self.p = position
        self.name = name
        pass
    def __call__(self):
        return evaluate(self.p)
    def is_it(self, name):
        return name == self.name

class Line:
    def __init__(self, position1, position2):
        self.p1 = position1
        self.p2 = position2
    def __call__(self):
        return evaluate(self.p1), evaluate(self.p2)

class Arc:
    def __init__(self, center, position1, position2, diameter, big_arc):
        self.c = center
        self.p1 = position1
        self.p2 = position2
        self.ba = big_arc
        self.d = int(diameter)
    def __call__(self):
        return evaluate(self.c), evaluate(self.p1), evaluate(self.p2), self.d, self.ba

class Separator:
    def __init__(self):
        pass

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

raw = np.full((500, 500, 3), 2 ** 8 - 1, dtype=np.uint8)
image: ImageTk.PhotoImage = None #type: ignore
the_label: tk.Label = None #type: ignore
designer = None
cmd_in: tk.Entry = None #type: ignore

def init_designer():
    global designer, the_label, cmd_in, image
    designer = tk.Toplevel()
    designer.wm_title("VAWTSoftware Profile Designer")
    image = ImageTk.PhotoImage(Image.fromarray(raw, 'RGB'))
    the_label = tk.Label(designer, image=image)
    the_label.grid(column=0, row=0)
    cmd_in = tk.Entry(designer, width=60)
    cmd_in.grid(column=0, row=1)
    run = tk.Button(designer, text='Run', command=run_cmd)
    run.grid(column=1, row=1)
    turn = tk.Button(designer, text='Turn into a turbine', command=turn_into_profiles)
    turn.grid(column=0, row=2)

elements = []

def evaluate(position: str):
    x, y = 0, 0
    if position.startswith('(') and position.endswith(')'):
        clean = position.replace('(', '').replace(')', '').split(',')
        x = float(clean[0])
        y = float(clean[1])
    if position.startswith('.'):
        clean = position.replace('.', '')
        for element in elements:
            if type(elements) == Point and element.is_it(clean):
                x, y = element()
    if position.startswith('$'):
        clean = position.replace('$', '')
        x, y = eval(compile(clean, 'Dynamic coordonate code', 'eval'))
    return x, y

def run_cmd():
    cmd = cmd_in.get()
    parts = cmd.split(' ')
    match parts[0]:
        case 'point':
            if len(parts) == 3:
                elements.append(Point(parts[1], parts[2]))
                draw_point(elements[-1])
        case 'line':
            if len(parts) == 3:
                elements.append(Line(parts[1], parts[2]))
                draw_line(elements[-1])
        case 'arc':
            if len(parts) == 6:
                elements.append(Arc(parts[1], parts[3], parts[4], parts[2], parts[5].lower() == 'yes'))
                draw_arc(elements[-1])
        case 'rotate':
            if len(parts) == 3:
                for i in elements:
                    if type(i) == Point:
                        if i.is_it(parts[1]):
                            elements[elements.index(i)] = rotate_point(i, float(parts[2]))
                            redraw_all()
        case 'sep':
            elements.append(Separator())
        case 'copy-rotate':
            if len(parts) == 2:
                elements.append(CopyRotate(float(parts[1])))
        case 'cut-at-circle':
            if len(parts) == 2:
                elements.append(CutAtCircle(float(parts[1])))
                redraw_all()
    update()

def draw_point(point: Point):
    global raw
    for x in range(0, 5):
        for y in range(0, 5):
            xc, yc = convert_pos_to_screen(point()[0], point()[1])

            if xc + x > 499:
                xc = 499
            else:
                xc += x
            
            if yc + y > 499:
                yc = 499
            else:
                yc += y

            raw[yc][xc] = [0] * 3

def draw_line(line: Line):
    for i in np.arange(0, 1, 1/1000):
        x = sweep(line()[0][0], line()[1][0], i)
        y = sweep(line()[0][1], line()[1][1], i)
        xc, yc = convert_pos_to_screen(x, y)
        raw[xc][yc] = [0] * 3

def draw_arc(arc: Arc):
    xp = []
    yp = []
    x, y = arc()[0]
    x1, y1 = arc()[1]
    x2, y2 = arc()[2]
    d = arc()[3]
    big_arc = arc()[4]

    if round(abs(x-x1)**2 + abs(y-y1)**2, 16) != round((d / 2)**2, 16):
        print(abs(x-x1)**2 + abs(y-y1)**2, (d / 2)**2)
        raise Exception("Point @ (x1, y1) is not on the circumference of the arc's circle.")
    if round(abs(x-x2)**2 + abs(y-y2)**2, 16) != round((d / 2)**2, 16):
        print(abs(x-x2)**2 + abs(y-y2)**2, (d / 2)**2)
        raise Exception("Point @ (x2, y2) is not on the circumference of the arc's circle.")

    r = d / 2
    distance_points = math.sqrt(abs( (x1 - x) - (x2 - x)) ** 2 + abs((y1 - y) - (y2 - y)) ** 2)
    angle_points = math.acos((r ** 2 + r ** 2 - distance_points ** 2) / (2 * r * r)) / math.pi / 2
    if big_arc:
        angle_points = 1 - angle_points

    distance_start = math.sqrt(abs(-r - (x1 - x)) ** 2 + abs(y1 - y) ** 2)
    angle_start = math.acos((r ** 2 + r ** 2 - distance_start ** 2) / (2 * r * r)) / math.pi / 2
    scenario = False
    if (x1, y1) == (x2, y2):
        angle_start = 0
        angle_points = 1
        scenario = True
    for i in np.arange(angle_start, angle_start+angle_points, 1/1000):
        xval = -(x + math.cos(i * math.pi * 2) * r)
        yval = -(y + math.sin(i * math.pi * 2) * r)
        xp.append(xval)
        yp.append(yval)
    if scenario:
        xp.append(xp[0])
        yp.append(yp[0])
    
    for i in range(len(xp)):
        xpd, ypd = convert_pos_to_screen(xp[i], yp[i])
        raw[ypd][xpd] = [0] * 3

def rotate_point(point: Point, angle):
    angle = angle / 180 * math.pi
    x = point()[0] * math.cos(angle) - point()[1] * math.sin(angle)
    y = point()[1] * math.cos(angle) + point()[0] * math.sin(angle)
    return Point(point.name, f"({str(x)},{str(y)})")

def redraw_all():
    global raw
    raw = np.full((500, 500, 3), 2 ** 8 - 1, dtype=np.uint8)
    for i in elements:
        if type(i) == Point:
            draw_point(i)
        elif type(i) == Line:
            draw_line(i)
        elif type(i) == Arc:
            draw_arc(i)
        elif type(i) == CutAtCircle:
            for x in range(500):
                for y in range(500):
                    dx = (x-250) / 250
                    dy = (y-250) / 250
                    if math.sqrt(dx**2 + dy**2) * 2 > i():
                        raw[x][y] = [255] * 3
    update()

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

    for i in elements:
        if type(i) == Line:
            x1, y1 = i()[0]
            x2, y2 = i()[1]
            xp, yp = meshmaker.make_line(x1, y1, x2, y2)
            pxp += xp
            pyp += yp
        elif type(i) == Arc:
            x, y = i()[0]
            x1, y1 = i()[1]
            x2, y2 = i()[2]
            d = i()[3]
            ba = i()[4]
            xp, yp = meshmaker.make_arc(x, y, d, x1, y1, x2, y2, ba)
            pxp += xp
            pyp += yp
        elif type(i) == Separator:
            profiles.append((copy(pxp), copy(pyp)))
            pxp.clear()
            pyp.clear()
        elif type(i) == CopyRotate:
            profiles.append((copy(pxp), copy(pyp)))
            pxp.clear()
            pyp.clear()
            pxp, pyp = meshmaker.rotate_profile_around_origin(profiles[-1][0], profiles[-1][1], i())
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

