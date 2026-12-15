r"""Lo que comparten los pasos de la ropa 3D de Tiny (lo importan los scripts que corren en Blender: ropa_ajuste.py,
ropa_calzado.py, ropa_conjunto.py): cargar a Tiny (Meshy 4), ponerle la textura del cuerpo que lleva cada look
(ropa_piel.py), desinflar el relieve que tienen en la malla el top y el short, buscar el punto de la piel más cercano
y sacar las vistas de control.
"""
import math
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]
BODY = ROOT / "art_source" / "tiny3d" / "meshy4" / "tiny_meshy4_corre.glb"
OUT = ROOT / "art_source" / "ropa3d"
FPS = 30
# (con los huesos de media rotación del codo y de la muñeca; el del hombro, "HalfArm", cuenta como torso: pesa en lo
# de arriba del hombro y en el pecho junto a la axila)
ARMS = ("LeftArm", "LeftForeArm", "LeftHand", "RightArm", "RightForeArm", "RightHand",
        "LeftHalfForeArm", "LeftHalfHand", "RightHalfForeArm", "RightHalfHand")
TOP = (1.05, 1.34)          # m: entre qué alturas está el top pintado de Tiny (como en ropa_piel.py)
SHORT = (0.62, 1.04)        # ...y el short
STEP_R = 0.040              # m: hasta dónde se alisa la malla a cada lado del borde del top y del short


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, np.float64) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


def base_image(obj):
    """La imagen de color de un objeto (la que entra al color base de su material)."""
    return next(n.image for m in obj.data.materials for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image
                and any(l.to_socket.name == "Base Color" for l in n.outputs[0].links))


def set_texture(body, name):
    """La textura del cuerpo de un look: art_source/ropa3d/textura_<name>.png (ropa_piel.py)."""
    tex = bpy.data.images.load(str(OUT / f"textura_{name}.png"))
    for m in body.data.materials:
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image and any(l.to_socket.name == "Base Color" for l in n.outputs[0].links):
                n.image = tex


def smooth_steps(body, parts=("top", "short"), radius=STEP_R, rounds=25, limit=0.004, tex=None, detalle=False):
    """Tiny trae modelados (no solo pintados) un top y un short blancos: en la malla la tela tiene espesor, cerca de
    1 mm sobre la piel, y un borde marcado. Con el top pasado a piel (o el short a medias) ese relieve se ve como
    una línea en el pecho y en los muslos. Alisar el borde no alcanza (queda un escalón redondeado): acá la tela se
    DESINFLA hasta el nivel de la piel.
      1. En cada punto del borde se mide el escalón: con los vértices de alrededor (1,1 cm) se ajusta una superficie
         suave más un salto entre los de tela y los de piel; el salto es el espesor ahí (mediana con los vecinos).
      2. Ese espesor se lleva hacia adentro de la tela (promedio de vecinos, con el borde fijo) y cada vértice de
         tela baja eso a lo largo de su normal.
      3. Un pasabajos que no encoge (de Taubin) en la franja de cada borde, también solo a lo largo de la normal
         (moviendo de costado, la textura se corría), y las normales de la franja y de la tela se rehacen (las
         guardadas vienen del modelo de 628 mil triángulos y traen el relieve).
    No se tocan los bordes abiertos ni las tapas de las axilas y de las manos. parts: qué se desinfla ("top",
    "short"). Devuelve cuántos vértices movió más de 0,1 mm, lo que más se movió uno y el espesor típico (m).
    tex: la textura de color (alto x ancho x 3, filas de abajo arriba) si no se puede sacar del material (el modelo del
    Maquillaje: ver maq_liso.py). Con detalle, devuelve además un diccionario con lo de cada vértice: "antes" y
    "despues" (posición en el mundo), "normal" (la nueva, en el espacio del objeto), "mezcla" (cuánto cambió la
    normal, de 0 a 1), "baja" (cuánto bajó, m), "tela" (si es de la tela) y "borde" (distancia al borde, m)."""
    from mathutils import kdtree
    me = body.data
    nv, nl = len(me.vertices), len(me.loops)
    co = np.zeros(nv * 3)
    me.vertices.foreach_get("co", co)
    M = np.array(body.matrix_world)
    W = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    lvi = np.zeros(nl, np.int64)
    me.loops.foreach_get("vertex_index", lvi)
    luv = np.zeros(nl * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", luv)
    if tex is None:
        img = base_image(body)
        w, h = img.size
        tex = np.empty(w * h * 4, np.float32)
        img.pixels.foreach_get(tex)
        tex = tex.reshape(h, w, 4)[..., :3]
    h, w = tex.shape[:2]
    vuv = np.zeros((nv, 2))
    vuv[lvi] = luv.reshape(-1, 2)
    rgb = tex[np.clip((vuv[:, 1] % 1 * h).astype(int), 0, h - 1), np.clip((vuv[:, 0] % 1 * w).astype(int), 0, w - 1)]
    mx, mn = rgb.max(1), rgb.min(1)
    white = ((mx - mn) / np.maximum(mx, 1e-9) < 0.16) & (mx > 0.5)
    z, x = W[:, 2], W[:, 0]
    cloth = np.zeros(nv, bool)
    if "top" in parts:
        cloth |= white & (z > TOP[0]) & (z < TOP[1]) & (np.abs(x) < 0.19)
    if "short" in parts:
        cloth |= white & (z > SHORT[0]) & (z < SHORT[1])
    # la malla viene sin soldar en las costuras del UV: se trabaja sobre los vértices unidos por posición
    _u, inv = np.unique(np.round(W * 1e5).astype(np.int64), axis=0, return_inverse=True)
    inv = inv.ravel()
    nw = int(inv.max()) + 1
    P0 = np.zeros((nw, 3))
    P0[inv] = W
    me.calc_loop_triangles()
    tri = np.zeros(len(me.loop_triangles) * 3, np.int64)
    me.loop_triangles.foreach_get("vertices", tri)
    tri = inv[tri.reshape(-1, 3)]
    tri = tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])]
    E = np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1)
    E, cnt = np.unique(E, axis=0, return_counts=True)
    cw = np.bincount(inv, weights=cloth.astype(float), minlength=nw) / np.maximum(np.bincount(inv, minlength=nw), 1) > 0.5
    border = E[cw[E[:, 0]] != cw[E[:, 1]]]
    if not len(border):
        return (0, 0.0, 0.0, None) if detalle else (0, 0.0, 0.0)
    elen = np.linalg.norm(P0[E[:, 0]] - P0[E[:, 1]], axis=1)
    deg = np.maximum(np.bincount(E.ravel(), minlength=nw), 1)
    odd = deg > 10                                  # (el centro de una tapa: un abanico de muchas caras)
    odd[E[cnt != 2].ravel()] = True                 # bordes abiertos y aristas de más de dos caras
    for _ in range(2):                              # ...y sus vecinos
        grow = odd.copy()
        grow[E[odd[E[:, 1]], 0]] = True
        grow[E[odd[E[:, 0]], 1]] = True
        odd = grow
    # distancia de cada vértice al borde, caminando por la malla (así no entran las manos, que cuelgan cerca del short)
    d = np.full(nw, 9.0)
    bv = np.unique(border)
    d[bv] = 0.0
    for _ in range(20):
        np.minimum.at(d, E[:, 0], d[E[:, 1]] + elen)
        np.minimum.at(d, E[:, 1], d[E[:, 0]] + elen)

    def mean_nb(a):
        acc = np.zeros_like(a)
        np.add.at(acc, E[:, 0], a[E[:, 1]])
        np.add.at(acc, E[:, 1], a[E[:, 0]])
        return acc / (deg[:, None] if a.ndim > 1 else deg)

    def normals(Q, rounds_=3):
        fn = np.cross(Q[tri[:, 1]] - Q[tri[:, 0]], Q[tri[:, 2]] - Q[tri[:, 0]])
        vn = np.zeros((nw, 3))
        for k in range(3):
            np.add.at(vn, tri[:, k], fn)
        vn = unit(vn)
        for _ in range(rounds_):
            vn = unit(vn + mean_nb(vn))
        return vn

    N = normals(P0)
    # 1. el espesor de la tela en cada punto del borde
    local = np.nonzero((d < 0.016) & ~odd)[0]
    kd = kdtree.KDTree(len(local))
    for i, j in enumerate(local):
        kd.insert(P0[j], i)
    kd.balance()
    step = np.full(len(bv), np.nan)
    for q, b in enumerate(bv):
        ids = local[[i for _c, i, _d in kd.find_range(P0[b], 0.011)]]
        ins = cw[ids]
        if ins.sum() < 4 or (~ins).sum() < 4:
            continue
        n = N[b]
        u = unit(np.cross(n, [0.0, 0.0, 1.0] if abs(n[2]) < 0.9 else [1.0, 0.0, 0.0]))
        v = np.cross(n, u)
        R = P0[ids] - P0[b]
        a, bb = R @ u, R @ v
        A = np.stack([np.ones(len(ids)), a, bb, a * a + bb * bb, ins.astype(float)], 1)
        step[q] = np.linalg.lstsq(A, R @ n, rcond=None)[0][4]
    good = ~np.isnan(step)
    typical = float(np.median(step[good])) if good.any() else 0.0
    step = np.clip(np.where(good, step, typical), 0.0, limit)
    kb = kdtree.KDTree(len(bv))
    for i, b in enumerate(bv):
        kb.insert(P0[b], i)
    kb.balance()
    step = np.array([np.median(step[[i for _c, i, _d in kb.find_range(P0[b], 0.02)]]) for b in bv])
    # 2. hacia adentro de la tela, y a desinflar
    T = np.where(cw, typical, 0.0)
    fixed = np.zeros(nw, bool)
    fixed[bv] = True
    T[bv] = np.where(cw[bv], step, 0.0)
    inside = (cw[E[:, 0]] & cw[E[:, 1]])
    Ei = E[inside]
    degi = np.maximum(np.bincount(Ei.ravel(), minlength=nw), 1)
    for _ in range(600):
        acc = np.zeros(nw)
        np.add.at(acc, Ei[:, 0], T[Ei[:, 1]])
        np.add.at(acc, Ei[:, 1], T[Ei[:, 0]])
        T = np.where(fixed | ~cw, T, acc / degi)
    T[odd] = 0.0
    H = -T                                          # cuánto se corre cada vértice a lo largo de su normal
    # 3. pasabajos en la franja de cada borde
    wgt = smoothstep(radius, 0.55 * radius, d)
    wgt[odd] = 0.0
    for _ in range(rounds):
        for k in (0.5, -0.53):
            Q = P0 + H[:, None] * N
            H += k * wgt * np.einsum("ij,ij->i", mean_nb(Q) - Q, N)
        H = np.clip(H, -limit, limit)
    P = P0 + H[:, None] * N
    Mi = np.linalg.inv(M[:3, :3])
    me.vertices.foreach_set("co", ((P[inv] - M[:3, 3]) @ Mi.T).ravel())
    vn = unit(normals(P) @ M[:3, :3])               # al espacio del objeto (giro y escala pareja)
    mix = np.clip(3.0 * wgt[inv], 0, 1)[:, None]
    nuevas = None
    try:
        cn = np.zeros(nl * 3, np.float32)
        me.corner_normals.foreach_get("vector", cn)
        old = np.zeros((nv, 3))
        old[lvi] = cn.reshape(-1, 3)
        nuevas = unit(old * (1 - mix) + vn[inv] * mix)
        me.normals_split_custom_set_from_vertices(nuevas.tolist())
    except Exception as e:      # (si esta versión de Blender no las deja poner así, quedan las de la malla)
        print("normales de la franja alisada:", e)
    me.update()
    res = int((np.abs(H[inv]) > 1e-4).sum()), float(np.abs(H).max()), typical
    if detalle:
        return res + ({"antes": W, "despues": P[inv], "normal": nuevas, "mezcla": mix[:, 0], "baja": -H[inv],
                       "tela": cw[inv], "borde": d[inv]},)
    return res


def pose_a(arm, arms=42.0, legs=7.0, fwd=0.0):
    """Tiny en pose A: los brazos abiertos `arms` grados y cada pierna `legs` grados, hacia los costados; con `fwd`,
    además cada brazo va esos grados hacia adelante (girando alrededor de la vertical, en el hombro). Es la pose
    en la que se dibujan y se calzan las prendas con mangas o con piernas (en reposo Tiny tiene los brazos pegados al
    cuerpo y Meshy le pega la manga al torso). Cada hueso gira alrededor del eje de adelante (Y) en su articulación;
    el hueso de media rotación del hombro (meshy_pesos.py) acompaña con la mitad. Deja el esqueleto en modo pose."""
    from mathutils import Matrix
    if arm.animation_data:
        arm.animation_data.action = None
    arm.data.pose_position = "POSE"
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()
    Mw = arm.matrix_world
    for side, sgn in (("Left", -1.0), ("Right", 1.0)):         # (el lado izquierdo de Tiny queda en +X)
        for name, deg, ahead in ((side + "HalfArm", arms / 2, fwd / 2), (side + "Arm", arms, fwd), (side + "UpLeg", legs, 0.0)):
            pb = arm.pose.bones.get(name)
            if pb is None:
                continue
            head = Mw @ pb.head
            R = (Matrix.Translation(head) @ Matrix.Rotation(math.radians(sgn * ahead), 4, "Z")
                 @ Matrix.Rotation(math.radians(sgn * deg), 4, "Y") @ Matrix.Translation(-head))
            pb.matrix = Mw.inverted() @ R @ Mw @ pb.matrix
            bpy.context.view_layer.update()


def to_rest(obj, arm):
    """Lleva al reposo una prenda que se calzó con el esqueleto posado (pose_a): cada vértice, por la inversa de la
    mezcla de sus huesos (sus pesos ya tienen que estar puestos). Después de esto el esqueleto puede volver al reposo
    y la prenda queda donde tiene que ir: al posarlo otra vez igual, vuelve a donde se calzó."""
    names = [g.name for g in obj.vertex_groups]
    Mw = np.array(arm.matrix_world)
    Mi = np.linalg.inv(Mw)
    mats = np.zeros((len(names), 4, 4))
    for j, n in enumerate(names):
        pb = arm.pose.bones.get(n)
        mats[j] = np.eye(4) if pb is None else Mw @ np.array(pb.matrix) @ np.linalg.inv(np.array(pb.bone.matrix_local)) @ Mi
    V = coords(obj)
    acc = np.zeros((len(V), 4, 4))
    tot = np.zeros(len(V))
    for v in obj.data.vertices:
        for e in v.groups:
            acc[v.index] += e.weight * mats[e.group]
            tot[v.index] += e.weight
    acc[tot < 1e-6] = np.eye(4)
    tot[tot < 1e-6] = 1.0
    acc /= tot[:, None, None]
    Vh = np.c_[V, np.ones(len(V))]
    R = np.einsum("nij,nj->ni", np.linalg.inv(acc), Vh)[:, :3]
    obj.data.vertices.foreach_set("co", R.ravel())
    obj.data.update()
    return float(np.linalg.norm(R - V, axis=1).max())


def load_body(texture=None, rest=True, smooth=True):
    """Tiny entera (cuerpo "char1", pelo, mechones y esqueleto con sus acciones) en una escena vacía. Con `texture`,
    la textura del cuerpo de ese look; con `smooth`, sin el relieve del top (y del short, si el look lleva medias); con
    `rest`, quieta en reposo."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps, sc.render.fps_base = FPS, 1.0
    bpy.ops.import_scene.gltf(filepath=str(BODY))
    arm = next(o for o in sc.objects if o.type == "ARMATURE")
    for o in list(sc.objects):
        if o.type == "MESH" and len(o.data.vertices) <= 100:
            bpy.data.objects.remove(o, do_unlink=True)
    body = sc.objects["char1"]
    if rest:
        arm.animation_data.action = None
        arm.data.pose_position = "REST"
    bpy.context.view_layer.update()
    if smooth:      # el top siempre pasa a piel; el short sigue siendo un short blanco salvo con las medias de la bailarina
        parts = ("top", "short") if texture == "bailarina" else ("top",)
        print(f"relieve de la tela pintada desinflado {parts} (vértices movidos, lo que más se movió y espesor típico en m):",
              smooth_steps(body, parts))
    if texture:
        set_texture(body, texture)
    bpy.context.view_layer.update()
    return sc, arm, body


def world_mesh(obj):
    """Vértices (en el mundo) y triángulos de un objeto tal como se ve (con sus modificadores)."""
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    V = np.array([ev.matrix_world @ v.co for v in me.vertices])
    T = np.array([t.vertices[:] for t in me.loop_triangles], np.int64)
    ev.to_mesh_clear()
    return V, T


def body_trees(body):
    """El cuerpo para buscar la piel más cercana: vértices, triángulos, triángulos sin los brazos, qué vértices son de
    los brazos, y los árboles del torso (sin brazos) y del cuerpo entero."""
    V, T = world_mesh(body)
    names = [g.name for g in body.vertex_groups]
    dom, best = np.full(len(V), -1), np.zeros(len(V))
    for v in body.data.vertices:
        for e in v.groups:
            if e.weight > best[v.index]:
                best[v.index], dom[v.index] = e.weight, e.group
    is_arm = np.isin(dom, [names.index(n) for n in ARMS if n in names])
    Tt = T[~is_arm[T].all(axis=1)]
    verts = [tuple(v) for v in V]
    torso = BVHTree.FromPolygons(verts, [tuple(int(i) for i in t) for t in Tt])
    full = BVHTree.FromPolygons(verts, [tuple(int(i) for i in t) for t in T])
    return V, T, Tt, is_arm, dom, torso, full


def nearest(bvh, P):
    """Para cada punto: el punto más cercano de la superficie, hacia dónde se sale de ella por ahí (un versor: del
    punto de la piel al de afuera; así el corrimiento es suave también en las aristas), la cara y la distancia con
    signo (+ afuera)."""
    loc, out, idx, sd = np.empty((len(P), 3)), np.empty((len(P), 3)), np.empty(len(P), np.int64), np.empty(len(P))
    for i, p in enumerate(P):
        l, n, f, d = bvh.find_nearest(Vector(p))
        v = Vector(p) - l
        s = 1.0 if v.dot(n) >= 0 else -1.0
        loc[i], idx[i], sd[i] = l, f, s * d
        out[i] = (v * s / d) if d > 1e-5 else n
    return loc, out, idx, sd


def render(sc, folder, shots=None, prefix="vista_", centre=(0.0, -0.06), tilt=0.0):
    """Vistas de control (cámara sin perspectiva que gira alrededor de Tiny, dos soles). shots: [(nombre, grados,
    (alto que abarca en m, altura a la que mira, ancho y alto en px))]; sin eso, cinco de cuerpo entero y tres de cerca.
    centre: el punto (x, y) alrededor del que gira la cámara; tilt: radianes desde arriba (más de 0) o desde abajo."""
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.62, 0.58, 0.68, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.45
    sc.world = world
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"
    try:
        sc.eevee.taa_render_samples = 64
    except Exception as e:
        print("muestras:", e)
    pivot = bpy.data.objects.new("pivot", None)
    sc.collection.objects.link(pivot)
    for rot, en in (((math.radians(50), 0, math.radians(-30)), 2.6), ((math.radians(60), 0, math.radians(140)), 0.8)):
        ld = bpy.data.lights.new("sol", "SUN")
        ld.energy = en
        ld.angle = math.radians(24)
        lo = bpy.data.objects.new("sol", ld)
        lo.rotation_euler = rot
        lo.parent = pivot
        sc.collection.objects.link(lo)
    camd = bpy.data.cameras.new("cam")
    camd.type = "ORTHO"
    camd.clip_end = 50
    cam = bpy.data.objects.new("cam", camd)
    cam.parent = pivot
    cam.location = (0, -10, 0)
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.collection.objects.link(cam)
    sc.camera = cam
    full, near = (1.75, 0.80, 620, 1085), (0.95, 0.98, 800, 950)
    shots = shots or [("frente", 0, full), ("tres", -35, full), ("perfil", -90, full), ("atras3", -140, full), ("espalda", 180, full),
                      ("cerca_frente", 0, near), ("cerca_tres", -40, near), ("cerca_atras", 150, near)]
    for name, ang, (scale, z, w, h) in shots:
        camd.ortho_scale = scale
        pivot.location = (centre[0], centre[1], z)
        pivot.rotation_euler = (-tilt, 0, math.radians(ang))
        sc.render.resolution_x, sc.render.resolution_y = w, h
        sc.render.filepath = str(Path(folder) / f"{prefix}{name}.png")
        bpy.ops.render.render(write_still=True)
    return pivot, cam


def coords(obj):
    me = obj.data
    V = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", V)
    return V.reshape(-1, 3)


def edges(obj):
    me = obj.data
    E = np.zeros(len(me.edges) * 2, np.int64)
    me.edges.foreach_get("vertices", E)
    return E.reshape(-1, 2)


def spread(a, E, rounds, keep=0.5):
    """Promedia un valor por vértice con el de sus vecinos, `rounds` veces."""
    deg = np.maximum(np.bincount(E.ravel(), minlength=len(a)), 1).astype(float)
    deg = deg.reshape((-1,) + (1,) * (a.ndim - 1))
    for _ in range(rounds):
        acc = np.zeros_like(a)
        np.add.at(acc, E[:, 0], a[E[:, 1]])
        np.add.at(acc, E[:, 1], a[E[:, 0]])
        a = keep * a + (1 - keep) * acc / deg
    return a


def weld(obj):
    """Suelda las costuras del UV (el UV queda en las caras): sin eso, al alivianar se abren."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    n = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(obj.data)
    out = n, len(bm.verts)
    bm.free()
    obj.data.update()
    return out


def lighten(obj, faces, side=2048):
    """Una prenda liviana: menos caras, sombreado suave, material opaco de dos lados y texturas más chicas."""
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    n = len(obj.data.polygons)
    if n > faces:
        mod = obj.modifiers.new("liviana", "DECIMATE")
        mod.ratio = faces / n
        bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.ops.object.shade_smooth()
    for m in obj.data.materials:
        m.use_backface_culling = False
        if hasattr(m, "blend_method"):
            m.blend_method = "OPAQUE"
        for node in m.node_tree.nodes:
            if node.type == "BSDF_PRINCIPLED":
                for l in list(node.inputs["Alpha"].links):
                    m.node_tree.links.remove(l)
                node.inputs["Alpha"].default_value = 1.0
            if node.type == "TEX_IMAGE" and node.image and max(node.image.size) > side:
                node.image.scale(side, side)
    return n, len(obj.data.polygons)


def push_out(obj, bvh, gap, passes=3, smooth=True):
    """Lo que quedó dentro del cuerpo (o a menos de `gap` de la piel; un número o uno por vértice) sale hasta la piel
    más `gap`; el corrimiento se suaviza con el de los vecinos para que no queden bultos."""
    me = obj.data
    V = coords(obj)
    gap = np.broadcast_to(np.asarray(gap, float), (len(V),))
    V0 = V.copy()
    E = edges(obj)
    moved = np.zeros(len(V), bool)
    for _ in range(passes):
        loc, out, _idx, sd = nearest(bvh, V)
        m = sd < gap
        V[m] = loc[m] + out[m] * gap[m, None]
        moved |= m
    if smooth:
        D_ = V - V0
        deg = np.maximum(np.bincount(E.ravel(), minlength=len(V)), 1).astype(float)
        for _ in range(4):          # el corrimiento, repartido a los vecinos (y lo corrido no vuelve a entrar)
            acc = np.zeros_like(D_)
            np.add.at(acc, E[:, 0], D_[E[:, 1]])
            np.add.at(acc, E[:, 1], D_[E[:, 0]])
            D_ = np.where(moved[:, None], D_, 0.5 * D_ + 0.5 * acc / deg[:, None])
        V = V0 + D_
        loc, out, _idx, sd = nearest(bvh, V)
        m = sd < gap
        V[m] = loc[m] + out[m] * gap[m, None]
    me.vertices.foreach_set("co", V.ravel())
    me.update()
    return int(moved.sum()), float(np.linalg.norm(V - V0, axis=1).max())


def import_piece(sc, path, name):
    """Trae un .glb de Meshy a la escena como un solo objeto de malla, con sus transformaciones aplicadas."""
    before = set(sc.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in sc.objects if o not in before and o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in new:
        o.select_set(True)
    bpy.context.view_layer.objects.active = new[0]
    if len(new) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = obj.data.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in list(sc.objects):
        if o not in before and o is not obj:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    return obj


def latest_glb(folder, stems=("prenda",)):
    """El último .glb que dio Meshy en una carpeta: prenda.glb, prenda_2.glb... (el primer nombre de `stems` que haya)."""
    def number(p, stem):
        tail = p.stem[len(stem):]
        return 1 if not tail else int(tail[1:]) if tail[1:].isdigit() else 0

    for stem in stems:
        found = [p for p in Path(folder).glob(stem + "*.glb") if number(p, stem)]
        if found:
            return max(found, key=lambda p: number(p, stem))
    raise SystemExit(f"no hay prenda en {folder}")


def taper_legs(body, specs):
    """Afina cada pierna dentro de una zapatilla baja: el talón de Tiny es más ancho que la zapatilla y asomaba por el
    costado del contrafuerte. Lo que se adapta es el pie, que no se ve, y no el diseño: de "desde" (apenas debajo del
    borde del cuello) a "hasta" (el corte), cada vértice de esa pierna se acerca al eje del tobillo ("eje": x, y)
    hasta "cuanto" (parte del radio). specs: {"Left": {...}, "Right": {...}}. Devuelve cuántos vértices movió."""
    names = [g.name for g in body.vertex_groups]
    M = body.matrix_world
    Mi = M.inverted()
    n = 0
    for v in body.data.vertices:
        best = max(v.groups, key=lambda e: e.weight, default=None)
        if best is None:
            continue
        nm = names[best.group]
        for side, sp in specs.items():
            if nm in (side + "Leg", side + "Foot", side + "ToeBase"):
                q = M @ v.co
                k = sp["cuanto"] * float(smoothstep(sp["desde"], sp["hasta"], q.z))
                if k > 0:
                    q.x = sp["eje"][0] + (q.x - sp["eje"][0]) * (1 - k)
                    q.y = sp["eje"][1] + (q.y - sp["eje"][1]) * (1 - k)
                    v.co = Mi @ q
                    n += 1
    body.data.update()
    return n


def hide_below(body, cuts, fronts=None):
    """Saca del cuerpo lo que queda dentro del calzado: las caras de cada pierna (hueso dominante Leg, Foot o ToeBase
    de ese lado) que en reposo quedan enteras debajo de su corte. cuts: {"Left": z, "Right": z} (m). Con `fronts`
    (zapatillas bajas: {"Left": {"hacia": [x, y, 0], "desde": m, "alto": z}, ...}) también lo que queda delante del
    tobillo (más allá de "desde" a lo largo de "hacia") y debajo de "alto": el empeine y los dedos. Devuelve cuántas."""
    import bmesh
    names = [g.name for g in body.vertex_groups]
    M = body.matrix_world
    low = set()
    for v in body.data.vertices:
        best = max(v.groups, key=lambda e: e.weight, default=None)
        if best is None:
            continue
        n = names[best.group]
        for side, zc in cuts.items():
            if n in (side + "Leg", side + "Foot", side + "ToeBase"):
                q = M @ v.co
                fr = (fronts or {}).get(side)
                if q.z < zc or (fr and q.z < fr["alto"] and q.x * fr["hacia"][0] + q.y * fr["hacia"][1] > fr["desde"]):
                    low.add(v.index)
    bm = bmesh.new()
    bm.from_mesh(body.data)
    kill = [f for f in bm.faces if all(v.index in low for v in f.verts)]
    n = len(kill)
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(body.data)
    bm.free()
    body.data.update()
    return n
