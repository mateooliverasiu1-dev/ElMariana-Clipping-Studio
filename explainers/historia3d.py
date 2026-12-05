"""Base para historias 3D narradas en primera persona ("En este pueblo…").

- Subtítulos de una palabra a la vez, al centro, con "pop" (las palabras con * van en amarillo).
- Sincroniza las palabras con la voz: usa Faster-Whisper (modelo tiny) si está instalado;
  si no, reparte las palabras según su largo.
- Cortes secos entre tomas (sin fundidos ni barra de progreso).
- Renderiza varias tomas en paralelo (ELMARIANA_3D_WORKERS, por defecto 2).
"""
from __future__ import annotations

import multiprocessing as mp
import os
import re

import numpy as np
from PIL import Image, ImageDraw

import engine as E
from engine import FPS, H, W, YELLOW, font

_ACTIVE = None
VOZ_HISTORIAS = "kokoro:em_alex@chistosa"   # voz elegida para las historias 3D


def clean(text: str) -> str:
    return text.replace("*", "")


def split_words(caption: str) -> list[tuple[str, bool]]:
    out = []
    for w in caption.split():
        hi = "*" in w
        out.append((w.replace("*", ""), hi))
    return out


def _letters(w: str) -> int:
    return max(1, len(re.sub(r"[^\wáéíóúñü]", "", w.lower())))


def estimate_times(words, t0, t1):
    """Reparte [t0, t1] entre las palabras según su largo (+ pausa en comas y puntos)."""
    weights = []
    for w, _ in words:
        k = _letters(w) + 2.5
        if w[-1:] in ",;":
            k += 3
        if w[-1:] in ".?!…:":
            k += 5
        weights.append(k)
    cum = np.concatenate([[0], np.cumsum(weights)]) / sum(weights)
    st = t0 + (t1 - t0) * cum
    return [(w, hi, float(st[i]), float(st[i + 1])) for i, (w, hi) in enumerate(words)]


def align_times(words, wav_path, offset):
    """Ubica cada palabra del guion con los tiempos que da Whisper (por posición de letras)."""
    from app.services import transcribe as Tr
    tr = Tr.transcribe(wav_path, language="es", model_size="tiny")
    ww = [w for w in Tr.all_words(tr) if w["w"].strip()]
    if len(ww) < 2:
        return None
    wl = np.array([_letters(w["w"]) for w in ww], float)
    wpos = np.concatenate([[0], np.cumsum(wl)])[:-1] / wl.sum()
    wst = np.array([w["start"] for w in ww], float)
    sl = np.array([_letters(w) for w, _ in words], float)
    spos = np.concatenate([[0], np.cumsum(sl)])[:-1] / sl.sum()
    st = np.interp(spos, wpos, wst) + offset
    end_last = ww[-1]["end"] + offset
    out = []
    for i, (w, hi) in enumerate(words):
        e = st[i + 1] if i + 1 < len(words) else end_last
        out.append((w, hi, float(st[i]), float(max(e, st[i] + 0.08))))
    return out


def draw_word(img: Image.Image, word: str, hi: bool, age: float, y=int(H * 0.56), size=104):
    """Una palabra al centro con borde negro y un pequeño salto al aparecer."""
    pop = 1.0 + (0.38 if hi else 0.22) * max(0.0, 1 - age / (0.12 if hi else 0.09))
    s = int(size * (1.2 if hi else 1.0) * pop)
    f = font(s)
    d = ImageDraw.Draw(img)
    col = YELLOW if hi else (255, 255, 255)
    while f.getlength(word) > W * 0.9 and s > 40:
        s -= 6
        f = font(s)
    d.text((W / 2 + 4, y + 7), word, font=f, anchor="mm", fill=(0, 0, 0, 120), stroke_width=12, stroke_fill=(0, 0, 0, 120))
    d.text((W / 2, y), word, font=f, anchor="mm", fill=col + (255,), stroke_width=11, stroke_fill=(0, 0, 0, 255))


class Story(E.Explainer):
    """scenes: [(nombre, fn(t, dur, words) -> Image RGB, subtítulo_con_*), ...]"""

    def __init__(self, slug, scenes, music_fn, **kw):
        self.captions = [s[2] for s in scenes]
        self.draw_fns = [s[1] for s in scenes]
        wrapped = []
        for i, (name, fn, cap) in enumerate(scenes):
            base = round(max(2.0, 0.36 * len(cap.split()) + E.VOICE_LEAD + E.VOICE_TAIL), 2)
            wrapped.append((name, self._make_fn(i), base, clean(cap)))
        kw.setdefault("default_voice", VOZ_HISTORIAS)
        super().__init__(slug, wrapped, music_fn, **kw)
        self.words = {}
        self.music_file = None
        self.use_music_file = True
        self.punch = True
        self.titles = {}          # escena -> (texto con *, "palabra" o segundos)
        self.no_captions = set()  # escenas sin subtítulo palabra por palabra (por ejemplo, la pregunta final)
        self.sfx_events = []      # (escena, "palabra" o segundos, tipo, volumen)
        self.cut_whoosh = 0.35
        self.sfx_fn = self.build_sfx

    def resolve(self, i, when, dur):
        if isinstance(when, str):
            for w, _, a, _ in self.timed_words(i, dur):
                if w.lower().strip("¿¡,.…'\"").startswith(when.lower()):
                    return a
            return dur * 0.5
        return float(when) if when >= 0 else dur + float(when)

    def build_sfx(self, total, durs):
        n = int((total + 1) * E.SR)
        out = np.zeros(n, np.float32)
        starts = np.concatenate([[0], np.cumsum(durs)])
        rng = np.random.default_rng(7)
        if self.cut_whoosh:
            for i in range(1, len(durs)):
                put(out, starts[i] - 0.18, sfx("whoosh", rng) * self.cut_whoosh)
        for i, when, kind, gain in self.sfx_events:
            put(out, starts[i] + self.resolve(i, when, durs[i]), sfx(kind, rng) * gain)
        return out

    def base_music(self, total, durs, tense=(), seed=1):
        """Canción de data/musica/ (o --musica); si no hay ninguna, música original generada."""
        path = self.music_file or E.find_music("historias")
        if path:
            print(f"Música: {path.name}", flush=True)
            return E.load_music_file(path, total, tense)
        print("Música: original generada (pon tu canción en data/musica/ para usarla)", flush=True)
        return cozy_music(total, durs, tense=tense, seed=seed)

    def _make_fn(self, i):
        def fn(t, dur):
            words = self.timed_words(i, dur)
            img = self.draw_fns[i](t, dur, words)
            if self.punch:
                for w, hi, a, b in words:
                    if hi and 0 <= t - a < 0.35:
                        img = punch_zoom(img, 1 - (t - a) / 0.35)
                        break
            img = img.convert("RGBA")
            if i in self.titles:
                text, when = self.titles[i]
                t0 = self.resolve(i, when, dur)
                if t >= t0:
                    draw_title(img, text, t - t0)
            for w, hi, a, b in ([] if i in self.no_captions else words):
                if a <= t < b + (0.25 if w[-1:] in ".?!…" else 0.0):
                    draw_word(img, w.strip(",.;:"), hi, t - a)
                    break
            return img
        return fn

    def timed_words(self, i, dur):
        if i not in self.words:
            self.words[i] = estimate_times(split_words(self.captions[i]), E.VOICE_LEAD, max(E.VOICE_LEAD + 0.5, dur - E.VOICE_TAIL))
        return self.words[i]

    def word_start(self, i, n, dur):
        ws = self.timed_words(i, dur)
        return ws[min(n, len(ws) - 1)][2]

    def find_word(self, i, prefix, dur):
        for w, _, a, _ in self.timed_words(i, dur):
            if w.lower().strip("¿¡,.…").startswith(prefix.lower()):
                return a
        return dur / 2

    def frame(self, idx, t, prev_last=None, fi=0):
        _, fn, _, _ = self.scenes[idx]
        return fn(t, self.durs[idx]).convert("RGB")

    def prepare_voice(self, voice_name):
        from app.services import voice as V
        wavs = super().prepare_voice(voice_name)
        use_whisper = os.environ.get("ELMARIANA_ALINEAR", "1") != "0"
        if use_whisper:
            try:
                from app.services import transcribe as Tr
                use_whisper = Tr.whisper_available()
            except Exception:
                use_whisper = False
        print("Sincronizando subtítulos con " + ("Whisper (tiny)…" if use_whisper else "estimación por largo de palabra…"), flush=True)
        for i, path in enumerate(wavs):
            words = split_words(self.captions[i])
            vlen = V.wav_duration(path)
            timed = None
            if use_whisper:
                try:
                    timed = align_times(words, path, E.VOICE_LEAD)
                except Exception as exc:  # si falla, se usa la estimación
                    print("  aviso: no se pudo alinear la escena", i + 1, "-", exc)
            self.words[i] = timed or estimate_times(words, E.VOICE_LEAD, E.VOICE_LEAD + vlen)
            self.durs[i] = round(E.VOICE_LEAD + vlen + 0.3, 2)   # ritmo ágil: sin silencios largos
        return wavs

    def render_scenes(self):
        global _ACTIVE
        workers = max(1, int(os.environ.get("ELMARIANA_3D_WORKERS", "2")))
        for i in range(len(self.scenes)):
            self.timed_words(i, self.durs[i])
        if workers == 1 or len(self.scenes) == 1:
            return super().render_scenes()
        _ACTIVE = self
        ctx = mp.get_context("fork")
        order = sorted(range(len(self.scenes)), key=lambda i: -self.durs[i])
        with ctx.Pool(workers) as pool:
            for name in pool.imap_unordered(_render_one, order):
                print("escena", name, "ok", flush=True)


def _render_one(i):
    _ACTIVE.render_scene(i, None)
    return _ACTIVE.scenes[i][0]


# ------------------------------------------------------------------ música "acogedora" original
def cozy_music(total, durs=None, tense=(), seed=1, bpm=86):
    """Música suave para historias: marimba + cajita musical + colchón, sin bajos ni batería.
    `tense`: lista de (inicio, fin) en segundos donde cambia a modo suspenso (menor, lento)."""
    sr = E.SR
    n = int((total + 1) * sr)
    out = np.zeros(n, np.float32)
    rng = np.random.default_rng(seed)
    beat = 60 / bpm

    def add(at, sig):
        s0 = int(at * sr)
        if 0 <= s0 < n:
            seg = out[s0:s0 + len(sig)]
            seg += sig[:len(seg)]

    def marimba(f, dur=0.6, g=0.16):
        tt = np.arange(int(dur * sr)) / sr
        env = (1 - np.exp(-tt * 400)) * np.exp(-tt * 6.5)
        return (g * env * (np.sin(2 * np.pi * f * tt) + 0.28 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-tt * 20))).astype(np.float32)

    def musicbox(f, dur=1.2, g=0.07):
        tt = np.arange(int(dur * sr)) / sr
        env = (1 - np.exp(-tt * 900)) * np.exp(-tt * 3.2)
        vib = 1 + 0.003 * np.sin(2 * np.pi * 5 * tt)
        return (g * env * (np.sin(2 * np.pi * f * vib * tt) + 0.18 * np.sin(2 * np.pi * 3 * f * tt))).astype(np.float32)

    def pad(freqs, dur, g=0.03):
        tt = np.arange(int(dur * sr)) / sr
        env = np.minimum(1, tt / 0.6) * np.minimum(1, (dur - tt) / 0.6)
        x = sum(np.sin(2 * np.pi * f * tt + k) for k, f in enumerate(freqs))
        return (g * env * x * (1 + 0.15 * np.sin(2 * np.pi * 0.3 * tt))).astype(np.float32)

    def snap(g=0.025):
        L = int(0.04 * sr)
        tt = np.arange(L) / sr
        return (g * rng.standard_normal(L) * np.exp(-tt * 120)).astype(np.float32)

    def in_tense(t):
        return any(a <= t < b for a, b in tense)

    # F mayor: I - vi - IV - V (notas MIDI, sin graves)
    prog = [[65, 69, 72], [62, 65, 69], [58, 62, 65], [60, 64, 67]]
    pent = [72, 74, 77, 79, 81, 84]
    motif = [rng.integers(0, 6) for _ in range(8)]
    motif2 = [min(5, max(0, m + rng.integers(-1, 2))) for m in motif]
    bar = 4 * beat
    t, k = 0.0, 0
    while t < total:
        chord = prog[(k // 1) % 4]
        if in_tense(t):
            # suspenso: re menor, notas sueltas de cajita y un "tic-tac"
            add(t, pad([E.note(62), E.note(65), E.note(69)], bar + 0.6, 0.026))
            for b in range(4):
                add(t + b * beat, snap(0.018))
                if rng.random() < 0.45:
                    add(t + b * beat + beat / 2, musicbox(E.note(int(rng.choice([74, 77, 81, 82, 86]))), 1.6, 0.06))
        else:
            add(t, pad([E.note(m) for m in chord], bar + 0.6, 0.022))
            phrase = motif if (k // 2) % 4 != 2 else motif2
            for i in range(8):
                at = t + i * beat / 2
                if i % 2 == 0 or rng.random() < 0.55:
                    note = pent[phrase[i]] if i % 2 == 0 else pent[min(5, phrase[i] + 1)]
                    add(at, marimba(E.note(note - 12)))
                if i in (2, 6):
                    add(at, snap())
            add(t, marimba(E.note(chord[0]), 0.9, 0.12))
            add(t + 2 * beat, marimba(E.note(chord[1]), 0.9, 0.1))
            if k % 2 == 1:
                add(t + 3 * beat, musicbox(E.note(pent[motif[k % 8]] + 12)))
        t += bar
        k += 1
    return out



# ------------------------------------------------------------------ efectos de imagen
def punch_zoom(img, k):
    """Zoom rápido de impacto (k de 1 a 0)."""
    z = 1 + 0.07 * k
    w, h = img.size
    cw, ch = int(w / z), int(h / z)
    return img.crop(((w - cw) // 2, (h - ch) // 2, (w + cw) // 2, (h + ch) // 2)).resize((w, h), Image.BILINEAR)


def draw_title(img, text, age, y=int(H * 0.24)):
    """Pregunta o frase final, grande, en dos renglones si hace falta, con salto y temblor."""
    d = ImageDraw.Draw(img)
    words = text.split()
    lines, cur = [], []
    for w in words:
        cur.append(w)
        if len(" ".join(cur).replace("*", "")) > 14:
            lines.append(cur[:-1] or cur)
            cur = [] if cur[:-1] == [] else [w]
    if cur:
        lines.append(cur)
    pop = 1 + 0.35 * max(0.0, 1 - age / 0.18)
    size = int(112 * pop)
    f = font(size)
    jit = 3 * np.sin(age * 40) if age < 0.5 else 0
    # franja oscura detrás para que se lea
    band = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(band).rectangle([0, y - 110, W, y + 130 * len(lines) - 40], fill=(0, 0, 0, int(110 * min(1, age / 0.2))))
    img.alpha_composite(band)
    for li, ln in enumerate(lines):
        x = W / 2 - sum(f.getlength(w.replace("*", "") + " ") for w in ln) / 2 + jit
        for w in ln:
            hi = "*" in w
            ww = w.replace("*", "")
            d.text((x, y + li * 132), ww, font=f, anchor="lm", fill=(YELLOW if hi else (255, 255, 255)) + (255,),
                   stroke_width=12, stroke_fill=(0, 0, 0, 255))
            x += f.getlength(ww + " ")


# ------------------------------------------------------------------ efectos de sonido (sintetizados, originales)
def put(out, at, sig):
    s0 = int(at * E.SR)
    if s0 < 0:
        sig = sig[-s0:]
        s0 = 0
    if s0 < len(out) and len(sig):
        seg = out[s0:s0 + len(sig)]
        seg += sig[:len(seg)]


def sfx(kind, rng=None):
    rng = rng or np.random.default_rng(0)
    sr = E.SR

    def tt(d):
        return np.arange(int(d * sr)) / sr

    if kind == "whoosh":
        t = tt(0.45)
        noise = rng.standard_normal(len(t))
        env = np.sin(np.pi * t / t[-1]) ** 2
        k = 12
        sm = np.convolve(noise, np.ones(k) / k, mode="same")
        return (0.6 * (noise - sm) * env).astype(np.float32)
    if kind == "slam":           # portazo
        t = tt(0.7)
        thud = np.sin(2 * np.pi * (60 + 80 * np.exp(-t * 20)) * t) * np.exp(-t * 7)
        crack = rng.standard_normal(len(t)) * np.exp(-t * 40)
        return (0.9 * thud + 0.5 * crack).astype(np.float32)
    if kind == "knock":          # tres golpes
        out = np.zeros(int(1.3 * sr), np.float32)
        for k in range(3):
            t = tt(0.18)
            hit = np.sin(2 * np.pi * 140 * t) * np.exp(-t * 35) + 0.4 * rng.standard_normal(len(t)) * np.exp(-t * 80)
            put(out, k * 0.38, hit.astype(np.float32))
        return out
    if kind == "sting":          # golpe de tensión (acorde disonante)
        t = tt(1.6)
        x = sum(np.sin(2 * np.pi * f * t) for f in (311, 330, 466, 622)) / 4
        return (x * np.exp(-t * 2.2) * (1 - np.exp(-t * 200)) + 0.6 * np.sin(2 * np.pi * 50 * t) * np.exp(-t * 5)).astype(np.float32)
    if kind == "boom":
        t = tt(1.4)
        return (np.sin(2 * np.pi * (38 + 60 * np.exp(-t * 8)) * t) * np.exp(-t * 3) + 0.3 * rng.standard_normal(len(t)) * np.exp(-t * 12)).astype(np.float32)
    if kind == "heartbeat":
        out = np.zeros(int(1.0 * sr), np.float32)
        for dt in (0.0, 0.24):
            t = tt(0.25)
            put(out, dt, (np.sin(2 * np.pi * (45 + 25 * np.exp(-t * 20)) * t) * np.exp(-t * 16)).astype(np.float32))
        return out
    if kind == "riser":
        t = tt(1.8)
        f = 200 + 900 * (t / t[-1]) ** 2
        ph = 2 * np.pi * np.cumsum(f) / sr
        return (0.4 * np.sin(ph) * (t / t[-1]) ** 2 + 0.2 * rng.standard_normal(len(t)) * (t / t[-1]) ** 3).astype(np.float32)
    if kind == "glitch":
        t = tt(0.5)
        sq = np.sign(np.sin(2 * np.pi * rng.choice([180, 360, 720]) * t))
        gate = (np.floor(t * 30) % 2)
        return (0.5 * sq * gate + 0.4 * rng.standard_normal(len(t)) * (1 - gate)).astype(np.float32) * np.exp(-t * 3)
    if kind == "click":          # cámara / interruptor
        t = tt(0.08)
        return (rng.standard_normal(len(t)) * np.exp(-t * 90)).astype(np.float32)
    if kind == "ding":
        t = tt(1.2)
        return (np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 4) + 0.3 * np.sin(2 * np.pi * 2640 * t) * np.exp(-t * 6)).astype(np.float32)
    if kind == "steps":
        out = np.zeros(int(1.6 * sr), np.float32)
        for k in range(4):
            t = tt(0.12)
            put(out, k * 0.38, (rng.standard_normal(len(t)) * np.exp(-t * 50) * 0.7 + np.sin(2 * np.pi * 90 * t) * np.exp(-t * 40)).astype(np.float32))
        return out
    if kind == "crowd":          # murmullo / risas lejanas
        t = tt(2.0)
        x = np.zeros(len(t))
        for _ in range(6):
            f0 = rng.uniform(150, 300)
            x += np.sin(2 * np.pi * f0 * t * (1 + 0.05 * np.sin(2 * np.pi * rng.uniform(3, 7) * t))) * (np.sin(2 * np.pi * rng.uniform(2, 5) * t) > 0.3)
        return (0.15 * x * np.sin(np.pi * t / t[-1])).astype(np.float32)
    raise ValueError(f"efecto desconocido: {kind}")


# ------------------------------------------------------------------ elenco compartido de la serie
# Protagonista original de la serie (no se parece a personajes de otros creadores):
# sudadera roja, gorra turquesa, piel clara. Se usa igual en todas las historias.
PROTA = dict(shirt=(205, 55, 50), pants=(40, 50, 80), skin=(250, 216, 178), hat="cap", hat_col=(30, 170, 160))
SHIRTS = [(230, 80, 70), (80, 160, 240), (250, 200, 60), (120, 200, 110), (200, 120, 220), (250, 150, 60),
          (90, 200, 200), (240, 240, 240), (150, 110, 80)]
HATS = ["party", "cap", "hair", "puff", None, "beanie", "hair", None]


def extra(rng, x, z, yaw=0.0, **kw):
    """Personaje secundario al azar (vecinos, alumnos, multitudes)."""
    from blocky3d import SKINS, Char
    d = dict(shirt=rng.choice(SHIRTS), skin=rng.choice(SKINS), hat=rng.choice(HATS),
             hat_col=rng.choice([(80, 160, 240), (240, 90, 120), (90, 200, 120), (250, 200, 60), (180, 110, 220), (110, 70, 40)]),
             face=rng.choice(["smile", "neutral", "happy"]), anim="idle", phase=rng.uniform(0, 6), speed=rng.uniform(0.85, 1.15))
    d.update(kw)
    return Char(x, z, yaw=yaw, **d)


# ------------------------------------------------------------------ armado rápido de un video de la serie
SFX_NOMBRES = {"whoosh": "zumbido", "slam": "portazo", "knock": "tres golpes", "sting": "golpe de tensión", "boom": "golpe grave",
               "heartbeat": "latido", "riser": "subida de tensión", "glitch": "falla digital", "click": "clic",
               "ding": "campanita", "steps": "pasos", "crowd": "murmullo de gente"}


def serie(slug, scenes, desc, titulo, genero, tense=None, title=None, sfx=(), seed=1, argv=None):
    """scenes: [(nombre, fn, narración con *)]; desc: [(toma y cámara, luz)] una por escena;
    tense: (escena_inicio, escena_fin) donde la música suena apagada; title: texto final con * (va en la última escena)."""
    import sys as _sys
    args = list(_sys.argv[1:] if argv is None else argv)
    st = Story(slug, scenes, None, preview_times=[(i, 1.2) for i in range(len(scenes))] + [(i, 3.0) for i in range(len(scenes))])

    def music(total, durs):
        starts = np.concatenate([[0], np.cumsum(durs)])
        tr = [(starts[tense[0]], starts[tense[1] + 1])] if tense else []
        return st.base_music(total, durs, tense=tr, seed=seed)
    st.music_fn = music
    last = len(scenes) - 1
    if title:
        st.titles[last] = (title, 0.0)
        st.no_captions.add(last)
    st.sfx_events += list(sfx)
    if args[:1] == ["storyboard"]:
        write_storyboard(slug, scenes, desc, titulo, genero, title, sfx, tense)
        return st
    st.run(args)
    return st


def write_storyboard(slug, scenes, desc, titulo, genero, title, sfx, tense):
    from pathlib import Path as _P
    root = _P(__file__).resolve().parent.parent / "storyboards"
    root.mkdir(exist_ok=True)
    total = 0.0
    rows = []
    for i, (name, _fn, cap) in enumerate(scenes):
        n = len(cap.split())
        d = round(max(2.0, 0.36 * n + 0.55), 1)
        hl = ", ".join(w.strip("*¿¡,.…'\"!?") for w in cap.split() if "*" in w) or "—"
        fx = "; ".join(f"{SFX_NOMBRES.get(k, k)} ({'en «' + str(w) + '»' if isinstance(w, str) else f'{w:.1f} s'})"
                       for (j, w, k, _g) in sfx if j == i) or "zumbido de corte"
        cam, luz = desc[i]
        rows.append(f"| {i + 1} | {total:.1f}–{total + d:.1f} s | {cap.replace('*', '')} | **{hl}** | {cam} | {luz} | {fx} |")
        total += d
    prompts = "\n".join(f"{i + 1}. *Vertical 9:16, blocky Roblox-style 3D animation, original characters. {desc[i][0]} Lighting: {desc[i][1]}.*"
                        for i in range(len(scenes)))
    tens = f"apagada de la toma {tense[0] + 1} a la {tense[1] + 1} (suspenso)" if tense else "normal"
    md = f"""# {titulo}

**Género:** {genero} · **Formato:** 9:16, 30 fps · **Duración:** ~{total:.0f} s (se ajusta a la voz real)
**Voz:** Kokoro `em_alex@chistosa`, español latino · **Música:** tu canción (`data/musica/historias.*`), {tens}
**Código:** `explainers/{slug}.py` · Protagonista fijo de la serie: sudadera roja, gorra turquesa.

## Storyboard

| # | Tiempo aprox. | Narración | Resaltar | Toma y cámara | Luz y ambiente | Sonido |
|---|---|---|---|---|---|---|
""" + "\n".join(rows) + f"""

**Texto final:** {title.replace('*', '') if title else '—'} (palabra clave en amarillo, entra con salto y temblor).

## Edición
- Cortes secos con un zumbido en cada cambio de toma y un cambio visual cada 2 a 4 s.
- Subtítulos de una palabra a la vez al centro. Las palabras clave van en amarillo, 20 % más grandes y con zoom de impacto.
- Cámara siempre en movimiento (acercamientos, travellings, grúa) con un ligero temblor de cámara en mano.

## Prompts por toma (por si usas otra herramienta 3D)
{prompts}
"""
    (root / f"{slug}.md").write_text(md, encoding="utf-8")
    print("Storyboard:", root / f"{slug}.md")
