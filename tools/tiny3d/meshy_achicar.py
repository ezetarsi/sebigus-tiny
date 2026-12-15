"""Achica un modelo de Meshy en Blender (gratis) para mandarlo al esqueleto de Meshy, que acepta hasta 380 mil
triángulos: art_source/tiny3d/meshy/tiny_meshy3.glb (930 mil) -> tiny_meshy3_150k.glb (~150 mil, textura en
JPEG). La cara queda mirando a +Z de glTF (Blender exporta su -Y como adelante), como pide Meshy.
  tools\\run_limited.ps1 <blender> -b -t 4 --factory-startup --python tools\\tiny3d\\meshy_achicar.py
"""
import os
import sys
from pathlib import Path

import bpy

# TINY_MODELO=4: Meshy 4 (art_source/tiny3d/meshy4/tiny_meshy4.glb -> tiny_meshy4_150k.glb). Antes de achicar se
# sueldan las costuras de la textura (si no, cada isla se achica por su lado y quedan grietas finitas, como le pasó
# a la de Meshy 3) y el material queda solo con la textura de color (trae también relieve y brillo: pesan y el
# esqueleto no los necesita).
MODELO = os.environ.get("TINY_MODELO", "3")
D = Path(__file__).resolve().parents[2] / "art_source" / "tiny3d" / ("meshy" if MODELO == "3" else f"meshy{MODELO}")
# (si está el modelo con los rasgos de la cara corregidos, tools/tiny3d/meshy_cara.py, sale de ese)
CARA = D / f"tiny_meshy{MODELO}_cara.glb"
SRC = D / os.environ.get("MA_SRC", CARA.name if CARA.exists() else f"tiny_meshy{MODELO}.glb")
DST = D / os.environ.get("MA_DST", f"tiny_meshy{MODELO}_150k.glb")
TARGET = int(os.environ.get("MA_TRIS", "150000"))

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(SRC))
objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
protect = {}
if MODELO != "3":
    import json

    import numpy as np
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import meshy_busto as mb
    marco = D / "marco.json"
    box = mb.PERFIL.get("cuidar")
    for o in objs:
        print("costuras: se unieron", mb.weld(o.data, 1e-6), "vértices repetidos")
        mb.only_base_color(o.active_material)
        if marco.exists() and box:
            # Los rasgos de la cara no se achican (como en meshy_busto.py): ahí la textura está repartida en varias
            # islas y, al unir vértices de los dos lados de una costura, el dibujo de los ojos y las cejas se rompía.
            f = json.loads(marco.read_text(encoding="utf-8"))
            V = np.array([o.matrix_world @ v.co for v in o.data.vertices])
            X = mb.EJE + (V[:, 0] - f["xm"]) * f["escala"]
            ROW = mb.EYES[0][1] - (V[:, 2] - f["ze"]) * f["escala"]
            DEP = (V[:, 1] - f["ye"]) * f["escala"]
            keep = (X > box[0]) & (X < box[2]) & (ROW > box[1]) & (ROW < box[3]) & (DEP < 150)
            vg = o.vertex_groups.new(name="cuidar")
            vg.add([int(i) for i in np.nonzero(~keep)[0]], 1.0, "REPLACE")
            vg.add([int(i) for i in np.nonzero(keep)[0]], 0.0, "REPLACE")
            protect[o.name] = "cuidar"
            print("rasgos de la cara sin achicar:", int(keep.sum()), "vértices")
n = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)
for o in objs:
    d = o.modifiers.new("menos", "DECIMATE")
    d.ratio = min(1.0, TARGET / n)
    if o.name in protect:
        d.vertex_group = protect[o.name]
bpy.ops.object.select_all(action="DESELECT")
for o in objs:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(DST), export_format="GLB", use_selection=True, export_apply=True,
                          export_image_format="JPEG", export_jpeg_quality=90, export_materials="EXPORT",
                          export_animations=False)
print(f"achicado: {n} -> ~{TARGET} triángulos; {DST.name} {DST.stat().st_size / 1e6:.2f} MB")
