"""Las piernas de Tiny para el juego: la parte del cuerpo de Meshy 3 que el busto (meshy_busto.py) corta.

El juego usaba solo el busto (hasta la fila CUT de la ficha). Para vestir a Tiny se la ve de cuerpo entero: esta es
la parte de abajo (caderas, short, piernas, pies y manos), del mismo modelo de Meshy y con el mismo encuadre que el
busto (los ojos donde están los de la ficha, en px), como pieza aparte. El busto no se toca.

Se pisa unas filas con el busto (OVERLAP): las dos piezas son la misma superficie, con la misma textura y la misma
luz, así que donde se pisan no se nota cuál se ve. Lleva los mismos datos por vértice que el cuerpo (color de los
vértices: R = pelo, acá nada; G = tela, el short; B = cuánto aire le llega; A = cuánto mira de frente) y usa la
misma textura (el .glb sale sin imágenes: el juego le pone el material del cuerpo).

    tools\run_limited.ps1 "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -t 4 --factory-startup
        --python tools\tiny3d\meshy_piernas.py
Después: tools\build_assets.py (la textura rellenada tiene que contar también los triángulos de las piernas).
"""
import colorsys
import json
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshy_busto as mb  # noqa: E402

OVERLAP = 14        # filas que se pisa con el busto
LEG_TRIS = 40000    # triángulos de la pieza (para el celular)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=str(mb.SRC_BODY))
    src = max((o for o in sc.objects if o.type == "MESH"), key=lambda o: len(o.data.vertices))
    me = mb.baked(src)
    img = next(n.image for n in src.active_material.node_tree.nodes if n.type == "TEX_IMAGE" and n.image)
    frame = mb.eye_frame(me, img, "cuerpo original")
    fix = mb.FRAME_FIX   # el mismo ajuste fino que el busto
    frame = (frame[0] - fix[1] / (frame[3] * fix[0]), frame[1], frame[2] - fix[2] / (frame[3] * fix[0]), frame[3] * fix[0])
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)

    Vm, start, tot, lvi = mb.mesh_arrays(me)
    Vp = mb.to_px(Vm, frame)
    me.vertices.foreach_set("co", Vp.ravel())
    me.update()
    fy = mb.H - (np.add.reduceat(Vp[lvi], start) / tot[:, None])[:, 2]   # fila de la ficha de cada cara
    mb.keep_faces(me, fy >= mb.CUT - OVERLAP)
    me.name = "tiny_piernas"
    legs = bpy.data.objects.new("tiny_piernas", me)
    sc.collection.objects.link(legs)
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    print("costuras: se unieron", mb.weld(me, mb.WELD), "vértices repetidos")
    if tris > LEG_TRIS:
        dm = legs.modifiers.new("liviano", "DECIMATE")
        dm.ratio = LEG_TRIS / tris
        bpy.context.view_layer.objects.active = legs
        legs.select_set(True)
        bpy.ops.object.modifier_apply(modifier=dm.name)
        legs.select_set(False)
    mb.triangulate(legs.data)
    mb.smooth_normals(legs.data)
    me = legs.data

    # qué es cada punto: la tela (el short, lo blanco) por el color de la textura; pelo no hay
    V, start, tot, lvi = mb.mesh_arrays(me)
    tri = lvi.reshape(-1, 3)
    nv = len(V)
    hsv = np.array([colorsys.rgb_to_hsv(*c) for c in mb.face_colors(me, img)])
    cloth = (hsv[:, 1] < 0.17) & (hsv[:, 2] > 0.5)
    _, gid = np.unique(np.round(V * 20).astype(np.int64), axis=0, return_inverse=True)
    gid = gid.ravel()
    tot_g, yes_g = np.zeros(gid.max() + 1), np.zeros(gid.max() + 1)
    np.add.at(tot_g, gid[tri].ravel(), 1.0)
    np.add.at(yes_g, gid[tri[cloth]].ravel(), 1.0)
    flags = np.zeros((nv, 4), np.float32)
    flags[:, 1] = (yes_g / np.maximum(tot_g, 1.0))[gid]
    flags[:, 2] = mb.occlusion(me, np.zeros(nv, bool))
    nrm = np.zeros(nv * 3)
    me.vertices.foreach_get("normal", nrm)
    flags[:, 3] = np.clip(0.5 - 0.5 * mb.unit(nrm.reshape(-1, 3))[:, 1], 0.0, 1.0)
    while len(me.color_attributes):
        me.color_attributes.remove(me.color_attributes[0])
    attr = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    attr.data.foreach_set("color", flags.ravel())
    me.color_attributes.active_color = attr
    me.color_attributes.render_color_index = me.color_attributes.find("Col")

    rows = mb.H - V[:, 2]
    print(f"piernas: {len(me.polygons)} caras (de {tris} triángulos), de la fila {rows.min():.0f} a la {rows.max():.0f};"
          f" ancho de {mb.EJE + V[:, 0].min():.0f} a {mb.EJE + V[:, 0].max():.0f} px; tela: {int(cloth.sum())} caras")
    bpy.ops.object.select_all(action="DESELECT")
    legs.select_set(True)
    glb = mb.GAME / "tiny_piernas.glb"
    bpy.ops.export_scene.gltf(filepath=str(glb), export_format="GLB", use_selection=True, export_apply=False,
                              export_materials="PLACEHOLDER", export_yup=True, export_animations=False,
                              export_skins=False, export_vertex_color="ACTIVE")
    raw = glb.read_bytes()
    doc = json.loads(raw[20:20 + int.from_bytes(raw[12:16], "little")].decode("utf-8"))
    attrs = sorted(doc["meshes"][0]["primitives"][0]["attributes"])
    assert "COLOR_0" in attrs and "TEXCOORD_0" in attrs, attrs
    # pie: la fila de lo más bajo (la planta de los pies); desde: dónde empieza esta pieza
    data = {"pie": round(float(rows.max()), 1), "desde": mb.CUT - OVERLAP}
    (mb.GAME / "tiny_piernas.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    print("exportado:", glb.name, round(glb.stat().st_size / 1e6, 2), "MB;", data)


if __name__ == "__main__":
    main()
