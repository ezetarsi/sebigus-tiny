"""Recorta las vistas de busto (fila de arriba) de la ficha técnica y les saca la silueta.

Uso:  python tools/tiny3d/busto_vistas.py
Salida en art_source/tiny3d/busto/: <vista>.png (color, sin líneas guía) y silueta_<vista>.png.
Todas las vistas tienen el mismo alto y las mismas filas de la ficha, así quedan alineadas en altura.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from build_assets import fill_holes  # noqa: E402
from tiny_views import FICHA, K, VIEWS, clean  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "art_source" / "tiny3d" / "busto"
ROW = (131, 505)  # fila de arriba (busto), en coordenadas de la ficha a 2000 px


def silhouette(im: Image.Image) -> Image.Image:
    """Blanco = Tiny, negro = fondo. El fondo de la ficha es blanco puro (255); la ropa blanca
    nunca llega a 255 salvo en algún brillo, que se tapa cerrando la máscara."""
    r, g, b = im.split()
    low = ImageChops.darker(ImageChops.darker(r, g), b)       # canal mínimo
    mask = low.point(lambda v: 255 if v < 254 else 0)
    mask = mask.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))  # tapa brillos
    mask = mask.filter(ImageFilter.MinFilter(7)).filter(ImageFilter.MaxFilter(7))  # saca restos de líneas
    # Rellenar huecos: lo que no se alcanza desde el borde por el fondo es figura.
    w, h = mask.size
    filled = mask.copy()
    for x in range(0, w, 4):
        for y in (0, h - 1):
            if filled.getpixel((x, y)) == 0:
                ImageDraw.floodfill(filled, (x, y), 128)
    for y in range(0, h, 4):
        for x in (0, w - 1):
            if filled.getpixel((x, y)) == 0:
                ImageDraw.floodfill(filled, (x, y), 128)
    sil = filled.point(lambda v: 0 if v == 128 else 255)
    # Donde las líneas guía tocaban la figura quedan muescas de pocas filas: se tapan con un
    # cierre vertical (agrandar y achicar solo hacia arriba y abajo).
    k = 7
    grown = sil
    for dy in range(-k, k + 1):
        grown = ImageChops.lighter(grown, ImageChops.offset(sil, 0, dy))
    closed = grown
    for dy in range(-k, k + 1):
        closed = ImageChops.darker(closed, ImageChops.offset(grown, 0, dy))
    sil = ImageChops.lighter(sil, closed)
    # Contorno suave: sin escalones de pocas filas, que en 3D se ven como rayas horizontales.
    return sil.filter(ImageFilter.GaussianBlur(6)).point(lambda v: 255 if v >= 128 else 0)


def bleed(im: Image.Image, mask: Image.Image) -> Image.Image:
    """Extiende los colores de la figura sobre el fondo, para que al proyectar los bordes del
    modelo nunca tomen blanco: relleno suave desde alrededor (sin rayas), quitando antes el
    borde de la figura, que suele tener halo blanco."""
    return fill_holes(im, mask.filter(ImageFilter.MinFilter(7)))


def eyes(im: Image.Image) -> list:
    """Centro de cada iris (celeste) visible: dos de frente y en 3/4, uno de perfil."""
    px = im.load()
    pts = [(x, y) for y in range(120, 480, 2) for x in range(0, im.width, 2)
           if px[x, y][2] > px[x, y][0] + 45 and px[x, y][2] > 140 and px[x, y][1] > px[x, y][0] + 10]
    xs = sorted(p[0] for p in pts)
    gap, i = max((xs[i + 1] - xs[i], i) for i in range(len(xs) - 1))
    groups = [[p for p in pts if p[0] <= xs[i]], [p for p in pts if p[0] > xs[i]]] if gap > 15 else [pts]
    return [[sum(p[0] for p in g) / len(g), sum(p[1] for p in g) / len(g)] for g in groups]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    ficha = Image.open(FICHA).convert("RGB")
    info = {}
    for name, (x0, x1) in VIEWS.items():
        view = clean(ficha.crop((int(x0 * K) + 6, int(ROW[0] * K), int(x1 * K) - 6, int(ROW[1] * K))))
        view.save(OUT / f"{name}.png")
        sil = silhouette(view)
        sil.save(OUT / f"silueta_{name}.png")
        bleed(view, sil).save(OUT / f"textura_{name}.png")
        info[name] = {"ojos": eyes(view)}
        print(name, view.size, info[name])
    (OUT / "vistas.json").write_text(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
