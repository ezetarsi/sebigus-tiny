r"""El modelo de los rollers, listo para el juego. En Blender; gratis.
  tools\run_limited.ps1 <blender> -b -t 4 --factory-startup --python tools\tiny3d\rollers_modelo.py
Entrada: art_source/ropa3d/rollers/remallada.glb (el patín que modeló Meshy a partir del diseño propio, con la malla
rehecha por Meshy a 9 mil triángulos y la textura horneada de nuevo: meshy_ropa.py rollers modelo y remalla); si
falta, prenda.glb (el modelo como salió, 2,2 millones de triángulos), que se aliviana acá.
Salida: art_source/carrera/comun/rollers/modelo.glb (de ahí lo toma build_assets.py --lugares, como a la monedita y
al corazón): el patín con su textura de color tal cual vino (4096 px: las texturas no se achican), parado, centrado
y con la punta hacia -Y de Blender (+Z del juego, hacia donde mira Tiny). Es lo que se junta en el camino (el par,
agrandado en el juego) y lo que se le pone a Tiny en cada pie.

Pedido de Ezequiel (21/12/2026): "agreguemos rollers como un objeto que nos podemos encontrar en el juego de carrera",
"hay que animarla andando en rollers", "hay que hacer el modelo de rollers", "diseñá vos".

Lo que costó una vuelta: alivianando en Blender el modelo como salió (de 2,2 millones de triángulos a 7 mil), la bota
quedaba con rayitas oscuras, como porcelana rajada: al juntar triángulos, sus UV cruzan de una isla de la textura a
otra y agarran el fondo. Con la malla rehecha por Meshy (5 créditos), que hornea la textura otra vez, sale limpia.
"""
import math
import os
from pathlib import Path

import bpy
from mathutils import Matrix

RAIZ = Path(__file__).resolve().parents[2]
ORIGEN = RAIZ / "art_source" / "ropa3d" / "rollers"
SRC = ORIGEN / "remallada.glb" if (ORIGEN / "remallada.glb").exists() else ORIGEN / "prenda.glb"
OUT = RAIZ / "art_source" / "carrera" / "comun"
CARAS = int(os.environ.get("ROLLERS_CARAS", 9000))


def triangulos(me) -> int:
    return sum(len(p.vertices) - 2 for p in me.polygons)


def main() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(SRC))
    sc = bpy.context.scene
    mallas = [o for o in sc.objects if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in mallas:
        o.select_set(True)
    bpy.context.view_layer.objects.active = mallas[0]
    if len(mallas) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    n0 = triangulos(obj.data)
    # la textura de color, en un material nuevo y simple (sin relieve ni metal: el juego pone su luz)
    color = None
    for mat in obj.data.materials:
        for nodo in (mat.node_tree.nodes if mat and mat.use_nodes else []):
            if nodo.type == "BSDF_PRINCIPLED":
                enlaces = nodo.inputs["Base Color"].links
                if enlaces and enlaces[0].from_node.type == "TEX_IMAGE":
                    color = enlaces[0].from_node.image
    assert color is not None, "no encuentro la textura de color"
    print("ROLLERS de", SRC.name, "· textura de color:", tuple(color.size), "(va como vino)")
    limpio = bpy.data.materials.new("rollers")
    limpio.use_nodes = True
    bsdf = next(n for n in limpio.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    tex = limpio.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = color
    limpio.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    obj.data.materials.clear()
    obj.data.materials.append(limpio)
    if n0 > CARAS * 1.5:        # (solo el modelo como salió: la malla rehecha ya viene liviana)
        mod = obj.modifiers.new("alivianar", "DECIMATE")
        mod.ratio = min(1.0, CARAS / max(n0, 1))
        mod.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.ops.object.shade_smooth()
    print("ROLLERS triángulos:", n0, "->", triangulos(obj.data))
    # parado: el eje más corto de los tres no es el alto (el patín es más alto que ancho); el alto es Z si la caña,
    # que es lo más angosto a lo largo, queda arriba. Meshy lo devuelve parado: se comprueba y se avisa si no.
    vs = obj.data.vertices
    med = [max(v.co[i] for v in vs) - min(v.co[i] for v in vs) for i in range(3)]
    largo = 0 if med[0] > med[1] else 1
    z0, z1 = min(v.co.z for v in vs), max(v.co.z for v in vs)
    if med[2] > med[largo]:
        print("OJO: el patín vino más alto que largo: ¿acostado? medidas", [round(q, 3) for q in med])
    # la punta, hacia -Y: la caña (lo más alto) está del lado del talón
    medio = (max(v.co[largo] for v in vs) + min(v.co[largo] for v in vs)) / 2.0
    arriba = [v.co[largo] for v in vs if v.co.z > z0 + 0.8 * (z1 - z0)]
    talon = 1.0 if sum(arriba) / len(arriba) > medio else -1.0     # de qué lado del eje largo queda el talón
    angulo = (math.pi / 2.0 if talon > 0 else -math.pi / 2.0) if largo == 0 else (0.0 if talon > 0 else math.pi)
    obj.data.transform(Matrix.Rotation(angulo, 4, "Z"))
    xs = [v.co.x for v in vs]
    ys = [v.co.y for v in vs]
    obj.data.transform(Matrix.Translation((-(max(xs) + min(xs)) / 2.0, -(max(ys) + min(ys)) / 2.0, -z0)))
    obj.data.update()
    med = [max(v.co[i] for v in vs) - min(v.co[i] for v in vs) for i in range(3)]
    print("ROLLERS eje largo:", "xy"[largo], "· talón hacia", "+" if talon > 0 else "-", "· girado", round(math.degrees(angulo)),
          "· medidas (ancho, largo, alto):", [round(q, 3) for q in med])
    destino = OUT / "rollers" / "modelo.glb"
    destino.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.gltf(filepath=str(destino), export_format="GLB", use_selection=True, export_apply=True,
                              export_animations=False, export_image_format="AUTO", export_tangents=False)
    print("ROLLERS", destino.relative_to(RAIZ), triangulos(obj.data), "triángulos,", round(destino.stat().st_size / 1e6, 2), "MB")
    print("ROLLERS listo")


main()
