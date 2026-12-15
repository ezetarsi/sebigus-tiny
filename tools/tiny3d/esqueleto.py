"""Esqueleto de Tiny y animación de correr (para la Carrera).

Los pesos de la piel salen de las mismas piezas con que se armó el cuerpo (cuerpo.py): cada punto sabe
si es brazo, pierna o torso por cuál de esas formas tiene más cerca, y a lo largo del brazo o de la
pierna se reparte entre los huesos con transiciones suaves en las articulaciones. La cabeza (con ojos y
pestañas) sigue entera al hueso de la cabeza; el pelo, a la cabeza arriba y a una cadenita de huesos
que se balancea abajo. La carrera es en el lugar (en el juego se mueve el mundo, no ella).
Se corre dentro de Blender, después de armar el modelo (tiny_real.py).
"""
import math

import bpy
import numpy as np
from mathutils import Quaternion, Vector

import cuerpo as C
import sdf

HB = 1384
FRAMES = 16          # cuadros por ciclo de carrera (dos pasos), a 24 por segundo


def fz(row):
    return HB - row


def P(x, y, row):
    return Vector((x, y, fz(row)))


def bones():
    """Huesos: nombre, cabeza, cola y padre (px del busto; .L = izquierda de ella, x positiva)."""
    out = [("cadera", P(0, 20, 1440), P(0, 10, 1250), None),
           ("columna", P(0, 10, 1250), P(0, 0, 1000), "cadera"),
           ("pecho", P(0, 0, 1000), P(0, -10, 680), "columna"),
           ("cuello", P(0, -10, 680), P(0, -30, 500), "pecho"),
           ("cabeza", P(0, -30, 500), P(0, -30, 100), "cuello"),
           ("pelo_1", P(0, 140, 430), P(0, 170, 620), "cabeza"),
           ("pelo_2", P(0, 170, 620), P(0, 185, 800), "pelo_1"),
           ("pelo_3", P(0, 185, 800), P(0, 190, 1000), "pelo_2")]
    for s, n in ((1, "L"), (-1, "R")):
        out += [(f"clavicula.{n}", P(s * 40, -5, 655), P(s * 200, 5, 640), "pecho"),
                (f"brazo.{n}", P(s * 205, 5, 640), P(s * 272, 20, 1060), f"clavicula.{n}"),
                (f"antebrazo.{n}", P(s * 272, 20, 1060), P(s * 336, 4, 1395), f"brazo.{n}"),
                (f"mano.{n}", P(s * 336, 4, 1395), P(s * 338, 2, 1605), f"antebrazo.{n}"),
                (f"muslo.{n}", P(s * 118, 15, 1440), P(s * 107, 39, 2050), "cadera"),
                (f"pierna.{n}", P(s * 107, 39, 2050), P(s * 88, 58, 2665), f"muslo.{n}"),
                (f"pie.{n}", P(s * 88, 58, 2665), P(s * 98, -150, 2755), f"pierna.{n}")]
    return out


def build_armature(root=None):
    arm = bpy.data.armatures.new("esqueleto")
    ob = bpy.data.objects.new("esqueleto", arm)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    for name, h, t, parent in bones():
        eb = arm.edit_bones.new(name)
        eb.head, eb.tail, eb.roll = h, t, 0.0
        if parent:
            eb.parent = arm.edit_bones[parent]
            eb.use_connect = (h - arm.edit_bones[parent].tail).length < 1e-3
    bpy.ops.object.mode_set(mode="OBJECT")
    return ob


def apply_modifiers(ob):
    """Deja la malla como se ve (alisado y menos caras aplicados) antes de ponerle pesos."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    bpy.data.meshes.remove(old)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def chain_param(V, pts):
    """Posición a lo largo de una cadena de segmentos: 0 al empezar el primero, 1 al terminar, etc."""
    best_d = np.full(len(V), np.inf)
    u = np.zeros(len(V))
    for i in range(len(pts) - 1):
        a, b = np.asarray(pts[i]), np.asarray(pts[i + 1])
        ab = b - a
        t = np.clip(((V - a) @ ab) / (ab @ ab), -0.5, 1.5)
        d = np.linalg.norm(V - (a + np.clip(t, 0, 1)[:, None] * ab), axis=1)
        closer = d < best_d
        best_d = np.where(closer, d, best_d)
        u = np.where(closer, i + t, u)
    return u


def body_weights(V, m, D):
    """Pesos de cada hueso para los vértices del cuerpo."""
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    row = HB - z
    torso, legs = C.shape_data(D, m)
    tz = C.fz(torso["rows"])[::-1]
    tcy = ((torso["front"] + torso["back"]) / 2)[::-1]
    thd = ((torso["back"] - torso["front"]) / 2)[::-1]
    d_trunk = sdf.slices(x, y, z, tz, np.zeros_like(tz), tcy, torso["hw"][::-1], thd, 2.25)
    lz = C.fz(legs["rows"])[::-1]
    for s in (-1, 1):
        d_trunk = np.minimum(d_trunk, sdf.slices(x, y, z, lz, s * legs["cx"][::-1], legs["cy"][::-1],
                                                 legs["hw"][::-1], legs["hd"][::-1], 2.1))
        for c, r in C.feet_parts(s, D["floor"]):
            d_trunk = np.minimum(d_trunk, sdf.ellipsoid(x, y, z, c, r))
    W = {}

    def add(name, w):
        W[name] = W.get(name, 0) + w
    arm_share = {}
    for s, n in ((1, "L"), (-1, "R")):
        pts, radii = C.arm_points(s)
        d = np.full(len(V), 1e4)
        for i in range(len(pts) - 1):
            d = np.minimum(d, sdf.round_cone(x, y, z, pts[i], pts[i + 1], radii[i], radii[i + 1]))
        for p in C.hand_parts(s):
            dd = (C.ell_local(x, y, z, p[1], p[2], p[3]) if p[0] == "ell"
                  else sdf.round_cone(x, y, z, p[1], p[2], p[3], p[4]))
            d = np.minimum(d, dd)
        wide = 14.0 + 14.0 * np.exp(-((row - 810) / 55.0) ** 2)  # en la axila, más ancha: se estira parejo
        arm_share[s] = smoothstep(-wide, wide, d_trunk - d) * (np.sign(x) == s)
    # torso, de arriba a abajo; las piernas desde la cadera
    torso_w = {"cabeza": 1 - smoothstep(505, 565, row),
               "cuello": smoothstep(505, 565, row) * (1 - smoothstep(640, 700, row)),
               "pecho": smoothstep(640, 700, row) * (1 - smoothstep(1030, 1130, row)),
               "columna": smoothstep(1030, 1130, row) * (1 - smoothstep(1250, 1350, row)),
               "cadera": smoothstep(1250, 1350, row)}
    leg = smoothstep(1360, 1590, row)
    leg_w = {"muslo": 1 - smoothstep(2000, 2110, row),
             "pierna": smoothstep(2000, 2110, row) * (1 - smoothstep(2610, 2690, row)),
             "pie": smoothstep(2610, 2690, row)}
    arm_all = arm_share[1] + arm_share[-1]
    rest = 1 - arm_all
    for k, w in torso_w.items():
        add(k, rest * (1 - leg) * w)
    for s, n in ((1, "L"), (-1, "R")):
        side = (np.sign(x) == s) | ((x == 0) & (s == 1))
        # cerca de la cadera el reparto es "de bola": abajo de la articulación sigue al muslo, arriba a la
        # pelvis y al costado se reparte (así el costado del short no se pliega al levantar la pierna)
        J = np.array([s * 118.0, 15.0, fz(1440)])
        T = np.array([s * -11.0, 24.0, -610.0])
        T /= np.linalg.norm(T)
        rel = V - J
        dist = np.linalg.norm(rel, axis=1)
        cosang = (rel @ T) / np.maximum(dist, 1e-6)
        ball = smoothstep(-0.35, 0.6, cosang)
        leg_s = ball + (leg - ball) * smoothstep(130.0, 230.0, dist)
        for k, w in leg_w.items():
            add(f"{k}.{n}", rest * leg_s * w * side)
        for k, w in torso_w.items():  # lo que la pierna no se lleva queda en el torso
            add(k, rest * (leg - leg_s) * w * side)
        # brazo: hombro (clavícula), brazo, antebrazo, mano
        pts, _ = C.arm_points(s)
        wrist = np.asarray(pts[-1])
        tip = wrist + np.array([s * 2.0, -2.0, -215.0])
        u = chain_param(V, [pts[0], pts[3], pts[-1], tuple(tip)])
        a = arm_share[s]
        clav = 1 - smoothstep(-0.05, 0.22, u)
        add(f"clavicula.{n}", a * clav)
        add(f"brazo.{n}", a * (1 - clav) * (1 - smoothstep(0.9, 1.1, u)))
        add(f"antebrazo.{n}", a * smoothstep(0.9, 1.1, u) * (1 - smoothstep(1.88, 2.1, u)))
        add(f"mano.{n}", a * smoothstep(1.88, 2.1, u))
    return W


def hair_weights(V):
    row = HB - V[:, 2]
    return {"cabeza": 1 - smoothstep(380, 560, row),
            "pelo_1": smoothstep(380, 560, row) * (1 - smoothstep(620, 780, row)),
            "pelo_2": smoothstep(620, 780, row) * (1 - smoothstep(820, 960, row)),
            "pelo_3": smoothstep(820, 960, row)}


def assign(ob, W, arm_ob):
    """Grupos de vértices (pesos normalizados) y modificador de esqueleto."""
    total = sum(np.asarray(w, np.float64) for w in W.values())
    total = np.maximum(total, 1e-6)
    for name, w in W.items():
        w = np.asarray(w, np.float64) / total
        idx = np.nonzero(w > 0.01)[0]
        if not len(idx):
            continue
        vg = ob.vertex_groups.new(name=name)
        q = np.round(w[idx] * 50) / 50  # pocos valores distintos: pocas llamadas
        for val in np.unique(q):
            vg.add(idx[q == val].tolist(), float(val), "REPLACE")
    mod = ob.modifiers.new("esqueleto", "ARMATURE")
    mod.object = arm_ob
    ob.parent = arm_ob


def verts(ob):
    V = np.zeros((len(ob.data.vertices), 3))
    ob.data.vertices.foreach_get("co", V.ravel())
    return V


# --- Carrera -----------------------------------------------------------------------------------
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def rx(deg):  # inclina hacia adelante lo de arriba de un hueso que sube (y lo de abajo de uno que baja, hacia atrás)
    return Quaternion(X, math.radians(deg))


def ry(deg):
    return Quaternion(Y, math.radians(deg))


def rz(deg):
    return Quaternion(Z, math.radians(deg))


def run_pose(f):
    """Rotaciones (en el espacio del esqueleto) de cada hueso en el cuadro f del ciclo, y el rebote."""
    ph = 2 * math.pi * f / FRAMES
    s = math.sin(ph)
    q = {}
    bob = -9.0 * math.cos(2 * ph)  # arriba en el vuelo (piernas abiertas), abajo cuando se cruzan
    q["cadera"] = rz(7 * s) @ rx(9)
    q["columna"] = rz(-4 * s) @ rx(3)
    q["pecho"] = rz(-8 * s) @ rx(2)
    q["cuello"] = rz(3 * s)
    q["cabeza"] = rz(2 * s) @ rx(-11)
    for side, n, off in ((1, "L", 0.0), (-1, "R", math.pi)):
        pl = ph + off
        sw = math.sin(pl)                       # +1: esta pierna adelante (y el brazo de ese lado atrás)
        knee = 14 + 72 * max(0.0, -math.sin(pl - 0.5))  # la rodilla se dobla mucho cuando la pierna vuelve
        q[f"muslo.{n}"] = rx(-(40 * sw + 6))
        q[f"pierna.{n}"] = rx(knee)
        q[f"pie.{n}"] = rx(-12 * sw)
        q[f"clavicula.{n}"] = rx(-4 * sw)
        q[f"brazo.{n}"] = rx(28 * sw) @ ry(-side * 16)
        q[f"antebrazo.{n}"] = rx(-(72 + 16 * sw))
        q[f"mano.{n}"] = rx(-10)
    q["pelo_1"] = rx(6 * math.sin(2 * ph - 0.9)) @ ry(4 * math.sin(ph - 0.9))
    q["pelo_2"] = rx(5 * math.sin(2 * ph - 1.5))
    q["pelo_3"] = rx(5 * math.sin(2 * ph - 2.1))
    return q, bob


def animate_run(arm_ob):
    """Acción "correr": FRAMES cuadros que empalman (el último es igual al primero)."""
    pose = arm_ob.pose
    for pb in pose.bones:
        pb.rotation_mode = "QUATERNION"
    arm_ob.animation_data_create()
    for f in range(FRAMES + 1):
        q, bob = run_pose(f % FRAMES)
        for pb in pose.bones:
            B = pb.bone.matrix_local.to_quaternion()
            Rw = q.get(pb.name, Quaternion())
            pb.rotation_quaternion = B.inverted() @ Rw @ B
            pb.keyframe_insert("rotation_quaternion", frame=f + 1)
        hip = pose.bones["cadera"]
        hip.location = (0.0, bob, 0.0)  # el hueso de la cadera mira para arriba: su y es la altura
        hip.keyframe_insert("location", frame=f + 1)
    act = arm_ob.animation_data.action
    act.name = "correr"
    sc = bpy.context.scene
    sc.frame_end = max(sc.frame_end, FRAMES + 1)
    return act


def rest(arm_ob):
    for pb in arm_ob.pose.bones:
        pb.rotation_quaternion = Quaternion()
        pb.location = (0, 0, 0)


def rig(m, D, head, eyes, body, hair):
    """Esqueleto, pesos y la carrera. Devuelve el esqueleto."""
    for ob in (body, hair):
        apply_modifiers(ob)
    arm_ob = build_armature()
    assign(body, body_weights(verts(body), m, D), arm_ob)
    assign(hair, hair_weights(verts(hair)), arm_ob)
    for ob in [head] + list(eyes):
        assign(ob, {"cabeza": np.ones(len(ob.data.vertices))}, arm_ob)
    animate_run(arm_ob)
    print(f"esqueleto: {len(arm_ob.data.bones)} huesos; cuerpo {len(body.data.vertices)} y pelo "
          f"{len(hair.data.vertices)} vértices con pesos")
    return arm_ob
