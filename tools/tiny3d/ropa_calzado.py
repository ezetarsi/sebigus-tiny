r"""Calza a Tiny (Meshy 4) con botas o zapatos 3D de Meshy, en Blender. Gratis.
  ROPA_LOOK=botas_galaxia  tools\run_limited.ps1 <blender> -b -t 4 --factory-startup --python tools\tiny3d\ropa_calzado.py
Entrada: art_source/ropa3d/<look>/prenda_N.glb (meshy_ropa.py modelo: UNA sola bota, parada, sacada del look de
Diseño) y la Tiny entera. Qué hace:
  1. lleva la bota a su marco (apoyada en el piso, la punta hacia -X, el centro de la boca en el origen) y la aliviana;
  2. para cada pie: la escala según el largo del pie de Tiny, la gira hacia donde apuntan los pies, la pone con su
     tobillo a la altura del tobillo de Tiny y la boca centrada en la pierna. La del otro pie es su espejo (el cierre
     queda del lado de adentro en las dos). Si la pierna no entra en la boca, la caña se ensancha de a poco hacia
     arriba, y lo que quede tocando la pierna se despega;
  3. pesos: la caña sigue a la pierna (los pesos de la piel de al lado) y el resto de la bota va rígido con el pie;
  4. guarda dónde se corta el cuerpo (el pie y el tobillo quedan dentro de la bota: se sacan; Tiny tiene el pie
     apoyado de plano y la bota es de taco), cuánto más alta queda parada y dónde dobla la punta (para el hueso
     de la punta que suma ropa_conjunto.py).
Salidas: <look>/prenda_ajustada.glb (el par, con esqueleto), <look>/calzado.json y <look>/vista_<nombre>.png (con la
prenda de "con", si el look la nombra, para ver el conjunto).

Zapatillas bajas ("bajo" en el look; las de correr de la Carrera): no tienen caña, así que van por el pie y no por la
boca. Cada una se pone a lo largo del pie (el talón un poco detrás del de Tiny, lo que sobra adelante), centrada a lo
ancho y con la suela "alza" m por debajo de la planta. Va rígida con el pie, la parte de adelante dobla con los dedos
de Tiny (el hueso ToeBase: no hace falta un hueso aparte) y el borde del cuello acompaña un poco a la pierna. Del
cuerpo se saca lo que queda debajo del corte y todo lo que está delante del tobillo (el empeine y los dedos).
"""
import json
import math
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ropa_cuerpo import (OUT, base_image, coords, hide_below, import_piece, latest_glb, lighten, load_body, nearest,  # noqa: E402
                         push_out, render, smoothstep, taper_legs, unit, weld, world_mesh)

LOOK = os.environ.get("ROPA_LOOK", "botas_galaxia")
D = OUT / LOOK
# por look: "cuerpo" (la textura del cuerpo), "largo" (el largo de la bota respecto del pie de Tiny), "tobillo" (a qué
# parte del alto de la bota queda el tobillo), "cierre" (de qué lado tiene el cierre la bota en su marco, con la
# punta hacia -X: 1 = +Y, -1 = -Y; va del lado de adentro de cada pie), "caras" (por bota), "holgura" (m entre la
# pierna y la caña), "con" (la prenda del conjunto, para las vistas) y "brillo" (ver glitter). El tobillo de Tiny está
# alto (10,7 cm sobre la planta, para un pie de 20,7): con la bota un poco más abajo (0,70) la boca cae donde la
# pierna es más fina y la caña casi no hay que ensancharla
LOOKS = {
    "botas_galaxia": {"cuerpo": "galaxia", "largo": 1.04, "tobillo": 0.70, "cierre": 1, "caras": 16000, "holgura": 0.0025,
                      "con": "galaxia", "brillo": {"chispas": 0.014, "fuerza": 0.85, "tornasol": 0.10, "metal": 0.45}},
    # bajas: "alza" (m: lo que la suela baja de la planta de Tiny, o sea lo que la levanta), "hondo" (m: la pierna se
    # corta esto por debajo del borde del cuello, que se mide en la zapatilla), "afina" (cuánto se afina, hasta el
    # corte, la pierna que queda escondida: ver ropa_cuerpo.taper_legs), "atras" (qué parte de lo que la zapatilla tiene de más que el pie queda
    # detrás del talón), "adentro" (de qué lado, signo de Y en su marco, queda el dedo gordo; None = se mide en la
    # puntera), "lado" (px de las texturas), "sigue" (cuánto acompaña a la pierna el borde del cuello) y "separa" (m
    # que cada una se corre hacia afuera: con los pies juntos, las dos suelas se montaban 4 mm). La zapatilla no se
    # deforma para hacerle lugar al talón de Tiny (más ancho que ella ahí: asomaba piel por el costado del
    # contrafuerte): se afina la pierna escondida. Solo el cuello y la lengüeta se despegan del tobillo que se ve
    "zapatillas": {"cuerpo": None, "bajo": True, "largo": 1.13, "alza": 0.020, "hondo": 0.010, "afina": 0.30, "atras": 0.35, "adentro": None,
                   "caras": 40000, "lado": 2048, "holgura": 0.002, "sigue": 0.6, "separa": 0.003},
    # las del look LUCY_TEEN: bajas, lisas, todas lilas (el mismo calce que las de correr)
    "zapatillas_lila": {"cuerpo": None, "bajo": True, "largo": 1.13, "alza": 0.020, "hondo": 0.010, "afina": 0.30, "atras": 0.35,
                        "adentro": None, "caras": 40000, "lado": 2048, "holgura": 0.002, "sigue": 0.6, "separa": 0.003},
}
CFG = LOOKS[LOOK]
SIDES = ("Left", "Right")


def glitter(obj, cfg):
    """El brillo de las botas de Diseño es glitter tornasolado: lila con chispas blancas, rosas y celestes. Meshy lo
    dejó casi liso y metalizado. Acá se le suman a la textura de color las chispas (discos de unos 3 texels, al azar)
    y un tornasol suave entre rosa y celeste (un ruido grande), solo en la capellada (la suela y la tapa del taco,
    oscuras, quedan como están); en el mapa de metal y rugosidad, menos metal y las chispas más pulidas."""
    mats = [m for m in obj.data.materials]
    base = base_image(obj)
    mr = next((n.image for m in mats for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image
               and any(l.to_node.type.startswith("SEP") for l in n.outputs[0].links)), None)
    w, h = base.size
    px = np.empty(w * h * 4, np.float32)
    base.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    rgb = px[..., :3]
    upper = (rgb @ np.array([0.299, 0.587, 0.114], np.float32)) > 0.33
    rng = np.random.default_rng(5)
    # tornasol: ruido suave (una grilla gruesa agrandada y desenfocada)
    cell = 48
    noise = np.kron(rng.uniform(-1, 1, (h // cell + 1, w // cell + 1)), np.ones((cell, cell)))[:h, :w]
    for _ in range(3):
        for ax in (0, 1):
            noise = sum(np.roll(noise, k, ax) for k in range(-16, 17, 4)) / 9
    noise = (noise / max(np.abs(noise).max(), 1e-6))[..., None]
    pink, cyan = np.array([1.0, 0.55, 0.85]), np.array([0.55, 0.80, 1.0])
    tint = 1 + cfg["tornasol"] * (np.maximum(noise, 0) * (pink - 0.8) + np.maximum(-noise, 0) * (cyan - 0.8)) * 2.5
    # chispas
    n = int(cfg["chispas"] * h * w)
    ys, xs = rng.integers(0, h, n), rng.integers(0, w, n)
    palette = np.array([[1.0, 1.0, 1.0], [1.0, 0.78, 0.95], [0.72, 0.92, 1.0], [0.88, 0.80, 1.0], [1.0, 0.95, 0.80]])
    S = np.zeros((h, w, 3), np.float32)
    np.add.at(S, (ys, xs), (palette[rng.integers(0, len(palette), n)] * rng.uniform(0.35, 1.0, n)[:, None]).astype(np.float32))
    K = S.copy()
    for dy, dx, wgt in ((0, 1, 0.8), (1, 0, 0.8), (0, -1, 0.8), (-1, 0, 0.8), (1, 1, 0.45), (1, -1, 0.45), (-1, 1, 0.45), (-1, -1, 0.45)):
        K += wgt * np.roll(S, (dy, dx), (0, 1))
    K = np.clip(K, 0, 1) * cfg["fuerza"] * upper[..., None]
    out = np.where(upper[..., None], np.clip(rgb * tint, 0, 1), rgb)
    px[..., :3] = 1 - (1 - out) * (1 - K)
    base.pixels.foreach_set(px.ravel())
    base.update()
    if mr is not None and tuple(mr.size) == (w, h):
        q = np.empty(w * h * 4, np.float32)
        mr.pixels.foreach_get(q)
        q = q.reshape(h, w, 4)
        spark = K.max(2)
        q[..., 2] *= cfg["metal"]                       # B: metal
        q[..., 1] = q[..., 1] * (1 - 0.6 * spark)       # G: rugosidad (las chispas, pulidas)
        mr.pixels.foreach_set(q.ravel())
        mr.update()
    return n


def frame(boot):
    """La bota en su marco: apoyada en z = 0, la punta hacia -X y el centro de la boca en x = y = 0. Devuelve sus
    medidas (en sus unidades): alto, largo, la boca a lo largo y a lo ancho, y dónde dobla la punta (el medio de lo
    que apoya adelante)."""
    V = coords(boot)
    V[:, 2] -= V[:, 2].min()
    H = float(V[:, 2].max())
    turned = bool(V[V[:, 2] > 0.7 * H, 0].mean() < (V[:, 0].min() + V[:, 0].max()) / 2)
    if turned:
        V[:, :2] *= -1          # (media vuelta: la caña queda del lado +X y la punta hacia -X)
    rim = V[V[:, 2] > 0.97 * H]
    c = (rim.min(0) + rim.max(0)) / 2
    V[:, 0] -= c[0]
    V[:, 1] -= c[1]
    boot.data.vertices.foreach_set("co", V.ravel())
    boot.data.update()
    L = float(np.ptp(V[:, 0]))
    xs = np.linspace(V[:, 0].min() + 0.02 * L, 0.0, 40)
    low = np.array([V[np.abs(V[:, 0] - x) < 0.02 * L, 2].min() for x in xs])
    touch = xs[low < 0.012 * H]
    m = {"H": H, "L": L, "open_x": float(np.ptp(rim[:, 0])), "open_y": float(np.ptp(rim[:, 1])),
         "flex": float(np.median(touch)) if len(touch) else float(0.6 * V[:, 0].min()), "turned": turned}
    print("bota en su marco:", {k: round(v, 3) if isinstance(v, float) else v for k, v in m.items()})
    return V, m


def feet(arm, body):
    """De cada pie de Tiny en reposo: el tobillo (la cabeza del hueso Foot), hacia dónde apunta (por la planta) y su
    largo; y los vértices y triángulos de cada pierna (hueso dominante Leg, Foot o ToeBase)."""
    V, T = world_mesh(body)
    names = [g.name for g in body.vertex_groups]
    dom = np.zeros(len(V), np.int64)
    for v in body.data.vertices:
        if len(v.groups):
            dom[v.index] = max(v.groups, key=lambda e: e.weight).group
    out = {}
    for side in SIDES:
        head = {n: np.array(arm.matrix_world @ arm.data.bones[side + n].head_local) for n in ("Foot", "ToeBase")}
        leg = np.isin(dom, [names.index(side + n) for n in ("Leg", "Foot", "ToeBase")])
        sole = V[leg & (V[:, 2] < 0.03)]
        c = sole[:, :2].mean(0)
        _w, vec = np.linalg.eigh(np.cov((sole[:, :2] - c).T))
        d = vec[:, -1]
        bone = head["ToeBase"][:2] - head["Foot"][:2]
        d = d if d @ bone > 0 else -d
        out[side] = {"A": head["Foot"], "T": head["ToeBase"], "d": np.array([d[0], d[1], 0.0]), "len": float(np.ptp(sole[:, :2] @ d)),
                     "leg": leg, "bone": unit(np.array([bone[0], bone[1], 0.0]))}
    # los dos pies abiertos lo mismo (el promedio): el par queda espejado
    ang = {s: math.degrees(math.atan2(abs(out[s]["d"][0]), -out[s]["d"][1])) for s in SIDES}
    mean = math.radians(sum(ang.values()) / 2)
    for side in SIDES:
        sx = 1.0 if out[side]["A"][0] > 0 else -1.0
        out[side]["d"] = np.array([sx * math.sin(mean), -math.cos(mean), 0.0])
    print("pies: largo", {s: round(out[s]["len"], 4) for s in SIDES}, "; abiertos (grados, por la planta)", {s: round(a, 1) for s, a in ang.items()},
          "-> los dos a", round(math.degrees(mean), 1), "; tobillos", {s: np.round(out[s]["A"], 3).tolist() for s in SIDES})
    return V, T, dom, names, out


def fit(B, m, foot, legV):
    """Los vértices de la bota (en su marco) puestos en un pie. Devuelve los vértices en el mundo, si va espejada y
    sus datos (escala, piso, boca, corte, punta)."""
    A, d = foot["A"], foot["d"]
    n = np.array([d[1], -d[0], 0.0])                 # hacia dónde queda el +Y de la bota
    s = CFG["largo"] * foot["len"] / m["L"]
    zf = A[2] - CFG["tobillo"] * m["H"] * s
    zr = zf + m["H"] * s
    sel = legV[np.abs(legV[:, 2] - (zr - 0.012)) < 0.012]
    a, b = sel @ d, sel @ n
    c = d * (a.min() + a.max()) / 2 + n * (b.min() + b.max()) / 2
    room = 2 * (CFG["holgura"] + 0.002)
    kx = float(np.clip((np.ptp(a) + room) / (m["open_x"] * s), 1.0, 1.3))
    ky = float(np.clip((np.ptp(b) + room) / (m["open_y"] * s), 1.0, 1.3))
    P = B.copy()
    t = smoothstep(0.35 * m["H"], 0.75 * m["H"], P[:, 2])
    P[:, 0] *= 1 + (kx - 1) * t
    P[:, 1] *= 1 + (ky - 1) * t
    P *= s
    medial = np.array([-1.0 if A[0] > 0 else 1.0, 0.0, 0.0])
    mirror = bool((CFG["cierre"] * n) @ medial < 0)
    if mirror:
        P[:, 1] *= -1
    Wd = c[None] + (-P[:, 0])[:, None] * d[None] + P[:, 1][:, None] * n[None]
    Wd[:, 2] = zf + P[:, 2]
    info = {"escala": round(s, 5), "piso": round(float(zf), 4), "boca": round(float(zr), 4), "corte": round(float(zr) - 0.025, 4),
            "ancho": [round(kx, 3), round(ky, 3)], "espejada": mirror, "hacia": np.round(d, 4).tolist(),
            "punta": np.round(c + (-m["flex"] * s) * d + np.array([0, 0, zf + 0.012]), 4).tolist(),
            "pierna_en_la_boca": [round(float(np.ptp(a)), 4), round(float(np.ptp(b)), 4)],
            "boca_de_la_bota": [round(m["open_x"] * s * kx, 4), round(m["open_y"] * s * ky, 4)]}
    return Wd, mirror, info


def level(V):
    """Apoya la zapatilla de plano: Meshy la puede entregar algo inclinada (la foto la mira un poco desde arriba). Se
    ajusta un plano a lo más bajo de cada zona de la suela (sin las que quedan en el aire: el arco, la punta que
    sube) y se gira hasta dejarlo horizontal. Devuelve los vértices y cuántos grados estaba inclinada."""
    tilt = 0.0
    for _ in range(3):
        H = np.ptp(V[:, 2])
        gx = np.linspace(V[:, 0].min(), V[:, 0].max(), 9)
        gy = np.linspace(V[:, 1].min(), V[:, 1].max(), 4)
        pts = []
        for i in range(8):
            for j in range(3):
                m = (V[:, 0] >= gx[i]) & (V[:, 0] <= gx[i + 1]) & (V[:, 1] >= gy[j]) & (V[:, 1] <= gy[j + 1])
                if m.sum() > 20:
                    k = np.argmin(V[m, 2])
                    pts.append(V[m][k])
        pts = np.array(pts)
        keep = np.ones(len(pts), bool)
        for _r in range(4):
            X = np.c_[pts[keep, 0], pts[keep, 1], np.ones(int(keep.sum()))]
            co, *_ = np.linalg.lstsq(X, pts[keep, 2], rcond=None)
            res = pts[:, 2] - (np.c_[pts[:, 0], pts[:, 1], np.ones(len(pts))] @ co)
            keep = res < 0.03 * H
        nrm = unit(np.array([-co[0], -co[1], 1.0]))
        ang = math.degrees(math.acos(min(nrm[2], 1.0)))
        tilt = max(tilt, ang)
        if ang < 0.05:
            break
        ax = np.cross(nrm, [0.0, 0.0, 1.0])
        sn = np.linalg.norm(ax)
        ax = ax / sn
        K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
        R = np.eye(3) + sn * K + (1 - nrm[2]) * (K @ K)
        V = V @ R.T
    return V, tilt


def frame_low(shoe):
    """Una zapatilla baja en su marco: apoyada de plano en z = 0, a lo largo de X con la punta hacia -X y el talón
    en x = 0, centrada a lo ancho. Devuelve sus medidas: alto, largo y de qué lado (signo de Y) queda el dedo gordo
    (la puntera de una zapatilla está corrida hacia adentro)."""
    V = coords(shoe)
    V, tilt = level(V)
    c = V[:, :2].mean(0)
    _w, vec = np.linalg.eigh(np.cov((V[:, :2] - c).T))
    ang = math.atan2(vec[1, -1], vec[0, -1])
    R = np.array([[math.cos(ang), math.sin(ang)], [-math.sin(ang), math.cos(ang)]])
    V[:, :2] = (V[:, :2] - c) @ R.T
    V[:, 2] -= V[:, 2].min()
    H = float(V[:, 2].max())
    turned = bool(V[V[:, 2] > 0.7 * H, 0].mean() < (V[:, 0].min() + V[:, 0].max()) / 2)   # lo alto (el cuello) va atrás
    if turned:
        V[:, :2] *= -1
    V[:, 0] -= V[:, 0].max()
    V[:, 1] -= (V[:, 1].min() + V[:, 1].max()) / 2
    L = float(-V[:, 0].min())
    tip = V[V[:, 0] < -0.94 * L]
    wall = V[(V[:, 0] > -0.36 * L) & (V[:, 0] < -0.20 * L) & (np.abs(V[:, 1]) > 0.3 * np.ptp(V[:, 1]))]
    rim = float(np.percentile(wall[:, 2], 99))          # el borde del cuello a los costados (lo más bajo de la boca)
    inner = CFG.get("adentro") or (1.0 if tip[:, 1].mean() > 0 else -1.0)
    shoe.data.vertices.foreach_set("co", V.ravel())
    shoe.data.update()
    m = {"H": H, "L": L, "W": float(np.ptp(V[:, 1])), "rim": rim, "inner": float(inner), "tilt": tilt, "turned": turned,
         "giro": math.degrees(ang), "puntera": float(tip[:, 1].mean() / np.ptp(V[:, 1]))}
    print("zapatilla en su marco:", {k: round(v, 3) if isinstance(v, float) else v for k, v in m.items()})
    return V, m


def fit_low(B, m, foot, legV):
    """Los vértices de una zapatilla baja (en su marco) puestos en un pie: por el largo y el centro del pie."""
    A, d = foot["A"], foot["d"]
    n = np.array([d[1], -d[0], 0.0])
    s = CFG["largo"] * foot["len"] / m["L"]
    zf = -CFG["alza"]
    sole = legV[legV[:, 2] < 0.03]
    a, b = sole @ d, sole @ n
    heel = a.min() - CFG["atras"] * (m["L"] * s - np.ptp(a))
    medial = np.array([-1.0 if A[0] > 0 else 1.0, 0.0, 0.0])
    bc = (b.min() + b.max()) / 2 + CFG.get("separa", 0.0) * (-1.0 if n @ medial > 0 else 1.0)    # (un poco hacia afuera)
    P = B * s
    mirror = bool((m["inner"] * n) @ medial < 0)
    if mirror:
        P[:, 1] *= -1
    Wd = (heel - P[:, 0])[:, None] * d[None] + (bc + P[:, 1])[:, None] * n[None]
    Wd[:, 2] = zf + P[:, 2]
    rim = zf + m["rim"] * s
    cut = rim - CFG["hondo"]
    col = legV[np.abs(legV[:, 2] - (A[2] - 0.01)) < 0.012]          # la pierna a la altura del tobillo
    info = {"escala": round(s, 5), "piso": round(float(zf), 4), "boca": round(float(zf + m["H"] * s), 4), "corte": round(float(cut), 4),
            "espejada": mirror, "hacia": np.round(d, 4).tolist(), "largo": round(m["L"] * s, 4), "ancho": round(m["W"] * s, 4),
            "pie": round(foot["len"], 4), "borde": round(float(rim), 4),
            "afina": {"eje": np.round(col[:, :2].mean(0), 4).tolist(), "desde": round(float(rim + 0.003), 4),
                      "hasta": round(float(cut - 0.012), 4), "cuanto": CFG["afina"]},
            "frente": {"hacia": np.round(d, 4).tolist(), "desde": round(float((col @ d).max() + 0.012), 4),
                                                    "alto": round(float(A[2] - 0.005), 4)}}
    return Wd, mirror, info


def main():
    low = bool(CFG.get("bajo"))
    sc, arm, body = load_body(CFG.get("cuerpo"), rest=True, smooth=bool(CFG.get("cuerpo")))
    src = latest_glb(D)
    print("calzado:", src.name)
    boot = import_piece(sc, src, "bota")
    print("costuras soldadas:", weld(boot), "; liviana:", lighten(boot, CFG["caras"], side=CFG.get("lado", 1024)))
    if CFG.get("brillo"):
        print("brillo: chispas sumadas a la textura:", glitter(boot, CFG["brillo"]))
    B, m = frame_low(boot) if low else frame(boot)
    V, T, dom, names, F = feet(arm, body)
    W = np.zeros((len(V), len(names)))
    for v in body.data.vertices:
        for e in v.groups:
            W[v.index, e.group] = e.weight
    pieces, data, side_of = [], {}, []
    for side in SIDES:
        Wd, mirror, info = (fit_low if low else fit)(B, m, F[side], V[F[side]["leg"]])
        data[side] = info
        print(side, info)
        me = boot.data.copy()
        me.vertices.foreach_set("co", Wd.ravel())
        if mirror:
            me.flip_normals()
        me.update()
        ob = bpy.data.objects.new("bota_" + side, me)
        sc.collection.objects.link(ob)
        pieces.append(ob)
        side_of += [side] * len(Wd)
    bpy.data.objects.remove(boot, do_unlink=True)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in pieces:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = pieces[0]
    bpy.ops.object.join()
    shoes = bpy.context.view_layer.objects.active
    shoes.name = shoes.data.name = "prenda_" + LOOK
    bpy.ops.object.shade_smooth()
    side_of = np.array(side_of)
    # la pierna que queda a la vista (de cada corte para arriba): la caña no la toca
    cut = {s: data[s]["corte"] for s in SIDES}
    keep = np.zeros(len(V), bool)
    for s in SIDES:
        if low:     # (la pierna entera con su pie: una superficie cerrada, para saber bien qué queda adentro)
            keep |= F[s]["leg"]
        else:
            keep |= F[s]["leg"] & (V[:, 2] > cut[s] - 0.03)
    legT = T[keep[T].all(axis=1)]
    verts = [tuple(v) for v in V]
    legs = BVHTree.FromPolygons(verts, [tuple(int(i) for i in t) for t in legT])
    P = coords(shoes)
    zc = np.array([cut[s] for s in side_of])
    gap = np.where(P[:, 2] > zc - 0.004, CFG["holgura"], -1.0)       # (más abajo no hay pierna: nada que despegar)
    if low:     # solo alrededor del tobillo que queda a la vista: del corte para arriba y detrás del empeine
        dd = np.array([data[s]["frente"]["hacia"] for s in side_of])
        lim = np.array([data[s]["frente"]["desde"] for s in side_of])
        zr = np.array([data[s]["borde"] for s in side_of])
        gap = np.where((P[:, 2] > zr - 0.004) & ((P * dd).sum(1) < lim - 0.004), CFG["holgura"], -1.0)
    print("caña despegada de la pierna (vértices corridos, lo que más se corrió en m):", push_out(shoes, legs, gap))
    # pesos: de la piel de al lado en la caña; rígida con el pie de ahí para abajo
    P = coords(shoes)
    out = np.zeros((len(P), len(names)))
    for i, p in enumerate(P):
        s = side_of[i]
        w = np.zeros(len(names))
        if low:     # rígida con el pie; adelante dobla con los dedos; el borde del cuello acompaña un poco a la pierna
            t = CFG["sigue"] * float(smoothstep(cut[s] + 0.012, F[s]["A"][2] - 0.01, p[2]))
            toe = float(smoothstep(-0.02, 0.02, (p - F[s]["T"]) @ F[s]["d"]))
            w[names.index(s + "Foot")] = (1 - t) * (1 - toe)
            w[names.index(s + "ToeBase")] = (1 - t) * toe
        else:
            t = float(smoothstep(F[s]["A"][2] - 0.01, F[s]["A"][2] + 0.03, p[2]))
            w[names.index(s + "Foot")] = 1 - t
        if t > 0:
            l, _n, f, _d = legs.find_nearest(Vector(p))
            a, b, c = legT[f]
            v0, v1, v2 = V[a], V[b], V[c]
            e0, e1, e2 = v1 - v0, v2 - v0, np.array(l) - v0
            d00, d01, d11, d20, d21 = e0 @ e0, e0 @ e1, e1 @ e1, e2 @ e0, e2 @ e1
            den = d00 * d11 - d01 * d01 or 1e-12
            bv, bw = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
            ws = (1 - bv - bw) * W[a] + bv * W[b] + bw * W[c]
            w += t * ws / max(ws.sum(), 1e-9)
        out[i] = w / w.sum()
    for j, nme in enumerate(names):
        idx = np.nonzero(out[:, j] > 1e-3)[0]
        if len(idx):
            g = shoes.vertex_groups.new(name=nme)
            for i in idx:
                g.add([int(i)], float(out[i, j]), "REPLACE")
    mod = shoes.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    shoes.parent = arm
    shoes.matrix_parent_inverse = arm.matrix_world.inverted()
    # control: ¿se tocan las dos botas?, ¿asoma la pierna?
    L, R = P[side_of == "Left"], P[side_of == "Right"]
    print(f"entre las dos botas quedan {1000 * (L[:, 0].min() - R[:, 0].max()):.1f} mm; alza (lo que la bota baja del piso): "
          f"{1000 * -data['Left']['piso']:.1f} y {1000 * -data['Right']['piso']:.1f} mm")
    _l, _o, _i, sd = nearest(legs, P[gap > 0])
    print(f"control: la caña queda a {1000 * sd.min():.1f} mm de la pierna, como poco")
    fronts = {s: data[s]["frente"] for s in SIDES} if low else None
    thin = {s: data[s]["afina"] for s in SIDES} if low else None
    (D / "calzado.json").write_text(json.dumps({"corte": cut, "alza": round(-min(data[s]["piso"] for s in SIDES), 4), "bajo": low,
                                                "frente": fronts, "afina": thin, "pies": data, "bota": src.name}, indent=1))
    bpy.ops.object.select_all(action="DESELECT")
    shoes.select_set(True)
    arm.select_set(True)
    dst = D / "prenda_ajustada.glb"
    bpy.ops.export_scene.gltf(filepath=str(dst), export_format="GLB", use_selection=True, export_apply=False,
                              export_image_format="JPEG", export_jpeg_quality=90, export_materials="EXPORT",
                              export_animations=False, export_skins=True)
    print("exportado:", dst.name, round(dst.stat().st_size / 1e6, 2), "MB")
    if not os.environ.get("ROPA_SIN_RENDER"):
        if thin:
            print("cuerpo: vértices de las piernas afinados dentro de las zapatillas:", taper_legs(body, thin))
        print("cuerpo: caras sacadas (lo que queda dentro del calzado):", hide_below(body, cut, fronts))
        if CFG.get("con") and (OUT / CFG["con"] / "prenda_ajustada.glb").exists():      # la prenda del conjunto, para verlas juntas
            before = set(sc.objects)
            bpy.ops.import_scene.gltf(filepath=str(OUT / CFG["con"] / "prenda_ajustada.glb"))
            for o in [o for o in sc.objects if o not in before]:
                if o.type == "MESH" and len(o.data.vertices) > 100:
                    world = o.matrix_world.copy()
                    for mo in list(o.modifiers):
                        o.modifiers.remove(mo)
                    o.parent = None
                    o.matrix_world = world
            for o in [o for o in sc.objects if o not in before and (o.type != "MESH" or len(o.data.vertices) <= 100)]:
                bpy.data.objects.remove(o, do_unlink=True)
        feet_view = (0.42, 0.12, 900, 640)
        render(sc, D, [("frente", 0, (1.75, 0.80, 620, 1085)), ("tres", -35, (1.75, 0.80, 620, 1085)),
                       ("pies_frente", 0, feet_view), ("pies_tres", -40, feet_view), ("pies_perfil", -90, feet_view),
                       ("pies_adentro", 90, feet_view), ("pies_atras", 150, feet_view), ("pies_arriba", -40, (0.42, 0.16, 900, 640))])
    print("listo")


main()
