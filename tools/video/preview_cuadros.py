# -*- coding: utf-8 -*-
"""Prepara los cuadros de una preview del menú (los videos cortos de las tarjetas del home) a partir de una grabación
del juego (ver CLAUDE.md, "Grabar video del juego": cuadros PNG de la pantalla entera, vertical).

    python tools/video/preview_cuadros.py <carpeta de cuadros> <desde> <hasta> <y0> <carpeta de salida> [fundido] [ancho x alto]

Toma los cuadros de <desde> a <hasta> (posiciones en la lista ordenada por nombre), recorta una franja apaisada de
lado a lado que empieza en <y0> (en px de un cuadro de 960 de alto: se pasa a la medida de la grabación) con la
proporción de la tarjeta, la achica a la medida del video (380 x 304) y funde el final con el principio (<fundido>
cuadros, 8 si no se dice; 0 = sin fundir, para un tramo que ya es un ciclo) para que el video se repita sin salto.
Después: tools/video/armar_ogv.py (Blender) arma el .ogv.
"""
import sys
from pathlib import Path

from PIL import Image

src, desde, hasta, y0, out = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), Path(sys.argv[5])
k = int(sys.argv[6]) if len(sys.argv) > 6 else 8
tw, th = (int(v) for v in (sys.argv[7] if len(sys.argv) > 7 else "380x304").split("x"))
todos = sorted(src.glob("*.png"))[desde:hasta + 1]
if len(todos) <= 2 * k:
    sys.exit("pocos cuadros: %d" % len(todos))
out.mkdir(parents=True, exist_ok=True)
for viejo in out.glob("p*.png"):
    viejo.unlink()


def cuadro(p):
    im = Image.open(p).convert("RGB")
    w, h = im.size
    alto = round(w * th / tw)
    y = min(max(0, round(y0 * h / 960.0)), h - alto)
    return im.crop((0, y, w, y + alto)).resize((tw, th), Image.LANCZOS)


n = len(todos)
for i in range(n - k):
    im = cuadro(todos[i])
    if i < k:   # el principio, saliendo del final: así la última imagen empalma con la primera
        im = Image.blend(cuadro(todos[n - k + i]), im, (i + 1) / (k + 1.0))
    im.save(out / ("p%04d.png" % i))
print("preview:", src.name, "->", out, n - k, "cuadros de", tw, "x", th)
