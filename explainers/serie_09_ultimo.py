"""Serie Roblox · Video 9: "El último humano del planeta" (ciencia ficción / emocional).
    python explainers/serie_09_ultimo.py [frames | --sin-voz | storyboard]"""
from __future__ import annotations

import math
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from blocky3d import Camera, Char, Glow, Item, Light, T, box_mesh, decal, desk, portrait  # noqa: E402
from historia3d import PROTA, serie  # noqa: E402
from sets3d import FUTURO, capsule, city, interior, panel, render, shot, wfind  # noqa: E402

LAB = Light(sun=(0.3, 0.9, 0.4), sun_col=(0.7, 0.9, 1.0), amb=0.36, sky_top=(6, 10, 16), sky_bot=(10, 16, 24), fog=(8, 20, 30),
            fog_start=12, fog_end=70, fog_max=0.7, shadow=0.0, night=True, vignette=0.6, sun_k=0.3)
CYAN = (80, 230, 255)
GENTE = dict(shirt=(150, 160, 180), pants=(90, 100, 120), skin=(226, 200, 180), hat=None)


@lru_cache(maxsize=None)
def ruinas(sign=True):
    w = city("dia", ruined=True, seed=12)
    if sign:
        w.items.append(decal(10, 5, T(-9.45, 16, -36, yaw=math.pi / 2),
                             panel([("HUMANOS RESTANTES", (255, 255, 255)), ("1", (255, 70, 70))], bg=(10, 14, 20), w=640, h=320), emit=1.0))
    w.items += [Item(box_mesh(4, 2, 4), T(2.5, 1, -60), (120, 110, 100))]
    w.items += desk(2.5, -60, screen=panel([("VEN AL", CYAN), ("LABORATORIO", CYAN), ("19.43 N · 99.13 O", (255, 255, 255))], bg=(4, 10, 14)))
    w.glows.append(Glow((2.5, 4, -60.5), (30, 80, 100), 4))
    return w


def s01(t, dur, words):
    me = Char(-2, -24 - 4 * t / dur, yaw=math.pi + 0.4, anim="walk", speed=0.6, face="worried", **PROTA)
    cam = shot(t, dur, Camera((3, 4, -8), (-7, 12, -36), 54), Camera((2.5, 3.6, -12), (-7, 14, -36), 52))
    return render(ruinas(), FUTURO, cam, [me], t)


def s02(t, dur, words):
    cam = shot(t, dur, Camera((0, 30, 10), (0, 0, -40), 52), Camera((0, 24, 0), (0, 0, -50), 52), 0.02)
    return render(ruinas(), FUTURO, cam, [Char(-2, -30, yaw=math.pi, **PROTA)], t)


def s03(t, dur, words):
    me = Char(0, -30, yaw=0.2, anim="give", face="worried", hold=(20, 20, 24), **PROTA)
    cam = shot(t, dur, Camera((1.5, 5, -21.5), (0.2, 4.0, -30), 46), Camera((1.0, 4.8, -23.5), (0.2, 4.0, -30), 44), 0.05)
    return render(ruinas(), FUTURO, cam, [me], t)


def s04(t, dur, words):
    me = Char(6.5, -57.0, yaw=-2.0, anim="idle", face="happy", **PROTA)
    cam = shot(t, dur, Camera((-3, 5.4, -48), (3.5, 3.6, -59), 50), Camera((-2, 5.0, -50.5), (3.5, 3.6, -59), 48))
    return render(ruinas(), FUTURO, cam, [me], t)


def s05(t, dur, words):
    cam = shot(t, dur, Camera((2.6, 4.4, -55.6), (2.5, 4.0, -60.6), 58), Camera((2.55, 4.4, -56.2), (2.5, 4.0, -60.6), 56), 0.03)
    return render(ruinas(), FUTURO, cam, [], t)


@lru_cache(maxsize=None)
def lab(final=False):
    w = interior(0, -10, 34, 34, 12, (30, 40, 52), (40, 48, 58))
    for x in (-12, -7, -2, 3, 8, 13):
        for z in (-22, -15, -8):
            it, gl = capsule(x, z, occupied=True, glow=CYAN, sleeper=GENTE)
            w.items += it
            w.glows += gl
    if final:
        w.items.append(decal(14, 6, T(0, 9.6, -26.8), panel([("EXPERIMENTO 999", (255, 255, 255)), ("SIMULACIÓN COMPLETADA", (90, 255, 140))],
                                                              bg=(6, 12, 16), w=1024, h=512), emit=1.0))
        w.items.append(decal(2.4, 2.4, T(-5.8, 9.6, -26.7), portrait(PROTA, (20, 30, 40), "robot", 256), emit=1.0))
    return w


def s06(t, dur, words):
    me = Char(-4.0, -1, yaw=math.pi + 0.3, face="scared", **PROTA)
    cam = shot(t, dur, Camera((3, 9, 10), (0, 3, -16), 58), Camera((2, 7, 6), (0, 3, -16), 54), 0.03)
    return render(lab(), LAB, cam, [me], t)


def s07(t, dur, words):
    cam = shot(t, dur, Camera((3.5, 5.6, -5.0), (3, 5.4, -8), 40), Camera((3.3, 5.5, -5.6), (3, 5.4, -8), 40), 0.03)
    return render(lab(), LAB, cam, [], t)


def s08(t, dur, words):
    me = Char(-4.5, -3, yaw=math.pi + 0.3, face="scared", **PROTA)
    cam = shot(t, dur, Camera((1.5, 7.5, 8), (-1, 9.4, -27), 58), Camera((1.0, 7.8, 4), (-1, 9.6, -27), 56), 0.03)
    return render(lab(True), LAB, cam, [me], t)


def s09(t, dur, words):
    rob = t >= wfind(words, "humano", dur * 0.6)
    gl = (int(t * 14) % 3 == 0) and rob
    me = Char(0.5, -2, yaw=0.2, anim="give", face="robot" if rob and not gl else "scared", **PROTA)
    cam = shot(t, dur, Camera((1.8, 5.2, 3.0), (0.5, 4.4, -2), 44), Camera((1.4, 5.0, 2.0), (0.5, 4.4, -2), 42), 0.05 if not rob else 0.12)
    return render(lab(True), LAB, cam, [me], t)


def s10(t, dur, words):
    me = Char(0.5, -2, yaw=0.0, anim="idle", face="robot", **PROTA)
    cam = shot(t, dur, Camera((0.6, 4.7, 2.4), (0.5, 4.6, -2), 44), Camera((0.55, 4.65, 1.2), (0.5, 4.6, -2), 44), 0.03)
    return render(lab(True), LAB, cam, [me], t, glows=[Glow((0.5, 4.6, -1.3), (30, 100, 120), 2.0)])


def s11(t, dur, words):
    me = Char(0.5, -2, yaw=0.0, anim="idle", face="robot", **PROTA)
    cam = shot(t, dur, Camera((0.5, 5.2, 4), (0.5, 4.2, -2), 50), Camera((0.5, 18, 14), (0.5, 3, -10), 58), 0.02)
    return render(lab(True), LAB, cam, [me], t)


SCENES = [
    ("01_gancho", s01, "Desperté y descubrí que era el último humano del planeta… pero alguien seguía enviándome *mensajes."),
    ("02_nadie", s02, "No había nadie en las *calles."),
    ("03_telefonos", s03, "Las ciudades estaban vacías… y todos los teléfonos habían dejado de *funcionar."),
    ("04_computadora", s04, "Después de caminar durante días, encontré una computadora que seguía *encendida."),
    ("05_ubicacion", s05, "Tenía un mensaje… y una *ubicación."),
    ("06_capsulas", s06, "Al llegar, encontré cientos de personas dentro de *cápsulas."),
    ("07_vivos", s07, "¡Todos estaban *vivos! Pero algo estaba controlando sus sueños."),
    ("08_mensaje", s08, "Entonces apareció un último mensaje: 'Experimento 999… *completado.'"),
    ("09_humano", s09, "Y descubrí que yo tampoco era *humano…"),
    ("10_robot", s10, "…era el único *robot que había logrado sobrevivir."),
    ("11_pregunta", s11, "¿Y si todo era una simulación?"),
]
DESC = [
    ("The boy walks alone through a ruined futuristic city overgrown with vines; a giant screen reads 'HUMANOS RESTANTES: 1'.", "pale hazy daylight"),
    ("High aerial over the empty avenue with abandoned cars.", "hazy"),
    ("The boy shakes a dead phone, worried.", "hazy"),
    ("He finds an old computer still glowing on top of the rubble.", "hazy + cyan screen"),
    ("Close-up of the screen: 'VEN AL LABORATORIO' and coordinates.", "cyan"),
    ("Underground lab with dozens of glowing capsules holding sleeping people.", "cyan"),
    ("Close-up of a sleeping face inside a capsule.", "cyan"),
    ("Giant screen: 'EXPERIMENTO 999 · SIMULACIÓN COMPLETADA' with the boy's own photo as a robot.", "cyan + green"),
    ("The boy looks at his hands; his face glitches into a robot face.", "cyan, glitch"),
    ("Close-up: the boy's face is now fully robotic, glowing eyes.", "cyan"),
    ("Crane up and away from the boy standing among the capsules. Title: ¿Y SI TODO ERA UNA SIMULACIÓN?", "cyan"),
]

if __name__ == "__main__":
    serie("serie_09_ultimo", SCENES, DESC, "Video 9 · \"El último humano del planeta\"", "ciencia ficción / emocional",
          title="¿Y SI TODO ERA UNA *SIMULACIÓN?", tense=(5, 10), seed=9,
          sfx=[(0, "mensajes", "ding", 0.8), (1, 0.2, "riser", 0.3), (2, "funcionar", "glitch", 0.7), (3, "encendida", "ding", 0.7),
               (4, "ubicación", "click", 0.8), (5, "cápsulas", "sting", 0.8), (6, "vivos", "heartbeat", 0.8), (7, "completado", "boom", 1.0),
               (8, "humano", "glitch", 1.0), (9, "robot", "boom", 1.0), (10, 0.0, "riser", 0.6)])
