"""Recorta las vistas de cuerpo entero de la ficha técnica de Tiny para generar el modelo 3D.

Uso:  python tools/tiny_views.py      (después de build_assets.py --sync)
Salida: art_source/tiny3d/<vista>.png, cuadradas, fondo blanco y sin las líneas guía de la ficha.
"""
from pathlib import Path

from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent.parent
FICHA = ROOT / "art_source" / "diseno" / "RECURSOS WEB" / "FICHA_TÉCNICA_TINY_B.jpg"
OUT = ROOT / "art_source" / "tiny3d"
# Columnas de la fila de abajo (cuerpo entero), en coordenadas de la ficha a 2000 px de ancho.
K = 3.7
ROW = (553, 1043)
VIEWS = {"frente": (40, 342), "tres_cuartos_der": (346, 660), "perfil_der": (664, 964),
         "tres_cuartos_izq": (968, 1300), "perfil_izq": (1304, 1602)}


def is_line(p) -> bool:
    r, g, b = p
    return r - g > 12 and abs(g - b) < 40 and r < 248


def white(p) -> bool:
    return min(p) > 232


def clean(im: Image.Image) -> Image.Image:
    """Borra las líneas guía: solo van sobre el fondo, así que arriba y abajo tienen blanco."""
    w, h = im.size
    px = im.load()
    rows = set()
    for y in range(h):
        run = best = 0
        for x in range(w):
            run = run + 1 if is_line(px[x, y]) else 0
            best = max(best, run)
        if best >= 40:
            rows.update(range(y - 3, y + 4))
    src = im.copy().load()
    for y in (r for r in rows if 7 <= r < h - 7):
        for x in range(w):
            if not white(src[x, y]) and white(src[x, y - 7]) and white(src[x, y + 7]):
                px[x, y] = (255, 255, 255)
    return im


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    ficha = Image.open(FICHA).convert("RGB")
    for name, (x0, x1) in VIEWS.items():
        view = clean(ficha.crop((int(x0 * K) + 6, int(ROW[0] * K), int(x1 * K) - 6, int(ROW[1] * K))))
        side = int(view.height * 1.06)
        square = Image.new("RGB", (side, side), (255, 255, 255))
        square.paste(view, ((side - view.width) // 2, (side - view.height) // 2))
        square.save(OUT / f"{name}.png")
        print(name, square.size)


if __name__ == "__main__":
    main()
