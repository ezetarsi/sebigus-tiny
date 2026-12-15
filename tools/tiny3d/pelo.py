"""Pelo de Tiny: una masa con el volumen de la ficha, cubierta de mechones ondulados. Todo con distancias (SDF):
sin bordes de panel ni huecos, y la malla sale cerrada. Se corre dentro de Blender.

v0.14 (Ezequiel: "mejorá bien el pelo"): antes era un casco pegado a la cabeza con mechones que recién se abrían
debajo de los hombros; en la ficha el pelo es una masa grande desde arriba (en la fila 500 mide ±370 de ancho y
llega 380 px detrás del eje). Ahora se arma con lo que muestran las 5 vistas de la ficha:
- Contorno (`Envelope`): en cada fila, hasta dónde llega la figura a cada lado en cada vista (8 direcciones: la
  "función soporte" del corte) y una curva suave que toca esas rectas. El relleno llega hasta INSET px del contorno
  y encima van los mechones de afuera, que tocan el contorno en las crestas de sus ondas en S.
- Lo que cada vista muestra como piel o ropa (`Views`: el pelo de la ficha tiene hebras, la piel es lisa) el pelo
  no lo tapa: en cada vista, nada de pelo delante de esa piel ni afuera de la silueta. Así la línea del pelo, las
  orejas, el cuello y los hombros quedan como en la ficha en las 5 vistas.
"""
import json
import math

import numpy as np

import sdf

HB = 1384
VOXEL = 5.0
INSET = 32.0          # el relleno llega hasta acá adentro del contorno; lo de afuera son los mechones
MARGIN = 3.0          # el pelo puede quedar hasta 3 px delante de la piel que muestra una vista (la toca)
SLOPE, SLOPE_K = 2.0, 0   # (rampa alrededor de la piel de cada vista: sacada, de perfil cortaba los costados)
# Delante de las orejas el relleno no se aleja más de CAP px de la cabeza: las vistas no dicen a qué profundidad
# está ese pelo (de perfil lo tapa el jopo, de frente no se ve) y se armaba una visera sobre la frente y estantes al
# costado de la cara. Arriba de las cejas, del lado del jopo (derecha de la imagen) puede salir más: se enrolla
# delante de la frente.
CAP = (40.0, 115.0, -20.0, 60.0)   # px de la cabeza (frente): a la izquierda de x0, a la derecha de x1
CAP_SIDE = 45.0                    # px de la cabeza al costado de la cara (delante de y_cap)
# y_c por fila: lo de adelante tiene tope (hasta la fila 300: frente y sienes). Más abajo, al costado de la cara, el
# relleno no va delante de las orejas y la mandíbula (front_limit): una cáscara pegada a la cabeza ahí, recortada
# por la piel de perfil, dejaba estantes y placas debajo de la mandíbula.
CAP_ROWS = ([0, 200, 280], [-60, -60, 60])
CORE_END = 890.0      # fila donde termina el relleno (más abajo, solo las puntas de los mechones)
WAVE = (170.0, 34.0, 7.0)    # ondas: largo (filas), amplitud de costado y hacia adentro (px)
HAIR_U = 6.0          # veces que se repite la textura de hebras en una vuelta a la cabeza


def fz(r):
    return HB - np.asarray(r, np.float64)


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, np.float64) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Solid:
    """Lo que el pelo no puede atravesar: la cabeza (distancias calculadas con su malla) y el cuerpo."""

    def __init__(self, head, body_grid, h=8.0):
        import bpy
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        dg = bpy.context.evaluated_depsgraph_get()
        self.bvh = BVHTree.FromObject(head, dg)
        bb = np.array([tuple(c) for c in head.bound_box])
        lo, hi = bb.min(0) - 70, bb.max(0) + 70
        g = sdf.Grid(lo, hi, h)
        _, (X, Y, Z) = g.all()
        P = np.stack(np.broadcast_arrays(X, Y, Z), -1).reshape(-1, 3)
        out = np.empty(len(P), np.float32)
        near = self.bvh.find_nearest
        for i, p in enumerate(P):
            q, n, _, d = near(Vector(p))
            out[i] = d if (p[0] - q.x) * n.x + (p[1] - q.y) * n.y + (p[2] - q.z) * n.z >= 0 else -d
        g.F = out.reshape(tuple(g.n))
        self.head = g
        self.body = body_grid
        f = self.ray((0, -900, fz(300)), (0, 1, 0))[0]
        b = self.ray((0, 900, fz(300)), (0, -1, 0))[0]
        self.cy = (f[1] + b[1]) / 2
        top = self.ray((0, self.cy, 2000), (0, 0, -1))[0]
        self.top_row = HB - top[2]
        print(f"pelo: cabeza de y {f[1]:.0f} a {b[1]:.0f}, tope en la fila {self.top_row:.0f}")

    def ray(self, o, d):
        from mathutils import Vector
        hit, n, _, _ = self.bvh.ray_cast(Vector(o), Vector(d))
        return (np.array(hit) if hit is not None else None), (np.array(n) if n is not None else None)

    def dist(self, P):
        P = np.atleast_2d(P)
        return np.minimum(self.head.sample(P, 200.0), self.body.sample(P, 200.0))

    def grad(self, P, e=3.0):
        g = np.zeros_like(P)
        for d in range(3):
            o = np.zeros(3)
            o[d] = e
            g[:, d] = (self.dist(P + o) - self.dist(P - o)) / (2 * e)
        return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)


# --- Contorno del pelo de la ficha -----------------------------------------------------------------
# En cada fila, cada vista dice hasta dónde llega la figura a cada lado: es la "función soporte" del corte
# horizontal en esa dirección (los dos perfiles miden las mismas dos: adelante y atrás). Una curva suave que
# toca esas 8 rectas (spline periódica de la función soporte) da el contorno del corte, redondeado entre vistas.
# Ejes y giros de la cabeza en todas las filas: con los del cuerpo (los 3/4 giran menos abajo) las vistas se
# contradicen (en la fila 700 lo más ancho tendría que estar a la vez 250 px atrás y 116 adelante); con los de
# la cabeza coinciden, y así se comparan las láminas.
VIEW_AXIS = {"frente": (489.5, 0.0), "tres_cuartos_der": (597.9, -32.4), "perfil_der": (592.1, -90.0),
             "tres_cuartos_izq": (587.5, 20.0), "perfil_izq": (472.0, 90.0)}   # izq: el de la cabeza (cuerpo: 485)
HAIR_TOP = -40.0      # tope del pelo: la ficha lo corta en la fila 0 (arriba sigue como una cúpula)
DOME_FROM = 40        # la cúpula arranca en este corte
ENV_ROWS = (-40, 1100)


def _spline_periodic(x, y, period, xe):
    """Spline cúbica periódica por (x, y), x creciente en [x0, x0 + period): valor y derivada en xe."""
    n = len(x)
    d = np.diff(np.concatenate([x, [x[0] + period]]))
    s = np.diff(np.concatenate([y, [y[0]]])) / d
    A = np.zeros((n, n))
    b = np.zeros(n)
    for i in range(n):
        im = (i - 1) % n
        A[i, im] += d[im]
        A[i, i] += 2 * (d[im] + d[i])
        A[i, (i + 1) % n] += d[i]
        b[i] = 6 * (s[i] - s[im])
    M = np.linalg.solve(A, b)
    xe = np.mod(xe - x[0], period) + x[0]
    i = np.clip(np.searchsorted(x, xe, side="right") - 1, 0, n - 1)
    t = xe - x[i]
    Mi, Mj, di = M[i], M[(i + 1) % n], d[i]
    bi = s[i] - di * (2 * Mi + Mj) / 6
    a3 = (Mj - Mi) / (6 * di)
    return y[i] + bi * t + Mi / 2 * t * t + a3 * t ** 3, bi + Mi * t + 3 * a3 * t * t


def _hull(P):
    """Cápsula convexa (cadena monótona), en sentido antihorario."""
    P = P[np.lexsort((P[:, 1], P[:, 0]))]

    def half(pts):
        h = []
        for p in pts:
            while len(h) >= 2 and ((h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) -
                                   (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0])) <= 0:
                h.pop()
            h.append((float(p[0]), float(p[1])))
        return h
    lo, up = half(P), half(P[::-1])
    return np.array(lo[:-1] + up[:-1])


def _filt(v, med=8, mx=20, avg=15):
    """Por filas: sin picos finos (mediana), lo de más afuera (máximo en una ventana: pasa por las crestas de
    las ondas) y suave."""
    w = np.lib.stride_tricks.sliding_window_view(np.pad(v, med, mode="edge"), 2 * med + 1)
    v = np.median(w, axis=1)
    v = np.lib.stride_tricks.sliding_window_view(np.pad(v, mx, mode="edge"), 2 * mx + 1).max(1)
    k = np.ones(2 * avg + 1) / (2 * avg + 1)
    return np.convolve(np.pad(v, avg, mode="edge"), k, mode="valid")


class Envelope:
    """Contorno de afuera de la figura de la ficha (cabeza, pelo y cuerpo), corte por corte: R[fila, azimut]
    desde el centro c[fila] (azimut 0 = adelante, 90 = derecha de la imagen, 180 = atrás)."""

    def __init__(self, m):
        H = 1384
        self.r0 = ENV_ROWS[0]
        rows = np.arange(ENV_ROWS[0], ENV_ROWS[1] + 1)
        src = np.clip(rows, 0, H - 1)
        sup = []   # (dirección en grados, valores por fila)
        for name, (ax, ang) in VIEW_AXIS.items():
            mk = m["masks"][name]
            has = mk.any(1)
            first = mk.argmax(1).astype(float)
            last = (mk.shape[1] - 1 - mk[:, ::-1].argmax(1)).astype(float)
            idx = np.arange(H)
            first = np.interp(idx, idx[has], first[has])
            last = np.interp(idx, idx[has], last[has])
            sup.append((ang % 360, _filt(last - ax)[src]))
            sup.append(((ang + 180) % 360, _filt(ax - first)[src]))
        psi = np.array([s[0] for s in sup])
        hv = np.stack([s[1] for s in sup], 1)       # (filas, 10)
        keys = np.round(psi, 1)                     # direcciones repetidas (los dos perfiles): promedio
        uniq = np.unique(keys)
        hu = np.stack([hv[:, keys == u].mean(1) for u in uniq], 1)
        xs = np.radians(uniq)
        pe = np.radians(np.arange(0, 360, 0.5))
        az = np.radians(np.arange(360))
        dirs = np.stack([np.sin(az), -np.cos(az)], 1)
        hulls = []
        C = np.zeros((len(rows), 2))
        for i in range(len(rows)):
            h, dh = _spline_periodic(xs, hu[i], 2 * np.pi, pe)
            P = np.stack([h * np.cos(pe) - dh * np.sin(pe), h * np.sin(pe) + dh * np.cos(pe)], 1)
            Q = _hull(P)
            hulls.append(Q)
            C[i] = Q.mean(0)
        k = np.ones(51) / 51   # el centro se mueve suave de una fila a otra
        Cs = np.stack([np.convolve(np.pad(C[:, d], 25, mode="edge"), k, mode="valid") for d in range(2)], 1)
        R = np.stack([self._radial(Q, Cs[i], dirs) for i, Q in enumerate(hulls)])
        # arriba la ficha está cortada (fila 0): cúpula redonda desde el corte de la fila DOME_FROM hasta HAIR_TOP
        # (desde la fila 0 quedaba un pico angosto arriba de la cabeza)
        top = rows < DOME_FROM
        f = np.sqrt(np.clip(1 - ((DOME_FROM - rows[top]) / (DOME_FROM - HAIR_TOP)) ** 2, 0, 1))
        i0 = int(np.nonzero(rows == DOME_FROM)[0][0])
        R[top] = R[i0] * f[:, None]
        Cs[top] = Cs[i0]
        self.rows, self.R, self.C = rows, R, Cs
        self.dR = np.gradient(R, axis=0)

    @staticmethod
    def _radial(Q, c, dirs):
        A = Q - c
        E = np.roll(Q, -1, 0) - Q
        den = dirs[:, None, 0] * E[None, :, 1] - dirs[:, None, 1] * E[None, :, 0]
        den = np.where(np.abs(den) < 1e-9, 1e-9, den)
        t = (A[None, :, 0] * E[None, :, 1] - A[None, :, 1] * E[None, :, 0]) / den
        s = (A[None, :, 0] * dirs[:, None, 1] - A[None, :, 1] * dirs[:, None, 0]) / den
        t = np.where((s >= -1e-6) & (s <= 1 + 1e-6) & (t > 0), t, 0.0)
        return t.max(1)

    def _ri(self, row):
        return np.clip(np.asarray(row, np.float64) - self.r0, 0, len(self.rows) - 1.001)

    def radius(self, az_deg, row):
        """Radio del contorno en ese azimut (grados) y fila (también arreglos que se combinan)."""
        ri = self._ri(row)
        a = np.mod(np.asarray(az_deg, np.float64), 360.0)
        i0, a0 = ri.astype(int), a.astype(int)
        fr, fa = ri - i0, a - a0
        a1 = (a0 + 1) % 360
        R = self.R
        return ((R[i0, a0] * (1 - fa) + R[i0, a1] * fa) * (1 - fr) +
                (R[i0 + 1, a0] * (1 - fa) + R[i0 + 1, a1] * fa) * fr)

    def center(self, row):
        ri = self._ri(row)
        i0 = ri.astype(int)
        fr = (ri - i0)[..., None]
        return self.C[i0] * (1 - fr) + self.C[i0 + 1] * fr

    def point(self, az_deg, row, depth=0.0):
        """Punto a `depth` px adentro del contorno (en horizontal), en ese azimut y fila."""
        c = self.center(row)
        r = float(self.radius(az_deg, row)) - depth
        a = math.radians(az_deg)
        return np.array([c[0] + r * math.sin(a), c[1] - r * math.cos(a), float(fz(row))])

    def dist(self, X, Y, Z):
        """Distancia (aproximada, negativa adentro) al contorno."""
        row = HB - np.asarray(Z, np.float64)
        ri = self._ri(row)
        i0 = ri.astype(int)
        fr = ri - i0
        cx = self.C[i0, 0] * (1 - fr) + self.C[i0 + 1, 0] * fr
        cy = self.C[i0, 1] * (1 - fr) + self.C[i0 + 1, 1] * fr
        dx, dy = X - cx, Y - cy
        rho = np.sqrt(dx * dx + dy * dy)
        az = np.degrees(np.arctan2(dx, -dy))
        Rr = self.radius(az, row)
        slope = self.dR[i0, np.mod(az, 360.0).astype(int)]
        d = (rho - Rr) / np.sqrt(1 + slope * slope)
        return np.maximum(d, HAIR_TOP - row).astype(np.float32)   # arriba del tope: afuera

    def dist_p(self, P):
        return self.dist(P[:, 0], P[:, 1], P[:, 2])

    def grad(self, P, e=3.0):
        g = np.zeros_like(P)
        for d in range(3):
            o = np.zeros(3)
            o[d] = e
            g[:, d] = (self.dist_p(P + o) - self.dist_p(P - o)) / (2 * e)
        return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)

    def project(self, P, depth, it=4):
        """Lleva los puntos a `depth` px adentro del contorno (por la normal)."""
        P = np.array(P, np.float64)
        for _ in range(it):
            P = P - self.grad(P) * (self.dist_p(P) + depth)[:, None]
        return P

    def top_point(self, x, y):
        """Punto del contorno arriba de (x, y) (bajando desde el tope)."""
        rows = np.arange(HAIR_TOP - 20, 700, 2.0)
        P = np.stack([np.full_like(rows, x), np.full_like(rows, y), fz(rows)], 1)
        d = self.dist_p(P)
        i = int(np.argmax(d <= 0))
        if i == 0:
            return P[0]
        t = d[i - 1] / max(d[i - 1] - d[i], 1e-6)
        return P[i - 1] + (P[i] - P[i - 1]) * t


# --- Lo que muestra cada vista: piel y ropa que el pelo no tapa ----------------------------------------
SKIN_SEEDS = {"frente": [(380, 490), (850, 490), (720, 250), (850, 240), (720, 730), (850, 740)],
              "tres_cuartos_der": [(380, 650), (850, 567)],
              "perfil_der": [(380, 690), (850, 592)], "tres_cuartos_izq": [(380, 540), (850, 611)],
              "perfil_izq": [(380, 380), (850, 485)]}        # (fila, columna): la cara y el torso
SKIN_ERODE = {"frente": 2, "perfil_der": 2, "perfil_izq": 2, "tres_cuartos_der": 4, "tres_cuartos_izq": 4}
# Hasta qué fila se respeta la piel de cada vista: de frente toda (cara, orejas, cuello, hombros y brazos); de perfil
# solo la cabeza (cachete, sien, oreja, mandíbula). Con los 3/4 y con los hombros de perfil la talla dejaba
# fragmentos y paredes planas (las vistas no coinciden del todo entre sí ni con el cuerpo).
SKIN_USE = {"frente": 1400, "perfil_der": 480, "perfil_izq": 480, "tres_cuartos_der": -1, "tres_cuartos_izq": -1}
# Delante de qué y (por fila) no hay relleno: detrás del cuello y de la espalda en el medio (|x| < 110), y a los
# costados (|x| > 230, afuera de los hombros) puede venir más adelante (de perfil un mechón pasa delante del cuello)
FRONT_ROWS = [500, 560, 620, 700, 800, 1100]
FRONT_IN = [-400, 60, 90, 110, 120, 120]
FRONT_OUT = [-400, 20, 25, 40, 50, 50]
FRONT_X = (250.0, 320.0)   # "adentro" (detrás de los hombros) hasta |x| 250; "afuera" (al costado de los brazos) desde
# 320. Con el cambio en 110-230, el pelo de arriba de los hombros quedaba delante de ellos y la piel de frente lo
# cortaba en seco: desde abajo se veían estantes planos al costado del cuello.
CORE_BACK = 25.0   # al costado de la cara el relleno queda más atrás que los mechones de adelante (así se ven)


def front_limit(X, row, core=False):
    """y delante de la cual no hay pelo: al costado de la cara (filas 240-600) detrás de las orejas y de la
    mandíbula (60; más afuera, 20: los costados del pelo envuelven un poco), y abajo detrás del cuello y la espalda.
    El relleno (core) va CORE_BACK más atrás que los mechones que pasan por ahí."""
    yi = np.interp(row, FRONT_ROWS, FRONT_IN)
    yo = np.interp(row, FRONT_ROWS, FRONT_OUT)
    low = yi + (yo - yi) * smoothstep(FRONT_X[0], FRONT_X[1], np.abs(X))
    side = 60.0 - 40.0 * smoothstep(160.0, 320.0, np.abs(X)) + (CORE_BACK if core else 0.0)
    w = smoothstep(240.0, 280.0, row) * (1 - smoothstep(540.0, 600.0, row))
    return np.maximum(low, side * w - 400.0 * (1 - w))


SHELL = 18.0   # casco: espesor sobre el cuero cabelludo, arriba de la línea del pelo


def shell_field(solid, g):
    """Casco: una cáscara pegada a la cabeza, arriba de la línea del pelo (que baja por los costados). Tapa el cuero
    cabelludo donde no pasa ningún mechón (las sienes, arriba de las orejas)."""
    lo = np.array([-300.0, -300.0, fz(600)])
    hi = np.array([300.0, 320.0, fz(0)])
    sl, (X, Y, Z) = g.box(lo, hi)
    P = np.stack(np.broadcast_arrays(X, Y, Z), -1).reshape(-1, 3)
    hd = solid.head.sample(P, 200.0).reshape(X.shape[0], Y.shape[1], Z.shape[2])
    row = HB - Z
    az = np.arctan2(X, -(Y - solid.cy))
    back = np.clip(-np.cos(az), 0, 1)
    aa = np.abs(az)
    line = 142 + 88 * smoothstep(0.0, 1.66, aa) + 190 * smoothstep(1.66, 2.1, aa) + 80 * smoothstep(2.1, np.pi, aa)
    t = SHELL * (0.08 + 0.92 * smoothstep(0, 45, line - row)) * (1 + 0.3 * back)
    d = np.abs(hd - (t - 6.0) / 2) - (t + 6.0) / 2   # de 6 px adentro de la cabeza hasta t afuera
    d = sdf.smax(d, (row - line) * 0.8, 12.0)
    return sl, d.astype(np.float32)
# Rasgos con detalle fino (en la ficha parecen pelo): la boca y las orejas, como elipsoides (centro x, y, fila;
# radios; hacia dónde miran: la oreja solo cuenta en las vistas que la ven). Los ojos y las cejas salen de las
# posiciones de los ojos de cada vista (vistas.json).
FEATURES = [((0.0, -145.0, 425.0), (50.0, 20.0, 22.0), None),       # boca
            ((0.0, -170.0, 368.0), (26.0, 30.0, 34.0), None),       # nariz
            ((-160.0, 35.0, 343.0), (16.0, 30.0, 46.0), (-1.0, 0.0)),
            ((160.0, 35.0, 343.0), (16.0, 30.0, 46.0), (1.0, 0.0))]


def _blur(a, r):
    import cuerpo as C
    return C.box_blur(np.asarray(a, np.float32), r)


def _grow(mask, n):
    for _ in range(n):
        g = mask.copy()
        g[1:] |= mask[:-1]
        g[:-1] |= mask[1:]
        g[:, 1:] |= mask[:, :-1]
        g[:, :-1] |= mask[:, 1:]
        mask = g
    return mask


def _flood(mask, start):
    """Lo de `mask` conectado a `start` (relleno por dilatación; en Blender no hay scipy)."""
    reg = start & mask
    while True:
        prev = reg
        for _ in range(16):
            g = reg.copy()
            g[1:] |= reg[:-1]
            g[:-1] |= reg[1:]
            g[:, 1:] |= reg[:, :-1]
            g[:, :-1] |= reg[:, 1:]
            reg = g & mask
        if (reg == prev).all():
            return reg


def skin_mask(rgb, fig, seeds, feat):
    """Piel o ropa de una vista (lo que no es pelo), a media resolución. El pelo de la ficha tiene hebras (mucha
    variación fina de brillo) y la piel y la ropa son lisas; el pelo es una sola masa que toca el borde de arriba
    del cuadro. Piel = lo que no es esa masa, conectado a la cara o al torso (un brillo liso en el medio del pelo
    no cuenta). Los rasgos (`feat`: ojos, cejas, nariz, boca, orejas) tienen detalle fino como el pelo y se tocan
    entre sí y con el pelo de las sienes: se cortan del pelo antes de buscar la masa, y se suman a la piel."""
    L = rgb[..., 0] * 0.3 + rgb[..., 1] * 0.59 + rgb[..., 2] * 0.11
    hp = L - _blur(L, 2)
    sd = np.sqrt(np.maximum(_blur(hp * hp, 6), 0))
    hair = (fig & (_blur((sd > 0.010).astype(np.float32), 12) > 0.42))[::2, ::2]
    hair = _grow(~_grow(~hair, 5), 5)   # sin las líneas finas (el contorno dibujado de la cara, el cuello, la ropa)
    hair &= ~feat
    fig2 = fig[::2, ::2]
    top = np.zeros_like(hair)
    top[:25] = True
    hair_main = _flood(hair, top)
    cand = fig2 & ~hair_main
    start = np.zeros_like(cand)
    for r, c in seeds:
        start[r // 2 - 8:r // 2 + 9, c // 2 - 8:c // 2 + 9] = True
    return _flood(cand, start) | (feat & fig2)


def view_skin(name, rgb, fig, info):
    """skin_mask más los rasgos (ojos con sus cejas, boca, orejas), sin huequitos y un poco achicada."""
    ax, ang = VIEW_AXIS[name]
    a = math.radians(ang)
    rv = (math.cos(a), math.sin(a))
    fv = (-math.sin(a), math.cos(a))
    yy, xx = np.mgrid[0:(fig.shape[0] + 1) // 2, 0:(fig.shape[1] + 1) // 2].astype(np.float32) * 2

    def ell(cx, cy, rx, ry):
        return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 < 1
    feat = np.zeros(xx.shape, bool)
    for ex, ey in info[name]["ojos"]:      # ojo y ceja (la ceja está ~80 px arriba del ojo; sin ella el pelo se
        feat |= ell(ex, ey - 40, 52, 72)   # metía en el hueco de la máscara con la forma de la ceja)
    for c3, r3, nrm in FEATURES:           # la oreja, si mira hacia la cámara o de costado
        if nrm is not None and -(nrm[0] * fv[0] + nrm[1] * fv[1]) < -0.3:
            continue
        u = c3[0] * rv[0] + c3[1] * rv[1]
        rx = max(math.hypot(r3[0] * rv[0], r3[1] * rv[1]), 18.0)
        feat |= ell(ax + u, c3[2], rx, r3[2])
    sk = skin_mask(rgb, fig, SKIN_SEEDS[name], feat)
    sk = ~_grow(~_grow(sk, 3), 3) & fig[::2, ::2]
    # borde suave (el de las hebras es dentado: la línea del pelo salía en sierra y el pelo, arrugado)
    sk = (_blur(sk, 9 if name == "frente" else 4) > 0.5) & fig[::2, ::2]
    return ~_grow(~sk, SKIN_ERODE[name])


def _fill_nan(a, region, it):
    a = a.copy()
    for _ in range(it):
        bad = np.isnan(a) & region
        if not bad.any():
            break
        s = np.zeros_like(a)
        c = np.zeros_like(a)
        for sh in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            b = np.roll(a, sh, (0, 1))
            ok = ~np.isnan(b)
            s += np.where(ok, b, 0)
            c += ok
        fill = bad & (c > 0)
        a[fill] = s[fill] / c[fill]
    return a


class Views:
    """Cada vista de la ficha: su silueta y la piel o ropa que muestra, con la profundidad del modelo (cabeza,
    ojos y cuerpo) detrás de cada píxel de piel. Todo a media resolución (2 px de la ficha)."""

    def __init__(self, m, objs):
        import bpy
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        import tiny_calco as TC
        dg = bpy.context.evaluated_depsgraph_get()
        trees = [BVHTree.FromObject(o, dg) for o in objs]
        info = json.loads((TC.SRC / "vistas.json").read_text())
        self.v = []
        for name, (ax, ang) in VIEW_AXIS.items():
            _, img = TC.load(TC.SRC / f"{name}.png")
            fig = m["masks"][name]
            a = math.radians(ang)
            rv = np.array([math.cos(a), math.sin(a), 0.0])     # derecha de la imagen
            fv = np.array([-math.sin(a), math.cos(a), 0.0])    # hacia adentro de la escena
            sk = view_skin(name, img[..., :3], fig, info)
            near = _grow(sk, 6)
            dep = np.full(sk.shape, np.nan, np.float32)
            ii, jj = np.nonzero(sk)
            fvv = Vector(fv)
            for i, j in zip(ii.tolist(), jj.tolist()):
                u = j * 2 - ax
                o = Vector((rv[0] * u - fv[0] * 1500, rv[1] * u - fv[1] * 1500, HB - i * 2))
                best = None
                for t in trees:
                    hit = t.ray_cast(o, fvv, 3000.0)
                    if hit[0] is not None and (best is None or hit[3] < best):
                        best = hit[3]
                if best is not None:
                    dep[i, j] = best - 1500
            dep = _fill_nan(dep, near, 14)
            # profundidad delante de la cual no puede haber pelo: la de la piel, y alrededor de la piel una rampa
            # (SLOPE px de profundidad por px de costado): los bordes de la piel (arriba y abajo de la oreja, la
            # mandíbula, la línea del pelo) dejan rampas suaves en el pelo y no escalones de un corte recto
            fd = np.where(sk & ~np.isnan(dep), dep - MARGIN, -1e9).astype(np.float32)
            for axis_ in (0, 1):
                src = fd.copy()
                for k in range(1, SLOPE_K + 1):
                    d = SLOPE * 2 * k
                    a_ = [slice(None)] * 2
                    b_ = [slice(None)] * 2
                    a_[axis_], b_[axis_] = slice(k, None), slice(None, -k)
                    fd[tuple(a_)] = np.maximum(fd[tuple(a_)], src[tuple(b_)] - d)
                    fd[tuple(b_)] = np.maximum(fd[tuple(b_)], src[tuple(a_)] - d)
            dsil = (0.5 - _blur(_grow(fig[::2, ::2], 3), 4)) * 16.0
            dskin = np.full(sk.shape, 99.0, np.float32)   # distancia (px de la ficha, hasta 80) a la piel
            m_ = sk.copy()
            dskin[m_] = 0.0
            for k in range(1, 41):
                m2 = _grow(m_, 1)
                dskin[m2 & ~m_] = 2.0 * k
                m_ = m2
            self.v.append({"name": name, "ax": ax, "rv": rv, "fv": fv, "sk": sk, "dep": dep, "fd": fd, "dsil": dsil,
                           "dskin": dskin})
            print(f"pelo: vista {name}: {int(sk.sum())} px de piel")

    def _proj(self, v, X, Y, row):
        u = X * v["rv"][0] + Y * v["rv"][1]
        w = X * v["fv"][0] + Y * v["fv"][1]
        h, wd = v["sk"].shape
        ci = np.clip(np.rint((u + v["ax"]) * 0.5), 0, wd - 1).astype(np.int32)
        ri = np.clip(np.rint(np.asarray(row) * 0.5), 0, h - 1).astype(np.int32)
        ri, ci = np.broadcast_arrays(ri, ci)
        return ri, ci, w

    def skin_dist(self, name, X, Y, Z):
        """Distancia (en la imagen de esa vista) a la piel que muestra: 0 adentro, hasta 80 px."""
        v = next(v for v in self.v if v["name"] == name)
        ri, ci, _ = self._proj(v, X, Y, HB - Z)
        return v["dskin"][ri, ci]

    def keepout(self, X, Y, Z):
        """> 0 donde no puede haber pelo: delante de la piel que muestra alguna vista, o afuera de su silueta."""
        row = HB - Z
        K = None
        for v in self.v:
            ri, ci, w = self._proj(v, X, Y, row)
            k = np.where(row <= SKIN_USE[v["name"]], v["fd"][ri, ci] - w, -1e4)
            k = np.maximum(k, v["dsil"][ri, ci])
            K = k if K is None else np.maximum(K, k)
        return np.maximum(K, -1e4).astype(np.float32)

    def escape(self, P, ext, limit=90.0):
        """Corre de costado (en cada vista) los puntos de un mechón que quedarían delante de la piel."""
        P = np.array(P, np.float64)
        for v in self.v:
            ri, ci, w = self._proj(v, P[:, 0], P[:, 1], HB - P[:, 2])
            dep = v["dep"][ri, ci]
            bad = v["sk"][ri, ci] & ~np.isnan(dep) & (w - ext < dep - MARGIN) & (HB - P[:, 2] <= SKIN_USE[v["name"]])
            for k in np.nonzero(bad)[0]:
                line = v["sk"][ri[k]]
                c0 = int(ci[k])
                left = np.nonzero(~line[:c0])[0]
                right = np.nonzero(~line[c0:])[0]
                dl = (c0 - left[-1]) * 2.0 if len(left) else 1e9
                dr = right[0] * 2.0 if len(right) else 1e9
                du = -dl - ext[k] if dl < dr else dr + ext[k]
                if abs(du) <= limit:
                    P[k, :2] += du * v["rv"][:2]
        return P


# --- Mechones ------------------------------------------------------------------------------------------

def resample(P, step):
    P = np.asarray(P, np.float64)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    n = max(int(s[-1] / step), 2)
    t = np.linspace(0, s[-1], n + 1)
    return np.stack([np.interp(t, s, P[:, d]) for d in range(3)], 1)


def smooth_path(P, it=2):
    P = P.copy()
    for _ in range(it):
        P[1:-1] = 0.25 * P[:-2] + 0.5 * P[1:-1] + 0.25 * P[2:]
    return P


class Lock:
    def __init__(self, P, r, flat, out, layer=1.0, crest=None, fall=None):
        self.P, self.r, self.flat, self.out, self.layer = P, r, flat, out, layer
        n = len(P)
        self.crest = np.full(n, 0.5) if crest is None else crest   # 1 = donde la onda sale hacia afuera
        self.fall = np.zeros(n) if fall is None else fall          # 0 sobre la cabeza, 1 en la caída
        seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
        self.s = np.concatenate([[0], np.cumsum(seg)])


def waypoint(env, w):
    """("top", x, y): arriba de la cabeza; ("az", azimut, fila): sobre el contorno; ("pt", x, y, fila): fijo."""
    if w[0] == "top":
        return env.top_point(w[1], w[2])
    if w[0] == "az":
        return env.point(w[1], w[2])
    return np.array([w[1], w[2], float(fz(w[3]))])


def make_lock(env, views, solid, spec):
    """Camino de un mechón por sus puntos de paso, apoyado sobre el contorno (lo de afuera del mechón lo toca en
    las crestas), con ondas en S desde que deja la coronilla, y corrido de lo que no puede tapar."""
    r0 = spec["r"]
    flat = spec.get("flat", 0.5)
    P = np.array([waypoint(env, w) for w in spec["path"]])
    P = resample(smooth_path(resample(P, 24), 3), 10)
    n = len(P)
    t = np.linspace(0, 1, n)
    r = r0 * (0.42 + 0.58 * smoothstep(0, 0.16, t)) * (1 - 0.68 * smoothstep(0.84, 1.0, t))
    # la raíz, más hundida: en la raya queda un surco (todas las raíces juntas arriba armaban una cresta)
    depth = r * flat + spec.get("depth", 0.0) + 16.0 * (1 - smoothstep(0.0, 0.12, t))
    if spec.get("shell", True):
        P = env.project(P, depth)
        P = smooth_path(P, 2)
        P = env.project(P, depth, 2)
    rows = HB - P[:, 2]
    lam, amp_t, amp_r = WAVE
    w0 = spec.get("wave_from", 160.0)
    fall = smoothstep(w0, w0 + 160, rows)
    th = spec.get("phase", 0.0) + 2 * math.pi * rows / lam
    nrm = env.grad(P) if spec.get("out") is None else np.tile(np.asarray(spec["out"], np.float64), (n, 1))
    tang = np.stack([-nrm[:, 1], nrm[:, 0], np.zeros(n)], 1)
    tang /= np.maximum(np.linalg.norm(tang, axis=1, keepdims=True), 1e-6)
    a_t = spec.get("amp", amp_t) * fall
    a_r = spec.get("amp_r", amp_r) * fall
    P = P + (a_t * np.sin(th))[:, None] * tang - (a_r * (1 - np.cos(th)))[:, None] * nrm
    curl = np.clip((t - 0.86) / 0.14, 0, 1) ** 2   # la punta se curva hacia afuera y para arriba
    P = P + curl[:, None] * (nrm * 26.0 + np.array([0.0, 0.0, 20.0]))
    r = r * (1 + 0.06 * np.sin(th + 1.3))
    need = front_limit(P[:, 0], HB - P[:, 2]) + r * flat + 4 - P[:, 1]   # detrás del cuello y los hombros
    P[:, 1] += np.maximum(need, 0)
    P = smooth_path(P, 2)
    # (correrlos de costado, punto por punto, fuera de la piel que muestra cada vista los dejaba en zigzag y el pelo
    # salía en escalones: los de adelante ya pasan detrás de las orejas, y lo que toque la piel lo recorta la talla)
    for _ in range(4):  # que no atraviese la cabeza ni el cuerpo
        d = solid.dist(P)
        need = r * flat + 3 - d
        bad = need > 0
        if not bad.any():
            break
        P[bad] += solid.grad(P[bad]) * need[bad, None]
        P = smooth_path(P, 1)
    out = env.grad(P) if spec.get("out") is None else nrm
    return Lock(P, r, flat, out, spec.get("layer", 1.0), 0.5 + 0.5 * np.cos(th), fall)


PART_X = -45.0   # la raya: arriba de la cabeza, a la izquierda de la imagen (como en la ficha)


LOCK_R, LOCK_FLAT = 50.0, 0.6     # mechones de afuera: medio ancho y aplastado (más anchos que gruesos)
FALL_R = (72, 86, 100, 114, 128, 142, 156)   # azimut donde cae cada mechón del lado del jopo (derecha de la imagen)
FALL_L = (-72, -86, -100, -114, -128, -142, -156)
FALL_B = (170, -170)                          # atrás, desde la coronilla


def lock_specs(rng):
    """Los mechones de afuera, cada 14° alrededor (abajo), así entre uno y otro queda una canaleta. Del lado del
    jopo (derecha de la imagen) nacen en la raya, pasan por arriba y caen por el costado; el de más adelante es el
    jopo: sube, se enrolla delante de la frente y baja por la sien. Del otro lado bajan derecho por la sien y el
    costado; atrás, desde la coronilla."""
    L = []
    ys = np.linspace(-100, 45, len(FALL_R))
    ear = 106   # a la altura de las orejas (filas 300-450) los mechones pasan detrás de ellas
    for k, a in enumerate(FALL_R):
        if k == 0:
            path = [("top", PART_X, -100), ("az", -5, 60), ("az", 15, 120), ("az", 32, 185), ("az", 62, 250),
                    ("az", ear, 330), ("az", ear + 2, 450), ("az", 84, 620), ("az", 80, 800)]
        else:
            path = [("top", PART_X + 14 + 2 * k, ys[k]), ("top", 25, ys[k] + 12), ("az", max(a - 26, 60), 170),
                    ("az", max(a - 12, ear), 300), ("az", max(a - 4, ear), 450), ("az", a, 620), ("az", a + 3, 800)]
        L.append((path, 965 + 12 * k))
    for k, a in enumerate(FALL_B):
        L.append(([("top", -20 - 10 * k, 75 + 15 * k), ("az", a, 170), ("az", a, 400), ("az", a, 620), ("az", a, 840)],
                  1050 + 10 * k))
    for k, a in enumerate(FALL_L):
        path = [("top", PART_X - 16, ys[k]), ("az", a + 32, 150), ("az", min(a + 14, -70), 250),
                ("az", min(a - 6, -ear), 330), ("az", min(a - 2, -ear), 450), ("az", a, 600), ("az", a - 3, 800)]
        L.append((path, 965 + 12 * k))
    out = []
    for k, (path, tip) in enumerate(L):
        last = path[-1]
        path = path + [("az", last[1] + (last[1] - path[-2][1]) * 0.5, tip)]
        jopo = k == 0
        # fase de las ondas casi igual en los vecinos (cambia de a poco alrededor): como en la ficha, las ondas de
        # los mechones de al lado van juntas y los brillos forman franjas; con fases sueltas quedaba todo grumoso
        az_low = path[-2][1] if path[-2][0] == "az" else 0.0
        out.append({"path": path, "r": 56.0 if jopo else LOCK_R, "flat": 0.65 if jopo else LOCK_FLAT,
                    "phase": math.radians(az_low) * 0.7 + rng.uniform(-0.15, 0.15),
                    "wave_from": 330.0 if jopo else 200.0})
    # los que se ven al costado de la cara (de frente): bajan por delante del pelo de los costados, detrás de las
    # orejas y de la mandíbula, y se van detrás de los hombros
    for side in (-1, 1):
        for k, pts in enumerate((((180, 270), (200, 400), (215, 520), (262, 640), (300, 780), (322, 930)),
                                 ((240, 285), (262, 420), (288, 540), (322, 660), (350, 800), (362, 960)))):
            out.append({"path": [("pt", side * x, 40.0, row) for x, row in pts], "r": 42.0, "flat": 0.55,
                        "shell": False, "out": (0.0, -1.0, 0.0), "wave_from": 300.0,
                        "phase": 0.6 + 1.3 * k + (0.5 if side > 0 else 0.0) + rng.uniform(-0.2, 0.2)})
    return out


def flat_cone(X, Y, Z, a, b, r1, r2, out, flat):
    """Cono redondeado aplastado en la dirección `out` (los mechones son más anchos que gruesos)."""
    mid = (np.asarray(a) + np.asarray(b)) / 2
    k = 1.0 / flat - 1.0
    s = (X - mid[0]) * out[0] + (Y - mid[1]) * out[1] + (Z - mid[2]) * out[2]
    X2, Y2, Z2 = X + k * s * out[0], Y + k * s * out[1], Z + k * s * out[2]

    def tr(p):
        p = np.asarray(p, np.float64)
        q = float((p - mid) @ out)
        return p + k * q * out
    return sdf.round_cone(X2, Y2, Z2, tr(a), tr(b), r1, r2) * flat


U_SCALE, V_SCALE = 260.0, 900.0   # px de pelo por vuelta de la textura de hebras: de costado y a lo largo


def lock_uvs(me, locks):
    """UV de cada cara en el mechón al que pertenece (el que más la contiene): u de costado (las hebras de la
    textura son rayas a lo largo de v) y v a lo largo del camino. Las hebras siguen las ondas de cada mechón y
    el corte entre un mechón y otro cae en la canaleta que los separa (antes u era la vuelta alrededor de la
    cabeza: en las ondas las rayas quedaban como vetas de madera)."""
    from mathutils.kdtree import KDTree
    nv = len(me.vertices)
    V = np.zeros(nv * 3)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3)
    allp = np.concatenate([L.P for L in locks])
    lid = np.concatenate([np.full(len(L.P), i) for i, L in enumerate(locks)])
    rad = np.concatenate([L.r * (0.5 + 0.5 * L.flat) for L in locks])
    kd = KDTree(len(allp))
    for i, p in enumerate(allp):
        kd.insert(p, i)
    kd.balance()
    vl = np.zeros(nv, np.int64)
    for i, p in enumerate(V):
        best, bl = 1e9, 0
        for _, j, d in kd.find_n(p, 10):
            if d - rad[j] < best:
                best, bl = d - rad[j], lid[j]
        vl[i] = bl
    nl = len(me.loops)
    lv = np.zeros(nl, np.int64)
    me.loops.foreach_get("vertex_index", lv)
    start = np.zeros(len(me.polygons), np.int64)
    me.polygons.foreach_get("loop_start", start)
    tot = np.zeros(len(me.polygons), np.int64)
    me.polygons.foreach_get("loop_total", tot)
    face_of = np.repeat(np.arange(len(me.polygons)), tot)
    # cada cara, del mechón de la mayoría de sus vértices
    fl = np.zeros(len(me.polygons), np.int64)
    corner_l = vl[lv]
    for f, (s0, n) in enumerate(zip(start, tot)):
        c = corner_l[s0:s0 + n]
        vals, cnt = np.unique(c, return_counts=True)
        fl[f] = vals[np.argmax(cnt)]
    loop_l = fl[face_of]
    uv = np.zeros((nl, 2), np.float32)
    rng = np.random.default_rng(11)
    offs = rng.uniform(0, 1, len(locks))
    for i, L in enumerate(locks):
        idx = np.nonzero(loop_l == i)[0]
        if not len(idx):
            continue
        A, B = L.P[:-1], L.P[1:]
        AB = B - A
        l2 = np.maximum((AB * AB).sum(1), 1e-9)
        tang = AB / np.sqrt(l2)[:, None]
        o = (L.out[:-1] + L.out[1:]) / 2
        o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)
        side = np.cross(tang, o)
        side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9)
        rr = (L.r[:-1] + L.r[1:]) / 2
        for c0 in range(0, len(idx), 3000):
            ii = idx[c0:c0 + 3000]
            C = V[lv[ii]]
            t = np.clip(((C[:, None, :] - A[None]) * AB[None]).sum(-1) / l2[None], 0, 1)
            Q = A[None] + t[..., None] * AB[None]
            d2 = ((C[:, None, :] - Q) ** 2).sum(-1)
            k = d2.argmin(1)
            r_ = np.arange(len(ii))
            s = L.s[k] + t[r_, k] * np.sqrt(l2[k])
            dq = C - Q[r_, k]
            across = (dq * side[k]).sum(1)
            # (abrir las rayas lejos del mechón hacía rayas nuevas, de costado, donde la onda se aleja del eje)
            uv[ii, 0] = offs[i] + across / U_SCALE
            uv[ii, 1] = s / V_SCALE
    lay = me.uv_layers.new(name="UV")
    lay.data.foreach_set("uv", uv.ravel())
    return vl


def build(m, D, solid, mat, rng=None):
    import bpy
    rng = rng or np.random.default_rng(7)
    env = Envelope(m)
    objs = [bpy.data.objects[n] for n in ("cabeza", "ojo_0", "ojo_1", "cuerpo") if n in bpy.data.objects]
    views = Views(m, objs)
    g = sdf.Grid((-470, -300, fz(1095)), (470, 470, fz(HAIR_TOP - 15)), VOXEL)
    print(f"pelo: grilla {tuple(g.n)} = {np.prod(g.n) / 1e6:.1f} M cubitos")
    _, (X, Y, Z) = g.all()
    for k0 in range(0, g.F.shape[2], 24):   # relleno: adentro del contorno, hasta INSET px del borde
        zs = Z[:, :, k0:k0 + 24]
        d = env.dist(X, Y, zs) + INSET
        d = sdf.smax(d, ((HB - zs) - CORE_END) * 0.7, 40.0)
        g.F[:, :, k0:k0 + 24] = sdf.smax(d, front_limit(X, HB - zs, core=True) - Y, 20.0)
    sl, d = shell_field(solid, g)
    g.F[sl] = sdf.smin(g.F[sl], d, 10.0)
    locks = [make_lock(env, views, solid, sp) for sp in lock_specs(rng)]
    for L in locks:
        lo = L.P.min(0) - L.r.max() - 30
        hi = L.P.max(0) + L.r.max() + 30
        lsl, (X, Y, Z) = g.box(lo, hi)
        if lsl is None:
            continue
        acc = np.full(np.broadcast_shapes(X.shape, Y.shape, Z.shape), 1e4, np.float32)
        for i in range(len(L.P) - 1):
            a, b = L.P[i], L.P[i + 1]
            ra, rb = L.r[i], L.r[i + 1]
            o = (L.out[i] + L.out[i + 1]) / 2
            o = o / max(np.linalg.norm(o), 1e-6)
            blo = np.minimum(a, b) - max(ra, rb) - 8
            bhi = np.maximum(a, b) + max(ra, rb) + 8
            bsl, (x, y, z) = g.box(blo, bhi)
            if bsl is None:
                continue
            sub = tuple(slice(s.start - l.start, s.stop - l.start) for s, l in zip(bsl, lsl))
            acc[sub] = np.minimum(acc[sub], flat_cone(x, y, z, a, b, ra, rb, o, L.flat))
        # arriba de la cabeza los mechones se funden más (era una superficie grumosa); abajo se separan
        kb = (14.0 + 18.0 * (1 - smoothstep(180.0, 320.0, HB - Z))).astype(np.float32)
        g.F[lsl] = sdf.smin(g.F[lsl], acc, kb)
    # afuera de la cabeza y del cuerpo; nada delante de la piel que muestra cada vista ni afuera de su silueta
    _, (X, Y, Z) = g.all()
    for k0 in range(0, g.F.shape[2], 24):
        zs = Z[:, :, k0:k0 + 24]
        P = np.stack(np.broadcast_arrays(X, Y, zs), -1).reshape(-1, 3)
        sol = solid.dist(P).reshape(g.F.shape[0], g.F.shape[1], -1)
        hd = solid.head.sample(P, 0.0).reshape(sol.shape)   # afuera de la grilla de la cabeza (muy arriba): sin tope
        f = sdf.smax(g.F[:, :, k0:k0 + 24], -(sol - 1.5), 4.0)
        # arriba de las orejas, delante de y_c: cerca de la cabeza (CAP; del lado del jopo puede salir más)
        row = HB - zs
        front = CAP[0] + (CAP[1] - CAP[0]) * smoothstep(CAP[2], CAP[3], X)
        t = CAP_SIDE + (front - CAP_SIDE) * (1 - smoothstep(200.0, 280.0, row))
        # junto a la línea del pelo (de frente) se afina hasta el casco: el pelo nace de la piel (antes terminaba
        # en un borde grueso y plano sobre la frente y las sienes)
        t = 6.0 + (t - 6.0) * smoothstep(2.0, 110.0, views.skin_dist("frente", X, Y, zs))
        # hacia la oreja el pelo de la sien se afina de a poco (si terminaba de golpe, desde abajo se veía su fondo
        # plano)
        t = 8.0 + (t - 8.0) * (1 - smoothstep(220.0, 320.0, row))
        yc = np.interp(row, CAP_ROWS[0], CAP_ROWS[1])
        w = smoothstep(yc + 20.0, yc - 20.0, Y) * (1 - smoothstep(320.0, 360.0, row))
        f = sdf.smax(f, (hd - t) - (1 - w) * 300.0, 20.0)
        g.F[:, :, k0:k0 + 24] = sdf.smax(f, views.keepout(X, Y, zs), 12.0)
    V, Q = sdf.surface_nets(g.F, g.lo, g.h)
    V = sdf.snap(g, V)
    N = sdf.normals(g, V)
    ao = sdf.occlusion([g, solid.head, solid.body], V, N, (5.0, 12.0, 24.0, 40.0))
    print(f"pelo: {len(locks)} mechones, {len(V)} vértices")
    # el mechón más cercano: crestas de las ondas (claras) y lo que no es mechón (el relleno, más adentro: oscuro)
    from mathutils.kdtree import KDTree
    allp = np.concatenate([L.P for L in locks])
    rad = np.concatenate([L.r for L in locks])
    kd = KDTree(len(allp))
    for i, p in enumerate(allp):
        kd.insert(p, i)
    kd.balance()
    near = [kd.find(p) for p in V]
    J = np.array([q[1] for q in near])
    dl = np.array([q[2] for q in near]) - rad[J]
    inner = smoothstep(4.0, 30.0, dl)          # 1 = relleno (fuera de los mechones)
    crest = np.concatenate([L.crest for L in locks])[J]
    fall = np.concatenate([L.fall for L in locks])[J]
    up = np.array([0.0, -0.35, 1.0]) / np.linalg.norm([0.0, -0.35, 1.0])
    top = smoothstep(0.35, 0.95, N @ up)
    hl = np.clip(0.75 * (crest * fall + 0.45 * (1 - fall)) + 0.55 * top, 0, 1) * (1 - 0.6 * inner)
    depth = 1.0 - 0.3 * inner
    me = bpy.data.meshes.new("pelo")
    me.from_pydata(V.tolist(), [], Q.tolist())
    me.validate()
    obj = bpy.data.objects.new("pelo", me)
    bpy.context.scene.collection.objects.link(obj)
    me.materials.append(mat)
    col = me.color_attributes.new("color", "FLOAT_COLOR", "POINT")
    k = np.clip((0.32 + 0.68 * ao ** 1.3) * (1 - 0.4 * inner) * (0.78 + 0.22 * hl), 0.02, 1.0)
    # sombras cálidas: en los huecos el rubio de la ficha se vuelve castaño anaranjado (p10 BC7C61, p3 9D4E32), no
    # gris rosado; los tonos medios quedan como están (con el tinte parejo se ponían naranjas: DDA78C contra E1B39A)
    dark = smoothstep(0.9, 0.35, k)
    shade = (k ** 0.85)[:, None] * np.stack([np.ones_like(k), 1 - 0.45 * dark, 1 - 0.65 * dark], 1)
    col.data.foreach_set("color", np.concatenate([shade, np.ones((len(V), 1))], 1).astype(np.float32).ravel())
    me.color_attributes.active_color = col
    me.shade_smooth()
    sm = obj.modifiers.new("liso", "SMOOTH")
    sm.factor, sm.iterations = 0.6, 4
    dec = obj.modifiers.new("menos", "DECIMATE")
    dec.ratio = 0.27
    # malla final (alisada y simplificada) y recién ahí las UV: el simplificador no respeta los cortes de UV
    dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    obj.modifiers.clear()
    obj.data = me2
    bpy.data.meshes.remove(me)
    me2.name = "pelo"
    lock_uvs(me2, locks)
    me2.shade_smooth()
    build.info = {"locks": locks, "env": env, "views": views}
    return obj
