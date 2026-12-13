import formulas
import meshmaker
from copy import copy
from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QLineEdit, QMessageBox, QFileDialog
from PyQt6.QtCore import Qt
import simple_render

class Turbine:
    def __init__(self, h: float, d: float, kind: str) -> None:
        self.h = h
        self.d = d
        self.kind = kind
        self.Cp = lookup[self.kind]['Cp']
        self.specific = {}
    def power_output(self, v: float):
        return (formulas.power_output(self.h, self.d, v, self.Cp[0]), formulas.power_output(self.h, self.d, v, self.Cp[1]))

class Airfoil:
    def __init__(self, filename: str):
        f = open(filename)
        r = f.read().split('\n')[1:]
        f.close()
        xp, yp = [], []
        for line in r:
            p = line.removeprefix('  ').split(' ')
            x, y = -100, -100
            for i in p:
                if i != '':
                    if x == -100:
                        x = float(i)
                    else:
                        y = float(i)
            if x != -100 and y != -100:
                xp.append(x)
                yp.append(y)
        xp.append(xp[0])
        yp.append(yp[0])
        self.points = (xp, yp)
    def __call__(self):
        return self.points

def regular_savonius_display(turbine: Turbine, box: QVBoxLayout):
    l = QLabel()
    l.setText(f'Height: {turbine.h} m')
    box.addWidget(l, alignment=Qt.AlignmentFlag.AlignLeft)
    l = QLabel()
    l.setText(f'Diameter: {turbine.d} m')
    box.addWidget(l, alignment=Qt.AlignmentFlag.AlignLeft)
    l = QLabel()
    l.setText(f'Power coefficient: {turbine.Cp[0]} - {turbine.Cp[1]}')
    box.addWidget(l, alignment=Qt.AlignmentFlag.AlignLeft)
    l = QLabel()
    l.setText(f'Estimated power output @ 12 m/s: {round(turbine.power_output(12)[0], 2)}W - {round(turbine.power_output(12)[1], 2)}W')
    box.addWidget(l, alignment=Qt.AlignmentFlag.AlignLeft)

    if 'beta' not in turbine.specific.keys():
        turbine.specific['beta'] = 0.24
    
    d = turbine.d / (2 - turbine.specific['beta'])
    e = 2 * d - turbine.d

    l = QLabel()
    l.setText(f'\nd - Vane diameter (m): {round(d, 4)}')
    box.addWidget(l, alignment=Qt.AlignmentFlag.AlignLeft)
    l = QLabel()
    l.setText(f'e - Vane spacing (m): {round(e, 4)}')
    box.addWidget(l, alignment=Qt.AlignmentFlag.AlignLeft)

def regular_savonius_pre3d(box: QVBoxLayout):
    wl_label = QLabel()
    wl_label.setText('Wall thickness (m):')
    box.addWidget(wl_label)
    wl_text = QLineEdit()
    box.addWidget(wl_text)
    return wl_text

def regular_savonius_model(turbine: Turbine, top, bottom, helicalization, filename, var: QLineEdit, parent: QWidget, resolution: float):
    d = turbine.d / (2 - turbine.specific['beta'])
    e = 2 * d - turbine.d
    meshes = []
    try:
        thickness = float(var.text())
    except:
        QMessageBox.critical(parent, 'Error', "Thickness value invalid.")
        raise Exception("Thickness value invalid.")
    meshmaker.lower_resolution(resolution)
    reduce = False
    if helicalization != 0 and turbine.h >= 10:
        reduce = QMessageBox.question(parent, 'Performance degradation', 'Creating a twisted turbine of the size requested takes a really long amount of time \
with standard precision. Do you want to reduce the precision of the twist along the heigth of \
the turbine? Clicking yes will substantially reduce the compute time but will also create precision errors that can affect the \
performance of the turbine.', QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.Yes)
    if helicalization == 0:
        x1, y1 = meshmaker.make_arc(-(d / 2 - e / 2), 0, d, -d + e / 2, 0, e / 2, 0)
        x2, y2 = meshmaker.make_arc(-(d / 2 - e / 2), 0, d + thickness*2, -d + e / 2 - thickness, 0, e / 2 + thickness, 0)
        xp, yp = meshmaker.stitch(x1, y1, x2, y2)
        meshes.append(meshmaker.fill(xp, yp, 0))
        meshes.append(meshmaker.fill(xp, yp, turbine.h))
        meshes.append(meshmaker.extrude(xp, yp, 0, turbine.h))
        x1, y1 = meshmaker.make_arc(d / 2 - e / 2, 0, d, d - e / 2, 0, -e / 2, 0, inside=True)
        x2, y2 = meshmaker.make_arc(d / 2 - e / 2, 0, d + thickness * 2, d - e / 2 + thickness, 0, -e / 2 - thickness, 0)
        xp, yp = meshmaker.stitch(x1, y1, x2, y2)
        meshes.append(meshmaker.fill(xp, yp, 0))
        meshes.append(meshmaker.fill(xp, yp, turbine.h))
        meshes.append(meshmaker.extrude(xp, yp, 0, turbine.h))

        meshmaker.lower_resolution(4)
        im = []
        for angle in range(0, 360, 15):
            x1, y1 = meshmaker.make_arc(-(d / 2 - e / 2), 0, d, -d + e / 2, 0, e / 2, 0)
            x2, y2 = meshmaker.make_arc(-(d / 2 - e / 2), 0, d + thickness*2, -d + e / 2 - thickness, 0, e / 2 + thickness, 0)
            xp, yp = meshmaker.stitch(x1, y1, x2, y2)
            xp, yp = meshmaker.rotate_profile_around_origin(xp, yp, angle)
            p1 = simple_render.convert_to_points(xp, yp, turbine.d)

            x1, y1 = meshmaker.make_arc(d / 2 - e / 2, 0, d, d - e / 2, 0, -e / 2, 0, inside=True)
            x2, y2 = meshmaker.make_arc(d / 2 - e / 2, 0, d + thickness * 2, d - e / 2 + thickness, 0, -e / 2 - thickness, 0)
            xp, yp = meshmaker.stitch(x1, y1, x2, y2)
            xp, yp = meshmaker.rotate_profile_around_origin(xp, yp, angle)
            p2 = simple_render.convert_to_points(xp, yp, turbine.d)
            img = simple_render.render_extrude([p1, p2], turbine.d * 2, [2, 3])
            im.append(img)
        meshmaker.lower_resolution(1)
    else:
        x1, y1 = meshmaker.make_arc(-(d / 2 - e / 2), 0, d, -d + e / 2, 0, e / 2, 0)
        x2, y2 = meshmaker.make_arc(-(d / 2 - e / 2), 0, d + thickness*2, -d + e / 2 - thickness, 0, e / 2 + thickness, 0)
        xp, yp = meshmaker.stitch(x1, y1, x2, y2)
        meshes.append(meshmaker.fill(xp, yp, 0))
        meshes.append(meshmaker.fill(*meshmaker.rotate_profile_around_origin(xp, yp, helicalization), turbine.h))
        if reduce == QMessageBox.StandardButton.Yes: meshmaker.lower_resolution_extreme(resolution)
        meshes.append(meshmaker.helix_extrude(xp, yp, helicalization, turbine.h))
        meshmaker.lower_resolution(resolution)
        x1, y1 = meshmaker.make_arc(d / 2 - e / 2, 0, d, d - e / 2, 0, -e / 2, 0)
        x2, y2 = meshmaker.make_arc(d / 2 - e / 2, 0, d + thickness * 2, d - e / 2 + thickness, 0, -e / 2 - thickness, 0)
        xp, yp = meshmaker.stitch(x1, y1, x2, y2)
        meshes.append(meshmaker.fill(xp, yp, 0))
        meshes.append(meshmaker.fill(*meshmaker.rotate_profile_around_origin(xp, yp, helicalization), turbine.h))
        if reduce == QMessageBox.StandardButton.Yes: meshmaker.lower_resolution_extreme(resolution)
        meshes.append(meshmaker.helix_extrude(xp, yp, helicalization, turbine.h))
        meshmaker.lower_resolution(4)
        im = []
        res = 25
        f = 250 / res
        for i in range(res):
            angle = 360 - helicalization/(res-1) * i
            x1, y1 = meshmaker.make_arc(-(d / 2 - e / 2), 0, d, -d + e / 2, 0, e / 2, 0)
            x2, y2 = meshmaker.make_arc(-(d / 2 - e / 2), 0, d + thickness*2, -d + e / 2 - thickness, 0, e / 2 + thickness, 0)
            xp, yp = meshmaker.stitch(x1, y1, x2, y2)
            xp, yp = meshmaker.rotate_profile_around_origin(xp, yp, angle)
            p = [simple_render.convert_to_points(xp, yp, turbine.d)]
            x1, y1 = meshmaker.make_arc(d / 2 - e / 2, 0, d, d - e / 2, 0, -e / 2, 0)
            x2, y2 = meshmaker.make_arc(d / 2 - e / 2, 0, d + thickness * 2, d - e / 2 + thickness, 0, -e / 2 - thickness, 0)
            xp, yp = meshmaker.stitch(x1, y1, x2, y2)
            xp, yp = meshmaker.rotate_profile_around_origin(xp, yp, angle)
            p.append(simple_render.convert_to_points(xp, yp, turbine.d))
            im.append(simple_render.render_partial(p, turbine.d * 2, [2, 3], (round(i*f), round((i+1)*f)) ))
        fimg = im[0]
        for i, img in enumerate(im):
            fimg.alpha_composite(img)

        meshmaker.lower_resolution(resolution)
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
    meshmaker.raise_resolution(1)

def regular_savonius_spec(box: QVBoxLayout, turbine: Turbine):
    entries = []
    l = QLabel()
    l.setText("Beta (0.0 - 1.0):")
    box.addWidget(l, alignment=Qt.AlignmentFlag.AlignLeft)
    d = QLineEdit()
    box.addWidget(d)
    entries.append((d, 'beta'))
    d.insert(str(turbine.specific['beta']))
    return entries

def darrieus_spec(box: QVBoxLayout, turbine: Turbine):
    entries = []
    l = QLabel()
    l.setText("Blade pitch (deg):")
    box.addWidget(l, alignment=Qt.AlignmentFlag.AlignLeft)
    d = QLineEdit()
    box.addWidget(d)
    entries.append((d, 'pitch'))
    d.insert(str(turbine.specific['pitch']))
    return entries

def darrieus_display(turbine: Turbine, box: QVBoxLayout):
    l = QLabel()
    l.setText(f'Height: {turbine.h} m')
    box.addWidget(l, alignment=Qt.AlignmentFlag.AlignLeft)
    l = QLabel()
    l.setText(f'Diameter: {turbine.d} m')
    box.addWidget(l, alignment=Qt.AlignmentFlag.AlignLeft)
    l = QLabel()
    l.setText(f'Power coefficient: {turbine.Cp[0]} - {turbine.Cp[1]}')
    box.addWidget(l, alignment=Qt.AlignmentFlag.AlignLeft)
    l = QLabel()
    l.setText(f'Estimated power output @ 12 m/s: {round(turbine.power_output(12)[0], 2)}W - {round(turbine.power_output(12)[1], 2)}W')
    box.addWidget(l, alignment=Qt.AlignmentFlag.AlignLeft)

    if 'pitch' not in turbine.specific.keys():
            turbine.specific['pitch'] = 9

def darrieus_pre3d(box: QVBoxLayout):
    l = QLabel()
    l.setText('You are going to be asked for\nthe airfoil Selig .dat file in the next step.')
    box.addWidget(l)
    ch_label = QLabel()
    ch_label.setText('Chord length (m):')
    box.addWidget(ch_label)
    ch_text = QLineEdit()
    box.addWidget(ch_text)
    no_label = QLabel()
    no_label.setText('Number of blades')
    box.addWidget(no_label)
    no_text = QLineEdit()
    box.addWidget(no_text)
    return ch_text, no_text

def darrieus_model(turbine: Turbine, top, bottom, helicalization, filename, var: list[QLineEdit], parent: QWidget, resolution: float):
    filename2 = QFileDialog.getOpenFileName(parent, "Select airfoil date file", filter='Selig data file (*.dat)')[0]
    if filename2 != '':
        xp, yp = Airfoil(filename2)()
        scale = 1
        no = 2
        try:
            scale = float(var[0].text())
            no = int(var[1].text())
        except:
            QMessageBox.critical(parent, 'Error', 'Chord length or number of blades invalid.')
            raise Exception('Chord length or number of blades invalid.')
        meshmaker.lower_resolution(resolution)
        reduce = False
        if helicalization != 0 and turbine.h >= 10:
                reduce = QMessageBox.question(parent, 'Performance degradation', 'Creating a twisted turbine of the size requested takes a really long amount of time \
with standard precision. Do you want to reduce the precision of the twist along the heigth of \
the turbine? Clicking yes will substantially reduce the compute time but will also create precision errors that can affect the \
performance of the turbine.', QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.Yes) == QMessageBox.StandardButton.Yes
        for i in range(len(xp)):
            xp[i] -= .5
            xp[i] *= scale
            yp[i] *= scale
        xp, yp = meshmaker.rotate_profile_around_origin(xp, yp, turbine.specific['pitch'])
        smallest, biggest = scale+10, -scale-10
        smol, big = (0,0), (0,0)
        biggestY, smallestY = -scale-10, scale+10
        bigy, smay = (0,0), (0,0)
        for i in range(len(xp)):
            if xp[i] > biggest:
                biggest = xp[i]
                big = (xp[i], yp[i])
            if xp[i] < smallest:
                smallest = xp[i]
                smol = (xp[i], yp[i])
            if yp[i] > biggestY:
                biggestY = yp[i]
                bigy = (xp[i], yp[i])
            if yp[i] < smallestY:
                smallestY = yp[i]
                smay = (xp[i], yp[i])
        r = turbine.d / 2
        for i in range(len(yp)):
            yp[i] += r
        extra = []
        for i in range(1, no):
            extra.append(meshmaker.rotate_profile_around_origin(copy(xp), copy(yp), (360/no) * i))
        triangles = []
        if helicalization == 0:
            triangles += meshmaker.fill(xp, yp, 0)
            triangles += meshmaker.fill(xp, yp, turbine.h)
            triangles += meshmaker.extrude(xp, yp, 0, turbine.h)
            for i in extra:
                xp2, yp2 = i
                triangles += meshmaker.fill(xp2, yp2, 0)
                triangles += meshmaker.fill(xp2, yp2, turbine.h)
                triangles += meshmaker.extrude(xp2, yp2, 0, turbine.h)

            for angle in range(0, 360, 15):
                parts = []
                color = [1]
                c = 0
                parts.append(simple_render.convert_to_points(*meshmaker.rotate_profile_around_origin(xp, yp, angle), turbine.d))
                for i in extra:
                    xp2, yp2 = i
                    c = (c + 1) % 3
                    color.append(c+1)
                    parts.append(simple_render.convert_to_points(*meshmaker.rotate_profile_around_origin(xp2, yp2, angle), turbine.d))
                img = simple_render.render_extrude(parts, turbine.d * 2, color)
                img.save(f'test{str(angle//15).zfill(2)}.png')
            if bottom:
                xp, yp = [], []
                rt = meshmaker.rotate_point
                for i in range(no):
                    xpt, ypt = meshmaker.make_line(*rt(big[0], r+bigy[1], i * 360 / no), *rt(smol[0], r+bigy[1], i * 360/no))
                    xp += xpt
                    yp += ypt
                    xpt, ypt = meshmaker.make_line(*rt(smol[0], r+bigy[1], i*360/no), *rt(big[0], r+bigy[1], (i+1)*360/no))
                    xp += xpt
                    yp += ypt
                triangles += meshmaker.fill(xp, yp, -turbine.h/100)
                triangles += meshmaker.extrude(xp, yp, -turbine.h/100, turbine.h/100)
                triangles += meshmaker.fill(xp, yp, 0)
            if top:
                xp, yp = [], []
                rt = meshmaker.rotate_point
                for i in range(no):
                    xpt, ypt = meshmaker.make_line(*rt(big[0], r+bigy[1], i * 360 / no), *rt(smol[0], r+bigy[1], i * 360/no))
                    xp += xpt
                    yp += ypt
                    xpt, ypt = meshmaker.make_line(*rt(smol[0], r+bigy[1], i*360/no), *rt(big[0], r+bigy[1], (i+1)*360/no))
                    xp += xpt
                    yp += ypt
                triangles += meshmaker.fill(xp, yp, turbine.h)
                triangles += meshmaker.extrude(xp, yp, turbine.h, turbine.h/100)
                triangles += meshmaker.fill(xp, yp, turbine.h/100*101)
        else:
            triangles += meshmaker.fill(xp, yp, 0)
            triangles += meshmaker.fill(*meshmaker.rotate_profile_around_origin(xp, yp, helicalization), turbine.h)
            for i in extra:
                xp2, yp2 = i
                triangles += meshmaker.fill(xp2, yp2, 0)
                triangles += meshmaker.fill(*meshmaker.rotate_profile_around_origin(xp2, yp2, helicalization), turbine.h)
                if reduce: meshmaker.lower_resolution_extreme(resolution)
                triangles += meshmaker.helix_extrude(xp2, yp2, helicalization, turbine.h)
                meshmaker.lower_resolution(resolution)
            if reduce: meshmaker.lower_resolution_extreme(resolution)
            triangles += meshmaker.helix_extrude(xp, yp, helicalization, turbine.h)
            meshmaker.lower_resolution(resolution)
            if bottom:
                xp, yp = [], []
                rt = meshmaker.rotate_point
                for i in range(no):
                    xpt, ypt = meshmaker.make_line(*rt(big[0], r+bigy[1], i * 360 / no), *rt(smol[0], r+bigy[1], i * 360/no))
                    xp += xpt
                    yp += ypt
                    xpt, ypt = meshmaker.make_line(*rt(smol[0], r+bigy[1], i*360/no), *rt(big[0], r+bigy[1], (i+1)*360/no))
                    xp += xpt
                    yp += ypt
                triangles += meshmaker.fill(xp, yp, -turbine.h/100)
                triangles += meshmaker.extrude(xp, yp, -turbine.h/100, turbine.h/100)
                triangles += meshmaker.fill(xp, yp, 0)
            if top:
                xp, yp = [], []
                rt = meshmaker.rotate_point
                for i in range(no):
                    xpt, ypt = meshmaker.make_line(*rt(big[0], r+bigy[1], i * 360 / no), *rt(smol[0], r+bigy[1], i * 360/no))
                    xp += xpt
                    yp += ypt
                    xpt, ypt = meshmaker.make_line(*rt(smol[0], r+bigy[1], i*360/no), *rt(big[0], r+bigy[1], (i+1)*360/no))
                    xp += xpt
                    yp += ypt
                xp, yp = meshmaker.rotate_profile_around_origin(xp, yp, helicalization)
                triangles += meshmaker.fill(xp, yp, turbine.h)
                triangles += meshmaker.extrude(xp, yp, turbine.h, turbine.h/100)
                triangles += meshmaker.fill(xp, yp, turbine.h/100*101)
        meshmaker.export_mesh(filename, meshmaker.convert_to_mesh(triangles))
        meshmaker.raise_resolution(1)

lookup = {'regular_savonius': {'name': 'Savonius', 'Cp': (0.15, 0.25), 'func': regular_savonius_display, 'func_3d': regular_savonius_model, 'spec': regular_savonius_spec, 'pre3d': regular_savonius_pre3d},
         'darrieus': {'name': 'Darrieus', 'Cp': (0.3, 0.4), 'func': darrieus_display, 'func_3d': darrieus_model, 'spec': darrieus_spec, 'pre3d': darrieus_pre3d}}