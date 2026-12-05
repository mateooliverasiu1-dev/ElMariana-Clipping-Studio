"""Serie Roblox · Video 5: "Sobreviví 100 días en una ciudad donde nadie podía dormir" (supervivencia / ciencia ficción).
    python explainers/serie_05_dormir.py [frames | --sin-voz | storyboard]"""
from __future__ import annotations

import math
import random
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from blocky3d import INTERIOR, INTERIOR_MIEDO, MIEDO, NOCHE, Camera, Char, Glow, Item, Light, T, box_mesh, decal, bed  # noqa: E402
from historia3d import PROTA, extra, serie  # noqa: E402
from sets3d import capsule, city, eye_tex, interior, panel, phase, render, shot, wfind  # noqa: E402

LAB = Light(sun=(0.3, 0.9, 0.4), sun_col=(0.7, 0.9, 1.0), amb=0.34, sky_top=(6, 10, 16), sky_bot=(10, 16, 24), fog=(8, 20, 30),
            fog_start=10, fog_end=60, fog_max=0.7, shadow=0.0, night=True, vignette=0.6, sun_k=0.3)
APAGADO = Light(sun=(0.3, 0.9, 0.4), sun_col=(0.5, 0.5, 0.6), amb=0.14, sky_top=(2, 2, 4), sky_bot=(4, 4, 8), fog=(2, 2, 6),
                fog_start=6, fog_end=40, fog_max=0.85, shadow=0.0, night=True, vignette=0.75, sun_k=0.15)
COFFEE = (120, 80, 50)
DORMIDO = dict(shirt=(150, 160, 180), pants=(90, 100, 120), skin=(226, 200, 180), hat=None)


@lru_cache(maxsize=None)
def ciudad(rules=False, eye=False, dark=False):
    w = city("noche" if not dark else "miedo", ruined=dark, seed=5)
    w.items.append(decal(10, 6, T(-9.45, 18, -30, yaw=math.pi / 2), panel([("PROHIBIDO", (255, 255, 255)), ("DORMIR", (255, 60, 60))],
                                                                          bg=(140, 10, 20), w=640, h=384), emit=0.95))
    if rules:
        w.items.append(decal(10, 9, T(9.45, 12, -14, yaw=-math.pi / 2), panel(
            [("REGLAS", (255, 220, 80)), "1. No cierres los ojos", "2. Nunca estés solo", ("3. NO MIRES AL CIELO", (255, 80, 80))],
            bg=(20, 20, 30), w=640, h=576), emit=0.95))
    if eye:
        w.items.append(decal(48, 48, T(0, 46, -95), eye_tex(), emit=1.0))
        w.glows.append(Glow((0, 46, -92), (140, 20, 20), 30))
    return w


def gente(t, n=14, seed=1, z0=-30, z1=5):
    rng = random.Random(seed)
    out = []
    for k in range(n):
        x = rng.choice([-7.4, -6.6, 6.6, 7.4]) + rng.uniform(-0.4, 0.4)
        z = z0 + (z1 - z0) * ((k / n + t * 0.03 * rng.choice([1, -1])) % 1)
        out.append(extra(rng, x, z, yaw=rng.choice([0, math.pi]), anim="walk", speed=0.6, face="redeyes", hold=COFFEE))
    return out


def s01(t, dur, words):
    gone = wfind(words, "desapareces", dur * 0.6)
    who = [] if t >= gone else [Char(1.5, -6, yaw=0.3, anim="sad", face="sleep", **DORMIDO)]
    cam = shot(t, dur, Camera((-2, 6, 14), (1, 3, -10), 50), Camera((-1, 5, 9), (1, 3.2, -8), 48))
    return render(ciudad(), NOCHE, cam, gente(t) + who, t, glows=[Glow((1.5, 3, -6), (200, 220, 255), 6)] if abs(t - gone) < 0.25 else [])


def s02(t, dur, words):
    cam = shot(t, dur, Camera((4, 3, 2), (-9, 14, -30), 56), Camera((3, 3.5, -6), (-9, 17, -30), 52))
    return render(ciudad(), NOCHE, cam, gente(t, seed=2, z0=-40, z1=0), t)


def s03(t, dur, words):
    k, lt = phase(t, [0, wfind(words, "cielo", dur * 0.7) - 0.3, dur])
    if k == 0:
        cam = shot(t, 1, Camera((-3, 7, 2), (9, 12, -14), 54), Camera((-2, 8, -4), (9, 12, -14), 50), k=lt)
    else:
        cam = shot(t, 1, Camera((0, 3, 0), (0, 12, -40), 60), Camera((0, 3, 0), (0, 40, -30), 64), 0.05, k=lt)
    return render(ciudad(True), NOCHE, cam, gente(t, seed=3), t)


@lru_cache(maxsize=None)
def hospital_ext():
    w = ciudad(dark=True)
    w.items.append(decal(9, 2.4, T(-9.45, 9, -60, yaw=math.pi / 2), panel([("HOSPITAL", (240, 240, 240))], bg=(20, 60, 50), w=768, h=200)))
    w.glows.append(Glow((-9, 9, -60), (20, 60, 50), 6))
    return w


def s04(t, dur, words):
    z = -46 - 10 * t / dur
    me = Char(-4.5, z, yaw=math.pi + 0.5, anim="walk", face="worried", **PROTA)
    cam = shot(t, dur, Camera((4, 5.2, z + 17), (-6, 6.5, -60), 50), Camera((3, 4.8, z + 15), (-6, 7, -60), 48), 0.04)
    return render(hospital_ext(), MIEDO, cam, [me], t)


@lru_cache(maxsize=None)
def sala_camas():
    w = interior(0, -20, 16, 44, 8, (180, 200, 196), (150, 160, 160))
    for z in range(-38, 0, 6):
        w.items += bed(-5.2, z, yaw=math.pi / 2, sheet=(230, 234, 236)) + bed(5.2, z, yaw=-math.pi / 2, sheet=(230, 234, 236))
    for z in range(-38, 0, 8):
        w.items.append(Item(box_mesh(1.2, 0.2, 1.2), T(0, 7.85, z), (230, 250, 240), emit=1, shadow=False))
    return w


def s05(t, dur, words):
    me = Char(0, -4 - 6 * t / dur, yaw=math.pi, anim="walk", speed=0.6, face="worried", **PROTA)
    cam = shot(t, dur, Camera((1.5, 6.6, 6), (0, 2, -36), 56), Camera((1.0, 5.6, 1), (0, 2, -36), 56), 0.03)
    return render(sala_camas(), INTERIOR_MIEDO, cam, [me], t)


@lru_cache(maxsize=None)
def lab(on=True):
    w = interior(0, -10, 28, 30, 11, (30, 40, 52), (40, 48, 58))
    for x in (-9, -4.5, 0, 4.5, 9):
        for z in (-20, -13):
            it, gl = capsule(x, z, occupied=True, glow=(80, 220, 255) if on else (10, 14, 18), sleeper=DORMIDO)
            w.items += it
            w.glows += gl if on else []
    w.items += [Item(box_mesh(10, 6, 2), T(0, 3, -24), (50, 60, 70)),
                decal(9, 4.5, T(0, 8.8, -24.8), panel([("SUEÑO ARTIFICIAL", (80, 220, 255)), ("SUJETOS: 9.418", (255, 255, 255)),
                                                       ("CONTROL: ACTIVO", (255, 80, 80))], bg=(6, 16, 24)) if on else panel([" "], bg=(2, 2, 3)),
                      emit=1.0)]
    w.items += [Item(box_mesh(0.8, 3.2, 0.8), T(6, 1.6, -4), (90, 90, 96)),
                Item(box_mesh(0.3, 1.6, 0.3), T(6, 3.6, -4, pitch=0.6 if on else -0.6), (200, 40, 40))]
    return w


def s06(t, dur, words):
    me = Char(-1.5, -4, yaw=math.pi, face="scared", **PROTA)
    cam = shot(t, dur, Camera((3, 8, 6), (0, 3, -18), 56), Camera((2, 6.5, 2), (0, 3, -18), 52), 0.03)
    return render(lab(), LAB, cam, [me], t)


def s07(t, dur, words):
    cam = shot(t, dur, Camera((0.6, 5.6, -9.4), (0, 5.4, -13), 40), Camera((0.4, 5.5, -10.6), (0, 5.4, -13), 40), 0.03)
    return render(lab(), LAB, cam, [], t)


def s08(t, dur, words):
    cam = shot(t, dur, Camera((2.2, 6.0, -5), (0, 8.6, -24.8), 56), Camera((2.2, 6.4, -8), (0, 8.7, -24.8), 54), 0.03)
    return render(lab(), LAB, cam, [Char(-2.2, -9, yaw=math.pi, face="scared", **PROTA)], t)


def s09(t, dur, words):
    off = dur * 0.45
    on = t < off
    me = Char(6, -2.4, yaw=math.pi, anim="give" if on else "scared", face="angry" if on else "scared", **PROTA)
    cam = shot(t, dur, Camera((-1, 6.5, 8), (5, 3.4, -5), 52), Camera((0, 6.0, 6), (5, 3.4, -5), 50), 0.04 if on else 0.15)
    return render(lab(on), LAB if on else APAGADO, cam, [me], t)


def s10(t, dur, words):
    eye_on = t >= wfind(words, "gracias", dur * 0.4)
    me = Char(-1.6, 0, yaw=math.pi - 0.2, face="scared", anim="scared" if eye_on else "idle", **PROTA)
    cam = shot(t, dur, Camera((2.6, 2.4, 8), (0, 18, -95), 60), Camera((2.4, 2.2, 6.5), (0, 26, -95), 60), 0.05)
    return render(ciudad(eye=eye_on, dark=True), MIEDO, cam, [me], t)


def s11(t, dur, words):
    cam = shot(t, dur, Camera((0, 30, -40), (0, 46, -95), 46), Camera((0, 36, -60), (0, 46, -95), 46), 0.03)
    return render(ciudad(eye=True, dark=True), MIEDO, cam, [], t)


SCENES = [
    ("01_gancho", s01, "En esta ciudad, si te duermes más de diez segundos… *desapareces para siempre."),
    ("02_prohibido", s02, "El gobierno había *prohibido dormir. Nadie sabía por qué."),
    ("03_reglas", s03, "Solo había tres reglas: no cerrar los ojos, no quedarse solo… y nunca mirar al *cielo."),
    ("04_hospital", s04, "Después de sobrevivir semanas, encontré un hospital *secreto."),
    ("05_camas", s05, "Adentro había cientos de camas… *vacías."),
    ("06_maquina", s06, "Y todas las personas desaparecidas estaban conectadas a una *máquina."),
    ("07_sueno", s07, "¡No habían desaparecido! Estaban atrapados en un sueño *artificial."),
    ("08_control", s08, "Y alguien estaba usando sus mentes para *controlar la ciudad."),
    ("09_apague", s09, "Así que apagué la *máquina…"),
    ("10_gracias", s10, "…pero entonces escuché una voz: 'Gracias por *despertarme.'"),
    ("11_continuara", s11, "Continuará…"),
]
DESC = [
    ("Night city street full of exhausted blocky citizens with red bloodshot eyes holding coffee; one falls asleep and vanishes in a flash.", "night, streetlights"),
    ("Low angle toward a giant red billboard 'PROHIBIDO DORMIR' while zombie-like citizens walk past.", "night, red neon"),
    ("(a) A glowing sign with three rules; (b) the camera tilts up to the dark sky.", "night"),
    ("The boy walks toward an abandoned building with a green 'HOSPITAL' sign.", "dark red fog"),
    ("Long hospital ward with dozens of empty beds; the boy walks down the aisle; dolly.", "cold, flickering ceiling lights"),
    ("Underground lab: rows of glowing glass capsules with sleeping people inside.", "cyan glow"),
    ("Close-up of a sleeping face inside a capsule.", "cyan glow"),
    ("A giant screen: 'SUEÑO ARTIFICIAL · CONTROL: ACTIVO'; the boy stares.", "cyan + red text"),
    ("The boy pulls a big red lever; all capsules and lights go dark.", "lights cut to black"),
    ("Exterior: the dark city; a giant red eye opens in the sky; the boy looks up in terror.", "blackout, red eye glow"),
    ("Slow push toward the giant eye. Title: CONTINUARÁ…", "red"),
]

if __name__ == "__main__":
    serie("serie_05_dormir", SCENES, DESC, "Video 5 · \"Sobreviví 100 días en una ciudad donde nadie podía dormir\"",
          "supervivencia / ciencia ficción", title="*CONTINUARÁ…", tense=(3, 10), seed=5,
          sfx=[(0, "desapareces", "glitch", 0.9), (1, "prohibido", "boom", 0.8), (2, "cielo", "sting", 0.9), (3, 0.0, "steps", 0.8),
               (4, "vacías", "heartbeat", 0.8), (5, "máquina", "riser", 0.6), (6, "artificial", "sting", 0.8),
               (7, "controlar", "glitch", 0.8), (8, "máquina", "slam", 1.0), (9, "gracias", "boom", 1.2), (10, 0.0, "heartbeat", 0.8)])
