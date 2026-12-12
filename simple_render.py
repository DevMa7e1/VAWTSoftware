from PIL import Image, ImageDraw
import math

def easeIn(x: float):
    return x ** 4

def render_extrude(profiles: list[list[tuple[float, float]]], w, c: list[int]):
    image = Image.new('RGBA', (250, 250), (0, 0, 0, 0))
    layers = [[]] * 250
    draw = ImageDraw.ImageDraw(image)
    max_y = 0
    min_y = profiles[0][0][1]
    for profile in profiles:
        for i in profile:
            if i[1] > max_y:
                max_y = i[1]
            if i[1] < min_y:
                min_y = i[1]
    max_y -= min_y

    for i, profile in enumerate(profiles):
        last = None
        for point in profile:
            if last == None:
                last = point
            else:
                factor = 1 - ((point[1] - min_y) / max_y)
                if c[i] == 1:
                    color = (55+round(easeIn(factor) * 200), 0, 0, 255)
                elif c[i] == 2:
                    color = (0, 55+round(easeIn(factor) * 200), 0, 255)
                elif c[i] == 3:
                    color = (0, 0, 55+round(easeIn(factor) * 200), 255)
                else:
                    color = (round(factor * 255), 0, 0, 255)
                x1 = round(point[0] / w * 250)
                x2 = round(last[0] / w * 250)
                if x1 < x2:
                    x2, x1 = x1, x2
                layers[249-math.floor(factor * 249)].append([x1, x2, color])
                last = point
    for layer in layers:
        if len(layer) > 0:
            for rect in layer:
                draw.rectangle(((rect[1], 0), (rect[0], 250)), fill=rect[2])
    return image

def convert_to_points(xp: list[float], yp: list[float], diameter: float):
    points = []
    for i in range(len(xp)):
        points.append((xp[i] + diameter, yp[i] + diameter))
    return points