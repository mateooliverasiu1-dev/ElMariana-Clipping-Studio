"""Serie Roblox · Video 2: "Mi mejor amigo era un millonario secreto" (drama / sorpresa).
    python explainers/serie_02_millonario.py [frames | --sin-voz | storyboard]"""
from __future__ import annotations

import math
import random
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from blocky3d import DIA, TARDE, Camera, Char, Item, T, World, box_mesh, decal, food, tile_ground  # noqa: E402
from historia3d import PROTA, extra, serie  # noqa: E402
from sets3d import car, city, combine, helicopter, mansion, panel, phase, render, shot, wfind  # noqa: E402

MAX = dict(shirt=(70, 170, 90), pants=(60, 60, 70), skin=(226, 180, 140), hat="hair", hat_col=(110, 66, 40))
RICO = dict(shirt=(235, 195, 60), pants=(250, 250, 250), hat="hair", hat_col=(240, 220, 120), glasses=True)
CHOFER = dict(shirt=(28, 28, 34), pants=(28, 28, 34), skin=(186, 132, 96), hat="cap", hat_col=(20, 20, 24))
BURGER = (220, 160, 80)


@lru_cache(maxsize=None)
def calle(mood="dia"):
    return city(mood, seed=2)


@lru_cache(maxsize=None)
def casa_grande(mood="dia"):
    w = World()
    w.ground += tile_ground(-120, -120, 120, 120, (110, 185, 95))
    it, gl = mansion(0, -14, mood, lit=(mood != "dia"))
    w.items += it
    w.glows += gl
    from blocky3d import flat
    w.ground.append(flat(-2, -6, 2, 20, (215, 210, 200)))
    return w


def s01(t, dur, words):
    me = Char(-2.2, 6, yaw=math.pi + 0.2, face="scared", **PROTA)
    mx = Char(2.2, 6, yaw=math.pi - 0.2, face="neutral", **MAX)
    y = 22 - 17 * min(1.0, t / dur * 1.3)
    cam = shot(t, dur, Camera((1, 3.4, 22), (0, 7, -10), 56), Camera((0.5, 4.4, 19), (0, 9, -10), 56))
    return render(casa_grande(), DIA, cam, [me, mx], t, items=helicopter(5, y + 2, 2, t, yaw=0.4))


def s02(t, dur, words):
    z = 10 - 6 * t / dur
    me = Char(6.8, z, yaw=math.pi, anim="walk", face="happy", hold=BURGER, **PROTA)
    mx = Char(8.3, z + 0.6, yaw=math.pi, anim="walk", face="happy", hold=BURGER, phase=1, **MAX)
    cam = shot(t, dur, Camera((-4.5, 5.0, z - 7), (7.5, 3.6, z), 50), Camera((-4.0, 4.8, z - 9), (7.5, 3.6, z - 1), 50))
    return render(calle(), DIA, cam, [me, mx], t)


def s03(t, dur, words):
    k, lt = phase(t, [0, wfind(words, "hasta", dur * 0.55), dur])
    rng = random.Random(3)
    if k == 0:
        me = Char(5.6, 0, yaw=math.pi / 2 + 0.3, anim="give", face="happy", hold=(250, 200, 50), **PROTA)
        mx = Char(8.2, 0.5, yaw=-math.pi / 2 - 0.3, anim="idle", face="happy", **MAX)
        cam = shot(t, 1, Camera((2.0, 5.0, 12), (6.9, 3.6, 0), 48), Camera((3.0, 4.8, 10), (6.9, 3.6, 0), 46), k=lt)
        return render(calle(), DIA, cam, [me, mx], t)
    ricos = [extra(rng, 3 + dx, -4 + dz, yaw=0.2, anim=a, face="evil", **RICO)
             for dx, dz, a in ((-1.5, 0, "point"), (1.2, -0.8, "clap"), (3.6, 0.3, "point"))]
    me = Char(4.6, 2.0, yaw=math.pi, anim="point", face="angry", **PROTA)
    mx = Char(5.6, 4.2, yaw=math.pi, anim="shiver", face="worried", **MAX)
    cam = shot(t, 1, Camera((-3, 5.6, 15), (4.5, 3.6, -1), 50), Camera((-1.5, 5.2, 13), (4.5, 3.6, -1), 48), k=lt)
    return render(calle(), DIA, cam, ricos + [me, mx], t)


def s04(t, dur, words):
    zc = -40 + 38 * min(1.0, t / (dur * 0.8))
    me = Char(6.8, 4, yaw=-0.6, face="neutral", **PROTA)
    mx = Char(8.3, 3.2, yaw=-0.7, face="neutral", **MAX)
    cam = shot(t, dur, Camera((5.5, 2.0, 12), (2, 2.2, -10), 54), Camera((5.0, 1.6, 10), (2.5, 1.8, -6), 50), 0.03)
    return render(calle(), DIA, cam, [me, mx], t, items=car(2.6, zc, 0.0, (20, 20, 24), luxury=True))


def s05(t, dur, words):
    cut = wfind(words, "señor", dur * 0.35)
    ch = Char(5.2, -0.5, yaw=math.pi / 2, anim="bow" if t > cut else "idle", face="smile", **CHOFER)
    mx = Char(7.6, -0.2, yaw=-math.pi / 2, face="worried", **MAX)
    me = Char(8.0, 3.2, yaw=-1.9, face="scared", anim="scared" if t > cut else "idle", **PROTA)
    cam = shot(t, dur, Camera((-1.0, 5.6, 14), (6.0, 3.4, -0.5), 52), Camera((0.0, 5.2, 12), (6.2, 3.4, -0.5), 50))
    return render(calle(), DIA, cam, [ch, mx, me], t, items=car(2.6, -2, 0.0, (20, 20, 24), luxury=True))


def s06(t, dur, words):
    me = Char(7.8, 2.6, yaw=math.pi - 0.2, anim="point", face="angry", **PROTA)
    mx = Char(7.4, -1.4, yaw=0.1, anim="sad", face="sad", **MAX)
    cam = shot(t, dur, Camera((1.5, 5.4, 6.5), (7.6, 4.0, 0.6), 50), Camera((2.5, 5.2, 5.6), (7.6, 4.0, 0.6), 48), 0.05)
    return render(calle("tarde"), TARDE, cam, [me, mx], t)


def s07(t, dur, words):
    mx = Char(7.4, -1.4, yaw=0.3, anim="sad", face="cry", **MAX)
    cam = shot(t, dur, Camera((6.4, 4.7, 4.4), (7.4, 4.2, -1.4), 44), Camera((6.8, 4.6, 3.2), (7.4, 4.2, -1.4), 44), 0.04)
    return render(calle("tarde"), TARDE, cam, [mx], t)


def s08(t, dur, words):
    me = Char(6.8, 2 + 6 * t / dur, yaw=0.0, anim="walk", face="neutral", **PROTA)
    mx = Char(7.4, -1.4, yaw=0.0, anim="idle", face="sad", hold=(150, 100, 60), **MAX)
    cam = shot(t, dur, Camera((1.5, 6, -10), (7, 3, 3), 50), Camera((1.0, 5.4, -8), (7, 3, 4), 50), 0.03)
    return render(calle("tarde"), TARDE, cam, [me, mx], t)


NOTA = panel([("Yo también soy", (40, 40, 40)), ("MILLONARIO", (200, 150, 20)), ("Solo quería un", (40, 40, 40)),
              ("amigo de verdad", (40, 40, 40))], bg=(250, 246, 230), w=512, h=640)


def s09(t, dur, words):
    k, lt = phase(t, [0, wfind(words, "solo", dur * 0.5), dur])
    if k == 0:
        cam = Camera((0, 0.6 + 0.4 * lt, 3.6 - 0.8 * lt), (0, 0, 0), 46)
        w = World(items=[Item(box_mesh(8, 0.1, 8), T(0, -0.1, 0), (120, 90, 60), shadow=False),
                         decal(3.0, 3.75, T(0, 0, 0, pitch=-math.pi / 2), NOTA)])
        from blocky3d import Light
        lt_ = Light(sun=(0.3, 0.9, 0.4), sun_col=(1, 0.9, 0.8), amb=0.7, sky_top=(40, 30, 20), sky_bot=(60, 40, 30), fog=(40, 30, 20),
                    shadow=0.0, vignette=0.5)
        return render(w, lt_, cam, [], t)
    me = Char(2.2, 2.0, yaw=0.4, anim="wave", face="wink", **PROTA)
    cam = shot(t, 1, Camera((6.5, 4.8, 13), (1.6, 2.8, 1), 50), Camera((6.0, 4.6, 11), (1.6, 3.0, 1), 48), k=lt)
    return render(calle("tarde"), TARDE, cam, [me], t, items=car(0.2, 0.5, 0.15, (230, 190, 60), luxury=True))


def s10(t, dur, words):
    me = Char(3.2, 3.0, yaw=-0.3, anim="wave", face="happy", **PROTA)
    mx = Char(-3.2, 3.0, yaw=0.3, anim="wave", face="happy", **MAX)
    cam = shot(t, dur, Camera((0, 4, 16), (0, 5, -10), 54), Camera((0, 9, 22), (0, 7, -10), 54), 0.03)
    return render(casa_grande("tarde"), TARDE, cam, [me, mx], t, items=helicopter(0, 18, -4, t))


SCENES = [
    ("01_gancho", s01, "Mi mejor amigo fingió ser pobre durante cinco años… ¡pero era dueño de toda la *ciudad!"),
    ("02_todo", s02, "Siempre compartíamos *todo."),
    ("03_defendia", s03, "Yo le prestaba dinero, lo invitaba a comer… y hasta lo defendía de los niños *ricos."),
    ("04_auto", s04, "Pero un día, un hombre llegó en un auto de *lujo…"),
    ("05_avion", s05, "…y le dijo: 'Señor, su avión privado está *listo.'"),
    ("06_mentido", s06, "Le pregunté por qué me había *mentido."),
    ("07_dinero", s07, "Él me dijo: 'Quería saber si alguien podía quererme sin conocer mi *dinero.'"),
    ("08_caja", s08, "Pero antes de irme, le dejé una *nota…"),
    ("09_millonario", s09, "Decía: 'Yo también soy *millonario. Solo quería encontrar un amigo de *verdad.'"),
    ("10_pregunta", s10, "¿Quién engañó a quién?"),
]
DESC = [
    ("Low wide shot: the boy (red hoodie, teal cap) and his friend (green hoodie, brown hair) in front of a giant white mansion while a black helicopter lands; slow crane up.", "sunny day"),
    ("Side tracking shot of both friends walking down a city sidewalk eating burgers, laughing.", "day, city"),
    ("(a) The boy hands a gold coin to his friend; (b) rich kids in gold outfits point and laugh, the boy stands in front of his friend to defend him.", "day"),
    ("Low angle: a black luxury car with gold trim drives down the avenue toward camera and stops.", "day"),
    ("A chauffeur in a black suit bows to the friend; the boy's face turns to shock.", "day"),
    ("Close two-shot: the boy points, angry; the friend looks down.", "orange sunset"),
    ("Close-up of the friend crying, tears streaming.", "orange sunset"),
    ("The boy walks away down the sidewalk; the friend holds a small box.", "sunset"),
    ("(a) Top-down close-up of a handwritten note: 'Yo también soy MILLONARIO'; (b) the boy winks next to a golden luxury car.", "warm sunset"),
    ("Both friends wave in front of the mansion as the helicopter flies above; crane up. Big title: ¿QUIÉN ENGAÑÓ A QUIÉN?", "sunset"),
]

if __name__ == "__main__":
    serie("serie_02_millonario", SCENES, DESC, "Video 2 · \"Mi mejor amigo era un millonario secreto\"", "drama / traición / sorpresa",
          title="¿QUIÉN ENGAÑÓ A *QUIÉN?", seed=2,
          sfx=[(0, 0.0, "riser", 0.6), (0, "ciudad", "boom", 0.9), (2, "hasta", "crowd", 0.6), (3, "lujo", "sting", 0.7),
               (4, "señor", "ding", 0.6), (5, "mentido", "heartbeat", 0.7), (8, "millonario", "boom", 1.0), (9, 0.0, "sting", 0.8)])
