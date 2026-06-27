import meshmaker
from PIL import Image, ImageTk
import numpy as np
import tkinter as tk

class Point():
    def __init__(self, position):
        x = float(position.split(',')[0])
        y = float(position.split(',')[1])
        self.x = x
        self.y = y
        pass
    def __call__(self):
        return self.x, self.y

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

def run_cmd():
    cmd = cmd_in.get()
    parts = cmd.split(' ')
    match parts[0]:
        case 'point':
            if len(parts) == 2:
                elements.append(('p', Point(parts[1])))
                for x in range(0, 10):
                    for y in range(0, 10):
                        xc = min(mapp(elements[-1][1]()[0], 0, 1, 0, 500)+x, 499)
                        yc = min(mapp(elements[-1][1]()[1], 0, 1, 0, 500)+y, 499)
                        raw[xc][yc] = [0] * 3
    update()

def update():
    global image
    image = ImageTk.PhotoImage(Image.fromarray(raw))
    the_label.config(image=image)

def mapp(x, in_min, in_max, out_min, out_max):
    return int((x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min)