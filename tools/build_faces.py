"""Paint per-face images for GM Jeremy's Miami Dice (bold neon Miami enamel).

Flat, graphic enamel like a neon pin: black upper halves with neon cyan
numbers, hot-pink scenes below (palms, skyline, striped sun, art-deco
building) with cyan water, and pale pink-white faces crossed by pink and cyan
stripes. Uses the standard Dice So Nice! meshes (tools/dsn-meshes.json, from
extract_dsn_meshes.py): each face pixel maps to a 3D point, so the white-face
stripe bands line up across edges.
"""
import json, math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
MESHES = json.load(open(os.path.join(HERE, "dsn-meshes.json")))
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
T, SS = 256, 3
W = T * SS
BLACK, WHITE, PINK, HOT, CYAN, CYAN_D, INK = (12, 10, 18), (246, 232, 240), (255, 120, 200), (255, 40, 170), (40, 220, 245), (20, 150, 210), (10, 14, 40)

LABELS = {
    "d6":   [str(i) for i in range(1, 7)],
    "d8":   [str(i) for i in range(1, 9)],
    "d10":  [str(i) for i in range(1, 10)] + ["0"],
    "d12":  [str(i) for i in range(1, 13)],
    "d20":  [str(i) for i in range(1, 21)],
    "d100": ["10", "20", "30", "40", "50", "60", "70", "80", "90", "00"],
}
MESH_OF = {"d100": "d10"}
DOTTED = {"d8", "d10", "d12", "d20"}
CENTRED = {"d6", "d8", "d10", "d12", "d20", "d100"}   # numbers sit on the exact face centre

def rand_dir(rng):
    z = rng.uniform(-1, 1); a = rng.uniform(0, 2 * math.pi); r = math.sqrt(1 - z * z)
    return np.array([r * math.cos(a), r * math.sin(a), z])

def white_face(P, n, off):
    """Pale pink-white enamel with a pink/cyan stripe band, continuous in 3D."""
    U = P / np.linalg.norm(P, axis=-1, keepdims=True)
    rgb = np.empty(U.shape[:-1] + (3,)); rgb[:] = WHITE
    s = U @ n - off
    for lo, hi, c in ((-0.20, -0.13, HOT), (-0.10, -0.06, PINK), (-0.02, 0.06, CYAN), (0.09, 0.13, CYAN_D), (0.16, 0.19, CYAN)):
        rgb[(s > lo) & (s < hi)] = c
    return Image.fromarray(rgb.astype(np.uint8))

def pink_sky(img, top, bottom):
    a = np.array(img).astype(float)
    y = np.arange(W)[:, None]
    t = np.clip((y - top) / max(bottom - top, 1), 0, 1)
    col = np.array(HOT) + (np.array([255, 190, 230]) - np.array(HOT)) * t[..., None]
    m = np.broadcast_to((y >= top) & (y < bottom), (W, W))
    a[m] = np.broadcast_to(col, (W, W, 3))[m]
    return Image.fromarray(a.astype(np.uint8))

def water(dr, y0, r):
    r = r * 0.6
    if y0 >= W: return
    dr.rectangle([0, y0, W, W], fill=CYAN)
    for i in range(6):
        yy = y0 + r * (0.05 + i * 0.09)
        dr.rectangle([0, yy, W, yy + r * 0.035], fill=CYAN_D if i % 2 else (150, 240, 250))

def palm(dr, bx, by, h, lean):
    """Palm silhouette: curved trunk and leafy drooping fronds."""
    tx, ty = bx + lean * h * 0.25, by - h
    trunk = [(bx + lean * h * 0.25 * t ** 1.6 - h * 0.045 * (1 - t), by - h * t) for t in np.linspace(0, 1, 12)]
    trunk += [(bx + lean * h * 0.25 * t ** 1.6 + h * 0.045 * (1 - t) + h * 0.015, by - h * t) for t in np.linspace(1, 0, 12)]
    dr.polygon(trunk, fill=BLACK)
    for ang, L in ((-170, 0.62), (-140, 0.58), (-110, 0.45), (-75, 0.45), (-40, 0.58), (-10, 0.62), (20, 0.5), (160, 0.5)):
        a = math.radians(ang); L *= h
        spine = [(tx + math.cos(a) * L * t, ty + math.sin(a) * L * t * 0.6 + (L * 0.45) * t * t) for t in np.linspace(0, 1, 10)]
        wid = [h * 0.09 * math.sin(math.pi * min(1, t * 1.15)) for t in np.linspace(0, 1, 10)]
        up = [(x - math.sin(a) * w, y + math.cos(a) * w * 0.6 - w * 0.4) for (x, y), w in zip(spine, wid)]
        dn = [(x + math.sin(a) * w, y - math.cos(a) * w * 0.6 + w * 0.4) for (x, y), w in zip(spine, wid)]
        dr.polygon(up + dn[::-1], fill=BLACK)
    dr.ellipse([tx - h * 0.05, ty - h * 0.04, tx + h * 0.05, ty + h * 0.06], fill=BLACK)

def skyline(dr, cx, hy, r, rng):
    x = cx - r * 1.3
    while x < cx + r * 1.3:
        w = r * rng.uniform(0.12, 0.2); h = r * rng.uniform(0.18, 0.5)
        dr.rectangle([x, hy - h, x + w, hy], fill=BLACK)
        for wy in np.arange(hy - h + r * 0.05, hy - r * 0.03, r * 0.07):
            for wx in np.arange(x + w * 0.2, x + w - w * 0.15, w * 0.35):
                if rng.random() < 0.5: dr.rectangle([wx, wy, wx + w * 0.12, wy + r * 0.025], fill=CYAN)
        x += w + r * 0.025

def sun(dr, cx, hy, R):
    dr.pieslice([cx - R, hy - R, cx + R, hy + R], 180, 360, fill=(255, 90, 190))
    for i in range(3):
        y = hy - R * (0.12 + i * 0.16)
        dr.rectangle([cx - R, y, cx + R, y + R * 0.06], fill=HOT)

def deco(dr, cx, hy, r):
    x0, x1, top = cx - r * 0.45, cx + r * 0.75, hy - r * 0.6
    dr.rectangle([x0, top, x1, hy], fill=WHITE, outline=INK, width=2)
    dr.rectangle([cx + r * 0.05, top - r * 0.18, cx + r * 0.22, hy], fill=WHITE, outline=INK, width=2)
    for k in range(3):
        wx = x0 + r * (0.1 + k * 0.32)
        dr.rectangle([wx, top + r * 0.12, wx + r * 0.18, top + r * 0.28], fill=INK)
    dr.rectangle([x0, hy - r * 0.18, x1, hy - r * 0.12], fill=HOT)
    palm(dr, cx - r * 0.75, hy, r * 0.75, 0.3)

def number(img, x, y, text, size):
    f = ImageFont.truetype(FONT, int(size))
    d = ImageDraw.Draw(img)
    d.text((x, y), text, font=f, fill=CYAN, anchor="mm", stroke_width=max(3, int(size * 0.08)), stroke_fill=INK)

def chrome_bezel(dr, px, py, cx, cy):
    pts = np.c_[px, py]; ang = np.arctan2(pts[:, 1] - cy, pts[:, 0] - cx); pts = pts[np.argsort(ang)]
    inset = [((x - cx) * 0.95 + cx, (y - cy) * 0.95 + cy) for x, y in pts]
    w = max(3, int(W * 0.01))
    dr.line(inset + [inset[0]], fill=(150, 90, 140), width=w * 2, joint="curve")
    dr.line(inset + [inset[0]], fill=(248, 214, 238), width=w, joint="curve")

STYLES = ["palm", "skyline", "sun", "deco", "white", "white", "palm", "black"]

def layout(n, mesh):
    edge = 1 if mesh == "d10" else 2
    total = n + edge; per = math.ceil(math.sqrt(total))
    ts = 2 ** math.ceil(math.log2(math.sqrt(total) * 256))
    return edge, per, 256 / ts

def build(die, seed):
    mesh = MESH_OF.get(die, die); m = MESHES[mesh]
    pos = np.array(m["pos"]).reshape(-1, 3); uv = np.array(m["uv"]).reshape(-1, 2)
    R = np.linalg.norm(pos, axis=1).max()
    labels = LABELS[die]; edge, per, tuv = layout(len(labels), mesh)
    rng = random.Random(seed); band = (rand_dir(rng), rng.uniform(-0.15, 0.15))
    faces = {}
    for tri in m["tris"]:
        c = uv[tri].mean(0); col, row = int(c[0] // tuv), int(c[1] // tuv); k = row * per + col
        if k >= edge: faces.setdefault(k, set()).update(tri)
    os.makedirs(f"{OUT}/faces/{die}", exist_ok=True)
    styles = (STYLES * 4)[:len(labels)]; rng.shuffle(styles)
    for k, vids in sorted(faces.items()):
        vids = sorted(vids); col, row = k % per, k // per
        px = (uv[vids, 0] - col * tuv) / tuv * W; py = (uv[vids, 1] - row * tuv) / tuv * W
        cx, cy = float(px.mean()), float(py.mean())
        r = float(np.min(np.linalg.norm(np.c_[px, py] - [cx, cy], axis=1)))
        j = k - edge; st = styles[j]
        size = r * (0.8 if len(labels[j]) == 1 else 0.62) * (1.2 if mesh == "d10" else 1.0)
        top, bottom = float(py.min()), float(py.max()); fh = bottom - top
        split = top + fh * 0.5                                    # black above, scene below
        centred = die in CENTRED
        if centred:                                               # true area centroid of the face outline
            hp = np.c_[px, py]; o = np.argsort(np.arctan2(hp[:, 1] - cy, hp[:, 0] - cx)); hp = hp[o]
            x0, y0 = hp[:, 0], hp[:, 1]; x1, y1 = np.roll(x0, -1), np.roll(y0, -1)
            cr = x0 * y1 - x1 * y0; A = cr.sum() / 2
            cx, cy = float(((x0 + x1) * cr).sum() / (6 * A)), float(((y0 + y1) * cr).sum() / (6 * A))
            size *= 0.85
            split = cy + size * 0.05                              # sky starts at the number's middle; art moves aside
        if st == "white":
            M, *_ = np.linalg.lstsq(np.c_[px, py, np.ones(len(vids))], pos[vids], rcond=None)
            ys, xs = np.mgrid[0:W, 0:W] + 0.5
            img = white_face((np.stack([xs, ys, np.ones_like(xs)], -1) @ M) / R, *band)
            ny = cy
        else:
            img = Image.new("RGB", (W, W), BLACK); ny = cy if centred else top + fh * 0.32
            if st != "black":
                hy = min(split + (bottom - split) * (0.72 if centred else 0.6), W - 4); ph = hy - split   # horizon inside the face
                acx = cx + (fh * 0.13 if centred else 0)                  # art x (beside the number when centred)
                img = pink_sky(img, split, hy) if st != "deco" else img
                dr = ImageDraw.Draw(img)
                if st == "deco": dr.rectangle([0, split, W, hy], fill=(110, 225, 245))
                if st == "sun": sun(dr, cx, hy, ph * (0.6 if centred else 0.85))
                water(dr, hy, r)
                if st == "palm": sun(dr, cx - ph * 0.3 if centred else cx + ph * 0.5, hy, ph * 0.55); palm(dr, acx if centred else cx - ph * 0.2, hy + ph * 0.1, ph * 0.88, 0.25)
                elif st == "skyline": sun(dr, cx, hy, ph * 0.8); skyline(dr, cx, hy, ph * (0.8 if centred else 1.4), rng)
                elif st == "deco": deco(dr, acx, hy, ph * (0.85 if centred else 1.3))
                dr.line([(0, split), (W, split)], fill=(248, 214, 238), width=max(3, int(W * 0.008)))
            else:
                ny = cy
        dr = ImageDraw.Draw(img)
        chrome_bezel(dr, px, py, cx, cy)
        label = labels[j]; text = label + ("." if die in DOTTED and label in ("6", "9") else "")
        number(img, cx, ny, text, size)
        img.resize((T, T), Image.LANCZOS).save(f"{OUT}/faces/{die}/{label}.png")
    return len(faces)

def d4_texture():
    img = Image.new("RGB", (W, W), BLACK); split = W * 0.52; hy = W * 0.78
    img = pink_sky(img, split, hy); dr = ImageDraw.Draw(img)
    sun(dr, W / 2, hy, W * 0.2); water(dr, hy, W * 0.25)
    dr.line([(0, split), (W, split)], fill=(248, 214, 238), width=6)
    img.resize((512, 512), Image.LANCZOS).save(f"{OUT}/textures/d4-scene.png")

for i, die in enumerate(LABELS):
    print(die, build(die, 1984 + i * 7), "faces")
d4_texture()
