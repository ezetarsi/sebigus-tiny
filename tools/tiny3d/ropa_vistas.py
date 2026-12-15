r"""Vistas de Tiny (Meshy 4) para vestirla: de frente, de espalda y de perfil, en reposo, con luz pareja y fondo
blanco. Son la referencia que se le da al modelo de imágenes (meshy_ropa.py) para que dibuje cada prenda sobre ESTA
Tiny, y la que usa ropa_ajuste.py para poner la prenda 3D en su lugar.
  TINY_MODELO=4  tools\run_limited.ps1 <blender> -b -t 4 --factory-startup --python tools\tiny3d\ropa_vistas.py
Entrada: art_source/tiny3d/meshy4/tiny_meshy4_corre.glb (cuerpo "char1", "pelo" y mechones, con esqueleto).
Salida, en art_source/ropa3d/: tiny_<vista>.png (con pelo, sobre blanco: la que se le muestra al modelo de imágenes),
cuerpo_<vista>.png (solo el cuerpo, con transparencia: su silueta) y cuerpo.json (cómo pasar de px a metros).
Con ROPA_POSE=A, lo mismo con Tiny en pose A (ropa_cuerpo.pose_a: brazos y piernas abiertos), para las prendas con
mangas o con piernas: tiny_<vista>_A.png, cuerpo_<vista>_A.png y cuerpo_A.json. Con ROPA_POSE=T, en pose T (los
brazos casi horizontales, a 80 grados; imagen cuadrada): para las prendas holgadas de mangas anchas (el buzo del
LUCY_TEEN): dibujado en pose A, Meshy une la manga con el torso hasta casi la cintura (un ala de murciélago), y al
levantar los brazos la tela se abre en abanico.
"""
import json
import math
import os
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ropa_cuerpo import pose_a  # noqa: E402

POSE = os.environ.get("ROPA_POSE", "")
SUF = "_" + POSE if POSE else ""
MODELO = os.environ.get("TINY_MODELO", "4")
ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "art_source" / "tiny3d" / f"meshy{MODELO}" / f"tiny_meshy{MODELO}_corre.glb"
OUT = ROOT / "art_source" / "ropa3d"
W, H = (2048, 2048) if POSE == "T" else (1536, 2048)     # 3:4 (o 1:1: proporciones que acepta el modelo de imágenes)
BRAZOS = {"A": 42.0, "T": 80.0}
ALTO = 1.80                  # m que entran a lo alto de la imagen
CENTRO_Z = 0.80              # m: altura del centro de la imagen (Tiny mide 1,60 con los pies en 0)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=str(SRC))
    arm = next(o for o in sc.objects if o.type == "ARMATURE")
    arm.animation_data_clear()
    arm.data.pose_position = "REST"
    if POSE in BRAZOS:
        pose_a(arm, arms=BRAZOS[POSE])
    body = sc.objects["char1"]
    hair = [o for o in sc.objects if o.type == "MESH" and o is not body and len(o.data.vertices) > 100]
    for o in list(sc.objects):
        if o.type == "MESH" and len(o.data.vertices) <= 100:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg)
    co = [ev.matrix_world @ v.co for v in ev.data.vertices]
    lo = [min(c[i] for c in co) for i in range(3)]
    hi = [max(c[i] for c in co) for i in range(3)]
    print("cuerpo: de", [round(v, 3) for v in lo], "a", [round(v, 3) for v in hi], "; pelo:", [o.name for o in hair])
    cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2

    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.62, 0.58, 0.68, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.45
    sc.world = world
    sc.view_settings.view_transform = "Standard"
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    try:
        sc.eevee.taa_render_samples = 64
    except Exception as e:
        print("muestras:", e)
    pivot = bpy.data.objects.new("pivot", None)
    sc.collection.objects.link(pivot)
    pivot.location = (cx, cy, CENTRO_Z)
    for rot, en in (((math.radians(50), 0, math.radians(-30)), 2.6), ((math.radians(60), 0, math.radians(140)), 0.8)):
        ld = bpy.data.lights.new("sol", "SUN")
        ld.energy = en
        ld.angle = math.radians(24)
        lo_ = bpy.data.objects.new("sol", ld)
        lo_.rotation_euler = rot
        lo_.parent = pivot
        sc.collection.objects.link(lo_)
    camd = bpy.data.cameras.new("cam")
    camd.type = "ORTHO"
    camd.ortho_scale = ALTO          # (la imagen es más alta que ancha: la escala es el alto)
    camd.clip_end = 50
    cam = bpy.data.objects.new("cam", camd)
    cam.parent = pivot
    cam.location = (0, -10, 0)
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.collection.objects.link(cam)
    sc.camera = cam
    OUT.mkdir(parents=True, exist_ok=True)
    for name, ang in (("frente", 0.0), ("espalda", 180.0), ("perfil", -90.0)):
        pivot.rotation_euler = (0, 0, math.radians(ang))
        for pre, show in (("tiny", True), ("cuerpo", False)):
            for o in hair:
                o.hide_render = not show
            sc.render.filepath = str(OUT / f"{pre}_{name}{SUF}.png")
            bpy.ops.render.render(write_still=True)
    # de px a metros (vista de frente): x_m = cx + (px - W/2) / ppm ; z_m = CENTRO_Z - (py - H/2) / ppm
    (OUT / f"cuerpo{SUF}.json").write_text(json.dumps({"ancho": W, "alto": H, "px_por_m": H / ALTO, "centro_x": cx, "centro_y": cy,
                                                 "centro_z": CENTRO_Z, "cuerpo_min": lo, "cuerpo_max": hi}, indent=1))
    print("listo: px por metro", round(H / ALTO, 1))

main()
