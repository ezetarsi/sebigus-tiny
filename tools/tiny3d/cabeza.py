"""Cabeza de Tiny con volúmenes (SDF), medida en las cinco vistas de la ficha. Se corre dentro de Blender.

Vista desde arriba, la cara de la ficha es en punta: la frente y las cejas se van enseguida hacia atrás (de
perfil, la punta de afuera de la ceja queda 120 px detrás de la frente) y los cachetes son llenos y van
adelante (lo más ancho de la cara está ~70 px delante de la oreja). Cada corte horizontal es:
- adelante, una curva de Bézier entre lo más ancho (a, yc) y el frente F0, más o menos en punta según el largo
  de sus tangentes (k1, k2). El ancho a sale de la vista de frente; yc, F0, k1 y k2 se ajustan para que el
  corte dé los contornos de la cara en las dos vistas de 3/4 (giradas -32° y +20°) y la piel vista de perfil
  (cejas, rabillo, cachetes, comisura, mentón);
- atrás, media elipse hasta la nuca (la tapa el pelo); abajo, la mandíbula, que se mete en el cuello;
- nariz, labios y mentón: lo que el perfil de la ficha sobresale del corte, con el ancho de cada rasgo;
- orejas (se ven de frente, en los 3/4 y de perfil);
- ojos: la piel cubre el globo (párpados) y se abre con la forma de la ficha; adentro va el globo.
"""
import math

import numpy as np

import sdf

HB = 1384
VOX = 2.0
TOP_ROW = 78                    # fila del tope del cráneo
CHIN_ROW = 490                  # fila de abajo del mentón (de perfil, la piel de abajo del mentón va por la 489)

# Medio ancho de la cara de frente, sin las orejas, por fila: arriba de los ojos lo tapa el pelo (el cráneo sigue
# el ancho de las sienes); de la nariz para abajo, el borde de la piel contra el pelo en la ficha (los dos lados
# dan lo mismo, ±1 px). La mandíbula llega al cuello (±63) en la fila 470; de ahí para abajo el contorno de
# frente es el cuello y la parte de abajo del mentón es una "U" (fila ≈ 490 - 0,0047 x²: en el medio 490, en
# ±40 la 482,5) que se cierra en el medio, en CHIN_ROW.
FRONT_HW = [(200, 147), (250, 149), (300, 149), (330, 146), (350, 143), (380, 137.5), (392, 133.5), (404, 129.5),
            (416, 122.5), (428, 114.0), (440, 103.0), (452, 89.0), (461, 76.0), (466, 69.0), (471, 63.5),
            (476, 54.6), (480, 46.1), (484, 35.7), (487, 25.3), (489, 14.6), (490, 8.0), (492, 4.0)]
# Contorno lejano de la cara en las vistas de 3/4 (px desde el eje de la cabeza en cada vista): 3/4 der
# (-32°: el cachete izquierdo de ella) y 3/4 izq (+20°: el derecho). Arriba de la fila 300 es pelo.
SIL_34 = [(300, 160, 160), (320, 160, 160), (350, 157, 157), (380, 154, 152), (400, 149, 145),
          (420, 142, 137), (440, 132, 125), (460, 119, 110), (475, 107, 100), (490, 92, 88)]
PSI = (58.0, 70.0)              # dirección de esos contornos (desde adelante hacia el costado)
# Dónde puede estar lo más ancho de cada corte (y, negativo = adelante del eje): en los cachetes, a lo sumo 32 px
# adelante. Los 3/4 de la ficha pedían lo más ancho 60 px adelante (a la altura de los pómulos) y de ahí hasta la
# oreja el costado quedaba en pared, con un pliegue delante de la oreja: girada a ~50° (una vista que la ficha no
# tiene) la cara se veía deforme. Así el cachete da la vuelta de a poco hasta la oreja, como una cabeza redonda.
YC_MIN = [(200, -130.0), (284, -130.0), (296, -32.0), (430, -32.0), (448, -130.0)]
# Lo más en punta que puede ser cada corte (largo mínimo de las tangentes k1, k2): de las cejas a los ojos la
# cara es en punta (de perfil la ceja va de 158 a 60 px delante del eje y se ve el ojo entero, hasta el
# rabillo); arriba de las cejas (lo tapa el pelo) y en los cachetes, redonda y llena.
K_MIN = [(200, 0.2, 0.4), (212, 0.1, 0.2), (322, 0.18, 0.2), (350, 0.3, 0.45), (385, 0.3, 0.45), (398, 0.3, 0.15),
         (432, 0.3, 0.15), (450, 0.3, 0.45), (492, 0.3, 0.45)]
# (en la boca, 398-432, el frente puede ser más en punta: el medio lo cubren los labios y así las comisuras
# quedan atrás aunque la base siga a la altura de la de la nariz, sin escalón debajo de la nariz)
# Piel vista de perfil (y en los 3/4): (x de la vista de frente, fila, profundidad hacia adelante del eje).
# Cejas (punta de adentro, lo más alto y punta de afuera, medidas de perfil), rabillo de afuera, cachetes,
# comisura, mandíbula, mentón.
SIDE_PTS = [(40, 230, 158), (88, 222, 110), (125, 238, 60), (121, 300, 88), (76, 345, 133), (95, 370, 132),
            (57, 412, 140), (70, 445, 125), (35, 462, 155)]
# Rasgos del perfil: ancho (sigma, px) y forma (exponente) de lo que sobresale, por fila
# (labios, filas 405-442: borde de costado más definido, exponente 3,5; con 2,7 desde abajo eran una almohadilla
# ancha sin forma)
FEAT = [(300, 9, 2.0), (330, 10, 2.0), (350, 12, 2.0), (362, 14, 2.2), (374, 12, 2.0), (386, 12, 2.0), (392, 14, 2.0),
        (398, 22, 2.3), (405, 34, 3.5), (430, 37, 3.5), (442, 40, 2.6), (460, 40, 2.2), (492, 36, 2.2)]
BACK = [(150, 150), (200, 182), (300, 185), (350, 176), (380, 160), (400, 132), (415, 95), (430, 52),
        (445, 16), (460, -18), (475, -50), (492, -84)]   # atrás de cada corte: nuca y después la mandíbula
# Perfil de la piel (px hacia adelante del eje): el borde contra el fondo en los dos perfiles de la ficha,
# promediados (el izquierdo con el eje de su cabeza, 13 px más adelante que el del cuerpo), fila por fila. Se
# saltean lo que no es piel: el mechón que cae delante de la frente (por eso la frente sale del corte, filas
# 205-235), las pestañas (filas 272-292, se interpola), las rayitas rojas de medida pegadas al perfil (debajo de
# la nariz, fila 388, y del mentón, 490) y los brillos blancos de la punta de la nariz y de los labios.
PROFILE_SKIN = [(205, 191.5), (220, 190.0), (235, 188.0), (253, 187.0), (259, 185.1), (265, 183.5), (271, 181.6),
                (280, 179.7), (288, 178.0), (295, 176.8), (301, 175.3), (307, 174.4), (313, 174.3), (319, 174.4),
                (325, 175.1), (328, 176.4), (331, 178.0), (334, 180.0), (337, 182.4), (340, 185.0), (343, 188.2),
                (346, 192.2), (349, 197.2), (352, 202.5), (355, 206.6), (358, 208.6), (361, 208.5), (364, 208.5),
                (367, 208.4), (370, 206.9), (373, 204.8), (376, 202.1), (379, 199.0), (382, 195.2), (385, 191.1),
                (388, 189.6), (391, 188.8), (394, 189.0), (397, 189.8), (400, 191.0), (403, 191.7), (406, 192.2),
                (409, 192.0), (412, 190.0), (415, 187.4), (418, 182.9), (421, 181.8), (424, 183.6), (427, 183.4),
                (430, 183.2), (433, 182.7), (436, 180.5), (439, 176.0), (442, 172.0), (445, 169.7), (448, 168.2),
                (451, 167.5), (454, 167.0), (457, 166.6), (460, 166.1), (463, 165.6), (466, 164.9), (469, 164.0),
                (472, 163.0), (475, 161.6), (478, 159.6), (481, 157.1), (483, 154.8), (485, 152.2),
                (486.5, 149.8), (487.5, 147.0), (488.5, 142.5), (489.5, 135.0)]
# (abajo, la punta del mentón se redondea hacia la piel de abajo, que va casi horizontal por la fila 489)
# Nariz: el puente, la punta y la columela son el relieve del perfil (angosto: FEAT); las aletas y los
# orificios, piezas aparte, medidas de frente y de perfil (x de la vista de frente, adelante del eje, fila):
ALA = ((15.0, 171.0, 375.0), (8.0, 9.0, 8.0))                    # aletas: centro (x, adelante, fila), medios ejes
NOSTRIL = ((13.0, 180.0, 384.0), (4.0, 6.0, 2.6))                 # orificios (abajo de las aletas)
# Cara de base detrás de la nariz y de la boca (el frente del corte sin la nariz ni los labios, que van encima
# como relieve), de la raíz de la nariz al labio de abajo (NOSE_ROWS). El corte se ajusta con este frente (así
# cachetes, ojos y comisuras quedan donde dicen la ficha y sus vistas: las comisuras, en x 57, a 140 px adelante
# del eje de perfil y en el 3/4). Si la base de la boca quedara más atrás que la de la nariz, se ve un escalón
# de lado a lado debajo de la nariz (los cachetes en terrazas).
NOSE_BASE = [(312, -168.0), (330, -169.0), (350, -170.0), (365, -170.0), (378, -168.0), (388, -169.0),
             (398, -169.0), (410, -167.5), (422, -166.0), (434, -164.0), (446, -162.0)]
NOSE_ROWS = (318.0, 332.0, 428.0, 448.0)        # entra entre las dos primeras filas y sale entre las dos últimas
# (más inclinada y más afuera: de frente asoma hasta ±170 como en la ficha; de perfil mide 40 px, de 15 a 55 detrás
# del eje)
EAR = {"row": 343.0, "y": 35.0, "half": (7.5, 24.0, 42.0), "tilt": 34.0, "out": 12.0}
CONCHA = {"at": (0.95, -5.0, 0.0), "half": (1.0, 13.0, 22.0)}  # hueco: (afuera x tx, atrás, arriba), medios ejes;
#                                                                 llega al borde de adelante: la oreja es una "C"
EYE_R, LID = 54.0, 3.5         # radio del globo y espesor del párpado en el borde
# De perfil, el globo llega a 130 px delante del eje y la córnea sale 5 más: 135 (perfil derecho 132,5, izquierdo
# 137,5 con el eje de su cabeza; el rabillo, ~85). Con el globo más atrás y una córnea de 10, la córnea quedaba
# 14 px delante de los párpados ("ojos salidos") y debajo del ojo había un escalón de 15-18 px hasta el cachete.
CORNEA = -130.0
#                                (perfil derecho 132,5, izquierdo 137,5 con el eje de su cabeza; el rabillo, ~85)
BULGE = (5.0, 26.0)           # córnea: cuánto sale delante del globo y su radio (centrada en el iris); de
#                                perfil el iris se ve ancho, como en la ficha
# Atrás de cada corte: superelipse con este exponente (2 = redonda, el cráneo; menos = se angosta hacia atrás).
# En la mandíbula se angosta: de frente el ancho es el de la ficha, pero detrás de lo más ancho la ficha se va
# cerrando hacia el cuello (en el 3/4, a 30 px detrás del eje mide ±95); con la parte de atrás cuadrada (2,6-3,4)
# el ángulo de la mandíbula sobresalía detrás de la oreja ("mucha mandíbula")
BACK_N = [(370, 2.0), (382, 1.5), (420, 1.5), (440, 1.8), (492, 1.8)]   # (ajustado contra el 3/4 der, ±5 px)
# Cuello (fila, medio ancho, frente, atrás; el cuerpo le suma 3 px): de frente mide ±64 como en la ficha; de perfil
# la ficha tiene pelo delante del cuello (filas 480-560) y su contorno no es el cuello: va más adentro (frente a 84
# px delante del eje; antes se tomaba el borde del pelo, 98). Atrás llega a 73: en el 3/4 der el borde del cuello
# baja de debajo de la oreja (-70 en la ficha; con la nuca a 43 quedaba en -57 y se veía la esquina de la mandíbula)
NECK = (520.0, 61.0, -81.0, 70.0)
LID_W = 20.0                   # px alrededor de la abertura donde la piel se apoya en el globo (y llega de a poco)


def fz(r):
    return HB - np.asarray(r, np.float64)


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, np.float64) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def nose_window(rows):
    a, b, c, d = NOSE_ROWS
    return smoothstep(a, b, rows) * (1 - smoothstep(c, d, rows))


def _interp_tab(tab, rows, col=1):
    r = np.array([t[0] for t in tab], np.float64)
    v = np.array([t[col] for t in tab], np.float64)
    return np.interp(rows, r, v)


# --- Cortes --------------------------------------------------------------------------------------
# La mitad de adelante de cada corte es una curva de Bézier desde (a, yc) (lo más ancho, con la tangente
# hacia adelante) hasta (0, F0) (el frente, con la tangente de costado); k1 y k2 son el largo de esas
# tangentes: con k chicos la cara es en punta, con k grandes es redonda. Sin esquinas (una superelipse en
# punta tiene aristas en el medio y en lo más ancho). Atrás, media elipse hasta B.

def _bez(a, yc, F0, k1, k2, t):
    """Puntos (x, y) de la mitad de adelante en los t dados (vale con broadcasting)."""
    D = yc - F0
    x = a * ((1 - t) ** 2 * (1 + 2 * t) + 3 * k2 * (1 - t) * t * t)
    y = yc - D * (t * t * (3 - 2 * t) + 3 * k1 * (1 - t) ** 2 * t)
    return x, y


def _y_at(xs, ys, x0):
    """y de la curva en x0 (xs decrece en el último eje)."""
    i = np.clip(np.argmax(xs < x0, -1), 1, xs.shape[-1] - 1)[..., None]
    xa, xb = np.take_along_axis(xs, i - 1, -1)[..., 0], np.take_along_axis(xs, i, -1)[..., 0]
    ya, yb = np.take_along_axis(ys, i - 1, -1)[..., 0], np.take_along_axis(ys, i, -1)[..., 0]
    f = np.clip((xa - x0) / np.maximum(xa - xb, 1e-6), 0, 1)
    return ya + f * (yb - ya)


def fit_sections(m):
    """Por fila de control (cada 10): a, F0, yc, k1, k2. Ver el comentario del módulo."""
    yf = m["y_front"]
    rows = np.arange(200, 493, 10, dtype=np.float64)
    t = np.linspace(0, 1, 40, dtype=np.float32)
    out = []
    for r in rows:
        a = float(_interp_tab(FRONT_HW, r))
        prof = float(yf[int(r)])
        wn = nose_window(r)
        k1m, k2m = float(_interp_tab(K_MIN, r, 1)), float(_interp_tab(K_MIN, r, 2))
        F0g, ycg, k1g, k2g = np.meshgrid(np.arange(prof - 4, prof + 66, 3.0, dtype=np.float32),
                                         np.arange(-130.0, 21.0, 3.0, dtype=np.float32),
                                         np.linspace(k1m, 1.0, 13, dtype=np.float32),
                                         np.linspace(k2m, 1.0, 12, dtype=np.float32), indexing="ij")
        xs, ys = _bez(a, ycg[..., None], F0g[..., None], k1g[..., None], k2g[..., None], t)
        ok = (ycg > F0g + 12) & (ycg >= float(_interp_tab(YC_MIN, r)))
        # el frente del corte, cerca del perfil (lo que sobresale son rasgos: mejor pocos y chicos)
        err = (0.15 if r < 290 else 0.025) * (F0g - prof) ** 2 * (1 - wn)
        err = err + 2.0 * wn * (F0g - float(_interp_tab(NOSE_BASE, r))) ** 2   # detrás de la nariz: su base
        if 300 <= r <= 465:             # más abajo, en los 3/4 el contorno ya es el cuello
            for psi, k in zip(PSI, (1, 2)):
                u = float(_interp_tab(SIL_34, r, k))
                p = math.radians(psi)
                h = np.max(xs * math.sin(p) - ys * math.cos(p), -1)
                err = err + (h - u) ** 2
        for lx, lr, ld in SIDE_PTS:
            wgt = math.exp(-((lr - r) / (22.0 if lr < 260 else 14.0)) ** 2)
            if wgt > 0.05:
                err = err + 0.6 * wgt * (_y_at(xs, ys, lx) + ld) ** 2
        err = np.where(ok, err, np.inf)
        i = np.unravel_index(np.argmin(err), err.shape)
        out.append((r, a, F0g[i], ycg[i], k1g[i], k2g[i], math.sqrt(float(err[i]))))
    S = np.array(out, np.float64)
    for r, a, F0, yc, k1, k2, e in S[::2]:
        print(f"cabeza: fila {r:.0f}  ancho {a:.0f}  frente {F0:.0f} (perfil {yf[int(r)]:.0f})  "
              f"lo más ancho en y {yc:.0f}  k1 {k1:.2f} k2 {k2:.2f}  error {e:.1f}")
    return S


def _smooth(rows, v, sig):
    w = np.exp(-((rows[:, None] - rows[None, :]) / sig) ** 2)
    return (w @ v) / w.sum(1)


def section_table(m, S):
    """Parámetros de cada corte, fila por fila (cada 2), del tope del cráneo al mentón: los de las filas de
    control promediados con una gaussiana de 20 filas (cambian suave, sin quiebres)."""
    rows = np.arange(TOP_ROW, CHIN_ROW + 1, 2, dtype=np.float64)
    r0 = S[0, 0]
    rr = np.clip(rows, r0, S[-1, 0])
    wgt = np.exp(-((rr[:, None] - S[:, 0][None, :]) / 20.0) ** 2)
    wgt /= wgt.sum(1, keepdims=True)
    F0, yc, k1, k2 = (wgt @ S[:, c] for c in (2, 3, 4, 5))
    aw = _interp_tab(FRONT_HW, rows)
    wb = smoothstep(440, 460, rows)            # abajo la "U" del mentón se cierra rápido: casi sin suavizar
    a = _smooth(rows, aw, 12.0) * (1 - wb) + _smooth(rows, aw, 2.5) * wb
    B = _smooth(rows, _interp_tab(BACK, rows), 12.0)
    # arriba de la frente: cúpula (el corte de la fila 200 se achica hacia el tope y se redondea, con el
    # centro entre la frente y la nuca: la coronilla no queda adelante)
    t = np.clip((r0 - rows) / (r0 - TOP_ROW), 0, 1)
    k = np.maximum(np.sqrt(np.maximum(1 - t ** 2.2, 0.0)), 0.05)
    top = rows < r0
    B0 = float(_interp_tab(BACK, r0))
    ym = (F0 + B0) / 2
    a = np.where(top, a * k, a)
    F0 = np.where(top, ym + (F0 - ym) * k, F0)
    yc = np.where(top, ym + (yc - ym) * k, yc)
    B = np.where(top, ym + (B0 - ym) * k, B)
    round_ = smoothstep(0, 1, t)
    k1 = np.where(top, k1 + (0.55 - k1) * round_, k1)
    k2 = np.where(top, k2 + (0.55 - k2) * round_, k2)
    B = np.maximum(B, yc + 14.0)
    wn = nose_window(rows)
    F0 = F0 * (1 - wn) + _interp_tab(NOSE_BASE, rows) * wn
    return {"rows": rows, "a": a, "F0": F0, "yc": yc, "k1": k1, "k2": k2, "B": B}


def section_curve(T, j, n=72):
    """Contorno (media cabeza, x >= 0) del corte j en polares alrededor de (0, yc): ángulos y radios."""
    a, yc, F0, k1, k2, B = (float(T[k][j]) for k in ("a", "yc", "F0", "k1", "k2", "B"))
    t = np.linspace(0, 1, n)
    xf, yf = _bez(a, yc, F0, k1, k2, t)                       # adelante: de lo más ancho al frente
    th = np.linspace(0, math.pi / 2, n)
    e = 2.0 / float(_interp_tab(BACK_N, T["rows"][j]))
    xb, yb = a * np.cos(th) ** e, yc + (B - yc) * np.sin(th) ** e   # atrás: media (super)elipse
    x = np.concatenate([xf[::-1], xb[1:]])
    y = np.concatenate([yf[::-1], yb[1:]])
    phi = np.arctan2(y - yc, x)
    rho = np.hypot(x, y - yc)
    phi[0], phi[-1] = -math.pi / 2, math.pi / 2
    return phi, rho


def section_field(T, g, xc):
    """Distancia a la cabeza armada por cortes (radial desde (xc, yc) en cada corte, aprox.)."""
    sl, (X, Y, Z) = g.all()
    F = np.full(tuple(g.n), 1e4, np.float32)
    rows = T["rows"]
    Xs = np.abs(X[:, :, 0] - xc).astype(np.float32)     # (nx, 1)
    for kz in range(int(g.n[2])):
        row = HB - float(Z[0, 0, kz])
        j = int(np.clip(round((row - rows[0]) / 2.0), 0, len(rows) - 1))   # afuera: el último corte (lo cierra la tapa)
        phi, rho = section_curve(T, j)
        dy = (Y[0, :, 0] - T["yc"][j]).astype(np.float32)[None, :]   # (1, ny)
        ph = np.arctan2(dy, Xs)
        F[:, :, kz] = np.hypot(Xs, dy) - np.interp(ph, phi, rho).astype(np.float32)
    zr = fz(rows)
    cap = np.maximum(zr.min() - Z, Z - zr.max()).astype(np.float32)
    return sdf.smax(F, cap, 8.0).astype(np.float32)


def feature_disp(m, T, X, Y, Z, xc):
    """Nariz, labios y mentón: lo que el perfil sobresale del corte (con el ancho de cada rasgo)."""
    rows = T["rows"]
    yf = np.interp(rows, np.arange(len(m["y_front"])), m["y_front"])
    R = np.clip(T["F0"] - yf, 0, None)
    R = R * smoothstep(290, 302, rows)
    zr = fz(rows)[::-1]

    def at(v):
        return np.interp(Z, zr, np.asarray(v)[::-1]).astype(np.float32)
    sig = at(_interp_tab(FEAT, rows))
    p = at(_interp_tab(FEAT, rows, 2))
    g = np.exp(-(np.abs(X - xc) / sig) ** p)
    yc = at(T["yc"])
    wf = smoothstep(0, 1, (yc - Y) / 40.0).astype(np.float32)   # solo la parte de adelante
    return (at(R) * g * wf).astype(np.float32)


def ear_center(T, side, xc):
    zr = fz(T["rows"])[::-1]
    r, y0 = EAR["row"], EAR["y"]
    a = float(np.interp(fz(r), zr, T["a"][::-1]))
    yc = float(np.interp(fz(r), zr, T["yc"][::-1]))
    B = float(np.interp(fz(r), zr, T["B"][::-1]))
    root = a * math.sqrt(max(1 - ((y0 - yc) / (B - yc)) ** 2, 0.0))   # ancho de la cabeza donde va la oreja
    return np.array([xc + side * (root + EAR["half"][0] + EAR["out"]), y0, float(fz(r))])


def ear_frame(side):
    """Ejes de la oreja: afuera (un poco adelante), atrás (en su plano) y arriba (un poco hacia atrás)."""
    beta = math.radians(EAR["tilt"])
    nrm = np.array([side * math.cos(beta), -math.sin(beta), 0.0])    # mira afuera y un poco adelante
    hor = np.array([side * math.sin(beta), math.cos(beta), 0.0])
    tilt = math.radians(10.0)                                          # arriba, un poco hacia atrás
    up = np.array([0.0, math.sin(tilt), math.cos(tilt)])
    hor = hor - up * (hor @ up)
    hor /= np.linalg.norm(hor)
    return nrm, hor, up


def ear_field(c, X, Y, Z, side):
    """Oreja: un óvalo chato inclinado (el borde de atrás sale más), con la concha honda adentro."""
    tx, ty, tz = EAR["half"]
    nrm, hor, up = ear_frame(side)

    def local(px, py, pz, cc):
        dx, dy, dz = X - cc[0], Y - cc[1], Z - cc[2]
        return (dx * px[0] + dy * px[1] + dz * px[2], dx * py[0] + dy * py[1] + dz * py[2],
                dx * pz[0] + dy * pz[1] + dz * pz[2])
    u, v, w = local(nrm, hor, up, c)
    e = sdf.ellipsoid(u, v, w, (0, 0, 0), (tx, ty, tz))
    a = CONCHA["at"]
    cu, cv, cw = local(nrm, hor, up, c + nrm * (tx * a[0]) + hor * a[1] + up * a[2])
    bowl = sdf.ellipsoid(cu, cv, cw, (0, 0, 0), (tx * CONCHA["half"][0], CONCHA["half"][1], CONCHA["half"][2]))
    return sdf.smax(e, -bowl, 2.5).astype(np.float32)


# --- Ojos ------------------------------------------------------------------------------------------

def poly_sdf2(Px, Pz, poly):
    """Distancia con signo (negativa adentro) de los puntos (Px, Pz) al polígono cerrado."""
    P = np.stack([Px.ravel(), Pz.ravel()], 1)
    A = poly
    Bp = np.roll(poly, -1, 0)
    d = np.full(len(P), np.inf)
    inside = np.zeros(len(P), bool)
    for (ax, az), (bx, bz) in zip(A, Bp):
        ex, ez = bx - ax, bz - az
        l2 = ex * ex + ez * ez
        t = np.clip(((P[:, 0] - ax) * ex + (P[:, 1] - az) * ez) / max(l2, 1e-9), 0, 1)
        dx, dz = P[:, 0] - (ax + t * ex), P[:, 1] - (az + t * ez)
        d = np.minimum(d, np.sqrt(dx * dx + dz * dz))
        cross = ((az > P[:, 1]) != (bz > P[:, 1])) & (P[:, 0] < ax + (P[:, 1] - az) * ex / (ez + 1e-12))
        inside ^= cross
    return np.where(inside, -d, d).reshape(Px.shape)


def eye_ops(g, eyes, polys):
    """Párpados y abertura de cada ojo, en la grilla: la piel cubre el globo (cáscara de radio R + LID), cerca
    de la abertura se apoya en él, y se abre donde el punto del globo que queda debajo (en la misma dirección
    desde el centro) cae, visto de frente, adentro de la abertura de la ficha. El borde del párpado queda
    perpendicular al globo, como uno de verdad: de costado se ve el ojo hasta el rabillo."""
    for (cx, cy, cz, R), poly in zip(eyes, polys):
        lo = (cx - R - 30, cy - R - 40, cz - R - 30)
        hi = (cx + R + 30, cy + R + 10, cz + R + 30)
        sl, (X, Y, Z) = g.box(lo, hi)
        F = g.F[sl]
        dx, dy, dz = np.broadcast_arrays(X - cx, Y - cy, Z - cz)
        d = np.sqrt(dx * dx + dy * dy + dz * dz).astype(np.float32)
        shell = d - np.float32(R + LID)
        F = sdf.smin(F, shell, 8.0)
        k = R / np.maximum(d, 1e-3)
        qx, qy, qz = cx + dx * k, cy + dy * k, cz + dz * k        # el punto del globo en esa dirección
        # pegado al globo, la abertura se mide en esa dirección (el borde del párpado, perpendicular al globo);
        # más afuera, de frente (si no, el cono que sale del centro se comería el párpado de arriba y las cejas)
        t = smoothstep(R + 2, R + 14, d).astype(np.float32)
        px_, pz_ = qx + (X - qx) * t, qz + (Z - qz) * t
        pd = poly_sdf2(px_, pz_, poly).astype(np.float32)
        front = smoothstep(cy + 6, cy - 6, qy).astype(np.float32)   # solo la mitad de adelante del globo
        near = (1 - smoothstep(R + 30, R + 48, d)).astype(np.float32)  # el puente y las cejas, intactos
        # del lado de la nariz la franja es más angosta (si no, hunde la piel entre el ojo y el puente) y abajo
        # más ancha: el párpado de abajo baja de a poco al cachete (si no, de perfil se ve un pliegue bajo el ojo)
        lw = (LID_W * (0.6 + 0.4 * smoothstep(-10.0, 10.0, np.sign(cx) * (X - cx)))
              * (1 + 0.6 * smoothstep(cz + 5.0, cz - 20.0, Z))).astype(np.float32)
        w = (1 - smoothstep(0, 1, pd / lw)) * front * near
        F = F * (1 - w) + shell * w
        cut = np.maximum(np.maximum(pd, (qy - cy + 2.0).astype(np.float32)), d - np.float32(R + 6))
        F = sdf.smax(F, -cut, 1.6)
        g.F[sl] = F


def eye_centers(m, iris, polys):
    """Centro de cada globo. De perfil la ficha muestra el ojo entero, del iris (132 px delante del eje) al
    rabillo de afuera (~88): el rabillo cae casi en el borde del globo. Para eso el globo se corre hacia la
    nariz (el iris queda apenas girado hacia afuera; de frente no se nota) y la córnea queda a 132 px."""
    out = []
    for (cc, cr, _), poly in zip(iris, polys):
        ix = cc - m["eje"]
        side = 1.0 if ix > 0 else -1.0
        outer = float(np.max(side * (poly[:, 0] - ix)))          # del iris al rabillo de afuera
        s = max(0.985 * EYE_R - outer, 0.0)
        cx = ix - side * s
        cy = CORNEA + math.sqrt(EYE_R ** 2 - s * s)
        out.append((cx, cy, float(fz(cr)), EYE_R))
        print(f"ojo: centro x {cx:.1f} (iris {ix:.1f}), y {cy:.1f}, radio {EYE_R:.0f}")
    return out


def front_facing(g):
    """Para cada (x, fila) de la vista de frente: cuánto mira hacia adelante la piel que se ve ahí (1 = de
    frente, 0 = de costado). La textura de la cara usa la pintura de la ficha solo donde la piel mira
    adelante: de costado, la ficha trae su propia sombra y se vería como el borde de una máscara."""
    inside = g.F < 0
    has = inside.any(1)
    j = np.argmax(inside, 1)                                      # primer cubito adentro, desde adelante
    nx, ny, nz = (int(v) for v in g.n)
    I, K = np.meshgrid(np.arange(nx), np.arange(nz), indexing="ij")
    jm = np.clip(j, 1, ny - 2)
    gx = g.F[np.clip(I + 1, 0, nx - 1), jm, K] - g.F[np.clip(I - 1, 0, nx - 1), jm, K]
    gy = g.F[I, jm + 1, K] - g.F[I, jm - 1, K]
    gz = g.F[I, jm, np.clip(K + 1, 0, nz - 1)] - g.F[I, jm, np.clip(K - 1, 0, nz - 1)]
    facing = np.where(has, -gy / np.maximum(np.sqrt(gx * gx + gy * gy + gz * gz), 1e-6), 0.0)
    xs = g.lo[0] + np.arange(nx) * g.h
    rows = HB - (g.lo[2] + np.arange(nz) * g.h)
    return xs, rows[::-1], np.clip(facing[:, ::-1], 0, 1).T          # (fila creciente, x)


def front_depth(g):
    """Para cada (x, fila) de la vista de frente: la y de la piel que se ve ahí (la primera desde adelante)."""
    inside = g.F < 0
    has = inside.any(1)
    j = np.argmax(inside, 1)
    y = np.where(has, g.lo[1] + j * g.h, np.inf)
    xs = g.lo[0] + np.arange(int(g.n[0])) * g.h
    rows = HB - (g.lo[2] + np.arange(int(g.n[2])) * g.h)
    return xs, rows[::-1], y[:, ::-1].T                            # (fila creciente, x)


# --- Todo junto ------------------------------------------------------------------------------------

def skin_profile(m):
    """El perfil medido de la silueta, con el de la piel medido a mano entre la frente y la base de la nariz."""
    yf = np.array(m["y_front"], np.float64)
    rows = np.arange(len(yf), dtype=np.float64)
    hand = -_interp_tab(PROFILE_SKIN, rows)
    w = smoothstep(195, 205, rows) * (1 - smoothstep(489.5, 491.5, rows))
    return yf * (1 - w) + hand * w


def ala_field(X, Y, Z, xc):
    """Aletas de la nariz (el puente, la punta y la columela son el relieve del perfil, ver feature_disp)."""
    (ax_, af, ar), arad = ALA
    d = np.full(np.broadcast_shapes(X.shape, Y.shape, Z.shape), 1e4, np.float32)
    for side in (-1, 1):
        d = np.minimum(d, sdf.ellipsoid(X, Y, Z, (xc + side * ax_, -af, float(fz(ar))), arad))
    return d.astype(np.float32)


def nostril_cut(F, X, Y, Z, xc):
    (nx, nf, nr), nrad = NOSTRIL
    for side in (-1, 1):
        F = sdf.smax(F, -sdf.ellipsoid(X, Y, Z, (xc + side * nx, -nf, float(fz(nr))), nrad), 1.5)
    return F


def build(m, iris, polys):
    """Malla de la cabeza (y los centros de los ojos). polys: abertura de cada ojo (x, z), cerrada."""
    import bpy
    m["y_front"] = skin_profile(m)
    S = fit_sections(m)
    T = section_table(m, S)
    xc = float(m["face_xc"])
    eyes = eye_centers(m, iris, polys)
    g = sdf.Grid((-212, -240, float(fz(520))), (212, 222, float(fz(TOP_ROW - 6))), VOX)
    print(f"cabeza: grilla {tuple(g.n)} = {np.prod(g.n) / 1e6:.1f} M cubitos")
    F = section_field(T, g, xc)
    sl, (X, Y, Z) = g.all()
    F = F - feature_disp(m, T, X, Y, Z, xc)
    g.F = F.astype(np.float32)
    del F
    nsl, (X, Y, Z) = g.box((xc - 45, -240, float(fz(398))), (xc + 45, -120, float(fz(292))))
    g.F[nsl] = nostril_cut(sdf.smin(g.F[nsl], ala_field(X, Y, Z, xc), 8.0), X, Y, Z, xc)
    for side in (-1, 1):
        c = ear_center(T, side, xc)
        m.setdefault("ears", []).append((c, side))
        sl, (X, Y, Z) = g.box(c - 64, c + 64)
        g.F[sl] = sdf.smin(g.F[sl], ear_field(c, X, Y, Z, side), 7.0)
    eye_ops(g, eyes, polys)
    V, Q = sdf.surface_nets(g.F, g.lo, g.h)
    V = sdf.snap(g, V, 3)
    me = bpy.data.meshes.new("cabeza")
    me.from_pydata(V.tolist(), [], Q.tolist())
    me.validate()
    obj = bpy.data.objects.new("cabeza", me)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.shade_smooth()
    # la grilla da muchos más vértices de los que hacen falta: se simplifica, pero menos en la cara (ojos, nariz,
    # boca y mentón): con triángulos grandes ahí, la sombra de los vértices se estira en manchas. En el
    # simplificador de Blender el peso dice cuánto se puede simplificar cada vértice: 1 libre, menos cuesta más, y
    # con 0 NUNCA (si solo la cara tuviera peso, la cara sola se aplastaría en unos pocos triángulos gigantes).
    ax = np.abs(V[:, 0] - xc)
    rows = 1384.0 - V[:, 2]
    fwd = -V[:, 1]
    d_eyes = ((1 - smoothstep(110, 135, ax)) * smoothstep(262, 282, rows) * (1 - smoothstep(335, 355, rows))
              * smoothstep(40, 70, fwd))
    d_mid = ((1 - smoothstep(55, 80, ax)) * smoothstep(320, 340, rows) * (1 - smoothstep(485, 505, rows))
             * smoothstep(90, 120, fwd))
    w = np.round((1.0 - 0.75 * np.maximum(d_eyes, d_mid)) * 20) / 20
    vg = obj.vertex_groups.new(name="detalle")
    for val in np.unique(w):
        vg.add(np.nonzero(w == val)[0].tolist(), float(val), "REPLACE")
    dec = obj.modifiers.new("menos", "DECIMATE")
    dec.ratio = 0.22
    dec.vertex_group = "detalle"
    dec.vertex_group_factor = 3.0
    dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    obj.modifiers.remove(dec)
    obj.data = me2
    for vg_ in list(obj.vertex_groups):  # si la malla nueva trae el grupo, afuera con sus pesos (no es un hueso)
        obj.vertex_groups.remove(vg_)
    bpy.data.meshes.remove(me)
    obj.data.name = "cabeza"
    obj.data.shade_smooth()
    m["neck_ring"] = NECK
    m["facing"] = front_facing(g)
    m["front_y"] = front_depth(g)
    m["head_sections"] = T
    print(f"cabeza: {len(V)} vértices de la grilla, {len(obj.data.vertices)} después de simplificar")
    return obj, eyes, g
