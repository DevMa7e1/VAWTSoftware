# VAWTSoftware
<img height="500" alt="image" src="https://github.com/user-attachments/assets/d6a71a44-dd39-48e9-a920-68d360156ce1" /><br>
A program that makes vertical axis wind turbines

## What is VAWTSoftware?
VAWTSoftware is a program that offers you a set of tools that ease the creation of vertical axis wind turbines. Specifically, this software is made for designing and generating 3D models of wind turbines while requiring less processing power than standard CAD software.

### >> Disclaimer <<
I (the creator of this program) am not an expert in vertical axis wind turbines or 3D modeling. This software might contain mistakes in certain technical areas. I built this mostly so that I could learn more about making wind turbines and 3D models. With this in mind, I still believe that one could find this program useful for making certain types of vertical axis wind turbines.

## Downloads
* [**Windows 10/11 (x86_64)**](https://github.com/DevMa7e1/VAWTSoftware/releases/download/v1.1.0/VAWTSoftware-Windows.zip)

* [**Linux x86_64**](https://github.com/DevMa7e1/VAWTSoftware/releases/download/v1.1.0/VAWTSoftware-Linux.zip)

* [**MacOS x86_64**](https://github.com/DevMa7e1/VAWTSoftware/releases/download/v1.1.0/VAWTSoftware-MacOS.app.zip)

## How do you run the binaries?
### Linux
After unzipping, you will need to open a terminal, go to the location of the binary, and run the command `chmod +x VAWTSoftware`. Afterwards, you can run the ELF binary through the terminal or by just double-clicking it.

Please note, it might take a little while for the main window to appear.

### Windows
After unzipping the archive which contains the Windows build, you're going to have to right click and open the properties of the executable file. In the properties window, click on the checkbox next to Unblock and hit Ok. Now, you can run the software by just double-clicking the exe.

Please note, it might take a little while for the main window to appear.

### MacOS
After unzipping the app file, you can run the software by right clicking on the app file, selecting Open, and clicking the Open button on the pop-up that appears. Afterwards, you should be able to open the app file by just double-clicking on it.

If the above instructions didn't seem to work for you, try these steps:
1. Open the System Settings.
2. Go to the Privacy & Security section. 
3. Scroll all the way down.
4. You should be able to see the message `"VAWTSoftware_MacOS" was blocked to protect your Mac.` and a button saying Open Anyway. Click the Open Anyway button.
5. Click the Open Anyway button on the pop-up that appears
6. Another pop-up asking for your password will appear. Enter your password and continue.

VAWTSoftware should now be running. Please note, it might take a little while for the main window to appear.

## What can you do with this software?
This program comes with two main tools: the turbine generator and the profile designer. Both leverage the custom MeshMaker engine for making 3D models and 2D profiles.

### 1. The Turbine Generator
This is the main function of the software. After creating a new turbine and specifying its parameters, you are able to view several automatically calculated values specific to your turbine, modify the technical parameters of the turbine, and generate the 3D model of the turbine.

By default, the turbine generator is only able to make standard variations of the two most common VAWT designs: the Savonius and Darrieus rotor. Though, thanks to the modularity of this software, new types could easily be added to the turbine generator in the future.

### 2. The Profile Designer
The profile designer allows you to use the capabilities of VAWTSoftware to make many other kinds of VAWT designs. This tool lets you replicate the 2D profile of most, if not all vertical axis wind turbines and then apply the 3D operations made available by the custom MeshMaker engine. It functions like a command line interface, all operations being done by inputting text commands into the program. This allows the designer to be usable even with limited computational resources.

## How to create your first VAWT using VAWTSoftware
When you first open VAWTSoftware, you're going to be met with a window that contains two buttons. To make a new wind turbine, click on the **Create new...** button.

You can input any values you like for the height, diameter and top rotation angle (as long as they're not too big) or you can use these example values:
| Name | Value |
|---------|----------|
| **Height (m)** | 1 |
| **Diameter (m)** | 0.5 |
| **Top rotation angle (deg)** | 0 |
| Turbine type | Savonius |

After pressing the **Create** button, you will be able to open the page of the turbine by clicking the **Savonius - 1** button that has appeared in the main window.

Congratulations! You have created your first VAWT wind turbine. 

If you would like to generate the 3D model of the turbine, just press the **Generate 3D model** button and use the default values.

If you would like to generate a 2D render of the turbine, just press the **Render 2D image** button and use the default values.

# Designer reference
| Command | Arguments | Description | Example |
|--------------|----------------|----------------|-------------|
| point | **name**, **position** | Creates a point. | point A (.2,.3)
| line | **position1**, **position2** | Creates a line. | line (.4,.4) (.5,.6)
| arc | **center position**, **diameter**, **position1**,<br> **position2**, **big arc/small arc (yes/no)** | Creates an arc. | arc (.1,0) .2 (0,0) (.1,.1) no |
| sep | *no arguments* | Add a separator between the elements added before the command and the elements that will be added after the command. Without a separator, there would be a line linking the two parts. | sep |
| copy-rotate | **angle** | Copy the elements until the last separator, add a separator, then paste the elements and rotate them by **angle** degrees from the perspective of the origin. | copy-rotate 90 |
| cut-at-circle | **diameter** | Make a circular cut-out of the profile, leaving intact only the elements and parts of elements that fall inside of the circle with the center in the origin and a diameter of length **diameter**. | cut-at-circle 1 |
| rotate | **angle** | Rotate all elements after the last separator by **angle** degrees from the perspective of the origin. | rotate 45 |
| rotate-point | **name**, **angle** | Rotates point **name** by **angle** degrees. | rotate-point 30 |
| move | **distance** | Moves all elements since last separator by **distance**. Note, the distance has to be formatted as a position. | move (.1,.2) |
| move-point | **name**, **distance** | Moves point **name** by **distance**. Note, the distance has to be formatted as a position. | move-point A (-.1,.2) |
| undo | *no arguments* | Undoes the last command. (CTRL+Z but with more keys presses) | undo |

## Designer - How are positions formatted and how do you use points?

### 1. Using numerical coordonates
The Designer accepts 2D numerical coordonates that are in the range of -1 <= X, Y <= 1 as the plane only stretches from (-1,-1) to (1,1). Because of the command system, you **CANNOT** put spaces between the numbers and the comma inside of the parentheses. As an example, if you have the coordonates -0.1 on the X axis and 0.3 on the Y axis, the correct way to input the coordonates as an argument is (-0.1,0.3).
### 2. Referencing points
The Designer can use a point as a position when passed as an argument. To pass a point as a position, you have to add a dot in front of its name. For example, if I have a point A at (0,0.5), I could use it to make a line like this: `line .A (0,0)` 

That command would make a line from (0,0.5) to (0,0).

# How to make the executable
## Linux
1. Install all necessary tools
    
    Debian and Debian-based distros:
    * `sudo apt install git python3-full`

    Arch Linux and Arch-based distros:
    * `sudo pacman -S git python`
2. `git clone https://github.com/DevMa7e1/VAWTSoftware.git`
3. `cd VAWTSoftware`
4. `python3 -m venv venv`
5. `source venv/bin/activate` (modify for your shell)
6. `pip install -r requirements.txt`
7. `pip install pyinstaller`
8. `python3 -m PyInstaller -F -n VAWTSoftware main.py`

The resulting executable can be found in the **dist** folder.

## Windows
1. Install the latest version of Python
2. [Download the source code of VAWTSoftware](https://github.com/DevMa7e1/VAWTSoftware/archive/refs/heads/main.zip)
3. Unzip it and go into the created folder
4. Open a new CMD window
5. Copy the path of the previously opened folder and run the command `cd *your path here*`
6. Run the command `python -m venv venv`
7. Run the command `venv\Scripts\activate`
8. Run the command `pip install -r requirements.txt`
9. Run the command `pip install pyinstaller`
10. Run the command `pyinstaller -F -n VAWTSoftware --noconsole main.py`

The resulting executable can be found in the **dist** folder.

## MacOS
1. [Install Homebrew](https://brew.sh/)
2. Open a terminal window
3. Run the command `brew install git python3 python-tk`
4. Run `git clone https://github.com/DevMa7e1/VAWTSoftware.git`
5. Run `cd VAWTSoftware`
6. Run `python3 -m venv venv`
7. Run `source venv/bin/activate`
8. Run `pip install -r requirements.txt`
9. Run `pip install pyinstaller`
10. Run `python3 -m PyInstaller -F -n VAWTSoftware main.py --noconsole`

The resulting executable can be found in the **dist** folder.