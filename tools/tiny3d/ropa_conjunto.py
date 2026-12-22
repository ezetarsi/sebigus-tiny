r"""Tiny (Meshy 4) vestida y en movimiento: arma el conjunto de un look con las prendas y el calzado ya ajustados
(ropa_ajuste.py, ropa_calzado.py), le pone física a la falda (ropa_fisica.py) y lo exporta con todas las animaciones.
En Blender; gratis.
  ROPA_LOOK=galaxia  tools\run_limited.ps1 <blender> -b -t 4 --factory-startup --python tools\tiny3d\ropa_conjunto.py
Qué hace:
  1. carga a Tiny con sus animaciones, la textura del cuerpo del look y sin el relieve del top (ropa_cuerpo.py);
  2. trae cada prenda ajustada y la cuelga del esqueleto de Tiny;
  3. calzado: saca del cuerpo lo que queda adentro (pie y tobillo) y le suma a cada bota un hueso para la punta
     ("bota_punta_L/R", hijo del pie, en la bola del pie de la bota), que copia el giro de los dedos de Tiny;
  4. brazos ("brazos" en el look): Tiny cuelga los brazos pegados al cuerpo y con un tutú las manos quedaban metidas
     en el tul. En cada cuadro de cada animación los brazos se abren desde el hombro lo justo para que el antebrazo
     y la mano pasen por afuera del tutú (nada si ya pasan), suavizado entre cuadros;
  5. falda: cadenas de huesos alrededor de la cintura, pesos, y el balanceo simulado y horneado en cada animación;
  6. exporta art_source/ropa3d/<look>/tiny_<look>_corre.glb y su base64 para el visor (docs/visor/
     tiny_meshy4_<look>_glb.txt y _2, _3...: cada archivo publicado no puede pasar de 16 MB; la página los junta).
Skins de la Carrera (ROPA_SKIN=1): en vez del modelo entero exporta solo las prendas y el calzado con el esqueleto
(con sus huesos de falda o de punta) y las animaciones -> <look>/skin_<look>.glb. En el juego, esa escena le presta su
esqueleto y sus animaciones al cuerpo y al pelo de la Tiny de siempre (scripts/carrera/carrera_tiny.gd), así cada
conjunto pesa unos pocos MB y no 20. Además escribe <look>/skin_<look>_mascara.png (qué parte del cuerpo queda
escondida dentro del calzado, en el UV del cuerpo: el juego no la dibuja), <look>/skin_<look>.json (la textura del
cuerpo que lleva, cuánto la levanta el calzado) y <look>/skin_mini.png (la miniatura para elegirla). Con
ROPA_ACCIONES=correr,valla,espera,festejo,quieta quedan solo esas animaciones (las que usa la Carrera).
Maquillaje (ROPA_MAQ=1, con ROPA_ACCIONES=quieta): ahí Tiny es una malla quieta, sin esqueleto
(assets/models/tiny_meshy4/tiny_busto.glb, en px de la ficha). Exporta las prendas y el calzado ya puestos, quietos y
en el espacio de ese modelo -> <look>/maq_<look>.glb (con el color y el relieve de la tela), la máscara del cuerpo en
el UV de ese modelo -> <look>/maq_<look>_mascara.png, y <look>/maq_<look>.json. Los brazos no se abren (el cuerpo del
Maquillaje no se mueve): la falda se asienta con los brazos donde están. Ver export_makeup.
Variables: ROPA_SOLO=<acción> (simula solo esa), ROPA_SIN_FISICA=1, ROPA_VISTAS=<acción>:<cuadros>,... (renderiza esos
cuadros en ROPA_VISTAS_DIR, para probar un cambio sin exportar; para láminas y GIF del conjunto ya exportado está
ropa_gif.py), ROPA_VISTAS_CERCA=1, ROPA_SIN_EXPORTAR=1.
"""
import base64
import json
import math
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshy_pelo4 as mp  # noqa: E402
import ropa_fisica as rf  # noqa: E402
from ropa_cuerpo import (OUT, ROOT, base_image, body_trees, coords, hide_below, load_body, nearest, pose_a, render,  # noqa: E402
                         smoothstep, taper_legs, unit, world_mesh)

MAQ = bool(os.environ.get("ROPA_MAQ"))
SKIN = bool(os.environ.get("ROPA_SKIN")) or MAQ
BUSTO = ROOT / "assets" / "models" / "tiny_meshy4" / "tiny_busto.glb"

LOOK = os.environ.get("ROPA_LOOK", "galaxia")
D = OUT / LOOK
TXT = ROOT / "docs" / "visor" / f"tiny_meshy4_{LOOK}_glb.txt"
LIMIT = 15_500_000
# por look: "cuerpo" (textura del cuerpo), "prendas" y "calzado" (carpetas de art_source/ropa3d), "brazos" (abrirlos
# para que no atraviesen la falda: margen en cm y tope en grados) y "falda" (la física). De la falda: "prenda",
# "cadenas" y "huesos" por cadena, "padre" (el hueso del que cuelga), "forma" y "ancla" (Hz, en la cintura y en el
# ruedo: el resorte que le da forma a cada tramo y el que la lleva a su lugar rígido), "zeta" (amortiguación), "aire"
# (1/s: freno del aire), "peso" (cuánto busca la vertical si la cadera se inclina), "cae" (cuánto cae con la cadera
# en un salto), "margen" (cm: a qué distancia de la piel se frena la cadena, que baja por la cara de adentro de la
# tela; donde en la pose de referencia ya estaba más cerca, queda "suelta" cm más lejos que en ella; contra los
# brazos, "brazo" cm más), "banda" (cuánto se pueden acercar o alejar dos
# cadenas vecinas), "remolino" (cm/s2: aleteo del ruedo) y "pareja" (en cada paso, cuánto se acerca lo que se apartó
# cada masa al promedio de sus vecinas: la tela se mueve pareja alrededor y no se frunce) y "doblez" (en cada pasada,
# cuánto vuelve cada articulación a la curva de reposo entre la de arriba y la de abajo: la falda no se quiebra en
# seco) y "sube" (cuánto puede apuntar hacia arriba un tramo, en partes de su largo: 0,2 = unos 12 grados sobre la
# horizontal; la falda no se da vuelta)
OUTFITS = {
    "galaxia": {"cuerpo": "galaxia", "prendas": ["galaxia"], "calzado": "botas_galaxia",
                "falda": {"prenda": "galaxia", "cadenas": 24, "huesos": 6, "padre": "Hips", "forma": (3.0, 1.8), "ancla": (1.2, 0.9),
                          "zeta": (0.9, 0.7), "aire": (0.5, 1.4), "peso": 0.8, "cae": 1.0, "margen": 1.2, "suelta": 0.4, "brazo": 1.5, "banda": (0.8, 1.04),
                          "remolino": 8.0, "pareja": 0.12, "doblez": 0.25, "sube": 0.2}},
    "bailarina": {"cuerpo": "bailarina", "prendas": ["bailarina"], "brazos": {"margen": 2.0, "tope": 50.0},
                  "falda": {"prenda": "bailarina", "cadenas": 24, "huesos": 4, "padre": "Hips", "forma": (3.5, 2.0), "ancla": (1.3, 0.7),
                            "zeta": (0.45, 0.35), "aire": (0.8, 2.0), "peso": 0.5, "cae": 1.0, "margen": 1.2, "suelta": 0.4, "brazo": 1.5, "banda": (0.85, 1.04),
                            "remolino": 6.0, "pareja": 0.12, "doblez": 0.35, "sube": 0.3}},
    # Skins de la Carrera (se exportan con ROPA_SKIN=1): la deportiva es Tiny como vino, con las zapatillas
    "deportiva": {"cuerpo": None, "prendas": [], "calzado": "zapatillas", "visor": False},
    # ("cubre": el conjunto tapa casi todo el cuerpo; lo tapado no se dibuja, ver body_mask)
    "adventure": {"cuerpo": None, "prendas": ["adventure"], "calzado": "zapatillas", "visor": False, "cubre": True},
    # ("aclara": las botas son las del galaxia en un tono más claro, casi blanco tornasolado, como en el dibujo)
    # LUCY_TEEN: suéter holgado con mangas y pollera en una pieza. "sin_mangas": la pollera son solo los vértices que
    # no siguen a los brazos (las mangas cuelgan a su altura); "cubre_desde_cintura": lo que tapa el suéter no se
    # dibuja, pero las piernas debajo de la pollera sí (se ven cuando la pollera vuela)
    "lucy": {"cuerpo": "galaxia", "prendas": ["lucy"], "calzado": "zapatillas_lila", "visor": False, "cubre": True,
             "cubre_desde_cintura": True, "brazos": {"margen": 4.0, "tope": 30.0}, "plancha": True,
             "falda": {"prenda": "lucy", "sin_mangas": True, "cadenas": 24, "huesos": 5, "padre": "Hips", "forma": (3.0, 1.8),
                       "ancla": (1.2, 0.9), "zeta": (0.9, 0.7), "aire": (0.5, 1.4), "peso": 0.8, "cae": 1.0, "margen": 1.2,
                       "suelta": 0.4, "brazo": 3.5, "banda": (0.8, 1.04), "remolino": 8.0, "pareja": 0.12, "doblez": 0.25,
                       "sube": 0.2}},
    "color": {"cuerpo": "galaxia", "prendas": ["color"], "calzado": "botas_galaxia", "visor": False,
              "aclara": {"hacia": (0.95, 0.92, 1.0), "cuanto": 0.5},
              "falda": {"prenda": "color", "cadenas": 24, "huesos": 5, "padre": "Hips", "forma": (3.2, 2.0), "ancla": (1.2, 0.9),
                        "zeta": (0.8, 0.6), "aire": (0.5, 1.4), "peso": 0.7, "cae": 1.0, "margen": 1.2, "suelta": 0.4, "brazo": 1.5,
                        "banda": (0.82, 1.04), "remolino": 7.0, "pareja": 0.12, "doblez": 0.3, "sube": 0.25}},
}
CFG = OUTFITS[LOOK]


def retime(arm):
    """Las acciones, todas a cuadros enteros desde el 0 (como meshy_pelo4.load). Devuelve (acciones, cuadros de cada una)."""
    acts = [a for a in bpy.data.actions
            if len({round(kp.co.x, 4) for fc in mp.action_fcurves(a) for kp in fc.keyframe_points}) >= 2]
    while arm.animation_data.nla_tracks:
        arm.animation_data.nla_tracks.remove(arm.animation_data.nla_tracks[0])
    periods = {}
    for a in acts:
        fcs = mp.action_fcurves(a)
        kx = np.array([kp.co.x for fc in fcs for kp in fc.keyframe_points])
        k0, k1 = float(kx.min()), float(kx.max())
        step = float(np.min(np.diff(np.unique(np.round(kx, 4)))))
        for fc in fcs:
            for kp in fc.keyframe_points:
                for p in (kp.co, kp.handle_left, kp.handle_right):
                    p.x = round((p.x - k0) / step, 4)
            fc.update()
        periods[a.name] = int(round((k1 - k0) / step))
    print("acciones (cuadros):", periods)
    return acts, periods


def attach(sc, arm, name):
    """Trae una prenda ajustada (<name>/prenda_ajustada.glb) y la cuelga del esqueleto de Tiny (el .glb trae una copia
    del esqueleto, con los mismos huesos: se descarta)."""
    before, had = set(sc.objects), set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=str(OUT / name / "prenda_ajustada.glb"))
    new = [o for o in sc.objects if o not in before]
    mesh = max((o for o in new if o.type == "MESH"), key=lambda o: len(o.data.vertices))
    world = mesh.matrix_world.copy()
    mesh.parent = arm
    mesh.matrix_parent_inverse = arm.matrix_world.inverted()
    mesh.matrix_world = world
    for mo in mesh.modifiers:
        if mo.type == "ARMATURE":
            mo.object = arm
    for o in new:
        if o is not mesh:
            bpy.data.objects.remove(o, do_unlink=True)
    for a in [a for a in bpy.data.actions if a not in had]:       # (por si el .glb trajera alguna)
        bpy.data.actions.remove(a)
    mesh.name = mesh.data.name = "prenda_" + name
    return mesh


def to_arm(arm, P):
    """Puntos del mundo (m) al espacio del esqueleto (cm)."""
    M = mp.mat(arm.matrix_world.inverted())
    return np.asarray(P) @ M[:3, :3].T + M[:3, 3]


def toe_bones(arm, shoes, info, acts, periods):
    """Un hueso por bota para la punta: copia del hueso de los dedos de Tiny (misma orientación, hijo del pie), pero
    en la bola del pie de la bota (el pie de Tiny va apoyado de plano y la bota es de taco: su punta dobla más abajo
    y más atrás). Pesos: lo que queda delante de esa línea. En cada acción copia el giro de los dedos."""
    pairs = []
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    ebs = arm.data.edit_bones
    for side in ("Left", "Right"):
        src = ebs[side + "ToeBase"]
        eb = ebs.new("bota_punta_" + side[0])
        head = to_arm(arm, [info["pies"][side]["punta"]])[0]
        eb.head = head.tolist()
        eb.tail = (head + np.array(src.tail - src.head)).tolist()
        eb.roll = src.roll
        eb.parent = ebs[side + "Foot"]
        eb.use_connect = False
        pairs.append((side, side + "ToeBase", eb.name))
    bpy.ops.object.mode_set(mode="OBJECT")
    P = coords(shoes) @ np.array(shoes.matrix_world)[:3, :3].T + np.array(shoes.matrix_world)[:3, 3]
    moved = 0
    for side, _src, dst in pairs:
        foot = shoes.vertex_groups.get(side + "Foot")
        if foot is None:
            continue
        piv, d = np.array(info["pies"][side]["punta"]), np.array(info["pies"][side]["hacia"])
        t = smoothstep(-0.012, 0.012, (P - piv) @ d) * (P[:, 2] < piv[2] + 0.07)
        g = shoes.vertex_groups.new(name=dst)
        for v in shoes.data.vertices:
            w = next((e.weight for e in v.groups if e.group == foot.index), 0.0)
            if w > 0 and t[v.index] > 0.01:
                g.add([v.index], float(w * t[v.index]), "REPLACE")
                foot.add([v.index], float(w * (1 - t[v.index])), "REPLACE")
                moved += 1
    for _side, src, dst in pairs:
        arm.pose.bones[dst].rotation_mode = "QUATERNION"
    for a in acts:
        mp.use_action(arm, a)
        for _side, src, dst in pairs:
            fcs = {fc.array_index: fc for fc in mp.action_fcurves(a) if fc.data_path == f'pose.bones["{src}"].rotation_quaternion'}
            if len(fcs) < 4:
                continue
            pb, last = arm.pose.bones[dst], None
            for f in range(periods[a.name] + 1):
                q = Quaternion([fcs[i].evaluate(f) for i in range(4)])
                q.normalize()
                if last is not None and q.dot(last) < 0:
                    q.negate()
                last = q
                pb.rotation_quaternion = q
                pb.keyframe_insert("rotation_quaternion", frame=f, group=dst)
    for _side, _src, dst in pairs:
        arm.pose.bones[dst].rotation_quaternion = (1, 0, 0, 0)
    print(f"botas: hueso de la punta en cada una; {moved} vértices doblan con él")
    return [p[2] for p in pairs]


def shifted(v, k, cyclic):
    """v corrido k lugares (en ronda si es un ciclo; si no, repitiendo el primero o el último)."""
    if cyclic or k == 0:
        return np.roll(v, k)
    out = np.empty_like(v)
    if k > 0:
        out[k:], out[:k] = v[:-k], v[0]
    else:
        out[:k], out[k:] = v[-k:], v[-1]
    return out


def open_arms(sc, arm, acts, periods, chains, axis, bones, rest_inv, caps, margin, cap):
    """Abre los brazos desde el hombro, en cada cuadro de cada acción, lo justo para que el antebrazo y la mano pasen
    por afuera de la falda (su forma de reposo, rígida con la cadera) con `margin` cm de aire; como mucho `cap`
    grados. El giro es alrededor del eje de adelante del torso (el del hueso padre del brazo), después del de la
    animación: se compone con el giro que ya traía cada clave del brazo."""
    bix = {n: i for i, n in enumerate(bones)}
    nc = len(chains)
    prof = np.array([[np.hypot(ch["J"][:, 0] - axis[0], ch["J"][:, 1] - axis[1]), ch["J"][:, 2]] for ch in chains])   # (cadena, r|z, articulación)
    hd = {b.name: np.array(b.head_local) for b in arm.data.bones}

    def clearance(Pr, rad):
        """Aire (cm) entre unos puntos (en el espacio de reposo de la cadera) con su radio y la falda: positivo afuera."""
        th = np.arctan2(Pr[:, 1] - axis[1], Pr[:, 0] - axis[0]) % (2 * math.pi)
        r, z = np.hypot(Pr[:, 0] - axis[0], Pr[:, 1] - axis[1]), Pr[:, 2]
        fi = th / (2 * math.pi / nc)
        a, t = np.floor(fi).astype(int) % nc, (fi - np.floor(fi))[:, None]
        R = (1 - t) * prof[a, 0] + t * prof[(a + 1) % nc, 0]         # el perfil a ese ángulo: radios y alturas
        Z = (1 - t) * prof[a, 1] + t * prof[(a + 1) % nc, 1]
        R = np.concatenate([R, R[:, -1:]], 1)                        # ...y del ruedo derecho hacia abajo
        Z = np.concatenate([Z, Z[:, -1:] - 40.0], 1)
        best, inside = np.full(len(Pr), 1e9), np.zeros(len(Pr), bool)
        for k in range(R.shape[1] - 1):
            ax, az, bx, bz = R[:, k], Z[:, k], R[:, k + 1], Z[:, k + 1]
            ex, ez = bx - ax, bz - az
            tt = np.clip(((r - ax) * ex + (z - az) * ez) / np.maximum(ex * ex + ez * ez, 1e-9), 0, 1)
            best = np.minimum(best, np.hypot(r - (ax + tt * ex), z - (az + tt * ez)))
            # adentro: a esa altura, más cerca del eje que la falda
            span = (z <= az) & (z > bz)
            rr = ax + (z - az) / np.where(np.abs(ez) > 1e-9, ez, -1e-9) * ex
            inside |= span & (r < rr)
        return np.where(inside, -best, best) - rad

    total = {}
    for side in ("Left", "Right"):
        fore, hand = bix[side + "ForeArm"], bix[side + "Hand"]
        rf_, rh = next(c for c in caps if c[5] == side + "ForeArm"), next(c for c in caps if c[5] == side + "Hand")
        tt = np.linspace(0.15, 1.0, 6)[:, None]
        pts = np.concatenate([rf_[1] + tt * (rf_[2] - rf_[1]), rh[1] + np.linspace(0.2, 1.0, 5)[:, None] * (rh[2] - rh[1])])
        rad = np.concatenate([rf_[3] + tt[:, 0] * (rf_[4] - rf_[3]), np.full(5, rh[3])]) + margin
        own = np.array([fore] * 6 + [hand] * 5)
        bone = arm.data.bones[side + "Arm"]
        parent = bix[bone.parent.name]
        S0 = hd[side + "Arm"]
        sign = -1.0 if S0[0] > 0 else 1.0
        Rrest = mp.mat(bone.matrix_local)[:3, :3]
        for a in acts:
            MB = mp.sample(sc, arm, a, periods[a.name] + 1, bones, rest_inv)
            nfr = len(MB)
            ang = np.zeros(nfr)
            for f in range(nfr):
                Pf = np.einsum("nij,nj->ni", MB[f][own][:, :3, :3], pts) + MB[f][own][:, :3, 3]
                S = MB[f, bix[side + "Arm"]][:3, :3] @ S0 + MB[f, bix[side + "Arm"]][:3, 3]
                Dm = MB[f, parent][:3, :3]
                Hi = np.linalg.inv(MB[f, bix["Hips"]])

                def air(deg):
                    c, s = math.cos(math.radians(sign * deg)), math.sin(math.radians(sign * deg))
                    X = Dm @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) @ Dm.T
                    Q = S + (Pf - S) @ X.T
                    return float(clearance(Q @ Hi[:3, :3].T + Hi[:3, 3], rad).min())

                if air(0.0) >= 0:
                    continue
                lo, hi = 0.0, cap
                if air(cap) < 0:
                    ang[f] = cap
                    continue
                for _ in range(12):
                    mid = (lo + hi) / 2
                    lo, hi = (lo, mid) if air(mid) >= 0 else (mid, hi)
                ang[f] = hi
            cyc = a.name in mp.CYCLES or nfr <= 2
            wide = np.max([shifted(ang, k, cyc) for k in (-2, -1, 0, 1, 2)], axis=0)     # un par de cuadros antes y después
            for _ in range(3):
                wide = 0.25 * shifted(wide, 1, cyc) + 0.5 * wide + 0.25 * shifted(wide, -1, cyc)
            if cyc and nfr > 2:
                wide[-1] = wide[0]
            total[(a.name, side)] = wide
            fcs = {fc.array_index: fc for fc in mp.action_fcurves(a) if fc.data_path == f'pose.bones["{side}Arm"].rotation_quaternion'}
            last = None
            for i in range(len(fcs[0].keyframe_points)):
                f = int(round(fcs[0].keyframe_points[i].co.x))
                deg = float(wide[min(max(f, 0), nfr - 1)])
                c, s = math.cos(math.radians(sign * deg)), math.sin(math.radians(sign * deg))
                off = Matrix((Rrest.T @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) @ Rrest).tolist()).to_quaternion()
                q = off @ Quaternion([fcs[j].keyframe_points[i].co.y for j in range(4)])
                if last is not None and q.dot(last) < 0:
                    q.negate()
                last = q
                for j in range(4):
                    kp = fcs[j].keyframe_points[i]
                    kp.co.y = kp.handle_left.y = kp.handle_right.y = q[j]
            for fc in fcs.values():
                fc.update()
            # el hueso de media rotación del hombro (meshy_pesos.py: half_keys) acompaña: la mitad del giro nuevo
            hcs = {fc.array_index: fc for fc in mp.action_fcurves(a) if fc.data_path == f'pose.bones["{side}HalfArm"].rotation_quaternion'}
            if len(hcs) == 4:
                last = None
                for i in range(len(hcs[0].keyframe_points)):
                    x = hcs[0].keyframe_points[i].co.x
                    q = Quaternion([fcs[j].evaluate(x) for j in range(4)]).normalized()
                    if q.w < 0:
                        q.negate()
                    h = Quaternion((1.0, 0.0, 0.0, 0.0)).slerp(q, 0.5)
                    if last is not None and h.dot(last) < 0:
                        h.negate()
                    last = h.copy()
                    for j in range(4):
                        kp = hcs[j].keyframe_points[i]
                        kp.co.y = kp.handle_left.y = kp.handle_right.y = h[j]
                for fc in hcs.values():
                    fc.update()
    for a in acts:
        l, r = total[(a.name, "Left")], total[(a.name, "Right")]
        print(f"   brazos en {a.name}: se abren hasta {l.max():.0f} y {r.max():.0f} grados (izquierdo y derecho); en "
              f"{int(((l > 0.5) | (r > 0.5)).sum())} de {len(l)} cuadros")


def body_mask(body, info, side=1024, cover=(), above=None, out=None, tight_neck=False, shade=None):
    """Qué parte del cuerpo queda escondida dentro del calzado, en el UV del cuerpo (blanco = se ve, negro = no se
    dibuja): lo mismo que saca hide_below, pero texel por texel, para que el juego use un solo cuerpo con todos los
    conjuntos. Con zapatillas bajas el corte va apenas debajo del borde del cuello (lo que en el modelo entero se
    afinaba con taper_legs, acá directamente no se dibuja). `info` puede ser None (sin calzado).
    Con `cover` (las prendas de un conjunto que tapa el cuerpo: remera de mangas largas, pantalón), además no se
    dibuja la piel que tiene tela encima: desde cada punto del cuerpo, un rayo hacia afuera que toca la prenda a
    menos de 6 cm. Así un codo o una rodilla no atraviesan la tela al doblarse; lo que asoma por las bocas de la
    prenda no tiene tela enfrente y se sigue viendo. Las manos, el cuello y la cabeza no se esconden nunca: la cuenta
    se hace en reposo, con las manos colgando pegadas al pantalón, y las palmas (que miran al muslo) salían con
    agujeros. Con `above` (m), solo tapa la tela que está por arriba de esa altura (un conjunto con pollera: las
    piernas y el short que van debajo se tienen que ver cuando la pollera vuela)."""
    from mathutils.bvhtree import BVHTree
    from ropa_piel import raster, regions
    me = body.data
    me.calc_loop_triangles()
    M = np.array(body.matrix_world)
    V = coords(body) @ M[:3, :3].T + M[:3, 3]
    uvl = me.uv_layers.active.data
    tris = np.array([t.vertices[:] for t in me.loop_triangles])
    uv = np.array([[uvl[l].uv[:] for l in t.loops] for t in me.loop_triangles])
    P, TI = raster(uv, V[tris], side, side)
    leg = (TI >= 0) & (regions(body, tris)[np.maximum(TI, 0)] == 2)
    x, z = np.nan_to_num(P[..., 0], nan=0.0), np.nan_to_num(P[..., 2], nan=9.0)
    hide = np.zeros((side, side), bool)
    if cover:       # lo que tiene tela encima
        fn = np.cross(V[tris[:, 1]] - V[tris[:, 0]], V[tris[:, 2]] - V[tris[:, 0]])
        fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
        vs, fs = [], []
        for o in cover:
            Mo = np.array(o.matrix_world)
            Vo = coords(o) @ Mo[:3, :3].T + Mo[:3, 3]
            o.data.calc_loop_triangles()
            fs += [tuple(int(i) + len(vs) for i in t.vertices) for t in o.data.loop_triangles
                   if above is None or min(Vo[i][2] for i in t.vertices) > above]
            vs += [tuple(v) for v in Vo]
        tree = BVHTree.FromPolygons(vs, fs)
        names = [g.name for g in body.vertex_groups]
        dom = np.zeros(len(me.vertices), np.int64)
        for v in me.vertices:
            if len(v.groups):
                dom[v.index] = max(v.groups, key=lambda e: e.weight).group
        solo = ("head",) if tight_neck else ("head", "neck")
        free = np.array([n.endswith("Hand") or n.lower() in solo for n in names])[dom][tris].any(axis=1)
        # (el cuello, con tight_neck: solo donde la tela va pegada, a menos de 1,2 cm; con un cuello alto separado de la
        # piel, la piel se sigue viendo)
        neck = np.array([n.lower() == "neck" for n in names])[dom][tris].any(axis=1)
        print("máscara: huesos que no se esconden nunca:", [n for n in names if n.endswith("Hand") or n.lower() in solo])
        ys, xs = np.nonzero((TI >= 0) & ~free[np.maximum(TI, 0)])
        # (con tight_neck, el modelo del juego: los rayos salen de 1,2 cm ADENTRO de la piel. Su piel no es
        # exactamente la del modelo con esqueleto, sobre el que se calzó la ropa (3,5 mm en el pecho): donde la tela
        # quedaba apenas adentro, el rayo desde la piel no la encontraba y la piel asomaba por la remera)
        back = 0.012 if tight_neck else -0.001
        if tight_neck:
            # El modelo del juego, quieto y visto de cerca: se esconde solo la piel que no se ve desde ningún lado. De
            # cada vértice (desde 1,2 cm adentro de la piel) salen 18 rayos repartidos hacia afuera: si todos tocan
            # tela, nadie lo ve; un triángulo se esconde si no se ve ninguno de sus tres vértices. Con "tiene tela a
            # menos de 6 cm por donde mira", que alcanza para la Carrera, se iba también la piel del pecho que queda
            # dentro de un cuello alto abierto (por el hueco se veía el revés del chaleco).
            from mathutils import Vector
            rng = np.random.default_rng(7)
            u, w = rng.random(17), rng.random(17)
            r, phi = np.sqrt(u), 2 * np.pi * w
            hemi = np.vstack([[0.0, 0.0, 1.0], np.stack([r * np.cos(phi), r * np.sin(phi), np.sqrt(1 - u)], axis=1)])
            R3 = M[:3, :3] / np.cbrt(abs(np.linalg.det(M[:3, :3])))
            VN = np.array([v.normal[:] for v in me.vertices]) @ R3.T
            unseen = np.zeros(len(V), bool)
            for i in np.unique(tris[~free]):
                n = VN[i] / (np.linalg.norm(VN[i]) + 1e-12)
                a = np.cross(n, [0.0, 0.0, 1.0] if abs(n[2]) < 0.9 else [1.0, 0.0, 0.0])
                a /= np.linalg.norm(a) + 1e-12
                b = np.cross(n, a)
                org = Vector(V[i] - n * back)
                unseen[i] = all(tree.ray_cast(org, Vector(a * h[0] + b * h[1] + n * h[2]), 1.5)[0] is not None for h in hemi)
            gone = unseen[tris].all(axis=1) & ~free
            hide |= (TI >= 0) & gone[np.maximum(TI, 0)]
            ys, xs = np.zeros(0, int), np.zeros(0, int)
        for yy, xx in zip(ys, xs):
            n = fn[TI[yy, xx]]
            p = P[yy, xx]
            if tree.ray_cast((float(p[0] - n[0] * back), float(p[1] - n[1] * back), float(p[2] - n[2] * back)),
                             (float(n[0]), float(n[1]), float(n[2])), (0.012 if neck[TI[yy, xx]] else 0.06) + back)[0] is not None:
                hide[yy, xx] = True
    for lado, sel in (("Left", x > 0), ("Right", x <= 0)):
        if info is None:
            continue
        if info.get("bajo"):
            fr, borde = info["frente"][lado], info["pies"][lado]["borde"]
            ahead = np.nan_to_num(P[..., 0], nan=0.0) * fr["hacia"][0] + np.nan_to_num(P[..., 1], nan=0.0) * fr["hacia"][1]
            hide |= leg & sel & ((z < borde - 0.003) | ((ahead > fr["desde"]) & (z < fr["alto"])))
        else:
            hide |= leg & sel & (z < info["corte"][lado])
    # (un texel de margen hacia lo escondido: al filtrar, el borde no se come la piel que se ve)
    px = np.ones((side, side, 4), np.float32)
    px[..., :3] = np.where(hide, 0.0, 1.0)[..., None]
    if shade is not None:
        # La sombra de la ropa sobre el cuerpo (`shade`, por vértice: ver cloth_shadow), en el canal verde: 1 = sin
        # sombra. En cada texel, la de los tres vértices de su triángulo, repartida como su punto; y un margen fuera
        # de las islas, para que al filtrar (o al leerla en un vértice del borde) no entre el fondo.
        from ropa_piel import pad
        ok = TI >= 0
        ti = TI[ok]
        q = P[ok].astype(np.float64)
        a, b, c = V[tris[ti, 0]], V[tris[ti, 1]], V[tris[ti, 2]]
        v0, v1, v2 = b - a, c - a, q - a
        d00, d01, d11 = (v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1)
        d20, d21 = (v2 * v0).sum(1), (v2 * v1).sum(1)
        den = d00 * d11 - d01 * d01
        den = np.where(np.abs(den) < 1e-20, 1e-20, den)
        l1 = np.clip((d11 * d20 - d01 * d21) / den, 0.0, 1.0)
        l2 = np.clip((d00 * d21 - d01 * d20) / den, 0.0, 1.0)
        l0 = np.clip(1.0 - l1 - l2, 0.0, 1.0)
        sh = np.asarray(shade, np.float64)
        S = np.ones((side, side), np.float32)
        S[ok] = np.clip((l0 * sh[tris[ti, 0]] + l1 * sh[tris[ti, 1]] + l2 * sh[tris[ti, 2]]) / np.maximum(l0 + l1 + l2, 1e-9), 0.0, 1.0)
        px[..., 1] = pad(S, ok.copy(), ok, n=6)
    img = bpy.data.images.new("mascara", side, side, alpha=False)
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = str(out or D / f"skin_{LOOK}_mascara.png")
    img.file_format = "PNG"
    img.save()
    return int(hide.sum())


def offset(A, B, s, rounds=14):
    """El corrimiento t (B ~ s A + t) que lleva los puntos A, ya en la escala s, sobre la nube B, por cercanía,
    repitiendo (la mediana de lo que le falta a cada punto para llegar a su vecino). La escala no se ajusta acá (se
    sabe: los dos modelos miden lo mismo de los pies a la punta del pelo): dejándola libre, o con giro, el ajuste se
    iba (1 grado de inclinación con las piernas solas; 6 % de más con el cuerpo entero). Devuelve t y lo que queda
    entre cada punto y su vecino más cercano."""
    from mathutils import kdtree
    kd = kdtree.KDTree(len(B))
    for i, q in enumerate(B):
        kd.insert(q, i)
    kd.balance()
    t = np.array([np.median(B[:, 0]) - s * np.median(A[:, 0]), np.median(B[:, 1]) - s * np.median(A[:, 1]), B[:, 2].min() - s * A[:, 2].min()])
    err = None
    for _ in range(rounds):
        X = s * A + t
        Y = B[np.array([kd.find(x)[1] for x in X])]
        err = np.linalg.norm(X - Y, axis=1)
        keep = err < np.percentile(err, 85)
        t = t + np.median((Y - X)[keep], axis=0)
    return t, err


def drop_hidden(me, body, far, rays=26, keep=None):
    """Saca de una prenda quieta las caras que no se ven desde ningún lado: la cáscara de Meshy trae el derecho y el
    revés de la tela, y el material del juego dibuja el derecho de los dos lados, así que lo que queda encerrado (el
    revés que mira al cuerpo, una remera debajo de un chaleco) solo suma triángulos (casi la mitad). Desde el centro
    de cada cara salen `rays` rayos repartidos alrededor de hacia donde mira: si todos chocan con otra cara de la
    prenda o con el cuerpo (`body`, sin el pelo) antes de `far`, nadie la ve y se va. Lo que se ve por una abertura
    (el cuello, un puño, el ruedo) tiene algún rayo libre y se queda. `keep`: vértices cuyas caras se quedan pase lo que
    pase (el pliegue de la axila: es un surco angosto, sus caras se ven solo desde un abanico chico de direcciones que
    26 rayos no siempre aciertan, y sacadas dejaban un borde roto a la vista).
    (Antes: "se va si mira hacia el cuerpo y tiene otra cara de la prenda detrás". Con la piel más cercana como
    referencia, junto a una mano o debajo del pelo "afuera" quedaba al revés y se iba el derecho; con el torso solo,
    se iban a medias las caras de adentro del cuello del buzo, que se ven: astillas oscuras.)
    Devuelve cuántas caras sacó y cuántas quedan."""
    import bmesh
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(bm)
    rng = np.random.default_rng(5)
    u, w = rng.random(rays - 1), rng.random(rays - 1)
    r, phi = np.sqrt(u), 2 * np.pi * w
    hemi = np.vstack([[0.0, 0.0, 1.0], np.stack([r * np.cos(phi), r * np.sin(phi), np.sqrt(1 - u)], axis=1)])
    gone = []
    for f in bm.faces:
        n = np.array(f.normal)
        c = f.calc_center_median()
        a = np.cross(n, [0.0, 0.0, 1.0] if abs(n[2]) < 0.9 else [1.0, 0.0, 0.0])
        a /= np.linalg.norm(a) + 1e-12
        b = np.cross(n, a)
        org = c + f.normal * (far * 0.0004)
        seen = False
        for h in hemi:
            d = Vector(a * h[0] + b * h[1] + n * h[2])
            hit = tree.ray_cast(org, d, far)
            if (hit[0] is None or hit[2] == f.index) and body.ray_cast(org, d, far)[0] is None:
                seen = True
                break
        if not seen:
            gone.append(f)
    # (lo que está pegado a una cara que se ve, hasta tres caras hacia adentro, se queda: con pocos rayos, el borde
    # de lo que se ve por una abertura quedaba dentado)
    out = set(gone)
    if keep is not None:
        out = {f for f in out if not any(keep[v.index] for v in f.verts)}
    for _ in range(3):
        edge = {f for f in out if any(g not in out for e in f.edges for g in e.link_faces)}
        out -= edge
    gone = list(out)
    n0 = len(bm.faces)
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bm.to_mesh(me)
    bm.free()
    me.update()
    return n0 - len(me.polygons), len(me.polygons)


def move_together(V, D, clase, s, r=0.005, veces=2):
    """El corrimiento `D` de cada vértice, parejo con el de los que tiene al lado EN EL ESPACIO (a menos de `r` metros)
    y son de la misma tela (`clase`: cuánto sigue cada uno al brazo; no se mezclan la manga y el torso del buzo, que
    ahí se cruzan y van para lados contrarios). La tela de Meshy es una cáscara doble, el derecho y el revés a 1 mm:
    si cada cara se mueve por su cuenta (por la malla no son vecinas), el revés asoma a través del derecho y en el
    juego se ve como astillas grises. Es lo mismo que en el calce (`push_stack`, en ropa_ajuste.py): el revés se mueve
    igual que el derecho de al lado."""
    from mathutils import Vector, kdtree
    toca = np.nonzero(np.linalg.norm(D, axis=1) > 1e-9)[0]
    if not len(toca):
        return D
    kd = kdtree.KDTree(len(V))
    for i, v in enumerate(V):
        kd.insert(v, i)
    kd.balance()
    cerca = set()
    for i in toca:
        cerca.update(j for _c, j, _d in kd.find_range(Vector(V[i]), r * s))
    vec = {i: np.array([j for _c, j, _d in kd.find_range(Vector(V[i]), r * s) if abs(clase[j] - clase[i]) < 0.35] or [i])
           for i in cerca}
    for _ in range(veces):
        N = D.copy()
        for i, js in vec.items():
            N[i] = D[js].mean(axis=0)
        D = N
    return D


def iron_armpits(me, arm_tree, torso_tree, s, brazo=None, floor=None, lejos=(0.14, 0.20), margen=0.0015, banda=0.004,
                 cerca=0.03, alisa=8, vueltas=10, tope_mueve=0.04, arriba=(-0.005, 0.015), abajo=(0.06, 0.12),
                 radio=(0.05, 0.10), plancha=20):
    """Acomoda la tela atrapada entre el brazo y el torso en una prenda quieta (el Maquillaje). Una prenda con mangas
    se modela con los brazos abiertos; al bajarlos, la manga (un tubo) queda con su mitad de adentro metida en el torso
    del buzo (otro tubo) y el costado del buzo, metido en la manga: se atraviesan casi de canto y, como las dos telas
    tienen relieve, el cruce se ve como un tajo en serrucho a lo largo de la axila (Ezequiel, 22/12/2026, del buzo de
    LUCY_TEEN: "la que tiene la ropa mal").
    La regla: **cada tela se queda de su lado**, como una manga abullonada apretada contra el cuerpo. Entre el brazo y
    el torso hay una superficie media (los puntos a la misma distancia de la piel del brazo que de la del torso). La
    tela de la manga (`brazo`: cuánto sigue cada vértice a los huesos del brazo) que pasó de ahí hacia el torso vuelve
    hasta ella, y la del torso del buzo que pasó hacia el brazo, también: quedan las dos apoyadas en la superficie
    media, una de cada lado, a `margen`. Lo que se ve son las dos telas doblando hacia ese contacto: un pliegue en V,
    sin cruces de canto y sin serrucho. Para que las capas de una misma tela (el derecho y el revés) no se mezclen al
    aplastarse, el lugar de cada vértice dentro del contacto (`banda`) sale de cuánto había cruzado, y se calcula UNA
    sola vez, con la prenda como vino: aplicando la compresión en cada vuelta, todo terminaba en la misma hoja y se
    veían astillas en el fondo de la V. Antes de eso, la tela que está junto a la superficie media (a menos de `cerca`
    de su lado, o cruzada) se empareja con sus vecinos (`alisa`): despliega el acordeón; después ya no se empareja lo
    aplastado (mezclaba las capas), solo la franja del doblez.
    Dónde vale: **de la axila para abajo, y solo cerca de ella** (`arriba` y `abajo`: metros respecto de lo más alto
    del pliegue entre el brazo y el torso, de donde vale entero a donde ya no vale) y nunca debajo de `floor` (la
    pollera, las manos). Más abajo de la axila (del codo a la cintura) no: ahí la manga abullonada y el buzo abolsado
    se meten mucho uno en el otro, separarlos pide mover la tela hasta 10 cm y en el juego aparecían astillas oscuras
    que antes no estaban (lo aplastado en el contacto queda a la vista, estirado y con su sombra propia); como venía,
    ese encuentro se lee como una costura y está bien. Más arriba no: la "piel
    del brazo" empieza en un anillo alrededor del brazo, a la altura de la axila, y el hombro cuenta como torso; ahí la
    superficie media corta el brazo de lado a lado y la regla tironeaba la tela del hombro (un escalón en la manga).
    También se apaga lejos de las dos pieles (`lejos`: la suma de las dos distancias) y en la costura de la sisa
    (donde `brazo` anda por la mitad no hay lado). Ningún punto se va a más de `tope_mueve`.
    Antes que nada, **el acordeón de alrededor de la axila** (el pliegue de adelante y el de atrás, de la axila al
    hombro: ahí no hay dos telas que se crucen, es la misma tela arrugada por bajar el brazo) se plancha: alrededor de
    lo más alto del pliegue de cada lado (`radio`, metros: de donde vale entero a donde ya no) la tela se empareja con
    sus vecinos sin achicarse (`plancha` vueltas de ida y vuelta: saca las arrugas y deja la forma).
    Todo en el espacio de `me` (`s` = unidades por metro). Probado antes y descartado: solo emparejar con los vecinos
    la tela del fondo del pliegue (movía la tela escondida y el tajo seguía: lo que se ve es dónde se cruzan las dos telas); llevar cada tela a
    apoyarse sobre su piel (en el fondo del pliegue no cambia lo que se ve; en todo lo que cruzó, abre la V y vuelve
    el borde dentado); sacar la manga por afuera del torso del buzo con rayos (picos de 13 cm); y medir "adentro o
    afuera" con la normal de la piel (la del brazo es una malla abierta: la tela del pecho contaba como metida en el
    brazo y la regla la arrancaba del cuerpo).
    Al final, el corrimiento de cada vértice se empareja con el de los que tiene al lado en el espacio
    (`move_together`): el derecho y el revés de la tela se mueven juntos. (Sin eso, y con el recorte de lo escondido
    apagado en la zona, en el juego el revés asomaba como astillas grises: costó tres vueltas verlo, porque en arcilla
    las dos caras son del mismo color.)
    Devuelve qué vértices movió, y cuántos fueron y cuánto se movieron (cm: el que más y la mediana)."""
    from mathutils import Vector
    V = np.array([v.co[:] for v in me.vertices])
    n = len(V)
    nada = np.zeros(n, bool), (0, 0.0, 0.0)
    if brazo is None or len(brazo) != n:
        return nada
    E = np.array([e.vertices[:] for e in me.edges])

    def suave(x, a, b):
        x = np.clip((x - a) / (b - a), 0.0, 1.0)
        return x * x * (3.0 - 2.0 * x)

    def suave1(x):
        x = min(1.0, max(0.0, x))
        return x * x * (3.0 - 2.0 * x)

    lado = 1.0 - 2.0 * suave(np.asarray(brazo, float), 0.35, 0.65)     # +1 el torso del buzo, -1 la manga, 0 la costura
    signo, peso_lado = np.sign(lado), np.abs(lado)
    piso = np.ones(n) if floor is None else np.clip((V[:, 2] - floor) / (0.03 * s), 0.0, 1.0)
    deg = np.zeros(n)
    np.add.at(deg, E[:, 0], 1.0)
    np.add.at(deg, E[:, 1], 1.0)
    deg = np.maximum(deg, 1.0)

    def vecinos(X):
        S = np.zeros_like(X)
        np.add.at(S, E[:, 0], X[E[:, 1]])
        np.add.at(S, E[:, 1], X[E[:, 0]])
        return S / (deg[:, None] if X.ndim == 2 else deg)

    tope = lejos[1] * s
    techo = np.ones(n)          # (se llena abajo: cuánto vale la regla a la altura de cada vértice)

    def medir(P, idx, pinza=None):
        """De cada vértice: cuánto está de su lado (`q`, en unidades de `me`; negativo = cruzó), cuánto pesa ahí la
        regla (`w`) y hacia dónde crece `q` por unidad (`G`). Con `pinza` (una lista), anota ahí los que están justo
        en el pliegue: entre las dos pieles, que se miran de frente."""
        q, w, G = np.full(n, 1e9), np.zeros(n), np.zeros((n, 3))
        for i in idx:
            if piso[i] <= 0.0 or techo[i] <= 0.0:
                continue
            pt = Vector(P[i])
            ra = arm_tree.find_nearest(pt, tope)
            if ra[0] is None:
                continue
            rt = torso_tree.find_nearest(pt, tope)
            if rt[0] is None:
                continue
            ua, ut = pt - ra[0], pt - rt[0]
            da, dt = ua.length, ut.length
            if da < 1e-9 or dt < 1e-9:
                continue
            if pinza is not None and da + dt < 0.025 * s and ra[1].dot(rt[1]) < -0.5:
                pinza.append(i)
            if signo[i] == 0.0:
                continue
            # (las distancias, sin signo: la piel del brazo es una malla abierta y junto a su borde no hay adentro ni afuera)
            ga, gt = ua / da, ut / dt
            wz = (1.0 - suave1((ga.dot(gt) - 0.6) / 0.3)) * (1.0 - suave1(((da + dt) / s - lejos[0]) / (lejos[1] - lejos[0])))
            if wz <= 0.0:
                continue
            g = ga - gt                 # hacia dónde crece (distancia al brazo - distancia al torso)
            q[i] = signo[i] * (da - dt)
            G[i] = (signo[i] / max(g.length_squared, 0.25)) * np.array(g)
            w[i] = wz * peso_lado[i] * piso[i] * techo[i]
        return q, w, G

    # hasta dónde sube el pliegue, de cada lado
    pinza = []
    medir(V, range(n), pinza)
    pinza = np.array(pinza, int)
    if not len(pinza):
        return nada
    cx = float(np.median(V[:, 0]))
    es_izq = V[:, 0] < cx
    altos = []
    wa = np.zeros(n)            # cuánto se plancha cada vértice: alrededor de lo más alto del pliegue de su lado
    for mitad in (es_izq, ~es_izq):
        pz = pinza[mitad[pinza]]
        z = V[pz, 2]
        if len(z) < 20:
            techo[mitad] = 0.0
            continue
        z1 = float(np.percentile(z, 99.0))
        altos.append(round(z1 / s, 3))
        techo[mitad] = ((1.0 - suave(V[mitad, 2], z1 + arriba[0] * s, z1 + arriba[1] * s))
                        * (1.0 - suave((z1 - V[mitad, 2]) / s, abajo[0], abajo[1])))
        punta = V[pz[z >= np.percentile(z, 95.0)]].mean(axis=0)
        wa = np.maximum(wa, np.where(mitad, 1.0 - suave(np.linalg.norm(V - punta, axis=1) / s, radio[0], radio[1]), 0.0))
    wa *= piso

    def a_mano(P):              # ningún punto se va a más de `tope_mueve` de donde estaba
        D = P - V
        d = np.linalg.norm(D, axis=1)
        return V + D * np.minimum(1.0, tope_mueve * s / np.maximum(d, 1e-9))[:, None]

    m, bd = margen * s, banda * s
    # 0. el acordeón de alrededor de la axila, planchado (ida y vuelta: no achica)
    P = V.copy()
    for _ in range(plancha):
        P += 0.5 * wa[:, None] * (vecinos(P) - P)
        P -= 0.53 * wa[:, None] * (vecinos(P) - P)
    q, w, G = medir(P, range(n))
    zona = np.nonzero(w > 0.0)[0]
    if not len(zona):
        return nada
    # 1. desplegar el acordeón de junto a la superficie media: eso, o lo cruzado, parejo con sus vecinos
    wl = w * (1.0 - suave(q / s, 0.4 * cerca, cerca))
    for _ in range(2):
        wl = 0.5 * wl + 0.5 * vecinos(wl)
    for _ in range(alisa):
        P += 0.5 * wl[:, None] * (vecinos(P) - P)
    # 2. el lugar de cada uno en el contacto, una sola vez: según cuánto cruzó
    q0, w0, G = medir(P, zona)
    w0 = np.minimum(w0, w)
    cruzo = (q0 < m + bd) & (w0 > 0.0)
    cruzados = int(cruzo.sum())
    destino = np.where(cruzo, m + bd * np.exp(np.minimum((q0 - m - bd) / bd, 0.0)), 0.0)
    destino = np.where(cruzo, q0 + w0 * (destino - q0), 0.0)       # (donde la regla vale a medias, llega a medio camino)
    q = q0
    for _ in range(vueltas):
        paso = np.where(cruzo & (q < 1e8), np.clip(destino - q, -0.015 * s, 0.015 * s), 0.0)
        P = a_mano(P + paso[:, None] * G)
        q, _w, G = medir(P, zona)
    # 3. la franja del doblez (lo que no cruzó y quedó al lado), pareja; lo aplastado no se toca más
    wd = w0 * (~cruzo) * (1.0 - suave(q0 / s, 0.3 * cerca, 0.8 * cerca))
    for _ in range(3):
        P += 0.5 * wd[:, None] * (vecinos(P) - P)
    P = a_mano(P)
    q, _w, G = medir(P, zona)
    lejos_del_destino = int((cruzo & (w0 > 0.9) & (q < 0.5 * m)).sum())
    print(f"      cada tela de su lado: {len(zona)} vértices en la zona, de {n} (manga {int((lado[zona] < -0.5).sum())}, "
          f"torso {int((lado[zona] > 0.5).sum())}); lo más alto del pliegue, de cada lado: {altos}; "
          f"habían cruzado {cruzados}; quedan cruzados {lejos_del_destino}")
    P = V + move_together(V, P - V, np.asarray(brazo, float), s)   # el derecho y el revés, juntos
    mv = np.linalg.norm(P - V, axis=1) / s * 100.0
    for v, c in zip(me.vertices, P):
        v.co = c
    me.update()
    tocados = mv > 0.05
    return tocados, (int(tocados.sum()), round(float(mv.max()), 2),
                  round(float(np.median(mv[tocados])) if tocados.any() else 0.0, 2))


def fill_grooves(me, arm_tree, torso_tree, s, peso, clase, hondo=0.0015, vueltas=80, pasadas=3):
    """Rellena los surcos hondos y angostos de la tela (donde `peso` lo pide: las mangas). Las mangas abullonadas
    traen frunces modelados; alivianada la malla, algunos quedan como surcos de 5 a 10 mm de hondo y 2 o 3 de ancho,
    que en el juego, con la sombra propia de la tela, se ven como tajos oscuros a la altura del codo (se veían en las
    dos mangas del buzo de LUCY_TEEN, de frente). La tela se compara con ella misma alisada (un filtro que saca las
    arrugas sin achicar la forma, `vueltas` de ida y vuelta): donde un vértice queda más cerca del cuerpo que la tela
    alisada por más de `hondo` (metros), sube hacia ella hasta quedar a `hondo`. Las crestas no se tocan y el relieve
    del tejido (1 mm) tampoco. El derecho y el revés se mueven juntos (`move_together`, con `clase`). Devuelve qué
    vértices movió, y cuántos y cuánto (cm: el que más y la mediana)."""
    from mathutils import Vector
    V = np.array([v.co[:] for v in me.vertices])
    n = len(V)
    peso = np.asarray(peso, float)
    idx = np.nonzero(peso > 0.01)[0]
    if not len(idx):
        return np.zeros(n, bool), (0, 0.0, 0.0)
    E = np.array([e.vertices[:] for e in me.edges])
    deg = np.zeros(n)
    np.add.at(deg, E[:, 0], 1.0)
    np.add.at(deg, E[:, 1], 1.0)
    deg = np.maximum(deg, 1.0)[:, None]

    def vecinos(X):
        S = np.zeros_like(X)
        np.add.at(S, E[:, 0], X[E[:, 1]])
        np.add.at(S, E[:, 1], X[E[:, 0]])
        return S / deg

    def al_cuerpo(P):
        d = np.zeros(n)
        for i in idx:
            pt = Vector(P[i])
            d[i] = min(arm_tree.find_nearest(pt)[3], torso_tree.find_nearest(pt)[3])
        return d

    P = V.copy()
    for _ in range(pasadas):
        S = P.copy()
        for _ in range(vueltas):
            S += 0.5 * (vecinos(S) - S)
            S -= 0.53 * (vecinos(S) - S)
        hunde = al_cuerpo(S) - al_cuerpo(P)         # cuánto más cerca del cuerpo está el vértice que la tela alisada
        k = np.where(hunde > hondo * s, 1.0 - hondo * s / np.maximum(hunde, 1e-9), 0.0) * peso
        P += k[:, None] * (S - P)
    P = V + move_together(V, P - V, np.asarray(clase, float), s)
    mv = np.linalg.norm(P - V, axis=1) / s * 100.0
    for v, c in zip(me.vertices, P):
        v.co = c
    me.update()
    tocados = mv > 0.05
    return tocados, (int(tocados.sum()), round(float(mv.max()), 2), round(float(np.median(mv[tocados])) if tocados.any() else 0.0, 2))


def bake_shade(objs, extra, reach, rays=28, posed=None):
    """La sombra propia de las prendas, en el color de sus vértices (R: de 0, tapado, a 1, al aire): desde cada
    vértice, `rays` rayos hacia afuera (repartidos alrededor de su normal); cuenta cuántos tocan otra tela o el cuerpo
    (`extra`: vértices y triángulos) a menos de `reach`, más cuanto más cerca. Es lo que en un render da los pliegues
    con hondura, la sombra debajo del buzo abolsado o entre la manga y el cuerpo; el juego no tiene sombras.
    `posed` (nombre del objeto -> posiciones y normales de sus vértices): con otra forma que la de la malla (la skin de
    la Carrera, que se hornea con Tiny en pose A: ver shade_skin)."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    posed = posed or {}
    vs, fs = [tuple(v) for v in extra[0]], [tuple(int(i) for i in t) for t in extra[1]]
    geo = {}
    for o in objs:
        o.data.calc_loop_triangles()
        base = len(vs)
        if o.name in posed:
            geo[o.name] = (np.asarray(posed[o.name][0], float), np.asarray(posed[o.name][1], float))
        else:
            geo[o.name] = (np.array([v.co[:] for v in o.data.vertices]), np.array([v.normal[:] for v in o.data.vertices]))
        assert len(geo[o.name][0]) == len(o.data.vertices), (o.name, len(geo[o.name][0]), len(o.data.vertices))
        vs += [tuple(v) for v in geo[o.name][0]]
        fs += [tuple(i + base for i in lt.vertices) for lt in o.data.loop_triangles]
    tree = BVHTree.FromPolygons(vs, fs)
    rng = np.random.default_rng(3)
    # direcciones repartidas en media esfera (con más peso hacia la normal)
    u, w = rng.random(rays), rng.random(rays)
    r, phi = np.sqrt(u), 2 * np.pi * w
    hemi = np.stack([r * np.cos(phi), r * np.sin(phi), np.sqrt(1 - u)], axis=1)
    for o in objs:
        me = o.data
        out = np.ones((len(me.vertices), 4), np.float32)
        Vo, No = geo[o.name]
        for vi in range(len(me.vertices)):
            n = No[vi]
            a = np.cross(n, [0.0, 0.0, 1.0] if abs(n[2]) < 0.9 else [1.0, 0.0, 0.0])
            a /= np.linalg.norm(a) + 1e-12
            b = np.cross(n, a)
            org = Vector(Vo[vi]) + Vector(n) * (0.012 * reach)
            occ = 0.0
            for h in hemi:
                d = a * h[0] + b * h[1] + n * h[2]
                hit = tree.ray_cast(org, Vector(d), reach)
                if hit[0] is not None:
                    occ += 1.0 - 0.6 * hit[3] / reach
            out[vi, 0] = 1.0 - occ / rays
        while len(me.color_attributes):
            me.color_attributes.remove(me.color_attributes[0])
        attr = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        # (un poco emparejado con los vecinos: con pocos rayos queda con grano)
        E = np.array([e.vertices[:] for e in me.edges])
        ao = out[:, 0].astype(np.float64)
        for _ in range(2):
            acc, cnt = np.zeros(len(ao)), np.zeros(len(ao))
            np.add.at(acc, E[:, 0], ao[E[:, 1]])
            np.add.at(acc, E[:, 1], ao[E[:, 0]])
            np.add.at(cnt, E[:, 0], 1.0)
            np.add.at(cnt, E[:, 1], 1.0)
            ao = 0.5 * ao + 0.5 * acc / np.maximum(cnt, 1.0)
        out[:, 0] = out[:, 1] = out[:, 2] = ao
        attr.data.foreach_set("color", out.ravel())
        me.color_attributes.active_color = attr
        me.color_attributes.render_color_index = me.color_attributes.find("Col")
        print(f"   sombra propia de {o.name}: de {ao.min():.2f} a {ao.max():.2f}, típica {np.median(ao):.2f}")


def shade_skin(arm, objs, body, reach=0.10):
    """La sombra propia de las prendas y el calzado de una skin de la Carrera, en el color de sus vértices (ver
    bake_shade). Se calcula con Tiny en pose A (los brazos abiertos 42 grados): en reposo los brazos cuelgan pegados
    al cuerpo, y la sombra del brazo sobre el costado del buzo quedaría pintada ahí aunque el brazo se mueva al
    correr. Así queda solo lo que es de la prenda: los pliegues, debajo del buzo abolsado, el cuello, el revés de la
    pollera. Deja el esqueleto como estaba (sin pose)."""
    pose_a(arm)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    posed = {}
    for o in objs:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        M = np.array(ev.matrix_world)
        V = np.array([v.co[:] for v in me.vertices]) @ M[:3, :3].T + M[:3, 3]
        N = np.array([v.normal[:] for v in me.vertices]) @ np.linalg.inv(M[:3, :3])
        posed[o.name] = (V, N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12))
        ev.to_mesh_clear()
    bake_shade(objs, world_mesh(body), reach, posed=posed)
    for pb in arm.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()


def cloth_shadow(V, N, occl, reach, edges=None, skip=None, rays=24, bias=0.5):
    """La sombra que la ropa le hace al cuerpo: para cada punto del cuerpo (V, con su normal N), cuánta luz le dejan
    pasar las prendas (1 = toda, 0 = ninguna). De cada punto salen `rays` rayos repartidos alrededor de su normal y
    corridos hacia arriba (`bias`: la luz viene de arriba, así pesa más lo que tiene encima: el ruedo de la pollera
    sobre el muslo, la manga sobre la muñeca, el cuello del chaleco); cuenta los que tocan una prenda (`occl`: lista de
    vértices y triángulos) a menos de `reach`, más cuanto más cerca. Solo la ropa hace sombra acá: la del cuerpo sobre
    sí mismo ya la trae cada juego. `skip`: puntos que no se calculan (el pelo); `edges`: aristas de la malla, para
    emparejar un poco el resultado entre vecinos (con pocos rayos queda con grano)."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    vs, fs = [], []
    for Vo, To in occl:
        base = len(vs)
        vs += [tuple(float(c) for c in v) for v in Vo]
        fs += [tuple(int(i) + base for i in tri) for tri in To]
    tree = BVHTree.FromPolygons(vs, fs)
    rng = np.random.default_rng(11)
    u, w = rng.random(rays), rng.random(rays)
    r, phi = np.sqrt(u), 2 * np.pi * w
    hemi = np.stack([r * np.cos(phi), r * np.sin(phi), np.sqrt(1 - u)], axis=1)
    up = np.array([0.0, 0.0, 1.0])
    out = np.ones(len(V))
    near = 0
    cerca = np.zeros(len(V), bool)
    for i in range(len(V)):
        if skip is not None and skip[i]:
            continue
        q = V[i]
        if tree.find_nearest(Vector(q), reach * 1.4)[0] is None:
            continue
        cerca[i] = True
        if tree.find_nearest(Vector(q), reach)[0] is None:
            continue
        near += 1
        n = N[i]
        a = np.cross(n, up if abs(n[2]) < 0.9 else [1.0, 0.0, 0.0])
        a /= np.linalg.norm(a) + 1e-12
        b = np.cross(n, a)
        org = Vector(q + n * (0.03 * reach))
        occ = cnt = 0.0
        for h in hemi:
            d = a * h[0] + b * h[1] + n * h[2] + bias * up
            d /= np.linalg.norm(d) + 1e-12
            if d @ n < 0.08:
                continue
            cnt += 1.0
            hit = tree.ray_cast(org, Vector(d), reach)
            if hit[0] is not None:
                # (lo que está lejos casi no cuenta: es una sombra de contacto. Contando la mitad lo que está a
                # `reach`, el volado de un vestido sin breteles oscurecía todo el pecho, hasta las clavículas)
                occ += 1.0 - hit[3] / reach
        if cnt:
            out[i] = 1.0 - min(1.0, 1.5 * occ / cnt)
    # Desenfocada en el espacio (no por la malla): cada punto, el promedio de los que tiene a menos de 3 `sigma` y
    # miran más o menos para el mismo lado. La sombra va por vértice (en el Maquillaje) y la malla del cuerpo tiene
    # triángulos largos y disparejos: con el borde de la sombra neto (debajo del ruedo pasa de toda a nada en 1 cm),
    # quedaba dibujado en dientes con la forma de los triángulos. Emparejar entre vecinos de la malla no alcanzaba.
    from mathutils import kdtree
    sigma = 0.13 * reach
    ok = np.ones(len(V), bool) if skip is None else ~np.asarray(skip)
    ids = np.nonzero(ok)[0]
    kd = kdtree.KDTree(len(ids))
    for k, i in enumerate(ids):
        kd.insert(V[i], k)
    kd.balance()
    base = out.copy()
    for i in np.nonzero(cerca)[0]:
        # (los 64 más cercanos: donde la malla es muy fina, como los hombros afinados del modelo con esqueleto, a
        # menos de 3 sigma hay miles y el paso tardaba diez minutos; ahí los triángulos son chicos y no hace falta)
        found = kd.find_n(V[i], 64)
        j = ids[[f[1] for f in found]]
        w = np.exp(-0.5 * (np.array([f[2] for f in found]) / sigma) ** 2) * np.clip(N[j] @ N[i], 0.0, 1.0)
        if w.sum() > 1e-9:
            out[i] = float((w * base[j]).sum() / w.sum())
    print(f"sombra de la ropa sobre el cuerpo: {near} de {len(V)} puntos cerca de la ropa; con sombra (menos de 0,9): "
          f"{int((out < 0.9).sum())}; con mucha (menos de 0,5): {int((out < 0.5).sum())}")
    return out


def body_shade(arm, body, objs, reach=0.12):
    """La sombra de la ropa sobre el cuerpo de una skin de la Carrera (ver cloth_shadow), por vértice del cuerpo. Con
    Tiny en pose A (como shade_skin): en reposo las manos cuelgan pegadas a la pollera y quedarían oscuras aunque el
    brazo se mueva. Deja el esqueleto como estaba."""
    before = arm.data.pose_position
    pose_a(arm)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()

    def posed(o):
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        M = np.array(ev.matrix_world)
        V = np.array([v.co[:] for v in me.vertices]) @ M[:3, :3].T + M[:3, 3]
        N = np.array([v.normal[:] for v in me.vertices]) @ np.linalg.inv(M[:3, :3])
        T = np.array([lt.vertices[:] for lt in me.loop_triangles])
        ev.to_mesh_clear()
        return V, N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12), T

    V, N, _T = posed(body)
    assert len(V) == len(body.data.vertices), (len(V), len(body.data.vertices))
    occl = [(q[0], q[2]) for q in (posed(o) for o in objs)]
    shade = cloth_shadow(V, N, occl, reach, edges=np.array([e.vertices[:] for e in body.data.edges]))
    for pb in arm.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    arm.data.pose_position = before
    bpy.context.view_layer.update()
    return shade


def skin_under(busto, out):
    """La textura del modelo del juego con la remera de siempre repintada como piel, para debajo de los vestidos
    (escotados o sin breteles): cada texel de la remera toma el color de la piel de verdad más cercana en el cuerpo, y
    también lo que queda pegado a su borde (ahí la textura trae la piel lavada y una línea de sombra). Es lo de "piel"
    de ropa_piel.py (que lo hace para la textura del modelo con esqueleto, que no tiene la cara corregida), sobre el
    modelo del juego traído al espacio del esqueleto; el pelo (color de los vértices, R) no se toca. Un relleno de
    un solo color hecho en el shader se notaba de cerca: una musculosa color durazno."""
    from ropa_piel import TOP, hsv, near, pad, raster, tree
    me = busto.data
    me.calc_loop_triangles()
    Mw = np.array(busto.matrix_world)
    V = coords(busto) @ Mw[:3, :3].T + Mw[:3, 3]
    uvl = me.uv_layers.active.data
    tris = np.array([t.vertices[:] for t in me.loop_triangles])
    uv = np.array([[uvl[l].uv[:] for l in t.loops] for t in me.loop_triangles])
    # (la textura, del archivo que usa el juego: al importar un .glb con color en los vértices, Blender mete un
    # nodo entre la imagen y el color base, y base_image no la encuentra)
    img = bpy.data.images.load(str(BUSTO.with_name("tiny_busto_Image_0.png")))
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    tex = px.reshape(h, w, 4)[..., :3].copy()
    att = me.color_attributes[0]
    red = np.array([d.color[0] for d in att.data])
    if att.domain == "CORNER":
        hv = np.zeros(len(me.vertices))
        np.maximum.at(hv, np.array([l.vertex_index for l in me.loops]), red)
        red = hv
    hair = (red > 0.5)[tris].any(axis=1)
    P, TI = raster(uv, V[tris], w, h)
    covered = (TI >= 0) & ~hair[np.maximum(TI, 0)]
    z, x = np.nan_to_num(P[..., 2], nan=-9), np.nan_to_num(P[..., 0], nan=9)
    hue, sat, val = hsv(tex)
    white = covered & (sat < 0.16) & (val > 0.5)
    skin = covered & (sat > 0.2) & (sat < 0.6) & ((hue < 15) | (hue > 340)) & (val > 0.45)
    top = white & (z > TOP[0]) & (z < TOP[1]) & (np.abs(x) < 0.19)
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
    piel = pad(piel, done, TI >= 0)
    # En la transparencia va dónde estaba la remera, con el borde esfumado (A = 1 - 0,9 x cuánto: nunca baja de 0,1,
    # porque Godot, al importar, pisa el color de lo que tiene menos de 20/255). El juego cambia ahí la luz (la de la
    # ficha es la de la remera blanca) de a poco: con la zona que marca la malla, de borde neto, se veía el contorno.
    soft = done.astype(np.float32)
    for _ in range(3):
        for ax in (0, 1):
            soft = sum(np.roll(soft, k, ax) for k in range(-5, 6)) / 11.0
    soft = np.maximum(soft, done * 0.999)
    res = bpy.data.images.new("cuerpo_piel", w, h, alpha=True)
    full = np.ones((h, w, 4), np.float32)
    full[..., :3] = piel
    full[..., 3] = 1.0 - 0.9 * np.clip(soft * 1.6 - 0.3, 0.0, 1.0)
    res.pixels.foreach_set(full.ravel())
    res.filepath_raw = str(out)
    res.file_format = "PNG"
    res.save()
    print(f"textura del modelo del juego con la remera como piel: {out.name} ({w}x{h}); {int(top.sum())} texels de la remera y "
          f"{int(close.sum())} pegados a su borde; referencia: {len(ys)} texels de piel")


def export_makeup(sc, arm, body, pieces, info, datos, tapa, desde):
    """El conjunto para el Maquillaje (ver arriba). El modelo del juego y el que tiene esqueleto son la misma Tiny en
    la misma pose (la de reposo), en otra escala y con otro origen. La escala: los dos miden lo mismo de los pies a
    la punta del pelo (1,60 m el del esqueleto; el del juego, en px). El corrimiento: de las piernas y la cadera
    (ahí las dos mallas son la misma piel; arriba, el modelo del juego lleva el pelo pegado), por cercanía.
    Con ella las prendas, ya deformadas por el esqueleto en la pose quieta (con la falda como la dejó su física), pasan
    al espacio del modelo del juego como mallas sueltas; y el modelo del juego viene al espacio del esqueleto para
    calcularle la máscara (lo que queda dentro del calzado o debajo de la ropa no se dibuja), en su propio UV. Para
    saber qué es mano, cuello o cabeza (que no se esconden nunca), cada vértice del modelo del juego toma el hueso que
    más pesa en el vértice más cercano del modelo con esqueleto."""
    from mathutils import kdtree
    quieta = bpy.data.actions.get("quieta")
    arm.data.pose_position = "POSE"
    mp.use_action(arm, quieta)
    sc.frame_set(int(quieta.frame_range[1]) if quieta else 0)
    bpy.context.view_layer.update()
    before = set(sc.objects)
    bpy.ops.import_scene.gltf(filepath=str(BUSTO))
    new = [o for o in sc.objects if o not in before]
    busto = max((o for o in new if o.type == "MESH"), key=lambda o: len(o.data.vertices))
    for o in new:
        if o is not busto:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.object.select_all(action="DESELECT")
    busto.select_set(True)
    bpy.context.view_layer.objects.active = busto
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    Vb = coords(busto)
    Vr, _T = world_mesh(body)
    low = Vr[:, 2] < 0.55 * Vr[:, 2].max()                     # piernas y cadera: sin pelo en ninguno de los dos
    hb = Vb[:, 2].max() - Vb[:, 2].min()
    lowb = Vb[:, 2] < Vb[:, 2].min() + 0.62 * hb
    top = max(float(world_mesh(o)[0][:, 2].max()) for o in sc.objects
              if o.type == "MESH" and o is not busto and (o is body or o.name.startswith("pelo")))
    s = hb / (top - float(Vr[:, 2].min()))
    rng = np.random.default_rng(1)
    pick = rng.choice(np.nonzero(low)[0], 9000, replace=False)
    tr, err = offset(Vr[pick], Vb[lowb], s)
    # control: el torso de frente (pecho y panza, sin pelo encima), con ese mismo corrimiento
    from mathutils import kdtree as _kdt
    kd2 = _kdt.KDTree(len(Vb))
    for i, q in enumerate(Vb):
        kd2.insert(q, i)
    kd2.balance()
    fr = np.nonzero((Vr[:, 2] > 0.95) & (Vr[:, 2] < 1.20) & (np.abs(Vr[:, 0]) < 0.09) & (Vr[:, 1] < np.median(Vr[:, 1])))[0]
    e2 = np.array([kd2.find(s * Vr[i] + tr)[2] for i in fr[::7]])
    print(f"control en el pecho y la panza de frente: {np.median(e2) / s * 1000:.1f} mm (mediana), {np.percentile(e2, 90) / s * 1000:.1f} (el 90 %)")
    print(f"modelo del juego: {len(Vb)} vértices; del esqueleto al juego: escala {s:.2f} px por metro, corrimiento {np.round(tr, 2)}; "
          f"entre las dos pieles queda {np.median(err) / s * 1000:.1f} mm (mediana) y {np.percentile(err, 90) / s * 1000:.1f} (el 90 %)")
    M = Matrix.Identity(4)
    for i in range(3):
        M[i][i] = s
        M[i][3] = tr[i]
    # las prendas, quietas, en el espacio del modelo del juego
    from mathutils.bvhtree import BVHTree
    busto.data.calc_loop_triangles()
    Tb = np.array([lt.vertices[:] for lt in busto.data.loop_triangles])
    Vt, Tall, _Tt, _ia, _dm, _to, _fu = body_trees(body)      # el cuerpo del modelo con esqueleto (sin pelo), en px del juego
    body_tree = BVHTree.FromPolygons([tuple(v) for v in s * Vt + tr], [tuple(int(i) for i in tri) for tri in Tall])
    if CFG.get("plancha"):      # (prendas con mangas: la tela atrapada entre el brazo y el torso; ver iron_armpits)
        es_brazo = _ia[Tall].all(axis=1)
        arm_tree = BVHTree.FromPolygons([tuple(v) for v in s * Vt + tr], [tuple(int(i) for i in tri) for tri in Tall[es_brazo]])
        torso_tree = BVHTree.FromPolygons([tuple(v) for v in s * Vt + tr], [tuple(int(i) for i in tri) for tri in Tall[~es_brazo]])
    dg = bpy.context.evaluated_depsgraph_get()
    made = []
    for name, o in pieces.items():
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        me.transform(M @ o.matrix_world)
        st = bpy.data.objects.new("ropa_" + name, me)
        sc.collection.objects.link(st)
        made.append(st)
        if name == CFG.get("calzado"):      # el calzado se ve chico: más liviano
            dm = st.modifiers.new("liviano", "DECIMATE")
            dm.ratio = min(1.0, 30000 / max(len(me.polygons), 1))
            bpy.context.view_layer.objects.active = st
            bpy.ops.object.modifier_apply(modifier=dm.name)
            print(f"   {st.name}: {len(st.data.polygons)} caras")
        else:
            zona = None
            if CFG.get("plancha"):
                piso = None if desde is None else desde * s + tr[2]
                sigue = None        # cuánto sigue cada vértice a los huesos del brazo (la manga)
                if len(o.data.vertices) == len(me.vertices):
                    gr = {g.index for g in o.vertex_groups if "Arm" in g.name or "Hand" in g.name}
                    sigue = np.array([sum(e.weight for e in v.groups if e.group in gr) for v in o.data.vertices])
                zona, cuanto = iron_armpits(me, arm_tree, torso_tree, s, brazo=sigue, floor=piso,
                                            **(CFG["plancha"] if isinstance(CFG["plancha"], dict) else {}))
                print(f"   {st.name}: tela atrapada entre el brazo y el torso, planchada (vértices, cm que se movió el que más y la mediana):",
                      cuanto, "· con los pesos de la manga" if sigue is not None else "· sin pesos: la manga, por cercanía")
                if sigue is not None:       # los surcos de las mangas (ver fill_grooves)
                    en_manga = np.clip((sigue - 0.3) / 0.3, 0.0, 1.0)
                    if piso is not None:
                        en_manga *= np.clip((np.array([v.co[2] for v in me.vertices]) - piso) / (0.03 * s), 0.0, 1.0)
                    _surcos, cuanto = fill_grooves(me, arm_tree, torso_tree, s, en_manga, sigue)
                    print(f"   {st.name}: surcos de las mangas rellenados (vértices, cm que se movió el que más y la mediana):", cuanto)
            print(f"   {st.name}: caras que no se ven desde ningún lado (sacadas, quedan):",
                  drop_hidden(me, body_tree, 1.5 * s))
    bake_shade(made, (Vb, Tb), 0.10 * s)
    # la sombra que la ropa le hace al cuerpo (por vértice del modelo del juego; va en el canal verde de la máscara)
    occl = []
    for o in made:
        o.data.calc_loop_triangles()
        occl.append((coords(o), np.array([lt.vertices[:] for lt in o.data.loop_triangles])))
    att = busto.data.color_attributes[0]
    red = np.array([d.color[0] for d in att.data])
    if att.domain == "CORNER":
        hv = np.zeros(len(busto.data.vertices))
        np.maximum.at(hv, np.array([l.vertex_index for l in busto.data.loops]), red)
        red = hv
    Nb = np.array([v.normal[:] for v in busto.data.vertices])
    prueba = bool(os.environ.get("ROPA_MAQ_PRUEBA"))      # (solo la prenda, a otro archivo; no toca lo del juego)
    shade = None if prueba else cloth_shadow(Vb, Nb, occl, 0.12 * s, edges=np.array([e.vertices[:] for e in busto.data.edges]),
                                             skip=red > 0.5)
    # (el material del juego usa el color y el relieve: el mapa de metal y aspereza no se exporta. Godot guarda cada
    # textura de un .glb aparte, y cargada en el celular ocupa 20 MB de memoria)
    for o in made:
        for mat in o.data.materials:
            for node in mat.node_tree.nodes:
                if node.type == "BSDF_PRINCIPLED":
                    for name, value in (("Metallic", 0.0), ("Roughness", 0.6)):
                        for l in list(node.inputs[name].links):
                            mat.node_tree.links.remove(l)
                        node.inputs[name].default_value = value
    bpy.ops.object.select_all(action="DESELECT")
    for o in made:
        o.select_set(True)
    bpy.context.view_layer.objects.active = made[0]
    out = D / (f"maq_{LOOK}_prueba.glb" if prueba else f"maq_{LOOK}.glb")
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", use_selection=True, export_apply=True,
                              export_image_format="JPEG", export_jpeg_quality=94, export_materials="EXPORT",
                              export_animations=False, export_skins=False, export_vertex_color="ACTIVE")
    for o in made:
        o.data.calc_loop_triangles()
    print(f"exportado: {out.name} {out.stat().st_size / 1e6:.2f} MB; piezas: {[o.name for o in made]}; "
          f"triángulos: {sum(len(o.data.loop_triangles) for o in made)}")
    if prueba:
        print("listo (prueba: sin la máscara)")
        return
    # la máscara: el modelo del juego, traído al espacio del esqueleto, con el hueso de cada vértice
    busto.matrix_world = M.inverted()
    bpy.context.view_layer.update()
    arm.data.pose_position = "REST"
    bpy.context.view_layer.update()
    Vrest = coords(body) @ np.array(body.matrix_world)[:3, :3].T + np.array(body.matrix_world)[:3, 3]
    names = [g.name for g in body.vertex_groups]
    dom = np.zeros(len(Vrest), np.int64)
    for v in body.data.vertices:
        if len(v.groups):
            dom[v.index] = max(v.groups, key=lambda e: e.weight).group
    kd = kdtree.KDTree(len(Vrest))
    for i, q in enumerate(Vrest):
        kd.insert(q, i)
    kd.balance()
    Mi = np.array(busto.matrix_world)
    Vbr = Vb @ Mi[:3, :3].T + Mi[:3, 3]
    bone = dom[np.array([kd.find(q)[1] for q in Vbr])]
    for gi in np.unique(bone):
        busto.vertex_groups.new(name=names[gi]).add([int(i) for i in np.nonzero(bone == gi)[0]], 1.0, "REPLACE")
    n = body_mask(busto, info, side=2048, cover=tapa, above=desde, out=D / f"maq_{LOOK}_mascara.png", tight_neck=True, shade=shade)
    if not (OUT / "maq_cuerpo_piel.png").exists() or os.environ.get("ROPA_MAQ_PIEL"):
        skin_under(busto, OUT / "maq_cuerpo_piel.png")
    print("máscara del modelo del juego: texels que no se dibujan:", n)
    datos.update(mascara=True, sombra=True, escala=round(s, 3), alza_px=round(datos["alza"] * s, 1))
    (D / f"maq_{LOOK}.json").write_text(json.dumps(datos, indent=1), encoding="utf-8")
    print("listo")


def export(sc, arm, acts, meshes):
    ad = arm.animation_data
    arm.data.pose_position = "POSE"
    mp.use_action(arm, None)
    while ad.nla_tracks:
        ad.nla_tracks.remove(ad.nla_tracks[0])
    for extra in [a for a in bpy.data.actions if a not in acts]:
        bpy.data.actions.remove(extra)
    for a in acts:
        track = ad.nla_tracks.new()
        track.name = a.name
        strip = track.strips.new(a.name, int(a.frame_range[0]), a)
        if hasattr(strip, "action_slot") and strip.action_slot is None and len(a.slots):
            strip.action_slot = a.slots[0]
    sc.frame_set(0)
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes + [arm]:
        o.select_set(True)
    out = D / (f"skin_{LOOK}.glb" if SKIN else f"tiny_{LOOK}_corre.glb")
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", use_selection=True, export_apply=False,
                              export_image_format="JPEG", export_jpeg_quality=90, export_materials="EXPORT",
                              export_animations=True, export_skins=True, export_animation_mode="ACTIONS",
                              export_vertex_color="ACTIVE" if SKIN else "MATERIAL")
    if SKIN or not CFG.get("visor", True):
        print(f"exportado: {out.name} {out.stat().st_size / 1e6:.2f} MB; acciones: {[a.name for a in acts]}")
        return out
    b64 = base64.b64encode(out.read_bytes())
    nparts = -(-len(b64) // LIMIT)
    size = (-(-len(b64) // nparts) + 3) // 4 * 4
    for old in TXT.parent.glob(TXT.stem + "*.txt"):
        old.unlink()
    parts = []
    for i in range(nparts):
        path = TXT if i == 0 else TXT.with_name(f"{TXT.stem}_{i + 1}.txt")
        path.write_bytes(b64[i * size:(i + 1) * size])
        parts.append(f"{path.name} {len(b64[i * size:(i + 1) * size]) / 1e6:.2f} MB")
    print(f"exportado: {out.name} {out.stat().st_size / 1e6:.2f} MB; acciones: {[a.name for a in acts]}; visor: " + ", ".join(parts))
    return out


def views(sc, arm, acts, periods):
    """ROPA_VISTAS=correr:0-19,salto:0-56:3 -> los cuadros pedidos de cada acción (inicio-fin[:paso]), en tres vistas."""
    folder = Path(os.environ.get("ROPA_VISTAS_DIR", str(D)))
    folder.mkdir(parents=True, exist_ok=True)
    byname = {a.name: a for a in acts}
    shots = None
    for item in os.environ["ROPA_VISTAS"].split(","):
        name, span = item.split(":", 1)
        bits = span.split(":")
        a, b = (int(v) for v in bits[0].split("-"))
        mp.use_action(arm, byname[name])
        for f in range(a, b + 1, int(bits[1]) if len(bits) > 1 else 1):
            sc.frame_set(f)
            box = (1.0, 0.82, 640, 640) if os.environ.get("ROPA_VISTAS_CERCA") else (1.95, 0.80, 480, 640)
            todo = [("tres", -35, box), ("perfil", -90, box), ("atras3", -145, box)]
            if shots is None:
                shots = render(sc, folder, todo, prefix=f"{name}_{f:03d}_")
                try:
                    sc.eevee.taa_render_samples = 24
                except Exception:
                    pass
            else:
                pivot, cam = shots
                for vname, ang, (scale, z, w, h) in todo:
                    cam.data.ortho_scale = scale
                    pivot.location = (0, -0.06, z)
                    pivot.rotation_euler = (0, 0, math.radians(ang))
                    sc.render.resolution_x, sc.render.resolution_y = w, h
                    sc.render.filepath = str(folder / f"{name}_{f:03d}_{vname}.png")
                    bpy.ops.render.render(write_still=True)


def main():
    sc, arm, body = load_body(CFG["cuerpo"], rest=False, smooth=bool(CFG["cuerpo"]))
    acts, periods = retime(arm)
    if os.environ.get("ROPA_ACCIONES"):         # solo esas animaciones (las demás se sacan del archivo)
        quedan = os.environ["ROPA_ACCIONES"].split(",")
        for a in [a for a in acts if a.name not in quedan]:
            periods.pop(a.name, None)
            bpy.data.actions.remove(a)
        acts = [a for a in bpy.data.actions if a.name in quedan]
        print("animaciones que quedan:", [a.name for a in acts])
    mp.use_action(arm, None)
    arm.data.pose_position = "REST"
    bpy.context.view_layer.update()
    pieces = {name: attach(sc, arm, name) for name in CFG["prendas"]}
    extra = []
    datos = {"look": LOOK, "cuerpo": CFG["cuerpo"] or "", "alza": 0.0, "mascara": False, "prendas": list(CFG["prendas"]),
             "calzado": CFG.get("calzado") or ""}
    if CFG.get("calzado"):
        shoes = attach(sc, arm, CFG["calzado"])
        info = json.loads((OUT / CFG["calzado"] / "calzado.json").read_text())
        datos["alza"] = info["alza"]
        if CFG.get("aclara"):       # el mismo calzado en un tono más claro (la suela y la tapa del taco, oscuras, quedan)
            img = base_image(shoes)
            w, h = img.size
            px = np.empty(w * h * 4, np.float32)
            img.pixels.foreach_get(px)
            px = px.reshape(h, w, 4)
            rgb = px[..., :3]
            upper = ((rgb @ np.array([0.299, 0.587, 0.114], np.float32)) > 0.33)[..., None]
            k = CFG["aclara"]["cuanto"]
            px[..., :3] = np.where(upper, rgb * (1 - k) + np.array(CFG["aclara"]["hacia"], np.float32) * k, rgb)
            img.pixels.foreach_set(px.ravel())
            img.update()
            print("calzado aclarado:", CFG["aclara"])
    else:
        info = None
    tapa, desde = [], None
    if SKIN and (info is not None or CFG.get("cubre")):
        arm.data.pose_position = "REST"
        bpy.context.view_layer.update()
        tapa = [pieces[n] for n in CFG["prendas"]] if CFG.get("cubre") else []
        # (hasta 7 cm debajo de la cintura la pollera va pegada a la cadera y no deja ver nada: ahí también se tapa)
        desde = json.loads((OUT / CFG["prendas"][0] / "ajuste.json").read_text())["cintura"] - 0.07 if CFG.get("cubre_desde_cintura") else None
    if MAQ:     # en el Maquillaje Tiny está quieta: todo lo que tiene tela encima se esconde (también debajo de una
        tapa, desde = [pieces[n] for n in CFG["prendas"]], None     # pollera: donde apoya la mano asomaba el short)
    if SKIN and not MAQ:
        # la sombra que la ropa y el calzado le hacen al cuerpo, en el canal verde de la máscara (el juego no tiene
        # sombras): todas las skins llevan máscara, aunque no escondan nada
        shade = body_shade(arm, body, [pieces[n] for n in CFG["prendas"]] + ([shoes] if info is not None else []))
        arm.data.pose_position = "REST"
        bpy.context.view_layer.update()
        print("máscara del cuerpo: texels que no se dibujan (dentro del calzado o debajo de la ropa):",
              body_mask(body, info, cover=tapa, above=desde, shade=shade))
        datos["mascara"] = True
        datos["sombra"] = True
        if os.environ.get("ROPA_SOLO_MASCARA"):    # solo rehacer la máscara y la sombra (sin la física ni exportar)
            print("listo (solo la máscara)")
            return
    if info is not None and MAQ:
        pieces[CFG["calzado"]] = shoes
    elif info is not None:
        if info.get("afina"):
            print("cuerpo: vértices de las piernas afinados dentro de las zapatillas:", taper_legs(body, info["afina"]))
        print("cuerpo: caras sacadas (lo que queda dentro del calzado):", hide_below(body, info["corte"], info.get("frente")),
              f"; con el calzado Tiny queda {100 * info['alza']:.1f} cm más alta (el piso va a z = {-info['alza']:.3f} m)")
        # (las zapatillas bajas doblan con los dedos de Tiny, ropa_calzado.py: no llevan hueso propio para la punta)
        extra = [] if info.get("bajo") else toe_bones(arm, shoes, info, acts, periods)
        pieces[CFG["calzado"]] = shoes
    bones = [b.name for b in arm.data.bones if not b.name.startswith(("pelo", "falda", "bota"))]
    bix = {n: i for i, n in enumerate(bones)}
    rest_inv = np.linalg.inv(np.array([mp.mat(arm.data.bones[n].matrix_local) for n in bones]))
    names = []
    F = CFG.get("falda")
    if F and not os.environ.get("ROPA_SIN_FISICA"):
        cloth = pieces[F["prenda"]]
        mp.use_action(arm, None)
        arm.data.pose_position = "REST"
        bpy.context.view_layer.update()
        _V, _T, _Tt, _ia, _dom, torso, _full = body_trees(body)
        Pw = coords(cloth) @ np.array(cloth.matrix_world)[:3, :3].T + np.array(cloth.matrix_world)[:3, 3]
        _l, _o, _i, sd = nearest(torso, Pw)
        P, sd = to_arm(arm, Pw), 100.0 * sd
        zw = to_arm(arm, [[0.0, 0.0, json.loads((OUT / F["prenda"] / "ajuste.json").read_text())["cintura"]]])[0][2]
        ok = None
        if F.get("sin_mangas"):     # la pollera: lo que no sigue a los brazos
            gi = [g.index for g in cloth.vertex_groups if g.name.endswith(("Shoulder", "Arm", "ForeArm", "Hand"))]
            ok = np.array([sum(e.weight for e in v.groups if e.group in gi) < 0.5 for v in cloth.data.vertices])
            print(f"falda: {int((~ok).sum())} vértices de las mangas quedan afuera")
        chains, axis = rf.build_chains(P if ok is None else P[ok], (sd > 0.6) if ok is None else (sd > 0.6)[ok], zw, F["cadenas"], F["huesos"])
        print(f"falda: {len(chains)} cadenas de {F['huesos']} huesos desde z {zw:.1f} cm; eje {axis[0]:.1f}, {axis[1]:.1f}; largo "
              f"{np.mean([np.linalg.norm(np.diff(c['J'], axis=0), axis=1).sum() for c in chains]):.1f} cm; radio en la cintura "
              f"{np.mean([np.hypot(c['J'][0][0] - axis[0], c['J'][0][1] - axis[1]) for c in chains]):.1f} y en el ruedo "
              f"{np.mean([np.hypot(c['J'][-1][0] - axis[0], c['J'][-1][1] - axis[1]) for c in chains]):.1f} cm")
        names = rf.add_bones(arm, chains, F["padre"])
        print("falda: vértices que siguen a las cadenas:", rf.weights(cloth, P, sd, chains, axis, only=ok), "de", len(P))
        (D / "falda_cadenas.json").write_text(json.dumps({
            "unidad": "cm, espacio del esqueleto (Z arriba, adelante -Y)", "eje": [round(float(v), 3) for v in axis], "padre": F["padre"],
            "parametros": {k: v for k, v in F.items() if k != "prenda"},
            "cadenas": [{"nombre": c["name"], "angulo": round(math.degrees(c["ang"]), 1), "articulaciones": np.round(c["J"], 3).tolist()}
                        for c in chains]}, indent=1), encoding="utf-8")
        Vb, Nb = rf.geometry(body, arm)
        cloud, caps = rf.colliders(body, arm, Vb, Nb, bones)
        arm.data.pose_position = "POSE"
        mods = [mo for o in sc.objects if o.type == "MESH" for mo in o.modifiers]
        for mo in mods:
            mo.show_viewport = False        # (no hace falta deformar las mallas en cada cuadro)
        if CFG.get("brazos") and not MAQ:
            open_arms(sc, arm, acts, periods, chains, axis, bones, rest_inv, caps, CFG["brazos"]["margen"], CFG["brazos"]["tope"])
        still = next((a for a in acts if a.name == "quieta"), acts[0])
        ref = mp.sample(sc, arm, still, 1, bones, rest_inv)[0]
        for a in acts:
            if os.environ.get("ROPA_SOLO", a.name) != a.name:
                continue
            period = periods[a.name]
            MB = mp.sample(sc, arm, a, period + 1, bones, rest_inv)
            jump = np.abs(MB[0] - MB[-1]).max()
            typical = np.median(np.abs(np.diff(MB, axis=0)).max(axis=(1, 2, 3)))
            named = True if a.name in mp.CYCLES else False if a.name in mp.ONCE or a.name in mp.ADVANCED else None
            cyclic = named if named is not None else bool(jump < 0.5 or jump < 2.5 * typical)
            repeat = cyclic and bool(jump < 0.5)
            rec, roots = rf.simulate(MB[:-1] if repeat else MB, cyclic, chains, bix, cloud, caps, mp.SPEED.get(a.name, 0.0), F, a.name,
                                     ref, closes=not cyclic and bool(jump < 10.0))
            err = rf.bake(arm, a, names, chains, MB[:, bix[F["padre"]]], rec, roots, repeat)
            print(f"   horneada: el ruedo horneado queda a {err:.2f} cm del simulado, como mucho")
        for mo in mods:
            mo.show_viewport = True
        for row in names:
            for n in row:
                arm.pose.bones[n].rotation_quaternion = (1, 0, 0, 0)
    arm.data.pose_position = "POSE"
    if MAQ:
        export_makeup(sc, arm, body, pieces, info, datos, tapa, desde)
        return
    meshes = [o for o in sc.objects if o.type == "MESH"]
    if SKIN:        # solo lo que se pone: el cuerpo y el pelo los pone el juego
        meshes = [o for o in meshes if o.name.startswith("prenda_")]
        (D / f"skin_{LOOK}.json").write_text(json.dumps(datos, indent=1), encoding="utf-8")
    if SKIN:        # la sombra propia de la ropa, horneada en el color de los vértices (el juego no tiene sombras)
        mp.use_action(arm, None)
        shade_skin(arm, meshes, body)
    if SKIN or CFG.get("solo_color"):
        for o in meshes:
            if o.name.startswith("prenda_"):
                # (en una skin las prendas conservan su mapa de relieve: los puntos del tejido, las costuras. El
                # calzado, que en la Carrera se ve chico, va solo con el color)
                liso = not SKIN or o.name == "prenda_" + str(CFG.get("calzado") or "")
                for mat in o.data.materials:
                    for node in mat.node_tree.nodes:
                        if node.type == "BSDF_PRINCIPLED":
                            for name, value in ((("Normal", None),) if liso else ()) + (("Metallic", 0.0), ("Roughness", 0.6)):
                                for l in list(node.inputs[name].links):
                                    mat.node_tree.links.remove(l)
                                if value is not None:
                                    node.inputs[name].default_value = value
    if not os.environ.get("ROPA_SIN_EXPORTAR"):     # primero se exporta: un render que se cae (la PC se suspende y se
        out = export(sc, arm, acts, meshes)          # pierde el video) no se lleva puesta la simulación
        flat = [n for row in names for n in row] + extra
        if not mp.validate(out, [a.name for a in acts], flat if not os.environ.get("ROPA_SOLO") else []):
            raise SystemExit("el .glb no pasó la validación")
        print("listo", flush=True)
    if SKIN:        # la miniatura para elegirla: Tiny quieta con el conjunto, sobre transparente
        while arm.animation_data.nla_tracks:
            arm.animation_data.nla_tracks.remove(arm.animation_data.nla_tracks[0])
        quieta = next((a for a in bpy.data.actions if a.name == "quieta"), None)
        mp.use_action(arm, quieta)
        sc.frame_set(0)
        sc.render.film_transparent = True
        sc.render.image_settings.color_mode = "RGBA"
        render(sc, D, [("mini", -16, (1.72, 0.80, 400, 700))], prefix="skin_")
        print("miniatura: skin_mini.png")
    if os.environ.get("ROPA_VISTAS"):               # (después de exportar, las acciones siguen en sus pistas)
        while arm.animation_data.nla_tracks:
            arm.animation_data.nla_tracks.remove(arm.animation_data.nla_tracks[0])
        views(sc, arm, [a for a in bpy.data.actions], periods)
    print("fin")


main()
