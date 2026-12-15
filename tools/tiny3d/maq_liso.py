r"""El cuerpo del modelo del Maquillaje "limado" para debajo de los vestidos (pedido de Ezequiel, 09/12/2026, por el
parche que se veía en el pecho con la cara de cerca: "que prácticamente no se vea, limá ese relieve y dejalo a la misma
altura que el resto del cuerpo").

Tiny trae modelada (no solo pintada) su remera blanca: en la malla la tela está 1 mm por encima de la piel, con un borde
marcado. Debajo de un vestido escotado esa remera pasa a piel (assets/ropa/cuerpo_piel.png) y quedaban a la vista dos
cosas con la forma de la musculosa: ese escalón, y la luz, que en ese lugar era la de la remera blanca de la ficha.
Acá se calculan, por vértice del modelo del juego (assets/models/tiny_meshy4/tiny_busto.glb, en px de la ficha):

  1. La posición y la normal sin el relieve de la remera: ropa_cuerpo.smooth_steps (lo mismo que se le hace al modelo
     con esqueleto de la Carrera), con el modelo del juego llevado a metros.
  2. La luz de esa piel en el borde de la remera: la de la ficha (canal A de zonas.png, como la lee el shader) cambia
     ahí de golpe de la de un material a la del otro; en una franja a los dos lados del borde va un puente entre las
     dos (interpolación armónica sobre la malla). En el resto, la del mapa sirve tal cual.

Sale art_source/ropa3d/maq_cuerpo_liso.json (build_assets.py --ropa lo lleva a assets/ropa/cuerpo_liso.json): de cada
vértice que cambia, su posición de siempre (para encontrarlo: Godot reordena los vértices al importar el .glb), la
nueva, la normal nueva y la luz, en los ejes de Godot. El juego lo aplica al armar la malla recortada de un conjunto
con "sin_remera" (scripts/makeup/makeup.gd, _alisar).

Corre en Blender, después de build_assets.py --tiny (usa zonas.png) y de tener maq_cuerpo_piel.png:
    blender -b -t 4 --factory-startup --python tools/tiny3d/maq_liso.py
"""
import base64
import json
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ropa_cuerpo import OUT, ROOT, TOP, coords, smooth_steps, unit  # noqa: E402

MODELO = ROOT / "assets" / "models" / "tiny_meshy4"
BUSTO = MODELO / "tiny_busto.glb"
PIEL = OUT / "maq_cuerpo_piel.png"
SALIDA = OUT / "maq_cuerpo_liso.json"
# La luz se vuelve a calcular solo en una franja a los dos lados del borde de la remera (ver main, 2):
BANDA = float(os.environ.get("MAQ_LISO_BANDA", 0.012))    # m: medio ancho de la franja donde la luz es toda nueva
ANILLO = float(os.environ.get("MAQ_LISO_ANILLO", 0.030))  # m: ...y hasta dónde, de cada lado, se va mezclando con la del mapa
VUELTAS = int(os.environ.get("MAQ_LISO_VUELTAS", 4000))   # pasadas de la interpolación
# m: lo más que baja un vértice. La tela mide 1,16 mm; junto a la axila, donde el brazo toca el torso, la medida del
# escalón daba hasta 3,4 mm (medía el hueco entre el brazo y el cuerpo) y ahí quedaba un surco que el borde de luz
# dibujaba como una rayita clara.
TOPE = float(os.environ.get("MAQ_LISO_TOPE", 0.0016))
DIAG = os.environ.get("MAQ_LISO_DIAG")                    # (carpeta: guarda ahí unas vistas de frente de control, en PGM)


def imagen(path, datos=False):
    """Una imagen como alto x ancho x 4 (de 0 a 1), con las filas de abajo arriba (como las guarda Blender)."""
    img = bpy.data.images.load(str(path))
    if datos:
        img.colorspace_settings.name = "Non-Color"
        img.alpha_mode = "CHANNEL_PACKED"
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    return px.reshape(h, w, 4)


def muestra(img, u, v):
    """Lectura bilineal: u hacia la derecha y v hacia abajo, de 0 a 1 (fuera, el borde)."""
    h, w = img.shape[:2]
    x = np.clip(u * w - 0.5, 0, w - 1)
    y = np.clip((1.0 - v) * h - 0.5, 0, h - 1)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    x1, y1 = np.minimum(x0 + 1, w - 1), np.minimum(y0 + 1, h - 1)
    fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    return (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x1] * fx * (1 - fy) + img[y1, x0] * (1 - fx) * fy + img[y1, x1] * fx * fy)


def lamina(path, fx, fy, val, ok, ancho, alto, esc=0.5):
    """Vista de frente de control: el valor de cada vértice (de 0 a 1), en grises."""
    w, h = int(ancho * esc), int(alto * esc)
    acc, cnt = np.zeros((h, w)), np.zeros((h, w))
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            x = np.clip((fx[ok] * esc).astype(int) + dx, 0, w - 1)
            y = np.clip((fy[ok] * esc).astype(int) + dy, 0, h - 1)
            np.add.at(acc, (y, x), val[ok])
            np.add.at(cnt, (y, x), 1.0)
    im = np.clip(acc / np.maximum(cnt, 1.0) * 255.0, 0, 255).astype(np.uint8)
    with open(path, "wb") as f:
        f.write(b"P5 %d %d 255" % (w, h) + bytes([10]))
        f.write(im.tobytes())


def b64(a, tipo="<f4"):
    return base64.b64encode(np.ascontiguousarray(a, dtype=tipo).tobytes()).decode("ascii")


def main():
    sc = bpy.context.scene
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.import_scene.gltf(filepath=str(BUSTO))
    busto = max((o for o in sc.objects if o.type == "MESH"), key=lambda o: len(o.data.vertices))
    for o in list(sc.objects):
        if o is not busto:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.object.select_all(action="DESELECT")
    busto.select_set(True)
    bpy.context.view_layer.objects.active = busto
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    me = busto.data
    nv = len(me.vertices)
    V0 = coords(busto).copy()                                   # px de la ficha, ejes de Blender (z arriba)
    datos = json.loads((MODELO / "tiny_busto.json").read_text(encoding="utf-8"))
    eje, alto, ancho = float(datos["vistas"]["frente"]["eje"]), float(datos["alto"]), float(datos["vistas"]["frente"]["ancho"])
    escala = 1858.776                                           # px por metro (ropa_conjunto.export_makeup la mide igual)
    for extra in sorted(OUT.glob("*/maq_*.json")):
        escala = float(json.loads(extra.read_text(encoding="utf-8")).get("escala", escala))
        break
    zmin = float(V0[:, 2].min())
    print(f"modelo del juego: {nv} vértices, {V0[:, 2].max() - zmin:.0f} px de alto ({(V0[:, 2].max() - zmin) / escala:.3f} m con {escala:.1f} px por metro)")

    # --- 1. sin el relieve de la remera (en metros, con los pies en el piso: así valen las medidas de smooth_steps)
    M = Matrix.Identity(4)
    for i in range(3):
        M[i][i] = 1.0 / escala
    M[2][3] = -zmin / escala
    busto.matrix_world = M
    bpy.context.view_layer.update()
    tex = imagen(BUSTO.with_name("tiny_busto_Image_0.png"))[..., :3]
    movidos, maximo, tipico, det = smooth_steps(busto, parts=("top",), tex=tex, detalle=True, limit=TOPE)
    if det is None or det["normal"] is None:
        raise SystemExit("no se pudo desinflar la remera del modelo del juego")
    V1 = coords(busto).copy()
    N1 = det["normal"]
    baja = np.linalg.norm(V1 - V0, axis=1)
    print(f"remera desinflada: {movidos} vértices bajaron más de 0,1 mm; el que más, {maximo * 1000:.2f} mm; espesor típico de la tela {tipico * 1000:.2f} mm "
          f"({tipico * escala:.2f} px); tela: {int(det['tela'].sum())} vértices")

    # --- 2. la luz de la piel donde estaba la remera
    nl = len(me.loops)
    lvi = np.zeros(nl, np.int64)
    me.loops.foreach_get("vertex_index", lvi)
    luv = np.zeros(nl * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", luv)
    luv = luv.reshape(-1, 2)
    piel = imagen(PIEL, datos=True)
    ph, pw = piel.shape[:2]
    a = piel[np.clip((luv[:, 1] % 1 * ph).astype(int), 0, ph - 1), np.clip((luv[:, 0] % 1 * pw).astype(int), 0, pw - 1), 3]
    zona = np.zeros(nv)
    np.maximum.at(zona, lvi, np.clip((1.0 - a) / 0.9, 0.0, 1.0))
    att = me.color_attributes[0]
    col = np.zeros(len(att.data) * 4, np.float32)
    att.data.foreach_get("color", col)
    col = col.reshape(-1, 4)
    if att.domain == "CORNER":
        pelo, frente = np.zeros(nv), np.zeros(nv)
        np.maximum.at(pelo, lvi, col[:, 0])
        frente[lvi] = col[:, 3]
    else:
        pelo, frente = col[:, 0].astype(float), col[:, 3].astype(float)
    df = frente * 2.0 - 1.0                                     # cuánto mira de frente (como en el shader)
    zmetros = (V0[:, 2] - zmin) / escala
    zona[(zmetros < TOP[0] - 0.05) | (zmetros > TOP[1] + 0.05) | (np.abs(V0[:, 0]) > 0.22 * escala) | (pelo > 0.5)] = 0.0
    zonas = imagen(MODELO / "zonas.png", datos=True)
    fx, fy = eje + V0[:, 0], alto - V0[:, 2]
    luz_ficha = np.clip((muestra(zonas, fx / ancho, fy / alto)[:, 3] * 255.0 - 32.0) / 223.0, 0.0, 1.0)
    # la malla, con los vértices repetidos de las costuras unidos
    _u, inv = np.unique(np.round(V0 * 100).astype(np.int64), axis=0, return_inverse=True)
    inv = inv.ravel()
    nw = int(inv.max()) + 1
    cuantos = np.maximum(np.bincount(inv, minlength=nw), 1)
    P0 = np.zeros((nw, 3))
    P0[inv] = V0
    me.calc_loop_triangles()
    tri = np.zeros(len(me.loop_triangles) * 3, np.int64)
    me.loop_triangles.foreach_get("vertices", tri)
    tri = inv[tri.reshape(-1, 3)]
    E = np.unique(np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1), axis=0)
    E = E[E[:, 0] != E[:, 1]]
    largo = np.linalg.norm(P0[E[:, 0]] - P0[E[:, 1]], axis=1) / escala
    dentro = np.zeros(nw)
    np.maximum.at(dentro, inv, zona)
    dentro = dentro > 0.01
    dist = np.where(dentro, 0.0, 9.0)
    for _ in range(60):
        np.minimum.at(dist, E[:, 0], dist[E[:, 1]] + largo)
        np.minimum.at(dist, E[:, 1], dist[E[:, 0]] + largo)
    medio = lambda x: np.bincount(inv, weights=x, minlength=nw) / cuantos  # noqa: E731
    w_df, w_pelo, w_luz = medio(df), medio(pelo), medio(luz_ficha)
    fuera = (fx < 1) | (fx > ancho - 1) | (fy < 1) | (fy > alto - 1)
    w_fuera = medio(fuera.astype(float)) > 0.0
    # Con el relieve limado, la luz del mapa de la ficha sirve tal cual casi en todos lados: en el medio del pecho la
    # de la remera y la de la piel de arriba son la misma (las dos al máximo), y en los costados las dos van a la
    # sombra. Lo que molesta es el borde: ahí el mapa cambia de golpe de la luz de un material a la del otro, y
    # quedaba dibujado el contorno de la musculosa. Así que la luz se vuelve a calcular solo en una franja a los dos
    # lados de ese borde: un puente entre la del mapa de un lado y la del otro (interpolación armónica sobre la
    # malla), que más allá de la franja se va mezclando de a poco con la del mapa. (Antes probé reemplazar la luz de
    # toda la remera por la de la piel de alrededor: en el medio del pecho daba un promedio con los costados, un 10 %
    # menos que la piel de justo arriba, y el escote se veía como un quiebre.)
    hondo = np.where(dentro, 9.0, 0.0)                          # distancia al borde, hacia adentro de la remera
    for _ in range(60):
        np.minimum.at(hondo, E[:, 0], hondo[E[:, 1]] + largo)
        np.minimum.at(hondo, E[:, 1], hondo[E[:, 0]] + largo)
    borde = np.maximum(dist, hondo)                             # distancia al borde, de cualquiera de los dos lados
    region = borde < ANILLO
    libre = borde < BANDA
    fija = region & ~libre
    # (cada vecino pesa según lo cerca que está, 1 / largo de la arista: con los pesos de las cotangentes, los
    # triángulos finitos y largos del costado del torso dejaban vértices casi sin vecinos; con todos pesando igual, el
    # cambio de luz se juntaba donde la malla tiene más vértices, que es justo el borde de la remera)
    Er = E[region[E[:, 0]] & region[E[:, 1]]]
    ew = 1.0 / (np.linalg.norm(P0[Er[:, 0]] - P0[Er[:, 1]], axis=1) + 2.0)
    ci, cj, cw = np.concatenate([Er[:, 0], Er[:, 1]]), np.concatenate([Er[:, 1], Er[:, 0]]), np.concatenate([ew, ew])
    grado = np.maximum(np.bincount(ci, weights=cw, minlength=nw), 1e-9)
    L = w_luz.copy()
    for _ in range(VUELTAS):
        L = np.where(libre, np.bincount(ci, weights=cw * L[cj], minlength=nw) / grado, L)
    resto = float(np.abs(np.bincount(ci, weights=cw * L[cj], minlength=nw) / grado - L)[libre].max()) if libre.any() else 0.0
    print(f"luz: {int(dentro.sum())} vértices donde estaba la remera; en la franja del borde, {int(libre.sum())} calculados entre "
          f"{int(fija.sum())} de referencia; lo que más cambió uno: {np.abs(L - w_luz)[libre].max():.2f}; lo que falta converger: {resto:.5f}")
    # Cuánto reemplaza esa luz a la del mapa: del todo en la franja y, de ahí al final del anillo, cada vez menos (ahí
    # las dos son la misma: el cambio no tiene borde).
    t = np.clip((borde - BANDA) / max(ANILLO - BANDA, 1e-6), 0.0, 1.0)
    peso = np.where(region, 1.0 - t * t * (3.0 - 2.0 * t), 0.0)
    if os.environ.get("MAQ_LISO_SIN_LUZ"):      # (prueba: la luz del mapa tal cual)
        peso[:] = 0.0
    if DIAG:
        ok = (w_df > 0.0) & (w_pelo < 0.5)
        wfx, wfy = medio(fx), medio(fy)
        lamina(os.path.join(DIAG, "luz_mapa.pgm"), wfx, wfy, w_luz, ok, ancho, alto)
        lamina(os.path.join(DIAG, "luz_nueva.pgm"), wfx, wfy, w_luz * (1 - peso) + L * peso, ok, ancho, alto)
        lamina(os.path.join(DIAG, "zonas.pgm"), wfx, wfy, np.where(dentro, 1.0, np.where(fija, 0.6, np.where(region, 0.3, 0.08))), ok, ancho, alto)
        # la línea del medio del pecho, de arriba abajo: la luz del mapa, la nueva y el color de la textura (la de
        # siempre y la que lleva la remera repintada como piel)
        rgb = piel[np.clip((luv[:, 1] % 1 * ph).astype(int), 0, ph - 1), np.clip((luv[:, 0] % 1 * pw).astype(int), 0, pw - 1), :3]
        th, tw = tex.shape[:2]
        rgb0 = tex[np.clip((luv[:, 1] % 1 * th).astype(int), 0, th - 1), np.clip((luv[:, 0] % 1 * tw).astype(int), 0, tw - 1)]
        vrgb, vrgb0 = np.zeros((nv, 3)), np.zeros((nv, 3))
        vrgb[lvi], vrgb0[lvi] = rgb, rgb0
        wrgb = np.stack([medio(vrgb[:, k]) for k in range(3)], 1)
        wrgb0 = np.stack([medio(vrgb0[:, k]) for k in range(3)], 1)
        # los vértices cuya luz (ya con su peso) más se aparta de la de sus vecinos: ahí se vería una raya
        final = w_luz * (1 - peso) + L * peso
        suma = np.bincount(E[:, 0], weights=final[E[:, 1]], minlength=nw) + np.bincount(E[:, 1], weights=final[E[:, 0]], minlength=nw)
        vecinos = np.maximum(np.bincount(E.ravel(), minlength=nw), 1)
        salto = np.where(region & (w_pelo < 0.5), np.abs(final - suma / vecinos), 0.0)
        print("saltos de luz entre vecinos:  x  fila  fondo  dentro  fija  dist(cm)  frente  luz_mapa  luz  vecinos")
        for i in np.argsort(-salto)[:24]:
            print(f"   {salto[i]:.3f}:  {P0[i, 0]:6.0f} {alto - P0[i, 2]:6.0f} {P0[i, 1]:6.0f}   {int(dentro[i])} {int(fija[i])}  {dist[i] * 100:5.2f}  {w_df[i]:5.2f}  "
                  f"{w_luz[i]:.3f} {final[i]:.3f}  {suma[i] / vecinos[i]:.3f}")
        col_x = float(os.environ.get("MAQ_LISO_X", 0.0))
        linea = np.nonzero(ok & (np.abs(P0[:, 0] - col_x) < 7.0) & (wfy > 560) & (wfy < 900))[0]
        print("fila  dentro  dist(cm)  peso  luz_mapa  luz_nueva   textura_piel (R G B)   textura_de_siempre")
        for i in linea[np.argsort(wfy[linea])]:
            print(f"{wfy[i]:5.0f}  {int(dentro[i])}  {(hondo[i] if dentro[i] else dist[i]) * 100:5.2f}  {peso[i]:.2f}  {w_luz[i]:.3f}  {L[i]:.3f}   "
                  f"{wrgb[i, 0] * 255:.0f} {wrgb[i, 1] * 255:.0f} {wrgb[i, 2] * 255:.0f}   {wrgb0[i, 0] * 255:.0f} {wrgb0[i, 1] * 255:.0f} {wrgb0[i, 2] * 255:.0f}")
    # --- lo que cambia, por vértice unido, en los ejes de Godot (x, z, -y)
    w_baja = np.zeros(nw)
    np.maximum.at(w_baja, inv, baja)
    w_mezcla = np.zeros(nw)
    np.maximum.at(w_mezcla, inv, det["mezcla"])
    P1, Nn = np.zeros((nw, 3)), np.zeros((nw, 3))
    P1[inv] = V1
    np.add.at(Nn, inv, N1)
    Nn = unit(Nn)
    sale = region | (w_baja > 0.01) | (w_mezcla > 0.01)
    godot = lambda A: np.stack([A[:, 0], A[:, 2], -A[:, 1]], 1)  # noqa: E731
    g0, g1, gn = godot(P0[sale]), godot(P1[sale]), godot(Nn[sale])
    # (dos vértices distintos casi en el mismo lugar se confundirían al buscarlos en el juego: se avisa)
    cerca = np.unique(np.round(g0 * 2).astype(np.int64), axis=0)
    out = {"version": 1, "cuantos": int(sale.sum()), "caja": [float(g0[:, 1].min()) - 1.0, float(g0[:, 1].max()) + 1.0],
           "movidos": int((w_baja[sale] > 0.01).sum()), "pos0": b64(g0), "pos": b64(g1), "nor": b64(gn), "luz": b64(L[sale]), "peso": b64(peso[sale])}
    SALIDA.write_text(json.dumps(out), encoding="utf-8")
    print(f"escrito {SALIDA.name}: {out['cuantos']} vértices ({out['movidos']} se mueven; lo que más, {w_baja.max():.2f} px = "
          f"{w_baja.max() / escala * 1000:.2f} mm); celdas de medio px distintas: {len(cerca)}; {SALIDA.stat().st_size / 1024:.0f} KB")
    print("listo")


main()
