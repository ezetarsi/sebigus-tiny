"""Tiny en 3D hecha con código (Blender 5.2), según la ficha técnica de Diseño
(art_source/diseno/RECURSOS WEB/FICHA_TÉCNICA_TINY_B.jpg).

Uso (con tools/run_limited.ps1 delante, por el límite de CPU):
  blender -b --factory-startup --python tools/tiny3d/tiny_model.py
Salida: art_source/tiny3d/tiny.blend y capturas en art_source/tiny3d/renders/.

Medidas en metros. Ejes de Blender: la cara mira hacia -Y, arriba es +Z; la derecha de
quien mira de frente es +X. Cada parte que se va a maquillar (párpados, labios, mejillas,
pestañas) es un objeto aparte para que el juego le cambie el material.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "art_source" / "tiny3d"
RENDERS = OUT / "renders"

# Colores de la ficha técnica.
HAIR, SKIN, LIPS, EYES, BROWS = "FACBA7", "FFD4C1", "FC7B73", "60B4D6", "AC654D"

# Cabeza: semiejes del elipsoide base.
HX, HY, HZ = 0.083, 0.092, 0.104
# Ojos: centro de la abertura (x, z), radios de la abertura y del globo ocular.
EYE_X, EYE_Z = 0.034, -0.006
EYE_RX, EYE_RZ_TOP, EYE_RZ_BOT = 0.022, 0.019, 0.0155
EYE_TILT = 0.10   # la punta de afuera un poquito más arriba
EYEBALL_R = 0.025
NOSE_Z, MOUTH_Z = -0.028, -0.051


def srgb(hexstr: str, a: float = 1.0) -> tuple:
    """Color hexadecimal (sRGB) a lineal, que es lo que esperan los materiales."""
    c = [int(hexstr[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c], a)


def link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


# --- Materiales ---------------------------------------------------------------

def material(name: str, color, rough=0.5, sss=0.0, coat=0.0, sheen=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except AttributeError:
        pass
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(color) if isinstance(color, str) else color
    b.inputs["Roughness"].default_value = rough
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Scale"].default_value = 0.004
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except AttributeError:
            pass
    return m


def eye_material():
    """Iris celeste con pupila y aro oscuro, pintado según la distancia al eje del ojo."""
    m = material("ojo", "FFFFFF", rough=0.08, coat=1.0)
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    length = nt.nodes.new("ShaderNodeVectorMath")
    length.operation = "LENGTH"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs["X"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Z"])
    nt.links.new(comb.outputs[0], length.inputs[0])
    nt.links.new(length.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    cr = ramp.color_ramp
    stops = [(0.0, "120c18"), (0.27, "120c18"), (0.30, "2a5f86"), (0.45, EYES), (0.58, "9ad8ee"),
             (0.63, "2d5c80"), (0.665, "2d5c80"), (0.69, "fbfbff"), (1.0, "fbfbff")]
    cr.elements[0].position, cr.elements[0].color = stops[0][0], srgb(stops[0][1])
    cr.elements[1].position, cr.elements[1].color = stops[-1][0], srgb(stops[-1][1])
    for pos, col in stops[1:-1]:
        cr.elements.new(pos).color = srgb(col)
    return m


# --- Cabeza -------------------------------------------------------------------

def bump(v: Vector, center: Vector, radius: float, offset: Vector) -> Vector:
    return offset * math.exp(-(v - center).length_squared / radius ** 2)


def shape_head(p: Vector) -> Vector:
    """Lleva un punto de la esfera unitaria a la forma de la cabeza de muñeca."""
    x, y, z = p.x * HX, p.y * HY, p.z * HZ
    t = max(0.0, -p.z)  # 0 a la altura de los ojos, 1 en la pera
    z *= 1 - 0.1 * t                                # cara más corta y redonda abajo
    x *= 1 - 0.32 * t ** 1.6                       # mandíbula que se afina
    if p.y < 0:
        y = y * 0.96 * (1 - 0.18 * t ** 2) - 0.010 * t ** 2 * -p.y   # pera un poquito adelante
    else:
        y *= 1 - 0.30 * t ** 1.4                   # nuca más fina abajo
    v = Vector((x, y, z))
    for sx in (-1, 1):                             # cachetes redondos
        v += bump(v, Vector((sx * 0.046, -0.075, -0.030)), 0.03, Vector((sx * 0.5, -1, 0)).normalized() * 0.0075)
        v += bump(v, Vector((sx * 0.032, -0.08, 0.035)), 0.022, Vector((0, -1, 0)) * 0.002)  # arco de la ceja
    v += bump(v, Vector((0, -0.09, NOSE_Z)), 0.010, Vector((0, -1, 0.2)).normalized() * 0.0065)  # nariz
    v += bump(v, Vector((0, -0.088, NOSE_Z - 0.008)), 0.008, Vector((0, -1, 0)) * 0.002)        # punta
    v += bump(v, Vector((0, -0.088, MOUTH_Z - 0.019)), 0.014, Vector((0, -1, 0)) * 0.002)       # mentón
    return v


def eye_opening(x: float, z: float, sx: int) -> float:
    """< 1 adentro de la abertura del ojo (almendra redondeada, inclinada hacia afuera)."""
    dx, dz = x - sx * EYE_X, z - EYE_Z
    a = EYE_TILT * sx
    u = dx * math.cos(a) + dz * math.sin(a)
    w = -dx * math.sin(a) + dz * math.cos(a)
    rz = EYE_RZ_TOP if w > 0 else EYE_RZ_BOT
    return math.sqrt((u / EYE_RX) ** 2 + (w / rz) ** 2)


def surface_y(verts, x: float, z: float) -> float:
    """Y de la superficie de la cara en (x, z): promedio de los vértices de adelante más cercanos."""
    near = sorted(((v.x - x) ** 2 + (v.z - z) ** 2, v.y) for v in verts if v.y < 0)[:4]
    return sum(y for _, y in near) / len(near)


def build_head():
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=160, v_segments=100, radius=1.0)
    for v in bm.verts:
        v.co = shape_head(v.co)
    face = [v.co.copy() for v in bm.verts]

    # Cuencas: lo que queda dentro de la abertura se hunde detrás del globo ocular.
    eyes = {}
    for sx in (-1, 1):
        front = surface_y(face, sx * EYE_X, EYE_Z)
        center = Vector((sx * EYE_X, front + EYEBALL_R - 0.001, EYE_Z))
        eyes[sx] = center
        for v in bm.verts:
            if v.co.y > -0.03:
                continue
            d = eye_opening(v.co.x, v.co.z, sx)
            if d < 1.25:
                k = max(0.0, min(1.0, (1.25 - d) / 0.4))
                k = k * k * (3 - 2 * k)
                dx, dz = v.co.x - center.x, v.co.z - center.z
                inside = center.y - math.sqrt(max(0.0, (EYEBALL_R + 0.002) ** 2 - dx * dx - dz * dz))
                if d < 1.0:
                    v.co.y = v.co.y + (inside + 0.004 - v.co.y) * k
                else:  # borde: el párpado se redondea sobre el ojo
                    v.co.y = v.co.y + (max(v.co.y, inside - 0.0015) - v.co.y) * k

    me = bpy.data.meshes.new("cabeza")
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    head = link(bpy.data.objects.new("cabeza", me))
    head.data.materials.append(material("piel", SKIN, rough=0.55, sss=0.25))
    head.modifiers.new("suave", "SUBSURF").levels = 1
    return head, eyes, face


def sphere(name: str, loc, scale, mat, segs=48):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=segs // 2, radius=1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    obj = link(bpy.data.objects.new(name, me))
    obj.location = loc
    obj.scale = scale if hasattr(scale, "__len__") else (scale,) * 3
    obj.data.materials.append(mat)
    return obj


def curve(name: str, pts, radii, mat, res=10, bevel_res=4):
    """Tubo suave por los puntos, con grosor variable (pelo, pestañas, cejas)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.resolution_u = res
    cu.bevel_depth = 1.0
    cu.bevel_resolution = bevel_res
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p, r in zip(sp.bezier_points, pts, radii):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
        bp.radius = r
    obj = link(bpy.data.objects.new(name, cu))
    obj.data.materials.append(mat)
    return obj


def build_eyes(eyes, face):
    eye_mat = eye_material()
    lash_mat = material("pestanas", "3a2320", rough=0.6)
    brow_mat = material("cejas", BROWS, rough=0.7)
    shine = material("brillo", "FFFFFF", rough=0.2)
    shine.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, 1, 1, 1)
    shine.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 4.0
    for sx, c in eyes.items():
        side = "der" if sx > 0 else "izq"
        sphere(f"ojo_{side}", c, EYEBALL_R, eye_mat)
        front = c.y - EYEBALL_R
        sphere(f"brillo_{side}", (c.x - 0.006, front - 0.0005, c.z + 0.007), 0.0033, shine, 16)
        sphere(f"brillo2_{side}", (c.x + 0.006, front + 0.0002, c.z - 0.006), 0.0016, shine, 12)

        # Pestañas: siguen el borde de arriba de la abertura y terminan en una colita hacia afuera.
        pts, radii = [], []
        a = EYE_TILT * sx
        for i in range(13):
            k = i / 12  # 0 = punta de adentro, 1 = punta de afuera
            u = sx * -math.cos(math.pi * k) * EYE_RX * 1.03
            w = math.sin(math.pi * k) * EYE_RZ_TOP * 1.06
            x = sx * EYE_X + u * math.cos(a) - w * math.sin(a)
            z = EYE_Z + u * math.sin(a) + w * math.cos(a)
            pts.append(Vector((x, surface_y(face, x, z) - 0.0014, z)))
            radii.append(0.0010 + 0.0019 * math.sin(math.pi * min(1.0, 0.25 + k * 0.85)))
        pts.append(pts[-1] + Vector((sx * 0.006, -0.002, 0.0045)))  # colita hacia afuera
        radii.append(0.0005)
        curve(f"pestanas_{side}", pts, radii, lash_mat)

        # Cejas: arco suave, más grueso adentro.
        pts, radii = [], []
        for i in range(9):
            k = i / 8
            x = sx * (0.017 + 0.038 * k)
            z = EYE_Z + 0.027 + 0.005 * math.sin(math.pi * min(1.0, k * 1.2)) - 0.003 * k
            pts.append(Vector((x, surface_y(face, x, z) - 0.0007, z)))
            radii.append(0.0026 * (1 - 0.55 * k))
        curve(f"ceja_{side}", pts, radii, brow_mat)


def build_mouth(face):
    lip_mat = material("labios", LIPS, rough=0.35, sss=0.2)
    y = surface_y(face, 0, MOUTH_Z)
    for name, z, sc, smile in (("labio_sup", MOUTH_Z + 0.0032, (0.0125, 0.004, 0.0032), 0.10),
                               ("labio_inf", MOUTH_Z - 0.0036, (0.0105, 0.0045, 0.0038), 0.06)):
        lip = sphere(name, (0, y + 0.0012, z), sc, lip_mat, 32)
        for v in lip.data.vertices:  # sonrisa: las puntas suben un poco
            v.co.z += smile * v.co.x ** 2 * 6


def build_neck():
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=0.031, radius2=0.029, depth=0.14)
    me = bpy.data.meshes.new("cuello")
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    neck = link(bpy.data.objects.new("cuello", me))
    neck.location = (0, 0.012, -0.135)
    neck.data.materials.append(bpy.data.materials["piel"])


# --- Pelo ---------------------------------------------------------------------

def build_hair(face):
    import random
    rnd = random.Random(7)
    base = srgb(HAIR)
    mats = [material(f"pelo_{i}", tuple(min(1.0, c * f) for c in base[:3]) + (1,), rough=0.42, sheen=0.4, coat=0.15)
            for i, f in enumerate((0.82, 0.92, 1.0, 1.08))]

    # Casco: la cabeza un poco inflada, sin la cara.
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=64, radius=1.0)
    for v in bm.verts:
        v.co = shape_head(v.co) * 1.07 + Vector((0, 0.004, 0.008))
    cut = [v for v in bm.verts if (v.co.y < -0.02 and (v.co.x / 0.074) ** 2 + ((v.co.z + 0.02) / 0.088) ** 2 < 1)
           or v.co.z < -0.075]
    bmesh.ops.delete(bm, geom=cut, context="VERTS")
    me = bpy.data.meshes.new("pelo_casco")
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    cap = link(bpy.data.objects.new("pelo_casco", me))
    cap.data.materials.append(mats[2])
    cap.modifiers.new("suave", "SUBSURF").levels = 1

    # Mechones largos y ondulados alrededor de la cabeza (menos adelante, donde está la cara).
    for i in range(90):
        phi = math.radians(rnd.uniform(78, 282))            # 0 = adelante: la cara queda libre
        out = Vector((math.sin(phi), -math.cos(phi), 0))
        tang = Vector((math.cos(phi), math.sin(phi), 0))
        root = Vector((0.03 * math.sin(phi), -0.03 * math.cos(phi) + 0.01, 0.112))
        tip_z = rnd.uniform(-0.34, -0.25)
        pts, radii = [root, out * 0.064 + Vector((0, 0.008, 0.094))], [0.005, 0.009]
        z, k = 0.04, 0
        wave = rnd.uniform(0, math.tau)
        while z > tip_z:
            spread = 0.090 + 0.028 * max(0.0, (0.0 - z) / 0.34)
            off = tang * 0.009 * math.sin(wave + k * 1.9) + out * 0.005 * math.cos(wave + k * 1.9)
            pts.append(out * spread + off + Vector((0, 0.012, z)))
            f = (z - tip_z) / (0.04 - tip_z)
            radii.append(0.003 + 0.0085 * min(1.0, f * 1.6))
            z -= 0.035
            k += 1
        pts.append(out * (spread + 0.004) + Vector((0, 0.006, tip_z)) + tang * 0.01 * math.sin(wave + k * 1.9))
        radii.append(0.0025)
        curve(f"mechon_{i:02d}", pts, radii, mats[rnd.randrange(4)], res=8)

    # Flequillo: gran onda de costado, de la raya (a la derecha) hacia la izquierda.
    for j in range(5):
        dz, dy = -0.006 * j, 0.002 * j
        pts = [Vector((0.028 - 0.004 * j, -0.03, 0.112 + dz)), Vector((0.006, -0.083 + dy, 0.090 + dz)),
               Vector((-0.032, -0.09 + dy, 0.072 + dz)), Vector((-0.066, -0.074 + dy, 0.046 + dz)),
               Vector((-0.088, -0.045, 0.005 + dz)), Vector((-0.097, -0.022, -0.06)),
               Vector((-0.104, -0.012, -0.14 + dz)), Vector((-0.11, -0.008, -0.24))]
        radii = [0.006, 0.012, 0.013, 0.012, 0.011, 0.010, 0.008, 0.003]
        curve(f"flequillo_{j}", pts, radii, mats[(j + 1) % 4], res=12)
    for j in range(3):
        pts = [Vector((0.03, -0.03, 0.112 - 0.004 * j)), Vector((0.058, -0.072, 0.075 - 0.006 * j)),
               Vector((0.083, -0.055, 0.02 - 0.006 * j)), Vector((0.097, -0.024, -0.06)),
               Vector((0.106, -0.012, -0.16)), Vector((0.112, -0.008, -0.25))]
        radii = [0.006, 0.011, 0.011, 0.010, 0.008, 0.003]
        curve(f"lado_{j}", pts, radii, mats[j % 4], res=12)


# --- Escena y capturas --------------------------------------------------------

def light(name, kind, loc, energy, size=0.5, target=Vector((0, 0, 0))):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    if kind == "AREA":
        ld.size = size
    ob = link(bpy.data.objects.new(name, ld))
    ob.location = loc
    ob.rotation_euler = (target - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def render(views: dict, prefix: str, target_z=0.0, distance=0.75, lens=85):
    sc = bpy.context.scene
    if "pivote" not in bpy.data.objects:
        setup_scene()
    pivot, cam = bpy.data.objects["pivote"], bpy.data.objects["camara"]
    pivot.location = (0, 0, target_z)
    cam.data.lens = lens
    cam.location = (0, -distance, 0)
    RENDERS.mkdir(parents=True, exist_ok=True)
    for name, angle in views.items():
        pivot.rotation_euler = (0, 0, math.radians(angle))
        sc.render.filepath = str(RENDERS / f"{prefix}_{name}.png")
        bpy.ops.render.render(write_still=True)


def setup_scene():
    sc = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            sc.render.engine = eng
            break
        except TypeError:
            continue
    sc.render.resolution_x, sc.render.resolution_y = 640, 760
    sc.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("fondo")
    sc.world = world
    try:
        world.use_nodes = True
    except AttributeError:
        pass
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = srgb("f6cde2")
    bg.inputs[1].default_value = 0.6
    light("luz", "AREA", (-0.5, -0.9, 0.5), 15, 0.8)
    light("relleno", "AREA", (0.7, -0.6, 0.0), 6, 1.0)
    light("contra", "AREA", (0.2, 0.8, 0.5), 12, 0.6)

    pivot = link(bpy.data.objects.new("pivote", None))
    cam = link(bpy.data.objects.new("camara", bpy.data.cameras.new("camara")))
    cam.parent = pivot
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.camera = cam


def main() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    head, eyes, face = build_head()
    build_eyes(eyes, face)
    build_mouth(face)
    build_neck()
    build_hair(face)
    OUT.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "tiny.blend"))
    render({"frente": 0, "tres_cuartos": 35, "perfil": 90, "espalda": 180}, "cabeza", target_z=-0.02, distance=0.95)
    render({"cara": 0}, "cabeza", target_z=0.0, distance=0.45)


if __name__ == "__main__":
    main()
    sys.exit(0)
