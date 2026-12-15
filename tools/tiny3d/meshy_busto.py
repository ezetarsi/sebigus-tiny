"""Meshy 3 con mechones para el Maquillaje del juego.

Busto quieto (pose A), alineado con la vista de frente de la ficha: los ojos de Meshy caen donde están los de la
ficha (build_assets.MAKEUP_EYES), y la malla queda en px de esa vista (la escala va en el nodo, como el calco). Así
el juego usa las mismas cuentas que con el calco (px de la ficha para pintar, cámara, pinceles, tocar).
Además guarda la vista de frente de Meshy (colores de la textura, sin luz) y la máscara del pelo, del tamaño de la
ficha (1105×1384), para medir ahí las zonas de maquillaje, los ojos y la boca (build_assets.py).

El cuerpo lleva en el color de los vértices qué es cada punto (R = pelo, G = remera): el juego lo usa para que el
maquillaje de la cara no caiga sobre el pelo de atrás (girada, la boca se veía repetida en el pelo de la nuca), para
que la tiza tiña todo el pelo (también el que de frente queda tapado) y para el brillo de cada material. En B va
cuánta luz le llega a cada punto (1 = toda; menos debajo del mentón, entre los mechones, detrás de las orejas): la
textura de Meshy viene plana, sin las sombras suaves que tiene la ficha, y con esto el juego se las devuelve. En A,
cuánto mira de frente la superficie de verdad (las normales de la cara van suavizadas, solo para la luz). Y va una
malla liviana aparte, "toque-colonly": Godot la importa como la forma para saber dónde se toca a Tiny (así no la
arma el juego al entrar, que tardaba).

El cuerpo sale de la malla original de Meshy (tiny_meshy3.glb, 930 mil triángulos), no de la de 150 mil con
esqueleto: esa ya se había achicado con las costuras de la textura sin soldar (cada isla de la textura es un pedazo
suelto de malla), y cada pedazo se había corrido por su lado: quedaban 43 mil bordes abiertos, grietas finitas por
toda Tiny ("rajaduras", dijo Ezequiel). Acá primero se sueldan las costuras y después se achica una sola vez. Los
mechones sí salen de la versión con esqueleto (se hicieron sobre ella); cada malla se alinea por sus propios ojos.

Meshy 4: antes de achicar, el relieve de los labios se corre para que quede debajo del labial pintado (en el modelo
de Meshy la boca modelada está más arriba que la pintada): meshy_pesos.fit_mouth, que deja la vista de frente igual.

Entrada: art_source/tiny3d/meshy/tiny_meshy3.glb (el cuerpo) y tiny_meshy3_mechones.glb (los mechones: meshy_pelo.py
y después meshy_mechones.py con MM_SRC=tiny_meshy3_pelo.glb). Salida: assets/models/tiny_meshy/tiny_busto.glb y tiny_busto.json;
art_source/tiny3d/meshy/busto/frente.png y pelo.png.
  tools\\run_limited.ps1 <blender> -b -t 4 --factory-startup --python tools\\tiny3d\\meshy_busto.py
"""
import colorsys
import json
import math
import os
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[2]
_ART = ROOT / "art_source" / "tiny3d"
# Qué modelo se arma (variable de entorno TINY_MODELO):
#   3 = Meshy 3, en pose A. Busto hasta la fila 1650; las piernas van aparte (meshy_piernas.py).
#   4 = Meshy 4, el que hizo Ezequiel en la página de Meshy (13/11/2026): de pie con los brazos al costado, sin
#       esqueleto. Las manos caen justo donde iría el corte del busto, así que va el cuerpo entero en una sola malla
#       (el .json dice la fila de los pies, "pie"). Los mechones, cuando estén (si falta el archivo, sale sin ellos).
MODELO = os.environ.get("TINY_MODELO", "3")
PERFILES = {
    "3": {"nombre": "meshy3", "mechones": _ART / "meshy" / "tiny_meshy3_mechones.glb",
          "cuerpo": _ART / "meshy" / "tiny_meshy3.glb", "vistas": _ART / "meshy" / "busto",
          "juego": ROOT / "assets" / "models" / "tiny_meshy", "corte": 1650, "triangulos": 90000, "toque": 12000,
          "ojos_vistos": ((416.66, 299.92), (564.89, 298.57)), "ajuste": (0.9896, 0.97, 0.2),
          "cejas": ((414, 237, 50, 19), (548, 237, 42, 19)), "eje_giro": 140},
    # (Meshy 4: "original" es el modelo como vino; "cuerpo", con los rasgos de la cara corregidos por
    # tools/rasgos.py + meshy_cara.py, que es de donde sale todo lo demás. Con TINY_CRUDO=1 se arma desde el original,
    # en carpetas aparte, para rehacer la vista de frente "cruda" que usa rasgos.py.)
    "4": {"nombre": "meshy4", "mechones": _ART / "meshy4" / "tiny_meshy4_mechones.glb",
          "original": _ART / "meshy4" / "tiny_meshy4.glb",
          "cuerpo": _ART / "meshy4" / "tiny_meshy4_cara.glb", "vistas": _ART / "meshy4" / "busto",
          "juego": ROOT / "assets" / "models" / "tiny_meshy4", "corte": None, "triangulos": 140000, "toque": 16000,
          "ojos_vistos": ((414.99, 298.01), (562.07, 297.88)), "ajuste": (1.0, 0.0, 0.0), "cejas": (), "eje_giro": 165,
          "cuidar": (336, 196, 644, 446),
          # las cejas del modelo COMO VINO (con TINY_CRUDO=1): por color salen como pelo, y la máscara del pelo que
          # usan rasgos.py y meshy_cara.py las contaba como pelo (ahí no se corregía nada: quedaba un resto de la
          # ceja vieja). Con la cara corregida las cejas ya no tienen color de pelo ("cejas" va vacío).
          "cejas_crudo": ((410, 222, 76, 28), (553, 222, 56, 28)),
          # el relieve de los labios, debajo del labial: en el modelo de Meshy la boca modelada está más arriba que
          # la pintada (meshy_pesos.fit_mouth la corre; de frente se ve igual). MB_SIN_BOCA=1 lo saltea.
          "boca": True,
          # el fondo de la textura se rellena acá, con la malla original (sin las rayitas claras de las costuras:
          # ver fill_background). MB_SIN_ORILLAS=1 lo saltea.
          "orillas": True,
          # su textura tiene las hebras del pelo más finas: con los valores de Meshy 3 el pelo salía granulado
          "ajustes": {"pelo_detalle": 0.25, "pelo_relieve": 0.002, "pelo_lod": 3.0}},
}
PERFIL = PERFILES[MODELO]
PERFIL.setdefault("original", PERFIL["cuerpo"])
CRUDO = os.environ.get("TINY_CRUDO") == "1" or not PERFIL["cuerpo"].exists()
SRC = PERFIL["mechones"]
SRC_BODY = PERFIL["original"] if CRUDO else PERFIL["cuerpo"]   # el cuerpo: la malla entera, sin achicar
OUT = PERFIL["vistas"].with_name(PERFIL["vistas"].name + "_crudo") if CRUDO and PERFIL["original"] != PERFIL["cuerpo"] else PERFIL["vistas"]
GAME = PERFIL["juego"].with_name(PERFIL["juego"].name + "_crudo") if OUT != PERFIL["vistas"] else PERFIL["juego"]
# El marco del modelo como vino (dónde están los ojos y la escala; lo guarda meshy_cara.py): con los rasgos
# corregidos el iris es otro dibujo, y medido de nuevo el marco se correría una fracción de px.
MARCO = PERFIL["original"].parent / "marco.json"
W, H = 1105, 1384                  # vista de frente de la ficha (px)
EYES = ((415.0, 300.0), (565.0, 300.0))   # centro de cada ojo en la ficha (px; el primero es el derecho de Tiny)
EJE = (EYES[0][0] + EYES[1][0]) / 2
PX = 0.0006                        # metros por px en el juego (como el calco: la cámara y los pinceles quedan igual)
CUT = PERFIL["corte"] or 100000    # más abajo de esta fila no va nada (Meshy 3: las piernas van aparte)
BODY_TRIS = PERFIL["triangulos"]   # triángulos del cuerpo (para el celular)
WELD = 0.003                       # px: los vértices de las costuras de la textura vienen repetidos en el mismo lugar
# Dónde se ve el centro de lo azul de cada ojo en la vista de frente (frente.png) con la que se midieron a mano las
# líneas de los ojos y de la boca (build_assets.MESHY_FACE). Al final se mide de nuevo y avisa si se corrió: si cambia
# la malla de origen, retocar FRAME_FIX = (escala, px a la derecha, px hacia arriba) hasta que coincida.
EYES_SEEN = PERFIL["ojos_vistos"]  # (None: todavía no se midió nada con este modelo; solo informa dónde quedaron)
FRAME_FIX = PERFIL["ajuste"]
TOUCH_TRIS = PERFIL["toque"]       # triángulos de la forma para tocar (alcanza: es para saber dónde cae el dedo)
BROWS = PERFIL["cejas"]            # las cejas en la vista de frente (por color salen como pelo): (x, y, radio x, radio y)
if CRUDO and PERFIL.get("cejas_crudo"):
    BROWS = PERFIL["cejas_crudo"]
BROW_DEPTH = 90                    # ...solo adelante (px detrás de los ojos): atrás, a esa altura, hay pelo de verdad
BROW_DARK = 0.74                   # ...y solo lo oscuro: la punta de la ceja izquierda queda bajo un mechón (más claro)
NAPE = 430                         # fila de la nuca: más abajo, el pelo en sombra se completa por los vecinos
TOP_ROW = 520                      # de acá para abajo, lo blanco es la remera (arriba son los ojos y los dientes)
SPECK = 80                         # caras: un grupo suelto más chico es una manchita, no un material
AO_RAYS = 40                       # rayos por vértice para medir cuánta luz le llega
AO_DIST = 150.0                    # px: lo que tapa desde más lejos no cuenta
AO_SMOOTH_HAIR = 2                 # pasadas de suavizado entre vecinos en el pelo...
AO_SMOOTH_SKIN = 14                # ...y en la piel y la remera
FACE_ROWS = (490, 580)             # filas: la cara (se suavizan sus normales) y hasta dónde se va apagando
FACE_SMOOTH = 18                   # pasadas de suavizado de las normales de la cara


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


def mesh_arrays(me):
    nv = len(me.vertices)
    V = np.zeros(nv * 3)
    me.vertices.foreach_get("co", V)
    nf = len(me.polygons)
    start = np.zeros(nf, np.int64)
    me.polygons.foreach_get("loop_start", start)
    tot = np.zeros(nf, np.int64)
    me.polygons.foreach_get("loop_total", tot)
    lvi = np.zeros(len(me.loops), np.int64)
    me.loops.foreach_get("vertex_index", lvi)
    return V.reshape(-1, 3), start, tot, lvi


def tex_pixels(img):
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    return px.reshape(h, w, 4)


def face_colors(me, img):
    """Color de la textura en el centro (UV) de cada cara."""
    tex = tex_pixels(img)
    th, tw = tex.shape[:2]
    luv = np.zeros(len(me.loops) * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", luv)
    luv = luv.reshape(-1, 2)
    _, start, tot, _ = mesh_arrays(me)
    fuv = np.add.reduceat(luv, start) / tot[:, None]
    xi = np.clip((fuv[:, 0] % 1) * tw, 0, tw - 1).astype(int)
    yi = np.clip((fuv[:, 1] % 1) * th, 0, th - 1).astype(int)
    return tex[yi, xi, :3]


def base_image(mat):
    """La textura de color del material (Meshy 4 trae además la de relieve y la de brillo)."""
    for n in mat.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED" and n.inputs["Base Color"].links:
            src = n.inputs["Base Color"].links[0].from_node
            if src.type == "TEX_IMAGE" and src.image:
                return src.image
    return next(n.image for n in mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.image)


def only_base_color(mat):
    """Deja el material solo con la textura de color. Las de relieve y de brillo de Meshy no se usan en el juego
    (la luz la pone el shader): con ellas el .glb pesaría el doble y Godot las importaría."""
    nt = mat.node_tree
    keep = base_image(mat)
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED":
            for sock in n.inputs:
                if sock.name != "Base Color":
                    for link in list(sock.links):
                        nt.links.remove(link)
    for n in list(nt.nodes):
        if n.type == "TEX_IMAGE" and n.image != keep or n.type in ("NORMAL_MAP", "SEPARATE_COLOR", "SEPRGB"):
            nt.nodes.remove(n)


def baked(obj):
    """Copia de la malla tal como se ve (con el esqueleto en reposo), en coordenadas del mundo."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    me.transform(obj.matrix_world)
    return me


def keep_faces(me, keep):
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep[f.index]], context="FACES")
    bm.to_mesh(me)
    bm.free()


def weld(me, dist):
    """Une los vértices repetidos de las costuras de la textura (cada isla venía suelta): si no, al achicar la malla
    los bordes de cada isla se corren por su lado y quedan grietas finitas por donde se ve lo de atrás."""
    bm = bmesh.new()
    bm.from_mesh(me)
    n = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    left = len(bm.verts)
    bm.to_mesh(me)
    bm.free()
    return n - left


def smooth_normals(me):
    """Normales parejas, calculadas de nuevo con la forma. Las de Meshy venían por isla de textura (a cada lado de
    una costura apuntaban un poco distinto) y con marcas de borde duro: con la luz de la ficha, que tiene mucha
    diferencia entre la sombra y la luz, en la cara se veían manchas con borde."""
    removed = []
    for name in ("custom_normal", "sharp_edge", "sharp_face"):
        if name in me.attributes:
            me.attributes.remove(me.attributes[name])
            removed.append(name)
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.update()
    return removed


def soften_face_normals(me, skin_v):
    """En la cara, la luz se calcula con normales suavizadas (el promedio con las de alrededor, muchas veces): la
    cara de Meshy tiene relieves chicos (alrededor de la boca, al lado de la nariz, el mentón) que con la luz de la
    ficha salían como manchas con borde; la ficha tiene la cara lisa, con la luz que cae suave del centro a los
    costados. skin_v: los vértices de piel. Arriba de FACE_ROWS[0] se suaviza del todo; hasta FACE_ROWS[1], cada
    vez menos (el cuello y los hombros quedan como son)."""
    V, start, tot, lvi = mesh_arrays(me)
    tri = lvi.reshape(-1, 3)
    nv = len(V)
    N = np.zeros(nv * 3)
    me.vertices.foreach_get("normal", N)
    N = unit(N.reshape(-1, 3))
    row = H - V[:, 2]
    w = np.clip((FACE_ROWS[1] - row) / (FACE_ROWS[1] - FACE_ROWS[0]), 0.0, 1.0) * skin_v
    e = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])
    e = e[skin_v[e[:, 0]] & skin_v[e[:, 1]]]          # solo entre piel y piel (que no se mezcle con el pelo)
    S = N.copy()
    for _ in range(FACE_SMOOTH):
        acc = np.zeros((nv, 3))
        np.add.at(acc, e[:, 0], S[e[:, 1]])
        np.add.at(acc, e[:, 1], S[e[:, 0]])
        S = unit(0.4 * S + 0.6 * unit(acc + 1e-9 * S))
    out = unit(N * (1.0 - w[:, None]) + S * w[:, None])
    me.normals_split_custom_set_from_vertices([tuple(n) for n in out])
    print(f"cara: normales suavizadas en {int((w > 0).sum())} vértices")


def triangulate(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(me)
    bm.free()


def vertex_flags(me, img):
    """Qué es cada cara y cada vértice del cuerpo (malla en px de la ficha, en triángulos).
    Devuelve las caras de pelo y los colores de los vértices (R = pelo, G = remera), de 0 a 1: en el borde entre dos
    materiales el vértice vale la parte de sus caras que es de ese material (así el corte queda en el borde).
    Pelo: por color (rubio), sin las cejas, y completando lo que la textura dejó en sombra, como meshy_pelo.py."""
    V, start, tot, lvi = mesh_arrays(me)
    assert tot.max() == 3
    tri = lvi.reshape(-1, 3)
    nv = len(V)
    cen = V[tri].mean(1)
    fx, fy = EJE + cen[:, 0], H - cen[:, 2]
    hsv = np.array([colorsys.rgb_to_hsv(*c) for c in face_colors(me, img)])
    hue = hsv[:, 0] * 360
    hair = (hue > 22) & (hue < 50) & (hsv[:, 1] > 0.2) & (hsv[:, 2] > 0.25)
    brow = np.zeros(len(tri), bool)
    for cx, cy, rx, ry in BROWS:
        brow |= ((fx - cx) / rx) ** 2 + ((fy - cy) / ry) ** 2 <= 1
    in_brow = brow & hair
    if in_brow.any():
        hist, edges = np.histogram(cen[in_brow, 1], bins=np.arange(-140, 481, 40))
        print(f"cejas: {int(in_brow.sum())} caras rubias en sus óvalos; por hondo (de a 40 px desde -140):", list(hist))
    brow &= (cen[:, 1] < BROW_DEPTH) & (hsv[:, 2] < BROW_DARK)
    n0 = int(hair.sum())
    hair &= ~brow
    # el mismo valor en los vértices repetidos de las costuras
    _, gid = np.unique(np.round(V * 20).astype(np.int64), axis=0, return_inverse=True)
    gid = gid.ravel()
    ng = gid.max() + 1
    low = fy > NAPE
    for _ in range(2):   # debajo de la nuca, caras con 2 o 3 vértices de pelo también son pelo (sombras de la textura)
        hp = np.zeros(ng, bool)
        hp[gid[tri[hair].ravel()]] = True
        hair = hair | ((hp[gid[tri]].sum(1) >= 2) & low & ~brow)
    n1 = int(hair.sum())
    hp = np.zeros(ng, bool)
    hp[gid[tri[hair].ravel()]] = True
    hair_v = hp[gid]
    # islas dentro del pelo: un vértice que no es pelo pero cuyos 20 vecinos más cercanos son casi todos pelo, es pelo
    kd = KDTree(nv)
    for i in range(nv):
        kd.insert(V[i], i)
    kd.balance()
    added = 0
    for _ in range(2):
        cand = np.nonzero(~hair_v & (H - V[:, 2] > NAPE + 10))[0]
        if not len(cand):
            break
        frac = np.array([np.mean([hair_v[j] for _c, j, _d in kd.find_n(V[i], 20)]) for i in cand])
        new = cand[frac >= 0.85]
        hp[gid[new]] = True
        hair_v = hp[gid]
        added += len(new)
    hair = hair | (hair_v[tri].all(1) & ~brow)

    def group_size(mask):
        """Tamaño del grupo de cada cara: caras del mismo material unidas por algún vértice."""
        idx = np.nonzero(mask)[0]
        parent = {int(f): int(f) for f in idx}

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        first = {}
        for f in idx:
            f = int(f)
            for g in gid[tri[f]]:
                g = int(g)
                if g in first:
                    ra, rb = find(f), find(first[g])
                    if ra != rb:
                        parent[ra] = rb
                else:
                    first[g] = f
        roots = np.array([find(int(f)) for f in idx])
        _, inv, counts = np.unique(roots, return_inverse=True, return_counts=True)
        size = np.zeros(len(mask), np.int64)
        size[idx] = counts[inv.ravel()]
        return size

    # manchitas: pedacitos sueltos "de pelo" en la cara (pestañas, sombras doradas) no son pelo, y pedacitos sueltos
    # que no salieron como pelo en medio del pelo (brillos casi blancos) sí
    specks = hair & (group_size(hair) < SPECK)
    hair &= ~specks
    holes = ~hair & ~brow & (group_size(~hair) < SPECK)
    hair |= holes
    top = (hsv[:, 1] < 0.17) & (hsv[:, 2] > 0.5) & (fy > TOP_ROW) & ~hair
    print(f"pelo: {n0} caras por color, {n1 - n0} por huequitos, {added} vértices de islas, {int(specks.sum())} de"
          f" manchitas afuera y {int(holes.sum())} adentro -> {int(hair.sum())} caras de {len(tri)};"
          f" remera: {int(top.sum())} caras")

    def share(faces):
        """Por vértice (igual en los repetidos): qué parte de sus caras es de ese material."""
        tot_g = np.zeros(ng)
        yes_g = np.zeros(ng)
        np.add.at(tot_g, gid[tri].ravel(), 1.0)
        np.add.at(yes_g, gid[tri[faces]].ravel(), 1.0)
        return (yes_g / np.maximum(tot_g, 1.0))[gid]

    col = np.zeros((nv, 4), np.float32)
    col[:, 0] = share(hair)
    col[:, 1] = share(top)
    col[:, 3] = 1.0
    return hair, col


def occlusion(me, hair_v):
    """Cuánta luz le llega a cada vértice (1 = toda, 0 = nada): rayos repartidos en la media esfera de su normal
    (más hacia la normal, como la luz de un cielo parejo), hasta AO_DIST px; lo que tapa de cerca cuenta más. Después
    se suaviza entre vecinos: poco en el pelo (que se marquen los mechones) y mucho en la piel y la remera, que
    tienen triángulos grandes (sin suavizar, en la cara se veían manchas con forma de triángulo)."""
    V, start, tot, lvi = mesh_arrays(me)
    tri = lvi.reshape(-1, 3)
    nv = len(V)
    N = np.zeros(nv * 3)
    me.vertices.foreach_get("normal", N)
    N = unit(N.reshape(-1, 3))
    bvh = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(int(i) for i in t) for t in tri])
    rng = np.random.default_rng(7)
    u, v = rng.random(AO_RAYS), rng.random(AO_RAYS)
    r, phi = np.sqrt(u), 2 * np.pi * v
    local = np.stack([r * np.cos(phi), r * np.sin(phi), np.sqrt(1 - u)], 1)   # media esfera, más hacia arriba
    ref = np.where(np.abs(N[:, 2:3]) < 0.9, np.array([[0.0, 0.0, 1.0]]), np.array([[1.0, 0.0, 0.0]]))
    T = unit(np.cross(ref, N))
    B = np.cross(N, T)
    out = np.ones(nv)
    for i in range(nv):
        o = V[i] + N[i] * 0.8
        dirs = local[:, 0:1] * T[i] + local[:, 1:2] * B[i] + local[:, 2:3] * N[i]
        shade = 0.0
        for d in dirs:
            loc, _n, _f, dist = bvh.ray_cast(o, d, AO_DIST)
            if loc is not None:
                shade += 1.0 - dist / AO_DIST
        out[i] = 1.0 - shade / AO_RAYS
    e = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])
    for k in range(AO_SMOOTH_SKIN):
        acc = np.zeros(nv)
        cnt = np.zeros(nv)
        np.add.at(acc, e[:, 0], out[e[:, 1]])
        np.add.at(acc, e[:, 1], out[e[:, 0]])
        np.add.at(cnt, e[:, 0], 1.0)
        np.add.at(cnt, e[:, 1], 1.0)
        smooth = 0.5 * out + 0.5 * acc / np.maximum(cnt, 1.0)
        out = np.where(hair_v & (k >= AO_SMOOTH_HAIR), out, smooth)
    print(f"luz que llega a cada vértice: media {out.mean():.2f}, de {out.min():.2f} a {out.max():.2f};"
          f" por debajo de 0,6: {100 * (out < 0.6).mean():.0f} %")
    return out


def depth_report(me):
    """Hondo (px detrás de los ojos) de cada superficie que cruza una recta de frente, en algunos puntos de la cara."""
    V, start, tot, lvi = mesh_arrays(me)
    bvh = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(t) for t in lvi.reshape(-1, 3)])
    for name, (px, py) in (("labios", (492, 415)), ("mejilla", (368, 346)), ("mejilla afuera", (330, 346)),
                           ("punta del ojo", (374, 296)), ("mentón", (490, 480)), ("cuello", (490, 560)),
                           ("al lado del cuello", (400, 560)), ("hombro", (300, 640))):
        hits, y = [], -3000.0
        for _ in range(8):
            loc, _n, _i, _d = bvh.ray_cast((px - EJE, y, H - py), (0, 1, 0))
            if loc is None:
                break
            hits.append(round(loc[1]))
            y = loc[1] + 0.5
        print(f"  hondo en {name} ({px}, {py}): {hits}")


def emit_material(name, image=None, color=None, cards=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    if image is not None:
        ti = nt.nodes.new("ShaderNodeTexImage")
        ti.image = image
        col = ti.outputs["Color"]
        if cards:
            vc = nt.nodes.new("ShaderNodeVertexColor")
            vc.layer_name = "Col"
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            sock = {s.identifier: s for s in mix.inputs}
            sock["Factor_Float"].default_value = 1.0
            nt.links.new(vc.outputs["Color"], sock["A_Color"])
            nt.links.new(col, sock["B_Color"])
            col = next(s for s in mix.outputs if s.identifier == "Result_Color")
        nt.links.new(col, em.inputs["Color"])
    else:
        em.inputs["Color"].default_value = (*color, 1.0)
    shader = em.outputs["Emission"]
    if cards and image is not None:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        alpha = next(n for n in nt.nodes if n.type == "TEX_IMAGE").outputs["Alpha"]
        nt.links.new(alpha, mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(shader, mx.inputs[2])
        shader = mx.outputs[0]
        if hasattr(mat, "surface_render_method"):
            mat.surface_render_method = "BLENDED"
    nt.links.new(shader, out.inputs["Surface"])
    return mat


def eye_frame(me, img, label):
    """Dónde están los ojos de un cuerpo de Meshy (lo azul del iris, adelante en la cabeza) y la escala para llevarlo
    a los px de la ficha: (x del medio, y, z de los ojos, px por metro)."""
    V, start, tot, lvi = mesh_arrays(me)
    cen = np.add.reduceat(V[lvi], start) / tot[:, None]
    fn = np.zeros(len(me.polygons) * 3)
    me.polygons.foreach_get("normal", fn)
    fn = unit(fn.reshape(-1, 3))
    area = np.zeros(len(me.polygons))
    me.polygons.foreach_get("area", area)
    fcol = face_colors(me, img)
    mx, mn = fcol.max(1), fcol.min(1)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    # tono (0-360) solo de lo que puede ser iris: azul = el canal más alto es el azul
    hue = np.where(mx == fcol[:, 2], 240 + 60 * (fcol[:, 0] - fcol[:, 1]) / np.maximum(mx - mn, 1e-6),
                   np.where(mx == fcol[:, 1], 120 + 60 * (fcol[:, 2] - fcol[:, 0]) / np.maximum(mx - mn, 1e-6), 0.0))
    top = V[:, 2].max()
    iris = (hue > 170) & (hue < 235) & (sat > 0.25) & (mx > 0.2) & (cen[:, 2] > top - 0.3) & (fn[:, 1] < -0.3)
    eyes = []
    for side in (-1, 1):   # primero el derecho de Tiny (-X)
        m = iris & (np.sign(cen[:, 0]) == side)
        eyes.append((cen[m] * area[m, None]).sum(0) / area[m].sum())
    eyes = np.array(eyes)
    s = (EYES[1][0] - EYES[0][0]) / (eyes[1, 0] - eyes[0, 0])   # px por metro de Meshy
    print(f"{label}: ojos en {np.round(eyes, 4).tolist()}, escala {s:.1f} px por metro, inclinación"
          f" {math.degrees(math.atan2(eyes[1, 2] - eyes[0, 2], eyes[1, 0] - eyes[0, 0])):.2f}°")
    return eyes[:, 0].mean(), eyes[:, 1].mean(), eyes[:, 2].mean(), s


def to_px(P, frame):
    """Mundo de Meshy (m) -> malla del juego en px de la ficha (Blender: x derecha, y atrás, z arriba; en el glTF
    queda x, z arriba = alto - fila, y adelante)."""
    xm, ye, ze, s = frame
    out = np.empty_like(P)
    out[:, 0] = (P[:, 0] - xm) * s
    out[:, 1] = (P[:, 1] - ye) * s
    out[:, 2] = (H - EYES[0][1]) + (P[:, 2] - ze) * s
    return out


def fill_background(obj, reach: int = 48) -> int:
    """Rellena el fondo de la textura de color: cada texel que no usa ningún triángulo de la malla ORIGINAL (su
    centro no cae en ninguno) toma el color de los usados que tiene al lado, hasta `reach` texels. El atlas de Meshy
    deja entre isla e isla un fondo blanco casi sin margen, y los texels pegados a cada isla vienen medio blancos:
    al dibujar, la textura se mezcla con ellos y cada costura se veía como una rayita clara (en la mejilla junto a
    la nariz, en la frente, en la mandíbula). build_assets.meshy_albedo rellena después, pero con la malla ya
    achicada y contando como de la isla un texel y medio de más: esos medio blancos quedaban y se propagaban.
    Devuelve cuántos texels rellenó."""
    import meshy_pesos
    img = base_image(obj.active_material)
    w, h = img.size
    own = meshy_pesos.uv_coverage(obj.data, w, h)
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)
    done, total = own.copy(), 0
    for _ in range(reach):
        ey, ex = np.nonzero(meshy_pesos.grow(done, 1) & ~done)
        if not len(ey):
            break
        acc, cnt = np.zeros((len(ey), 3), np.float32), np.zeros(len(ey), np.float32)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                yy, xx = np.clip(ey + dy, 0, h - 1), np.clip(ex + dx, 0, w - 1)
                ok = done[yy, xx]
                acc[ok] += a[yy[ok], xx[ok], :3]
                cnt[ok] += 1
        a[ey, ex, :3] = acc / np.maximum(cnt, 1.0)[:, None]
        done[ey, ex] = True
        total += len(ey)
    img.pixels.foreach_set(a.ravel())
    return total


def open_edges(me):
    """Cuántas aristas tienen una sola cara (bordes abiertos), sin contar el corte de abajo."""
    bm = bmesh.new()
    bm.from_mesh(me)
    n = sum(1 for e in bm.edges if len(e.link_faces) == 1
            and H - (e.verts[0].co.z + e.verts[1].co.z) / 2 < CUT - 12)
    bm.free()
    return n


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 30
    # Los mechones (y el cuerpo con esqueleto sobre el que se hicieron, para saber dónde quedan)
    cards_me, rig_frame = None, None
    if SRC.exists():
        bpy.ops.import_scene.gltf(filepath=str(SRC))
        for o in list(sc.objects):
            if o.type == "MESH" and len(o.data.vertices) < 100:
                bpy.data.objects.remove(o, do_unlink=True)
        arm = next((o for o in sc.objects if o.type == "ARMATURE"), None)
        if arm is not None:
            arm.data.pose_position = "REST"
            bpy.context.view_layer.update()
        cards_me = baked(sc.objects["mechones"])
        rig_body = max((o for o in sc.objects if o.type == "MESH" and o.name != "mechones"),
                       key=lambda o: len(o.data.vertices), default=None)
        if rig_body is not None:   # (si vienen solos, están en el lugar del cuerpo original: usan su marco)
            rig_frame = eye_frame(baked(rig_body), base_image(rig_body.active_material), "cuerpo de los mechones")
        for o in list(sc.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    else:
        print("todavía no hay mechones para este modelo:", SRC.name)
    # El cuerpo: la malla original de Meshy, entera
    bpy.ops.import_scene.gltf(filepath=str(SRC_BODY))
    src_body = max((o for o in sc.objects if o.type == "MESH"), key=lambda o: len(o.data.vertices))
    src_body.data.name = "malla_de_origen"   # (que no le quite el nombre "tiny_cuerpo" a la malla que se exporta)
    if PERFIL.get("boca") and not CRUDO and not os.environ.get("MB_SIN_BOCA"):
        # La boca: el relieve, debajo del dibujo de los labios (antes de achicar; mueve la malla en alto y vuelve a
        # tomar el color de frente: la vista de frente queda igual). El modelo viene en las unidades de Meshy y
        # fit_mouth mide en metros del modelo con esqueleto: se le pasa la escala. bleed: también repinta la orilla
        # de las islas de la textura (si no, donde una costura cruza los labios queda una rayita clara).
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import meshy_pesos
        zs = np.array([(src_body.matrix_world @ v.co).z for v in src_body.data.vertices])
        print("boca:", meshy_pesos.fit_mouth(src_body, scale=float(np.ptp(zs)) / meshy_pesos.MOUTH_HEIGHT, bleed=6))
        src_body.data.update_tag()
        bpy.context.view_layer.update()
    if PERFIL.get("orillas") and not CRUDO and not os.environ.get("MB_SIN_ORILLAS"):
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        print("orillas: fondo de la textura rellenado desde las islas de la malla original,",
              fill_background(src_body), "texels")
    body_me = baked(src_body)
    only_base_color(src_body.active_material)
    img = base_image(src_body.active_material)
    img.name = "Image_0"   # (el nombre con el que Godot guarda la textura al importar: que no cambie)
    frame = eye_frame(body_me, img, "cuerpo original")
    if MARCO.exists() and PERFIL["original"] != PERFIL["cuerpo"]:
        saved = json.loads(MARCO.read_text(encoding="utf-8"))
        frame = (saved["xm"], saved["ye"], saved["ze"], saved["escala"])
        print("marco: el guardado del modelo como vino,", MARCO.name)
    # Ajuste fino para que los ojos caigan justo donde estaban en la vista de frente con la que se midieron a mano
    # los ojos y la boca (build_assets.MESHY_FACE): ver EYES_SEEN.
    frame = (frame[0] - FRAME_FIX[1] / (frame[3] * FRAME_FIX[0]), frame[1], frame[2] - FRAME_FIX[2] / (frame[3] * FRAME_FIX[0]),
             frame[3] * FRAME_FIX[0])
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)

    for me, fr in ((body_me, frame), (cards_me, rig_frame or frame)):
        if me is None:
            continue
        Vm, start, tot, lvi = mesh_arrays(me)
        Vp = to_px(Vm, fr)
        me.vertices.foreach_set("co", Vp.ravel())
        me.update()
        fy = H - (np.add.reduceat(Vp[lvi], start) / tot[:, None])[:, 2]   # fila de la ficha de cada cara
        keep_faces(me, fy < CUT)
    s = frame[3]
    body_me.name = "tiny_cuerpo"
    body = bpy.data.objects.new("tiny_meshy", body_me)
    cards = None
    if cards_me is not None:
        cards_me.name = "tiny_mechones"
        cards = bpy.data.objects.new("mechones", cards_me)
    for o in (body, cards):
        if o is not None:
            sc.collection.objects.link(o)
    tris = sum(len(p.vertices) - 2 for p in body_me.polygons)
    print("costuras: se unieron", weld(body_me, WELD), "vértices repetidos del cuerpo; quedan", open_edges(body_me),
          "aristas abiertas")
    if tris > BODY_TRIS:
        dm = body.modifiers.new("liviano", "DECIMATE")
        dm.ratio = BODY_TRIS / tris
        if PERFIL.get("cuidar"):
            # Los rasgos de la cara (ojos, cejas, boca) no se achican: ahí la textura está repartida en varias islas
            # y, al unir vértices de un lado y otro de una costura, los triángulos nuevos tomaban el dibujo de
            # cualquier parte (la pupila salía mordida, la ceja con una muesca). Un vértice con peso 0 no se toca.
            x0, y0, x1, y1 = PERFIL["cuidar"]
            Vp = mesh_arrays(body_me)[0]
            keep = ((EJE + Vp[:, 0] > x0) & (EJE + Vp[:, 0] < x1) & (H - Vp[:, 2] > y0) & (H - Vp[:, 2] < y1)
                    & (Vp[:, 1] < 150))
            vg = body.vertex_groups.new(name="cuidar")
            vg.add([int(i) for i in np.nonzero(~keep)[0]], 1.0, "REPLACE")
            vg.add([int(i) for i in np.nonzero(keep)[0]], 0.0, "REPLACE")
            dm.vertex_group = "cuidar"
            print("rasgos de la cara sin achicar:", int(keep.sum()), "vértices")
        bpy.context.view_layer.objects.active = body
        body.select_set(True)
        bpy.ops.object.modifier_apply(modifier=dm.name)
        body.select_set(False)
        print("después de achicar: quedan", open_edges(body.data), "aristas abiertas")
    # qué es cada punto del cuerpo (color de los vértices: R = pelo, G = remera)
    triangulate(body.data)
    print("normales: se calculan de nuevo; se sacó", smooth_normals(body.data))
    hair_f, flags = vertex_flags(body.data, img)
    flags[:, 2] = occlusion(body.data, flags[:, 0] > 0.5)
    # A: cuánto mira de frente la superficie de verdad (0 = de espaldas, 0,5 = de costado, 1 = de frente). El juego
    # proyecta el maquillaje de frente y lo apaga en lo que mira de costado (sería un estirón): eso tiene que salir
    # de la forma real, no de las normales suavizadas de la cara, que son solo para la luz.
    nrm = np.zeros(len(body.data.vertices) * 3)
    body.data.vertices.foreach_get("normal", nrm)
    flags[:, 3] = np.clip(0.5 - 0.5 * unit(nrm.reshape(-1, 3))[:, 1], 0.0, 1.0)
    soften_face_normals(body.data, (flags[:, 0] < 0.5) & (flags[:, 1] < 0.5))
    depth_report(body.data)
    while len(body.data.color_attributes):
        body.data.color_attributes.remove(body.data.color_attributes[0])
    attr = body.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    attr.data.foreach_set("color", flags.ravel())
    body.data.color_attributes.active_color = attr
    body.data.color_attributes.render_color_index = body.data.color_attributes.find("Col")
    # forma para tocar: el cuerpo, mucho más liviano y sin nada más ("-colonly": Godot la importa como forma de choque)
    touch = bpy.data.objects.new("toque-colonly", body.data.copy())
    touch.data.name = "toque"
    sc.collection.objects.link(touch)
    touch.data.materials.clear()
    while len(touch.data.color_attributes):
        touch.data.color_attributes.remove(touch.data.color_attributes[0])
    dm = touch.modifiers.new("liviano", "DECIMATE")
    dm.ratio = TOUCH_TRIS / max(len(body.data.polygons), 1)
    bpy.context.view_layer.objects.active = touch
    touch.select_set(True)
    bpy.ops.object.modifier_apply(modifier=dm.name)
    touch.select_set(False)
    Vb, _, _, _ = mesh_arrays(body.data)
    allv = Vb if cards is None else np.concatenate([Vb, mesh_arrays(cards.data)[0]])
    head_top = H - allv[:, 2].max()   # fila de lo más alto (negativa: arriba de la fila 0)
    print(f"busto: cuerpo {len(body.data.polygons)} caras (de {tris} triángulos), mechones"
          f" {len(cards.data.polygons) if cards else 0},"
          f" forma para tocar {len(touch.data.polygons)};"
          f" de la fila {head_top:.0f} a la {H - allv[:, 2].min():.0f}; ancho de {EJE + allv[:, 0].min():.0f} a"
          f" {EJE + allv[:, 0].max():.0f} px; hondo {allv[:, 1].min():.0f} a {allv[:, 1].max():.0f}")

    # juego: GLB en px (sin animación ni esqueleto) y los datos
    GAME.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in (body, cards, touch):
        if o is not None:
            o.select_set(True)
    glb = GAME / "tiny_busto.glb"
    bpy.ops.export_scene.gltf(filepath=str(glb), export_format="GLB", use_selection=True,
                              export_apply=False, export_materials="EXPORT", export_image_format="AUTO",
                              export_jpeg_quality=95, export_yup=True, export_animations=False, export_skins=False,
                              export_vertex_color="ACTIVE")
    bpy.data.objects.remove(touch, do_unlink=True)
    # el color de los vértices tiene que haber salido (sin él, el juego tomaría todo como pelo)
    raw = glb.read_bytes()
    doc = json.loads(raw[20:20 + int.from_bytes(raw[12:16], "little")].decode("utf-8"))
    for m in doc["meshes"]:
        print("  malla", m["name"], sorted(m["primitives"][0]["attributes"]))
    with_color = [m["name"] for m in doc["meshes"] if "COLOR_0" in m["primitives"][0]["attributes"]]
    assert "tiny_cuerpo" in with_color and (cards is None or "tiny_mechones" in with_color), (
        "falta el color de los vértices")
    data = {"modelo": PERFIL["nombre"], "px": PX, "alto": H, "domo": round(-head_top, 1),
            "vistas": {"frente": {"eje": EJE, "angulo": 0.0, "ancho": W}},
            "escala_meshy": round(s, 2)}
    if PERFIL["corte"] is None:   # cuerpo entero: la fila de la planta de los pies (el juego encuadra hasta ahí)
        data["pie"] = round(float(H - Vb[:, 2].min()), 1)
    if PERFIL.get("ajustes"):     # ajustes del sombreado propios del modelo (uniformes de tiny_meshy.gdshader)
        data["ajustes"] = PERFIL["ajustes"]
    # El eje sobre el que gira en el juego: el del cuello y el torso, en px detrás del plano de los ojos (medido en la
    # piel y la ropa, sin el pelo: el medio entre adelante y atrás a la altura del cuello).
    data["eje_giro"] = PERFIL["eje_giro"]
    (GAME / "tiny_busto.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    print("exportado:", round((GAME / "tiny_busto.glb").stat().st_size / 1e6, 2), "MB")

    # vista de frente (colores de la textura, sin luz) y máscara del pelo, del tamaño de la ficha
    OUT.mkdir(parents=True, exist_ok=True)
    engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
    sc.view_settings.view_transform = "Standard"
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.resolution_percentage = 100
    try:
        sc.eevee.taa_render_samples = 16
    except AttributeError:
        pass
    camd = bpy.data.cameras.new("frente")
    camd.type = "ORTHO"
    camd.ortho_scale = max(W, H)
    camd.clip_end = 20000
    cam = bpy.data.objects.new("frente", camd)
    cam.location = (W / 2 - EJE, -6000, H / 2)
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.collection.objects.link(cam)
    sc.camera = cam
    body.data.materials.clear()
    body.data.materials.append(emit_material("frente_cuerpo", image=img))
    if cards is not None:
        cards_img = next((n.image for n in cards.active_material.node_tree.nodes if n.type == "TEX_IMAGE" and n.image),
                         None)
        cards.data.materials.clear()
        cards.data.materials.append(emit_material("frente_mechones", image=cards_img, cards=True))
    sc.render.filepath = str(OUT / "frente.png")
    bpy.ops.render.render(write_still=True)
    # control: ¿los ojos quedaron donde estaban cuando se midieron las zonas?
    seen = bpy.data.images.load(str(OUT / "frente.png"))
    pxl = np.array(seen.pixels[:], np.float32).reshape(H, W, 4)[::-1]   # fila 0 arriba
    r, g, b = pxl[..., 0], pxl[..., 1], pxl[..., 2]
    blue = (b > 0.3) & (b > r * 1.25) & (b >= g) & (pxl[..., 3] > 0.5)
    blue[:240] = False
    blue[350:] = False
    ys, xs = np.nonzero(blue)
    for k, (x0, x1) in enumerate(((330, 490), (490, 650))):
        m = (xs >= x0) & (xs < x1)
        cx, cy = xs[m].mean(), ys[m].mean()
        if EYES_SEEN is None:
            print(f"ojo {k}: se ve en ({cx:.2f}, {cy:.2f}) (anotarlo en ojos_vistos cuando se midan las zonas)")
            continue
        print(f"ojo {k}: se ve en ({cx:.2f}, {cy:.2f}); cuando se midieron las zonas, en {EYES_SEEN[k]}"
              f" -> corrido ({cx - EYES_SEEN[k][0]:+.2f}, {cy - EYES_SEEN[k][1]:+.2f}) px")
    # pelo: blanco (caras de pelo y mechones), lo demás negro
    body.data.materials.clear()
    body.data.materials.append(emit_material("negro", color=(0, 0, 0)))
    body.data.materials.append(emit_material("blanco", color=(1, 1, 1)))
    body.data.polygons.foreach_set("material_index", hair_f.astype(np.int32))
    if cards is not None:
        cards.data.materials.clear()
        cards.data.materials.append(emit_material("blanco_m", color=(1, 1, 1)))
    sc.render.filepath = str(OUT / "pelo.png")
    bpy.ops.render.render(write_still=True)
    # control: las marcas del cuerpo (rojo = pelo, verde = remera, azul = la luz que llega), de frente y girada 35°
    # (sin los mechones)
    mat = bpy.data.materials.new("marcas")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    em = nt.nodes.new("ShaderNodeEmission")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(vc.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    body.data.materials.clear()
    body.data.materials.append(mat)
    body.data.polygons.foreach_set("material_index", np.zeros(len(body.data.polygons), np.int32))
    if cards is not None:
        cards.hide_render = True
    for name, yaw in (("marcas_frente", 0.0), ("marcas_giro", 35.0)):
        body.rotation_euler = (0, 0, math.radians(yaw))
        sc.render.filepath = str(OUT / f"{name}.png")
        bpy.ops.render.render(write_still=True)
    if PERFIL["corte"] is None:   # cuerpo entero: las marcas y la vista de frente, de la cabeza a los pies
        top, bottom = -40, int(data["pie"]) + 40
        sc.render.resolution_y = bottom - top
        camd.ortho_scale = max(W, bottom - top)
        cam.location = (W / 2 - EJE, -6000, H - (top + bottom) / 2)
        body.rotation_euler = (0, 0, 0)
        sc.render.filepath = str(OUT / "marcas_entero.png")
        bpy.ops.render.render(write_still=True)
        body.data.materials.clear()
        body.data.materials.append(emit_material("frente_entero", image=img))
        sc.render.filepath = str(OUT / "frente_entero.png")
        bpy.ops.render.render(write_still=True)
        (OUT / "frente_entero.json").write_text(json.dumps({"fila_arriba": top, "fila_abajo": bottom}), encoding="utf-8")
    print("vistas guardadas en", OUT)


if __name__ == "__main__":   # (meshy_piernas.py usa las funciones de este archivo)
    main()
