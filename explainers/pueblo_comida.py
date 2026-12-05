"""Historia 3D: "En este pueblo, cada persona tiene UNA sola comida favorita".

Personajes de bloques originales, narrados en primera persona por el "diferente".
Todo se dibuja con explainers/blocky3d.py (CPU, sin Blender).

    python explainers/pueblo_comida.py              -> video con la voz de Alex chistosa
    python explainers/pueblo_comida.py frames       -> fotogramas de muestra
    python explainers/pueblo_comida.py --sin-voz    -> solo música y subtítulos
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
from blocky3d import (DIA, MIEDO, NOCHE, SKINS, TARDE, Camera, Char, Item, Renderer, T, World, box_mesh,  # noqa: E402
                      bunting, cam_lerp, char_items, cyl_mesh, flat, food, handheld, hill, house, lamp,
                      restaurant, string_lights, tile_ground, tree)
from historia3d import Story, cozy_music  # noqa: E402

ease = E.ease
REST = [(-16, "TACOS", (242, 222, 190), (232, 96, 40), "taco", (240, 196, 80)),
        (0, "PIZZA", (236, 236, 226), (206, 44, 44), "pizza", (245, 170, 80)),
        (16, "DONAS", (250, 226, 236), (228, 104, 170), "dona", (232, 160, 200))]
NARR_HOUSE_X = 34
SHIRTS = [(230, 80, 70), (80, 160, 240), (250, 200, 60), (120, 200, 110), (200, 120, 220), (250, 150, 60),
          (90, 200, 200), (240, 240, 240), (150, 110, 80)]
HATS = ["party", "cap", "hair", "puff", None, "beanie", "party", "hair"]

NARR = dict(shirt=(40, 90, 210), pants=(30, 40, 80), skin=(245, 245, 245), hat="beanie", hat_col=(30, 70, 190))
KEVIN = dict(shirt=(245, 140, 40), pants=(70, 60, 50), skin=(226, 180, 140), hat="cap", hat_col=(210, 50, 50))
ROSA = dict(shirt=(220, 60, 70), pants=(60, 60, 90), skin=(250, 216, 178), hat="hair", hat_col=(110, 66, 40))
BETO = dict(shirt=(240, 150, 190), pants=(80, 70, 110), skin=(186, 132, 96), hat="puff", hat_col=(245, 230, 200))


# ------------------------------------------------------------------ pueblo
@lru_cache(maxsize=None)
def town(mood: str, rest_lit: bool, fiesta: bool) -> World:
    lt = {"dia": DIA, "tarde": TARDE, "noche": NOCHE, "miedo": MIEDO}[mood]
    night = lt.night
    w = World()
    grass = {"dia": (112, 188, 96), "tarde": (120, 160, 90), "noche": (50, 96, 62), "miedo": (50, 60, 50)}[mood]
    w.ground += tile_ground(-160, -160, 160, 160, grass)
    w.ground += [flat(-160, -4, 160, 4, (72, 76, 86)), flat(-160, 4, 160, 7, (205, 203, 196)),
                 flat(-160, -7, 160, -4, (205, 203, 196))]
    w.ground += [flat(x - 1.4, -0.2, x + 1.4, 0.2, (235, 225, 120), y=0.005) for x in range(-150, 151, 8)]
    for x, name, wall, acc, _, _ in REST:
        it, gl = restaurant(x, -12.5, name, wall, acc, lit=1.0 if (rest_lit and night) or not night else 0.0)
        if not night:
            it = [i for i in it]
        w.items += it
        w.glows += gl if night and rest_lit else []
    houses = [(-32, (210, 225, 240), (60, 90, 150)), (-46, (240, 210, 190), (120, 70, 60)),
              (NARR_HOUSE_X, (170, 215, 250), (250, 170, 60)), (48, (220, 240, 220), (80, 130, 80))]
    for x, wall, roof in houses:
        lit = 1.0 if night and (x == NARR_HOUSE_X or mood == "noche") else 0.0
        it, gl = house(x, -12.5, wall=wall, roof=roof, lit=lit)
        w.items += it
        w.glows += gl
    for x, wall, roof in ((-24, (235, 230, 210), (90, 80, 140)), (-4, (250, 220, 200), (180, 80, 70)),
                          (16, (210, 230, 250), (70, 110, 160)), (36, (240, 240, 210), (150, 100, 60))):
        it, gl = house(x, 26, wall=wall, roof=roof, yaw=math.pi, lit=0.8 if night and mood == "noche" else 0.0)
        w.items += it
        w.glows += gl
    for x in (-8, 8, 24.5, -39, 41):
        w.items += tree(x, -10, 0.85)
    for x in (-40, -24, -8, 8, 24, 40, 56):
        it, gl = lamp(x, 5.6, on=night)
        w.items += it
        w.glows += gl
    for k, x in enumerate((-120, -60, 0, 60, 120)):
        w.items.append(hill(x, -125, 80, 22 + 8 * (k % 2), (96, 170, 96) if not night else (36, 62, 50)))
        w.items.append(hill(x + 30, 130, 80, 20, (96, 170, 96) if not night else (36, 62, 50)))
    if not night:
        w.items += bunting(-22, 22, 10.5, -1.5)
    if fiesta:
        hx = NARR_HOUSE_X
        w.items += [Item(box_mesh(9, 0.35, 2.6), T(hx, 2.4, -1.2), (250, 250, 245)),
                    Item(box_mesh(8.8, 0.06, 2.62), T(hx, 2.6, -1.2), (230, 70, 70), shadow=False)]
        for sx in (-4, 4):
            for sz in (-2.2, -0.2):
                w.items.append(Item(box_mesh(0.3, 2.4, 0.3), T(hx + sx, 1.2, sz), (150, 110, 80)))
        kinds = ["taco", "pizza", "sushi", "burger", "dona", "helado", "pastel", "taco", "sushi"]
        for k, kind in enumerate(kinds):
            w.items += food(kind, T(hx - 3.6 + k * 0.9, 2.62, -1.2 + (0.5 if k % 2 else -0.5), yaw=k))
        it, gl = string_lights(hx - 7, hx + 7, 8.6, -6.6, n=14)
        w.items += it
        w.glows += gl
        it, gl = string_lights(hx - 7, hx + 7, 8.0, 2.5, n=12)
        w.items += it
        w.glows += gl
    return w


def light_of(mood):
    return {"dia": DIA, "tarde": TARDE, "noche": NOCHE, "miedo": MIEDO}[mood]


def render(mood, cam, chars, t, rest_lit=True, fiesta=False, extra=()):
    base = town(mood, rest_lit, fiesta)
    w = World(ground=base.ground, items=list(base.items), glows=list(base.glows))
    for c in chars:
        w.items += char_items(c, t)
    w.items += list(extra)
    return Renderer(cam, light_of(mood)).render(w)


def npc(rng, x, z, yaw=0.0, **kw):
    d = dict(shirt=rng.choice(SHIRTS), skin=rng.choice(SKINS), hat=rng.choice(HATS),
             hat_col=rng.choice([(80, 160, 240), (240, 90, 120), (90, 200, 120), (250, 200, 60), (180, 110, 220)]),
             face=rng.choice(["happy", "smile", "smile"]), anim="idle", phase=rng.uniform(0, 6), speed=rng.uniform(0.85, 1.15))
    d.update(kw)
    return Char(x, z, yaw=yaw, **d)


def queues(rng, n=6, faces=None, anim="idle"):
    out = []
    for x, *_rest in REST:
        hold = _rest[4]
        for k in range(n):
            out.append(npc(rng, x + rng.uniform(-0.4, 0.4), -5.2 + k * 2.1, yaw=math.pi + rng.uniform(-0.25, 0.25),
                           face=rng.choice(faces) if faces else rng.choice(["happy", "smile"]), anim=anim, hold=hold))
    return out


def shot(t, dur, a, b, hand=0.05):
    return handheld(cam_lerp(a, b, ease(t / max(dur, 0.01))), t, hand)


def wfind(words, prefix):
    for w, _, a, _ in words:
        if w.lower().strip("¿¡,.…").startswith(prefix.lower()):
            return a
    return 0.0


# ------------------------------------------------------------------ escenas
def s_hook(t, dur, words):
    rng = random.Random(1)
    chars = []
    for k in range(24):
        x, z = rng.uniform(-13, 13), rng.uniform(-3.5, 5)
        kind = rng.choice(REST)
        chars.append(npc(rng, x, z, yaw=rng.uniform(-0.6, 0.6), anim=rng.choice(["idle", "eat", "eat", "cheer"]),
                         hold=kind[5], hat="party", face="happy"))
    cam = shot(t, dur, Camera((0, 6.2, 23), (0, 4.4, -4), 50), Camera((0, 5.6, 16), (0, 4.4, -4), 50))
    return render("dia", cam, chars, t)


def s_tres(t, dur, words):
    cuts = [0.0, wfind(words, "doña"), wfind(words, "y")]
    k = 2 if t >= cuts[2] > 0 else (1 if t >= cuts[1] > 0 else 0)
    x, name, wall, acc, kind, hold = REST[k]
    who = [KEVIN, ROSA, BETO][k]
    t0 = cuts[k]
    t1 = cuts[k + 1] if k < 2 else dur
    lt = (t - t0) / max(0.1, t1 - t0)
    c = Char(x, -3.2, yaw=0.15, face="happy", anim="eat", hold=hold, **who)
    rng = random.Random(10 + k)
    back = [npc(rng, x + dx, -6, yaw=math.pi, hold=hold, anim="eat") for dx in (-4, 4)]
    a = Camera((x + 2.4, 4.6, 7.5), (x, 6.2, -5), 56)
    b = Camera((x + 1.6, 4.8, 5.4), (x, 6.0, -5), 56)
    return render("dia", handheld(cam_lerp(a, b, ease(lt)), t, 0.04), [c] + back, t)


def s_filas(t, dur, words):
    rng = random.Random(3)
    cam = shot(t, dur, Camera((24, 15, 17), (0, 2, -3), 50), Camera((19, 12.5, 15), (0, 2, -3), 50), 0.03)
    return render("dia", cam, queues(rng, 7), t)


def s_yo(t, dur, words):
    me = Char(28, 1.5, yaw=-0.15, face="wink", anim="wave", **NARR)
    rng = random.Random(4)
    cam = shot(t, dur, Camera((28.6, 4.5, 8.8), (28, 3.8, 1.5), 42), Camera((28.4, 4.6, 7.4), (28, 3.8, 1.5), 42))
    return render("dia", cam, [me] + queues(rng, 5), t)


def s_cuarenta(t, dur, words):
    me = Char(0, 1, face="happy", anim="cheer", **NARR)
    extra = []
    kinds = ["taco", "pizza", "sushi", "burger", "dona", "helado", "pastel", "taco"]
    for k, kind in enumerate(kinds):
        ang = t * 1.4 + k * 2 * math.pi / len(kinds)
        r = 2.8 + 0.3 * math.sin(t * 2 + k)
        extra += food(kind, T(r * math.cos(ang), 7.6 + 0.5 * math.sin(ang * 2 + k), 1 + r * math.sin(ang),
                              yaw=t * 2 + k, pitch=0.4 * math.sin(t + k)))
    rng = random.Random(5)
    watchers = [npc(rng, x, -5.6, yaw=0, face="neutral") for x in (-9, -5.5, 5.5, 9)]
    ang = 0.25 * math.sin(t * 0.6) - 0.1
    cam = Camera((13 * math.sin(ang), 5.0, 1 + 13 * math.cos(ang)), (0, 5.0, 0), 50)
    return render("dia", handheld(cam, t, 0.05), [me] + watchers, t, extra=extra)


def s_raro(t, dur, words):
    me = Char(0, 0, face="worried", anim="idle", **NARR)
    rng = random.Random(6)
    ring = []
    for k in range(11):
        a = math.pi * (0.1 + 0.8 * k / 10)
        x, z = 8 * math.cos(a), -8 * math.sin(a) * 0.55 - 1
        yaw = math.atan2(-x, -z)
        ring.append(npc(rng, x, z, yaw=yaw, face=rng.choice(["angry", "worried", "neutral"]),
                        anim="point" if k % 3 == 0 else "idle"))
    cam = shot(t, dur, Camera((5, 4.6, 16), (0, 4, 0), 46), Camera((3.6, 4.4, 11.5), (0, 4.2, 0), 46))
    return render("tarde", cam, [me] + ring, t)


def s_apagon(t, dur, words):
    off = wfind(words, "apagaron") or dur * 0.5
    lit = t < off
    rng = random.Random(7)
    chars = queues(rng, 6, faces=["happy", "smile"] if lit else ["scared", "worried"], anim="idle" if lit else "scared")
    cam = shot(t, dur, Camera((0, 10, 21), (0, 5, -8), 52), Camera((0, 9.2, 17.5), (0, 5, -8), 52), 0.03)
    if not lit and t - off < 0.35:  # sacudida del apagón
        k = 1 - (t - off) / 0.35
        cam = Camera((cam.pos[0] + 0.25 * k * math.sin(t * 90), cam.pos[1], cam.pos[2]), cam.target, cam.fov, cam.roll)
    return render("noche", cam, chars, t, rest_lit=lit)


def s_kevin(t, dur, words):
    k = Char(-16, -4, yaw=0.1, face="sad", anim="sad", **KEVIN)
    rng = random.Random(8)
    others = [npc(rng, -21, -3.5, yaw=0.5, face="sad", anim="sad"), npc(rng, -11.5, -4.5, yaw=-0.4, face="worried", anim="shiver")]
    cam = shot(t, dur, Camera((-15.2, 4.9, 6.0), (-16, 4.2, -4), 48), Camera((-15.6, 4.8, 3.8), (-16, 4.2, -4), 48), 0.04)
    return render("noche", cam, [k] + others, t, rest_lit=False)


def s_hambre(t, dur, words):
    rng = random.Random(9)
    crowd = []
    adv = 5.0 * ease(t / dur) + 1.5 * t / dur
    for k in range(16):
        x = NARR_HOUSE_X + rng.uniform(-8, 8)
        z = 13 + rng.uniform(0, 7) - adv
        crowd.append(npc(rng, x, z, yaw=math.pi, face="hungry", anim="zombie", hat=None))
    cam = shot(t, dur, Camera((NARR_HOUSE_X + 0.5, 3.2, -6.2), (NARR_HOUSE_X, 4.4, 12), 54),
               Camera((NARR_HOUSE_X + 0.2, 3.0, -6.6), (NARR_HOUSE_X, 4.6, 12), 50), 0.06)
    return render("miedo", cam, crowd, t, rest_lit=False)


def s_platillos(t, dur, words):
    me = Char(NARR_HOUSE_X, -3.6, face="happy", anim="cheer", **NARR)
    rng = random.Random(11)
    guests = [npc(rng, NARR_HOUSE_X + x, 0.8, yaw=math.pi + 0.3 * math.copysign(1, x), anim="cheer", face="happy")
              for x in (-9.5, -7, 7, 9.5)]
    cam = shot(t, dur, Camera((NARR_HOUSE_X + 1, 5.6, 12), (NARR_HOUSE_X, 4.2, -2), 52),
               Camera((NARR_HOUSE_X + 0.5, 5.2, 9), (NARR_HOUSE_X, 4.2, -2), 52))
    return render("noche", cam, [me] + guests, t, rest_lit=False, fiesta=True)


def s_fila(t, dur, words):
    me = Char(NARR_HOUSE_X, -3.6, face="happy", anim="cheer", **NARR)
    rng = random.Random(12)
    line = []
    for k in range(18):
        line.append(npc(rng, NARR_HOUSE_X - 3 - k * 2.0, 1.2 + rng.uniform(-0.3, 0.3), yaw=math.pi / 2,
                        face=rng.choice(["happy", "smile"]), anim="idle"))
    cam = shot(t, dur, Camera((14, 5, 14), (24, 3, -1), 50), Camera((8, 17, 27), (24, 2, -2), 50), 0.03)
    return render("noche", cam, [me] + line, t, rest_lit=False, fiesta=True)


def s_final(t, dur, words):
    me = Char(NARR_HOUSE_X, 1.6, yaw=0.1, face="wink" if (t % 2.2) < 1.5 else "happy", anim="wave", **NARR)
    cam = shot(t, dur, Camera((NARR_HOUSE_X + 0.9, 4.9, 9.6), (NARR_HOUSE_X, 4.0, 1.6), 46),
               Camera((NARR_HOUSE_X + 0.5, 4.8, 8.0), (NARR_HOUSE_X, 4.0, 1.6), 46))
    return render("noche", cam, [me], t, rest_lit=False, fiesta=True)


SCENES = [
    ("01_gancho", s_hook, "En este pueblo, cada persona tiene *UNA sola comida favorita… y no come nada más en toda su *vida."),
    ("02_tres", s_tres, "Kevin solo come *tacos. Doña Rosa, solo *pizza. Y don Beto… solo *donas."),
    ("03_filas", s_filas, "Cada restaurante tiene una fila *gigante, y nadie, *nunca, se cambia de fila."),
    ("04_yo", s_yo, "Bueno… nadie, excepto *yo."),
    ("05_cuarenta", s_cuarenta, "Yo tengo *cuarenta comidas favoritas. Lunes, tacos. Martes, sushi. Miércoles, hamburguesa…"),
    ("06_raro", s_raro, "Por eso todos me ven *raro. Dicen que alguien sin una sola comida favorita… no es de *confiar."),
    ("07_apagon", s_apagon, "Pero un martes en la noche, los tres restaurantes *apagaron sus luces. Al mismo *tiempo."),
    ("08_kevin", s_kevin, "Nadie en el pueblo sabía cocinar otra cosa. Kevin *lloraba frente a su taquería."),
    ("09_hambre", s_hambre, "Al tercer día, todo el pueblo tenía *hambre… y empezaron a caminar hacia *mi casa."),
    ("10_platillos", s_platillos, "Porque yo era el *único que sabía preparar *cuarenta platillos."),
    ("11_fila", s_fila, "Ahora todo el pueblo hace fila… pero en *mi casa."),
    ("12_final", s_final, "¿Y tú? ¿Qué *comida elegirías para toda tu vida? Te leo en los *comentarios."),
]


# ------------------------------------------------------------------ música
def make_music(total, durs):
    sr = E.SR
    n = int((total + 1) * sr)
    out = np.zeros(n, np.float32)
    starts = np.concatenate([[0], np.cumsum(durs)])
    night0, fear1 = starts[6], starts[9]          # del apagón al hambre: suspenso
    bpm = 104
    beat = 60 / bpm
    rng = np.random.default_rng(4)

    def pluck(at, f, dur=0.45, g=0.25):
        s0 = int(at * sr)
        L = int(dur * sr)
        if s0 >= n:
            return
        tt = np.arange(L) / sr
        x = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 7)
        out[s0:s0 + L] += (g * x)[:len(out[s0:s0 + L])]

    happy = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
    mel = [72, 74, 76, 79, 76, 74, 72, 67]
    t = 0.0
    k = 0
    while t < total:
        sad = night0 <= t < fear1
        if not sad:
            ch = happy[(k // 8) % 4]
            pluck(t, E.note(ch[k % 3]), 0.4, 0.18)
            if k % 2 == 0:
                pluck(t, E.note(ch[0] - 12), 0.5, 0.22)
            if k % 4 == 1:
                pluck(t, E.note(mel[(k // 4) % 8]), 0.5, 0.12)
            s0 = int(t * sr)
            L = int(0.05 * sr)
            if k % 2 == 1 and s0 + L < n:
                out[s0:s0 + L] += 0.05 * rng.standard_normal(L) * np.exp(-np.arange(L) / sr * 60)
        else:
            if k % 4 == 0:
                pluck(t, E.note(45), 1.6, 0.3)
            if k % 8 == 3:
                pluck(t, E.note(rng.choice([81, 84, 88, 83])), 1.2, 0.07)
            if k % 4 == 0:   # latido
                for dt in (0.0, 0.22):
                    s0 = int((t + dt) * sr)
                    L = int(0.25 * sr)
                    tt = np.arange(L) / sr
                    if s0 + L < n:
                        out[s0:s0 + L] += 0.5 * np.sin(2 * np.pi * (55 * np.exp(-tt * 9) + 40) * tt) * np.exp(-tt * 14)
        t += beat / 2
        k += 1
    return out


class PuebloStory(Story):
    def make_music_with_fx(self, total, durs):
        starts = np.concatenate([[0], np.cumsum(durs)])
        m = self.base_music(total, durs, tense=[(starts[6], starts[9])], seed=3)
        i = 6
        words = self.timed_words(i, durs[i])
        off = next((a for w, _, a, _ in words if w.lower().startswith("apagaron")), durs[i] / 2)
        E.boom(m, sum(durs[:i]) + off, 2.2)
        return m


def main(argv=None):
    st = PuebloStory("pueblo_comida", SCENES, make_music,
                     preview_times=[(0, 2.0), (1, 1.0), (2, 2.0), (3, 1.2), (4, 2.0), (5, 2.0), (6, 3.6),
                                    (7, 3.5), (8, 5.0), (9, 2.0), (10, 3.0), (11, 3.0)])
    st.music_fn = st.make_music_with_fx
    st.run(argv)


if __name__ == "__main__":
    main()
