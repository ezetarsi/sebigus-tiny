r"""Control de un conjunto ya exportado: en cada cuadro pedido, cuánta tela queda metida en el cuerpo. En Blender.
  ROPA_LOOK=galaxia ROPA_ACCION=caminar  tools\run_limited.ps1 <blender> -b -t 4 --factory-startup --python tools\tiny3d\ropa_control.py
Entrada: art_source/ropa3d/<look>/tiny_<look>_corre.glb. Para cada cuadro (ROPA_CUADROS=inicio-fin[:paso]; sin eso,
6 repartidos) deforma el cuerpo y cada prenda como los va a mostrar el visor y mide, vértice por vértice de la
prenda, la distancia a la piel (sin los brazos): cuántos quedan adentro, el peor, y dónde (altura y ángulo alrededor
del eje del cuerpo: 0 = a la izquierda de Tiny, 90 = atrás, 270 = adelante). Sirve para saber si lo que asoma en una
vista es el cuerpo que atraviesa la tela, y por dónde.
"""
import math
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshy_pelo4 as mp  # noqa: E402
from ropa_cuerpo import ARMS, FPS, OUT, nearest, world_mesh  # noqa: E402

LOOK = os.environ.get("ROPA_LOOK", "galaxia")
ACT = os.environ.get("ROPA_ACCION", "caminar")


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps, sc.render.fps_base = FPS, 1.0
    bpy.ops.import_scene.gltf(filepath=str(OUT / LOOK / f"tiny_{LOOK}_corre.glb"))
    arm = next(o for o in sc.objects if o.type == "ARMATURE")
    body = max((o for o in sc.objects if o.type == "MESH" and not o.name.startswith(("prenda", "pelo", "mechones"))),
               key=lambda o: len(o.data.vertices))
    cloths = [o for o in sc.objects if o.type == "MESH" and o.name.startswith("prenda")]
    print("cuerpo:", body.name, "; prendas:", [o.name for o in cloths])
    act = next(a for a in bpy.data.actions if a.name == ACT)
    while arm.animation_data.nla_tracks:
        arm.animation_data.nla_tracks.remove(arm.animation_data.nla_tracks[0])
    mp.use_action(arm, act)
    kx = [kp.co.x for fc in mp.action_fcurves(act) for kp in fc.keyframe_points]
    first, last = int(round(min(kx))), int(round(max(kx)))
    span = os.environ.get("ROPA_CUADROS")
    frames = list(range(first, last + 1, max((last - first) // 5, 1)))
    if span:
        bits = span.split(":")
        a, b = (int(v) for v in bits[0].split("-"))
        frames = list(range(a, b + 1, int(bits[1]) if len(bits) > 1 else 1))
    names = [g.name for g in body.vertex_groups]
    dom = np.zeros(len(body.data.vertices), np.int64)
    for v in body.data.vertices:
        if len(v.groups):
            dom[v.index] = max(v.groups, key=lambda e: e.weight).group
    is_arm = np.isin(dom, [names.index(n) for n in ARMS if n in names])
    for f in frames:
        sc.frame_set(f)
        V, T = world_mesh(body)
        Tt = T[~is_arm[T].all(axis=1)]
        bvh = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(int(i) for i in t) for t in Tt])
        hips = np.array(arm.matrix_world @ arm.pose.bones["Hips"].head)
        for o in cloths:
            P, _t = world_mesh(o)
            _l, _o, _i, sd = nearest(bvh, P)
            deep = sd < -0.002
            line = f"{ACT} {f:3d} {o.name}: {int((sd < 0).sum())} vértices adentro de {len(P)} ({int(deep.sum())} a más de 2 mm; el peor a {1000 * sd.min():.1f} mm)"
            if deep.any():
                ang = np.degrees(np.arctan2(P[deep, 1] - hips[1], P[deep, 0] - hips[0])) % 360
                hist, _e = np.histogram(ang, bins=np.arange(0, 361, 45))
                zq = np.percentile(P[deep, 2] - hips[2], [5, 50, 95])
                line += f"; altura respecto de la cadera (cm) {100 * zq[0]:.0f} / {100 * zq[1]:.0f} / {100 * zq[2]:.0f}; por ángulo (de a 45 grados) {hist.tolist()}"
            print(line)
    print("listo")


main()
