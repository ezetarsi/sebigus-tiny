"""Rasgos de la cara de un modelo de Meshy rehechos con la forma de la ficha: cejas, iris y labios.

Ezequiel (13/11/2026), sobre Meshy 4: "Corregir boca/labios, iris que no está redondo, y cejas, no están perfectas".
En la textura de Meshy las cejas son barras con el borde escalonado, los iris no son círculos (y una pupila viene con
una muesca) y los labios, una mancha pálida y borrosa. La ficha de Diseño (art_source/tiny3d/busto/frente.png) está
en el mismo marco que la vista de frente del modelo (los ojos en el mismo lugar), así que de ella sale la forma:
  - cejas: se borran las del modelo (la piel de alrededor rellena) y van las de la ficha, con su forma y su color,
    en el lugar de las del modelo;
  - iris: un círculo perfecto dibujado con el perfil de color del iris de la ficha (del borde a la pupila), con la
    sombra del párpado arriba y los reflejos; se dibuja a cualquier escala (lo usa también build_assets.py para la
    imagen nítida de los ojos del juego);
  - labios: se borran los del modelo y van los de la ficha (su forma y su color, con el brillo), llevados al lugar y
    al ancho de la boca del modelo.
Sale vistas/rasgos.png (la vista de frente corregida, con la transparencia diciendo qué cambió) y rasgos_vista.jpg
(ficha | modelo como vino | modelo corregido). Después tools/tiny3d/meshy_cara.py la pasa a la textura del modelo.
  python tools/rasgos.py [4]
La vista de frente de entrada es la del modelo como vino (frente_cruda.png).
"""
import functools
import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
FICHA = ROOT / "art_source" / "tiny3d" / "busto" / "frente.png"

# Por modelo. Todo en px de la vista de frente (1105x1384).
MODELOS = {
    "4": {
        "vistas": ROOT / "art_source" / "tiny3d" / "meshy4" / "busto",
        # centro y radio de cada iris del modelo (primero el derecho de Tiny) y los de la ficha
        # (el centro, 4 px más abajo que en el modelo como vino, donde estaba en 292: en la ficha el iris queda
        # centrado en el alto del ojo y casi lo llena; en el modelo estaba 5 px arriba del medio, con el párpado
        # tapándole la parte de arriba y blanco de sobra abajo. Ezequiel, 19/11/2026: "Sí, bajalo")
        "iris": (((415.7, 296.0), 24.5), ((562.5, 295.8), 24.5)),
        "iris_ficha": (((414.5, 300.5), 23.5), ((563.5, 300.5), 24.0)),
        # La abertura del ojo derecho de Tiny (el blanco y el iris), medida en la vista de frente del modelo, de la
        # punta de afuera a la de adentro: línea de arriba y línea de abajo. La del ojo izquierdo es su espejo
        # (medidas las dos, coinciden a 1-2 px): así los dos ojos quedan iguales.
        "abertura": {
            "upper": [(370, 296), (378, 283), (384, 277), (390, 274), (397, 273), (403, 273), (409, 273), (415, 273),
                      (421, 274), (427, 275), (434, 278), (440, 285), (445.5, 296), (449, 306), (451, 313.5)],
            "lower": [(370, 296), (378, 309), (384, 314), (390, 318), (397, 320), (403, 321), (409, 321.5),
                      (415, 321.5), (421, 322), (427, 322), (434, 321.5), (440, 320), (445.5, 317), (451, 313.5)],
        },
        # El lagrimal (la punta de adentro), como en la ficha: en punta y abajo, casi a la altura del borde de abajo
        # del ojo (en la ficha, 35 px hacia la nariz y 22 px abajo del centro del iris; acá 35 y 21,5). La línea de
        # arriba llega bajando casi derecha y la de abajo llega casi acostada: se cruzan en un ángulo (grados sobre
        # la horizontal con los que llega cada una). Sin esto las dos curvas llegaban verticales y la punta cerraba
        # en redondo (Ezequiel, 19/11/2026: "está muy redondito, debería ser un poquito más en punta"). La punta
        # misma son los últimos puntos de "abertura": antes (448, 306), tal como venía en el modelo.
        "lagrimal": {"upper": 74.0, "lower": 28.0},
        # cejas: dónde buscarlas en el modelo y en la ficha (x0, y0, x1, y1) y cuánto se corren las de la ficha
        # para caer donde están las del modelo (las del modelo están más arriba)
        "cejas_modelo": ((342, 198, 478, 248), (502, 198, 604, 248)),
        "cejas_ficha": ((340, 208, 470, 252), (512, 208, 604, 252)),
        "cejas_mover": (0.0, -8.5),
        "cejas_tono": 0.15,          # 0 = el color de la ficha, 1 = el que traía el modelo
        # boca: centro de la línea entre los labios y ancho entre comisuras, en la ficha y en el modelo; cajas
        "boca_ficha": ((490.5, 422.0), 116.0),
        "boca_modelo": ((489.5, 407.5), 116.0),   # del ancho de la de la ficha (a 102, el de los labios del
                                                   # modelo, quedaba una boquita apretada)
        "boca_caja_modelo": (422, 380, 558, 438),
    },
}


def lum(p) -> float:
    return (0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2]) / 255


def smooth(a: float, b: float, x: float) -> float:
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def poly_y(pts, x: float) -> float:
    pts = sorted(pts)
    if x <= pts[0][0]:
        return pts[0][1]
    if x >= pts[-1][0]:
        return pts[-1][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / max(x1 - x0, 1e-6)
    return pts[-1][1]


def smooth_line(pts, passes: int = 3):
    """La misma línea con las alturas emparejadas entre vecinos (las puntas quedan): las líneas del ojo están
    medidas punto por punto y traen escaloncitos de 1 px que, en el borde del párpado sobre el iris, se notan."""
    pts = [tuple(q) for q in pts]
    for _ in range(passes):
        pts = [pts[0]] + [(pts[i][0], (pts[i - 1][1] + 2 * pts[i][1] + pts[i + 1][1]) / 4) for i in range(1, len(pts) - 1)] + [pts[-1]]
    return pts


def bezier(ctrl, t: float):
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = ctrl
    u = 1 - t
    return (u * u * u * x0 + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t * t * t * x3,
            u * u * u * y0 + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t * t * t * y3)


def bezier_fit(pts, end_dir=None):
    """Una sola curva de Bézier (cúbica) de la primera punta a la última que pase lo más cerca posible de los puntos
    medidos: la línea del párpado como curva continua, sin los quiebres de una línea hecha de tramos (con ellos el
    ojo se veía anguloso, como un hexágono). Con `end_dir` (un vector de largo 1), la curva llega a la última punta
    viajando en esa dirección: el segundo punto de control solo se mueve sobre esa recta."""
    p0, p3 = pts[0], pts[-1]
    w = p3[0] - p0[0]
    mid = pts[len(pts) // 2]
    bulge = mid[1] - (p0[1] + p3[1]) / 2
    ctrl = [p0, (p0[0] + 0.15 * w, p0[1] + 1.2 * bulge), (p3[0] - 0.15 * w, p3[1] + 1.2 * bulge), p3]
    if end_dir is not None:
        ctrl[2] = (p3[0] - 0.3 * abs(w) * end_dir[0], p3[1] - 0.3 * abs(w) * end_dir[1])

    def y_at(c, x):
        lo, hi = 0.0, 1.0
        for _ in range(28):
            m = (lo + hi) / 2
            if (bezier(c, m)[0] - x) * (1 if w > 0 else -1) < 0:
                lo = m
            else:
                hi = m
        return bezier(c, (lo + hi) / 2)[1]

    def err(c):
        return sum((y_at(c, x) - y) ** 2 for x, y in pts[1:-1])

    best = err(ctrl)
    step = 6.0
    while step > 0.2:
        moved = False
        for k in (1, 2):
            moves = ((step, 0), (-step, 0), (0, step), (0, -step))
            if k == 2 and end_dir is not None:       # (solo a lo largo de la recta de llegada)
                moves = ((step * end_dir[0], step * end_dir[1]), (-step * end_dir[0], -step * end_dir[1]))
            for dx, dy in moves:
                c = list(ctrl)
                c[k] = (c[k][0] + dx, c[k][1] + dy)
                lo_x, hi_x = sorted((p0[0], p3[0]))
                if not (lo_x <= c[k][0] <= hi_x):     # (así x siempre avanza: la curva no vuelve para atrás)
                    continue
                if k == 2 and end_dir is not None and (p3[0] - c[2][0]) * end_dir[0] + (p3[1] - c[2][1]) * end_dir[1] < 6.0:
                    continue                          # (llega derecha al menos unos px: si no, la punta se redondea)
                e = err(c)
                if e < best - 1e-9:
                    ctrl, best, moved = c, e, True
        if not moved:
            step /= 2
    return ctrl


@functools.lru_cache(maxsize=None)
def eye_lines(n: str):
    """Las líneas de la abertura de los dos ojos del modelo n: ([arriba der, arriba izq], [abajo der, abajo izq]),
    cada una de la punta de afuera a la de adentro, como curva continua (Bézier ajustada a lo medido, en 49 puntos).
    El ojo izquierdo de Tiny es el espejo del derecho, puesto en el centro de su iris."""
    m = MODELOS[n]
    (rx, ry), (lx, ly) = m["iris"][0][0], m["iris"][1][0]
    out = []
    for key in ("upper", "lower"):
        pts = [(float(x), float(y)) for x, y in m["abertura"][key]]
        end_dir = None
        if m.get("lagrimal"):
            a = math.radians(m["lagrimal"][key])
            go = 1.0 if pts[-1][0] > pts[0][0] else -1.0
            end_dir = (go * math.cos(a), math.sin(a) if key == "upper" else -math.sin(a))
        ctrl = bezier_fit(pts, end_dir)
        right = [bezier(ctrl, i / 48) for i in range(49)]
        left = [(lx - (x - rx), y - ry + ly) for x, y in right]
        out.append([right, left])
    return out[0], out[1]


def blink_lines(n: str):
    """Las mismas líneas para el parpadeo del juego (build_assets.py): 1 px más grandes y con la punta de adentro
    roma y un poco más allá (el mapa del párpado se apaga en sus últimas columnas: con la punta justa, al cerrar el
    ojo quedaba un hilito blanco en el lagrimal)."""
    uppers, lowers = eye_lines(n)
    out_u, out_l = [], []
    for up, lo in zip(uppers, lowers):
        d = 1 if up[-1][0] > up[0][0] else -1
        tip_x, tip_y = up[-1]
        u = [(up[0][0] - 2 * d, up[0][1])] + [(x, y - 1) for x, y in up[4:-4:4]] + [(tip_x + d, tip_y - 5), (tip_x + 4 * d, tip_y - 5)]
        low = [(lo[0][0] - 2 * d, lo[0][1])] + [(x, y + 1.5) for x, y in lo[4:-4:4]] + [(tip_x + d, tip_y + 6), (tip_x + 4 * d, tip_y + 6)]
        out_u.append([(round(x, 1), round(y, 1)) for x, y in u])
        out_l.append([(round(x, 1), round(y, 1)) for x, y in low])
    return out_u, out_l


def curve(pts):
    """Una línea de eye_lines lista para consultar con poly_y: de izquierda a derecha y con un punto cada medio px
    (viene de una curva continua; entre punto y punto va derecho)."""
    q = [tuple(v) for v in pts]
    if q[0][0] > q[-1][0]:
        q = q[::-1]
    out = []
    for (x0, y0), (x1, y1) in zip(q, q[1:]):
        n = max(1, int(abs(x1 - x0) * 2))
        for j in range(n):
            out.append((x0 + (x1 - x0) * j / n, y0 + (y1 - y0) * j / n))
    out.append(q[-1])
    return out


class EyeLine:
    """Una línea de eye_lines (de la punta de afuera a la de adentro) lista para preguntarle rápido la altura en una
    columna (y) y la distancia de un punto a la línea (dist)."""
    STEP = 0.125

    def __init__(self, pts):
        self.pts = [(float(a), float(b)) for a, b in pts]
        q = self.pts if self.pts[0][0] < self.pts[-1][0] else self.pts[::-1]
        self.xa, self.xb = q[0][0], q[-1][0]
        self.x_outer, self.x_inner = self.pts[0][0], self.pts[-1][0]
        self.tab = []
        j = 0
        for i in range(int((self.xb - self.xa) / self.STEP) + 2):
            x = min(self.xa + i * self.STEP, self.xb)
            while j < len(q) - 2 and q[j + 1][0] < x:
                j += 1
            (x0, y0), (x1, y1) = q[j], q[j + 1]
            self.tab.append(y0 + (y1 - y0) * min(1.0, max(0.0, (x - x0) / max(x1 - x0, 1e-6))))
        self.segs = [(ax, ay, bx - ax, by - ay, max((bx - ax) ** 2 + (by - ay) ** 2, 1e-12))
                     for (ax, ay), (bx, by) in zip(self.pts, self.pts[1:])]

    def y(self, x: float) -> float:
        f = (min(max(x, self.xa), self.xb) - self.xa) / self.STEP
        i = min(int(f), len(self.tab) - 2)
        return self.tab[i] + (self.tab[i + 1] - self.tab[i]) * (f - i)

    def dist(self, x: float, y: float):
        """(distancia a la línea, en qué parte cae el punto más cercano: 0 la punta de afuera, 1 la de adentro)."""
        best, at = 1e18, self.x_outer
        for ax, ay, dx, dy, l2 in self.segs:
            t = ((x - ax) * dx + (y - ay) * dy) / l2
            t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
            qx, qy = ax + dx * t, ay + dy * t
            d = (x - qx) * (x - qx) + (y - qy) * (y - qy)
            if d < best:
                best, at = d, qx
        return math.sqrt(best), (at - self.x_outer) / (self.x_inner - self.x_outer)


def bilinear(px, x: float, y: float, w: int, h: int):
    x = min(max(x, 0.0), w - 1.001)
    y = min(max(y, 0.0), h - 1.001)
    x0, y0 = int(x), int(y)
    fx, fy = x - x0, y - y0
    a, b, c, d = px[x0, y0], px[x0 + 1, y0], px[x0, y0 + 1], px[x0 + 1, y0 + 1]
    return tuple((a[j] * (1 - fx) + b[j] * fx) * (1 - fy) + (c[j] * (1 - fx) + d[j] * fx) * fy for j in range(len(a)))


def fill(img: Image.Image, hole: Image.Image) -> Image.Image:
    """Rellena lo marcado en `hole` (L, 255 = se rellena) con el color de alrededor, suave: pirámide (se promedia
    hacia abajo solo lo conocido y se vuelve a subir)."""
    keep = ImageChops.invert(hole)
    levels = []
    color = [ImageChops.multiply(ch, keep) for ch in img.split()]
    weight = keep
    while min(weight.size) > 2:
        levels.append((color, weight))
        size = (max(1, weight.width // 2), max(1, weight.height // 2))
        color = [c.resize(size, Image.BOX) for c in color]
        weight = weight.resize(size, Image.BOX)
    est = []
    for c in color:
        wsum = sum(weight.get_flattened_data()) or 1
        est.append(Image.new("L", c.size, int(sum(c.get_flattened_data()) * 255 / wsum)))
    for color, weight in reversed(levels):
        up = [e.resize(weight.size, Image.BILINEAR) for e in est]
        est = []
        wl = weight.load()
        for c, u in zip(color, up):   # lo conocido (viene multiplicado por su peso), normalizado; donde falta, lo de abajo
            out = Image.new("L", c.size)
            cl, ul, ol = c.load(), u.load(), out.load()
            for y in range(c.height):
                for x in range(c.width):
                    wv = wl[x, y]
                    ol[x, y] = cl[x, y] if wv >= 250 else int(min(255, cl[x, y] * 255 / wv)) if wv > 40 else ul[x, y]
            est.append(out)
    soft = Image.merge("RGB", est).filter(ImageFilter.GaussianBlur(1.5))
    out = img.copy()
    out.paste(soft, mask=hole)
    return out


# --- Iris ----------------------------------------------------------------------------------------------------------

def iris_profile(ficha: Image.Image, eyes) -> list:
    """Color del iris de la ficha según la distancia al centro (0 = centro, 1 = borde), de 0 a 1,1 en pasos de 0,02:
    la mediana de los dos ojos en la mitad de abajo (arriba lo tapa el párpado), sin el reflejo."""
    px = ficha.load()
    out = []
    # dos perfiles: el de abajo (lo más claro del iris) y el de los costados (más oscuro: arriba ya está el párpado)
    for lo_a, hi_a in ((35, 145), (-22, 22)):
        bins = [[] for _ in range(56)]
        for (cx, cy), radius in eyes:
            for y in range(int(cy - radius * 1.15), int(cy + radius * 1.15) + 1):
                for x in range(int(cx - radius * 1.15), int(cx + radius * 1.15) + 1):
                    dx, dy = x + 0.5 - cx, y + 0.5 - cy
                    t = math.hypot(dx, dy) / radius
                    ang = math.degrees(math.atan2(dy, abs(dx)))   # (los dos costados cuentan igual)
                    if t < 1.1 and lo_a <= ang <= hi_a:
                        p = px[x, y]
                        if min(p) > 200 and t < 0.9:    # el reflejo
                            continue
                        bins[int(t / 0.02)].append(p)
        prof = []
        for b in bins:
            if b:
                prof.append(tuple(sorted(v[j] for v in b)[len(b) // 2] for j in range(3)))
            else:
                prof.append(prof[-1] if prof else (0, 0, 0))
        smooth_prof = []
        for k in range(len(prof)):   # parejo de un paso a otro
            win = prof[max(0, k - 1):k + 2]
            smooth_prof.append(tuple(sum(v[j] for v in win) / len(win) for j in range(3)))
        out.append(smooth_prof)
    return out


def iris_color(prof: list, t: float, v: float):
    """Color del iris a la distancia t del centro (en radios) y a la altura v (-1 arriba, 1 abajo): el perfil de la
    ficha, con la sombra del párpado arriba."""
    low, side = prof
    f = min(max(t / 0.02, 0.0), len(low) - 1.001)
    k = int(f)
    mix = smooth(-0.3, 0.6, v)   # de los costados (un poco arriba del centro) hacia abajo
    c = []
    for j in range(3):
        a = side[k][j] + (side[k + 1][j] - side[k][j]) * (f - k)
        b = low[k][j] + (low[k + 1][j] - low[k][j]) * (f - k)
        c.append(a + (b - a) * mix)
    shade = 1.0 - 0.3 * smooth(-0.1, -0.85, v)   # arriba, la sombra del párpado
    glow = 1.0 + 0.1 * smooth(0.25, 0.75, v) * smooth(0.6, 0.72, t) * smooth(0.97, 0.86, t)   # la medialuna clara de abajo
    ring = 0.96 - 0.3 * smooth(0.78, 0.95, t)     # el aro del borde, azul más hondo (como en la ficha)
    return tuple(min(255.0, ch * shade * glow * ring) for ch in c)


def draw_irises(img: Image.Image, prof: list, eyes, upper, lower, k: float = 1.0, origin=(0, 0),
                glints: bool = True) -> Image.Image:
    """Dibuja los iris (círculos perfectos, con el perfil `prof`) sobre img, que está a escala k y empieza en
    `origin` (px de la vista de frente). Cada iris solo se ve dentro de la abertura del ojo (entre las líneas upper
    y lower de cada ojo). Con glints, también los dos reflejos blancos (donde los dibuja el shader del juego)."""
    out = img.copy()
    px = out.load()
    ss = 3
    for i, ((cx, cy), radius) in enumerate(eyes):
        up, lo = curve(upper[i]), curve(lower[i])
        x_in, x_out = sorted((up[0][0], up[-1][0]))
        for yy in range(int((cy - radius - 2 - origin[1]) * k), int((cy + radius + 2 - origin[1]) * k) + 1):
            for xx in range(int((cx - radius - 2 - origin[0]) * k), int((cx + radius + 2 - origin[0]) * k) + 1):
                if not (0 <= xx < out.width and 0 <= yy < out.height):
                    continue
                acc = [0.0, 0.0, 0.0]
                cover = 0.0
                for sy in range(ss):
                    for sx in range(ss):
                        x = origin[0] + (xx + (sx + 0.5) / ss) / k
                        y = origin[1] + (yy + (sy + 0.5) / ss) / k
                        t = math.hypot(x - cx, y - cy) / radius
                        if t > 1.0 or not (x_in <= x <= x_out):
                            continue
                        # adentro de la abertura: debajo de la línea de arriba (queda 1,5 px de la sombra de las
                        # pestañas) y arriba de la de abajo (el contorno del párpado de abajo pasa por delante)
                        if y < poly_y(up, x) + 0.6 or y > poly_y(lo, x) - 1.0:
                            continue
                        c = iris_color(prof, t, (y - cy) / radius)
                        if glints:   # un reflejo arriba a la derecha, de borde suave, y uno chiquito abajo a la izquierda
                            g = smooth(0.15, 0.085, math.hypot(x - cx - 0.42 * radius, y - cy + 0.40 * radius) / radius)
                            g = max(g, 0.8 * smooth(0.07, 0.035,
                                                    math.hypot(x - cx + 0.37 * radius, y - cy - 0.42 * radius) / radius))
                            c = tuple(ch + (255 - ch) * g for ch in c)
                        edge = smooth(1.0, 0.955, t)   # el borde, difuminado en 1 px (si no, parecía una calcomanía)
                        for j in range(3):
                            acc[j] += c[j] * edge
                        cover += edge
                if cover > 0:
                    a = min(1.0, cover / (ss * ss))
                    old = px[xx, yy]
                    px[xx, yy] = tuple(round(old[j] * (1 - a) + acc[j] / cover * a) for j in range(3))
    return out


LASH = (52, 24, 18)        # el color de la franja de pestañas: casi negro, tirando a marrón rojizo (como en la ficha)
LASH_EDGE = (112, 50, 40)  # ...y el de su borde de afuera, que se esfuma en marrón


def tidy_eyes(img: Image.Image, eyes, upper, lower, hair: Image.Image) -> Image.Image:
    """Deja prolijo el ojo del modelo alrededor del iris nuevo: (1) el contorno del ojo y las pestañas, que vienen
    de un gris parduzco lavado, se oscurecen hacia el color de la línea de pestañas (al lado del iris nuevo, nítido y
    con negro de verdad, parecían de otra calidad); (2) justo arriba de la abertura, sobre el iris, lo que no es piel
    (restos del iris viejo debajo del párpado, puntas blancas que se meten en la línea de pestañas) pasa al color de
    las pestañas: el párpado de arriba queda como una curva oscura y continua, y el iris se mete debajo."""
    out = img.copy()
    px = out.load()
    hp = hair.load()
    for i, ((cx, cy), radius) in enumerate(eyes):
        up, lo = smooth_line(upper[i]), smooth_line(lower[i])
        xa, xb = sorted((up[0][0], up[-1][0]))
        # (0) el iris viejo no era redondo y su contorno asomaba alrededor del nuevo (un segundo aro): adentro de la
        # abertura, todo lo que era iris viejo (un poco más que el radio nuevo) pasa al blanco del ojo de al lado
        white = sorted(px[x, y] for y in range(int(cy - 20), int(cy + 26)) for x in range(int(xa), int(xb) + 1)
                       if min(px[x, y]) > 205 and poly_y(up, x) + 2 < y < poly_y(lo, x) - 2)
        white = white[len(white) // 2] if white else (244, 230, 230)
        for y in range(int(cy - radius - 5), int(cy + radius + 6)):
            for x in range(int(cx - radius - 5), int(cx + radius + 6)):
                r = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                if r <= radius + 4.0 and poly_y(up, x) + 1.0 <= y <= poly_y(lo, x) - 1.5 and xa <= x <= xb:
                    k = smooth(radius + 4.0, radius + 2.0, r)
                    q = px[x, y]
                    px[x, y] = tuple(round(q[j] + (white[j] - q[j]) * k) for j in range(3))
        for y in range(int(cy - 50), int(cy + 36)):
            for x in range(int(xa - 30), int(xb + 30)):
                if hp[x, y] >= 128:
                    continue
                p = px[x, y]
                yu, yl = poly_y(up, x), poly_y(lo, x)
                blue = p[2] > p[0] + 25
                if xa <= x <= xb and yu - 12 < y < yu + 1.5:
                    skin = p[0] - p[2] > 55 and lum(p) > 0.55
                    r = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                    white = min(p) > 150 and p[0] - p[2] < 45
                    if (r <= radius + 1.5 and not skin) or white:
                        k = 0.92 * smooth(yu + 1.5, yu - 0.5, y)
                        p = tuple(round(p[j] + (LASH[j] - p[j]) * k) for j in range(3))
                        px[x, y] = p
                        continue
                # (solo lo que ya es oscuro: la franja de pestañas y el contorno. Los pelitos sueltos de la punta de
                # afuera, más claros, quedan como están: oscurecidos también, la punta del ojo era un manchón negro)
                if not blue and yu - 30 < y < yl + 6 and lum(p) < 0.48:
                    k = 0.6 * smooth(0.48, 0.2, lum(p))
                    px[x, y] = tuple(round(p[j] + (LASH[j] - p[j]) * k) for j in range(3))
    return out


SCLERA = (243, 221, 218)     # el blanco del ojo: rosado clarito, como en la ficha (blanco puro parecía pegado)
SCLERA_SHADE = (192, 158, 164)   # ...y a la sombra del párpado de arriba (rosa grisáceo)
SCLERA_CORNER = (228, 194, 192)  # ...y hacia las dos puntas, más rosado
LOWER_LINE = (172, 108, 98)  # la línea fina del párpado de abajo (marrón rosado)


def redraw_eyes(img: Image.Image, prof: list, eyes, uppers, lowers, hair=None, k: float = 1.0,
                origin=(0, 0)) -> Image.Image:
    """El ojo de adentro dibujado de nuevo, limpio: el blanco como una forma cerrada de curva pareja (la abertura
    medida; la de un ojo es el espejo de la otra), con la sombra suave del párpado de arriba; el iris (draw_irises);
    una línea fina y pareja en el párpado de abajo y la línea oscura del párpado de arriba, continua. Antes, a
    escala 1 y si se pasa la máscara del pelo, la piel de alrededor tapa lo que quedaba del contorno viejo debajo
    del ojo y junto al lagrimal (bordes en dientes, pedacitos de línea gris, manchitas rojizas). Sirve a cualquier
    escala k (la imagen empieza en `origin`, px de la vista de frente): la usa también la imagen nítida del juego."""
    out = img.copy()
    px = out.load()
    ss = 3
    for i, ((cx, cy), radius) in enumerate(eyes):
        up, lo = curve(uppers[i]), curve(lowers[i])
        xa, xb = up[0][0], up[-1][0]
        inner_right = uppers[i][-1][0] > uppers[i][0][0]
        x_inner, x_outer = (xb, xa) if inner_right else (xa, xb)
        tip_in, tip_out = uppers[i][-1][1], uppers[i][0][1]
        if k == 1 and hair is not None:
            hp = hair.load()
            box = (max(0, int(xa) - 46), max(0, int(cy) - 58), min(out.width, int(xb) + 47), min(out.height, int(cy) + 46))
            hole = Image.new("L", (box[2] - box[0], box[3] - box[1]), 0)
            lash = Image.new("L", hole.size, 0)
            unknown = Image.new("L", hole.size, 0)
            hl, ll, ul = hole.load(), lash.load(), unknown.load()
            for y in range(box[1], box[3]):
                for x in range(box[0], box[2]):
                    xc = min(max(x, xa), xb)
                    yu, yl = poly_y(up, xc), poly_y(lo, xc)
                    past_in = (x - x_inner) if inner_right else (x_inner - x)     # px más allá de la punta de adentro
                    past_out = (x_outer - x) if inner_right else (x - x_outer)    # ...y de la de afuera
                    q = px[x, y]
                    is_hair = hp[x, y] >= 128
                    # (debajo de la línea de abajo; pasando la punta de afuera, la colita del contorno viejo sigue
                    # unos px más, hacia abajo y afuera; junto al lagrimal; y la franja de pestañas vieja, pegada
                    # arriba de la línea de arriba)
                    below = yl - 1 <= y <= yl + 9 and past_in <= 8 and past_out <= 5
                    below = below or (-1.5 < past_out <= 18 and tip_out + 1 <= y <= tip_out + 20)
                    duct = 0 < past_in <= 9 and tip_in - 14 <= y <= tip_in + 14
                    band = xa <= x <= xb and yu - 9.5 <= y <= yu + 0.5
                    if (below or duct or band) and not is_hair:
                        hl[x - box[0], y - box[1]] = 255
                    # Las pestañas del modelo (arriba de la línea y pasando la punta de afuera): un manchón gris
                    # borroso en un ojo y casi nada en el otro. Se borran (lo oscuro y pardo: la sombra rosada del
                    # pliegue del párpado no) y después se dibujan las mismas, en espejo, en los dos.
                    zone = (xa <= x <= xb and yu - 44 <= y < yu - 9.5) or (0 < past_out <= 42 and tip_out - 50 <= y <= tip_out + 7)
                    if zone and not is_hair and lum(q) < 0.735 and q[0] - q[1] < 76:
                        ll[x - box[0], y - box[1]] = 255
                    if (xa <= x <= xb and yu - 16 <= y <= yl + 1) or lum(q) < 0.62 or is_hair:
                        ul[x - box[0], y - box[1]] = 255      # no sirve de muestra de piel: el ojo, lo oscuro, el pelo
            lash = lash.filter(ImageFilter.MaxFilter(7))          # (con su borde difuso)
            ll = lash.load()
            for y in range(box[1], box[3]):
                for x in range(box[0], box[2]):
                    if ll[x - box[0], y - box[1]] and hp[x, y] < 128:
                        hl[x - box[0], y - box[1]] = 255
            patch = fill(out.crop(box), ImageChops.lighter(unknown, hole))
            out.paste(patch, box, hole)
            px = out.load()

    lines = [(EyeLine(uppers[i]), EyeLine(lowers[i])) for i in range(len(eyes))]

    def region(up, lo, pad_x, pad_top, pad_bottom):
        y0 = min(q[1] for q in up.pts) - pad_top
        y1 = max(q[1] for q in lo.pts) + pad_bottom
        return (range(max(0, int((y0 - origin[1]) * k)), min(out.height, int((y1 - origin[1]) * k) + 2)),
                range(max(0, int((up.xa - pad_x - origin[0]) * k)), min(out.width, int((up.xb + pad_x - origin[0]) * k) + 2)))

    # 1) el blanco: rosado clarito, más rosado hacia las puntas, con la sombra suave del párpado arriba
    for up, lo in lines:
        rows, cols = region(up, lo, 1, 1, 1)
        for yy in rows:
            for xx in cols:
                base = px[xx, yy]
                acc = [0.0, 0.0, 0.0]
                hit = False
                for sy in range(ss):
                    y = origin[1] + (yy + (sy + 0.5) / ss) / k
                    for sx in range(ss):
                        x = origin[0] + (xx + (sx + 0.5) / ss) / k
                        c = base
                        if up.xa <= x <= up.xb:
                            yu, yl = up.y(x), lo.y(x)
                            if yu + 0.3 <= y <= yl - 0.3:
                                s_in = (x - up.x_outer) / (up.x_inner - up.x_outer)
                                sh = 0.95 * smooth(26.0, 0.0, y - yu) ** 1.5
                                edge = 0.6 * smooth(0.26, 0.5, abs(s_in - 0.5))
                                c = tuple((SCLERA[j] + (SCLERA_CORNER[j] - SCLERA[j]) * edge) * (1 - sh) + SCLERA_SHADE[j] * sh
                                          for j in range(3))
                                hit = True
                        for j in range(3):
                            acc[j] += c[j]
                if hit:
                    px[xx, yy] = tuple(round(v / (ss * ss)) for v in acc)

    out = draw_irises(out, prof, eyes, uppers, lowers, k=k, origin=origin)
    px = out.load()

    # 2) el contorno, por distancia a cada línea: tiene el mismo grosor también en las puntas, donde la línea va casi
    # vertical (medido en vertical, ahí quedaba punteado). El mismo, en espejo, en los dos ojos.
    for up, lo in lines:
        rows, cols = region(up, lo, 9, 10, 5)
        for yy in rows:
            yc = origin[1] + (yy + 0.5) / k
            for xx in cols:
                xc = origin[0] + (xx + 0.5) / k
                # (descarte rápido: lejos de las dos líneas y de las puntas)
                if min(abs(xc - up.xa), abs(xc - up.xb)) > 12 and not (-10.0 < yc - up.y(xc) < 3.0 or abs(yc - lo.y(xc)) < 3.0):
                    continue
                if up.dist(xc, yc)[0] > LID_MAX + 2.0 and lo.dist(xc, yc)[0] > 3.0:
                    continue
                base = px[xx, yy]
                acc = [0.0, 0.0, 0.0]
                for sy in range(ss):
                    y = origin[1] + (yy + (sy + 0.5) / ss) / k
                    for sx in range(ss):
                        x = origin[0] + (xx + (sx + 0.5) / ss) / k
                        c = outline(base, up, lo, x, y, 1.0 if k == 1 else 0.6)
                        for j in range(3):
                            acc[j] += c[j]
                px[xx, yy] = tuple(round(v / (ss * ss)) for v in acc)
    if k == 1 and hair is not None:
        # 3) las pestañas largas de la punta de afuera (solo en la vista de frente, que va a la textura: quedan
        # afuera de la abertura del ojo)
        hp = hair.load()
        for up, _lo in lines:
            for pts, w0, w1, alpha in lash_strokes(up):
                xs, ys = [q[0] for q in pts], [q[1] for q in pts]
                for yy in range(max(0, int(min(ys)) - 3), min(out.height, int(max(ys)) + 4)):
                    for xx in range(max(0, int(min(xs)) - 3), min(out.width, int(max(xs)) + 4)):
                        if hp[xx, yy] >= 128:
                            continue
                        base = px[xx, yy]
                        acc = [0.0, 0.0, 0.0]
                        for sy in range(ss):
                            for sx in range(ss):
                                d, u = poly_dist(pts, xx + (sx + 0.5) / ss, yy + (sy + 0.5) / ss)
                                w = w1 + (w0 - w1) * (1.0 - smooth(0.12, 1.0, u))   # ancha hasta el medio
                                a = alpha * (0.97 - 0.3 * u) * smooth(w / 2 + 0.45, w / 2 - 0.45, d)
                                for j in range(3):
                                    col = LASH[j] + (LASH_EDGE[j] - LASH[j]) * 0.5 * u
                                    acc[j] += base[j] + (col - base[j]) * a
                        px[xx, yy] = tuple(round(v / (ss * ss)) for v in acc)
    return out


def poly_dist(pts, x: float, y: float):
    """(distancia del punto a la línea quebrada pts, en qué parte cae lo más cercano: 0 el comienzo, 1 el final)."""
    best, at = 1e18, 0.0
    n = len(pts) - 1
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        dx, dy = bx - ax, by - ay
        t = ((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-12)
        t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
        d = (x - ax - dx * t) ** 2 + (y - ay - dy * t) ** 2
        if d < best:
            best, at = d, (i + t) / n
    return math.sqrt(best), at


def lash_strokes(up: EyeLine):
    """Las pestañas de la punta de afuera del ojo cuya línea de arriba es `up`, como las de la ficha: un abanico
    tupido de pestañas largas y finas, todas peinadas hacia afuera y un poco hacia arriba (casi acostadas en la punta
    del ojo, algo más paradas hacia el medio), apenas curvadas hacia arriba y tan juntas que cerca del párpado forman
    una sola masa oscura: recién se separan en puntas finas al final. Después, hacia el medio del párpado, unas pocas
    cortitas y tenues. Cada una: (puntos, ancho en la base, ancho en la punta, opacidad); el ancho se mantiene hasta
    pasar el medio y de ahí se afina (redraw_eyes): juntas dan un borde en puntas, como una pluma, y no un peine de
    pelitos sueltos. Las del otro ojo salen en espejo (las líneas del ojo ya lo son).
    Antes eran siete mechones cortos, gruesos y parados, separados entre sí (Ezequiel, 19/11/2026, con la ficha al
    lado: el lagrimal "muy redondito ... las pestañas lo mismo")."""
    d_out = -1.0 if up.x_inner > up.x_outer else 1.0     # hacia dónde queda "afuera"
    # La línea de arriba recorrida por su largo, desde la punta de afuera: las bases van parejas a lo largo del
    # párpado, no por columnas (junto a la punta de afuera la línea sube casi derecha).
    run = [0.0]
    for (ax, ay), (bx, by) in zip(up.pts, up.pts[1:]):
        run.append(run[-1] + math.hypot(bx - ax, by - ay))

    def at(dist: float):
        for i in range(1, len(run)):
            if run[i] >= dist:
                t = (dist - run[i - 1]) / max(run[i] - run[i - 1], 1e-9)
                (ax, ay), (bx, by) = up.pts[i - 1], up.pts[i]
                return ax + (bx - ax) * t, ay + (by - ay) * t
        return up.pts[-1]

    strokes = []

    def add(dist: float, ang: float, length: float, w0: float, w1: float, alpha: float, curl: float) -> None:
        x, y = at(dist)
        s = (x - up.x_outer) / (up.x_inner - up.x_outer)
        bx0, by0 = x, y - 0.5 * lid_band(s)              # nace adentro de la franja de pestañas
        a = math.radians(ang)                            # sobre la horizontal, hacia afuera
        ux, uy = d_out * math.cos(a), -math.sin(a)
        nx, ny = d_out * math.sin(a), math.cos(a)        # hacia abajo y afuera: la panza de la curva
        mx, my = bx0 + 0.5 * length * ux + curl * length * nx, by0 + 0.5 * length * uy + curl * length * ny
        ex, ey = bx0 + length * ux, by0 + length * uy
        pts = []
        for i in range(13):
            t = i / 12
            pts.append(((1 - t) ** 2 * bx0 + 2 * (1 - t) * t * mx + t * t * ex,
                        (1 - t) ** 2 * by0 + 2 * (1 - t) * t * my + t * t * ey))
        strokes.append((pts, w0, w1, alpha))

    n = LASH_N
    for j in range(n):
        t = j / (n - 1)
        ang = LASH_ANG[0] + (LASH_ANG[1] - LASH_ANG[0]) * t + 1.8 * math.sin(j * 1.9)
        length = (LASH_LEN[0] + (LASH_LEN[1] - LASH_LEN[0]) * math.sin(math.pi * t) ** 0.8) * (1.0 + 0.08 * math.sin(j * 2.4))
        add(LASH_SPAN * t, ang, length, LASH_W, 0.7, 1.0, 0.11)
    for j in range(6):       # las cortitas y tenues, hacia el medio del párpado
        add(LASH_SPAN + 4.0 + 5.0 * j, LASH_ANG[1] + 3.0 + 4.0 * j, 11.0 - 0.9 * j, 1.7, 0.5, 0.5 - 0.05 * j, 0.08)
    return strokes


# Las pestañas largas, medidas en la ficha (px de la vista de frente): cuántas, en qué tramo de la línea de arriba
# nacen (px de recorrido desde la punta de afuera), con qué ángulo sobre la horizontal salen (la de la punta, la
# última), cuánto miden (las de las puntas, las del medio) y el ancho de cada una donde nace.
LASH_N = 11
LASH_SPAN = 34.0
LASH_ANG = (19.0, 42.0)
LASH_LEN = (21.5, 26.5)
LASH_W = 7.0

LID_MAX = 9.0   # lo más gruesa que llega a ser la franja de pestañas (px de la vista de frente)


def lid_band(s: float) -> float:
    """Grosor, hacia afuera, de la franja de pestañas del párpado de arriba en la parte s de la línea (0 la punta
    de afuera, 1 el lagrimal): fina justo en la punta, enseguida gruesa, y se va afinando hacia la nariz."""
    w = 2.0 + (LID_MAX - 2.0) * smooth(1.05, 0.12, s) * smooth(-0.03, 0.10, s)
    return w * (1.0 - 0.4 * smooth(0.9, 1.0, s))     # (en el lagrimal se afina: si no, cerraba en un trazo grueso)


def lid_top(n: str, i: int, x: float) -> float:
    """Para el parpadeo del juego (build_assets.py): cuántos px arriba de la línea de arriba del ojo i (la de
    blink_lines, que va 1 px más arriba que la dibujada) arranca el párpado en la columna x: justo arriba de la
    franja de pestañas dibujada. Así el borde del párpado baja parejo, con la forma del ojo."""
    up = eye_lines(n)[0][i]
    s = (x - up[0][0]) / (up[-1][0] - up[0][0])
    return lid_band(min(1.0, max(0.0, s))) + 2.5


def outline(c, up: EyeLine, lo: EyeLine, x: float, y: float, low: float = 1.0):
    """El color c con el contorno del ojo encima en el punto (x, y): la línea fina del párpado de abajo (marrón
    rosado, tenue; más oscura al llegar al lagrimal, que en la ficha va cerrado por una línea oscura) y, arriba, la
    franja de pestañas, casi negra y con el borde de afuera esfumado en marrón. `low`: cuánto pesa la línea de
    abajo (menos cuando se dibuja sobre una imagen que ya la trae, como la de los ojos del juego: si no, se suman)."""
    d, s = lo.dist(x, y)
    if d < 1.3:
        dark = smooth(0.72, 1.0, s)
        a = (0.38 + 0.5 * dark) * low * smooth(1.25, 0.2, d) * smooth(0.0, 0.14, s)
        c = tuple(c[j] + (LOWER_LINE[j] + (LASH[j] - LOWER_LINE[j]) * dark - c[j]) * a for j in range(3))
    d, s = up.dist(x, y)
    if d < LID_MAX + 2.0:
        inside = up.xa <= x <= up.xb and up.y(x) <= y <= lo.y(x)
        w = lid_band(s)
        if inside:
            a, col = 0.95 * smooth(1.2, 0.3, d), LASH
        else:
            a = 0.95 * smooth(w + 1.5, w - 0.9, d)
            e = smooth(w - 2.6, w + 0.6, d)
            col = tuple(LASH[j] + (LASH_EDGE[j] - LASH[j]) * e for j in range(3))
        if a > 0:
            c = tuple(c[j] + (col[j] - c[j]) * a for j in range(3))
    return c


# --- Cejas -----------------------------------------------------------------------------------------------------------

def brow_alpha_ficha(p) -> float:
    """Cuánto es ceja un punto de la ficha: marrón oscuro (la piel y el pelo rubio son claros; la sombra rosada de
    arriba del ojo tiene mucho más rojo que verde)."""
    return (smooth(0.66, 0.5, lum(p)) * smooth(30, 55, p[0] - p[2]) * smooth(215, 190, p[0])
            * smooth(11, 18, p[1] - p[2]))   # (la sombra del pliegue del párpado es rosada: verde y azul casi iguales)


def brow_alpha_model(p) -> float:
    """Lo mismo en el modelo: su ceja es un marrón grisáceo (164, 120, 95). La sombra rosada de arriba de las
    pestañas (233, 136, 127) es igual de oscura pero mucho más roja: no es ceja (si se borraba, quedaba un parche)."""
    return smooth(0.74, 0.62, lum(p)) * smooth(25, 45, p[0] - p[2]) * smooth(215, 195, p[0]) * smooth(80, 62, p[0] - p[1])


def brows(model: Image.Image, ficha: Image.Image, hair: Image.Image, m: dict):
    """El modelo sin sus cejas y con las de la ficha. Devuelve (imagen, máscara de lo que cambió)."""
    mp, fp, hp = model.load(), ficha.load(), hair.load()
    hole = Image.new("L", model.size, 0)
    hl = hole.load()
    for x0, y0, x1, y1 in m["cejas_modelo"]:
        for y in range(y0, y1):
            for x in range(x0, x1):
                if hp[x, y] < 128 and brow_alpha_model(mp[x, y]) > 0.25:
                    hl[x, y] = 255
    hole = hole.filter(ImageFilter.MaxFilter(9))
    hl = hole.load()
    for y in range(hole.height):     # el pelo no se toca
        for x in range(hole.width):
            if hl[x, y] and hp[x, y] >= 128:
                hl[x, y] = 0
    box = (min(b[0] for b in m["cejas_modelo"]) - 12, min(b[1] for b in m["cejas_modelo"]) - 12,
           max(b[2] for b in m["cejas_modelo"]) + 12, max(b[3] for b in m["cejas_modelo"]) + 12)
    # el pelo cuenta como "no conocido" al rellenar (que no tiña la piel de rubio)
    unknown = ImageChops.lighter(hole, hair.point(lambda v: 255 if v >= 128 else 0))
    patch = fill(model.crop(box), unknown.crop(box))
    out = model.copy()
    out.paste(patch, box, hole.crop(box))
    op = out.load()
    changed = hole.copy()
    cl = changed.load()
    dx, dy = m["cejas_mover"]
    # El color: entre el de la ceja de la ficha (marrón rojizo, que sobre la piel más rosada del modelo y al lado de
    # su pelo rubio ceniza se veía pesado) y el que traía el modelo (marrón grisáceo).
    old_tone = sorted(mp[x, y] for x0, y0, x1, y1 in m["cejas_modelo"] for y in range(y0, y1) for x in range(x0, x1)
                      if hp[x, y] < 128 and brow_alpha_model(mp[x, y]) > 0.9)
    old_tone = old_tone[len(old_tone) // 2] if old_tone else (164, 120, 95)
    # La forma: la ceja derecha de Tiny en la ficha (la que se ve entera), limpia de puntitos sueltos (la sombra del
    # pliegue del párpado pasa el umbral de a ratos). La izquierda es su espejo respecto del medio de la cara: en la
    # ficha el pelo la tapa en parte y, copiada tal cual, quedaba un trozo corto y desparejo con la otra.
    w, h = ficha.size
    x0, y0, x1, y1 = m["cejas_ficha"][0]
    mask = Image.new("L", (x1 - x0, y1 - y0), 0)
    ml = mask.load()
    for y in range(y0, y1):
        for x in range(x0, x1):
            ml[x - x0, y - y0] = int(255 * brow_alpha_ficha(fp[x, y]))
    mask = mask.filter(ImageFilter.GaussianBlur(1.3)).point(lambda v: int(255 * smooth(95, 170, v)))
    mask = mask.filter(ImageFilter.GaussianBlur(0.8))
    ml = mask.load()
    core = sorted(fp[x, y] for y in range(y0, y1) for x in range(x0, x1) if ml[x - x0, y - y0] > 250)
    tone = core[len(core) // 2]
    mixed = tuple(tone[j] * (1 - m["cejas_tono"]) + old_tone[j] * m["cejas_tono"] for j in range(3))
    axis = 490.0
    for side in (1, -1):   # 1: la derecha de Tiny (como en la ficha); -1: la izquierda, espejada
        for y in range(int(y0 + dy), int(y1 + dy) + 1):
            for x in (range(int(x0 + dx), int(x1 + dx) + 1) if side > 0
                      else range(int(2 * axis - x1 - dx), int(2 * axis - x0 - dx) + 1)):
                fx = (x if side > 0 else 2 * axis - x) - dx      # x en la ficha
                sxp, syp = fx - x0, y - dy - y0
                if not (0 <= sxp < mask.width - 1 and 0 <= syp < mask.height - 1):
                    continue
                ix, iy = int(sxp), int(syp)
                tx, ty = sxp - ix, syp - iy
                a = ((ml[ix, iy] * (1 - tx) + ml[ix + 1, iy] * tx) * (1 - ty)
                     + (ml[ix, iy + 1] * (1 - tx) + ml[ix + 1, iy + 1] * tx) * ty) / 255
                a *= 0.94 * (1.0 - hp[x, y] / 255.0)   # apenas traslúcida; pasa por debajo del pelo, sin escalón
                if a <= 0.01:
                    continue
                src = bilinear(fp, fx, y - dy, w, h)
                k = min(1.1, max(0.92, lum(src) / max(lum(tone), 0.01)))   # la claridad de cada punto, apenas
                col = tuple(min(255.0, mixed[j] * k) for j in range(3))
                old = op[x, y]
                op[x, y] = tuple(round(old[j] * (1 - a) + col[j] * a) for j in range(3))
                cl[x, y] = max(cl[x, y], int(255 * a))
    print("cejas: tono de la ficha", tone, "· del modelo", old_tone, "· queda", tuple(round(v) for v in mixed))
    return out, changed


# --- Labios ----------------------------------------------------------------------------------------------------------

def lip_alpha_ficha(p) -> float:
    return smooth(70, 98, p[0] - p[1]) * smooth(120, 160, p[0])


def lip_alpha_model(p) -> float:
    return smooth(88, 108, p[0] - p[1])


def lips_patch(ficha: Image.Image, m: dict):
    """Los labios de la ficha, recortados y prolijos: (color RGB, máscara L), simétricos respecto del medio de la
    boca. El brillo del labio de abajo va más suave (en la ficha es una mancha blanca de borde duro que, sola, parece
    un diente) y el borde de abajo, redondo (la sombra de debajo del labio no cuenta como labio: si no, bajaba en
    punta)."""
    (fcx, fcy), fw = m["boca_ficha"]
    half_w, up, down = int(fw / 2 + 12), 26, 30
    box = (int(fcx - half_w), int(fcy - up), int(fcx + half_w) + 1, int(fcy + down))
    crop = ficha.crop(box)
    w, h = crop.size
    px = crop.load()
    # el brillo aparte (lo que es bastante más claro que la mediana de alrededor), más chico y difuminado; el color
    # de base es el de la ficha tal cual (con su línea entre los labios, que la mediana borraría) salvo donde está
    # el brillo, que toma la mediana
    med = crop.filter(ImageFilter.MedianFilter(9))
    mdp = med.load()
    gloss = Image.new("L", crop.size, 0)
    gl = gloss.load()
    for y in range(h):
        for x in range(w):
            gl[x, y] = int(255 * smooth(0.05, 0.22, lum(px[x, y]) - lum(mdp[x, y])))
    cover = gloss.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.0))
    base = crop.copy()
    base.paste(med, mask=cover)
    bp = base.load()
    gloss = gloss.filter(ImageFilter.GaussianBlur(1.6))
    gl = gloss.load()
    # la línea entre los labios (lo más oscuro de cada columna, cerca del medio), pareja
    seam = []
    for x in range(w):
        ys = range(int(h * 0.2), int(h * 0.7))
        seam.append(min(ys, key=lambda yy: lum(px[x, yy])))
    seam = [sorted(seam[max(0, x - 4):x + 5])[len(seam[max(0, x - 4):x + 5]) // 2] for x in range(w)]
    mask = Image.new("L", crop.size, 0)
    ml = mask.load()
    for y in range(h):
        for x in range(w):
            q = bp[x, y]
            a = smooth(70, 98, q[0] - q[1]) * smooth(120, 160, q[0])
            if y > seam[x] + 8:     # bien abajo de la línea: solo lo bien rojo es labio (lo de abajo es su sombra,
                a *= smooth(93, 116, q[0] - q[1])   # más parda: con ella el labio bajaba en punta)
            ml[x, y] = int(255 * a)
    # simétricos: una mitad (la de la derecha de Tiny, que en la ficha tiene la comisura más definida) espejada sobre
    # la otra. Promediando con el espejo, la línea entre los labios quedaba doble y borrosa. El brillo no se espeja:
    # queda de un solo lado, como un reflejo.
    half = base.crop((0, 0, (w + 1) // 2, h))
    sym_c = base.copy()
    sym_c.paste(half.transpose(Image.FLIP_LEFT_RIGHT), (w - half.width, 0))
    sym_c.paste(half, (0, 0))
    half_m = mask.crop((0, 0, (w + 1) // 2, h))
    sym_m = mask.copy()
    sym_m.paste(half_m.transpose(Image.FLIP_LEFT_RIGHT), (w - half_m.width, 0))
    sym_m.paste(half_m, (0, 0))
    sym_m = sym_m.filter(ImageFilter.GaussianBlur(1.4)).point(lambda v: int(255 * smooth(95, 165, v)))
    sym_m = sym_m.filter(ImageFilter.GaussianBlur(1.0))
    cp = sym_c.load()
    # la mitad espejada es la del lado de la sombra: el conjunto se lleva a la claridad de los labios enteros de la ficha
    sm = sym_m.load()
    whole = sorted(lum(bp[x, y]) for y in range(h) for x in range(w) if ml[x, y] > 200)
    mine = sorted(lum(cp[x, y]) for y in range(h) for x in range(w) if sm[x, y] > 200)
    lift = min(1.12, max(0.95, whole[len(whole) // 2] / max(mine[len(mine) // 2], 0.01))) if whole and mine else 1.0
    for y in range(h):
        for x in range(w):
            c = cp[x, y]
            cp[x, y] = tuple(min(255, round(c[j] * lift)) for j in range(3))
    for y in range(h):
        for x in range(w):
            g = 0.6 * gl[x, y] / 255
            if g > 0.004:   # el brillo: un blanco rosado, suave
                c = cp[x, y]
                cp[x, y] = tuple(round(c[j] + ((255, 232, 226)[j] - c[j]) * g) for j in range(3))
    return sym_c, sym_m, (half_w, up)


def lips(model: Image.Image, ficha: Image.Image, m: dict):
    """El modelo sin sus labios y con los de la ficha, en el lugar de la boca del modelo."""
    mp = model.load()
    x0, y0, x1, y1 = m["boca_caja_modelo"]
    hole = Image.new("L", model.size, 0)
    hl = hole.load()
    for y in range(y0, y1):
        for x in range(x0, x1):
            if lip_alpha_model(mp[x, y]) > 0.2:
                hl[x, y] = 255
    hole = hole.filter(ImageFilter.MaxFilter(11))
    box = (x0 - 16, y0 - 16, x1 + 16, y1 + 16)
    patch = fill(model.crop(box), hole.crop(box))
    out = model.copy()
    out.paste(patch, box, hole.crop(box))
    op = out.load()
    changed = hole.copy()
    cl = changed.load()
    color, mask, (half_w, up) = lips_patch(ficha, m)
    cpx, ml = color.load(), mask.load()
    (mcx, mcy), mw = m["boca_modelo"]
    sx = mw / m["boca_ficha"][1]
    for y in range(int(mcy - up), int(mcy - up) + mask.height):
        for x in range(int(mcx - half_w * sx) - 1, int(mcx + half_w * sx) + 2):
            sxp, syp = half_w + (x - mcx) / sx, y - (mcy - up)
            if not (0 <= sxp < mask.width - 1 and 0 <= syp < mask.height - 1):
                continue
            ix, iy = int(sxp), int(syp)
            tx, ty = sxp - ix, syp - iy
            a = ((ml[ix, iy] * (1 - tx) + ml[ix + 1, iy] * tx) * (1 - ty)
                 + (ml[ix, iy + 1] * (1 - tx) + ml[ix + 1, iy + 1] * tx) * ty) / 255
            if a <= 0.01:
                continue
            col = bilinear(cpx, sxp, syp, mask.width, mask.height)
            old = op[x, y]
            op[x, y] = tuple(round(old[j] * (1 - a) + col[j] * a) for j in range(3))
            cl[x, y] = max(cl[x, y], int(255 * a))
    return out, changed


# --- Todo junto ------------------------------------------------------------------------------------------------------

def under_hair(out: Image.Image, hair: Image.Image, m: dict, uppers, lowers) -> Image.Image:
    """La cara corregida donde, mirando de frente, la tapa el pelo (RGBA; la transparencia dice dónde vale). Debajo
    de un mechón la piel del modelo sigue con su dibujo viejo (la punta de un ojo, la cola de una ceja) y al girar a
    Tiny asomaba. Como los rasgos nuevos son simétricos, ahí va el espejo del otro lado de la cara, si de ese lado
    se ve; si no, piel lisa (la de alrededor). Solo alrededor de los ojos y de las cejas."""
    w, h = out.size
    zones = []      # (caja, eje del espejo)
    eye_axis = (m["iris"][0][0][0] + m["iris"][1][0][0]) / 2
    for up, lo in zip(uppers, lowers):
        xs = [q[0] for q in up]
        zones.append(((int(min(xs)) - 46, int(min(q[1] for q in up)) - 50, int(max(xs)) + 47,
                       int(max(q[1] for q in lo)) + 16), eye_axis))
    for x0, y0, x1, y1 in m["cejas_modelo"]:
        zones.append(((x0 - 14, y0 - 12, x1 + 14, y1 + 10), 490.0))
    box = (max(0, min(z[0][0] for z in zones) - 8), max(0, min(z[0][1] for z in zones) - 8),
           min(w, max(z[0][2] for z in zones) + 8), min(h, max(z[0][3] for z in zones) + 8))
    op = out.load()
    covered = hair.point(lambda v: 255 if v >= 128 else 0)
    hp = covered.load()
    # la piel lisa: todo lo que no es piel (pelo, ojos, cejas, pestañas) rellenado con la de alrededor
    unknown = Image.new("L", out.size, 0)
    ul = unknown.load()
    for y in range(box[1], box[3]):
        for x in range(box[0], box[2]):
            q = op[x, y]
            skin = q[0] > 200 and 55 < q[0] - q[1] < 115 and q[1] - q[2] < 45 and lum(q) > 0.66
            if hp[x, y] or not skin:
                ul[x, y] = 255
    unknown = unknown.filter(ImageFilter.MaxFilter(5))
    smooth_skin = fill(out.crop(box), unknown.crop(box))
    sp = smooth_skin.load()
    weight = Image.new("L", out.size, 0)
    draw = ImageDraw.Draw(weight)
    for zb, _axis in zones:
        draw.rectangle((zb[0], zb[1], zb[2] - 1, zb[3] - 1), fill=255)
    weight = weight.filter(ImageFilter.GaussianBlur(3.0))
    wl = weight.load()
    wide = covered.filter(ImageFilter.MaxFilter(3)).load()      # (un px más: el borde del pelo es difuso)
    res = Image.new("RGBA", out.size, (0, 0, 0, 0))
    rp = res.load()
    for zb, axis in zones:
        for y in range(max(box[1], zb[1] - 8), min(box[3], zb[3] + 8)):
            for x in range(max(box[0], zb[0] - 8), min(box[2], zb[2] + 8)):
                if not wide[x, y] or wl[x, y] < 2 or rp[x, y][3] >= wl[x, y]:
                    continue
                mx = 2 * axis - x
                if 1 <= mx < w - 2 and not hp[int(mx), y] and not hp[int(mx) + 1, y]:
                    c = bilinear(op, mx, y, w, h)
                else:
                    c = sp[x - box[0], y - box[1]]
                rp[x, y] = (round(c[0]), round(c[1]), round(c[2]), wl[x, y])
    return res


def not_contour(hair: Image.Image, model: Image.Image, uppers, lowers) -> Image.Image:
    """La máscara del pelo sin el contorno gris del ojo del modelo como vino: pegado a un mechón que cruza la punta
    del ojo, ese gris cae dentro de la máscara y, como el pelo no se toca, quedaba un puntito gris junto al ojo."""
    out = hair.copy()
    hp, px = out.load(), model.load()
    for up, lo in zip(uppers, lowers):
        xs = [q[0] for q in up]
        for y in range(int(min(q[1] for q in up)) - 30, int(max(q[1] for q in lo)) + 12):
            for x in range(int(min(xs)) - 30, int(max(xs)) + 31):
                q = px[x, y]
                if hp[x, y] >= 128 and max(q) - min(q) < 36 and lum(q) < 0.45:
                    hp[x, y] = 0
    return out


def hair_view(m: dict) -> Path:
    """La máscara del pelo de la vista de frente del modelo COMO VINO (pelo_cruda.png, que sale junto con
    frente_cruda.png: TINY_CRUDO=1 + meshy_busto.py). pelo.png es la del modelo ya corregido: usada acá, cada vuelta
    de la cadena se comía un poco más del borde del pelo (lo que una vuelta pintaba de piel, la siguiente ya no lo
    contaba como pelo) y la cola de la ceja y un parche de piel quedaban pintados sobre el pelo de la sien."""
    raw = m["vistas"] / "pelo_cruda.png"
    return raw if raw.exists() else m["vistas"] / "pelo.png"


def features(n: str, upper, lower):
    """La vista de frente del modelo con los tres rasgos rehechos y la máscara de lo que cambió."""
    m = MODELOS[n]
    rgba = Image.open(m["vistas"] / "frente_cruda.png").convert("RGBA")
    model = Image.new("RGB", rgba.size, (255, 255, 255))
    model.paste(rgba, mask=rgba.split()[3])
    hair = Image.open(hair_view(m)).convert("L").resize(rgba.size)
    ficha = Image.open(FICHA).convert("RGB")
    out, c1 = brows(model, ficha, hair, m)
    out, c2 = lips(out, ficha, m)
    prof = iris_profile(ficha, m["iris_ficha"])
    before = out
    uppers, lowers = eye_lines(n)
    hair = not_contour(hair, model, uppers, lowers)
    out = tidy_eyes(out, m["iris"], uppers, lowers, hair)
    out = redraw_eyes(out, prof, m["iris"], uppers, lowers, hair)
    c3 = ImageChops.difference(out, before).convert("L").point(lambda v: 255 if v > 0 else 0)
    # Lo que cambió, con el borde esfumado hacia afuera (unos 5 px más y un degradé): lo corregido va a la textura
    # por texels (bastante más grandes que un px de esta vista) y con el borde neto, de cerca cada parche se veía
    # recortado en escalones contra la piel de al lado. Sobre el pelo no se esfuma (el pelo no se toca).
    changed = ImageChops.lighter(ImageChops.lighter(c1, c2), c3).filter(ImageFilter.MaxFilter(3))
    soft = changed.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(4.0))
    no_hair = ImageChops.invert(hair.point(lambda v: 255 if v >= 128 else 0).filter(ImageFilter.MaxFilter(3)))
    changed = ImageChops.lighter(changed.filter(ImageFilter.GaussianBlur(1.0)), ImageChops.multiply(soft, no_hair))
    return model, ficha, out, changed, prof, under_hair(out, hair, m, uppers, lowers)


def main() -> None:
    n = sys.argv[1] if len(sys.argv) > 1 else "4"
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import build_assets as ba
    face = ba.MESHY_MODELS[f"tiny_meshy{n}"]["face"]
    model, ficha, out, changed, prof, under = features(n, face["upper"], face["lower"])
    m = MODELOS[n]
    rgba = out.convert("RGBA")
    rgba.putalpha(changed)
    rgba.save(m["vistas"] / "rasgos.png")
    under.save(m["vistas"] / "rasgos_bajo_pelo.png")
    box = (330, 190, 650, 480)
    z = 2
    parts = [im.crop(box).resize(((box[2] - box[0]) * z, (box[3] - box[1]) * z), Image.LANCZOS)
             for im in (ficha, model, out)]
    sheet = Image.new("RGB", (sum(p.width for p in parts) + 12, parts[0].height), "white")
    x = 0
    for p in parts:
        sheet.paste(p, (x, 0))
        x += p.width + 6
    sheet.save(m["vistas"] / "rasgos_vista.jpg", quality=92)
    print("rasgos:", m["vistas"] / "rasgos.png", "· cambia", sum(1 for v in changed.get_flattened_data() if v > 8), "px")
    print("perfil del iris, abajo (del borde al centro):",
          [tuple(round(c) for c in prof[0][k]) for k in (50, 47, 44, 40, 36, 32, 28, 20, 5)])
    print("perfil del iris, costados:", [tuple(round(c) for c in prof[1][k]) for k in (50, 47, 44, 40, 36, 32, 28, 20, 5)])


if __name__ == "__main__":
    main()
