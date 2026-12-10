import tkinter as tk
import tkinter.messagebox as msg
from functools import partial
from special import *
import designer
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QMainWindow, QPushButton, QWidget, QGridLayout, QApplication,\
QVBoxLayout, QLabel, QLineEdit, QComboBox, QMessageBox, QCheckBox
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
        button.pressed.connect(new_turbine)
        mainbox.addWidget(button, 0, 0)

        button2 = QPushButton()
        button2.setText('Designer')
        button2.pressed.connect(designer.init_designer)
        mainbox.addWidget(button2, 0, 1)

extoin_lookup = {}
for i in lookup.keys():
    extoin_lookup[lookup[i]['name']] = i

turbines = []

def newt_func(input_h: QLineEdit, input_d: QLineEdit, dropdown: QComboBox, nwindow: QWidget):
    global row, column
    try:
        h = float(input_h.text())
        d = float(input_d.text())
        kind = extoin_lookup[dropdown.currentText()]
        turbines.append(Turbine(h, d, kind))
        nwindow.close()
        new_button = QPushButton(window)
        new_button.setText(f'{dropdown.currentText()} - {len(turbines)}')
        new_button.pressed.connect(partial(turbine_data, len(turbines)-1))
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

    dropdown = QComboBox()
    l = list(extoin_lookup.keys())
    for i in range(len(extoin_lookup.keys())):
        dropdown.insertItem(i, l[i])
    nbox.addWidget(dropdown)

    create = QPushButton()
    create.setText('Create')
    create.pressed.connect(partial(newt_func, h_input, d_input, dropdown, nwindow))
    nbox.addWidget(create)
    nwindow.show()

def turbine_data(index: int):
    twindow = QWidget()
    box = QVBoxLayout()
    twindow.setLayout(box)
    twindow.setWindowTitle(f'Turbine no. {index+1}: VAWTSoftware')
    twindow.show()

    lookup[turbines[index].kind]['func'](turbines[index], box)

    model_button = QPushButton(twindow)
    model_button.setText('Generate 3D model') 
    model_button.pressed.connect(partial(make_3d_model, index))
    box.addWidget(model_button)

    specific_button = QPushButton(twindow) 
    specific_button.setText('Modify turbine specific parameters') 
    specific_button.pressed.connect(partial(tspec_params, index, twindow))
    box.addWidget(specific_button)

def make_3d_model(index: int):
    askwindow = tk.Toplevel()
    
    v = lookup[turbines[index].kind]['pre3d'](askwindow)

    ha_label = tk.Label(askwindow, text='Top rotation angle (deg):')
    ha_text = tk.Entry(askwindow)
    ha_text.insert(tk.END, '0')
    ha_label.pack()
    ha_text.pack()

    top_var = tk.IntVar(askwindow)
    top_check = tk.Checkbutton(askwindow, variable=top_var, onvalue=1, offvalue=0, text='Top support')
    top_check.pack()

    bottom_var = tk.IntVar(askwindow)
    bottom_check = tk.Checkbutton(askwindow, variable=bottom_var, onvalue=1, offvalue=0, text='Bottom support')
    bottom_check.pack()

    done_var = tk.IntVar(askwindow)
    done_check = tk.Checkbutton(askwindow, variable=done_var, onvalue=1, offvalue=0, text='Done')
    done_check.pack()

    while done_var.get() != 1 and askwindow.winfo_exists():
        askwindow.update()
    try:
        top = top_var.get() == 1
        bottom = bottom_var.get() == 1
        helicalization = float(ha_text.get())
    except:
        showerror('Error', 'Top rotation angle value is invalid.')
        raise Exception("Top rotation angle value is invalid.")

    filename = tkinter.filedialog.asksaveasfilename(initialdir = "/",
                                      title = "Save 3D model",
                                      filetypes = (('STL 3D model', '.stl'), ))
    if type(filename) != tuple and filename != '':
        lookup[turbines[index].kind]['func_3d'](turbines[index], top, bottom, helicalization, filename, v)
        askwindow.destroy()
    else:
        askwindow.destroy()
def tspec_params(index: int, twindow: QWidget):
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
        turbine_data(index)
    done_check.pressed.connect(done)

window = MainWindow()
window.show()
app.exec()