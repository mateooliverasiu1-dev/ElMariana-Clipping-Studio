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
    pop = 1.0 + 0.22 * max(0.0, 1 - age / 0.09)
    s = int(size * pop)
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
            img = self.draw_fns[i](t, dur, words).convert("RGBA")
            for w, hi, a, b in words:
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
