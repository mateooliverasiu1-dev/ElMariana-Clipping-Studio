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
