r"""Mechones para el pelo que se balancea de Meshy 4 (meshy_pelo4.py): tarjetas con hebras dibujadas, de cuatro tipos.

  A. hebras finas pegadas a la superficie (dan grano de cerca); transparentes;
  B. mechones anchos que nacen pegados y se despegan hacia la punta (son los que se leen como "más mechones");
  C. puntas del contorno: siguen el rulo de abajo y terminan un poco en el aire;
  D. pelitos sueltos en la coronilla, por detrás (ninguno sobre la frente).
Cada tarjeta lleva un solo tono en todo su largo, distinto del pelo de abajo (más claro o más oscuro, en mechas), y un
degradé de la raíz a la punta: con el color del pelo de abajo punto por punto no se veían. B y C van recortadas (se
dibujan como cosas macizas: no dependen del orden); A y D, transparentes. Los pesos salen de la misma función que
los del pelo (meshy_pelo4.chain_weights), evaluada en la línea central de cada tarjeta y corrida hacia la punta en
las que se despegan: se mueven con las cadenas, pero no idénticas al pelo de abajo.

Entrada: tiny_meshy4_pelo.blend y tiny_meshy4_pelo_cadenas.json (meshy_pelo4.py). Salida: tiny_meshy4_corre.glb y
.blend (cuerpo + pelo + mechones + esqueleto + acciones, más "quieta", la pose de reposo).
  TINY_MODELO=4  tools\run_limited.ps1 <blender> -b -t 4 --factory-startup --python tools\tiny3d\meshy_mechones4.py
Variables: MM_A, MM_B, MM_C, MM_D (cantidad de cada tipo), MM_SOLO=1 (exporta solo los mechones, para mirarlos).
"""
import colorsys
import json
import math
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshy_pelo4 as mp  # noqa: E402

MODELO = os.environ.get("TINY_MODELO", "4")
D = Path(__file__).resolve().parents[2] / "art_source" / "tiny3d" / f"meshy{MODELO}"
SRC = D / f"tiny_meshy{MODELO}_pelo.blend"
DST = D / f"tiny_meshy{MODELO}_corre.glb"
COUNT = {k: int(os.environ.get("MM_" + k, v)) for k, v in (("A", 1500), ("B", 950), ("C", 500), ("D", 200))}
# por tipo: largo (m), ancho en la raíz (m), separación de la superficie en la raíz y en la punta (m), puntos por
# tarjeta, giro alrededor de su eje en la punta (grados), columnas del atlas y cuánto varía el tono
KIND = {
    "A": dict(len=(0.08, 0.20), wid=(0.006, 0.010), off=((0.0025, 0.004), (0.003, 0.005)), pts=7, twist=(0, 15), cols=(0, 1, 2), tone=0.28),
    "B": dict(len=(0.14, 0.30), wid=(0.015, 0.026), off=((0.0005, 0.001), (0.010, 0.022)), pts=9, twist=(25, 40), cols=(3, 4, 5), tone=1.0),
    "C": dict(len=(0.06, 0.14), wid=(0.011, 0.018), off=((0.0005, 0.001), (0.004, 0.010)), pts=8, twist=(15, 35), cols=(3, 4, 5), tone=1.0),
    "D": dict(len=(0.03, 0.06), wid=(0.004, 0.006), off=((0.001, 0.002), (0.006, 0.015)), pts=4, twist=(0, 30), cols=(6, 7), tone=0.3),
}
STEP = 0.006            # m entre puntos al trazar el camino de cada tarjeta
ATLAS = 1024            # px del atlas de hebras (8 columnas de 128)
rng = np.random.default_rng(11)
smoothstep, unit = mp.smoothstep, mp.unit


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


def atlas():
    """El atlas de hebras: 8 columnas con margen. 0-2 "hebras" (pocas y gruesas, de largos distintos); 3-5 "mechón"
    (núcleo macizo que se afina en punta, con rayas adentro y hebras que se abren en los bordes); 6-7 "pelitos" (dos
    o tres pelos curvos). La raíz va en v = 0. El color (claro, para multiplicar) sigue más allá del borde."""
    n, cw, mg = ATLAS, ATLAS // 8, 8
    img = np.zeros((n, n, 4), np.float32)
    img[..., :3] = 0.9
    v = np.linspace(0, 1, n)[:, None]
    x = np.arange(cw)[None, :]
    inside = smoothstep(mg - 1, mg + 6, x) * (1 - smoothstep(cw - mg - 7, cw - mg, x))

    def strand(x0, width, v0, v1, wave, bright, col):
        cx = x0 + wave[0] * np.sin(v * wave[1] + wave[2])
        a = np.exp(-((x - cx) / width) ** 2) * smoothstep(v0, v0 + 0.1, v) * (1 - smoothstep(v1 - 0.22, v1, v))
        a = a * inside
        sl = img[:, col * cw:(col + 1) * cw]
        sl[..., :3] = np.where(((a > 0.02) & (a >= sl[..., 3]))[..., None], bright, sl[..., :3])
        sl[..., 3] = np.maximum(sl[..., 3], a)

    for col in (0, 1, 2):
        for x0 in np.linspace(mg + 10, cw - mg - 10, 5) + rng.uniform(-4, 4, 5):
            strand(x0, rng.uniform(2.6, 3.6), rng.uniform(0, 0.08), rng.uniform(0.7, 1.0),
                   (rng.uniform(1, 3), rng.uniform(4, 9), rng.uniform(0, 6)), rng.uniform(0.78, 1.0), col)
    for col in (3, 4, 5):       # el mechón: un manojo de hebras apretadas en el medio y más sueltas en los bordes
        sl = img[:, col * cw:(col + 1) * cw]
        mid = cw / 2 + 2.5 * np.sin(v * rng.uniform(3, 6) + rng.uniform(0, 6))
        half0, p_ = (cw / 2 - mg) * rng.uniform(0.6, 0.72), rng.uniform(1.4, 2.0)
        for q in np.linspace(-1, 1, 15) + rng.uniform(-0.05, 0.05, 15):
            edge = abs(q)
            v0, v1 = rng.uniform(0.0, 0.05 + 0.12 * edge), rng.uniform(0.78, 1.0) - 0.25 * edge * rng.uniform(0, 1)
            cx = mid + q * half0 * (1 - (v / max(v1, 0.3)) ** p_).clip(0, 1) ** 0.8 + (1.5 + 5 * edge) * smoothstep(0.35, 1, v) * np.sign(q) * rng.uniform(0, 1)
            a = np.exp(-((x - cx) / rng.uniform(3.2, 4.4)) ** 2) * smoothstep(v0, v0 + 0.07, v) * (1 - smoothstep(v1 - 0.18, v1, v))
            a = a * inside
            sl[..., :3] = np.where(((a > 0.02) & (a >= sl[..., 3]))[..., None], rng.uniform(0.80, 1.0), sl[..., :3])
            sl[..., 3] = np.maximum(sl[..., 3], a)
    for col in (6, 7):
        for _ in range(3):
            strand(rng.uniform(mg + 20, cw - mg - 20), rng.uniform(2.2, 3.0), 0.0, rng.uniform(0.75, 1.0),
                   (rng.uniform(6, 14), rng.uniform(2, 4), rng.uniform(0, 6)), rng.uniform(0.85, 1.0), col)
    im = bpy.data.images.new("hebras_mechones4", n, n, alpha=True)
    im.pixels.foreach_set(img.ravel())
    im.filepath_raw = str(D / "hebras_mechones4.png")
    im.file_format = "PNG"
    im.save()
    return im


def mesh_arrays(ob):
    """La malla de un objeto en el mundo (m): vértices, normales, triángulos (índices de vértice), UV por esquina."""
    me = ob.data
    mw = np.array(ob.matrix_world)
    nv = len(me.vertices)
    V = np.zeros(nv * 3)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
    Nn = np.zeros(nv * 3)
    me.vertices.foreach_get("normal", Nn)
    Nn = unit(Nn.reshape(-1, 3) @ mw[:3, :3].T)
    nl = len(me.loops)
    lvi = np.zeros(nl, np.int64)
    me.loops.foreach_get("vertex_index", lvi)
    luv = np.zeros(nl * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", luv)
    luv = luv.reshape(-1, 2).astype(np.float64)
    start = np.zeros(len(me.polygons), np.int64)
    me.polygons.foreach_get("loop_start", start)
    tot = np.zeros(len(me.polygons), np.int64)
    me.polygons.foreach_get("loop_total", tot)
    assert (tot == 3).all(), "la malla tiene caras que no son triángulos"
    tri = np.stack([lvi[start], lvi[start + 1], lvi[start + 2]], 1)
    tuv = np.stack([luv[start], luv[start + 1], luv[start + 2]], 1)
    return V, Nn, tri, tuv


def flow_field(V, N, tri, tuv, tex):
    """Hacia dónde va el pelo en cada vértice (vector tangente a la superficie): la caída por gravedad (arriba de la
    cabeza, desde la coronilla hacia afuera) y, donde la textura de Meshy tiene hebras pintadas, su orientación
    (tensor de estructura, llevado al 3D con el UV de cada triángulo), con el sentido que más baja."""
    nv, th, tw = len(V), tex.shape[0], tex.shape[1]
    px = tw / 2048
    e_ = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])

    def tangent(F_):
        return unit(F_ - np.einsum("ij,ij->i", F_, N)[:, None] * N)

    def smooth(F_, passes):
        for _ in range(passes):
            acc, cnt = F_.copy(), np.ones(nv)
            np.add.at(acc, e_[:, 0], F_[e_[:, 1]])
            np.add.at(acc, e_[:, 1], F_[e_[:, 0]])
            np.add.at(cnt, e_[:, 0], 1)
            np.add.at(cnt, e_[:, 1], 1)
            F_ = tangent(acc / cnt[:, None])
        return F_

    g = np.array([0.0, 0.0, -1.0])
    crown = V[np.argmax(V[:, 2])]
    F = g - (N @ g)[:, None] * N
    rad = V - crown
    rad[:, 2] = 0
    rad = rad - np.einsum("ij,ij->i", rad, N)[:, None] * N
    w_top = smoothstep(0.35, 0.8, N[:, 2])[:, None]
    F = smooth(F * (1 - w_top) + unit(rad) * w_top, 4)
    lum = gblur(tex @ np.array([0.299, 0.587, 0.114], np.float32), 1.0 * px)
    gy, gx = np.gradient(lum)
    sig = 5 * px
    j11, j22, j12 = gblur(gx * gx, sig), gblur(gy * gy, sig), gblur(gx * gy, sig)
    theta = 0.5 * np.arctan2(2 * j12, j11 - j22)
    coh = np.sqrt((j11 - j22) ** 2 + 4 * j12 ** 2) / (j11 + j22 + 1e-9)
    fuv = tuv.mean(1)
    xi = np.clip((fuv[:, 0] % 1) * tw, 0, tw - 1).astype(int)
    yi = np.clip((fuv[:, 1] % 1) * th, 0, th - 1).astype(int)
    du, dv = -np.sin(theta[yi, xi]) / tw, np.cos(theta[yi, xi]) / th
    P0, P1, P2 = V[tri[:, 0]], V[tri[:, 1]], V[tri[:, 2]]
    e1, e2 = P1 - P0, P2 - P0
    fn = unit(np.cross(e1, e2))
    area = 0.5 * np.linalg.norm(np.cross(e1, e2), axis=1)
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
    wf = np.where(ok & (dn > 1e-12), area * coh[yi, xi], 0.0)
    Tv = np.zeros((nv, 3, 3))
    Tf = wf[:, None, None] * dir3[:, :, None] * dir3[:, None, :]
    for k in range(3):
        np.add.at(Tv, tri[:, k], Tf)
    for _ in range(3):      # promedio con los vecinos (tensores: no importa el sentido de cada hebra)
        acc = Tv.copy()
        np.add.at(acc, e_[:, 0], Tv[e_[:, 1]])
        np.add.at(acc, e_[:, 1], Tv[e_[:, 0]])
        Tv = acc
    vals, vecs = np.linalg.eigh(Tv)
    e = vecs[:, :, 2]
    aniso = (vals[:, 2] - vals[:, 1]) / (vals[:, 2] + vals[:, 1] + 1e-15)
    cosF = np.einsum("ij,ij->i", e, F)
    e = e * np.where(cosF < 0, -1.0, 1.0)[:, None]
    wgt = (smoothstep(0.08, 0.4, aniso) * smoothstep(0.1, 0.35, np.abs(cosF)))[:, None]
    return smooth(tangent(e * wgt + F * (1 - wgt)), 2), fn, area


def rotate(v, axis, ang):
    """v girado `ang` alrededor de `axis` (Rodrigues)."""
    n = np.linalg.norm(axis)
    if n < 1e-9 or abs(ang) < 1e-9:
        return v
    k = axis / n
    return v * math.cos(ang) + np.cross(k, v) * math.sin(ang) + k * (k @ v) * (1 - math.cos(ang))


def to_lin(c):      # los píxeles de la textura vienen en sRGB; el color de los vértices es lineal
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


class Cards:
    """Las tarjetas de un material, a medida que se arman: vértices, caras, UV, color, normal y, para los pesos,
    el punto de la línea central que le toca a cada vértice y cuánto se corre hacia la punta."""

    def __init__(self):
        self.v, self.f, self.uv, self.col, self.nrm, self.mid, self.shift, self.count = [], [], [], [], [], [], [], 0

    def add(self, kind, P, Nn, base, color):
        """Una tarjeta de tipo `kind` sobre el camino P (con la normal del pelo Nn en cada punto). Nace del color del
        pelo de abajo (`base`) y pasa a su tono propio (`color`) en el primer tercio."""
        k = KIND[kind]
        m = k["pts"]
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        if s[-1] < 0.02:
            return False
        t = np.linspace(0, 1, m)
        P = np.stack([np.interp(t * s[-1], s, P[:, i]) for i in range(3)], 1)
        Nn = unit(np.stack([np.interp(t * s[-1], s, Nn[:, i]) for i in range(3)], 1))
        T = unit(np.gradient(P, axis=0))
        B = unit(np.cross(Nn, T))
        ang = (math.radians(rng.uniform(*k["twist"])) * rng.choice((-1.0, 1.0)) * t ** 1.5)[:, None]
        Bt = B * np.cos(ang) + Nn * np.sin(ang)             # el ancho, girado alrededor del eje de la tarjeta
        Nt = unit(np.cross(T, Bt))
        wide = kind in "BC"
        wid = rng.uniform(*k["wid"]) * ((1 - 0.87 * smoothstep(0.3, 1, t)) if wide else (1 - 0.88 * t ** 2))
        wid = wid * (0.35 + 0.65 * smoothstep(0.0, 0.14, t))       # nace angosta: sin arranque cuadrado
        o0, o1 = rng.uniform(*k["off"][0]), rng.uniform(*k["off"][1])
        off = o0 + (o1 - o0) * t ** 1.5                     # pegada en la raíz, despegada hacia la punta
        C = P + Nn * np.maximum(off, 0.0003)[:, None]
        col = int(rng.choice(k["cols"]))
        grad = 0.90 + 0.18 * smoothstep(0, 0.7, t) - 0.05 * smoothstep(0.8, 1.0, t)     # raíz un poco más oscura
        own = smoothstep(0.0, 0.3, t) * (1 - 0.5 * smoothstep(0.75, 1.0, t)) if wide else np.ones(m)   # (la punta vuelve
                                                            # a medias al color de abajo: sin pelitos oscuros en el borde)
        sh = rng.uniform(0.3, 0.8) * t ** 2 if kind != "A" else np.zeros(m)
        first = len(self.v)
        across = (-0.5, 0.0, 0.5) if wide else (-0.5, 0.5)
        for i in range(m):
            for a in across:
                bump = Nt[i] * (0.22 * wid[i]) if a == 0.0 else 0.0     # el medio, levantado: sección curva
                round_ = (1.05 if a == 0.0 else 0.90) if wide else 1.0  # (y los bordes, un poco más oscuros)
                self.v.append(C[i] + Bt[i] * a * wid[i] + bump)
                self.uv.append(((col + 0.06 + 0.88 * (a + 0.5)) / 8, t[i]))
                self.col.append((*np.clip((base + (color - base) * own[i]) * grad[i] * round_, 0, 1), 1.0))
                self.nrm.append(unit(Nn[i] * 0.75 + Nt[i] * 0.25 + (Bt[i] * (0.9 * a) if wide else 0.0)))
                self.mid.append(P[i])
                self.shift.append(sh[i])
        n = len(across)
        for i in range(m - 1):
            for j in range(n - 1):
                a0 = first + n * i + j
                self.f.append((a0, a0 + n, a0 + n + 1, a0 + 1))     # hacia afuera: (T x B) = N
        self.count += 1
        return True

    def build(self, name, arm, chains, hx, hy, mat):
        """El objeto con estas tarjetas, pesado al esqueleto con la misma función que el pelo."""
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(v) for v in self.v], [], self.f)
        me.validate()
        lv = np.zeros(len(me.loops), np.int64)
        me.loops.foreach_get("vertex_index", lv)
        me.uv_layers.new(name="UV").data.foreach_set("uv", np.array(self.uv, np.float32)[lv].ravel())
        ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        ca.data.foreach_set("color", np.array(self.col, np.float32).ravel())
        me.color_attributes.active_color = ca
        me.shade_smooth()
        me.normals_split_custom_set_from_vertices([tuple(n) for n in self.nrm])
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        Mi = np.array(arm.matrix_world.inverted())
        Pa = np.array(self.mid) @ Mi[:3, :3].T + Mi[:3, 3]            # al espacio del esqueleto (cm)
        W, cols = mp.chain_weights(Pa, chains, hx, hy, np.array(self.shift))
        for i, bone in enumerate(cols):
            q = np.round(W[:, i] * 256) / 256
            if not q.any():
                continue
            vg = ob.vertex_groups.new(name=bone)
            for val in np.unique(q):
                if val > 0:
                    vg.add(np.nonzero(q == val)[0].tolist(), float(val), "REPLACE")
        ob.parent = arm
        ob.matrix_parent_inverse = arm.matrix_world.inverted()
        ob.modifiers.new("Armature", "ARMATURE").object = arm
        return ob


def material(name, img, clip):
    """Color = el de los vértices por las hebras del atlas. Con clip, recortado (macizo donde el atlas pasa de 0,4);
    sin clip, transparencia suave."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = img
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    sock = {s.identifier: s for s in mix.inputs}
    sock["Factor_Float"].default_value = 1.0
    nt.links.new(vc.outputs["Color"], sock["A_Color"])
    nt.links.new(ti.outputs["Color"], sock["B_Color"])
    nt.links.new(next(s for s in mix.outputs if s.identifier == "Result_Color"), bsdf.inputs["Base Color"])
    if clip:
        gt = nt.nodes.new("ShaderNodeMath")
        gt.operation = "GREATER_THAN"
        gt.inputs[1].default_value = 0.4
        nt.links.new(ti.outputs["Alpha"], gt.inputs[0])
        nt.links.new(gt.outputs[0], bsdf.inputs["Alpha"])
    else:
        nt.links.new(ti.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = 0.8
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "DITHERED" if clip else "BLENDED"
    mat.use_backface_culling = False
    return mat


def main():
    bpy.ops.wm.open_mainfile(filepath=str(SRC))
    sc = bpy.context.scene
    arm = next(o for o in sc.objects if o.type == "ARMATURE")
    hair = sc.objects["pelo"]
    body = next(o for o in sc.objects if o.type == "MESH" and o is not hair)
    arm.data.pose_position = "REST"
    bpy.context.view_layer.update()
    V, N, tri, tuv = mesh_arrays(hair)
    Vb, _nb, trib, _uvb = mesh_arrays(body)
    img = next(n.image for n in hair.active_material.node_tree.nodes if n.type == "TEX_IMAGE" and n.image)
    tw, th = img.size
    tex = np.empty(tw * th * 4, np.float32)
    img.pixels.foreach_get(tex)
    tex = tex.reshape(th, tw, 4)[..., :3]
    texb = gblur(tex, 3 * tw / 2048)        # el color del pelo sin las hebras pintadas
    G, fn, area = flow_field(V, N, tri, tuv, tex)
    nf = len(tri)
    cen = V[tri].mean(1)
    bvh = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(t) for t in tri])
    bvh_body = BVHTree.FromPolygons([tuple(v) for v in Vb], [tuple(t) for t in trib])
    data = json.loads((D / f"tiny_meshy{MODELO}_pelo_cadenas.json").read_text(encoding="utf-8"))
    chains = [{"ang": c["angulo"], "name": c["nombre"], "J": np.array(c["articulaciones"])} for c in data["cadenas"]]
    hx, hy = data["eje"]
    ax = np.array(arm.matrix_world) @ np.array([hx, hy, 0.0, 1.0])
    psi = np.degrees(np.arctan2(cen[:, 0] - ax[0], -(cen[:, 1] - ax[1]))) % 360
    # caras de adentro de la peluca (miran al cuerpo) y de afuera (sin nada delante). Dos pruebas: un rayo por la
    # normal (si da en el cuerpo, es de adentro; si da en pelo a menos de 3 cm, está tapada) y otro hacia afuera del
    # eje de la cabeza (hacia arriba en la coronilla): si más allá hay pelo, o la cara mira bien hacia abajo, no es de
    # afuera (con el primero solo, las caras de abajo y de adentro que no apuntan al cuerpo pasaban por caras de afuera)
    away = np.concatenate([cen[:, :2] - ax[:2], np.zeros((nf, 1))], 1)
    away = unit(unit(away) + np.array([0.0, 0.0, 2.0]) * smoothstep(-0.10, -0.02, cen[:, 2] - V[:, 2].max())[:, None])
    inner, outer, under = np.zeros(nf, bool), np.zeros(nf, bool), 0
    for f in range(nf):
        o, d = Vector(cen[f] + fn[f] * 0.002), Vector(fn[f])
        if bvh_body.ray_cast(o, d, 0.20)[0] is not None:
            inner[f] = True
        elif bvh.ray_cast(o, d, 0.03)[0] is None:
            hit = bvh.ray_cast(Vector(cen[f] + away[f] * 0.015), Vector(away[f]), 0.30)[0]
            if hit is None and fn[f][2] > -0.7:
                outer[f] = True
            else:
                under += 1
                inner[f] = bool(fn[f] @ away[f] < 0)
    print(f"caras de abajo o tapadas que el rayo por la normal daba por caras de afuera: {under}")
    zlow = np.full(24, 9.0)                 # hasta dónde baja el pelo de afuera en cada sector de 15 grados
    for b in range(24):
        m = outer & ((psi // 15).astype(int) == b)
        if m.any():
            zlow[b] = np.percentile(cen[m, 2], 2)
    above = cen[:, 2] - zlow[(psi // 15).astype(int)]
    ztop = cen[outer, 2].max()
    zone = {"A": outer,
            "B": outer & (above > 0.10) & (cen[:, 2] < ztop - 0.03),
            "C": outer & ((above < 0.07) | (((psi < 78) | (psi > 282)) & (cen[:, 2] < ztop - 0.16))),
            "D": outer & (cen[:, 2] > ztop - 0.11) & (psi > 95) & (psi < 265)}
    print(f"pelo: {nf} caras; de afuera {int(outer.sum())} ({area[outer].sum():.3f} m2), de adentro {int(inner.sum())}; "
          + ", ".join(f"zona {k}: {area[z].sum():.3f} m2" for k, z in zone.items()))
    kd = KDTree(len(V))
    for i, v in enumerate(V):
        kd.insert(v, i)
    kd.balance()
    g = np.array([0.0, 0.0, -1.0])

    def bary(p, fi):
        a, b, c = V[tri[fi]]
        v0, v1, v2 = b - a, c - a, p - a
        d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1
        den = d00 * d11 - d01 * d01
        if abs(den) < 1e-20:
            return np.array([1 / 3, 1 / 3, 1 / 3])
        b1, b2 = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
        bc = np.clip(np.array([1 - b1 - b2, b1, b2]), 0, 1)
        return bc / bc.sum()

    stat = {"hops": 0, "climb": 0}

    def trace(f0, length, hops=0, turn=0.17):
        """El camino de una tarjeta desde la cara f0, siguiendo el pelo. Termina (ended) donde el pelo da la vuelta
        hacia la cara de adentro, dobla de golpe (el borde de un rulo: más que `turn`, el coseno, en dos pasos) o
        vuelve a subir después de haber bajado (a contrapelo: lo que subió se descarta). Con `hops`, al llegar al
        borde de una capa del pelo salta a la capa de abajo y sigue: el mechón pasa por encima del escalón."""
        pt = rng.dirichlet(np.ones(3)) @ V[tri[f0]]
        path, nrm, uvp, prev, ended = [], [], [], None, False
        zhi, ilo, skip = -9.0, 0, 0                     # el punto más alto y, después de él, el más bajo
        for _ in range(int(length / STEP) + 1 + hops):      # (una vuelta más por cada salto posible)
            loc, _n, idx, _d = bvh.find_nearest(Vector(pt))
            if loc is None:
                break
            loc = np.array(loc)
            stuck = bool(path) and np.linalg.norm(loc - path[-1]) < 0.3 * STEP    # clavado en el filo de una capa
            stop = stuck or bool(inner[idx])
            if not stop:
                f = np.zeros(3)
                for _c, j, d in kd.find_n(loc, 3):      # (el sentido, el del paso anterior: en un rulo el pelo sube)
                    f += (G[j] if prev is None or G[j] @ prev >= 0 else -G[j]) / (d + 1e-4)
                f = unit(f)
                stop = skip == 0 and len(path) >= 3 and f @ unit(path[-1] - path[-3]) < turn
            if not stop and path:
                if loc[2] > zhi:
                    zhi, ilo = loc[2], len(path)
                elif loc[2] < path[ilo][2] if ilo < len(path) else True:
                    ilo = len(path)
                elif loc[2] > path[ilo][2] + 0.008 and zhi - path[ilo][2] > 0.02:
                    del path[ilo + 1:], nrm[ilo + 1:], uvp[ilo + 1:]
                    stop = True
                    stat["climb"] += 1
            elif not stop:
                zhi = loc[2]
            if stop:
                ended = True
                if hops > 0 and len(path) >= 2:         # ¿sigue el pelo en la capa de abajo, 2 cm más abajo?
                    q = path[-1] + g * 0.022           # (lo primero que se ve desde afuera a esa altura)
                    aw = unit(np.array([q[0] - ax[0], q[1] - ax[1], 0.0]))
                    loc2, _n2, idx2, _d2 = bvh.ray_cast(Vector(q + aw * 0.04), Vector(-aw), 0.10)
                    if (loc2 is not None and outer[idx2] and loc2[2] < path[-1][2] - 0.008
                            and np.linalg.norm(np.array(loc2) - q) < 0.035
                            and unit(path[-1] - path[max(len(path) - 3, 0)]) @ unit(np.array(loc2) - path[-1]) > 0):
                        hops, ended, prev, skip = hops - 1, False, g, 3
                        stat["hops"] += 1
                        pt, zhi, ilo = np.array(loc2), path[-1][2], len(path) - 1
                        continue
                break
            bc = bary(loc, idx)
            path.append(loc)
            nrm.append(unit(bc @ N[tri[idx]]))
            uvp.append(bc @ tuv[idx])
            prev, skip = f, max(skip - 1, 0)
            pt = loc + f * STEP
        return np.array(path), np.array(nrm), np.array(uvp), ended

    def extend(P, Nn, extra):
        """La punta suelta: sigue `extra` m en el aire con la curva de los últimos pasos, que se va abriendo, y cae."""
        d1, d0 = unit(P[-1] - P[-2]), unit(P[-2] - P[-3])
        axis = np.cross(d0, d1)
        ang = math.asin(min(1.0, float(np.linalg.norm(axis))))
        q, out = P[-1].copy(), []
        for _ in range(int(extra / STEP)):
            ang *= 0.85
            d1 = unit(rotate(d1, axis, ang) * 0.92 + g * 0.08)
            q = q + d1 * STEP
            loc, n_, _i, dist = bvh.find_nearest(Vector(q))
            if loc is not None and dist < 0.004:    # que no se meta en el pelo
                q = np.array(loc) + unit(np.array(n_)) * 0.004
            locb, nb_, _ib, distb = bvh_body.find_nearest(Vector(q))
            if locb is not None and (distb < 0.006 or (q - np.array(locb)) @ np.array(nb_) < 0):
                break                               # ni en el cuerpo (de frente, se clavaba en la frente)
            out.append(q.copy())
        return (np.vstack([P, out]), np.vstack([Nn, np.repeat(Nn[-1:], len(out), 0)])) if out else (P, Nn)

    def pick(mask, n, spacing):
        """Hasta n caras al azar (por área) entre las de mask, separadas `spacing` m o más."""
        idx = np.nonzero(mask)[0]
        out, cells = [], set()
        for f in rng.choice(idx, min(len(idx), 14 * n), p=area[idx] / area[idx].sum()):
            key = tuple(np.floor(cen[f] / spacing).astype(int))
            if key not in cells:
                cells.add(key)
                out.append(int(f))
                if len(out) >= n:
                    break
        return out

    def tone(kind, a):
        """Cuánto más clara u oscura que el pelo de abajo va una tarjeta: en mechas alrededor de la cabeza."""
        nz = 0.3 * (math.sin(math.radians(a) * 13 + 1.0) + math.sin(math.radians(a) * 17 + 4.0)) + 0.25 * rng.uniform(-1, 1)
        f = rng.uniform(0.82, 0.92) if nz < -0.4 else (rng.uniform(1.12, 1.30) if nz > 0.3 else rng.uniform(0.96, 1.10))
        return (1 + KIND[kind]["tone"] * (f - 1)) * 1.14    # (x 1,14: las hebras del atlas oscurecen un poco)

    sets = {"mechones": Cards(), "mechones_finos": Cards()}
    for kind in "ABCD":
        cards, k, ok, tips = sets["mechones" if kind in "BC" else "mechones_finos"], KIND[kind], 0, 0
        spacing = 0.6 * math.sqrt(area[zone[kind]].sum() / max(COUNT[kind], 1))
        for f0 in pick(zone[kind], int(COUNT[kind] * 1.4), spacing):
            if ok >= COUNT[kind]:
                break
            P, Nn, UVp, ended = trace(f0, rng.uniform(*k["len"]), hops=2 if kind == "B" else 0,
                                      turn=0.6 if kind == "A" else 0.17)
            if len(P) < 4:
                continue
            xi = np.clip((UVp[:, 0] % 1) * tw, 0, tw - 1).astype(int)
            yi = np.clip((UVp[:, 1] % 1) * th, 0, th - 1).astype(int)
            base = np.median(to_lin(texb[yi, xi]), axis=0)
            end_psi = math.degrees(math.atan2(P[-1][0] - ax[0], -(P[-1][1] - ax[1]))) % 360
            low = P[-1][2] - zlow[int(end_psi // 15)] < 0.05           # terminó en el borde de abajo del pelo
            if ended and kind in "BC" and low and rng.uniform() < (0.6 if kind == "C" else 0.4):
                extra = rng.uniform(0.015, 0.035) if kind == "C" else rng.uniform(0.01, 0.02)
                P, Nn = extend(P, Nn, extra * (0.5 if end_psi < 78 or end_psi > 282 else 1.0))
                tips += 1
            ok += bool(cards.add(kind, P, Nn, base, base * tone(kind, psi[f0])))
        print(f"tipo {kind}: {ok} tarjetas de {COUNT[kind]} pedidas ({tips} con la punta en el aire)")
    print(f"caminos cortados porque volvían a subir: {stat['climb']}; saltos a la capa de abajo: {stat['hops']}")
    strands = atlas()
    obs = [c.build(name, arm, chains, hx, hy, material(name, strands, name == "mechones"))
           for name, c in sets.items() if c.count]
    print("mechones:", ", ".join(f"{o.name} {len(o.data.vertices)} vértices y {2 * len(o.data.polygons)} triángulos" for o in obs))
    arm.data.pose_position = "POSE"
    finish(sc, arm, body, hair, obs, chains)


def finish(sc, arm, body, hair, cards, chains):
    """La acción "quieta" (la pose de reposo: el visor la usa para pararla), el cuerpo mate y el .glb con todo."""
    ad = arm.animation_data
    acts = [a for a in bpy.data.actions if a.name != "quieta"]
    while ad.nla_tracks:
        ad.nla_tracks.remove(ad.nla_tracks[0])
    ad.action = bpy.data.actions.get("quieta") or bpy.data.actions.new("quieta")
    for pb in arm.pose.bones:
        pb.location, pb.rotation_quaternion, pb.scale = (0, 0, 0), (1, 0, 0, 0), (1, 1, 1)
        for f in (0, 1):
            for path in ("location", "rotation_quaternion", "scale"):
                pb.keyframe_insert(path, frame=f, group=pb.name)
    acts.append(ad.action)
    ad.action = None
    for a in acts:
        track = ad.nla_tracks.new()
        track.name = a.name
        strip = track.strips.new(a.name, int(a.frame_range[0]), a)
        if hasattr(strip, "action_slot") and strip.action_slot is None and len(a.slots):
            strip.action_slot = a.slots[0]
    for n in body.active_material.node_tree.nodes:      # mate (más brilloso reflejaba rayas blancas)
        if n.type == "BSDF_PRINCIPLED":
            n.inputs["Metallic"].default_value = 0.0
            n.inputs["Roughness"].default_value = 0.8
    sc.frame_set(0)
    bpy.ops.object.select_all(action="DESELECT")
    for o in ([] if os.environ.get("MM_SOLO") else [body, hair]) + cards + [arm]:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(DST), export_format="GLB", use_selection=True, export_apply=False,
                              export_image_format="JPEG", export_jpeg_quality=90, export_materials="EXPORT",
                              export_animations=True, export_skins=True, export_animation_mode="ACTIONS")
    print("exportado:", DST.name, round(DST.stat().st_size / 1e6, 2), "MB; acciones:", [a.name for a in acts])
    bpy.ops.wm.save_as_mainfile(filepath=str(DST.with_suffix(".blend")))
    bones = [f"{c['name']}_{k}" for c in chains for k in range(len(c["J"]) - 1)]
    if not mp.validate(DST, [a.name for a in acts], bones):
        raise SystemExit("el .glb no pasó la validación")


if __name__ == "__main__":
    main()
