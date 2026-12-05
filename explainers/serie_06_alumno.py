"""Serie Roblox · Video 6: "El alumno pobre que salvó a toda la escuela" (drama / superación).
    python explainers/serie_06_alumno.py [frames | --sin-voz | storyboard]"""
from __future__ import annotations

import math
import random
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from blocky3d import DIA, INTERIOR, TARDE, Camera, Char, Item, Light, T, World, box_mesh, decal, flat, food, tile_ground, tree  # noqa: E402
from historia3d import extra, serie  # noqa: E402
from sets3d import building, interior, panel, phase, render, shot, water, wfind  # noqa: E402

TOMAS = dict(shirt=(168, 168, 160), pants=(120, 90, 60), skin=(186, 132, 96), hat="hair", hat_col=(30, 24, 20))
RICO = dict(shirt=(235, 195, 60), pants=(250, 250, 250), glasses=True)
DIRECTOR = dict(shirt=(40, 50, 80), pants=(40, 50, 80), skin=(250, 216, 178), hat=None, glasses=True)
LLUVIA = Light(sun=(0.3, 0.8, 0.5), sun_col=(0.7, 0.75, 0.85), amb=0.45, sky_top=(70, 80, 96), sky_bot=(130, 140, 150),
               fog=(120, 130, 140), fog_start=20, fog_end=110, fog_max=0.8, shadow=0.2, vignette=0.5)


@lru_cache(maxsize=None)
def escuela():
    w = World()
    w.ground += tile_ground(-120, -120, 120, 120, (110, 185, 95))
    w.ground.append(flat(-24, -10, 24, 14, (200, 190, 175)))
    w.items += building(0, -18, 44, 14, 14, (230, 180, 140), seed=6)
    w.items.append(decal(14, 3, T(0, 12, -10.9), panel([("ESCUELA SAN ROQUE", (255, 255, 255))], bg=(40, 90, 160), w=1024, h=220)))
    w.items += tree(-20, 10, 1.1) + tree(20, 9, 1.0)
    return w


def burla(t, seed=1, cx=0.0, cz=2.0, r=5.0, n=6):
    rng = random.Random(seed)
    out = []
    for k in range(n):
        a = -math.pi * 0.95 + math.pi * 0.9 * k / (n - 1)
        x, z = cx + r * math.cos(a), cz - r * math.sin(a) * 0.8
        out.append(extra(rng, x, z, yaw=math.atan2(cx - x, cz - z), anim=rng.choice(["point", "clap", "jump"]),
                         face="evil", **RICO))
    return out


def s01(t, dur, words):
    tom = Char(0, 2, yaw=0.0, anim="sad", face="sad", **TOMAS)
    ang = 0.35 * math.sin(t * 0.5)
    cam = Camera((13 * math.sin(ang), 11, 2 + 14 * math.cos(ang)), (0, 2.6, 2), 50)
    from blocky3d import handheld
    return render(escuela(), DIA, handheld(cam, t, 0.04), [tom] + burla(t), t)


def s02(t, dur, words):
    rng = random.Random(2)
    ricos = [extra(rng, x, 0, yaw=0.3 * (1 if x < 0 else -1), anim="give", face="happy", hold=(20, 20, 24), **RICO) for x in (-3.5, -1, 1.5)]
    tom = Char(6.5, 4, yaw=-0.5, anim="sad", face="sad", **TOMAS)
    cam = shot(t, dur, Camera((2, 5.6, 21), (1.8, 3.2, 0), 52), Camera((2.5, 5.2, 18), (2, 3.2, 0), 50))
    return render(escuela(), DIA, cam, ricos + [tom], t)


@lru_cache(maxsize=None)
def comedor(full=False):
    w = interior(0, 0, 26, 22, 9, (240, 230, 200), (190, 200, 210))
    for x, z in ((-6, -3), (6, -3), (-6, 5), (6, 5)):
        w.items += [Item(box_mesh(8, 0.3, 2.6), T(x, 2.3, z), (200, 150, 100)), Item(box_mesh(0.4, 2.2, 0.4), T(x - 3.5, 1.1, z), (120, 90, 60)),
                    Item(box_mesh(0.4, 2.2, 0.4), T(x + 3.5, 1.1, z), (120, 90, 60)),
                    Item(box_mesh(8, 0.3, 1.0), T(x, 1.3, z - 1.8), (150, 110, 80)), Item(box_mesh(8, 0.3, 1.0), T(x, 1.3, z + 1.8), (150, 110, 80))]
    for k, kind in enumerate(["pizza", "burger", "taco", "dona"] if full else []):
        w.items += food(kind, T(4 + k * 1.3, 2.45, 5))
    return w


def s03(t, dur, words):
    rng = random.Random(3)
    tom = Char(6, 6.8, yaw=math.pi, anim="sit", face="sad", **TOMAS)
    otros = [extra(rng, -9 + k * 2, -4.8 + (3.6 if k % 2 else 0), yaw=0 if k % 2 == 0 else math.pi, anim="sit", face="happy") for k in range(6)]
    cam = shot(t, dur, Camera((12.5, 6.4, 0.5), (6, 2.6, 6), 50), Camera((11.5, 5.8, 1.5), (6, 2.6, 6), 48))
    return render(comedor(), INTERIOR, cam, [tom] + otros, t, items=food("dona", T(6, 2.45, 5.2)))


@lru_cache(maxsize=None)
def carretera():
    w = World()
    w.ground += tile_ground(-200, -200, 200, 200, (100, 150, 90))
    w.ground.append(flat(-5, -200, 5, 200, (70, 74, 84)))
    for z in range(-150, 150, 30):
        w.items += tree(-17, z, 1.2) + tree(19, z + 12, 1.0)
    return w


def bus(x, z, yaw=0.0):
    b = T(x, 0, z, yaw=yaw)
    it = [Item(box_mesh(4.4, 4.2, 14), b * T(0, 3.1, 0), (245, 190, 30)), Item(box_mesh(4.5, 0.5, 14.1), b * T(0, 1.4, 0), (30, 30, 30))]
    for k in range(5):
        for sx in (-2.23, 2.23):
            it.append(Item(box_mesh(0.05, 1.4, 1.8), b * T(sx, 4.0, -5 + k * 2.4), (60, 90, 120), shadow=False))
    it.append(Item(box_mesh(3.6, 1.6, 0.05), b * T(0, 4.0, 7.02), (60, 90, 120), shadow=False))
    from blocky3d import cyl_mesh
    for sx in (-2.0, 2.0):
        for sz in (-4.5, 4.5):
            it.append(Item(cyl_mesh(0.8, 0.5, 10), b * T(sx + (0.25 if sx < 0 else -0.25), 0.8, sz, roll=math.pi / 2), (20, 20, 20)))
    return it


def s04(t, dur, words):
    z = -30 + 26 * t / dur
    cam = shot(t, dur, Camera((9, 4.5, 14), (0, 3, z), 50), Camera((8, 4.2, 12), (0, 3, z), 50), 0.04)
    return render(carretera(), LLUVIA, cam, [], t, items=bus(0, z, 0.0))


def s05(t, dur, words):
    lvl = 0.3 + 2.4 * min(1.0, t / dur)
    cam = shot(t, dur, Camera((16, 22, 18), (0, 1, 0), 48), Camera((12, 18, 14), (0, 1, 0), 48), 0.03)
    return render(carretera(), LLUVIA, cam, [], t, items=bus(0, 0, 0.3) + [water(lvl, -80, -80, 80, 80)])


def techo(t, scared=True, seed=5):
    rng = random.Random(seed)
    kids = [extra(rng, -1.2 + (k % 2) * 2.4, -4 + k * 1.8, yaw=rng.uniform(-1, 1), anim="scared" if scared else "idle",
                  face="scared" if scared else "happy", y=5.2, scale=0.8) for k in range(5)]
    return kids


def s06(t, dur, words):
    cam = shot(t, dur, Camera((10, 9, 10), (0, 6, 0), 50), Camera((8.5, 8.5, 8), (0, 6, -0.5), 50), 0.05)
    tom = Char(1.0, 4.6, yaw=0.3 + 0.3, face="neutral", anim="idle", y=5.2, scale=0.8, **TOMAS)
    return render(carretera(), LLUVIA, cam, techo(t) + [tom], t, items=bus(0, 0, 0.3) + [water(2.7, -80, -80, 80, 80)])


def s07(t, dur, words):
    tom = Char(1.0, 4.6, yaw=0.6, face="neutral", anim="idle", y=5.2, scale=0.8, **TOMAS)
    cam = shot(t, dur, Camera((4.2, 9.4, 8.6), (1.0, 8.6, 4.6), 44), Camera((3.6, 9.2, 7.6), (1.0, 8.6, 4.6), 42), 0.05)
    return render(carretera(), LLUVIA, cam, techo(t) + [tom], t, items=bus(0, 0, 0.3) + [water(2.7, -80, -80, 80, 80)])


def s08(t, dur, words):
    rng = random.Random(8)
    stones = [Item(box_mesh(2, 3.0, 2), T(6 + k * 3.2, 1.5, 2 + k * 0.6), (130, 120, 110)) for k in range(5)]
    prog = t / dur
    walkers = []
    for k in range(5):
        p = min(1.0, max(0.0, prog * 1.6 - k * 0.15))
        x = 4 + 16 * p
        walkers.append(extra(rng, x, 2 + 3 * p * 0.6 + (k % 2) * 0.4, yaw=math.pi / 2, anim="walk", face="happy", y=3.0, scale=0.8))
    tom = Char(4 + 16 * min(1, prog * 1.9), 2.4, yaw=math.pi / 2, anim="walk", face="happy", y=3.0, scale=0.8, **TOMAS)
    cam = shot(t, dur, Camera((7, 9, 21), (12, 3, 2), 52), Camera((9, 8, 18), (14, 3, 2), 52), 0.04)
    return render(carretera(), LLUVIA, cam, walkers + [tom], t, items=bus(0, 0, 0.3) + [water(2.7, -80, -80, 80, 80)] + stones)


def s09(t, dur, words):
    rng = random.Random(9)
    tom = Char(1.2, 4, yaw=-0.4, anim="cheer" if t > dur * 0.6 else "idle", face="happy", hold=(240, 200, 50), **TOMAS)
    di = Char(-1.4, 3.6, yaw=0.6, anim="give", face="happy", **DIRECTOR)
    fans = [extra(rng, x, 6.5, yaw=math.pi + (0.5 if x > 0 else -0.5), anim="clap", face="happy") for x in (-9, -6, 6, 9)]
    cam = shot(t, dur, Camera((0, 8.5, 22), (0, 3.8, 3), 46), Camera((0, 7.8, 19), (0, 3.8, 3), 44))
    return render(escuela(), DIA, cam, [tom, di] + fans, t)


def s10(t, dur, words):
    rng = random.Random(10)
    tom = Char(6, 6.8, yaw=math.pi, anim="sit", face="happy", **TOMAS)
    amigos = [extra(rng, 6 + dx, 6.8 if dx else 3.2, yaw=math.pi if dx else 0, anim="sit", face="happy")
              for dx in (-2.5, 2.5, -1.5, 1.5)] + [extra(rng, 5, 3.2, yaw=0, anim="sit", face="happy"), extra(rng, 7.5, 3.2, yaw=0, anim="sit", face="happy")]
    cam = shot(t, dur, Camera((6.6, 5.6, -0.6), (6, 3.0, 6), 54), Camera((6.4, 5.4, 0.4), (6, 3.0, 6), 52))
    return render(comedor(True), INTERIOR, cam, [tom] + amigos, t)


def s11(t, dur, words):
    rng = random.Random(11)
    tom = Char(6, 6.8, yaw=math.pi, anim="sit", face="happy", **TOMAS)
    amigos = [extra(rng, 6 + dx, 6.8 if k < 2 else 3.2, yaw=math.pi if k < 2 else 0, anim="sit", face="happy")
              for k, dx in enumerate((-2.5, 2.5, -1.5, 1.5))]
    cam = shot(t, dur, Camera((6, 5, 12), (6, 3, 4), 50), Camera((0, 8.4, 10.5), (5, 2, 1), 56), 0.02)
    return render(comedor(True), INTERIOR, cam, [tom] + amigos, t)


SCENES = [
    ("01_gancho", s01, "Todos se burlaban del alumno más pobre de la escuela… hasta que un día se convirtió en el único *héroe."),
    ("02_marca", s02, "Lo hacían a un lado porque no tenía ropa de marca, ni teléfono *caro…"),
    ("03_comida", s03, "…ni dinero para comprar *comida."),
    ("04_excursion", s04, "Pero durante una excursión, pasó algo *terrible."),
    ("05_inundacion", s05, "El autobús quedó atrapado en una zona *inundada…"),
    ("06_salir", s06, "…y nadie sabía cómo *salir."),
    ("07_excepto", s07, "Todos entraron en pánico… excepto *él."),
    ("08_rescate", s08, "Recordó lo que había aprendido con su papá… y los sacó a *todos."),
    ("09_premio", s09, "Al día siguiente, el director le preguntó qué quería como *recompensa."),
    ("10_solo", s10, "Él respondió: 'Que nadie vuelva a comer *solo.'"),
    ("11_final", s11, "El verdadero valor… no se compra."),
]
DESC = [
    ("Orbiting shot: a poor student in a plain gray shirt stands sad in the school yard while rich kids in gold outfits laugh and point.", "sunny day"),
    ("Rich kids show off black phones; the poor student watches from the side.", "day"),
    ("Cafeteria: he eats alone at an empty table while others laugh together.", "bright interior"),
    ("A yellow school bus drives along a rainy road.", "gray rainy sky"),
    ("Aerial: water rises around the trapped bus.", "rain, gray"),
    ("Kids on the bus roof panic, surrounded by water.", "rain"),
    ("Close-up: the poor student stays calm and determined among panicking kids.", "rain"),
    ("He leads everyone across stepping stones to dry land, one by one.", "rain clearing"),
    ("Next day: the principal gives him a gold medal while students applaud.", "sunny day"),
    ("Cafeteria: now everyone sits with him at his table, laughing, sharing food.", "warm interior"),
    ("Crane up over the full table. Title: EL VERDADERO VALOR NO SE COMPRA.", "warm interior"),
]

if __name__ == "__main__":
    serie("serie_06_alumno", SCENES, DESC, "Video 6 · \"El alumno pobre que salvó a toda la escuela\"", "drama / superación",
          title="EL VERDADERO *VALOR NO SE COMPRA", tense=(3, 7), seed=6,
          sfx=[(0, 0.0, "crowd", 0.6), (0, "héroe", "boom", 0.8), (1, "caro", "ding", 0.5), (2, 0.2, "crowd", 0.5),
               (3, "terrible", "sting", 0.9), (4, "inundada", "riser", 0.6), (5, "salir", "heartbeat", 0.8), (6, "él", "boom", 0.9),
               (7, "todos", "ding", 0.8), (8, 0.3, "crowd", 0.7), (9, "solo", "ding", 0.7)])
