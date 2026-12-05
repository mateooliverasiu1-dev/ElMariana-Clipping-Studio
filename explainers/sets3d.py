"""Escenarios y utilería compartidos por la serie Roblox (todo con bloques, solo CPU)."""
from __future__ import annotations

import math
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

from blocky3d import (DIA, INTERIOR, INTERIOR_MIEDO, MIEDO, NOCHE, TARDE, Camera, Char, Glow, Item, Light, Renderer,
                      T, World, box_mesh, cam_lerp, char_items, cone_mesh, cyl_mesh, decal, flat, handheld, hill,
                      house, lamp, room, roof_mesh, text_tex, tile_ground, tree)
from engine import ease, font

LIGHTS = {"dia": DIA, "tarde": TARDE, "noche": NOCHE, "miedo": MIEDO, "interior": INTERIOR, "interior_miedo": INTERIOR_MIEDO}
ROJO = Light(sun=(0.2, 0.6, 0.5), sun_col=(1.0, 0.4, 0.35), amb=0.35, sky_top=(60, 4, 8), sky_bot=(180, 40, 30),
             fog=(120, 26, 20), fog_start=15, fog_end=90, fog_max=0.85, shadow=0.35, night=True, vignette=0.6, sun_k=0.45)
LIGHTS["rojo"] = ROJO
FUTURO = Light(sun=(0.4, 0.7, 0.5), sun_col=(0.9, 0.95, 1.0), amb=0.45, sky_top=(70, 90, 110), sky_bot=(170, 180, 170),
               fog=(150, 160, 150), fog_start=20, fog_end=120, fog_max=0.8, shadow=0.35, vignette=0.45)
LIGHTS["futuro"] = FUTURO


# ------------------------------------------------------------------ texturas de pantalla y letreros
def panel(lines, bg=(16, 20, 30), fg=(255, 255, 255), w=768, h=480, accent=None, sizes=None) -> Image.Image:
    """Pantalla o cartel con varias líneas de texto (cada línea puede ir en otro color con (texto, color))."""
    im = Image.new("RGBA", (w, h), tuple(bg) + (255,))
    d = ImageDraw.Draw(im)
    if accent:
        d.rectangle([0, 0, w, h // 7], fill=tuple(accent) + (255,))
    n = len(lines)
    for i, ln in enumerate(lines):
        txt, col = (ln if isinstance(ln, tuple) else (ln, fg))
        s = (sizes[i] if sizes else int(h / (n + 1.6)))
        f = font(s)
        while f.getlength(txt) > w * 0.9 and s > 16:
            s -= 4
            f = font(s)
        y = h * (i + 1) / (n + 1) + (h / 14 if accent else 0)
        d.text((w / 2, y), txt, font=f, anchor="mm", fill=tuple(col) + (255,))
    return im


@lru_cache(maxsize=None)
def window_grid_tex(lit_seed=0, night=False) -> Image.Image:
    """Fachada de edificio con ventanas (algunas encendidas de noche)."""
    rng = random.Random(lit_seed)
    im = Image.new("RGBA", (256, 512), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for r in range(10):
        for c in range(4):
            on = night and rng.random() < 0.45
            col = (255, 214, 120, 255) if on else ((40, 50, 70, 255) if night else (150, 190, 220, 255))
            d.rectangle([18 + c * 60, 16 + r * 50, 58 + c * 60, 50 + r * 50], fill=col)
    return im


def building(x, z, w, d, h, color, night=False, seed=0, yaw=0.0) -> list:
    base = T(x, 0, z, yaw=yaw)
    tex = window_grid_tex(seed, night)
    it = Item(box_mesh(w, h, d), base * T(0, h / 2, 0), color, tex={"pz": tex, "px": tex, "nx": tex}, shadow=True)
    return [it, Item(box_mesh(w + 0.6, 0.6, d + 0.6), base * T(0, h + 0.3, 0), tuple(int(c * 0.8) for c in color))]


def city(mood="dia", ruined=False, seed=1) -> World:
    """Avenida con edificios altos a ambos lados (la calle corre a lo largo de z)."""
    lt = LIGHTS[mood]
    night = lt.night
    rng = random.Random(seed)
    w = World()
    w.ground += tile_ground(-200, -200, 200, 200, (90, 100, 96) if not ruined else (96, 104, 90))
    w.ground += [flat(-6, -200, 6, 200, (64, 66, 74)), flat(-9, -200, -6, 200, (180, 178, 172)), flat(6, -200, 9, 200, (180, 178, 172))]
    w.ground += [flat(-0.2, z - 1.5, 0.2, z + 1.5, (230, 220, 120), y=0.005) for z in range(-190, 191, 8)]
    pal = [(170, 180, 200), (200, 190, 170), (150, 170, 190), (210, 200, 210), (120, 140, 160), (190, 170, 150)]
    for side in (-1, 1):
        z = -150
        while z < 60:
            bw = rng.uniform(10, 16)
            h = rng.uniform(18, 46) * (0.6 if ruined else 1)
            col = rng.choice(pal)
            if ruined:
                col = tuple(int(c * 0.75) for c in col)
            w.items += building(side * 15.5, z + bw / 2, 12, bw - 1, h, col, night, rng.randint(0, 99))
            if ruined:
                for _ in range(3):
                    w.items.append(Item(box_mesh(rng.uniform(1, 3), rng.uniform(2, 6), 0.6),
                                        T(side * 9.3, rng.uniform(0, h * 0.7), z + rng.uniform(0, bw)), (70, 140, 70), shadow=False))
            z += bw
    for z in range(-140, 60, 18):
        for side in (-1, 1):
            it, gl = lamp(side * 7.5, z, on=night and not ruined)
            w.items += it
            w.glows += gl
    if ruined:
        for _ in range(6):
            zz = rng.uniform(-80, 20)
            w.items += car(rng.uniform(-4, 4), zz, rng.uniform(0, 6.28), (110, 100, 90))
    return w


def car(x, z, yaw=0.0, color=(30, 30, 36), luxury=False) -> list:
    b = T(x, 0, z, yaw=yaw)
    it = [Item(box_mesh(2.6, 1.0, 5.6), b * T(0, 1.0, 0), color),
          Item(box_mesh(2.3, 0.9, 3.0), b * T(0, 1.95, -0.3), tuple(min(255, int(c * 1.1) + 10) for c in color))]
    glass = (40, 60, 80) if not luxury else (20, 20, 26)
    it += [Item(box_mesh(2.32, 0.6, 0.05), b * T(0, 2.0, 1.22), glass, shadow=False)]
    for sx in (-1.25, 1.25):
        for sz in (-1.8, 1.8):
            it.append(Item(cyl_mesh(0.55, 0.4, 10), b * T(sx + (0.2 if sx < 0 else -0.2), 0.55, sz, roll=math.pi / 2), (20, 20, 20)))
    if luxury:
        it.append(Item(box_mesh(2.64, 0.08, 5.64), b * T(0, 1.2, 0), (230, 190, 60), shadow=False))
    it += [Item(box_mesh(0.5, 0.25, 0.1), b * T(sx, 1.1, 2.82), (255, 250, 220), emit=0.9, shadow=False) for sx in (-0.85, 0.85)]
    return it


def helicopter(x, y, z, t, yaw=0.0, color=(30, 30, 40)) -> list:
    b = T(x, y, z, yaw=yaw)
    rot = t * 25
    return [Item(box_mesh(3.2, 2.6, 5.0), b, color), Item(box_mesh(0.8, 0.8, 5.5), b * T(0, 0.4, -5.0), color),
            Item(box_mesh(3.0, 1.4, 0.1), b * T(0, 0.3, 2.52), (60, 120, 160), shadow=False),
            Item(box_mesh(0.3, 1.0, 0.3), b * T(0, 1.8, 0), (60, 60, 60)),
            Item(box_mesh(11, 0.1, 0.5), b * T(0, 2.3, 0, yaw=rot), (40, 40, 40)),
            Item(box_mesh(0.5, 0.1, 11), b * T(0, 2.3, 0, yaw=rot), (40, 40, 40)),
            Item(box_mesh(0.2, 0.2, 5), b * T(-1.2, -1.6, 0), (50, 50, 50)), Item(box_mesh(0.2, 0.2, 5), b * T(1.2, -1.6, 0), (50, 50, 50))]


def mansion(x, z, mood="dia", lit=False, w=26, d=14, h=12, wall=(245, 242, 232), roof=(60, 60, 70)) -> tuple[list, list]:
    base = T(x, 0, z)
    it = [Item(box_mesh(w, h, d), base * T(0, h / 2, 0), wall), Item(roof_mesh(w + 2, h * 0.35, d + 2), base * T(0, h, 0), roof),
          Item(box_mesh(8, h * 0.8, 4), base * T(0, h * 0.4, d / 2 + 2), wall),
          Item(box_mesh(9, 0.6, 5), base * T(0, h * 0.8, d / 2 + 2.2), tuple(int(c * 0.9) for c in wall)),
          Item(box_mesh(3, 5, 0.3), base * T(0, 2.5, d / 2 + 4.05), (90, 60, 40))]
    for sx in (-3.5, 3.5):
        it.append(Item(cyl_mesh(0.45, h * 0.8, 10), base * T(sx, 0, d / 2 + 4.2), (250, 250, 245)))
    glows = []
    win = (255, 214, 120) if lit else (110, 140, 170)
    for row in (h * 0.3, h * 0.65):
        for sx in (-10, -6.5, 6.5, 10):
            it.append(Item(box_mesh(2.2, 2.6, 0.2), base * T(sx, row, d / 2 + 0.1), win, emit=0.9 if lit else 0, shadow=False))
            if lit:
                glows.append(Glow(tuple(base.apply(np.array([[sx, row, d / 2 + 0.6]]))[0]), (110, 80, 30), 3.0))
    for sx in (-14, 14):
        it += tree(x + sx * 1.1, z + d / 2 + 4, 1.0)
    return it, glows


def mailbox_letters():
    return []


def capsule(x, z, occupied=True, glow=(80, 220, 255), t=0.0, sleeper=None) -> tuple[list, list]:
    it = [Item(cyl_mesh(1.5, 0.6, 12), T(x, 0, z), (70, 80, 96)), Item(cyl_mesh(1.5, 0.6, 12), T(x, 6.2, z), (70, 80, 96)),
          Item(cyl_mesh(1.35, 5.6, 12), T(x, 0.6, z), tuple(int(c * 0.35) for c in glow), emit=0.5, shadow=False)]
    if occupied and sleeper:
        it += char_items(Char(x, z + 0.05, face="sleep", anim="idle", y=0.8, speed=0.3, **sleeper), t)
    return it, [Glow((x, 3.5, z + 1.6), tuple(int(c * 0.5) for c in glow), 3.5)]


@lru_cache(maxsize=None)
def eye_tex(red=True) -> Image.Image:
    im = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([20, 140, 492, 372], fill=(250, 240, 230, 255), outline=(40, 0, 0, 255), width=14)
    d.ellipse([170, 170, 342, 342], fill=(200, 20, 20, 255) if red else (40, 140, 220, 255))
    d.ellipse([226, 200, 286, 312], fill=(10, 0, 0, 255))
    return im


def water(level, x0=-60, z0=-60, x1=60, z1=60) -> Item:
    it = Item(box_mesh(x1 - x0, 0.05, z1 - z0), T((x0 + x1) / 2, level, (z0 + z1) / 2), (60, 120, 170), shadow=False)
    return it


def explosion(x, y, z, k, rng=None) -> tuple[list, list]:
    """Explosión de cubos (k de 0 a 1)."""
    rng = rng or random.Random(5)
    it, gl = [], []
    for i in range(26):
        a, b = rng.uniform(0, 6.28), rng.uniform(0.2, 1.3)
        r = 2 + 14 * ease(k) * rng.uniform(0.5, 1.2)
        p = (x + r * math.cos(a) * math.cos(b), y + r * math.sin(b) - 6 * k * k, z + r * math.sin(a) * math.cos(b))
        col = rng.choice([(255, 140, 40), (255, 200, 60), (90, 90, 90), (200, 60, 30)])
        s = rng.uniform(0.6, 1.6) * (1 - 0.5 * k)
        it.append(Item(box_mesh(s, s, s), T(*p, yaw=i + k * 5, pitch=i * 0.7 + k * 4), col, emit=0.8 if col[0] > 190 else 0, shadow=False))
    gl.append(Glow((x, y, z), (255, 150, 50), 10 + 12 * (1 - k)))
    return it, gl


def smoke(x, y, z, t, n=10, color=(120, 120, 128)) -> list:
    out = []
    for i in range(n):
        ph = (t * 0.4 + i / n) % 1
        s = 1.5 + ph * 4
        out.append(Item(box_mesh(s, s, s), T(x + math.sin(i * 2.1) * 2 * ph, y + ph * 14, z + math.cos(i) * 2 * ph, yaw=i + t),
                        tuple(int(c * (1.1 - ph * 0.4)) for c in color), shadow=False))
    return out


def dog_items(x, z, yaw, t, color=(200, 150, 90), anim="idle", sit=False, scale=0.72) -> list:
    """Perro de bloques original."""
    from blocky3d import Tf
    b = T(x, 0, z, yaw=yaw) * Tf(np.eye(3) * scale)
    wag = 0.6 * math.sin(t * 12)
    step = math.sin(t * 8) * (0.4 if anim == "walk" else 0)
    dark = tuple(int(c * 0.75) for c in color)
    it = [Item(box_mesh(1.6, 1.4, 3.0), b * T(0, 2.0 - (0.4 if sit else 0), 0, pitch=-0.35 if sit else 0), color),
          Item(box_mesh(1.5, 1.4, 1.5), b * T(0, 3.1, 1.7), color, tex={"pz": _dogface()}),
          Item(box_mesh(0.8, 0.6, 0.6), b * T(0, 2.8, 2.6), dark),
          Item(box_mesh(0.4, 0.9, 0.3), b * T(-0.6, 3.9, 1.5, roll=0.3), dark), Item(box_mesh(0.4, 0.9, 0.3), b * T(0.6, 3.9, 1.5, roll=-0.3), dark),
          Item(box_mesh(0.3, 0.3, 1.4), b * T(0, 2.6, -1.8, pitch=0.6, yaw=wag), dark)]
    for i, (sx, sz) in enumerate(((-0.5, 1.0), (0.5, 1.0), (-0.5, -1.0), (0.5, -1.0))):
        ang = step * (1 if i in (0, 3) else -1)
        if sit and sz < 0:
            it.append(Item(box_mesh(0.5, 0.6, 1.2), b * T(sx, 0.4, sz + 0.2), color))
        else:
            it.append(Item(box_mesh(0.5, 1.4, 0.5), b * T(sx, 1.3, sz) * T(pitch=ang) * T(0, -0.6, 0), color))
    return it


@lru_cache(maxsize=None)
def _dogface():
    from blocky3d import face_tex
    return face_tex("dog")


def clock_tex(text="3:00", color=(255, 40, 40)) -> Image.Image:
    return panel([(text, color), ("AM", color)], bg=(10, 10, 12), w=512, h=256, sizes=[150, 60])


# ------------------------------------------------------------------ ayudas de cámara/render
def render(world: World, light, cam, chars=(), t=0.0, items=(), glows=()):
    w = World(ground=world.ground, items=list(world.items) + list(items), glows=list(world.glows) + list(glows))
    for c in chars:
        w.items += char_items(c, t)
    return Renderer(cam, light).render(w)


def shot(t, dur, a, b, hand=0.05, k=None):
    return handheld(cam_lerp(a, b, ease(k if k is not None else t / max(dur, 0.01))), t, hand)


def wfind(words, prefix, default=0.0):
    for w, _, a, _ in words:
        if w.lower().strip("¿¡,.…'\"").startswith(prefix.lower()):
            return a
    return default


def phase(t, cuts):
    """Devuelve (índice del sub-plano, avance 0..1 dentro de él). cuts = [0, c1, c2, ..., dur]."""
    for i in range(len(cuts) - 1):
        if t < cuts[i + 1] or i == len(cuts) - 2:
            return i, min(1.0, max(0.0, (t - cuts[i]) / max(0.1, cuts[i + 1] - cuts[i])))
    return 0, 0.0


def interior(cx, cz, w, d, h, wall, floor, ceil=(230, 228, 220)) -> World:
    wd = World()
    f, walls = room(cx, cz, w, d, h, wall, floor, ceil, front=False)
    wd.ground += f
    wd.items += walls
    return wd


def combine(*worlds) -> World:
    out = World()
    for w in worlds:
        out.ground += w.ground
        out.items += w.items
        out.glows += w.glows
    return out
