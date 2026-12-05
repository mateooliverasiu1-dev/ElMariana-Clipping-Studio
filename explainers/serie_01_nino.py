"""Serie Roblox · Video 1: "El niño que nunca salía de su casa" (misterio / suspenso).

    python explainers/serie_01_nino.py             -> video (voz Alex chistosa + tu canción)
    python explainers/serie_01_nino.py frames      -> fotogramas de muestra
    python explainers/serie_01_nino.py --sin-voz   -> vista previa sin voz
Storyboard: storyboards/01_nino_casa.md
"""
from __future__ import annotations

import math
import random
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import engine as E  # noqa: E402
from blocky3d import (DIA, INTERIOR, INTERIOR_MIEDO, MIEDO, NOCHE, TARDE, Camera, Char, Glow, Item, Renderer, T,  # noqa: E402
                      World, bed, box_mesh, cam_lerp, char_items, decal, desk, flat, handheld, hill, house, lamp,
                      portrait, room, silhouette_tex, tile_ground, tree)
from historia3d import PROTA, Story, extra  # noqa: E402

ease = E.ease
KID_HOUSE = 0.0                       # casa del niño (x)
WIN = (KID_HOUSE - 3.125, 3.85, -7.75)  # ventana izquierda de su casa
ROOM_Z = -60.0                        # el cuarto está "en otro lado" del mundo
KID = dict(PROTA, scale=0.78)         # el niño: idéntico al protagonista, más bajito


# ------------------------------------------------------------------ escenarios
@lru_cache(maxsize=None)
def barrio(mood: str, sil: int) -> World:
    lt = {"dia": DIA, "tarde": TARDE, "noche": NOCHE, "miedo": MIEDO}[mood]
    night = lt.night
    w = World()
    grass = {"dia": (112, 188, 96), "tarde": (118, 158, 92), "noche": (48, 92, 60), "miedo": (46, 56, 48)}[mood]
    w.ground += tile_ground(-160, -160, 160, 160, grass)
    w.ground += [flat(-160, -4, 160, 4, (70, 74, 84)), flat(-160, 4, 160, 7, (200, 198, 192)),
                 flat(-160, -7, 160, -4, (200, 198, 192)), flat(KID_HOUSE - 1.2, -8, KID_HOUSE + 1.2, -7, (180, 176, 170))]
    w.ground += [flat(x - 1.4, -0.2, x + 1.4, 0.2, (232, 222, 120), y=0.005) for x in range(-150, 151, 8)]
    for x, wall, roof in ((-28, (230, 214, 190), (150, 70, 60)), (-14, (200, 222, 240), (70, 100, 150)),
                          (14, (236, 232, 200), (110, 140, 80)), (28, (240, 210, 220), (130, 80, 110))):
        it, gl = house(x, -12.5, wall=wall, roof=roof, lit=0.9 if night else 0.0)
        w.items += it
        w.glows += gl
    # la casa del niño: oscura, cortinas cerradas
    it, gl = house(KID_HOUSE, -12.5, wall=(112, 104, 128), roof=(58, 48, 66), door=(60, 40, 40), lit=0.0, chimney=True)
    w.items += it
    if sil:
        w.items.append(decal(2.3, 2.1, T(*WIN), silhouette_tex(sil, (255, 200, 110)), emit=1.0))
        if night:
            w.glows.append(Glow((WIN[0], WIN[1], WIN[2] + 0.6), (150, 100, 40), 3.6))
    w.items += [Item(box_mesh(0.3, 1.6, 0.3), T(KID_HOUSE + 2.6, 0.8, -6.2), (90, 70, 60)),
                Item(box_mesh(1.0, 0.8, 1.4), T(KID_HOUSE + 2.6, 1.9, -6.2), (60, 60, 70))]   # buzón
    for x in (-21, -7, 7, 21):
        w.items += tree(x, -10, 0.8, (60, 140, 70) if not night else (40, 90, 55))
    for x in (-24, -8, 8, 24):
        it, gl = lamp(x, 5.6, on=night)
        w.items += it
        w.glows += gl
    for k, x in enumerate((-120, -60, 0, 60, 120)):
        w.items.append(hill(x, -125, 80, 22 + 8 * (k % 2), (96, 170, 96) if not night else (34, 58, 48)))
    return w


PHOTO_BGS = [(200, 220, 240), (240, 210, 200), (210, 240, 210), (240, 236, 200), (220, 210, 240), (200, 235, 235)]
PHOTO_FACES = ["happy", "smile", "neutral", "wink", "smile", "happy"]


@lru_cache(maxsize=None)
def cuarto(scary: bool, door_ang: float = 0.0) -> World:
    """Habitación del niño: paredes tapizadas de fotos del protagonista."""
    cz = ROOM_Z
    w = World()
    floor, walls = room(0, cz, 14, 13, 8, (70, 84, 104) if not scary else (60, 40, 50), (120, 92, 70), front=False)
    w.ground += floor
    w.items += walls
    # pared del frente con puerta (hueco a la derecha)
    fz = cz + 6.5
    w.items += [Item(box_mesh(8.0, 8, 0.3), T(-3.0, 4, fz), (70, 84, 104), shadow=False),
                Item(box_mesh(3.0, 8, 0.3), T(5.5, 4, fz), (70, 84, 104), shadow=False),
                Item(box_mesh(3.0, 2.6, 0.3), T(2.5, 6.7, fz), (70, 84, 104), shadow=False)]
    # hoja de la puerta (bisagra en x=1)
    w.items.append(Item(box_mesh(2.9, 5.3, 0.25), T(1.0, 2.65, fz, yaw=door_ang) * T(1.45, 0, 0), (110, 74, 50), shadow=False))
    # fotos
    k = 0
    for row, y in enumerate((6.4, 4.6, 2.8)):
        for col in range(6):
            x = -5.6 + col * 2.25 + (0.3 if row % 2 else 0)
            tex = portrait(PROTA, PHOTO_BGS[k % 6], PHOTO_FACES[(k * 5) % 6], 256)
            w.items.append(decal(1.55, 1.55, T(x, y, cz - 6.3, roll=0.06 * math.sin(k * 2.7)), tex))
            k += 1
    for row, y in enumerate((6.2, 4.4)):
        for col in range(4):
            z = cz - 4.5 + col * 2.4
            tex = portrait(PROTA, PHOTO_BGS[k % 6], PHOTO_FACES[(k * 5) % 6], 256)
            w.items.append(decal(1.5, 1.5, T(-6.8, y, z, yaw=math.pi / 2, roll=0.05 * math.sin(k)), tex))
            w.items.append(decal(1.5, 1.5, T(6.8, y, z, yaw=-math.pi / 2, roll=0.05 * math.cos(k)), tex))
            k += 1
    w.items += bed(-4.2, cz + 2.4, yaw=math.pi / 2, sheet=(90, 70, 120))
    w.items += desk(4.4, cz - 1.0, yaw=-math.pi / 2, screen=_screen())
    w.glows += [Glow((4.0, 4.0, cz - 1.0), (40, 70, 110), 3.0), Glow((0, 7.4, cz), (60, 50, 40) if not scary else (90, 10, 20), 7.0)]
    w.items.append(Item(box_mesh(1.4, 0.4, 1.4), T(0, 7.75, cz), (255, 230, 170) if not scary else (200, 40, 40), emit=1.0, shadow=False))
    return w


@lru_cache(maxsize=None)
def _screen():
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (512, 340), (20, 40, 70, 255))
    d = ImageDraw.Draw(im)
    for k in range(9):
        d.rectangle([30 + (k % 3) * 160, 30 + (k // 3) * 100, 150 + (k % 3) * 160, 110 + (k // 3) * 100], fill=(70, 110, 160, 255))
    return im


def render(world: World, light, cam, chars, t, extra_items=(), glows=()):
    w = World(ground=world.ground, items=list(world.items) + list(extra_items), glows=list(world.glows) + list(glows))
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


def sub(t, cuts):
    """Índice del sub-plano según los cortes (en segundos) y el avance dentro de él."""
    k = sum(1 for c in cuts[1:] if t >= c)
    return k


# ------------------------------------------------------------------ escenas
def s01(t, dur, words):
    appear = wfind(words, "nunca", dur * 0.35)
    me = Char(5.6, 3.6, yaw=math.pi + 0.45, anim="idle", face="worried", **PROTA)
    cam = shot(t, dur, Camera((8.5, 6.6, 15), (-0.5, 3.8, -8), 46), Camera((7.0, 6.0, 11.8), (-1.2, 3.8, -8), 42))
    return render(barrio("noche", 1 if t >= appear else 0), NOCHE, cam, [me], t)


def s02(t, dur, words):
    flick = (math.sin(t * 23) + math.sin(t * 7.3)) > 1.2
    cam = shot(t, dur, Camera((WIN[0] + 0.8, 4.3, 1.5), WIN, 44), Camera((WIN[0] + 0.4, 4.0, -3.4), WIN, 44), 0.03)
    return render(barrio("noche", 0 if flick else 1), NOCHE, cam, [], t)


def s03(t, dur, words):
    rng = random.Random(3)
    ns = []
    for x, z, yaw in ((-4.5, 5.8, math.pi - 0.3), (-1.8, 6.6, math.pi), (1.6, 5.4, math.pi + 0.15), (4.6, 6.2, math.pi + 0.35),
                      (-6.5, -5.4, 0.8), (6.8, -5.2, -0.8)):
        ns.append(extra(rng, x, z, yaw=yaw, face=rng.choice(["worried", "neutral", "angry"]),
                        anim="point" if abs(x) < 2 else "idle"))
    cam = shot(t, dur, Camera((-1.5, 6.2, 18), (0, 3.8, -8), 50), Camera((1.0, 5.6, 15.5), (0, 3.8, -8), 50), 0.03)
    return render(barrio("tarde", 0), TARDE, cam, ns, t)


def s04(t, dur, words):
    cuts = [0, wfind(words, "nunca", 0) if False else 0, wfind(words, "jugaba", dur * 0.33), wfind(words, "padres", dur * 0.66)]
    k = 0 if t < cuts[2] else (1 if t < cuts[3] else 2)
    rng = random.Random(4)
    if k == 0:   # niños camino a la escuela pasan de largo
        kids = [extra(rng, -2.5 + t * 2.4 + dx, -5.4 + dz, yaw=math.pi / 2, anim="walk", scale=0.8, hat=None,
                      face="happy", hold=(240, 200, 60)) for dx, dz in ((0, 0), (-2.4, 0.6), (-4.8, -0.3))]
        cam = shot(t, cuts[2], Camera((-1, 3.8, 16), (-1, 3.4, -6), 50), Camera((1, 3.8, 15), (0, 3.4, -6), 50), 0.03)
        return render(barrio("dia", 0), DIA, cam, kids, t)
    if k == 1:   # todos juegan en la calle menos él
        kids = [extra(rng, x, z, yaw=rng.uniform(-0.6, 0.6), anim=rng.choice(["jump", "cheer"]), scale=0.8,
                      face="happy") for x, z in ((-4, 2), (-1, 3.4), (2.5, 1.8), (5, 3.2))]
        b = abs(math.sin(t * 5)) * 3
        ball = [Item(box_mesh(0.9, 0.9, 0.9), T(0.8, 0.45 + b, 2.6, yaw=t * 4), (240, 120, 40))]
        lt = (t - cuts[2]) / max(0.1, cuts[3] - cuts[2])
        cam = shot(t, 1, Camera((1, 4.5, 15), (0, 4, -8), 48), Camera((0.5, 5.2, 12), (0, 4.6, -8), 48), 0.04, k=lt)
        return render(barrio("dia", 0), DIA, cam, kids, t, extra_items=ball)
    lt = (t - cuts[3]) / max(0.1, dur - cuts[3])   # puerta cerrada, buzón lleno
    letters = [Item(box_mesh(0.7, 0.05, 0.5), T(KID_HOUSE + 2.6 + 0.3 * math.sin(i), 0.03, -5.4 + 0.25 * i, yaw=i),
                    (245, 245, 235)) for i in range(7)]
    cam = shot(t, 1, Camera((KID_HOUSE + 4.0, 3.4, 0.5), (KID_HOUSE + 1.4, 2.2, -7), 50),
               Camera((KID_HOUSE + 3.4, 3.2, -1.8), (KID_HOUSE + 1.4, 2.2, -7), 50), 0.03, k=lt)
    return render(barrio("tarde", 0), TARDE, cam, [], t, extra_items=letters)


def s05(t, dur, words):
    z = 4.0 - 7.0 * t / dur
    me = Char(WIN[0] + 0.8, z, yaw=math.pi, anim="walk", speed=0.8, face="worried", **PROTA)
    cam = shot(t, dur, Camera((WIN[0] + 6.0, 3.4, 13.5), (WIN[0], 3.4, -5), 50),
               Camera((WIN[0] + 4.6, 3.4, 8.5), (WIN[0], 3.6, -7), 50), 0.05)
    return render(barrio("noche", 1), NOCHE, cam, [me], t)


def _flash(me_x, me_z, yaw):
    hx = me_x + 1.5 * math.cos(yaw) + 1.2 * math.sin(yaw)
    hz = me_z - 1.5 * math.sin(yaw) + 1.2 * math.cos(yaw)
    return [Glow((hx, 3.0, hz), (120, 110, 80), 2.2)]


def s06(t, dur, words):
    cz = ROOM_Z
    x = -2.5 + 2.5 * ease(t / dur)
    me = Char(x, cz - 2.6, yaw=math.pi + 0.25, anim="walk", speed=0.5, face="worried", hold=(255, 240, 160), **PROTA)
    cam = shot(t, dur, Camera((-4.5, 5.4, cz + 5.6), (-1, 4.4, cz - 6.3), 60), Camera((2.5, 5.8, cz + 4.8), (0.5, 4.4, cz - 6.3), 60), 0.03)
    return render(cuarto(False), INTERIOR, cam, [me], t, glows=_flash(x, cz - 2.6, math.pi))


def s07(t, dur, words):
    cz = ROOM_Z
    hit = wfind(words, "mí", dur * 0.5)
    if t < hit + 0.45:    # la cámara se lanza contra una foto
        k = min(1.0, t / max(0.3, hit + 0.2))
        cam = Camera((1.45 + 0.6 * (1 - ease(k)), 4.6, cz + 3.0 - 7.2 * ease(k) ** 1.4), (1.45, 4.6, cz - 6.3), 52 - 12 * ease(k))
        return render(cuarto(False), INTERIOR, handheld(cam, t, 0.03), [], t)
    me = Char(0.3, cz - 2.5, yaw=0.0, anim="scared", face="scared", hold=(255, 240, 160), **PROTA)
    cam = shot(t - hit, dur - hit, Camera((0.6, 4.7, cz + 2.0), (0.3, 4.5, cz - 2.5), 44),
               Camera((0.5, 4.7, cz + 1.0), (0.3, 4.5, cz - 2.5), 44), 0.06)
    return render(cuarto(True), INTERIOR_MIEDO, cam, [me], t)


def s08(t, dur, words):
    cz = ROOM_Z
    door = -1.4 * (1 - min(1.0, t / 0.22))          # la puerta se azota al inicio
    show = wfind(words, "por", dur * 0.55)
    me = Char(-2.0, cz + 0.0, yaw=0.25, anim="shiver", face="scared", **PROTA)
    chars = [me]
    if t >= show:
        chars.append(Char(2.5, cz + 5.4, yaw=math.pi + 0.1, anim="idle", face="smile", **KID))
    cam = shot(t, dur, Camera((-0.8, 5.2, cz - 6.0), (1.0, 3.8, cz + 5), 60), Camera((-0.4, 5.0, cz - 5.4), (1.4, 3.8, cz + 5), 56), 0.05)
    return render(cuarto(True, round(door, 1)), INTERIOR_MIEDO, cam, chars, t)


def s09(t, dur, words):
    cz = ROOM_Z
    close = wfind(words, "exactamente", dur * 0.5)
    kid = Char(2.5, cz + 2.8, yaw=math.pi + 0.15, anim="idle", face="smile" if t < close else "happy", **KID)
    if t < close:     # me doy la vuelta
        k = ease(min(1.0, t / max(0.4, close * 0.7)))
        me = Char(0.6, cz - 1.0, yaw=k * 0.0 + (1 - k) * math.pi * 0.98, anim="shiver", face="scared", **PROTA)
        cam = shot(t, close, Camera((-5.8, 4.8, cz + 1.2), (1.6, 3.6, cz + 0.9), 56), Camera((-5.2, 4.6, cz + 1.0), (1.6, 3.6, cz + 0.9), 54), 0.05)
        return render(cuarto(True), INTERIOR_MIEDO, cam, [me, kid], t)
    lt = (t - close) / max(0.2, dur - close)
    cam = shot(t, 1, Camera((2.3, 4.05, cz - 0.4), (2.5, 3.75, cz + 2.8), 40), Camera((2.35, 4.0, cz + 0.4), (2.5, 3.75, cz + 2.8), 40), 0.07, k=lt)
    return render(cuarto(True), INTERIOR_MIEDO, cam, [kid], t)


def s10(t, dur, words):
    rng = random.Random(10)
    ns = [extra(rng, x, z, yaw=math.pi + yaw, face="worried") for x, z, yaw in ((-4.0, 2.0, 0.25), (-1.2, 3.0, 0.05), (2.8, 2.2, -0.3))]
    cam = shot(t, dur, Camera((0.5, 8.0, 20), (-1.5, 3.4, -8), 46), Camera((0.0, 7.2, 16.5), (-2.0, 3.4, -8), 44), 0.03)
    return render(barrio("tarde", 2), TARDE, cam, ns, t)


def s11(t, dur, words):
    cam = shot(t, dur, Camera((WIN[0] + 0.3, 3.9, 2.0), WIN, 42), Camera((WIN[0] + 0.2, 3.85, -2.2), WIN, 42), 0.02)
    return render(barrio("noche", 2), NOCHE, cam, [], t)


SCENES = [
    ("01_gancho", s01, "En este vecindario había un niño que *nunca salía de su casa…"),
    ("02_ventana", s02, "…hasta que descubrí lo que hacía por las *noches."),
    ("03_vecinos", s03, "Todos pensaban que era un niño *extraño."),
    ("04_nunca", s04, "Nunca iba a la escuela, nunca *jugaba con nadie… y sus padres *jamás salían de casa."),
    ("05_entrar", s05, "Una noche, decidí *entrar."),
    ("06_fotos", s06, "Pero cuando llegué a su habitación, encontré cientos de *fotografías…"),
    ("07_mi", s07, "…¡y todas eran de *mí!"),
    ("08_voz", s08, "Entonces escuché una voz detrás de mí: '*Por fin regresaste.'"),
    ("09_cara", s09, "Me giré… y el niño tenía *exactamente mi cara."),
    ("10_dos", s10, "Al día siguiente, mis vecinos dijeron que yo tampoco había vuelto a salir de *casa."),
    ("11_pregunta", s11, "¿Quién era el verdadero?"),
]


def main(argv=None):
    st = Story("serie_01_nino", SCENES, None,
               preview_times=[(0, 2.5), (1, 1.5), (2, 1.5), (3, 0.8), (3, 2.6), (3, 4.2), (4, 1.5), (5, 2.5), (6, 0.4),
                              (6, 1.4), (7, 2.8), (8, 0.6), (8, 2.6), (9, 3.5), (10, 1.5)])
    starts = lambda durs: np.concatenate([[0], np.cumsum(durs)])
    st.music_fn = lambda total, durs: st.base_music(total, durs, tense=[(starts(durs)[4], starts(durs)[9])], seed=11)
    st.titles[10] = ("¿QUIÉN ERA EL *VERDADERO?", 0.0)
    st.no_captions.add(10)
    st.sfx_events += [(0, "nunca", "sting", 0.7), (1, 0.1, "heartbeat", 0.8), (3, "jugaba", "crowd", 0.6),
                      (4, 0.0, "steps", 0.7), (5, 0.1, "click", 0.8), (6, "mí", "sting", 1.0), (6, 0.0, "riser", 0.5),
                      (7, 0.02, "slam", 1.0), (7, "por", "heartbeat", 0.9), (8, "exactamente", "boom", 1.0),
                      (8, 0.2, "heartbeat", 0.7), (10, 0.0, "boom", 0.9)]
    st.run(argv)


if __name__ == "__main__":
    main()
