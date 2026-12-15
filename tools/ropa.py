"""Ropa de los looks para el Maquillaje (pestaña Ropa).

Los 16 looks de Diseño (art_source/ropa/*.png, Tiny de cuerpo entero con distintas prendas, 2048 px con
transparencia) se llevan al busto 3D del Maquillaje así:

1. Se buscan los dos ojos de la imagen (lo azul del iris) y la figura se alinea con el busto: la misma separación
   entre ojos y el mismo punto medio que tienen en la vista de frente del modelo (1105 x 1384 px, ver
   tools/tiny3d/meshy_busto.py: EYES_SEEN). Todo lo que sigue está en esos px.
2. De la imagen solo se queda la prenda: afuera lo que está fuera de la zona del look (X_LIM e Y_TOP, y las zonas
   que se excluyen), la piel (por color: la paleta se saca de la cara de la misma imagen) y el pelo, que el
   modelo ya tiene (por color, solo en los costados: en el centro del torso no hay pelo y el color de la prenda
   puede parecerse).
3. El borde se suaviza y el color de la prenda se extiende un poco hacia afuera (si no, al estirar la imagen se
   mezclaría con el de la piel o el pelo de al lado).

Sale assets/ropa/<id>.png (RGBA, solo la zona de la prenda), assets/ropa/mini_<id>.png (la tarjeta del menú) y
assets/ropa/looks.json (orden, recorte de cada prenda, color de la tarjeta).

    tools/run_limited.ps1 python tools/ropa.py                    # todos los looks
    tools/run_limited.ps1 python tools/ropa.py casual_c --hoja   # solo esos, y la hoja de control docs/ropa_hoja.jpg
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageMath

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "art_source" / "ropa"
OUT = ROOT / "assets" / "ropa"
SIZE = (1105, 1660)   # ancho de la vista de frente del modelo (que mide 1105 x 1384) y hasta dónde llega la prenda:
                      # el busto sigue hasta la fila 1650 (CUT en tools/tiny3d/meshy_busto.py) y en celulares altos se ve
BOTTOM = SIZE[1]
HAIR_BOTTOM = 1200    # hasta qué fila puede haber pelo en las imágenes
# Fila de la cintura: con un look puesto, la remera blanca de Tiny (arriba) pasa a piel y el short (abajo) queda blanco
# donde la prenda no lo tapa. Un look puede bajarla con "waist" (la sirena: la panza al aire hasta la cola).
WAIST = 1040
MODEL_EYES = ((416.66, 299.92), (564.89, 298.57))    # el centro del iris de cada ojo en esa vista
LUT_ON = [0] * 129 + [255] * 127

# Los looks, en el orden del menú (de todos los días, de fiesta, disfraces y oficios).
# x_lim: de dónde a dónde puede haber prenda (px de la vista de frente); y_top: desde qué fila; core: la franja del
# medio del torso, donde nunca se saca el pelo (el pelo cae a los costados); skin: cuánto cuesta ser piel (más
# alto = se saca más); hair: cuánto cuesta ser pelo (0 = no se saca pelo); cut: polígonos que se excluyen;
# eyes: los ojos a mano si el iris no se encuentra solo; region: la prenda es la unión de esos rectángulos; bottom: la
# prenda termina en esa fila (más abajo hay piernas); fill: polígonos donde la imagen tiene una mano delante de la
# prenda (se rellenan con el color de la prenda de alrededor); hair_bottom / skin_bottom: hasta qué fila se saca pelo
# o piel por color; waist: la fila de la cintura (ver WAIST).
# El pelo de las imágenes por matiz (grados), saturación y brillo (0 a 1): el rubio (de 14 a 36 grados: los dorados
# del collar y los botones son de más de 38), el rosa y el violeta de los looks con otro pelo.
GOLD_HAIR = {"hue": (14, 36), "sat": (0.27, 0.9), "val": (0.5, 1.0)}
DARK_HAIR = {"hue": (0, 24), "sat": (0.5, 1.0), "val": (0.2, 0.62)}      # las sombras del rubio: marrón rojizo
PINK = {"hue": (326, 360), "sat": (0.42, 1.0), "val": (0.45, 1.0)}
DARK_PINK = {"hue": (0, 12), "sat": (0.5, 1.0), "val": (0.15, 0.6)}      # las sombras del pelo rosa: rojo oscuro
DARK_PINK2 = {"hue": (335, 360), "sat": (0.6, 1.0), "val": (0.12, 0.5)}
PURPLE = {"hue": (255, 300), "sat": (0.3, 1.0), "val": (0.15, 1.0)}
# "outer": lo que se saca afuera de la franja del medio del torso; "inner": lo que se saca también adentro, de la altura
# del cuello para arriba (ahí el pelo cae sobre la prenda; más abajo la franja del medio no se toca: el collar, los
# botones y la prenda pueden tener colores de pelo).
BLOND = {"outer": [GOLD_HAIR, DARK_HAIR], "inner": [DARK_HAIR]}
PINK_HAIR = {"outer": [PINK, DARK_PINK, DARK_PINK2], "inner": [PINK, DARK_PINK, DARK_PINK2]}
PURPLE_HAIR = {"outer": [PURPLE], "inner": [PURPLE]}


def look(id: str, **kw) -> dict:
    d = {"id": id, "src": id.upper(), "x_lim": (190, 790), "y_top": 540, "core": (300, 690)}
    d.update(kw)
    return d


LOOKS = [
    # de todos los días
    look("casual", fill=[[(494, 969), (650, 962), (790, 987), (790, 1119), (750, 1125), (650, 1062), (494, 1056)]]),
    look("casual_b"),
    look("casual_c", fill=[[(620, 1050), (705, 1040), (735, 1215), (640, 1215)]]),
    look("lifestyle", skin=0, fill=[[(700, 1150), (762, 1150), (762, 1345), (700, 1345)]]),
    look("adventure", fill=[[(620, 1030), (800, 1025), (800, 1215), (640, 1215)]]),
    look("lucy_teen", skin=350, bottom=1630),
    # de fiesta
    look("fashion", skin=0, region=[(295, 540, 700, 1100), (235, 1100, 780, 1250), (150, 1250, 880, BOTTOM),
                                     (125, 560, 325, 925), (655, 560, 800, 925)]),
    look("fashion_b", skin=0, hair_bottom=1060,
         region=[(265, 545, 705, 1060), (240, 1060, 800, 1200), (262, 1200, 860, BOTTOM)],
         fill=[[(620, 1050), (700, 1045), (748, 1195), (640, 1195)], [(205, 1200), (262, 1200), (262, BOTTOM), (205, BOTTOM)]]),
    look("fashion_color", hair=PINK_HAIR, region=[(290, 600, 705, 1100), (200, 1100, 790, BOTTOM)], bottom=1560,
         fill=[[(530, 965), (705, 960), (705, 1090), (540, 1090)]]),
    look("fashion_galaxy", hair=PINK_HAIR, region=[(290, 545, 705, 1100), (190, 1100, 800, BOTTOM)]),
    look("rock", bottom=1565),
    # disfraces y oficios
    look("bailarina", skin=0, region=[(300, 545, 690, 1100), (190, 1100, 740, BOTTOM)], bottom=1570,
         fill=[[(630, 1320), (740, 1270), (740, 1510), (590, 1510), (585, 1420)]]),
    look("cocinera", skin=0),
    look("doctora_b"),
    look("hada", hair=PINK_HAIR, skin_bottom=1100, region=[(250, 545, 740, 1100), (190, 1100, 800, BOTTOM)]),
    look("sirena", hair=PURPLE_HAIR, eyes=((992.0, 281.0), (1077.0, 282.0)), waist=1270,
         region=[(320, 705, 790, 1010), (200, 1100, 800, BOTTOM)], cut=[[(318, 850), (347, 850), (347, 1012), (318, 1012)]]),
]


# --- Alineación ---------------------------------------------------------------------------------------------------

def find_eyes(img: Image.Image) -> tuple:
    """Centro de los dos ojos (px de la imagen): el iris es lo azul, en la parte de arriba de la figura."""
    alpha = img.split()[3]
    x0, y0, x1, y1 = alpha.getbbox()
    box = (x0, y0, x1, y0 + int((y1 - y0) * 0.2))
    bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
    crop = Image.alpha_composite(bg, img).convert("RGB").crop(box)
    px = crop.load()
    pts = [(x + box[0], y + box[1]) for y in range(crop.height) for x in range(crop.width)
           if _is_iris(px[x, y])]
    if len(pts) < 40:
        raise ValueError("no se encuentran los ojos")
    cut = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2.0
    for _ in range(12):
        left = [p for p in pts if p[0] < cut]
        right = [p for p in pts if p[0] >= cut]
        cl = (sum(p[0] for p in left) / len(left), sum(p[1] for p in left) / len(left))
        cr = (sum(p[0] for p in right) / len(right), sum(p[1] for p in right) / len(right))
        cut = (cl[0] + cr[0]) / 2.0
    return cl, cr


def _is_iris(p) -> bool:
    r, g, b = p
    return b > r + 45 and b > g + 8 and b > 110 and r < 150


def open_arms(img: Image.Image, s: float) -> Image.Image:
    """Los brazos de las imágenes cuelgan casi rectos y los del modelo están abiertos (unos 11 grados): lo de afuera del
    torso se corre hacia afuera, más cuanto más abajo, entre los hombros y los codos (s = cuánto por cada px de
    altura); de ahí a la cintura el corrimiento vuelve a cero, y la pollera o el pantalón quedan como en la imagen.
    El corrimiento es continuo de columna a columna y de tramo a tramo (por franjas con un valor cada una, los
    bordes de la prenda quedaban en dientes de sierra)."""
    w, h = img.size
    rows = [(600, 0.0), (900, 300.0), (1000, 300.0), (1200, 0.0), (h, 0.0)]   # fila -> px de altura que cuentan

    def k(x: float) -> float:   # hacia dónde y cuánto se corre la columna x
        if x < w / 2:
            return s * max(0.0, min(1.0, (330 - x) / 120.0))
        return -s * max(0.0, min(1.0, (x - 660) / 120.0))

    mesh = [((0, 0, w, rows[0][0]), (0, 0, 0, rows[0][0], w, rows[0][0], w, 0))]
    for (ya, fa), (yb, fb) in zip(rows, rows[1:]):
        for xa in range(0, w, 20):
            xb = min(xa + 20, w)
            mesh.append(((xa, ya, xb, yb), (xa + k(xa) * fa, ya, xa + k(xa) * fb, yb, xb + k(xb) * fb, yb,
                                           xb + k(xb) * fa, ya)))
    return img.transform(img.size, Image.MESH, mesh, resample=Image.BICUBIC)


def align(img: Image.Image, eyes: tuple) -> Image.Image:
    """La imagen llevada a la vista de frente del modelo: misma separación entre ojos y mismo punto medio."""
    (lx, ly), (rx, ry) = eyes
    d_img = ((rx - lx) ** 2 + (ry - ly) ** 2) ** 0.5
    d_mod = ((MODEL_EYES[1][0] - MODEL_EYES[0][0]) ** 2 + (MODEL_EYES[1][1] - MODEL_EYES[0][1]) ** 2) ** 0.5
    s = d_mod / d_img
    if not 1.0 <= s <= 3.0:   # (un solo ojo a la vista partido en dos "ojos" da una escala disparatada)
        raise ValueError(f"los ojos no se encontraron bien (escala {s:.2f}): pasarlos a mano con eyes=")
    xm, ym = (lx + rx) / 2.0, (ly + ry) / 2.0
    cx = (MODEL_EYES[0][0] + MODEL_EYES[1][0]) / 2.0
    cy = (MODEL_EYES[0][1] + MODEL_EYES[1][1]) / 2.0
    return img.transform(SIZE, Image.AFFINE, (1 / s, 0, xm - cx / s, 0, 1 / s, ym - cy / s), resample=Image.BICUBIC)


# --- Colores -----------------------------------------------------------------------------------------------------

def palette(rgb: Image.Image, alpha: Image.Image, box: tuple, k: int) -> list:
    """Los k colores dominantes de los pixeles opacos de la caja."""
    crop, a = rgb.crop(box), alpha.crop(box)
    q = crop.quantize(colors=k, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[:3 * k]
    count = {}
    qp, ap = q.load(), a.load()
    for y in range(crop.height):
        for x in range(crop.width):
            if ap[x, y] > 200:
                count[qp[x, y]] = count.get(qp[x, y], 0) + 1
    total = sum(count.values()) or 1
    return [tuple(pal[3 * i:3 * i + 3]) for i in count if count[i] / total > 0.04]


def distance(rgb: Image.Image, colors: list) -> Image.Image:
    """Distancia (al cuadrado, con pesos) de cada pixel al color más cercano de la lista."""
    r, g, b = [ch.convert("F") for ch in rgb.split()]
    out = None
    for cr, cg, cb in colors:
        d = ImageMath.unsafe_eval("((a-%d)*(a-%d))*2 + ((b-%d)*(b-%d))*4 + ((c-%d)*(c-%d))*3"
                                  % (cr, cr, cg, cg, cb, cb), a=r, b=g, c=b)
        out = d if out is None else ImageMath.unsafe_eval("min(a,b)", a=out, b=d)
    return out


def below(dist: Image.Image, limit: float) -> Image.Image:
    return ImageMath.unsafe_eval("convert((a<%d)*255,'L')" % limit, a=dist)


def eye_geometry() -> tuple:
    cx = (MODEL_EYES[0][0] + MODEL_EYES[1][0]) / 2.0
    cy = (MODEL_EYES[0][1] + MODEL_EYES[1][1]) / 2.0
    return cx, cy, MODEL_EYES[1][0] - MODEL_EYES[0][0]


def skin_colors(rgb, alpha) -> list:
    cx, cy, d = eye_geometry()
    boxes = [(cx - 0.45 * d, cy + 0.15 * d, cx + 0.45 * d, cy + 0.55 * d),   # nariz y mejillas del medio
             (cx - 0.3 * d, cy - 0.75 * d, cx + 0.3 * d, cy - 0.35 * d),     # frente
             (cx - 0.4 * d, cy + 1.15 * d, cx + 0.4 * d, cy + 1.4 * d)]      # mentón y cuello
    return [c for b in boxes for c in palette(rgb, alpha, tuple(int(v) for v in b), 3)]


def hair_mask(rgb: Image.Image, rule: dict) -> Image.Image:
    """255 donde el color es pelo, según la regla (matiz, saturación y brillo)."""
    h, s, v = rgb.convert("HSV").split()
    lo, hi = rule["hue"]
    hl, hh = round(lo * 255 / 360), round(hi * 255 / 360)
    lut = [255 if hl <= i <= hh else 0 for i in range(256)]
    m = h.point(lut)
    for ch, (a, b) in ((s, rule["sat"]), (v, rule["val"])):
        m = ImageChops.multiply(m, ch.point([255 if a * 255 <= i <= b * 255 else 0 for i in range(256)]))
    return m


# --- La prenda ----------------------------------------------------------------------------------------------------

def garment(look: dict) -> tuple:
    """(RGBA de la prenda en la vista de frente, imagen alineada)."""
    img = Image.open(SRC / (look["src"] + ".png")).convert("RGBA")
    aligned = align(img, look.get("eyes") or find_eyes(img))
    if look.get("shear", 0.12):
        aligned = open_arms(aligned, look.get("shear", 0.12))
    rgb, alpha = aligned.convert("RGB"), aligned.split()[3]
    # lo que no es piel
    keep = alpha.point(LUT_ON)
    if look.get("skin", 900):
        skin = below(distance(rgb, skin_colors(rgb, alpha)), look.get("skin", 900)).filter(ImageFilter.MedianFilter(5))
        if look.get("skin_bottom"):   # más abajo de esa fila no se saca piel (una pollera rosa clara se agujereaba)
            ImageDraw.Draw(skin).rectangle((0, look["skin_bottom"], SIZE[0], SIZE[1]), fill=0)
        keep = ImageChops.multiply(ImageChops.invert(skin).point(LUT_ON), keep)
    # ni pelo: afuera de la franja del medio, y cerca del cuello (donde el pelo cae sobre la prenda) también adentro
    rules = look.get("hair", BLOND)
    if rules:
        def union(rs):
            m = Image.new("L", SIZE, 0)
            for r in rs:
                m = ImageChops.lighter(m, hair_mask(rgb, r))
            return m.filter(ImageFilter.MedianFilter(3))
        c0, c1 = look["core"]
        outside = Image.new("L", SIZE, 255)
        ImageDraw.Draw(outside).rectangle((c0, 0, c1, SIZE[1]), fill=0)
        above = Image.new("L", SIZE, 0)     # la franja del medio, de la altura del cuello para arriba
        ImageDraw.Draw(above).rectangle((c0, 0, c1, look.get("neck", 650)), fill=255)
        hair = ImageChops.lighter(ImageChops.multiply(union(rules["outer"]), outside),
                                  ImageChops.multiply(union(rules["inner"]), above))
        hair = hair.filter(ImageFilter.MaxFilter(5))   # un poco más grande (los bordes del pelo son mezcla)
        # de la cadera para abajo no hay pelo en ninguna imagen (y una pollera rosa o con flores doradas se agujereaba)
        ImageDraw.Draw(hair).rectangle((0, look.get("hair_bottom", HAIR_BOTTOM), SIZE[0], SIZE[1]), fill=0)
        keep = ImageChops.multiply(keep, ImageChops.invert(hair).point(LUT_ON))
    # la zona del look
    zone = Image.new("L", SIZE, 0)
    if look.get("region"):   # la prenda es la unión de estos rectángulos (x0, y0, x1, y1)
        for r in look["region"]:
            ImageDraw.Draw(zone).rectangle(r, fill=255)
    else:
        ImageDraw.Draw(zone).rectangle((look["x_lim"][0], look["y_top"], look["x_lim"][1], SIZE[1]), fill=255)
    if look.get("bottom"):   # la prenda termina en esa fila (más abajo, en la imagen hay piernas)
        ImageDraw.Draw(zone).rectangle((0, look["bottom"], SIZE[0], SIZE[1]), fill=0)
    for poly in look.get("cut", []):
        ImageDraw.Draw(zone).polygon([tuple(p) for p in poly], fill=0)
    keep = ImageChops.multiply(keep, zone)
    # sin hilachas sueltas (afuera de la franja del medio)
    keep = keep.filter(ImageFilter.MedianFilter(5))
    # "fill": zonas donde la imagen tiene otra cosa delante de la prenda (una mano en la cintura): son prenda igual,
    # con el color de la prenda de alrededor
    patch = Image.new("L", SIZE, 0)
    for poly in look.get("fill", []):
        ImageDraw.Draw(patch).polygon([tuple(p) for p in poly], fill=255)
    if look.get("fill"):
        # el parche se agranda sobre la piel que quede pegada a él (el borde de la mano que el polígono no agarró:
        # dejaba una marquita color piel al lado del parche)
        near = patch
        for _ in range(5):
            near = near.filter(ImageFilter.MaxFilter(5))
        skin_near = below(distance(rgb, skin_colors(rgb, alpha)), 900).filter(ImageFilter.MedianFilter(5))
        patch = ImageChops.lighter(patch, ImageChops.multiply(ImageChops.multiply(near, skin_near), zone))
    sure = ImageChops.multiply(keep, ImageChops.invert(patch))   # lo que seguro es prenda (de ahí sale el color)
    keep = ImageChops.lighter(keep, patch)
    soft = keep.filter(ImageFilter.GaussianBlur(1.1)).point(lambda v: max(0, min(255, int((v - 70) * 255 / 120))))
    # el color de la prenda se extiende hacia afuera (los bordes del recorte traen piel y pelo) y hacia los parches
    rgb_out = spread(rgb, sure.filter(ImageFilter.MinFilter(3)), 8, patch if look.get("fill") else None)
    if look.get("fill"):   # el parche, un poco desenfocado: el color extendido queda a rayas
        blur = rgb_out.filter(ImageFilter.GaussianBlur(6))
        rgb_out = Image.composite(blur, rgb_out, patch.filter(ImageFilter.GaussianBlur(3)))
    out = rgb_out.convert("RGBA")
    out.putalpha(soft)
    return out, aligned


def spread(rgb: Image.Image, mask: Image.Image, reach: int, cover: Image.Image | None = None) -> Image.Image:
    """El color de los pixeles de la máscara llevado hacia afuera, hasta `reach` px; con `cover`, sigue hasta cubrir
    esa zona entera (un parche grande, o uno que da al borde de la prenda, quedaba con el medio sin rellenar)."""
    img, cov = rgb.copy(), mask.point(LUT_ON)
    dirs = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)]
    done, extra = 0, 0
    while done < reach or (cover is not None and done < 600 and extra < 18):
        # (con el parche ya cubierto sigue 18 vueltas más: el desenfoque del parche toma color de un poco más afuera)
        covered = cover is not None and ImageChops.multiply(cover, ImageChops.invert(cov)).getbbox() is None
        if covered and done >= reach:
            extra += 1
        src, grown = img.copy(), cov
        for dx, dy in dirs:
            near = ImageChops.offset(cov, dx, dy)
            new = ImageChops.subtract(near, grown)
            if new.getbbox() is not None:
                img.paste(ImageChops.offset(src, dx, dy), mask=new)
            grown = ImageChops.lighter(grown, near)
        cov = grown
        done += 1
    return img


def mini(rgba: Image.Image, size=(344, 430)) -> Image.Image:
    """La prenda entera, de costado a costado, para la tarjeta del menú (transparente alrededor)."""
    box = rgba.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox()
    crop = rgba.crop(box)
    k = min(size[0] / crop.width, size[1] / crop.height)
    crop = crop.resize((max(1, round(crop.width * k)), max(1, round(crop.height * k))), Image.LANCZOS)
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    out.paste(crop, ((size[0] - crop.width) // 2, 0))
    return out


def mean_color(rgba: Image.Image) -> str:
    """El color de la prenda (promedio de lo opaco), para teñir la tarjeta."""
    small = rgba.resize((64, 90), Image.BILINEAR)
    flat = small.get_flattened_data() if hasattr(small, "get_flattened_data") else small.getdata()
    px = [p for p in flat if p[3] > 200]
    if not px:
        return "e9dcff"
    r, g, b = (sum(p[i] for p in px) // len(px) for i in range(3))
    return "%02x%02x%02x" % (r, g, b)


def sheet(ids: list, path: Path) -> None:
    """Hoja de control: cada prenda sola, en su lugar de la vista de frente (la raya roja es la fila 1384)."""
    info = json.loads((OUT / "looks.json").read_text(encoding="utf-8"))["looks"]
    tiles = []
    for i in ids:
        if i not in info:
            print("hoja de control: no está el look", i)
            continue
        x0, y0, _w, _h = info[i]["rect"]
        bg = Image.new("RGBA", SIZE, (70, 70, 95, 255))
        bg.alpha_composite(Image.open(OUT / (i + ".png")).convert("RGBA"), (x0, y0))
        tile = bg.crop((120, 500, 990, SIZE[1])).convert("RGB")
        draw = ImageDraw.Draw(tile)
        draw.line([(0, 1384 - 500), (tile.width, 1384 - 500)], fill=(255, 0, 0), width=2)
        draw.text((10, 10), i, fill=(255, 255, 255))
        tiles.append(tile.resize((tile.width // 2, tile.height // 2), Image.LANCZOS))
    if not tiles:
        return
    cols = min(8, len(tiles))
    rows = (len(tiles) + cols - 1) // cols
    w, h = tiles[0].size
    out = Image.new("RGB", (cols * (w + 8) - 8, rows * (h + 8) - 8), "white")
    for n, tile in enumerate(tiles):
        out.paste(tile, ((n % cols) * (w + 8), (n // cols) * (h + 8)))
    out.save(path, quality=88)
    print("hoja de control:", path)


def main(wanted: set | None = None) -> list:
    """Genera los looks pedidos (o todos). Devuelve los que fallaron: un look que falla se informa y queda como
    estaba, sin cortar los demás, y looks.json se escribe siempre (si no, los PNG nuevos quedaban con el recorte viejo)."""
    wanted = wanted or set()
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "looks.json"
    old = json.loads(path.read_text(encoding="utf-8")).get("looks", {}) if path.exists() else {}
    failed = []
    try:
        for look in LOOKS:
            if wanted and look["id"] not in wanted:
                continue
            try:
                rgba, _aligned = garment(look)
            except (OSError, ValueError, StopIteration) as err:
                failed.append(look["id"])
                print(f"{look['id']}: NO SE PUDO ({err})")
                continue
            box = rgba.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox() or (0, 0, 1, 1)
            x0, y0, x1, y1 = box
            x0, y0, x1, y1 = max(0, x0 - 4), max(0, y0 - 4), min(SIZE[0], x1 + 4), min(SIZE[1], y1 + 4)
            piece = rgba.crop((x0, y0, x1, y1))
            piece.save(OUT / (look["id"] + ".png"), optimize=True)
            mini(piece).save(OUT / ("mini_" + look["id"] + ".png"), optimize=True)
            old[look["id"]] = {"rect": [x0, y0, x1 - x0, y1 - y0], "color": mean_color(piece),
                               "cintura": look.get("waist", WAIST)}
            print(f"{look['id']}: {x1 - x0} x {y1 - y0} px, color {old[look['id']]['color']}")
    finally:
        order = [look["id"] for look in LOOKS if look["id"] in old]
        path.write_text(json.dumps({"orden": order, "looks": {k: old[k] for k in order}}, indent=1), encoding="utf-8")
    if failed:
        print("Looks que fallaron (quedan como estaban):", ", ".join(failed))
    return failed


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    wrong = main(set(args))
    # las imágenes se importan en Godot con pérdida, como las cartas del memotest (build_assets.py lo hace igual)
    import build_assets
    build_assets.lossy_imports(OUT, build_assets.ROPA_QUALITY)
    if "--hoja" in sys.argv:
        (ROOT / "docs").mkdir(exist_ok=True)
        sheet(args or [look["id"] for look in LOOKS], ROOT / "docs" / "ropa_hoja.jpg")
    sys.exit(1 if wrong else 0)   # (los demás looks se generan igual, pero la corrida termina con error)
