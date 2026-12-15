r"""Cuadros de Tiny vestida en movimiento, para un GIF o una hoja de control. En Blender; gratis.
  ROPA_LOOK=galaxia ROPA_ACCION=corre_salta ROPA_DIR=<carpeta>  tools\run_limited.ps1 <blender> -b -t 4 --factory-startup --python tools\tiny3d\ropa_gif.py
Entrada: art_source/ropa3d/<look>/tiny_<look>_corre.glb (ropa_conjunto.py). Renderiza los cuadros de la acción
(ROPA_CUADROS=inicio-fin[:paso]; sin eso, todos) en las vistas de ROPA_VISTAS (por defecto "tres,atras3"; ver VIEWS)
y los deja en ROPA_DIR como <acción>_<cuadro>_<vista>.png. ROPA_CERCA=1: de la cintura para abajo, más cerca;
ROPA_CAJA="0.6,1.22,700,560": otro encuadre (alto que abarca y altura a la que mira, en m; ancho y alto en px);
ROPA_GLB=<archivo>: otro modelo con las mismas animaciones (el de Tiny sin ropa, tiny_meshy4_corre.glb).
ROPA_CENTRO="x,y": a qué punto mira la cámara (m; sin eso, al eje de Tiny); ROPA_ELEVA=<grados>: desde arriba (más de
0) o desde abajo; ROPA_ARCILLA=1: sin texturas, todo de un gris (se ve la forma sola: arrugas, pliegues, tapas; con 2, además, en rojo
las caras que se ven del revés);
ROPA_SIGUE=1: la cámara sube y baja con la cadera (para los primeros planos en los saltos).
ROPA_NORMALES=visor: sombrea como el visor 3D (y como el juego): las normales no se recalculan con la forma de cada
cuadro, se llevan desde el reposo con los huesos de cada vértice. Sin eso Blender las recalcula, y lo que se estira
o se tuerce mucho (la axila con el brazo arriba) se ve bien acá y mal en el visor.
Después, con el Python del sistema:
  python tools/tiny3d/ropa_lamina.py gif <carpeta> <acción> <salida.gif>
  python tools/tiny3d/ropa_lamina.py hoja <carpeta> <acción> <salida.jpg>
"""
import math
import os
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshy_pelo4 as mp  # noqa: E402
from ropa_cuerpo import FPS, OUT, render  # noqa: E402

LOOK = os.environ.get("ROPA_LOOK", "galaxia")
ACT = os.environ.get("ROPA_ACCION", "corre_salta")
VIEWS = {"frente": 0, "tres": -35, "perfil": -90, "atras3": -145, "espalda": 180, "tres_izq": 35, "perfil_izq": 90,
         "atras3_izq": 145}


def skin_data(o, arm):
    """Para sombrear como el visor: de cada vértice de la malla, hasta cuatro huesos con sus pesos; y las normales de
    reposo de cada esquina, con el vértice al que pertenece."""
    me = o.data
    names = [g.name for g in o.vertex_groups]
    bix = {b.name: i for i, b in enumerate(arm.data.bones)}
    n = len(me.vertices)
    idx, w = np.zeros((n, 4), np.int64), np.zeros((n, 4))
    for v in me.vertices:
        gs = sorted(((g.weight, bix[names[g.group]]) for g in v.groups if names[g.group] in bix and g.weight > 0), reverse=True)[:4]
        for j, (ww, b) in enumerate(gs):
            idx[v.index, j], w[v.index, j] = b, ww
    tot = w.sum(1)
    w[tot > 0] /= tot[tot > 0][:, None]
    rest_n = np.empty(len(me.loops) * 3, np.float32)
    me.corner_normals.foreach_get("vector", rest_n)
    lv = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", lv)
    return idx, w, rest_n.reshape(-1, 3).astype(np.float64), lv, tot > 0


def bake_visor(sc, arm, skins):
    """Una copia quieta de cada malla en la pose del cuadro, con las normales como las calcula el visor: la de
    reposo de cada esquina, girada por la mezcla de los huesos de su vértice. Las mallas de verdad quedan fuera del
    render hasta unbake()."""
    dg = bpy.context.evaluated_depsgraph_get()
    A = np.array(arm.matrix_world)
    Bm = np.array([np.array(arm.pose.bones[b.name].matrix @ b.matrix_local.inverted()) for b in arm.data.bones])
    temps = []
    for o, (idx, w, rest_n, lv, has) in skins.items():
        Wo = np.array(o.matrix_world)
        T = np.linalg.inv(Wo) @ A @ Bm @ np.linalg.inv(A) @ Wo
        M = np.einsum("vk,vkij->vij", w, T[idx][:, :, :3, :3])
        nn = np.einsum("lij,lj->li", M[lv], rest_n)
        nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]
        nn[~has[lv]] = rest_n[~has[lv]]
        me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        me2.normals_split_custom_set(nn.tolist())
        t = bpy.data.objects.new(o.name + "_visor", me2)
        t.matrix_world = o.matrix_world
        sc.collection.objects.link(t)
        o.hide_render = True
        temps.append((t, o))
    return temps


def unbake(temps):
    for t, o in temps:
        me2 = t.data
        bpy.data.objects.remove(t, do_unlink=True)
        bpy.data.meshes.remove(me2)
        o.hide_render = False


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps, sc.render.fps_base = FPS, 1.0
    bpy.ops.import_scene.gltf(filepath=os.environ.get("ROPA_GLB") or str(OUT / LOOK / f"tiny_{LOOK}_corre.glb"))
    for o in list(sc.objects):
        if o.type == "MESH" and len(o.data.vertices) <= 100:
            bpy.data.objects.remove(o, do_unlink=True)
    arm = next(o for o in sc.objects if o.type == "ARMATURE")
    act = next(a for a in bpy.data.actions if a.name == ACT)
    while arm.animation_data.nla_tracks:
        arm.animation_data.nla_tracks.remove(arm.animation_data.nla_tracks[0])
    mp.use_action(arm, act)
    kx = [kp.co.x for fc in mp.action_fcurves(act) for kp in fc.keyframe_points]
    first, last = int(round(min(kx))), int(round(max(kx)))
    span = os.environ.get("ROPA_CUADROS")
    step = 1
    if span:
        bits = span.split(":")
        first, last = (int(v) for v in bits[0].split("-"))
        step = int(bits[1]) if len(bits) > 1 else 1
    folder = Path(os.environ["ROPA_DIR"])
    folder.mkdir(parents=True, exist_ok=True)
    box = (1.0, 0.82, 560, 560) if os.environ.get("ROPA_CERCA") else (1.95, 0.80, 420, 560)
    if os.environ.get("ROPA_CAJA"):         # "alto que abarca (m),altura a la que mira (m),ancho,alto (px)"
        c = os.environ["ROPA_CAJA"].split(",")
        box = (float(c[0]), float(c[1]), int(c[2]), int(c[3]))
    names = os.environ.get("ROPA_VISTAS", "tres,atras3").split(",")
    if os.environ.get("ROPA_ARCILLA"):
        clay = bpy.data.materials.new("arcilla")
        clay.use_nodes = True
        bsdf = next(nd for nd in clay.node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.62, 0.60, 0.58, 1)
        bsdf.inputs["Roughness"].default_value = 0.55
        if os.environ["ROPA_ARCILLA"] == "2":       # las caras vistas del revés, en rojo
            geo = clay.node_tree.nodes.new("ShaderNodeNewGeometry")
            mix = clay.node_tree.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.inputs["A"].default_value = (0.62, 0.60, 0.58, 1)
            mix.inputs["B"].default_value = (0.9, 0.1, 0.1, 1)
            clay.node_tree.links.new(geo.outputs["Backfacing"], mix.inputs["Factor"])
            clay.node_tree.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        for o in sc.objects:
            if o.type == "MESH":
                for slot in o.material_slots:
                    slot.material = clay
    tilt = math.radians(float(os.environ.get("ROPA_ELEVA", "0")))
    centre = [float(v) for v in os.environ.get("ROPA_CENTRO", "0,-0.06").split(",")]
    rig = None
    follow = bool(os.environ.get("ROPA_SIGUE")) and "Hips" in arm.pose.bones
    hips0 = (arm.matrix_world @ arm.data.bones["Hips"].matrix_local).translation.z if follow else 0.0
    skins = None
    if os.environ.get("ROPA_NORMALES") == "visor":
        skins = {o: skin_data(o, arm) for o in sc.objects
                 if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers) and len(o.vertex_groups)}
    for f in range(first, last + 1, step):
        sc.frame_set(f)
        dz = (arm.matrix_world @ arm.pose.bones["Hips"].matrix).translation.z - hips0 if follow else 0.0
        temps = bake_visor(sc, arm, skins) if skins else []
        if rig is None:
            rig = render(sc, folder, [(n, VIEWS[n], (box[0], box[1] + dz) + tuple(box[2:])) for n in names],
                         prefix=f"{ACT}_{f:03d}_", centre=centre, tilt=tilt)
            try:
                sc.eevee.taa_render_samples = 32
            except Exception:
                pass
            unbake(temps)
            continue
        pivot, cam = rig
        pivot.location.z = box[1] + dz
        for n in names:
            pivot.rotation_euler = (-tilt, 0, math.radians(VIEWS[n]))
            sc.render.filepath = str(folder / f"{ACT}_{f:03d}_{n}.png")
            bpy.ops.render.render(write_still=True)
        unbake(temps)
    print(f"listo: {ACT}, cuadros {first} a {last} de a {step}, vistas {names}, en {folder}")


main()
