"""Pelo que se mueve en la carrera de Meshy 3.

Meshy pegó casi la mitad del pelo a los brazos (LeftArm/RightArm 46 %, hombros 12 %): al correr se arrugaba sobre
los hombros. El pelo de Meshy es una cáscara aparte, separada 5-8 cm de la espalda, así que se puede mover sola:
  1. cadenas de huesos en el pelo (7, colgadas del hueso de la cabeza, de un costado al otro por la espalda), con
     la forma del pelo de Meshy: en cada ángulo, el centro del pelo cada 2 cm de alto;
  2. el pelo pesado solo a la cabeza (arriba de la nuca) y a esas cadenas (según el ángulo y el alto de cada
     punto: los vértices repetidos en las costuras del UV reciben lo mismo, así no se abre);
  3. el balanceo: cada articulación va hacia un destino que mezcla "pegado a la cabeza" y "pegado al pecho" (más
     pecho hacia la punta), con un poco de aire de correr que lleva las puntas atrás, y siempre afuera del cuerpo de
     ese instante (si no, el resorte la mete y el choque la saca: se vuelve loca). La sigue un resorte amortiguado
     (más blando en la punta: se atrasa más), comparte parte de su desvío con las cadenas de al lado (si no, cuando
     el brazo empuja una cadena el pelo se pliega) y no se mete en el cuerpo (el cuerpo de cada instante,
     deformado con sus huesos; el choque le quita la velocidad hacia adentro). Se simulan 10 vueltas, hasta que se
     repiten iguales, y la última se hornea en la acción "correr" (rotaciones de los huesos del pelo).
La carrera pasa a cuadros enteros a 30 por segundo (0 a 19; el 19 repite el 0): antes, a 24 por segundo, cada
vuelta tenía un saltito.

Entrada: art_source/tiny3d/meshy/tiny_meshy3_correr.glb. Salida: tiny_meshy3_pelo.glb y .blend (los mechones se
suman después: meshy_mechones.py con MM_SRC=tiny_meshy3_pelo.glb).
  tools\\run_limited.ps1 <blender> -b -t 4 --factory-startup --python tools\\tiny3d\\meshy_pelo.py
Variables: MP_F0/MP_F1 (frecuencia del resorte en la raíz y en la punta), MP_ZETA, MP_WIND, MP_TORSO, MP_COUPLE,
MP_LOOPS; MP_DIAG=1 solo mide cuánto se metería en el cuerpo el pelo pegado a la cabeza o al torso.
"""
import colorsys
import math
import os
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

# TINY_MODELO=4: Meshy 4. Entra tiny_meshy4_pesos.glb (el esqueleto de Meshy con los pesos del cuerpo rehechos,
# meshy_pesos.py; trae "correr" y "caminar"). Su pelo NO es una cáscara aparte como el de Meshy 3: es la superficie
# misma de la espalda y de los hombros (debajo no hay piel), así que no puede colgar suelto ni balancearse con
# cadenas: se abriría la malla. Va con la cabeza arriba y con el pecho abajo ("fundido": de qué alto a qué alto, en
# cm, pasa de uno a otro), y donde un mechón está pegado a un brazo se corta, para que el brazo se mueva solo.
MODELO = os.environ.get("TINY_MODELO", "3")
D = Path(__file__).resolve().parents[2] / "art_source" / "tiny3d" / ("meshy" if MODELO == "3" else f"meshy{MODELO}")
PERFIL = {"3": {"src": "tiny_meshy3_correr.glb"},
          "4": {"src": "tiny_meshy4_pesos.glb", "fundido": (116.0, 134.0)}}[MODELO]
SRC = D / PERFIL["src"]
DST = D / f"tiny_meshy{MODELO}_pelo.glb"
FPS = 30
CHAINS = (95, 125, 155, 180, 205, 235, 265)   # ángulo alrededor de la cabeza: 0 adelante, 90 a la izquierda de Tiny
SECTOR = 12.0          # grados a cada lado para medir el centro del pelo de cada cadena
Z_ROOT = 134.0         # cm (espacio del esqueleto): de acá para arriba el pelo va con la cabeza
BIN = 2.0              # cm de alto por medición
SUB = 4                # pasos de simulación por cuadro
LOOPS = int(os.environ.get("MP_LOOPS", "10"))
F0 = float(os.environ.get("MP_F0", "4.5"))     # frecuencia propia del resorte (Hz) junto a la raíz...
F1 = float(os.environ.get("MP_F1", "3.0"))     # ...y en la punta (más blanda: se atrasa más; el paso es de 3,2 Hz)
ZETA = float(os.environ.get("MP_ZETA", "0.3"))   # amortiguación (1 = sin rebote)
NEAR = 0.65            # cuánto se puede acercar al cuerpo: fracción de su distancia en reposo
TORSO = float(os.environ.get("MP_TORSO", "0.8"))   # en la punta, cuánto sigue al pecho (y no a la cabeza)
WIND = float(os.environ.get("MP_WIND", "5"))       # cm que el aire de correr lleva la punta hacia atrás (y algo arriba)
COUPLE = float(os.environ.get("MP_COUPLE", "0.25"))   # por paso, cuánto comparte cada articulación el desvío de sus
                                                      # vecinas de las cadenas de al lado (sin esto, el brazo pliega)


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, np.float64) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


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


def mat(m):
    return np.array(m, np.float64)


def fused_hair(body, arm, V, hair_v, tri, z_lo, z_hi):
    """Pesos del pelo cuando es parte de la superficie del cuerpo (Meshy 4): con la cabeza de z_hi para arriba, con
    el pecho de z_lo para abajo (los huesos de la columna, según el alto) y mezclado en el medio. Después corta las
    caras que unen un mechón con un brazo (lo que mueven más que nada Arm, ForeArm o Hand) y tapa los agujeros: si
    no, al mover el brazo el mechón pegado se estiraba con él."""
    me = body.data
    hv = np.nonzero(hair_v)[0]
    z = V[hv, 2]
    wh = smoothstep(z_lo, z_hi, z)
    bz = [arm.data.bones[n].head_local[2] for n in ("Spine02", "Spine01", "Spine", "neck")]
    centers = [(bz[0] + bz[1]) / 2, (bz[1] + bz[2]) / 2, (bz[2] + bz[3]) / 2]
    t = np.interp(z, centers, [0.0, 1.0, 2.0])
    W = {"Head": wh}
    for i, n in enumerate(("Spine02", "Spine01", "Spine")):
        W[n] = (1 - wh) * np.maximum(0.0, 1 - np.abs(t - i))
    hv_list = hv.tolist()
    for vg in body.vertex_groups:
        vg.remove(hv_list)
    for name, w in W.items():
        vg = body.vertex_groups.get(name) or body.vertex_groups.new(name=name)
        q = np.round(w * 64) / 64
        for val in np.unique(q):
            if val > 0:
                vg.add(hv[q == val].tolist(), float(val), "REPLACE")
    print("pelo fundido: con la cabeza", round(float(wh.mean()), 2), "en promedio; con el pecho",
          {n: round(float(W[n].mean()), 2) for n in ("Spine", "Spine01", "Spine02")})
    # los puentes entre el pelo y los brazos
    limb = {g.index for g in body.vertex_groups if g.name.endswith(("Arm", "Hand"))}
    asum = np.zeros(len(me.vertices))
    for v in me.vertices:
        for e in v.groups:
            if e.group in limb:
                asum[v.index] += e.weight
    is_arm = asum > 0.5

    def bridge(f) -> bool:
        ids = [v.index for v in f.verts]
        return bool(hair_v[ids].any() and is_arm[ids].any())

    bm = bmesh.new()
    bm.from_mesh(me)
    doomed = [f for f in bm.faces if bridge(f)]
    caps = 0
    if doomed:
        rim = {e for f in doomed for e in f.edges}
        bmesh.ops.delete(bm, geom=doomed, context="FACES_ONLY")
        wires = [e for e in rim if e.is_valid and e.is_wire]     # (aristas que quedaron sin caras, cruzando el corte)
        if wires:
            bmesh.ops.delete(bm, geom=wires, context="EDGES")
        uv = bm.loops.layers.uv.active
        old = set(bm.faces)
        # (solo los agujeros de este corte: los que dejó abiertos meshy_pesos.py entre la mano y el muslo no)
        bmesh.ops.holes_fill(bm, edges=[e for e in rim if e.is_valid and e.is_boundary], sides=0)
        fresh = [f for f in bm.faces if f not in old]
        bad = [f for f in fresh if bridge(f)]
        if bad:
            bmesh.ops.delete(bm, geom=bad, context="FACES_ONLY")
        fresh = [f for f in bm.faces if f not in old]
        for f in fresh:     # un solo color por tapa: el UV de uno de sus vértices en una cara de las de antes
            f.smooth = True
            one = None
            for lp in f.loops:
                for other in lp.vert.link_loops:
                    if other.face in old:
                        one = other[uv].uv.copy()
                        break
                if one is not None:
                    break
            if one is not None:
                for lp in f.loops:
                    lp[uv].uv = one
        caps = len(fresh)
        bmesh.ops.triangulate(bm, faces=fresh)
        bm.to_mesh(me)
    bm.free()
    me.validate()
    me.update()
    print("puentes entre el pelo y los brazos:", len(doomed), "caras cortadas,", caps, "tapas")


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps, sc.render.fps_base = FPS, 1.0
    bpy.ops.import_scene.gltf(filepath=str(SRC))
    for o in list(sc.objects):
        if o.type == "MESH" and len(o.data.vertices) < 100:   # la esfera auxiliar que trae el archivo
            bpy.data.objects.remove(o, do_unlink=True)
    body = max((o for o in sc.objects if o.type == "MESH"), key=lambda o: len(o.data.vertices))
    arm = next(o for o in sc.objects if o.type == "ARMATURE")
    # las acciones: "correr" (la única de los archivos de Meshy, o la que se llama así) y, si viene, "caminar"
    acts = [a for a in bpy.data.actions
            if len({round(kp.co.x, 4) for fc in action_fcurves(a) for kp in fc.keyframe_points}) >= 2]
    act = next((a for a in acts if "correr" in a.name or "running" in a.name), arm.animation_data.action)
    act.name = "correr"
    others = [a for a in acts if a is not act]
    while arm.animation_data.nla_tracks:
        arm.animation_data.nla_tracks.remove(arm.animation_data.nla_tracks[0])
    arm.animation_data.action = act
    period = 0
    for a in [act] + others:   # todas a cuadros enteros desde el 0
        fcs = action_fcurves(a)
        kx = np.array([kp.co.x for fc in fcs for kp in fc.keyframe_points])
        k0, k1 = float(kx.min()), float(kx.max())
        step = float(np.min(np.diff(np.unique(np.round(kx, 4)))))   # Meshy las grabó a 30 por segundo
        for fc in fcs:
            for kp in fc.keyframe_points:
                for p in (kp.co, kp.handle_left, kp.handle_right):
                    p.x = round((p.x - k0) / step, 4)
            fc.update()
        if a is act:
            period = int(round((k1 - k0) / step))
            run_keys = (k0, k1, step)
        else:
            print(f"{a.name}: claves de {k0:.3f} a {k1:.3f} cada {step:.3f} -> 0 a {int(round((k1 - k0) / step))}")
    sc.frame_start, sc.frame_end = 0, period
    k0, k1, step = run_keys
    print(f"carrera: claves de {k0:.3f} a {k1:.3f} cada {step:.3f} -> 0 a {period} (a {FPS} por segundo,"
          f" {period / FPS:.3f} s)")

    # ---------------- pelo: caras por color (rubio), relleno de huequitos, mismo valor en vértices repetidos
    me = body.data
    M_ba = mat(arm.matrix_world.inverted() @ body.matrix_world)
    nv = len(me.vertices)
    V = np.zeros(nv * 3)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3) @ M_ba[:3, :3].T + M_ba[:3, 3]          # espacio del esqueleto (cm)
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
    nf = len(me.polygons)
    start = np.zeros(nf, np.int64)
    me.polygons.foreach_get("loop_start", start)
    tri = np.stack([lvi[start], lvi[start + 1], lvi[start + 2]], 1)
    fuv = (luv[start] + luv[start + 1] + luv[start + 2]) / 3
    xi = np.clip((fuv[:, 0] % 1) * tw, 0, tw - 1).astype(int)
    yi = np.clip((fuv[:, 1] % 1) * th, 0, th - 1).astype(int)
    hsv = np.array([colorsys.rgb_to_hsv(*c) for c in tex[yi, xi, :3]])
    hair_f = (hsv[:, 0] * 360 > 22) & (hsv[:, 0] * 360 < 50) & (hsv[:, 1] > 0.2) & (hsv[:, 2] > 0.25)
    _, gid = np.unique(np.round(V * 1000).astype(np.int64), axis=0, return_inverse=True)
    gid = gid.ravel()
    ng = gid.max() + 1
    fz = V[tri].mean(1)[:, 2]
    n0 = int(hair_f.sum())
    for _ in range(2):   # debajo de la nuca, caras con 2 o 3 vértices de pelo también son pelo (sombras de la textura)
        hp = np.zeros(ng, bool)
        hp[gid[tri[hair_f].ravel()]] = True
        hair_f = hair_f | ((hp[gid[tri]].sum(1) >= 2) & (fz < Z_ROOT))
    n1 = int(hair_f.sum())
    hp = np.zeros(ng, bool)
    hp[gid[tri[hair_f].ravel()]] = True
    hair_v = hp[gid]
    # islas dentro del pelo (partes en sombra que no salen por color y se quedaban con los brazos): debajo de la nuca,
    # un vértice que no es pelo pero cuyos 20 vecinos más cercanos son casi todos pelo, es pelo. La piel de abajo
    # está a 5 cm o más y rodeada de piel, y donde el pelo toca el hombro los vecinos son mitad y mitad: no cambian.
    kda = KDTree(nv)
    for i in range(nv):
        kda.insert(V[i], i)
    kda.balance()
    added = 0
    for _ in range(2):
        cand = np.nonzero(~hair_v & (V[:, 2] < Z_ROOT - 1))[0]
        frac_h = np.array([np.mean([hair_v[j] for _c, j, _d in kda.find_n(V[i], 20)]) for i in cand])
        new = cand[frac_h >= 0.85]
        hp[gid[new]] = True
        hair_v = hp[gid]
        added += len(new)
    print("pelo:", n0, "caras por color,", n1 - n0, "por huequitos;", added, "vértices de islas;", int(hair_v.sum()),
          "vértices de", nv)

    if PERFIL.get("fundido"):
        fused_hair(body, arm, V, hair_v, tri, *PERFIL["fundido"])
        export(arm, [act] + others)
        return

    # ---------------- cadenas
    head_b = arm.data.bones["Head"]
    hx, hy = head_b.head_local[0], head_b.head_local[1]
    psi = np.degrees(np.arctan2(V[:, 0] - hx, -(V[:, 1] - hy))) % 360

    def adiff(a, b):
        return (a - b + 180) % 360 - 180

    chains = []
    for c, ang in enumerate(CHAINS):
        sel = hair_v & (np.abs(adiff(psi, ang)) < SECTOR) & (V[:, 2] < Z_ROOT + BIN)
        pts, gap = [], 0
        z = Z_ROOT
        while z > 60:
            m = sel & (V[:, 2] <= z + BIN / 2) & (V[:, 2] > z - BIN / 2)
            if m.sum() >= 25:
                pts.append((*V[m, :2].mean(0), z))
                gap = 0
            elif pts:
                gap += 1
                if gap >= 2:
                    break
            z -= BIN
        P = np.array(pts)
        P[:, :2] = np.array([np.convolve(np.pad(P[:, i], 1, mode="edge"), np.ones(3) / 3, "valid") for i in (0, 1)]).T
        seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
        s = np.concatenate([[0], np.cumsum(seg)])
        nb = 4 if s[-1] > 28 else 3
        st = np.linspace(0, s[-1], nb + 1)
        J = np.array([np.interp(st, s, P[:, i]) for i in range(3)]).T
        chains.append(J)
        print(f"cadena {c} ({ang}°): largo {s[-1]:.1f} cm, {nb} huesos, de z {J[0, 2]:.0f} a {J[-1, 2]:.0f};",
              "articulaciones", np.round(J, 1).tolist())

    # ---------------- huesos nuevos
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    ebs = arm.data.edit_bones
    names = []
    for c, J in enumerate(chains):
        prev = ebs["Head"]
        row = []
        for k in range(len(J) - 1):
            eb = ebs.new(f"pelo{c}_{k}")
            eb.head, eb.tail = Vector(J[k]), Vector(J[k + 1])
            eb.parent = prev
            eb.use_connect = k > 0
            out = Vector(((J[k][0] + J[k + 1][0]) / 2 - hx, (J[k][1] + J[k + 1][1]) / 2 - hy, 0.0))
            eb.align_roll(out)
            row.append(eb.name)
            prev = eb
        names.append(row)
    bpy.ops.object.mode_set(mode="OBJECT")

    # ---------------- pesos del pelo: cabeza arriba, cadenas abajo (por ángulo y alto)
    hv = np.nonzero(hair_v)[0]
    ps = np.clip(psi[hv], CHAINS[0], CHAINS[-1])
    a = np.clip(np.searchsorted(CHAINS, ps, side="right") - 1, 0, len(CHAINS) - 2)
    t = (ps - np.array(CHAINS)[a]) / (np.array(CHAINS)[a + 1] - np.array(CHAINS)[a])
    W = {}

    def add(name, idx, w):
        acc = W.setdefault(name, np.zeros(len(hv)))
        np.add.at(acc, idx, w)

    zv = V[hv, 2]
    for c, J in enumerate(chains):
        nb = len(J) - 1
        for side, f in ((a == c, 1 - t), (a + 1 == c, t)):
            idx = np.nonzero(side)[0]
            if not len(idx):
                continue
            z = zv[idx]
            jz = J[:, 2]
            sp = np.interp(-z, -jz, np.arange(nb + 1))
            sp = np.where(z > jz[0], -(z - jz[0]) / (jz[0] - jz[1]), sp)
            sp = np.clip(sp, -0.5, nb - 0.5)
            add("Head", idx, f[idx] * np.maximum(0, 1 - np.abs(sp + 0.5)))
            for k in range(nb):
                add(names[c][k], idx, f[idx] * np.maximum(0, 1 - np.abs(sp - (k + 0.5))))
    tot = sum(W.values())
    for k in W:
        W[k] = W[k] / np.maximum(tot, 1e-9)
    hv_list = hv.tolist()
    for vg in body.vertex_groups:
        vg.remove(hv_list)
    for name, w in W.items():
        vg = body.vertex_groups.get(name) or body.vertex_groups.new(name=name)
        q = np.round(w * 64) / 64
        for val in np.unique(q):
            if val <= 0:
                continue
            vg.add(hv[q == val].tolist(), float(val), "REPLACE")
    print("pesos: cabeza", round(float(W["Head"].mean()), 2), "en promedio; cadenas",
          [round(float(sum(W[n].mean() for n in row)), 2) for row in names])

    # ---------------- cuerpo para los choques (lo que no es pelo, de las piernas para arriba), deformado a mano
    bones = [b.name for b in arm.data.bones]
    bix = {n: i for i, n in enumerate(bones)}
    gname = {g.index: g.name for g in body.vertex_groups}
    kdh = KDTree(len(hv))
    for i, vi in enumerate(hv):
        kdh.insert(V[vi], i)
    kdh.balance()
    cand = np.nonzero(~hair_v & (V[:, 2] > 75))[0]
    # sin lo que está pegado al pelo (si una parte de la cáscara del pelo no salió como pelo, empujaría al pelo)
    prox = np.array([vi for vi in cand if kdh.find(V[vi])[2] > 1.5])
    print("cuerpo para los choques:", len(prox), "puntos (de", len(cand), ")")
    pidx = np.zeros((len(prox), 4), np.int64)
    pw = np.zeros((len(prox), 4))
    for r, vi in enumerate(prox):
        gs = sorted(((g.weight, bix[gname[g.group]]) for g in me.vertices[int(vi)].groups
                     if gname[g.group] in bix and g.weight > 0), reverse=True)[:4]
        for j, (w, b) in enumerate(gs):
            pidx[r, j], pw[r, j] = b, w
    pw /= np.maximum(pw.sum(1, keepdims=True), 1e-9)
    PV, PN = V[prox], NR[prox]
    rest = np.array([mat(arm.data.bones[n].matrix_local) for n in bones])
    rest_inv = np.linalg.inv(rest)

    # cuadros de la carrera (con pasos intermedios): matrices de los huesos
    for mo in body.modifiers:
        mo.show_viewport = False     # no hace falta deformar el cuerpo entero en cada paso
    nsteps = period * SUB
    Hs, PP, NN, KDs, MBs = [], [], [], [], []
    ih = bix["Head"]
    for k in range(nsteps):
        fr = k / SUB
        sc.frame_set(int(math.floor(fr)), subframe=fr - math.floor(fr))
        Pm = np.array([mat(arm.pose.bones[n].matrix) for n in bones])
        Mb = Pm @ rest_inv
        Hs.append(Mb[ih])
        MBs.append(Mb)
        Mv = np.einsum("nk,nkij->nij", pw, Mb[pidx])
        pp = np.einsum("nij,nj->ni", Mv[:, :3, :3], PV) + Mv[:, :3, 3]
        nn = unit(np.einsum("nij,nj->ni", Mv[:, :3, :3], PN))
        kd = KDTree(len(pp))
        for i, p in enumerate(pp):
            kd.insert(p, i)
        kd.balance()
        PP.append(pp)
        NN.append(nn)
        KDs.append(kd)
    for mo in body.modifiers:
        mo.show_viewport = True
    kd0 = KDTree(len(PV))
    for i, p in enumerate(PV):
        kd0.insert(p, i)
    kd0.balance()

    # ---------------- simulación
    Jr = [np.c_[J, np.ones(len(J))] for J in chains]
    dyn = [(c, k) for c, J in enumerate(chains) for k in range(1, len(J))]
    nd = len(dyn)
    rest_pos = np.array([chains[c][k] for c, k in dyn])
    frac = np.array([k / (len(chains[c]) - 1) for c, k in dyn])

    def plane_dist(p, pts, nrm, kd):
        _co, i, _d = kd.find(p)
        return (p - pts[i]) @ nrm[i]

    radius = np.array([max(NEAR * plane_dist(p, PV, PN, kd0), 1.0) for p in rest_pos])
    print("radio de choque (cm):", np.round(radius, 1).tolist())
    pos_of = {ck: i for i, ck in enumerate(dyn)}

    if os.environ.get("MP_DIAG"):
        # ¿la pose "pegada a la cabeza" se mete en el cuerpo durante la carrera? ¿y pegada al torso?
        rp = np.c_[rest_pos, np.ones(nd)]
        for bname in ("Head", "neck", "Spine", "Spine01", "Spine02"):
            pen, mov = [], []
            for k in range(0, nsteps, SUB):
                tg = (MBs[k][bix[bname]] @ rp.T).T[:, :3]
                d = np.array([plane_dist(p_, PP[k], NN[k], KDs[k]) for p_ in tg])
                pen.append(radius - d)
                mov.append(np.linalg.norm(tg - (Hs[k] @ rp.T).T[:, :3], axis=1))
            pen, mov = np.array(pen), np.array(mov)
            print(f"diag {bname:8s}: se mete (radio - distancia) máx {pen.max():5.1f} cm; articulaciones metidas en algún"
                  f" cuadro {(pen.max(0) > 0).sum()}/{nd}; peor por cadena",
                  [round(float(pen[:, [i for i, (cc, _) in enumerate(dyn) if cc == c]].max()), 1)
                   for c in range(len(chains))], "; lejos de la cabeza máx", round(float(mov.max()), 1))
        dist0 = np.array([[plane_dist(p_, PP[k], NN[k], KDs[k]) for p_ in rest_pos] for k in range(0, nsteps, SUB)])
        print("diag distancia del pelo en reposo al cuerpo de cada cuadro (mín por articulación):",
              np.round(dist0.min(0), 1).tolist())
        return

    def collide(p, k, v=None):
        pts, nrm, kd = PP[k], NN[k], KDs[k]
        n_hit, worst = 0, 0.0
        for j in range(nd):
            best, bi = 0.0, None
            for _co, i, d in kd.find_n(p[j], 6):
                if d > radius[j] + 2:
                    break
                depth = radius[j] - (p[j] - pts[i]) @ nrm[i]
                if depth > best:
                    best, bi = depth, i
            if bi is not None:   # una sola vez, por el punto más hundido
                p[j] += nrm[bi] * best
                if v is not None:
                    vn = v[j] @ nrm[bi]
                    if vn < 0:
                        v[j] -= vn * nrm[bi]
                n_hit += 1
                worst = max(worst, best)
        return n_hit, worst

    # adonde quiere ir cada articulación: entre pegada a la cabeza y pegada al pecho (más pecho hacia la punta),
    # y afuera del cuerpo de ese instante (si no, el resorte la mete y el choque la saca: se vuelve loca)
    alpha = TORSO * frac
    rp = np.c_[rest_pos, np.ones(nd)]
    isp = bix["Spine"]
    ROOTS, TG = [], []
    pushed = 0.0
    for k in range(nsteps):
        H, S = Hs[k], MBs[k][isp]
        ROOTS.append(np.array([(H @ J[0])[:3] for J in Jr]))
        tg = (1 - alpha)[:, None] * (H @ rp.T).T[:, :3] + alpha[:, None] * (S @ rp.T).T[:, :3]
        tg += WIND * (frac ** 1.5)[:, None] * unit(np.array([0.0, 1.0, 0.3]))   # adelante es -Y
        for _ in range(3):
            pushed = max(pushed, collide(tg, k)[1])
        TG.append(tg)
    print(f"adonde va el pelo: {TORSO:.2f} del pecho en la punta; el cuerpo lo corre hasta {pushed:.1f} cm")

    # cada articulación: un resorte amortiguado que sigue a su destino (la amortiguación, respecto del movimiento
    # del destino: si no, frena todo el pelo). Los choques la sacan del cuerpo y le quitan la velocidad hacia
    # adentro (si no, el empujón se vuelve velocidad y sale disparada). El largo no se fuerza: se hornean solo las
    # direcciones de los huesos, así, si la punta se atrasa al caer, el hueso se abre (el pelo se abre al pisar).
    dt = 1.0 / (FPS * SUB)
    w = (2 * math.pi * (F0 + (F1 - F0) * frac))[:, None]
    TGa = np.array(TG)
    VTG = (TGa - np.roll(TGa, 1, axis=0)) / dt
    p, v = TGa[0].copy(), VTG[0].copy()
    nb_i, nb_j = [], []   # vecinas: misma articulación en las cadenas de al lado
    for c in range(len(chains) - 1):
        for kk in range(1, min(len(chains[c]), len(chains[c + 1]))):
            nb_i += [pos_of[(c, kk)], pos_of[(c + 1, kk)]]
            nb_j += [pos_of[(c + 1, kk)], pos_of[(c, kk)]]
    nb_i, nb_j = np.array(nb_i), np.array(nb_j)
    nb_n = np.bincount(nb_i, minlength=nd)[:, None]
    hits = 0
    rec = np.zeros((2, period, nd, 3))
    rec_roots = np.array([ROOTS[f * SUB] for f in range(period)])
    dev = []
    for loop in range(LOOPS + 1):
        for k in range(nsteps if loop < LOOPS else 1):   # de la vuelta de más, solo el primer paso
            tg = TGa[k]
            v += (w ** 2 * (tg - p) + 2 * ZETA * w * (VTG[k] - v)) * dt
            p += v * dt
            off = p - tg
            avg = np.zeros_like(off)
            np.add.at(avg, nb_i, off[nb_j])
            p += COUPLE * (avg / np.maximum(nb_n, 1) - off) * (nb_n > 0)
            hits += collide(p, k, v)[0]
            if k % SUB == 0 and loop >= LOOPS - 2 and loop < LOOPS:
                rec[loop - (LOOPS - 2), k // SUB] = p
            if loop == LOOPS - 1:
                dev.append(np.linalg.norm(p - tg, axis=1))
    dev = np.array(dev)
    conv = np.linalg.norm(rec[1] - rec[0], axis=2).max()
    # con los choques la vuelta no siempre se repite igual: la diferencia con el comienzo de la siguiente se reparte
    # a lo largo de la vuelta, así el último cuadro sigue sin salto en el primero
    drift = p - rec[1][0]
    rec[1] -= (np.arange(period) / period)[:, None, None] * drift[None]
    print(f"simulación: {LOOPS} vueltas; entre las 2 últimas cambia {conv:.2f} cm como mucho; al repetir faltaban"
          f" {np.linalg.norm(drift, axis=1).max():.2f} cm (repartidos en la vuelta); choques {hits}")
    for c in range(len(chains)):
        ii = [i for i, (cc, _) in enumerate(dyn) if cc == c]
        print(f"   cadena {c}: se aparta de la pose pegada a la cabeza (máx por articulación, cm)",
              np.round(dev[:, ii].max(0), 1).tolist())

    # ---------------- horneado: rotación de cada hueso del pelo en cada cuadro
    R = {n: mat(arm.data.bones[n].matrix_local) for row in names for n in row}
    R["Head"] = mat(head_b.matrix_local)
    for row in names:
        for n in row:
            arm.pose.bones[n].rotation_mode = "QUATERNION"
    last_q = {}
    for f in range(period + 1):
        fi = f % period
        Ph = Hs[fi * SUB] @ R["Head"]
        for c, row in enumerate(names):
            q = [rec_roots[fi][c]] + [rec[1][fi][pos_of[(c, kk)]] for kk in range(1, len(chains[c]))]
            Ppar, Rpar = Ph, R["Head"]
            for kk, n in enumerate(row):
                U = Ppar @ np.linalg.inv(Rpar) @ R[n]
                y = unit(U[:3, 1])
                d = unit(q[kk + 1] - q[kk])
                rot = np.array(Vector(y).rotation_difference(Vector(d)).to_matrix())
                Pn = np.eye(4)
                Pn[:3, :3] = rot @ U[:3, :3]
                Pn[:3, 3] = U[:3, 3]
                B = np.linalg.inv(U) @ Pn
                qq = Matrix(B[:3, :3].tolist()).to_quaternion()
                if n in last_q and qq.dot(last_q[n]) < 0:
                    qq.negate()
                last_q[n] = qq
                pb = arm.pose.bones[n]
                pb.rotation_quaternion = qq
                pb.keyframe_insert("rotation_quaternion", frame=f, group=n)
                Ppar, Rpar = Pn, R[n]
    arm.data.pose_position = "POSE"
    sc.frame_set(0)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=str(DST), export_format="GLB", use_selection=True, export_apply=False,
                              export_image_format="JPEG", export_jpeg_quality=90, export_materials="EXPORT",
                              export_animations=True, export_skins=True, export_animation_mode="ACTIONS")
    print("exportado:", DST.name, round(DST.stat().st_size / 1e6, 2), "MB;", sum(len(r) for r in names),
          "huesos de pelo")
    bpy.ops.wm.save_as_mainfile(filepath=str(DST.with_suffix(".blend")))


def export(arm, actions):
    """El .glb con todas las acciones, cada una en su pista."""
    sc = bpy.context.scene
    arm.data.pose_position = "POSE"
    arm.animation_data.action = None
    for a in actions:
        track = arm.animation_data.nla_tracks.new()
        track.name = a.name
        track.strips.new(a.name, int(a.frame_range[0]), a)
    sc.frame_set(0)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=str(DST), export_format="GLB", use_selection=True, export_apply=False,
                              export_image_format="JPEG", export_jpeg_quality=95, export_materials="EXPORT",
                              export_animations=True, export_skins=True, export_animation_mode="ACTIONS")
    print("exportado:", DST.name, round(DST.stat().st_size / 1e6, 2), "MB; acciones:", [a.name for a in actions])


main()
