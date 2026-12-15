"""Tiny en 3D de verdad (no calco): geometría propia, colores y luces propios.

El calco (tiny_calco.py) proyecta el dibujo de la ficha sobre una forma tallada: de frente es exacto,
pero al girar se nota que es un dibujo pegado. Acá se arma un modelo como lo haría un modelador:
- cabeza: cortes suaves (superelipses) con las medidas de la ficha (ancho de la cara por altura y el
  perfil de frente, con nariz, labios y mentón);
- ojos: globos con el iris de la ficha; la piel de alrededor se apoya sobre ellos (párpados) y la
  abertura es la de la ficha, medida a mano; línea de pestañas y unas pestañas en el rabillo;
- piel de la cara: color de la ficha con rubor, y los rasgos (cejas, pestañas tupidas, nariz, labios)
  copiados de la ficha como detalle, sin sus luces;
- pelo (pelo.py) y cuerpo entero (cuerpo.py): volúmenes que se funden, medidos en las vistas de la ficha.
Las piezas de la cara quedan en el mismo lugar que en la vista de frente de la ficha (así el maquillaje
del juego sigue cayendo donde va).

Antes: python tools/tiny3d/cara_recorte.py   (recorte de la cara a doble resolución)
Uso:   blender -b -t 4 --factory-startup --python tools/tiny3d/tiny_real.py
Salida: art_source/tiny3d/real/tiny_real.blend, tiny_real.glb y capturas en art_source/tiny3d/real/*.png
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
import tiny_calco as TC  # noqa: E402  (medidas y utilidades de la ficha)
import cuerpo  # noqa: E402  (cuerpo entero con volúmenes que se funden)
import pelo  # noqa: E402  (mechones que se funden en una masa)
import esqueleto  # noqa: E402  (huesos, pesos y la carrera)
import cabeza  # noqa: E402  (la cabeza: cortes medidos en las cinco vistas, orejas, párpados)

ROOT = TC.ROOT
SRC = TC.SRC
OUT = ROOT / "art_source" / "tiny3d" / "real"
PX = TC.PX
H = 1384                       # alto de las vistas del busto (px de la ficha)

# Colores de la ficha técnica (los labios, el iris y las cejas salen de la ficha misma)
SKIN, HAIR = "FFD4C1", "FACBA7"
# Para el 3D, un poco más hondos que los de la ficha: con luz de verdad, los de la ficha se ven lavados
SKIN_3D = "F8C6B1"
HAIR_3D = ("E5AF82", "F7D4A8", "B98252")   # pelo: medio, claro y oscuro (medidos en el pelo de la ficha)
# la textura: el pelo con luz (los vértices lo oscurecen en los valles). Más rosado-dorado que antes: en el render
# el pelo quedaba oliva y oscuro al lado de la ficha (mediana C99E7C contra E1B39A).
HAIR_LIT = ("FBD3B0", "FFEBD5", "D8A47F")
CHEEKS = ((362, 352), (618, 352))   # centro del rubor (vista de frente del busto, px)
# Abertura de los ojos (borde de los párpados) para el modelo 3D, medida a mano en la ficha ampliada; el
# maquillaje del juego usa EYE_UPPER/EYE_LOWER de build_assets.py. Arriba y abajo comparten los rabillos.
OPEN_UPPER = [[(369, 299), (371.7, 290.8), (376.7, 285), (381.7, 281.7), (388.3, 278.3), (396.7, 276.3), (405, 275.3),
               (413.3, 275), (421.7, 275.3), (428.3, 276.3), (435, 278.3), (440, 281.7), (444.2, 286.7), (447, 293.3),
               (448.7, 301.7), (449.7, 310), (450, 318.3), (449.2, 323.3)],
              [(530.5, 310.5), (532.5, 303.3), (535.8, 295), (540, 288.3), (545, 283.3), (551.7, 279.2), (560, 275.8),
               (568.3, 274.7), (576.7, 274.2), (585, 274.7), (591.7, 275.8), (598.3, 278.3), (604.2, 282.5),
               (608.3, 288.3), (610.5, 295), (610.8, 302.5)]]
OPEN_LOWER = [[(369, 299), (371.7, 306.7), (376.7, 313.3), (383.3, 318.3), (391.7, 322.5), (401.7, 325), (411.7, 326.3),
               (421.7, 326.3), (431.7, 325.3), (441.7, 324.2), (449.2, 323.3)],
              [(530.5, 310.5), (535, 316.7), (541.7, 320.8), (550, 323.3), (560, 324.7), (570, 325), (580, 324.7),
               (590, 323.3), (598.3, 320.8), (605, 315.8), (609.2, 309.2), (610.8, 302.5)]]
IRIS_C = ((413.4, 303.0, 24.0), (564.6, 302.4, 24.5))   # centro (columna, fila) y radio del iris
EYE_R = cabeza.EYE_R           # radio del globo del ojo (px); el centro lo pone cabeza.eye_centers
FACE_BOX = (250, 150, 750, 580)  # recorte de la cara (cara_recorte.py), a doble resolución
# "base": el color base de Tiny parejo y solo los rasgos recortados de la ficha (cejas, boca, línea de pestañas),
# sin su textura ni su maquillaje (pedido de Ezequiel); "ficha": la cara con los colores de la ficha; "detalle"
FACE_PAINT = "base"
TOP_ROW, CHIN_PAD = 78, 36     # fila del tope del cráneo; filas debajo del mentón (después sigue el cuello)
N_RING = 240                   # puntos por corte


def srgb(hexstr: str, a=1.0):
    c = TC.srgb(hexstr)
    return (c[0], c[1], c[2], a)


def hex_rgb(hexstr: str):
    return tuple(int(hexstr[i:i + 2], 16) / 255 for i in (0, 2, 4))


# --- Medidas de la ficha -----------------------------------------------------------------

def measure():
    masks, info = {}, json.loads((SRC / "vistas.json").read_text())
    for name in TC.VIEWS:  # la alineación usa las cinco vistas; después solo frente y perfiles
        _, sil = TC.load(SRC / f"silueta_{name}.png")
        masks[name] = sil[..., 0] > 0.5
    axis, angle = TC.align(masks, info)
    eje = float(axis["frente"][0])
    ad, ai = float(axis["perfil_der"][0]), float(axis["perfil_izq"][0])
    idx = np.arange(H)
    has_d, a_d, b_d = TC.extents(masks["perfil_der"])
    has_i, a_i, b_i = TC.extents(masks["perfil_izq"])
    y_front = np.maximum(ad - b_d, a_i - ai)
    ok = has_d & has_i
    y_front = np.interp(idx, idx[ok], y_front[ok])
    w = masks["frente"].shape[1]
    face = TC.zone_mask("zonas.png", 3, H, w)
    hf, fa, fb = TC.extents(face)
    face_hw = np.where(hf, (fb - fa) / 2, 0.0)
    face_xc = np.where(hf, (fa + fb) / 2 - eje, 0.0)
    eye_row = int(np.mean([e[1] for e in info["frente"]["ojos"]]))
    look = np.arange(eye_row + 110, eye_row + 230)
    chin = int(look[np.argmax(y_front[look + 8] - y_front[look])])
    # Frente de la cara sin nariz, labios ni mentón (se sacan las salientes angostas del perfil).
    k = 28
    u = -y_front
    win = np.lib.stride_tricks.sliding_window_view(np.pad(u, k, mode="edge"), 2 * k + 1)
    u = np.lib.stride_tricks.sliding_window_view(np.pad(win.min(1), k, mode="edge"), 2 * k + 1).max(1)
    y_base = TC.smooth_rows(-u, 6)
    has_f, a_f, b_f = TC.extents(masks["frente"])
    left = np.interp(idx, idx[has_f], a_f[has_f]) - eje
    right = np.interp(idx, idx[has_f], b_f[has_f]) - eje

    def envelope(v, outer, win=40, avg=30):  # lo más afuera de cada ventana (sin los rulos), suave
        w_ = np.lib.stride_tricks.sliding_window_view(np.pad(v, win, mode="edge"), 2 * win + 1)
        return TC.smooth_rows(w_.min(1) if outer < 0 else w_.max(1), avg)
    hair_l, hair_r = envelope(left, -1), envelope(right, 1)
    back = np.minimum(ad - a_d, b_i - ai)  # atrás (y positivo): el más corto de los dos perfiles
    back = np.interp(idx, idx[ok], back[ok])
    hair_back = envelope(back, 1)
    print(f"medidas: eje {eje:.0f}, ojos fila {eye_row}, mentón {chin}")
    fhw = TC.smooth_rows(TC.smooth_rows(face_hw, 6), 6)
    win = np.lib.stride_tricks.sliding_window_view(np.pad(fhw, 45, mode="edge"), 91)
    face_env = TC.smooth_rows(win.max(1), 10)  # contorno de la cara (también a la altura de los ojos)
    return {"face_env": face_env,"hair_l": hair_l, "hair_r": hair_r, "hair_back": hair_back,
            "eje": eje, "y_front": TC.smooth_rows(y_front, 3), "y_base": TC.smooth_rows(y_base, 6),
            "face_hw": TC.smooth_rows(TC.smooth_rows(face_hw, 6), 6),
            "face_xc": float(np.median(face_xc[eye_row - 20:eye_row + 20])), "eye_row": eye_row,
            "chin": chin, "masks": masks, "axis": axis, "angle": angle}


def smooth01(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def fx(m, col):  # columna de la vista de frente -> x del modelo
    return col - m["eje"]


def fz(row):  # fila -> z (hacia arriba)
    return H - row


# --- Cabeza ---------------------------------------------------------------------------

def head_profile(m):
    """Por fila: medio ancho, adelante (y), atrás (y) y centro de la cabeza."""
    eye, chin = m["eye_row"], m["chin"]
    rows = np.arange(TOP_ROW, chin + CHIN_PAD + 1, 3)
    hw_face = m["face_hw"]
    skull = float(hw_face[eye - 30:eye + 10].max()) * 1.04
    dh = skull * 1.28                     # medio fondo del cráneo (más largo que ancho: la oreja cae ~30 px
                                          # detrás del eje, como en el perfil de la ficha)
    yb = m["y_base"]
    ymid0 = float(yb[eye]) + dh * 0.98    # centro del cráneo (en y)
    out = []
    for r in rows:
        if r <= eye:  # cráneo: cúpula
            t = (eye - r) / (eye - TOP_ROW)
            k = max(0.0, 1.0 - t ** 2.4) ** 0.5
            W = skull * max(k, 0.06)
            D = dh * max(k, 0.06)
            F = ymid0 - D
            if r > 150:  # frente: la cara de la ficha
                F = min(F, float(yb[r]) + 2.0) if r > 200 else F
            B = ymid0 + D
            ymid = ymid0
        elif r <= chin:  # cara: ancho de la ficha; atrás, la nuca
            t = (r - eye) / (chin - eye)
            W = max(float(hw_face[r]) * (1.02 + 0.06 * math.sin(math.pi * min(1.0, t * 1.4))), 34.0)
            W = max(W, skull * (1 - t) + 40 * t) if r < eye + 60 else W
            F = float(yb[r])
            B = ymid0 + dh * (1.0 - 0.35 * t)
            ymid = (F + B) / 2
        else:  # debajo del mentón: se cierra hacia el cuello
            t = (r - chin) / CHIN_PAD
            e = t * t * (3 - 2 * t)
            W0 = max(float(hw_face[chin]) * 1.02, 34.0)
            W = W0 + (61.0 - W0) * e
            F = float(yb[chin]) + (float(m["y_front"][min(chin + 60, H - 1)]) + 6 - float(yb[chin])) * e
            B = ymid0 + dh * 0.65 - (dh * 0.65 - 40) * e
            ymid = (F + B) / 2
        out.append((r, W, F, B, ymid))
    return out, skull


# Profundidad de la cara (px hacia adelante desde el eje de la cabeza), medida en la ficha: la línea del
# medio sale del perfil; los costados, de los rasgos vistos de perfil y en las vistas de 3/4 (con el giro
# medido por la separación de los ojos). (x desde el medio, fila del busto, profundidad), para un lado.
FACE_DEPTH = [
    (40, 315, 135), (76, 300, 122), (76, 276, 126), (76, 324, 124), (116, 300, 86),   # ojo: cuenca y rabillos
    (100, 262, 114), (104, 335, 110),                                                   # arriba y abajo del rabillo
    (60, 248, 152), (60, 205, 152),                                                     # cejas y frente
    (76, 345, 133), (95, 370, 132),                                                     # mejillas
    (22, 378, 165), (40, 392, 150), (48, 412, 140),                                     # nariz y boca
    (35, 462, 155), (70, 445, 125),                                                     # mentón
]
# (los costados de la cara los da la forma de la cabeza: con el cráneo de la profundidad de la ficha, los
# cachetes quedan donde los muestra la vista de 3/4)


def ring_front_depth(prof, x, row):
    """Profundidad (hacia adelante) de la cara redonda de base en (x, fila), sin los rasgos."""
    rows = np.array([p[0] for p in prof], np.float64)
    W, F, ymid = (np.interp(row, rows, [p[k] for p in prof]) for k in (1, 2, 4))
    t = np.clip(np.abs(x) / W, 0, 1)
    return -(ymid - (ymid - F) * (1 - t ** 2.6) ** (1 / 2.6))


def face_depth_map(m, prof):
    """Corrección de la profundidad de la cara en (x, fila): lo medido en la ficha menos la cara redonda de
    base, interpolado con placas delgadas; vale 0 en los costados y arriba/abajo de la cara (sin costuras)."""
    pts = []
    for r in range(186, 521, 8):  # el medio: el perfil de la ficha
        pts.append((0.0, float(r), -float(m["y_front"][r])))
    for x, r, d in FACE_DEPTH:
        pts += [(x, r, d), (-x, r, d)]
    res = [(x, r, d - float(ring_front_depth(prof, x, r))) for x, r, d in pts]
    rows = np.array([p[0] for p in prof], np.float64)
    for r in range(190, 511, 40):  # anclas: en el borde de la cara no se corrige nada
        w = float(np.interp(r, rows, [p[1] for p in prof]))
        res += [(0.92 * w, float(r), 0.0), (-0.92 * w, float(r), 0.0)]
    for r in (172.0, 532.0):
        res += [(x, r, 0.0) for x in (0.0, 50.0, -50.0, 100.0, -100.0)]
    P = np.array([(p[0] / 100.0, p[1] / 100.0) for p in res])
    v = np.array([p[2] for p in res])

    def kern(A, B):
        r = np.linalg.norm(A[:, None, :] - B[None, :, :], axis=2)
        return np.where(r > 0, r * r * np.log(np.maximum(r, 1e-9)), 0.0)
    n = len(P)
    K = kern(P, P) + np.eye(n) * np.where(P[:, 0] == 0, 0.0005, 0.01)  # el perfil, casi exacto
    Pm = np.hstack([np.ones((n, 1)), P])
    A = np.block([[K, Pm], [Pm.T, np.zeros((3, 3))]])
    sol = np.linalg.solve(A, np.concatenate([v, np.zeros(3)]))
    wts, aff = sol[:n], sol[n:]

    def f(x, row):
        Q = np.stack([np.atleast_1d(x) / 100.0, np.atleast_1d(row) / 100.0], 1)
        return kern(Q, P) @ wts + aff[0] + Q @ aff[1:]
    return f


def build_head(m):
    prof, skull = head_profile(m)
    fix = face_depth_map(m, prof)
    xc = m["face_xc"]
    verts, faces = [], []
    n = N_RING
    for (r, W, F, B, ymid) in prof:
        for j in range(n):
            t = 2 * math.pi * j / n
            c, s = math.cos(t), math.sin(t)
            nexp = 2.6 if s < 0 else 2.2
            x = W * math.copysign(abs(c) ** (2 / nexp), c)
            if s < 0:
                y = ymid - (ymid - F) * abs(s) ** (2 / nexp)
            else:
                y = ymid + (B - ymid) * abs(s) ** (2 / nexp)
            if s < 0:  # cara: la corrección medida en la ficha (de frente, perfil y 3/4)
                w = (1 - smooth01((abs(x) / W - 0.9) / 0.1)) * smooth01((r - 172) / 14) * (1 - smooth01((r - 518) / 14))
                if w > 0:
                    y -= float(fix(x, r)[0]) * w
            verts.append((x + xc, y, fz(r)))
    rings = len(prof)
    for i in range(rings - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            faces.append((a, a + n, b + n, b))
    top = len(verts)
    r0 = prof[0]
    verts.append((xc, r0[4], fz(r0[0]) + 2))
    for j in range(n):
        faces.append((top, j, (j + 1) % n))
    me = bpy.data.meshes.new("cabeza")
    me.from_pydata(verts, [], faces)
    me.validate()
    obj = bpy.data.objects.new("cabeza", me)
    bpy.context.scene.collection.objects.link(obj)
    smooth = obj.modifiers.new("suave", "CORRECTIVE_SMOOTH")
    smooth.iterations = 24
    smooth.use_only_smooth = True
    # se aplica ya: los párpados y los huecos de los ojos se hacen sobre la forma suavizada
    dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    obj.modifiers.remove(smooth)
    obj.data = me2
    obj.data.shade_smooth()
    m["neck_ring"] = prof[-1][:4]
    print(f"cabeza: {len(verts)} vértices, cráneo {skull:.0f} px")
    return obj


def surface_y(obj, x, z):
    """y de la superficie de adelante del objeto en (x, z) (rayo desde el frente)."""
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    hit, loc, *_ = ev.ray_cast(Vector((x, -2000, z)), Vector((0, 1, 0)))
    return loc.y if hit else None


def almond(m, i):
    up = [(fx(m, c), fz(r)) for c, r in OPEN_UPPER[i]]
    lo = [(fx(m, c), fz(r)) for c, r in OPEN_LOWER[i]]
    return up, lo


def opening(m, i):
    """Contorno cerrado de la abertura del ojo (x, z), bien denso."""
    up, lo = almond(m, i)
    poly = np.array(up + lo[::-1][1:-1], np.float64)
    return pem_resample(poly, 1.5)


def upper_lid(m, i):
    """Borde del párpado de arriba (x, z), desde el rabillo de afuera."""
    P = np.array(almond(m, i)[0], np.float64)
    return P if (i == 0) == (P[0, 0] < P[-1, 0]) else P[::-1]


def pem_resample(poly, step):
    closed = np.vstack([poly, poly[:1]])
    seg = np.linalg.norm(np.diff(closed, axis=0), axis=1)
    s_ = np.concatenate([[0], np.cumsum(seg)])
    t = np.arange(0, s_[-1], step)
    return np.stack([np.interp(t, s_, closed[:, 0]), np.interp(t, s_, closed[:, 1])], 1)


def poly_dist(P, poly):
    """Distancia (x, z) de cada punto al contorno; negativa adentro."""
    d = np.min(np.linalg.norm(P[:, None, :] - poly[None, :, :], axis=2), 1)
    inside = np.array([point_in_poly(tuple(p), [tuple(q) for q in poly[::4]]) for p in P])
    return np.where(inside, -d, d)


def point_in_poly(p, poly):
    x, y = p
    inside = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            inside = not inside
    return inside


def fit_eyes(head, m):
    """Globo de cada ojo: centrado en el iris de la ficha y a una profundidad tal que el borde de la
    abertura caiga sobre él (sin que el ojo salga demasiado de la cara)."""
    eyes = []
    for i in range(2):
        cc, cr, _ = IRIS_C[i]
        cx, cz = fx(m, cc), fz(cr)
        rim = opening(m, i)[::6]
        ys = []
        for x, z in rim:
            y = surface_y(head, x, z)
            if y is not None:
                dd = EYE_R ** 2 - (x - cx) ** 2 - (z - cz) ** 2
                ys.append(y + math.sqrt(max(dd, 0.0)))
        cy = float(np.median(ys))
        y0 = surface_y(head, cx, cz)
        cy = max(cy, y0 - 8 + EYE_R)  # la córnea, a lo sumo 8 px delante de la cara
        eyes.append((cx, cy, cz, EYE_R))
        print(f"ojo {i}: centro ({cx:.0f}, {cy:.0f}, fila {cr:.0f}), sale {y0 - (cy - EYE_R):.0f} px")
    return eyes


def shape_lids(head, m, eyes):
    """La piel alrededor de cada ojo se apoya sobre el globo (así nacen los párpados, sin huecos)."""
    me = head.data
    V = np.zeros((len(me.vertices), 3))
    me.vertices.foreach_get("co", V.ravel())
    for i, (cx, cy, cz, R) in enumerate(eyes):
        near = (np.abs(V[:, 0] - cx) < R + 30) & (np.abs(V[:, 2] - cz) < R + 30) & (V[:, 1] < cy)
        idx = np.nonzero(near)[0]
        d = poly_dist(V[idx][:, [0, 2]], opening(m, i))
        dd = R ** 2 - (V[idx, 0] - cx) ** 2 - (V[idx, 2] - cz) ** 2
        ys = cy - np.sqrt(np.maximum(dd, 0.0)) - 1.5
        w = np.clip(1 - d / 16.0, 0, 1)
        w = w * w * (3 - 2 * w) * (dd > 0)
        y = V[idx, 1] * (1 - w) + ys * w
        V[idx, 1] = np.where((dd > 0) & (d > 0) & (d < 10), np.minimum(y, ys - 0.5), y)
    me.vertices.foreach_set("co", V.ravel())
    me.update()


def cut_eye_holes(head, m, eyes):
    """Saca las caras de adentro de cada abertura y lleva el borde justo al contorno, sobre el globo."""
    import bmesh
    me = head.data
    bm = bmesh.new()
    bm.from_mesh(me)
    polys = [opening(m, i) for i in range(2)]
    kill = []
    for f in bm.faces:
        c = f.calc_center_median()
        if c.y > 60:
            continue
        for poly in polys:
            if not (poly[:, 0].min() - 6 <= c.x <= poly[:, 0].max() + 6 and
                    poly[:, 1].min() - 6 <= c.z <= poly[:, 1].max() + 6):
                continue
            pp = [tuple(q) for q in poly[::4]]
            if point_in_poly((c.x, c.z), pp) or sum(point_in_poly((v.co.x, v.co.z), pp) for v in f.verts) >= 2:
                kill.append(f)
                break
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    for v in bm.verts:
        if not v.is_boundary or v.co.y > 60:
            continue
        for i, poly in enumerate(polys):
            cx, cy, cz, R = eyes[i]
            if abs(v.co.x - cx) > R + 10 or abs(v.co.z - cz) > R:
                continue
            k = np.argmin((poly[:, 0] - v.co.x) ** 2 + (poly[:, 1] - v.co.z) ** 2)
            v.co.x, v.co.z = poly[k]
            dd = R ** 2 - (v.co.x - cx) ** 2 - (v.co.z - cz) ** 2
            v.co.y = cy - math.sqrt(max(dd, 0.0)) - 1.0
    bm.to_mesh(me)
    bm.free()
    print("huecos de los ojos:", len(kill), "caras")


# --- Ojos, pestañas y cejas --------------------------------------------------------------

def face_crop():
    """Recorte de la cara de la ficha a doble resolución (cara_recorte.py), filas de arriba a abajo."""
    _, a = TC.load(OUT / "cara_x2.png")
    return a[..., :3].astype(np.float32)


def crop_xy(col, row):
    return (np.asarray(col) - FACE_BOX[0]) * 2.0, (np.asarray(row) - FACE_BOX[1]) * 2.0


def sample_img(a, X, Y):
    """Bilineal de a (H, W, 3) en coordenadas de píxel (X columnas, Y filas)."""
    h, w = a.shape[:2]
    X = np.clip(X, 0, w - 1.001)
    Y = np.clip(Y, 0, h - 1.001)
    x0, y0 = np.floor(X).astype(int), np.floor(Y).astype(int)
    fx_, fy_ = (X - x0)[..., None], (Y - y0)[..., None]
    return (a[y0, x0] * (1 - fx_) * (1 - fy_) + a[y0, x0 + 1] * fx_ * (1 - fy_) +
            a[y0 + 1, x0] * (1 - fx_) * fy_ + a[y0 + 1, x0 + 1] * fx_ * fy_)


def eye_image(m, i, crop):
    """Textura del globo (vista de frente, 2R x 2R): blanco con sombra arriba y el iris de la ficha."""
    s = 256
    cc, cr, ri = IRIS_C[i]
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    bx = cc + (xx / (s - 1) - 0.5) * 2 * EYE_R          # columna y fila del busto de cada píxel
    by = cr + (yy / (s - 1) - 0.5) * 2 * EYE_R
    r = np.hypot(bx - cc, by - cr)
    white = np.array(hex_rgb("EAE3E3"))
    shade = 0.62 + 0.38 * np.clip((by - (cr - 26)) / 22, 0, 1)        # sombra del párpado de arriba
    edge = 1 - 0.08 * np.clip((r - 30) / 22, 0, 1)                    # apenas más gris hacia los rabillos
    rgb = white * (shade * edge)[..., None]
    cx_, cy_ = crop_xy(bx, by)
    iris = sample_img(crop, cx_, cy_)
    k = np.clip((ri + 0.8 - r) / 1.6, 0, 1)[..., None]
    rgb = rgb * (1 - k) + iris * k
    img = bpy.data.images.new(f"ojo_{i}", s, s)
    px = np.concatenate([rgb[::-1], np.ones((s, s, 1), np.float32)], 2)
    img.pixels.foreach_set(px.astype(np.float32).ravel())
    img.filepath_raw = str(OUT / f"ojo_{i}.png")
    img.file_format = "PNG"
    img.save()
    return img


def cornea_bulge(rho):
    """Cuánto sale la córnea delante del globo a la distancia rho del centro del iris (vista de frente)."""
    h, rc = cabeza.BULGE
    return h * np.clip(1 - (np.asarray(rho, np.float64) / rc) ** 2, 0, 1) ** 2


def eyeball(m, i, eye, crop):
    cx, cy, cz, R = eye
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=R, location=(cx, cy, cz))
    ob = bpy.context.object
    ob.name = f"ojo_{i}"
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > 0.2 * R], context="VERTS")
    ox = cx - (IRIS_C[i][0] - m["eje"])
    for v in bm.verts:  # córnea: el frente del globo, alrededor del iris, sale un poco (de perfil se ve el iris)
        v.co.y -= cornea_bulge(np.hypot(v.co.x + ox, v.co.z))
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.shade_smooth()
    me = ob.data
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    uv = me.uv_layers.new(name="UV")
    ox = cx - (IRIS_C[i][0] - m["eje"])   # del iris al centro del globo (el globo está corrido hacia la nariz)
    for loop in me.loops:  # UV de frente centrado en el iris: el iris mira adelante (-y)
        v = me.vertices[loop.vertex_index].co
        uv.data[loop.index].uv = (0.5 + (v.x + ox) / (2 * R), 0.5 + v.z / (2 * R))
    # brillo moderado: el reflejo grande es el pintado (como en la ficha); muy espejado, cada luz suma un punto
    me.materials.append(material(f"ojo_{i}", image=eye_image(m, i, crop), rough=0.2, spec=0.5))
    return ob


def tube(name, pts, radius, mat, taper=None, flat=1.0, bevel_res=4):
    """Curva con volumen por los puntos dados (x, y, z); taper: radio de cada punto (factor)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = bevel_res
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for k, p in enumerate(pts):
        bp = sp.bezier_points[k]
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
        bp.radius = taper[k] if taper else 1.0
    obj = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(obj)
    obj.scale = (1, 1, 1)
    if flat != 1.0:
        cu.bevel_mode = "OBJECT"
        prof = bpy.data.curves.new(name + "_perfil", "CURVE")
        ps = prof.splines.new("POLY")
        ps.points.add(15)
        for k in range(16):
            a = 2 * math.pi * k / 16
            ps.points[k].co = (radius * math.cos(a), radius * flat * math.sin(a), 0, 1)
        ps.use_cyclic_u = True
        po = bpy.data.objects.new(name + "_perfil", prof)
        bpy.context.scene.collection.objects.link(po)
        po.hide_render = True
        po.hide_viewport = True
        cu.bevel_object = po
    obj.data.materials.append(mat)
    return obj


def lashes(m, i, eye, mat):
    """Línea en el borde del párpado de arriba (más gruesa hacia afuera) y, encima, la franja de pestañas: sale
    del borde hacia afuera y arriba, más larga hacia el rabillo de afuera (de perfil la ficha muestra una línea
    gruesa de pestañas que se levanta adelante). Las pestañas finitas y la colita van pintadas."""
    cx, cy, cz, R = eye
    P = upper_lid(m, i)  # empieza en el rabillo de afuera
    pts, rad = [], []
    for k, (x, z) in enumerate(P):  # sobre el globo, del rabillo de afuera al de adentro
        dd = (R + cabeza.LID) ** 2 - (x - cx) ** 2 - (z - cz) ** 2   # sobre el borde del párpado
        pts.append((x, cy - math.sqrt(max(dd, 1.0)), z + 1.5))
        rad.append(1.0 - 0.7 * k / (len(P) - 1))
    line = tube(f"pestanas_{i}", pts, 2.6, mat, rad)   # la línea gruesa de la ficha (ya no va pintada)
    # mechoncitos: trazos finos que salen del borde hacia afuera del globo y hacia arriba, barridos hacia el
    # rabillo de afuera y más largos ahí, como las de la ficha (de frente se ven como pestañas; de perfil, un
    # flequillo); cerca del rabillo de adentro, cortitos
    Q = resample_poly(np.array(pts), 1.0)
    n = len(Q)
    c = np.array([cx, cy, cz])
    up = np.array([0.0, 0.0, 1.0])
    verts, faces = [], []
    for t in np.linspace(0.0, 0.82, 30):             # 0 = rabillo de afuera, 1 = de adentro
        k = int(round(t * (n - 1)))
        q = Q[k]
        tg = Q[min(k + 1, n - 1)] - Q[max(k - 1, 0)]
        tg /= np.linalg.norm(tg)                     # a lo largo del borde, hacia el rabillo de adentro
        out = (q - c) / np.linalg.norm(q - c)
        d = out * 0.55 + up * 0.55 - tg * (0.35 + 0.5 * (1 - t) ** 2)
        d /= np.linalg.norm(d)
        length = 3.5 + 11.0 * (1 - t) ** 1.3
        w = 2.8          # anchas en la base: de frente se juntan en la franja tupida de la ficha (de perfil se ven de canto)
        base = q - out * 0.6
        mid = q + d * length * 0.55 + up * length * 0.06
        tip = q + d * length + up * length * 0.18 - tg * length * 0.12
        b = len(verts)
        verts += [tuple(base - tg * w / 2), tuple(base + tg * w / 2), tuple(mid - tg * w * 0.3),
                  tuple(mid + tg * w * 0.3), tuple(tip)]
        faces += [(b, b + 1, b + 3, b + 2), (b + 2, b + 3, b + 4)]
    me = bpy.data.meshes.new(f"franja_{i}")
    me.from_pydata(verts, [], faces)
    me.validate()
    ob = bpy.data.objects.new(f"franja_{i}", me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    me.shade_smooth()
    return [line, ob]


def resample_poly(P, step):
    """Puntos cada `step` px a lo largo de una línea abierta (x, y, z)."""
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s_ = np.concatenate([[0], np.cumsum(seg)])
    t = np.arange(0, s_[-1] + 1e-6, step)
    return np.stack([np.interp(t, s_, P[:, d]) for d in range(3)], 1)


def join_pieces(head, objs):
    """Junta las pestañas con la cabeza (mallas): así el parpadeo es una sola forma (morph) en el glTF."""
    import bmesh
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    bm.from_mesh(head.data)
    for ob in objs:
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        while me.uv_layers:  # sin UV propio: si no, la cabeza se queda con otro mapa y pierde la textura
            me.uv_layers.remove(me.uv_layers[0])
        remap = []
        for mt in me.materials:  # el mismo material una sola vez
            names = [x.name for x in head.data.materials]
            if mt.name not in names:
                head.data.materials.append(mt)
                names.append(mt.name)
            remap.append(names.index(mt.name))
        n0 = len(bm.faces)
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]:
            f.material_index = remap[f.material_index] if remap else 0
            f.smooth = True
        data = ob.data
        bpy.data.objects.remove(ob)
        if isinstance(data, bpy.types.Mesh):
            bpy.data.meshes.remove(data)
        else:
            bpy.data.curves.remove(data)
        bpy.data.meshes.remove(me)
    bm.to_mesh(head.data)
    bm.free()


def lid_angles(m, i, eye, x):
    """Altura (ángulo alrededor del eje x del ojo) del borde de arriba y del de abajo de la abertura en x."""
    cx, cy, cz, R = eye
    up, lo = (np.array(sorted(c)) for c in almond(m, i))
    ru = np.sqrt(np.maximum(R * R - (x - cx) ** 2, 1.0))
    a_up = np.arcsin(np.clip((np.interp(x, up[:, 0], up[:, 1]) - cz) / ru, -1, 1))
    a_lo = np.arcsin(np.clip((np.interp(x, lo[:, 0], lo[:, 1]) - cz) / ru, -1, 1))
    return a_up, a_lo


def lid_uv(m, i, lash):
    """Color del párpado cerrado: un solo punto de la textura (parejo, sin las rayitas de las pestañas pintadas):
    la línea de pestañas en el borde de arriba de la abertura, o el párpado liso 22 px más arriba."""
    up = np.array(sorted(almond(m, i)[0]))
    x = IRIS_C[i][0] - m["eje"]
    row = float(np.interp(x, up[:, 0], H - up[:, 1])) + (-1.0 if lash else -22.0)
    return ((m["eje"] + x - FACE_BOX[0]) / (FACE_BOX[2] - FACE_BOX[0]), 1 - (row - FACE_BOX[1]) / (FACE_BOX[3] - FACE_BOX[1]))


def eyelids(head, m, eyes):
    """Párpados para el parpadeo: por cada ojo, un pedazo de esfera (radio R + 1,3: entre el globo y la piel) que
    cubre la abertura. Se agregan a la malla de la cabeza ya girados hacia arriba, escondidos bajo la piel; la
    forma "parpadeo" los baja. Color: el del párpado de la ficha justo encima de la abertura; abajo, la línea
    de pestañas. Devuelve, por ojo, los índices de sus vértices y su posición con el ojo cerrado."""
    import bmesh
    me = head.data
    bm = bmesh.new()
    bm.from_mesh(me)
    uvl = bm.loops.layers.uv.active
    out = []
    for i, (cx, cy, cz, R) in enumerate(eyes):
        up, lo = (np.array(sorted(c)) for c in almond(m, i))
        xs = np.linspace(up[:, 0].min() - 3, up[:, 0].max() + 3, 26)
        a_up, a_lo = lid_angles(m, i, eyes[i], xs)
        close = a_up - a_lo
        nv = 14
        rho = R + 1.3
        base = len(bm.verts)
        closed, uvs = [], []
        for j, x in enumerate(xs):
            rr = math.sqrt(max(rho * rho - (x - cx) ** 2, 1.0))
            for k in range(nv):
                t = k / (nv - 1)                                   # 0 = borde de abajo (pestañas), 1 = arriba
                el = (a_lo[j] - math.radians(2)) + t * (close[j] + math.radians(12))
                pc = np.array((x, cy - rr * math.cos(el), cz + rr * math.sin(el)))
                ix = IRIS_C[i][0] - m["eje"]
                b = cornea_bulge(math.hypot(pc[0] - ix, pc[2] - cz))
                if b > 0:  # sobre la córnea, el párpado cerrado se abomba con ella
                    dirv = (pc - np.array((cx, cy, cz))) / rho
                    pc = pc + dirv * (b + 0.8)
                pc = tuple(pc)
                po = (x, cy - rr * math.cos(el + close[j]), cz + rr * math.sin(el + close[j]))
                bm.verts.new(po)
                closed.append(pc)
                uvs.append(lid_uv(m, i, k < 2))
        bm.verts.index_update()
        bm.verts.ensure_lookup_table()
        for j in range(len(xs) - 1):
            for k in range(nv - 1):
                a, b = base + j * nv + k, base + (j + 1) * nv + k
                f = bm.faces.new((bm.verts[a], bm.verts[b], bm.verts[b + 1], bm.verts[a + 1]))
                f.material_index = 0
                f.smooth = True
                for loop in f.loops:
                    loop[uvl].uv = uvs[loop.vert.index - base]
        out.append((np.arange(base, base + len(xs) * nv), np.array(closed)))
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    return out


def blink_key(head, m, eyes, lids, lash_from):
    """Forma "parpadeo": los párpados (ver eyelids) bajan hasta cerrar el ojo y las pestañas (los vértices
    desde lash_from) giran con ellos alrededor del centro del globo. La piel no se mueve. Y una animación corta."""
    me = head.data
    V = np.zeros((len(me.vertices), 3))
    me.vertices.foreach_get("co", V.ravel())
    W = V.copy()
    for (idx, closed) in lids:
        W[idx] = closed
    first_lid = min(int(idx[0]) for idx, _ in lids)
    lash = np.arange(lash_from, first_lid)          # pestañas (los párpados van aparte)
    for i, eye in enumerate(eyes):
        cx, cy, cz, R = eye
        sel = lash[np.abs(V[lash, 0] - cx) < R + 10]
        x = V[sel, 0]
        a_up, a_lo = lid_angles(m, i, eye, x)
        phi = a_up - a_lo
        fwd, zz = cy - V[sel, 1], V[sel, 2] - cz
        r2 = np.hypot(fwd, zz)
        na = np.arctan2(zz, fwd) - phi
        W[sel, 1] = cy - r2 * np.cos(na)
        W[sel, 2] = cz + r2 * np.sin(na)
    head.shape_key_add(name="Basis", from_mix=False)
    k = head.shape_key_add(name="parpadeo", from_mix=False)
    k.data.foreach_set("co", W.ravel().astype(np.float32))
    for f, v in ((1, 0.0), (4, 1.0), (6, 1.0), (10, 0.0)):
        k.value = v
        k.keyframe_insert("value", frame=f)
    me.shape_keys.animation_data.action.name = "parpadeo"
    k.value = 0.0
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, 10
    sc.frame_set(1)


# --- Pelo (la forma está en pelo.py) -------------------------------------------------------

def strands_image():
    """Hebras del pelo: rayitas finas, franjas medianas y algunas anchas y suaves, todas a lo largo (v): la imagen
    solo cambia de costado (u), así que cada mechón la puede llevar a lo largo de su camino (pelo.lock_uvs). Es el
    color del pelo con luz (las crestas): los valles y los huecos los oscurecen los colores de los vértices."""
    w, h = 1024, 8
    rng = np.random.default_rng(3)
    x = np.arange(w, dtype=np.float32)
    col = np.zeros(w, np.float32)
    for n_, (w0, w1), amp in ((300, (1.0, 2.2), 0.05), (20, (3.0, 6.0), 0.02)):
        for k in range(n_):  # hebras finas, mechoncitos y franjas anchas
            c, wd, a = rng.uniform(0, w), rng.uniform(w0, w1), rng.uniform(-amp, amp)
            d = np.minimum(np.abs(x - c), w - np.abs(x - c))
            col += a * np.exp(-(d / wd) ** 2)
    shade = np.repeat(col[None, :], h, 0)
    base, light, dark = (np.array(hex_rgb(c), np.float32) for c in HAIR_LIT)
    k = shade[..., None]
    rgb = base + np.clip(k, 0, None) / 0.16 * (light - base) + np.clip(-k, 0, None) / 0.14 * (dark - base) * 0.8
    img = bpy.data.images.new("hebras", w, h)
    px = np.concatenate([np.clip(rgb, 0, 1)[::-1], np.ones((h, w, 1), np.float32)], 2)
    img.pixels.foreach_set(px.astype(np.float32).ravel())
    img.filepath_raw = str(OUT / "hebras.png")
    img.file_format = "PNG"
    img.save()
    return img


def hair_material():
    """Hebras (textura) por la sombra de los huecos entre mechones (color de los vértices)."""
    mt = material("pelo", image=strands_image(), rough=0.48, spec=0.35)
    nt = mt.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tex = next(nd for nd in nt.nodes if nd.type == "TEX_IMAGE")
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "color"
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(tex.outputs["Color"], mix.inputs["A"])
    nt.links.new(vc.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.15
    return mt


# --- Piel: colores pintados en el espacio de la vista de frente -------------------------------

def eye_openings_mask(m, h, w):
    """1 afuera, 0 adentro de las aberturas de los ojos (en la textura, a doble resolución)."""
    eyes_open = np.ones((h, w), np.float32)
    for i in range(2):
        poly = opening(m, i)
        cols, rws = poly[:, 0] + m["eje"], H - poly[:, 1]
        x0, x1 = int((cols.min() - FACE_BOX[0]) * 2) - 2, int((cols.max() - FACE_BOX[0]) * 2) + 3
        y0, y1 = int((rws.min() - FACE_BOX[1]) * 2) - 2, int((rws.max() - FACE_BOX[1]) * 2) + 3
        pp = [tuple(q) for q in np.stack([(cols - FACE_BOX[0]) * 2, (rws - FACE_BOX[1]) * 2], 1)[::3]]
        for yv in range(y0, y1):
            for xv in range(x0, x1):
                if point_in_poly((xv, yv), pp):
                    eyes_open[yv, xv] = 0.0
    return eyes_open


def skin_texture_base(m):
    """Piel de la cara: el color base de Tiny parejo (sin la textura de la ficha, sin su luz ni su maquillaje)
    y encima solo los rasgos, recortados de la ficha con su forma: las cejas (de un color parejo), la boca (los
    labios como en la ficha) y la línea fina de pestañas junto al borde del ojo (la gruesa y las pestañas son 3D)."""
    crop = face_crop()
    h, w = crop.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    bx, by = FACE_BOX[0] + xx / 2, FACE_BOX[1] + yy / 2
    xr = bx - (m["eje"] + m["face_xc"])
    base = np.array(hex_rgb(SKIN_3D))
    m["skin_base"] = SKIN_3D
    R_, G_ = crop[..., 0] + 1e-3, crop[..., 1]
    L = 0.3 * crop[..., 0] + 0.59 * crop[..., 1] + 0.11 * crop[..., 2]
    # cuánto más oscuro es cada punto que la piel de al lado (la piel desenfocada, sin rasgos oscuros ni rojos)
    skinish = ((G_ / R_ > 0.72) & (L > 0.62)).astype(np.float32)
    Ls = blur(L * skinish, 30) / np.maximum(blur(skinish, 30), 1e-3)
    deficit = np.clip(1 - L / np.maximum(Ls, 1e-3), 0, 1)
    eyes_open = eye_openings_mask(m, h, w)
    rgb = np.ones((h, w, 3), np.float32) * base

    def put(alpha, color):
        nonlocal rgb
        a = np.clip(alpha, 0, 1)[..., None]
        rgb = rgb * (1 - a) + np.asarray(color, np.float32) * a
    # cejas: dibujadas con la forma de la ficha, medida columna por columna en la de la izquierda (en la de la
    # derecha, de +92 para afuera la tapan el pelo y las pestañas; recortadas de la ficha salían con pelo pegado)
    ax_ = np.abs(xr)
    mid = np.interp(ax_, [34, 44, 60, 80, 100, 112, 120, 126, 132], [239, 237.5, 235, 231.5, 230, 232, 235, 239, 244])
    # (el comienzo es romo y redondeado, como en la ficha; solo la cola de afuera termina en punta)
    half = np.interp(ax_, [30, 33, 37, 48, 60, 80, 100, 112, 120, 126, 133], [0, 5.5, 7.5, 8.5, 9, 8.5, 8.5, 7.5, 6, 4.5, 0])
    ab = smoothstep_np(half + 1.3, half - 1.3, np.abs(by - mid)) * (half > 0.3)
    brow_col = np.array(hex_rgb("A0694F"))                       # el marrón de las cejas de la ficha
    inner = np.array(hex_rgb("B98269"))                          # el comienzo, más claro (como en la ficha)
    tcol = smoothstep_np(40, 64, ax_)[..., None]
    put(ab, inner * (1 - tcol) + brow_col * tcol)
    # boca: solo los labios de la ficha (bien rojos, con la línea de la boca) y su brillo, que adentro de los labios
    # no es rojo: se tapa el hueco cerrando la máscara. La sombra rosada de alrededor de la boca no
    red = (R_ - G_) / R_
    zone_m = ((by > 392) & (by < 448) & (np.abs(xr) < 80)).astype(np.float32)
    lip = np.clip((red - 0.40) / 0.10, 0, 1) * zone_m
    am = np.maximum(lip, (blur(lip, 10) > 0.42).astype(np.float32))   # tapa el hueco del brillo (~10 px)
    # el brillo pintado de la ficha (blanco) queda como una mancha: adentro del labio va el color del labio de al
    # lado (el brillo lo pone la luz del 3D)
    lipcol = np.stack([blur(crop[..., c] * lip, 6) for c in range(3)], -1) / np.maximum(blur(lip, 6), 1e-3)[..., None]
    put(blur(am, 1), crop * lip[..., None] + lipcol * (1 - lip[..., None]))
    # pestañas: solo la línea fina junto al borde del ojo (~4 px de la ficha), arriba y abajo
    closed = 1 - eyes_open
    ring = (blur(closed, 8) > 0.02) & (closed < 0.5)
    put(np.clip((deficit - 0.25) / 0.2, 0, 1) * ring, crop)
    # adentro de la abertura (el globo la tapa; el borde del párpado toma esto): lo de alrededor, desenfocado
    out_eye = (blur(eyes_open, 3) > 0.999).astype(np.float32)
    fill = ((np.stack([blur(rgb[..., c] * out_eye, 10) for c in range(3)], -1) + 0.02 * base)
            / (blur(out_eye, 10)[..., None] + 0.02))
    rgb = rgb * out_eye[..., None] + fill * (1 - out_eye[..., None])
    print("cejas: color", "".join(f"{int(round(c * 255)):02X}" for c in brow_col))
    img = bpy.data.images.new("piel", w, h)
    px = np.concatenate([rgb[::-1], np.ones((h, w, 1), np.float32)], 2)
    img.pixels.foreach_set(px.astype(np.float32).ravel())
    img.filepath_raw = str(OUT / "piel.png")
    img.file_format = "PNG"
    img.save()
    return img


def skin_texture(m):
    """Piel de la cara: el color de la ficha con rubor, y los rasgos (cejas, pestañas tupidas, pliegue del
    párpado, nariz, labios) copiados de la ficha como detalle: la imagen dividida por la piel de alrededor
    (desenfocada sin los rasgos), así se copian los rasgos y no las luces del dibujo."""
    if FACE_PAINT == "base":
        return skin_texture_base(m)
    crop = face_crop()
    h, w = crop.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    bx, by = FACE_BOX[0] + xx / 2, FACE_BOX[1] + yy / 2
    rows = np.clip(by.astype(int), 0, H - 1)
    hw = np.where((by > 250) & (by < 322), np.maximum(m["face_hw"][rows], 146.0), m["face_hw"][rows])
    face = (np.abs(bx - (m["eje"] + m["face_xc"])) < hw - 26) & (by > 165) & (by < m["chin"] - 4)
    R_, G_, B_ = crop[..., 0] + 1e-3, crop[..., 1], crop[..., 2]
    L = 0.3 * R_ + 0.59 * G_ + 0.11 * B_
    hair = (G_ / R_ > 0.78) & (B_ / R_ < 0.7) & (L > 0.5) & (by < 270)  # el mechón que cae sobre la frente
    mask = (face & ~hair).astype(np.float32)
    outer = blur(blur(mask, 12), 12)  # borde de la cara: se desvanece de a poco (no se estira en el costado)
    eyes_open = np.ones_like(mask)
    for i in range(2):  # la abertura del ojo no se pinta (ahí está el globo)
        poly = opening(m, i)
        cols, rws = poly[:, 0] + m["eje"], H - poly[:, 1]
        x0, x1 = int((cols.min() - FACE_BOX[0]) * 2) - 2, int((cols.max() - FACE_BOX[0]) * 2) + 3
        y0, y1 = int((rws.min() - FACE_BOX[1]) * 2) - 2, int((rws.max() - FACE_BOX[1]) * 2) + 3
        pp = [tuple(q) for q in np.stack([(cols - FACE_BOX[0]) * 2, (rws - FACE_BOX[1]) * 2], 1)[::3]]
        for yv in range(y0, y1):
            for xv in range(x0, x1):
                if point_in_poly((xv, yv), pp):
                    mask[yv, xv] = 0.0
                    eyes_open[yv, xv] = 0.0

    def nblur(img, wt, r):
        return blur(img * wt, r) / np.maximum(blur(wt, r), 1e-3)
    low = np.stack([nblur(crop[..., c], mask, 110) for c in range(3)], -1)
    dev = np.abs(crop / np.maximum(low, 1e-3) - 1).max(-1)
    wt = mask * (dev < 0.12)
    low = np.stack([nblur(crop[..., c], wt, 110) for c in range(3)], -1)  # solo lo muy grande es luz
    ratio = np.clip(crop / np.maximum(low, 1e-3), 0.12, 1.6)
    dev = ratio - 1  # lo que se aparta poco es luz del dibujo, no un rasgo: se saca
    ratio = 1 + np.sign(dev) * np.maximum(np.abs(dev) - 0.012, 0)
    # cejas: más suaves y menos naranjas (en la ficha son de pelito, no una franja pareja)
    brow = np.clip((290 - by) / 20, 0, 1)[..., None]
    soft = np.stack([blur(ratio[..., c], 1) for c in range(3)], -1)
    gray = soft.mean(-1, keepdims=True)
    ratio = ratio * (1 - brow) + (gray + (soft - gray) * 0.85) * brow
    mask = outer if FACE_PAINT == "ficha" else outer * blur(eyes_open, 2)
    rgb = np.ones((h, w, 3), np.float32) * np.array(hex_rgb(SKIN_3D))

    def paint(k, color, a):
        nonlocal rgb
        k = (k * a)[..., None]
        rgb = rgb * (1 - k) + np.array(hex_rgb(color)) * k
    if FACE_PAINT != "ficha":  # con la pintura de la ficha, el rubor ya viene (y en su lugar: de perfil, adelante)
        for cx, cy in CHEEKS:
            paint(np.exp(-(((bx - cx) / 50) ** 2 + ((by - cy) / 30) ** 2)), "FF8E9E", 0.42)
    detail = np.clip(rgb * (1 + (ratio - 1) * mask[..., None]), 0, 1)
    if FACE_PAINT == "ficha":
        # la cara pintada tal cual la ficha (con su sombreado y su color), un poco más honda para el 3D;
        # afuera del contorno, el color de piel de siempre
        painted = np.clip(crop * np.array(hex_rgb(SKIN_3D)) / np.array(hex_rgb(SKIN)), 0, 1)
        if "facing" in m:  # de costado, los rasgos sin la sombra de la ficha (si no, se ve el borde de una máscara)
            fxs, frows, fac = m["facing"]
            xi = np.clip((bx - m["eje"] - fxs[0]) / (fxs[1] - fxs[0]), 0, len(fxs) - 1.001)
            ri = np.clip((by - frows[0]) / (frows[1] - frows[0]), 0, len(frows) - 1.001)
            x0, r0 = xi.astype(int), ri.astype(int)
            ax, ar = xi - x0, ri - r0
            f = (fac[r0, x0] * (1 - ax) * (1 - ar) + fac[r0, x0 + 1] * ax * (1 - ar) +
                 fac[r0 + 1, x0] * (1 - ax) * ar + fac[r0 + 1, x0 + 1] * ax * ar)
            f = blur(f.astype(np.float32), 6)
            # La ficha trae su luz: la piel se oscurece donde la cara mira hacia el costado. Con la forma 3D se
            # sabe cuánto mira adelante cada punto; la luminancia típica de la piel de la ficha según eso
            # (mediana, sin ojos, cejas ni labios) es su sombra, y se saca: queda el color, y la luz la pone el 3D.
            # Se mide en cachetes y mandíbula (en la frente el dibujo es parejo aunque la frente sea en punta).
            L = (0.3 * crop[..., 0] + 0.59 * crop[..., 1] + 0.11 * crop[..., 2])
            plain = ((outer > 0.3) & (blur(eyes_open, 8) > 0.99) & (by > 330) & (np.abs(by - 412) > 26) &
                     (by < m["chin"] - 10) & (np.abs(bx - m["eje"]) > 45))   # cachetes hasta el borde de la cara
            bins = np.linspace(0, 1, 21)
            cen, med = [], []
            for b0, b1 in zip(bins[:-1], bins[1:]):
                sel = plain & (f >= b0) & (f < b1)
                if sel.sum() > 150:
                    cen.append((b0 + b1) / 2)
                    med.append(float(np.median(L[sel])))
            cen, med = np.array(cen), np.maximum.accumulate(np.array(med))   # más de frente, nunca más oscuro
            shade = np.interp(f, cen, med) / med[-1]
            print("sombra de la ficha según hacia dónde mira la piel:",
                  ", ".join(f"{c:.2f}:{v / med[-1]:.2f}" for c, v in zip(cen[::3], med[::3])))
            painted = np.clip(painted / np.clip(shade, 0.72, 1.0)[..., None], 0, 1)
            # la abertura de los ojos y su borde, con la piel de alrededor: si no, el párpado se lleva el blanco
            # del ojo de la ficha (de perfil se ve un aro claro)
            # el resto de la cabeza: el color de piel de la ficha (#FFD4C1) como lo ve el 3D; la mediana de la
            # cara no sirve (los cachetes tienen rubor y daba un naranja que se notaba al lado de la cara)
            base = np.array(hex_rgb(SKIN_3D))
            out_eye = (blur(eyes_open, 3) > 0.999).astype(np.float32)
            wsum_e = blur(out_eye, 10)[..., None] + 0.02
            fill = (np.stack([blur(painted[..., c] * out_eye, 10) for c in range(3)], -1) + 0.02 * base) / wsum_e
            painted = painted * out_eye[..., None] + fill * (1 - out_eye[..., None])
            detail = np.clip(detail * (base / np.array(hex_rgb(SKIN_3D)))[None, None, :], 0, 1)
            m["skin_base"] = "".join(f"{int(round(c * 255)):02X}" for c in base)
            print("piel de la cara sin la luz de la ficha:", m["skin_base"])
            # la pintura se va apagando antes del contorno de la cara de frente (ahí la ficha trae su sombra) y
            # donde la piel ya mira al costado; de ahí para afuera siguen sus colores de piel, desenfocados
            inner = blur(blur((face & ~hair).astype(np.float32) * (np.abs(bx - (m["eje"] + m["face_xc"])) < hw - 44), 22), 22)
            mask = np.minimum(mask, inner) * smoothstep_np(0.18, 0.45, f)
            # alrededor de cada ojo se pinta aunque esté cerca del contorno: la línea de pestañas y las pestañas
            # son rasgos, no la sombra del dibujo. Solo donde la piel mira adelante: pintada de frente, en la sien
            # se estira en una raya oscura hasta la oreja (la colita la hacen las pestañas 3D)
            eye_zone = smoothstep_np(0.03, 0.2, blur(1 - eyes_open, 36)) * smoothstep_np(0.12, 0.32, f)
            mask = np.maximum(mask, eye_zone)
            # hacia afuera de la pintura, sus mismos colores desenfocados (y de a poco la piel de siempre): no
            # queda un borde donde termina
            skin_only = mask * wt * (blur(eyes_open, 8) > 0.99)   # solo piel (sin cejas, pestañas ni labios)
            wsum = blur(skin_only, 40)[..., None] + 0.02                # lejos de la piel pintada: el color base
            ext = (np.stack([blur(painted[..., c] * skin_only, 40) for c in range(3)], -1) + 0.02 * base) / wsum
            far = smoothstep_np(0.04, 0.0, blur(mask, 60))[..., None]   # a ~30 px de la pintura, la piel de siempre
            detail = detail * far + np.clip(detail * ext / np.maximum(base, 1e-3), 0, 1) * (1 - far)
        rgb = detail * (1 - mask[..., None]) + painted * mask[..., None]
        # Piel pareja: además de la luz, la ficha trae el sombreado del contorno (la mandíbula, las sienes y el
        # mentón más oscuros); en 3D la cara quedaba como una máscara con un borde donde terminaba la pintura. Se
        # divide todo por su color de fondo (desenfocado, solo piel: sin rasgos, sin rubor y lejos de los ojos) y
        # se multiplica por la piel de siempre: quedan los rasgos y el rubor sobre el mismo color de piel que
        # sigue afuera de la cara (y en el cuerpo).
        Rp, Gp = rgb[..., 0] + 1e-3, rgb[..., 1]
        plain_skin = wt * (blur(eyes_open, 8) > 0.99) * (Gp / Rp > 0.66)   # sin rubor (más rosado) ni labios
        lowp = ((np.stack([blur(rgb[..., c] * plain_skin, 50) for c in range(3)], -1) + 0.02 * base)
                / (blur(plain_skin, 50)[..., None] + 0.02))
        # en el borde de la cara va derecho a la piel de siempre: si no, ahí quedaba la pintura como estaba (más
        # clara o más oscura) y se veía el borde del óvalo. Se mide con el contorno de la cara (con labios, ojos y
        # rubor adentro): medido con la piel sola, los labios y las pestañas contaban como borde y se borraban
        rel = smoothstep_np(0.3, 0.8, outer)
        # el rubor (lo rosado) se apaga más de a poco antes del contorno: en la ficha está justo en el borde de la
        # cara de frente, y cortado ahí en el 3/4 se veía el borde de una mancha en el cachete
        pink = np.clip((0.74 - rgb[..., 1] / (rgb[..., 0] + 1e-3)) / 0.10, 0, 1)
        rel_w = smoothstep_np(0.25, 0.95, blur(outer, 26))
        rel = (rel * (1 - pink) + np.minimum(rel, rel_w) * pink)[..., None]
        rgb = np.clip(base * (1 + (rgb / np.maximum(lowp, 1e-3) - 1) * rel), 0, 1)
        # la abertura de los ojos (y 1,5 px de borde), con la piel de alrededor ya armada: ahí va el globo, y el
        # borde del párpado (que de costado se ve) no se lleva el blanco del ojo de la ficha
        out_eye = (blur(eyes_open, 3) > 0.999).astype(np.float32)
        # el párpado, liso: la línea gruesa de pestañas de la ficha (10-14 px encima de la abertura) pintada de
        # frente cae en 3D sobre el párpado que se curva sobre el globo, y de perfil se veía como una mancha
        # oscura detrás del ojo. Queda una línea fina junto al borde; el resto es el color del párpado de al lado
        # (la línea gruesa y las pestañas largas las hacen las pestañas 3D)
        closed = 1 - eyes_open
        ring = (blur(closed, 34) > 0.01) & (closed < 0.5)                 # hasta ~17 px de la abertura, afuera
        lum = rgb.mean(-1)
        lightw = (ring & (lum > 0.55)).astype(np.float32)
        # (promedio amplio, y sin piel clara cerca, la piel de siempre: si no, en la franja gruesa daba negro)
        lid = ((np.stack([blur(rgb[..., c] * lightw, 30) for c in range(3)], -1) + 0.05 * base)
               / (blur(lightw, 30)[..., None] + 0.05))
        dark = np.clip((0.48 - lum) / 0.18, 0, 1) * ring * (blur(closed, 9) < 0.06)   # solo pestañas, no piel en sombra
        rgb = rgb * (1 - dark[..., None]) + lid * dark[..., None]
        wsum_e = blur(out_eye, 10)[..., None] + 0.02
        fill = (np.stack([blur(rgb[..., c] * out_eye, 10) for c in range(3)], -1) + 0.02 * base) / wsum_e
        rgb = rgb * out_eye[..., None] + fill * (1 - out_eye[..., None])
    else:
        rgb = detail
    chin = np.clip((by - (m["chin"] - 12)) / 40, 0, 1)  # debajo del mentón, en sombra suave (sigue en el cuello)
    rgb = rgb * (1 - 0.09 * chin)[..., None]
    img = bpy.data.images.new("piel", w, h)
    px = np.concatenate([rgb[::-1], np.ones((h, w, 1), np.float32)], 2)
    img.pixels.foreach_set(px.astype(np.float32).ravel())
    img.filepath_raw = str(OUT / "piel.png")
    img.file_format = "PNG"
    img.save()
    return img


def smoothstep_np(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def blur(a, r):
    """Desenfoque de caja (r px) hecho con sumas acumuladas (en Blender no hay scipy)."""
    for axis in (0, 1):
        c = np.cumsum(np.pad(a, [(r + 1, r) if k == axis else (0, 0) for k in range(2)], mode="edge"), axis)
        a = (np.take(c, range(2 * r + 1, c.shape[axis]), axis) - np.take(c, range(0, c.shape[axis] - 2 * r - 1), axis)) / (2 * r + 1)
    return a


def front_uv(obj, m):
    """UV de la vista de frente para lo que mira adelante; lo de atrás va a una esquina de piel lisa
    (si no, el rubor y los labios aparecerían también en la nuca). Se decide por cara, no por vértice: una
    cara que mezclara las dos cosas estiraría la textura entera adentro de ella (rayas)."""
    me = obj.data
    uv = me.uv_layers.new(name="UV")
    n_loops = len(me.loops)
    co = np.zeros((len(me.vertices), 3))
    me.vertices.foreach_get("co", co.ravel())
    vi = np.zeros(n_loops, np.int64)
    me.loops.foreach_get("vertex_index", vi)
    pn = np.zeros((len(me.polygons), 3))
    me.polygons.foreach_get("normal", pn.ravel())
    pc = np.zeros((len(me.polygons), 3))
    me.polygons.foreach_get("center", pc.ravel())
    start = np.zeros(len(me.polygons), np.int64)
    me.polygons.foreach_get("loop_start", start)
    tot = np.zeros(len(me.polygons), np.int64)
    me.polygons.foreach_get("loop_total", tot)
    poly_of = np.repeat(np.arange(len(me.polygons)), tot)
    front = (pn[:, 1] < 0.15) & (pc[:, 1] < 40)   # mira adelante (o al costado) y está en la mitad de adelante
    if "front_y" in m:
        # en los ojos, lo que de frente queda tapado por la piel de adelante (la pared de la cuenca detrás del
        # rabillo) no lleva la pintura de frente: tomaba las pestañas del rabillo y de perfil se veía una mancha
        # oscura detrás del ojo. (En la boca sí: de abajo, el labio de abajo tiene que seguir rojo.)
        fxs, frows, fy = m["front_y"]
        xi = np.clip(np.round((pc[:, 0] - fxs[0]) / (fxs[1] - fxs[0])).astype(int), 0, len(fxs) - 1)
        ri = np.clip(np.round((H - pc[:, 2] - frows[0]) / (frows[1] - frows[0])).astype(int), 0, len(frows) - 1)
        hidden = pc[:, 1] > fy[ri, xi] + 8.0
        eye_zone = (np.abs(np.abs(pc[:, 0]) - 105) < 55) & (H - pc[:, 2] > 250) & (H - pc[:, 2] < 340)
        front &= ~(hidden & eye_zone)
    # alrededor de la nariz, todo con la vista de frente (las aletas tienen caras que miran atrás)
    front |= (np.abs(pc[:, 0]) < 48) & (pc[:, 1] < -120) & (H - pc[:, 2] > 290) & (H - pc[:, 2] < 395)
    # en la boca, lo que mira más de 60° hacia abajo o al costado va con piel lisa: vista desde abajo (captura de
    # Ezequiel), la pintura de frente se estiraba ahí y las comisuras dibujadas salían como colitas hacia los
    # cachetes (y el rojo, por debajo del labio de abajo)
    mouth = (np.abs(pc[:, 0]) < 80) & (H - pc[:, 2] > 395) & (H - pc[:, 2] < 470)
    front &= ~(mouth & (pn[:, 1] > -0.5))
    v = co[vi]
    u = (m["eje"] + v[:, 0] - FACE_BOX[0]) / (FACE_BOX[2] - FACE_BOX[0])
    t = 1 - (H - v[:, 2] - FACE_BOX[1]) / (FACE_BOX[3] - FACE_BOX[1])
    f = front[poly_of]
    out = np.where(f[:, None], np.stack([u, t], 1), np.array([0.01, 0.99]))   # lo de atrás: piel lisa (sin sombra)
    uv.data.foreach_set("uv", out.astype(np.float32).ravel())


def ear_tint(head, m):
    """Orejas: más rojizas que la cara y la concha oscura (como en la ficha), en el color de los vértices."""
    me = head.data
    n = len(me.vertices)
    V = np.zeros((n, 3))
    me.vertices.foreach_get("co", V.ravel())
    col = me.color_attributes["color"]
    data = np.zeros(n * 4, np.float32)
    col.data.foreach_get("color", data)
    data = data.reshape(-1, 4)
    tx, ty, tz = cabeza.EAR["half"]
    for c, side in m.get("ears", []):
        nrm, hor, up = cabeza.ear_frame(side)
        d = V - c
        u, v, w = d @ nrm, d @ hor, d @ up
        ear = np.clip(1.6 - np.sqrt((v / (ty + 6)) ** 2 + (w / (tz + 6)) ** 2), 0, 1) * (u > -14)
        a = cabeza.CONCHA["at"]
        cu, cv, cw = u - tx * a[0], v - a[1], w - a[2]
        hh = cabeza.CONCHA["half"]
        concha = np.clip(1.3 - np.sqrt((cv / hh[1]) ** 2 + (cw / hh[2]) ** 2), 0, 1) * (cu < 2) * (u > -4)
        tint = np.array([1.0, 0.86, 0.83])
        deep = np.array([0.8, 0.52, 0.47])
        f = 1 + ear[:, None] * (tint - 1)
        f = f * (1 + concha[:, None] * (deep - 1))
        data[:, :3] *= f
    col.data.foreach_set("color", data.ravel())


def head_ao(head, others, rays=14, reach=38.0, eyes=None):
    """Sombra suave de la cabeza (en los vértices): cuencas de los ojos, debajo de la nariz y del labio,
    donde el pelo toca la frente y debajo de la mandíbula. Rayos al hemisferio de cada vértice contra
    todo el modelo (cabeza, pelo, cuerpo, ojos)."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    verts, polys = [], []
    for ob in [head] + others:
        me = ob.evaluated_get(dg).to_mesh()
        mw = ob.matrix_world
        base = len(verts)
        verts += [tuple(mw @ v.co) for v in me.vertices]
        polys += [tuple(base + i for i in p.vertices) for p in me.polygons]
        ob.evaluated_get(dg).to_mesh_clear()
    bvh = BVHTree.FromPolygons(verts, polys)
    me = head.data
    n = len(me.vertices)
    P = np.zeros((n, 3))
    N = np.zeros((n, 3))
    me.vertices.foreach_get("co", P.ravel())
    me.vertices.foreach_get("normal", N.ravel())
    rng = np.random.default_rng(5)
    u1, u2 = rng.random(rays), rng.random(rays)  # direcciones fijas (coseno) en el hemisferio local
    loc = np.stack([np.cos(2 * np.pi * u2) * np.sqrt(u1), np.sin(2 * np.pi * u2) * np.sqrt(u1), np.sqrt(1 - u1)], 1)
    occ = np.zeros(n, np.float32)
    for i in range(n):
        nz = N[i]
        t = np.cross(nz, [0.0, 0.0, 1.0] if abs(nz[2]) < 0.9 else [1.0, 0.0, 0.0])
        t /= np.linalg.norm(t)
        b = np.cross(nz, t)
        o = Vector(P[i] + nz * 0.8)
        hits = 0
        for d in loc[:, :1] * t + loc[:, 1:2] * b + loc[:, 2:3] * nz:
            if bvh.ray_cast(o, Vector(d), reach)[0] is not None:
                hits += 1
        occ[i] = hits / rays
    # promedio con los vecinos (dos pasadas): con la malla simplificada, la sombra por vértice salía en manchas
    E = np.zeros(len(me.edges) * 2, np.int64)
    me.edges.foreach_get("vertices", E)
    E = E.reshape(-1, 2)
    for _ in range(2):
        acc = occ.copy()
        cnt = np.ones(n, np.float32)
        np.add.at(acc, E[:, 0], occ[E[:, 1]])
        np.add.at(acc, E[:, 1], occ[E[:, 0]])
        np.add.at(cnt, E[:, 0], 1)
        np.add.at(cnt, E[:, 1], 1)
        occ = acc / cnt
    # suave y pareja: con la piel lisa cualquier diferencia se ve como una mancha (en la ficha el costado de la
    # cara junto al pelo está iluminado); en la cuenca del ojo, todavía menos
    k = np.full(n, 0.18, np.float32)
    for cx, cy, cz, R in (eyes or []):
        d = np.linalg.norm(P - np.array([cx, cy, cz]), axis=1)
        k = np.minimum(k, 0.18 - 0.07 * (1 - smoothstep_np(R + 8, R + 40, d)))
    ao = 1.0 - k * occ
    col = me.color_attributes.new("color", "FLOAT_COLOR", "POINT")
    col.data.foreach_set("color", np.concatenate([np.repeat(ao[:, None], 3, 1), np.ones((n, 1))], 1)
                         .astype(np.float32).ravel())
    me.color_attributes.active_color = col
    for mt in me.materials:  # textura o color, por la sombra de los vértices
        nt = mt.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "color"
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        src = bsdf.inputs["Base Color"].links[0].from_socket if bsdf.inputs["Base Color"].is_linked else None
        if src is not None:
            nt.links.new(src, mix.inputs["A"])
        else:
            mix.inputs["A"].default_value = bsdf.inputs["Base Color"].default_value
        nt.links.new(vc.outputs["Color"], mix.inputs["B"])
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    print(f"sombra de la cabeza: {n} vértices, media {ao.mean():.2f}")


# --- Materiales y render -------------------------------------------------------------------

def material(name, color=None, image=None, rough=0.55, spec=0.3, sss=0.0, vcol=None, extend=False):
    mt = bpy.data.materials.new(name)
    nt = mt.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    if vcol is not None:  # el color viene en los vértices (con la sombra de los huecos ya puesta)
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = vcol
        nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
    elif image is not None:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = image
        if extend:
            tex.extension = "EXTEND"
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = srgb(color)
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if sss and "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = sss
        bsdf.inputs["Subsurface Radius"].default_value = (1.0, 0.4, 0.25)
        bsdf.inputs["Subsurface Scale"].default_value = 6.0
    return mt


def lights_and_camera():
    sc = bpy.context.scene
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            sc.render.engine = eng
            break
        except TypeError:
            continue
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = 640, 800
    world = bpy.data.worlds.new("fondo")
    sc.world = world
    world.node_tree.nodes["Background"].inputs[0].default_value = srgb("F6E8F8")
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    def light(name, kind, energy, loc, rot, size=600, color="FFFFFF"):
        ld = bpy.data.lights.new(name, kind)
        ld.energy = energy
        ld.color = hex_rgb(color)
        if kind == "SUN":
            ld.angle = math.radians(24)     # sombras suaves, como las de la ficha (con el sol chico la nariz
            #                                 proyectaba una cuña gris sobre el cachete)
        if kind == "AREA":
            ld.size = size
        ob = bpy.data.objects.new(name, ld)
        ob.location = loc
        ob.rotation_euler = [math.radians(a) for a in rot]
        sc.collection.objects.link(ob)
    light("clave", "SUN", 2.5, (0, 0, 0), (65, 0, -30), color="FFF4EE")
    light("relleno", "SUN", 1.2, (0, 0, 0), (75, 0, 40), color="F4ECFF")
    light("contra", "SUN", 1.6, (0, 0, 0), (100, 0, 160), color="FFF0F6")
    pivot = bpy.data.objects.new("pivote", None)
    sc.collection.objects.link(pivot)
    cam = bpy.data.objects.new("camara", bpy.data.cameras.new("camara"))
    sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    cam.parent = pivot
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.camera = cam
    return pivot, cam


def render_views(pivot, cam, center_z, scale, views, prefix):
    sc = bpy.context.scene
    pivot.location = (0, 0, center_z)
    cam.location = (0, -2500, 0)
    cam.data.ortho_scale = scale
    cam.data.clip_end = 6000
    for name, ang in views.items():
        pivot.rotation_euler = (0, 0, math.radians(ang))
        sc.render.filepath = str(OUT / f"{prefix}_{name}.png")
        bpy.ops.render.render(write_still=True)


def export_glb(path):
    """GLB del modelo (sin cámara ni luces), en metros y con Y hacia arriba."""
    sc = bpy.context.scene
    bpy.ops.object.select_all(action="DESELECT")
    for ob in list(sc.objects):
        if ob.type == "CURVE" and not ob.hide_render:
            ob.select_set(True)
    if bpy.context.selected_objects:
        bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]
        bpy.ops.object.convert(target="MESH")
    root = bpy.data.objects.new("tiny", None)
    sc.collection.objects.link(root)
    root.scale = (PX, PX, PX)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in list(sc.objects):
        if ob.type in ("MESH", "ARMATURE") and not ob.hide_render:
            if ob.parent is None:  # lo que va con el esqueleto queda colgado de él
                ob.parent = root
            ob.select_set(True)
    root.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", use_selection=True, export_apply=True,
                              export_yup=True, export_image_format="JPEG", export_texcoords=True,
                              export_normals=True, export_materials="EXPORT", export_skins=True,
                              export_animations=True, export_morph=True, export_animation_mode="ACTIONS")
    print("exportado:", path, round(path.stat().st_size / 1e6, 2), "MB")


def main() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OUT.mkdir(parents=True, exist_ok=True)
    m = measure()
    head, eyes, _ = cabeza.build(m, IRIS_C, [opening(m, i) for i in range(2)])
    front_uv(head, m)
    skin = material("piel", image=skin_texture(m), rough=0.5, spec=0.25, sss=0.15, extend=True)
    head.data.materials.append(skin)
    crop = face_crop()
    black = material("pestanas", "2A1A22", rough=0.6)
    pieces = []
    for i in range(2):
        eyeball(m, i, eyes[i], crop)
        pieces += lashes(m, i, eyes[i], black)
    n_skin = len(head.data.vertices)
    join_pieces(head, pieces)
    lids = eyelids(head, m, eyes)
    m["lid_idx"] = np.concatenate([l[0] for l in lids])
    blink_key(head, m, eyes, lids, n_skin)
    D = cuerpo.measure_body(m)
    _, gbody = cuerpo.build(m, D, [material("piel_cuerpo", rough=0.5, spec=0.25, sss=0.15, vcol="color"),
                                   material("ropa", rough=0.8, spec=0.2, vcol="color")],
                            TC.srgb(m.get("skin_base", SKIN_3D)), TC.srgb("FBFAFC"),
                            head=head)
    body = bpy.data.objects["cuerpo"]
    hair = pelo.build(m, D, pelo.Solid(head, gbody), hair_material())
    # (sin el pelo: su sombra quedaba pegada en la piel como una franja oscura delante de la oreja)
    head_ao(head, [body] + [bpy.data.objects[f"ojo_{i}"] for i in range(2)], eyes=eyes)
    ear_tint(head, m)
    col = head.data.color_attributes["color"]  # los párpados están escondidos bajo la piel: sin esa sombra
    cdat = np.zeros(len(head.data.vertices) * 4, np.float32)
    col.data.foreach_get("color", cdat)
    cdat = cdat.reshape(-1, 4)
    cdat[m["lid_idx"], :3] = 0.9
    col.data.foreach_set("color", cdat.ravel())
    pivot, cam = lights_and_camera()
    views = {"frente": 0, "giro15": -15, "giro30": -30, "perfil": -90, "giro15_izq": 15, "espalda": 180}
    render_views(pivot, cam, fz(370), 330, {"frente": 0, "giro30": -30}, "cara")
    bpy.context.scene.frame_set(5)  # ojos cerrados (mitad del parpadeo)
    render_views(pivot, cam, fz(370), 330, {"parpadeo": 0, "parpadeo_giro30": -30}, "cara")
    bpy.context.scene.frame_set(1)
    render_views(pivot, cam, fz(330), 640, views, "cabeza")
    render_views(pivot, cam, fz(1360), 2950, {"frente": 0, "giro30": -30, "perfil": -90, "espalda": 180}, "cuerpo")
    arm = esqueleto.rig(m, D, head, [bpy.data.objects[f"ojo_{i}"] for i in range(2)], body, hair)
    sc = bpy.context.scene
    for f in (1, 5, 9, 13):  # la carrera, cuadro por cuadro
        sc.frame_set(f)
        render_views(pivot, cam, fz(1360), 2950, {f"perfil_{f:02d}": -90, f"giro30_{f:02d}": -30}, "correr")
    sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "tiny_real.blend"))
    export_glb(OUT / "tiny_real.glb")


if __name__ == "__main__":
    main()
