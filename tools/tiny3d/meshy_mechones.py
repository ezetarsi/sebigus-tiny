"""Mechones finos sobre el pelo de Meshy 3: tiras angostas con hebras dibujadas y transparencia (como el pelo de
los juegos), que siguen las hebras pintadas en la textura de Meshy (orientación medida con un tensor de estructura,
llevada al 3D con el mapa de UV de cada triángulo; donde la textura no dice nada, la caída por gravedad), toman el
color del pelo de abajo (desenfocado, en el punto exacto) y, donde termina el pelo (debajo del mentón), siguen un
poco en el aire: puntas sueltas que rompen el contorno. Quedan pegadas al esqueleto de Meshy (pesos copiados de la
malla de abajo), así corren con ella.

Cada tira mira hacia afuera (su cara y su normal coinciden): con el orden al revés, el visor (three.js, doble cara)
la sombreaba como vista de espaldas y salían rayones oscuros.

Entrada: art_source/tiny3d/meshy/tiny_meshy3_correr.glb (esqueleto y carrera de Meshy) o, con
MM_SRC=tiny_meshy3_pelo.glb, la del pelo que se mueve (meshy_pelo.py: los mechones copian sus pesos). Salida:
tiny_meshy3_mechones.glb (todo junto, con la carrera "correr") y tiny_meshy3_mechones.blend.
  tools\\run_limited.ps1 <blender> -b -t 4 --factory-startup --python tools\\tiny3d\\meshy_mechones.py
Variables: MM_N (cantidad de tiras), MM_BODY_RATIO (<1 achica el cuerpo para el visor).
"""
import colorsys
import os
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

# TINY_MODELO=4: Meshy 4, el modelo que hizo Ezequiel en la página de Meshy. Todavía sin esqueleto: los mechones se
# hacen sobre la malla original quieta y salen solos (tiny_meshy4_mechones.glb, sin el cuerpo), en sus mismas
# coordenadas; meshy_busto.py los alinea con el marco del cuerpo. Las medidas de las tiras están pensadas para una
# Tiny de 1,6 m (la del esqueleto de Meshy): con otra altura se escalan.
MODELO = os.environ.get("TINY_MODELO", "3")
D = Path(__file__).resolve().parents[2] / "art_source" / "tiny3d" / ("meshy4" if MODELO == "4" else "meshy")
if MODELO == "4":
    SRC = D / os.environ.get("MM_SRC", "tiny_meshy4.glb")
    # Con esqueleto (MM_SRC=tiny_meshy4_pelo.glb, de meshy_pelo.py) sale el modelo entero que corre y camina, con
    # otro nombre (DST_RIG, se elige en main() cuando se ve que la entrada trae esqueleto): tiny_meshy4_mechones.glb
    # son los mechones quietos que usa el juego (meshy_busto.py).
    DST = D / "tiny_meshy4_mechones.glb"
    DST_RIG = D / "tiny_meshy4_corre.glb"
else:
    SRC = D / os.environ.get("MM_SRC", "tiny_meshy3_correr.glb")   # con el pelo que se mueve: tiny_meshy3_pelo.glb
    DST = D / "tiny_meshy3_mechones.glb"
    DST_RIG = DST
# Las cejas en la vista de frente de la ficha (x0, y0, x1, y1): por color salen como pelo y no llevan mechones.
BROWS = {"4": (345, 200, 600, 250)}.get(MODELO)
N_CARDS = int(os.environ.get("MM_N", "1100"))
STEP = 0.010                  # m entre puntos de cada tira
LEN = (0.07, 0.20)            # largo de las tiras (m)
WIDTH = (0.004, 0.008)        # ancho (m)
OFFSET = (0.0012, 0.0035)     # separación de la superficie del pelo (m)
TIP = (1, 3)                  # pasos de más en el aire donde termina el pelo
STRANDS = 7                   # hebras por tira (en pantalla tienen que quedar a 2 px o más)
rng = np.random.default_rng(5)


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, np.float64) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


def gblur(a, s):
    """Desenfoque gaussiano separable (numpy), bordes en espejo."""
    out = a.astype(np.float32)
    if s <= 0:
        return out
    r = int(3 * s) + 1
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2).astype(np.float32)
    k /= k.sum()
    for ax in (0, 1):
        pad = [(0, 0)] * out.ndim
        pad[ax] = (r, r)
        p = np.pad(out, pad, mode="reflect")
        acc = np.zeros_like(out)
        n = out.shape[ax]
        for i, wgt in enumerate(k):
            sl = [slice(None)] * out.ndim
            sl[ax] = slice(i, i + n)
            acc += wgt * p[tuple(sl)]
        out = acc
    return out


def strands_texture(w=256, h=1024, cols=4):
    """Hebras claras sobre fondo transparente, en 4 columnas distintas (cada tira usa una): pocas por tira (si no,
    en pantalla se funden en una cinta), apenas onduladas, de largo y brillo variados, que nacen de a poco y se
    afinan en la punta."""
    img = np.zeros((h, w, 4), np.float32)
    v = np.linspace(0, 1, h)[:, None]
    x = np.arange(w)[None, :]
    cw = w // cols
    for c in range(cols):
        xs = c * cw + (np.arange(STRANDS) + 0.5 + rng.uniform(-0.3, 0.3, STRANDS)) * cw / STRANDS
        for x0 in xs:
            wave = rng.uniform(0.4, 1.5) * np.sin(v * rng.uniform(5, 11) + rng.uniform(0, 6))
            width = rng.uniform(1.6, 2.6)
            v0, v1 = rng.uniform(0.0, 0.1), rng.uniform(0.72, 1.0)
            a = np.exp(-((x - x0 - wave) / width) ** 2) * rng.uniform(0.75, 1.0)
            a = a * smoothstep(v0, v0 + 0.12, v) * (1 - smoothstep(v1 - 0.25, v1, v))
            b = rng.uniform(0.74, 1.0)
            img[..., 3] = np.maximum(img[..., 3], a)
            img[..., :3] = np.maximum(img[..., :3], (a * b)[..., None])
    img[..., :3] = np.where(img[..., 3:] > 0.01, img[..., :3] / np.maximum(img[..., 3:], 1e-3), 0.9)
    im = bpy.data.images.new("hebras_mechones", w, h, alpha=True)
    im.pixels.foreach_set(img.ravel())
    im.filepath_raw = str(D / "hebras_mechones.png")
    im.file_format = "PNG"
    im.save()
    return im


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30   # la carrera está a 30 por segundo: así cae en cuadros enteros
    bpy.ops.import_scene.gltf(filepath=str(SRC))
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and len(o.data.vertices) < 100:   # la esfera auxiliar que trae el archivo
            bpy.data.objects.remove(o, do_unlink=True)
    body = max((o for o in bpy.context.scene.objects if o.type == "MESH"), key=lambda o: len(o.data.vertices))
    arm = next((o for o in bpy.context.scene.objects if o.type == "ARMATURE"), None)
    if len(bpy.data.actions) == 1:      # (los archivos de Meshy traen una sola, con otro nombre)
        bpy.data.actions[0].name = "correr"
    if arm is not None:
        arm.data.pose_position = "REST"
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg)
    me = ev.to_mesh()
    mw = np.array(body.matrix_world)
    rot = mw[:3, :3]
    nv = len(me.vertices)
    V = np.zeros(nv * 3)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3) @ rot.T + mw[:3, 3]
    N = np.zeros(nv * 3)
    me.vertices.foreach_get("normal", N)
    N = unit(N.reshape(-1, 3) @ rot.T)
    img = next(n.image for n in body.active_material.node_tree.nodes if n.type == "TEX_IMAGE" and n.image)
    for n in body.active_material.node_tree.nodes:   # (Meshy 4 trae también relieve y brillo: va la de color)
        if n.type == "BSDF_PRINCIPLED" and n.inputs["Base Color"].links:
            img = n.inputs["Base Color"].links[0].from_node.image
    # las medidas de las tiras (m de una Tiny de 1,6 m), a la altura de este modelo
    k_alto = (V[:, 2].max() - V[:, 2].min()) / 1.6 if arm is None else 1.0
    step = STEP * k_alto
    tw, th = img.size
    tex = np.empty(tw * th * 4, np.float32)
    img.pixels.foreach_get(tex)
    tex = tex.reshape(th, tw, 4)[..., :3]
    px = tw / 2048
    # Color del pelo sin las hebras pintadas (el de cada tira): la textura desenfocada, pero solo con lo que es pelo.
    # Desenfocada entera, junto al borde de cada isla se colaba el fondo blanco del atlas (o la piel de al lado) y las
    # tiras de ahí salían blancuzcas: la punta de un mechón junto a la oreja se veía como un copito blanco.
    mx, mn = tex.max(2), tex.min(2)
    hue = 60.0 * (tex[..., 1] - tex[..., 2]) / np.maximum(mx - mn, 1e-6)
    hair_t = ((tex[..., 0] >= mx - 1e-6) & (hue > 22) & (hue < 50) & ((mx - mn) / np.maximum(mx, 1e-6) > 0.2)
              & (mx > 0.25)).astype(np.float32)
    texb = gblur(tex, 3 * px)
    for s in (3 * px, 9 * px, 27 * px):      # (más ancho donde no hay pelo cerca: ahí manda el pelo más próximo)
        den = gblur(hair_t, s)
        num = gblur(tex * hair_t[..., None], s)
        ok = den > 0.08
        if s == 3 * px:
            texb = np.where(ok[..., None], num / np.maximum(den, 1e-6)[..., None], texb)
            known = ok
        else:
            fill = ok & ~known
            texb[fill] = (num / np.maximum(den, 1e-6)[..., None])[fill]
            known = known | ok
    hair_median = np.median(tex[hair_t > 0.5], axis=0)
    nl = len(me.loops)
    luv = np.zeros(nl * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", luv)
    luv = luv.reshape(-1, 2).astype(np.float64)
    lvi = np.zeros(nl, np.int64)
    me.loops.foreach_get("vertex_index", lvi)
    nf = len(me.polygons)
    start = np.zeros(nf, np.int64)
    me.polygons.foreach_get("loop_start", start)
    tot = np.zeros(nf, np.int64)
    me.polygons.foreach_get("loop_total", tot)
    fuv = np.add.reduceat(luv, start) / tot[:, None]
    tri = np.stack([lvi[start], lvi[start + 1], lvi[start + 2]], 1)     # las caras de Meshy son triángulos
    tuv = np.stack([luv[start], luv[start + 1], luv[start + 2]], 1)
    area = np.zeros(nf)
    me.polygons.foreach_get("area", area)
    area = area * abs(np.linalg.det(rot)) ** (2 / 3)
    cen = np.zeros(nf * 3)
    me.polygons.foreach_get("center", cen)
    cen = cen.reshape(-1, 3) @ rot.T + mw[:3, 3]
    fn = np.zeros(nf * 3)
    me.polygons.foreach_get("normal", fn)
    fn = unit(fn.reshape(-1, 3) @ rot.T)

    def pix(uv):
        xi = np.clip((uv[..., 0] % 1) * tw, 0, tw - 1).astype(int)
        yi = np.clip((uv[..., 1] % 1) * th, 0, th - 1).astype(int)
        return yi, xi

    def to_lin(c):   # los píxeles de la textura vienen en sRGB; el color de los vértices es lineal
        return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

    fcol = tex[pix(fuv)]
    hsv = np.array([colorsys.rgb_to_hsv(*c) for c in fcol])
    hair_f = (hsv[:, 0] * 360 > 22) & (hsv[:, 0] * 360 < 50) & (hsv[:, 1] > 0.2) & (hsv[:, 2] > 0.25)
    z_chin = None
    # las cejas (adelante, en su recuadro de la vista de frente de la ficha) no son pelo. Solo hace falta con el
    # modelo como vino: con la cara corregida (el que trae esqueleto) las cejas ya no tienen color de pelo.
    if BROWS is not None and arm is None:
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import meshy_busto as mb
        frame = mb.eye_frame(mb.baked(body), img, "marco de la ficha")
        Pp = mb.to_px(cen, frame)
        fx, fy = mb.EJE + Pp[:, 0], mb.H - Pp[:, 2]
        brow = (fx > BROWS[0]) & (fx < BROWS[2]) & (fy > BROWS[1]) & (fy < BROWS[3]) & (Pp[:, 1] < 90)
        print("cejas:", int((hair_f & brow).sum()), "caras con color de pelo que no llevan mechones")
        hair_f &= ~brow
        z_chin = frame[2] - 185.0 / frame[3]   # el mentón: 185 px debajo de los ojos
    hair_v = np.zeros(nv, bool)
    hair_v[tri[hair_f].ravel()] = True
    hv = np.nonzero(hair_v)[0]
    print("pelo:", int(hair_f.sum()), "caras,", int(hair_v.sum()), "vértices,",
          round(float(area[hair_f].sum()), 3), "m2")
    ed = np.zeros(len(me.edges) * 2, np.int64)
    me.edges.foreach_get("vertices", ed)
    ed = ed.reshape(-1, 2)

    def tangent(F_):
        return unit(F_ - np.einsum("ij,ij->i", F_, N)[:, None] * N)

    def smooth(F_, passes):
        for _ in range(passes):
            acc = F_.copy()
            cnt = np.ones(nv)
            np.add.at(acc, ed[:, 0], F_[ed[:, 1]])
            np.add.at(acc, ed[:, 1], F_[ed[:, 0]])
            np.add.at(cnt, ed[:, 0], 1)
            np.add.at(cnt, ed[:, 1], 1)
            F_ = tangent(acc / cnt[:, None])
        return F_

    # 1) caída por gravedad sobre la superficie; arriba de la cabeza, desde la coronilla hacia afuera
    crown = V[hv][np.argmax(V[hv, 2])]
    g = np.array([0.0, 0.0, -1.0])
    F = g - (N @ g)[:, None] * N
    rad = V - crown
    rad[:, 2] = 0
    rad = rad - np.einsum("ij,ij->i", rad, N)[:, None] * N
    w_top = smoothstep(0.35, 0.8, N[:, 2])[:, None]
    F = smooth(F * (1 - w_top) + unit(rad) * w_top, 4)
    # 2) hebras pintadas: orientación de la textura (tensor de estructura, perpendicular al gradiente)
    lum = gblur(tex @ np.array([0.299, 0.587, 0.114], np.float32), 1.0 * px)
    gy, gx = np.gradient(lum)
    sig = 5 * px
    j11, j22, j12 = gblur(gx * gx, sig), gblur(gy * gy, sig), gblur(gx * gy, sig)
    theta = 0.5 * np.arctan2(2 * j12, j11 - j22)
    coh = np.sqrt((j11 - j22) ** 2 + 4 * j12 ** 2) / (j11 + j22 + 1e-9)
    yi, xi = pix(fuv)
    th_f, co_f = theta[yi, xi], coh[yi, xi]
    du, dv = -np.sin(th_f) / tw, np.cos(th_f) / th
    P0, P1, P2 = V[tri[:, 0]], V[tri[:, 1]], V[tri[:, 2]]
    e1, e2 = P1 - P0, P2 - P0
    d1, d2 = tuv[:, 1] - tuv[:, 0], tuv[:, 2] - tuv[:, 0]
    det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
    ok = np.abs(det) > 1e-14
    det = np.where(ok, det, 1.0)
    Pu = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det[:, None]
    Pv = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / det[:, None]
    dir3 = Pu * du[:, None] + Pv * dv[:, None]
    dir3 = dir3 - np.einsum("ij,ij->i", dir3, fn)[:, None] * fn
    dn = np.linalg.norm(dir3, axis=1)
    dir3 = dir3 / np.maximum(dn, 1e-12)[:, None]
    wf = np.where(ok & hair_f & (dn > 1e-12), area * co_f, 0.0)
    Tv = np.zeros((nv, 3, 3))
    Tf = wf[:, None, None] * dir3[:, :, None] * dir3[:, None, :]
    for k in range(3):
        np.add.at(Tv, tri[:, k], Tf)
    for _ in range(3):   # promedio con los vecinos (tensores: no importa el sentido de cada hebra)
        acc = Tv.copy()
        np.add.at(acc, ed[:, 0], Tv[ed[:, 1]])
        np.add.at(acc, ed[:, 1], Tv[ed[:, 0]])
        Tv = acc
    vals, vecs = np.linalg.eigh(Tv[hv])
    e = vecs[:, :, 2]
    aniso = (vals[:, 2] - vals[:, 1]) / (vals[:, 2] + vals[:, 1] + 1e-15)
    cosF = np.einsum("ij,ij->i", e, F[hv])
    e = e * np.where(cosF < 0, -1.0, 1.0)[:, None]
    wgt = smoothstep(0.08, 0.4, aniso) * smoothstep(0.1, 0.35, np.abs(cosF))   # de costado: manda la gravedad
    G = F.copy()
    G[hv] = e * wgt[:, None] + F[hv] * (1 - wgt[:, None])
    G = smooth(tangent(G), 2)
    ang = np.degrees(np.arccos(np.clip(np.einsum("ij,ij->i", G[hv], F[hv]), -1, 1)))
    print("hebras de la textura: anisotropía mediana", round(float(np.median(aniso)), 2), "; peso medio",
          round(float(wgt.mean()), 2), "; desvío de la gravedad (mediana, p90):",
          np.percentile(ang, [50, 90]).round(0))
    kd = KDTree(len(hv))
    for vi in hv:
        kd.insert(V[vi], int(vi))
    kd.balance()
    bvh = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(t) for t in tri])

    def bary(p, fi):
        a, b, c = V[tri[fi]]
        v0, v1, v2 = b - a, c - a, p - a
        d00, d01, d11 = v0 @ v0, v0 @ v1, v1 @ v1
        d20, d21 = v2 @ v0, v2 @ v1
        den = d00 * d11 - d01 * d01
        if abs(den) < 1e-20:
            return np.array([1 / 3, 1 / 3, 1 / 3])
        b1 = (d11 * d20 - d01 * d21) / den
        b2 = (d00 * d21 - d01 * d20) / den
        bc = np.clip(np.array([1 - b1 - b2, b1, b2]), 0, 1)
        return bc / bc.sum()

    head = next((b for b in arm.data.bones if b.name.lower() == "head"), None) if arm is not None else None
    if head is not None:
        z_chin = (np.array(arm.matrix_world) @ np.array([*head.head_local, 1.0]))[2]
    elif z_chin is None:
        z_chin = V[:, 2].max() - 0.2 * (V[:, 2].max() - V[:, 2].min())
    # semillas: puntos al azar sobre las caras de pelo de afuera (por área; las de adentro, que miran al cuerpo
    # o a otra capa de pelo, no)
    hf = np.nonzero(hair_f)[0]
    p = area[hf] / area[hf].sum()
    seeds = []
    for fi in rng.choice(hf, 4 * N_CARDS, p=p):
        o = Vector(cen[fi] + fn[fi] * 0.002 * k_alto)
        if bvh.ray_cast(o, Vector(fn[fi]), 0.05 * k_alto)[0] is None:
            seeds.append(int(fi))
            if len(seeds) >= N_CARDS:
                break
    verts, faces, uvs, cols, vnrm = [], [], [], [], []
    n_tips = 0
    n_fixed = 0
    n_crumpled = 0
    card_area = 0.0
    for fi in seeds:
        b = rng.dirichlet(np.ones(3))
        pt = b @ V[tri[fi]]
        L = rng.uniform(*LEN) * k_alto
        wid = rng.uniform(*WIDTH) * k_alto
        off = rng.uniform(*OFFSET) * k_alto
        path, nrm, uvp = [], [], []
        ended = False
        for _ in range(int(L / step) + 1):
            loc, _n, idx, _d = bvh.find_nearest(Vector(pt))
            if loc is None or idx is None:
                break
            if not hair_f[idx]:
                ended = True    # se terminó el pelo
                break
            loc = np.array(loc)
            bc = bary(loc, idx)
            path.append(loc)
            nrm.append(unit(bc @ N[tri[idx]]))
            uvp.append(bc @ tuv[idx])
            near = kd.find_n(loc, 3)
            f = sum(G[j] / (d + 1e-4) for _, j, d in near)
            f = f / max(np.linalg.norm(f), 1e-9)
            pt = loc + f * step
        if len(path) < 4:
            continue
        P = np.array(path)
        Nn = np.array(nrm)
        UVp = np.array(uvp)
        # Una tira que se arruga: en la punta de un mechón (el pelo da la vuelta sobre sí mismo) el camino iba y
        # venía de un lado al otro de la punta, y la tira quedaba plegada en zigzag: un copito de capas traslúcidas
        # que se veía blancuzco (junto a la oreja). Se corta donde el camino pega la vuelta (más de 90 grados de un
        # paso al otro) o pasa a la cara de atrás; con un umbral más fino se cortaba un tercio de las tiras, en
        # cualquier onda marcada. (Los números al azar se piden igual que antes: las demás tiras salen idénticas.)
        cut = next((i for i in range(2, len(P))
                    if (P[i - 1] - P[i - 2]) @ (P[i] - P[i - 1]) < 0.0 or Nn[i] @ Nn[i - 1] < -0.2), len(P))
        crumpled = cut < len(P)
        if crumpled and ended and P[-1, 2] < z_chin:
            rng.integers(TIP[0], TIP[1] + 1)
        if crumpled:
            n_crumpled += 1
            P, Nn, UVp = P[:cut], Nn[:cut], UVp[:cut]
            if cut < 4:
                rng.integers(0, 4)
                rng.uniform(0.95, 1.05)
                continue
        if not crumpled and ended and P[-1, 2] < z_chin:   # punta suelta: sigue un poco en el aire, cayendo
            d_ = unit(unit(P[-1] - P[-2]) * 0.75 + g * 0.25)
            q = P[-1].copy()
            extra = []
            for _ in range(int(rng.integers(TIP[0], TIP[1] + 1))):
                q = q + d_ * step
                loc, n_, idx, dist = bvh.find_nearest(Vector(q))
                if loc is not None and dist < 0.004 * k_alto:   # que no se meta en el cuerpo
                    q = np.array(loc) + unit(np.array(n_)) * 0.004 * k_alto
                extra.append(q.copy())
            if extra:
                n_tips += 1
                P = np.vstack([P, extra])
                Nn = np.vstack([Nn, np.repeat(Nn[-1:], len(extra), 0)])
                UVp = np.vstack([UVp, np.repeat(UVp[-1:], len(extra), 0)])
        m = len(P)
        t = np.linspace(0, 1, m)
        T = unit(np.gradient(P, axis=0))
        B = unit(np.cross(Nn, T))
        ww = wid * (1 - 0.5 * t ** 2)
        C = P + Nn * off
        card_area += float((ww[:-1] * np.linalg.norm(np.diff(P, axis=0), axis=1)).sum())
        c0 = int(rng.integers(0, 4))
        base = len(verts)
        # El color de cada punto de la tira. Donde la tira pasa sobre algo que no es pelo (la punta de un mechón
        # apoyada en la oreja, un punto negro de la textura) toma el del punto con pelo más cercano de la misma tira:
        # con el color de lo que había abajo, esas tiras salían negras y en el juego se veían como un copito blanco.
        raw = texb[pix(UVp)]
        mxr, mnr = raw.max(1), raw.min(1)
        hue_r = 60.0 * (raw[:, 1] - raw[:, 2]) / np.maximum(mxr - mnr, 1e-6)
        good = ((raw[:, 0] >= mxr - 1e-6) & (hue_r > 18) & (hue_r < 55) & ((mxr - mnr) / np.maximum(mxr, 1e-6) > 0.15)
                & (mxr > 0.3))
        if not good.all():
            if good.any():
                k_ = np.arange(m)
                raw = raw[k_[good][np.abs(k_[:, None] - k_[good][None, :]).argmin(1)]]
            else:
                raw = np.repeat(hair_median[None, :], m, 0)
            n_fixed += 1
        col = to_lin(raw) * 1.1 * rng.uniform(0.95, 1.05)
        for i in range(m):
            for s in (-1, 1):
                verts.append(C[i] + B[i] * s * ww[i] / 2)
                uvs.append(((c0 + (0.03 if s < 0 else 0.97)) / 4, t[i]))   # raíz abajo, punta arriba
                cols.append((*np.clip(col[i], 0, 1), 1.0))
                vnrm.append(Nn[i])   # se sombrea como el pelo de abajo (si no, la tira plana brilla distinto)
        for i in range(m - 1):
            a0 = base + 2 * i
            faces.append((a0, a0 + 2, a0 + 3, a0 + 1))   # hacia afuera: (T x B) = N
    vx = np.array(verts)
    fa = np.array(faces)
    gn = np.cross(vx[fa[:, 1]] - vx[fa[:, 0]], vx[fa[:, 3]] - vx[fa[:, 0]])
    agree = np.einsum("ij,ij->i", gn, np.array(vnrm)[fa[:, 0]]) > 0
    print("color: en", n_fixed, "tiras hubo puntos sobre algo que no es pelo (toman el del pelo más cercano);",
          n_crumpled, "tiras arrugadas se cortaron donde pegaban la vuelta")
    print("mechones:", len(seeds), "semillas,", len(faces), "caras,", len(verts), "vértices,", n_tips,
          "puntas sueltas; cubren", round(card_area / float(area[hair_f].sum()), 2),
          "veces el pelo; caras hacia afuera:", round(float(agree.mean()) * 100, 1), "%")
    cm = bpy.data.meshes.new("mechones")
    cm.from_pydata([tuple(v) for v in verts], [], faces)
    cm.validate()
    uvl = cm.uv_layers.new(name="UV")
    lv = np.zeros(len(cm.loops), np.int64)
    cm.loops.foreach_get("vertex_index", lv)
    uvl.data.foreach_set("uv", np.array(uvs, np.float32)[lv].ravel())
    ca = cm.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    ca.data.foreach_set("color", np.array(cols, np.float32).ravel())
    cm.color_attributes.active_color = ca
    cm.shade_smooth()
    cm.normals_split_custom_set_from_vertices([tuple(n) for n in vnrm])
    cards = bpy.data.objects.new("mechones", cm)
    bpy.context.scene.collection.objects.link(cards)
    # material: color del pelo de abajo (vértices) por las hebras; transparencia suave (BLEND en glTF: con el
    # recorte, de lejos las hebras se juntaban en cintas macizas)
    mat = bpy.data.materials.new("mechones")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = strands_texture()
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    sock = {s.identifier: s for s in mix.inputs}
    sock["Factor_Float"].default_value = 1.0
    nt.links.new(vc.outputs["Color"], sock["A_Color"])
    nt.links.new(ti.outputs["Color"], sock["B_Color"])
    out = next(s for s in mix.outputs if s.identifier == "Result_Color")
    nt.links.new(out, bsdf.inputs["Base Color"])
    nt.links.new(ti.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = 0.8   # como el pelo de Meshy (más brilloso reflejaba rayas blancas)
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    mat.use_backface_culling = False
    cm.materials.append(mat)
    if arm is None:   # sin esqueleto: salen solos los mechones, quietos, donde está el cuerpo original
        ev.to_mesh_clear()
        bpy.ops.object.select_all(action="DESELECT")
        cards.select_set(True)
        bpy.ops.export_scene.gltf(filepath=str(DST), export_format="GLB", use_selection=True, export_apply=False,
                                  export_materials="EXPORT", export_animations=False, export_skins=False,
                                  export_vertex_color="ACTIVE")
        print("exportado (solo los mechones):", DST.name, round(DST.stat().st_size / 1e6, 2), "MB")
        return
    # pesos del esqueleto: los del pelo de abajo (cara de pelo más cercana, interpolados). Con el cuerpo entero, las
    # puntas sueltas tomaban los de la espalda o del top y, con el pelo que se mueve, quedaban atrás.
    src = body.copy()
    src.data = body.data.copy()
    src.modifiers.clear()
    bpy.context.scene.collection.objects.link(src)
    bm = bmesh.new()
    bm.from_mesh(src.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not hair_f[f.index]], context="FACES")
    bm.to_mesh(src.data)
    bm.free()
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = cards
    cards.select_set(True)
    dt = cards.modifiers.new("pesos", "DATA_TRANSFER")
    dt.object = src
    dt.use_vert_data = True
    dt.data_types_verts = {"VGROUP_WEIGHTS"}
    dt.vert_mapping = "POLYINTERP_NEAREST"
    dt.layers_vgroup_select_src = "ALL"
    dt.layers_vgroup_select_dst = "NAME"
    bpy.ops.object.datalayout_transfer(modifier=dt.name)
    bpy.ops.object.modifier_apply(modifier=dt.name)
    bpy.data.objects.remove(src, do_unlink=True)
    cards.parent = arm
    cards.matrix_parent_inverse = arm.matrix_world.inverted()
    am = cards.modifiers.new("Armature", "ARMATURE")
    am.object = arm
    arm.data.pose_position = "POSE"
    ev.to_mesh_clear()
    ratio = float(os.environ.get("MM_BODY_RATIO", "1"))   # para el visor: el cuerpo un poco más liviano
    if ratio < 1:
        dm = body.modifiers.new("menos", "DECIMATE")
        dm.ratio = ratio
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = body
        body.select_set(True)
        while body.modifiers[0].name != "menos":
            bpy.ops.object.modifier_move_up(modifier="menos")
        bpy.ops.object.modifier_apply(modifier="menos")
    if MODELO == "4" and "quieta" not in bpy.data.actions:
        # una acción "quieta" (la pose de reposo, dos claves iguales): el visor la usa para volver a pararla
        ad = arm.animation_data
        while ad.nla_tracks:
            ad.nla_tracks.remove(ad.nla_tracks[0])
        ad.action = bpy.data.actions.new("quieta")
        for pb in arm.pose.bones:
            pb.location, pb.rotation_quaternion, pb.scale = (0, 0, 0), (1, 0, 0, 0), (1, 1, 1)
            for f in (0, 1):
                for path in ("location", "rotation_quaternion", "scale"):
                    pb.keyframe_insert(path, frame=f, group=pb.name)
    if len(bpy.data.actions) > 1:       # varias acciones (correr, caminar): cada una en su pista, así salen todas
        ad = arm.animation_data
        while ad.nla_tracks:
            ad.nla_tracks.remove(ad.nla_tracks[0])
        ad.action = None
        for a in bpy.data.actions:
            track = ad.nla_tracks.new()
            track.name = a.name
            track.strips.new(a.name, int(a.frame_range[0]), a)
    if MODELO == "4":      # el cuerpo, mate como en la copia quieta del visor (más brilloso reflejaba rayas blancas)
        for n in body.active_material.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                n.inputs["Metallic"].default_value = 0.0
                n.inputs["Roughness"].default_value = 0.8
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=str(DST_RIG), export_format="GLB", use_selection=True, export_apply=False,
                              export_image_format="JPEG", export_jpeg_quality=90 if MODELO == "4" else 86,
                              export_materials="EXPORT", export_animations=True, export_skins=True,
                              export_animation_mode="ACTIONS")
    print("exportado:", DST_RIG.name, round(DST_RIG.stat().st_size / 1e6, 2), "MB")
    bpy.ops.wm.save_as_mainfile(filepath=str(DST_RIG.with_suffix(".blend")))


main()
