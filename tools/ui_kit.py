"""Las piezas de la interfaz con el estilo de los botones del home de Diseño (RECURSOS WEB/PAGINA INICIO.jpg): fichas
"de gelatina" (cáscara de vidrio clara, cuerpo pastel, banda de brillo arriba y sombra suave), botones redondos (aro
blanco, cuerpo con una luz arriba a la derecha) con el ícono blanco liso y su sombra, y los dibujitos "de caramelo"
(estrella, corazón, monedita, corona, cartas, piezas de rompecabezas). Todo se dibuja acá, con PIL, a 4 veces el
tamaño y se achica: no sale de recortar el diseño (los recortes de assets/home/panel_*.png y boton_*.png tenían
manchas donde estaba el ícono). Los colores y las medidas están tomados del diseño.

    python tools/ui_kit.py            # escribe assets/ui/
    python tools/ui_kit.py --hoja x.jpg  # además, una hoja para mirarlas

El juego las usa desde scripts/ui/ui.gd (UI.ficha, UI.pieza) y scripts/ui/icon_button.gd.
"""
import colorsys
import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "ui"
SS = 4
BLANCO = (255, 255, 255)
SOMBRA = (96, 62, 150)   # el violeta de las sombras del home

# Pasteles del home: el cuerpo de cada ficha (medidos en las cuatro miniaturas; amarillo y verde, a ojo en la misma
# gama) y el borde de cada botón redondo (medidos en la casita y el engranaje).
FICHAS = {"rosa": "f8a0dc", "turquesa": "9aedf5", "violeta": "c8a4fc", "lila": "e6b0fc", "amarillo": "ffe08a",
          "verde": "a6efc0", "blanco": "f6eeff", "coral": "ffc2b4"}
REDONDOS = {"rosa": "ef93de", "turquesa": "62d5e2", "violeta": "be8dea", "lila": "da9cf6", "amarillo": "fbc64d",
            "verde": "6fd795", "coral": "ff9f8e", "blanco": "f4ecff"}


def hexc(s):
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def tone(c, dv=0.0, ds=0.0):
    """El mismo color más claro u oscuro (dv) y más o menos vivo (ds)."""
    h, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in c))
    s = min(1.0, max(0.0, s * (1 + ds)))
    v = min(1.0, max(0.0, v * (1 + dv)))
    return tuple(round(x * 255) for x in colorsys.hsv_to_rgb(h, s, v))


def S(v):
    return round(v * SS)


def lienzo(w, h):
    return Image.new("RGBA", (S(w), S(h)), (0, 0, 0, 0))


def mascara(w, h):
    return Image.new("L", (S(w), S(h)), 0)


def solid(color, mask, opacity=1.0):
    a = mask if opacity >= 1.0 else mask.point(lambda v: round(v * opacity))
    im = Image.new("RGBA", mask.size, tuple(color) + (0,))
    im.putalpha(a)
    return im


def over(base, layer):
    return Image.alpha_composite(base, layer)


def vgrad(size, top, bottom, y0=0.0, y1=1.0):
    """Degradé vertical de `top` (en y0) a `bottom` (en y1), en partes del alto."""
    w, h = size
    a, b = round(h * y0), max(round(h * y0) + 1, round(h * y1))
    m = Image.new("L", (1, h), 0)
    m.paste(Image.linear_gradient("L").resize((1, b - a)), (0, a))
    if b < h:
        m.paste(255, (0, b, 1, h))
    m = m.resize((w, h))
    return Image.composite(Image.new("RGB", size, bottom), Image.new("RGB", size, top), m)


def con_alfa(rgb, mask):
    im = rgb.convert("RGBA")
    im.putalpha(mask)
    return im


def blur(mask, r):
    return mask.filter(ImageFilter.GaussianBlur(S(r))) if r > 0 else mask


def corrida(mask, dx, dy):
    """La máscara corrida (lo que entra por el otro lado se borra)."""
    out = Image.new("L", mask.size, 0)
    out.paste(mask, (S(dx), S(dy)))
    return out


def sombra_de(mask, dx, dy, b):
    return blur(corrida(mask, dx, dy), b)


def interior(mask, dx, dy, b):
    """Sombra (o luz) por dentro del borde: lo de adentro que queda cerca del borde del lado contrario a (dx, dy)."""
    inv = ImageChops.invert(mask)
    moved = Image.new("L", mask.size, 255)
    moved.paste(inv, (S(dx), S(dy)))
    return ImageChops.multiply(blur(moved, b), mask)


def achicada(mask, e):
    """La forma `e` px más chica (bordes redondeados)."""
    if e <= 0:
        return mask
    cut = 255 - round(255 * 0.12)
    m = blur(mask, e * 0.55).point(lambda v: 255 if v > cut else 0)
    return blur(m, 0.35)


def agrandada(mask, e):
    if e <= 0:
        return mask
    cut = round(255 * 0.12)
    m = blur(mask, e * 0.55).point(lambda v: 255 if v > cut else 0)
    return blur(m, 0.35)


def redondeada(mask, r):
    """Las puntas y los rincones de una forma, redondeados."""
    m = blur(mask, r).point(lambda v: 255 if v > 127 else 0)
    return blur(m, 0.35)


def achicar(im, w, h):
    return im.resize((w, h), Image.LANCZOS)


def guardar(im, nombre):
    OUT.mkdir(parents=True, exist_ok=True)
    im.save(OUT / nombre, optimize=True)
    return im


# ------------------------------------------------------------------------------------------------- fichas (9 partes)
# (UI.ficha estira cada una como 9 partes: la esquina que no se estira mide aire + radio + un poco. Ver FICHA_AIRE,
# FICHA_ESQUINA, FICHITA_AIRE y FICHITA_ESQUINA en scripts/ui/ui.gd: si cambian acá, cambian allá.)
FICHA = {"lado": 340, "aire": 34, "radio": 90, "cascara": 10, "brillo": 24}
FICHITA = {"lado": 190, "aire": 20, "radio": 46, "cascara": 6, "brillo": 13}   # para botones de menos de 200 px


def ficha(color, medidas=FICHA):
    """Una ficha de gelatina cuadrada, para estirar como 9 partes (las esquinas no se deforman)."""
    W, pad, R, t, brillo = (medidas[k] for k in ("lado", "aire", "radio", "cascara", "brillo"))
    k = R / 90.0   # (los detalles, a la escala de la ficha)
    C = hexc(color)
    out = lienzo(W, W)
    size = out.size
    afuera = mascara(W, W)
    ImageDraw.Draw(afuera).rounded_rectangle([S(pad), S(pad), S(W - pad) - 1, S(W - pad) - 1], S(R), fill=255)
    adentro = mascara(W, W)
    ImageDraw.Draw(adentro).rounded_rectangle([S(pad + t), S(pad + t), S(W - pad - t) - 1, S(W - pad - t) - 1],
                                              S(R - t), fill=255)
    out = over(out, solid(SOMBRA, sombra_de(afuera, 4 * k, 12 * k, 10 * k), 0.26))
    # la cáscara de vidrio: casi blanca arriba, un poco más del color abajo, con un hilo blanco en el borde
    out = over(out, con_alfa(vgrad(size, mix(C, BLANCO, 0.84), mix(C, BLANCO, 0.52)), afuera))
    hilo = ImageChops.subtract(afuera, achicada(afuera, max(1.4, 2.2 * k)))
    out = over(out, solid(BLANCO, ImageChops.multiply(hilo, vgrad(size, (255,) * 3, (70,) * 3).convert("L")), 0.9))
    # el cuerpo
    cuerpo = blur(adentro, 0.9)
    out = over(out, con_alfa(vgrad(size, mix(C, BLANCO, 0.05), tone(C, -0.02, 0.10)), cuerpo))
    # más oscuro junto al borde de abajo y de la derecha
    out = over(out, solid(tone(C, -0.14, 0.30), interior(adentro, -3 * k, -8 * k, 7.0 * k), 0.55))
    # la banda de brillo de arriba (sigue el borde y termina neta) y el destello de la esquina
    b0 = pad + t + 6 * k
    chico = mascara(W, W)
    ImageDraw.Draw(chico).rounded_rectangle([S(b0), S(b0), S(W - b0) - 1, S(W - b0) - 1], S(R - t - 6 * k), fill=255)
    banda = ImageChops.subtract(chico, corrida(chico, 0, brillo))
    fuerza = vgrad(size, (175,) * 3, (60,) * 3, b0 / W, (b0 + brillo) / W).convert("L")
    out = over(out, solid(BLANCO, blur(ImageChops.multiply(banda, fuerza), 0.6)))
    arco = mascara(W, W)
    r = R - t - 15 * k
    c = pad + R
    ImageDraw.Draw(arco).arc([S(c - r), S(c - r), S(c + r), S(c + r)], 196, 250, fill=255, width=S(max(3.5, 6 * k)))
    out = over(out, solid(BLANCO, blur(arco, max(0.6, k)), 0.9))
    return achicar(out, W, W)


# ------------------------------------------------------------------------------------------------- botones redondos
REDONDO = {"lado": 240, "radio": 96, "sale": 320}   # se dibuja con esas medidas y se guarda de 320 px (en el
# celular un botón de 200 px mide 280: con la imagen de 240 px quedaba blando)


def redondo(color):
    W, R = REDONDO["lado"], REDONDO["radio"]
    C = hexc(color)
    out = lienzo(W, W)
    size = out.size
    c = W / 2

    def disco(r):
        m = mascara(W, W)
        ImageDraw.Draw(m).ellipse([S(c - r), S(c - r), S(c + r) - 1, S(c + r) - 1], fill=255)
        return m

    aro, cuerpo = disco(R), disco(R - 7)
    out = over(out, solid(SOMBRA, sombra_de(aro, 2, 9, 9), 0.30))
    out = over(out, solid(BLANCO, aro))
    out = over(out, solid(C, cuerpo))
    # la luz: una mancha clara arriba y un poco a la derecha (en la casita y el engranaje del diseño)
    luz = mascara(W, W)
    rl = R * 0.50
    cx, cy = c + R * 0.20, c - R * 0.36
    ImageDraw.Draw(luz).ellipse([S(cx - rl), S(cy - rl), S(cx + rl), S(cy + rl)], fill=255)
    luz = blur(luz, R * 0.30)
    out = over(out, solid(mix(C, BLANCO, 0.92), ImageChops.multiply(luz, cuerpo), 0.86))
    # el borde de abajo, más oscuro, y un hilo de luz reflejada bien abajo
    out = over(out, solid(tone(C, -0.20, 0.25), interior(cuerpo, 2, -9, 7), 0.55))
    out = over(out, solid(mix(C, BLANCO, 0.6), interior(cuerpo, 0, -2.5, 1.6), 0.55))
    return achicar(out, REDONDO["sale"], REDONDO["sale"])


# ------------------------------------------------------------------------------------------------------- íconos
ICONO = 160   # px de cada ícono (el dibujo ocupa un poco menos: abajo va su sombra)


class Trazo:
    """Para dibujar un ícono blanco: coordenadas de -1 a 1 dentro del cuadro."""

    def __init__(self, lado=ICONO, escala=0.74):
        self.lado = lado
        self.k = lado * escala / 2
        self.m = mascara(lado, lado)
        self.d = ImageDraw.Draw(self.m)

    def p(self, x, y):
        return (S(self.lado / 2 + x * self.k), S(self.lado / 2 - 6 + y * self.k))

    def poly(self, pts, fill=255):
        self.d.polygon([self.p(*q) for q in pts], fill=fill)

    def linea(self, pts, w, fill=255):
        px = [self.p(*q) for q in pts]
        ww = S(w * self.k)
        self.d.line(px, fill=fill, width=ww, joint="curve")
        for x, y in (px[0], px[-1]):
            self.d.ellipse([x - ww / 2, y - ww / 2, x + ww / 2, y + ww / 2], fill=fill)

    def disco(self, x, y, r, fill=255):
        cx, cy = self.p(x, y)
        rr = S(r * self.k)
        self.d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=fill)

    def arco(self, x, y, r, a0, a1, w, fill=255, puntas=True):
        pts = [(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)))
               for a in [a0 + (a1 - a0) * i / 48 for i in range(49)]]
        if puntas:
            self.linea(pts, w, fill)
        else:
            self.d.line([self.p(*q) for q in pts], fill=fill, width=S(w * self.k), joint="curve")

    def rect(self, x0, y0, x1, y1, r=0.0, fill=255):
        a, b = self.p(x0, y0), self.p(x1, y1)
        self.d.rounded_rectangle([a[0], a[1], b[0], b[1]], S(r * self.k), fill=fill)

    def listo(self, redondeo=1.4):
        """El ícono terminado: blanco, con su sombra suave por debajo (negra y tenue: oscurece el color del botón)."""
        m = redondeada(self.m, redondeo) if redondeo else self.m
        out = Image.new("RGBA", m.size, (0, 0, 0, 0))
        out = over(out, solid((40, 16, 80), sombra_de(m, 0, 7, 5.5), 0.36))
        out = over(out, solid(BLANCO, m))
        return achicar(out, self.lado, self.lado)


def _tachar(t):
    """La raya de "apagado": cruza el ícono, con un poco de aire a los costados."""
    t.linea([(-0.82, -0.82), (0.82, 0.82)], 0.44, fill=0)
    t.linea([(-0.78, -0.78), (0.78, 0.78)], 0.17)


def iconos():
    out = {}
    t = Trazo()   # volver: una flecha gorda hacia la izquierda
    t.linea([(0.82, 0.0), (-0.62, 0.0)], 0.34)
    t.linea([(-0.08, -0.66), (-0.74, 0.0), (-0.08, 0.66)], 0.34)
    out["volver"] = t.listo()
    t = Trazo()   # casa: la del home
    t.poly([(-0.98, -0.02), (0.0, -0.96), (0.98, -0.02)])
    t.rect(0.36, -0.84, 0.66, -0.2)
    t.rect(-0.7, -0.1, 0.7, 0.9, 0.03)
    t.rect(-0.2, 0.3, 0.2, 0.95, 0.0, fill=0)
    out["home"] = t.listo(1.0)
    t = Trazo()   # repetir: una flecha que da la vuelta
    a0, a1, rr = -42.0, 232.0, 0.66
    t.arco(0.0, 0.06, rr, a0, a1 - 14, 0.28)
    ca, sa = math.cos(math.radians(a1)), math.sin(math.radians(a1))
    hx, hy = rr * ca, 0.06 + rr * sa
    tx, ty = -sa, ca   # hacia donde sigue el giro
    t.poly([(hx + tx * 0.52, hy + ty * 0.52), (hx + ca * 0.44 - tx * 0.16, hy + sa * 0.44 - ty * 0.16),
            (hx - ca * 0.44 - tx * 0.16, hy - sa * 0.44 - ty * 0.16)])
    out["replay"] = t.listo(1.6)
    t = Trazo()   # sigue: un triángulo gordo
    t.poly([(-0.52, -0.84), (0.86, 0.0), (-0.52, 0.84)])
    out["next"] = t.listo(5.0)
    t = Trazo()   # niveles: cuatro cuadraditos
    for ox in (-0.48, 0.48):
        for oy in (-0.48, 0.48):
            t.rect(ox - 0.38, oy - 0.38, ox + 0.38, oy + 0.38, 0.16)
    out["grid"] = t.listo(0)
    for nombre in ("music", "music_off"):
        t = Trazo()
        t.linea([(0.22, 0.5), (0.22, -0.82), (0.8, -0.48)], 0.2)
        t.d.ellipse([*t.p(-0.5, 0.26), *t.p(0.32, 0.86)], fill=255)
        if nombre.endswith("_off"):
            _tachar(t)
        out[nombre] = t.listo(1.0)
    for nombre in ("sound", "sound_off"):
        t = Trazo()
        t.poly([(-0.92, -0.3), (-0.5, -0.3), (0.0, -0.78), (0.0, 0.78), (-0.5, 0.3), (-0.92, 0.3)])
        if nombre == "sound":
            t.arco(0.08, 0.0, 0.42, -52, 52, 0.17)
            t.arco(0.08, 0.0, 0.78, -52, 52, 0.17)
        else:
            _tachar(t)
        out[nombre] = t.listo(1.2)
    t = Trazo()   # lista: un corazón
    t.poly(corazon_pts(0.0, 0.05, 0.98))
    out["lista"] = t.listo(1.5)
    for nombre, lado in (("girar_izq", -1.0), ("girar_der", 1.0)):
        t = Trazo()   # una carita y una flecha curva por debajo, hacia donde gira
        t.disco(0.0, -0.32, 0.4)
        a0, a1 = (90 + lado * 76, 90 - lado * 62)
        t.arco(0.0, -0.08, 0.86, a0, a1, 0.2)
        tx, ty = 0.86 * math.cos(math.radians(a1)), -0.08 + 0.86 * math.sin(math.radians(a1))
        ang = math.radians(a1) - lado * math.pi / 2
        fx, fy = math.cos(ang), math.sin(ang)
        t.poly([(tx + fx * 0.46, ty + fy * 0.46), (tx - fy * 0.32 - fx * 0.06, ty + fx * 0.32 - fy * 0.06),
                (tx + fy * 0.32 - fx * 0.06, ty - fx * 0.32 - fy * 0.06)])
        out[nombre] = t.listo(1.2)
    for nombre in ("acercar", "alejar"):
        t = Trazo()   # lupa con más o menos
        t.linea([(0.32, 0.32), (0.84, 0.84)], 0.3)
        t.disco(-0.16, -0.16, 0.7)
        t.disco(-0.16, -0.16, 0.5, fill=0)
        t.linea([(-0.42, -0.16), (0.10, -0.16)], 0.15)
        if nombre == "acercar":
            t.linea([(-0.16, -0.42), (-0.16, 0.10)], 0.15)
        out[nombre] = t.listo(0.8)
    t = Trazo()   # trofeo: la copa con sus asas y una estrella calada (abre "mis récords")
    t.arco(-0.56, -0.5, 0.3, 90, 270, 0.15)
    t.arco(0.56, -0.5, 0.3, -90, 90, 0.15)
    t.poly([(-0.64, -0.9), (0.64, -0.9), (0.6, -0.36), (0.3, 0.14), (-0.3, 0.14), (-0.6, -0.36)])
    t.rect(-0.12, 0.1, 0.12, 0.56)
    t.rect(-0.5, 0.52, 0.5, 0.88, 0.1)
    t.poly(estrella_pts(0.0, -0.42, 0.3), fill=0)
    out["trofeo"] = t.listo(1.2)
    t = Trazo()   # mundo: el globo con sus líneas (las tablas con otros jugadores)
    t.disco(0.0, 0.0, 0.9)
    ancho = S(0.11 * t.k)
    t.d.ellipse([*t.p(-0.42, -0.9), *t.p(0.42, 0.9)], outline=0, width=ancho)
    for y in (-0.42, 0.0, 0.42):
        x = math.sqrt(0.81 - y * y)
        t.d.line([t.p(-x, y), t.p(x, y)], fill=0, width=ancho)
    t.d.line([t.p(0.0, -0.9), t.p(0.0, 0.9)], fill=0, width=ancho)
    out["mundo"] = t.listo(0.6)
    t = Trazo()   # borrar: la tecla de borrar (una flecha con una cruz)
    t.poly([(-0.98, 0.0), (-0.42, -0.62), (0.92, -0.62), (0.92, 0.62), (-0.42, 0.62)])
    t.linea([(-0.04, -0.27), (0.5, 0.27)], 0.17, fill=0)
    t.linea([(0.5, -0.27), (-0.04, 0.27)], 0.17, fill=0)
    out["borrar"] = t.listo(1.6)
    t = Trazo()   # ok: un tilde gordo
    t.linea([(-0.72, 0.06), (-0.22, 0.56), (0.76, -0.5)], 0.34)
    out["ok"] = t.listo(1.0)
    t = Trazo()   # video: una pantalla con el triángulo de reproducir (mirar un anuncio para seguir, 21/12/2026)
    t.rect(-0.96, -0.7, 0.96, 0.7, 0.26)
    t.poly([(-0.27, -0.4), (0.46, 0.0), (-0.27, 0.4)], fill=0)
    out["video"] = t.listo(1.2)
    t = Trazo()   # corona: el pase premium (22/12/2026)
    t.poly([(-0.86, 0.42), (-0.92, -0.46), (-0.44, 0.0), (0.0, -0.74), (0.44, 0.0), (0.92, -0.46), (0.86, 0.42)])
    for x, y in ((-0.92, -0.46), (0.0, -0.74), (0.92, -0.46)):
        t.disco(x, y, 0.15)
    t.rect(-0.86, 0.56, 0.86, 0.86, 0.1)
    out["corona"] = t.listo(1.2)
    for nombre in ("campana", "campana_off"):   # el aviso de cada día (22/12/2026), prendido y apagado
        t = Trazo()
        t.disco(0.0, -0.84, 0.13)
        t.d.ellipse([*t.p(-0.52, -0.8), *t.p(0.52, 0.24)], fill=255)
        t.poly([(-0.52, -0.3), (0.52, -0.3), (0.8, 0.44), (-0.8, 0.44)])
        t.rect(-0.9, 0.36, 0.9, 0.58, 0.1)
        t.disco(0.0, 0.76, 0.17)
        if nombre.endswith("_off"):
            _tachar(t)
        out[nombre] = t.listo(1.2)
    out.update(iconos_maquillaje())
    for nombre, im in out.items():
        guardar(im, f"icono_{nombre}.png")
    return out


def _girado(cx, cy, ancho, alto, grados):
    """Las cuatro esquinas de un rectángulo (medio ancho, medio alto) girado alrededor de su centro."""
    a = math.radians(grados)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in ((-ancho, -alto), (ancho, -alto), (ancho, alto), (-ancho, alto))]


def iconos_maquillaje():
    """Los íconos de la bandeja del Maquillaje (02/12/2026; Ezequiel: "rediseñá bien el menu / interfaz de iconos,
    está incómodo y feo"): blancos y lisos como los demás, uno por grupo (boca, ojos, mejillas, pelo, brillos, ropa,
    goma) y uno por producto (sombra, delineador, máscara, brillitos, stickers, accesorios, vestidos). Antes eran
    dibujitos con contorno oscuro hechos en el juego (IconButton.draw_icon: quedan para el producto que sigue al dedo)."""
    out = {}
    t = Trazo()   # labial: el estuche y la barra con la punta en diagonal
    t.rect(-0.36, 0.2, 0.36, 0.94, 0.1)
    t.rect(-0.27, -0.06, 0.27, 0.3, 0.04)
    t.poly([(-0.2, -0.02), (0.2, -0.02), (0.2, -0.66), (-0.2, -0.96)])
    t.rect(-0.5, 0.13, 0.5, 0.19, fill=0)
    out["labial"] = t.listo(1.2)
    t = Trazo()   # ojos: un ojo con pestañas
    arriba = [(-0.96 + 1.92 * i / 24, 0.14 - 0.62 * math.sin(math.pi * i / 24) ** 0.85) for i in range(25)]
    abajo = [(0.96 - 1.92 * i / 24, 0.14 + 0.46 * math.sin(math.pi * i / 24) ** 0.85) for i in range(1, 24)]
    t.poly(arriba + abajo)
    t.disco(0.0, 0.1, 0.36, fill=0)
    t.disco(0.0, 0.1, 0.17)
    for x, dx in ((-0.52, -0.2), (-0.18, -0.08), (0.18, 0.08), (0.52, 0.2)):
        y = 0.14 - 0.62 * math.sin(math.pi * (x + 0.96) / 1.92) ** 0.85
        t.linea([(x, y - 0.08), (x + dx, y - 0.4)], 0.13)
    out["ojos"] = t.listo(0.8)
    t = Trazo()   # mejillas (rubor): una carita con los cachetes marcados (una brocha se confundía con la lupa)
    t.disco(0.0, 0.02, 0.9)
    for lado in (-1, 1):
        t.disco(lado * 0.32, -0.22, 0.1, fill=0)
        t.disco(lado * 0.52, 0.26, 0.2, fill=0)
    t.arco(0.0, 0.06, 0.34, 30, 150, 0.1, fill=0)
    out["rubor"] = t.listo(0.5)
    t = Trazo()   # pelo: tres mechones ondulados
    for dx in (-0.56, 0.0, 0.56):
        t.linea([(dx + 0.17 * math.sin(y * 3.4), y) for y in [-0.84 + 1.68 * i / 20 for i in range(21)]], 0.3)
    out["pelo"] = t.listo(0.8)
    t = Trazo()   # brillos: un destello grande y dos chicos
    t.poly(estrella_pts(-0.16, 0.12, 0.84, 0.3, 4))
    t.poly(estrella_pts(0.62, -0.6, 0.38, 0.3, 4))
    t.poly(estrella_pts(0.66, 0.66, 0.24, 0.3, 4))
    out["brillos"] = t.listo(1.6)
    t = Trazo()   # brillitos: una lluvia de destellos
    t.poly(estrella_pts(-0.4, -0.36, 0.56, 0.3, 4))
    t.poly(estrella_pts(0.44, 0.0, 0.46, 0.3, 4))
    t.poly(estrella_pts(-0.26, 0.56, 0.38, 0.3, 4))
    t.disco(0.5, -0.66, 0.11)
    t.disco(0.34, 0.74, 0.1)
    out["brillitos"] = t.listo(1.4)
    t = Trazo()   # vestido
    for lado in (-1, 1):
        t.linea([(lado * 0.3, -0.92), (lado * 0.24, -0.5)], 0.11)
    t.poly([(-0.44, -0.52), (-0.14, -0.52), (0.0, -0.34), (0.14, -0.52), (0.44, -0.52), (0.3, 0.02), (0.94, 0.9),
            (-0.94, 0.9), (-0.3, 0.02)])
    t.linea([(-0.44, 0.06), (0.44, 0.06)], 0.08, fill=0)
    out["vestido"] = t.listo(1.4)
    t = Trazo()   # ropa (los vestidos): una percha
    t.arco(0.0, -0.62, 0.2, 150, 420, 0.13)
    t.linea([(0.0, -0.42), (0.0, -0.3)], 0.13)
    t.linea([(-0.92, 0.42), (0.0, -0.3), (0.92, 0.42)], 0.17)
    t.linea([(-0.92, 0.42), (0.92, 0.42)], 0.17)
    out["ropa"] = t.listo(0.8)
    t = Trazo()   # goma
    t.poly(_girado(0.0, 0.0, 0.86, 0.46, -35))
    a = math.radians(-35)
    cx, cy = -0.3 * math.cos(a), -0.3 * math.sin(a)
    t.linea([(cx + 0.52 * math.sin(a), cy - 0.52 * math.cos(a)), (cx - 0.52 * math.sin(a), cy + 0.52 * math.cos(a))], 0.09, fill=0)
    out["goma"] = t.listo(2.4)
    t = Trazo()   # sombra: la paleta de cuatro colores
    t.rect(-0.94, -0.72, 0.94, 0.72, 0.24)
    for x in (-0.44, 0.44):
        for y in (-0.3, 0.3):
            t.disco(x, y, 0.24, fill=0)
    out["sombra"] = t.listo(0.8)
    t = Trazo()   # delineador: un lápiz
    t.poly(_girado(0.22, 0.22, 0.62, 0.2, 45))
    t.poly([(-0.38, -0.1), (-0.1, -0.38), (-0.86, -0.86)])
    t.linea([(-0.34, -0.06), (-0.06, -0.34)], 0.08, fill=0)
    t.linea([(0.5, 0.78), (0.78, 0.5)], 0.08, fill=0)
    out["delineador"] = t.listo(0.9)
    t = Trazo()   # máscara: el cepillito y su tubo
    t.poly(_girado(0.5, 0.5, 0.42, 0.21, 45))
    t.linea([(0.22, 0.22), (-0.78, -0.78)], 0.1)
    for k in range(5):
        x = -0.1 - 0.15 * k
        t.linea([(x - 0.19, x + 0.19), (x + 0.19, x - 0.19)], 0.1)
    out["mascara"] = t.listo(0.7)
    t = Trazo()   # stickers: una figurita con un corazón, con la punta despegada
    t.rect(-0.84, -0.84, 0.84, 0.84, 0.3)
    t.poly(corazon_pts(-0.04, -0.06, 0.52), fill=0)
    t.poly([(0.9, 0.3), (0.3, 0.9), (0.9, 0.9)], fill=0)
    t.poly([(0.82, 0.36), (0.36, 0.82), (0.42, 0.42)])
    out["stickers"] = t.listo(0.8)
    t = Trazo()   # accesorios: una corona
    t.poly([(-0.9, 0.44), (-0.9, -0.42), (-0.44, 0.02), (0.0, -0.74), (0.44, 0.02), (0.9, -0.42), (0.9, 0.44)])
    t.rect(-0.9, 0.56, 0.9, 0.84, 0.1)
    for x, y in ((-0.9, -0.5), (0.0, -0.8), (0.9, -0.5)):
        t.disco(x, y, 0.13)
    out["accesorios"] = t.listo(1.0)
    t = Trazo()   # reloj: el tiempo de los desafíos
    t.disco(0.0, 0.08, 0.84)
    t.disco(0.0, 0.08, 0.62, fill=0)
    t.linea([(0.0, 0.08), (0.0, -0.36)], 0.14)
    t.linea([(0.0, 0.08), (0.3, 0.26)], 0.14)
    t.rect(-0.2, -0.98, 0.2, -0.8, 0.06)
    out["reloj"] = t.listo(0.6)
    return out


def pastillas():
    """Las pastillas de color de la bandeja del Maquillaje, en dos piezas para pintarlas de cualquier color en el
    juego: `pastilla_base` (el disco blanco con su sombra) y `pastilla_brillo` (la luz de arriba y el borde oscuro de
    abajo, para poner encima del color). Mismas medidas que los botones redondos."""
    W, R = REDONDO["lado"], REDONDO["radio"]
    c = W / 2

    def disco(r):
        m = mascara(W, W)
        ImageDraw.Draw(m).ellipse([S(c - r), S(c - r), S(c + r) - 1, S(c + r) - 1], fill=255)
        return m

    aro, cuerpo = disco(R), disco(R - 9)
    base = lienzo(W, W)
    base = over(base, solid(SOMBRA, sombra_de(aro, 2, 8, 8), 0.28))
    base = over(base, solid(BLANCO, aro))
    brillo = lienzo(W, W)
    luz = mascara(W, W)
    rl = R * 0.46
    cx, cy = c - R * 0.18, c - R * 0.38
    ImageDraw.Draw(luz).ellipse([S(cx - rl * 1.25), S(cy - rl * 0.72), S(cx + rl * 1.25), S(cy + rl * 0.72)], fill=255)
    brillo = over(brillo, solid(BLANCO, ImageChops.multiply(blur(luz, R * 0.2), cuerpo), 0.62))
    brillo = over(brillo, solid((60, 20, 90), interior(cuerpo, 2, -10, 8), 0.3))
    brillo = over(brillo, solid(BLANCO, interior(cuerpo, 0, -2.5, 1.6), 0.4))
    punto = mascara(W, W)
    ImageDraw.Draw(punto).ellipse([S(c - R * 0.5), S(c - R * 0.62), S(c - R * 0.26), S(c - R * 0.44)], fill=255)
    brillo = over(brillo, solid(BLANCO, blur(punto, 1.2), 0.9))
    lado = REDONDO["sale"]
    return {"pastilla_base": guardar(achicar(base, lado, lado), "pastilla_base.png"),
            "pastilla_brillo": guardar(achicar(brillo, lado, lado), "pastilla_brillo.png")}


# ------------------------------------------------------------------------------------------------------ caramelos
def corazon_pts(cx, cy, r, n=72):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        x = 16 * math.sin(a) ** 3
        y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((cx + x / 17.0 * r, cy + (y + 2.2) / 17.0 * r))
    return pts


def estrella_pts(cx, cy, r, adentro=0.5, puntas=5, giro=-90.0):
    pts = []
    for i in range(puntas * 2):
        a = math.radians(giro + 180.0 * i / puntas)
        rr = r if i % 2 == 0 else r * adentro
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def caramelo(mask, cara, borde, canto=None, sombra=0.30, blanco=0.0, ancho_borde=3.0, luz=0.85, mate=False):
    """Una forma con volumen de caramelo, como los íconos del home: borde más oscuro, cara con degradé (clara arriba),
    un brillo arriba a la izquierda y la sombra suave. `mask` va en px del lienzo grande."""
    size = mask.size
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    if sombra:
        out = over(out, solid(SOMBRA, sombra_de(agrandada(mask, blanco), 0, 4.5, 4.0), sombra))
    if blanco:
        out = over(out, solid(BLANCO, agrandada(mask, blanco)))
    out = over(out, solid(borde, mask))
    dentro = achicada(mask, ancho_borde)
    box = dentro.getbbox() or (0, 0, size[0], size[1])
    y0, y1 = box[1] / size[1], box[3] / size[1]
    out = over(out, con_alfa(vgrad(size, mix(cara, BLANCO, 0.22), canto or tone(cara, -0.04, 0.12), y0, y1), dentro))
    if not mate:
        # más oscuro contra el borde de abajo; luz en una franja arriba y un puntito de brillo
        out = over(out, solid(borde, interior(dentro, 0, -5, 3.5), 0.45))
        h = (box[3] - box[1]) / SS
        franja = ImageChops.subtract(achicada(dentro, 2.0), corrida(achicada(dentro, 2.0), 0, max(3.0, h * 0.16)))
        out = over(out, solid(BLANCO, blur(franja, 0.8), 0.55 * luz))
        punto = Image.new("L", size, 0)
        w = (box[2] - box[0]) / SS
        px, py = box[0] / SS + w * 0.30, box[1] / SS + h * 0.26
        rr = max(2.0, min(w, h) * 0.075)
        ImageDraw.Draw(punto).ellipse([S(px - rr * 1.5), S(py - rr), S(px + rr * 1.5), S(py + rr)], fill=255)
        out = over(out, solid(BLANCO, ImageChops.multiply(blur(punto, 0.7), dentro), 0.9 * luz))
    return out


def forma(lado, pts, redondeo):
    m = mascara(lado, lado)
    ImageDraw.Draw(m).polygon([(S(x), S(y)) for x, y in pts], fill=255)
    return redondeada(m, redondeo) if redondeo else m


def curva(pts, n=12, cerrada=True):
    """Una curva suave que pasa por los puntos (Catmull-Rom). Un punto repetido deja una punta."""
    out = []
    m = len(pts)
    for i in range(m if cerrada else m - 1):
        p0 = pts[(i - 1) % m] if (cerrada or i > 0) else pts[i]
        p1, p2 = pts[i], pts[(i + 1) % m]
        p3 = pts[(i + 2) % m] if (cerrada or i + 2 < m) else pts[i + 1]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not cerrada:
        out.append(tuple(pts[-1]))
    return out


def mecha(linea, a0, a1, punta=0.4, nace=0.35):
    """Un mechón a lo largo de una línea (el polígono): nace con ancho a0, llega a a1 y termina en punta. `nace` y
    `punta`: en qué parte del largo termina de ensancharse y cuánto del final se afina."""
    def suave(t):
        t = min(1.0, max(0.0, t))
        return t * t * (3 - 2 * t)

    pts = curva(linea, cerrada=False)
    n = len(pts)
    izq, der = [], []
    for i, (x, y) in enumerate(pts):
        t = i / (n - 1)
        x0, y0 = pts[max(0, i - 1)]
        x1, y1 = pts[min(n - 1, i + 1)]
        d = math.hypot(x1 - x0, y1 - y0) or 1.0
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        w = (a0 + (a1 - a0) * suave(t / nace)) * (1.0 - suave((t - (1.0 - punta)) / punta)) * 0.5
        izq.append((x + nx * w, y + ny * w))
        der.append((x - nx * w, y - ny * w))
    return izq + der[::-1]


AMARILLO, NARANJA = hexc("ffd83d"), hexc("f5a01f")
ROSA, ROSA_OSC = hexc("ff7cc4"), hexc("e8489f")
VACIO, VACIO_BORDE = hexc("ece0fb"), hexc("cdb8ef")


def caramelos():
    out = {}
    L = 160
    c = L / 2
    est = forma(L, estrella_pts(c, c + 3, 66, 0.54), 7.0)
    out["estrella"] = caramelo(est, AMARILLO, NARANJA, hexc("ffc21f"), blanco=3.5)
    out["estrella_vacia"] = caramelo(est, VACIO, VACIO_BORDE, blanco=3.5, luz=0.5, sombra=0.2)
    cor = forma(L, corazon_pts(c, c - 2, 60), 3.0)
    out["corazon"] = caramelo(cor, ROSA, ROSA_OSC, hexc("ff5fb4"), blanco=3.5)
    out["corazon_vacio"] = caramelo(cor, VACIO, VACIO_BORDE, blanco=3.5, luz=0.5, sombra=0.2)
    # la monedita: de oro, con un corazón
    disco = mascara(L, L)
    ImageDraw.Draw(disco).ellipse([S(c - 62), S(c - 62), S(c + 62), S(c + 62)], fill=255)
    mon = caramelo(disco, hexc("ffd34a"), hexc("f29a1c"), hexc("ffbf2a"), blanco=3.5, ancho_borde=7.0)
    mon = over(mon, caramelo(forma(L, corazon_pts(c, c - 1, 30), 2.0), ROSA, ROSA_OSC, sombra=0, ancho_borde=2.0))
    out["moneda"] = mon
    # la coronita del récord
    pts = [(c - 60, c + 40), (c - 62, c - 30), (c - 30, c + 2), (c, c - 50), (c + 30, c + 2), (c + 62, c - 30), (c + 60, c + 40)]
    cor_m = forma(L, pts, 5.0)
    cr = caramelo(cor_m, AMARILLO, NARANJA, hexc("ffc21f"), blanco=3.5)
    for k, col in ((-1, hexc("62d5e2")), (0, ROSA), (1, hexc("62d5e2"))):
        g = mascara(L, L)
        ImageDraw.Draw(g).ellipse([S(c + k * 30 - 8), S(c + 14), S(c + k * 30 + 8), S(c + 30)], fill=255)
        cr = over(cr, caramelo(g, col, tone(col, -0.25, 0.2), sombra=0, ancho_borde=1.5))
    out["corona"] = cr
    # la flechita de velocidad (encendida y apagada)
    fl = mascara(L, L)
    d = ImageDraw.Draw(fl)
    pts = [(S(c - 26), S(c - 50)), (S(c + 26), S(c)), (S(c - 26), S(c + 50))]
    d.line(pts, fill=255, width=S(30), joint="curve")
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - S(15), y - S(15), x + S(15), y + S(15)], fill=255)
    fl = redondeada(fl, 2.0)
    out["flecha"] = caramelo(fl, hexc("ffffff"), hexc("d2bcf2"), hexc("f3ecff"), sombra=0.40, ancho_borde=2.5, mate=True)
    out["flecha_vacia"] = solid(BLANCO, fl, 0.38)
    # el reloj: el tiempo de una partida (Memotest y Rompecabezas)
    aro = mascara(L, L)
    d = ImageDraw.Draw(aro)
    d.ellipse([S(c - 58), S(c - 52), S(c + 58), S(c + 64)], fill=255)
    d.rounded_rectangle([S(c - 13), S(c - 70), S(c + 13), S(c - 46)], S(6), fill=255)
    rel = caramelo(aro, hexc("ffffff"), hexc("a97de9"), hexc("efe6ff"), blanco=3.5, ancho_borde=9.5, mate=True)
    ag = mascara(L, L)
    d = ImageDraw.Draw(ag)
    cy = c + 6
    for x1, y1 in ((c, cy - 34), (c + 24, cy + 13)):
        d.line([(S(c), S(cy)), (S(x1), S(y1))], fill=255, width=S(10))
        d.ellipse([S(x1 - 5), S(y1 - 5), S(x1 + 5), S(y1 + 5)], fill=255)
    d.ellipse([S(c - 8), S(cy - 8), S(c + 8), S(cy + 8)], fill=255)
    out["reloj"] = over(rel, solid(hexc("8459d4"), blur(ag, 0.3)))
    # el infinito: el modo libre de la Carrera
    inf = mascara(L, L)
    d = ImageDraw.Draw(inf)
    pts = []
    for i in range(97):
        a = 2 * math.pi * i / 96
        q = 1 + math.sin(a) ** 2
        pts.append((S(c + 66 * math.cos(a) / q), S(c + 2 + 92 * math.sin(a) * math.cos(a) / q)))
    d.line(pts, fill=255, width=S(21), joint="curve")
    out["infinito"] = caramelo(redondeada(inf, 1.5), hexc("ffffff"), hexc("d2bcf2"), hexc("f3ecff"), sombra=0.40,
                               ancho_borde=2.5, mate=True)
    # la bandera a cuadros: los puestos de control del modo libre
    def punto(u, v):   # el paño, un poco ondulado (u: del mástil a la punta; v: de arriba a abajo)
        x = c - 34 + 92 * u + 6 * v
        y = c - 52 + 58 * v + 8 * u + 7 * math.sin(u * math.pi * 1.6)
        return (S(x), S(y))
    pano = mascara(L, L)
    borde = [punto(u / 12, 0) for u in range(13)] + [punto(1 - u / 12, 1) for u in range(13)]
    ImageDraw.Draw(pano).polygon(borde, fill=255)
    pano = redondeada(pano, 2.0)
    ban = caramelo(pano, hexc("ffffff"), hexc("b98af0"), hexc("f1e8ff"), blanco=3.5, ancho_borde=2.5, mate=True)
    cuadros = mascara(L, L)
    d = ImageDraw.Draw(cuadros)
    for i in range(4):
        for j in range(3):
            if (i + j) % 2 == 0:
                celda = ([punto((i + t / 4) / 4, j / 3) for t in range(5)]
                         + [punto((i + 1 - t / 4) / 4, (j + 1) / 3) for t in range(5)])
                d.polygon(celda, fill=255)
    ban = over(ban, solid(hexc("a866ee"), ImageChops.multiply(cuadros, achicada(pano, 2.5))))
    palo = mascara(L, L)
    d = ImageDraw.Draw(palo)
    d.line([(S(c - 38), S(c - 56)), (S(c - 22), S(c + 66))], fill=255, width=S(11))
    d.ellipse([S(c - 49), S(c - 70), S(c - 29), S(c - 50)], fill=255)
    ban = over(caramelo(redondeada(palo, 1.5), hexc("c9b6ee"), hexc("8f72cc"), blanco=3.5, ancho_borde=2.0, mate=True), ban)
    out["bandera"] = ban
    # el candado: lo premium que todavía no se tiene (22/12/2026). De oro, con el asa lila y un corazón de cerradura.
    asa = mascara(L, L)
    d = ImageDraw.Draw(asa)
    d.arc([S(c - 31), S(c - 64), S(c + 31), S(c - 2)], 180, 360, fill=255, width=S(15))
    for x in (c - 23.5, c + 23.5):
        d.line([(S(x), S(c - 34)), (S(x), S(c - 2))], fill=255, width=S(15))
    cand = caramelo(redondeada(asa, 1.0), hexc("e4d6fb"), hexc("a98be0"), hexc("cdb8ef"), blanco=3.5, ancho_borde=2.5,
                    mate=True)
    cuerpo = mascara(L, L)
    ImageDraw.Draw(cuerpo).rounded_rectangle([S(c - 47), S(c - 14), S(c + 47), S(c + 60)], S(17), fill=255)
    cand = over(cand, caramelo(cuerpo, AMARILLO, NARANJA, hexc("ffc21f"), blanco=3.5))
    cand = over(cand, caramelo(forma(L, corazon_pts(c, c + 21, 19), 1.5), ROSA, ROSA_OSC, sombra=0, ancho_borde=1.5))
    out["candado"] = cand
    # --- las recompensas (22/12/2026): el sobre de figuritas, el dorado, el álbum y el sol de cada día de la racha
    def sobre(cara, borde, canto, adorno):
        m = mascara(L, L)
        x0, x1, y0, y1 = c - 46, c + 46, c - 62, c + 62
        pts = []
        dientes = 7
        for i in range(dientes * 2 + 1):   # el borde de arriba, en serrucho (de izquierda a derecha)
            pts.append((x0 + (x1 - x0) * i / (dientes * 2), y0 + (0 if i % 2 == 0 else 7)))
        for i in range(dientes * 2 + 1):   # el de abajo (de derecha a izquierda)
            pts.append((x1 - (x1 - x0) * i / (dientes * 2), y1 - (0 if i % 2 == 0 else 7)))
        ImageDraw.Draw(m).polygon([(S(x), S(y)) for x, y in pts], fill=255)
        m = redondeada(m, 1.2)
        im = caramelo(m, cara, borde, canto, blanco=3.5)
        banda = mascara(L, L)
        ImageDraw.Draw(banda).rectangle([S(x0), S(c - 30), S(x1), S(c + 30)], fill=255)
        im = over(im, solid(BLANCO, ImageChops.multiply(banda, achicada(m, 3.0)), 0.9))
        return over(im, adorno)
    out["sobre"] = sobre(hexc("62d5e2"), hexc("2fb0c0"), hexc("4cc6d6"),
                         caramelo(forma(L, corazon_pts(c, c - 1, 25), 2.0), ROSA, ROSA_OSC, sombra=0, ancho_borde=2.0))
    out["sobre_dorado"] = sobre(AMARILLO, NARANJA, hexc("ffc21f"),
                                caramelo(forma(L, estrella_pts(c, c + 1, 27, 0.54), 3.0), ROSA, ROSA_OSC, sombra=0,
                                         ancho_borde=2.0))
    hojas = mascara(L, L)
    ImageDraw.Draw(hojas).rounded_rectangle([S(c - 46), S(c - 54), S(c + 56), S(c + 62)], S(10), fill=255)
    alb = caramelo(hojas, hexc("ffffff"), hexc("cdb8ef"), hexc("f1e8ff"), blanco=3.5, ancho_borde=2.5, mate=True)
    tapa = mascara(L, L)
    ImageDraw.Draw(tapa).rounded_rectangle([S(c - 56), S(c - 62), S(c + 46), S(c + 54)], S(11), fill=255)
    alb = over(alb, caramelo(tapa, hexc("c39bff"), hexc("9566d6"), hexc("b085f5"), sombra=0.2))
    lomo = mascara(L, L)
    ImageDraw.Draw(lomo).rectangle([S(c - 56), S(c - 62), S(c - 38), S(c + 54)], fill=255)
    alb = over(alb, solid(hexc("8459d4"), ImageChops.multiply(lomo, achicada(tapa, 3.0)), 0.55))
    alb = over(alb, caramelo(forma(L, estrella_pts(c + 4, c - 3, 30, 0.54), 3.5), AMARILLO, NARANJA, hexc("ffc21f"),
                             sombra=0, ancho_borde=2.0))
    out["album"] = alb
    rayos = mascara(L, L)
    d = ImageDraw.Draw(rayos)
    for i in range(8):
        a = math.radians(45.0 * i + 22.5)
        ca, sa = math.cos(a), math.sin(a)
        d.polygon([(S(c + 64 * ca), S(c + 64 * sa)), (S(c + 34 * ca - 15 * sa), S(c + 34 * sa + 15 * ca)),
                   (S(c + 34 * ca + 15 * sa), S(c + 34 * sa - 15 * ca))], fill=255)
    d.ellipse([S(c - 40), S(c - 40), S(c + 40), S(c + 40)], fill=255)
    rayos = redondeada(rayos, 4.0)
    out["sol"] = caramelo(rayos, AMARILLO, NARANJA, hexc("ffc21f"), blanco=3.5)
    out["sol_vacio"] = caramelo(rayos, VACIO, VACIO_BORDE, blanco=3.5, luz=0.5, sombra=0.2)
    grandes = {}
    for nombre, im in out.items():
        if nombre.startswith("estrella"):   # las tres estrellas del final de la Carrera van grandes (hasta 290 px)
            grandes[nombre + "_g"] = guardar(achicar(im, L * 2, L * 2), f"{nombre}_g.png")
        out[nombre] = guardar(achicar(im, L, L), f"{nombre}.png")
    out.update(grandes)
    return out


# ------------------------------------------------------------------------------------------- dibujos de los niveles
NIVEL = (300, 210)   # px del dibujo de cada nivel (va adentro de su ficha, arriba del nombre)


def nivel_memotest(cols, rows):
    """Tantas cartas como tiene el nivel: blancas con el borde rosa y una estrella, como las del ícono del home."""
    W, H = NIVEL
    out = lienzo(W, H)
    gap = 8 if cols * rows > 8 else 10
    alto = min((H - 16 - gap * (rows - 1)) / rows, ((W - 16 - gap * (cols - 1)) / cols) / 0.80)
    ancho = alto * 0.80
    x0 = (W - cols * ancho - (cols - 1) * gap) / 2
    y0 = (H - 8 - rows * alto - (rows - 1) * gap) / 2
    for j in range(rows):
        for i in range(cols):
            x, y = x0 + i * (ancho + gap), y0 + j * (alto + gap)
            m = mascara(W, H)
            ImageDraw.Draw(m).rounded_rectangle([S(x), S(y), S(x + ancho), S(y + alto)], S(ancho * 0.2), fill=255)
            out = over(out, caramelo(m, hexc("fff6fd"), hexc("ff6ebd"), hexc("f3e6fb"), sombra=0.26,
                                     ancho_borde=max(2.4, ancho * 0.09), mate=True))
            e = mascara(W, H)
            ImageDraw.Draw(e).polygon([(S(px), S(py)) for px, py in
                                       estrella_pts(x + ancho / 2, y + alto / 2 + alto * 0.02, ancho * 0.30, 0.54)], fill=255)
            out = over(out, caramelo(redondeada(e, max(0.8, ancho * 0.03)), AMARILLO, NARANJA, hexc("ffc21f"), sombra=0,
                                     ancho_borde=max(1.0, ancho * 0.035), mate=ancho < 44))
    return achicar(out, W, H)


PIEZAS = [(hexc("ff8ccb"), hexc("ef5aa9")), (hexc("ffe066"), hexc("f3ab25")), (hexc("d7a6ff"), hexc("ab6fe8")),
          (hexc("8fe6ee"), hexc("44c1cf"))]


def nivel_puzzle(cols, rows):
    """Un rompecabezas de cols x rows piezas de colores, con sus encastres."""
    W, H = NIVEL
    out = lienzo(W, H)
    lado = min((W - 30) / cols, (H - 26) / rows)
    x0, y0 = (W - cols * lado) / 2, (H - 6 - rows * lado) / 2
    r = lado * 0.17   # radio del encastre

    def encastre(d, cx, cy, fill):
        d.ellipse([S(cx - r), S(cy - r), S(cx + r), S(cy + r)], fill=fill)

    # hacia dónde sale cada encastre: fijo, pero variado (derecha o abajo: +1 sale de esta pieza, -1 le entra)
    def sale_der(i, j):
        return 1 if (i * 7 + j * 3) % 3 != 0 else -1

    def sale_aba(i, j):
        return 1 if (i * 5 + j * 2 + 1) % 3 != 0 else -1

    capas = []
    for j in range(rows):
        for i in range(cols):
            x, y = x0 + i * lado, y0 + j * lado
            m = mascara(W, H)
            d = ImageDraw.Draw(m)
            d.rectangle([S(x), S(y), S(x + lado), S(y + lado)], fill=255)
            # primero los que salen, después los que entran (un hueco le gana a un saliente vecino)
            lados = []
            if i < cols - 1:
                lados.append((x + lado, y + lado / 2, 1, 0, sale_der(i, j)))
            if i > 0:
                lados.append((x, y + lado / 2, -1, 0, -sale_der(i - 1, j)))
            if j < rows - 1:
                lados.append((x + lado / 2, y + lado, 0, 1, sale_aba(i, j)))
            if j > 0:
                lados.append((x + lado / 2, y, 0, -1, -sale_aba(i, j - 1)))
            for cx, cy, dx, dy, s in lados:
                if s > 0:
                    encastre(d, cx + dx * r * 0.62, cy + dy * r * 0.62, 255)
            for cx, cy, dx, dy, s in lados:
                if s < 0:
                    encastre(d, cx - dx * r * 0.62, cy - dy * r * 0.62, 0)
            cara, borde = PIEZAS[(i + 2 * j + (j // 2)) % len(PIEZAS)]
            capas.append((achicada(redondeada(m, max(0.8, lado * 0.035)), max(0.5, lado * 0.012)), cara, borde))
    junta = mascara(W, H)
    for m, _c, _b in capas:
        junta = ImageChops.lighter(junta, m)
    out = over(out, solid(SOMBRA, sombra_de(junta, 0, 5, 4.5), 0.30))
    for m, cara, borde in capas:
        out = over(out, caramelo(m, cara, borde, sombra=0, ancho_borde=max(1.6, lado * 0.045), mate=lado < 40))
    return achicar(out, W, H)


def niveles():
    out = {}
    for k, (c, r) in enumerate([(2, 2), (4, 2), (4, 3), (4, 4)]):   # 4, 8, 12 y 16 cartas
        out[f"nivel_memotest_{k}"] = guardar(nivel_memotest(c, r), f"nivel_memotest_{k}.png")
    for k, (c, r) in enumerate([(2, 2), (3, 2), (4, 3), (6, 4)]):   # 4, 6, 12 y 24 piezas (acostado)
        out[f"nivel_puzzle_{k}"] = guardar(nivel_puzzle(c, r), f"nivel_puzzle_{k}.png")
    return out


# ------------------------------------------------------------------------------------- los productos del Maquillaje
def _rect(L, x0, y0, x1, y1, r=0.0):
    m = mascara(L, L)
    ImageDraw.Draw(m).rounded_rectangle([S(x0), S(y0), S(x1), S(y1)], S(r), fill=255)
    return m


def _elipse(L, cx, cy, rx, ry):
    m = mascara(L, L)
    ImageDraw.Draw(m).ellipse([S(cx - rx), S(cy - ry), S(cx + rx), S(cy + ry)], fill=255)
    return m


def _capas(L, capas, giro=0.0, centro=None):
    """Un dibujo de varias piezas de caramelo, una encima de la otra: [(máscara, cara, borde, opciones)]. La sombra
    es una sola, la de todas juntas. `giro`: grados, alrededor del centro (o de `centro`)."""
    junta = mascara(L, L)
    for m, _cara, _borde, _kw in capas:
        junta = ImageChops.lighter(junta, m)
    out = Image.new("RGBA", junta.size, (0, 0, 0, 0))
    out = over(out, solid(SOMBRA, sombra_de(agrandada(junta, 3.0), 0, 5.0, 4.5), 0.32))
    out = over(out, solid(BLANCO, agrandada(junta, 3.0)))
    for m, cara, borde, kw in capas:
        out = over(out, caramelo(m, cara, borde, sombra=0, **kw))
    if giro:
        c = centro or (L / 2, L / 2)
        out = out.rotate(giro, resample=Image.BICUBIC, center=(S(c[0]), S(c[1])))
    return out


def maquillajes():
    """Los productos del Maquillaje dibujados a color, como caramelos (Ezequiel, 02/12/2026, después de una reunión
    con Santi: "Mejores diseños de interfaz y logos más claros de maquillaje"): el labial, la paleta de sombras, el
    delineador, la máscara, el rubor, el pelo teñido, los adornos y la goma. Van sobre un botón blanco
    (redondo_blanco). De cada uno sale además su versión apagada (`_gris`): en el maquillaje guiado, lo que todavía
    no toca."""
    L = 200
    ORO, ORO_B = hexc("ffd34a"), hexc("f29a1c")
    FUCSIA, FUCSIA_B = hexc("ff4f9a"), hexc("d92a78")
    NEGRO, NEGRO_B = hexc("54427a"), hexc("2a1d4a")
    out = {}
    # el labial
    out["labial"] = _capas(L, [
        (forma(L, [(79, 98), (121, 98), (121, 52), (79, 24)], 4.0), FUCSIA, FUCSIA_B, {}),
        (_rect(L, 73, 92, 127, 118, 5), hexc("ffe9a0"), hexc("f2b030"), {}),
        (_rect(L, 64, 110, 136, 184, 11), ORO, ORO_B, {}),
    ], giro=-16)
    # la paleta de sombras: tres colores y el aplicador
    capas = [(_rect(L, 18, 40, 182, 160, 26), hexc("e6d4ff"), hexc("a97de9"), {"ancho_borde": 5.0})]
    for x, (cara, borde) in zip((56, 100, 144), ((hexc("ff6fb5"), hexc("d93a86")), (hexc("a070f0"), hexc("7446cc")),
                                                 (hexc("3fd0c8"), hexc("1f9c98")))):
        capas.append((_elipse(L, x, 82, 20, 20), cara, borde, {"ancho_borde": 2.5}))
    capas.append((_rect(L, 52, 122, 148, 136, 7), hexc("ffffff"), hexc("c9b4ee"), {"ancho_borde": 2.0, "mate": True}))
    capas.append((_elipse(L, 48, 129, 13, 11), hexc("ffb3d6"), hexc("e8609f"), {"ancho_borde": 2.0}))
    capas.append((_elipse(L, 152, 129, 13, 11), hexc("ffb3d6"), hexc("e8609f"), {"ancho_borde": 2.0}))
    out["sombra"] = _capas(L, capas)
    # el delineador: un lápiz negro con la punta afilada (y el trazo que deja)
    lapiz = _capas(L, [
        (forma(L, [(86, 72), (114, 72), (106, 44), (94, 44)], 1.5), hexc("f6cf9a"), hexc("d9a05a"), {"ancho_borde": 2.0}),
        (forma(L, [(93, 48), (107, 48), (100, 20)], 1.5), NEGRO_B, hexc("120a25"), {"ancho_borde": 1.5}),
        (_rect(L, 86, 70, 114, 186, 7), NEGRO, NEGRO_B, {}),
        (_rect(L, 86, 70, 114, 88, 3), ORO, ORO_B, {"ancho_borde": 2.0}),
    ], giro=40)
    trazo = mascara(L, L)
    d = ImageDraw.Draw(trazo)
    pts = [(S(150 + 34 * math.cos(math.radians(a))), S(196 + 62 * math.sin(math.radians(a)))) for a in range(196, 262, 3)]
    d.line(pts, fill=255, width=S(11), joint="curve")
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - S(5.5), y - S(5.5), x + S(5.5), y + S(5.5)], fill=255)
    fondo = Image.new("RGBA", lapiz.size, (0, 0, 0, 0))
    fondo = over(fondo, solid(BLANCO, agrandada(trazo, 3.0)))
    fondo = over(fondo, solid(NEGRO_B, trazo))
    out["delineador"] = over(fondo, lapiz)
    # la máscara: el tubo y el cepillito
    capas = [
        (_rect(L, 96, 64, 104, 110, 2), hexc("e4e0f0"), hexc("a8a0c0"), {"ancho_borde": 1.5}),
        (_rect(L, 86, 12, 114, 72, 13), NEGRO, NEGRO_B, {}),
        (_rect(L, 81, 104, 119, 188, 11), FUCSIA, FUCSIA_B, {}),
        (_rect(L, 81, 104, 119, 122, 4), ORO, ORO_B, {"ancho_borde": 2.0}),
    ]
    masc = _capas(L, capas)
    cerdas = mascara(L, L)
    d = ImageDraw.Draw(cerdas)
    for y in range(22, 66, 9):
        d.line([(S(89), S(y + 5)), (S(111), S(y - 3))], fill=255, width=S(3))
    masc = over(masc, solid(hexc("b9a6ee"), cerdas, 0.9))
    out["mascara"] = masc.rotate(-34, resample=Image.BICUBIC, center=(S(100), S(100)))
    # el rubor: la polvera y la brocha
    polvera = _capas(L, [
        (_elipse(L, 118, 122, 58, 58), hexc("ffd0e6"), hexc("e8609f"), {"ancho_borde": 5.0}),
        (_elipse(L, 118, 122, 41, 41), hexc("ff86b6"), hexc("ee5f9c"), {"ancho_borde": 2.5, "mate": True}),
    ])
    brocha = _capas(L, [
        (_rect(L, 55, 94, 69, 156, 6), hexc("a070f0"), hexc("7446cc"), {"ancho_borde": 2.0}),
        (_elipse(L, 62, 52, 25, 33), hexc("ffd9ea"), hexc("f08ab8"), {}),
        (_rect(L, 50, 78, 74, 98, 4), ORO, ORO_B, {"ancho_borde": 2.0}),
    ], giro=28, centro=(62, 96))
    out["rubor"] = over(polvera, brocha)
    # el pelo: una cabecita con el pelo largo y rubio (como el de Tiny), flequillo abierto y mechas de color.
    # (Ezequiel, 17/12/2026: "Mejorá el icono del pelo". Hasta la 0.26.1 era un mechón ondulado suelto con dos mechas:
    # sin una cabeza al lado parecía una cinta. Probados y descartados: una melena sin cara, que parecía una
    # herradura, y una colita con moño, que parecía un pulpito. Lo que lo hace pelo es la carita.)
    RUBIO, RUBIO_B = hexc("ffe38f"), hexc("e2a440")
    lado_der = [(100, 12), (132, 15), (158, 32), (172, 58), (177, 88), (182, 114), (176, 138), (182, 160), (186, 176),
                (185, 189), (185, 189), (173, 183), (165, 174), (159, 183), (150, 191), (150, 191), (140, 181),
                (132, 165), (125, 150)]
    lado_izq = [(L - x, y) for x, y in lado_der[1:]][::-1]
    melena = curva(lado_der + [(112, 145), (100, 143), (88, 145)] + lado_izq, 10)
    mecha_izq = [(44, 52), (31, 86), (34, 118), (29, 150), (38, 180)]
    pelo = _capas(L, [
        (forma(L, melena, 3.0), hexc("ffd978"), RUBIO_B, {"ancho_borde": 3.2}),
        (_elipse(L, 100, 99, 38, 41), hexc("ffe2d2"), hexc("f0a88e"), {"ancho_borde": 2.4, "mate": True}),
        # el flequillo: dos mechones que bajan por los costados de la cara
        (forma(L, mecha([(92, 26), (72, 42), (62, 66), (58, 96), (58, 124), (64, 146)], 20, 27, 0.42, 0.25), 2.5),
         RUBIO, RUBIO_B, {"ancho_borde": 2.6}),
        (forma(L, mecha([(84, 26), (108, 40), (128, 62), (140, 92), (143, 122), (136, 146)], 24, 33, 0.42, 0.25), 2.5),
         RUBIO, RUBIO_B, {"ancho_borde": 2.6}),
        # las mechas de color
        (forma(L, mecha(mecha_izq, 9, 15), 2.0), hexc("ff6fb5"), hexc("d93a86"), {"ancho_borde": 1.7}),
        (forma(L, mecha([(L - x, y) for x, y in mecha_izq], 9, 15), 2.0), hexc("3fd0c8"), hexc("1f9c98"),
         {"ancho_borde": 1.7}),
        (forma(L, mecha([(92, 30), (112, 44), (128, 64), (138, 92), (140, 118)], 7, 12, 0.45), 2.0), hexc("a070f0"),
         hexc("7446cc"), {"ancho_borde": 1.6}),
    ])
    # la carita: ojos con su brillo, sonrisa y cachetes
    for color, fuerza, borroso, partes in (
            (NEGRO, 1.0, 0.25, [("elipse", x - 5.4, 100.0, x + 5.4, 114.0) for x in (86, 113)]),
            (BLANCO, 1.0, 0.2, [("elipse", x - 0.4, 102.2, x + 3.2, 105.8) for x in (86, 113)]),
            (hexc("e8489f"), 1.0, 0.25, [("arco", 90.5, 113.0, 108.5, 130.0)]),
            (hexc("ff9ab8"), 0.75, 1.6, [("elipse", x - 7.0, 116.0, x + 7.0, 126.0) for x in (76, 123)])):
        m = mascara(L, L)
        d = ImageDraw.Draw(m)
        for tipo, x0, y0, x1, y1 in partes:
            if tipo == "arco":
                d.arc([S(x0), S(y0), S(x1), S(y1)], 25, 155, fill=255, width=S(3.0))
            else:
                d.ellipse([S(x0), S(y0), S(x1), S(y1)], fill=255)
        pelo = over(pelo, solid(color, blur(m, borroso), fuerza))
    out["pelo"] = pelo
    # los adornos: una estrella, un corazón y un destello
    out["brillos"] = _capas(L, [
        (forma(L, estrella_pts(88, 110, 66, 0.54), 7.0), AMARILLO, NARANJA, {}),
        (forma(L, corazon_pts(150, 58, 34), 2.5), ROSA, ROSA_OSC, {"ancho_borde": 2.5}),
        (forma(L, estrella_pts(40, 44, 24, 0.32, 4), 2.0), hexc("ffffff"), hexc("c9b4ee"), {"ancho_borde": 2.0, "mate": True}),
    ])
    # los brillitos: tres destellos dorados
    out["brillitos"] = _capas(L, [
        (forma(L, estrella_pts(76, 84, 56, 0.32, 4), 3.0), AMARILLO, NARANJA, {"ancho_borde": 2.5}),
        (forma(L, estrella_pts(142, 132, 40, 0.32, 4), 3.0), hexc("ffe98a"), NARANJA, {"ancho_borde": 2.5}),
        (forma(L, estrella_pts(140, 50, 26, 0.32, 4), 2.0), hexc("ffffff"), hexc("f0b040"), {"ancho_borde": 2.0, "mate": True}),
    ])
    # los stickers: una figurita con un corazón y la punta despegada
    out["stickers"] = _capas(L, [
        (forma(L, [(30, 30), (170, 30), (170, 128), (128, 170), (30, 170)], 16.0), hexc("ffffff"), hexc("c9b4ee"),
         {"ancho_borde": 4.0, "mate": True}),
        (forma(L, corazon_pts(96, 92, 44), 2.5), ROSA, ROSA_OSC, {"ancho_borde": 2.5}),
        (forma(L, [(170, 128), (128, 170), (132, 132)], 4.0), hexc("e9dcff"), hexc("b99ae6"), {"ancho_borde": 2.0, "mate": True}),
    ])
    # la goma
    out["goma"] = _capas(L, [
        (_rect(L, 34, 64, 166, 136, 15), hexc("8fe0f0"), hexc("3fb0d0"), {}),
        (_rect(L, 80, 64, 166, 136, 15), hexc("ff9ac4"), hexc("e0609a"), {}),
    ], giro=28)
    listas = {}
    for nombre, im in out.items():
        im = achicar(im, L, L)
        listas[f"maq_{nombre}"] = guardar(im, f"maq_{nombre}.png")
        # la versión apagada: en grises lilas y más transparente
        gris = im.convert("L").point(lambda v: round(150 + v * 0.38))
        ap = Image.merge("RGBA", (gris.point(lambda v: round(v * 0.97)), gris.point(lambda v: round(v * 0.94)), gris,
                                  im.getchannel("A").point(lambda v: round(v * 0.8))))
        listas[f"maq_{nombre}_gris"] = guardar(ap, f"maq_{nombre}_gris.png")
    return listas


# -------------------------------------------------------------------------------------------------------- todo
def main():
    hechas = {}
    for nombre, color in FICHAS.items():
        hechas[f"ficha_{nombre}"] = guardar(ficha(color), f"ficha_{nombre}.png")
        hechas[f"fichita_{nombre}"] = guardar(ficha(color, FICHITA), f"fichita_{nombre}.png")
    for nombre, color in REDONDOS.items():
        hechas[f"redondo_{nombre}"] = guardar(redondo(color), f"redondo_{nombre}.png")
    hechas.update({f"icono_{k}": v for k, v in iconos().items()})
    hechas.update(caramelos())
    hechas.update(pastillas())
    hechas.update(maquillajes())
    hechas.update(niveles())
    print(len(hechas), "piezas en", OUT)
    if "--hoja" in sys.argv:
        hoja(hechas, sys.argv[sys.argv.index("--hoja") + 1])


def hoja(piezas, destino):
    """Todas las piezas sobre el lila del home, para mirarlas (los íconos, sobre su botón)."""
    fondo = (236, 214, 252)
    filas, fila, ancho = [], [], 0
    orden = sorted(piezas, key=lambda n: (not n.startswith("ficha"), not n.startswith("redondo"), n.startswith("nivel"), n))
    for n in orden:
        im = piezas[n]
        if n.startswith("icono_"):
            base = piezas["redondo_violeta" if "off" not in n else "redondo_rosa"].resize((240, 240), Image.LANCZOS)
            ic = im.resize((round(base.width * 0.6),) * 2, Image.LANCZOS)
            base.alpha_composite(ic, ((base.width - ic.width) // 2, (base.height - ic.height) // 2 + 3))
            im = base
        if ancho + im.width > 2300:
            filas.append(fila)
            fila, ancho = [], 0
        fila.append(im)
        ancho += im.width + 12
    filas.append(fila)
    alto = sum(max(i.height for i in f) + 12 for f in filas) + 12
    sheet = Image.new("RGBA", (2330, alto), fondo + (255,))
    y = 12
    for f in filas:
        x = 12
        for im in f:
            sheet.alpha_composite(im, (x, y))
            x += im.width + 12
        y += max(i.height for i in f) + 12
    sheet.convert("RGB").save(destino, quality=92)
    print("hoja:", destino, sheet.size)


if __name__ == "__main__":
    main()
