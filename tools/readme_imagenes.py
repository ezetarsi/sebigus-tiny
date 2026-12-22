# -*- coding: utf-8 -*-
"""Arma las imagenes del README en docs/readme/ a partir de capturas del juego.

    python tools/readme_imagenes.py <carpeta de capturas>

Hace las capturas sueltas (JPG), la portada, la hoja de la interfaz (con las piezas de assets/ui/) y el GIF de la
Carrera. Las capturas se sacan antes con el juego, de a una y en 20:9 (--resolution 477x1061 --shot=<carpeta>/<nombre>.png
--wait=<segundos>); los nombres son las claves de SUELTAS. Las del 15/12/2026 (build 0.25.1):

    menu           --scene=menu                                              (espera 5)
    memo_niveles   --scene=memotest                                          (4)
    memo_juego     --scene=memotest --level=2 --autoplay=3 --peek            (7)
    memo_festejo   --scene=memotest --level=0 --autoplay=4 --skin=lucy       (13)
    puzzle_cual    --scene=puzzle --level=2 --cual                           (4)
    puzzle_juego   --scene=puzzle --level=2 --autoplay=7 --imagen=tiny_sirena (7)
    puzzle_final   --scene=puzzle --level=1 --autoplay=30                    (14)
    maq_elegir     --scene=makeup --elegir                                   (6)
    maq_guia       --scene=makeup --tiny=lucy --autoplay=14                  (16; desde el 22/12/2026: el piloto que
                   pinta de a poco y tiñe por mechones; antes, --autoplay=9 con espera 10)
    maq_libre      --scene=makeup --look=color --autoplay=4 --accesorio=vincha (13)
    maq_cuerpo     --scene=makeup --look=adventure --grupo=ropa              (7)
    car_selector   --scene=carrera                                           (8)
    car_llegada    --scene=carrera --level=0 --autoplay=1 --avanza=214 --skin=color (12)
    car_parque     --scene=carrera --level=0 --autoplay=1 --skin=adventure   (7.5)
    car_playa      --scene=carrera --level=1 --autoplay=1 --skin=lucy        (10)
    car_dulces     --scene=carrera --level=2 --autoplay=1 --skin=color       (10)
    car_nieve      --scene=carrera --level=3 --autoplay=1 --skin=galaxia     (9)
    car_cruce      lo mismo, con espera 10 (el cruce del trineo)
    car_bosque     --scene=carrera --level=1 --lugar=bosque --autoplay=1 --skin=bailarina (10)
    car_mar        --scene=carrera --level=1 --lugar=mar --autoplay=1 --skin=adventure (10)
    car_show       --scene=carrera --level=1 --lugar=pop --autoplay=1 --skin=lucy (10)
    gif/g_NNN.png  --scene=carrera --level=2 --autoplay=1 --skin=lucy --frames=48 --every=0.07
                   --shot=<carpeta>/gif/g.png                                (6)
"""
import glob
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(os.sep, "/") + "/"
S = (sys.argv[1] if len(sys.argv) > 1 else ".").replace(os.sep, "/").rstrip("/") + "/"
OUT = RAIZ + "docs/readme/"
UI = RAIZ + "assets/ui/"
os.makedirs(OUT, exist_ok=True)

SUELTAS = {
    "menu": "inicio",
    "memo_niveles": "memotest_niveles",
    "memo_juego": "memotest_juego",
    "memo_festejo": "memotest_festejo",
    "puzzle_cual": "rompecabezas_elegir",
    "puzzle_juego": "rompecabezas_juego",
    "puzzle_final": "rompecabezas_final",
    "maq_elegir": "maquillaje_elegir",
    "maq_guia": "maquillaje_guia",
    "maq_libre": "maquillaje_libre",
    "maq_cuerpo": "maquillaje_cuerpo",
    "car_selector": "carrera_niveles",
    "car_llegada": "carrera_llegada",
    "car_parque": "carrera_parque",
    "car_playa": "carrera_playa",
    "car_dulces": "carrera_dulces",
    "car_nieve": "carrera_nieve",
    "car_cruce": "carrera_cruce",
    "car_bosque": "carrera_bosque",
    "car_mar": "carrera_mar",
    "car_show": "carrera_show",
}

def sueltas():
    total = 0
    for a, b in SUELTAS.items():
        if not os.path.exists(S + a + ".png"):
            print("falta", a + ".png")
            continue
        im = Image.open(S + a + ".png").convert("RGB")
        im.save(OUT + b + ".jpg", quality=90, optimize=True)
        total += os.path.getsize(OUT + b + ".jpg")
    print("sueltas:", len(SUELTAS), total // 1024, "KB")


def fondo(w, h, colores=((250, 206, 233), (216, 192, 250), (180, 232, 243))):
    """Degradé diagonal suave, hecho chico y agrandado."""
    n = 48
    chico = Image.new("RGB", (n, n))
    px = chico.load()
    a, b, c = colores
    for y in range(n):
        for x in range(n):
            t = (x + y) / (2.0 * (n - 1))
            if t < 0.5:
                k = t / 0.5
                col = [a[i] + (b[i] - a[i]) * k for i in range(3)]
            else:
                k = (t - 0.5) / 0.5
                col = [b[i] + (c[i] - b[i]) * k for i in range(3)]
            px[x, y] = tuple(int(round(v)) for v in col)
    return chico.resize((w, h), Image.BICUBIC).convert("RGBA")


def destellos(lienzo, cuantos, semilla=7):
    """Estrellitas de cuatro puntas, blancas y suaves."""
    rnd = random.Random(semilla)
    capa = Image.new("RGBA", lienzo.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    w, h = lienzo.size
    for _ in range(cuantos):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        r = rnd.uniform(5, 15)
        a = int(rnd.uniform(90, 190))
        f = r * 0.22
        d.polygon([(x, y - r), (x + f, y - f), (x + r, y), (x + f, y + f),
                   (x, y + r), (x - f, y + f), (x - r, y), (x - f, y - f)], fill=(255, 255, 255, a))
    lienzo.alpha_composite(capa.filter(ImageFilter.GaussianBlur(0.6)))


def redonda(w, h, radio):
    m = Image.new("L", (w * 3, h * 3), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 3 - 1, h * 3 - 1), radio * 3, fill=255)
    return m.resize((w, h), Image.LANCZOS)


def tarjeta(nombre, alto, radio=30, borde=6):
    """Una captura con puntas redondas y marco blanco. Devuelve la tarjeta y su máscara."""
    im = Image.open(S + nombre + ".png").convert("RGBA")
    im = im.resize((round(im.width * alto / im.height), alto), Image.LANCZOS)
    w, h = im.size
    im.putalpha(redonda(w, h, radio))
    W, H = w + 2 * borde, h + 2 * borde
    mascara = redonda(W, H, radio + borde)
    marco = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    marco.putalpha(mascara)
    marco.alpha_composite(im, (borde, borde))
    return marco, mascara


def pegar_con_sombra(lienzo, pieza, mascara, x, y, color=(110, 70, 165), fuerza=120, blur=18, baja=14):
    margen = blur * 3
    sombra = Image.new("RGBA", (pieza.width + 2 * margen, pieza.height + 2 * margen), (0, 0, 0, 0))
    lleno = Image.new("RGBA", pieza.size, color + (fuerza,))
    lleno.putalpha(mascara.point(lambda v: v * fuerza // 255))
    sombra.alpha_composite(lleno, (margen, margen))
    sombra = sombra.filter(ImageFilter.GaussianBlur(blur))
    lienzo.alpha_composite(sombra, (x - margen, y - margen + baja))
    lienzo.alpha_composite(pieza, (x, y))


def portada():
    orden = ["memo_juego", "puzzle_juego", "menu", "maq_libre", "car_dulces"]
    baja = [34, 12, 0, 12, 34]
    alto = 640
    piezas = [tarjeta(n, alto) for n in orden]
    ancho = piezas[0][0].width
    sep, mx, my = 34, 66, 58
    W = len(piezas) * ancho + (len(piezas) - 1) * sep + 2 * mx
    H = piezas[0][0].height + 2 * my + max(baja)
    lienzo = fondo(W, H)
    destellos(lienzo, 46)
    x = mx
    for (pieza, mascara), dy in zip(piezas, baja):
        pegar_con_sombra(lienzo, pieza, mascara, x, my + dy)
        x += ancho + sep
    lienzo.convert("RGB").save(OUT + "portada.jpg", quality=90, optimize=True)
    print("portada:", (W, H), os.path.getsize(OUT + "portada.jpg") // 1024, "KB")


def pieza(nombre, lado):
    im = Image.open(UI + nombre + ".png").convert("RGBA")
    k = lado / float(max(im.size))
    return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)


def con_dibujo(base, dibujo, lado, parte, sube=0.0):
    b = pieza(base, lado)
    d = pieza(dibujo, round(lado * parte))
    b.alpha_composite(d, ((b.width - d.width) // 2, (b.height - d.height) // 2 - round(lado * sube)))
    return b


def interfaz():
    filas = []
    fichas = ["rosa", "turquesa", "violeta", "lila"]
    f1 = [con_dibujo("ficha_" + c, "nivel_memotest_%d" % i, 172, 0.62, 0.05) for i, c in enumerate(fichas)]
    f1 += [con_dibujo("ficha_" + c, "nivel_puzzle_%d" % i, 172, 0.62, 0.05)
           for i, c in enumerate(["amarillo", "verde", "coral", "blanco"])]
    filas.append((f1, 22))
    botones = [("violeta", "volver"), ("rosa", "grid"), ("turquesa", "replay"), ("rosa", "next"),
               ("violeta", "home"), ("amarillo", "trofeo"), ("lila", "music"), ("verde", "ok"),
               ("coral", "borrar"), ("turquesa", "mundo")]
    filas.append(([con_dibujo("redondo_" + c, "icono_" + i, 132, 0.5) for c, i in botones], 20))
    productos = ["labial", "pelo", "sombra", "delineador", "mascara", "rubor", "brillitos", "stickers", "brillos",
                 "goma"]
    filas.append(([con_dibujo("redondo_blanco", "maq_" + p, 132, 0.62) for p in productos], 20))
    chicas = ["estrella", "estrella_vacia", "corazon", "corazon_vacio", "moneda", "corona", "bandera", "reloj",
              "infinito", "flecha"]
    filas.append(([pieza(c, 96) for c in chicas], 40))
    my, entre = 46, 30
    W = 1580
    H = 2 * my + sum(max(p.height for p in f) for f, _ in filas) + entre * (len(filas) - 1)
    lienzo = fondo(W, H, ((246, 226, 246), (233, 222, 250), (222, 240, 248)))
    y = my
    for fila, sep in filas:
        ancho = sum(p.width for p in fila) + sep * (len(fila) - 1)
        alto = max(p.height for p in fila)
        x = (W - ancho) // 2
        for p in fila:
            lienzo.alpha_composite(p, (x, y + (alto - p.height) // 2))
            x += p.width + sep
        y += alto + entre
    lienzo.convert("RGB").save(OUT + "interfaz.jpg", quality=90, optimize=True)
    print("interfaz:", (W, H), os.path.getsize(OUT + "interfaz.jpg") // 1024, "KB")


def gif(ancho=270, ms=80, desde=6):
    """Sin tramado (pesa bastante menos y los cielos se ven bien) y sin los primeros cuadros, en linea recta."""
    files = sorted(glob.glob(S + "gif/g_*.png"))[desde:]
    if not files:
        print("gif: no hay cuadros en", S + "gif/")
        return
    ims = [Image.open(f).convert("RGB") for f in files]
    alto = round(ims[0].height * ancho / ims[0].width)
    chicas = [im.resize((ancho, alto), Image.LANCZOS) for im in ims]
    # una sola paleta para todos los cuadros: los colores no bailan de un cuadro al otro
    mosaico = Image.new("RGB", (ancho * 4, alto))
    for k in range(4):
        mosaico.paste(chicas[min(len(chicas) - 1, k * len(chicas) // 4 + 3)], (k * ancho, 0))
    paleta = mosaico.quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    cuadros = [im.quantize(palette=paleta, dither=Image.Dither.NONE) for im in chicas]
    cuadros[0].save(OUT + "carrera_dulces.gif", save_all=True, append_images=cuadros[1:], duration=ms, loop=0,
                    optimize=False)
    print("gif:", len(cuadros), (ancho, alto), os.path.getsize(OUT + "carrera_dulces.gif") // 1024, "KB")


if __name__ == "__main__":
    sueltas()
    portada()
    interfaz()
    gif()
