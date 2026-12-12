from PIL import Image, ImageDraw

def easeOutQuad(x: float):
    return x ** 3

def render_extrude(points: list[tuple[float, float]], w, c: int = 2):
    image = Image.new('RGBA', (250, 250), (0, 0, 0, 0))
    draw = ImageDraw.ImageDraw(image)
    max_y = 0
    min_y = points[0][1]
    for i in points:
        if i[1] > max_y:
            max_y = i[1]
        if i[1] < min_y:
            min_y = i[1]
    max_y -= min_y
    last = None

    for point in points:
        if last == None:
            last = point
        else:
            factor = easeOutQuad(1 - ((point[1] - min_y) / max_y))
            if c == 1:
                color = (round(factor * 255), 0, 0, 255)
            elif c == 2:
                color = (0, round(factor * 255), 0, 255)
            elif c == 3:
                color = (0, 0, round(factor * 255), 255)
            else:
                color = (round(factor * 255), 0, 0, 255)
            x1 = round(point[0] / w * 250)
            x2 = round(last[0] / w * 250)
            if x1 < x2:
                x2, x1 = x1, x2
            draw.rectangle(((x2, 0), (x1, 250)), fill=color)
            print(x1)
    return image

def convert_to_points(xp: list[float], yp: list[float], diameter: float):
    points = []
    for i in range(len(xp)):
        points.append((xp[i] + diameter, yp[i] + diameter))
    return points