"""Junta los 10 videos de la serie Roblox en un solo video recopilatorio para YouTube.

    python scripts/recopilatorio.py                 # horizontal 16:9 (fondo desenfocado), para videos largos
    python scripts/recopilatorio.py --vertical      # 9:16, igual que los Shorts
    python scripts/recopilatorio.py --sin-tarjetas  # sin la tarjeta de título entre historias

Usa la versión con voz de cada historia (…_kokoro_*.mp4). Si falta alguna, avisa y la salta
(con --permitir-sin-voz usa la vista previa sin voz).
Salida: data/recopilatorio/recopilatorio_serie_<formato>.mp4 + capitulos.txt (para la descripción de YouTube).
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "explicativos"
OUT = ROOT / "data" / "recopilatorio"
FONT = ROOT / "explainers" / "fonts"

SERIE = [
    ("serie_01_nino", "El niño que nunca salía de su casa"),
    ("serie_02_millonario", "Mi mejor amigo era un millonario secreto"),
    ("serie_03_3am", "No te conectes a Roblox a las 3:00 AM"),
    ("serie_04_bebe", "El bebé que podía ver el futuro"),
    ("serie_05_dormir", "La ciudad donde nadie podía dormir"),
    ("serie_06_alumno", "El alumno pobre que salvó a toda la escuela"),
    ("serie_07_casa", "Compré una casa por un dólar"),
    ("serie_08_perro", "Mi perro era más inteligente que los humanos"),
    ("serie_09_ultimo", "El último humano del planeta"),
    ("serie_10_gemelo", "Mi hermano gemelo me robó la vida"),
]
FPS = 30
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]


def font(size):
    sys.path.insert(0, str(ROOT / "explainers"))
    try:
        from engine import font as f
        return f(size)
    except Exception:
        return ImageFont.load_default()


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("FFmpeg falló:\n" + r.stderr[-1500:])


def duration(path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def find(slug, allow_preview):
    folder = SRC / slug
    voiced = sorted(p for p in folder.glob(f"{slug}_kokoro_*.mp4") if "_limpio" not in p.name and "_sin_musica" not in p.name)
    if voiced:
        return voiced[-1]
    prev = folder / f"{slug}_sin_voz.mp4"
    if allow_preview and prev.exists():
        return prev
    return None


def card(n, title, size, path, secs=1.6):
    """Tarjeta de título: 'HISTORIA N' + nombre, con salto de entrada (sin audio de música, solo un golpe)."""
    w, h = size
    frames = OUT / "tmp_card"
    shutil.rmtree(frames, ignore_errors=True)
    frames.mkdir(parents=True)
    words = title.upper().split()
    lines, cur = [], ""
    limit = 18 if w < h else 28
    for wd in words:
        if len(cur) + len(wd) + 1 > limit and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = (cur + " " + wd).strip()
    lines.append(cur)
    for i in range(int(secs * FPS)):
        t = i / FPS
        k = min(1.0, t / 0.25)
        pop = 1 + 0.3 * (1 - k)
        img = Image.new("RGB", (w, h), (12, 12, 18))
        d = ImageDraw.Draw(img)
        s1, s2 = int((90 if w < h else 80) * pop), int((96 if w < h else 84) * pop)
        f1, f2 = font(s1), font(s2)
        y = h / 2 - (len(lines) * s2 * 1.15) / 2 - 40
        d.text((w / 2, y), f"HISTORIA {n}", font=f1, anchor="mm", fill=(255, 214, 0), stroke_width=8, stroke_fill=(0, 0, 0))
        for j, ln in enumerate(lines):
            d.text((w / 2, y + 40 + s1 + j * s2 * 1.15), ln, font=f2, anchor="mm", fill=(255, 255, 255), stroke_width=8, stroke_fill=(0, 0, 0))
        img.save(frames / f"{i:04d}.jpg", quality=92)
    run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", str(frames / "%04d.jpg"),
         "-f", "lavfi", "-i", f"sine=frequency=55:duration={secs}", "-filter:a", "volume=0.6,afade=t=out:st=0.3:d=1.2",
         "-shortest", *ENC, str(path)])
    shutil.rmtree(frames, ignore_errors=True)


def normalize(src, dst, horizontal):
    if horizontal:   # video vertical al centro, fondo del mismo video desenfocado
        vf = ("[0:v]split=2[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
              "boxblur=30:4,eq=brightness=-0.12[bg];[b]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0,setsar=1[v]")
        run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-filter_complex", vf, "-map", "[v]", "-map", "0:a", *ENC, str(dst)])
    else:
        run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-vf", "scale=1080:1920,setsar=1", *ENC, str(dst)])


def main(argv=None):
    ap = argparse.ArgumentParser(description="Junta los videos de la serie Roblox en un recopilatorio")
    ap.add_argument("--vertical", action="store_true", help="9:16 en vez de 16:9")
    ap.add_argument("--sin-tarjetas", action="store_true", help="sin la tarjeta de título entre historias")
    ap.add_argument("--permitir-sin-voz", action="store_true", help="si falta la versión con voz, usa la vista previa")
    a = ap.parse_args(argv)
    horizontal = not a.vertical
    size = (1920, 1080) if horizontal else (1080, 1920)
    OUT.mkdir(parents=True, exist_ok=True)
    work = OUT / "partes"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir()

    parts, chapters, t = [], [], 0.0
    faltan = []
    for n, (slug, title) in enumerate(SERIE, 1):
        src = find(slug, a.permitir_sin_voz)
        if not src:
            faltan.append(slug)
            continue
        print(f"[{n}/10] {title}  ({src.name})", flush=True)
        chapters.append((t, f"Historia {n}: {title}"))
        if not a.sin_tarjetas:
            c = work / f"{n:02d}a_tarjeta.mp4"
            card(n, title, size, c)
            parts.append(c)
            t += duration(c)
        v = work / f"{n:02d}b_video.mp4"
        normalize(src, v, horizontal)
        parts.append(v)
        t += duration(v)
    if faltan:
        print("\nAviso: faltan estas historias (todavía no generas su video con voz):", ", ".join(faltan))
        print("Hazlas con: python explainers/<nombre>.py   (o usa --permitir-sin-voz)\n")
    if not parts:
        raise SystemExit("No encontré ningún video de la serie en data/explicativos/serie_*/")

    lst = work / "lista.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in parts), encoding="utf-8")
    name = f"recopilatorio_serie_{'horizontal' if horizontal else 'vertical'}.mp4"
    final = OUT / name
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", "-movflags", "+faststart", str(final)])

    def ts(s):
        s = int(s)
        return f"{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"
    cap = OUT / "capitulos.txt"
    cap.write_text("\n".join(f"{ts(s)} {txt}" for s, txt in chapters) + "\n", encoding="utf-8")
    shutil.rmtree(work, ignore_errors=True)
    print(f"\nListo: {final} ({duration(final) / 60:.1f} min)")
    print(f"Capítulos para la descripción de YouTube: {cap}")
    print(cap.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
