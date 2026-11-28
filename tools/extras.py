"""Scenes and objects that aren't a single planet: Earth + moon, black hole,
comet, rocket, galaxy, satellite. Imported by generate.py."""
import math
import numpy as np
from generate import planet, crop, paste, hexc, BAYER, fbm, ldir


def earth_moon():
    img = np.zeros((42, 52, 4), int)
    paste(img, planet(32, 'earth', 3, 150), 18, 24)
    paste(img, planet(12, 'moon', 2, 150), 42, 8)
    return crop(img)


def black_hole(N=34):
    W, H = N * 2, N + 6
    img = np.zeros((H, W, 4), int)
    Y, X = np.mgrid[0:H, 0:W]
    cx, cy = (W - 1) / 2, (H - 1) / 2
    dx, dy = X - cx, Y - cy
    R = N * 0.26
    t = math.radians(-12)
    rx = dx * math.cos(t) + dy * math.sin(t)
    ry = -dx * math.sin(t) + dy * math.cos(t)
    e = np.hypot(rx / (N * 0.98), ry / (N * 0.30))
    d = np.hypot(dx, dy)
    hole = d <= R
    pal = np.array([hexc(c) for c in ['#5a2a1c', '#c8452b', '#e8722a', '#e9b44c', '#fff4d6']])
    disk = (e > 0.30) & (e < 1.0)
    # hotter toward the middle; dithered
    heat = np.clip(1.15 - e, 0, 1) * 1.1 + fbm(256, 31, 8, 3)[(np.clip((np.arctan2(ry, rx) / np.pi + 1) / 2, 0, .999) * 255).astype(int), (np.clip(e, 0, .999) * 255).astype(int)] * 0.35
    q = np.clip(heat * 5 - 1 + (BAYER[Y % 4, X % 4] - .5) * .8, 0, 4).astype(int)
    back = disk & (ry < 0)
    front = disk & (ry >= 0)
    img[back, :3] = pal[q][back]; img[back, 3] = 255
    # lensed arc of the far side of the disk, bent over the top of the hole
    arc = (d > R) & (d < R + 2.2) & (dy < R * 0.4)
    img[arc, :3] = hexc('#e9b44c'); img[arc, 3] = 255
    ring = (d > R) & (d < R + 1.1)
    img[ring, :3] = hexc('#fff4d6'); img[ring, 3] = 255
    img[hole, :3] = hexc('#05070d'); img[hole, 3] = 255
    img[front, :3] = pal[q][front]; img[front, 3] = 255
    return crop(img)


def comet(W=72, H=36):
    img = np.zeros((H, W, 4), int)
    Y, X = np.mgrid[0:H, 0:W]
    hx_, hy = W - 10, 9                     # head, upper right
    ang = math.atan2(H - 6 - hy, 4 - hx_)    # tail streams down-left
    ux, uy = math.cos(ang), math.sin(ang)
    px, py = X - hx_, Y - hy
    along = px * ux + py * uy
    across = -px * uy + py * ux
    L = math.hypot(4 - hx_, H - 6 - hy)
    width = 2.5 + along / L * 9
    inten = np.clip(1 - along / L, 0, 1) * np.clip(1 - np.abs(across) / np.maximum(width, 1e-3), 0, 1)
    inten *= (along > 0)
    streak = fbm(256, 44, 12, 2)[(np.clip(across / 24 + .5, 0, .999) * 255).astype(int), 0]
    inten = inten * (0.7 + streak * 0.6)
    pal = np.array([hexc(c) for c in ['#2d5f8a', '#6fa8c7', '#a9d1e3', '#e6f1f5', '#ffffff']])
    q = np.clip(np.floor(inten * 5.5 - .3 + (BAYER[Y % 4, X % 4] - .5) * 1.0), -1, 4).astype(int)
    m = (q >= 0) & (inten > 0.12)
    img[m, :3] = pal[np.clip(q, 0, 4)][m]; img[m, 3] = 255
    # second, dust tail (warmer, wider angle)
    ang2 = ang - 0.28
    ux2, uy2 = math.cos(ang2), math.sin(ang2)
    a2 = px * ux2 + py * uy2; c2 = -px * uy2 + py * ux2
    i2 = np.clip(1 - a2 / (L * .7), 0, 1) * np.clip(1 - np.abs(c2) / (2 + a2 / L * 7), 0, 1) * (a2 > 0) * .55
    m2 = (i2 > BAYER[Y % 4, X % 4] * .9 + .08) & ~m
    img[m2, :3] = hexc('#e9b44c'); img[m2, 3] = 255
    head = planet(9, 'ice', 8, 45)
    paste(img, head, hx_, hy)
    glow = np.zeros_like(img[..., 3], bool)
    img[glow & (img[..., 3] == 0), :3] = hexc('#a9d1e3'); img[glow & (img[..., 3] == 0), 3] = 255
    return crop(img)


# Hand-drawn retro rocket. One character per pixel.
ROCKET = """
.......R.......
......RRR......
.....RRRRR.....
.....CCCCC.....
....CCCCCCC....
....CCNNNCC....
....CNBBBNC....
....CNBWBNC....
....CNBBBNc....
....CCNNNCc....
....CCCCCcc....
....RRRRRrr....
....CCCCCcc....
....CCCCCcc....
...RCCCCCccR...
..RRCCCCCccRR..
.RRRCCCCCccRRR.
.RRR.MMMMM.RRR.
.RR..MMMMM..RR.
......OYO......
......OYO......
.....OYYYO.....
......OYO......
.......O.......
"""
ROCKET_COLORS = {'R': '#c8452b', 'r': '#7a2418', 'C': '#f3e6c8', 'c': '#c9b48a',
                 'N': '#3c5578', 'B': '#6fa8c7', 'W': '#e6f1f5', 'M': '#5a5260',
                 'O': '#e8722a', 'Y': '#e9b44c'}


def rocket():
    rows = [r for r in ROCKET.strip().splitlines()]
    h, w = len(rows), len(rows[0])
    img = np.zeros((h, w, 4), int)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in ROCKET_COLORS:
                img[y, x, :3] = hexc(ROCKET_COLORS[ch]); img[y, x, 3] = 255
    # tilt it a little so it's flying, not parked
    from PIL import Image
    im = Image.fromarray(img.astype(np.uint8), 'RGBA').rotate(-28, resample=Image.NEAREST, expand=True)
    return crop(np.array(im).astype(int))


def galaxy(W=64, H=40):
    img = np.zeros((H, W, 4), int)
    Y, X = np.mgrid[0:H, 0:W]
    cx, cy = (W - 1) / 2, (H - 1) / 2
    dx, dy = (X - cx), (Y - cy) * 1.75          # tilted disc
    r = np.hypot(dx, dy) / (W / 2)
    th = np.arctan2(dy, dx)
    arms = np.cos(2 * (th - np.log(r + 1e-3) * 2.6))   # two log-spiral arms
    n = fbm(256, 57, 10, 3)[(np.clip(Y / H, 0, .999) * 255).astype(int), (np.clip(X / W, 0, .999) * 255).astype(int)]
    inten = np.clip(1 - r, 0, 1) ** 1.2 * (0.55 + 0.45 * arms) + np.exp(-(r / .12) ** 2) * 1.2
    inten = inten * (0.75 + n * 0.5)
    pal = np.array([hexc(c) for c in ['#3f2c63', '#7b5aa6', '#c08ad1', '#f0d0e8', '#fff4d6']])
    q = np.clip(np.floor(inten * 5 - .4 + (BAYER[Y % 4, X % 4] - .5) * 1.0), -1, 4).astype(int)
    m = (q >= 0) & (r < 1) & (inten > 0.1)
    img[m, :3] = pal[np.clip(q, 0, 4)][m]; img[m, 3] = 255
    rng = np.random.default_rng(5)
    for _ in range(14):                          # scattered bright stars in the arms
        x, y = rng.integers(0, W), rng.integers(0, H)
        if img[y, x, 3]:
            img[y, x, :3] = hexc('#ffffff')
    return crop(img)


def satellite():
    W, H = 44, 26
    img = np.zeros((H, W, 4), int)
    def rect(x0, y0, x1, y1, c):
        img[y0:y1, x0:x1, :3] = hexc(c); img[y0:y1, x0:x1, 3] = 255
    # solar panels: grid of cells
    for x0 in (1, 29):
        rect(x0, 8, x0 + 14, 18, '#1c2d4a')
        for gx in range(x0 + 1, x0 + 14, 3):
            for gy in range(9, 18, 3):
                rect(gx, gy, gx + 2, gy + 2, '#4f86b0')
        rect(x0, 8, x0 + 14, 9, '#6fa8c7')
    rect(15, 12, 29, 14, '#9a98a3')                # struts
    rect(17, 6, 27, 20, '#e9b44c')                 # gold foil body
    rect(17, 6, 27, 8, '#f7dc9a')
    rect(25, 6, 27, 20, '#a8722a')
    rect(19, 10, 23, 14, '#c8a878')
    rect(21, 1, 22, 6, '#c9c4bb')                  # antenna
    rect(19, 0, 24, 2, '#f3e6c8')
    # dish
    Y, X = np.mgrid[0:H, 0:W]
    d = (np.hypot((X - 22) / 4.5, (Y - 22.5) / 2.2) <= 1) & (Y >= 21)
    img[d, :3] = hexc('#c9c4bb'); img[d, 3] = 255
    rect(21, 20, 23, 22, '#9a98a3')
    # light from the upper left: darken the right/bottom edges
    edge = (img[..., 3] > 0) & (np.roll(img[..., 3], -1, axis=1) == 0)
    img[edge, :3] = (img[edge, :3] * .55).astype(int)
    return crop(img)


def black_hole_lensed(N=34):
    """Interstellar-style: a thin, nearly edge-on disk, with the far side of the
    disk bent up over the top of the hole and under the bottom by gravity."""
    W, H = int(N * 2.1), N + 4
    img = np.zeros((H, W, 4), int)
    Y, X = np.mgrid[0:H, 0:W]
    cx, cy = (W - 1) / 2, (H - 1) / 2
    dx, dy = X - cx, Y - cy
    d = np.hypot(dx, dy)
    R = N * 0.25
    pal = np.array([hexc(c) for c in ['#5a2a1c', '#c8452b', '#e8722a', '#e9b44c', '#fff4d6']])
    dith = (BAYER[Y % 4, X % 4] - .5) * .8
    swirl = fbm(256, 63, 10, 3)
    def tex(a, b):
        return swirl[(np.clip(a, 0, .999) * 255).astype(int), (np.clip(b, 0, .999) * 255).astype(int)]
    # lensed halo: a ring hugging the hole, brightest at the top, thinner at the bottom
    ang = np.arctan2(dy, dx)
    top = np.clip(-np.sin(ang), 0, 1)
    halo_w = 2.0 + top * 6.0
    halo = (d > R) & (d < R + halo_w)
    hheat = (1 - (d - R) / np.maximum(halo_w, 1e-3)) * (0.75 + top * 0.5) + tex((ang / np.pi + 1) / 2, (d - R) / 8) * 0.3
    hq = np.clip(np.floor(hheat * 5 - .3 + dith), 0, 4).astype(int)
    img[halo, :3] = pal[hq][halo]; img[halo, 3] = 255
    # the hole
    hole = d <= R
    img[hole, :3] = hexc('#05070d'); img[hole, 3] = 255
    ring = (d > R) & (d < R + 1)
    img[ring, :3] = hexc('#fff4d6'); img[ring, 3] = 255
    # thin disk straight across, in front of everything
    e = np.abs(dy) / (0.5 + 3.0 * np.clip(1 - np.abs(dx) / (W / 2), 0, 1) ** 1.3)
    span = np.abs(dx) < W / 2 - 1
    disk = (e < 1) & span
    dheat = (1 - np.abs(dx) / (W / 2)) ** .7 * 1.25 * (1 - e * .4) + tex(dx / W + .5, dy / 10 + .5) * 0.35
    # doppler: the side spinning toward us (left) is brighter
    dheat = dheat * np.where(dx < 0, 1.15, 0.8)
    dq = np.clip(np.floor(dheat * 5 - .2 + dith), -1, 4).astype(int)
    dm = disk & (dq >= 0)
    img[dm, :3] = pal[np.clip(dq, 0, 4)][dm]; img[dm, 3] = 255
    return crop(img)


def _shade(pal, t, X, Y, amt=.8):
    """pick from a dark->light palette with ordered dithering; t in 0..1"""
    q = np.clip(np.floor(t * len(pal) + (BAYER[Y % 4, X % 4] - .5) * amt), 0, len(pal) - 1).astype(int)
    return np.array([hexc(c) for c in pal])[q]


def rocket_detailed():
    W, H = 34, 70
    img = np.zeros((H, W, 4), int)
    Y, X = np.mgrid[0:H, 0:W]
    cx = (W - 1) / 2
    def put(m, rgb):
        img[m, :3] = rgb[m] if rgb.ndim == 3 else rgb; img[m, 3] = 255
    # body profile: nose cone (0-16), body (16-44), tapering skirt (44-50)
    yy = Y.astype(float)
    half = np.where(yy < 16, 7.5 * np.sqrt(np.clip(yy / 16, 0, 1)) ** 1.15,
            np.where(yy < 44, 7.5, 7.5 - (yy - 44) * 0.35))
    body = (np.abs(X - cx) <= half) & (yy < 50) & (yy >= 1)
    # cylinder lighting from the left
    nx = np.clip((X - cx) / np.maximum(half, 1), -1, 1)
    lit = np.clip(0.75 - nx * 0.55 - np.abs(nx) ** 3 * 0.25, 0, 1)
    cream = _shade(['#6e5f4a', '#a8916c', '#d6c19a', '#f3e6c8', '#fffaf0'], lit, X, Y)
    red = _shade(['#3a1410', '#7a2418', '#c8452b', '#e8724a', '#f8a888'], lit, X, Y)
    put(body, cream)
    nose = body & (yy < 14)
    put(nose, red)
    band = body & (((yy >= 22) & (yy < 24)) | ((yy >= 40) & (yy < 42)))
    put(band, red)
    seam = body & ((yy == 14) | (yy == 31) | (yy == 46))
    img[seam, :3] = (img[seam, :3] * .7).astype(int)
    # rivets along the seams
    riv = body & ((yy == 15) | (yy == 32)) & ((X % 3) == 0) & (np.abs(X - cx) < half - 1)
    img[riv, :3] = hexc('#8a7a5e')
    # porthole with rim, glass and glint
    pd = np.hypot(X - cx, Y - 27.5)
    put(pd <= 5.2, np.broadcast_to(hexc('#3c5578'), (H, W, 3)))
    rim = (pd > 3.8) & (pd <= 5.2)
    img[rim, :3] = _shade(['#5a5260', '#9a98a3', '#c9c4bb', '#e8e2d6'], np.clip(.8 - (X - cx) / 8 - (Y - 27.5) / 10, 0, 1), X, Y)[rim]
    glass = pd <= 3.8
    img[glass, :3] = _shade(['#16304d', '#2d5f8a', '#4f86b0', '#6fa8c7', '#a9d1e3'], np.clip(.75 - (X - cx) / 6 - (Y - 27.5) / 6, 0, 1), X, Y)[glass]
    for gx, gy in [(cx - 1.5, 25.5), (cx - .5, 25.5), (cx - 1.5, 26.5)]:
        img[int(gy), int(gx), :3] = hexc('#ffffff')
    # side fins (left lit, right shaded) and a center fin seen edge-on
    ol = (cx - 7.5) - X; orr = X - (cx + 7.5)
    fin_l = (ol >= 0) & (yy > 34) & (ol < (yy - 34) * 0.5) & (yy < 53 - ol * 0.2)
    fin_r = (orr >= 0) & (yy > 34) & (orr < (yy - 34) * 0.5) & (yy < 53 - orr * 0.2)
    t_l = np.clip(.9 - (yy - 34) / 40 - ol / 30, 0, 1); t_r = np.clip(.5 - (yy - 34) / 50, 0, 1)
    put(fin_l, _shade(['#3a1410', '#7a2418', '#c8452b', '#e8724a', '#f8a888'], t_l, X, Y))
    put(fin_r, _shade(['#3a1410', '#7a2418', '#c8452b', '#e8724a'], t_r, X, Y))
    edge_l = fin_l & ~np.roll(fin_l, 1, axis=1)
    img[edge_l, :3] = hexc('#f8a888')
    fin_c = (np.abs(X - cx) <= 1) & (yy >= 44) & (yy < 55)
    put(fin_c, _shade(['#3a1410', '#7a2418', '#c8452b', '#e8724a'], np.clip(.7 - (X - cx) * .3, 0, 1), X, Y))
    # nozzle
    noz = (np.abs(X - cx) <= 3 + (yy - 50) * 0.5) & (yy >= 50) & (yy < 54) & ~fin_c
    put(noz, _shade(['#2a2630', '#5a5260', '#9a98a3', '#c9c4bb'], np.clip(.7 - (X - cx) / 8, 0, 1), X, Y))
    # flame: hot core, dithered falloff
    fy = yy - 54
    fw = 4.6 - fy * 0.3
    fl = (fy >= 0) & (np.abs(X - cx) <= fw) & (fy < 15)
    heat = np.clip(1.05 - np.abs(X - cx) / np.maximum(fw, .5) * .7 - fy / 15, 0, 1)
    fc = _shade(['#c8452b', '#e8722a', '#e9b44c', '#fff4d6'], heat, X, Y, 1.0)
    put(fl, fc)
    from PIL import Image
    im = Image.fromarray(img.astype(np.uint8), 'RGBA').rotate(-28, resample=Image.NEAREST, expand=True)
    return crop(np.array(im).astype(int))


def satellite_detailed():
    W, H = 92, 48
    img = np.zeros((H, W, 4), int)
    Y, X = np.mgrid[0:H, 0:W]
    def put(m, rgb):
        img[m, :3] = rgb[m] if np.ndim(rgb) == 3 else rgb; img[m, 3] = 255
    def box(x0, y0, x1, y1):
        return (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
    # solar wings: 3 x 2 panels each, cells with a diagonal sheen
    for x0 in (2, 58):
        frame = box(x0, 14, x0 + 32, 34)
        put(frame, np.broadcast_to(hexc('#9a98a3'), (H, W, 3)))
        for px in range(3):
            for py in range(2):
                ax, ay = x0 + 1 + px * 10 + (px > 0) * 0, 15 + py * 9 + (py > 0) * 1
                cell = box(ax, ay, ax + 10 - 1, ay + 8)
                sheen = np.clip(1 - np.abs(((X - ax) - (Y - ay) * 1.2) - 3) / 3.5, 0, 1)
                put(cell, _shade(['#1c2d4a', '#2d5f8a', '#3c78a8', '#6fa8c7', '#cfe6f0'],
                                 .45 + sheen * .5 - (Y - 14) / 50, X, Y))
                grid = cell & (((X - ax) % 3 == 2) | ((Y - ay) % 4 == 3))
                img[grid, :3] = (img[grid, :3] * .6).astype(int)
        top = box(x0, 14, x0 + 32, 15); put(top, np.broadcast_to(hexc('#e8e2d6'), (H, W, 3)))
        bot = box(x0, 33, x0 + 32, 34); put(bot, np.broadcast_to(hexc('#5a5260'), (H, W, 3)))
    # struts to the body
    for xs in ((34, 38), (54, 58)):
        put(box(xs[0], 22, xs[1], 26), _shade(['#5a5260', '#9a98a3', '#c9c4bb'], np.clip(1 - (Y - 22) / 4, 0, 1), X, Y))
    # body: crinkled gold foil, lit from the upper left
    bx0, by0, bx1, by1 = 38, 10, 54, 38
    bodym = box(bx0, by0, bx1, by1)
    crinkle = fbm(256, 71, 14, 3)[(np.clip(Y / H, 0, .999) * 255).astype(int), (np.clip(X / W, 0, .999) * 255).astype(int)]
    t = np.clip(.85 - (X - bx0) / 22 - (Y - by0) / 60 + (crinkle - .5) * .55, 0, 1)
    put(bodym, _shade(['#5a3a10', '#a8722a', '#d89a3a', '#e9b44c', '#f7dc9a', '#fff4d6'], t, X, Y))
    put(box(bx1 - 3, by0, bx1, by1), _shade(['#3a2208', '#5a3a10', '#a8722a'], np.clip(.6 + (crinkle - .5), 0, 1), X, Y))
    put(box(bx0, by0, bx1, by0 + 1), np.broadcast_to(hexc('#fff4d6'), (H, W, 3)))
    # instrument box + vents on the body
    put(box(41, 16, 48, 23), _shade(['#2a2630', '#5a5260', '#9a98a3', '#c9c4bb'], np.clip(.8 - (X - 41) / 8 - (Y - 16) / 10, 0, 1), X, Y))
    put(box(42, 17, 44, 19), np.broadcast_to(hexc('#6fa8c7'), (H, W, 3)))
    vents = box(41, 27, 50, 34) & (Y % 2 == 0)
    put(vents, np.broadcast_to(hexc('#5a3a10'), (H, W, 3)))
    # antenna mast + tip light
    put(box(45, 2, 46, 10), _shade(['#5a5260', '#c9c4bb'], np.ones((H, W)) * .9, X, Y))
    put(box(44, 0, 47, 2), np.broadcast_to(hexc('#c8452b'), (H, W, 3)))
    img[0, 44, :3] = hexc('#f8a888')
    # dish underneath: lit bowl + feed horn
    dd = np.hypot((X - 46) / 8.5, (Y - 41) / 3.6)
    dish = (dd <= 1) & (Y >= 39)
    put(dish, _shade(['#5a5260', '#9a98a3', '#c9c4bb', '#e8e2d6', '#ffffff'], np.clip(.9 - (X - 38) / 18 + (Y - 41) / 8, 0, 1), X, Y))
    put(box(45, 38, 47, 41), np.broadcast_to(hexc('#5a5260'), (H, W, 3)))
    put(box(45, 44, 47, 47), np.broadcast_to(hexc('#9a98a3'), (H, W, 3)))
    # small thruster nozzles on the corners
    for tx in (37, 54):
        put(box(tx, 11, tx + 1, 13), np.broadcast_to(hexc('#5a5260'), (H, W, 3)))
    return crop(img)
