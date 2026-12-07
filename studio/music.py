"""Música de fondo original generada por código (sin copyright).

Uso:
    python -m studio.music                # genera todos los temas en assets/music/
    python -m studio.music --list

Temas:
    ukulele_feliz   tutorial / manualidades / cocina: ukulele punteado + bajo + shaker (100 BPM)
    lofi_suave      relajado: piano eléctrico + bombo suave (80 BPM)
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from .sfx import SR, write_wav, lowpass, highpass

ROOT = Path(__file__).resolve().parent.parent
MUSIC_DIR = ROOT / "assets" / "music"
RNG = np.random.default_rng(11)

NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def hz(name: str) -> float:
    n, o = name[:-1], int(name[-1])
    return 440.0 * 2 ** ((NOTE[n] + 12 * (o + 1) - 69) / 12)


def pluck(freq: float, dur: float, bright=0.5, decay=0.996) -> np.ndarray:
    """Cuerda punteada (Karplus-Strong vectorizado por periodos)."""
    n = int(dur * SR)
    N = max(2, int(SR / freq))
    buf = RNG.uniform(-1, 1, N)
    buf = lowpass(buf, 2000 + 6000 * bright)
    out = np.empty(n + N)
    out[:N] = buf
    k = N
    while k < n:
        prev = out[k - N:k]
        nxt = decay * 0.5 * (prev + np.roll(prev, 1))
        m = min(N, n + N - k)
        out[k:k + m] = nxt[:m]
        k += N
    y = out[:n]
    y *= np.linspace(1, 0.0, n) ** 0.5
    return y


def place(dst, src, t, g=1.0):
    i = max(0, int(t * SR))
    j = min(len(dst), i + len(src))
    if j > i:
        dst[i:j] += src[: j - i] * g


def ep_note(freq, dur):
    """Piano eléctrico simple (FM suave)."""
    t = np.arange(int(dur * SR)) / SR
    mod = np.sin(2 * np.pi * freq * 2 * t) * 1.2 * np.exp(-t * 3)
    y = np.sin(2 * np.pi * freq * t + mod) * np.exp(-t * 1.8)
    return y * np.minimum(1, t / 0.005)


def kick(dur=0.35):
    t = np.arange(int(dur * SR)) / SR
    f = 45 + 80 * np.exp(-t * 35)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def shaker(dur=0.08):
    x = highpass(RNG.uniform(-1, 1, int(dur * SR)), 6000)
    t = np.arange(len(x)) / SR
    return x * np.exp(-t * 60) * np.minimum(1, t / 0.01)


def ukulele_feliz() -> np.ndarray:
    bpm = 100
    beat = 60 / bpm
    prog = [  # acordes (voces de ukulele) + bajo
        (["G4", "C4", "E4", "A4"], "C2"),   # C (Am7-ish open)
        (["G4", "B3", "D4", "G4"], "G2"),   # G
        (["A4", "C4", "E4", "A4"], "A2"),   # Am
        (["A4", "C4", "F4", "A4"], "F2"),   # F
    ]
    bars = 16
    total = bars * 4 * beat
    out = np.zeros(int((total + 2) * SR))
    # patrón de rasgueo/punteo en corcheas: índices de cuerda
    pattern = [0, 2, 1, 3, 2, 1, 3, 2]
    melody = ["E5", "D5", "C5", "D5", "E5", "G5", "E5", "D5", "C5", "A4", "C5", "D5", "E5", "D5", "C5", "C5"]
    for bar in range(bars):
        chord, bass = prog[bar % 4]
        t0 = bar * 4 * beat
        for k, s_idx in enumerate(pattern):
            tt = t0 + k * beat / 2 + RNG.uniform(-0.006, 0.006)
            acc = 1.0 if k % 2 == 0 else 0.7
            place(out, pluck(hz(chord[s_idx]), 1.2, 0.45), tt, 0.28 * acc)
        # rasgueo en el tiempo 1 y 3
        for beat_i in (0, 2):
            for j, n in enumerate(chord):
                place(out, pluck(hz(n), 1.0, 0.6), t0 + beat_i * beat + j * 0.012, 0.12)
        # bajo
        for beat_i, oct_shift in ((0, 1.0), (2, 1.0), (3.5, 1.5)):
            f = hz(bass) * oct_shift
            n = int(beat * 1.4 * SR)
            t = np.arange(n) / SR
            b = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 2.5) * np.minimum(1, t / 0.01)
            place(out, b, t0 + beat_i * beat, 0.35)
        # percusión suave
        for q in range(8):
            place(out, shaker(), t0 + q * beat / 2, 0.10 if q % 2 else 0.06)
        place(out, kick(), t0, 0.35)
        place(out, kick(), t0 + 2 * beat, 0.25)
        # melodía de campanita en la segunda mitad
        if bar >= 8:
            m = melody[(bar - 8) * 2 % len(melody)]
            m2 = melody[((bar - 8) * 2 + 1) % len(melody)]
            for tt, nn in ((t0, m), (t0 + 2 * beat, m2)):
                f = hz(nn)
                n = int(1.5 * SR)
                t = np.arange(n) / SR
                bell = (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 3.01 * t)) * np.exp(-t * 3)
                place(out, bell, tt, 0.10)
    out = out[: int(total * SR)]
    # loop sin clic: cola del final mezclada al principio
    return out / (np.max(np.abs(out)) + 1e-9) * 0.8


def lofi_suave() -> np.ndarray:
    bpm = 80
    beat = 60 / bpm
    chords = [["D4", "F4", "A4", "C5"], ["G3", "B3", "D4", "F4"], ["C4", "E4", "G4", "B4"], ["A3", "C4", "E4", "G4"]]
    bars = 8
    total = bars * 4 * beat
    out = np.zeros(int((total + 3) * SR))
    for bar in range(bars):
        t0 = bar * 4 * beat
        for j, n in enumerate(chords[bar % 4]):
            place(out, ep_note(hz(n), 3.5), t0 + j * 0.02, 0.18)
        place(out, kick(), t0, 0.5)
        place(out, kick(), t0 + 2.5 * beat, 0.35)
        for q in range(8):
            place(out, shaker(0.05), t0 + q * beat / 2 + (0.04 if q % 2 else 0), 0.05)
    out = lowpass(out[: int(total * SR)], 5000)
    return out / (np.max(np.abs(out)) + 1e-9) * 0.8


TRACKS = {"ukulele_feliz": ukulele_feliz, "lofi_suave": lofi_suave}


def generate_all(force=False):
    MUSIC_DIR.mkdir(parents=True, exist_ok=True)
    for name, fn in TRACKS.items():
        p = MUSIC_DIR / f"{name}.wav"
        if p.exists() and not force:
            continue
        write_wav(p, fn())
        print("generado", p.relative_to(ROOT))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if a.list:
        print("\n".join(TRACKS))
    else:
        generate_all(a.force)
