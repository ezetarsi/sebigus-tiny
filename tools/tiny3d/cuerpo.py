"""Cuerpo de Tiny: medidas de la ficha de cuerpo entero y forma hecha con volúmenes que se funden.

Las vistas de cuerpo entero (art_source/tiny3d/frente.png, perfil_der.png, perfil_izq.png; 1921 px)
dan, fila por fila, el ancho del torso, de los brazos y de las piernas (de frente) y el fondo del
cuerpo (de perfil). Se pasan a px del busto (las mismas unidades que la cabeza):
    fila_busto = 310 + (fila - 238) * 1.513      x_busto = (columna - eje) * 1.513
Se corre dentro de Blender (usa tiny_calco para leer las imágenes).
"""
import math

import numpy as np

import sdf
import tiny_calco as TC

FULL = TC.ROOT / "art_source" / "tiny3d"
S = 1.513                       # px del busto por px del cuerpo entero
ROW_EYES = (238, 310)           # fila de los ojos: cuerpo entero, busto


def busto_row(r):
    return ROW_EYES[1] + (np.asarray(r, np.float64) - ROW_EYES[0]) * S


def full_row(b):
    return ROW_EYES[0] + (np.asarray(b, np.float64) - ROW_EYES[1]) / S


def _rgb(name):
    _, a = TC.load(FULL / f"{name}.png")
    return a[..., :3] * 255.0


def classify(a):
    """Figura (lo que no es fondo), pelo, piel y tela (blanca) de una vista de cuerpo entero."""
    white = a.min(2) >= 252.5
    h, w = white.shape
    f = 4
    lw = white[:h // f * f, :w // f * f].reshape(h // f, f, w // f, f).all((1, 3))
    bg = np.zeros_like(lw)
    bg[0], bg[-1], bg[:, 0], bg[:, -1] = lw[0], lw[-1], lw[:, 0], lw[:, -1]
    while True:  # relleno desde el borde (sin scipy): el fondo es el blanco que toca el borde
        nb = bg.copy()
        nb[1:] |= bg[:-1]
        nb[:-1] |= bg[1:]
        nb[:, 1:] |= bg[:, :-1]
        nb[:, :-1] |= bg[:, 1:]
        nb &= lw
        if (nb == bg).all():
            break
        bg = nb
    full = np.ones((h, w), bool)
    full[:h // f * f, :w // f * f] = np.repeat(np.repeat(bg, f, 0), f, 1)
    for _ in range(f + 1):  # el borde fino entre el fondo de baja resolución y la figura
        g = full.copy()
        g[1:] |= full[:-1]
        g[:-1] |= full[1:]
        g[:, 1:] |= full[:, :-1]
        g[:, :-1] |= full[:, 1:]
        full = g & white | full
    fig = ~full
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    sat = a.max(2) - a.min(2)
    # el rubio de la ficha es más amarillo que la piel: (G - B) grande comparado con (R - G)
    hair = fig & (sat > 25) & ((G - B) >= 0.38 * (R - G + 1))
    hair = fig & (box_blur(hair.astype(np.float32), 5) > 0.5)
    cloth = fig & ~hair & (sat < 26) & (a.min(2) > 150)
    return fig, hair, cloth


def box_blur(a, r):
    """Desenfoque de caja (r px) con sumas acumuladas (en Blender no hay scipy)."""
    for axis in (0, 1):
        c = np.cumsum(np.pad(a, [(r + 1, r) if k == axis else (0, 0) for k in range(2)], mode="edge"), axis)
        a = (np.take(c, range(2 * r + 1, c.shape[axis]), axis) -
             np.take(c, range(0, c.shape[axis] - 2 * r - 1), axis)) / (2 * r + 1)
    return a


def runs(row, min_len=4, gap=4):
    """Tramos [a, b] de True en una fila (se unen los huecos chiquitos)."""
    d = np.diff(np.concatenate([[0], row.astype(np.int8), [0]]))
    starts, ends = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0] - 1
    out = []
    for a, b in zip(starts, ends):
        if out and a - out[-1][1] <= gap:
            out[-1][1] = b
        else:
            out.append([a, b])
    return [(a, b) for a, b in out if b - a + 1 >= min_len]


def iris_axis(a):
    """Columna del medio entre los dos iris (vista de frente)."""
    band = a[200:280]
    blue = (band[..., 2] > band[..., 0] + 25) & (band[..., 2] > 90)
    cols = np.nonzero(blue.any(0))[0]
    mid = (cols.min() + cols.max()) / 2
    left = cols[cols < mid]
    right = cols[cols > mid]
    return (left.mean() + right.mean()) / 2, right.mean() - left.mean()


def measure_body(m):
    """Medidas por fila del cuerpo entero (en px del busto). m: medidas de la cabeza (tiny_real)."""
    a = _rgb("frente")
    fig, hair, cloth = classify(a)
    body = fig & ~hair
    axis, eye_gap = iris_axis(a)
    print(f"cuerpo: eje {axis:.1f}, ojos a {eye_gap:.1f} px (x{S} = {eye_gap * S:.0f} px del busto)")
    h = a.shape[0]
    rows = np.arange(h)
    nan = np.full(h, np.nan)
    D = {k: nan.copy() for k in ("torso_l", "torso_r", "armL_in", "armL_out", "armR_in", "armR_out",
                                 "legL_in", "legL_out", "legR_in", "legR_out", "hair_l", "hair_r",
                                 "top", "shorts")}
    ax = int(round(axis))
    # entrepierna: primera fila (debajo de la cintura) con fondo en el eje
    crotch = next(r for r in range(900, h) if not body[r, ax - 2:ax + 3].any() and not body[r + 3, ax - 2:ax + 3].any())
    chin = int(round(full_row(m["chin"])))
    for r in range(chin, h):
        rs = runs(body[r])
        if not rs:
            continue
        f = fig[r].nonzero()[0]
        D["hair_l"][r], D["hair_r"][r] = f.min() - axis, f.max() - axis
        if r < crotch:
            k = min(range(len(rs)), key=lambda i: 0 if rs[i][0] <= ax <= rs[i][1] else min(abs(rs[i][0] - ax), abs(rs[i][1] - ax)))
            D["torso_l"][r], D["torso_r"][r] = rs[k][0] - axis, rs[k][1] - axis
            if k > 0:
                D["armL_out"][r], D["armL_in"][r] = rs[k - 1][0] - axis, rs[k - 1][1] - axis
            if k < len(rs) - 1:
                D["armR_in"][r], D["armR_out"][r] = rs[k + 1][0] - axis, rs[k + 1][1] - axis
            c = cloth[r, ax - 6:ax + 7].mean()
            D["top" if r < (chin + crotch) / 2 else "shorts"][r] = c
        else:
            left = [q for q in rs if q[1] < ax]
            right = [q for q in rs if q[0] > ax]
            if left:
                D["legL_out"][r], D["legL_in"][r] = left[-1][0] - axis, left[-1][1] - axis
                if len(left) > 1:
                    D["armL_out"][r], D["armL_in"][r] = left[-2][0] - axis, left[-2][1] - axis
            if right:
                D["legR_in"][r], D["legR_out"][r] = right[0][0] - axis, right[0][1] - axis
                if len(right) > 1:
                    D["armR_in"][r], D["armR_out"][r] = right[1][0] - axis, right[1][1] - axis
            c = cloth[r, int(axis + np.nan_to_num(D["legR_in"][r] + D["legR_out"][r]) / 2)]
            D["shorts"][r] = float(c)
    # Perfiles: adelante y atrás del cuerpo (sin el pelo) y hasta dónde llega el pelo atrás.
    side = {}
    for name, sgn in (("perfil_der", 1), ("perfil_izq", -1)):
        b = _rgb(name)
        f2, h2, _ = classify(b)
        bd = f2 & ~h2
        front, back, hb = nan.copy(), nan.copy(), nan.copy()
        for r in range(h):
            c = np.nonzero(bd[r])[0]
            if len(c):
                front[r], back[r] = (c.max(), c.min()) if sgn > 0 else (c.min(), c.max())
            c2 = np.nonzero(f2[r])[0]
            if len(c2):
                hb[r] = c2.min() if sgn > 0 else c2.max()
        # alineación con la cabeza: la punta de la nariz cae donde la del busto
        nose_rows = np.arange(250, 300)
        nose = np.nanmax(front[nose_rows]) if sgn > 0 else np.nanmin(front[nose_rows])
        y_nose = float(np.min(m["y_front"][320:420]))
        def to_y(c, nose=nose, sgn=sgn):
            return -(c - nose) * sgn * S + y_nose
        side[name] = (to_y(front), to_y(back), to_y(hb))
    for k in ("front", "back", "hair_back"):
        i = ("front", "back", "hair_back").index(k)
        D[k] = np.nanmean(np.stack([side["perfil_der"][i], side["perfil_izq"][i]]), 0)
    for k in list(D):
        if k not in ("front", "back", "hair_back", "top", "shorts"):
            D[k] = D[k] * S
    D.update(crotch=float(busto_row(crotch)), rows=busto_row(rows), axis=axis, fig=fig, hair=hair, cloth=cloth,
             floor=float(busto_row(np.nonzero(fig.any(1))[0].max())))
    print(f"cuerpo: entrepierna fila {D['crotch']:.0f} del busto; pies {D['floor']:.0f}")
    return D


# --- Forma ---------------------------------------------------------------------------------------
# Todo en px del busto: x a la derecha de la imagen, y hacia atrás (adelante es negativo), z = 1384 - fila.
# Lo que la ficha no deja ver (los hombros detrás del pelo, la espalda) va a mano, con medidas tomadas
# mirando la vista de frente ampliada; el resto sale de las mediciones de arriba.
VOXEL = 4.0
TOP_HEM, SHORTS_TOP, SHORTS_HEM = 979, 1160, 1700   # bordes del top y del short (filas del busto)
NECKLINE = 737                                       # escote: punto más bajo, en el medio
HB = 1384


def fz(row):
    return HB - np.asarray(row, np.float64)


def at_rows(D, key, rows_b):
    r = np.clip(np.round(full_row(rows_b)).astype(int), 0, len(D[key]) - 1)
    return D[key][r]


def series(rows_b, manual, measured=None, lo=None, hi=None, smooth=3):
    """Medida por fila: la tomada a mano (puntos clave) y, entre lo y hi, la medida en la ficha."""
    mr, mv = zip(*manual)
    v = np.interp(rows_b, mr, mv)
    if measured is not None:
        use = (rows_b >= lo) & (rows_b <= hi) & ~np.isnan(measured)
        v = np.where(use, measured, v)
    if smooth:  # mediana (saca las filas mal medidas) y después promedio
        win = np.lib.stride_tricks.sliding_window_view(np.pad(v, smooth + 2, mode="edge"), 2 * smooth + 5)
        v = np.median(win, 1)
        k = 2 * smooth + 1
        v = np.convolve(np.pad(v, smooth, mode="edge"), np.ones(k) / k, mode="valid")
    return v


def shape_data(D, m):
    """Cortes del torso y de las piernas, a partir de las medidas y de los puntos a mano. Arriba, el cuello
    empieza igual que el último corte de la cabeza (así no queda escalón debajo del mentón)."""
    nr, nw, nf, nb = m["neck_ring"]
    # el cuello arranca adentro de la cabeza (fila 404): adelante y a los costados lo tapa la cabeza; atrás llena
    # la nuca (con el cuello desde la 450, entre la nuca y el cráneo quedaba un hueco que se veía de costado)
    tr = np.arange(404, 1531, 6, dtype=np.float64)
    torso = {
        "rows": tr,
        "hw": series(tr, [(450, nw + 3), (nr, nw + 3), (570, 72), (610, 102), (640, 150), (680, 178), (740, 186),
                          (800, 188), (880, 178), (960, 162), (1040, 152), (1100, 156), (1200, 200), (1300, 236),
                          (1400, 258), (1450, 255), (1490, 225), (1530, 140)],
                     -at_rows(D, "torso_l", tr), 1090, 1440),
        # el cuello baja derecho hasta el pecho: la ficha del cuerpo hasta la fila ~600 mide el pelo que cae
        # delante del cuello (97-103), y con un punto a mano en la 565 (104) el cuello hacía una "nuez"
        "front": series(tr, [(450, nf - 3), (nr, nf - 3), (605, -79)], at_rows(D, "front", tr), 605, 1500),
        "back": series(tr, [(450, nb + 3), (nr, nb + 3), (580, nb + 6), (640, 88), (700, 105), (800, 128), (900, 133),
                            (1000, 128), (1100, 122), (1180, 120), (1530, 150)], at_rows(D, "back", tr), 1200, 1500),
    }
    lr = np.arange(1440, 2691, 6, dtype=np.float64)
    out, inn = at_rows(D, "legL_out", lr), at_rows(D, "legL_in", lr)
    first = np.nonzero(~np.isnan(out))[0][0]
    out[:first], inn[:first] = out[first], inn[first]
    f, b = at_rows(D, "front", lr), at_rows(D, "back", lr)
    ank = lr > 2570  # debajo del tobillo el perfil ya es el pie: la pierna sigue igual hasta meterse en él
    i_ank = np.nonzero(ank)[0][0]
    out[ank], inn[ank], f[ank], b[ank] = out[i_ank - 1], inn[i_ank - 1], f[i_ank - 1], b[i_ank - 1]
    legs = {"rows": lr, "cx": series(lr, [(0, 0)], -(out + inn) / 2, 0, 9e9, 4),
            "hw": series(lr, [(0, 0)], (inn - out) / 2, 0, 9e9, 4),
            "cy": series(lr, [(0, 0)], (f + b) / 2, 0, 9e9, 6), "hd": series(lr, [(0, 0)], (b - f) / 2, 0, 9e9, 6)}
    return torso, legs


def arm_points(side):
    """Brazo (hombro a muñeca): puntos (x, y, fila) y radios; side = -1 el de la izquierda de la imagen."""
    pts = [(205, 5, 640), (232, 8, 760), (255, 15, 900), (272, 20, 1060), (297, 15, 1200), (322, 8, 1320),
           (336, 4, 1395)]
    radii = [56, 52, 47, 43, 40, 34, 27]
    return [(side * x, y, float(fz(r))) for x, y, r in pts], radii


def hand_parts(side):
    """Mano relajada: palma mirando al muslo y un poco atrás, dedos apenas doblados, pulgar adelante."""
    wrist = np.array([side * 336.0, 4.0, float(fz(1395))])
    n = np.array([-side * 0.78, 0.62, 0.0])          # hacia donde mira la palma
    w = np.array([-side * 0.62, -0.78, 0.0])         # de meñique a índice (adelante, hacia el cuerpo)
    down = np.array([0.0, 0.0, -1.0])
    parts = [("ell", wrist + down * 52 + n * 2, (w, n, down), (37, 17, 56))]  # palma
    fingers = [(-1.0, 8.0, 88), (-0.33, 9.5, 108), (0.33, 10.0, 116), (1.0, 9.5, 106)]  # meñique ... índice
    for k, (u, r, ln) in enumerate(fingers):
        base = wrist + down * 100 + w * (u * 26) + n * 3
        mid = base + down * ln * 0.55 + n * 6
        tip = mid + down * ln * 0.45 + n * 14
        parts.append(("cone", base, mid, r, r * 0.92))
        parts.append(("cone", mid, tip, r * 0.92, r * 0.75))
    tb = wrist + down * 30 + w * 28 + n * 4
    tm = tb + down * 38 + w * 8 + n * 2
    tt = tm + down * 30 + w * 2 + n * 2
    parts.append(("cone", tb, tm, 14.0, 11.5))
    parts.append(("cone", tm, tt, 11.5, 9.0))
    return parts


def ell_local(X, Y, Z, c, axes, r):
    """Elipsoide con ejes propios (tres vectores unitarios)."""
    px, py, pz = X - c[0], Y - c[1], Z - c[2]
    u = [px * a[0] + py * a[1] + pz * a[2] for a in axes]
    return sdf.ellipsoid(u[0], u[1], u[2], (0, 0, 0), r)


def feet_parts(side, floor):
    zf = float(fz(floor))
    x = side * 94.0
    return [((x, 60, zf + 70), (40, 48, 48)),             # tobillo
            ((x, 82, zf + 38), (38, 46, 36)),             # talón
            ((x + side * 2, -20, zf + 30), (43, 92, 30)),  # empeine
            ((x + side * 4, -128, zf + 20), (49, 58, 21)),  # metatarso
            ((x + side * 4, -172, zf + 14), (45, 32, 15))]  # dedos


def cloth_mask(X, Y, Z, cy):
    """0 = piel, 1 = top, 2 = short (a la altura de cada punto; adelante y atrás distintos)."""
    r = HB - Z
    ax = np.abs(X)
    front = Y < cy
    # top: escote redondo adelante, tiras sobre los hombros, espalda deportiva (en Y) atrás
    neck_f = NECKLINE - 110 * np.clip(ax / 100, 0, 1) ** 2
    strap = (ax > 98) & (ax < 138)
    # sisa: del borde de afuera de la tira (arriba del hombro) baja en curva hasta la axila
    arm_hole = 540 + 320 * np.clip((ax - 138) / 52, 0, 1) ** 0.7
    top_f = (r < TOP_HEM) & (((r > neck_f) & (ax < 98)) | (strap & (r > 540)) | ((ax >= 138) & (r > arm_hole)))
    # espalda deportiva: las tiras bajan en diagonal hasta el medio y abajo la espalda se cierra hasta la axila
    sx = 118 * np.clip((760 - r) / 180, 0, 1)
    back_strap = (np.abs(ax - sx) < 20) & (r > 540)
    back_panel = r > 760 + 100 * np.clip((ax - 40) / 150, 0, 1) ** 1.2
    top_b = (r < TOP_HEM) & (back_panel | back_strap)
    top = np.where(front, top_f, top_b)
    shorts = (r > SHORTS_TOP) & (r < SHORTS_HEM + 12 * np.clip((ax - 60) / 120, 0, 1))
    return np.where(top, 1, np.where(shorts, 2, 0)).astype(np.int8)


def stamp(g, arr, lo, hi, fn, k=0.0):
    """Suma una pieza a arr, calculándola solo en su caja (más un margen para la unión suave)."""
    sl, (X, Y, Z) = g.box(lo, hi)
    if sl is None:
        return
    d = fn(X, Y, Z)
    arr[sl] = sdf.smin(arr[sl], d, k) if k > 0 else np.minimum(arr[sl], d)


def seg_box(a, b, r, margin=36.0):
    a, b = np.asarray(a), np.asarray(b)
    return np.minimum(a, b) - r - margin, np.maximum(a, b) + r + margin


def fields(m, D, torso, legs, g):
    """Distancias del tronco (torso, piernas, pies) y de los brazos, en la grilla."""
    def full():
        return np.full(tuple(g.n), 1e4, np.float32)
    t = torso
    tz = fz(t["rows"])[::-1]
    tcy, thd = ((t["front"] + t["back"]) / 2)[::-1], ((t["back"] - t["front"]) / 2)[::-1]
    T = full()
    stamp(g, T, (-340, -280, tz[0] - 40), (340, 260, tz[-1] + 40),
          lambda X, Y, Z: sdf.slices(X, Y, Z, tz, np.zeros_like(tz), tcy, t["hw"][::-1], thd,
                                     np.interp(tz, fz([600, 520]), [2.25, 2.6])))
    lz = fz(legs["rows"])[::-1]
    L = full()
    for side in (-1, 1):
        stamp(g, L, (side * 140 - 220, -280, lz[0] - 40), (side * 140 + 220, 280, lz[-1] + 40),
              lambda X, Y, Z, s=side: sdf.slices(X, Y, Z, lz, s * legs["cx"][::-1], legs["cy"][::-1],
                                                 legs["hw"][::-1], legs["hd"][::-1], 2.1))
    trunk = sdf.smin(T, L, 40.0)
    del T, L
    Fe = full()
    for side in (-1, 1):
        for c, r in feet_parts(side, D["floor"]):
            stamp(g, Fe, np.array(c) - np.array(r) - 40, np.array(c) + np.array(r) + 40,
                  lambda X, Y, Z, c=c, r=r: sdf.ellipsoid(X, Y, Z, c, r), 34.0)
    zf = float(fz(D["floor"]))
    Fe = sdf.smax(Fe, zf - g.all()[1][2], 6.0)  # planta plana
    trunk = sdf.smin(trunk, Fe, 30.0)
    del Fe
    nav = (0.0, float(np.interp(1138, t["rows"], t["front"])) + 2, float(fz(1138)))  # ombligo: un hoyito
    sl, (X, Y, Z) = g.box(np.array(nav) - 40, np.array(nav) + 40)
    trunk[sl] = sdf.smax(trunk[sl], -sdf.ellipsoid(X, Y, Z, nav, (7, 9, 10)), 5.0)
    A = full()
    for side in (-1, 1):
        arm = full()
        pts, radii = arm_points(side)
        for i in range(len(pts) - 1):
            lo, hi = seg_box(pts[i], pts[i + 1], radii[i])
            stamp(g, arm, lo, hi, lambda X, Y, Z, i=i: sdf.round_cone(X, Y, Z, pts[i], pts[i + 1], radii[i], radii[i + 1]))
        dc, dr = (side * 218.0, 5.0, float(fz(690))), (62.0, 60.0, 88.0)
        stamp(g, arm, np.array(dc) - np.array(dr) - 40, np.array(dc) + np.array(dr) + 40,
              lambda X, Y, Z: sdf.ellipsoid(X, Y, Z, dc, dr), 24.0)
        hand = full()
        for p in hand_parts(side):
            if p[0] == "ell":
                lo, hi = np.array(p[1]) - 80, np.array(p[1]) + 80
                stamp(g, hand, lo, hi, lambda X, Y, Z, p=p: ell_local(X, Y, Z, p[1], p[2], p[3]))
            else:
                lo, hi = seg_box(p[1], p[2], p[3], 20.0)
                stamp(g, hand, lo, hi, lambda X, Y, Z, p=p: sdf.round_cone(X, Y, Z, p[1], p[2], p[3], p[4]), 7.0)
        A = np.minimum(A, sdf.smin(arm, hand, 16.0))
        del arm, hand
    return trunk, A


def head_slab(g, head, rows=(430, 522)):
    """Distancia a la cabeza (2 px para adentro) entre esas filas: debajo del mentón el cuello se funde con
    ella en una curva suave, y lo que queda de esa copia queda escondido adentro de la cabeza."""
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromObject(head, bpy.context.evaluated_depsgraph_get())
    sl, (X, Y, Z) = g.box((-170, -260, float(fz(rows[1] + 12))), (170, 200, float(fz(rows[0] - 12))))
    P = np.stack(np.broadcast_arrays(X, Y, Z), -1).reshape(-1, 3)
    d = np.empty(len(P), np.float32)
    near = bvh.find_nearest
    for i, p in enumerate(P):
        q, n, _, dist = near(Vector(p))
        d[i] = dist if (p[0] - q.x) * n.x + (p[1] - q.y) * n.y + (p[2] - q.z) * n.z >= 0 else -dist
    d = d.reshape(np.broadcast_shapes(X.shape, Y.shape, Z.shape)) + 2.0
    d = np.maximum(d, np.maximum(Z - float(fz(rows[0])), float(fz(rows[1])) - Z))
    return sl, d


def build(m, D, mats, skin_rgb, cloth_rgb, head=None):
    """Cuerpo entero como una sola malla: piel, top y short (con el borde de la tela).

    El color va en los vértices (piel o tela, oscurecido en los huecos: axilas, entrepierna, dedos).
    Con `head`, el cuello se funde con la parte de abajo de la mandíbula.
    """
    import bpy
    torso, legs = shape_data(D, m)
    # arriba llega a la fila 372: el cuello (desde la 404) y la copia de la cabeza que se funde con él (desde la
    # 430) se cierran adentro de la grilla, escondidos en la cabeza
    g = sdf.Grid((-430, -270, float(fz(D["floor"] + 6))), (430, 290, float(fz(372))), VOXEL)
    print(f"cuerpo: grilla {tuple(g.n)} = {np.prod(g.n) / 1e6:.1f} M cubitos")
    trunk, A = fields(m, D, torso, legs, g)
    if head is not None:
        hsl, hd = head_slab(g, head)
        trunk[hsl] = sdf.smin(trunk[hsl], hd, 28.0)   # unión suave: sin el pliegue del borde de la mandíbula
    sl, (X, Y, Z) = g.all()
    zc = fz(torso["rows"])[::-1]
    cyc = ((torso["front"] + torso["back"]) / 2)[::-1]
    cm = cloth_mask(X, Y, Z, np.interp(Z, zc, cyc))
    k_arm = np.where(Z > fz(900), 34.0, 6.0).astype(np.float32)  # el hombro se funde; abajo, brazo suelto
    r_ = HB - Z  # banda elástica: abajo del top y arriba del short, un poco más gruesa
    band = ((cm == 1) & (r_ > TOP_HEM - 40)) | ((cm == 2) & (r_ < SHORTS_TOP + 45))
    g.F = sdf.smin(trunk - np.float32(3.5) * (cm > 0) - np.float32(2.0) * band, A, k_arm).astype(np.float32)
    del trunk, cm
    V, Q = sdf.surface_nets(g.F, g.lo, g.h)
    V = sdf.snap(g, V)
    N = sdf.normals(g, V)
    ao = sdf.occlusion([g], V, N, (6.0, 14.0, 28.0, 48.0))
    near_head = np.clip((fz(560) - V[:, 2]) / 60.0 + 1, 0, 1)  # bajo la mandíbula: la sombra sigue la de la cara
    ao = ao * (1 - 0.45 * near_head) + 0.45 * near_head
    cmv = cloth_mask(V[:, 0], V[:, 1], V[:, 2], np.interp(V[:, 2], zc, cyc))
    on_arm = sdf.trilinear(A, (V - g.lo) / g.h) < 2.0
    cmv = np.where(on_arm & (V[:, 2] < fz(700)), 0, cmv)
    print(f"cuerpo: {len(V)} vértices, {len(Q)} caras")
    me = bpy.data.meshes.new("cuerpo")
    me.from_pydata(V.tolist(), [], Q.tolist())
    me.validate()
    obj = bpy.data.objects.new("cuerpo", me)
    bpy.context.scene.collection.objects.link(obj)
    for mt in mats:
        me.materials.append(mt)
    cq = cmv[Q]
    face_mat = np.where((cq > 0).sum(1) >= 3, 1, 0).astype(np.int32)
    me.polygons.foreach_set("material_index", face_mat)
    col = me.color_attributes.new("color", "FLOAT_COLOR", "POINT")
    base = np.where((cmv > 0)[:, None], np.array(cloth_rgb[:3]), np.array(skin_rgb[:3]))
    rgb = base * (0.55 + 0.45 * ao)[:, None]
    # sombra del mentón sobre el cuello (como en la ficha): adelante y arriba, se va apagando hacia abajo
    row_v = HB - V[:, 2]
    chin = (1 - np.clip((row_v - 500) / 110, 0, 1)) * np.clip(-V[:, 1] / 60 + 0.6, 0, 1) * (row_v > 440)
    rgb = rgb * (1 - 0.12 * chin)[:, None]
    col.data.foreach_set("color", np.concatenate([rgb, np.ones((len(V), 1))], 1).astype(np.float32).ravel())
    me.color_attributes.active_color = col
    me.shade_smooth()
    dec = obj.modifiers.new("menos", "DECIMATE")
    dec.ratio = 0.22
    return obj, g


