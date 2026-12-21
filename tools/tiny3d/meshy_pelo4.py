r"""Pelo que se balancea para Meshy 4 (la Tiny que hizo Ezequiel en la página de Meshy).

El pelo de Meshy 4 es una peluca con volumen (superficie de afuera y de adentro: 93 mil de las 148 mil caras), unida
al cuerpo por una sola curva: la línea donde nace (frente, sienes, detrás de las orejas y nuca). Debajo el cuerpo
está entero (espalda, hombros, cuello); solo falta la tapa de la cabeza, que el pelo de arriba tapa siempre. Acá:
  1. se separa el pelo del cuerpo (por color, corrigiendo las islas) y queda como objeto aparte, "pelo";
  2. se le cuelgan cadenas de huesos de la cabeza (una cada 12 grados, de un costado al otro por atrás) con la
     forma del pelo: en cada ángulo, el medio entre la superficie de adentro y la de afuera, cada 2 cm de alto;
  3. el pelo se pesa a la cabeza (arriba de donde nace) y a las cadenas (según el ángulo y el alto de cada punto);
  4. se simula el balanceo en cada acción (correr, caminar, saltar...) y se hornea en los huesos del pelo.
Entrada: tiny_meshy4_pesos.glb (meshy_pesos.py: el esqueleto de Meshy con los pesos del cuerpo rehechos y sus
acciones). Salida: tiny_meshy4_pelo.glb, .blend y _cadenas.json. De ahí sigue meshy_mechones4.py.
  TINY_MODELO=4  tools\run_limited.ps1 <blender> -b -t 4 --factory-startup --python tools\tiny3d\meshy_pelo4.py
Variables: MP_SOLO=<acción> (simula solo esa), MP_QUIETO=1 (sin simular: una acción de prueba para ver las cadenas y
los pesos), MP_DIAG=1 (cuánto se mueve cada cadena y cada nivel), y para probar la física: MP_LOOPS, MP_TORSO,
MP_ARM_R, MP_SOFT, MP_FALL, MP_NO_LIFT, MP_LIFT_CAP, los pares raíz,punta MP_SHAPE, MP_ANCHOR, MP_ZETA, MP_DRAG, los
pares mínimo,máximo MP_BAND0 (en la raíz) y MP_BAND1 (en la punta) y MP_RAMPA (desde, hasta: ver LIFT_RAMP).
"""
import colorsys
import json
import math
import os
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

MODELO = os.environ.get("TINY_MODELO", "4")
D = Path(__file__).resolve().parents[2] / "art_source" / "tiny3d" / f"meshy{MODELO}"
SRC = D / f"tiny_meshy{MODELO}_pesos.glb"
DST = D / f"tiny_meshy{MODELO}_pelo.glb"
FPS = 30
ANGLES = np.arange(66.0, 294.1, 12.0)   # cadenas: ángulo alrededor de la cabeza (0 adelante, 90 a la izquierda de Tiny)
SECTOR = 9.0           # grados a cada lado para medir el pelo de cada cadena
BIN = 2.0              # cm de alto por medición
BONE = 6.0             # cm: largo buscado de cada hueso
ROOT_UNDER = 3.0       # cm: cada cadena empieza esto debajo de la línea donde nace el pelo en su ángulo
SEGS = (4.5, 5.0, 6.0, 7.0, 7.5, 8.0)   # proporción de los tramos, de la raíz a la punta (cortos donde el pelo dobla)
SUB = 8                # pasos de simulación por cuadro (240 por segundo)
ITER = 3               # pasadas de restricciones por paso
LOOPS = int(os.environ.get("MP_LOOPS", "8"))       # vueltas de una acción cíclica, como mucho


def pair(name, default):
    """Un par (raíz, punta) que se puede cambiar para probar: MP_<NOMBRE>=a,b."""
    v = os.environ.get("MP_" + name)
    if not v:
        return default
    got = tuple(float(q) for q in v.split(","))
    if len(got) != 2:
        raise SystemExit(f"MP_{name} lleva dos valores separados por coma (llegó {v!r})")
    return got


F_SHAPE = pair("SHAPE", (5.0, 1.5))    # Hz: el resorte que le da forma a cada tramo, junto a la raíz y a 30 cm de ella
F_ANCHOR = pair("ANCHOR", (2.0, 0.5))  # Hz: el ancla floja al lugar que tendría el pelo pegado a la cabeza y al pecho
                                       # (en la punta, lejos de 0,8 Hz: es la mitad del ritmo de la carrera y ahí la
                                       # melena entra en un vaivén propio que no repite la vuelta)
ZETA = pair("ZETA", (0.50, 0.40))      # amortiguación (raíz, punta). Con menos (0,40 y 0,25) la melena entra en un
                                       # vaivén propio, a la mitad del ritmo de la carrera, y el ciclo no se repite
                                       # ("correr" todavía necesita un 30 % más: se lo da solo el reintento)
DRAG = pair("DRAG", (0.6, 2.2))        # 1/s: freno del aire (raíz, punta): al correr lleva las puntas hacia atrás
GRAV = 0.7             # cuánto busca la vertical de verdad cuando la cabeza o el pecho se inclinan
TORSO = float(os.environ.get("MP_TORSO", "0.8"))   # en la punta, cuánto sigue al pecho (y no a la cabeza)
TURB = 45.0            # cm/s2: remolinos del aire en la punta (periódicos, distintos en cada cadena)
BAND = (pair("BAND0", (0.75, 1.25)), pair("BAND1", (0.5, 1.6)))   # cuánto se pueden acercar o alejar dos cadenas vecinas (raíz, punta)
R_PART = (1.2, 5.0)    # cm: radio de choque de cada articulación (medio espesor del pelo ahí), mínimo y máximo
V_MAX = 600.0          # cm/s: tope de velocidad respecto de la raíz
SOFT = float(os.environ.get("MP_SOFT", "1.0"))    # en cada pasada se corrige esta parte de lo que se hundió (la última, todo)
ARM_R = float(os.environ.get("MP_ARM_R", "0.5"))   # contra los brazos, cuánto del radio de la articulación cuenta: con
                       # la mitad el brazo aparta el pelo lo justo (con todo, lo corría 9 cm y la melena se iba de costado)
REST_GAP = 0.3         # cm: el pelo puede quedar tan cerca del cuerpo como en reposo (menos esto), no más
NO_LIFT = float(os.environ.get("MP_NO_LIFT", "1.0"))   # un brazo no levanta el pelo: lo corre de costado (1: del todo).
                       # Levantado, el costado de la melena quedaba montado sobre el brazo como una visera
LIFT_RAMP = pair("RAMPA", (-0.7, -0.3))     # (ver simulate: hacia dónde apunta el brazo, de -1 colgando a 1 levantado)
LIFT_CAP = float(os.environ.get("MP_LIFT_CAP", "2.0"))   # (ver collide; con 3, "espera" no cerraba sin más amortiguación)
CLOSE = 0.5            # cm: un ciclo cierra si de una vuelta a la siguiente el pelo cambia menos que esto
FALL = float(os.environ.get("MP_FALL", "1.0"))    # cuando la cabeza acelera hacia abajo, cuánto cae el pelo con ella
                       # (hasta 1 g; 1: del todo). Los resortes que le dan forma "sostienen" su peso: sin esto, en el aire
                       # (un salto) lo daban vuelta hacia arriba, como un paraguas. Así solo sube lo que la cabeza baja
                       # más rápido que una caída libre, y lo que lo levanta el aire al caer.
CYCLES = ("correr", "caminar", "espera", "corre_salta", "patina")     # acciones que se repiten en ronda
ONCE = ("salto", "festejo", "caer", "valla")    # acciones de una sola vez (aunque terminen como empiezan)
SPEED = {"correr": 3.0, "caminar": 1.2, "caer": 3.0, "corre_salta": 3.0}    # m/s que avanza Tiny en cada acción (el aire
                                                        # le viene de adelante)
# ...y las que avanzaban de verdad y meshy_pesos.py dejó en el lugar (el salto en carrera, "valla"): los m/s que medían y
# hacia dónde (un vector en el espacio del esqueleto). Si no figuran en CYCLES, son de una sola vez.
_ADV = D / f"tiny_meshy{MODELO}_pesos_avance.json"
ADVANCED = json.loads(_ADV.read_text()) if _ADV.exists() else {}
SPEED.update({k: [d["velocidad"] * q for q in d["hacia"]] for k, d in ADVANCED.items()})
# (patinando, en el juego va mucho más rápido que el movimiento que dio Meshy, 0,7 m/s: el aire, como a 5 m/s)
SPEED["patina"] = 5.0


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, np.float64) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


def mat(m):
    return np.array(m, np.float64)


def adiff(a, b):
    return (a - b + 180) % 360 - 180


def action_fcurves(act):
    try:
        return list(act.fcurves)
    except AttributeError:
        out = []
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out += list(cb.fcurves)
        return out


def use_action(arm, act):
    """Deja `act` como la acción del esqueleto (con su ranura, si las acciones las traen)."""
    ad = arm.animation_data
    ad.action = act
    if act is not None and hasattr(ad, "action_slot") and ad.action_slot is None and len(act.slots):
        ad.action_slot = act.slots[0]


def load():
    """El modelo y sus acciones, todas a cuadros enteros desde el 0 (Meshy las graba a 30 por segundo)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps, sc.render.fps_base = FPS, 1.0
    bpy.ops.import_scene.gltf(filepath=str(SRC))
    for o in list(sc.objects):
        if o.type == "MESH" and len(o.data.vertices) < 100:
            bpy.data.objects.remove(o, do_unlink=True)
    body = max((o for o in sc.objects if o.type == "MESH"), key=lambda o: len(o.data.vertices))
    arm = next(o for o in sc.objects if o.type == "ARMATURE")
    acts = [a for a in bpy.data.actions
            if len({round(kp.co.x, 4) for fc in action_fcurves(a) for kp in fc.keyframe_points}) >= 2]
    while arm.animation_data.nla_tracks:
        arm.animation_data.nla_tracks.remove(arm.animation_data.nla_tracks[0])
    periods = {}
    for a in acts:
        fcs = action_fcurves(a)
        kx = np.array([kp.co.x for fc in fcs for kp in fc.keyframe_points])
        k0, k1 = float(kx.min()), float(kx.max())
        step = float(np.min(np.diff(np.unique(np.round(kx, 4)))))
        for fc in fcs:
            for kp in fc.keyframe_points:
                for p in (kp.co, kp.handle_left, kp.handle_right):
                    p.x = round((p.x - k0) / step, 4)
            fc.update()
        periods[a.name] = int(round((k1 - k0) / step))
    print("acciones (cuadros):", periods)
    return sc, body, arm, acts, periods


def classify(V, tri, col):
    """Qué caras son pelo. Por color (rubio) y después por islas, con las costuras del UV soldadas: una isla chica
    que no es rubia pero está rodeada de pelo es pelo (brillos y sombras de su textura), y una isla rubia que no
    toca el pelo es cuerpo (sombras de la piel). Devuelve (caras de pelo, id de cada vértice soldado)."""
    hsv = np.array([colorsys.rgb_to_hsv(*c) for c in col])
    hair = (hsv[:, 0] * 360 > 22) & (hsv[:, 0] * 360 < 50) & (hsv[:, 1] > 0.2) & (hsv[:, 2] > 0.25)
    nf = len(tri)
    _, gid = np.unique(np.round(V * 1000).astype(np.int64), axis=0, return_inverse=True)
    gid = gid.ravel()
    g = gid[tri]
    e = np.sort(np.stack([g[:, [0, 1]], g[:, [1, 2]], g[:, [2, 0]]], 1), axis=2)
    key = (e[..., 0].astype(np.int64) * (int(gid.max()) + 1) + e[..., 1]).ravel()
    order = np.argsort(key, kind="stable")
    ks, fs = key[order], order // 3
    same = ks[1:] == ks[:-1]
    a_, b_ = fs[:-1][same], fs[1:][same]             # pares de caras que comparten una arista
    src, dst = np.concatenate([a_, b_]), np.concatenate([b_, a_])
    o = np.argsort(src, kind="stable")
    src, dst = src[o], dst[o]
    ptr = np.searchsorted(src, np.arange(nf + 1))

    def islands(mask):
        seen = ~mask
        out = []
        for s in np.nonzero(mask)[0]:
            if seen[s]:
                continue
            seen[s] = True
            comp, queue = [], [int(s)]
            while queue:
                i = queue.pop()
                comp.append(i)
                for j in dst[ptr[i]:ptr[i + 1]]:
                    if not seen[j]:
                        seen[j] = True
                        queue.append(int(j))
            out.append(np.array(comp))
        return sorted(out, key=len, reverse=True)

    n0 = int(hair.sum())
    for _ in range(4):
        moved = 0
        for comp in islands(~hair)[1:]:
            # (una pieza suelta, sin vecinas, no está "rodeada de pelo": es del cuerpo, como los restos de las manos)
            if len(comp) < 3000 and any(ptr[i + 1] > ptr[i] for i in comp[:50]) \
                    and hair[dst[np.concatenate([np.arange(ptr[i], ptr[i + 1]) for i in comp])]].any():
                hair[comp] = True
                moved += len(comp)
        for comp in islands(hair)[1:]:
            hair[comp] = False
            moved += len(comp)
        if not moved:
            break
    print(f"pelo: {n0} caras por color, {int(hair.sum())} con las islas corregidas, de {nf}")
    return hair, gid


def fit_chains(V, hair_v, joint_v, hx, hy):
    """Las cadenas: en cada ángulo, de un poco debajo de donde nace el pelo hasta donde termina, por el medio entre
    la superficie de adentro y la de afuera. Cada una: ang, name, J (articulaciones, cm) y half (medio espesor del
    pelo en cada articulación)."""
    psi = np.degrees(np.arctan2(V[:, 0] - hx, -(V[:, 1] - hy))) % 360
    rad = np.hypot(V[:, 0] - hx, V[:, 1] - hy)
    jz, jpsi = V[joint_v, 2], psi[joint_v]
    chains = []
    for ang in ANGLES:
        near = np.abs(adiff(jpsi, ang)) < 15
        zj = float(jz[near].min()) if near.any() else float(jz[np.argmin(np.abs(adiff(jpsi, ang)))])
        z = zj - ROOT_UNDER
        sel = hair_v & (np.abs(adiff(psi, ang)) < SECTOR)
        pts, gap = [], 0
        while z > 60:
            m = sel & (V[:, 2] <= z + BIN / 2) & (V[:, 2] > z - BIN / 2)
            if m.sum() >= 12:
                lo, hi = np.percentile(rad[m], (8, 92))
                pts.append(((lo + hi) / 2, z, hi - lo))
                gap = 0
            else:
                gap += 1
                if gap >= 2:
                    break
            z -= BIN
        if len(pts) < 3:
            print(f"cadena a {ang:.0f}°: ahí el pelo no cuelga (nace a z {zj:.0f}); sin cadena")
            continue
        P = np.array(pts)
        r = np.convolve(np.pad(P[:, 0], 2, mode="edge"), np.ones(5) / 5, "valid")
        a = math.radians(ang)
        xyz = np.stack([hx + r * math.sin(a), hy - r * math.cos(a), P[:, 1]], 1)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(xyz, axis=0), axis=1))])
        nb = int(np.clip(round(s[-1] / BONE), 1, len(SEGS)))
        cuts = np.concatenate([[0], np.cumsum(SEGS[:nb])]) / sum(SEGS[:nb]) * s[-1]
        J = np.array([np.interp(cuts, s, xyz[:, i]) for i in range(3)]).T
        chains.append({"ang": float(ang), "name": f"pelo_{int(round(ang)):03d}", "J": J,
                       "half": np.interp(cuts, s, P[:, 2]) / 2})
        print(f"cadena {chains[-1]['name']}: nace a z {zj:.0f}, raíz {J[0, 2]:.0f}, punta {J[-1, 2]:.0f}, largo {s[-1]:.0f} cm, "
              f"{nb} huesos; radio {r[0]:.0f} -> {r[-1]:.0f} cm; medio espesor {P[0, 2] / 2:.0f} -> {P[-1, 2] / 2:.0f} cm")
    return chains


def add_bones(arm, chains):
    """Los huesos del pelo: "pelo_raiz" (hijo de Head, hacia abajo, no deforma: así el giro de cada cadena respecto
    de su padre es chico) y de él cuelga cada cadena, "pelo_<ángulo>_<tramo>"."""
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    ebs = arm.data.edit_bones
    hd = ebs["Head"].head.copy()
    root = ebs.new("pelo_raiz")
    root.head, root.tail = hd, hd + Vector((0, 0, -5))
    root.parent = ebs["Head"]
    root.use_deform = False
    for c in chains:
        prev, J = root, c["J"]
        for k in range(len(J) - 1):
            eb = ebs.new(f"{c['name']}_{k}")
            eb.head, eb.tail = Vector(J[k]), Vector(J[k + 1])
            eb.parent = prev
            eb.use_connect = k > 0
            a = math.radians(c["ang"])
            eb.align_roll(Vector((math.cos(a), math.sin(a), 0.0)))      # la tangente alrededor de la cabeza
            prev = eb
    bpy.ops.object.mode_set(mode="OBJECT")
    return [[f"{c['name']}_{k}" for k in range(len(c["J"]) - 1)] for c in chains]


def along(P, J):
    """Lugar de cada punto a lo largo de la cadena J, en huesos: 0 en la raíz, k en la articulación k y negativo
    arriba de la raíz. Por cercanía a la línea de la cadena y no por altura: los rulos de las puntas, que vuelven a
    subir, quedan con el último hueso."""
    best, sp = np.full(len(P), 1e18), np.zeros(len(P))
    for k in range(len(J) - 1):
        a, ab = J[k], J[k + 1] - J[k]
        t = ((P - a) @ ab) / float(ab @ ab)
        t = np.clip(t, 0, 1) if k else np.minimum(t, 1)     # (arriba de la raíz sigue la recta del primer hueso)
        d = np.linalg.norm(P - (a + t[:, None] * ab), axis=1)
        m = d < best
        best[m], sp[m] = d[m], k + t[m]
    return np.clip(sp, -0.5, len(J) - 1.5)


def chain_weights(P, chains, hx, hy, shift=None):
    """Pesos de unos puntos del pelo (espacio del esqueleto, cm): la cabeza arriba de la raíz de cada cadena y,
    abajo, las dos cadenas vecinas (por ángulo) y sus huesos (por el lugar a lo largo de la cadena). Como mucho 4
    huesos por punto. `shift` corre cada punto hacia la punta (en huesos): para que un mechón no se mueva igual que
    el pelo de abajo. Devuelve (pesos, nombres de las columnas)."""
    angs = np.array([c["ang"] for c in chains])
    psi = np.clip(np.degrees(np.arctan2(P[:, 0] - hx, -(P[:, 1] - hy))) % 360, angs[0], angs[-1])
    a = np.clip(np.searchsorted(angs, psi, side="right") - 1, 0, len(angs) - 2)
    t = (psi - angs[a]) / (angs[a + 1] - angs[a])
    cols = ["Head"] + [f"{c['name']}_{k}" for c in chains for k in range(len(c["J"]) - 1)]
    first = np.cumsum([1] + [len(c["J"]) - 1 for c in chains])
    W = np.zeros((len(P), len(cols)))
    for ci, c in enumerate(chains):
        nb = len(c["J"]) - 1
        for side, f in ((a == ci, 1 - t), (a + 1 == ci, t)):
            idx = np.nonzero(side)[0]
            if not len(idx):
                continue
            sp = along(P[idx], c["J"])
            if shift is not None:
                sp = np.clip(np.where(sp > 0, sp + shift[idx], sp), -0.5, nb - 0.5)
            W[idx, 0] += f[idx] * np.maximum(0, 1 - np.abs(sp + 0.5))
            for k in range(nb):
                W[idx, first[ci] + k] += f[idx] * np.maximum(0, 1 - np.abs(sp - (k + 0.5)))
    drop = np.argsort(W, axis=1)[:, :-4]
    np.put_along_axis(W, drop, 0.0, axis=1)
    return W / np.maximum(W.sum(1, keepdims=True), 1e-9), cols


def anchor_mask(V, tri, hair_f, gid, joint_v, reach=3.0):
    """Para cada vértice, de 0 (sobre la línea donde el pelo se une a la cabeza) a 1 (a `reach` cm o más de ella,
    midiendo por la superficie del pelo). Ahí el pelo va con la cabeza: es la única unión con el cuerpo, y la piel
    de la nuca cuelga de esos mismos vértices."""
    import heapq
    ng = int(gid.max()) + 1
    pos = np.zeros((ng, 3))
    pos[gid] = V
    g = gid[tri[hair_f]]
    adj = {}
    for a, b in np.concatenate([g[:, [0, 1]], g[:, [1, 2]], g[:, [2, 0]]]).tolist():
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    dist = np.full(ng, 1e9)
    heap = [(0.0, int(s)) for s in np.unique(gid[joint_v])]
    for _d, s in heap:
        dist[s] = 0.0
    while heap:
        d, i = heapq.heappop(heap)
        if d > dist[i] or d > reach + 1:
            continue
        for j in adj.get(i, ()):
            nd = d + float(np.linalg.norm(pos[i] - pos[j]))
            if nd < dist[j]:
                dist[j] = nd
                heapq.heappush(heap, (nd, j))
    return smoothstep(0.0, reach, dist[gid])


def hair_weights(body, V, hair_v, chains, hx, hy, anchor):
    """Escribe en la malla los pesos del pelo (chain_weights), con la línea de unión fija a la cabeza."""
    hv = np.nonzero(hair_v)[0]
    W, cols = chain_weights(V[hv], chains, hx, hy)
    W *= anchor[hv][:, None]
    W[:, 0] += 1 - anchor[hv]
    np.put_along_axis(W, np.argsort(W, axis=1)[:, :-4], 0.0, axis=1)    # (con la cabeza podían quedar 5: el exportador
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)                      # se queda con 4 sin avisar)
    hv_list = hv.tolist()
    for vg in body.vertex_groups:
        vg.remove(hv_list)
    for i, name in enumerate(cols):
        q = np.round(W[:, i] * 256) / 256
        if not q.any():
            continue
        vg = body.vertex_groups.get(name) or body.vertex_groups.new(name=name)
        for val in np.unique(q):
            if val > 0:
                vg.add(hv[q == val].tolist(), float(val), "REPLACE")
    print(f"pesos del pelo: con la cabeza {W[:, 0].mean():.2f} en promedio; vértices que cuelgan (cabeza < 0,5): "
          f"{int((W[:, 0] < 0.5).sum())} de {len(hv)}; como mucho {int((W > 0).sum(1).max())} huesos por vértice")
    if (W > 0).sum(1).max() > 4:
        raise SystemExit("pesos del pelo: quedó algún vértice con más de 4 huesos")


def split_hair(body, hair_f):
    """El pelo, a un objeto aparte ("pelo") con el mismo material, los mismos pesos y el mismo esqueleto."""
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = body
    body.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.context.tool_settings.mesh_select_mode = (False, False, True)
    bpy.ops.mesh.select_all(action="DESELECT")
    bm = bmesh.from_edit_mesh(body.data)
    bm.faces.ensure_lookup_table()
    for i in np.nonzero(hair_f)[0]:
        bm.faces[int(i)].select = True
    bm.select_flush_mode()      # (de las caras a sus aristas y vértices; no al revés: se llevaría caras del cuerpo)
    bmesh.update_edit_mesh(body.data)
    bpy.ops.mesh.separate(type="SELECTED")
    bpy.ops.object.mode_set(mode="OBJECT")
    hair = next(o for o in bpy.context.selected_objects if o is not body)
    hair.name = hair.data.name = "pelo"
    return hair


def colliders(body, arm, V, NR, hair_v, bones):
    """El cuerpo para los choques, en reposo. Brazos, antebrazos y manos: una cápsula por hueso (su eje y el radio
    medido en sus vértices). Torso, cuello, cabeza y hombros: una nube de puntos con normal (uno por cubito de
    1,5 cm), cada uno con los huesos que lo mueven. Devuelve (puntos, normales, huesos, pesos) y las cápsulas
    [(hueso, extremo a, extremo b, radio)]."""
    me = body.data
    bix = {n: i for i, n in enumerate(bones)}
    gname = {g.index: g.name for g in body.vertex_groups}
    cand = np.nonzero(~hair_v & (V[:, 2] > 60))[0]
    pidx, pw = np.zeros((len(cand), 4), np.int64), np.zeros((len(cand), 4))
    for r, vi in enumerate(cand):
        gs = sorted(((g.weight, bix[gname[g.group]]) for g in me.vertices[int(vi)].groups
                     if gname[g.group] in bix and g.weight > 0), reverse=True)[:4]
        for j, (w_, b_) in enumerate(gs):
            pidx[r, j], pw[r, j] = b_, w_
    pw /= np.maximum(pw.sum(1, keepdims=True), 1e-9)
    # (el hueso de media rotación del hombro, "HalfArm", pesa en lo de arriba del hombro: va con la nube del torso)
    limb = np.array([bones[i].endswith(("Arm", "Hand")) and not bones[i].endswith("HalfArm") for i in pidx[:, 0]])
    cloud = np.nonzero(~limb & (V[cand, 2] > 85))[0]
    _, first = np.unique(np.floor(V[cand[cloud]] / 1.5).astype(np.int64), axis=0, return_index=True)
    cloud = cloud[np.sort(first)]
    hd = {b.name: np.array(b.head_local) for b in arm.data.bones}
    caps = []
    for s in ("Left", "Right"):
        for name, nxt in ((s + "Arm", s + "ForeArm"), (s + "ForeArm", s + "Hand"), (s + "Hand", None)):
            a = hd[name]
            b = hd[nxt] if nxt else a + unit(a - hd[s + "ForeArm"]) * 9.0
            m = cand[limb & (pidx[:, 0] == bix[name])]
            ab = b - a
            t = np.clip(((V[m] - a) @ ab) / float(ab @ ab), 0, 1)
            r = float(np.percentile(np.linalg.norm(V[m] - (a + t[:, None] * ab), axis=1), 80)) if len(m) else 3.0
            r = min(r, 4.5)     # (la mano, con los dedos, da de más)
            caps.append((bix[name], a, b, r))
    print(f"choques: nube de {len(cloud)} puntos (torso, cuello, cabeza y hombros) y cápsulas de radio "
          f"{[round(c[3], 1) for c in caps]} cm (brazo, antebrazo y mano de cada lado)")
    return (V[cand[cloud]], NR[cand[cloud]], pidx[cloud], pw[cloud]), caps


def sample(sc, arm, act, nframes, bones, rest_inv):
    """Las matrices de los huesos del cuerpo (pose x reposo^-1) en los cuadros enteros 0..nframes-1 de la acción."""
    use_action(arm, act)
    out = []
    for f in range(nframes):
        sc.frame_set(f)
        out.append(np.array([mat(arm.pose.bones[n].matrix) for n in bones]) @ rest_inv)
    return np.array(out)


def catmull(P, cyclic):
    """De muestras por cuadro a muestras por paso (SUB por cuadro), con una cúbica que pasa por todas: periódica si
    la acción es un ciclo (P trae un cuadro por cada uno del ciclo); si no, hasta el último cuadro inclusive (antes
    del primero y después del último sigue derecho: repitiendo el cuadro, la acción arrancaba a media velocidad)."""
    n = len(P)
    k = np.arange(n * SUB if cyclic else (n - 1) * SUB + 1)
    i, t = k // SUB, ((k % SUB) / SUB).reshape((-1,) + (1,) * (P.ndim - 1))

    def at_open(j):
        out = P[np.clip(j, 0, n - 1)].copy()
        out[j < 0] = 2 * P[0] - P[min(1, n - 1)]
        out[j > n - 1] = 2 * P[n - 1] - P[max(n - 2, 0)]
        return out

    at = (lambda j: P[np.mod(j, n)]) if cyclic else at_open
    p0, p1, p2, p3 = at(i - 1), at(i), at(i + 1), at(i + 2)
    return 0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)


def geometry(body, arm):
    """La malla en el espacio del esqueleto (cm): vértices, normales, triángulos y el color de cada cara."""
    me = body.data
    M_ba = mat(arm.matrix_world.inverted() @ body.matrix_world)
    nv = len(me.vertices)
    V = np.zeros(nv * 3)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3) @ M_ba[:3, :3].T + M_ba[:3, 3]
    NR = np.zeros(nv * 3)
    me.vertices.foreach_get("normal", NR)
    NR = unit(NR.reshape(-1, 3) @ M_ba[:3, :3].T)
    img = next(n.image for n in body.active_material.node_tree.nodes if n.type == "TEX_IMAGE" and n.image)
    tw, th = img.size
    tex = np.empty(tw * th * 4, np.float32)
    img.pixels.foreach_get(tex)
    tex = tex.reshape(th, tw, 4)
    nl = len(me.loops)
    luv = np.zeros(nl * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", luv)
    luv = luv.reshape(-1, 2)
    lvi = np.zeros(nl, np.int64)
    me.loops.foreach_get("vertex_index", lvi)
    start = np.zeros(len(me.polygons), np.int64)
    me.polygons.foreach_get("loop_start", start)
    tri = np.stack([lvi[start], lvi[start + 1], lvi[start + 2]], 1)
    fuv = (luv[start] + luv[start + 1] + luv[start + 2]) / 3
    xi = np.clip((fuv[:, 0] % 1) * tw, 0, tw - 1).astype(int)
    yi = np.clip((fuv[:, 1] % 1) * th, 0, th - 1).astype(int)
    return V, NR, tri, tex[yi, xi, :3]


def seg_dist(P, a, ab):
    """Distancia de cada punto de P (..., 3) al tramo que va de a hasta a + ab."""
    t = np.clip(((P - a) @ ab) / float(ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[..., None] * ab), axis=-1)


def surface(kd, pts, nrm, p, far):
    """Distancia con signo (suave: los 3 puntos más cercanos) de p a la superficie de una nube de puntos con normal, y
    hacia dónde se sale de ella. (nan, None) si el punto más cercano queda a más de `far`."""
    near = kd.find_n(p, 3)
    if near[0][2] > far:
        return float("nan"), None
    wsum, sd, nn = 0.0, 0.0, np.zeros(3)
    for _co, i, dist in near:
        wgt = 1.0 / (dist + 0.3)
        sd += wgt * float((p - pts[i]) @ nrm[i])
        nn += wgt * nrm[i]
        wsum += wgt
    return sd / wsum, unit(nn)


def falling(z, cyclic):
    """Con el alto de la cabeza en cada cuadro (cm), cuánto acelera hacia abajo (cm/s2, de 0 a -981: no más que una
    caída libre), suavizado entre cuadros vecinos."""
    if cyclic:
        az = (np.roll(z, -1) - 2 * z + np.roll(z, 1)) * FPS ** 2
        az = 0.25 * np.roll(az, 1) + 0.5 * az + 0.25 * np.roll(az, -1)
    else:
        zp = np.concatenate([[2 * z[0] - z[1]], z, [2 * z[-1] - z[-2]]])
        ap = np.pad((zp[2:] - 2 * zp[1:-1] + zp[:-2]) * FPS ** 2, 1, mode="edge")
        az = 0.25 * ap[:-2] + 0.5 * ap[1:-1] + 0.25 * ap[2:]
    if os.environ.get("MP_DIAG"):
        print("      aceleración de la cabeza hacia arriba por cuadro (g):", " ".join(f"{q / 981:.1f}" for q in az))
    return np.clip(az, -981.0, 0.0)


def simulate(MB, cyclic, chains, bix, cloud, caps, speed, label, closes=False):
    """El balanceo de las cadenas en una acción: cada cadena es una cuerda de masas con inercia colgada de la cabeza.
    Cada masa busca su lugar respecto de la de arriba (el tramo de reposo, girado como la cabeza junto a la raíz y
    como el pecho hacia la punta: así la forma pasa de la raíz a la punta y hay latigazo), con un ancla floja al
    lugar que tendría el pelo rígido (conserva la silueta y hace que el ciclo cierre). La frena el aire (el que le
    viene de adelante al avanzar y el de su propio movimiento: al caer de un salto el pelo queda arriba), busca la
    vertical de verdad si la cabeza se inclina, no cambia el largo de sus tramos, no se aleja ni se pega de más a
    las cadenas vecinas y no se mete en el cuerpo ni en los brazos más de lo que ya estaba en reposo (el pelo de
    Meshy se apoya en los hombros). Si un ciclo no cierra, se repite con más amortiguación.
    MB: matrices de los huesos por cuadro (un ciclo sin repetir el primero, o todos los cuadros si no es un ciclo).
    closes: una acción de una sola vez que termina en la pose en que empieza (un salto): el pelo de los últimos
    cuadros vuelve al del comienzo, así se la puede repetir en ronda (el visor) sin que el pelo pegue un salto.
    (Para pasar de una acción a otra, por ejemplo de correr a saltar, el juego tiene que fundirlas.)
    Devuelve (articulaciones por cuadro, raíces por cuadro, a qué cadena y tramo corresponde cada articulación)."""
    PV, PN, pidx, pw = cloud
    nfr, dt = len(MB), 1.0 / (FPS * SUB)
    rng = np.random.default_rng(7)
    dyn = [(c, k) for c, ch in enumerate(chains) for k in range(1, len(ch["J"]))]
    pos_of = {ck: i for i, ck in enumerate(dyn)}
    nd, nc = len(dyn), len(chains)
    cid, kid = np.array([c for c, _ in dyn]), np.array([k for _, k in dyn])
    par = np.array([pos_of.get((c, k - 1), -1) for c, k in dyn])      # -1: cuelga de la raíz de su cadena
    hang = (par >= 0)[:, None]
    pix = np.maximum(par, 0)
    rest = np.array([chains[c]["J"][k] for c, k in dyn])
    rest_par = np.array([chains[c]["J"][k - 1] for c, k in dyn])
    L = np.linalg.norm(rest - rest_par, axis=1)
    arc = np.array([np.linalg.norm(np.diff(chains[c]["J"][:k + 1], axis=0), axis=1).sum() for c, k in dyn])
    u = np.clip(arc / 30.0, 0, 1)                   # 0 junto a la raíz, 1 a 30 cm de ella
    ang = np.radians([ch["ang"] for ch in chains])
    side = np.array([abs(adiff(ch["ang"], 180)) > 75 for ch in chains])      # las de los costados, más duras
    # cada cadena un poco distinta, en mechas anchas alrededor de la cabeza (al azar puro, las vecinas se cizallan)
    vf = (1 + 0.12 * np.sin(2 * ang + 1.3) + 0.06 * np.sin(5 * ang + 4.0) + 0.05 * rng.uniform(-1, 1, nc)) * np.where(side, 1.3, 1.0)
    ws = (2 * math.pi * (F_SHAPE[0] + (F_SHAPE[1] - F_SHAPE[0]) * u) * vf[cid])[:, None]
    wa = (2 * math.pi * (F_ANCHOR[0] + (F_ANCHOR[1] - F_ANCHOR[0]) * u) * vf[cid])[:, None]
    zeta = ((ZETA[0] + (ZETA[1] - ZETA[0]) * u) * (1 + 0.2 * np.sin(3 * ang + 0.7))[cid])[:, None]
    drag = ((DRAG[0] + (DRAG[1] - DRAG[0]) * u) * (1 + 0.3 * np.sin(4 * ang + 2.1))[cid])[:, None]
    alpha = (TORSO * smoothstep(0, 25, arc))[:, None]
    radius = np.clip(np.array([chains[c]["half"][k] for c, k in dyn]) + 0.5, *R_PART)
    H, S = MB[:, bix["Head"]], MB[:, bix["Spine"]]

    def xf(M, P):       # (cuadros, 4, 4) x (n, 3) -> (cuadros, n, 3)
        return np.einsum("fij,nj->fni", M[:, :3, :3], P) + M[:, None, :3, 3]

    roots = xf(H, np.array([ch["J"][0] for ch in chains]))                           # las raíces, por cuadro
    RT = catmull(roots, cyclic)                                                      # y por paso
    DROP = np.clip(catmull(falling(roots[:, :, 2].mean(1), cyclic), cyclic), -981.0, 0.0)   # cuánto cae el pelo con ella, por paso
    up = np.array([0.0, 0.0, 1.0])
    print(f"   la cabeza acelera hacia abajo a más de medio g en {int((DROP[::SUB] < -490).sum())} cuadros de {nfr}")
    tgH, tgS = xf(H, rest), xf(S, rest)
    TG = catmull((1 - alpha) * tgH + alpha * tgS, cyclic)                           # el ancla
    SEG = catmull((1 - alpha) * (tgH - xf(H, rest_par)) + alpha * (tgS - xf(S, rest_par)), cyclic)
    SEG *= L[None, :, None] / np.maximum(np.linalg.norm(SEG, axis=2, keepdims=True), 1e-9)
    down = np.array([0.0, 0.0, -1.0])
    DREF = unit(catmull((1 - alpha) * (H[:, :3, :3] @ down)[:, None, :] + alpha * (S[:, :3, :3] @ down)[:, None, :], cyclic))
    ns = len(TG)
    if cyclic:
        VTG, VR = (np.roll(TG, -1, 0) - np.roll(TG, 1, 0)) / (2 * dt), (np.roll(RT, -1, 0) - np.roll(RT, 1, 0)) / (2 * dt)
    else:
        VTG, VR = np.gradient(TG, dt, axis=0), np.gradient(RT, dt, axis=0)
    # el cuerpo de cada paso: la nube (con su árbol de búsqueda) y las cápsulas de los brazos
    PPf, NNf = np.empty((nfr, len(PV), 3)), np.empty((nfr, len(PV), 3))
    for f in range(nfr):
        Mv = np.einsum("nk,nkij->nij", pw, MB[f][pidx])
        PPf[f] = np.einsum("nij,nj->ni", Mv[:, :3, :3], PV) + Mv[:, :3, 3]
        NNf[f] = np.einsum("nij,nj->ni", Mv[:, :3, :3], PN)
    PP, NN = catmull(PPf, cyclic), unit(catmull(NNf, cyclic))
    KD = []
    for s in range(ns):
        kd = KDTree(len(PV))
        for i, q in enumerate(PP[s]):
            kd.insert(q, i)
        kd.balance()
        KD.append(kd)
    CA = catmull(np.array([[(MB[f, b] @ np.append(a, 1.0))[:3] for b, a, _b, _r in caps] for f in range(nfr)]), cyclic)
    CB = catmull(np.array([[(MB[f, b] @ np.append(b_, 1.0))[:3] for b, _a, b_, _r in caps] for f in range(nfr)]), cyclic)
    CR = np.array([c[3] for c in caps])
    # el pelo de Meshy ya se apoya en los hombros y en la espalda (y a veces se mete un poco): cada articulación puede
    # quedar tan cerca del torso y de cada brazo como estaba en reposo, no más (con el medio espesor entero, el pelo
    # corría inflado: lo separaba del cuerpo aunque no se moviera)
    kd0 = KDTree(len(PV))
    for i, q in enumerate(PV):
        kd0.insert(q, i)
    kd0.balance()
    sd0 = np.array([surface(kd0, PV, PN, rest[j], radius[j] + 4)[0] for j in range(nd)])
    thr = np.where(np.isnan(sd0), radius, np.clip(sd0 - REST_GAP, -2.0, radius))
    full = CR[:, None] + ARM_R * radius[None, :]
    rest_d = np.array([seg_dist(rest, a, b_ - a) for _b, a, b_, _r in caps])       # de cada articulación a cada brazo
    reach = np.minimum(full, np.maximum(rest_d - REST_GAP, 0.5 * CR[:, None]))
    # "Un brazo no levanta el pelo" no vale para los mechones cortos de adelante (cadenas de 1 o 2 huesos), que
    # descansan sobre el hombro: suben y bajan con el brazo (corridos de costado quedaban del lado del cuello y no
    # volvían). Pero solo mientras el brazo cuelga (LIFT_RAMP: desde unos 45 grados de la vertical la excepción se
    # va apagando y a unos 17 grados bajo la horizontal ya no vale): con el brazo a la altura del hombro o más
    # arriba no hay lugar entre el brazo y la cabeza, y el mechón que subía con él quedaba apretado contra el cuello
    # y arrastraba a los vecinos. (Por distancia de reposo no sirve: también soltaba el costado de la melena y
    # volvía la visera.)
    short = np.array([len(chains[c]["J"]) <= 3 for c in cid])
    raised = smoothstep(*LIFT_RAMP, unit(CB[:, [0, 3]] - CA[:, [0, 3]])[:, :, 2])[:, [0, 0, 0, 1, 1, 1]]   # (pasos, cápsulas)
    print(f"   en reposo: {int((thr < radius - 0.01).sum())} de {nd} articulaciones ya estaban más cerca del torso que su "
          f"medio espesor (la que más, {float((radius - thr).max()):.1f} cm) y {int((reach < full - 0.01).any(0).sum())} "
          f"más cerca de un brazo (la que más, {float((full - reach).max()):.1f} cm)")
    # para cada brazo, hacia dónde queda el medio de la espalda (por paso): hacia ahí resbala el pelo que tiene encima
    name_of = {i: n for n, i in bix.items()}
    AWAY = unit(catmull(np.array([[S[f, :3, :3] @ np.array([-1.0 if name_of[c[0]].startswith("Left") else 1.0, 1.0, 0.0])
                                   for c in caps] for f in range(nfr)]), cyclic))
    TS = np.arange(0.25, 16.01, 0.25)       # cm: pasos para buscar por dónde sale el pelo de un brazo
    rad0 = np.stack([np.sin(ang), -np.cos(ang), np.zeros(nc)], 1)[cid]      # hacia afuera, para cada articulación:
    RADW = unit(catmull((1 - alpha) * np.einsum("fij,nj->fni", H[:, :3, :3], rad0)           # girado como la cabeza
                        + alpha * np.einsum("fij,nj->fni", S[:, :3, :3], rad0), cyclic))   # (raíz) o el pecho (punta)
    # vecinas: cada articulación con la más cercana de la cadena de al lado
    pairs = set()
    for c in range(nc - 1):
        A = [pos_of[(c, k)] for k in range(1, len(chains[c]["J"]))]
        B = [pos_of[(c + 1, k)] for k in range(1, len(chains[c + 1]["J"]))]
        for i in A:
            pairs.add((i, B[int(np.argmin(np.linalg.norm(rest[B] - rest[i], axis=1)))]))
        for j in B:
            pairs.add((A[int(np.argmin(np.linalg.norm(rest[A] - rest[j], axis=1)))], j))
    pi, pj = np.array(sorted(pairs)).T
    d0, um = np.linalg.norm(rest[pi] - rest[pj], axis=1), (u[pi] + u[pj]) / 2
    blo, bhi = (BAND[0][0] + (BAND[1][0] - BAND[0][0]) * um) * d0, (BAND[0][1] + (BAND[1][1] - BAND[0][1]) * um) * d0
    levels = [np.nonzero(kid == k)[0] for k in range(1, int(kid.max()) + 1)]
    # remolinos: tres armónicos por cadena (del ciclo, o de 1 s si no es un ciclo), casi horizontales
    base = ns if cyclic else FPS * SUB
    ph = rng.uniform(0, 2 * math.pi, (3, nc))
    th = rng.uniform(0, 2 * math.pi, (3, nc))
    tdir = np.stack([np.cos(th), np.sin(th), 0.3 * rng.uniform(-1, 1, (3, nc))], 2)       # (3, cadenas, 3)
    amp = TURB * np.array([0.5, 0.3, 0.2])
    # cm/s: el aire viene de adelante (adelante es -Y), o de donde avanza la acción si `speed` es un vector
    wind = -100.0 * np.asarray(speed, np.float64) if np.ndim(speed) else np.array([0.0, speed * 100.0, 0.0])
    stat = {"hits": 0, "stretch": 0.0}
    V0 = np.zeros(3) if cyclic else VR[0].mean(0)       # la velocidad del cuerpo en el primer cuadro
    damp = [1.0]                    # (sube si el ciclo no cierra)

    def constrain(x, s, strict):    # una pasada: los largos, las vecinas y los choques (con los choques primero,
        lengths(x, s, strict)       # el ciclo no terminaba de repetirse igual)
        if not strict:
            bands(x)
        collide(x, s, 1.0 if strict else SOFT)

    def lengths(x, s, strict):
        for lv in levels:           # largo de cada tramo, de la raíz a la punta
            pp = np.where(hang[lv], x[pix[lv]], RT[s][cid[lv]])
            d = x[lv] - pp
            n = np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
            corr = d * (1 - L[lv][:, None] / n)
            if strict:
                stat["stretch"] = max(stat["stretch"], float(np.abs(n[:, 0] / L[lv] - 1).max()))
                x[lv] -= corr
            else:                   # (el de arriba también cede un poco, si no es la raíz)
                x[lv] -= corr * np.where(hang[lv], 0.8, 1.0)
                np.add.at(x, pix[lv], corr * 0.2 * hang[lv])

    def bands(x):                   # ni muy lejos ni muy cerca de la cadena de al lado
        d = x[pj] - x[pi]
        n = np.maximum(np.linalg.norm(d, axis=1), 1e-9)
        mv = (0.15 * (n - np.clip(n, blo, bhi)) / n)[:, None] * d
        np.add.at(x, pi, mv)
        np.add.at(x, pj, -mv)

    def collide(x, s, k):           # (k: qué parte de lo hundido se corrige en esta pasada; contacto blando)
        for ci in range(len(CR)):   # los brazos
            a, ab = CA[s][ci], CB[s][ci] - CA[s][ci]
            t = np.clip(((x - a) @ ab) / float(ab @ ab), 0, 1)
            d = x - (a + t[:, None] * ab)
            n = np.linalg.norm(d, axis=1)
            m = np.nonzero(reach[ci] - n > 0)[0]
            if not len(m):
                continue
            nr, push = d[m] / np.maximum(n[m], 1e-9)[:, None], reach[ci][m] - n[m]
            lw = NO_LIFT * np.where(short[m], raised[s][ci], 1.0)
            w = np.nonzero((nr[:, 2] > 0) & (lw > 0.01))[0]
            if len(w):              # este empujón levantaría el pelo: lo que tenía de "hacia arriba" pasa a ser
                # "hacia el medio de la espalda", y el pelo sale del brazo por ahí, de a poco (a lo sumo LIFT_CAP
                # veces lo que se hundió en cada pasada: de un saque, el pelo salía disparado y el ciclo no cerraba)
                alt = nr[w].copy()
                alt[:, 2] *= 1 - lw[w]
                alt = unit(alt + (lw[w] * nr[w][:, 2])[:, None] * AWAY[s][ci])
                dist = seg_dist(x[m[w]][:, None, :] + TS[None, :, None] * alt[:, None, :], a, ab)
                out_ = dist >= reach[ci][m[w]][:, None]
                ok, i1, rows = out_.any(1), np.argmax(out_, 1), np.arange(len(w))
                d0 = np.where(i1 > 0, dist[rows, np.maximum(i1 - 1, 0)], n[m[w]])
                t0 = np.where(i1 > 0, TS[np.maximum(i1 - 1, 0)], 0.0)
                exit_ = t0 + (reach[ci][m[w]] - d0) / np.maximum(dist[rows, i1] - d0, 1e-6) * (TS[i1] - t0)
                exit_ = np.where(ok, exit_, TS[-1])
                nr[w], push[w] = alt, np.minimum(exit_, LIFT_CAP * push[w])
            x[m] += nr * (k * push)[:, None]
            stat["hits"] += len(m)
        pts, nrm, kd = PP[s], NN[s], KD[s]
        for j in range(nd):         # el torso, el cuello y la cabeza: distancia a la superficie, suave
            sd, nn = surface(kd, pts, nrm, x[j], radius[j] + 4)
            if sd < thr[j]:         # (nan, lejos: no entra)
                x[j] += nn * k * (thr[j] - sd)
                stat["hits"] += 1

    def step(x, v, s, still=False):
        k = 2 * math.pi * (s if not still else 0) / base
        tb = sum(amp[h] * math.sin((h + 1) * k) * np.cos(ph[h])[cid][:, None] * tdir[h][cid]
                 + amp[h] * math.cos((h + 1) * k) * np.sin(ph[h])[cid][:, None] * tdir[h][cid] for h in range(3)) * u[:, None]
        vt, vr = (0.0, 0.0) if still else (VTG[s], VR[s][cid])
        air = wind - V0 if still else wind      # (quieta antes de empezar: el aire que le llega si ya venía moviéndose)
        xpar = np.where(hang, x[pix], RT[s][cid])
        a = ws ** 2 * (xpar + SEG[s] - x) + wa ** 2 * (TG[s] - x) + 2 * damp[0] * zeta * ws * (vt - v) \
            + GRAV * 981.0 * (down - DREF[s]) - drag * (v - air) + tb + (0.0 if still else FALL * DROP[s]) * up
        v = v + a * dt
        rel = v - vr                # tope de velocidad respecto de la raíz
        v = vr + rel * np.minimum(1.0, V_MAX / np.maximum(np.linalg.norm(rel, axis=1, keepdims=True), 1e-9))
        xn = x + v * dt
        for _ in range(ITER):
            constrain(xn, s, False)
        constrain(xn, s, True)
        # un choque no puede mandar una masa más lejos que el tope de velocidad en un solo paso (un mechón apretado
        # entre el brazo levantado y la cabeza salía disparado 11 cm): sale en varios pasos. Los largos se reponen
        # en el paso siguiente (repasarlos acá les sacaba el choque a las demás cadenas)
        rel = (xn - x) / dt - vr
        fast = np.linalg.norm(rel, axis=1, keepdims=True)
        if (fast > V_MAX).any():
            xn = x + (vr + rel * np.minimum(1.0, V_MAX / np.maximum(fast, 1e-9))) * dt
        return xn, (xn - x) / dt

    best = None
    for attempt in range(5):
        stat.update(hits=0, stretch=0.0)
        x, v = TG[0].copy(), np.zeros((nd, 3))
        lengths(x, 0, True)
        only_len = x.copy()
        constrain(x, 0, True)
        moved = float(np.linalg.norm(x - only_len, axis=1).max())  # (cerca de 0 si la primera pose se parece al reposo)
        stat["stretch"] = 0.0       # (el estiramiento del pelo rígido de la primera pose no es de la simulación)
        if not cyclic:              # antes de empezar, un segundo quieta en la primera pose, con el aire que le
            for _ in range(FPS * SUB):      # llega (si la acción arranca en plena caída, el pelo ya viene levantado),
                x, v = step(x, v, 0, still=True)
            v = v + VTG[0]              # y sale con la velocidad que trae el cuerpo en el primer cuadro
        hist, conv = [], float("nan")
        for loop in range(LOOPS if cyclic else 1):
            cur = np.empty((ns, nd, 3))
            for s in range(ns):
                x, v = step(x, v, s)
                cur[s] = x
            hist.append(cur)
            if len(hist) > 1:
                conv = float(np.linalg.norm(hist[-1] - hist[-2], axis=2).max())
                if conv < 0.05 and loop >= 3:
                    break
        if best is None or not conv >= best[0]:
            best = (conv, hist, damp[0], moved, dict(stat))
        if not cyclic or len(hist) < 4 or conv < CLOSE or attempt == 4:
            break                   # (con menos de 4 vueltas no se puede juzgar si cierra: es el arranque)
        damp[0] *= 1.3              # el pelo quedó en un vaivén propio que no repite la vuelta: se lo amortigua más
        print(f"   {label}: el ciclo no cierra (de una vuelta a la otra cambia {conv:.1f} cm): otra vez, con la "
              f"amortiguación por {damp[0]:.2f}")
    conv, hist, used, moved = best[:4]
    stat.update(best[4])
    if cyclic and len(hist) >= 4 and not conv < CLOSE:
        print(f"   OJO, {label}: el ciclo no llegó a cerrar ni con más amortiguación; queda el mejor intento ({conv:.1f} cm)")
    print(f"   al empezar, los choques corren el pelo {moved:.1f} cm como mucho; amortiguación por {used:.2f}")
    out = hist[-1]
    if cyclic and len(hist) > 1:    # cierre exacto del ciclo: de la última vuelta a la anterior a lo largo de la vuelta
        tau = (np.arange(ns) / ns)[:, None, None]
        out = (1 - tau) * hist[-1] + tau * hist[-2]
    # un cuadro = el promedio de los pasos de alrededor (sin el temblor de los choques), y otra vez los largos
    rec = np.empty((nfr, nd, 3))
    for f in range(nfr):
        idx = f * SUB + np.arange(-SUB // 2, SUB // 2)
        rec[f] = out[np.mod(idx, ns) if cyclic else np.clip(idx, 0, ns - 1)].mean(0)
    if cyclic:                      # y un suavizado corto entre cuadros vecinos (el golpe de un brazo no queda seco)
        rec = 0.2 * np.roll(rec, 1, 0) + 0.6 * rec + 0.2 * np.roll(rec, -1, 0)
    else:
        rec[1:-1] = 0.2 * rec[:-2] + 0.6 * rec[1:-1] + 0.2 * rec[2:]
        if closes:
            tail, TGf = min(10, nfr // 3), TG[::SUB][:nfr]
            keep = dict(stat)
            for f in range(nfr - tail, nfr):
                w = float(smoothstep(nfr - 1 - tail, nfr - 1, f))
                goal = (1 - w) * rec[f] + w * (TGf[f] + rec[0] - TGf[0])
                # se llega de a pasitos desde el cuadro anterior (llevado con el cuerpo), con los choques en cada uno:
                # así el pelo rodea el brazo (corrigiendo cada cuadro por separado, aparecía de un lado del brazo en
                # un cuadro y del otro en el siguiente)
                x = rec[f - 1] + (TGf[f] - TGf[f - 1])
                for k in range(1, 7):
                    x = x + (goal - x) / (7 - k)
                    constrain(x, f * SUB, True)
                rec[f] = x
            stat.update(keep)
            print(f"   cierre: el pelo del último cuadro queda a {float(np.linalg.norm((rec[-1] - TGf[-1]) - (rec[0] - TGf[0]), axis=1).max()):.1f} cm "
                  f"del del primero (respecto del pelo rígido)")
    for f in range(nfr):
        for lv in levels:
            pp = np.where(hang[lv], rec[f][pix[lv]], RT[f * SUB][cid[lv]])
            rec[f][lv] = pp + unit(rec[f][lv] - pp) * L[lv][:, None]
    tip = np.array([k == len(chains[c]["J"]) - 1 for c, k in dyn])
    dev = np.linalg.norm(out - TG, axis=2)
    acc = np.linalg.norm(np.roll(rec, -1, 0) - 2 * rec + np.roll(rec, 1, 0), axis=2)[1:-1 if not cyclic else None]
    shift = np.einsum("sni,sni->sn", out - TG, np.cross(np.array([0.0, 0.0, 1.0]), RADW))    # corrido alrededor del cuerpo
    lift = np.einsum("sni,sni->sn", out - TG, RADW)                                         # despegado del cuerpo
    back = np.abs(adiff(np.degrees(ang), 180))[cid] < 60
    print(f"   la melena (cadenas de atrás) se corre de costado {np.abs(shift[:, back].mean(1)).max():.1f} cm como mucho en "
          f"promedio ({np.abs(shift).max():.1f} la articulación que más) y se despega del cuerpo {lift[:, tip].mean():.1f} cm "
          f"en promedio en las puntas, respecto del pelo rígido ({lift.max():.1f} la que más; {lift.min():.1f} la que más se acerca)")
    # lo horneado contra los márgenes: cuadros-articulación que quedan metidos en el torso o en un brazo
    deep_t, deep_a, worst_t, worst_a = 0, 0, 0.0, 0.0
    for f in range(nfr):
        s_ = min(f * SUB, ns - 1)
        for ci in range(len(CR)):
            inside = reach[ci] - seg_dist(rec[f], CA[s_][ci], CB[s_][ci] - CA[s_][ci])
            deep_a, worst_a = deep_a + int((inside > 1.0).sum()), max(worst_a, float(inside.max()))
        for j in range(nd):
            sd = surface(KD[s_], PP[s_], NN[s_], rec[f][j], radius[j] + 4)[0]
            if sd < thr[j]:
                deep_t, worst_t = deep_t + int(thr[j] - sd > 1.5), max(worst_t, float(thr[j] - sd))
    print(f"   horneado: {deep_t} cuadros-articulación a más de 1,5 cm dentro del margen del torso (la peor, {worst_t:.1f} cm) y "
          f"{deep_a} a más de 1 cm dentro del de un brazo (la peor, {worst_a:.1f} cm)")
    print(f"{label}: {nfr} cuadros{' (ciclo)' if cyclic else ''}, {len(hist)} vueltas; entre las 2 últimas cambia {conv:.2f} cm; "
          f"estiramiento antes de corregir {100 * stat['stretch']:.1f} %; choques {stat['hits']}; las puntas se apartan del "
          f"pelo rígido {dev[:, tip].mean():.1f} cm en promedio y {dev[:, tip].max():.1f} como mucho; sacudón de un cuadro "
          f"al otro (puntas): {acc[:, tip].max():.2f} cm")
    if os.environ.get("MP_DIAG"):
        print("      de una vuelta a la anterior (cm): " + " ".join(f"{np.linalg.norm(hist[i] - hist[i - 1], axis=2).max():.2f}"
                                                                 for i in range(1, len(hist)))
              + "; a la de dos antes: " + " ".join(f"{np.linalg.norm(hist[i] - hist[i - 2], axis=2).max():.2f}"
                                                    for i in range(2, len(hist))))
        dv = out - TG               # por nivel (de la raíz a la punta), en las cadenas de atrás: cuánto se mueve
        for lv_k in range(1, int(kid.max()) + 1):       # respecto del pelo rígido y en qué cuadro llega más lejos
            m = back & (kid == lv_k)
            if m.any():
                mean = dv[:, m].mean(1)
                print(f"      nivel {lv_k}: de costado ±{np.abs(mean[:, 0]).max():4.1f} cm (máximo en el cuadro "
                      f"{np.argmax(np.abs(mean[:, 0])) / SUB:4.1f}), hacia atrás {mean[:, 1].min():5.1f} a {mean[:, 1].max():4.1f} "
                      f"(cuadro {np.argmax(mean[:, 1]) / SUB:4.1f}), de alto {mean[:, 2].min():5.1f} a {mean[:, 2].max():4.1f} "
                      f"(cuadro {np.argmax(mean[:, 2]) / SUB:4.1f})")
        for c, ch in enumerate(chains):
            m = cid == c
            print(f"      {ch['name']}: de costado {shift[:, m].min():5.1f} a {shift[:, m].max():5.1f}; despegada {lift[:, m].min():5.1f} "
                  f"a {lift[:, m].max():5.1f}; se aparta {dev[:, m].max():5.1f} cm ({dev[0, m].max():4.1f} al empezar); sacudón {acc[:, m].max():5.2f} cm (cuadro {int(np.argmax(acc[:, m].max(1))) + (0 if cyclic else 1)}); "
                  f"velocidad máxima {np.linalg.norm(np.diff(out[:, m], axis=0), axis=2).max() / dt / 100:4.1f} m/s"
                  + (f"; entre las 2 últimas vueltas {np.linalg.norm(hist[-1][:, m] - hist[-2][:, m], axis=2).max():5.2f} cm"
                     if len(hist) > 1 else ""))
    return rec, RT[::SUB][:nfr], dyn


def test_action(arm, names):
    """Una acción de prueba ("prueba", 24 cuadros): cada cadena se hamaca hacia atrás y de costado, con la punta
    más que la raíz, para ver cómo se dobla el pelo con sus pesos."""
    act = bpy.data.actions.new("prueba")
    use_action(arm, act)
    for c, row in enumerate(names):
        for k, n in enumerate(row):
            pb = arm.pose.bones[n]
            pb.rotation_mode = "QUATERNION"
            for f in range(25):
                ph = 2 * math.pi * f / 24
                amp = math.radians(9.0) * (1 if k else 1.6)
                q = Matrix.Rotation(amp * math.sin(ph - 0.5 * k), 4, "X") @ Matrix.Rotation(0.5 * amp * math.sin(ph + c), 4, "Z")
                pb.rotation_quaternion = q.to_quaternion()
                pb.keyframe_insert("rotation_quaternion", frame=f, group=n)
    return act


def bake(arm, act, names, chains, MBh, rec, roots, dyn, repeat):
    """Hornea en la acción el giro de cada hueso del pelo en cada cuadro: desde su cabeza (la que le deja el hueso de
    arriba, ya horneado) hacia la articulación siguiente simulada. Con repeat, un cuadro más que repite el primero.
    Devuelve cuánto se aparta la punta horneada de la simulada (cm, como mucho)."""
    use_action(arm, act)
    pos_of = {ck: i for i, ck in enumerate(dyn)}
    R = {n: mat(arm.data.bones[n].matrix_local) for row in names for n in row}
    Rr = mat(arm.data.bones["pelo_raiz"].matrix_local)
    nfr, last_q, err = len(rec), {}, 0.0
    for f in list(range(nfr)) + ([nfr] if repeat else []):
        fi = f % nfr
        for c, row in enumerate(names):
            q = [roots[fi][c]] + [rec[fi][pos_of[(c, kk)]] for kk in range(1, len(chains[c]["J"]))]
            Ppar, Rpar = MBh[fi] @ Rr, Rr       # (pelo_raiz va rígido con la cabeza)
            for kk, n in enumerate(row):
                U = Ppar @ np.linalg.inv(Rpar) @ R[n]
                rot = np.array(Vector(unit(U[:3, 1])).rotation_difference(Vector(unit(q[kk + 1] - U[:3, 3]))).to_matrix())
                Pn = np.eye(4)
                Pn[:3, :3] = rot @ U[:3, :3]
                Pn[:3, 3] = U[:3, 3]
                qq = Matrix((np.linalg.inv(U) @ Pn)[:3, :3].tolist()).to_quaternion()
                if n in last_q and qq.dot(last_q[n]) < 0:
                    qq.negate()
                last_q[n] = qq
                pb = arm.pose.bones[n]
                pb.rotation_quaternion = qq
                pb.keyframe_insert("rotation_quaternion", frame=f, group=n)
                Ppar, Rpar = Pn, R[n]
            tip = Ppar[:3, 3] + unit(Ppar[:3, 1]) * arm.data.bones[row[-1]].length
            err = max(err, float(np.linalg.norm(tip - q[-1])))
    return err


def export(sc, arm, actions):
    """El .glb con el cuerpo, el pelo y las acciones pedidas, cada una en una sola pista."""
    ad = arm.animation_data
    arm.data.pose_position = "POSE"
    use_action(arm, None)
    while ad.nla_tracks:
        ad.nla_tracks.remove(ad.nla_tracks[0])
    for extra in [a for a in bpy.data.actions if a not in actions]:
        bpy.data.actions.remove(extra)
    for a in actions:
        track = ad.nla_tracks.new()
        track.name = a.name
        strip = track.strips.new(a.name, int(a.frame_range[0]), a)
        if hasattr(strip, "action_slot") and strip.action_slot is None and len(a.slots):
            strip.action_slot = a.slots[0]
    sc.frame_set(0)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=str(DST), export_format="GLB", use_selection=True, export_apply=False,
                              export_image_format="JPEG", export_jpeg_quality=95, export_materials="EXPORT",
                              export_animations=True, export_skins=True, export_animation_mode="ACTIONS")
    print("exportado:", DST.name, round(DST.stat().st_size / 1e6, 2), "MB; acciones:", [a.name for a in actions])
    bpy.ops.wm.save_as_mainfile(filepath=str(DST.with_suffix(".blend")))


def validate(path, actions, hair_bones):
    """Lee la cabecera del .glb y avisa si algo no salió como se pidió: los nombres de las animaciones, canales
    repetidos, huesos de pelo sin giro en alguna acción, o más de 4 huesos por vértice."""
    import json
    import struct
    raw = path.read_bytes()
    js = json.loads(raw[20:20 + struct.unpack_from("<I", raw, 12)[0]])
    node = {n.get("name"): i for i, n in enumerate(js["nodes"])}
    bad = []
    got = sorted(a.get("name", "") for a in js.get("animations", []))
    if got != sorted(actions):
        bad.append(f"animaciones {got}, se esperaban {sorted(actions)}")
    for a in js.get("animations", []):
        seen = [(c["target"].get("node"), c["target"]["path"]) for c in a["channels"]]
        if len(seen) != len(set(seen)):
            bad.append(f"{a.get('name')}: {len(seen) - len(set(seen))} canales repetidos")
        if a.get("name") in actions:
            miss = [b for b in hair_bones if (node.get(b), "rotation") not in set(seen)]
            if miss:
                bad.append(f"{a.get('name')}: {len(miss)} huesos de pelo sin giro (por ejemplo {miss[0]})")
    if any("JOINTS_1" in p["attributes"] for m in js["meshes"] for p in m["primitives"]):
        bad.append("hay vértices con más de 4 huesos")
    print("validación del .glb:", "bien" if not bad else "; ".join(bad), f"({len(js['nodes'])} nodos, "
          f"{len(js.get('skins', [{}])[0].get('joints', []))} huesos, {len(js.get('animations', []))} animaciones)")
    return not bad


def main():
    sc, body, arm, acts, periods = load()
    V, NR, tri, col = geometry(body, arm)
    hair_f, gid = classify(V, tri, col)
    ng = int(gid.max()) + 1
    hp, bp = np.zeros(ng, bool), np.zeros(ng, bool)
    hp[gid[tri[hair_f].ravel()]] = True
    bp[gid[tri[~hair_f].ravel()]] = True
    hair_v, joint_v = hp[gid], (hp & bp)[gid]
    zj = V[joint_v, 2]
    print(f"pelo: {int(hair_v.sum())} vértices de {len(V)}; línea donde se une a la cabeza: {int(joint_v.sum())} vértices, "
          f"de z {zj.min():.0f} a {zj.max():.0f} cm")
    if zj.min() < 130:      # (la única unión tiene que ser la línea donde nace el pelo; si hay otra más abajo, el pelo
        raise SystemExit("la unión del pelo con el cuerpo baja de z 130: la clasificación tomó piel por pelo")  # no cuelga libre)
    head_b = arm.data.bones["Head"]
    hx, hy = head_b.head_local[0], head_b.head_local[1]
    chains = fit_chains(V, hair_v, joint_v, hx, hy)
    names = add_bones(arm, chains)
    hair_weights(body, V, hair_v, chains, hx, hy, anchor_mask(V, tri, hair_f, gid, joint_v))
    bones = [b.name for b in arm.data.bones if not b.name.startswith("pelo")]
    cloud, caps = colliders(body, arm, V, NR, hair_v, bones)
    hair = split_hair(body, hair_f)
    print(f"objetos: {body.name} ({len(body.data.polygons)} caras) y {hair.name} ({len(hair.data.polygons)} caras); "
          f"huesos de pelo: {sum(len(r) for r in names)} en {len(names)} cadenas")
    # las cadenas y los colisionadores, guardados: los usa meshy_mechones4.py y sirven para armar la física en el juego
    (D / f"tiny_meshy{MODELO}_pelo_cadenas.json").write_text(json.dumps({
        "eje": [hx, hy], "unidad": "cm, espacio del esqueleto (Z arriba, adelante -Y)",
        "cadenas": [{"nombre": c["name"], "angulo": c["ang"], "articulaciones": np.round(c["J"], 3).tolist(),
                     "medio_espesor": np.round(c["half"], 2).tolist()} for c in chains],
        "capsulas": [{"hueso": bones[b], "a": np.round(a, 2).tolist(), "b": np.round(b_, 2).tolist(), "radio": round(r, 2)}
                     for b, a, b_, r in caps]}, indent=1), encoding="utf-8")
    for row in names:
        for n in row:
            arm.pose.bones[n].rotation_mode = "QUATERNION"
    done = []
    if os.environ.get("MP_QUIETO"):
        acts = acts + [test_action(arm, names)]
    else:
        bix = {n: i for i, n in enumerate(bones)}
        rest_inv = np.linalg.inv(np.array([mat(arm.data.bones[n].matrix_local) for n in bones]))
        mods = [mo for o in (body, hair) for mo in o.modifiers]
        for mo in mods:
            mo.show_viewport = False     # (no hace falta deformar las mallas en cada cuadro)
        for a in acts:
            if os.environ.get("MP_SOLO", a.name) != a.name:
                continue
            period = periods[a.name]
            MB = sample(sc, arm, a, period + 1, bones, rest_inv)
            if np.abs(MB[0] - MB[period // 2]).max() < 1e-4:
                raise SystemExit(f"{a.name}: el esqueleto no se mueve (la acción no quedó enlazada)")
            # ¿es un ciclo? Lo dice el nombre (CYCLES, ONCE); si no figura, las poses: si el último cuadro repite
            # el primero (correr) o si de él al primero hay un paso como cualquier otro (caminar). En un ciclo, el
            # cuadro que repite al primero sobra.
            jump = np.abs(MB[0] - MB[-1]).max()
            typical = np.median(np.abs(np.diff(MB, axis=0)).max(axis=(1, 2, 3)))
            named = True if a.name in CYCLES else False if a.name in ONCE or a.name in ADVANCED else None
            cyclic = named if named is not None else bool(jump < 0.5 or jump < 2.5 * typical)
            repeat = cyclic and bool(jump < 0.5)
            print(f"{a.name}: {'ciclo' if cyclic else 'una sola vez'} ({'por el nombre' if named is not None else 'por las poses'}); "
                  f"del último cuadro al primero cambia {jump:.2f} (un paso común: {typical:.2f})")
            speed = SPEED.get(a.name, 0.0)
            rec, roots, dyn = simulate(MB[:-1] if repeat else MB, cyclic, chains, bix, cloud, caps, speed, a.name,
                                       closes=not cyclic and bool(jump < 10.0))
            err = bake(arm, a, names, chains, MB[:, bix["Head"]], rec, roots, dyn, repeat)
            print(f"   horneada: la punta horneada queda a {err:.2f} cm de la simulada, como mucho; ranuras de la acción: {len(a.slots)}")
            done.append(a.name)
        for mo in mods:
            mo.show_viewport = True
    for row in names:       # (en reposo: lo que una acción no anima no queda con la pose de la última horneada)
        for n in row:
            arm.pose.bones[n].rotation_quaternion = (1, 0, 0, 0)
    export(sc, arm, acts)
    if not validate(DST, [a.name for a in acts], [n for row in names for n in row] if len(done) == len(acts) else []):
        raise SystemExit("el .glb no pasó la validación")


if __name__ == "__main__":
    main()
