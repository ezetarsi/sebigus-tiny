"""Separa el diseño del home de Diseño (PAGINA INICIO.jpg) en capas para animarlas en el juego.

Uso:  python tools/home_layers.py      (también lo llama build_assets.py)
Entrada: art_source/diseno/RECURSOS WEB/PAGINA INICIO.jpg (1912×4012)
Salida:  assets/home/*.png|jpg y assets/home/home.json (dónde va cada capa, en px del diseño original)

Cómo se recorta cada parte (sin IA): se estima el fondo que hay detrás (relleno "push-pull" desde lo
que rodea a la parte) y la transparencia sale de cuánto se diferencia la imagen de ese fondo; lo de
adentro de cada contorno queda opaco. Los íconos de las miniaturas se separan igual, pero contra el
fondo de su propia miniatura (así el ícono se mueve solo y la miniatura por su lado).
"""
import json
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

import build_assets as B

SRC = B.SRC / "diseno" / "RECURSOS WEB" / "PAGINA INICIO.jpg"
OUT = B.OUT / "home"
K_FONDO = 0.6     # escala de exportación del fondo y la plataforma
K_CAPAS = 0.75    # de las partes (nítidas también en pantallas de 1440 px)

# Borde de arriba de la plataforma blanca (curva): y = PLAT_Y + PLAT_C·(x − 956)².
PLAT_Y, PLAT_C = 2364, 1.2145e-4
# Partes: nombre -> (zona generosa alrededor, forma) en px del diseño. Forma: "rect", "elipse" o
# una lista de puntos (polígono).
PARTS = {
    "boton_casa": ((95, 85, 385, 370), "elipse"),
    "boton_ajustes": ((1525, 88, 1815, 375), "elipse"),
    "logo": ((395, 325, 1525, 1180), "rect"),
    "lema": ((360, 1195, 1555, 1385), "rect"),
    "corazon": ((215, 1560, 485, 1815), "rect"),
    "rayitos_izq": ((375, 1845, 565, 2010), "rect"),
    "rayitos_der": ((1415, 1590, 1670, 1805), "rect"),
    "tiny": ((480, 1400, 1700, 2420), [(700, 1440), (960, 1400), (1230, 1450), (1420, 1620), (1520, 1840),
                                       (1640, 1960), (1700, 2120), (1700, 2420), (480, 2420), (500, 2150),
                                       (560, 1950), (600, 1700), (620, 1560)]),
}
# Miniaturas: nombre -> (caja de la miniatura, caja del ícono adentro)
TILES = {
    "memotest": ((175, 2570, 935, 3190), (255, 2630, 815, 3125)),
    "puzzle": ((980, 2570, 1740, 3190), (1085, 2620, 1630, 3140)),
    "makeup": ((175, 3220, 935, 3840), (240, 3270, 865, 3760)),
    "runner": ((980, 3220, 1740, 3840), (1075, 3275, 1645, 3760)),
}
# Íconos de los botones redondos: (centro, radio del ícono)
BUTTON_ICONS = {"boton_casa": ((238, 226), 78), "boton_ajustes": ((1669, 231), 80)}
# Destellos grandes del fondo (titilan en el juego): centro y tamaño, en px del diseño.
TWINKLES = [(1840, 678, 70), (1511, 444, 30), (178, 567, 30), (480, 265, 60), (133, 1102, 26),
            (1733, 2179, 36), (1590, 3880, 70), (60, 2000, 40), (1870, 1990, 34), (300, 3930, 40)]


def plat_y(x: float) -> float:
    return PLAT_Y + PLAT_C * (x - 956) ** 2


def shape_mask(size, box, shape) -> Image.Image:
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    if shape == "rect":
        d.rectangle(box, fill=255)
    elif shape == "elipse":
        d.ellipse(box, fill=255)
    else:
        d.polygon(shape, fill=255)
    return m


def channel_max(img: Image.Image) -> Image.Image:
    r, g, b = img.split()
    return ImageChops.lighter(ImageChops.lighter(r, g), b)


def matte(img: Image.Image, bg: Image.Image, region: Image.Image, t0=9, t1=32, solid=24) -> Image.Image:
    """Transparencia de lo que se diferencia del fondo estimado, dentro de la zona; lo encerrado por el
    contorno queda opaco (aunque se parezca al fondo, como el saquito lila de Tiny)."""
    diff = channel_max(ImageChops.difference(img, bg))
    soft = diff.point(lambda v: 0 if v <= t0 else 255 if v >= t1 else (v - t0) * 255 // (t1 - t0))
    hard = ImageChops.multiply(diff.point(lambda v: 255 if v > solid else 0), region)
    hard = hard.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    w, h = hard.size
    pad = Image.new("L", (w + 2, h + 2), 255)
    pad.paste(ImageChops.invert(hard), (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 128)
    inside = pad.crop((1, 1, w + 1, h + 1)).point(lambda v: 255 if v == 255 else 0)
    alpha = ImageChops.lighter(soft, ImageChops.lighter(hard, inside))
    return ImageChops.multiply(alpha, region).filter(ImageFilter.GaussianBlur(0.7))


def save_layer(img: Image.Image, alpha: Image.Image, name: str, box, k=K_CAPAS, pad=4) -> dict:
    """Recorta la capa a lo que tiene algo (con un margen de `pad` px, transparente) y la guarda
    achicada; devuelve su lugar en px del diseño."""
    rgba = img.copy()
    rgba.putalpha(alpha)
    bb = alpha.point(lambda v: 255 if v > 6 else 0).getbbox() or (0, 0, *alpha.size)
    x0, y0, x1, y1 = bb[0] - pad, bb[1] - pad, bb[2] + pad, bb[3] + pad
    part = rgba.crop((x0, y0, x1, y1))  # afuera de la imagen queda transparente
    part = part.resize((max(1, round(part.width * k)), max(1, round(part.height * k))), Image.LANCZOS)
    part.save(OUT / f"{name}.png", optimize=True)
    return {"x": box[0] + x0, "y": box[1] + y0, "w": x1 - x0, "h": y1 - y0}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    img = Image.open(SRC).convert("RGB")
    W, H = img.size
    layout = {"ancho": W, "alto": H, "plataforma_y": PLAT_Y, "plataforma_c": PLAT_C, "capas": {},
              "miniaturas": {}, "destellos": TWINKLES}

    # Fondo estimado detrás de todas las partes (y de las miniaturas, sobre la plataforma).
    holes = Image.new("L", img.size, 0)
    for box, shape in PARTS.values():
        holes = ImageChops.lighter(holes, shape_mask(img.size, box, shape))
    for (x0, y0, x1, y1), _ in TILES.values():  # con su sombra (el juego les pone una propia)
        ImageDraw.Draw(holes).rounded_rectangle((x0 - 15, y0 - 15, x1 + 45, y1 + 60), radius=150, fill=255)
    keep = ImageChops.invert(holes.filter(ImageFilter.MaxFilter(9)))
    bg = B.fill_holes(img, keep).filter(ImageFilter.GaussianBlur(2))
    bg = Image.composite(img, bg, keep)

    # Partes de arriba (contra el fondo estimado). Tiny se corta en el borde de la plataforma.
    plat = Image.new("L", img.size, 0)
    ImageDraw.Draw(plat).polygon([(x, plat_y(x) - 1) for x in range(0, W + 1, 8)] + [(W, H), (0, H)], fill=255)
    for name, (box, shape) in PARTS.items():
        x0, y0, x1, y1 = box
        region = shape_mask(img.size, box, shape)
        if name == "tiny":
            region = ImageChops.subtract(region, plat)
        a = matte(img.crop(box), bg.crop(box), region.crop(box))
        if name in BUTTON_ICONS:
            # El botón y su ícono, por separado: el ícono (blanco) contra el color del botón.
            (cx, cy), r = BUTTON_ICONS[name]
            icon_region = Image.new("L", (x1 - x0, y1 - y0), 0)
            ImageDraw.Draw(icon_region).ellipse((cx - x0 - r, cy - y0 - r, cx - x0 + r, cy - y0 + r), fill=255)
            part = img.crop(box)
            base = B.fill_holes(part, ImageChops.invert(icon_region.filter(ImageFilter.MaxFilter(7))))
            base = base.filter(ImageFilter.GaussianBlur(3))
            base = Image.composite(base, part, icon_region.filter(ImageFilter.MaxFilter(7)))
            ia = matte(part, base, icon_region, t0=14, t1=40, solid=36)
            layout["capas"][name] = save_layer(base, a, name, box)
            layout["capas"][name + "_icono"] = save_layer(part, ia, name + "_icono", box)
        else:
            layout["capas"][name] = save_layer(img.crop(box), a, name, box, pad=40 if name == "lema" else 4)

    # Miniaturas: la base (con el ícono borrado) y el ícono, contra la base.
    for name, (tbox, ibox) in TILES.items():
        x0, y0, x1, y1 = tbox
        region = Image.new("L", (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(region).rounded_rectangle((4, 4, x1 - x0 - 4, y1 - y0 - 4), radius=130, fill=255)
        part = img.crop(tbox)
        a = matte(part, bg.crop(tbox), region)
        icon_region = Image.new("L", part.size, 0)
        ImageDraw.Draw(icon_region).rounded_rectangle((ibox[0] - x0, ibox[1] - y0, ibox[2] - x0, ibox[3] - y0),
                                                      radius=170, fill=255)  # sin la esquina con brillo
        grown = icon_region.filter(ImageFilter.MaxFilter(9))
        base = B.fill_holes(part, ImageChops.multiply(ImageChops.invert(grown), a.point(lambda v: 255 if v > 250 else 0)))
        base = Image.composite(base.filter(ImageFilter.GaussianBlur(4)), part, grown)
        ia = matte(part, base, icon_region, t0=24, t1=52, solid=44)  # el brillo de la miniatura no es ícono
        layout["miniaturas"][name] = {"base": save_layer(base, a, f"mini_{name}", tbox),
                                      "icono": save_layer(part, ia, f"mini_{name}_icono", tbox)}

    # Plataforma: lo que está debajo de la curva, sin miniaturas (se estira a lo ancho si hace falta).
    plat_box = (0, PLAT_Y - 8, W, H)
    pa = plat.crop(plat_box).filter(ImageFilter.GaussianBlur(1.2))
    layout["plataforma"] = save_layer(bg.crop(plat_box), pa, "plataforma", plat_box, K_FONDO)

    # Fondo: sin partes; debajo de la plataforma se sigue el degradé de arriba (lo tapa la plataforma).
    keep_top = ImageChops.multiply(keep, ImageChops.invert(plat.filter(ImageFilter.MaxFilter(5))))
    fondo = B.fill_holes(img, keep_top).filter(ImageFilter.GaussianBlur(3))
    fondo = Image.composite(bg, fondo, keep_top)
    fondo.resize((round(W * K_FONDO), round(H * K_FONDO)), Image.LANCZOS).save(OUT / "fondo.jpg", quality=90)
    (OUT / "home.json").write_text(json.dumps(layout, indent=1), encoding="utf-8")
    styles()
    print("home:", ", ".join(sorted(layout["capas"])), "+", len(TILES), "miniaturas")


def recolor(img: Image.Image, hue: float, sat=1.0, val=1.0) -> Image.Image:
    """Mismo dibujo (brillos, borde) con otro tono: cambia el matiz y ajusta saturación y brillo."""
    alpha = img.getchannel("A")
    h, s, v = img.convert("RGB").convert("HSV").split()
    h = Image.new("L", img.size, int(hue * 255) % 256)
    s = s.point(lambda x: min(255, int(x * sat)))
    v = v.point(lambda x: min(255, int(x * val)))
    out = Image.merge("HSV", (h, s, v)).convert("RGB")
    out.putalpha(alpha)
    return out


def styles() -> None:
    """Estilo del home para las otras pantallas (UI.gd): botones redondos brillosos (boton_<color>.png)
    y paneles con forma de miniatura para los botones con texto (panel_<color>.png, se estiran como
    9-patch con PANEL_MARGIN de esquina)."""
    violet = Image.open(OUT / "boton_casa.png").convert("RGBA")
    pink = Image.open(OUT / "boton_ajustes.png").convert("RGBA")
    rounds = {"rosa": pink, "violeta": violet, "turquesa": recolor(violet, 0.48, 0.9, 1.05),
              "lila": recolor(violet, 0.76, 0.6, 1.08), "amarillo": recolor(pink, 0.12, 1.1, 1.05),
              "verde": recolor(violet, 0.38, 0.85, 1.02)}
    for name, im in rounds.items():
        im.save(OUT / f"boton_{name}.png", optimize=True)
    tiles = {n: Image.open(OUT / f"mini_{t}.png").convert("RGBA")
             for n, t in (("rosa", "memotest"), ("turquesa", "puzzle"), ("violeta", "makeup"), ("lila", "runner"))}
    tiles["amarillo"] = recolor(tiles["rosa"], 0.13, 1.0, 1.06)
    tiles["verde"] = recolor(tiles["turquesa"], 0.38, 0.9, 1.0)
    for name, im in tiles.items():
        im.resize((300, round(im.height * 300 / im.width)), Image.LANCZOS).save(OUT / f"panel_{name}.png", optimize=True)


if __name__ == "__main__":
    main()
