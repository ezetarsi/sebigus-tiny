"""Los gráficos de la ficha de Google Play, en docs/play/ (requisitos leídos el 17/12/2026 en la ayuda de Play
Console, "Add preview assets to showcase your app"):

- icono_512.png: el ícono de la app, PNG de 32 bits de 512 x 512 (hasta 1024 KB). Sale de assets/brand/app_icon.png.
- portada_1024x500.png: el gráfico de funciones, PNG de 24 bits sin transparencia de 1024 x 500. Armado con las
  piezas de la marca que usa el home (assets/home/: el logo, el lema y la ilustración de Tiny de Diseño) sobre un
  degradé con los colores de la identidad. Lo importante va lejos de los bordes (Play los puede recortar).

    python tools/play_graficos.py

Las capturas de pantalla (docs/play/captura_*.png, 1080 x 1920) se sacan con el juego: ver CLAUDE.md.
"""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

RAIZ = Path(__file__).resolve().parent.parent
OUT = RAIZ / "docs" / "play"
K = 2   # se arma al doble y se achica


def hexc(s):
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def degrade(w, h):
    """Rosa arriba a la izquierda, lila al medio y turquesa abajo a la derecha."""
    a, b, c = hexc("fbc4e6"), hexc("e4d2fb"), hexc("b9ecf4")
    chico = Image.new("RGB", (64, 32))
    px = chico.load()
    for y in range(32):
        for x in range(64):
            t = min(1.0, max(0.0, (x / 63) * 0.72 + (y / 31) * 0.28))
            if t < 0.55:
                u = t / 0.55
                col = tuple(round(a[i] + (b[i] - a[i]) * u) for i in range(3))
            else:
                u = (t - 0.55) / 0.45
                col = tuple(round(b[i] + (c[i] - b[i]) * u) for i in range(3))
            px[x, y] = col
    return chico.resize((w, h), Image.BICUBIC)


def destello(d, cx, cy, r, alfa):
    """Una estrellita de cuatro puntas."""
    pts = []
    for i in range(8):
        import math
        ang = math.pi / 4 * i
        rr = r if i % 2 == 0 else r * 0.24
        pts.append((cx + rr * math.sin(ang), cy - rr * math.cos(ang)))
    d.polygon(pts, fill=(255, 255, 255, alfa))


def brillo(im, alfa_max, radio):
    """Un resplandor blanco con la forma de la imagen (para despegarla del fondo)."""
    a = im.getchannel("A").filter(ImageFilter.GaussianBlur(radio)).point(lambda v: min(255, round(v * alfa_max)))
    out = Image.new("RGBA", im.size, (255, 255, 255, 0))
    out.putalpha(a)
    return out


def portada():
    W, H = 1024 * K, 500 * K
    out = degrade(W, H).convert("RGBA")
    # destellos, siempre los mismos
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    azar = random.Random(7)
    for _ in range(46):
        x, y = azar.uniform(0, W), azar.uniform(0, H)
        r = azar.choice([7, 9, 12, 16, 22]) * K
        destello(d, x, y, r, azar.randint(120, 235))
    for _ in range(70):
        x, y = azar.uniform(0, W), azar.uniform(0, H)
        r = azar.uniform(1.5, 3.5) * K
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, azar.randint(110, 210)))
    out.alpha_composite(capa)
    # una luz suave detrás de Tiny
    luz = Image.new("L", (W, H), 0)
    ImageDraw.Draw(luz).ellipse([W * 0.52, H * 0.02, W * 1.02, H * 1.1], fill=150)
    luz = luz.filter(ImageFilter.GaussianBlur(70 * K))
    blanco = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    blanco.putalpha(luz)
    out.alpha_composite(blanco)
    # Tiny, a la derecha, apoyada en el borde de abajo
    tiny = Image.open(RAIZ / "assets/home/tiny.png").convert("RGBA")
    alto = round(H * 0.97)
    tiny = tiny.resize((round(tiny.width * alto / tiny.height), alto), Image.LANCZOS)
    tx, ty = W - tiny.width - round(18 * K), H - alto + round(22 * K)
    out.alpha_composite(tiny, (tx, ty))
    # el logo y el lema, a la izquierda
    logo = Image.open(RAIZ / "assets/home/logo.png").convert("RGBA")
    ancho = round(392 * K)
    logo = logo.resize((ancho, round(logo.height * ancho / logo.width)), Image.LANCZOS)
    lx, ly = round(40 * K), round(52 * K)
    out.alpha_composite(logo, (lx, ly))
    lema = Image.open(RAIZ / "assets/home/lema.png").convert("RGBA")
    ancho = round(366 * K)
    lema = lema.resize((ancho, round(lema.height * ancho / lema.width)), Image.LANCZOS)
    mx, my = lx + (logo.width - lema.width) // 2, ly + logo.height + round(10 * K)
    out.alpha_composite(lema, (mx, my))
    out = out.convert("RGB").resize((1024, 500), Image.LANCZOS)
    out.save(OUT / "portada_1024x500.png", optimize=True)
    return out


def icono():
    im = Image.open(RAIZ / "assets/brand/app_icon.png").convert("RGBA").resize((512, 512), Image.LANCZOS)
    im.save(OUT / "icono_512.png", optimize=True)
    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    i, p = icono(), portada()
    for nombre in ("icono_512.png", "portada_1024x500.png"):
        f = OUT / nombre
        print(nombre, Image.open(f).size, Image.open(f).mode, f.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
