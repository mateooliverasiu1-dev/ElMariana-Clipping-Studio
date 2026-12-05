"""Serie Roblox · Video 7: "Compré una casa por un dólar y descubrí algo aterrador" (misterio / terror).
    python explainers/serie_07_casa.py [frames | --sin-voz | storyboard]"""
from __future__ import annotations

import math
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from blocky3d import (INTERIOR, INTERIOR_MIEDO, NOCHE, TARDE, Camera, Char, Glow, Item, T, World, box_mesh, decal, flat,  # noqa: E402
                      tile_ground)
from historia3d import PROTA, serie  # noqa: E402
from sets3d import capsule, interior, mansion, panel, phase, render, shot, water, wfind  # noqa: E402

VENDEDOR = dict(shirt=(30, 30, 36), pants=(30, 30, 36), skin=(200, 200, 205), hat="cap", hat_col=(15, 15, 18))
COPIA = dict(PROTA, skin=(222, 210, 200))


@lru_cache(maxsize=None)
def exterior(mood="tarde"):
    w = World()
    w.ground += tile_ground(-120, -120, 120, 120, (100, 150, 90) if mood == "tarde" else (40, 70, 50))
    w.ground.append(flat(-2, -6, 2, 22, (200, 196, 186)))
    it, gl = mansion(0, -14, mood, lit=(mood != "tarde"), wall=(214, 206, 190), roof=(70, 50, 60))
    w.items += it
    w.glows += gl
    w.items += [Item(box_mesh(0.3, 2.4, 0.3), T(6, 1.2, 8), (110, 80, 60)),
                decal(3.2, 2.0, T(6, 3.2, 8.2), panel([("SE VENDE", (40, 40, 40)), ("$1", (200, 30, 30))], bg=(250, 246, 230), w=512, h=320))]
    return w


def s01(t, dur, words):
    me = Char(-1.5, 6, yaw=0.5, anim="idle", face="happy", **PROTA)
    ve = Char(1.6, 6.5, yaw=-0.6, anim="give", face="smile", hold=(230, 200, 60), **VENDEDOR)
    cam = shot(t, dur, Camera((5, 4, 24), (1, 5, -6), 54), Camera((4, 4.4, 19), (1, 4.6, -4), 52))
    return render(exterior(), TARDE, cam, [me, ve], t)


def s02(t, dur, words):
    me = Char(0, 6, yaw=0.0, anim="cheer", face="happy", **PROTA)
    cam = shot(t, dur, Camera((0, 3, 17), (0, 6, -10), 56), Camera((0, 2.6, 14), (0, 7, -10), 56))
    return render(exterior(), TARDE, cam, [me], t)


@lru_cache(maxsize=None)
def cine():
    w = interior(0, 0, 20, 20, 9, (60, 20, 30), (80, 30, 40))
    w.items.append(decal(14, 6, T(0, 5.2, -9.8), panel([("▶", (255, 255, 255))], bg=(60, 90, 140), w=768, h=330), emit=1.0))
    for r in range(3):
        for c in range(5):
            w.items.append(Item(box_mesh(2.4, 2.0, 2.0), T(-6 + c * 3, 1.0, 0 + r * 3.5), (170, 30, 40)))
    w.glows.append(Glow((0, 5, -8), (60, 80, 120), 10))
    return w


@lru_cache(maxsize=None)
def labo():
    w = interior(0, 0, 20, 20, 9, (40, 50, 60), (60, 66, 72))
    for x in (-5, 0, 5):
        it, gl = capsule(x, -5, occupied=False)
        w.items += it
        w.glows += gl
    return w


def s03(t, dur, words):
    cuts = [0, wfind(words, "cine", dur * 0.3), wfind(words, "garaje", dur * 0.45), wfind(words, "hasta", dur * 0.6), dur]
    k, lt = phase(t, cuts)
    if k == 0:
        me = Char(0, 0, yaw=0.0, anim="jump", face="happy", **PROTA)
        cam = shot(t, 1, Camera((0, 8, 14), (0, 1, -2), 54), Camera((0, 7, 12), (0, 1, -2), 54), k=lt)
        return render(exterior(), TARDE, cam, [me], t, items=[water(0.15, -6, -6, 6, 4)])
    if k == 1:
        me = Char(1.5, 6.5, yaw=math.pi, anim="sit", face="happy", **PROTA)
        cam = shot(t, 1, Camera((4, 6, 12), (0, 4, -9), 56), Camera((3, 5.6, 10), (0, 4.5, -9), 56), k=lt)
        return render(cine(), INTERIOR, cam, [me], t)
    if k == 2:
        from sets3d import car
        cam = shot(t, 1, Camera((8, 4, 10), (0, 1.5, 0), 50), Camera((6, 3.6, 8), (0, 1.5, 0), 50), k=lt)
        return render(interior(0, 0, 20, 20, 8, (150, 150, 150), (110, 110, 115)), INTERIOR, cam, [], t,
                      items=car(-2.5, 0, 0.2, (200, 30, 30)) + car(3, 0, -0.2, (30, 60, 200)))
    me = Char(0, 3, yaw=0.0, anim="cheer", face="happy", **PROTA)
    cam = shot(t, 1, Camera((2, 6, 13), (0, 3.6, -4), 54), Camera((1, 5.4, 11), (0, 3.6, -4), 52), k=lt)
    return render(labo(), INTERIOR, cam, [me], t)


@lru_cache(maxsize=None)
def sotano(open_ang=0.0):
    w = interior(0, 0, 14, 16, 8, (70, 64, 60), (60, 56, 52))
    for k in range(6):
        w.items.append(Item(box_mesh(5, 0.6 + k * 0.7, 1.3), T(3.5, (0.6 + k * 0.7) / 2, 6.5 - k * 1.3), (110, 90, 70)))
    w.items += [Item(box_mesh(4.4, 6.0, 0.5), T(-1.0, 3.0, -7.8), (90, 96, 104)),
                Item(box_mesh(3.6, 5.4, 0.3), T(-2.8, 2.7, -7.4, yaw=open_ang) * T(1.8, 0, 0), (120, 126, 134)),
                Item(box_mesh(0.6, 0.6, 0.3), T(-1.0, 6.4, -7.4), (255, 40, 40), emit=1.0)]
    w.glows.append(Glow((-1.0, 6.4, -7.0), (160, 20, 20), 3))
    return w


def s04(t, dur, words):
    knocks = [wfind(words, "golpes", dur * 0.5) + k * 0.38 for k in range(3)]
    sh = 0.25 if any(0 <= t - k < 0.12 for k in knocks) else 0.03
    cam = shot(t, dur, Camera((2.5, 4.6, 6.5), (-1, 3.2, -7.8), 50), Camera((1.5, 4.2, 3.0), (-1, 3.2, -7.8), 48), sh)
    return render(sotano(), INTERIOR_MIEDO, cam, [], t)


def s05(t, dur, words):
    k = min(1.0, t / dur)
    me = Char(3.5, 6.0 - 6 * k, yaw=math.pi, anim="walk", speed=0.6, face="worried", y=4.0 * (1 - k), hold=(255, 240, 160), **PROTA)
    cam = shot(t, dur, Camera((-4.5, 5.4, -4.5), (3.5, 4.2, 3.5), 54), Camera((-3.5, 5.0, -5.5), (3.5, 3.2, 1.0), 54), 0.04)
    return render(sotano(), INTERIOR_MIEDO, cam, [me], t, glows=[Glow((3.5, 3, 5 - 6 * k), (120, 110, 80), 2.4)])


@lru_cache(maxsize=None)
def sala_igual(scary=False):
    w = interior(0, -40, 16, 16, 8, (210, 200, 176) if not scary else (130, 100, 100), (140, 104, 76))
    w.items += [Item(box_mesh(6, 1.4, 2.4), T(-4, 0.7, -45), (100, 120, 150)), Item(box_mesh(6, 2.4, 0.8), T(-4, 1.9, -46), (90, 110, 140)),
                Item(box_mesh(2.4, 0.4, 2.4), T(2, 1.6, -42), (110, 80, 60)), Item(box_mesh(2.2, 4.4, 0.4), T(2, 2.2, -43.3), (110, 80, 60))]
    w.items += [Item(box_mesh(0.6, 0.6, 0.6), T(5, 5.8, -47), (255, 220, 150), emit=1.0)]
    for k in range(6):
        w.items.append(Item(box_mesh(2.5, 0.05, 2.5), T(-6 + k * 2.4, 7.8, -47.5, roll=0.5), (200, 200, 200), shadow=False))
    return w


def s06(t, dur, words):
    ang = -1.6 * min(1.0, t / (dur * 0.4))
    cam = shot(t, dur, Camera((-3.0, 4.8, 3.0), (-0.5, 3.0, -9), 52), Camera((-2.6, 4.6, 1.5), (-0.5, 3.0, -9), 50), 0.03)
    me = Char(1.8, -4.2, yaw=math.pi + 0.45, anim="scared" if ang < -0.4 else "idle", face="scared", hold=(255, 240, 160), **PROTA)
    w = sotano(round(ang, 1))
    if ang < -0.4:
        w2 = sala_igual()
        from sets3d import combine
        w = combine(w, World(ground=[], items=[Item(box_mesh(3.4, 5.2, 0.05), T(-1.0, 2.7, -7.85),
                                                    (230, 210, 170), emit=0.6, shadow=False)], glows=[]))
        w.glows.append(Glow((-1, 3, -8.2), (150, 120, 70), 5))
    return render(w, INTERIOR_MIEDO, cam, [me], t)


def s07(t, dur, words):
    co = Char(2, -42.6, yaw=math.pi, anim="sit", face="neutral", y=0.6, **COPIA)
    cam = shot(t, dur, Camera((3, 5, -32.5), (2, 3.0, -43), 50), Camera((2.6, 4.6, -35), (2, 3.0, -43), 48), 0.03)
    return render(sala_igual(), INTERIOR, cam, [co], t)


def s08(t, dur, words):
    co = Char(2, -42.6, yaw=0.0, anim="sit", face="neutral", y=0.6, **COPIA)
    cam = shot(t, dur, Camera((2.6, 3.6, -36.5), (2, 3.4, -42.6), 44), Camera((2.3, 3.5, -38.0), (2, 3.4, -42.6), 44), 0.04)
    return render(sala_igual(True), INTERIOR_MIEDO, cam, [co], t)


def s09(t, dur, words):
    co = Char(2, -42.6, yaw=0.0, anim="sit", face="neutral", y=0.6, **COPIA)
    me = Char(-1.5, -36.5, yaw=math.pi + 0.3, anim="shiver", face="scared", hold=(255, 240, 160), **PROTA)
    cam = shot(t, dur, Camera((-6, 6, -32), (1, 3, -42), 52), Camera((-5, 5.4, -33.5), (1, 3, -42), 50), 0.03)
    return render(sala_igual(True), INTERIOR_MIEDO, cam, [co, me], t)


def s10(t, dur, words):
    co = Char(2, -42.6, yaw=0.0, anim="sit", face="evil", y=0.6, **COPIA)
    cam = shot(t, dur, Camera((2.2, 3.5, -38.6), (2, 3.4, -42.6), 42), Camera((2.1, 3.45, -39.5), (2, 3.4, -42.6), 40), 0.05)
    return render(sala_igual(True), INTERIOR_MIEDO, cam, [co], t)


def s11(t, dur, words):
    slam = wfind(words, "cerró", dur * 0.4)
    me = Char(-1.5, -36.5, yaw=0.3 if t > slam else math.pi + 0.3, anim="scared", face="scared", **PROTA)
    dark = t > slam + 0.15
    cam = shot(t, dur, Camera((1, 5, -45), (-1, 3.6, -33), 52), Camera((0.6, 4.8, -44), (-1, 3.6, -33), 50), 0.04 if not dark else 0.2)
    from blocky3d import INTERIOR_MIEDO as IM
    return render(sala_igual(True), IM, cam, [me], t, items=[Item(box_mesh(4, 6, 0.3), T(-1, 3, -32.2), (90, 96, 104))] if dark else [])


def s12(t, dur, words):
    cam = shot(t, dur, Camera((0, 6, 22), (0, 6, -10), 54), Camera((0, 7, 30), (0, 7, -10), 54), 0.02)
    return render(exterior("noche"), NOCHE, cam, [Char(6.8, 8.4, yaw=0.3, anim="wave", face="evil", **VENDEDOR)], t)


SCENES = [
    ("01_gancho", s01, "Compré esta mansión por solo un *dólar… pero el vendedor me hizo prometer que *nunca abriría el sótano."),
    ("02_oferta", s02, "Al principio, pensé que era la mejor oferta de mi *vida."),
    ("03_cuartos", s03, "Tenía alberca, cine, garaje… ¡y hasta un *laboratorio!"),
    ("04_golpes", s04, "Pero todas las noches, escuchaba tres *golpes en el sótano."),
    ("05_bajar", s05, "Una noche, decidí descubrir qué había *detrás."),
    ("06_igual", s06, "Abrí la puerta… y encontré otra casa exactamente *igual."),
    ("07_sentado", s07, "En medio de ella, había alguien *sentado."),
    ("08_yo", s08, "Era… *yo."),
    ("09_esperando", s09, "Pero parecía llevar años *esperándome."),
    ("10_reemplazo", s10, "Me dijo: 'Por fin alguien vino a *reemplazarme.'"),
    ("11_puerta", s11, "Y entonces, la puerta se cerró detrás de *mí."),
    ("12_pregunta", s12, "¿Quién era el vendedor?"),
]
DESC = [
    ("A pale seller in a black suit hands a key to the boy in front of a huge old mansion with a 'SE VENDE $1' sign.", "orange sunset"),
    ("Low angle: the boy jumps with joy in front of the mansion.", "sunset"),
    ("Fast cuts: pool, private cinema, garage with two cars, a lab with glowing capsules.", "bright interiors"),
    ("Basement: a heavy metal door with a red light; the camera shakes with each of three knocks.", "dark, red light"),
    ("The boy walks down the basement stairs with a flashlight.", "dark"),
    ("The metal door opens and warm light floods out: another identical living room.", "warm light spilling"),
    ("Inside the identical room someone sits on a chair with his back to us.", "warm dim interior, cobwebs"),
    ("Reveal: the seated figure is the boy himself, slightly paler.", "red"),
    ("Wide: the boy trembling in front of his seated copy, dust everywhere.", "red"),
    ("Close-up of the copy smiling evilly.", "red"),
    ("Reverse shot: the door slams shut behind the boy, darkness.", "red to black"),
    ("Exterior night: the seller waves from the lawn; slow pull back from the mansion. Title: ¿QUIÉN ERA EL VENDEDOR?", "night"),
]

if __name__ == "__main__":
    serie("serie_07_casa", SCENES, DESC, "Video 7 · \"Compré una casa por un dólar y descubrí algo aterrador\"", "misterio / terror",
          title="¿QUIÉN ERA EL *VENDEDOR?", tense=(3, 11), seed=7,
          sfx=[(0, "nunca", "sting", 0.8), (1, "vida", "ding", 0.6), (2, "laboratorio", "boom", 0.6), (3, "golpes", "knock", 1.2),
               (4, 0.0, "steps", 0.8), (5, 0.1, "slam", 0.5), (5, "igual", "sting", 0.9), (7, "yo", "boom", 1.0),
               (8, 0.0, "heartbeat", 0.8), (9, "reemplazarme", "sting", 1.0), (10, "cerró", "slam", 1.2), (11, 0.0, "boom", 0.9)])
