# -*- coding: utf-8 -*-
"""La silueta de la sombra de Tiny en la Carrera, una por conjunto (Blender, gratis; unos 20 segundos cada una).

    blender -b -t 3 --factory-startup --python tools/tiny3d/sombra_silueta.py
    (con SOMBRA_LOOK=<id>[,<id>...], solo esos conjuntos; con SOMBRA_VISTAS=<carpeta>, además una vista de control)

En los lugares con sol, la sombra de Tiny no la hacen sus mallas (cuerpo, pelo y ropa: 450 mil triángulos que había
que dibujar otra vez en cada cuadro; en el celular era lo que frenaba: ver CarreraTiny, en scripts/carrera/). Desde el
21/12/2026 la hacía un muñeco de cápsulas atadas a los huesos, y se notaba: sin pollera, sin el vuelo del vestido, sin
las ondas del pelo (Ezequiel, 22/12/2026: "Mejorar silueta de sombra de Tiny"). Esto arma, de cada conjunto, una malla
liviana con la forma de verdad: el cuerpo, el pelo, las prendas y el calzado, cada uno alivianado por separado (así
ninguno se queda sin triángulos) y con sus pesos, de modo que sigue al esqueleto del conjunto con la pollera y el pelo
en movimiento. Unos 5 mil triángulos en vez de 450 mil; en el juego solo se dibuja en la sombra.

Entra: art_source/ropa3d/<id>/skin_<id>.glb (las prendas con su esqueleto, de ropa_conjunto.py con ROPA_SKIN=1) y
art_source/tiny3d/meshy4/tiny_meshy4_corre.glb (el cuerpo y el pelo). Sale art_source/ropa3d/<id>/sombra_<id>.glb: la
malla "sombra" y el esqueleto del conjunto, sin animaciones ni materiales. En el juego se cuelga del esqueleto del
conjunto por el nombre de cada hueso, como el cuerpo y el pelo. Después: build_assets.py --carrera e importar (la
primera vez de cada archivo, las dos cosas dos veces).

Al final compara, hueso por hueso, las matrices de enlace del archivo que sale con las del conjunto: tienen que ser
las mismas (si Blender cambiara los ejes de los huesos al importar, la sombra se deformaría mal y no avisaría nadie).
"""
import json
import os
import struct
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "art_source"
TINY = SRC / "tiny3d" / "meshy4" / "tiny_meshy4_corre.glb"
TODOS = ["deportiva", "adventure", "lucy", "galaxia", "color", "bailarina"]
LOOKS = [x for x in os.environ.get("SOMBRA_LOOK", "").split(",") if x] or TODOS
VISTAS = os.environ.get("SOMBRA_VISTAS", "")
# cuántos triángulos le quedan a cada pieza
CARAS = {"cuerpo": 1400, "pelo": 1800, "prenda": 1800, "calzado": 300}
GORDA = 0.004   # metros que se infla la silueta (alivianar achica un poco lo fino: dedos, puntas del pelo, el ruedo)


def importar(ruta):
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ruta))
    return [o for o in bpy.data.objects if o not in antes]


def liviana(o, caras, nombre, suelda=0.0003):
    """Una copia liviana de esa malla: en reposo, en el espacio del mundo, con sus grupos de vértices (los pesos).
    `suelda`: a qué distancia (m) se sueldan los vértices antes de alivianar."""
    c = o.copy()
    c.data = o.data.copy()
    c.name = nombre
    bpy.context.scene.collection.objects.link(c)
    mw = o.matrix_world.copy()
    c.modifiers.clear()
    c.parent = None
    c.matrix_world = Matrix.Identity(4)
    c.data.transform(mw)
    # (las costuras de la textura, soldadas: el .glb trae cada isla de la textura como un pedazo suelto, y alivianados
    # por separado los pedazos se abren en jirones: el cuerpo quedaba en 7 mil caras deshilachadas en vez de 1.400)
    bm = bmesh.new()
    bm.from_mesh(c.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=suelda)
    bm.to_mesh(c.data)
    bm.free()
    bpy.ops.object.select_all(action="DESELECT")
    c.select_set(True)
    bpy.context.view_layer.objects.active = c
    antes = len(o.data.polygons)
    dm = c.modifiers.new("liviano", "DECIMATE")
    dm.ratio = min(1.0, caras / max(sum(len(p.vertices) - 2 for p in c.data.polygons), 1))
    bpy.ops.object.modifier_apply(modifier=dm.name)
    bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
    z = [v.co.z for v in c.data.vertices]
    print(f"   {nombre}: de {antes} caras a {len(c.data.polygons)}; de {min(z):.3f} a {max(z):.3f} m de alto")
    return c


def enlaces(ruta):
    """Las matrices de enlace de un .glb, por nombre de hueso."""
    datos = Path(ruta).read_bytes()
    n = struct.unpack("<I", datos[12:16])[0]
    g = json.loads(datos[20:20 + n])
    bin0 = 20 + n + 8
    sk = g["skins"][0]
    acc = g["accessors"][sk["inverseBindMatrices"]]
    bv = g["bufferViews"][acc["bufferView"]]
    a = bin0 + bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    M = np.frombuffer(datos, dtype="<f4", count=16 * acc["count"], offset=a).reshape(-1, 16)
    return {g["nodes"][j]["name"]: M[i] for i, j in enumerate(sk["joints"])}


def una(look):
    d = SRC / "ropa3d" / look
    skin = d / f"skin_{look}.glb"
    if not skin.exists():
        print("no está", skin)
        return
    print("silueta de la sombra:", look)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ropa = importar(skin)
    esq = next(o for o in ropa if o.type == "ARMATURE")
    prendas = [o for o in ropa if o.type == "MESH" and o.find_armature() is esq]
    tiny = importar(TINY)
    cuerpo = max((o for o in tiny if o.type == "MESH" and not o.name.startswith(("pelo", "mechones"))), key=lambda o: len(o.data.vertices))
    pelo = next(o for o in tiny if o.type == "MESH" and o.name == "pelo")
    piezas = [liviana(cuerpo, CARAS["cuerpo"], "s_cuerpo"), liviana(pelo, CARAS["pelo"], "s_pelo")]
    for o in prendas:
        calzado = "botas" in o.name or "zapat" in o.name
        # (el calzado, con sus cordones y sus tacos, y los vestidos de tul, con capas que se tocan, no bajan hasta lo
        # pedido: las zapatillas quedan en unas 2 mil caras y el vestido "color" en 20 mil. Soldando más grueso es
        # peor: 6 mil las zapatillas. Igual es poco para una sombra: ver la build 0.28.6)
        piezas.append(liviana(o, CARAS["calzado" if calzado else "prenda"], "s_" + o.name))
    bpy.ops.object.select_all(action="DESELECT")
    for c in piezas:
        c.select_set(True)
    bpy.context.view_layer.objects.active = piezas[0]
    bpy.ops.object.join()
    s = piezas[0]
    s.name = "sombra"
    s.data.name = "sombra"
    me = s.data
    for v in me.vertices:       # un poco más gorda
        v.co = v.co + v.normal * GORDA
    s.data.materials.clear()
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    while me.color_attributes:
        me.color_attributes.remove(me.color_attributes[0])
    faltan = sorted({g.name for g in s.vertex_groups} - {b.name for b in esq.data.bones})
    if faltan:
        print("   OJO: grupos sin hueso en el esqueleto del conjunto:", faltan[:8], len(faltan))
    s.parent = esq
    s.matrix_parent_inverse = esq.matrix_world.inverted()
    s.modifiers.new("esqueleto", "ARMATURE").object = esq
    esq.data.pose_position = "REST"     # (al importar queda puesta una animación: las vistas y lo que sale, en reposo)
    if VISTAS:
        vista(s, Path(VISTAS) / f"sombra_{look}.png")
    bpy.ops.object.select_all(action="DESELECT")
    s.select_set(True)
    esq.select_set(True)
    bpy.context.view_layer.objects.active = esq
    out = d / f"sombra_{look}.glb"
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", use_selection=True, export_animations=False,
                              export_skins=True, export_apply=False, export_texcoords=False, export_normals=True,
                              export_tangents=False, export_materials="NONE", export_yup=True)
    a, b = enlaces(skin), enlaces(out)
    comunes = sorted(set(a) & set(b))
    dif = max(float(np.abs(a[k] - b[k]).max()) for k in comunes) if comunes else -1.0
    print(f"   {out.name}: {len(me.polygons)} caras, {out.stat().st_size / 1024:.0f} KB; huesos {len(b)} (el conjunto, {len(a)}); "
          f"la mayor diferencia entre las matrices de enlace de los {len(comunes)} huesos comunes: {dif:.6f}")
    if dif > 5e-3 or len(comunes) < len(a):
        print("   OJO: el esqueleto que sale no es el del conjunto: no usar este archivo")


def vista(s, ruta):
    """Una vista de control: la silueta de frente y de costado, en negro sobre blanco (como la sombra)."""
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "FLAT"
    sc.display.shading.color_type = "SINGLE"
    sc.display.shading.single_color = (0.05, 0.05, 0.08)
    sc.display.shading.show_backface_culling = False
    sc.render.film_transparent = False
    sc.world = bpy.data.worlds.new("blanco")
    sc.world.color = (1, 1, 1)
    sc.render.resolution_x, sc.render.resolution_y = 500, 900
    camd = bpy.data.cameras.new("cam")
    camd.type = "ORTHO"
    camd.ortho_scale = 1.9
    cam = bpy.data.objects.new("cam", camd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    otros = [o for o in sc.objects if o.type == "MESH" and o is not s]
    for o in otros:
        o.hide_render = True
    for nombre, pos, rot in (("frente", (0, -10, 0.82), (1.5708, 0, 0)), ("lado", (10, 0, 0.82), (1.5708, 0, 1.5708))):
        cam.location, cam.rotation_euler = pos, rot
        sc.render.filepath = str(ruta.with_name(ruta.stem + "_" + nombre + ".png"))
        bpy.ops.render.render(write_still=True)
    for o in otros:
        o.hide_render = False
    bpy.data.objects.remove(cam)


for look in LOOKS:
    una(look)
print("listo")
