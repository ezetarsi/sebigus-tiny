"""Dónde va cada prenda sobre el cuerpo de Tiny, sacado de la imagen "vestida" (meshy_ropa.py vestir): la alinea con la
vista de referencia (art_source/ropa3d/tiny_frente.png: misma Tiny, misma pose) por la cabeza, separa la prenda por
color y pasa su contorno a metros con cuerpo.json. Sale <look>/caja.json (arriba, abajo y ancho de la prenda en el
espacio del modelo, y su ancho por fila) y <look>/caja.png (la prenda marcada sobre la imagen, para controlar).
    python tools/tiny3d/ropa_caja.py <look>
"""
import colorsys
import json
import sys
from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parents[2] / "art_source" / "ropa3d"
# por look: el tono de la prenda (grados, desde-hasta), saturación mínima y, si hace falta, hasta dónde se busca
# (fracción del alto de la figura, desde arriba: debajo de eso ya son medias o zapatos del mismo color). Para un
# conjunto de varios colores, "tonos" (varias franjas); "desde" (dónde se empieza a buscar: más arriba está la cara) y
# "pose" ("A" o "T": la imagen se dibujó sobre la Tiny en esa pose, tiny_frente_A.png y cuerpo_A.json)
LOOKS = {
    "galaxia": {"tono": (225, 338), "sat": 0.10, "hasta": 0.80},
    "bailarina": {"tono": (331, 347.5), "sat": 0.14, "hasta": 0.60},
    "color": {"tono": (170, 335), "sat": 0.07, "hasta": 0.72},     # tornasolado: del celeste al rosa, pasando por el lila
    # amarillo de la remera, menta del chaleco y lila del jogger y la riñonera (el pelo rubio, más anaranjado, no entra)
    "adventure": {"tonos": [(48, 72), (125, 195), (235, 300)], "sat": 0.12, "desde": 0.13, "hasta": 0.955, "pose": "A"},
    # las rayas del suéter (amarillo, menta, celeste, lila, rosa) y el lila de la pollera; ni la piel ni el pelo entran
    # (un tono puede llevar un tercer número, el brillo mínimo: el amarillo de la raya es del tono del pelo, más claro)
    "lucy": {"tonos": [(36, 70, 0.9), (140, 300), (310, 350)], "sat": 0.10, "desde": 0.175, "hasta": 0.66, "pose": "T"},
}


def figure(im):
    return im.convert("L").point(lambda v: 255 if v < 244 else 0)


def head(mask, part=0.2):
    """La cabeza: lo que la figura tiene en su parte de arriba (`part` de su alto). En pose T, 0,1: con 0,2 entran
    los brazos, que están a la altura de los hombros, y el "ancho de la cabeza" pasaba a ser el de los brazos."""
    x0, y0, x1, y1 = mask.getbbox()
    b = mask.crop((0, y0, mask.width, y0 + int(part * (y1 - y0)))).getbbox()
    return b[0], b[2], y0, y1


def main():
    look = sys.argv[1]
    cfg, d = LOOKS[look], OUT / look
    suf = "_" + cfg["pose"] if cfg.get("pose") else ""
    ref = json.loads((OUT / f"cuerpo{suf}.json").read_text())
    base = Image.open(OUT / f"tiny_frente{suf}.png")
    if base.mode == "RGBA":     # (sobre blanco, como la ve el modelo de imágenes)
        white = Image.new("RGBA", base.size, (255, 255, 255, 255))
        white.alpha_composite(base)
        base = white.convert("RGB")
    part = 0.1 if cfg.get("pose") == "T" else 0.2
    r0, r1, ry0, _ry1 = head(figure(base), part)
    im = Image.open(d / "vestida.png").convert("RGB")
    v0, v1, vy0, vy1 = head(figure(im), part)
    k = (r1 - r0) / (v1 - v0)                   # px de la referencia por px de la imagen vestida
    ox, oy = (r0 + r1) / 2 - k * (v0 + v1) / 2, ry0 - k * vy0
    tonos = cfg.get("tonos") or [cfg["tono"]]
    w, h = im.size
    px = im.load()
    limit = vy0 + cfg["hasta"] * (vy1 - vy0)
    start = vy0 + cfg.get("desde", 0.0) * (vy1 - vy0)
    rows = {}
    mark = im.copy()
    mp = mark.load()
    for y in range(h):
        if y > limit:
            break
        if y < start:
            continue
        xs = []
        for x in range(w):
            r, g, b = px[x, y]
            hh, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if any(tn[0] <= hh * 360 <= tn[1] and v >= (tn[2] if len(tn) > 2 else 0.0) for tn in tonos) and s >= cfg["sat"] and v > 0.35:
                xs.append(x)
                mp[x, y] = (0, 200, 90)
        if len(xs) >= 6:
            xs.sort()
            rows[y] = (xs[2], xs[-3], len(xs))  # (sin 2 px sueltos de cada lado)
    ys = sorted(rows)
    # el tramo seguido más largo de filas con prenda (deja afuera manchas sueltas arriba o abajo)
    runs, start = [], ys[0]
    for a, b in zip(ys, ys[1:] + [None]):
        if b is None or b - a > 3:
            runs.append((start, a))
            start = b
    y0, y1 = max(runs, key=lambda r: r[1] - r[0])
    # abajo termina donde las filas dejan de estar llenas de prenda: debajo de un tutú quedan motas del mismo tono en
    # las medias, que no son prenda (una fila cuenta si tiene al menos un cuarto de los px de la fila más llena)
    full = max(rows[y][2] for y in range(y0, y1 + 1) if y in rows)
    y1 = max(y for y in range(y0, y1 + 1) if y in rows and rows[y][2] >= full / 4)
    ppm = ref["px_por_m"]
    to_x = lambda x: ref["centro_x"] + (k * x + ox - ref["ancho"] / 2) / ppm
    to_z = lambda y: ref["centro_z"] - (k * y + oy - ref["alto"] / 2) / ppm
    prof = [[round(to_z(y), 4), round(to_x(rows[y][0]), 4), round(to_x(rows[y][1]), 4)] for y in range(y0, y1 + 1) if y in rows]
    x0, x1 = min(p[1] for p in prof), max(p[2] for p in prof)
    box = {"arriba": to_z(y0), "abajo": to_z(y1), "izquierda": x0, "derecha": x1, "escala": k, "filas": prof}
    (d / "caja.json").write_text(json.dumps(box))
    for x in range(w):
        for y in (y0, y1):
            mp[x, y] = (255, 0, 0)
    mark.save(d / "caja.png")
    print(f"{look}: imagen x {k:.4f} = referencia (corrida {ox:.1f}, {oy:.1f} px); prenda de la fila {y0} a la {y1}: "
          f"de z {box['abajo']:.3f} a {box['arriba']:.3f} m (alto {box['arriba'] - box['abajo']:.3f}), x de {x0:.3f} a {x1:.3f} "
          f"(ancho {x1 - x0:.3f})")


if __name__ == "__main__":
    main()
