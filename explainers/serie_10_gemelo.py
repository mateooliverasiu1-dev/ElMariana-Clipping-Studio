"""Serie Roblox · Video 10: "Mi hermano gemelo me robó la vida" (drama / suspenso / giro).
    python explainers/serie_10_gemelo.py [frames | --sin-voz | storyboard]"""
from __future__ import annotations

import math
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from blocky3d import INTERIOR, INTERIOR_MIEDO, Camera, Char, Glow, Item, T, World, bed, box_mesh, decal, food, portrait  # noqa: E402
from historia3d import PROTA, serie  # noqa: E402
from sets3d import interior, panel, phase, render, shot, wfind  # noqa: E402

GEMELO = dict(PROTA)
PAPA = dict(shirt=(60, 90, 160), pants=(50, 50, 60), skin=(250, 216, 178), hat="hair", hat_col=(80, 60, 40), glasses=True)
MAMA = dict(shirt=(170, 110, 200), pants=(70, 60, 90), skin=(250, 216, 178), hat="hair", hat_col=(140, 70, 40))
WALL = (196, 210, 190)


def foto_doble(bg, f1="happy", f2="happy"):
    a = portrait(GEMELO, bg, f1, 256)
    b = portrait(PROTA, bg, f2, 256)
    im = Image.new("RGBA", (a.width * 2, a.height), (250, 248, 240, 255))
    im.paste(a, (0, 0))
    im.paste(b, (a.width, 0))
    return im


@lru_cache(maxsize=None)
def cuarto(scary=False):
    w = World()
    wall = WALL if not scary else (140, 120, 130)
    from blocky3d import flat
    w.ground.append(flat(-7, -6, 7, 6, (140, 104, 76)))
    w.items += [Item(box_mesh(0.3, 8, 12), T(-7, 4, 0), wall, shadow=False), Item(box_mesh(0.3, 8, 12), T(7, 4, 0), wall, shadow=False),
                Item(box_mesh(14, 0.3, 12), T(0, 8, 0), (240, 236, 228), shadow=False),
                Item(box_mesh(14, 8, 0.3), T(0, 4, 6), wall, shadow=False)]
    # pared del fondo con hueco para el espejo (x de -1.6 a 1.6, y de 1 a 7)
    w.items += [Item(box_mesh(5.4, 8, 0.3), T(-4.3, 4, -6), wall, shadow=False), Item(box_mesh(5.4, 8, 0.3), T(4.3, 4, -6), wall, shadow=False),
                Item(box_mesh(3.2, 1.0, 0.3), T(0, 0.5, -6), wall, shadow=False), Item(box_mesh(3.2, 1.0, 0.3), T(0, 7.5, -6), wall, shadow=False)]
    w.items += [Item(box_mesh(3.6, 0.3, 0.4), T(0, 7.05, -5.9), (200, 170, 90)), Item(box_mesh(3.6, 0.3, 0.4), T(0, 0.95, -5.9), (200, 170, 90)),
                Item(box_mesh(0.3, 6.2, 0.4), T(-1.75, 4, -5.9), (200, 170, 90)), Item(box_mesh(0.3, 6.2, 0.4), T(1.75, 4, -5.9), (200, 170, 90))]
    # el "reflejo": un cuarto espejo detrás de la pared
    w.ground.append(flat(-7, -18, 7, -6, (140, 104, 76)))
    w.items += [Item(box_mesh(14, 8, 0.3), T(0, 4, -18), wall, shadow=False), Item(box_mesh(0.3, 8, 12), T(-7, 4, -12), wall, shadow=False),
                Item(box_mesh(0.3, 8, 12), T(7, 4, -12), wall, shadow=False), Item(box_mesh(14, 0.3, 12), T(0, 8, -12), (240, 236, 228), shadow=False)]
    w.items += bed(4.5, 2.5, yaw=-math.pi / 2, sheet=(200, 80, 80)) + bed(4.5, -14.5, yaw=-math.pi / 2, sheet=(200, 80, 80))
    w.items.append(decal(4.4, 2.2, T(-6.84, 5.2, 1.5, yaw=math.pi / 2), foto_doble((200, 220, 240))))
    w.items.append(Item(box_mesh(1.0, 0.6, 1.0), T(0, 7.6, 0), (255, 236, 190), emit=1.0, shadow=False))
    w.items.append(decal(3.2, 6.0, T(0, 4, -5.95), Image.new("RGBA", (64, 128), (170, 220, 255, 46))))
    return w


def reflejo(c: Char) -> Char:
    """Personaje reflejado en el espejo (pared en z = -6)."""
    return Char(c.x, -12 - c.z, yaw=math.pi - c.yaw, anim=c.anim, face=c.face, phase=c.phase, shirt=c.shirt, pants=c.pants,
                skin=c.skin, hat=c.hat, hat_col=c.hat_col)


def s01(t, dur, words):
    ge = Char(4.0, 2.0, yaw=-math.pi / 2, anim="sit", face="smile", hold=(250, 250, 240), y=0.9, **GEMELO)
    me = Char(-3.0, 4.6, yaw=math.pi / 2 + 0.6, anim="scared", face="scared", **PROTA)
    cam = shot(t, dur, Camera((-6.2, 6.8, -4.8), (2, 3, 2.5), 56), Camera((-5.8, 6.4, -4.0), (2.5, 3, 2.5), 52))
    return render(cuarto(), INTERIOR, cam, [ge, me], t)


def s02(t, dur, words):
    cam = shot(t, dur, Camera((-2.0, 5.2, 1.5), (-6.8, 5.2, 1.5), 52), Camera((-3.6, 5.2, 1.5), (-6.8, 5.2, 1.5), 50), 0.03)
    return render(cuarto(), INTERIOR, cam, [], t)


@lru_cache(maxsize=None)
def comedor():
    w = interior(0, -40, 18, 16, 8, (230, 214, 190), (150, 110, 80))
    w.items += [Item(box_mesh(8, 0.3, 4), T(0, 2.4, -42), (160, 110, 70))]
    for sx in (-3.6, 3.6):
        for sz in (-43.6, -40.4):
            w.items.append(Item(box_mesh(0.3, 2.4, 0.3), T(sx, 1.2, sz), (130, 90, 60)))
    for k, kind in enumerate(("pizza", "pastel", "burger")):
        w.items += food(kind, T(-2.5 + k * 2.5, 2.55, -42))
    w.items.append(Item(box_mesh(1.0, 0.6, 1.0), T(0, 7.6, -42), (255, 236, 190), emit=1.0, shadow=False))
    w.items.append(Item(box_mesh(4, 3.6, 2), T(7.5, 1.8, -46), (200, 190, 170)))
    w.items.append(Item(box_mesh(1.8, 0.3, 0.1), T(7.5, 2.8, -44.95), (240, 230, 210)))
    return w


def mesa(t, gemelo_face="happy"):
    return [Char(-2.4, -44.2, yaw=0.0, anim="sit", face="happy", **PAPA), Char(2.4, -44.2, yaw=0.0, anim="sit", face="happy", **MAMA),
            Char(0, -39.6, yaw=math.pi, anim="sit", face=gemelo_face, **GEMELO)]


def s03(t, dur, words):
    me = Char(-6.5, -34.5, yaw=math.pi + 0.6, face="scared", **PROTA)
    cam = shot(t, dur, Camera((-7.5, 7, -30), (0, 3, -42), 54), Camera((-6.5, 6.4, -31.5), (0, 3, -42), 52))
    return render(comedor(), INTERIOR, cam, mesa(t) + [me], t)


def s04(t, dur, words):
    ma = Char(1.4, -39.6, yaw=-math.pi / 2, anim="clap", face="happy", **MAMA)
    pa = Char(-2.4, -44.2, yaw=0.2, anim="clap", face="happy", **PAPA)
    ge = Char(0, -39.6, yaw=math.pi, anim="sit", face="happy", **GEMELO)
    cam = shot(t, dur, Camera((7, 6.6, -30), (0, 3.2, -42), 50), Camera((6, 6.2, -31.5), (0, 3.2, -42), 48))
    return render(comedor(), INTERIOR, cam, [ma, pa, ge], t)


@lru_cache(maxsize=None)
def pasillo():
    w = interior(0, -80, 10, 20, 8, (210, 200, 180), (140, 104, 76))
    bgs = [(200, 220, 240), (240, 210, 200), (210, 240, 210), (240, 236, 200)]
    for k in range(4):
        w.items.append(decal(3.6, 1.8, T(-4.84, 5.0 - (k % 2) * 2.3, -86 + k * 3, yaw=math.pi / 2), foto_doble(bgs[k], "happy", "smile")))
    return w


def s05(t, dur, words):
    cam = shot(t, dur, Camera((1.5, 4.6, -73), (-4.8, 4.0, -84), 52), Camera((1.0, 4.4, -79), (-4.8, 4.0, -86), 50), 0.03)
    return render(pasillo(), INTERIOR, cam, [], t)


def s06(t, dur, words):
    me = Char(5, -42.5, yaw=math.pi / 2 + 0.3, anim="point", face="worried", **PROTA)
    ma = Char(7.5, -43.5, yaw=-math.pi / 2 - 0.2, anim="idle", face="sad", **MAMA)
    cam = shot(t, dur, Camera((-1, 6.5, -32.5), (6.3, 3.4, -43.5), 52), Camera((0, 6.2, -33.5), (6.3, 3.4, -43.5), 50))
    return render(comedor(), INTERIOR, cam, [me, ma], t)


ACTA = panel([("ACTA DE", (60, 60, 60)), ("NACIMIENTO", (60, 60, 60)), ("· · · · ·", (150, 150, 150))], bg=(250, 244, 226), w=384, h=512)


def s07(t, dur, words):
    k, lt = phase(t, [0, wfind(words, "abrió", dur * 0.4), dur])
    if k == 0:
        ma = Char(7.5, -43.5, yaw=-0.6, anim="idle", face="cry", **MAMA)
        cam = shot(t, 1, Camera((5.6, 5.0, -40.8), (7.5, 4.4, -43.5), 44), Camera((5.9, 4.9, -41.4), (7.5, 4.4, -43.5), 44), k=lt)
        return render(comedor(), INTERIOR, cam, [ma], t)
    papers = [decal(1.2, 1.6, T(7.0, 2.62, -44.6, pitch=-math.pi / 2, yaw=-0.1), ACTA),
              decal(1.2, 1.6, T(8.2, 2.62, -44.5, pitch=-math.pi / 2, yaw=0.12), ACTA)]
    cam = shot(t, 1, Camera((7.6, 6.0, -41.8), (7.6, 2.6, -44.6), 48), Camera((7.6, 5.4, -42.6), (7.6, 2.6, -44.6), 46), 0.03, k=lt)
    return render(comedor(), INTERIOR, cam, [], t, items=papers + [Item(box_mesh(3.4, 0.2, 2), T(7.6, 2.5, -44.8), (180, 150, 110))])


def s08(t, dur, words):
    ma = Char(7.5, -43.5, yaw=-1.1, anim="idle", face="cry", **MAMA)
    cam = shot(t, dur, Camera((2.8, 4.8, -41.2), (7.5, 4.4, -43.6), 42), Camera((3.4, 4.7, -41.6), (7.5, 4.4, -43.6), 42), 0.05)
    return render(comedor(), INTERIOR_MIEDO, cam, [ma], t)


def s09(t, dur, words):
    gone = wfind(words, "desaparecer", dur * 0.55)
    me = Char(1.2, -2.6, yaw=math.pi, anim="idle", face="scared", **PROTA)
    flick = t > gone and (t - gone > 0.6 or int(t * 16) % 2 == 0)
    refl = [] if flick else [reflejo(me)]
    cam = shot(t, dur, Camera((-2.5, 5.2, 2.5), (0.2, 4.2, -9), 48), Camera((-2.2, 5.0, 1.5), (0.2, 4.2, -9), 46), 0.04 if not flick else 0.12)
    return render(cuarto(True), INTERIOR_MIEDO, cam, [me] + refl, t)


def s10(t, dur, words):
    me = Char(1.2, -2.6, yaw=math.pi, anim="shiver", face="scared", **PROTA)
    ge = Char(0.6, 1.2, yaw=math.pi - 0.2, anim="idle", face="evil", **GEMELO)
    cam = shot(t, dur, Camera((-2.5, 5.2, 2.5), (0.2, 4.2, -9), 46), Camera((-2.3, 5.0, 1.8), (0.2, 4.2, -9), 44), 0.05)
    return render(cuarto(True), INTERIOR_MIEDO, cam, [me, ge, reflejo(ge)], t)


def s11(t, dur, words):
    ge = Char(0.2, -2.6, yaw=math.pi, anim="idle", face="evil", **GEMELO)
    cam = shot(t, dur, Camera((0.6, 4.8, 3.5), (0, 4.4, -10), 46), Camera((0.3, 4.6, -3.0), (0, 4.4, -10), 42), 0.03)
    return render(cuarto(True), INTERIOR_MIEDO, cam, [reflejo(ge)], t)


SCENES = [
    ("01_gancho", s01, "Mi hermano gemelo llevaba diez años desaparecido… entonces, ¿por qué estaba sentado en mi *habitación?"),
    ("02_accidente", s02, "Cuando era niño, mis papás me dijeron que había desaparecido en un *accidente."),
    ("03_cenando", s03, "Pero esa noche… estaba cenando con mis *padres."),
    ("04_ido", s04, "Lo raro es que actuaban como si nunca se hubiera *ido."),
    ("05_fotos", s05, "Hasta tenían fotos *recientes de nosotros dos."),
    ("06_pregunta", s06, "Le pregunté a mi mamá qué estaba *pasando."),
    ("07_actas", s07, "Ella empezó a llorar… y abrió un cajón con dos actas de *nacimiento."),
    ("08_tu", s08, "Y me dijo: 'Hijo… *tú eres el que desapareció hace diez años.'"),
    ("09_espejo", s09, "Me miré al espejo… y mi reflejo empezó a *desaparecer."),
    ("10_casa", s10, "Entonces escuché a mi hermano decir: 'Bienvenido de vuelta a *casa.'"),
    ("11_pregunta", s11, "¿Cuál de los dos era real?"),
]
DESC = [
    ("The boy freezes in his bedroom doorway: his identical twin sits on the bed holding an old photo, smiling.", "warm lamp light"),
    ("Slow dolly toward a framed photo of two identical kids on the wall.", "warm interior"),
    ("Dining room: parents eat and laugh with the twin while the boy watches from the corner.", "warm"),
    ("The mother hugs and applauds the twin; the father laughs.", "warm"),
    ("Hallway lined with recent photos of the two identical boys together.", "warm"),
    ("The boy points and asks his mother; she looks down, sad.", "warm"),
    ("(a) The mother starts crying; (b) top-down close-up of two birth certificates in an open drawer.", "warm turning cold"),
    ("Close-up of the mother crying: 'Tú eres el que desapareció'.", "red"),
    ("The boy faces a mirror; his reflection flickers and vanishes.", "red, glitch"),
    ("In the mirror, the twin appears behind him with an evil smile.", "red"),
    ("Slow push into the mirror where only the twin remains. Title: ¿CUÁL DE LOS DOS ERA REAL?", "red"),
]

if __name__ == "__main__":
    serie("serie_10_gemelo", SCENES, DESC, "Video 10 · \"Mi hermano gemelo me robó la vida\"", "drama / suspenso / giro inesperado",
          title="¿CUÁL DE LOS DOS ERA *REAL?", tense=(5, 10), seed=10,
          sfx=[(0, "habitación", "sting", 0.9), (1, "accidente", "boom", 0.6), (2, "padres", "crowd", 0.5), (4, "recientes", "click", 0.7),
               (5, "pasando", "heartbeat", 0.7), (6, "abrió", "slam", 0.6), (7, "tú", "boom", 1.0), (8, "desaparecer", "glitch", 1.0),
               (9, "casa", "sting", 1.0), (10, 0.0, "heartbeat", 0.8)])
