"""Formas por distancia con signo (SDF) en una grilla, y su malla (surface nets). Solo numpy.

Las piezas (cuerpo, mechones de pelo) se arman como volúmenes que se funden con una unión suave
(smin): no quedan costuras ni bordes de panel, y la malla sale cerrada.
"""
import numpy as np


class Grid:
    """Grilla regular: F[i, j, k] es la distancia (negativa adentro) en lo + (i, j, k) * h."""

    def __init__(self, lo, hi, h):
        self.lo = np.asarray(lo, np.float64)
        self.h = float(h)
        self.n = (np.ceil((np.asarray(hi, np.float64) - self.lo) / h).astype(int) + 1)
        self.F = np.full(tuple(self.n), 1e4, np.float32)

    def box(self, lo, hi):
        """Rebanadas de índices y coordenadas (x, y, z separadas, para broadcasting) de una caja."""
        i0 = np.clip(np.floor((np.asarray(lo) - self.lo) / self.h).astype(int), 0, self.n)
        i1 = np.clip(np.ceil((np.asarray(hi) - self.lo) / self.h).astype(int) + 1, 0, self.n)
        if np.any(i1 <= i0):
            return None, None
        sl = tuple(slice(a, b) for a, b in zip(i0, i1))
        c = [(self.lo[d] + np.arange(i0[d], i1[d]) * self.h).astype(np.float32) for d in range(3)]
        return sl, (c[0][:, None, None], c[1][None, :, None], c[2][None, None, :])

    def all(self):
        return self.box(self.lo, self.lo + (self.n - 1) * self.h)

    def union(self, d, sl, k=0.0):
        self.F[sl] = smin(self.F[sl], d, k) if k > 0 else np.minimum(self.F[sl], d)

    def sample(self, P, outside=None):
        """Interpolación trilineal de F en los puntos P (N, 3); afuera de la grilla, `outside` si se da."""
        Q = (P - self.lo) / self.h
        v = trilinear(self.F, Q)
        if outside is not None:
            out = ((Q < 0) | (Q > self.n - 1)).any(1)
            v[out] = outside
        return v

    def gradient(self, P, e=None):
        e = e or self.h * 0.5
        g = np.zeros_like(P)
        for d in range(3):
            o = np.zeros(3)
            o[d] = e
            g[:, d] = (self.sample(P + o) - self.sample(P - o)) / (2 * e)
        return g


def trilinear(F, Q):
    n = np.array(F.shape)
    Q = np.clip(Q, 0, n - 1.001)
    i = np.floor(Q).astype(int)
    f = (Q - i).astype(np.float32)
    out = np.zeros(len(Q), np.float32)
    for dx in (0, 1):
        wx = f[:, 0] if dx else 1 - f[:, 0]
        for dy in (0, 1):
            wy = f[:, 1] if dy else 1 - f[:, 1]
            for dz in (0, 1):
                wz = f[:, 2] if dz else 1 - f[:, 2]
                out += wx * wy * wz * F[i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz]
    return out


# --- Uniones ------------------------------------------------------------------------------------

def smin(a, b, k):
    """Unión suave (polinómica): k es el ancho de la zona donde se funden."""
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def smax(a, b, k):
    return -smin(-a, -b, k)


# --- Primitivas ---------------------------------------------------------------------------------

def round_cone(X, Y, Z, a, b, r1, r2):
    """Distancia a un cono redondeado (cápsula con radio r1 en a y r2 en b) — de Inigo Quilez."""
    a = np.asarray(a, np.float32)
    b = np.asarray(b, np.float32)
    ba = b - a
    l2 = float(ba @ ba)
    rr = r1 - r2
    a2 = l2 - rr * rr
    il2 = 1.0 / l2
    px, py, pz = X - a[0], Y - a[1], Z - a[2]
    y = px * ba[0] + py * ba[1] + pz * ba[2]
    z = y - l2
    qx, qy, qz = px * l2 - ba[0] * y, py * l2 - ba[1] * y, pz * l2 - ba[2] * y
    x2 = qx * qx + qy * qy + qz * qz
    y2 = y * y * l2
    z2 = z * z * l2
    k = np.sign(rr) * rr * rr * x2
    d_mid = (np.sqrt(np.maximum(x2 * a2 * il2, 0)) + y * rr) * il2 - r1
    d_b = np.sqrt(x2 + z2) * il2 - r2
    d_a = np.sqrt(x2 + y2) * il2 - r1
    return np.where(np.sign(z) * a2 * z2 > k, d_b, np.where(np.sign(y) * a2 * y2 < k, d_a, d_mid))


def ellipsoid(X, Y, Z, c, r):
    """Distancia aproximada a un elipsoide (centro c, semiejes r)."""
    px, py, pz = (X - c[0]) / r[0], (Y - c[1]) / r[1], (Z - c[2]) / r[2]
    k0 = np.sqrt(px * px + py * py + pz * pz)
    k1 = np.sqrt((px / r[0]) ** 2 + (py / r[1]) ** 2 + (pz / r[2]) ** 2)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)


def slices(X, Y, Z, z_of, cx, cy, hw, hd, ex=2.0):
    """Cortes horizontales apilados: en cada altura una superelipse (centro cx, cy; medios ejes hw, hd).

    z_of: alturas (crecientes) donde están dadas las medidas; afuera de ese rango la forma termina con
    una tapa plana. La distancia es la del plano del corte (aproximada): alcanza para la superficie
    (que es exacta) y para las uniones suaves.
    """
    def at(v):
        return np.interp(Z, z_of, v).astype(np.float32)
    w, d = np.maximum(at(hw), 0.5), np.maximum(at(hd), 0.5)
    u, v = np.abs(X - at(cx)) / w, np.abs(Y - at(cy)) / d
    if not np.isscalar(ex):
        ex = at(ex)
    rho = (u ** ex + v ** ex) ** (1.0 / ex)
    dist = (rho - 1.0) * np.minimum(w, d)
    cap = np.maximum(z_of[0] - Z, Z - z_of[-1])
    return np.maximum(dist, cap)


# --- Malla --------------------------------------------------------------------------------------

def surface_nets(F, lo, h):
    """Malla de cuadriláteros de la superficie F = 0 (un vértice por cubito que la cruza).

    Devuelve vértices (N, 3) en coordenadas del mundo y caras (M, 4) con la normal hacia afuera.
    """
    inside = F < 0
    cells = tuple(int(s) - 1 for s in F.shape)

    def valid(c):
        return ((c[0] >= 0) & (c[1] >= 0) & (c[2] >= 0) &
                (c[0] < cells[0]) & (c[1] < cells[1]) & (c[2] < cells[2]))

    flats, poss, edges = [], [], []
    for ax in range(3):
        a = [slice(None)] * 3
        b = [slice(None)] * 3
        a[ax], b[ax] = slice(0, -1), slice(1, None)
        idx = np.nonzero(inside[tuple(a)] != inside[tuple(b)])
        f0 = F[tuple(a)][idx]
        f1 = F[tuple(b)][idx]
        pos = np.stack(idx, 1).astype(np.float64)
        pos[:, ax] += f0 / (f0 - f1)
        edges.append((ax, idx, f0 < 0))
        o1, o2 = [d for d in range(3) if d != ax]
        for s1 in (0, -1):  # cada arista toca hasta 4 cubitos (los que la comparten)
            for s2 in (0, -1):
                c = [idx[0].copy(), idx[1].copy(), idx[2].copy()]
                c[o1] += s1
                c[o2] += s2
                ok = valid(c)
                flats.append(np.ravel_multi_index((c[0][ok], c[1][ok], c[2][ok]), cells))
                poss.append(pos[ok])
    flat = np.concatenate(flats)
    pos = np.concatenate(poss)
    uniq, inv = np.unique(flat, return_inverse=True)
    cnt = np.bincount(inv).astype(np.float64)
    verts = np.stack([np.bincount(inv, pos[:, d]) / cnt for d in range(3)], 1) * h + np.asarray(lo)
    quads = []
    for ax, idx, neg in edges:
        o1, o2 = [d for d in range(3) if d != ax]
        cs = []
        for s1, s2 in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
            c = [idx[0].copy(), idx[1].copy(), idx[2].copy()]
            c[o1] += s1
            c[o2] += s2
            cs.append(c)
        ok = np.ones(len(idx[0]), bool)
        for c in cs:
            ok &= valid(c)
        q = np.stack([np.searchsorted(uniq, np.ravel_multi_index((c[0][ok], c[1][ok], c[2][ok]), cells))
                      for c in cs], 1)
        keep = neg[ok] if ax != 1 else ~neg[ok]  # en y, el orden A-B-C-D mira hacia -y
        q[~keep] = q[~keep][:, ::-1]
        quads.append(q)
    return verts.astype(np.float32), np.concatenate(quads)


def snap(grid, V, steps=2):
    """Lleva los vértices a la superficie F = 0 (pasos de Newton con el gradiente de la grilla)."""
    for _ in range(steps):
        f = grid.sample(V)
        g = grid.gradient(V)
        g2 = np.maximum((g * g).sum(1), 1e-6)
        V = V - (f / g2)[:, None] * g
    return V.astype(np.float32)


def normals(grid, V):
    g = grid.gradient(V)
    return (g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)).astype(np.float32)


def occlusion(fields, V, N, dists=(6.0, 14.0, 26.0, 44.0)):
    """Oclusión ambiente con la distancia: 1 = al aire, menos en los huecos (entre mechones, axilas)."""
    occ = np.zeros(len(V), np.float32)
    wsum = 0.0
    for i, d in enumerate(dists):
        P = V + N * d
        f = np.min([g.sample(P, 1e4) for g in fields], 0)   # afuera de una grilla: aire (no el borde estirado)
        w = 0.5 ** i
        occ += w * np.clip((d - f) / d, 0, 1)
        wsum += w
    return 1.0 - occ / wsum
