"""Plan automático para videos largos de proceso (tutoriales, manualidades, cocina...).

Combina la transcripción con un análisis de movimiento para decidir, tramo por tramo:
  - se HABLA            -> velocidad normal (luego remove_silences quita las pausas)
  - no se habla, pero hay ACCIÓN (manos trabajando) -> cámara rápida (timelapse)
  - no se habla y NO pasa nada -> se elimina

Uso:
    python -m studio.autoplan input/video.mp4 [--target-speed 6] [--max-speed 12]
Genera work/<nombre>/motion.json y work/<nombre>/cuts_auto.json (lista de cortes
[inicio, fin, velocidad]) que Claude revisa y pega en edit.json.
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np

from .transcribe import probe

ROOT = Path(__file__).resolve().parent.parent
STEP = 0.5  # segundos por muestra de movimiento


def motion_profile(video: Path, cache: Path) -> np.ndarray:
    if cache.exists():
        return np.array(json.loads(cache.read_text())["motion"])
    W, H = 96, 160
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"fps={1 / STEP * 2},scale={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
    # diferencia entre frames consecutivos (cada 0.25 s), promediada por bloque de 0.5 s
    d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
    d = np.concatenate([[d[0]], d])
    n = len(d) // 2
    m = d[: n * 2].reshape(n, 2).mean(axis=1)
    cache.write_text(json.dumps({"step": STEP, "motion": [round(float(x), 3) for x in m]}))
    return m


def plan(video: Path, target_speed=6.0, max_speed=12.0, speech_gap=1.2, min_fast=3.0,
         keep: list | None = None, out_name="cuts_auto.json") -> list[list[float]]:
    """keep: lista opcional [[inicio, fin], ...] de tramos a velocidad normal elegidos a mano.
    Si se da, TODO lo demás (aunque se hable) pasa a cámara rápida si hay acción, o se elimina."""
    name = video.stem
    wd = ROOT / "work" / name
    words = json.loads((wd / "transcript.json").read_text())["words"]
    dur = probe(video)["duration"]
    m = motion_profile(video, wd / "motion.json")
    thr = max(1.2, float(np.percentile(m, 35)))  # umbral adaptativo de "pasa algo"
    active = m > thr
    # cerrar huecos quietos cortos (<= 1.5 s) dentro de la acción para que el timelapse sea continuo
    gaps = 3
    idx = np.where(active)[0]
    for i0, i1 in zip(idx, idx[1:]):
        if 1 < i1 - i0 <= gaps + 1:
            active[i0:i1] = True

    # 1) bloques hablados
    blocks = []
    for w in words:
        if blocks and w["start"] - blocks[-1][1] <= speech_gap:
            blocks[-1][1] = w["end"]
        else:
            blocks.append([w["start"], w["end"]])
    blocks = [[max(0, a - 0.15), min(dur, b + 0.25)] for a, b in blocks]
    if keep is not None:
        blocks = sorted([[float(a), float(b)] for a, b in keep])

    # 2) huecos entre bloques: toda la acción del hueco -> UN timelapse (lo quieto se salta)
    cuts: list[list[float]] = []
    prev = 0.0
    for a, b in blocks + [[dur, dur]]:
        gap_a, gap_b = prev, a
        if gap_b - gap_a > 0.3:
            i0, i1 = int(gap_a / STEP), min(int(np.ceil(gap_b / STEP)), len(active))
            runs, run_start = [], None
            for i in range(i0, i1 + 1):
                on = i < i1 and active[i]
                if on and run_start is None:
                    run_start = i
                elif not on and run_start is not None:
                    runs.append([max(gap_a, run_start * STEP), min(gap_b, i * STEP)])
                    run_start = None
            total = sum(rb - ra for ra, rb in runs)
            if total >= min_fast:
                if total < 15:
                    sp = 4.0
                else:
                    sp = float(round(min(max_speed, max(target_speed, total / 12.0))))
                for ra, rb in runs:
                    if rb - ra >= 0.5:
                        cuts.append([round(ra, 2), round(rb, 2), sp])
        if b > a:
            cuts.append([round(a, 2), round(b, 2), 1.0])
        prev = b

    # unir timelapses vecinos separados por huecos pequeños
    merged: list[list[float]] = []
    for c in cuts:
        if merged and c[2] > 1 and merged[-1][2] == c[2] and c[0] - merged[-1][1] < 1.5:
            merged[-1][1] = c[1]
        else:
            merged.append(c)

    out_dur = sum((b - a) / s for a, b, s in merged)
    (wd / out_name).write_text(json.dumps(merged))
    talk = sum(b - a for a, b, s in merged if s == 1)
    fast = sum(b - a for a, b, s in merged if s > 1)
    print(f"{len(merged)} tramos | habla {talk:.0f}s | acción {fast:.0f}s -> {fast / target_speed:.0f}s | "
          f"eliminado {dur - talk - fast:.0f}s | salida ~{out_dur / 60:.1f} min (antes de quitar pausas)")
    return merged


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("video", type=Path)
    ap.add_argument("--target-speed", type=float, default=6.0)
    ap.add_argument("--max-speed", type=float, default=12.0)
    ap.add_argument("--keep", type=Path, help="JSON con [[inicio, fin], ...] a velocidad normal")
    a = ap.parse_args()
    k = json.loads(a.keep.read_text()) if a.keep else None
    plan(a.video, a.target_speed, a.max_speed, keep=k, out_name="cuts_keep.json" if k else "cuts_auto.json")
