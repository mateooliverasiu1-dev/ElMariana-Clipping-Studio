"""Serie Roblox · Video 3: "No te conectes a las 3:00 AM" (terror / misterio).
    python explainers/serie_03_3am.py [frames | --sin-voz | storyboard]"""
from __future__ import annotations

import math
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from blocky3d import INTERIOR, INTERIOR_MIEDO, Camera, Char, Glow, Item, T, box_mesh, decal, desk, portrait  # noqa: E402
from historia3d import PROTA, serie  # noqa: E402
from sets3d import ROJO, city, clock_tex, interior, panel, phase, render, shot, wfind  # noqa: E402

P0 = dict(shirt=(80, 80, 88), pants=(50, 50, 56), skin=(150, 150, 158), hat=None)
RED = (230, 40, 40)


def scr(kind):
    if kind == "juego":
        return panel([("SERVIDORES", (255, 255, 255)), ("Bosque  ·  Pizza  ·  Carreras", (150, 200, 255))], bg=(30, 60, 110), accent=(40, 160, 90))
    if kind == "invita":
        return panel([("PLAYER_0", RED), ("te invitó a un", (230, 230, 230)), ("servidor privado", (230, 230, 230)), ("ACEPTAR", (90, 230, 120))],
                     bg=(14, 14, 18), accent=(150, 20, 20))
    if kind == "salir":
        return panel([("SALIR", (255, 255, 255)), ("ERROR", RED)], bg=(40, 8, 10), accent=(200, 30, 30))
    if kind == "negro":
        return panel([" "], bg=(4, 4, 6))
    if kind == "tu":
        return panel([("TU CUENTA", (90, 230, 120)), ("te invitó a un", (230, 230, 230)), ("servidor privado", (230, 230, 230))],
                     bg=(14, 14, 18), accent=(150, 20, 20))
    return panel(["…"])


@lru_cache(maxsize=None)
def cuarto(screen="juego", scary=False):
    w = interior(0, 0, 14, 12, 8, (54, 58, 80) if not scary else (50, 30, 40), (100, 80, 64))
    w.items += desk(0, -4.0, screen=scr(screen))
    w.items += [Item(box_mesh(2.2, 0.3, 2.2), T(0, 1.5, -1.6), (40, 40, 48)), Item(box_mesh(2.2, 2.6, 0.3), T(0, 2.8, -0.5), (40, 40, 48))]
    w.items.append(decal(2.4, 1.2, T(-4.0, 6.0, -5.84), clock_tex(), emit=1.0))
    w.items += [Item(box_mesh(3, 3.4, 0.2), T(4.4, 4.6, -5.85), (20, 30, 60)), Item(box_mesh(0.8, 0.8, 0.8), T(4.4, 5.4, -5.7), (240, 240, 220), emit=1)]
    col = (120, 20, 20) if screen in ("invita", "salir", "tu") else (40, 80, 140)
    w.glows += [Glow((0, 4.0, -3.2), col, 6.0), Glow((-4.0, 6.0, -5.3), (100, 10, 10), 2.0)]
    return w


def sentado(face="neutral", anim="type"):
    return Char(0, -1.5, yaw=math.pi, anim=anim, face=face, **PROTA)


def s01(t, dur, words):
    cam = shot(t, dur, Camera((3.5, 6.5, 5.5), (0, 4.0, -4.2), 54), Camera((0.6, 4.6, 0.2), (0, 4.0, -4.2), 48))
    return render(cuarto("invita"), INTERIOR, cam, [sentado("worried")], t)


def s02(t, dur, words):
    k, lt = phase(t, [0, wfind(words, "player", dur * 0.45), dur])
    if k == 0:
        cam = shot(t, 1, Camera((-4.5, 5.0, 2.5), (0, 4.4, -1.5), 50), Camera((-3.8, 4.8, 1.5), (0, 4.4, -1.5), 50), k=lt)
        return render(cuarto("juego"), INTERIOR, cam, [Char(0, -1.5, yaw=math.pi - 0.5, anim="type", face="happy", **PROTA)], t)
    cam = shot(t, 1, Camera((0.3, 4.4, 0.6), (0, 4.0, -4.6), 60), Camera((0.1, 4.4, 0.2), (0, 4.0, -4.6), 58), 0.03, k=lt)
    return render(cuarto("invita"), INTERIOR, cam, [], t)


@lru_cache(maxsize=None)
def mapa(msg=False):
    w = city("noche", ruined=True, seed=9)
    if msg:
        w.items.append(decal(24, 7.5, T(0, 17, -48), panel([("NO DEBISTE ENTRAR", (255, 40, 40))], bg=(10, 0, 0), w=1024, h=320), emit=1.0))
    return w


def s03(t, dur, words):
    me = Char(0, 0, yaw=math.pi, face="worried", **PROTA)
    cam = shot(t, dur, Camera((4, 26, 22), (0, 2, -6), 50), Camera((3, 18, 16), (0, 2, -6), 50), 0.02)
    return render(mapa(), ROJO, cam, [me], t)


def s04(t, dur, words):
    z = -2 - 8 * t / dur
    me = Char(-1.5, z, yaw=math.pi, anim="walk", speed=0.7, face="worried", **PROTA)
    cam = shot(t, dur, Camera((4.5, 3.2, z + 14), (-1, 3.4, z - 6), 52), Camera((4.0, 3.0, z + 12.5), (-1, 3.4, z - 6), 52), 0.04)
    return render(mapa(), ROJO, cam, [me], t)


def s05(t, dur, words):
    me = Char(-1.5, -10, yaw=math.pi, face="scared", anim="shiver" if t > dur * 0.6 else "idle", **PROTA)
    p0 = Char(0.5, -40, yaw=0.0, face="evil", **P0)
    cam = shot(t, dur, Camera((0.6, 5.6, -3.0), (0, 3.5, -40), 34), Camera((0.2, 5.2, -5.0), (0.4, 3.5, -40), 24), 0.03)
    return render(mapa(), ROJO, cam, [me, p0], t)


def s06(t, dur, words):
    sc = "salir" if int(t * 6) % 2 == 0 else "negro"
    cam = shot(t, dur, Camera((-3.0, 5.6, 3.0), (0, 4.2, -2), 52), Camera((-2.2, 5.0, 1.5), (0, 4.2, -2), 50), 0.07)
    return render(cuarto(sc, True), INTERIOR_MIEDO, cam, [Char(0, -1.5, yaw=math.pi - 0.6, anim="type", speed=2.2, face="scared", **PROTA)], t)


def s07(t, dur, words):
    me = Char(-4.2, -8, yaw=math.pi + 0.4, face="scared", anim="scared", **PROTA)
    cam = shot(t, dur, Camera((-0.5, 3.0, 4.0), (0, 13, -48), 62), Camera((-0.8, 2.6, 2.0), (0, 14, -48), 60), 0.05)
    return render(mapa(True), ROJO, cam, [me], t)


def s08(t, dur, words):
    z = -40 + 30 * min(1.0, t / dur) ** 1.4
    p0 = Char(0.5, z, yaw=0.0, anim="run", speed=1.3, face="evil", **P0)
    cam = shot(t, dur, Camera((0.0, 3.6, -4.0), (0.5, 3.6, z), 46), Camera((0.2, 3.8, -4.5), (0.5, 3.8, z), 46), 0.12)
    return render(mapa(True), ROJO, cam, [p0], t)


def s09(t, dur, words):
    sc = "negro" if t < dur * 0.55 else "tu"
    cam = shot(t, dur, Camera((5.5, 6.6, 5.5), (0, 3.8, -3), 52), Camera((4.5, 6.0, 4.0), (0, 3.8, -3), 50), 0.04)
    return render(cuarto(sc), INTERIOR, cam, [Char(0, -1.5, yaw=math.pi + 0.5, anim="sit", face="worried", **PROTA)], t)


@lru_cache(maxsize=None)
def cuarto_tu():
    w = cuarto("tu")
    w.items.append(decal(0.7, 0.7, T(-1.1, 4.62, -4.1), portrait(PROTA, (40, 40, 50), "evil", 256), emit=1.0))
    return w


def s10(t, dur, words):
    cam = shot(t, dur, Camera((0.2, 4.4, 0.6), (0, 4.0, -4.6), 60), Camera((0.05, 4.4, 0.2), (0, 4.0, -4.6), 56), 0.04)
    return render(cuarto_tu(), INTERIOR_MIEDO, cam, [], t)


def s11(t, dur, words):
    me = Char(0, -1.5, yaw=0.0, anim="shiver", face="scared", **PROTA)
    cam = shot(t, dur, Camera((0, 4.7, 4.5), (0, 4.4, -1.5), 46), Camera((0, 4.6, 2.6), (0, 4.4, -1.5), 46), 0.05)
    return render(cuarto("tu", True), INTERIOR_MIEDO, cam, [me], t)


SCENES = [
    ("01_gancho", s01, "Si alguna vez juegas Roblox a las tres de la mañana y recibes esta invitación… ¡*NO la aceptes!"),
    ("02_player", s02, "Estaba jugando tranquilo cuando un usuario llamado *PLAYER_0 me invitó a un servidor privado."),
    ("03_nadie", s03, "Cuando entré, no había *nadie."),
    ("04_ciudad", s04, "El mapa parecía una ciudad *abandonada…"),
    ("05_jugador", s05, "…hasta que vi a un jugador parado frente a *mí."),
    ("06_salir", s06, "Intenté salir… pero el botón no *funcionaba."),
    ("07_mensaje", s07, "Entonces apareció un mensaje: '*NO DEBISTE ENTRAR.'"),
    ("08_corre", s08, "¡Y ese jugador comenzó a *correr hacia mí!"),
    ("09_otra", s09, "Cuando por fin cerré el juego, recibí *otra invitación…"),
    ("10_cuenta", s10, "…esta vez, enviada desde mi *propia cuenta."),
    ("11_pregunta", s11, "¿Quién estaba usando mi cuenta?"),
]
DESC = [
    ("Dark bedroom at 3:00 AM (red wall clock); the boy sits at his computer; camera pushes toward the screen showing a red invitation from PLAYER_0.", "dark room, cold monitor glow, red clock"),
    ("(a) The boy plays happily; (b) close-up of the screen: 'PLAYER_0 te invitó a un servidor privado'.", "monitor glow"),
    ("High aerial shot: the boy alone in the middle of an abandoned city under a red sky.", "red sky, fog"),
    ("Low tracking shot behind the boy walking among ruined buildings and wrecked cars.", "red sky"),
    ("Over-the-shoulder long-lens shot: a gray faceless player stands still far down the street; slow zoom in.", "red fog"),
    ("The boy smashes the keyboard; the screen flickers between 'SALIR - ERROR' and black.", "red interior light"),
    ("Low angle: a giant floating red message in the sky: 'NO DEBISTE ENTRAR'.", "red sky"),
    ("The gray player sprints toward the boy; violent handheld shake.", "red fog"),
    ("Back in the bedroom: black screen, then a new invitation appears.", "dark room"),
    ("Close-up of the screen: the invitation comes from his own account, with his own photo smiling evilly.", "red"),
    ("Slow push-in on the boy's terrified face lit by the screen. Title: ¿QUIÉN ESTABA USANDO MI CUENTA?", "red"),
]

if __name__ == "__main__":
    serie("serie_03_3am", SCENES, DESC, "Video 3 · \"No te conectes a Roblox a las 3:00 AM\"", "terror / misterio",
          title="¿QUIÉN ESTABA USANDO MI *CUENTA?", tense=(2, 10), seed=3,
          sfx=[(0, "no", "sting", 0.9), (1, "player", "ding", 0.6), (2, 0.0, "riser", 0.4), (4, "mí", "heartbeat", 0.9),
               (5, 0.1, "glitch", 0.8), (5, "funcionaba", "glitch", 0.8), (6, "no", "boom", 1.0), (7, 0.0, "steps", 0.8),
               (7, "correr", "sting", 1.0), (8, "otra", "ding", 0.7), (9, "propia", "glitch", 0.9), (10, 0.0, "boom", 0.9)])
