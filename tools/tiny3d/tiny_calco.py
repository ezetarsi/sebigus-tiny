"""Tiny en 3D como calco de la ficha técnica (busto): forma tallada desde las siluetas de las
vistas y pintada con las mismas imágenes de la ficha.

Antes: python tools/tiny3d/busto_vistas.py   (recorta las vistas y saca las siluetas)
Uso:   blender -b --factory-startup --python tools/tiny3d/tiny_calco.py
Salida: art_source/tiny3d/tiny_calco.blend, capturas en art_source/tiny3d/renders/calco_*.png y,
para el juego, assets/models/tiny/tiny_busto.glb + tiny_busto.json (las texturas las copia
tools/build_assets.py).

Cómo funciona:
1. Alineación: en cada altura, el centro de la silueta de cada vista depende del centro del
   cuerpo a esa altura y del ángulo de la vista. Con eso se ubica el eje de giro en cada imagen
   y se estima el ángulo real de las vistas de 3/4.
2. Tallado (visual hull): una grilla de cubitos; queda lo que cae dentro de todas las siluetas.
3. Malla: las caras de borde de la grilla, rehechas y suavizadas con Remesh.
4. Pintura: cada vista se proyecta como un mapa UV propio; el material mezcla las imágenes
   según cuánto mira la superficie hacia cada cámara. Sin luces: la ficha ya trae su sombreado.
"""
import json
import math
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "art_source" / "tiny3d" / "busto"
OUT = ROOT / "art_source" / "tiny3d"
RENDERS = OUT / "renders"
GAME = ROOT / "assets" / "models" / "tiny"   # lo que usa el juego
GAME_TRIS = 60000

# Vista -> ángulo de la cámara (grados; 0 = de frente, positivo = cámara hacia +X).
VIEWS = {"frente": 0.0, "tres_cuartos_der": -45.0, "perfil_der": -90.0,
         "tres_cuartos_izq": 45.0, "perfil_izq": 90.0}
USE = ("frente", "perfil_der", "perfil_izq")
PRIORITY = {"frente": 6.0}
PROFILE_FROM_Y = (-70.0, -30.0)  # px: los perfiles pintan de acá hacia atrás (la cara está más adelante)
# Piso del peso del frente (dot·a + b, entre 0 y 1): lo que mira arriba o abajo (bajo el mentón)
# también lo pinta el frente; si no, se mezcla con el relleno y aparece una línea clara.
FRONT_FLOOR = (0.2, 0.06)
FALLBACK = 0.001                 # peso del pelo de relleno donde ninguna vista mira (la espalda)
HEAD_ROW, BODY_ROW = 420, 540   # filas de la vista: arriba alineada por los ojos, abajo por el torso
TORSO_ROW = 980                  # desde acá ya no hay pelo en las siluetas
PRIOR_N = 2.4                    # forma de la cabeza: superelipse (2 = elipse, más = más cuadrada)
PRIOR_ROWS = (900, 1060)         # filas donde la forma redondeada se apaga (debajo ya no hay pelo)
PRIOR_WIN, PRIOR_AVG = 45, 35    # suavizado en altura de los contornos (filas)
DOME = 44                        # px de cúpula arriba de la cabeza (múltiplo de VOXEL)
# Tallado por partes (ver sculpt): forma de cada parte y medidas en px de la ficha.
HEAD_N, HAIR_N, BODY_N = 2.3, 2.4, 2.6   # exponentes de los cortes (2 = elipse, más = más cuadrado)
HEAD_DEPTH = 1.9                 # profundidad del cráneo / medio ancho de la cara
SKULL_TOP = 18                   # fila donde empieza el cráneo (arriba es pelo)
BUMP_ROWS = 28                   # salientes del perfil más angostas que esto son nariz, labios o mentón
HAIR_SIDE_MIN = -30.0            # a la altura de la cara, el pelo nunca más adelante que esto
CURL_GAP = 48                    # filas: huecos entre rulos que se tapan al tallar (ver close_rows)
OUTER_WIN, OUTER_AVG = 40, 30    # contorno de afuera suave para tallar (ver outer_fill)
OUTER_FROM = (220, 320)          # filas donde el relleno del contorno empieza de a poco (arriba la cabeza ya es redonda)
SHOULDER = (40, 170)             # filas debajo del mentón donde el cuerpo pasa del ancho del cuello al de los hombros
SMOOTH_Z = 4                     # cubitos: suavizado en altura de la forma debajo del mentón (sin escalones)
CAP_FADE = 100                   # filas en las que el flequillo pasa de la frente al pelo de los costados
BELOW_CHIN = (10, 60)            # filas debajo del mentón donde los perfiles pasan a valer en todos lados
META: dict = {}                  # datos que calcula el tallado (fila del mentón) para el material y el juego
VOXEL = 4          # px de la ficha por cubito
PX = 0.0006        # metros por px de la ficha (el busto queda de ~0,83 m)
HAIR = "FACBA7"


def srgb(hexstr: str) -> tuple:
    c = [int(hexstr[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c], 1.0)


def load(path: Path) -> np.ndarray:
    img = bpy.data.images.load(str(path))
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    return img, a.reshape(h, w, 4)[::-1]  # filas de arriba hacia abajo, como en la ficha


def extents(mask: np.ndarray):
    has = mask.any(1)
    first = mask.argmax(1)
    last = mask.shape[1] - 1 - mask[:, ::-1].argmax(1)
    return has, first.astype(float), last.astype(float)


def align(masks: dict, info: dict):
    """Para cada vista y cada fila de la imagen: dónde cae el eje de giro (px) y el ángulo.

    La ficha es una imagen generada y en las vistas de 3/4 la cabeza gira más que el cuerpo,
    así que la cabeza se alinea con los ojos y el cuerpo con el torso; en el cuello se mezclan.
    """
    h = next(iter(masks.values())).shape[0]
    rows = np.arange(80, h - 60, 4)
    body_i = rows > TORSO_ROW   # debajo de donde termina el pelo: solo torso
    cen = {}
    for name, m in masks.items():
        has, a, b = extents(m)
        cen[name] = ((a + b) / 2)[rows]

    # Cuerpo: centros del torso.
    a0 = cen["frente"][body_i].mean()
    xc = cen["frente"] - a0
    d = cen["perfil_izq"] - cen["perfil_der"]
    a_pl_minus_pr = d[body_i].mean()
    a_pl_plus_pr = (cen["perfil_der"] + cen["perfil_izq"])[body_i].mean()
    body = {"frente": (a0, 0.0), "perfil_der": ((a_pl_plus_pr - a_pl_minus_pr) / 2, -90.0),
            "perfil_izq": ((a_pl_plus_pr + a_pl_minus_pr) / 2, 90.0)}
    yc = (d - a_pl_minus_pr) / 2
    for name, sign in (("tres_cuartos_der", -1), ("tres_cuartos_izq", 1)):
        best = None
        for deg in np.arange(10, 61, 1.0):
            t = math.radians(deg * sign)
            pred = (math.cos(t) * xc + math.sin(t) * yc)[body_i]
            a = (cen[name][body_i] - pred).mean()
            err = ((cen[name][body_i] - pred - a) ** 2).mean()
            if best is None or err < best[0]:
                best = (err, a, deg * sign)
        body[name] = (best[1], best[2])

    # La cabeza en 3/4 se alinea con los ojos (gira más que el cuerpo). De frente y de perfil
    # la cabeza y el cuerpo coinciden, así que se usa el mismo eje.
    fe = sorted(info["frente"]["ojos"])
    df = fe[1][0] - fe[0][0]
    ye = np.mean([body["perfil_der"][0] - info["perfil_der"]["ojos"][0][0],
                  info["perfil_izq"]["ojos"][0][0] - body["perfil_izq"][0]])
    xe = (fe[0][0] + fe[1][0]) / 2 - body["frente"][0]
    head = {k: body[k] for k in ("frente", "perfil_der", "perfil_izq")}
    for name, sign in (("tres_cuartos_der", -1), ("tres_cuartos_izq", 1)):
        e = sorted(info[name]["ojos"])
        t = sign * math.acos(min(1.0, (e[1][0] - e[0][0]) / df))
        mid = (e[0][0] + e[1][0]) / 2
        head[name] = (mid - xe * math.cos(t) - ye * math.sin(t), math.degrees(t))

    axis, angle = {}, {}
    k = np.clip((np.arange(h) - HEAD_ROW) / (BODY_ROW - HEAD_ROW), 0, 1)
    for name in masks:
        (ah, th), (ab, tb) = head[name], body[name]
        axis[name] = ah + (ab - ah) * k
        angle[name] = np.radians(th + (tb - th) * k)
        print(f"{name}: cabeza eje {ah:.0f} px, {th:.0f}°  |  cuerpo eje {ab:.0f} px, {tb:.0f}°")
    return axis, angle


def carve(masks: dict, axis: dict, angle: dict, info: dict | None = None):
    h = next(iter(masks.values())).shape[0]
    xs = np.arange(-560, 561, VOXEL, dtype=float)
    ys = np.arange(-480, 481, VOXEL, dtype=float)
    rows = np.arange(-DOME, h, VOXEL)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    occ = np.ones((len(xs), len(ys), len(rows)), bool)
    form = sculpt(masks, axis, info) if info is not None and "frente" in masks else None
    for k, r in enumerate(rows):
        if r < 0:
            continue  # el domo se arma después, desde la primera fila
        sl = occ[:, :, k]
        for name, m in masks.items():
            t = angle[name][r]
            col = np.rint(axis[name][r] + X * math.cos(t) + Y * math.sin(t)).astype(int)
            ok = (col >= 0) & (col < m.shape[1])
            sl &= ok & m[r][np.clip(col, 0, m.shape[1] - 1)]
        if form is not None:
            sl &= form(r, X, Y)
    # Debajo del mentón, la forma se suaviza en altura (promedio de ±SMOOTH_Z cubitos): los cambios de
    # una fila a otra (rulos, hombros) quedan como rampas y no como escalones que al girar se ven.
    if form is not None and SMOOTH_Z:
        k0 = int(np.searchsorted(rows, META["menton"] - 20))
        sub = np.pad(occ[:, :, k0:].astype(np.float32), ((0, 0), (0, 0), (SMOOTH_Z + 1, SMOOTH_Z)), mode="edge")
        c = np.cumsum(sub, axis=2)
        n = 2 * SMOOTH_Z + 1
        occ[:, :, k0:] = (c[:, :, n:] - c[:, :, :-n]) / n > 0.5
        del sub, c
    # Domo: en la ficha el pelo toca el borde de arriba del cuadro y la coronilla quedaría plana.
    # Arriba de la primera fila se repite su corte, cada vez más chico (como una cúpula).
    k0 = int(np.searchsorted(rows, 0))
    top = occ[:, :, k0]
    if top.any():
        xc, yc = X[top].mean(), Y[top].mean()
        for k in range(k0):
            f = math.sqrt(max(0.0, 1.0 - (rows[k] / DOME) ** 2))
            xi = np.rint(((X - xc) / max(f, 1e-3) + xc - xs[0]) / VOXEL).astype(int)
            yi = np.rint(((Y - yc) / max(f, 1e-3) + yc - ys[0]) / VOXEL).astype(int)
            ok = (xi >= 0) & (xi < len(xs)) & (yi >= 0) & (yi < len(ys)) & (f > 0.05)
            occ[:, :, k] = ok & top[np.clip(xi, 0, len(xs) - 1), np.clip(yi, 0, len(ys) - 1)]
    print("cubitos llenos:", int(occ.sum()))
    return occ, xs, ys, rows


def superellipse(X, Y, xc, rx, y_front, y_back, n):
    """Corte ovalado (superelipse) entre y_front (adelante) e y_back, de medio ancho rx."""
    yc, ry = (y_front + y_back) / 2, max((y_back - y_front) / 2, 1.0)
    return (np.abs(X - xc) / max(rx, 1.0)) ** n + (np.abs(Y - yc) / ry) ** n <= 1.0


def smooth_rows(v, half):
    k = np.ones(2 * half + 1) / (2 * half + 1)
    return np.convolve(np.pad(v, half, mode="edge"), k, mode="valid")


def close_rows(mask: np.ndarray, k: int) -> np.ndarray:
    """Cierre vertical: tapa los huecos horizontales de hasta 2k filas (entre rulo y rulo). Si no,
    cada rulo del borde se estira hacia atrás por separado y al girar se ve como una hoja suelta."""
    m = np.pad(mask, ((k, k), (0, 0)))  # afuera de la imagen no hay nada (si no, la coronilla crece)
    grown = m.copy()
    for s in range(1, k + 1):
        grown[s:] |= m[:-s]
        grown[:-s] |= m[s:]
    closed = grown.copy()
    for s in range(1, k + 1):
        closed[s:] &= grown[:-s]
        closed[:-s] &= grown[s:]
        closed[:s] = False
        closed[-s:] = False
    return mask | closed[k:-k]


def outer_fill(mask: np.ndarray, from_rows: tuple) -> np.ndarray:
    """Rellena las entradas del contorno de afuera (entre rulo y rulo) hasta un contorno suave en
    altura (lo más afuera de ±OUTER_WIN filas, promediado). Si el volumen sigue cada rulo, sus costados
    quedan como escalones finitos y, al girar, se ven rayas horizontales; con el contorno suave el
    costado es parejo. Lo que sobra de frente lo esconde el juego (no dibuja fuera de la silueta)."""
    h = mask.shape[0]
    idx = np.arange(h)
    has, a, b = extents(mask)
    if not has.any():
        return mask
    a = np.interp(idx, idx[has], a[has])
    b = np.interp(idx, idx[has], b[has])

    def env(v, outer):
        pad = np.pad(v, OUTER_WIN, mode="edge")
        win = np.lib.stride_tricks.sliding_window_view(pad, 2 * OUTER_WIN + 1)
        e = smooth_rows(win.min(1) if outer < 0 else win.max(1), OUTER_AVG)
        return np.minimum(e, v) if outer < 0 else np.maximum(e, v)

    ea, eb = env(a, -1), env(b, 1)
    k = np.clip((idx - from_rows[0]) / (from_rows[1] - from_rows[0]), 0, 1)  # empieza de a poco
    ea, eb = a + (ea - a) * k, b + (eb - b) * k
    out = mask.copy()
    for r in range(max(0, from_rows[0]), h):
        if has[r]:
            out[r, int(math.floor(ea[r])):int(a[r])] = True
            out[r, int(b[r]) + 1:int(math.ceil(eb[r])) + 1] = True
    return out


def zone_mask(file: str, channel: int, h: int, w: int) -> np.ndarray:
    """Una zona de assets/models/tiny (media resolución) llevada al tamaño de la vista de frente."""
    _, a = load(GAME / file)
    m = np.repeat(np.repeat(a[..., channel] > 0.5, 2, 0), 2, 1)
    out = np.zeros((h, w), bool)
    out[:min(h, m.shape[0]), :min(w, m.shape[1])] = m[:h, :w]
    return out


def sculpt(masks: dict, axis: dict, info: dict):
    """Forma de Tiny esculpida por partes, con la ficha como guía de medidas.

    Cruzar solo las siluetas deja la cara como una tabla (el contorno del perfil estirado a lo
    ancho) y el pelo de los costados al nivel de la cara: al girar parece un cartón. Acá cada fila
    es la unión de partes con forma propia:
    - cabeza: corte ovalado del ancho real de la cara en esa fila (zona de piel de la ficha), con
      la frente y el mentón del perfil; la cara se curva hacia atrás a los costados;
    - nariz, labios y mentón: una cresta angosta en el centro, con el perfil exacto;
    - ojos apenas hundidos;
    - pelo: cáscara alrededor de la cabeza que a los costados queda a la altura de las orejas,
      más un casquete arriba (coronilla y flequillo) y los mechones sobre los hombros;
    - cuello, torso y brazos: del ancho de lo que no es pelo en cada fila.
    Después se cruza con las siluetas (la vista de frente sigue siendo exacta).
    Devuelve una función (fila, X, Y) -> qué cubitos de esa fila están adentro."""
    h, w = masks["frente"].shape
    idx = np.arange(h)
    ax, ad, ai = axis["frente"][0], axis["perfil_der"][0], axis["perfil_izq"][0]
    has_f, a_f, b_f = extents(masks["frente"])
    has_d, a_d, b_d = extents(masks["perfil_der"])
    has_i, a_i, b_i = extents(masks["perfil_izq"])
    y_front = np.maximum(ad - b_d, a_i - ai)
    y_back = np.minimum(ad - a_d, b_i - ai)
    ok = has_f & has_d & has_i & (y_back > y_front)
    x0, x1 = a_f - ax, b_f - ax
    for v in (x0, x1, y_front, y_back):
        v[:] = np.interp(idx, idx[ok], v[ok])

    face = zone_mask("zonas.png", 3, h, w)
    hair = zone_mask("zonas2.png", 2, h, w)
    eye_row = int(np.mean([e[1] for e in info["frente"]["ojos"]]))
    eye_dx = abs(info["frente"]["ojos"][1][0] - info["frente"]["ojos"][0][0]) / 2
    # Mentón: donde el perfil, debajo de la boca, se va de golpe hacia atrás (el cuello).
    look = np.arange(eye_row + 110, eye_row + 230)
    chin = int(look[np.argmax(y_front[look + 8] - y_front[look])])

    # Cabeza: ancho de la cara por fila (piel), cráneo arriba de los ojos y cúpula en la coronilla.
    hf, fa, fb = extents(face)
    f_hw = np.where(hf, (fb - fa) / 2, 0.0)
    f_xc = np.median(((fa + fb) / 2 - ax)[eye_row - 20:eye_row + 20])
    skull = float(f_hw[eye_row - 30:eye_row + 30].max())
    head_hw = np.zeros(h)
    head_hw[:eye_row] = skull
    head_hw[eye_row:chin + 1] = np.maximum(f_hw[eye_row:chin + 1], 30.0)
    head_hw = smooth_rows(head_hw, 6)
    dome_end = eye_row - 80
    t = np.clip((dome_end - idx) / max(dome_end - SKULL_TOP, 1), 0, 1)
    head_hw = np.where(idx < dome_end, skull * np.sqrt(np.clip(1 - t ** 2, 0, 1)), head_hw)
    head_hw[chin + 1:] = 0.0
    # Frente de la cara sin nariz, labios ni mentón (se sacan las salientes angostas del perfil).
    u = -y_front
    pad = np.pad(u, BUMP_ROWS, mode="edge")
    win = np.lib.stride_tricks.sliding_window_view(pad, 2 * BUMP_ROWS + 1)
    u = np.pad(win.min(1), BUMP_ROWS, mode="edge")
    u = np.lib.stride_tricks.sliding_window_view(u, 2 * BUMP_ROWS + 1).max(1)
    y_base = smooth_rows(-u, 6)
    head_back = np.minimum(y_base + HEAD_DEPTH * skull, y_back - 20)

    # Pelo: contornos suavizados en altura (lo más afuera de una ventana, promediado).
    def envelope(v, outer):
        pad = np.pad(v, PRIOR_WIN, mode="edge")
        win = np.lib.stride_tricks.sliding_window_view(pad, 2 * PRIOR_WIN + 1)
        return smooth_rows(win.min(1) if outer < 0 else win.max(1), PRIOR_AVG)

    hx0, hx1, hback = envelope(x0, -1), envelope(x1, 1), envelope(y_back, 1)
    hair_rows = np.nonzero(hair.any(1))[0]
    hair_end = int(hair_rows.max()) if len(hair_rows) else chin
    # Adelante del pelo: donde empieza el pelo en los perfiles (detrás de la oreja a la altura de
    # la cara; sobre los hombros, más adelante). Con la fila más atrás de los dos perfiles.
    fronts = []
    for name, sign in (("perfil_der", -1), ("perfil_izq", 1)):
        _, img = load(SRC / f"{name}.png")
        r_, g_, b_ = img[..., 0], img[..., 1], img[..., 2]
        hm = masks[name] & (r_ > 0.43) & (g_ - b_ > 0.1) & (r_ - b_ > 0.16)
        has, a, b = extents(hm)
        y = (axis[name][0] - b) if sign < 0 else (a - axis[name][0])
        y = np.where(has, y, np.nan)
        ok_y = ~np.isnan(y)
        fronts.append(np.interp(idx, idx[ok_y], y[ok_y]))
    hair_front = np.maximum(*fronts)
    pad = np.pad(hair_front, 15, mode="edge")
    hair_front = smooth_rows(np.lib.stride_tricks.sliding_window_view(pad, 31).max(1), 15)
    # Junto a la cara el pelo no va más adelante que HAIR_SIDE_MIN; debajo del mentón cae por delante
    # de los hombros. El cambio se reparte en muchas filas (si no, al girar se ve un corte).
    w_body = np.clip((idx - (chin - 40)) / 170, 0, 1)
    side_front = (1 - w_body) * np.maximum(hair_front, HAIR_SIDE_MIN) + w_body * hair_front - 4
    side_front = smooth_rows(side_front, 30)
    cap_end = eye_row - 60
    cap_hw = skull + 40 * np.clip((cap_end - idx) / 60, 0, 1)  # el casquete se angosta hasta el cráneo

    # Cuerpo: ancho de lo que no es pelo (cuello, hombros, brazos) en cada fila. Los reflejos casi
    # blancos del borde del pelo no cuentan: solo tramos anchos, y en el cuello solo el del centro.
    near_hair = hair.copy()
    for s in range(1, 7):
        near_hair[:, s:] |= hair[:, :-s]
        near_hair[:, :-s] |= hair[:, s:]
        near_hair[s:, :] |= hair[:-s, :]
        near_hair[:-s, :] |= hair[s:, :]
    body_mask = masks["frente"] & ~near_hair
    center = int(round(ax))
    bx0, bx1, hb = np.zeros(h), np.zeros(h), np.zeros(h, bool)
    for r in range(chin - 10, h):
        edges = np.flatnonzero(np.diff(np.concatenate(([0], body_mask[r].astype(np.int8), [0]))))
        starts, ends = edges[0::2], edges[1::2]
        keep = (ends - starts) >= 25
        if r < chin + 60:
            keep &= (starts <= center) & (ends > center)
        if keep.any():
            bx0[r], bx1[r], hb[r] = starts[keep].min() - ax, ends[keep].max() - 1 - ax, True
    rows_b = np.flatnonzero(hb)
    if len(rows_b):
        for v in (bx0, bx1):
            v[rows_b[0]:] = smooth_rows(np.interp(idx, rows_b, v[rows_b])[rows_b[0]:], 8)
        # Hombros: del ancho del cuello al de los hombros de a poco (con la caída del hombro). Si no,
        # el ancho salta de golpe donde termina el cuello y al girar se ve un escalón en el pelo.
        r0, r1 = chin + SHOULDER[0], chin + SHOULDER[1]
        neck0, neck1 = bx0[min(r0, h - 1)], bx1[min(r0, h - 1)]
        k = np.clip((idx - r0) / max(r1 - r0, 1), 0, 1)
        k = 1 - (1 - k) ** 2  # la caída del hombro: rápido al principio, después se aplana
        ramp = (idx >= r0) & (idx < r1)
        bx0[ramp] = (neck0 + (bx0 - neck0) * k)[ramp]
        bx1[ramp] = (neck1 + (bx1 - neck1) * k)[ramp]
    print(f"tallado: ojos fila {eye_row}, mentón {chin}, cráneo {skull:.0f} px, pelo hasta {hair_end}")
    META["menton"] = chin

    def form(r, X, Y):
        out = np.zeros(X.shape, bool)
        if head_hw[r] > 1:
            out |= superellipse(X, Y, f_xc, head_hw[r] * 1.03, y_base[r], head_back[r], HEAD_N)
            if eye_row + 25 <= r <= chin + 4 and y_front[r] < y_base[r] - 3:  # nariz, labios, mentón
                rw = 26 + 40 * float(np.clip((r - 395) / 50, 0, 1))
                k = np.clip(np.abs(X - f_xc) / rw, 0, 1)
                out |= (np.abs(X - f_xc) < rw) & (Y >= y_front[r] + (y_base[r] + 10 - y_front[r]) * k ** 2) \
                    & (Y <= y_base[r] + 40)
            if abs(r - eye_row) < 22:  # ojos apenas hundidos
                for ex in (f_xc - eye_dx, f_xc + eye_dx):
                    d2 = ((X - ex) / 42) ** 2 + ((r - eye_row) / 22) ** 2
                    yc, ry = (y_base[r] + head_back[r]) / 2, (head_back[r] - y_base[r]) / 2
                    rx = head_hw[r] * 1.03
                    front = yc - ry * np.clip(1 - (np.abs(X - f_xc) / rx) ** HEAD_N, 0, 1) ** (1 / HEAD_N)
                    out &= ~((d2 < 1) & (Y < front + 9 * (1 - d2)))
        if r <= hair_end:
            out |= superellipse(X, Y, (hx0[r] + hx1[r]) / 2, (hx1[r] - hx0[r]) / 2 * 1.03 + 2,
                                side_front[r], hback[r] + 2, HAIR_N)
        if r <= cap_end + CAP_FADE:  # coronilla y flequillo; hacia los costados de la cara va quedando atrás
            k = float(np.clip((r - (cap_end - CAP_FADE * 0.4)) / CAP_FADE, 0, 1))
            k = k * k * (3 - 2 * k)
            front = (y_front[r] - 2) * (1 - k) + side_front[r] * k
            out |= superellipse(X, Y, f_xc, cap_hw[r], front, hback[r] + 2, HAIR_N)
        if r >= chin - 10 and bx1[r] > bx0[r]:
            out |= superellipse(X, Y, (bx0[r] + bx1[r]) / 2, (bx1[r] - bx0[r]) / 2 * 1.04 + 2,
                                y_front[r] - 2, y_back[r] + 2, BODY_N)
        return out

    return form


def head_prior(masks: dict, axis: dict):
    """Forma redondeada para la cabeza (superelipse por fila).

    Con solo frente y perfiles, el tallado deja el corte de cada fila casi rectangular: el pelo de
    los costados queda como una pared plana a la altura de la cara y, debajo del mentón, salta de
    golpe hacia atrás (al girar se ve como un corte en el cuello). Acá se redondea cada fila con
    una superelipse que abarca los contornos de la fila suavizados en altura (lo más afuera de
    ±PRIOR_WIN filas, promediado), así nunca recorta lo que se ve de frente ni de perfil."""
    h = masks["frente"].shape[0]
    has_f, a_f, b_f = extents(masks["frente"])
    has_d, a_d, b_d = extents(masks["perfil_der"])
    has_i, a_i, b_i = extents(masks["perfil_izq"])
    x0, x1 = a_f - axis["frente"], b_f - axis["frente"]
    y_lo = np.maximum(axis["perfil_der"] - b_d, a_i - axis["perfil_izq"])   # adelante (y negativo)
    y_hi = np.minimum(axis["perfil_der"] - a_d, b_i - axis["perfil_izq"])   # atrás
    ok = has_f & has_d & has_i & (y_hi > y_lo)
    idx = np.arange(h)
    for v in (x0, x1, y_lo, y_hi):  # filas vacías: el valor de la fila válida más cercana
        v[:] = np.interp(idx, idx[ok], v[ok])

    def envelope(v, outer):
        pad = np.pad(v, PRIOR_WIN, mode="edge")
        win = np.lib.stride_tricks.sliding_window_view(pad, 2 * PRIOR_WIN + 1)
        e = win.min(1) if outer < 0 else win.max(1)
        k = np.ones(2 * PRIOR_AVG + 1) / (2 * PRIOR_AVG + 1)
        return np.convolve(np.pad(e, PRIOR_AVG, mode="edge"), k, mode="valid")

    x0e, x1e = envelope(x0, -1), envelope(x1, 1)
    ylo_e, yhi_e = envelope(y_lo, -1), envelope(y_hi, 1)
    # Exponente: superelipse en la cabeza; hacia el torso se vuelve una caja (deja de recortar).
    t = np.clip((idx - PRIOR_ROWS[0]) / (PRIOR_ROWS[1] - PRIOR_ROWS[0]), 0, 1)
    n = PRIOR_N + (60.0 - PRIOR_N) * t ** 2
    return (n, (x0e + x1e) / 2, (x1e - x0e) / 2 * 1.03 + 2, (ylo_e + yhi_e) / 2, (yhi_e - ylo_e) / 2 * 1.03 + 2)


def voxel_mesh(occ, xs, ys, rows, h):
    """Caras entre cubito lleno y vacío -> malla (en px de la ficha; z hacia arriba)."""
    p = np.pad(occ, 1)
    quads = []
    for axis in range(3):
        diff = np.diff(p.astype(np.int8), axis=axis) != 0
        idx = np.argwhere(diff)
        idx[:, axis] += 1                              # el plano está entre i-1 e i (en la grilla con borde)
        o = [a for a in range(3) if a != axis]
        corners = []
        for du, dv in ((0, 0), (1, 0), (1, 1), (0, 1)):
            c = idx.copy()
            c[:, o[0]] += du
            c[:, o[1]] += dv
            corners.append(c)
        quads.append(np.stack(corners, 1))
    quads = np.concatenate(quads)                      # (n, 4, 3) en índices de esquina
    flat = quads.reshape(-1, 3)
    uniq, inv = np.unique(flat, axis=0, return_inverse=True)
    verts = np.empty((len(uniq), 3))
    verts[:, 0] = xs[0] + (uniq[:, 0] - 1.5) * VOXEL
    verts[:, 1] = ys[0] + (uniq[:, 1] - 1.5) * VOXEL
    verts[:, 2] = h - (rows[0] + (uniq[:, 2] - 1.5) * VOXEL)
    faces = inv.reshape(-1, 4)
    me = bpy.data.meshes.new("calco_cubitos")
    me.from_pydata(verts.tolist(), [], faces.tolist())
    obj = bpy.data.objects.new("calco_cubitos", me)
    bpy.context.scene.collection.objects.link(obj)
    rm = obj.modifiers.new("remesh", "REMESH")
    rm.mode = "VOXEL"
    rm.voxel_size = VOXEL * 0.9
    sm = obj.modifiers.new("suave", "CORRECTIVE_SMOOTH")
    sm.iterations = 30
    sm.smooth_type = "LENGTH_WEIGHTED"
    sm.use_only_smooth = True
    dg = bpy.context.evaluated_depsgraph_get()
    clean = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    bpy.data.objects.remove(obj)
    clean.name = "tiny_busto"
    clean.shade_smooth()
    tiny = bpy.data.objects.new("tiny_busto", clean)
    bpy.context.scene.collection.objects.link(tiny)
    print("vértices:", len(clean.vertices))
    return tiny


def project_uvs(obj, images: dict, axis: dict, angle: dict, h: int):
    me = obj.data
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    loops = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", loops)
    p = co[loops]
    row = np.clip(np.rint(h - p[:, 2]).astype(int), 0, h - 1)
    for name, img in images.items():
        t = angle[name][row]
        col = axis[name][row] + p[:, 0] * np.cos(t) + p[:, 1] * np.sin(t)
        uv = np.stack([col / img.size[0], p[:, 2] / h], 1)
        layer = me.uv_layers.new(name=name)
        layer.data.foreach_set("uv", uv.ravel().astype(np.float32))


def calco_material(images: dict, angles: dict, h: int):
    m = bpy.data.materials.new("calco")
    nt = m.node_tree
    nt.nodes.clear()
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    color_sum = weight_sum = None
    for name, img in images.items():
        t = math.radians(angles[name])
        uvn = nt.nodes.new("ShaderNodeUVMap")
        uvn.uv_map = name
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        tex.extension = "EXTEND"
        nt.links.new(uvn.outputs["UV"], tex.inputs["Vector"])
        dot = nt.nodes.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        nt.links.new(geo.outputs["Normal"], dot.inputs[0])
        dot.inputs[1].default_value = (math.sin(t), -math.cos(t), 0.0)
        pos = nt.nodes.new("ShaderNodeMath")
        pos.operation = "MAXIMUM"
        nt.links.new(dot.outputs["Value"], pos.inputs[0])
        pos.inputs[1].default_value = 0.0
        pw0 = nt.nodes.new("ShaderNodeMath")
        pw0.operation = "POWER"
        nt.links.new(pos.outputs[0], pw0.inputs[0])
        pw0.inputs[1].default_value = 8.0
        pw = nt.nodes.new("ShaderNodeMath")  # el frente manda: es la vista con más detalle
        pw.operation = "MULTIPLY"
        nt.links.new(pw0.outputs[0], pw.inputs[0])
        pw.inputs[1].default_value = PRIORITY.get(name, 1.0)
        if name == "frente":
            # Lo que mira arriba o abajo (bajo la nariz, la pera) también lo pinta el frente,
            # pero nunca la espalda.
            floor = nt.nodes.new("ShaderNodeMath")
            floor.operation = "MULTIPLY_ADD"
            nt.links.new(dot.outputs["Value"], floor.inputs[0])
            floor.inputs[1].default_value = FRONT_FLOOR[0]
            floor.inputs[2].default_value = FRONT_FLOOR[1]
            floor.use_clamp = True
            both = nt.nodes.new("ShaderNodeMath")
            both.operation = "ADD"
            nt.links.new(pw.outputs[0], both.inputs[0])
            nt.links.new(floor.outputs[0], both.inputs[1])
            pw = both
        else:
            # De perfil solo se pinta lo que está detrás de la cara: la cara de perfil pegada
            # a los costados aparece como "fantasma" al girar. Debajo del mentón no hay cara: ahí
            # el perfil vale en todos lados (si no, los costados se pintan con el frente estirado).
            tco = nt.nodes.new("ShaderNodeTexCoord")
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(tco.outputs["Object"], sep.inputs[0])
            behind = nt.nodes.new("ShaderNodeMapRange")
            behind.inputs["From Min"].default_value = PROFILE_FROM_Y[0]
            behind.inputs["From Max"].default_value = PROFILE_FROM_Y[1]
            nt.links.new(sep.outputs["Y"], behind.inputs["Value"])
            below = nt.nodes.new("ShaderNodeMapRange")
            below.inputs["From Min"].default_value = h - (META["menton"] + BELOW_CHIN[0])
            below.inputs["From Max"].default_value = h - (META["menton"] + BELOW_CHIN[1])
            nt.links.new(sep.outputs["Z"], below.inputs["Value"])
            allowed = nt.nodes.new("ShaderNodeMath")
            allowed.operation = "MAXIMUM"
            nt.links.new(behind.outputs["Result"], allowed.inputs[0])
            nt.links.new(below.outputs["Result"], allowed.inputs[1])
            only_back = nt.nodes.new("ShaderNodeMath")
            only_back.operation = "MULTIPLY"
            nt.links.new(pw.outputs[0], only_back.inputs[0])
            nt.links.new(allowed.outputs[0], only_back.inputs[1])
            pw = only_back
        scaled = nt.nodes.new("ShaderNodeVectorMath")
        scaled.operation = "SCALE"
        nt.links.new(tex.outputs["Color"], scaled.inputs[0])
        nt.links.new(pw.outputs[0], scaled.inputs["Scale"])
        if color_sum is None:
            color_sum, weight_sum = scaled.outputs[0], pw.outputs[0]
        else:
            add = nt.nodes.new("ShaderNodeVectorMath")
            add.operation = "ADD"
            nt.links.new(color_sum, add.inputs[0])
            nt.links.new(scaled.outputs[0], add.inputs[1])
            wadd = nt.nodes.new("ShaderNodeMath")
            wadd.operation = "ADD"
            nt.links.new(weight_sum, wadd.inputs[0])
            nt.links.new(pw.outputs[0], wadd.inputs[1])
            color_sum, weight_sum = add.outputs[0], wadd.outputs[0]
    # Donde ninguna vista mira (la espalda): mechones dorados ondulados hechos con una textura.
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 0.012
    wave.inputs["Distortion"].default_value = 6.0
    wave.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = srgb("C99A6A")
    ramp.color_ramp.elements[1].color = srgb("FFE6C8")
    ramp.color_ramp.elements.new(0.5).color = srgb(HAIR)
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    hair_w = nt.nodes.new("ShaderNodeVectorMath")
    hair_w.operation = "SCALE"
    hair_w.inputs["Scale"].default_value = FALLBACK
    nt.links.new(ramp.outputs["Color"], hair_w.inputs[0])
    fb = nt.nodes.new("ShaderNodeVectorMath")
    fb.operation = "ADD"
    nt.links.new(color_sum, fb.inputs[0])
    nt.links.new(hair_w.outputs[0], fb.inputs[1])
    wfb = nt.nodes.new("ShaderNodeMath")
    wfb.operation = "ADD"
    nt.links.new(weight_sum, wfb.inputs[0])
    wfb.inputs[1].default_value = FALLBACK
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "DIVIDE"
    inv.inputs[0].default_value = 1.0
    nt.links.new(wfb.outputs[0], inv.inputs[1])
    final = nt.nodes.new("ShaderNodeVectorMath")
    final.operation = "SCALE"
    nt.links.new(fb.outputs[0], final.inputs[0])
    nt.links.new(inv.outputs[0], final.inputs["Scale"])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(final.outputs[0], em.inputs["Color"])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def render(obj, h: int, views: dict):
    sc = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            sc.render.engine = eng
            break
        except TypeError:
            continue
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = 560, 700
    world = bpy.data.worlds.new("fondo")
    sc.world = world
    world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    pivot = bpy.data.objects.new("pivote", None)
    sc.collection.objects.link(pivot)
    pivot.location = (0, 0, (h + DOME) * PX / 2)
    cam = bpy.data.objects.new("camara", bpy.data.cameras.new("camara"))
    sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = (h + DOME) * PX * 1.04
    cam.parent = pivot
    cam.location = (0, -3, 0)
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.camera = cam
    RENDERS.mkdir(parents=True, exist_ok=True)
    for name, ang in views.items():
        pivot.rotation_euler = (0, 0, math.radians(ang))
        sc.render.filepath = str(RENDERS / f"calco_{name}.png")
        bpy.ops.render.render(write_still=True)


def bake_views(me, arrays: dict, axis: dict, h: int):
    """Para cada vértice: qué vistas de la ficha lo ven de verdad (sin algo delante) y un color de
    relleno. Proyectar una vista sobre lo que ella no ve pinta lo que tiene delante (el brazo sobre el
    pelo de atrás, la cara de perfil sobre el pelo); con esto el juego no lo hace. Lo que ninguna
    vista ve toma el color de sus vecinos (se "esparce" desde lo que sí se ve).
    Devuelve (visibilidad Nx3: frente, perfil derecho, perfil izquierdo; color Nx3 en sRGB)."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    nor = np.empty(n * 3)
    me.vertices.foreach_get("normal", nor)
    nor = nor.reshape(-1, 3)
    bvh = BVHTree.FromPolygons([Vector(c) for c in co], [tuple(p.vertices) for p in me.polygons])
    dirs = [Vector((0, -1, 0)), Vector((-1, 0, 0)), Vector((1, 0, 0))]  # hacia cada cámara
    up = Vector((0, 0, 1))
    vis = np.zeros((n, 3))
    for i in range(n):
        c, nv = Vector(co[i]), Vector(nor[i])
        for k, d in enumerate(dirs):
            side = d.cross(up)
            free = 0
            for j in (-1.5, 0.0, 1.5):
                hit = bvh.ray_cast(c + nv * 1.2 + d * 0.4 + side * j, d, 5000.0)[0]
                free += hit is None
            vis[i, k] = free / 3.0
    # Vecinos (para suavizar y para esparcir colores).
    e = np.empty(len(me.edges) * 2, int)
    me.edges.foreach_get("vertices", e)
    e = e.reshape(-1, 2)
    deg = np.bincount(e[:, 0], minlength=n) + np.bincount(e[:, 1], minlength=n)

    def neighbor_mean(v):
        out = np.empty_like(v)
        for k in range(v.shape[1]):
            s = np.bincount(e[:, 0], weights=v[e[:, 1], k], minlength=n) + \
                np.bincount(e[:, 1], weights=v[e[:, 0], k], minlength=n)
            out[:, k] = s / np.maximum(deg, 1)
        return out

    for _ in range(2):
        vis = 0.5 * vis + 0.5 * neighbor_mean(vis)

    # Color como en el juego: cada vista pesa según hacia dónde mira la superficie y si la ve.
    x, y, z = co[:, 0], co[:, 1], co[:, 2]
    row = np.rint(h - z)
    row = np.clip(np.where(row < 40, 80 - row, row), 0, h - 1).astype(int)  # arriba la ficha corta el pelo: espejo
    df = -nor[:, 1]
    behind = np.clip((y - PROFILE_FROM_Y[0]) / (PROFILE_FROM_Y[1] - PROFILE_FROM_Y[0]), 0, 1)
    below = np.clip((row - (META["menton"] + BELOW_CHIN[0])) / (BELOW_CHIN[1] - BELOW_CHIN[0]), 0, 1)
    t = np.clip((np.abs(x) - 90) / 40, 0, 1)
    below *= 1 - t * t * (3 - 2 * t)  # solo en el cuello (como el juego)
    behind = np.maximum(behind, below)
    floor = np.clip(df * FRONT_FLOOR[0] + FRONT_FLOOR[1], 0, 1) * (1 - nor[:, 0] ** 2)  # no en los costados
    w = {"frente": (np.maximum(df, 0) ** 8 * PRIORITY["frente"] + floor) * vis[:, 0],
         "perfil_der": np.maximum(-nor[:, 0], 0) ** 8 * behind * vis[:, 1],
         "perfil_izq": np.maximum(nor[:, 0], 0) ** 8 * behind * vis[:, 2]}
    cols = {"frente": axis["frente"][0] + x, "perfil_der": axis["perfil_der"][0] - y,
            "perfil_izq": axis["perfil_izq"][0] + y}
    color = np.zeros((n, 3))
    total = np.zeros(n)
    for name, a in arrays.items():
        cc = np.clip(np.rint(cols[name]), 0, a.shape[1] - 1).astype(int)
        color += a[row, cc, :3] * w[name][:, None]
        total += w[name]
    known = total > 0.02
    color[known] /= total[known, None]
    color[~known] = srgb(HAIR)[:3]
    for _ in range(300):  # lo que no ve nadie: el color de los vecinos
        color[~known] = neighbor_mean(color)[~known]
    print(f"visibilidad: frente {np.mean(vis[:, 0] > 0.5):.0%}, sin vista {np.mean(~known):.0%} de los vértices")
    return vis, color


def export_game(tiny, images: dict, arrays: dict, axis: dict, angle: dict, h: int) -> None:
    """Malla liviana (GLB, sin material) y los datos para que Godot la pinte igual que acá
    (ver scripts/makeup/tiny_calco.gdshader). La malla queda en px de la ficha; la escala va
    en el nodo. Cada vértice lleva qué vistas lo ven (COLOR.a: frente; UV: perfiles) y un color
    de relleno (COLOR.rgb, lineal) para lo que no ve ninguna."""
    GAME.mkdir(parents=True, exist_ok=True)
    tris = sum(len(p.vertices) - 2 for p in tiny.data.polygons)
    dec = tiny.modifiers.new("liviano", "DECIMATE")
    dec.ratio = min(1.0, GAME_TRIS / tris)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tiny.evaluated_get(dg))
    tiny.modifiers.remove(dec)
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    me.materials.clear()
    vis, color = bake_views(me, arrays, axis, h)
    lin = np.where(color <= 0.04045, color / 12.92, ((color + 0.055) / 1.055) ** 2.4)
    attr = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    attr.data.foreach_set("color", np.concatenate([lin, vis[:, :1]], 1).astype(np.float32).ravel())
    me.color_attributes.active_color = attr
    li = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", li)
    uv = me.uv_layers.new(name="vis")
    # El exportador da vuelta la V (glTF tiene el origen arriba): se guarda 1 - v para que llegue v.
    uv.data.foreach_set("uv", np.stack([vis[li, 1], 1.0 - vis[li, 2]], 1).astype(np.float32).ravel())
    game = bpy.data.objects.new("tiny_busto", me)
    bpy.context.scene.collection.objects.link(game)
    bpy.ops.object.select_all(action="DESELECT")
    game.select_set(True)
    bpy.context.view_layer.objects.active = game
    bpy.ops.export_scene.gltf(filepath=str(GAME / "tiny_busto.glb"), export_format="GLB", use_selection=True,
                              export_apply=False, export_materials="NONE", export_texcoords=True,
                              export_vertex_color="ACTIVE", export_yup=True)
    bpy.data.objects.remove(game)
    data = {"px": PX, "alto": h, "perfil_desde_y": PROFILE_FROM_Y, "prioridad_frente": PRIORITY["frente"],
            "piso_frente": FRONT_FLOOR, "relleno": FALLBACK, "domo": DOME, "visibilidad": True,
            "perfil_bajo_menton": [META["menton"] + BELOW_CHIN[0], META["menton"] + BELOW_CHIN[1]],
            "vistas": {k: {"eje": float(axis[k][0]), "angulo": math.degrees(float(angle[k][0])),
                           "ancho": images[k].size[0]} for k in images}}
    (GAME / "tiny_busto.json").write_text(json.dumps(data, indent=1))
    print(f"exportado: {len(me.polygons)} caras")


def main() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    images, arrays, masks = {}, {}, {}
    for name in VIEWS:
        images[name], arrays[name] = load(SRC / f"textura_{name}.png")
        _, sil = load(SRC / f"silueta_{name}.png")
        masks[name] = sil[..., 0] > 0.5
    h = next(iter(masks.values())).shape[0]
    info = json.loads((SRC / "vistas.json").read_text())
    axis, angle = align(masks, info)
    # Las vistas de 3/4 de la ficha no coinciden del todo con las otras (es una imagen
    # generada): tallar o pintar con ellas deja caras dobles. Se usan frente y perfiles.
    for name in [k for k in VIEWS if k not in USE]:
        masks.pop(name), images.pop(name), arrays.pop(name), axis.pop(name), angle.pop(name)
    masks["frente"] = outer_fill(close_rows(masks["frente"], CURL_GAP), OUTER_FROM)
    occ, xs, ys, rows = carve(masks, axis, angle, info)
    tiny = voxel_mesh(occ, xs, ys, rows, h)
    project_uvs(tiny, images, axis, angle, h)
    head_deg = {k: math.degrees(v[0]) for k, v in angle.items()}
    tiny.data.materials.append(calco_material(images, head_deg, h))
    export_game(tiny, images, arrays, axis, angle, h)
    tiny.scale = (PX, PX, PX)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "tiny_calco.blend"))
    render(tiny, h, {"frente": 0, "tres_cuartos": -30, "perfil": -90, "espalda": 180,
                     "tres_cuartos_izq": 30, "espalda_34": 150, "giro_15": -15, "giro_15_izq": 15})


if __name__ == "__main__":
    main()
