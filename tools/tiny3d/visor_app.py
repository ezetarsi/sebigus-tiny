"""La Tiny "3D" de la app (el calco del maquillaje, assets/models/tiny/tiny_busto.glb) para el visor, al lado del
modelo nuevo. En la app la pinta un shader propio (scripts/makeup/tiny_calco.gdshader) que proyecta las vistas de la
ficha según hacia dónde mira cada punto; acá se hace esa misma cuenta (sin maquillaje, ojos abiertos, boca cerrada)
y se hornea en una textura común, así cualquier visor la muestra igual que la app: docs/visor/tiny_app_glb.txt
(base64, como el modelo nuevo).

Blender: posición, normal, qué vista ve cada punto y color de relleno se hornean a imágenes (en UV nuevas); la
proyección se calcula con numpy.
  tools\\run_limited.ps1 <blender> -b -t 4 --factory-startup --python tools\\tiny3d\\visor_app.py
"""
import base64
import json
import math
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
MODEL = ROOT / "assets" / "models" / "tiny"
OUT = ROOT / "docs" / "visor" / "tiny_app_glb.txt"
RES = 2048


def load_rgba(path):
    img = bpy.data.images.load(str(path))
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(h, w, 4)[::-1]   # filas de arriba hacia abajo, como en la ficha


def to_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def sample(img, u, v):
    """Bilineal, con el borde estirado (repeat_disable): u, v en 0..1 desde arriba a la izquierda."""
    h, w = img.shape[:2]
    x = np.clip(u * w - 0.5, 0, w - 1.001)
    y = np.clip(v * h - 0.5, 0, h - 1.001)
    x0, y0 = x.astype(int), y.astype(int)
    fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    return ((img[y0, x0] * (1 - fx) + img[y0, x0 + 1] * fx) * (1 - fy) +
            (img[y0 + 1, x0] * (1 - fx) + img[y0 + 1, x0 + 1] * fx) * fy)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    data = json.loads((MODEL / "tiny_busto.json").read_text())
    bpy.ops.import_scene.gltf(filepath=str(MODEL / "tiny_busto.glb"))
    obj = next(o for o in bpy.context.scene.objects if o.type == "MESH")
    me = obj.data
    col_name = me.color_attributes[0].name
    uv_vis = me.uv_layers[0].name
    print("app:", obj.name, len(me.vertices), "vértices; color", col_name, "uv", uv_vis, "matriz", list(obj.matrix_world))
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bake_uv = me.uv_layers.new(name="hornear")
    me.uv_layers.active = bake_uv
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.002)
    bpy.ops.object.mode_set(mode="OBJECT")
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 1
    sc.render.bake.margin = 6
    mat = bpy.data.materials.new("hornear")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emi = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(emi.outputs[0], out.inputs["Surface"])
    target = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.new("hornear", RES, RES, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    target.image = img
    nt.nodes.active = target
    me.materials.clear()
    me.materials.append(mat)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    att = nt.nodes.new("ShaderNodeVertexColor")
    att.layer_name = col_name
    uvn = nt.nodes.new("ShaderNodeUVMap")
    uvn.uv_map = uv_vis
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uvn.outputs["UV"], sep.inputs[0])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(att.outputs["Alpha"], comb.inputs[0])
    nt.links.new(sep.outputs[0], comb.inputs[1])
    nt.links.new(sep.outputs[1], comb.inputs[2])
    maps = {}
    for key, sock in (("pos", tc.outputs["Object"]), ("nrm", geo.outputs["Normal"]),
                      ("vis", comb.outputs[0]), ("fill", att.outputs["Color"])):
        nt.links.new(sock, emi.inputs["Color"])
        bpy.ops.object.bake(type="EMIT", margin=6, use_clear=True)
        a = np.empty(RES * RES * 4, np.float32)
        img.pixels.foreach_get(a)
        maps[key] = a.reshape(RES, RES, 4)[..., :3].reshape(-1, 3).astype(np.float64)
        print("horneado:", key)
    # La cuenta del shader (sin maquillaje): p en px de la ficha (x derecha, y atrás, z arriba)
    p, n, vis, fill = maps["pos"], maps["nrm"], maps["vis"], maps["fill"]
    vis[:, 2] = 1.0 - vis[:, 2]          # el importador da vuelta la v de las UV
    nn = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    alto = float(data["alto"])
    v = data["vistas"]
    ef, ed, ei = v["frente"]["eje"], v["perfil_der"]["eje"], v["perfil_izq"]["eje"]
    af, ad, ai = v["frente"]["ancho"], v["perfil_der"]["ancho"], v["perfil_izq"]["ancho"]
    tex_f = to_lin(load_rgba(MODEL / "frente.jpg")[..., :3])
    tex_d = to_lin(load_rgba(MODEL / "perfil_der.jpg")[..., :3])
    tex_i = to_lin(load_rgba(MODEL / "perfil_izq.jpg")[..., :3])
    z2 = load_rgba(MODEL / "zonas2.png")
    u_f = (ef + p[:, 0]) / af
    v_f = (alto - p[:, 2]) / alto
    df = -nn[:, 1]
    piso = np.clip(df * data["piso_frente"][0] + data["piso_frente"][1], 0, 1) * (1 - nn[:, 0] ** 2)
    wf = (np.maximum(df, 0) ** 8 * data["prioridad_frente"] + piso) * vis[:, 0]
    y0, y1 = data["perfil_desde_y"]
    detras = np.clip((p[:, 1] - y0) / (y1 - y0), 0, 1)
    m0, m1 = data["perfil_bajo_menton"]
    cuello = 1 - smoothstep(90.0, 130.0, np.abs(p[:, 0]))
    detras = np.maximum(detras, np.clip((alto - p[:, 2] - m0) / (m1 - m0), 0, 1) * cuello)
    wd = np.maximum(-nn[:, 0], 0) ** 8 * detras * vis[:, 1]
    wi = np.maximum(nn[:, 0], 0) ** 8 * detras * vis[:, 2]
    wr = data["relleno"] + (1 - vis.max(1)) * 0.5
    top = 40.0 / alto
    vm = np.where(v_f < top, 2 * top - v_f, v_f)
    c = (sample(tex_f, u_f, vm) * wf[:, None] + sample(tex_d, (ed - p[:, 1]) / ad, vm) * wd[:, None] +
         sample(tex_i, (ei + p[:, 1]) / ai, vm) * wi[:, None] + fill * wr[:, None])
    c /= (wf + wd + wi + wr)[:, None]
    # lo que en la app no se dibuja (mira de frente, afuera de la silueta de la ficha): el color de relleno
    hole = (sample(z2[..., 3:4], u_f, v_f)[:, 0] < 0.5) & (df > 0.3)
    c[hole] = fill[hole]
    tex = bpy.data.images.new("tiny_app", RES, RES)
    px = np.concatenate([to_srgb(c).reshape(RES, RES, 3), np.ones((RES, RES, 1))], 2)
    tex.pixels.foreach_set(px.astype(np.float32).ravel())
    tex.filepath_raw = str(ROOT / "art_source" / "tiny3d" / "real" / "tiny_app.png")
    tex.file_format = "PNG"
    tex.save()
    # material sin luz (como en la app, "unshaded"): fondo con la textura -> KHR_materials_unlit
    app = bpy.data.materials.new("tiny_app")
    app.use_nodes = True
    at = app.node_tree
    at.nodes.clear()
    o2 = at.nodes.new("ShaderNodeOutputMaterial")
    bg = at.nodes.new("ShaderNodeBackground")
    ti = at.nodes.new("ShaderNodeTexImage")
    ti.image = tex
    at.links.new(ti.outputs["Color"], bg.inputs["Color"])
    at.links.new(bg.outputs[0], o2.inputs["Surface"])
    me.materials.clear()
    me.materials.append(app)
    me.uv_layers.remove(me.uv_layers[uv_vis])
    me.color_attributes.remove(me.color_attributes[col_name])
    px_scale = float(data["px"])
    obj.scale = (px_scale, px_scale, px_scale)
    glb = ROOT / "art_source" / "tiny3d" / "real" / "tiny_app.glb"
    bpy.ops.export_scene.gltf(filepath=str(glb), export_format="GLB", use_selection=True, export_apply=True,
                              export_yup=True, export_image_format="JPEG", export_texcoords=True,
                              export_normals=True, export_materials="EXPORT", export_animations=False)
    b = glb.read_bytes()
    OUT.write_text(base64.b64encode(b).decode("ascii"))
    print("exportado:", glb, round(len(b) / 1e6, 2), "MB; unlit" if b"KHR_materials_unlit" in b else "(sin unlit)")


main()
