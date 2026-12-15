r"""Física de la ropa de Tiny (faldas y tutús): cadenas de huesos alrededor de la cintura con el balanceo simulado y
horneado en cada animación, como el pelo (meshy_pelo4.py, del que toma varias ayudas). Lo importa ropa_conjunto.py.
Todo en el espacio del esqueleto, en cm (Z arriba, adelante -Y).
  build_chains  las cadenas: una cada tantos grados alrededor de la cintura, de la costura al ruedo, por el medio de
                la tela que vuela
  add_bones     sus huesos ("falda_raiz", rígido con la cadera, y "falda_<n>_<tramo>")
  weights       los pesos de la prenda: las dos cadenas vecinas (por ángulo) y sus huesos (a lo largo); lo que va
                pegado al cuerpo y lo de arriba de la cintura sigue con los pesos del cuerpo
  colliders     el cuerpo para los choques: una nube de puntos con normal (cadera, panza, cola, muslos y rodillas)
                y cápsulas de dos radios (canillas, brazos, antebrazos y manos)
  simulate      el balanceo en una acción: cada cadena es una cuerda de masas con inercia; cada masa busca su lugar
                respecto de la de arriba (la forma de reposo, girada como la cadera) con un ancla floja a su lugar
                rígido; la frena el aire (el que le viene de adelante al avanzar y el de su propio movimiento: al
                caer de un salto la falda se levanta); no cambia el largo de sus tramos, no se aleja ni se pega de
                más a las vecinas y no se mete en el cuerpo (ni las masas ni el medio de la tela entre ellas) más de
                lo que ya estaba en la pose de referencia
  bake          hornea el giro de cada hueso en la acción
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import meshy_pelo4 as mp
from meshy_pelo4 import FPS, SUB, catmull, mat, smoothstep, unit, use_action

ITER = 3                # pasadas de restricciones por paso
LOOPS = 5               # vueltas de una acción cíclica, como mucho (menos si el ciclo es largo: ver simulate)
REST_GAP = 0.3          # cm: la tela puede quedar tan cerca de un brazo o una canilla como en la pose de referencia (menos esto)
FAR = 7.0               # cm: más lejos que esto de la nube no se mira el choque con ella
V_MAX = 500.0           # cm/s: tope de velocidad respecto de la raíz
CLOSE = 1.5             # cm: un ciclo cierra si de una vuelta a la siguiente cambia menos que esto (el resto lo
                        # empareja el cierre: la última vuelta fundida con la anterior)
DOWN = np.array([0.0, 0.0, -1.0])
UP = np.array([0.0, 0.0, 1.0])


def build_chains(P, fly, zw, n, nb):
    """n cadenas de nb huesos alrededor de la cintura. P: vértices de la prenda; fly: los que no van pegados a la
    piel; zw: altura de la costura de la cintura. Cada cadena baja por la cara de ADENTRO de la tela de su sector (el
    radio que deja afuera casi toda la tela: los pliegues y las capas quedan del lado de afuera), con una
    articulación cada tanto a lo largo de la falda. Así, frenando la cadena a un margen chico de la piel, toda la
    tela queda afuera de la pierna. (Con la cadena por el medio de la tela, los pliegues, que entran 2 a 6 cm, se
    metían en el muslo; y con un margen de ese tamaño la falda corría inflada, con el ruedo para arriba.) Devuelve
    las cadenas y el eje (x, y)."""
    ringv = P[np.abs(P[:, 2] - zw) < 1.5]
    cx, cy = (ringv[:, 0].min() + ringv[:, 0].max()) / 2, (ringv[:, 1].min() + ringv[:, 1].max()) / 2
    r, th = np.hypot(P[:, 0] - cx, P[:, 1] - cy), np.arctan2(P[:, 1] - cy, P[:, 0] - cx)
    chains = []
    for i in range(n):
        a = 2 * math.pi * i / n
        sector = np.abs((th - a + math.pi) % (2 * math.pi) - math.pi) < 1.2 * math.pi / n
        top = sector & (np.abs(P[:, 2] - zw) < 1.5)
        rw = float(np.median(r[top])) if top.sum() > 3 else float(np.percentile(r[sector], 10))
        m = sector & fly & (P[:, 2] < zw)
        if m.sum() < 40:
            m = sector & (P[:, 2] < zw)
        rs, zs = r[m], P[m, 2]
        s = np.hypot(rs - rw, zw - zs)
        smax = float(np.percentile(s, 98))
        J = [(rw, zw)]
        for k in range(1, nb + 1):      # (franjas que no se pisan: con muchos huesos, dos articulaciones salían iguales)
            near = np.abs(s - smax * k / nb) if k < nb else np.maximum(smax * (1 - 0.1 / nb) - s, 0)
            band = near < 0.4 * smax / nb
            if band.sum() < 8:          # (poca tela a esa distancia de la cintura: la más cercana)
                band = near <= np.sort(near)[min(20, len(near) - 1)]
            J.append((float(np.percentile(rs[band], 12)), float(np.median(zs[band]))))
        J = np.array(J)
        for _ in range(3):              # un tramo demasiado corto: esa articulación va al medio de sus dos vecinas
            seg = np.hypot(np.diff(J[:, 0]), np.diff(J[:, 1]))
            short = np.nonzero(seg < 0.35 * smax / nb)[0]
            for k in short:
                j = k + 1 if k + 1 < nb else k
                if 0 < j < nb:
                    J[j] = 0.5 * (J[j - 1] + J[j + 1])
        if (np.hypot(np.diff(J[:, 0]), np.diff(J[:, 1])) < 0.2 * smax / nb).any():      # (si ni así: derecha de la cintura al ruedo)
            J = J[0] + (J[-1] - J[0]) * (np.arange(nb + 1) / nb)[:, None]
        chains.append({"name": f"falda_{i:02d}", "ang": a,
                       "J": np.array([[cx + rr * math.cos(a), cy + rr * math.sin(a), zz] for rr, zz in J])})
    return chains, (cx, cy)


def add_bones(arm, chains, parent):
    """Los huesos de la falda: "falda_raiz" (hijo de `parent`, hacia abajo, no deforma) y de él cuelga cada cadena."""
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    ebs = arm.data.edit_bones
    hd = ebs[parent].head.copy()
    root = ebs.new("falda_raiz")
    root.head, root.tail = hd, hd + Vector((0, 0, -5))
    root.parent = ebs[parent]
    root.use_deform = False
    for c in chains:
        prev, J = root, c["J"]
        for k in range(len(J) - 1):
            eb = ebs.new(f"{c['name']}_{k}")
            eb.head, eb.tail = Vector(J[k]), Vector(J[k + 1])
            eb.parent = prev
            eb.use_connect = k > 0
            eb.align_roll(Vector((-math.sin(c["ang"]), math.cos(c["ang"]), 0.0)))      # la tangente alrededor de la cintura
            prev = eb
    bpy.ops.object.mode_set(mode="OBJECT")
    names = [[f"{c['name']}_{k}" for k in range(len(c["J"]) - 1)] for c in chains]
    for row in names:
        for nme in row:
            arm.pose.bones[nme].rotation_mode = "QUATERNION"
    return names


def weights(cloth, P, sd, chains, axis, only=None):
    """Pesos de la prenda con la falda: cada vértice sigue a las dos cadenas vecinas (por ángulo) y, en cada una, a
    los huesos de su altura (por el lugar a lo largo de la cadena); arriba de la raíz de la cadena, y lo que va
    pegado a la piel por dentro de la falda, conserva los pesos del cuerpo. (Solo por la distancia a la piel no
    sirve: la falda que apoya en la cola seguía a los huesos del cuerpo y el resto a las cadenas, y de espaldas se
    veía un escalón.) Como mucho 4 por vértice.
    P: vértices (cm); sd: su distancia a la piel (cm); only: los vértices que pueden ser falda (en un conjunto con
    mangas, las mangas cuelgan a la altura de la pollera y no son falda). Devuelve cuántos quedaron con la falda."""
    n, nb = len(chains), len(chains[0]["J"]) - 1
    step = 2 * math.pi / n
    psi = np.arctan2(P[:, 1] - axis[1], P[:, 0] - axis[0]) % (2 * math.pi)
    a = np.floor(psi / step).astype(int) % n
    t = psi / step - np.floor(psi / step)
    Wc, wb, rch = np.zeros((len(P), n * nb)), np.zeros(len(P)), np.zeros(len(P))
    for ci, c in enumerate(chains):
        rj = np.hypot(c["J"][:, 0] - axis[0], c["J"][:, 1] - axis[1])
        for sel, f in ((a == ci, 1 - t), ((a + 1) % n == ci, t)):
            idx = np.nonzero(sel)[0]
            if not len(idx):
                continue
            sp = mp.along(P[idx], c["J"])
            wb[idx] += f[idx] * np.maximum(0, 1 - np.abs(sp + 0.5))
            rch[idx] += f[idx] * np.interp(sp, np.arange(nb + 1), rj)
            for k in range(nb):
                Wc[idx, ci * nb + k] += f[idx] * np.maximum(0, 1 - np.abs(sp - (k + 0.5)))
    # sigue al cuerpo lo que va pegado a la piel y además queda por dentro de la falda (más cerca del eje que las
    # cadenas, que bajan por la cara de adentro de la tela): la bombacha de una malla, no la falda que apoya en la cola
    under = rch - np.hypot(P[:, 0] - axis[0], P[:, 1] - axis[1])
    Wc *= np.maximum(smoothstep(0.6, 2.0, sd), smoothstep(3.0, 1.0, under))[:, None]
    if only is not None:
        Wc *= only[:, None]
    names = [g.name for g in cloth.vertex_groups]
    Wb = np.zeros((len(P), len(names)))
    for v in cloth.data.vertices:
        for e in v.groups:
            Wb[v.index, e.group] = e.weight
    Wb /= np.maximum(Wb.sum(1, keepdims=True), 1e-9)
    full = np.concatenate([Wb * (1 - Wc.sum(1))[:, None], Wc], axis=1)
    cols = names + [f"{c['name']}_{k}" for c in chains for k in range(nb)]
    drop = np.argsort(full, axis=1)[:, :-4]
    np.put_along_axis(full, drop, 0.0, axis=1)
    full /= np.maximum(full.sum(1, keepdims=True), 1e-9)
    cloth.vertex_groups.clear()
    for j, nme in enumerate(cols):
        idx = np.nonzero(full[:, j] > 1e-3)[0]
        if len(idx):
            g = cloth.vertex_groups.new(name=nme)
            for i in idx:
                g.add([int(i)], float(full[i, j]), "REPLACE")
    return int((Wc.sum(1) > 0.5).sum())


def colliders(body, arm, V, NR, bones):
    """El cuerpo para los choques, en reposo (cm). Nube de puntos con normal (uno por cubito de 2 cm) de la cadera,
    la panza, la cola, los muslos y las rodillas, cada uno con los huesos que lo mueven (los muslos no van como
    cápsulas: su hueso corre por la cara de adentro, y una cápsula centrada en él salía de 10 cm de radio para un
    muslo de 7: inflaba la falda); y cápsulas de dos radios (medidos en los vértices de cada hueso, cerca de cada
    extremo): canillas, brazos, antebrazos y manos.
    Devuelve (puntos, normales, huesos, pesos) y [(hueso, extremo a, extremo b, radio en a, radio en b, nombre)]."""
    me = body.data
    bix = {n: i for i, n in enumerate(bones)}
    gname = {g.index: g.name for g in body.vertex_groups}
    pidx, pw = np.zeros((len(V), 4), np.int64), np.zeros((len(V), 4))
    for vi in range(len(V)):
        gs = sorted(((g.weight, bix[gname[g.group]]) for g in me.vertices[vi].groups
                     if gname[g.group] in bix and g.weight > 0), reverse=True)[:4]
        for j, (w_, b_) in enumerate(gs):
            pidx[vi, j], pw[vi, j] = b_, w_
    pw /= np.maximum(pw.sum(1, keepdims=True), 1e-9)
    dom = np.array([bones[i] for i in pidx[:, 0]])
    core = np.isin(dom, ["Hips", "Spine02", "Spine01"]) | np.char.endswith(dom, "UpLeg") | (np.char.endswith(dom, "Leg") & (V[:, 2] > 30))
    cloud = np.nonzero(core)[0]
    _, first = np.unique(np.floor(V[cloud] / 2.0).astype(np.int64), axis=0, return_index=True)
    cloud = cloud[np.sort(first)]
    hd = {b.name: np.array(b.head_local) for b in arm.data.bones}
    caps = []
    for s in ("Left", "Right"):
        for name, nxt, top in ((s + "Leg", s + "Foot", 8.0), (s + "Arm", s + "ForeArm", 6.0),
                               (s + "ForeArm", s + "Hand", 5.0), (s + "Hand", None, 4.5)):
            a = hd[name]
            b = hd[nxt] if nxt else a + unit(a - hd[s + "ForeArm"]) * 9.0
            m = np.nonzero(dom == name)[0]
            ab = b - a
            t = np.clip(((V[m] - a) @ ab) / float(ab @ ab), 0, 1)
            d = np.linalg.norm(V[m] - (a + t[:, None] * ab), axis=1)
            ra = float(np.percentile(d[t < 0.4], 70)) if (t < 0.4).sum() > 5 else 3.0
            rb = float(np.percentile(d[t > 0.6], 70)) if (t > 0.6).sum() > 5 else ra
            caps.append((bix[name], a, b, min(ra, top), min(rb, top), name))
    print(f"choques: nube de {len(cloud)} puntos (cadera, panza, cola, muslos y rodillas) y cápsulas "
          + ", ".join(f"{c[5]} {c[3]:.1f}-{c[4]:.1f}" for c in caps[:4]) + " cm (y las del otro lado)")
    return (V[cloud], NR[cloud], pidx[cloud], pw[cloud]), caps


def geometry(obj, arm):
    """Vértices y normales de una malla en el espacio del esqueleto (cm), en reposo."""
    me = obj.data
    M = mat(arm.matrix_world.inverted() @ obj.matrix_world)
    V = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", V)
    NR = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("normal", NR)
    return V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3], unit(NR.reshape(-1, 3) @ M[:3, :3].T)


def simulate(MB, cyclic, chains, bix, cloud, caps, speed, prm, label, ref, closes=False):
    """El balanceo de las cadenas en una acción (ver arriba). MB: matrices de los huesos por cuadro (un ciclo sin
    repetir el primero, o todos los cuadros si no es un ciclo); ref: las de la pose de referencia (la tela puede
    quedar tan cerca del cuerpo como en ella); speed: m/s que avanza Tiny (un número, o un vector en el espacio del
    esqueleto); prm: los parámetros de la tela. Devuelve (articulaciones por cuadro, raíces por cuadro)."""
    PV, PN, pidx, pw = cloud
    nfr, dt = len(MB), 1.0 / (FPS * SUB)
    nc, nb = len(chains), len(chains[0]["J"]) - 1
    nd = nc * nb
    cid, kid = np.repeat(np.arange(nc), nb), np.tile(np.arange(1, nb + 1), nc)
    par = np.where(kid > 1, np.arange(nd) - 1, -1)
    hang, pix = (par >= 0)[:, None], np.maximum(par, 0)
    rest = np.array([chains[c]["J"][k] for c, k in zip(cid, kid)])
    rest_par = np.array([chains[c]["J"][k - 1] for c, k in zip(cid, kid)])
    roots0 = np.array([ch["J"][0] for ch in chains])
    L = np.linalg.norm(rest - rest_par, axis=1)
    u = (kid / nb)[:, None]
    lerp = lambda p: p[0] + (p[1] - p[0]) * u
    ws, wa, zeta, drag = 2 * math.pi * lerp(prm["forma"]), 2 * math.pi * lerp(prm["ancla"]), lerp(prm["zeta"]), lerp(prm["aire"])
    Hm = MB[:, bix[prm["padre"]]]

    def xf(M, P):       # (cuadros, 4, 4) x (n, 3) -> (cuadros, n, 3)
        return np.einsum("fij,nj->fni", M[:, :3, :3], P) + M[:, None, :3, 3]

    roots = xf(Hm, roots0)
    RT, TG = catmull(roots, cyclic), catmull(xf(Hm, rest), cyclic)
    SEG = catmull(np.einsum("fij,nj->fni", Hm[:, :3, :3], rest - rest_par), cyclic)
    SEG *= L[None, :, None] / np.maximum(np.linalg.norm(SEG, axis=2, keepdims=True), 1e-9)
    DREF = unit(catmull(Hm[:, :3, :3] @ DOWN, cyclic))
    DROP = np.clip(catmull(mp.falling(roots[:, :, 2].mean(1), cyclic), cyclic), -981.0, 0.0)
    ns = len(TG)
    if cyclic:
        VTG, VR = (np.roll(TG, -1, 0) - np.roll(TG, 1, 0)) / (2 * dt), (np.roll(RT, -1, 0) - np.roll(RT, 1, 0)) / (2 * dt)
    else:
        VTG, VR = np.gradient(TG, dt, axis=0), np.gradient(RT, dt, axis=0)

    # el cuerpo: la nube y las cápsulas, por paso
    def cloud_at(M):
        Mv = np.einsum("nk,nkij->nij", pw, M[pidx])
        return np.einsum("nij,nj->ni", Mv[:, :3, :3], PV) + Mv[:, :3, 3], np.einsum("nij,nj->ni", Mv[:, :3, :3], PN)

    PPf, NNf = np.empty((nfr, len(PV), 3)), np.empty((nfr, len(PV), 3))
    for f in range(nfr):
        PPf[f], NNf[f] = cloud_at(MB[f])
    PP, NN = catmull(PPf, cyclic), unit(catmull(NNf, cyclic))
    CA = catmull(np.array([[(MB[f, c[0]] @ np.append(c[1], 1.0))[:3] for c in caps] for f in range(nfr)]), cyclic)
    CB = catmull(np.array([[(MB[f, c[0]] @ np.append(c[2], 1.0))[:3] for c in caps] for f in range(nfr)]), cyclic)
    RA, RB = np.array([c[3] for c in caps]), np.array([c[4] for c in caps])

    def cloud_sd(Q, Pc, Nc, i=None):    # distancia con signo de cada punto a la nube (por su punto más cercano, o
        if i is None:                   # por el que se le pasa: el de la pasada anterior del mismo paso)
            i = ((Q[:, None, :] - Pc[None, :, :]) ** 2).sum(2).argmin(1)
        d = Q - Pc[i]
        return np.einsum("ij,ij->i", d, Nc[i]), Nc[i], np.linalg.norm(d, axis=1), i

    def cap_sd(Q, a, b, ra, rb):    # distancia de cada punto a la superficie de una cápsula de dos radios
        ab = b - a
        t = np.clip(((Q - a) @ ab) / float(ab @ ab), 0, 1)
        d = Q - (a + t[:, None] * ab)
        n = np.maximum(np.linalg.norm(d, axis=1), 1e-9)
        return n - (ra + t * (rb - ra)), d / n[:, None]

    # puntos de choque: las masas, el medio de cada tramo, el medio entre vecinas del mismo nivel y el centro de cada
    # paño (entre cuatro masas): la tela entre las cadenas. Sin esto un muslo, una rodilla o una mano pasaban entre
    # dos masas sin tocarlas. Cada punto es el promedio de 4 masas (repetidas, si es de menos); las raíces van al
    # final de la lista y no se mueven
    me_, up_ = np.arange(nd), np.where(kid > 1, np.arange(nd) - 1, nd + cid)
    nx_ = ((cid + 1) % nc) * nb + (kid - 1)
    nxup_ = np.where(kid > 1, nx_ - 1, nd + (cid + 1) % nc)
    QI = np.concatenate([np.stack([me_, me_, me_, me_], 1), np.stack([me_, me_, up_, up_], 1),
                         np.stack([me_, me_, nx_, nx_], 1), np.stack([me_, up_, nx_, nxup_], 1)])
    ext0 = np.concatenate([rest, roots0])
    qrest = ext0[QI].mean(1)
    Hr = ref[bix[prm["padre"]]]
    qref = qrest @ Hr[:3, :3].T + Hr[:3, 3]
    Pr, Nr = cloud_at(ref)
    sd0, _n, near0, _i = cloud_sd(qref, Pr, Nr)
    margin = np.full(len(QI), float(prm["margen"]))
    FARQ = FAR + margin
    # Contra la cadera y las piernas el margen es relativo a la pose de referencia: cada punto queda, como poco, un
    # poco más lejos de la piel que en ella ("suelta"; entre un punto de choque y el siguiente la cola asomaba por la
    # tela). Con un piso fijo en cm, no: el centro de un paño queda por dentro de la superficie curva de la tela (es
    # el promedio de sus cuatro esquinas) y ese piso lo empujaba de más: la falda quedaba inflada sobre la cola
    thr_cloud = np.where(near0 < FARQ, np.minimum(margin, sd0 + prm["suelta"]), margin)
    thr_cap = np.empty((len(caps), len(QI)))
    for ci, c in enumerate(caps):
        a, b = (ref[c[0]] @ np.append(c[1], 1.0))[:3], (ref[c[0]] @ np.append(c[2], 1.0))[:3]
        # (los brazos llegan de afuera, y la tela queda del lado de afuera de la cadena: más margen)
        extra = prm["brazo"] if c[5].endswith(("Arm", "Hand")) else 0.0
        thr_cap[ci] = np.minimum(margin + extra, cap_sd(qref, a, b, c[3], c[4])[0] - REST_GAP)
    print(f"   margen de choque: de {margin.min():.1f} a {margin.max():.1f} cm; en la pose de referencia {int((thr_cloud < margin - 0.01).sum())} de "
          f"{len(QI)} puntos ya estaban más cerca del cuerpo que su margen y {int((thr_cap < margin - 0.01).any(0).sum())} más cerca de una canilla o un brazo")
    # vecinas del mismo nivel
    pi, pj = np.arange(nd), ((cid + 1) % nc) * nb + (kid - 1)
    d0 = np.linalg.norm(rest[pi] - rest[pj], axis=1)
    blo, bhi = prm["banda"][0] * d0, prm["banda"][1] * d0
    levels = [np.nonzero(kid == k)[0] for k in range(1, nb + 1)]
    # remolinos del aire: tres armónicos por cadena (del ciclo, o de 1 s si no es un ciclo)
    rng = np.random.default_rng(11)
    base = ns if cyclic else FPS * SUB
    ph, thd = rng.uniform(0, 2 * math.pi, (3, nc)), rng.uniform(0, 2 * math.pi, (3, nc))
    tdir = np.stack([np.cos(thd), np.sin(thd), 0.4 * rng.uniform(-1, 1, (3, nc))], 2)
    amp = prm["remolino"] * np.array([0.5, 0.3, 0.2])
    wind = -100.0 * np.asarray(speed, np.float64) if np.ndim(speed) else np.array([0.0, speed * 100.0, 0.0])
    stat = {"hits": 0, "stretch": 0.0}
    V0 = np.zeros(3) if cyclic else VR[0].mean(0)
    damp = [1.0]

    def lengths(x, s, strict):
        for lv in levels:           # el largo de cada tramo, de la cintura al ruedo
            pp = np.where(hang[lv], x[pix[lv]], RT[s][cid[lv]])
            d = x[lv] - pp
            n = np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
            corr = d * (1 - L[lv][:, None] / n)
            if strict:
                stat["stretch"] = max(stat["stretch"], float(np.abs(n[:, 0] / L[lv] - 1).max()))
                x[lv] -= corr
            else:
                x[lv] -= corr * np.where(hang[lv], 0.8, 1.0)
                np.add.at(x, pix[lv], corr * 0.2 * hang[lv])

    def bands(x):                   # ni muy lejos ni muy cerca de la cadena de al lado (la tela no estira)
        d = x[pj] - x[pi]
        n = np.maximum(np.linalg.norm(d, axis=1), 1e-9)
        mv = (0.25 * (n - np.clip(n, blo, bhi)) / n)[:, None] * d
        np.add.at(x, pi, mv)
        np.add.at(x, pj, -mv)

    left, right = ((cid - 1) % nc) * nb + (kid - 1), ((cid + 1) % nc) * nb + (kid - 1)
    # para que una cadena no se quiebre en seco en una articulación: cada articulación (menos la del ruedo) busca el
    # lugar que le toca entre la de arriba y la de abajo, con la curva que tenía en reposo (girada como la cadera)
    inner = np.nonzero(kid < nb)[0]
    up_i, dn_i = np.where(kid[inner] > 1, inner - 1, nd + cid[inner]), inner + 1
    ext_rest = np.concatenate([rest, roots0])
    CURV = catmull(np.einsum("fij,nj->fni", Hm[:, :3, :3], rest[inner] - 0.5 * (ext_rest[up_i] + rest[dn_i])), cyclic)

    def bend(x, s):
        ext = np.concatenate([x, RT[s]])
        x[inner] += prm["doblez"] * (0.5 * (ext[up_i] + x[dn_i]) + CURV[s] - x[inner])

    def even(x, s):                 # la tela no se frunce: lo que cada masa se apartó de su lugar rígido se acerca
        dev = x - TG[s]             # al promedio de sus dos vecinas del mismo nivel
        x += prm["pareja"] * (0.5 * (dev[left] + dev[right]) - dev)

    cache = {}

    # los choques se corrigen por tandas: primero el centro de cada paño, después el medio entre vecinas, el medio de
    # cada tramo y, al final, las masas solas (así cada masa termina cumpliendo su propio margen; todo junto y
    # promediado, la corrección de una masa metida en el cuerpo se diluía con la de los puntos de alrededor)
    kinds = [slice(3 * nd, 4 * nd), slice(2 * nd, 3 * nd), slice(nd, 2 * nd), slice(0, nd)]

    def collide(x, s, k, body=None):
        Pc, Nc, Ca, Cb = body or (PP[s], NN[s], CA[s], CB[s])
        if s not in cache:
            cache[s] = cloud_sd(np.concatenate([x, RT[s]])[QI].mean(1), Pc, Nc)[3]
        for sl in kinds:
            Q = np.concatenate([x, RT[s]])[QI[sl]].mean(1)
            corr = np.zeros_like(Q)
            sd, nn, near, _i = cloud_sd(Q, Pc, Nc, cache[s][sl])
            m = (sd < thr_cloud[sl]) & (near < FARQ[sl])
            corr[m] += nn[m] * (thr_cloud[sl][m] - sd[m])[:, None]
            for ci in range(len(caps)):
                sdc, nr = cap_sd(Q, Ca[ci], Cb[ci], RA[ci], RB[ci])
                mc = sdc < thr_cap[ci][sl]
                corr[mc] += nr[mc] * (thr_cap[ci][sl][mc] - sdc[mc])[:, None]
            hit = np.linalg.norm(corr, axis=1) > 1e-6
            if not hit.any():
                continue
            stat["hits"] += int(hit.sum())
            acc, cnt = np.zeros((nd + nc, 3)), np.zeros(nd + nc)
            for j in range(4):      # cada punto mueve a sus masas; cada masa, el promedio de lo que le piden
                np.add.at(acc, QI[sl][hit, j], corr[hit])
                np.add.at(cnt, QI[sl][hit, j], 1.0)
            x += k * acc[:nd] / np.maximum(cnt[:nd], 1.0)[:, None]

    def droop(x, s):                # ningún tramo apunta hacia arriba (respecto de la cadera) más que "sube": en el
        d = DREF[s]                 # festejo la falda se daba vuelta entera, quedaba plegada contra el torso y no
        for lv in levels:           # volvía a bajar. Va antes de los choques: un muslo sí puede levantarla
            pp = np.where(hang[lv], x[pix[lv]], RT[s][cid[lv]])
            h = (x[lv] - pp) @ d
            lim = -prm["sube"] * L[lv]
            m = h < lim
            x[lv[m]] += (lim[m] - h[m])[:, None] * d

    def constrain(x, s, strict, body=None):
        lengths(x, s, strict)
        if not strict:
            bands(x)
            bend(x, s)
        droop(x, s)
        collide(x, s, 1.0 if strict else 0.6, body)     # (contacto blando en las pasadas intermedias: sin patadas)

    # El arranque: la falda rígida de la primera pose puede quedar atravesada por un muslo (una caída en cuclillas), y
    # desde ahí los choques la sacan para cualquier lado (la pierna quedaba asomando por la tela). Se empieza con el
    # cuerpo en la pose de referencia (donde la falda no toca nada) colgado de la cadera de la primera pose, y en medio
    # segundo las piernas y los brazos van hasta la primera pose: la tela los va esquivando
    def about(P, M):
        return P @ M[:3, :3].T + M[:3, 3]

    H0, Hri, H0i = Hm[0], np.linalg.inv(Hr), np.linalg.inv(Hm[0])
    c_ref, c_first = about(Pr, Hri), about(PPf[0], H0i)
    n_ref, n_first = Nr @ Hri[:3, :3].T, NNf[0] @ H0i[:3, :3].T
    ca_ref = np.array([about((ref[c[0]] @ np.append(c[1], 1.0))[:3], Hri) for c in caps])
    cb_ref = np.array([about((ref[c[0]] @ np.append(c[2], 1.0))[:3], Hri) for c in caps])
    ca_first, cb_first = about(CA[0], H0i), about(CB[0], H0i)

    def warm(i, n):
        w = float(smoothstep(0, 1, (i + 1) / n))
        return (about((1 - w) * c_ref + w * c_first, H0), unit(((1 - w) * n_ref + w * n_first) @ H0[:3, :3].T),
                about((1 - w) * ca_ref + w * ca_first, H0), about((1 - w) * cb_ref + w * cb_first, H0))

    def step(x, v, s, still=False, body=None):
        kk = 2 * math.pi * (s if not still else 0) / base
        tb = sum(amp[h] * math.sin((h + 1) * kk + 0.0) * np.cos(ph[h])[cid][:, None] * tdir[h][cid]
                 + amp[h] * math.cos((h + 1) * kk) * np.sin(ph[h])[cid][:, None] * tdir[h][cid] for h in range(3)) * u
        vt, vr = (0.0, 0.0) if still else (VTG[s], VR[s][cid])
        air = wind - V0 if still else wind
        xpar = np.where(hang, x[pix], RT[s][cid])
        a = ws ** 2 * (xpar + SEG[s] - x) + wa ** 2 * (TG[s] - x) + 2 * damp[0] * zeta * ws * (vt - v) \
            + prm["peso"] * 981.0 * (DOWN - DREF[s]) - drag * (v - air) + tb + (0.0 if still else prm["cae"] * DROP[s]) * UP
        v = v + a * dt
        rel = v - vr
        v = vr + rel * np.minimum(1.0, V_MAX / np.maximum(np.linalg.norm(rel, axis=1, keepdims=True), 1e-9))
        xn = x + v * dt
        cache.clear()               # (el punto de la nube más cercano a cada uno se busca una vez por paso)
        even(xn, s)
        for _ in range(ITER):
            constrain(xn, s, False, body)
        constrain(xn, s, True, body)
        rel = (xn - x) / dt - vr
        fast = np.linalg.norm(rel, axis=1, keepdims=True)
        if (fast > V_MAX).any():
            xn = x + (vr + rel * np.minimum(1.0, V_MAX / np.maximum(fast, 1e-9))) * dt
        return xn, (xn - x) / dt

    best = None
    loops = max(3, min(LOOPS, round(240 / nfr))) if cyclic else 1      # (un ciclo largo y lento se asienta en pocas vueltas)
    for attempt in range(2):
        stat.update(hits=0, stretch=0.0)
        x, v = TG[0].copy(), np.zeros((nd, 3))
        for i in range(FPS * SUB // 2):
            x, v = step(x, v, 0, still=True, body=warm(i, FPS * SUB // 2))
        stat["stretch"] = 0.0
        if not cyclic:              # antes de empezar, medio segundo quieta en la primera pose, con el aire que le llega
            for _ in range(FPS * SUB // 2):
                x, v = step(x, v, 0, still=True)
            v = v + VTG[0]
        hist, conv = [], float("nan")
        for loop in range(loops):
            cur = np.empty((ns, nd, 3))
            for s in range(ns):
                x, v = step(x, v, s)
                cur[s] = x
            hist.append(cur)
            if len(hist) > 1:
                conv = float(np.linalg.norm(hist[-1] - hist[-2], axis=2).max())
                if conv < 0.05 and loop >= 2:
                    break
        if best is None or not conv >= best[0]:
            best = (conv, hist, damp[0], dict(stat))
        if not cyclic or len(hist) < 3 or conv < CLOSE or attempt == 1:
            break
        damp[0] *= 1.3
        print(f"   {label}: el ciclo no cierra (de una vuelta a la otra cambia {conv:.1f} cm): otra vez, con la amortiguación por {damp[0]:.2f}")
    conv, hist, used = best[:3]
    stat.update(best[3])
    out = hist[-1]
    if cyclic and len(hist) > 1:    # cierre exacto del ciclo: de la última vuelta a la anterior a lo largo de la vuelta
        tau = (np.arange(ns) / ns)[:, None, None]
        out = (1 - tau) * hist[-1] + tau * hist[-2]
    rec = np.empty((nfr, nd, 3))    # un cuadro = el promedio de los pasos de alrededor
    for f in range(nfr):
        idx = f * SUB + np.arange(-SUB // 2, SUB // 2)
        rec[f] = out[np.mod(idx, ns) if cyclic else np.clip(idx, 0, ns - 1)].mean(0)
    TGf = TG[::SUB][:nfr]
    if cyclic:
        rec = 0.2 * np.roll(rec, 1, 0) + 0.6 * rec + 0.2 * np.roll(rec, -1, 0)
    elif nfr > 2:
        rec[1:-1] = 0.2 * rec[:-2] + 0.6 * rec[1:-1] + 0.2 * rec[2:]
        if closes:                  # termina como empieza: los últimos cuadros vuelven a la falda del comienzo
            tail = min(10, nfr // 3)
            for f in range(nfr - tail, nfr):
                w = float(smoothstep(nfr - 1 - tail, nfr - 1, f))
                x = (1 - w) * rec[f] + w * (TGf[f] + rec[0] - TGf[0])
                cache.clear()
                constrain(x, min(f * SUB, ns - 1), True)
                rec[f] = x
    for f in range(nfr):            # y otra vez los largos, exactos
        for lv in levels:
            pp = np.where(hang[lv], rec[f][pix[lv]], RT[min(f * SUB, ns - 1)][cid[lv]])
            rec[f][lv] = pp + unit(rec[f][lv] - pp) * L[lv][:, None]
    tip = kid == nb
    dev = np.linalg.norm(out - TG, axis=2)
    acc2 = np.linalg.norm(np.roll(rec, -1, 0) - 2 * rec + np.roll(rec, 1, 0), axis=2)[1:-1 if not cyclic else None] if nfr > 2 else np.zeros((1, nd))
    print(f"{label}: {nfr} cuadros{' (ciclo)' if cyclic else ''}, {len(hist)} vueltas; entre las 2 últimas cambia {conv:.2f} cm; amortiguación "
          f"por {used:.2f}; estiramiento antes de corregir {100 * stat['stretch']:.1f} %; choques {stat['hits']}; el ruedo se aparta de la "
          f"falda rígida {dev[:, tip].mean():.1f} cm en promedio y {dev[:, tip].max():.1f} como mucho; sacudón de un cuadro al otro: {acc2[:, tip].max():.2f} cm")
    return rec, RT[::SUB][:nfr]


def bake(arm, act, names, chains, MBp, rec, roots, repeat):
    """Hornea en la acción el giro de cada hueso de la falda en cada cuadro: desde su cabeza (la que le deja el hueso
    de arriba, ya horneado) hacia la articulación siguiente simulada. MBp: las matrices (pose x reposo^-1) del hueso
    padre por cuadro. Con repeat, un cuadro más que repite el primero. Devuelve cuánto se aparta el ruedo horneado
    del simulado (cm, como mucho)."""
    use_action(arm, act)
    nb = len(names[0])
    R = {n: mat(arm.data.bones[n].matrix_local) for row in names for n in row}
    Rr = mat(arm.data.bones["falda_raiz"].matrix_local)
    nfr, last_q, err = len(rec), {}, 0.0
    for f in list(range(nfr)) + ([nfr] if repeat else []):
        fi = f % nfr
        for c, row in enumerate(names):
            q = [roots[fi][c]] + [rec[fi][c * nb + kk] for kk in range(nb)]
            Ppar, Rpar = MBp[fi] @ Rr, Rr
            for kk, n in enumerate(row):
                U = Ppar @ np.linalg.inv(Rpar) @ R[n]
                rot = np.array(Vector(unit(U[:3, 1])).rotation_difference(Vector(unit(q[kk + 1] - U[:3, 3]))).to_matrix())
                Pn = np.eye(4)
                Pn[:3, :3] = rot @ U[:3, :3]
                Pn[:3, 3] = U[:3, 3]
                qq = Matrix((np.linalg.inv(U) @ Pn)[:3, :3].tolist()).to_quaternion()
                if n in last_q and qq.dot(last_q[n]) < 0:
                    qq.negate()
                last_q[n] = qq
                pb = arm.pose.bones[n]
                pb.rotation_quaternion = qq
                pb.keyframe_insert("rotation_quaternion", frame=f, group=n)
                Ppar, Rpar = Pn, R[n]
            tip = Ppar[:3, 3] + unit(Ppar[:3, 1]) * arm.data.bones[row[-1]].length
            err = max(err, float(np.linalg.norm(tip - q[-1])))
    return err
