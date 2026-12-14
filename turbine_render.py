import meshmaker
import simple_render

def render_normal(turbine, profiles):
    p = []
    c = []
    cc = 1
    for profile in profiles:
        p.append(simple_render.convert_to_points(profile[0], profile[1], turbine.d))
        c.append(cc+1)
        cc = (cc + 1) % 3
    return simple_render.render_extrude(p, turbine.d * 2, c)

def render_helical(turbine, profiles, angle, resolution):
    c = []
    cc = 1
    inc = 250 // resolution
    f = angle / (resolution-1)
    for _ in range(len(profiles)):
        c.append(cc+1)
        cc = (cc + 1) % 3
    imgs = []
    for i in range(resolution):
        p = []
        for profile in profiles:
            p.append(simple_render.convert_to_points(profile[0], profile[1], turbine.d))
        imgs.append(simple_render.render_partial(p, turbine.d * 2, c, (inc * i, inc * (i+1))))

        for j, profile in enumerate(profiles):
            profiles[j] = meshmaker.rotate_profile_around_origin(profile[0], profile[1], f)
    img = imgs[0]
    for im in imgs[1:]:
        img.alpha_composite(im)
    return img

def render_animation_normal(turbine, profiles, frames):
    f = 360 / frames
    imgs = []
    for _ in range(frames):
        imgs.append(render_normal(turbine, profiles))
        for j, profile in enumerate(profiles):
            profiles[j] = meshmaker.rotate_profile_around_origin(profile[0], profile[1], f)
    return imgs

def render_animation_helical(turbine, profiles, frames, angle, resolution):
    f = 360 / frames
    imgs = []
    for _ in range(frames):
        imgs.append(render_helical(turbine, profiles, angle, resolution))
        for j, profile in enumerate(profiles):
            profiles[j] = meshmaker.rotate_profile_around_origin(profile[0], profile[1], f)
    return imgs

def render_custom(turbine, profiles, res):
    cc = 0
    c = []
    for _ in range(len(profiles)):
        c.append(cc+1)
        cc = (cc + 1) % 3
    p = []
    for profile in profiles:
        p.append(simple_render.convert_to_points(profile[0], profile[1], turbine.d))
    return simple_render.render_custom(p, turbine.d * 2, c, (0, res), res)

def render_helical_custom(turbine, profiles, angle, res):
    c = []
    cc = 1
    inc = 1
    f = angle / (res-1)
    for _ in range(len(profiles)):
        c.append(cc+1)
        cc = (cc + 1) % 3
    imgs = []
    for i in range(res):
        p = []
        for profile in profiles:
            p.append(simple_render.convert_to_points(profile[0], profile[1], turbine.d))
        imgs.append(simple_render.render_custom(p, turbine.d * 2, c, (inc * i, inc * (i+1)), res))

        for j, profile in enumerate(profiles):
            profiles[j] = meshmaker.rotate_profile_around_origin(profile[0], profile[1], f)
    img = imgs[0]
    for im in imgs[1:]:
        img.alpha_composite(im)
    return img
