"""Serie Roblox · Video 4: "El bebé que podía ver el futuro" (ciencia ficción / suspenso).
    python explainers/serie_04_bebe.py [frames | --sin-voz | storyboard]"""
from __future__ import annotations

import math
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from blocky3d import (DIA, INTERIOR, INTERIOR_MIEDO, TARDE, Camera, Char, Glow, Item, T, World, box_mesh, cyl_mesh, decal,  # noqa: E402
                      flat, house, tile_ground, tree)
from historia3d import serie  # noqa: E402
from sets3d import building, explosion, panel, phase, render, shot, smoke, wfind  # noqa: E402

BEBE = dict(shirt=(250, 230, 140), pants=(250, 230, 140), skin=(250, 216, 178), hat="hair", hat_col=(240, 200, 120), scale=0.5)
PAPA = dict(shirt=(60, 90, 160), pants=(50, 50, 60), skin=(226, 180, 140), hat="hair", hat_col=(50, 34, 26))
MAMA = dict(shirt=(200, 90, 140), pants=(70, 60, 90), skin=(226, 180, 140), hat="hair", hat_col=(120, 60, 30))
WALL = (236, 220, 196)


def reloj(txt):
    return panel([(txt, (30, 30, 30))], bg=(250, 250, 245), w=512, h=512, sizes=[150])


@lru_cache(maxsize=None)
def sala(scary=False, hora="7:42"):
    w = World()
    wall = WALL if not scary else (170, 130, 120)
    w.ground += tile_ground(-120, -160, 120, 60, (110, 185, 95))
    w.ground.append(flat(-8, -7, 8, 7, (170, 120, 80), y=0.01))
    w.items += [Item(box_mesh(0.3, 8, 14), T(-8, 4, 0), wall, shadow=False), Item(box_mesh(0.3, 8, 14), T(8, 4, 0), wall, shadow=False),
                Item(box_mesh(16, 0.3, 14), T(0, 8, 0), (245, 240, 232), shadow=False),
                Item(box_mesh(5, 8, 0.3), T(-5.5, 4, -7), wall, shadow=False), Item(box_mesh(5, 8, 0.3), T(5.5, 4, -7), wall, shadow=False),
                Item(box_mesh(6, 2.5, 0.3), T(0, 1.25, -7), wall, shadow=False), Item(box_mesh(6, 2.0, 0.3), T(0, 7.0, -7), wall, shadow=False),
                Item(box_mesh(6.2, 0.25, 0.5), T(0, 2.5, -7), (250, 250, 250)), Item(box_mesh(0.2, 3.5, 0.4), T(0, 4.25, -7), (250, 250, 250))]
    w.items += [Item(box_mesh(6, 1.4, 2.4), T(-4, 0.7, 3.5), (90, 120, 170)), Item(box_mesh(6, 2.2, 0.8), T(-4, 1.8, 4.5), (80, 110, 160)),
                Item(box_mesh(3.4, 0.25, 2.2), T(2.5, 2.2, -1), (150, 110, 80)), Item(box_mesh(0.3, 2.1, 0.3), T(1.1, 1.05, -1.8), (130, 95, 70)),
                Item(box_mesh(0.3, 2.1, 0.3), T(3.9, 1.05, -0.2), (130, 95, 70))]
    w.items.append(decal(1.7, 1.7, T(-7.8, 5.6, -2.5, yaw=math.pi / 2), reloj(hora)))
    w.items += building(10, -42, 14, 12, 24, (180, 170, 160), seed=4)
    w.items += tree(-10, -20, 1.2)
    return w


def glass(x, y, z, fall=0.0):
    ang = 1.5 * min(1.0, fall * 2)
    yy = y - 2.2 * max(0.0, fall - 0.2) ** 2 * 6 if fall > 0.2 else y
    return [Item(cyl_mesh(0.22, 0.6, 8), T(x + 0.6 * min(1, fall * 2), max(0.0, yy), z, roll=-ang), (180, 220, 240))]


def s01(t, dur, words):
    b = Char(0, 1.0, yaw=-0.8, anim="point", face="worried", **BEBE)
    run = [Char(-4 + 8 * ((t * 0.35 + o) % 1), -3 + 3 * o, yaw=math.pi / 2, anim="run", face="scared", phase=o * 3, **k)
           for o, k in ((0.0, PAPA), (0.5, MAMA))]
    cam = shot(t, dur, Camera((1.5, 2.4, 9), (-2, 2.8, -2), 56), Camera((1.0, 2.0, 6.5), (-2, 2.6, -2), 54))
    return render(sala(), INTERIOR, cam, [b] + run, t)


def s02(t, dur, words):
    b = Char(0, 1.5, yaw=math.pi, anim="point", face="worried", **BEBE)
    pa = Char(-2.4, -2.5, yaw=0.4, anim="clap", face="happy", **PAPA)
    ma = Char(1.8, -2.8, yaw=-0.3, anim="idle", face="happy", **MAMA)
    cam = shot(t, dur, Camera((3.5, 3.2, 9), (-0.3, 2.8, -2), 52), Camera((2.5, 3.0, 8), (-0.3, 2.8, -2), 50))
    return render(sala(), INTERIOR, cam, [b, pa, ma], t)


def s03(t, dur, words):
    hit = wfind(words, "exactamente", dur * 0.6)
    k, lt = phase(t, [0, hit - 0.6 if hit > 1 else dur * 0.4, dur])
    fall = max(0.0, (t - (hit - 0.6)) / 0.8) if k == 1 else 0.0
    b = Char(-1.0, 2.5, yaw=math.pi - 0.6, anim="point", face="neutral", **BEBE)
    if k == 0:
        cam = shot(t, 1, Camera((-3.0, 2.6, 6.5), (2.5, 2.2, -1), 52), Camera((-2.4, 2.4, 5.5), (2.5, 2.2, -1), 50), k=lt)
    else:
        cam = shot(t, 1, Camera((8.0, 3.6, 3.8), (3.9, 1.8, -0.6), 40), Camera((7.6, 3.4, 3.4), (3.9, 1.5, -0.6), 40), 0.03, k=lt)
    return render(sala(), INTERIOR, cam, [b], t, items=glass(3.8, 2.35, -0.6, fall))


def s04(t, dur, words):
    b = Char(0, 1.0, yaw=0.0, anim="shiver", face="cry", **BEBE)
    cam = shot(t, dur, Camera((0.3, 2.6, 4.6), (0, 2.3, 1), 46), Camera((0.2, 2.5, 3.6), (0, 2.3, 1), 46), 0.05)
    return render(sala(True), INTERIOR_MIEDO, cam, [b], t)


def s05(t, dur, words):
    b = Char(0, -2.0, yaw=math.pi, anim="point", face="cry", **BEBE)
    cam = shot(t, dur, Camera((0.9, 3.3, 3.6), (1.2, 0.8, -30), 50), Camera((0.7, 3.2, 2.6), (1.4, 1.0, -30), 48), 0.05)
    return render(sala(True), INTERIOR_MIEDO, cam, [b], t, items=smoke(6, 4, -34, t, 16, (80, 80, 88)),
                  glows=[Glow((6, 6, -34), (170, 70, 20), 10)])


@lru_cache(maxsize=None)
def calle():
    w = World()
    w.ground += tile_ground(-160, -160, 160, 160, (112, 180, 96))
    w.ground += [flat(-160, 6, 160, 14, (72, 76, 86))]
    it, gl = house(-6, -4, wall=WALL, roof=(170, 70, 60))
    w.items += it
    w.items += building(16, -6, 12, 12, 22, (170, 165, 160), seed=5)
    w.items += tree(4, -2, 1.0)
    return w


def s06(t, dur, words):
    z = 2 + 8 * min(1.0, t / dur)
    fam = [Char(-7 + dx, z + dz, yaw=0.15, anim="run", face="scared", phase=dx, **k)
           for dx, dz, k in ((0, 0, PAPA), (1.8, -0.8, MAMA))]
    fam.append(Char(-6.0, z + 0.4, yaw=0.15, anim="run", face="scared", y=2.0, **BEBE))
    cam = shot(t, dur, Camera((2, 4, 24), (-5, 3, 0), 50), Camera((1, 3.6, 21), (-5, 3, 2), 50), 0.06)
    return render(calle(), TARDE, cam, fam, t)


def s07(t, dur, words):
    boom = wfind(words, "explotara", dur * 0.55)
    fam = [Char(-4 + dx, 10, yaw=math.pi - 0.6, anim="scared" if t > boom else "idle", face="scared", **k)
           for dx, k in ((0, PAPA), (2, MAMA))]
    items, gl = [], []
    if t > boom:
        items, gl = explosion(16, 14, -6, min(1.0, (t - boom) / 1.6))
        items += smoke(16, 18, -6, t, 10, (70, 70, 76))
    cam = shot(t, dur, Camera((-9, 4.5, 22), (8, 9, -6), 52), Camera((-8, 4.0, 20), (9, 10, -6), 52), 0.04 if t < boom else 0.25)
    return render(calle(), TARDE, cam, fam, t, items=items, glows=gl)


def s08(t, dur, words):
    pa = Char(-1.5, 10, yaw=0.3, anim="shiver", face="scared", **PAPA)
    ma = Char(1.5, 10.3, yaw=-0.3, anim="shiver", face="scared", **MAMA)
    cam = shot(t, dur, Camera((0, 5.2, 21), (0, 4.4, 10), 46), Camera((0, 5.0, 18.5), (0, 4.4, 10), 46), 0.06)
    return render(calle(), TARDE, cam, [pa, ma], t, glows=[Glow((6, 5, 4), (160, 80, 20), 12)])


def s09(t, dur, words):
    pa = Char(0, -2.0, yaw=0.0, anim="give", face="worried", **PAPA)
    b = Char(0.4, -0.4, yaw=math.pi + 0.2 * math.sin(t * 9) * (t > dur * 0.5), anim="idle", face="neutral", y=2.6, **BEBE)
    cam = shot(t, dur, Camera((6.5, 4.6, 0.2), (0.2, 3.8, -1.2), 46), Camera((5.6, 4.5, -0.2), (0.2, 3.8, -1.2), 44), 0.04)
    return render(sala(), INTERIOR, cam, [pa, b], t)


def s10(t, dur, words):
    k, lt = phase(t, [0, dur * 0.45, dur])
    if k == 0:
        pa = Char(0, -2.0, yaw=0.0, anim="give", face="worried", **PAPA)
        b = Char(0.4, -0.4, yaw=-math.pi / 2, anim="point", face="neutral", y=2.6, **BEBE)
        cam = shot(t, 1, Camera((3.5, 5.0, 5.5), (-2, 4.0, -1), 50), Camera((2.6, 4.8, 4.4), (-3, 4.4, -1.5), 50), k=lt)
        return render(sala(True), INTERIOR_MIEDO, cam, [pa, b], t)
    cam = shot(t, 1, Camera((-4.5, 5.6, -2.5), (-7.8, 5.6, -2.5), 50), Camera((-5.6, 5.6, -2.5), (-7.8, 5.6, -2.5), 50), 0.03, k=lt)
    return render(sala(True), INTERIOR_MIEDO, cam, [], t)


def s11(t, dur, words):
    b = Char(0, 0, yaw=0.0, anim="idle", face="smile", **BEBE)
    cam = shot(t, dur, Camera((0, 2.5, 4.2), (0, 2.3, 0), 44), Camera((0, 2.4, 2.8), (0, 2.3, 0), 44), 0.02)
    return render(sala(True), INTERIOR_MIEDO, cam, [b], t)


SCENES = [
    ("01_gancho", s01, "Este bebé podía predecir el futuro… ¡y su primera predicción fue que su familia estaba en *peligro!"),
    ("02_nadie", s02, "Al principio, nadie le *creyó."),
    ("03_vaso", s03, "Pero cada vez que señalaba algo… pasaba *exactamente eso."),
    ("04_llora", s04, "Una tarde, empezó a llorar sin *parar."),
    ("05_corran", s05, "Señalaba la ventana y repetía una sola palabra: '¡*CORRAN!'"),
    ("06_salen", s06, "Su familia salió corriendo de la casa…"),
    ("07_explosion", s07, "…justo antes de que el edificio vacío de al lado *explotara."),
    ("08_shock", s08, "Todos quedaron en *shock."),
    ("09_cabeza", s09, "Pero cuando su papá le preguntó si todo había terminado… el bebé negó con la *cabeza."),
    ("10_reloj", s10, "Señaló el reloj… y marcaba la hora exacta en que su papá había *nacido."),
    ("11_pregunta", s11, "¿Qué estaba intentando decir?"),
]
DESC = [
    ("Low angle: a blocky baby points at a wall clock while both parents run in panic across the living room.", "warm interior"),
    ("The parents laugh and clap while the baby points seriously.", "warm interior"),
    ("(a) The baby points at a glass on the table; (b) close-up: the glass tips over and falls exactly as predicted.", "warm interior"),
    ("Close-up of the baby crying with big tears, trembling.", "interior turning red"),
    ("From behind the baby pointing at the window: outside, a thick column of smoke rises behind a building.", "red interior, orange glow outside"),
    ("Exterior: the family runs out of the house toward camera, handheld.", "orange sunset"),
    ("Wide shot: the empty building next door explodes into flying cubes and smoke; strong camera shake.", "sunset + fire glow"),
    ("The parents' terrified faces lit by orange firelight.", "fire glow"),
    ("Dad holds the baby and asks; the baby slowly shakes its head.", "warm interior"),
    ("(a) The baby points at the wall; (b) close-up of the wall clock showing 7:42.", "red interior"),
    ("Slow push-in on the baby staring into the camera with a small smile. Title: ¿QUÉ ESTABA INTENTANDO DECIR?", "red"),
]

if __name__ == "__main__":
    serie("serie_04_bebe", SCENES, DESC, "Video 4 · \"El bebé que podía ver el futuro\"", "ciencia ficción / suspenso",
          title="¿QUÉ ESTABA INTENTANDO *DECIR?", tense=(3, 10), seed=4,
          sfx=[(0, "peligro", "sting", 0.9), (1, 0.2, "crowd", 0.5), (2, "exactamente", "slam", 0.6), (3, 0.0, "heartbeat", 0.7),
               (4, "corran", "boom", 0.9), (5, 0.0, "steps", 0.9), (6, "explotara", "boom", 1.2), (7, 0.0, "heartbeat", 0.8),
               (8, "cabeza", "sting", 0.8), (9, "nacido", "boom", 1.0), (10, 0.0, "riser", 0.5)])
