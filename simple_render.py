from PIL import Image, ImageDraw
import math

def render_extrude(profiles: list[list[tuple[float, float]]], w, c: list[int]):
    image = Image.new('RGBA', (250, 250), (0, 0, 0, 0))
    layers = []
    for _ in range(256):
        layers.append([])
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
                x1 = round(point[0] / w * 250)
                x2 = round(last[0] / w * 250)
                if x1 < x2:
                    x2, x1 = x1, x2
                layers[math.floor(factor * 255)].append([x1, x2, c[i]])
                last = point
    for i, layer in enumerate(layers):
        if len(layer) > 0:
            for rect in layer:
                color = [0, 0, 0, 255]
                color[rect[2]-1] = i
                color = tuple(color)
                draw.rectangle(((rect[1], 0), (rect[0], 250)), fill=color)
    return image

def render_partial(profiles: list[list[tuple[float, float]]], w, c: list[int], h: tuple[int, int]):
    image = Image.new('RGBA', (250, 250), (0, 0, 0, 0))
    layers = []
    for _ in range(256):
        layers.append([])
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
                x1 = round(point[0] / w * 250)
                x2 = round(last[0] / w * 250)
                if x1 < x2:
                    x2, x1 = x1, x2
                layers[math.floor(factor * 255)].append([x1, x2, c[i]])
                last = point
    for i, layer in enumerate(layers):
        if len(layer) > 0:
            for rect in layer:
                color = [0, 0, 0, 255]
                color[rect[2]-1] = i
                color = tuple(color)
                draw.rectangle(((rect[1], h[0]), (rect[0], h[1])), fill=color)
    return image

def render_custom(profiles: list[list[tuple[float, float]]], w, c: list[int], h: tuple[int, int], res: int):
    image = Image.new('RGBA', (res, res), (0, 0, 0, 0))
    layers = []
    for _ in range(256):
        layers.append([])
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
                x1 = round(point[0] / w * res)
                x2 = round(last[0] / w * res)
                if x1 < x2:
                    x2, x1 = x1, x2
                layers[math.floor(factor * 255)].append([x1, x2, c[i]])
                last = point
    for i, layer in enumerate(layers):
        if len(layer) > 0:
            for rect in layer:
                color = [0, 0, 0, 255]
                color[rect[2]-1] = i
                color = tuple(color)
                draw.rectangle(((rect[1], h[0]), (rect[0], h[1])), fill=color)
    return image

def convert_to_points(xp: list[float], yp: list[float], diameter: float):
    points = []
    for i in range(len(xp)):
        points.append((xp[i] + diameter, yp[i] + diameter))
    return points