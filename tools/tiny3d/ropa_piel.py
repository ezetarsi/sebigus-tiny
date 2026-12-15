r"""Variantes de la textura del cuerpo de Tiny (Meshy 4) para vestirla. El cuerpo trae pintados un top y un short
blancos: debajo de una prenda con otro escote, el blanco asoma. Acá se repinta la textura (no la malla):
  piel       el top pasa a piel (el color de la piel de verdad más cercana, punto por punto): para los vestidos;
  galaxia    además, el short pasa a una calza lila (debajo del vestido galaxia);
  bailarina  además, el short y las piernas pasan a medias rosadas y los pies a zapatillas de punta pintadas.
  TINY_MODELO=4  tools\run_limited.ps1 <blender> -b -t 4 --factory-startup --python tools\tiny3d\ropa_piel.py
Entrada: art_source/tiny3d/meshy4/tiny_meshy4_corre.glb. Salida: art_source/ropa3d/textura_<variante>.png (la misma
textura de 2048 px, con el mismo UV). Qué es cada texel se decide por su color (blanco = tela), por dónde cae en el
cuerpo (el punto de la superficie que le toca, sacado del UV de cada triángulo) y por la zona del esqueleto a la que
pertenece su triángulo (brazos y manos, piernas y pies, o lo demás).
"""
import os
from pathlib import Path

import bpy
import numpy as np
from mathutils import kdtree

MODELO = os.environ.get("TINY_MODELO", "4")
ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "art_source" / "tiny3d" / f"meshy{MODELO}" / f"tiny_meshy{MODELO}_corre.glb"
OUT = ROOT / "art_source" / "ropa3d"
TOP = (1.05, 1.34)          # m: entre qué alturas está el top
SHORT = (0.62, 1.04)        # ...y el short
TIGHTS = np.array([0.93, 0.745, 0.785])      # medias (sRGB, de la imagen "vestida" de la bailarina)
SHOE = np.array([0.975, 0.64, 0.71])         # zapatillas de punta
SHOE_Z = 0.052              # m: hasta dónde sube la zapatilla
CALZA = np.array([0.60, 0.50, 0.84])         # el short debajo del vestido galaxia: lila, como el vestido


def raster(uv, xyz, w, h):
    """El punto del cuerpo que le toca a cada texel (NaN donde no hay ninguno) y su triángulo (-1 si no hay).
    uv: (triángulos, 3, 2); xyz: (t, 3, 3)."""
    P = np.full((h, w, 3), np.nan, np.float32)
    T = np.full((h, w), -1, np.int32)
    px = uv * np.array([w, h]) - 0.5
    for t in range(len(px)):
        (x0, y0), (x1, y1), (x2, y2) = px[t]
        xa, xb = max(int(np.floor(min(x0, x1, x2))), 0), min(int(np.ceil(max(x0, x1, x2))), w - 1)
        ya, yb = max(int(np.floor(min(y0, y1, y2))), 0), min(int(np.ceil(max(y0, y1, y2))), h - 1)
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if xb < xa or yb < ya or abs(den) < 1e-12:
            continue
        xs, ys = np.meshgrid(np.arange(xa, xb + 1), np.arange(ya, yb + 1))
        l0 = ((y1 - y2) * (xs - x2) + (x2 - x1) * (ys - y2)) / den
        l1 = ((y2 - y0) * (xs - x2) + (x0 - x2) * (ys - y2)) / den
        l2 = 1 - l0 - l1
        m = (l0 >= -0.03) & (l1 >= -0.03) & (l2 >= -0.03)
        if m.any():
            P[ys[m], xs[m]] = l0[m, None] * xyz[t, 0] + l1[m, None] * xyz[t, 1] + l2[m, None] * xyz[t, 2]
            T[ys[m], xs[m]] = t
    return P, T


def hsv(rgb):
    mx, mn = rgb.max(-1), rgb.min(-1)
    d = mx - mn
    s = np.where(mx > 0, d / np.maximum(mx, 1e-9), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hh = np.where(mx == r, ((g - b) / np.maximum(d, 1e-9)) % 6, np.where(mx == g, (b - r) / np.maximum(d, 1e-9) + 2, (r - g) / np.maximum(d, 1e-9) + 4))
    return hh * 60, s, mx


def pad(img, done, covered, n=4):
    """Lleva los colores nuevos al relleno de alrededor (fuera de las islas del UV), para que no asome el viejo."""
    filled = done.copy()
    for _ in range(n):
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            src = np.roll(filled, (dy, dx), (0, 1))
            m = src & ~covered & ~filled
            img[m] = np.roll(img, (dy, dx), (0, 1))[m]
            filled |= m
    return img


def regions(body, tris):
    """De qué parte del cuerpo es cada triángulo, por el hueso que más pesa en sus vértices: 1 = brazos y manos,
    2 = piernas y pies, 0 = lo demás (torso, hombros, cuello, cabeza). Por color solo no alcanza: los dedos cuelgan
    pegados al short y los muslos, y con un límite de ancho las manos salían pintadas de media."""
    names = [g.name for g in body.vertex_groups]
    kind = np.array([1 if n.endswith(("Arm", "Hand")) and not n.endswith("HalfArm") else 2 if n.endswith(("Leg", "Foot", "ToeBase")) else 0
                     for n in names], np.int8)        # (el hueso de media rotación del hombro, "HalfArm", cuenta como torso)
    dom = np.zeros(len(body.data.vertices), np.int64)
    for v in body.data.vertices:
        if len(v.groups):
            dom[v.index] = max(v.groups, key=lambda e: e.weight).group
    k = kind[dom][tris]
    return np.where((k[:, 0] == k[:, 1]) | (k[:, 0] == k[:, 2]), k[:, 0], k[:, 1])


def tree(P, ys, xs, step=1):
    ys, xs = ys[::step], xs[::step]
    kd = kdtree.KDTree(len(ys))
    for i in range(len(ys)):
        kd.insert(P[ys[i], xs[i]], i)
    kd.balance()
    return kd, ys, xs


def near(kd, P, mask):
    """Distancia (m, en el cuerpo) de cada texel de la máscara al punto más cercano del árbol."""
    ys, xs = np.nonzero(mask)
    return ys, xs, np.array([kd.find(P[yy, xx])[2] for yy, xx in zip(ys, xs)])


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(SRC))
    sc = bpy.context.scene
    arm = next(o for o in sc.objects if o.type == "ARMATURE")
    arm.animation_data.action = None
    arm.data.pose_position = "REST"
    bpy.context.view_layer.update()
    body = sc.objects["char1"]
    me = body.data
    me.calc_loop_triangles()
    V = np.array([body.matrix_world @ v.co for v in me.vertices])
    uvl = me.uv_layers.active.data
    tris = np.array([t.vertices[:] for t in me.loop_triangles])
    uv = np.array([[uvl[l].uv[:] for l in t.loops] for t in me.loop_triangles])
    img = next(n.image for m in me.materials for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image
               and any(l.to_socket.name == "Base Color" for l in n.outputs[0].links))
    w, h = img.size
    tex = np.array(img.pixels[:], np.float32).reshape(h, w, 4)[..., :3].copy()
    P, TI = raster(uv, V[tris], w, h)
    covered = TI >= 0
    reg = np.where(covered, regions(body, tris)[np.maximum(TI, 0)], -1)
    arm_t, leg_t = reg == 1, reg == 2
    z, x = np.nan_to_num(P[..., 2], nan=-9), np.nan_to_num(P[..., 0], nan=9)
    hue, sat, val = hsv(tex)
    white = covered & (sat < 0.16) & (val > 0.5)
    skin = covered & (sat > 0.2) & (sat < 0.6) & ((hue < 15) | (hue > 340)) & (val > 0.45)
    top = white & (z > TOP[0]) & (z < TOP[1]) & (np.abs(x) < 0.19)
    short = white & ~arm_t & (z > SHORT[0]) & (z < SHORT[1])
    print(f"textura {w}x{h}: cubierta {covered.mean():.2f}; tela blanca {int(white.sum())} texels (top {int(top.sum())}, short {int(short.sum())}); "
          f"piel {int(skin.sum())}; de brazos {int(arm_t.sum())}, de piernas {int(leg_t.sum())}")
    # 1. piel: cada texel del top toma el color de la piel de verdad más cercana (en el cuerpo, no en la textura).
    # También se repinta TODO lo que queda pegado al top (a menos de EDGE), sea piel o no: ahí la textura trae el
    # borde de la tela (la piel más clara y lavada, y una línea de sombra que no es ni blanca ni color piel). Tomado
    # de referencia dejaba el top de otro tono; sin repintar, quedaba la línea donde terminaba
    EDGE = 0.010
    kt, _ty, _tx = tree(P, *np.nonzero(top), step=4)
    cand = covered & ~top & (z > TOP[0] - 0.03) & (z < TOP[1] + 0.03) & (np.abs(x) < 0.21)
    cy, cx, dist = near(kt, P, cand)
    close = np.zeros_like(top)
    close[cy[dist < EDGE], cx[dist < EDGE]] = True
    far = np.ones_like(top)
    far[cy[dist < 1.5 * EDGE], cx[dist < 1.5 * EDGE]] = False
    ref = skin & far & (sat > 0.26) & (z > 0.95) & (z < 1.42)
    ys, xs = np.nonzero(ref)
    kd, ys, xs = tree(P, ys, xs, step=max(len(ys) // 60000, 1))
    col = tex[ys, xs]
    piel = tex.copy()
    done = top | close
    ry, rx = np.nonzero(done)
    for i in range(len(ry)):
        found = kd.find_n(P[ry[i], rx[i]], 16)
        wgt = np.array([1.0 / (d + 0.015) ** 2 for _c, _j, d in found])
        piel[ry[i], rx[i]] = (col[[j for _c, j, _d in found]] * wgt[:, None]).sum(0) / wgt.sum()
    piel = pad(piel, done, covered)
    save(piel, w, h, "piel")
    print(f"piel: {int(top.sum())} texels del top repintados y {int(close.sum())} pegados a su borde; referencia: {len(ys)} texels de piel")
    # 2. bailarina: medias (el short y las piernas enteras) y zapatillas, con el sombreado que ya tenía cada texel.
    # Las piernas van por zona del esqueleto, no por color: así entran también las costuras y las rayitas de la
    # textura (que no son ni piel ni blanco y quedaban sin pintar: una línea donde terminaba el short), y las manos no
    lum = tex @ np.array([0.299, 0.587, 0.114])
    legskin = skin & leg_t & (z > SHOE_Z)
    ks, _sy, _sx = tree(P, *np.nonzero(short), step=6)
    kl, _ly, _lx = tree(P, *np.nonzero(legskin), step=6)
    # lo que rodea al short y no es piel (su costura, la sombra de la cintura y del dobladillo): también es media
    loose = covered & ~arm_t & ~short & ~skin & ~leg_t & (z > SHORT[0] - 0.03) & (z < SHORT[1] + 0.02)
    oy, ox, od = near(ks, P, loose)
    seam = np.zeros_like(top)
    seam[oy[od < 0.006], ox[od < 0.006]] = True
    # 2b. galaxia: como "piel", y el short pasa al lila del vestido (una calza). Con la falda en movimiento (un
    # salto, una caída) el short se ve, y donde la tela apoya en la cola un blanco que asoma se nota mucho
    gal = piel.copy()
    kg = np.ones((h, w), np.float32)
    kg[short] = np.clip((lum[short] / np.median(lum[short])) ** 0.8, 0.75, 1.1)
    gal[short | seam] = np.clip(CALZA[None] * kg[short | seam][:, None], 0, 1)
    gal = pad(gal, done | short | seam, covered)
    save(gal, w, h, "galaxia")
    print(f"galaxia: calza lila, {int((short | seam).sum())} texels")
    tights = short | seam | (covered & leg_t & (z > SHOE_Z))
    k = np.ones((h, w), np.float32)
    k[short] = np.clip((lum[short] / np.median(lum[short])) ** 0.5, 0.9, 1.05)     # (del short, solo el sombreado grueso:
                                                                                    # trae pintadas costuras y rayitas)
    k[legskin] = (lum[legskin] / np.median(lum[legskin])) ** 0.9
    # junto al borde de abajo del short (hasta 1,5 cm de cada lado, y de ahí se va hasta los 3 cm) el sombreado se
    # aplana: ahí la textura trae pintado el dobladillo, con su costura unos milímetros más arriba
    band = tights & (z > SHORT[0] - 0.06) & (z < SHORT[0] + 0.12)
    by, bx, d1 = near(ks, P, band)
    _y, _x, d2 = near(kl, P, band)
    flat = np.clip((0.03 - np.maximum(d1, d2)) / 0.015, 0, 1)
    k[by, bx] = k[by, bx] * (1 - flat) + np.clip(k[by, bx], 0.98, 1.02) * flat
    bai = piel.copy()
    tone = np.median(tex[legskin], axis=0)          # la piel de las piernas: las medias dejan ver un poco de piel
    bai[tights] = 0.2 * tone[None] + 0.8 * np.clip(TIGHTS[None] * k[tights][:, None], 0, 1)
    shoe = covered & leg_t & (z <= SHOE_Z)
    ksh = np.ones(int(shoe.sum()), np.float32)
    sk = skin[shoe]
    ksh[sk] = (lum[shoe][sk] / np.median(lum[shoe][sk])) ** 0.8
    bai[shoe] = np.clip(SHOE[None] * ksh[:, None], 0, 1)
    bai = pad(bai, done | tights | shoe, covered)
    save(bai, w, h, "bailarina")
    print(f"bailarina: medias {int(tights.sum())} texels (short {int(short.sum())}, costuras {int(seam.sum())}, piernas {int((tights & leg_t).sum())}; "
          f"aplanados junto al dobladillo {int((flat > 0.5).sum())}), zapatillas {int(shoe.sum())}")


def save(rgb, w, h, name):
    out = bpy.data.images.new("cuerpo_" + name, w, h, alpha=False)
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = rgb
    out.pixels.foreach_set(px.ravel())
    out.filepath_raw = str(OUT / f"textura_{name}.png")
    out.file_format = "PNG"
    out.save()


if __name__ == "__main__":
    main()
