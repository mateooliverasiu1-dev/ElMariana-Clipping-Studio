"""Serie Roblox · Video 8: "Mi perro era más inteligente que los humanos" (emocional / ciencia ficción).
    python explainers/serie_08_perro.py [frames | --sin-voz | storyboard]"""
from __future__ import annotations

import math
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from blocky3d import (INTERIOR, INTERIOR_MIEDO, Camera, Char, Glow, Item, Renderer, T, World, bed, box_mesh, decal, desk)  # noqa: E402
from historia3d import PROTA, serie  # noqa: E402
from sets3d import dog_items, interior, panel, phase, render, shot, wfind  # noqa: E402

DESK = (2.0, -3.8)          # escritorio (x, z), mirando a +z… la pantalla queda hacia -z
GREEN = (90, 255, 140)


def pantalla(kind):
    if kind == "msg1":
        return panel([("No soy un perro normal.", GREEN), ("Llevo diez años", GREEN), ("protegiéndote.", GREEN)], bg=(4, 10, 6))
    if kind == "msg2":
        return panel([("Ahora saben que", (255, 80, 80)), ("descubriste", (255, 80, 80)), ("la verdad.", (255, 80, 80))], bg=(14, 4, 4))
    if kind == "typing":
        return panel([("> _", GREEN), ("> buscando…", GREEN)], bg=(4, 10, 6))
    return panel([("BUENAS NOCHES", (200, 220, 255))], bg=(20, 30, 60))


@lru_cache(maxsize=None)
def figura_tex():
    im = Image.new("RGBA", (256, 320), (16, 24, 48, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([96, 70, 160, 130], fill=(6, 6, 10, 255))
    d.rectangle([80, 134, 176, 250], fill=(6, 6, 10, 255))
    d.rectangle([90, 250, 166, 320], fill=(6, 6, 10, 255))
    d.rectangle([108, 92, 120, 102], fill=(255, 255, 255, 255))
    d.rectangle([136, 92, 148, 102], fill=(255, 255, 255, 255))
    d.rectangle([0, 0, 255, 319], outline=(240, 240, 232, 255), width=14)
    d.line([128, 0, 128, 320], fill=(240, 240, 232, 255), width=8)
    return im


@lru_cache(maxsize=None)
def cuarto(screen="noche", fig=False, scary=False):
    w = interior(0, 0, 16, 14, 8, (90, 110, 140) if not scary else (70, 50, 60), (130, 100, 76))
    w.items += bed(-4.5, -2.5, yaw=0.0, sheet=(80, 140, 200))
    w.items += desk(DESK[0], DESK[1], screen=pantalla(screen))
    w.items.append(decal(2.6, 3.2, T(-7.84, 4.6, 2.5, yaw=math.pi / 2), figura_tex() if fig else _ventana(), emit=0.9))
    w.items.append(Item(box_mesh(1.2, 0.8, 0.8), T(-1.5, 2.0, -6.4), (240, 240, 240)))
    w.items.append(decal(1.0, 0.5, T(-1.5, 2.1, -5.99), panel([("6:59", (255, 60, 60))], bg=(10, 10, 10), w=256, h=128), emit=1))
    w.glows += [Glow((DESK[0], 4.0, DESK[1] + 0.2), (40, 110, 60) if screen != "msg2" else (120, 30, 30), 5)]
    return w


@lru_cache(maxsize=None)
def _ventana():
    im = figura_tex().copy()
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, 241, 305], fill=(16, 24, 48, 255))
    d.rectangle([0, 0, 255, 319], outline=(240, 240, 232, 255), width=14)
    d.line([128, 0, 128, 320], fill=(240, 240, 232, 255), width=8)
    return im


def dormido():
    return Char(-4.5, 0.4, yaw=0.0, anim="lie", face="sleep", **PROTA)


def perro_tecleando(t, look=0.0):
    return dog_items(DESK[0], DESK[1] + 2.1, math.pi + look, t, sit=True)


def s01(t, dur, words):
    cam = shot(t, dur, Camera((-1.0, 9.0, 11), (-1.2, 2.4, -3), 60), Camera((-0.5, 8.4, 9.5), (-1.0, 2.4, -3), 58))
    return render(cuarto("typing"), INTERIOR_MIEDO, cam, [dormido()], t, items=perro_tecleando(t))


def s02(t, dur, words):
    cam = shot(t, dur, Camera((5.5, 5.0, 9.5), (-0.6, 2.6, 0.5), 52), Camera((4.8, 4.6, 8.0), (-0.6, 2.6, 0.5), 50))
    return render(cuarto(), INTERIOR, cam, [Char(-2.5, 1.5, yaw=0.8, face="happy", anim="idle", **PROTA)], t,
                  items=dog_items(1.2, 1.0, -math.pi / 2 - 0.4, t, sit=True))


def s03(t, dur, words):
    cuts = [0, wfind(words, "encontraba", dur * 0.3), wfind(words, "despertaba", dur * 0.6), dur]
    k, lt = phase(t, cuts)
    if k == 0:
        cam = shot(t, 1, Camera((4, 4.2, 8.5), (0, 1.8, -1), 52), Camera((3.4, 4.0, 7.5), (0, 1.8, -1), 50), k=lt)
        return render(cuarto(), INTERIOR, cam, [], t, items=dog_items(-1 + 2 * lt, -1, math.pi / 2, t, anim="walk"))
    if k == 1:
        keys = [Item(box_mesh(0.6, 0.2, 0.4), T(0.2 + 3 * lt, 2.8, 1.5 - 0.3), (240, 200, 60))]
        cam = shot(t, 1, Camera((2, 3.6, 9.5), (1.5, 2.0, 1), 48), Camera((2.6, 3.4, 8.5), (2, 2.0, 1), 46), k=lt)
        return render(cuarto(), INTERIOR, cam, [], t, items=dog_items(0.2 + 3 * lt, 1.5, math.pi / 2, t, anim="walk") + keys)
    me = Char(-4.5, 0.4 if lt < 0.5 else -4.0, yaw=0.0, anim="lie" if lt < 0.5 else "sit", face="sleep" if lt < 0.5 else "scared", **PROTA)
    cam = shot(t, 1, Camera((3.0, 6.0, 5.5), (-3.5, 2.4, -3), 50), Camera((2.4, 5.6, 4.5), (-3.5, 2.4, -3), 48), k=lt)
    return render(cuarto(), INTERIOR, cam, [me], t, items=dog_items(-1.6, -2.5, -math.pi / 2, t, sit=True))


@lru_cache(maxsize=None)
def camara_seguridad():
    """La pantalla del protagonista muestra el video de la cámara (lo dibuja el mismo motor)."""
    w = cuarto("typing")
    ww = World(ground=w.ground, items=list(w.items) + perro_tecleando(0.5) + [it for it in []], glows=w.glows)
    from blocky3d import char_items
    ww.items += char_items(dormido(), 0.5)
    img = Renderer(Camera((-6.5, 7.5, 6.0), (2, 2, -3), 64), INTERIOR).render(ww)
    g = ImageOps.grayscale(img.resize((432, 768))).convert("RGB")
    g = Image.merge("RGB", (g.split()[0].point(lambda v: int(v * 0.6)), g.split()[1], g.split()[2].point(lambda v: int(v * 0.6))))
    g = g.crop((0, 192, 432, 192 + 288)).resize((768, 512))
    d = ImageDraw.Draw(g)
    d.text((20, 16), "CAM 2  03:17", fill=(255, 255, 255))
    d.ellipse([720, 20, 740, 40], fill=(255, 30, 30))
    return g.convert("RGBA")


@lru_cache(maxsize=None)
def oficina():
    w = interior(0, -40, 12, 10, 7, (60, 64, 70), (70, 70, 74))
    w.items += desk(0, -42.5, screen=camara_seguridad())
    w.glows.append(Glow((0, 4, -42.6), (40, 90, 60), 5))
    return w


def s04(t, dur, words):
    me = Char(0, -39.8, yaw=math.pi, anim="sit", face="worried", **PROTA)
    cam = shot(t, dur, Camera((3.6, 5.5, -34.5), (0, 3.8, -43), 52), Camera((2.8, 5.0, -36.0), (0, 3.8, -43), 50))
    return render(oficina(), INTERIOR, cam, [me], t)


def s05(t, dur, words):
    k, lt = phase(t, [0, dur * 0.5, dur])
    if k == 0:
        cam = shot(t, 1, Camera((0.1, 4.4, -38.0), (0, 4.0, -43.1), 58), Camera((0.05, 4.2, -38.8), (0, 4.0, -43.1), 56), 0.03, k=lt)
        return render(oficina(), INTERIOR, cam, [], t)
    cam = shot(t, 1, Camera((DESK[0] + 3.5, 4.6, 4.5), (DESK[0], 3.2, DESK[1] + 1.5), 48),
               Camera((DESK[0] + 2.6, 4.4, 3.2), (DESK[0], 3.2, DESK[1] + 1.5), 46), 0.04, k=lt)
    return render(cuarto("typing"), INTERIOR_MIEDO, cam, [], t, items=perro_tecleando(t))


def s06(t, dur, words):
    me = Char(0.5, 3 - 2.5 * t / dur, yaw=math.pi - 0.6, anim="walk", speed=0.4, face="worried", **PROTA)
    look = 0.8 * min(1.0, max(0.0, (t - dur * 0.6) / 0.4))
    cam = shot(t, dur, Camera((-6.5, 7.6, 9.5), (1.5, 2.8, -2.5), 56), Camera((-6.0, 7.2, 8.5), (1.5, 2.8, -2.5), 54), 0.04)
    return render(cuarto("msg1"), INTERIOR_MIEDO, cam, [me], t, items=perro_tecleando(t, look))


def screen_shot(t, dur, kind):
    cam = shot(t, dur, Camera((DESK[0] + 0.2, 4.3, DESK[1] + 4.8), (DESK[0], 4.0, DESK[1] - 0.7), 58),
               Camera((DESK[0] + 0.1, 4.2, DESK[1] + 4.0), (DESK[0], 4.0, DESK[1] - 0.7), 56), 0.03)
    return render(cuarto(kind), INTERIOR_MIEDO, cam, [], t)


def s07(t, dur, words):
    return screen_shot(t, dur, "msg1")


def s08(t, dur, words):
    cam = shot(t, dur, Camera((DESK[0] - 2.2, 4.4, DESK[1] + 5), (DESK[0], 3.2, DESK[1] + 2), 46),
               Camera((DESK[0] - 1.6, 4.2, DESK[1] + 4.2), (DESK[0], 3.2, DESK[1] + 2), 44), 0.06)
    return render(cuarto("typing", scary=True), INTERIOR_MIEDO, cam, [], t, items=perro_tecleando(t * 2.5))


def s09(t, dur, words):
    return screen_shot(t, dur, "msg2")


def s10(t, dur, words):
    fig = t >= wfind(words, "figura", dur * 0.35)
    cam = shot(t, dur, Camera((0, 4.8, 4), (-7.8, 4.6, 2.5), 50), Camera((-2.5, 4.7, 3.2), (-7.8, 4.6, 2.5), 48), 0.04)
    return render(cuarto("msg2", fig=fig, scary=True), INTERIOR_MIEDO, cam, [], t,
                  items=dog_items(-4.8, 4.5, -math.pi / 2 - 0.3, t, sit=True))


def s11(t, dur, words):
    cam = shot(t, dur, Camera((-4.5, 4.7, 2.5), (-7.8, 4.7, 2.5), 52), Camera((-5.6, 4.7, 2.5), (-7.8, 4.7, 2.5), 50), 0.03)
    return render(cuarto("msg2", fig=True, scary=True), INTERIOR_MIEDO, cam, [], t)


SCENES = [
    ("01_gancho", s01, "Pensaba que mi perro era normal… hasta que descubrí que llevaba años intentando *hablarme."),
    ("02_sabia", s02, "Siempre parecía saber lo que iba a *pasar."),
    ("03_senales", s03, "Abría puertas, encontraba cosas perdidas… y me despertaba antes de que sonara mi *alarma."),
    ("04_camaras", s04, "Una noche, revisé las cámaras de *seguridad…"),
    ("05_computadora", s05, "…y vi algo imposible: ¡mi perro estaba usando mi *computadora!"),
    ("06_acerque", s06, "Me acerqué despacio. En la pantalla había un *mensaje:"),
    ("07_msg1", s07, "'No soy un perro normal. Llevo diez años *protegiéndote.'"),
    ("08_escribe", s08, "Antes de que pudiera preguntarle algo, volvió a *escribir…"),
    ("09_msg2", s09, "'Ahora saben que descubriste la *verdad.'"),
    ("10_figura", s10, "Entonces miró hacia la ventana… y afuera, una figura nos estaba *observando."),
    ("11_pregunta", s11, "¿De qué estaba protegiéndome?"),
]
DESC = [
    ("Night bedroom: the boy sleeps while his blocky dog sits at the computer typing.", "dark room, green monitor glow"),
    ("The boy smiles at his dog, who sits looking at him as if it understood everything.", "warm interior"),
    ("Fast cuts: the dog opens a door, carries lost keys, wakes the boy one second before the alarm.", "warm interior"),
    ("In a small office the boy reviews his home security cameras.", "monitor light"),
    ("(a) Close-up of the black-and-white security feed: the dog typing at night; (b) real shot of the dog typing.", "green glow"),
    ("The boy walks slowly toward the desk; the dog turns its head.", "dark, green glow"),
    ("Close-up of the screen: 'No soy un perro normal. Llevo diez años protegiéndote.'", "green text on black"),
    ("Close on the dog typing frantically.", "red tint"),
    ("Close-up of the screen in red: 'Ahora saben que descubriste la verdad.'", "red"),
    ("The dog stares at the window: outside, a dark figure with white eyes is watching.", "night, red"),
    ("Slow push-in on the figure in the window. Title: ¿DE QUÉ ESTABA PROTEGIÉNDOME?", "night"),
]

if __name__ == "__main__":
    serie("serie_08_perro", SCENES, DESC, "Video 8 · \"Mi perro era más inteligente que los humanos\"", "emocional / ciencia ficción",
          title="¿DE QUÉ ESTABA *PROTEGIÉNDOME?", tense=(3, 10), seed=8,
          sfx=[(0, "hablarme", "sting", 0.8), (1, "pasar", "ding", 0.5), (2, "alarma", "ding", 0.9), (3, 0.2, "click", 0.8),
               (4, "computadora", "boom", 0.9), (5, 0.0, "steps", 0.7), (6, "protegiéndote", "sting", 0.9), (7, 0.0, "click", 0.6),
               (7, "escribir", "glitch", 0.7), (8, "verdad", "boom", 1.0), (9, "figura", "sting", 1.0), (10, 0.0, "heartbeat", 0.9)])
