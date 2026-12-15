r"""Pone una prenda 3D de Meshy sobre el cuerpo de Tiny (Meshy 4), en Blender. Gratis.
  ROPA_LOOK=galaxia  tools\run_limited.ps1 <blender> -b -t 4 --factory-startup --python tools\tiny3d\ropa_ajuste.py
Entradas: art_source/ropa3d/<look>/prenda.glb (meshy_ropa.py modelo: una cáscara cerrada, con cara de afuera y de
adentro), <look>/caja.json (ropa_caja.py: dónde va la prenda sobre el cuerpo) y la Tiny entera (ropa_cuerpo.load_body:
con la textura del look y sin el relieve del top).
Qué hace:
  1. la endereza (el giro que mejor la espeja), la escala y la ubica según la caja, y la centra sobre el torso;
  2. suelda las costuras del UV y la aliviana (60 mil caras);
  3. mira qué es el derecho y qué el revés de la tela (la cáscara trae los dos) y dónde va ajustada: de la cintura
     (la parte más angosta de la prenda) para arriba: corpiño y breteles;
  4. lo ajustado lo PEGA al cuerpo (el derecho a 6 mm de la piel y el revés a 2, más el relieve propio de la tela:
     costuras y pliegues). Antes solo se sacaba hacia afuera la tela que se metía en el cuerpo, y los breteles y el
     escote quedaban tiesos, separados de los hombros y del pecho;
  5. lo que vuela (falda, tutú) queda como vino, sin meterse en el cuerpo;
  6. le pasa los pesos del esqueleto desde el cuerpo (lo que vuela lejos sigue a la cadera; la física de la falda la
     pone después ropa_conjunto.py).
Salidas: <look>/prenda_ajustada.glb (la prenda sola, con esqueleto, en el espacio del modelo), <look>/ajuste.json (la
altura de la cintura y otros datos para la física) y <look>/vista_<nombre>.png (ocho vistas de control).
Conjuntos sueltos con mangas o piernas ("pose": "A" y "suelta" en LOOKS; el ADVENTURE): la prenda se dibujó y se
modeló con Tiny en pose A (brazos y piernas abiertos: en reposo Tiny tiene los brazos pegados al cuerpo y Meshy le
pegaba la manga al torso). Acá el esqueleto se pone en esa misma pose (ropa_cuerpo.pose_a), la prenda se ubica sobre el
cuerpo posado, NO se pega (es ropa holgada: conserva su forma; solo sale hacia afuera lo que se mete en el cuerpo),
toma los pesos de la piel más cercana contando brazos y piernas, y al final se lleva al reposo con esos pesos
(ropa_cuerpo.to_rest): cuando el esqueleto se mueve, cada manga sigue a su brazo.
Variables: ROPA_SIN_RENDER=1 (no renderiza), ROPA_CARAS=<n> (caras de la prenda liviana; 60000),
ROPA_TEXTURA=retexturada (usa retexturada.glb, la textura que rehace Meshy), ROPA_SIN_PEGAR=1 (como antes: solo
despega lo que se mete).
"""
import json
import math
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector, kdtree
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ropa_cuerpo import (OUT, base_image, body_trees, coords, edges, import_piece, latest_glb, lighten, load_body,  # noqa: E402
                         nearest, pose_a, push_out, render, smoothstep, spread, to_rest, weld)

LOOK = os.environ.get("ROPA_LOOK", "galaxia")
D = OUT / LOOK
GAP = 0.006             # m: el derecho de la tela queda a esto de la piel...
GAP_IN = 0.002          # ...y el revés, a esto
FACES = int(os.environ.get("ROPA_CARAS", "60000"))
# por look: "brazos" (la tela también esquiva los brazos y las manos), "vuela" (m: desde qué distancia del cuerpo la
# tela sigue a la cadera y no a las piernas), "cuerpo" (qué textura del cuerpo lleva debajo: ropa_piel.py), "girar"
# (grados: la malla de la bailarina vino con el escote de adelante atrás; en las vistas de muestra de Meshy se ve),
# "cintura" (m: la altura donde termina lo ajustado, si la que se mide sola no sirve) y "color" (el color de la tela
# en el look de Diseño y cuánto se conserva del sombreado pintado: ver recolor) y "no_sube" (m: lo más que puede
# subir un vértice al pegarse al cuerpo; para los strapless: ver conform) y "axila" (el borde de arriba se baja a los
# costados: desde y hasta qué distancia del medio, m; cuánto de alto abarca desde arriba, m; y cuánto se aplasta).
# Para los conjuntos holgados con mangas ("suelta", "pose", "holgura", "recorta_abajo"): ver loose y trim_bottom;
# "falda" (el conjunto holgado termina en una pollera: ver skirt_waist, drape y loose), "mangas": "medir" (los brazos
# de Tiny se posan con la abertura que traen las mangas: ver sleeve_angle) y "corre_suave" (pasadas con las que se
# empareja el corrimiento de las mangas con el de la tela vecina: ver align_limbs) y "axila_suave" (pasadas con las
# que se emparejan los pesos alrededor de cada hombro: ver loose), "capas" (m: a cuánto de la piel quedan el revés y
# el derecho de la tela donde la prenda ajusta: ver push_stack) y "desdobla" (ver unfold; probado en el LUCY_TEEN: dejaba
# más dobleces de los que sacaba, no se usa)
LOOKS = {
    "galaxia": {"brazos": False, "vuela": (0.02, 0.10), "cuerpo": "galaxia"},
    "bailarina": {"brazos": False, "vuela": (0.02, 0.08), "cuerpo": "bailarina", "girar": 180,
                  "color": ((246, 165, 187), 0.35)},
    # el vestido tornasolado del look FASHION_COLOR (strapless: todo el corpiño va pegado al cuerpo)
    # el conjunto ADVENTURE entero (remera, chaleco, riñonera y jogger en una pieza): holgado y con mangas
    "adventure": {"pose": "A", "suelta": True, "brazos": True, "vuela": (0.5, 1.0), "cuerpo": None, "holgura": 0.004,
                  "recorta_abajo": 0.05},
    # el look LUCY_TEEN en una pieza: suéter holgado de mangas globo metido en una pollera acampanada (con física)
    "lucy": {"pose": "T", "suelta": True, "brazos": True, "vuela": (0.5, 1.0), "cuerpo": "galaxia", "holgura": 0.004,
             "falda": True, "mangas": "medir", "corre_suave": 10, "axila_suave": 90, "capas": (0.002, 0.008)},
    "color": {"brazos": False, "vuela": (0.02, 0.10), "cuerpo": "galaxia", "no_sube": 0.003,
              "axila": {"desde": 0.07, "hasta": 0.115, "alto": 0.075, "cuanto": 0.7}},
}
CFG = LOOKS[LOOK]
_nearest = nearest
RAYS = [Vector(d).normalized() for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (1, 1, 0), (-1, 1, 0), (1, -1, 0), (-1, -1, 0))]


def nearest_sure(bvh, P):
    """nearest (ropa_cuerpo) con el signo comprobado. Si un punto está adentro o afuera del cuerpo lo dice la normal de
    la cara más cercana, y cerca de un pliegue de la piel (la axila, el costado del pecho con el brazo levantado) esa
    normal puede mirar para cualquier lado: en el LUCY_TEEN en pose T, tela que estaba 3 cm AFUERA del costado
    derecho figuraba como 3 cm adentro, con la dirección de salida al revés, y al "despegarla" se la empujaba contra
    el cuerpo (650 vértices corridos hasta 8 cm: un agujero en el buzo y la axila rota). Acá, a todo punto que figura
    adentro se le tiran 8 rayos horizontales: si alguno no toca el cuerpo, el punto está afuera (de adentro de un
    cuerpo cerrado no se sale; hacia arriba no se tira: la cabeza no tiene tapa debajo del pelo)."""
    loc, out, idx, sd = _nearest(bvh, P)
    for i in np.nonzero(sd < -0.003)[0]:
        o = Vector(P[i])
        if any(bvh.ray_cast(o, d, 3.0)[0] is None for d in RAYS):
            sd[i], out[i] = -sd[i], -out[i]
    return loc, out, idx, sd


if CFG.get("capas"):
    nearest = nearest_sure
POSES = {"A": 42.0, "T": 80.0}      # cuánto se abren los brazos en cada pose de calce (ropa_cuerpo.pose_a, ropa_vistas.py)
ARMS_DEG = POSES.get(CFG.get("pose"), 42.0)     # con "mangas": "medir", lo que pidan las mangas
ARMS_FWD = 0.0          # ...y cuánto van hacia adelante


def symmetry_yaw(V):
    """El giro alrededor del eje vertical (grados) con el que la nube queda mejor espejada de izquierda a derecha."""
    rng = np.random.default_rng(1)
    P = V[rng.choice(len(V), min(6000, len(V)), replace=False)]
    c = (V.min(0) + V.max(0)) / 2

    def asym(deg):
        t = math.radians(deg)
        R = np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]])
        Q = (P - c) @ R.T
        kd = kdtree.KDTree(len(Q))
        for i, q in enumerate(Q):
            kd.insert(q, i)
        kd.balance()
        return float(np.mean([kd.find(m)[2] for m in Q * np.array([-1.0, 1.0, 1.0])]))

    best = min(range(-40, 41, 4), key=asym)
    best = min((best + d for d in range(-3, 4)), key=asym)
    return min((best + d / 4 for d in range(-3, 4)), key=asym)


def slab_center(V, z, half=0.012, xmax=None):
    m = np.abs(V[:, 2] - z) < half
    if xmax is not None:
        m &= np.abs(V[:, 0]) < xmax
    if m.sum() < 8:
        return None
    return (V[m, 1].min() + V[m, 1].max()) / 2


def source():
    """El archivo de la prenda: el último que dio Meshy (prenda.glb, prenda_2.glb...); con ROPA_TEXTURA=retexturada, el
    retexturado (la misma malla con otra textura)."""
    # (si Meshy rehízo la malla más liviana, meshy_ropa.py remalla, va esa)
    return latest_glb(D, ("retexturada", "prenda") if os.environ.get("ROPA_TEXTURA") == "retexturada" else ("remallada", "prenda"))


def load():
    sc, arm, body = load_body(CFG.get("cuerpo"), rest=True, smooth=bool(CFG.get("cuerpo")))
    if CFG.get("pose") in POSES:
        pose_a(arm, arms=ARMS_DEG)
        bpy.context.view_layer.update()
    src = source()
    print("prenda:", src.name)
    return sc, arm, body, import_piece(sc, src, "prenda_" + LOOK)


def recolor(cloth, tone, keep):
    """La tela de un solo color (tone, sRGB de 0 a 255), con el sombreado que traía pero más suave (su luz elevada a
    `keep`). Para la bailarina: Meshy le pintó al tutú manchones más oscuros y partes blancas que el look de Diseño
    no tiene (es todo del mismo rosa), y la retextura de Meshy le cambiaba los colores."""
    img = base_image(cloth)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    lum = px[:, :3] @ np.array([0.299, 0.587, 0.114], np.float32)
    ref = float(np.median(lum[lum > 0.05]))
    f = np.clip((np.maximum(lum, 1e-4) / ref) ** keep, 0.80, 1.10)
    px[:, :3] = np.clip(np.array(tone, np.float32)[None] / 255.0 * f[:, None], 0, 1)
    img.pixels.foreach_set(px.ravel())
    img.update()
    return ref


def place(cloth, bodyV):
    """Endereza, escala y ubica la prenda según la caja; la centra en profundidad sobre el torso."""
    box = json.loads((D / "caja.json").read_text())
    me = cloth.data
    V = np.array([v.co for v in me.vertices])
    # (un conjunto con riñonera cruzada no es simétrico: se endereza solo si el look no dice "sin_giro")
    yaw = 0.0 if CFG.get("sin_giro") else symmetry_yaw(V)
    t = math.radians(yaw + CFG.get("girar", 0))
    R = np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]])
    c = (V.min(0) + V.max(0)) / 2
    V = (V - c) @ R.T
    h, w = V[:, 2].max() - V[:, 2].min(), V[:, 0].max() - V[:, 0].min()
    s = (box["arriba"] - box["abajo"]) / h
    wide = (box["derecha"] - box["izquierda"]) / (w * s)
    V = V * s
    V[:, 0] += (box["izquierda"] + box["derecha"]) / 2 - (V[:, 0].min() + V[:, 0].max()) / 2
    V[:, 2] += box["abajo"] - V[:, 2].min()
    # en profundidad: el hueco de la prenda, centrado sobre el torso (en la parte de arriba, donde la prenda ajusta)
    top, H = box["arriba"], box["arriba"] - box["abajo"]
    dys = []
    for z in np.arange(top - 0.10, top - 0.42 * H, -0.02):
        a, b = slab_center(bodyV, z, xmax=0.11), slab_center(V, z, xmax=0.11)
        if a is not None and b is not None:
            dys.append(a - b)
    dy = float(np.median(dys)) if dys else 0.0
    V[:, 1] += dy
    if CFG.get("axila"):    # el borde de arriba, más bajo a los costados: ahí cae justo en la axila de Tiny (que tiene
        ax = CFG["axila"]   # los brazos pegados al cuerpo) y el volado del escote asomaba entre el brazo y el pecho
        z0 = box["arriba"] - ax["alto"]
        k = ax["cuanto"] * smoothstep(ax["desde"], ax["hasta"], np.abs(V[:, 0]))
        V[:, 2] = np.where(V[:, 2] > z0, z0 + (V[:, 2] - z0) * (1 - k), V[:, 2])
    me.vertices.foreach_set("co", V.ravel())
    me.update()
    print(f"prenda: giro {yaw:.2f} grados, escala {s:.4f}; su ancho da {wide:.3f} del de la caja; corrida en profundidad "
          f"{100 * dy:.1f} cm ({len(dys)} alturas); de z {V[:, 2].min():.3f} a {V[:, 2].max():.3f}, x {V[:, 0].min():.3f} a {V[:, 0].max():.3f}, "
          f"y {V[:, 1].min():.3f} a {V[:, 1].max():.3f}")
    return box


def sides(cloth, torso):
    """Derecho o revés de la tela, por vértice (de -1, revés, a 1, derecho): la cáscara de Meshy trae la cara de
    afuera y la de adentro, y la de adentro mira hacia el cuerpo. No se saca nada (sacando el revés quedaban tajos en
    los pliegues): el revés va más cerca de la piel que el derecho, y así las dos caras no se pisan donde la prenda
    ajusta. Con poco suavizado: en un bretel (un tubito de pocas caras) más pasadas mezclaban los dos lados."""
    me = cloth.data
    nf = len(me.polygons)
    C, N = np.zeros(nf * 3), np.zeros(nf * 3)
    me.polygons.foreach_get("center", C)
    me.polygons.foreach_get("normal", N)
    C, N = C.reshape(-1, 3), N.reshape(-1, 3)
    _loc, out, _idx, _sd = nearest(torso, C)
    score = np.einsum("ij,ij->i", N, out)            # > 0: mira hacia afuera, como la piel de al lado
    acc, cnt = np.zeros(len(me.vertices)), np.zeros(len(me.vertices))
    for p in me.polygons:
        for v in p.vertices:
            acc[v] += score[p.index]
            cnt[v] += 1
    return spread(acc / np.maximum(cnt, 1), edges(cloth), 2)


def waist(V, outer):
    """La altura (m) de la cintura de la prenda: donde es más angosta (el radio que abarca el derecho de la tela, por
    franjas de 1 cm), entre el busto y el ruedo. De ahí para arriba va pegada al cuerpo (corpiño, breteles); de ahí
    para abajo, la falda o el tutú vuelan. (Por la distancia a la piel no sirve: una falda con caída cuelga a 1 cm de
    la cadera y quedaba pegada a ella hasta medio muslo, con los pliegues aplastados.)"""
    top, bottom = float(V[:, 2].max()), float(V[:, 2].min())
    zs = np.arange(top - 0.20 * (top - bottom), bottom + 0.25 * (top - bottom), -0.01)
    rad = []
    for z in zs:
        m = outer & (np.abs(V[:, 2] - z) < 0.01)
        if m.sum() < 20:
            rad.append(9.0)
            continue
        c = (V[m, :2].min(0) + V[m, :2].max(0)) / 2
        rad.append(float(np.percentile(np.hypot(V[m, 0] - c[0], V[m, 1] - c[1]), 85)))
    print("   radio de la prenda por altura (z: cm):", " ".join(f"{z:.2f}:{100 * r:.1f}" for z, r in zip(zs[::2], rad[::2])))
    return CFG.get("cintura", float(zs[int(np.argmin(rad))]))


def conform(cloth, bvh, gap, tight, steps=4, rise=None):
    """Pega la tela al cuerpo donde va ajustada (tight, de 0 a 1 por vértice): cada vértice va al punto de la piel más
    cercano más su distancia (gap: el derecho más lejos que el revés) y el relieve propio de la tela (lo que su
    distancia a la piel se aparta de la de sus vecinos: costuras, pliegues, el canto del escote). En varios pasos,
    volviendo a buscar la piel más cercana en cada uno (de un saque, en los huecos se cruzaban vértices vecinos).
    Con `rise` (m), ningún vértice sube más que eso de donde estaba: en un vestido strapless, el borde del escote
    junto a la axila trepaba por el pliegue del brazo (la piel más cercana está hacia arriba) y quedaba una aleta.
    Devuelve cuántos vértices movió más de 1 mm y lo que más se movió uno (m)."""
    me = cloth.data
    V = coords(cloth)
    V0 = V.copy()
    top = None if rise is None else V0[:, 2] + rise
    E = edges(cloth)
    loc, out, _i, sd = nearest(bvh, V)
    relief = 0.7 * np.clip(sd - spread(sd, E, 12), -0.0015, 0.003)
    goal = gap + relief
    for k in range(steps):
        if k:
            loc, out, _i, sd = nearest(bvh, V)
        V += (tight / (steps - k))[:, None] * (loc + out * goal[:, None] - V)
        if top is not None:
            V[:, 2] = np.minimum(V[:, 2], top)
    for _ in range(2):      # y se afloja de costado: un bretel que volaba en arco, al apoyarse, quedaba fruncido
        V += 0.4 * tight[:, None] * (spread(V, E, 1, keep=0.0) - V)
        loc, out, _i, sd = nearest(bvh, V)
        V += tight[:, None] * (loc + out * goal[:, None] - V)
        if top is not None:
            V[:, 2] = np.minimum(V[:, 2], top)
    me.vertices.foreach_set("co", V.ravel())
    me.update()
    moved = np.linalg.norm(V - V0, axis=1)
    return int((moved > 0.001).sum()), float(moved.max())


def skin(cloth, body, arm, torsoV, torsoT, bvh, trees=None, pick=None, soften=None, hang=None, rounds=30, arc=None, inner=None):
    """Pesos del esqueleto: los del punto del cuerpo más cercano (sin los brazos); lo que vuela lejos del cuerpo sigue
    a la cadera. Con `trees` ([(árbol, triángulos), ...]) y `pick` (cuál le toca a cada vértice), cada vértice busca
    la piel más cercana en su propio árbol (ver loose: cada lado de un pantalón, solo en la pierna de su lado).
    `soften` (cuánto, de 0 a 1, por vértice): ahí los pesos se emparejan con los de los vecinos (el tiro de un
    pantalón, donde se juntan las dos piernas). `hang` (de 0 a 1 por vértice): cuánto cuelga de la cadera sin mirar
    la piel de al lado (una pollera: no sigue a los muslos; después le pone su física ropa_conjunto.py). `arc` (de 0
    a 1 por vértice, alrededor de cada hombro): ahí, la tela que está a mitad de camino entre el torso y el brazo
    reparte su peso con el hueso de media rotación del hombro (HalfArm, meshy_pesos.py): si sigue al brazo una parte
    A, queda con (1 - A)² del torso, 2A(1 - A) del de media rotación y A² del brazo, y al levantar el brazo va en arco.
    Mezclando solo torso y brazo, con el brazo bien arriba (el festejo) la tela de la axila de un buzo holgado se
    hundía hacia el hombro y asomaba el revés. (Probado en el LUCY_TEEN y descartado: la tela del costado del torso,
    lejos del hombro, salía hacia afuera como una aleta.) `inner` (qué vértices son del revés de la tela): toman los
    pesos del vértice del derecho que tienen más cerca (a menos de 2 cm), así las dos caras de la tela se mueven
    juntas y el revés no atraviesa el derecho (emparejando los pesos por la malla, las dos caras, que solo se tocan
    en las bocas de la prenda, quedaban con pesos distintos en el mismo lugar)."""
    names = [g.name for g in body.vertex_groups]
    W = np.zeros((len(body.data.vertices), len(names)))
    for v in body.data.vertices:
        for e in v.groups:
            W[v.index, e.group] = e.weight
    V = coords(cloth)
    out = np.zeros((len(V), len(names)))
    far0, far1 = CFG["vuela"]
    hips = names.index("Hips")
    for i, p in enumerate(V):
        tree, tri = (bvh, torsoT) if trees is None else trees[pick[i]]
        l, _n, f, d = tree.find_nearest(Vector(p))
        a, b, c = tri[f]
        # baricéntricas del punto más cercano en su triángulo
        v0, v1, v2 = torsoV[a], torsoV[b], torsoV[c]
        e0, e1, e2 = v1 - v0, v2 - v0, np.array(l) - v0
        d00, d01, d11, d20, d21 = e0 @ e0, e0 @ e1, e1 @ e1, e2 @ e0, e2 @ e1
        den = d00 * d11 - d01 * d01 or 1e-12
        bv, bw = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
        w = (1 - bv - bw) * W[a] + bv * W[b] + bw * W[c]
        t = min(max((d - far0) / (far1 - far0), 0.0), 1.0)
        t = 0.8 * t * t * (3 - 2 * t)
        w = w * (1 - t)
        w[hips] += t
        out[i] = w / max(w.sum(), 1e-9)
    if hang is not None:
        out *= (1 - hang)[:, None]
        out[:, hips] += hang
    if soften is not None and soften.max() > 0:
        E = np.array([e.vertices[:] for e in cloth.data.edges])
        out = out * (1 - soften[:, None]) + spread(out, E, rounds) * soften[:, None]
        out /= np.maximum(out.sum(axis=1, keepdims=True), 1e-9)
    if inner is not None and inner.any() and (~inner).any():
        ext = np.nonzero(~inner)[0]
        kd = kdtree.KDTree(len(ext))
        for k, i in enumerate(ext):
            kd.insert(V[i], k)
        kd.balance()
        n_in = 0
        for i in np.nonzero(inner)[0]:
            _co, k, d = kd.find(V[i])
            if d < 0.02:
                out[i] = out[ext[k]]
                n_in += 1
        print(f"   revés de la tela con los pesos del derecho de al lado: {n_in} vértices")
    if arc is not None:
        for side in ("Left", "Right"):
            if side + "HalfArm" not in names:
                continue
            ch = [names.index(side + b) for b in ("Arm", "ForeArm", "Hand", "HalfForeArm", "HalfHand") if side + b in names]
            hf = names.index(side + "HalfArm")
            tor = [i for i in range(len(names)) if i not in ch and i != hf]
            a = out[:, ch].sum(1)
            A = np.clip(a + out[:, hf], 0.0, 1.0)
            m = np.nonzero((arc > 0) & (A > 1e-3) & (A < 1 - 1e-3))[0]
            new = out[m].copy()
            Am, am = A[m], a[m]
            new[:, ch] = out[m][:, ch] * (Am ** 2 / np.maximum(am, 1e-6))[:, None]
            solo = am <= 1e-6
            new[solo, ch[0]] = Am[solo] ** 2
            new[:, hf] = 2 * Am * (1 - Am)
            new[:, tor] = out[m][:, tor] * ((1 - Am) ** 2 / np.maximum(1 - Am, 1e-6))[:, None]
            k = arc[m][:, None]
            out[m] = out[m] * (1 - k) + new * k
        out /= np.maximum(out.sum(axis=1, keepdims=True), 1e-9)
    cloth.vertex_groups.clear()
    for j, n in enumerate(names):
        idx = np.nonzero(out[:, j] > 1e-3)[0]
        if len(idx):
            g = cloth.vertex_groups.new(name=n)
            for i in idx:
                g.add([int(i)], float(out[i, j]), "REPLACE")
    mod = cloth.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    cloth.parent = arm
    cloth.matrix_parent_inverse = arm.matrix_world.inverted()
    return out, names


def components(n, E):
    """Componentes conexas de una malla (n vértices, aristas E): una etiqueta por vértice."""
    lab = np.arange(n)
    while len(E):
        m = np.minimum(lab[E[:, 0]], lab[E[:, 1]])
        new = lab.copy()
        np.minimum.at(new, E[:, 0], m)
        np.minimum.at(new, E[:, 1], m)
        new = new[new]
        if (new == lab).all():
            break
        lab = new
    return lab


def leg_tubes(cloth, arm, P, rise=0.10, hops=8):
    """Las dos piernas de un pantalón, por conexión de la malla: de qué pierna es cada vértice (0 ninguna, 1 la
    izquierda de Tiny, 2 la derecha), cuánto hay que emparejar sus pesos en el tiro (0 a 1) y la altura del tiro.
    Un pantalón holgado se toca en la entrepierna: la cara de adentro de una pierna cruza la línea del medio y, por
    cercanía, tomaba los pesos de la OTRA pierna de Tiny (en el ADVENTURE, un parche de 96 vértices en el muslo: al
    separar las piernas quedaba estirado entre las dos como una membrana; repartir por posición, a cada lado del
    medio, no alcanza por lo mismo). El tiro es la altura más alta por debajo de la cual la malla queda partida en
    dos tubos que llegan debajo de la rodilla; de ahí para arriba (`rise`), cada vértice es de la pierna que tiene
    más cerca caminando por la malla, y junto a la línea donde se encuentran las dos (a `hops` aristas) los pesos se
    emparejan: el tiro queda en el medio, repartido entre las dos piernas, como en un pantalón de verdad."""
    E = np.array([e.vertices[:] for e in cloth.data.edges])
    n = len(P)
    Mw = np.array(arm.matrix_world)

    def joint(b):
        return Mw[:3, :3] @ np.array(arm.pose.bones[b].head) + Mw[:3, 3]

    hip = (joint("LeftUpLeg") + joint("RightUpLeg")) / 2
    knee = float(max(joint("LeftLeg")[2], joint("RightLeg")[2]))
    mid = float(hip[0])

    def split(H):
        mask = P[:, 2] < H
        lab = components(n, E[mask[E].all(axis=1)])
        left, right = np.zeros(n, bool), np.zeros(n, bool)
        for c in np.unique(lab[mask & (P[:, 2] < knee)]):       # los pedazos que llegan debajo de la rodilla
            m = mask & (lab == c)
            if m.sum() > 200:
                if P[m, 0].mean() > mid:                        # (el lado izquierdo de Tiny es +X)
                    if left.any():
                        return None
                    left = m
                else:
                    if right.any():
                        return None
                    right = m
        return (left, right) if left.any() and right.any() else None

    lo, hi = knee, float(hip[2]) + 0.05
    best = split(lo)
    if best is None:
        return np.zeros(n, int), np.zeros(n), None
    for _ in range(10):
        H = (lo + hi) / 2
        s = split(H)
        if s is None:
            hi = H
        else:
            lo, best = H, s
    tube = np.zeros(n, int)
    tube[best[0]], tube[best[1]] = 1, 2
    # hacia arriba, por la malla: cada vértice, de la pierna que le queda más cerca
    zone = P[:, 2] < lo + rise
    for _ in range(600):
        new = tube.copy()
        for s, d in ((E[:, 0], E[:, 1]), (E[:, 1], E[:, 0])):
            m = (tube[s] > 0) & (new[d] == 0) & zone[d]
            new[d[m]] = tube[s[m]]
        if (new == tube).all():
            break
        tube = new
    # cerca de la línea donde se encuentran las dos piernas, los pesos se emparejan
    seam = (tube[E[:, 0]] > 0) & (tube[E[:, 1]] > 0) & (tube[E[:, 0]] != tube[E[:, 1]])
    dist = np.full(n, 10 ** 6)
    dist[E[seam].ravel()] = 0
    for _ in range(hops):
        nd = dist.copy()
        np.minimum.at(nd, E[:, 0], dist[E[:, 1]] + 1)
        np.minimum.at(nd, E[:, 1], dist[E[:, 0]] + 1)
        dist = nd
    return tube, np.clip(1.0 - dist / hops, 0.0, 1.0), lo


def trim_bottom(cloth, frac):
    """Saca lo de más abajo de la prenda (esa parte de su alto). El conjunto ADVENTURE vino con un taquito debajo de
    cada botamanga (Meshy cerró las bocas del pantalón con un bloque, como el pie de un maniquí): ahí van los
    tobillos y las zapatillas de Tiny."""
    import bmesh
    V = coords(cloth)
    z0 = V[:, 2].min() + frac * np.ptp(V[:, 2])
    bm = bmesh.new()
    bm.from_mesh(cloth.data)
    kill = [v for v in bm.verts if v.co.z < z0]
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    bm.to_mesh(cloth.data)
    bm.free()
    cloth.data.update()
    return len(kill)


LIMBS = {"brazo": (("Arm", "ForeArm", "Hand"), ("Arm", "ForeArm", "Hand", "HalfArm", "HalfForeArm", "HalfHand"), (0.05, 0.30)),
         "pierna": (("UpLeg", "Leg", "Foot"), ("UpLeg", "Leg", "Foot", "ToeBase"), (0.12, 0.38))}


def along(P, joints):
    """Para cada punto, dónde cae sobre el eje de un miembro (una línea quebrada por sus articulaciones): la parte
    del largo recorrida (0 a 1) y el punto del eje más cercano."""
    seg = np.diff(joints, axis=0)
    ln = np.linalg.norm(seg, axis=1)
    cum = np.concatenate([[0.0], np.cumsum(ln)])
    best = np.full(len(P), 1e9)
    tt = np.zeros(len(P))
    Q = np.zeros((len(P), 3))
    for k in range(len(seg)):
        u = np.clip(((P - joints[k]) @ seg[k]) / (ln[k] ** 2), 0.0, 1.0)
        q = joints[k] + u[:, None] * seg[k]
        d = np.linalg.norm(P - q, axis=1)
        m = d < best
        best[m], tt[m], Q[m] = d[m], (cum[k] + u[m] * ln[k]) / cum[-1], q[m]
    return tt, Q


def align_limbs(cloth, body, arm, V, T, dom, full, bins=16, tube=None, kinds=("brazo", "pierna"), smooth=0):
    """Centra cada manga y cada pierna de la prenda sobre el brazo o la pierna de Tiny. Meshy modela la ropa a
    partir de una imagen de frente: el ancho y el alto salen bien, pero la profundidad la inventa, y las mangas
    quedaron unos centímetros delante de los brazos (medio brazo afuera del tubo: Ezequiel, 24/11/2026: "el brazo se
    sale de adentro de las mangas"). A lo largo de cada miembro, por tramos, se compara el centro de la tela que lo
    rodea con el centro de su piel y la tela se corre esa diferencia; hacia el hombro o la cadera el corrimiento se va
    a cero (el torso no se toca). Con `tube` (ver leg_tubes), cada pierna del pantalón va entera con su pierna.
    Con `smooth` (pasadas), el corrimiento se empareja con el de la tela vecina: en un buzo holgado, la tela de la
    axila queda lejos del brazo y del torso; la mitad se corría con la manga y la otra mitad no, y quedaba rasgada.
    Devuelve lo que más se corrió cada uno (m)."""
    names = [g.name for g in body.vertex_groups]
    Mw = np.array(arm.matrix_world)
    P = coords(cloth)
    near = np.array([full.find_nearest(Vector(q))[2] for q in P])
    pdom = dom[T[near][:, 0]]                        # el hueso que más pesa en la piel más cercana a cada vértice
    out = {}
    P0 = P.copy()
    for side in ("Left", "Right"):
        for kind, (chain, bones, ramp) in LIMBS.items():
            if kind not in kinds:           # (una pollera rodea las dos piernas: no se centra sobre ninguna)
                continue
            J = np.array([Mw[:3, :3] @ np.array(arm.pose.bones[side + b].head) + Mw[:3, 3] for b in chain])
            J = np.vstack([J, J[-1] + (J[-1] - J[-2]) / np.linalg.norm(J[-1] - J[-2]) * 0.10])    # ...y un poco más allá
            ids = [names.index(side + b) for b in bones if side + b in names]
            sel = np.isin(pdom, ids)
            if tube is not None and kind == "pierna":
                sel = np.where(tube > 0, tube == (1 if side == "Left" else 2), sel)
            skin = np.isin(dom, ids)
            if sel.sum() < 50:
                continue
            tc, Qc = along(P[sel], J)
            tb, Qb = along(V[skin], J)
            off_c, off_b = P[sel] - Qc, V[skin] - Qb
            D = np.full((bins, 3), np.nan)
            for k in range(bins):
                a, b = k / bins, (k + 1) / bins
                mc, mb = (tc >= a) & (tc < b), (tb >= a) & (tb < b)
                if mc.sum() >= 12 and mb.sum() >= 12:
                    D[k] = off_b[mb].mean(0) - off_c[mc].mean(0)
            ok = ~np.isnan(D[:, 0])
            if ok.sum() < 3:
                continue
            centres = (np.arange(bins) + 0.5) / bins
            D = np.stack([np.interp(centres, centres[ok], D[ok, c]) for c in range(3)], axis=1)
            for _ in range(2):          # suave a lo largo
                D[1:-1] = 0.25 * D[:-2] + 0.5 * D[1:-1] + 0.25 * D[2:]
            shift = np.stack([np.interp(tc, centres, D[:, c]) for c in range(3)], axis=1) * smoothstep(ramp[0], ramp[1], tc)[:, None]
            P[sel] += shift
            out[f"{kind} {side}"] = round(float(np.linalg.norm(shift, axis=1).max()), 3)
    if smooth:
        P = P0 + spread(P - P0, np.array([e.vertices[:] for e in cloth.data.edges]), smooth)
    cloth.data.vertices.foreach_set("co", P.ravel())
    cloth.data.update()
    return out


ARM_BONES = ("Shoulder", "Arm", "ForeArm", "Hand")


def sleeve_angle(cloth, arm):
    """Hacia dónde van las mangas de la prenda y hacia dónde los brazos de Tiny (promedio de los dos lados): cuánto
    abren (grados desde la vertical, de frente) y cuánto van hacia adelante (grados, de arriba). Meshy no respeta del
    todo la pose A del dibujo: las mangas del LUCY_TEEN vinieron 10 grados más cerradas que los brazos y unos grados
    hacia adelante, y llevarlas hasta los brazos (align_limbs) las corría 8 cm, rasgaba la axila y dejaba un bulto en
    cada hombro. Es más sano al revés: los brazos se posan como vienen las mangas (después todo vuelve al reposo con
    los pesos). La dirección de cada manga: el eje principal de sus vértices, de 6 cm afuera del hombro en adelante y
    de la cadera para arriba (más abajo, lo que queda así de afuera son los costados de una pollera).
    Devuelve ((abre, adelante) de las mangas, (abre, adelante) de los brazos)."""
    P = coords(cloth)
    Mw = np.array(arm.matrix_world)

    def joint(b):
        return Mw[:3, :3] @ np.array(arm.pose.bones[b].head) + Mw[:3, 3]

    def angles(d, sgn):
        d = d if sgn * d[0] > 0 else -d                         # hacia afuera
        return math.degrees(math.atan2(abs(d[0]), -d[2])), math.degrees(math.atan2(-d[1], abs(d[0])))

    sl, ar = [], []
    for side, sgn in (("Left", 1.0), ("Right", -1.0)):          # (el lado izquierdo de Tiny queda en +X; adelante, -Y)
        S, H = joint(side + "Arm"), joint(side + "Hand")
        Q = P[(sgn * (P[:, 0] - S[0]) > 0.06) & (P[:, 2] > joint(side + "UpLeg")[2] + 0.03)]
        _w, v = np.linalg.eigh(np.cov((Q - Q.mean(0)).T))
        sl.append(angles(v[:, 2], sgn))
        ar.append(angles(H - S, sgn))
    return tuple(np.mean(sl, axis=0)), tuple(np.mean(ar, axis=0))


def drop_buried(cloth, bvh, depth=0.035):
    """Saca de la prenda lo que quedó enterrado en el cuerpo, a más de `depth` de la piel: no es tela que haya que
    acomodar, son paredes de adentro de la cáscara de Meshy (el buzo del LUCY_TEEN en pose T trae el tubo de una
    manga que sigue por dentro del torso, 14 cm adentro del pecho de Tiny). Queriendo sacarlas del cuerpo como al
    resto, arrastraban la tela de alrededor y el hombro quedaba hecho astillas. Va después de centrar mangas y
    apoyar la pollera (antes, la tela buena también puede estar unos centímetros adentro). Devuelve qué vértices
    quedan (para achicar igual lo que se haya calculado por vértice)."""
    import bmesh
    P = coords(cloth)
    _l, _o, _i, sd = nearest(bvh, P)
    bad = sd < -depth
    if bad.any():
        bm = bmesh.new()
        bm.from_mesh(cloth.data)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.verts[int(i)] for i in np.nonzero(bad)[0]], context="VERTS")
        bm.to_mesh(cloth.data)
        bm.free()
        cloth.data.update()
    return ~bad


def push_stack(cloth, bvh, gap, radius=0.03, passes=3, cap=0.03, slope=0.35, inner=None):
    """Saca del cuerpo la tela que quedó adentro, pero de a paquetes y sin partirla. Con push_out, cada vértice que
    estaba adentro iba a parar justo a `gap` de la piel, alejándose del punto de la piel más cercano. Tres cosas
    salían mal con un buzo (el LUCY_TEEN), y acá cambian:
    - Donde la prenda tiene varias capas una sobre otra (el dobladillo metido en la pollera, el revés del cuello y de
      los puños), todas terminaban en la misma superficie y se cruzaban (tajitos oscuros en el pecho, flecos en la
      cintura). Acá, lo que tiene que salir un vértice lo salen también los que tiene cerca en el espacio (hasta
      `radius`, cada vez menos), y el revés de la tela (`inner`) se mueve igual que el derecho que tiene al lado.
    - La dirección "lejos de la piel más cercana" cambia de golpe sobre las hendiduras del cuerpo (debajo del busto, el
      hueco de la clavícula, el pliegue de la axila): dos vértices vecinos salían para lados distintos y la tela
      quedaba partida justo ahí. Acá la dirección se empareja entre vecinos.
    - Donde el busto empujaba el frente del buzo quedaba un bultito de bordes parados: lo que sale un lugar se
      reparte por la malla hacia los costados, bajando de a poco (`slope`: metros de menos por metro de tela).
    Nadie se mueve más que `cap` por pasada, y un movimiento que deja al vértice adentro del cuerpo (o más adentro
    que antes) no se hace: en la axila, con la prenda en pose T, la tela queda encajada entre el brazo y el torso, a
    menos de `gap` de los dos; al alejarla de uno se metía en el otro, la pasada siguiente la devolvía con más fuerza
    y arrastraba a las vecinas (12 cm: el hombro hecho astillas). Ahí se queda como está (el cuerpo que va debajo no
    se dibuja). Devuelve cuántos vértices se movieron más de 1 mm y lo que más se movió alguno (m)."""
    V = coords(cloth)
    gap = np.broadcast_to(np.asarray(gap, float), (len(V),))
    V0 = V.copy()
    E = edges(cloth)
    pair = None
    if inner is not None and inner.any() and (~inner).any():     # cada vértice del revés, con el del derecho de al lado
        ext = np.nonzero(~inner)[0]
        kd = kdtree.KDTree(len(ext))
        for k, i in enumerate(ext):
            kd.insert(V[i], k)
        kd.balance()
        pair = np.arange(len(V))
        for i in np.nonzero(inner)[0]:
            _co, k, d = kd.find(V[i])
            if d < 0.02:
                pair[i] = ext[k]
    for _ in range(passes):
        _loc, out, _idx, sd = nearest(bvh, V)
        need = np.maximum(gap - sd, 0.0)
        if inner is not None:       # manda el derecho, que es lo que se ve: el revés (con sus pliegues internos, que
            need[inner] = 0.0       # pueden estar bien adentro del cuerpo) no pide nada; acompaña o se queda
        src = np.nonzero(need > 1e-5)[0]
        if not len(src):
            break
        kd = kdtree.KDTree(len(src))
        for k, i in enumerate(src):
            kd.insert(V[i], k)
        kd.balance()
        D_ = need.copy()
        for j in np.nonzero((sd < gap + radius + 0.05) & (~inner if inner is not None else True))[0]:
            best = D_[j]
            for _co, k, d in kd.find_range(V[j], radius):
                v = need[src[k]] * (1.0 if d < 0.4 * radius else (radius - d) / (0.6 * radius))
                if v > best:
                    best = v
            D_[j] = best
        L = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1) * slope
        for _i in range(60):
            prev = D_.copy()
            np.maximum.at(D_, E[:, 1], prev[E[:, 0]] - L)
            np.maximum.at(D_, E[:, 0], prev[E[:, 1]] - L)
            if np.abs(D_ - prev).max() < 1e-5:
                break
        D_ = np.minimum(np.maximum(spread(D_, E, 3), need), cap)
        way = spread(out, E, 10)
        way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
        if pair is not None:
            D_[inner & (pair == np.arange(len(V)))] = 0.0      # el revés que no tiene derecho al lado no se mueve
            D_, way = D_[pair], way[pair]
        Vn = V + way * D_[:, None]
        _l2, _o2, _i2, sdn = nearest(bvh, Vn)
        worse = (sdn < np.minimum(sd, 0.0) - 1e-4) | ((sd >= 0) & (sdn < 0))
        if pair is not None:
            worse = worse | worse[pair]
            hit = np.zeros(len(V), bool)
            hit[pair[worse]] = True
            worse = worse | hit[pair]
        Vn[worse] = V[worse]
        V = Vn
    cloth.data.vertices.foreach_set("co", V.ravel())
    cloth.data.update()
    moved = np.linalg.norm(V - V0, axis=1)
    return int((moved > 0.001).sum()), float(moved.max())


def face_normals(P, tri):
    n = np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]])
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def unfold(cloth, P0, tri, limit=0.3, rounds=12):
    """Deshace los dobleces que dejan los corrimientos (hombros, mangas, pollera, lo que sale del cuerpo): un
    triángulo que quedó mirando para otro lado que como vino (el coseno entre su normal de antes, con la prenda recién
    ubicada, P0, y la de ahora, menor que `limit`) es tela doblada sobre sí misma, y en el juego se ve como un tajo
    oscuro. Alrededor de esos triángulos, el corrimiento de cada vértice pasa a ser el promedio del de sus vecinos,
    y se repite hasta que no queden. Devuelve cuántos había, cuántos quedan y dónde estaban (m)."""
    E = np.array([e.vertices[:] for e in cloth.data.edges])
    N0 = face_normals(P0, tri)
    P = coords(cloth)
    first, where = None, None
    for _ in range(rounds):
        bad = (N0 * face_normals(P, tri)).sum(1) < limit
        if first is None:
            first = int(bad.sum())
            where = np.round(P[tri[bad]].mean(1), 2) if bad.any() else None
        if not bad.any():
            break
        mark = np.zeros(len(P))
        mark[tri[bad].ravel()] = 1.0
        mark = np.clip(spread(mark, E, 3) * 6.0, 0.0, 1.0)
        D_ = P - P0
        P = P0 + D_ * (1 - mark[:, None]) + spread(D_, E, 6, keep=0.0) * mark[:, None]
    cloth.data.vertices.foreach_set("co", P.ravel())
    cloth.data.update()
    last = int(((N0 * face_normals(P, tri)).sum(1) < limit).sum())
    if where is not None and len(where):
        u, c = np.unique(np.round(where, 1), axis=0, return_counts=True)
        print("   dobleces: dónde (x, y, z en m: cuántos triángulos):", " ".join(f"({a[0]:.1f},{a[1]:.1f},{a[2]:.1f}):{n}" for a, n in zip(u, c)))
    return first, last


def set_shoulders(cloth, arm, V, dom, names, zmin):
    """Los hombros de la prenda, a la profundidad de los de Tiny. Las mangas del LUCY_TEEN vinieron con la misma
    dirección que los brazos pero 5 cm corridas en profundidad: el buzo de Meshy tiene los hombros más adelante que
    los de Tiny. Corriendo solo la manga (align_limbs, que arranca de cero en el hombro) el brazo asomaba por la parte
    de arriba de la manga y al sacarlo quedaba un bulto en cada hombro. Acá se corre en profundidad todo ese lado de
    la prenda, de a poco desde el medio (nada) hasta el hombro (todo) y de ahí para afuera parejo: la manga y la
    copa del hombro van juntas. Lo que se corre: el centro de la manga respecto del eje del brazo, comparado con el
    de la piel del brazo, de 6 a 20 cm del hombro. De `zmin` para abajo (la pollera) no se toca. Devuelve lo corrido
    de cada lado (m)."""
    P = coords(cloth)
    Mw = np.array(arm.matrix_world)

    def joint(b):
        return Mw[:3, :3] @ np.array(arm.pose.bones[b].head) + Mw[:3, 3]

    mid = float((joint("LeftArm")[0] + joint("RightArm")[0]) / 2)
    out = {}
    for side, sgn in (("Left", 1.0), ("Right", -1.0)):          # (el lado izquierdo de Tiny queda en +X)
        S, E = joint(side + "Arm"), joint(side + "ForeArm")
        d = (E - S) / np.linalg.norm(E - S)

        def centre(Q, far):
            s = (Q - S) @ d
            rad = Q - S - s[:, None] * d
            m = (s > 0.06) & (s < 0.20) & (np.linalg.norm(rad, axis=1) < far)
            return rad[m].mean(0), int(m.sum())

        ids = [i for i, k in enumerate(names) if k.startswith(side) and k.endswith(("Arm", "ForeArm"))]
        (cb, nb), (cc, nc) = centre(V[np.isin(dom, ids)], 0.08), centre(P, 0.16)
        if nb < 30 or nc < 30:
            continue
        dy = float(cb[1] - cc[1])
        w = smoothstep(0.03, max(sgn * (S[0] - mid) - 0.01, 0.08), sgn * (P[:, 0] - mid)) * smoothstep(zmin - 0.03, zmin + 0.03, P[:, 2])
        P[:, 1] += dy * w
        out[side] = round(dy, 3)
    cloth.data.vertices.foreach_set("co", P.ravel())
    cloth.data.update()
    return out


def drape(cloth, V, body_ok, skirt, zw, gap=0.008, nth=72, dz=0.01):
    """La pollera, apoyada sobre el cuerpo: Meshy modela la ropa a partir de una imagen de frente y la profundidad la
    inventa; la espalda de la pollera del LUCY_TEEN vino chata, hasta 4 cm adentro de la cola, y sacando de a un
    vértice lo que quedaba adentro (push_out) la tela quedaba con la forma de la cola marcada. Acá, alrededor del eje
    de la pollera, por sectores de 5 grados y franjas de 1 cm: hasta dónde llega el cuerpo; de la cintura para abajo
    la tela cuelga de lo más salido que tiene arriba (el máximo acumulado: debajo de la cola baja derecha, no vuelve a
    entrar); donde la cara de adentro de la pollera queda más adentro que eso, toda la tela de ese lugar (las dos
    caras, con sus pliegues) sale hacia afuera lo que falta, con el pedido emparejado entre vecinos.
    V: el cuerpo; body_ok: sus vértices que no son de los brazos; skirt: los vértices de la prenda que no son manga.
    Devuelve cuántos vértices se corrieron más de 1 mm y lo que más se corrió alguno (m)."""
    P = coords(cloth)
    ring = skirt & (np.abs(P[:, 2] - zw) < 0.015)
    cx, cy = (P[ring, 0].min() + P[ring, 0].max()) / 2, (P[ring, 1].min() + P[ring, 1].max()) / 2
    sel = skirt & (P[:, 2] < zw + dz)
    zmin = float(P[sel, 2].min())
    nz = int(np.ceil((zw - zmin) / dz)) + 2

    def polar(Q):
        return np.hypot(Q[:, 0] - cx, Q[:, 1] - cy), np.arctan2(Q[:, 1] - cy, Q[:, 0] - cx) % (2 * np.pi)

    def cells(Q):
        r, th = polar(Q)
        return r, np.minimum((th / (2 * np.pi) * nth).astype(int), nth - 1), np.clip(np.floor((zw - Q[:, 2]) / dz).astype(int), 0, nz - 1)

    B = V[body_ok & (V[:, 2] < zw + dz) & (V[:, 2] > zmin - dz)]
    rb, tb, kb = cells(B)
    body = np.zeros((nth, nz))
    np.maximum.at(body, (tb, kb), rb)
    body = np.maximum(body, np.maximum(np.roll(body, 1, 0), np.roll(body, -1, 0)))
    req = np.maximum.accumulate(body, axis=1) + gap
    rs, ts, ks = cells(P[sel])
    inner = np.full((nth, nz), np.inf)
    np.minimum.at(inner, (ts, ks), rs)
    need = np.where(np.isfinite(inner), np.maximum(req - inner, 0.0), 0.0)
    for _ in range(2):          # el pedido, emparejado: primero se agranda a los vecinos y después se promedia
        m = np.maximum(need, np.maximum(np.roll(need, 1, 0), np.roll(need, -1, 0)))
        m[:, 1:] = np.maximum(m[:, 1:], need[:, :-1])
        m[:, :-1] = np.maximum(m[:, :-1], need[:, 1:])
        need = (np.roll(m, 1, 0) + 2 * m + np.roll(m, -1, 0)) / 4
        need[:, 1:-1] = (need[:, :-2] + 2 * need[:, 1:-1] + need[:, 2:]) / 4
    r, th = polar(P[sel])
    ft = th / (2 * np.pi) * nth - 0.5
    t0 = np.floor(ft).astype(int)
    wt = ft - t0
    fk = np.clip((zw - P[sel, 2]) / dz - 0.5, 0, nz - 1.001)
    k0 = np.floor(fk).astype(int)
    wk = fk - k0
    val = ((1 - wt) * (1 - wk) * need[t0 % nth, k0] + wt * (1 - wk) * need[(t0 + 1) % nth, k0]
           + (1 - wt) * wk * need[t0 % nth, k0 + 1] + wt * wk * need[(t0 + 1) % nth, k0 + 1])
    val *= smoothstep(zw + 0.01, zw - 0.03, P[sel, 2])
    ur = np.stack([P[sel, 0] - cx, P[sel, 1] - cy], axis=1) / np.maximum(r, 1e-6)[:, None]
    Q = P[sel]
    Q[:, :2] += ur * val[:, None]
    P[sel] = Q
    cloth.data.vertices.foreach_set("co", P.ravel())
    cloth.data.update()
    print("   pollera: lo que pedía salir cada sector (cm), a media altura:", " ".join(f"{100 * v:.1f}" for v in need[::6, nz // 2]))
    return int((val > 0.001).sum()), float(val.max())


def skirt_waist(P, ok, z0, z1):
    """La altura (m) de la cintura de una pollera que es parte de un conjunto holgado: donde lo que no es manga (ok) es
    más angosto, entre z0 y z1 (el buzo cae abolsado sobre la pretina, que es lo más angosto de todo)."""
    zs = np.arange(z1, z0, -0.01)
    rad = []
    for z in zs:
        m = ok & (np.abs(P[:, 2] - z) < 0.01)
        if m.sum() < 20:
            rad.append(9.0)
            continue
        c = (P[m, :2].min(0) + P[m, :2].max(0)) / 2
        rad.append(float(np.percentile(np.hypot(P[m, 0] - c[0], P[m, 1] - c[1]), 85)))
    print("   radio del conjunto (sin las mangas) por altura (z: cm):", " ".join(f"{z:.2f}:{100 * r:.1f}" for z, r in zip(zs, rad)))
    return CFG.get("cintura", float(zs[int(np.argmin(rad))]))


def loose(sc, arm, body, cloth, V, T, full, dom):
    """Un conjunto holgado (ver arriba): sin pegar. Sale del cuerpo lo que se mete, toma los pesos de la piel más
    cercana (el cuerpo entero, posado) y vuelve al reposo."""
    if CFG.get("mangas") == "medir":
        Mw0 = np.array(arm.matrix_world)
        hip0 = float((Mw0[:3, :3] @ np.array(arm.pose.bones["LeftUpLeg"].head) + Mw0[:3, 3])[2])
        print("hombros de la prenda llevados a la profundidad de los de Tiny (m, cada lado):",
              set_shoulders(cloth, arm, V, dom, [g.name for g in body.vertex_groups], hip0 + 0.12))
    tube, seam, crotch = leg_tubes(cloth, arm, coords(cloth))
    if crotch is not None:
        print(f"pantalón: tiro a {crotch:.3f} m; vértices de la pierna izquierda {int((tube == 1).sum())}, de la derecha "
              f"{int((tube == 2).sum())}; a emparejar en el tiro {int((seam > 0).sum())}")
    print("mangas y piernas centradas sobre las de Tiny (lo que más se corrió cada una, m):",
          align_limbs(cloth, body, arm, V, T, dom, full, tube=tube if crotch is not None else None,
                      kinds=("brazo",) if CFG.get("falda") else ("brazo", "pierna"), smooth=CFG.get("corre_suave", 0)))
    sleeve, zw = None, None
    if CFG.get("falda"):        # la pollera: de la cintura para abajo, lo que no es manga
        bnames = [g.name for g in body.vertex_groups]
        arms_ids = [i for i, k in enumerate(bnames) if k.endswith(ARM_BONES)]
        P = coords(cloth)
        Mw = np.array(arm.matrix_world)
        hip = float((Mw[:3, :3] @ np.array(arm.pose.bones["LeftUpLeg"].head) + Mw[:3, 3])[2])
        near = np.array([full.find_nearest(Vector(q))[2] for q in P])
        sleeve = np.isin(dom[T[near][:, 0]], arms_ids)
        zw = skirt_waist(P, ~sleeve, hip, hip + 0.24)
        print("pollera apoyada sobre el cuerpo (vértices corridos, lo que más se corrió en m):",
              drape(cloth, V, ~np.isin(dom, arms_ids), ~sleeve, zw))
    if CFG.get("capas"):
        keep = drop_buried(cloth, full)
        if not keep.all():
            print(f"paredes de adentro, enterradas en el cuerpo: {int((~keep).sum())} vértices sacados")
            tube, seam = tube[keep], seam[keep]
            sleeve = sleeve[keep] if sleeve is not None else None
    cloth.data.calc_loop_triangles()
    tri0 = np.array([lt.vertices[:] for lt in cloth.data.loop_triangles])
    P_in = coords(cloth).copy()
    hold = CFG.get("holgura", 0.004)
    if CFG.get("capas"):
        # El derecho y el revés de la tela, a distinta distancia de la piel. Donde la prenda ajusta (cuello, puños,
        # cintura), con las dos caras a la misma distancia se cruzaban: 800 triángulos dados vuelta en el LUCY_TEEN,
        # que en el juego se veían como tajitos oscuros en el pecho y en la cintura.
        side = sides(cloth, full)
        hold = CFG["capas"][0] + (CFG["capas"][1] - CFG["capas"][0]) * smoothstep(-0.4, 0.4, side)
        print(f"revés de la tela: {int((side < 0).sum())} vértices de {len(side)}; va a {1000 * CFG['capas'][0]:.0f} mm de la piel y el derecho a {1000 * CFG['capas'][1]:.0f}")
    print("despegada del cuerpo (vértices corridos, lo que más se corrió en m):",
          push_stack(cloth, full, hold, inner=side < -0.2) if CFG.get("capas") else push_out(cloth, full, hold))
    flips = (face_normals(P_in, tri0) * face_normals(coords(cloth), tri0)).sum(1) < 0.3
    print("dobleces de la tela (triángulos que al despegarla quedaron mirando para otro lado):", int(flips.sum()))
    if CFG.get("desdobla") and flips.any():
        print("dobleces deshechos (antes y después):", unfold(cloth, P_in, tri0))
    # Pesos: cada lado de la prenda, sin la pierna del otro lado. Con las piernas a 7 grados los muslos quedan casi
    # juntos, y la cara de adentro de una pierna del pantalón tomaba los pesos de la otra pierna: al dar un paso, la
    # tela se estiraba entre las dos como una membrana. Qué lado es cada vértice lo dice el tubo del pantalón al que
    # pertenece (leg_tubes); lo demás, de qué lado del medio está.
    names = [g.name for g in body.vertex_groups]
    verts = [tuple(v) for v in V]

    def without(side):
        ids = [names.index(side + b) for b in ("UpLeg", "Leg", "Foot", "ToeBase") if side + b in names]
        Ts = T[~np.isin(dom[T], ids).any(axis=1)]
        return BVHTree.FromPolygons(verts, [tuple(int(i) for i in tr) for tr in Ts]), Ts

    P = coords(cloth)
    mid = float((V[:, 0].min() + V[:, 0].max()) / 2)
    pick = np.where(P[:, 0] > mid + 0.012, 1, np.where(P[:, 0] < mid - 0.012, 2, 0))     # (el lado izquierdo de Tiny es +X)
    pick = np.where(tube > 0, tube, pick)
    hang = None
    if zw is not None:          # la pollera cuelga de la cadera
        hang = np.where(sleeve, 0.0, smoothstep(zw + 0.015, zw - 0.015, P[:, 2]))
        print(f"pollera: cintura a {zw:.3f} m; vértices que cuelgan de la cadera {int((hang > 0.5).sum())} de {len(P)}; "
              f"ruedo a {P[hang > 0.5][:, 2].min():.3f} m")
    soft = seam if crotch is not None else None
    pit = None
    if CFG.get("axila_suave"):
        # En un buzo holgado, la tela de la axila queda lejos del brazo y del torso: por cercanía, una mitad sigue al
        # brazo del todo y la otra nada, y al bajar el brazo al reposo se monta sobre sí misma (un pliegue roto). Con
        # los pesos emparejados alrededor de cada hombro el paso es gradual.
        Mw = np.array(arm.matrix_world)
        soft = np.zeros(len(P)) if soft is None else soft
        pit = np.zeros(len(P))
        for s in ("Left", "Right"):
            J = Mw[:3, :3] @ np.array(arm.pose.bones[s + "Arm"].head) + Mw[:3, 3]
            pit = np.maximum(pit, smoothstep(0.19, 0.10, np.linalg.norm(P - J, axis=1)))
        soft = np.maximum(soft, pit)
        print(f"pesos emparejados alrededor de los hombros: {int((soft > 0.5).sum())} vértices, {CFG['axila_suave']} pasadas")
    W, wn = skin(cloth, body, arm, V, T, full, [(full, T), without("Right"), without("Left")], pick,
                 soften=soft, hang=hang, rounds=CFG.get("axila_suave", 30), arc=pit if CFG.get("arco") else None,
                 inner=(side < -0.2) if CFG.get("capas") else None)
    if crotch is not None:
        legs = {s: [i for i, k in enumerate(wn) if k.startswith(s) and any(b in k for b in ("Leg", "Foot", "Toe"))] for s in ("Left", "Right")}
        low = P[:, 2] < crotch
        print("control del pantalón: vértices de cada pierna, debajo del tiro, que siguen más de 0,3 a la otra pierna:",
              int((W[low & (tube == 1)][:, legs["Right"]].sum(1) > 0.3).sum()), int((W[low & (tube == 2)][:, legs["Left"]].sum(1) > 0.3).sum()))
    _l, _o, _i, sd = nearest(full, P)
    vis = (side > -0.2) if CFG.get("capas") else np.ones(len(P), bool)
    print(f"control: {int((sd[vis] < 0).sum())} vértices del derecho de la prenda dentro del cuerpo ({int((sd < 0).sum())} contando el revés); "
          f"el más cerca de la piel a {1000 * sd[vis].min():.1f} mm; distancia típica a la piel {1000 * np.median(sd):.1f} mm")
    info = {"abajo": round(float(P[:, 2].min()), 4), "arriba": round(float(P[:, 2].max()), 4), "prenda": source().name,
            "pose": CFG.get("pose", "")}
    if zw is not None:
        info["cintura"] = round(zw, 4)
    if CFG.get("pose"):
        info["brazos_grados"] = round(ARMS_DEG, 1)
        info["brazos_adelante"] = round(ARMS_FWD, 1)
    (D / "ajuste.json").write_text(json.dumps(info, indent=1))
    if CFG.get("pose"):
        print("vuelta al reposo: el vértice que más viajó, m:", round(to_rest(cloth, arm), 3))
        for pb in arm.pose.bones:
            pb.rotation_quaternion = (1, 0, 0, 0)
            pb.location = (0, 0, 0)
        arm.data.pose_position = "REST"
        bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    cloth.select_set(True)
    arm.select_set(True)
    out = D / "prenda_ajustada.glb"
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", use_selection=True, export_apply=False,
                              export_image_format="JPEG", export_jpeg_quality=90, export_materials="EXPORT",
                              export_animations=False, export_skins=True)
    print("exportado:", out.name, round(out.stat().st_size / 1e6, 2), "MB")
    if os.environ.get("ROPA_BRAZOS_ARRIBA"):            # control: los brazos bien arriba (como en el festejo)
        up = (1.75, 0.95, 900, 1085)
        pose_a(arm, arms=135.0, fwd=25.0)
        bpy.context.view_layer.update()
        render(sc, D, [("arriba_frente", 0, up), ("arriba_tres", -40, up), ("arriba_atras3", -140, up)], tilt=0.0)
        pose_a(arm, arms=85.0, fwd=40.0)
        bpy.context.view_layer.update()
        render(sc, D, [("medio_frente", 0, up), ("medio_tres", -40, up)], tilt=0.0)
        for pb in arm.pose.bones:
            pb.rotation_quaternion = (1, 0, 0, 0)
            pb.location = (0, 0, 0)
        arm.data.pose_position = "REST"
        bpy.context.view_layer.update()
    if not os.environ.get("ROPA_SIN_RENDER"):
        render(sc, D)                                   # en reposo: tiene que quedar puesta igual que en la pose A
        pose_a(arm, arms=ARMS_DEG, fwd=ARMS_FWD)        # ...y otra vez en la pose en la que se calzó
        bpy.context.view_layer.update()
        render(sc, D, [("pose_frente", 0, (1.75, 0.80, 900, 1085)), ("pose_atras3", -140, (1.75, 0.80, 900, 1085)),
                       ("pose_espalda", 180, (1.75, 0.80, 900, 1085)), ("pose_arriba", 0, (1.2, 1.05, 900, 700))], tilt=0.0)
    print("listo")


def main():
    sc, arm, body, cloth = load()
    V, T, Tt, is_arm, _dom, torso, full = body_trees(body)
    print(f"cuerpo: {len(V)} vértices, {len(T)} triángulos ({len(T) - len(Tt)} de los brazos)")
    if CFG.get("recorta_abajo"):
        print("recortada por abajo (vértices sacados):", trim_bottom(cloth, CFG["recorta_abajo"]))
    place(cloth, V[~is_arm])
    if CFG.get("mangas") == "medir":
        global ARMS_DEG, ARMS_FWD
        for _ in range(4):          # (el giro hacia adelante cambia un poco la abertura que se ve de frente: se repite)
            (s_open, s_fwd), (a_open, a_fwd) = sleeve_angle(cloth, arm)
            print(f"mangas: abren {s_open:.1f} grados y van {s_fwd:.1f} hacia adelante; los brazos, {a_open:.1f} y {a_fwd:.1f}")
            if abs(s_open - a_open) < 0.3 and abs(s_fwd - a_fwd) < 0.3:
                break
            ARMS_DEG += s_open - a_open
            ARMS_FWD += s_fwd - a_fwd
            pose_a(arm, arms=ARMS_DEG, fwd=ARMS_FWD)
            bpy.context.view_layer.update()
        print(f"los brazos se posan a {ARMS_DEG:.1f} grados de abertura y {ARMS_FWD:.1f} hacia adelante")
        V, T, Tt, is_arm, _dom, torso, full = body_trees(body)
    print("costuras soldadas (vértices antes y después):", weld(cloth))
    print("liviana (caras antes y después):", lighten(cloth, FACES))
    if "color" in CFG:
        print("tela de un solo color; luz de referencia de la textura:", round(recolor(cloth, *CFG["color"]), 3))
    bvh = full if CFG["brazos"] else torso
    if CFG.get("suelta"):
        loose(sc, arm, body, cloth, V, T, full, _dom)
        return
    side = sides(cloth, torso)
    gap = GAP_IN + (GAP - GAP_IN) * smoothstep(-0.4, 0.4, side)
    P = coords(cloth)
    E = edges(cloth)
    _l, _o, _i, sd = nearest(bvh, P)
    zw = waist(P, side > 0.2)
    tight = spread(smoothstep(zw - 0.03, zw, P[:, 2]), E, 2)
    print(f"revés de la tela: {int((side < 0).sum())} vértices de {len(side)}; cintura (la parte más angosta) a z {zw:.3f}; "
          f"ajustados: {int((tight > 0.5).sum())} vértices, a {1000 * np.median(sd[tight > 0.5]):.1f} mm de la piel en promedio "
          f"(el más lejos a {1000 * sd[tight > 0.5].max():.1f} mm)")
    if not os.environ.get("ROPA_SIN_PEGAR"):
        print("pegada al cuerpo (vértices movidos más de 1 mm, lo que más se movió en m):", conform(cloth, bvh, gap, tight, rise=CFG.get("no_sube")))
    print("despegada del cuerpo (vértices corridos, lo que más se corrió en m):", push_out(cloth, bvh, 0.8 * gap))
    skin(cloth, body, arm, V, Tt, torso)
    P = coords(cloth)
    _l, _o, _i, sd = nearest(torso, P)
    print(f"control: {int((sd < 0).sum())} vértices de la prenda dentro del cuerpo; el más cerca de la piel a {1000 * sd.min():.1f} mm; "
          f"lo ajustado queda a {1000 * np.median(sd[tight > 0.5]):.1f} mm (de {1000 * sd[tight > 0.5].min():.1f} a {1000 * sd[tight > 0.5].max():.1f})")
    (D / "ajuste.json").write_text(json.dumps({"cintura": round(zw, 4), "abajo": round(float(P[:, 2].min()), 4),
                                               "arriba": round(float(P[:, 2].max()), 4), "prenda": source().name}, indent=1))
    bpy.ops.object.select_all(action="DESELECT")
    cloth.select_set(True)
    arm.select_set(True)
    out = D / "prenda_ajustada.glb"
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", use_selection=True, export_apply=False,
                              export_image_format="JPEG", export_jpeg_quality=90, export_materials="EXPORT",
                              export_animations=False, export_skins=True)
    print("exportado:", out.name, round(out.stat().st_size / 1e6, 2), "MB")
    if not os.environ.get("ROPA_SIN_RENDER"):
        render(sc, D)
    print("listo")


main()
