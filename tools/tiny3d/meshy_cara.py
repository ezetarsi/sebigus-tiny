r"""Pasa a la textura de un modelo de Meshy los rasgos corregidos de la cara (cejas, iris y labios).

tools/rasgos.py deja la vista de frente del modelo corregida (vistas/rasgos.png; la transparencia dice qué cambió).
Acá cada texel de la textura que cae en esa parte de la cara, mirando de frente, toma el color de la imagen corregida
en su px de la vista de frente (la malla original dice a qué punto corresponde cada texel). Sale
tiny_meshy<N>_cara.glb: la malla original con la textura corregida (solo la de color; el relieve y el brillo de Meshy
no se usan), y marco.json: dónde quedan los ojos y la escala del modelo como vino, para que todo lo demás se alinee
igual aunque cambie el dibujo del iris. De ese .glb salen después el modelo del juego (meshy_busto.py), el liviano
para el visor y el esqueleto (meshy_achicar.py).
  TINY_MODELO=4  tools\run_limited.ps1 <blender> -b -t 4 --factory-startup --python tools\tiny3d\meshy_cara.py
Después conviene rellenar el fondo de la textura (build_assets.meshy_albedo), que lo hace meshy_cara al final si puede.
"""
import json
import os
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshy_busto as mb  # noqa: E402

N = os.environ.get("TINY_MODELO", "4")
D = mb.PERFIL["original"].parent
SRC = mb.PERFIL["original"]
DST = D / f"tiny_meshy{N}_cara.glb"
OVERLAY = mb.PERFIL["vistas"] / "rasgos.png"
UNDER = mb.PERFIL["vistas"] / "rasgos_bajo_pelo.png"   # lo mismo para la piel que, de frente, tapa el pelo
HAIR = mb.PERFIL["vistas"] / "pelo_cruda.png"          # qué es pelo en la vista de frente del modelo como vino
if not HAIR.exists():                                  # (la del modelo ya corregido se come el borde del pelo: ver
    HAIR = mb.PERFIL["vistas"] / "pelo.png"            # rasgos.hair_view)
DEPTH_MAX = 150.0     # px detrás de los ojos: más atrás no es la cara (es el pelo de la nuca, que cae en la misma recta)
FACING = 0.15         # cuánto tiene que mirar de frente la cara de la malla para recibir la corrección
MARGIN = 2.5          # texels: hasta dónde se corrige la orilla de cada isla de la textura, más allá de sus caras
GUTTER = 1.5          # texels que se mete hacia adentro el borde de cada isla de piel (ver skin_gutters)
GUTTER_DEPTH = 10     # ...repartidos en esta franja (texels desde el borde)
RING = 2              # ...y cuántos anillos de texels de la orilla se repintan desde el interior


def texel_faces(luv, tw: int, th: int):
    """Qué cara (triángulo, con sus UV en luv: caras x 3 x 2) cubre el centro de cada texel (-1: ninguna). Las caras
    se agrupan por tamaño y cada grupo se resuelve de una vez."""
    q = luv * (tw, th)
    x0 = np.floor(q[..., 0].min(1)).astype(np.int64)
    y0 = np.floor(q[..., 1].min(1)).astype(np.int64)
    size = np.maximum(np.ceil(q[..., 0].max(1)).astype(np.int64) - x0, np.ceil(q[..., 1].max(1)).astype(np.int64) - y0)
    (ax, ay), (bx, by), (cx, cy) = q[:, 0].T, q[:, 1].T, q[:, 2].T
    den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    out = np.full((th, tw), -1, np.int64)
    lo = 0
    for cap in (2, 4, 8, 16, 32, 64, 128, 256, 512, 1 << 20):
        sel = np.nonzero((size > lo) & (size <= cap) & (np.abs(den) > 1e-9))[0]
        lo = cap
        if not len(sel):
            continue
        side = int(min(cap, size[sel].max()))
        batch = max(int(2_000_000 // (side * side)), 1)
        off = np.arange(side) + 0.5
        for k0 in range(0, len(sel), batch):
            t = sel[k0:k0 + batch]
            gx = x0[t, None, None] + off[None, None, :]
            gy = y0[t, None, None] + off[None, :, None]
            d_ = den[t, None, None]
            w0 = ((by[t] - cy[t])[:, None, None] * (gx - cx[t, None, None])
                  + (cx[t] - bx[t])[:, None, None] * (gy - cy[t, None, None])) / d_
            w1 = ((cy[t] - ay[t])[:, None, None] * (gx - cx[t, None, None])
                  + (ax[t] - cx[t])[:, None, None] * (gy - cy[t, None, None])) / d_
            ok = (w0 >= -1e-6) & (w1 >= -1e-6) & (1.0 - w0 - w1 >= -1e-6) & (gx > 0) & (gx < tw) & (gy > 0) & (gy < th)
            yy = np.broadcast_to(gy, ok.shape)[ok]
            xx = np.broadcast_to(gx, ok.shape)[ok]
            out[(yy - 0.5).astype(np.int64), (xx - 0.5).astype(np.int64)] = np.broadcast_to(t[:, None, None], ok.shape)[ok]
    return out


def box(a, r: int):
    """Suma de a en la ventana de (2r+1) x (2r+1) alrededor de cada punto."""
    p = np.pad(a.astype(np.float64), ((r + 1, r), (r + 1, r)))
    c = p.cumsum(0).cumsum(1)
    n = 2 * r + 1
    return c[n:, n:] - c[:-n, n:] - c[n:, :-n] + c[:-n, :-n]


def skin_gutters(tri, luv, tex):
    """Les hace un margen a las islas de piel de la textura. Devuelve los UV nuevos (tex se repinta en el lugar).

    En el atlas de Meshy las islas se tocan sin margen: al lado de la mejilla hay una isla blanca, otra de pelo, el
    ojo. Al dibujar, la textura mezcla cada punto con los texels de al lado, así que sobre cada costura de la piel
    entraba medio texel de la isla vecina, y además los texels de la orilla ya vienen claros: de cerca, cada costura
    de la cara se veía como una rayita clara (de la punta del ojo a la nariz, en la frente, en la mandíbula).
    Rellenar el fondo no alcanza, porque esos texels son de otra isla. Acá, en cada isla que es sobre todo piel:
    (1) los RING anillos de texels de la orilla se repintan desde el interior de la isla, y (2) los UV se corren hacia
    adentro: GUTTER texels en el borde, cada vez menos hasta GUTTER_DEPTH texels (una franja apenas comprimida, sin
    triángulos dados vuelta), así el borde de la isla ya no llega a mezclarse con la vecina. La piel es lisa: correr
    su dibujo un texel no se nota, y los rasgos (cejas, ojos, labios) se proyectan después, con los UV nuevos."""
    th, tw = tex.shape[:2]
    lab = np.arange(int(tri.max()) + 1)      # islas: caras unidas por vértices (el .glb los repite en cada costura)
    while True:
        m = lab[tri].min(1)
        new = lab.copy()
        for k in range(3):
            np.minimum.at(new, tri[:, k], m)
        new = new[new]
        if np.array_equal(new, lab):
            break
        lab = new
    flab = lab[tri[:, 0]]
    tf = texel_faces(luv, tw, th)
    own = tf >= 0
    isl = np.where(own, flab[np.maximum(tf, 0)], -1)
    dist = np.zeros((th, tw), np.float32)    # distancia de cada texel al borde de su isla, hasta GUTTER_DEPTH
    cur = own.copy()
    for k in range(GUTTER_DEPTH):
        p = np.pad(np.where(cur, isl, -2), 1, constant_values=-2)
        c = p[1:-1, 1:-1]
        same = (p[:-2, 1:-1] == c) & (p[2:, 1:-1] == c) & (p[1:-1, :-2] == c) & (p[1:-1, 2:] == c)
        if k % 2:
            same &= (p[:-2, :-2] == c) & (p[:-2, 2:] == c) & (p[2:, :-2] == c) & (p[2:, 2:] == c)
        nxt = cur & same
        dist[cur & ~nxt] = k + 0.5
        cur = nxt
    dist[cur] = GUTTER_DEPTH + 0.5
    ids, inv = np.unique(isl[own], return_inverse=True)
    inv = inv.ravel()
    rgb = tex[..., :3][own]
    skin_t = (rgb[:, 0] > 0.7) & (rgb[:, 0] - rgb[:, 1] >= 0.2) & (rgb[:, 1] - rgb[:, 2] < 0.11)
    n = np.bincount(inv)
    pick = (np.bincount(inv, weights=skin_t) / n > 0.6) & (np.bincount(inv, weights=dist[own] > RING + 1) > 20)
    is_sel = np.zeros(len(lab), bool)
    is_sel[ids[pick]] = True
    sel_t = own & is_sel[np.maximum(isl, 0)]
    # (1) la orilla, desde el interior de la misma isla
    done = sel_t & (dist > RING)
    painted = 0
    for _ in range(RING + 1):
        ey, ex = np.nonzero(sel_t & ~done)
        acc, cnt = np.zeros((len(ey), 3), np.float32), np.zeros(len(ey), np.float32)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                yy, xx = np.clip(ey + dy, 0, th - 1), np.clip(ex + dx, 0, tw - 1)
                ok = done[yy, xx] & (isl[yy, xx] == isl[ey, ex])
                acc[ok] += tex[yy[ok], xx[ok], :3]
                cnt[ok] += 1
        hit = cnt > 0
        if not hit.any():
            break
        tex[ey[hit], ex[hit], :3] = acc[hit] / cnt[hit][:, None]
        done[ey[hit], ex[hit]] = True
        painted += int(hit.sum())

    # (2) los UV, hacia adentro: por la pendiente de la distancia al borde (suavizada; en el medio de una isla
    # finita la pendiente se anula y ahí no se corre nada)
    def side(dy, dx):
        d = np.roll(dist, (-dy, -dx), (0, 1))
        return np.where(np.roll(isl, (-dy, -dx), (0, 1)) == isl, d, -0.5)

    w = box(sel_t, 2)
    gx = box(np.where(sel_t, (side(0, 1) - side(0, -1)) * 0.5, 0.0), 2) / np.maximum(w, 1.0)
    gy = box(np.where(sel_t, (side(1, 0) - side(-1, 0)) * 0.5, 0.0), 2) / np.maximum(w, 1.0)
    mag = np.maximum(np.hypot(gx, gy), 1.0)
    gx, gy = gx / mag, gy / mag
    q = luv * (tw, th)                                    # (caras, 3, 2)
    fsel = is_sel[flab]
    qs = q[fsel]
    lab_f = flab[fsel][:, None]
    best = np.full(qs.shape[:2], np.inf)
    by_, bx_ = np.zeros(qs.shape[:2], np.int64), np.zeros(qs.shape[:2], np.int64)
    jx, jy = np.floor(qs[..., 0]).astype(np.int64), np.floor(qs[..., 1]).astype(np.int64)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            yy, xx = np.clip(jy + dy, 0, th - 1), np.clip(jx + dx, 0, tw - 1)
            d2 = (xx + 0.5 - qs[..., 0]) ** 2 + (yy + 0.5 - qs[..., 1]) ** 2
            ok = (isl[yy, xx] == lab_f) & (d2 < best)
            best[ok], by_[ok], bx_[ok] = d2[ok], yy[ok], xx[ok]
    found = np.isfinite(best)
    amount = GUTTER * np.clip(1.0 - (dist[by_, bx_] - 0.5) / GUTTER_DEPTH, 0.0, 1.0) * found
    qs = qs + np.stack([gx[by_, bx_], gy[by_, bx_]], -1) * amount[..., None]
    out = q.copy()
    out[fsel] = qs

    def area(a):
        return (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 2, 0] - a[:, 0, 0]) * (a[:, 1, 1] - a[:, 0, 1])

    a0, a1 = area(q[fsel]), area(qs)
    flipped = (np.sign(a0) != np.sign(a1)) & (np.abs(a0) > 1e-6)
    if flipped.any():       # (las pocas caras que se den vuelta quedan como estaban)
        back = np.nonzero(fsel)[0][flipped]
        out[back] = q[back]
    print(f"margen de las islas de piel: {int(pick.sum())} islas de {len(ids)} ({int(sel_t.sum())} texels); orilla"
          f" repintada, {painted} texels; UV corridos en {int(fsel.sum())} caras (hasta {amount.max():.2f} texels);"
          f" dadas vuelta y devueltas, {int(flipped.sum())}")
    return out / (tw, th)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(SRC))
    ob = max((o for o in bpy.context.scene.objects if o.type == "MESH"), key=lambda o: len(o.data.vertices))
    mat = ob.active_material
    mb.only_base_color(mat)
    img = mb.base_image(mat)
    me = mb.baked(ob)
    frame = mb.eye_frame(me, img, "modelo como vino")
    (D / "marco.json").write_text(json.dumps({"xm": frame[0], "ye": frame[1], "ze": frame[2], "escala": frame[3]}),
                                  encoding="utf-8")
    V, start, tot, lvi = mb.mesh_arrays(me)
    assert tot.max() == 3
    tri = lvi.reshape(-1, 3)
    P = mb.to_px(V, frame)                      # x - eje, hondo, alto - fila
    X = mb.EJE + P[:, 0]
    ROW = mb.H - P[:, 2]
    DEP = P[:, 1]
    luv = np.zeros(len(me.loops) * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", luv)
    luv = luv.reshape(-1, 3, 2).astype(np.float64)
    fn = np.zeros(len(me.polygons) * 3)
    me.polygons.foreach_get("normal", fn)
    fn = fn.reshape(-1, 3)
    tw, th = img.size
    tex = np.empty(tw * th * 4, np.float32)
    img.pixels.foreach_get(tex)
    tex = tex.reshape(th, tw, 4)                # fila 0 = abajo
    ov_img = bpy.data.images.load(str(OVERLAY))
    ow, oh = ov_img.size
    ov = np.empty(ow * oh * 4, np.float32)
    ov_img.pixels.foreach_get(ov)
    ov = ov.reshape(oh, ow, 4)[::-1]            # fila 0 = arriba, como la vista de frente

    def view(path):
        im = bpy.data.images.load(str(path))
        assert tuple(im.size) == (ow, oh), (path, tuple(im.size))
        a = np.empty(ow * oh * 4, np.float32)
        im.pixels.foreach_get(a)
        return a.reshape(oh, ow, 4)[::-1]

    # El margen de las islas de piel (antes de proyectar los rasgos: van con los UV nuevos)
    if not os.environ.get("MC_SIN_MARGEN"):
        luv = skin_gutters(tri, luv, tex)
        flat = luv.reshape(-1, 2).astype(np.float32).ravel()
        for mesh in (me, ob.data):
            assert len(mesh.loops) * 2 == len(flat), (len(mesh.loops), len(flat))
            mesh.uv_layers.active.data.foreach_set("uv", flat)
            mesh.update()

    # Debajo del pelo: la piel que de frente queda tapada por un mechón no se ve en la vista corregida (ahí está el
    # pelo), pero al girar a Tiny asoma, con el dibujo viejo. Para esa piel hay otra imagen (rasgos_bajo_pelo.png).
    # Y las caras de la malla que son pelo no se tocan (si no, el contorno del ojo quedaba pintado en el mechón).
    ov2 = view(UNDER) if UNDER.exists() else None
    covered = view(HAIR)[..., 0] > 0.5 if HAIR.exists() else np.zeros((oh, ow), bool)
    tex0 = tex.copy()
    rows, cols = np.nonzero(ov[..., 3] > 0.004)
    x0, x1, y0, y1 = cols.min() - 3, cols.max() + 4, rows.min() - 3, rows.max() + 4
    cx, cr, cd = X[tri].mean(1), ROW[tri].mean(1), DEP[tri].mean(1)
    sel = np.nonzero((cx > x0) & (cx < x1) & (cr > y0) & (cr < y1) & (cd < DEPTH_MAX) & (fn[:, 1] < -FACING))[0]
    # Las caras que son pelo. Por el color de la textura en su centro: rubio (bastante más verde que azul; la piel
    # y las cejas casi no) es pelo siempre. Lo que no es ni rubio ni piel clara (pardo: una ceja, pelo a la sombra,
    # una pestaña) es pelo si de frente ahí se ve pelo, salvo que sea la capa de más atrás y haya otra adelante (la
    # cola de una ceja o la punta de un ojo debajo de un mechón). Solo con el color, parte de las cejas pasaba por pelo y
    # quedaban con motitas del dibujo viejo.
    cuv0 = luv.mean(1) * (tw, th)
    c0 = tex0[np.clip(cuv0[sel, 1].astype(int), 0, th - 1), np.clip(cuv0[sel, 0].astype(int), 0, tw - 1), :3]
    blond = (c0[:, 0] > 0.5) & (c0[:, 1] - c0[:, 2] >= 0.115)
    skin = (c0[:, 0] > 0.75) & (c0[:, 0] - c0[:, 1] >= 0.27) & (c0[:, 1] - c0[:, 2] < 0.10)
    ix = np.clip(cx[sel].astype(int), 1, ow - 2)
    iy = np.clip(cr[sel].astype(int), 1, oh - 2)
    zfront = np.full((oh, ow), np.inf)
    zback = np.full((oh, ow), -np.inf)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            np.minimum.at(zfront, (iy + dy, ix + dx), cd[sel])
            np.maximum.at(zback, (iy + dy, ix + dx), cd[sel])
    at_hair = covered[iy, ix]
    front = cd[sel] <= zfront[iy, ix] + 2.5
    deepest = cd[sel] >= zback[iy, ix] - 2.5     # (la capa de más atrás de las que miran de frente: la cara)
    # (lo rubio cuenta como pelo donde de frente se ve pelo o a menos de 4 px: el borde de un mechón. Más lejos no:
    # la punta de la ceja vieja, del lado de la nariz, tira a rubio oscuro y quedaba como una motita sin corregir)
    wide = covered.copy()
    for _ in range(4):
        w2 = wide.copy()
        w2[1:, :] |= wide[:-1, :]
        w2[:-1, :] |= wide[1:, :]
        w2[:, 1:] |= wide[:, :-1]
        w2[:, :-1] |= wide[:, 1:]
        wide = w2
    near_hair = wide[iy, ix]
    is_hair = (blond & near_hair) | (at_hair & ~skin & (front | ~deepest))
    print(f"rasgos: {len(sel)} caras de la malla en la zona corregida (x {x0}..{x1}, filas {y0}..{y1}); de pelo "
          f"{int(is_hair.sum())} (rubias {int(blond.sum())}, {int((blond & ~near_hair).sum())} lejos de donde de frente "
          f"se ve pelo; pardas {int((at_hair & ~skin & (front | ~deepest) & ~blond).sum())}); debajo del pelo, sin ser "
          f"pelo, {int((~is_hair & at_hair).sum())}")
    skin_faces = sel[~is_hair]
    def raster(f, margin=0.0):
        """Los texels cuyo centro cae en la cara f de la malla: (filas, columnas, pesos de sus tres vértices, 0).
        Con margin, en cambio, los que quedan afuera de la cara pero a menos de `margin` texels de ella (el último
        dato es a cuánto): sus pesos siguen el plano de la cara más allá de su borde."""
        uv = luv[f] * (tw, th)                  # texels (x a la derecha, y hacia arriba)
        pad = int(np.ceil(margin))
        ix0, ix1 = int(np.floor(uv[:, 0].min())) - pad, int(np.ceil(uv[:, 0].max())) + pad
        iy0, iy1 = int(np.floor(uv[:, 1].min())) - pad, int(np.ceil(uv[:, 1].max())) + pad
        if ix1 <= ix0 or iy1 <= iy0:
            return None
        gx, gy = np.meshgrid(np.arange(ix0, ix1) + 0.5, np.arange(iy0, iy1) + 0.5)
        (ax, ay), (bx, by), (cx_, cy_) = uv
        den = (by - cy_) * (ax - cx_) + (cx_ - bx) * (ay - cy_)
        if abs(den) < (0.05 if margin > 0 else 1e-12):   # (una cara casi sin área no sirve para seguir su plano)
            return None
        w0 = ((by - cy_) * (gx - cx_) + (cx_ - bx) * (gy - cy_)) / den
        w1 = ((cy_ - ay) * (gx - cx_) + (ax - cx_) * (gy - cy_)) / den
        w2 = 1.0 - w0 - w1
        if margin > 0:
            # distancia (texels) a cada borde: el peso del vértice de enfrente por la altura de la cara desde él
            h0 = abs(den) / max(np.hypot(bx - cx_, by - cy_), 1e-9)
            h1 = abs(den) / max(np.hypot(cx_ - ax, cy_ - ay), 1e-9)
            h2 = abs(den) / max(np.hypot(ax - bx, ay - by), 1e-9)
            out = -np.minimum(np.minimum(w0 * h0, w1 * h1), w2 * h2)
            inside = (out > 1e-6) & (out <= margin)
        else:
            out = np.zeros_like(w0)
            inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not inside.any():
            return None
        yy, xx = (gy - 0.5).astype(int), (gx - 0.5).astype(int)
        inside &= (yy >= 0) & (yy < th) & (xx >= 0) & (xx < tw)
        return yy[inside], xx[inside], w0[inside], w1[inside], w2[inside], out[inside]

    def sample(f, w0, w1, w2):
        """El color de la imagen corregida (con su transparencia) en los puntos de la cara f con esos pesos, y cuánto
        se aleja cada punto, en px de la vista de frente, del centro de la cara."""
        v = tri[f]
        fx_ = w0 * X[v[0]] + w1 * X[v[1]] + w2 * X[v[2]]
        fy_ = w0 * ROW[v[0]] + w1 * ROW[v[1]] + w2 * ROW[v[2]]
        px = np.clip(fx_ - 0.5, 0, ow - 1.001)
        py = np.clip(fy_ - 0.5, 0, oh - 1.001)
        jx, jy = px.astype(int), py.astype(int)
        fx, fy = (px - jx)[..., None], (py - jy)[..., None]
        smp = (ov[jy, jx] * (1 - fx) + ov[jy, jx + 1] * fx) * (1 - fy) + (ov[jy + 1, jx] * (1 - fx) + ov[jy + 1, jx + 1] * fx) * fy
        if ov2 is not None:     # donde de frente hay pelo, la imagen de abajo del pelo
            under = covered[np.clip(np.round(py).astype(int), 0, oh - 1), np.clip(np.round(px).astype(int), 0, ow - 1)]
            if under.any():
                smp2 = ((ov2[jy, jx] * (1 - fx) + ov2[jy, jx + 1] * fx) * (1 - fy)
                        + (ov2[jy + 1, jx] * (1 - fx) + ov2[jy + 1, jx + 1] * fx) * fy)
                smp = np.where(under[..., None], smp2, smp)
        return smp, np.maximum(np.abs(fx_ - cx[f]), np.abs(fy_ - cr[f]))

    # 1) los texels de las caras de la zona: cada uno toma el color de la imagen corregida en su px de frente
    done = np.zeros((th, tw), bool)
    zone = np.zeros((th, tw), bool)
    changed = 0
    for f in skin_faces:
        r = raster(f)
        if r is None:
            continue
        yy, xx, w0, w1, w2, _ = r
        smp, _ = sample(f, w0, w1, w2)
        a = smp[..., 3:4]
        tex[yy, xx, :3] = tex[yy, xx, :3] * (1 - a) + smp[..., :3] * a
        zone[yy, xx] = True
        done[yy, xx] |= a[..., 0] > 0.02
        changed += int((a[..., 0] > 0.02).sum())
    # 2) las orillas. En el atlas de Meshy las islas casi no tienen margen, y los texels de la orilla (su centro no
    # cae en ninguna cara, pero la textura se mezcla con ellos al dibujar) se quedaban con el color viejo: adentro
    # del iris, que está repartido en varias islas, se veían rayitas oscuras siguiendo las costuras. Cada uno toma el
    # color que le toca siguiendo el plano de la cara más cercana más allá de su borde (copiando el del texel de al
    # lado, una línea fina que cruzaba la costura, como la de entre los labios, quedaba con un saltito). Para no
    # pisar otra isla, antes se marcan los texels que sí son de alguna cara (de cualquier parte del cuerpo) cerca.
    def grow(mask, n):
        for _ in range(n):
            m2 = mask.copy()
            m2[1:, :] |= mask[:-1, :]
            m2[:-1, :] |= mask[1:, :]
            m2[:, 1:] |= mask[:, :-1]
            m2[:, :-1] |= mask[:, 1:]
            mask = m2
        return mask

    near = grow(zone, 8)
    cuv = luv.mean(1) * (tw, th)
    close = np.nonzero(near[np.clip(cuv[:, 1].astype(int), 0, th - 1), np.clip(cuv[:, 0].astype(int), 0, tw - 1)])[0]
    owned = np.zeros((th, tw), bool)
    for f in close:
        r = raster(f)
        if r is not None:
            owned[r[0], r[1]] = True
    best = np.full((th, tw), np.inf)
    e_col = np.zeros((th, tw, 3), np.float32)
    e_a = np.zeros((th, tw), np.float32)
    for f in skin_faces:
        r = raster(f, MARGIN)
        if r is None:
            continue
        yy, xx, w0, w1, w2, out = r
        keep = ~owned[yy, xx] & (out < best[yy, xx])
        if not keep.any():
            continue
        yy, xx, w0, w1, w2, out = yy[keep], xx[keep], w0[keep], w1[keep], w2[keep], out[keep]
        smp, far = sample(f, w0, w1, w2)
        ok = far < 6.0      # (siguiendo el plano de una cara muy finita el punto se puede ir lejos: esos no)
        yy, xx = yy[ok], xx[ok]
        best[yy, xx] = out[ok]
        e_col[yy, xx] = smp[ok][:, :3]
        e_a[yy, xx] = smp[ok][:, 3]
    m = np.isfinite(best)
    a = e_a[m][:, None]
    tex[m, :3] = tex[m, :3] * (1 - a) + e_col[m] * a
    edge = int((e_a[m] > 0.02).sum())
    print(f"rasgos: {len(close)} caras cerca de lo corregido; {edge} texels de orilla siguieron el plano de su cara")
    print(f"rasgos: {changed} texels de la textura corregidos")
    # la textura corregida, como imagen nueva (así el exportador escribe estos píxeles y no el archivo que vino)
    new = bpy.data.images.new("cara", tw, th, alpha=False)
    new.pixels.foreach_set(tex.ravel())
    new.filepath_raw = str(D / f"tiny_meshy{N}_cara_textura.png")
    new.file_format = "PNG"
    new.save()
    img.name = "Image_vieja"
    new.name = "Image_0"
    for n in mat.node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image == img:
            n.image = new
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    # (la textura va como PNG, sin pérdida: guardada en JPEG, junto al borde de cada isla quedaba una franja sucia
    # de dos o tres texels, con el color de la isla vecina, que de cerca se veía sobre las costuras de la cara)
    bpy.ops.export_scene.gltf(filepath=str(DST), export_format="GLB", use_selection=True, export_apply=False,
                              export_image_format="AUTO", export_materials="EXPORT", export_animations=False)
    print("exportado:", DST.name, round(DST.stat().st_size / 1e6, 2), "MB")


main()
