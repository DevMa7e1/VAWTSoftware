from functools import partial
from special import *
import designer
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QMainWindow, QPushButton, QWidget, QGridLayout, QApplication,\
QVBoxLayout, QLabel, QLineEdit, QComboBox, QMessageBox, QCheckBox, QFileDialog, QHBoxLayout
import sys

app = QApplication(sys.argv)

class MainWindow(QMainWindow):
    def __init__(self, /, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle('VAWTSoftware')

        maincontainer = QWidget()
        mainbox = QGridLayout()
        self.mainbox = mainbox
        self.setCentralWidget(maincontainer)
        maincontainer.setLayout(mainbox)

        button = QPushButton()
        button.setText('Create new...')
        button.clicked.connect(new_turbine)
        mainbox.addWidget(button, 0, 0)

        button2 = QPushButton()
        button2.setText('Designer')
        button2.clicked.connect(designer.init_designer)
        mainbox.addWidget(button2, 0, 1)

extoin_lookup = {}
for i in lookup.keys():
    extoin_lookup[lookup[i]['name']] = i

turbines = []

def new_turbine_func(input_h: QLineEdit, input_d: QLineEdit, input_r: QLineEdit, dropdown: QComboBox, nwindow: QWidget):
    global row, column
    try:
        h = float(input_h.text())
        d = float(input_d.text())
        r = float(input_r.text())
        kind = extoin_lookup[dropdown.currentText()]
        n_turbine = Turbine(h, d, r, kind)
        fakecontainer = QWidget()
        fakebox = QVBoxLayout()
        fakecontainer.setLayout(fakebox)
        lookup[kind]['func'](n_turbine, fakebox)
        fakecontainer.deleteLater()
        n_turbine.preview = lookup[kind]['pre'](n_turbine)
        turbines.append(n_turbine)
        nwindow.close()
        new_button = QPushButton(window)
        new_button.setText(f'{dropdown.currentText()} - {len(turbines)}')
        new_button.clicked.connect(partial(turbine_data, len(turbines)-1))
        window.mainbox.addWidget(new_button, row, column)
        column += 1
        if column >= 3:
            row += 1
            column = 0

    except:
        QMessageBox.critical(nwindow, 'Error', 'Make sure that all inputs have valid values.\nDid you format a number wrong?')

row, column = 2, 0

def new_turbine():
    nwindow = QWidget()
    nbox = QVBoxLayout()
    nwindow.setLayout(nbox)
    nwindow.setWindowTitle('Create a new turbine')

    label1 = QLabel(nwindow)
    label1.setText('Height (m)')
    nbox.addWidget(label1)
    h_input = QLineEdit(nwindow)
    nbox.addWidget(h_input)

    label2 = QLabel(nwindow)
    label2.setText('Diameter (m)')
    nbox.addWidget(label2)

    d_input = QLineEdit(nwindow)
    nbox.addWidget(d_input)

    label3 = QLabel(nwindow)
    label3.setText('Top rotation angle (deg)')
    nbox.addWidget(label3)

    r_input = QLineEdit()
    r_input.insert('0')
    nbox.addWidget(r_input)

    dropdown = QComboBox()
    l = list(extoin_lookup.keys())
    for i in range(len(extoin_lookup.keys())):
        dropdown.insertItem(i, l[i])
    nbox.addWidget(dropdown)

    create = QPushButton()
    create.setText('Create')
    create.clicked.connect(partial(new_turbine_func, h_input, d_input, r_input, dropdown, nwindow))
    nbox.addWidget(create)
    nwindow.show()

def turbine_data(index: int):
    twindow = QWidget()
    box = QVBoxLayout()
    big_box = QHBoxLayout()
    big_container = QWidget()
    big_container.setLayout(box)
    twindow.setLayout(big_box)
    twindow.setWindowTitle(f'Turbine no. {index+1}: VAWTSoftware')
    twindow.show()

    t_image = QLabel()
    big_box.addWidget(t_image)

    lookup[turbines[index].kind]['func'](turbines[index], box)

    t_image.setPixmap(turbines[index].preview.toqpixmap())

    model_button = QPushButton(twindow)
    model_button.setText('Generate 3D model') 
    model_button.clicked.connect(partial(make_3d_model, index))
    box.addWidget(model_button)

    specific_button = QPushButton(twindow) 
    specific_button.setText('Modify turbine specific parameters') 
    specific_button.clicked.connect(partial(turbine_specific_params, index, twindow))
    box.addWidget(specific_button)

    render_button = QPushButton(twindow) 
    render_button.setText('Render 2D image') 
    render_button.clicked.connect(partial(render_turbine, index))
    box.addWidget(render_button)

    big_box.addWidget(big_container)

def make_3d_model(index: int):
    askwindow = QWidget()
    askwindow.setWindowTitle('VAWTSoftware')
    box = QVBoxLayout()
    askwindow.setLayout(box)
    askwindow.show()
    
    v = lookup[turbines[index].kind]['pre3d'](box)

    p_label = QLabel(askwindow)
    p_label.setText('Precision (0.1 - 100)')
    box.addWidget(p_label)
    p_text = QLineEdit()
    p_text.insert('1')
    box.addWidget(p_text)

    top_check = QCheckBox(askwindow)
    top_check.setText('Top support')
    box.addWidget(top_check)

    bottom_check = QCheckBox(askwindow)
    bottom_check.setText('Bottom support')
    box.addWidget(bottom_check)

    proceed_btn = QPushButton(askwindow)
    proceed_btn.setText('Proceed')
    box.addWidget(proceed_btn)

    def proceed():
        try:
            top = top_check.isChecked()
            bottom = bottom_check.isChecked()
            precision = 1 / max(1, min(100, float(p_text.text())))
            filename = QFileDialog().getSaveFileName(askwindow, "Save 3D model", filter='STL 3D model (*.stl)')[0]
            if filename != '':
                if filename[-4:] != '.stl':
                    filename += '.stl'
                lookup[turbines[index].kind]['func_3d'](turbines[index], top, bottom, filename, v, askwindow, precision)
                askwindow.destroy()
            else:
                askwindow.destroy()
        except:
            QMessageBox.critical(askwindow, 'Error', 'Top rotation angle value is invalid.')

    proceed_btn.clicked.connect(proceed)
def turbine_specific_params(index: int, twindow: QWidget):
    swindow = QWidget()
    box = QVBoxLayout()
    swindow.setLayout(box)
    swindow.setWindowTitle(f'Turbine no. {index+1} parameters')
    swindow.show()
    entries = lookup[turbines[index].kind]['spec'](box, turbines[index])

    done_check = QPushButton(swindow)
    done_check.setText('Done')
    box.addWidget(done_check)

    def done():
        try:
            for entry in entries:
                turbines[index].specific[entry[1]] = float(entry[0].text())
        except Exception:
            QMessageBox.critical(swindow, 'Error', 'Values entered are invalid.')
        swindow.destroy()
        twindow.destroy()
        turbines[index].preview = lookup[turbines[index].kind]['pre'](turbines[index])
        turbine_data(index)
    done_check.clicked.connect(done)

def render_turbine(index: int):
    rwindow = QWidget()
    box = QVBoxLayout()
    rwindow.setLayout(box)
    rwindow.setWindowTitle('Render turbine')

    l = QLabel()
    l.setText('Image height (px)')
    box.addWidget(l)
    r = QLineEdit()
    r.insert('500')
    box.addWidget(r)

    l = QLabel()
    l.setText('Precision (0.1 - 100)')
    box.addWidget(l)
    p = QLineEdit()
    p.insert('1')
    box.addWidget(p)

    render_btn = QPushButton()
    render_btn.setText('Render')
    box.addWidget(render_btn)

    def render():
        try:
            res = max(1, int(r.text()))
            prec = max(0.1, min(100, float(p.text())))
            profiles = lookup[turbines[index].kind]['2d'](turbines[index], prec)
            helicalization = turbines[index].r
            filename = QFileDialog.getSaveFileName(None, "Save 2D image render", filter='PNG 2D image file (*.png)')[0]
            if filename != '':
                if helicalization == 0:
                    img = turbine_render.render_custom(turbines[index], profiles, res)
                else:
                    img = turbine_render.render_helical_custom(turbines[index], profiles, helicalization, res)
                if not filename.endswith('.png'):
                    filename += '.png'
                img.save(filename)
            QMessageBox.information(rwindow, 'Finished', '2D image render finished.')
        except:
            QMessageBox.critical(rwindow, 'Error', 'Values are invalid.')

    render_btn.clicked.connect(render)
    rwindow.show()

window = MainWindow()
window.show()
app.exec()