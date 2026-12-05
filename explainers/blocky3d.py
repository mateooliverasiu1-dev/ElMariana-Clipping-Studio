"""Motor 3D ligero para videos de "pueblo de bloques" (solo CPU, sin GPU ni Blender).

Dibuja mallas sencillas (cajas, prismas, conos, cilindros) con numpy + PIL:
- cámara en perspectiva con recorte en el plano cercano,
- luz de sol + cielo + niebla (presets DIA, TARDE, NOCHE),
- sombras proyectadas sobre el piso,
- texturas en caras (gestos de los personajes, letreros),
- brillos (lámparas, ventanas) y viñeta,
- personajes de bloques originales con animaciones (idle, caminar, festejar, saludar, comer, miedo, triste).

Se dibuja al doble de resolución y se reduce, para bordes suaves.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np
from PIL import Image, ImageChops, ImageDraw

W, H = 1080, 1920
SS = 2                      # sobremuestreo (antialias)
CW, CH = W * SS, H * SS
NEAR = 0.15


# ------------------------------------------------------------------ matemáticas
def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], float)


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], float)


def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)


class Tf:
    """Transformación rígida + escala: p' = R @ p + t."""
    __slots__ = ("R", "t")

    def __init__(self, R=None, t=(0, 0, 0)):
        self.R = np.eye(3) if R is None else R
        self.t = np.asarray(t, float)

    def __mul__(self, o: "Tf") -> "Tf":
        return Tf(self.R @ o.R, self.R @ o.t + self.t)

    def apply(self, pts):
        return pts @ self.R.T + self.t


def T(x=0, y=0, z=0, yaw=0.0, pitch=0.0, roll=0.0):
    R = rot_y(yaw) @ rot_x(pitch) @ rot_z(roll)
    return Tf(R, (x, y, z))


# ------------------------------------------------------------------ mallas
@dataclass
class Mesh:
    verts: np.ndarray            # (N,3) local
    faces: list                  # listas de índices; las de 4 van TL,TR,BR,BL vistas desde fuera
    tags: list                   # nombre de cada cara ("pz", "side", ...)


@lru_cache(maxsize=None)
def box_mesh(sx, sy, sz) -> Mesh:
    x, y, z = sx / 2, sy / 2, sz / 2
    v = np.array([[sxg * x, syg * y, szg * z] for sxg in (-1, 1) for syg in (-1, 1) for szg in (-1, 1)], float)

    def i(a, b, c):  # signos -> índice
        return ((a > 0) << 2) | ((b > 0) << 1) | (c > 0)
    faces = {
        "pz": [i(-1, 1, 1), i(1, 1, 1), i(1, -1, 1), i(-1, -1, 1)],
        "nz": [i(1, 1, -1), i(-1, 1, -1), i(-1, -1, -1), i(1, -1, -1)],
        "px": [i(1, 1, 1), i(1, 1, -1), i(1, -1, -1), i(1, -1, 1)],
        "nx": [i(-1, 1, -1), i(-1, 1, 1), i(-1, -1, 1), i(-1, -1, -1)],
        "py": [i(-1, 1, -1), i(1, 1, -1), i(1, 1, 1), i(-1, 1, 1)],
        "ny": [i(-1, -1, 1), i(1, -1, 1), i(1, -1, -1), i(-1, -1, -1)],
    }
    return Mesh(v, list(faces.values()), list(faces.keys()))


@lru_cache(maxsize=None)
def roof_mesh(w, h, d) -> Mesh:
    """Techo de dos aguas: base w (x) por d (z), cumbrera a lo largo de x, altura h."""
    x, z = w / 2, d / 2
    v = np.array([[-x, 0, -z], [x, 0, -z], [x, 0, z], [-x, 0, z], [-x, h, 0], [x, h, 0]], float)
    return Mesh(v, [[4, 5, 2, 3], [5, 4, 0, 1], [3, 2, 1, 0], [0, 3, 4], [2, 1, 5]],
                ["front", "back", "bottom", "gl", "gr"])


@lru_cache(maxsize=None)
def cone_mesh(r, h, n=8) -> Mesh:
    a = [2 * math.pi * k / n for k in range(n)]
    v = np.array([[r * math.cos(t), 0, r * math.sin(t)] for t in a] + [[0, h, 0]], float)
    faces = [[k, (k + 1) % n, n] for k in range(n)] + [list(range(n))[::-1]]
    return Mesh(v, faces, ["side"] * n + ["base"])


@lru_cache(maxsize=None)
def cyl_mesh(r, h, n=10) -> Mesh:
    a = [2 * math.pi * k / n for k in range(n)]
    bot = [[r * math.cos(t), 0, r * math.sin(t)] for t in a]
    top = [[r * math.cos(t), h, r * math.sin(t)] for t in a]
    v = np.array(bot + top, float)
    faces = [[n + k, n + (k + 1) % n, (k + 1) % n, k] for k in range(n)]
    faces += [list(range(n, 2 * n)), list(range(n))[::-1]]
    return Mesh(v, faces, ["side"] * n + ["top", "bot"])


@lru_cache(maxsize=None)
def wedge_mesh(w, h, d) -> Mesh:
    """Rebanada triangular (pizza / taco) acostada: triángulo en xz, grosor h."""
    v = np.array([[-w / 2, 0, -d / 2], [w / 2, 0, -d / 2], [0, 0, d / 2],
                  [-w / 2, h, -d / 2], [w / 2, h, -d / 2], [0, h, d / 2]], float)
    return Mesh(v, [[3, 4, 5], [2, 1, 0], [3, 0, 1, 4], [4, 1, 2, 5], [5, 2, 0, 3]],
                ["top", "bot", "back", "s1", "s2"])


# ------------------------------------------------------------------ objetos de la escena
class Item:
    """Malla ya colocada en el mundo."""
    __slots__ = ("v", "faces", "tags", "normals", "fcent", "cols", "center", "tex", "emit", "shadow", "radius", "decal")

    def __init__(self, mesh: Mesh, tf: Tf, color, tex=None, emit=0.0, shadow=True, face_colors=None):
        self.v = tf.apply(mesh.verts)
        self.faces = mesh.faces
        self.tags = mesh.tags
        self.center = self.v.mean(axis=0)
        self.radius = float(np.max(np.linalg.norm(self.v - self.center, axis=1)))
        fc = np.array([self.v[f].mean(axis=0) for f in mesh.faces])
        n = []
        for f, c in zip(mesh.faces, fc):
            a, b, d = self.v[f[0]], self.v[f[1]], self.v[f[2]]
            nn = np.cross(b - a, d - a)
            if np.linalg.norm(nn) < 1e-9 and len(f) > 3:
                nn = np.cross(self.v[f[2]] - a, self.v[f[3]] - a)
            nn = unit(nn)
            if np.dot(nn, c - self.center) < 0:
                nn = -nn
            n.append(nn)
        self.normals = np.array(n)
        self.fcent = fc
        base = np.asarray(color, float)
        self.cols = [np.asarray(face_colors.get(t, base), float) if face_colors else base for t in mesh.tags]
        self.tex = tex or {}          # tag -> Image RGBA (se dibuja encima del color)
        self.emit = emit              # 0..1: brillo propio (no le afecta la luz)
        self.shadow = shadow
        self.decal = False            # True: solo se dibuja la textura (sin relleno)


def decal(w, h, tf: Tf, tex, emit=0.0) -> Item:
    """Calcomanía plana (foto, letrero, silueta): textura en su cara frontal (+z local)."""
    it = Item(box_mesh(w, h, 0.02), tf, (0, 0, 0), tex={"pz": tex}, emit=emit, shadow=False)
    it.decal = True
    return it


@dataclass
class Light:
    sun: tuple                       # dirección hacia el sol
    sun_col: tuple
    amb: float
    sky_top: tuple
    sky_bot: tuple
    fog: tuple
    fog_start: float = 40
    fog_end: float = 160
    fog_max: float = 0.75
    shadow: float = 0.38
    sun_k: float = 0.62
    night: bool = False
    vignette: float = 0.35


DIA = Light(sun=(0.45, 0.85, 0.55), sun_col=(1.0, 0.97, 0.9), amb=0.55, sky_top=(120, 180, 240),
            sky_bot=(214, 232, 250), fog=(205, 225, 245))
TARDE = Light(sun=(-0.8, 0.35, 0.45), sun_col=(1.0, 0.72, 0.45), amb=0.5, sky_top=(96, 92, 160),
              sky_bot=(250, 170, 110), fog=(240, 170, 130), shadow=0.42)
NOCHE = Light(sun=(0.3, 0.8, 0.5), sun_col=(0.45, 0.55, 0.9), amb=0.32, sky_top=(10, 14, 38),
              sky_bot=(40, 48, 92), fog=(30, 36, 70), fog_start=25, fog_end=110, fog_max=0.85, shadow=0.3,
              night=True, vignette=0.5, sun_k=0.22)
MIEDO = Light(sun=(0.3, 0.8, 0.5), sun_col=(0.55, 0.35, 0.6), amb=0.27, sky_top=(18, 6, 22),
              sky_bot=(70, 22, 40), fog=(50, 16, 36), fog_start=18, fog_end=90, fog_max=0.9, shadow=0.3,
              night=True, vignette=0.65, sun_k=0.2)


@dataclass
class Camera:
    pos: tuple
    target: tuple
    fov: float = 50.0
    roll: float = 0.0

    def basis(self):
        p = np.asarray(self.pos, float)
        f = unit(np.asarray(self.target, float) - p)
        r = unit(np.cross(f, (0, 1, 0)))
        u = np.cross(r, f)
        if self.roll:
            c, s = math.cos(self.roll), math.sin(self.roll)
            r, u = c * r + s * u, -s * r + c * u
        return p, r, u, f


def cam_lerp(a: Camera, b: Camera, k: float) -> Camera:
    l = lambda x, y: tuple(xx + (yy - xx) * k for xx, yy in zip(x, y))
    return Camera(l(a.pos, b.pos), l(a.target, b.target), a.fov + (b.fov - a.fov) * k, a.roll + (b.roll - a.roll) * k)


def handheld(cam: Camera, t: float, amt: float = 0.06) -> Camera:
    n = lambda f, ph: math.sin(t * f + ph) * 0.6 + math.sin(t * f * 2.3 + ph * 1.7) * 0.4
    p = (cam.pos[0] + amt * n(1.1, 0), cam.pos[1] + amt * n(0.9, 2), cam.pos[2])
    tg = (cam.target[0] + amt * 0.6 * n(0.7, 4), cam.target[1] + amt * 0.6 * n(1.3, 1), cam.target[2])
    return Camera(p, tg, cam.fov, cam.roll + 0.004 * n(0.5, 3))


# ------------------------------------------------------------------ utilidades de dibujo
@lru_cache(maxsize=8)
def _sky(top, bot):
    y = np.linspace(0, 1, CH)[:, None]
    k = np.clip(y / 0.62, 0, 1) ** 1.3
    col = np.array(top, float) * (1 - k) + np.array(bot, float) * k
    arr = np.repeat(col[:, None, :], CW, axis=1).astype(np.uint8)
    return Image.fromarray(arr, "RGB")


@lru_cache(maxsize=4)
def _vignette(strength):
    y, x = np.mgrid[0:H, 0:W]
    r = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H / 2) / (H * 0.6)) ** 2)
    m = 1 - strength * np.clip(r - 0.45, 0, 1) ** 1.4
    return Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8), "L").convert("RGB")


@lru_cache(maxsize=64)
def _glow_sprite(r, color):
    s = max(4, int(r))
    y, x = np.mgrid[-s:s, -s:s]
    d = np.sqrt(x * x + y * y) / s
    a = np.clip(1 - d, 0, 1) ** 2.2
    arr = (a[..., None] * np.array(color, float)).astype(np.uint8)
    return Image.fromarray(arr, "RGB")


def _perspective_coeffs(dst, src):
    """Coeficientes para Image.transform(PERSPECTIVE): pixel de salida (dst) -> textura (src)."""
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    try:
        return np.linalg.solve(np.array(A, float), np.array(b, float)).tolist()
    except np.linalg.LinAlgError:
        return None


def _hull(pts):
    pts = sorted(set(map(tuple, np.round(pts, 4))))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


@dataclass
class Glow:
    pos: tuple
    color: tuple
    size: float = 1.5        # radio en unidades del mundo


@dataclass
class World:
    ground: list = field(default_factory=list)   # Items planos (se dibujan primero, en orden)
    items: list = field(default_factory=list)    # objetos (ordenados por distancia)
    glows: list = field(default_factory=list)


class Renderer:
    def __init__(self, cam: Camera, light: Light):
        self.cam, self.light = cam, light
        self.p, self.r, self.u, self.f = cam.basis()
        self.foc = (CH / 2) / math.tan(math.radians(cam.fov) / 2)
        self.L = unit(light.sun)

    # cámara
    def to_cam(self, pts):
        d = pts - self.p
        return np.stack([d @ self.r, d @ self.u, d @ self.f], axis=-1)

    def screen(self, c):
        z = c[:, 2]
        return np.stack([CW / 2 + c[:, 0] / z * self.foc, CH / 2 - c[:, 1] / z * self.foc], axis=-1)

    def clip_project(self, cpts):
        z = cpts[:, 2]
        if np.all(z > NEAR):
            return self.screen(cpts), True
        if np.all(z <= NEAR):
            return None, False
        out = []
        n = len(cpts)
        for i in range(n):
            a, b = cpts[i], cpts[(i + 1) % n]
            ia, ib = a[2] > NEAR, b[2] > NEAR
            if ia:
                out.append(a)
            if ia != ib:
                k = (NEAR - a[2]) / (b[2] - a[2])
                out.append(a + (b - a) * k)
        if len(out) < 3:
            return None, False
        return self.screen(np.array(out)), False

    def shade(self, col, normal, center, emit):
        lt = self.light
        if emit > 0:
            c = col * (emit + (1 - emit) * 0.4)
        else:
            dif = max(0.0, float(np.dot(normal, self.L)))
            sky = 0.18 * (normal[1] * 0.5 + 0.5)
            k = lt.amb + sky * (1 if not lt.night else 0.5) + lt.sun_k * dif
            c = col * k * np.array(lt.sun_col) ** (0.6 * dif)
            dist = float(np.linalg.norm(center - self.p))
            fk = min(1.0, max(0.0, (dist - lt.fog_start) / (lt.fog_end - lt.fog_start))) * lt.fog_max
            c = c * (1 - fk) + np.array(lt.fog) * fk
        return tuple(int(x) for x in np.clip(c, 0, 255))

    def draw_item(self, d, img, it: Item, flat=False):
        cv = self.to_cam(it.v)
        for fi, f in enumerate(it.faces):
            n = it.normals[fi]
            if not flat and np.dot(n, it.fcent[fi] - self.p) >= 0:
                continue
            sp, whole = self.clip_project(cv[f])
            if sp is None:
                continue
            col = self.shade(it.cols[fi], n, it.fcent[fi], it.emit)
            tex = it.tex.get(it.tags[fi])
            if it.decal:
                if tex is not None and whole and len(f) == 4:
                    self._texture(img, tex, sp, col, it.cols[fi], 1.0 if it.emit else 0.0)
                continue
            pts = [tuple(p) for p in sp]
            d.polygon(pts, fill=col)
            if tex is not None and whole and len(f) == 4:
                self._texture(img, tex, sp, col, it.cols[fi], it.emit)

    def _texture(self, img, tex, sp, shaded, base, emit):
        x0, y0 = np.floor(sp.min(axis=0)).astype(int)
        x1, y1 = np.ceil(sp.max(axis=0)).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, CW), min(y1, CH)
        bw, bh = x1 - x0, y1 - y0
        if bw < 3 or bh < 3 or bw * bh > CW * CH:
            return
        tw, th = tex.size
        co = _perspective_coeffs([(p[0] - x0, p[1] - y0) for p in sp], [(0, 0), (tw, 0), (tw, th), (0, th)])
        if co is None:
            return
        warped = tex.transform((bw, bh), Image.PERSPECTIVE, co, resample=Image.BILINEAR)
        if emit > 0:
            k = 1.0
        elif float(sum(base)) == 0:
            k = min(1.0, self.light.amb + 0.25)
        else:
            k = min(1.3, (sum(shaded) + 1) / (float(sum(base)) + 1))
        if abs(k - 1) > 0.02:
            r, g, b, a = warped.split()
            lut = [min(255, int(i * k)) for i in range(256)]
            warped = Image.merge("RGBA", (r.point(lut), g.point(lut), b.point(lut), a))
        mask = Image.new("L", (bw, bh), 0)
        ImageDraw.Draw(mask).polygon([(p[0] - x0, p[1] - y0) for p in sp], fill=255)
        alpha = ImageChops.multiply(warped.split()[3], mask)
        img.paste(warped.convert("RGB"), (x0, y0), alpha)

    def shadows(self, img, items):
        L = self.L
        if L[1] <= 0.05:
            return
        mask = Image.new("L", (CW, CH), 0)
        md = ImageDraw.Draw(mask)
        for it in items:
            if not it.shadow:
                continue
            v = it.v
            if v[:, 1].max() < 0.05:
                continue
            g = v - L[None, :] * (v[:, 1:2] / L[1])
            hull = _hull(g[:, [0, 2]])
            if len(hull) < 3:
                continue
            poly = np.array([[x, 0.02, z] for x, z in hull])
            sp, _ = self.clip_project(self.to_cam(poly))
            if sp is not None:
                md.polygon([tuple(p) for p in sp], fill=255)
        dark = Image.new("RGB", (CW, CH), tuple(int(255 * (1 - self.light.shadow)) for _ in range(3)))
        shaded = ImageChops.multiply(img, dark)
        img.paste(shaded, (0, 0), mask)

    def render(self, world: World) -> Image.Image:
        lt = self.light
        img = _sky(lt.sky_top, lt.sky_bot).copy()
        d = ImageDraw.Draw(img)
        for g in world.ground:
            self.draw_item(d, img, g, flat=True)
        self.shadows(img, world.items)
        d = ImageDraw.Draw(img)
        vis = []
        for it in world.items:
            c = it.center - self.p
            z = float(c @ self.f)
            if z < -it.radius:
                continue
            vis.append((float(np.dot(c, c)), it))
        # paredes, techos y fondos grandes primero; después todo lo demás (calcomanías y personajes encima)
        back = [v for v in vis if not v[1].shadow and not v[1].decal and v[1].radius > 5]
        rest = [v for v in vis if not (not v[1].shadow and not v[1].decal and v[1].radius > 5)]
        back.sort(key=lambda x: -x[0])
        rest.sort(key=lambda x: -x[0])
        for _, it in back + rest:
            self.draw_item(d, img, it)
        out = img.reduce(SS)
        if world.glows and lt.night:
            out = self.glows(out, world.glows)
        return ImageChops.multiply(out, _vignette(round(lt.vignette, 2)))

    def glows(self, img, glows):
        add = Image.new("RGB", (W, H), (0, 0, 0))
        for g in glows:
            c = self.to_cam(np.array([g.pos], float))[0]
            if c[2] <= NEAR:
                continue
            sx, sy = W / 2 + c[0] / c[2] * self.foc / SS, H / 2 - c[1] / c[2] * self.foc / SS
            r = g.size / c[2] * self.foc / SS
            if r < 2 or sx < -r or sx > W + r or sy < -r or sy > H + r:
                continue
            r = min(r, 900)
            spr = _glow_sprite(int(r), tuple(int(x) for x in g.color))
            add.paste(ImageChops.add(add.crop((int(sx - r), int(sy - r), int(sx - r) + spr.width,
                                               int(sy - r) + spr.height)), spr), (int(sx - r), int(sy - r)))
        return ImageChops.add(img, add)


# ------------------------------------------------------------------ texturas
def _tex(w=512, h=512):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


@lru_cache(maxsize=None)
def face_tex(kind: str, glasses: bool = False) -> Image.Image:
    im = _tex()
    d = ImageDraw.Draw(im)
    ink = (28, 28, 32, 255)
    red = (214, 38, 44, 255)
    lw = 22
    ey = 220
    ex = (170, 342)
    if kind in ("happy", "cheer"):
        for x in ex:
            d.arc([x - 46, ey - 30, x + 46, ey + 50], 200, 340, fill=ink, width=lw)
        d.chord([150, 300, 362, 470], 0, 180, fill=red, outline=ink, width=12)
    elif kind == "wink":
        d.ellipse([ex[0] - 24, ey - 34, ex[0] + 24, ey + 34], fill=ink)
        d.arc([ex[1] - 46, ey - 30, ex[1] + 46, ey + 50], 200, 340, fill=ink, width=lw)
        d.chord([150, 300, 362, 470], 0, 180, fill=red, outline=ink, width=12)
    elif kind == "smile":
        for x in ex:
            d.ellipse([x - 24, ey - 34, x + 24, ey + 34], fill=ink)
        d.arc([156, 270, 356, 420], 20, 160, fill=ink, width=lw)
    elif kind == "worried":
        for x, s in zip(ex, (1, -1)):
            d.ellipse([x - 22, ey - 22, x + 22, ey + 34], fill=ink)
            d.line([x - 44, ey - 52 - 18 * s, x + 44, ey - 52 + 18 * s], fill=ink, width=18)
        pts = [(176 + i * 20, 384 + (12 if i % 2 else -12)) for i in range(9)]
        d.line(pts, fill=ink, width=16, joint="curve")
    elif kind == "scared":
        for x in ex:
            d.ellipse([x - 52, ey - 56, x + 52, ey + 56], fill=(255, 255, 255, 255), outline=ink, width=12)
            d.ellipse([x - 14, ey - 14, x + 14, ey + 14], fill=ink)
        d.ellipse([206, 340, 306, 470], fill=red, outline=ink, width=12)
    elif kind == "sad":
        for x, s in zip(ex, (-1, 1)):
            d.ellipse([x - 22, ey - 22, x + 22, ey + 34], fill=ink)
            d.line([x - 44, ey - 48 - 16 * s, x + 44, ey - 48 + 16 * s], fill=ink, width=18)
        d.arc([166, 370, 346, 500], 200, 340, fill=ink, width=lw)
        d.ellipse([ex[0] - 18, ey + 50, ex[0] + 18, ey + 110], fill=(90, 170, 255, 255))
    elif kind == "angry":
        for x, s in zip(ex, (1, -1)):
            d.ellipse([x - 22, ey - 14, x + 22, ey + 34], fill=ink)
            d.line([x - 48, ey - 56 - 22 * s, x + 48, ey - 56 + 22 * s], fill=ink, width=20)
        d.arc([176, 380, 336, 480], 200, 340, fill=ink, width=lw)
    elif kind == "hungry":
        for x in ex:
            d.ellipse([x - 40, ey - 40, x + 40, ey + 40], fill=(255, 255, 255, 255), outline=ink, width=10)
            d.ellipse([x - 18, ey - 6, x + 18, ey + 30], fill=ink)
        d.rectangle([170, 360, 342, 430], fill=red, outline=ink, width=12)
        d.ellipse([300, 420, 330, 480], fill=(150, 210, 255, 255))
    elif kind == "redeyes":
        for x in ex:
            d.ellipse([x - 40, ey - 34, x + 40, ey + 34], fill=(255, 255, 255, 255), outline=(200, 20, 20, 255), width=8)
            d.ellipse([x - 16, ey - 16, x + 16, ey + 16], fill=(210, 20, 20, 255))
            d.line([x - 40, ey - 4, x - 20, ey + 6], fill=(220, 40, 40, 255), width=5)
        d.line([196, 400, 316, 396], fill=ink, width=16)
    elif kind == "robot":
        for x in ex:
            d.rectangle([x - 44, ey - 26, x + 44, ey + 26], fill=(60, 230, 255, 255), outline=ink, width=8)
        for k in range(5):
            d.rectangle([180 + k * 32, 370, 200 + k * 32, 420], fill=(60, 230, 255, 255))
    elif kind == "sleep":
        for x in ex:
            d.arc([x - 40, ey - 10, x + 40, ey + 30], 20, 160, fill=ink, width=lw)
        d.ellipse([236, 380, 276, 420], fill=ink)
    elif kind == "cry":
        for x in ex:
            d.arc([x - 44, ey - 10, x + 44, ey + 40], 200, 340, fill=ink, width=lw)
            d.rectangle([x - 14, ey + 30, x + 14, ey + 200], fill=(90, 170, 255, 220))
        d.chord([180, 380, 332, 480], 180, 360, fill=red, outline=ink, width=10)
    elif kind == "evil":
        for x, sgn in zip(ex, (1, -1)):
            d.ellipse([x - 22, ey - 10, x + 22, ey + 30], fill=ink)
            d.line([x - 48, ey - 50 - 24 * sgn, x + 48, ey - 50 + 24 * sgn], fill=ink, width=20)
        d.arc([140, 280, 372, 460], 20, 160, fill=ink, width=lw)
    elif kind == "dog":
        for x in (190, 322):
            d.ellipse([x - 26, ey - 30, x + 26, ey + 30], fill=ink)
        d.ellipse([216, 320, 296, 380], fill=ink)
        d.arc([196, 360, 316, 450], 20, 160, fill=ink, width=14)
    else:  # neutral
        for x in ex:
            d.ellipse([x - 22, ey - 30, x + 22, ey + 30], fill=ink)
        d.line([196, 390, 316, 390], fill=ink, width=lw)
    if glasses:
        for x in ex:
            d.rectangle([x - 66, ey - 52, x + 66, ey + 52], outline=ink, width=16)
        d.line([ex[0] + 66, ey, ex[1] - 66, ey], fill=ink, width=14)
    return im


def text_tex(text: str, bg, fg=(255, 255, 255), w=1024, h=256, border=None, size=None) -> Image.Image:
    from engine import font
    im = Image.new("RGBA", (w, h), tuple(bg) + (255,))
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle([0, 0, w - 1, h - 1], outline=tuple(border) + (255,), width=max(6, h // 18))
    s = size or int(h * 0.62)
    f = font(s)
    while f.getlength(text) > w * 0.88 and s > 20:
        s -= 6
        f = font(s)
    d.text((w / 2, h / 2), text, font=f, anchor="mm", fill=tuple(fg) + (255,),
           stroke_width=max(2, s // 14), stroke_fill=(0, 0, 0, 255))
    return im


@lru_cache(maxsize=None)
def stripes_tex(c1, c2, n=6, w=512, h=128) -> Image.Image:
    im = Image.new("RGBA", (w, h), tuple(c1) + (255,))
    d = ImageDraw.Draw(im)
    for k in range(0, n, 2):
        d.rectangle([k * w / n, 0, (k + 1) * w / n, h], fill=tuple(c2) + (255,))
    return im


@lru_cache(maxsize=None)
def window_tex(lit: bool) -> Image.Image:
    im = _tex(256, 256)
    d = ImageDraw.Draw(im)
    frame = (245, 245, 240, 255)
    d.rectangle([0, 0, 255, 255], outline=frame, width=22)
    d.line([128, 0, 128, 255], fill=frame, width=16)
    d.line([0, 128, 255, 128], fill=frame, width=16)
    return im


# ------------------------------------------------------------------ personajes
SKINS = [(250, 216, 178), (226, 180, 140), (186, 132, 96), (120, 84, 60), (245, 245, 245), (255, 220, 120)]


@dataclass
class Char:
    x: float
    z: float
    yaw: float = 0.0                 # 0 = mira hacia +z (a la cámara por defecto)
    shirt: tuple = (230, 80, 70)
    pants: tuple = (60, 70, 110)
    skin: tuple = (250, 216, 178)
    face: str = "smile"
    hat: str | None = None           # party, cap, beanie, chef, hair, puff
    hat_col: tuple = (80, 160, 240)
    glasses: bool = False
    anim: str = "idle"               # idle, walk, cheer, wave, eat, scared, sad, point, jump, shiver
    phase: float = 0.0
    speed: float = 1.0
    scale: float = 1.0
    hold: tuple | None = None        # color de lo que trae en la mano (comida)
    y: float = 0.0


def pose(c: Char, t: float) -> dict:
    tt = t * c.speed + c.phase
    p = dict(armL=0.0, armR=0.0, rollL=0.0, rollR=0.0, legL=0.0, legR=0.0, bob=0.0, tilt=0.0, jitter=0.0, lean=0.0)
    s = math.sin
    a = c.anim
    if a == "idle":
        p.update(bob=0.04 * s(tt * 2.2), armL=0.05 * s(tt * 2.2), armR=-0.05 * s(tt * 2.2), tilt=0.04 * s(tt * 0.9))
    elif a == "walk":
        w = s(tt * 7.0)
        p.update(legL=0.62 * w, legR=-0.62 * w, armL=-0.55 * w, armR=0.55 * w, bob=0.08 * abs(s(tt * 7.0)))
    elif a == "cheer":
        j = abs(s(tt * 6.0))
        p.update(rollL=-2.6 + 0.25 * s(tt * 12), rollR=2.6 - 0.25 * s(tt * 12), bob=0.45 * j, tilt=0.08 * s(tt * 6))
    elif a == "wave":
        p.update(rollR=2.5 + 0.35 * s(tt * 9), bob=0.04 * s(tt * 2.2), tilt=0.06)
    elif a == "eat":
        k = (s(tt * 3.2) * 0.5 + 0.5)
        p.update(armR=1.7 + 0.5 * k, rollR=0.35, bob=0.03 * s(tt * 6.4), tilt=-0.05 * k)
    elif a == "scared":
        p.update(armL=1.3, armR=1.3, rollL=-0.5, rollR=0.5, jitter=0.05 * s(tt * 47), lean=-0.12)
    elif a == "shiver":
        p.update(armL=0.4, armR=0.4, rollL=0.35, rollR=-0.35, jitter=0.035 * s(tt * 53), tilt=0.1)
    elif a == "sad":
        p.update(tilt=-0.28 + 0.03 * s(tt * 1.3), bob=-0.06 + 0.04 * s(tt * 9), armL=0.15, armR=0.15,
                 jitter=0.02 * s(tt * 31), lean=0.12)
    elif a == "point":
        p.update(armR=1.55, bob=0.03 * s(tt * 2.2))
    elif a == "jump":
        j = abs(s(tt * 5.0))
        p.update(bob=0.9 * j, rollL=-1.2 * j - 0.3, rollR=1.2 * j + 0.3, legL=-0.3 * j, legR=0.3 * j)
    elif a == "lie":
        p.update(lean=-1.52, bob=1.9 + 0.03 * s(tt * 1.5), armL=0.1, armR=0.1)
    elif a == "sit":
        p.update(legL=1.5, legR=1.5, armL=0.5, armR=0.5, bob=-1.0 + 0.02 * s(tt * 2), tilt=0.03 * s(tt))
    elif a == "bow":
        p.update(lean=0.55, armL=0.1, armR=0.1, bob=-0.1)
    elif a == "type":
        p.update(armL=1.2 + 0.15 * s(tt * 18), armR=1.2 - 0.15 * s(tt * 18), bob=-1.0, legL=1.5, legR=1.5)
    elif a == "clap":
        p.update(armL=1.3, armR=1.3, rollL=0.45 + 0.35 * s(tt * 16), rollR=-0.45 - 0.35 * s(tt * 16), bob=0.03 * s(tt * 8))
    elif a == "run":
        w = s(tt * 11.0)
        p.update(legL=0.95 * w, legR=-0.95 * w, armL=-0.9 * w, armR=0.9 * w, bob=0.14 * abs(w), lean=0.18)
    elif a == "give":
        p.update(armR=1.45, bob=0.03 * s(tt * 2.2))
    elif a == "zombie":
        w = s(tt * 3.2)
        p.update(armL=1.5, armR=1.5, legL=0.3 * w, legR=-0.3 * w, bob=0.05 * abs(w), tilt=0.12 * s(tt * 1.6), lean=0.1)
    return p


def char_items(c: Char, t: float) -> list:
    p = pose(c, t)
    sc = c.scale
    root = T(c.x + p["jitter"], c.y + p["bob"] * sc, c.z, yaw=c.yaw) * Tf(np.eye(3) * sc)
    body = root * T(pitch=p["lean"])
    out = []
    # piernas (pivote en la cadera, y=2)
    for side, ang in ((-1, p["legL"]), (1, p["legR"])):
        tf = body * T(0.5 * side, 2.0, 0, pitch=-ang) * T(0, -1.0, 0)
        out.append(Item(box_mesh(0.98, 2.0, 0.98), tf, c.pants))
    out.append(Item(box_mesh(2.0, 2.0, 1.0), body * T(0, 3.0, 0), c.shirt))
    # brazos (pivote en el hombro, y=3.85)
    for side, ang, roll in ((-1, p["armL"], p["rollL"]), (1, p["armR"], p["rollR"])):
        tf = body * T(1.5 * side, 3.85, 0, pitch=-ang, roll=roll * (1 if side > 0 else 1)) * T(0, -0.85, 0)
        out.append(Item(box_mesh(0.98, 2.0, 0.98), tf, c.skin, face_colors={"py": c.shirt}))
        if c.hold is not None and side > 0:
            out.append(Item(box_mesh(0.9, 0.7, 0.9), tf * T(0, -1.2, 0.35), c.hold))
    head = body * T(0, 4.62, 0, pitch=p["tilt"] * 0.5, roll=p["tilt"] * 0.3)
    out.append(Item(box_mesh(1.25, 1.22, 1.2), head, c.skin, tex={"pz": face_tex(c.face, c.glasses)}))
    out += hat_items(c, head)
    return out


def hat_items(c: Char, head: Tf) -> list:
    col, h = c.hat_col, c.hat
    if h == "party":
        return [Item(cone_mesh(0.46, 1.05, 8), head * T(0.08, 0.6, 0, roll=-0.12), col),
                Item(box_mesh(0.26, 0.26, 0.26), head * T(-0.05, 1.68, 0, roll=-0.12), (250, 250, 250))]
    if h == "cap":
        return [Item(box_mesh(1.34, 0.36, 1.3), head * T(0, 0.74, 0), col),
                Item(box_mesh(1.16, 0.1, 0.62), head * T(0, 0.6, 0.86), col)]
    if h == "beanie":
        return [Item(box_mesh(1.36, 0.62, 1.32), head * T(0, 0.72, 0), col),
                Item(box_mesh(1.4, 0.22, 1.36), head * T(0, 0.46, 0), tuple(int(x * 0.8) for x in col))]
    if h == "chef":
        return [Item(cyl_mesh(0.6, 0.9, 10), head * T(0, 0.6, 0), (250, 250, 250)),
                Item(cyl_mesh(0.78, 0.4, 10), head * T(0, 1.45, 0), (250, 250, 250))]
    if h == "hair":
        return [Item(box_mesh(1.34, 0.34, 1.3), head * T(0, 0.72, 0), col),
                Item(box_mesh(1.34, 1.0, 0.24), head * T(0, 0.2, -0.66), col)]
    if h == "puff":
        return [Item(cyl_mesh(0.95, 0.5, 12), head * T(0, 0.55, 0), col),
                Item(box_mesh(0.28, 0.28, 0.28), head * T(0, 1.14, 0), (250, 250, 250))]
    return []


# ------------------------------------------------------------------ escenografía
def flat(x0, z0, x1, z1, color, y=0.0) -> Item:
    w, d = x1 - x0, z1 - z0
    return Item(box_mesh(w, 0.02, d), T((x0 + x1) / 2, y, (z0 + z1) / 2), color, shadow=False)


def tile_ground(x0, z0, x1, z1, color, step=40.0) -> list:
    """Piso en losas grandes que se enciman un poco (sin rayas entre ellas)."""
    out = []
    for x in np.arange(x0, x1, step):
        for z in np.arange(z0, z1, step):
            out.append(flat(x - 0.3, z - 0.3, min(x + step, x1) + 0.3, min(z + step, z1) + 0.3, color, y=-0.01))
    return out


def house(x, z, w=10, d=9, h=7, wall=(235, 225, 205), roof=(170, 70, 60), door=(110, 70, 50), yaw=0.0,
          lit=0.0, chimney=True) -> tuple[list, list]:
    """Casa con el frente mirando a +z (yaw 0). Devuelve (items, brillos)."""
    base = T(x, 0, z, yaw=yaw)
    it = [Item(box_mesh(w, h, d), base * T(0, h / 2, 0), wall),
          Item(roof_mesh(w + 1.0, h * 0.45, d + 1.2), base * T(0, h, 0), roof),
          Item(box_mesh(2.2, 3.8, 0.3), base * T(0, 1.9, d / 2 + 0.1), door)]
    win = (255, 214, 120) if lit else (120, 160, 200)
    glows = []
    for sx in (-w / 3.2, w / 3.2):
        it.append(Item(box_mesh(2.4, 2.2, 0.25), base * T(sx, h * 0.55, d / 2 + 0.1), win,
                       tex={"pz": window_tex(bool(lit))}, emit=0.9 * lit, shadow=False))
        if lit:
            glows.append(Glow(tuple(base.apply(np.array([[sx, h * 0.55, d / 2 + 0.6]]))[0]), (120, 90, 30), 3.2 * lit))
    if chimney:
        it.append(Item(box_mesh(1.0, 2.6, 1.0), base * T(w * 0.28, h + 1.6, -d * 0.15), (140, 110, 100)))
    return it, glows


def restaurant(x, z, name, wall, accent, lit=1.0, yaw=0.0, w=12, d=9, h=8) -> tuple[list, list]:
    base = T(x, 0, z, yaw=yaw)
    sign_on = lit > 0.5
    sign_bg = accent if sign_on else tuple(int(c * 0.35) for c in accent)
    it = [Item(box_mesh(w, h, d), base * T(0, h / 2, 0), wall),
          Item(box_mesh(w + 0.6, 0.6, d + 0.6), base * T(0, h + 0.3, 0), tuple(int(c * 0.8) for c in wall)),
          Item(box_mesh(w * 0.86, 2.6, 0.45), base * T(0, h + 2.0, d / 2 - 0.3), sign_bg,
               tex={"pz": _sign(name, sign_bg, sign_on)}, emit=0.95 if sign_on else 0.0),
          Item(box_mesh(2.4, 4.0, 0.3), base * T(0, 2.0, d / 2 + 0.1), (90, 60, 45)),
          Item(box_mesh(w + 0.4, 0.3, 2.6), base * T(0, 5.4, d / 2 + 1.1, pitch=0.32), accent,
               tex={"py": stripes_tex(tuple(accent), (250, 250, 245))}, shadow=True)]
    win = (255, 222, 140) if lit > 0.5 else (60, 70, 90)
    glows = []
    for sx in (-w / 3.1, w / 3.1):
        it.append(Item(box_mesh(3.2, 2.8, 0.25), base * T(sx, 2.6, d / 2 + 0.1), win,
                       tex={"pz": window_tex(True)}, emit=0.9 if lit > 0.5 else 0.0, shadow=False))
        if lit > 0.5:
            glows.append(Glow(tuple(base.apply(np.array([[sx, 2.6, d / 2 + 0.8]]))[0]), (130, 100, 40), 3.6))
    if sign_on:
        glows.append(Glow(tuple(base.apply(np.array([[0, h + 2.0, d / 2 + 0.6]]))[0]),
                          tuple(int(c * 0.55) for c in accent), 7.0))
    return it, glows


@lru_cache(maxsize=None)
def _sign(name, bg, on):
    return text_tex(name, bg, (255, 255, 255) if on else (120, 120, 120), border=(255, 255, 255) if on else None)


def lamp(x, z, on=True, color=(255, 220, 150)) -> tuple[list, list]:
    it = [Item(cyl_mesh(0.18, 7.0, 8), T(x, 0, z), (60, 64, 72)),
          Item(box_mesh(0.9, 0.7, 0.9), T(x, 7.2, z), color if on else (90, 90, 90), emit=0.95 if on else 0, shadow=False)]
    return it, ([Glow((x, 7.2, z), (150, 120, 70), 4.5)] if on else [])


def tree(x, z, s=1.0, leaf=(70, 160, 80)) -> list:
    return [Item(box_mesh(0.9 * s, 3.2 * s, 0.9 * s), T(x, 1.6 * s, z), (120, 84, 56)),
            Item(box_mesh(3.6 * s, 2.6 * s, 3.6 * s), T(x, 4.3 * s, z), leaf),
            Item(box_mesh(2.4 * s, 1.8 * s, 2.4 * s), T(x, 6.2 * s, z, yaw=0.4), tuple(int(c * 1.08) for c in leaf))]


def hill(x, z, w, h, color=(96, 170, 96)) -> Item:
    return Item(roof_mesh(w, h, w * 0.6), T(x, 0, z), color, shadow=False)


def bunting(x0, x1, y, z, n=14, cols=((230, 70, 70), (250, 200, 60), (80, 170, 240), (120, 200, 110), (180, 110, 220))):
    it = [Item(box_mesh(abs(x1 - x0), 0.06, 0.06), T((x0 + x1) / 2, y + 0.1, z), (50, 50, 50), shadow=False)]
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        sag = -0.6 * math.sin(math.pi * (k + 0.5) / n)
        it.append(Item(box_mesh(0.7, 0.8, 0.08), T(x, y + sag - 0.3, z), cols[k % len(cols)], shadow=False))
    return it


def string_lights(x0, x1, y, z, n=10, on=True):
    it, gl = [], []
    pal = [(255, 120, 120), (255, 220, 120), (140, 220, 255), (170, 255, 150)]
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        sag = -0.5 * math.sin(math.pi * (k + 0.5) / n)
        c = pal[k % 4]
        it.append(Item(box_mesh(0.35, 0.35, 0.35), T(x, y + sag, z), c, emit=1.0 if on else 0, shadow=False))
        if on:
            gl.append(Glow((x, y + sag, z), tuple(int(v * 0.45) for v in c), 1.6))
    return it, gl


def food(kind: str, tf: Tf) -> list:
    if kind == "taco":
        return [Item(wedge_mesh(1.4, 0.5, 1.2), tf, (240, 196, 80)), Item(box_mesh(0.9, 0.2, 0.5), tf * T(0, 0.5, -0.1), (90, 190, 80))]
    if kind == "pizza":
        return [Item(wedge_mesh(1.6, 0.25, 1.6), tf, (245, 190, 90)),
                Item(wedge_mesh(1.3, 0.08, 1.3), tf * T(0, 0.25, -0.05), (220, 60, 40))]
    if kind == "dona":
        return [Item(cyl_mesh(0.75, 0.38, 10), tf, (232, 160, 200)), Item(cyl_mesh(0.28, 0.42, 8), tf * T(0, 0.01, 0), (130, 80, 50))]
    if kind == "sushi":
        return [Item(cyl_mesh(0.5, 0.6, 10), tf, (30, 40, 30)), Item(cyl_mesh(0.42, 0.62, 10), tf, (245, 245, 240)),
                Item(cyl_mesh(0.2, 0.64, 8), tf, (250, 130, 90))]
    if kind == "burger":
        return [Item(cyl_mesh(0.8, 0.35, 10), tf, (220, 160, 80)), Item(cyl_mesh(0.85, 0.25, 10), tf * T(0, 0.35, 0), (110, 60, 40)),
                Item(cyl_mesh(0.88, 0.1, 10), tf * T(0, 0.6, 0), (120, 200, 80)), Item(cyl_mesh(0.8, 0.45, 10), tf * T(0, 0.7, 0), (230, 170, 80))]
    if kind == "helado":
        return [Item(cone_mesh(0.45, 1.2, 8), tf * T(pitch=math.pi) * T(0, -1.2, 0), (225, 180, 110)),
                Item(box_mesh(0.9, 0.8, 0.9), tf * T(0, 1.55, 0), (250, 200, 220))]
    if kind == "pastel":
        return [Item(cyl_mesh(1.1, 0.8, 12), tf, (250, 236, 220)), Item(cyl_mesh(1.12, 0.2, 12), tf * T(0, 0.8, 0), (240, 110, 150))]
    return [Item(box_mesh(0.8, 0.8, 0.8), tf, (200, 120, 80))]


FOODS = ["taco", "pizza", "sushi", "burger", "dona", "helado", "pastel"]


# ------------------------------------------------------------------ interiores
INTERIOR = Light(sun=(0.3, 0.9, 0.4), sun_col=(1.0, 0.92, 0.8), amb=0.5, sky_top=(20, 20, 26), sky_bot=(30, 30, 38),
                 fog=(30, 26, 30), fog_start=30, fog_end=90, fog_max=0.5, shadow=0.0, night=True, vignette=0.45, sun_k=0.3)
INTERIOR_MIEDO = Light(sun=(0.3, 0.9, 0.4), sun_col=(0.8, 0.5, 0.6), amb=0.3, sky_top=(10, 4, 8), sky_bot=(20, 6, 10),
                       fog=(20, 4, 10), fog_start=6, fog_end=30, fog_max=0.75, shadow=0.0, night=True, vignette=0.7, sun_k=0.25)


def room(cx, cz, w, d, h, wall, floor, ceil=(230, 228, 220), front=True) -> tuple[list, list]:
    """Cuarto cerrado (piso aparte). Devuelve (piso, paredes y techo)."""
    t = 0.3
    floor_it = [Item(box_mesh(w, 0.02, d), T(cx, 0, cz), floor, shadow=False)]
    walls = [Item(box_mesh(w, h, t), T(cx, h / 2, cz - d / 2), wall, shadow=False),
             Item(box_mesh(t, h, d), T(cx - w / 2, h / 2, cz), tuple(int(c * 0.92) for c in wall), shadow=False),
             Item(box_mesh(t, h, d), T(cx + w / 2, h / 2, cz), tuple(int(c * 0.92) for c in wall), shadow=False),
             Item(box_mesh(w, t, d), T(cx, h, cz), ceil, shadow=False),
             Item(box_mesh(w, 0.5, 0.15), T(cx, 0.25, cz - d / 2 + 0.2), tuple(int(c * 0.6) for c in wall), shadow=False)]
    if front:
        walls.append(Item(box_mesh(w, h, t), T(cx, h / 2, cz + d / 2), wall, shadow=False))
    return floor_it, walls


def bed(x, z, yaw=0.0, sheet=(90, 120, 200)) -> list:
    b = T(x, 0, z, yaw=yaw)
    return [Item(box_mesh(4.2, 1.2, 7), b * T(0, 0.6, 0), (120, 84, 56)),
            Item(box_mesh(4.0, 0.6, 6.6), b * T(0, 1.5, 0.1), sheet),
            Item(box_mesh(3.0, 0.5, 1.2), b * T(0, 2.0, -2.6), (245, 245, 240)),
            Item(box_mesh(4.2, 3.0, 0.4), b * T(0, 1.5, -3.5), (110, 76, 50))]


def desk(x, z, yaw=0.0, screen=None, screen_emit=0.9) -> list:
    b = T(x, 0, z, yaw=yaw)
    it = [Item(box_mesh(5, 0.3, 2.4), b * T(0, 2.6, 0), (150, 110, 80))]
    for sx in (-2.2, 2.2):
        it.append(Item(box_mesh(0.3, 2.6, 2.0), b * T(sx, 1.3, 0), (130, 95, 70)))
    it.append(Item(box_mesh(3.0, 2.0, 0.25), b * T(0, 4.0, -0.6), (30, 30, 36),
                   tex={"pz": screen} if screen is not None else None, emit=screen_emit if screen is not None else 0))
    it.append(Item(box_mesh(0.4, 1.0, 0.3), b * T(0, 3.0, -0.6), (40, 40, 46)))
    it.append(Item(box_mesh(2.2, 0.1, 0.8), b * T(0, 2.8, 0.4), (50, 50, 56)))
    return it


@lru_cache(maxsize=None)
def silhouette_tex(n=1, glow=(255, 214, 120)) -> Image.Image:
    """Ventana iluminada con 1 o 2 siluetas oscuras de bloques."""
    im = Image.new("RGBA", (256, 256), tuple(glow) + (255,))
    d = ImageDraw.Draw(im)
    xs = [128] if n == 1 else [86, 172]
    for x in xs:
        d.rectangle([x - 22, 70, x + 22, 112], fill=(20, 16, 20, 255))
        d.rectangle([x - 36, 116, x + 36, 200], fill=(20, 16, 20, 255))
        d.rectangle([x - 52, 120, x - 38, 196], fill=(20, 16, 20, 255))
        d.rectangle([x + 38, 120, x + 52, 196], fill=(20, 16, 20, 255))
        d.rectangle([x - 34, 200, x + 34, 256], fill=(20, 16, 20, 255))
    frame = (240, 240, 232, 255)
    d.rectangle([0, 0, 255, 255], outline=frame, width=18)
    d.line([0, 128, 255, 128], fill=frame, width=10)
    return im


def portrait(char_kw: dict, bg=(200, 220, 240), face="smile", size=384) -> Image.Image:
    """Foto de un personaje (para cuadros en la pared): se dibuja con el mismo motor."""
    key = (tuple(sorted((k, v) for k, v in char_kw.items() if k != "face")), bg, face, size)
    if key in _PORTRAITS:
        return _PORTRAITS[key]
    lt = Light(sun=(0.4, 0.8, 0.9), sun_col=(1, 1, 1), amb=0.6, sky_top=bg, sky_bot=bg, fog=bg, shadow=0.0, vignette=0.1)
    w = World()
    kw = dict(char_kw)
    kw["face"] = face
    w.items += char_items(Char(0, 0, anim="idle", **kw), 0.0)
    img = Renderer(Camera((0.8, 4.3, 10.5), (0, 3.9, 0), 40), lt).render(w)
    c = img.crop((W // 2 - 380, H // 2 - 380 - 100, W // 2 + 380, H // 2 + 380 - 100)).resize((size, size))
    out = Image.new("RGBA", (size + 40, size + 40), (250, 248, 240, 255))
    out.paste(c, (20, 20))
    _PORTRAITS[key] = out
    return out


_PORTRAITS: dict = {}
