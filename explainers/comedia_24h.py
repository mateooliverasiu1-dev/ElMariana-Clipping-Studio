"""Serie cómica: "¿Qué pasaría si ___ apareciera 24 horas en el mundo real?" (15 videos)

Humor mexicano fuerte y fantasioso. Ningún personaje se dibuja (todos tienen dueño):
las escenas muestran sus efectos con noticieros, chats, contadores, listas y gráficas.

Uso (desde la raíz del repo):
    python explainers/comedia_24h.py --lista                     -> lista de personajes
    python explainers/comedia_24h.py homer                       -> un video con la voz de Alex
    python explainers/comedia_24h.py homer --limpio              -> versión sin groserías
    python explainers/comedia_24h.py homer frames                -> fotogramas de muestra
    python explainers/comedia_24h.py --todos                     -> los 15, uno tras otro
    python explainers/comedia_24h.py --todos --limpio            -> los 15 sin groserías

Resultado: data/explicativos/<personaje>_24h/<personaje>_24h_kokoro_em_alex.mp4
Aviso YouTube: con tantas groserías, el video puede quedar con anuncios limitados.
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import (FONT_SB, H, RED, SR, W, WHITE, YELLOW, Explainer, _layout, badge, boom, draw_text,  # noqa: E402
                    ease, ease_out, font, glow, gradient, lerp, note, phone, to_img)

GREEN = (60, 200, 110)

# ------------------------------------------------------------------ versión limpia (sin groserías)
_SOFT = [("fracasado de mierda", "fracasado de primera"), ("flojo de mierda", "flojo de primera"),
         ("de mierda", "de primera"), ("mierda", "porquería"), ("no mames", "no manches"), ("mames", "manches"),
         ("cabrones", "compas"), ("cabrón", "compa"), ("pendeja", "mensa"), ("pendejo", "menso"),
         ("estúpido", "despistado"), ("imbécil", "bobo"), ("verga", "gorro"), ("madres", "gorro"),
         ("pinche", "tremendo"), ("desmadre", "relajo"), ("qué pedo", "qué onda")]
CLEAN = {}
for bad, good in _SOFT:
    CLEAN[bad] = good
    CLEAN[bad.upper()] = good.upper()
    CLEAN[bad.capitalize()] = good.capitalize()


# ------------------------------------------------------------------ utilidades
def wrap(text: str, f, max_w: float) -> list[str]:
    lines, cur = [], ""
    for w in text.split():
        cand = (cur + " " + w).strip()
        if cur and f.getlength(cand) > max_w:
            lines.append(cur)
            cur = w
        else:
            cur = cand
    if cur:
        lines.append(cur)
    return lines


def fade_in(img_layer: Image.Image, p: float) -> Image.Image:
    img_layer.putalpha(img_layer.getchannel("A").point(lambda v: int(v * p)))
    return img_layer


def confetti(img, t, seed, accent):
    d = ImageDraw.Draw(img)
    r = random.Random(seed)
    cols = [accent, YELLOW, (255, 255, 255), (255, 120, 160), (120, 200, 255)]
    for _ in range(45):
        x = r.uniform(0, W)
        y = (r.uniform(0, H) + t * r.uniform(120, 300)) % H
        a = t * r.uniform(2, 5)
        s = r.uniform(8, 16)
        d.polygon([(x + math.cos(a) * s, y + math.sin(a) * s), (x + math.cos(a + 2) * s, y + math.sin(a + 2) * s),
                   (x + math.cos(a + 3.5) * s, y + math.sin(a + 3.5) * s)], fill=r.choice(cols) + (200,))


# ------------------------------------------------------------------ tipos de escena
def draw_news(img, t, data, accent):
    headline, ticker = data
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 70, 600, W - 70, 1300
    d.rounded_rectangle([x0 - 16, y0 - 16, x1 + 16, y1 + 16], radius=36, fill=(26, 26, 32, 255))
    d.rectangle([x0, y0, x1, y1], fill=(16, 20, 40, 255))
    p = ease_out((t - 0.5) / 0.4)
    d.rectangle([x0, y0 + 40, x0 + (x1 - x0) * p, y0 + 120], fill=(210, 30, 40, 255))
    if p > 0.6:
        d.text((x0 + 30, y0 + 80), "ÚLTIMA HORA", font=font(52), anchor="lm", fill=WHITE + (255,))
        if int(t * 2) % 2 == 0:
            d.ellipse([x1 - 70, y0 + 62, x1 - 34, y0 + 98], fill=WHITE + (255,))
    if t > 0.9:
        f = font(58)
        lines = wrap(headline, f, x1 - x0 - 80)
        for k, ln in enumerate(lines[:5]):
            q = ease_out((t - 0.9 - k * 0.15) / 0.3)
            d.text((x0 + 40, y0 + 190 + k * 76), ln, font=f, fill=(255, 255, 255, int(255 * q)))
    tf = font(40)
    strip = Image.new("RGBA", (x1 - x0, 80), YELLOW + (255,))
    sd = ImageDraw.Draw(strip)
    unit = "   •   " + ticker
    off = (t * 260) % tf.getlength(unit)
    sd.text((20 - off, 40), unit * 4, font=tf, anchor="lm", fill=(20, 20, 26, 255))
    img.alpha_composite(strip, (x0, y1 - 80))


def draw_counter(img, t, data, accent):
    number, label = data
    d = ImageDraw.Draw(img)
    p = ease_out((t - 0.5) / 2.2)
    val = int(round(number * p))
    pulse = 1 + 0.06 * math.sin(t * 9) if p >= 1 else 1
    s = f"{val:,}"
    size = int(min(230, 1500 / max(len(s), 3)) * pulse)
    img.alpha_composite(glow(380, accent, 0.35), (int(W / 2 - 380), int(980 - 380)))
    d.text((W / 2, 980), s, font=font(size), anchor="mm", fill=YELLOW + (255,), stroke_width=10,
           stroke_fill=(0, 0, 0, 255))
    f = font(54)
    for k, ln in enumerate(wrap(label, f, W - 200)):
        d.text((W / 2, 1180 + k * 70), ln, font=f, anchor="mm", fill=WHITE + (255,), stroke_width=4,
               stroke_fill=(0, 0, 0, 255))


def draw_list(img, t, data, accent):
    title, items = data
    d = ImageDraw.Draw(img)
    x0, y0 = 90, 580
    h = 150 + 130 * len(items)
    d.rounded_rectangle([x0, y0, W - x0, y0 + h], radius=30, fill=(250, 250, 252, 255))
    d.rectangle([x0, y0, W - x0, y0 + 110], fill=accent + (255,))
    d.rounded_rectangle([x0, y0, W - x0, y0 + 60], radius=30, fill=accent + (255,))
    d.text((x0 + 40, y0 + 55), title, font=font(50), anchor="lm", fill=WHITE + (255,))
    f = font(44, FONT_SB)
    for i, (text, ok) in enumerate(items):
        if t < 0.8 + i * 0.5:
            continue
        y = y0 + 150 + i * 130
        col = GREEN if ok else (230, 60, 60)
        d.rounded_rectangle([x0 + 40, y, x0 + 120, y + 80], radius=16, fill=col + (255,))
        if ok:
            d.line([(x0 + 58, y + 42), (x0 + 76, y + 62), (x0 + 104, y + 20)], fill=WHITE + (255,), width=10)
        else:
            d.line([(x0 + 60, y + 20), (x0 + 100, y + 60)], fill=WHITE + (255,), width=10)
            d.line([(x0 + 100, y + 20), (x0 + 60, y + 60)], fill=WHITE + (255,), width=10)
        lines = wrap(text, f, W - 2 * x0 - 200)
        for k, ln in enumerate(lines[:2]):
            d.text((x0 + 150, y + 40 + (k - (len(lines[:2]) - 1) / 2) * 50), ln, font=f, anchor="lm",
                   fill=(30, 34, 50, 255))


def draw_chat(img, t, data, accent):
    group, msgs = data
    d = ImageDraw.Draw(img)
    cx, cy, pw, ph = W / 2, 1090, 700, 1000
    phone(d, cx, cy, pw, ph)
    x0, ytop = cx - pw / 2 + 36, cy - ph / 2 + 70
    d.rectangle([cx - pw / 2 + 10, ytop - 10, cx + pw / 2 - 10, ytop + 70], fill=accent + (255,))
    d.text((x0 + 10, ytop + 30), group, font=font(40), anchor="lm", fill=WHITE + (255,))
    f = font(38, FONT_SB)
    y = ytop + 110
    for i, (msg, mine) in enumerate(msgs):
        if t < 0.7 + i * 0.6:
            break
        lines = wrap(msg, f, pw - 220)
        bw = max(f.getlength(ln) for ln in lines) + 50
        bh = 30 + 48 * len(lines)
        bx = (cx + pw / 2 - 36 - bw) if mine else x0
        p = ease_out((t - 0.7 - i * 0.6) / 0.25)
        bub = Image.new("RGBA", (int(bw), int(bh)), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bub)
        bd.rounded_rectangle([0, 0, bw, bh], radius=24, fill=((40, 150, 90) if mine else (64, 64, 80)) + (255,))
        for k, ln in enumerate(lines):
            bd.text((25, 15 + k * 48), ln, font=f, fill=WHITE + (255,))
        img.alpha_composite(fade_in(bub, p), (int(bx), int(y + 20 * (1 - p))))
        y += bh + 26


def draw_bars(img, t, data, accent):
    title, rows = data
    d = ImageDraw.Draw(img)
    d.text((W / 2, 610), title, font=font(50), anchor="mm", fill=(220, 225, 240, 255))
    vmax = max(v for _, v, _ in rows)
    left, maxw = 100, W - 200
    for i, (label, v, shown) in enumerate(rows):
        if t < 0.8 + i * 0.45:
            continue
        y = 700 + i * 190
        p = ease_out((t - 0.8 - i * 0.45) / 0.9)
        is_star = i == len(rows) - 1 or v == vmax
        col = YELLOW if is_star else (150, 165, 195)
        d.text((left, y), label, font=font(46), fill=WHITE + (255,))
        wbar = max(16, (maxw - 230) * v / vmax * p)
        d.rounded_rectangle([left, y + 64, left + maxw - 230, y + 124], radius=18, fill=(40, 44, 60, 160))
        d.rounded_rectangle([left, y + 64, left + wbar, y + 124], radius=18, fill=col + (255,))
        d.text((left + maxw, y + 94), shown, font=font(44), anchor="rm", fill=col + (255,))


DRAW = {"news": draw_news, "counter": draw_counter, "list": draw_list, "chat": draw_chat, "bars": draw_bars}


# ------------------------------------------------------------------ constructor de videos
def make_scenes(spec):
    name, (c_top, c_bot, accent) = spec["name"], spec["palette"]
    bg = gradient([(0, c_top), (1, c_bot)])
    seed = sum(map(ord, spec["slug"]))
    scenes = []

    # gancho
    size = 120
    while len(_layout([(w, False) for w in name.split()], size, 1000)) > 2 and size > 80:
        size -= 8
    n_lines = len(_layout([(w, False) for w in name.split()], size, 1000))
    y_name = 450
    y_next = y_name + n_lines * size * 1.12 + 30
    hl_name = " ".join("*" + w for w in name.split())

    def s_hook(t, dur):
        img = to_img(bg)
        confetti(img, t, seed, accent)
        img.alpha_composite(glow(520, accent, 0.45), (int(W / 2 - 520), int(1500 - 520)))
        d = ImageDraw.Draw(img)
        q = 0.5 + 0.5 * math.sin(t * 3)
        d.text((W / 2, 1480), "?", font=font(int(380 + 30 * q)), anchor="mm", fill=(255, 255, 255, 70))
        draw_text(img, spec.get("pre", "¿QUÉ PASARÍA SI"), t, 0.15, 330, size=84)
        draw_text(img, hl_name, t, 0.55, y_name, size=size, per_word=0.1, max_w=1000)
        draw_text(img, "APARECIERA", t, 1.0, y_next, size=86)
        draw_text(img, "*24 *HORAS", t, 1.3, y_next + 100, size=124)
        draw_text(img, "EN EL MUNDO REAL?", t, 1.8, y_next + 250, size=76)
        return img

    scenes.append(("01_hook", s_hook, 4.5, spec["hook"]))
    for i, sc in enumerate(spec["scenes"]):
        kind, hour, caption, data, punch, narration = sc

        def fn(t, dur, kind=kind, hour=hour, caption=caption, data=data, punch=punch):
            img = to_img(bg)
            badge(img, hour, W / 2, 120, t)
            draw_text(img, caption, t, 0.2, 230, size=78)
            DRAW[kind](img, t, data, accent)
            if punch:
                draw_text(img, punch, t, 3.0, 1610, size=90)
            return img

        scenes.append((f"{i + 2:02d}_{kind}", fn, 5.5, narration))

    end_caption, end_question, end_narr = spec["end"]

    def s_end(t, dur):
        img = to_img(bg)
        confetti(img, t, seed + 1, accent)
        badge(img, "HORA 24", W / 2, 120, t)
        draw_text(img, end_caption, t, 0.2, 280, size=84)
        img.alpha_composite(glow(330, accent, 0.5), (int(W / 2 - 330), int(1000 - 330)))
        d = ImageDraw.Draw(img)
        d.text((W / 2, 1000), "?", font=font(380), anchor="mm", fill=(255, 255, 255, 90))
        draw_text(img, end_question, t, 2.6, 1340, size=90)
        return img

    scenes.append((f"{len(scenes) + 1:02d}_final", s_end, 5.5, end_narr))
    return scenes


def make_music(bpm: int, root: int):
    """Música cómica original: bajo saltarín, plucks, bombo/caja y golpe en cada cambio de escena."""
    def music(total: float, durs) -> np.ndarray:
        n = int((total + 1) * SR)
        out = np.zeros(n, np.float32)
        beat = 60 / bpm
        bar = beat * 4
        prog = [0, 5, 7, 5]          # I IV V IV
        step = beat / 2
        for i in range(int(total / step)):
            deg = prog[int(i * step / bar) % 4]
            s0 = int(i * step * SR)
            L = int(step * 0.9 * SR)
            seg = np.arange(L) / SR
            b = note(root - 12 + deg + (12 if i % 2 else 0))
            bass = 0.12 * np.exp(-seg * 8) * np.sin(2 * np.pi * b * seg)
            m = note(root + 12 + deg + [0, 4, 7, 12][i % 4])
            pl = 0.05 * np.exp(-seg * 12) * (np.sin(2 * np.pi * m * seg) + 0.3 * np.sin(4 * np.pi * m * seg))
            out[s0:s0 + L] += (bass + pl)[:len(out[s0:s0 + L])]
        rng = np.random.default_rng(root)
        for i in range(int(total / beat)):
            s0, L = int(i * beat * SR), int(0.22 * SR)
            seg = np.arange(L) / SR
            if i % 2 == 0:
                x = 0.32 * np.exp(-seg * 16) * np.sin(2 * np.pi * (55 + 70 * np.exp(-seg * 30)) * seg)
            else:
                x = 0.1 * rng.standard_normal(L) * np.exp(-seg * 24)
            out[s0:s0 + L] += x[:len(out[s0:s0 + L])]
        acc = 0.0
        for i, dd in enumerate(durs):
            if i > 0:
                boom(out, acc - 0.05, 0.45, rng)
            acc += dd
        return out
    return music


# ------------------------------------------------------------------ los 15 guiones
SPECS = [
    {"slug": "bob_esponja", "name": "BOB ESPONJA", "palette": ((10, 70, 140), (20, 150, 200), (255, 220, 40)),
     "bpm": 132, "root": 60,
     "hook": "¿Qué pasaría si Bob Esponja apareciera en el mundo real durante veinticuatro horas? Agárrate, cabrón.",
     "scenes": [
         ("news", "HORA 0", "SALE DEL MAR Y BUSCA *AGUA", ("Esponja amarilla absorbe el lago de Chapultepec completito",
          "Lanchas varadas • Patos sin chamba • Peces confundidos"), "*VALIÓ *VERGA EL PASEO",
          "Hora cero. Sale del mar, se mete al lago de Chapultepec para no secarse y se lo absorbe todito. Valió verga el paseo en lancha."),
         ("counter", "HORA 2", "CONSIGUE CHAMBA EN UNA *FONDA", (4800, "HAMBURGUESAS VOLTEADAS EN UNA HORA"),
          "EL DUEÑO *LLORA", "Hora dos. Consigue chamba en una fonda y voltea cuatro mil ochocientas hamburguesas por hora. El dueño llora de felicidad."),
         ("chat", "HORA 5", "CANTA A LAS *6 *AM", ("Vecinos de la cuadra", [("¿Quién canta a las 6 de la mañana?", False),
          ("Es la esponja otra vez", False), ("YA CÁLLATE, PENDEJO", True), ("¡¡ESTOY LISTO!!", False)]), None,
          "Hora cinco. Los vecinos no aguantan que cante a las seis de la mañana. Le gritan pendejo, y él contesta: ¡estoy listo!"),
         ("bars", "HORA 9", "YA ABSORBIÓ *DEMASIADA AGUA", ("Litros de agua dentro", [("ESPONJA DE COCINA", 1, "0.5 L"),
          ("PIPA DE AGUA", 60, "10 000 L"), ("ÉL", 70, "12 000 L")]), "LO QUIEREN PARA LA *SEQUÍA",
          "Hora nueve. Ya absorbió tanta agua que pesa más que una pipa. El gobierno lo quiere usar contra la sequía."),
         ("list", "HORA 14", "VA A SACAR LA *LICENCIA", ("Examen de manejo", [("Intento 1", False), ("Intento 2", False),
          ("Intento 38", False), ("Le pegó al instructor", True)]), "¡*INÚTIL, *ESTÚPIDO!",
          "Hora catorce. Va a sacar la licencia de manejo y choca treinta y ocho veces. El instructor le grita: ¡inútil, estúpido!"),
     ],
     "end": ("REGRESA AL MAR *EXPRIMIDO *COMO *TRAPO", "¿TÚ LO *CONTRATARÍAS?",
             "Hora veinticuatro. Regresa al mar exprimido como trapo, y deja al país sin agua. ¿Tú lo contratarías?")},

    {"slug": "homer", "name": "HOMER SIMPSON", "palette": ((40, 90, 170), (110, 180, 230), (255, 214, 40)),
     "bpm": 116, "root": 57,
     "hook": "¿Qué pasaría si Homer Simpson apareciera en el mundo real durante veinticuatro horas? Esto va a doler, güey.",
     "scenes": [
         ("news", "HORA 0", "LLEGA A UNA *TIENDA *DE *DONAS", ("Hombre amarillo vacía todas las donas de una sucursal en ocho minutos",
          "Sucursal cerrada • Empleados en shock • Se busca al responsable"), "*GORDO *IMBÉCIL",
          "Hora cero. Aparece en una tienda de donas y se acaba el inventario en ocho minutos. Gordo imbécil."),
         ("list", "HORA 2", "LO CONTRATAN EN UNA *PLANTA *NUCLEAR", ("Primer turno", [("Casco", False),
          ("Capacitación", False), ("Despierto", False), ("Dona en la consola", True)]), "*VALIÓ *MADRES",
          "Hora dos. Lo contratan en una planta nuclear y se duerme en el primer turno con una dona en el botón rojo. Valió madres."),
         ("counter", "HORA 6", "GRITA SU *FRASE *FAMOSA", (312, "VECES QUE GRITÓ SU FRASE EN UN DÍA"),
          "HASTA LOS *PERROS LA REPITEN", "Hora seis. Grita su frase famosa trescientas doce veces. Hasta los perros de la colonia ya la repiten."),
         ("bars", "HORA 10", "SE METE A UNA *CANTINA", ("Litros que se tomó", [("UNA PERSONA", 1, "1 L"), ("ÉL", 47, "47 L")]),
          "YA VETE, *PENDEJO", "Hora diez. En la cantina se toma cuarenta y siete litros. El cantinero le cierra la cuenta: pendejo, ya vete a tu casa."),
         ("chat", "HORA 16", "RECOGE A LOS NIÑOS EN EL *KÍNDER", ("Papás del kínder", [("¿Quién se atoró en el tobogán?", False),
          ("El papá nuevo", False), ("Qué fracasado de mierda", True), ("Ya llamamos a los bomberos", False)]), None,
          "Hora dieciséis. Va por los niños y se atora en el tobogán del kínder. Los otros papás: qué fracasado de mierda."),
     ],
     "end": ("SE DUERME EN LA BANQUETA *ABRAZANDO *UNA *DONA", "¿LO DEJARÍAS CUIDAR UNA *PLANTA *NUCLEAR?",
             "Hora veinticuatro. Se queda dormido en la banqueta abrazando una dona. ¿Tú lo dejarías cuidar una planta nuclear?")},

    {"slug": "shrek", "name": "SHREK", "palette": ((20, 60, 30), (70, 120, 50), (150, 220, 60)),
     "bpm": 108, "root": 55,
     "hook": "¿Qué pasaría si Shrek apareciera en el mundo real durante veinticuatro horas? Tápate la nariz, cabrón.",
     "scenes": [
         ("news", "HORA 0", "APARECE EN *XOCHIMILCO", ("Ogro verde se adueña de una trajinera y pone un letrero: fuera de mi pantano",
          "Mariachis desalojados • Turistas en pánico • Olor reportado hasta Tlalpan"), "FUERA, *CABRONES",
          "Hora cero. Aparece en Xochimilco, se roba una trajinera y pone un letrero: fuera de mi pantano, cabrones."),
         ("bars", "HORA 2", "SU OLOR *ROMPE *RÉCORDS", ("Nivel de peste", [("BASURERO", 60, "60"), ("METRO A LAS 8 AM", 85, "85"),
          ("ÉL", 100, "100")]), "*VALIÓ *VERGA", "Hora dos. Su olor rompe récords: huele peor que el metro a las ocho de la mañana. Valió verga."),
         ("list", "HORA 5", "LO INVITAN A UN *SPA EN POLANCO", ("Servicios del spa", [("Facial de pepino", False),
          ("Masaje relajante", False), ("Baño de lodo", True), ("Se comió el lodo", True)]), "EL GERENTE *RENUNCIA",
          "Hora cinco. Lo invitan a un spa en Polanco. Solo acepta el baño de lodo, y se lo come. El gerente renuncia."),
         ("chat", "HORA 9", "SE VA AL *TIANGUIS", ("Vecinos de la colonia", [("Hay un ogro en el tianguis", False),
          ("Dice que es como una cebolla", False), ("Y se comió todas las cebollas", False), ("¡Págame, estúpido!", True)]), None,
          "Hora nueve. En el tianguis explica que los ogros son como cebollas, y luego se come todas. El de la verdulería: ¡págame, estúpido!"),
         ("counter", "HORA 14", "CONCURSO DE *ERUCTOS EN LA FERIA", (3, "VIDRIOS ROTOS DE UN SOLO ERUCTO"),
          "Y LA *RUEDA *DE *LA *FORTUNA", "Hora catorce. Gana el concurso de eructos de la feria. Rompe tres vidrios y la rueda de la fortuna."),
     ],
     "end": ("DICE QUE EL MUNDO REAL *APESTA *MÁS *QUE *ÉL", "¿LO DEJARÍAS VIVIR EN TU *COLONIA?",
             "Hora veinticuatro. Vuelve a su pantano diciendo que el mundo real apesta más que él. ¿Tú lo dejarías vivir en tu colonia?")},

    {"slug": "deadpool", "name": "DEADPOOL", "palette": ((40, 6, 10), (110, 14, 24), (230, 40, 50)),
     "bpm": 128, "root": 52,
     "hook": "¿Qué pasaría si Deadpool apareciera en el mundo real durante veinticuatro horas? Sí, te estoy hablando a ti, güey.",
     "scenes": [
         ("news", "HORA 0", "LE HABLA A LA *CÁMARA", ("Hombre de rojo habla con la cámara y nadie sabe a quién le habla",
          "Sí, a ti • No voltees • Él sabe que estás viendo"), "SÍ, A TI, *CABRÓN",
          "Hora cero. Aparece y empieza a hablarle a la cámara. A esta cámara, güey. Sí, a ti, cabrón."),
         ("counter", "HORA 2", "SE AVIENTA DE LA *TORRE *LATINO", (47, "VECES QUE SE REGENERÓ"), "PURO *DESMADRE",
          "Hora dos. Se avienta de la Torre Latinoamericana, se regenera y lo vuelve a hacer cuarenta y siete veces. Puro desmadre."),
         ("list", "HORA 5", "ARRASA EN UNA *TAQUERÍA", ("La cuenta", [("200 tacos al pastor", True),
          ("Salsa del diablo", True), ("Refresco de dos litros", True), ("Pagar", False)]), "¡VUELVE ACÁ, *PENDEJO!",
          "Hora cinco. Se come doscientos tacos con salsa del diablo y se va sin pagar. El taquero: ¡vuelve acá, pendejo!"),
         ("bars", "HORA 9", "DICE *MÁS *GROSERÍAS QUE NADIE", ("Groserías por minuto", [("PERSONA NORMAL", 1, "1"),
          ("TAXISTA EN EL TRÁFICO", 15, "15"), ("ÉL", 99, "99")]), "*VALIÓ *MADRES",
          "Hora nueve. Dice más groserías que un taxista en el Periférico. Hasta YouTube le quita los anuncios a este video. Valió madres."),
         ("chat", "HORA 14", "FIRMA *AUTÓGRAFOS", ("Fans de superhéroes", [("¿Es real?", False), ("Me firmó el brazo", False),
          ("A mí me dijo inútil", False), ("A mí fracasado de mierda", True), ("¡Qué honor!", False)]), None,
          "Hora catorce. Firma autógrafos insultando a cada fan: inútil, fracasado de mierda. Y todos felices."),
     ],
     "end": ("ROMPE LA *CUARTA *PARED Y SE DESPIDE", "¿LE DAS *LIKE O QUÉ?",
             "Hora veinticuatro. Se despide rompiendo la cuarta pared y te pide like. Sí, a ti, cabrón. ¿Le das like o qué?")},

    {"slug": "bugs_bunny", "name": "BUGS BUNNY", "palette": ((30, 70, 40), (120, 170, 90), (255, 150, 40)),
     "bpm": 140, "root": 62,
     "hook": "¿Qué pasaría si Bugs Bunny apareciera en el mundo real durante veinticuatro horas? ¿Qué hay de nuevo, cabrón?",
     "scenes": [
         ("news", "HORA 0", "SALE DE UN *HOYO *EN *EL *ZÓCALO", ("Conejo gris sale de un hoyo en pleno Zócalo comiendo zanahoria",
          "Plancha perforada • Granaderos confundidos • ¿Qué hay de nuevo?"), "¿QUÉ HAY DE *NUEVO?",
          "Hora cero. Sale de un hoyo en pleno Zócalo, mastica una zanahoria y pregunta: ¿qué hay de nuevo, viejo?"),
         ("bars", "HORA 2", "ARRASA EN LA *CENTRAL *DE *ABASTO", ("Zanahorias al día", [("CONEJO NORMAL", 1, "0.1 kg"),
          ("ÉL", 300, "300 kg")]), "*VALIÓ *VERGA EL CALDO",
          "Hora dos. Se come trescientos kilos de zanahoria y el precio en la Central de Abasto se dispara. Valió verga el caldo."),
         ("list", "HORA 5", "SE DISFRAZA PARA *ENGAÑAR A TODOS", ("Engañó a:", [("Al de seguridad", True),
          ("Al de tránsito", True), ("Al SAT", True), ("A su abuela", False)]), "¡*PINCHE *CONEJO!",
          "Hora cinco. Engaña a tránsito disfrazado de señora y se libra de la multa. El agente: ¡pinche conejo!"),
         ("counter", "HORA 9", "CAVA *POR *TODA *LA *CIUDAD", (3412, "HOYOS NUEVOS EN LA CIUDAD"),
          "¿HOYOS O *BACHES?", "Hora nueve. Cava tres mil hoyos buscando el camino. Ya nadie distingue cuáles son suyos y cuáles son baches."),
         ("chat", "HORA 14", "UN *CAZADOR LO PERSIGUE", ("Club de cazadores", [("Ya lo tengo en la mira", False),
          ("Se disfrazó de mí", False), ("Me disparé en el pie", False), ("Qué pendejo eres", True)]), None,
          "Hora catorce. Un cazador lo persigue y termina disparándose en el pie. Su compa le dice: qué pendejo eres."),
     ],
     "end": ("SE METE A SU HOYO: *ESO *ES *TODO", "¿TÚ CAERÍAS EN SUS *TRAMPAS?",
             "Hora veinticuatro. Se mete a su hoyo y dice: eso es todo, amigos. ¿Tú caerías en sus trampas?")},

    {"slug": "michael_scott", "name": "MICHAEL SCOTT", "palette": ((30, 36, 50), (70, 84, 110), (90, 170, 255)),
     "bpm": 112, "root": 60,
     "hook": "¿Qué pasaría si Michael Scott apareciera en el mundo real durante veinticuatro horas? Pobres oficinistas, güey.",
     "scenes": [
         ("news", "HORA 0", "LLEGA A UNA *OFICINA EN SANTA FE", ("Gerente se nombra el mejor jefe del mundo en una empresa que nunca lo contrató",
          "Recursos Humanos en alerta • Taza nueva en el escritorio"), "*NADIE LO CONTRATÓ",
          "Hora cero. Llega a una oficina en Santa Fe, se compra una taza que dice el mejor jefe del mundo, y nadie lo contrató."),
         ("list", "HORA 2", "ORGANIZA UNA *JUNTA", ("Junta obligatoria", [("Duración: 4 horas", False),
          ("Tema: ninguno", False), ("Café", False), ("Asistencia obligatoria", True)]), "¿QUÉ PEDO CON ESTE *PENDEJO?",
          "Hora dos. Organiza una junta de cuatro horas sin tema. Los empleados: ¿qué pedo con este pendejo?"),
         ("counter", "HORA 5", "CUENTA *CHISTES", (87, "CHISTES QUE NADIE ENTENDIÓ"), "RRHH ABRE UNA *CARPETA",
          "Hora cinco. Cuenta ochenta y siete chistes y nadie se ríe. Recursos humanos abre una carpeta con su nombre."),
         ("chat", "HORA 9", "SE HACE UNA *FIESTA *SORPRESA", ("Oficina", [("Nos invitó a una fiesta sorpresa", False),
          ("¿Para quién?", False), ("Para él mismo", False), ("Qué inútil", True), ("Ya renuncié", False)]), None,
          "Hora nueve. Se organiza una fiesta sorpresa para él mismo. El grupo de la oficina: qué inútil. Dos renuncias."),
         ("bars", "HORA 14", "VENTAS DEL DÍA", ("Productos vendidos", [("EQUIPO DE VENTAS", 120, "120"), ("ÉL", 0.5, "0")]),
          "*VALIÓ *MADRES LA EMPRESA", "Hora catorce. Vende cero productos, pero se da el premio al vendedor del año. Valió madres la empresa."),
     ],
     "end": ("DISCURSO DE DESPEDIDA DE *40 *MINUTOS", "¿TÚ TRABAJARÍAS *CON *ÉL?",
             "Hora veinticuatro. Se va llorando con un discurso de despedida de cuarenta minutos. ¿Tú trabajarías con él?")},

    {"slug": "peter_griffin", "name": "PETER GRIFFIN", "palette": ((30, 40, 70), (90, 110, 150), (120, 200, 90)),
     "bpm": 120, "root": 55,
     "hook": "¿Qué pasaría si Peter Griffin apareciera en el mundo real durante veinticuatro horas? Esto se va a poner pendejo.",
     "scenes": [
         ("news", "HORA 0", "SE PELEA CON UN *POLLO *GIGANTE", ("Hombre y pollo gigante se pelean dos horas en pleno Insurgentes",
          "Tres puestos de quesadillas destruidos • El pollo huyó en metrobús"), "*VALIÓ *VERGA EL TRÁFICO",
          "Hora cero. Se pelea con un pollo gigante a mitad de Insurgentes. Dos horas de pelea y tres puestos de quesadillas destruidos."),
         ("counter", "HORA 2", "SE CAE *A *CADA *RATO", (58, "VECES QUE SE AGARRÓ LA RODILLA"), "*GORDO *IMBÉCIL",
          "Hora dos. Se cae cincuenta y ocho veces agarrándose la rodilla. Gordo imbécil, ¿no ves por dónde caminas?"),
         ("list", "HORA 5", "LO CORREN DE *TRES *TRABAJOS", ("Historial laboral", [("Taxista", False),
          ("Repartidor", False), ("Cuidador del zoológico", False), ("Soltó a los leones", True)]), "*VALIÓ *MADRES",
          "Hora cinco. Lo corren de tres trabajos en una hora. En el zoológico soltó a los leones. Valió madres."),
         ("bars", "HORA 9", "SUS *DECISIONES DEL DÍA", ("Decisiones inteligentes", [("PERSONA PROMEDIO", 50, "50"),
          ("UN HÁMSTER", 12, "12"), ("ÉL", 0.4, "0")]), "HASTA EL *PERRO SE AVERGÜENZA",
          "Hora nueve. Sus decisiones inteligentes del día: cero. Hasta el perro de la familia lo mira con vergüenza."),
         ("chat", "HORA 14", "COMPRA UN *TANQUE", ("Vecinos", [("Peter compró un tanque militar", False), ("¿Para qué?", False),
          ("Para ir al Oxxo", False), ("Qué pendejo", True), ("Se estacionó en tres lugares", False)]), None,
          "Hora catorce. Compra un tanque militar para ir al Oxxo. Los vecinos: qué pendejo, se estacionó en tres lugares."),
     ],
     "end": ("DICE QUE MÉXICO ESTÁ *MÁS *LOCO QUE SU PUEBLO", "¿LO INVITARÍAS A TU *FIESTA?",
             "Hora veinticuatro. Regresa a su caricatura diciendo que México está más loco que su pueblo. ¿Tú lo invitarías a tu fiesta?")},

    {"slug": "patricio", "name": "PATRICIO ESTRELLA", "palette": ((20, 90, 150), (240, 140, 170), (255, 120, 150)),
     "bpm": 124, "root": 64,
     "hook": "¿Qué pasaría si Patricio Estrella apareciera en el mundo real durante veinticuatro horas? Prepárate para lo más pendejo que vas a ver.",
     "scenes": [
         ("news", "HORA 0", "SE INSTALA *DEBAJO *DE *UNA *PIEDRA", ("Estrella de mar declara su casa una piedra en plena banqueta",
          "Peatones esquivan • Protección Civil no sabe qué hacer"), "¿Y ESTE *PENDEJO?",
          "Hora cero. Se mete debajo de una piedra en plena banqueta y declara que es su casa. Los vecinos: ¿y este pendejo?"),
         ("bars", "HORA 2", "LO ENTREVISTAN *EN *LA *TELE", ("Neuronas activas", [("PERSONA", 100, "100"),
          ("UNA PLANTA", 3, "3"), ("ÉL", 0.4, "0")]), "RÉCORD DE *ESTUPIDEZ",
          "Hora dos. Lo entrevistan en la tele. Piensa durante tres horas y responde: ¿qué? Récord mundial de estupidez."),
         ("list", "HORA 5", "HACE EL *EXAMEN *DE *LA *UNAM", ("Examen de admisión", [("Escribió bien su nombre", False),
          ("Pregunta 1", False), ("Pregunta 2", False), ("Dibujó una estrella", True)]), "SACA *CERO",
          "Hora cinco. Hace el examen de la UNAM. Escribe mal su nombre, dibuja una estrella y saca cero."),
         ("chat", "HORA 9", "LLEGA A UN *CUMPLEAÑOS", ("Familia", [("¿Quién se comió el pastel?", False), ("Patricio", False),
          ("Y la mesa también", False), ("ESTÚPIDO", True)]), None,
          "Hora nueve. Se come el pastel de cumpleaños de la abuela, y también la mesa. Estúpido."),
         ("news", "HORA 14", "POR FIN *GANA *ALGO", ("Estrella gana el concurso nacional de no hacer absolutamente nada",
          "Récord: 14 horas sin moverse • Los jueces se durmieron"), "EL MEJOR EN ALGO, *CABRÓN",
          "Hora catorce. Gana el concurso nacional de no hacer nada. Por fin es el mejor en algo, cabrón."),
     ],
     "end": ("VUELVE AL MAR… PERO *SE *LE *OLVIDA *POR *DÓNDE", "¿LE PRESTARÍAS TU *CASA?",
             "Hora veinticuatro. Quiere volver al mar, pero se le olvida por dónde. ¿Tú le prestarías tu casa?")},

    {"slug": "gru", "name": "GRU", "palette": ((16, 16, 24), (50, 50, 70), (110, 190, 255)),
     "bpm": 104, "root": 50,
     "hook": "¿Qué pasaría si Gru apareciera en el mundo real durante veinticuatro horas? Un villano en México, güey. Qué podría salir mal.",
     "scenes": [
         ("news", "HORA 0", "QUIERE *ROBAR *LA *LUNA", ("Villano intenta robarse el Ángel de la Independencia como práctica",
          "Reforma cerrada • El Ángel sigue en su lugar • Grúa descompuesta"), "*VALIÓ *MADRES",
          "Hora cero. Llega con un plan para robar la Luna, y para practicar intenta robarse el Ángel de la Independencia. Valió madres."),
         ("list", "HORA 2", "TRÁMITES PARA SU *COHETE", ("Requisitos", [("Permiso de aviación", False), ("Predial al corriente", False),
          ("Firma del vecino", False), ("Copia de la INE", False)]), "*INÚTIL",
          "Hora dos. Para lanzar su cohete le piden tres permisos y el predial al corriente. No tiene ninguno. Inútil."),
         ("counter", "HORA 5", "HACE MALDADES EN *CHAPULTEPEC", (340, "GLOBOS DE NIÑOS PONCHADOS"),
          "LAS MAMÁS SACAN LA *CHANCLA", "Hora cinco. Le poncha el globo a trescientos cuarenta niños en Chapultepec. Las mamás lo persiguen con la chancla."),
         ("bars", "HORA 9", "LLENA EL TANQUE DE SU *NAVE", ("Pesos en gasolina", [("UN AUTO", 1, "$1,000"),
          ("SU NAVE", 100, "$9,999,999")]), "NI *MADRES", "Hora nueve. Llenar el tanque de su nave cuesta casi diez millones de pesos. Hasta él dice: ni madres."),
         ("chat", "HORA 14", "EL BANCO LE *NIEGA EL PRÉSTAMO", ("Villanos unidos", [("¿Ya robaste la Luna?", False),
          ("Me negaron el préstamo", True), ("Fracasado de mierda", False), ("Mejor roba un Oxxo", False)]), None,
          "Hora catorce. El banco le niega el préstamo para su gran robo. Los otros villanos: fracasado de mierda."),
     ],
     "end": ("SE RINDE Y ABRE UN *PUESTO *DE *TORTAS", "¿LE AYUDARÍAS A ROBAR *LA *LUNA?",
             "Hora veinticuatro. Se rinde y abre un puesto de tortas. Le va mejor que como villano. ¿Tú le ayudarías a robar la Luna?")},

    {"slug": "chandler", "name": "CHANDLER BING", "palette": ((50, 30, 40), (120, 70, 60), (255, 170, 80)),
     "bpm": 110, "root": 58,
     "hook": "¿Qué pasaría si Chandler Bing apareciera en el mundo real durante veinticuatro horas? ¿Podría ser más incómodo? Sí, cabrón.",
     "scenes": [
         ("news", "HORA 0", "LLEGA A UN *VELORIO", ("Hombre no para de hacer chistes sarcásticos en un velorio",
          "La abuela lo corrió a chanclazos • Familia ofendida"), "¡A *CHANCLAZOS!",
          "Hora cero. Llega a un velorio y no puede parar de hacer chistes sarcásticos. La abuela lo corre a chanclazos."),
         ("counter", "HORA 2", "SIGUE CON LOS *CHISTES", (143, "CHISTES INCÓMODOS"), "LEE EL AMBIENTE, *PENDEJO",
          "Hora dos. Hace ciento cuarenta y tres chistes incómodos. Nadie se ríe. Pendejo, lee el ambiente."),
         ("list", "HORA 5", "VA A UNA *ENTREVISTA *DE *TRABAJO", ("Entrevista", [("¿A qué te dedicas?", False),
          ("Experiencia", False), ("Hizo un chiste", True), ("Lo contrataron", False)]), "*VALIÓ *VERGA",
          "Hora cinco. En una entrevista de trabajo le preguntan a qué se dedica. Ni él sabe. Valió verga."),
         ("bars", "HORA 9", "LO *MIDEN *LOS *CIENTÍFICOS", ("Sarcasmo por frase", [("PERSONA", 5, "5"), ("ADOLESCENTE", 40, "40"),
          ("ÉL", 100, "100")]), "PELIGRO *SOCIAL", "Hora nueve. Su nivel de sarcasmo rompe el medidor. Los científicos lo declaran peligro social."),
         ("chat", "HORA 14", "SE INSTALA EN UNA *CAFETERÍA", ("Cafetería", [("Lleva 5 horas en el sillón", False),
          ("No ha pedido nada", False), ("Inútil, pide algo", True), ("Pidió agua de la llave", False)]), None,
          "Hora catorce. Se instala en el sillón de una cafetería y no se mueve en cinco horas. El mesero: inútil, pide algo."),
     ],
     "end": ("UN ÚLTIMO CHISTE… *Y *NADIE *SE *RÍE", "¿AGUANTARÍAS SUS *CHISTES?",
             "Hora veinticuatro. Se despide con un último chiste y nadie se ríe. Otra vez. ¿Tú aguantarías sus chistes?")},

    {"slug": "chapulin", "name": "EL CHAPULÍN COLORADO", "pre": "¿QUÉ PASARÍA SI", "palette": ((80, 10, 14), (200, 40, 40), (255, 220, 40)),
     "bpm": 126, "root": 60,
     "hook": "¿Qué pasaría si el Chapulín Colorado apareciera en el mundo real durante veinticuatro horas? No contaban con mi astucia, cabrones.",
     "scenes": [
         ("news", "HORA 0", "LLEGA A *SALVAR *EL *DÍA", ("Héroe de rojo llega a salvar el día y se tropieza con la primera banqueta",
          "Ningún herido • Solo su orgullo • Se levantó solito"), "¡NO CONTABAN CON MI *ASTUCIA!",
          "Hora cero. Llega a salvar el día y se tropieza con la primera banqueta. ¡No contaban con mi astucia!"),
         ("counter", "HORA 2", "SACA SU *MARTILLO", (89, "MARTILLAZOS… Y NINGUNO LE ATINÓ"), "*INÚTIL, PERO CON ESTILO",
          "Hora dos. Usa su martillo ochenta y nueve veces y no le atina a ningún ladrón. Inútil, pero con estilo."),
         ("list", "HORA 5", "VA A RESCATAR UN *GATO", ("Rescate", [("Llegó a tiempo", False), ("Subió al árbol", True),
          ("Bajó al gato", False), ("Se quedó atorado", True)]), "*VALIÓ *MADRES",
          "Hora cinco. Va a rescatar un gato y termina atorado en el árbol. Los bomberos lo bajan a él. Valió madres."),
         ("chat", "HORA 9", "USA SUS *PASTILLAS *PARA *ENCOGERSE", ("Colonia", [("¿Quién nos defiende?", False),
          ("El Chapulín", False), ("Se encogió y se perdió en una maceta", False), ("Qué fracasado", True)]), None,
          "Hora nueve. Usa sus pastillas para encogerse y se pierde en una maceta. La colonia: qué fracasado."),
         ("bars", "HORA 14", "APARECE UN *RATÓN", ("Nivel de nervios", [("PERSONA", 10, "10"), ("GATO", 30, "30"),
          ("ÉL", 100, "100")]), "*PENDEJO", "Hora catorce. Le da tanto miedo un ratón que se esconde detrás de la señora de los tamales. Pendejo."),
     ],
     "end": ("TODO ESTABA *FRÍAMENTE *CALCULADO", "¿LO LLAMARÍAS PARA QUE *TE *SALVE?",
             "Hora veinticuatro. Se va diciendo que todos sus movimientos estaban fríamente calculados. ¿Tú lo llamarías para que te salve?")},

    {"slug": "pato_lucas", "name": "EL PATO LUCAS", "palette": ((20, 20, 30), (70, 50, 30), (255, 170, 30)),
     "bpm": 134, "root": 55,
     "hook": "¿Qué pasaría si el Pato Lucas apareciera en el mundo real durante veinticuatro horas? Puro coraje, cabrón.",
     "scenes": [
         ("news", "HORA 0", "SE METE AL *NOTICIERO", ("Pato furioso exige ser la estrella del noticiero en vivo",
          "Lo sacaron escupiendo de coraje • El conductor sigue en shock"), "¡ERES *DESPRECIABLE!",
          "Hora cero. Se mete al noticiero en vivo exigiendo ser la estrella. Lo sacan escupiendo de coraje."),
         ("counter", "HORA 2", "HACE *BERRINCHES", (63, "BERRINCHES EN DOS HORAS"), "SU PSICÓLOGO *RENUNCIA",
          "Hora dos. Hace sesenta y tres berrinches en dos horas. Su psicólogo renuncia."),
         ("list", "HORA 5", "QUIERE *HACERSE *RICO", ("Planes para ser millonario", [("Vender agua de la llave", False),
          ("Esquema de pirámide", False), ("Robar un banco", False), ("Pedirle prestado al conejo", False)]), "*FRACASADO *DE *MIERDA",
          "Hora cinco. Intenta hacerse rico con cuatro planes. Todos fallan. Fracasado de mierda."),
         ("bars", "HORA 9", "SU *MALA *SUERTE", ("Cosas que le cayeron encima", [("PERSONA", 1, "0"), ("GATO NEGRO", 30, "1"),
          ("ÉL", 100, "3")]), "*VALIÓ *VERGA", "Hora nueve. Le cae un piano, un yunque y una caja fuerte el mismo día. Valió verga."),
         ("chat", "HORA 14", "GRITA QUE ES *FAMOSO", ("Plaza comercial", [("¿Quién es el pato que grita?", False),
          ("Dice que es famoso", False), ("Nadie lo conoce", False), ("Pobre estúpido", True)]), None,
          "Hora catorce. Grita que es famoso en una plaza y nadie lo reconoce. Pobre estúpido."),
     ],
     "end": ("SE VA *FURIOSO: EL VIDEO NO FUE SOBRE ÉL", "¿LE DARÍAS EL *PROTAGÓNICO?",
             "Hora veinticuatro. Se va furioso porque este video no fue sobre él. ¿Tú le darías el protagónico?")},

    {"slug": "burro", "name": "BURRO", "pre": "¿QUÉ PASARÍA SI EL", "palette": ((40, 50, 70), (110, 120, 140), (255, 200, 60)),
     "bpm": 138, "root": 62,
     "hook": "¿Qué pasaría si Burro, el de Shrek, apareciera en el mundo real durante veinticuatro horas? Ya cállate, güey.",
     "scenes": [
         ("news", "HORA 0", "SE SUBE AL *METRO", ("Burro parlanchín no para de hablar en treinta estaciones",
          "Pasajeros se bajan en cualquier lado • Línea 2 vacía"), "NADIE LO *AGUANTA",
          "Hora cero. Se sube al metro y no para de hablar en treinta estaciones. Los pasajeros se bajan en cualquier lado."),
         ("counter", "HORA 2", "HABLA *Y *HABLA *Y *HABLA", (420, "PALABRAS POR MINUTO"), "CÁLLATE, *PENDEJO",
          "Hora dos. Habla cuatrocientas veinte palabras por minuto. Ni los narradores de fútbol le ganan. Cállate, pendejo."),
         ("chat", "HORA 5", "VIAJE A *ACAPULCO", ("Familia", [("¿Ya llegamos?", False), ("No", True), ("¿Ya llegamos?", False),
          ("¡¡NO!!", True), ("¿Y ahora?", False)]), "*VALIÓ *MADRES EL VIAJE",
          "Hora cinco. En el viaje a Acapulco pregunta ¿ya llegamos? setecientas veces. Valió madres el viaje."),
         ("list", "HORA 9", "HACE *CASTING DE CANTO", ("Evaluación", [("Afinación", False), ("Ritmo", False),
          ("Volumen", True), ("Rompió los vidrios", True)]), "LO *CORREN",
          "Hora nueve. Hace casting para un programa de canto. Lo corren, pero canta tan fuerte que rompe los vidrios del foro."),
         ("bars", "HORA 14", "QUIERE SER *AMIGO *DE *TODOS", ("Ganas de hacer amigos", [("PERSONA", 30, "30"),
          ("PERRITO", 80, "80"), ("ÉL", 100, "1000")]), "*INÚTIL, PERO BUENA ONDA",
          "Hora catorce. Quiere ser amigo de todo el mundo, hasta del policía que le pone la multa. Inútil, pero buena onda."),
     ],
     "end": ("SE VA… *PERO *SIGUE *HABLANDO", "¿LO AGUANTARÍAS *UN *VIAJE?",
             "Hora veinticuatro. Se va, pero lo sigues oyendo hablar a lo lejos. ¿Tú lo aguantarías en un viaje entero?")},

    {"slug": "jake", "name": "JAKE EL PERRO", "palette": ((60, 120, 200), (130, 200, 240), (255, 180, 40)),
     "bpm": 122, "root": 59,
     "hook": "¿Qué pasaría si Jake el Perro apareciera en el mundo real durante veinticuatro horas? Hora de aventura, cabrón.",
     "scenes": [
         ("news", "HORA 0", "SE *ESTIRA *SOBRE *EL *VIADUCTO", ("Perro se estira y la gente lo usa como puente para cruzar el viaducto",
          "Tráfico peatonal récord • Ya le pusieron letrero"), "¡*NO *MAMES, QUÉ ÚTIL!",
          "Hora cero. Se estira tanto que la gente lo usa de puente para cruzar el viaducto. ¡No mames, qué útil!"),
         ("counter", "HORA 2", "QUIERE UN *TACO DEL OTRO LADO", (2500, "METROS QUE SE ESTIRÓ"), "TODO POR UN *TACO",
          "Hora dos. Se estira dos kilómetros y medio para alcanzar un taco del otro lado de la ciudad."),
         ("list", "HORA 5", "LA GENTE LO *USA *PARA *TODO", ("Usos de Jake", [("Puente", True), ("Tobogán", True),
          ("Tendedero", True), ("Perro guardián", False)]), "COMO GUARDIÁN ES *INÚTIL",
          "Hora cinco. La gente lo usa de tobogán y de tendedero. Como perro guardián es un inútil: se queda dormido."),
         ("chat", "HORA 9", "SE HACE UN *SÁNDWICH *GIGANTE", ("Dueños de mascotas", [("Mi perro sabe sentarse", False),
          ("El mío da la pata", False), ("El mío se hizo un sándwich de 3 metros", True), ("Pinche presumido", False)]), None,
          "Hora nueve. Se prepara un sándwich de tres metros y se lo come entero. Los otros dueños: pinche presumido."),
         ("bars", "HORA 14", "SU *FLOJERA", ("Nivel de flojera", [("PERSONA", 40, "40"), ("GATO", 90, "90"),
          ("ÉL", 100, "100")]), "*FLOJO *DE *MIERDA, PERO EFICIENTE",
          "Hora catorce. Se estira por toda la casa para no tener que levantarse del sillón. Flojo de mierda, pero eficiente."),
     ],
     "end": ("SE ENCOGE Y SE *DUERME *HECHO *BOLITA", "¿TÚ LO *ADOPTARÍAS?",
             "Hora veinticuatro. Se encoge, se acurruca y se duerme hecho bolita. ¿Tú lo adoptarías?")},

    {"slug": "cartman", "name": "ERIC CARTMAN", "palette": ((30, 50, 90), (120, 150, 190), (230, 60, 60)),
     "bpm": 118, "root": 57,
     "hook": "¿Qué pasaría si Eric Cartman apareciera en el mundo real durante veinticuatro horas? Respeten su autoridad, cabrones.",
     "scenes": [
         ("news", "HORA 0", "LLEGA A UNA *PRIMARIA", ("Niño exige que respeten su autoridad en una primaria mexicana",
          "Mandado a la dirección en cinco minutos • Récord del ciclo escolar"), "¡RESPETEN MI *AUTORIDAD!",
          "Hora cero. Llega a una primaria y exige que respeten su autoridad. La maestra lo manda a la dirección en cinco minutos."),
         ("list", "HORA 2", "MONTA *NEGOCIOS EN EL RECREO", ("Negocios del recreo", [("Venta de dulces", True),
          ("Cobra por ir al baño", True), ("Rifa falsa", True), ("Pagar impuestos", False)]), "EL *SAT LO BUSCA",
          "Hora dos. Monta tres negocios turbios en el recreo y no paga impuestos. El SAT ya lo anda buscando."),
         ("counter", "HORA 5", "ARRASA LA *TIENDITA", (96, "PASTELITOS COMIDOS"), "*GORDO *IMBÉCIL",
          "Hora cinco. Se come noventa y seis pastelitos de la tiendita. Gordo imbécil, deja algo para los demás."),
         ("chat", "HORA 9", "LOS PAPÁS *SE *ENTERAN", ("Papás del salón", [("¿Quién cobra por ir al baño?", False),
          ("El niño nuevo", False), ("Mi hijo le debe 300 pesos", True), ("Ese chamaco es el diablo", False)]), "*VALIÓ *VERGA",
          "Hora nueve. Los papás descubren que sus hijos le deben dinero. Uno le debe trescientos pesos. Valió verga."),
         ("bars", "HORA 14", "QUIERE UN *VIDEOJUEGO", ("Berrinches para conseguirlo", [("NIÑO NORMAL", 2, "2"),
          ("ÉL", 50, "50")]), "HASTA EL DEL OXXO LE TIENE *MIEDO",
          "Hora catorce. Hace cincuenta berrinches para que le compren un videojuego. Hasta el del Oxxo le tiene miedo."),
     ],
     "end": ("SE VA CON *TODO *EL *DINERO DEL RECREO", "¿LE DEJARÍAS TU *DINERO?",
             "Hora veinticuatro. Se va con todo el dinero del recreo. ¿Tú le dejarías cuidar tu dinero?")},
]
BY_SLUG = {s["slug"]: s for s in SPECS}


def build(slug: str) -> Explainer:
    spec = BY_SLUG[slug]
    return Explainer(f"{slug}_24h", make_scenes(spec), make_music(spec["bpm"], spec["root"]),
                     default_voice="kokoro:em_alex", clean_map=CLEAN,
                     preview_times=[(0, 2.4), (1, 4.0), (2, 4.0), (3, 4.0), (4, 4.0), (5, 4.0), (6, 4.0)])


def main(argv: list[str]) -> None:
    if not argv or argv[0] in ("-h", "--help", "--lista"):
        print(__doc__)
        print("Personajes:", ", ".join(BY_SLUG))
        return
    if argv[0] == "--todos":
        for slug in BY_SLUG:
            print(f"\n=== {slug} ===", flush=True)
            build(slug).run(argv[1:])
        return
    slug = argv[0]
    if slug not in BY_SLUG:
        raise SystemExit(f"Personaje desconocido: {slug}. Opciones: {', '.join(BY_SLUG)}")
    build(slug).run(argv[1:])


if __name__ == "__main__":
    main(sys.argv[1:])
