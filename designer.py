from PIL import Image, ImageTk
import numpy as np
import tkinter as tk
import math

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
    update()

def draw_point(point: Point):
    global raw
    for x in range(0, 10):
        for y in range(0, 10):
            xc = min(mapp(point()[0], 0, 1, 0, 500)+x, 499)
            yc = min(mapp(point()[1], 0, 1, 0, 500)+y, 499)
            raw[xc][yc] = [0] * 3

def draw_line(line: Line):
    smallestX = min(line()[0][0], line()[1][0])
    biggestX = max(line()[0][0], line()[1][0])
    smallestY = min(line()[0][1], line()[1][1])
    biggestY = max(line()[0][1], line()[1][1])
    if biggestX - smallestX > biggestY - smallestY:
        for xinc in np.arange(smallestX, biggestX, 1/500):
            x = smallestX + xinc
            fraction = xinc / (biggestX - smallestX)
            y = sweep(smallestY, biggestY, fraction)
            xc = mapp(x, 0, 1, 0, 500)
            yc = mapp(y, 0, 1, 0, 500)
            raw[xc][yc] = [0] * 3
    else:
        for yinc in np.arange(smallestY, biggestY, 1/500):
            fraction = yinc / (biggestY - smallestY)
            x = sweep(smallestX, biggestY, fraction)
            y = smallestY + yinc
            xc = mapp(x, 0, 1, 0, 500)
            yc = mapp(y, 0, 1, 0, 500)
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
    if angle_start == angle_points and angle_points == 0:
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
        xpd = mapp(xp[i], 0, 1, 0, 500)
        ypd = mapp(yp[i], 0, 1, 0, 500)
        raw[xpd][ypd] = [0] * 3

def update():
    global image
    image = ImageTk.PhotoImage(Image.fromarray(raw))
    the_label.config(image=image)

def mapp(x, in_min, in_max, out_min, out_max):
    return int((x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min)

def sweep(start, end, fraction):
    return (end - start) * fraction + start