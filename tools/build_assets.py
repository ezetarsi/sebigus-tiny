"""Prepara los recursos del juego a partir de los originales de art_source/.

Uso:
  python tools/build_assets.py --sync   # copia a art_source/ los originales que usa el juego
  python tools/build_assets.py          # genera assets/ desde art_source/

Orígenes de los originales:
- Diseño (Sebigus):      H:\\z.Eze Tarsi\\TINY_APP\\          -> art_source/diseno/
- Referencias de marca:  C:\\odoo19\\entregas\\tiny_referencias\\ -> art_source/referencias/

Salida en assets/ (lo que importa Godot):
- brand/tiny_logo.png, brand/tiny_world.png, brand/app_icon*.png (ícono y adaptativo de Android)
- brand/boot_splash.png y brand/splash_bg.jpg (imagen de arranque y fondo de la pantalla de inicio)
- backgrounds/<id>.jpg   fondos verticales de Diseño, a 1080 px de ancho
- cards/<ícono>.png      cartas del memotest (íconos de Diseño que eligió Ezequiel), recortados y centrados, con pérdida
- memotest/dorso_<color>.jpg  el dorso de las cartas (diseño que mandó Ezequiel), uno del color de cada nivel
- audio/musica/menu.mp3, juego.mp3  la canción (inicio y menú) y la instrumental (jugando)
- dolls/<id>.png         muñecas recortadas (fotos de producto con fondo blanco)
- puzzle/<id>.png        ilustraciones para el rompecabezas (sin el logo), a 1200 px de ancho, con pérdida
- audio/voz/<id>.mp3     frases de la voz (originales en art_source/voz; guion en VOZ_GUION)
La música y los efectos los genera tools/make_audio.py.
"""
import base64
import colorsys
import hashlib
import io
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import unicodedata
from array import array
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

import rasgos   # (tools/rasgos.py: los rasgos de la cara de los modelos de Meshy)

Image.MAX_IMAGE_PIXELS = None  # las ilustraciones de Diseño son enormes

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "art_source"
OUT = ROOT / "assets"
DESIGN_DIR = Path(r"H:\z.Eze Tarsi\TINY_APP")
REF_DIR = Path(r"C:\odoo19\entregas\tiny_referencias")

# id -> archivo dentro de art_source/diseno
BACKGROUNDS = {
    "nubes": "RECURSOS WEB/FONDOS-01.jpg",
    "estrellas": "RECURSOS WEB/FONDOS-02.jpg",
}
# Rompecabezas: las ilustraciones SIN el logo de Tiny (carpeta "Tiny Sin logo" de Diseño, 25/11/2026; Ezequiel: "todos
# los puzzles nuevos que no tienen el Tiny en su diseño"). Son las mismas 11 de PUZZLE/TINY_*.jpg, que llevan el logo
# arriba, pero vienen numeradas: el id dice cuál es cada una (si Diseño las renumera, hay que mirar esta tabla).
PUZZLES = {
    "tiny_fashion": "PUZZLE/Tiny Sin logo/1.png",
    "tiny_mama": "PUZZLE/Tiny Sin logo/2.png",
    "tiny_pastelera": "PUZZLE/Tiny Sin logo/3.png",
    "tiny_sirena": "PUZZLE/Tiny Sin logo/4.png",
    "tiny_y_su_cachorro": "PUZZLE/Tiny Sin logo/5.png",
    "tiny_danza": "PUZZLE/Tiny Sin logo/6.png",
    "tiny_en_el_parque": "PUZZLE/Tiny Sin logo/7.png",
    "tiny_en_la_playa": "PUZZLE/Tiny Sin logo/8.png",
    "tiny_en_su_cuarto": "PUZZLE/Tiny Sin logo/9.png",
    "tiny_vaquera": "PUZZLE/Tiny Sin logo/10.png",
    "tiny_estrella_pop": "PUZZLE/Tiny Sin logo/11.png",
}
PUZZLE_W = 1200         # ancho en el juego (en el celular el tablero mide unos 1.020 px de ancho)
PUZZLE_QUALITY = 0.95   # calidad con la que Godot las importa (WebP con pérdida)
# El fondo del Maquillaje sale de la ilustración del cuarto CON el logo, la de siempre: room_background() le borra el
# logo y la Tiny dibujada con medidas tomadas sobre esa imagen.
ROOM_SRC = "PUZZLE/TINY_EN SU CUARTO.jpg"
# Referencias para el modelo 3D de Tiny (no van al juego; ver tools/tiny_views.py)
TINY_3D = ["RECURSOS WEB/FICHA_TÉCNICA_TINY_B.jpg"]
# Diseño del home (se separa en capas animadas con tools/home_layers.py)
HOME = ["RECURSOS WEB/PAGINA INICIO.jpg"]

# Cartas del memotest: las que eligió Ezequiel ("Definido", 12/11/2026): 22 íconos de Diseño (PNG con transparencia
# de 2000 px, de la carpeta de íconos de las muñecas: X:\DISEÑO Y COMUNICACIÓN\TINY\TINY MUÑECAS\RECURSOS\ASSETS\
# PNG + PSD EDITABLES en su PC). --sync los copia achicados a 1024 px a art_source/memotest/; el juego los usa
# recortados a su contenido y centrados en un cuadrado de MEMO_SIZE px (assets/cards/<ícono>.png, que Godot importa
# con pérdida: unos 15 KB cada uno; sin pérdida serían 53).
MEMO_DIR = Path(r"C:\Users\Ezequiel Tarsitano\Downloads\Definido")
MEMO_SIZE = 320
MEMO_QUALITY = 0.85   # calidad de la compresión con pérdida al importar en Godot
ROPA_DIR = Path(r"H:\z.Eze Tarsi\TINY_APP\RECURSOS WEB")   # los 16 looks de Diseño (Tiny de cuerpo entero con distintas prendas)
ROPA_QUALITY = 0.88
# Dorso de las cartas: el diseño que mandó Ezequiel por el chat (12/11/2026; rosa con trazos y garabatos y el logo de
# Tiny en el medio, 1552x2000, la proporción de las cartas). Guardado en art_source/diseno/ (no está en TINY_APP).
MEMO_BACK = "memotest_dorso.webp"
MEMO_BACK_W = 560     # px de ancho en el juego (las cartas miden hasta 400)
# Una variante por nivel (pedido de Ezequiel): el fondo pasa al color del nivel y el logo queda igual (el rosa es el
# original). Colores de scripts/ui/ui.gd.
MEMO_BACK_COLORS = {"turquesa": "3fc4ba", "rosa": None, "violeta": "9566d6", "lila": "b995f0"}
MEMO_BACK_PINK = "f26fb5"   # el rosa del juego: el fondo del diseño se lleva a cada color en relación con este
# Música (de Ezequiel, 12/11/2026): la cantada en el inicio y el menú, la instrumental mientras se juega.
MUSIC = {"menu": Path(r"C:\Users\Ezequiel Tarsitano\Downloads\Versión antigüa - Nuestra revolución (1).mp3"),
         "juego": Path(r"C:\Users\Ezequiel Tarsitano\Downloads\Version instrumental.mpeg")}   # es un MP3

# id -> foto de producto con fondo blanco
DOLLS = {
    "fantasy_azul": "TINY SWEET/57535 - MUÑECA TINY SWEET FANTASY CON SONIDO 30 CM 6 MODELOS.jpg",
    "sweet_arcoiris": "TINY SWEET/57534 - MUÑECA TINY SWEET CON SONIDO 30 CM 4 MODELOS.jpg",
    "rainbow_lila": "TINY RAINBOW/57271 - MUÑECA TINY RAINBOW 26 CM.jpg",
    "rainbow_aqua": "TINY RAINBOW/57274 - MUÑECA TINY RAINBOW 25 CM.jpg",
    "doll_mono": "TINY DOLL/57537 - MUÑECA TINY DOLL 32 CM.jpg",
}
LOGOS = ["tiny_logo_rosa_turquesa_710px.png", "tiny_world_450px.png"]
SPLASH_LOGO = ((540, 820), 720)  # centro y ancho del logo en la pantalla de inicio (1080x1920)

# Tiny 3D (calco de la ficha, ver tools/tiny3d/): texturas de cada vista y zonas de maquillaje.
CALCO = SRC / "tiny3d" / "busto"
CALCO_VIEWS = ["frente", "perfil_der", "perfil_izq"]
# Rasgos en la vista de frente del busto (px): centro de cada ojo, boca, mejillas y cara.
MAKEUP_EYES = ((415, 300), (565, 300))
MAKEUP_MOUTH = (490, 422)
MAKEUP_CHEEKS = ((360, 348), (620, 350))
MAKEUP_FACE = (490, 355)
# Ojos en la vista de frente del busto (px), medidos a mano sobre una grilla: línea de arriba de
# la abertura (donde nacen las pestañas) y línea de abajo, de la punta de afuera a la de adentro.
EYE_UPPER = [
    [(366, 300), (380, 287), (398, 277), (418, 272), (436, 277), (447, 292), (452, 312)],
    [(622, 298), (612, 287), (598, 279), (580, 275), (560, 278), (542, 288), (532, 302)],
]
EYE_LOWER = [
    [(366, 300), (372, 311), (384, 321), (402, 327), (422, 328), (440, 324), (452, 312)],
    [(622, 298), (613, 312), (596, 323), (576, 327), (556, 324), (541, 315), (532, 302)],
]
EYE_TAIL = 18                         # px de colita de las pestañas afuera de la punta del ojo
MOUTH_CORNERS = ((432, 411), (549, 410))  # comisuras (px)
# Recortes de la vista de frente (x0, y0, x1, y1) con los mapas del parpadeo y de la boca que habla.
OJOS_RECT = (326, 232, 676, 346)
BOCA_RECT = (418, 384, 562, 474)


def _lum(p) -> float:
    return (0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2]) / 255


# Cómo se reconoce cada cosa por su color en la vista de frente (sRGB 0-255).
CALCO_FACE = {
    "eyes": MAKEUP_EYES, "mouth": MAKEUP_MOUTH, "cheeks": MAKEUP_CHEEKS, "face": MAKEUP_FACE,
    "upper": EYE_UPPER, "lower": EYE_LOWER, "tail": EYE_TAIL, "corners": MOUTH_CORNERS,
    "ojos_rect": OJOS_RECT, "boca_rect": BOCA_RECT,
    "skin": lambda p: p[0] > 190 and p[1] > 130 and p[2] > 110 and 18 < p[0] - p[1] < 75 and p[1] >= p[2]
    and min(p) < 240,
    "lip": lambda p: p[0] > 170 and p[0] - p[1] > 72 and p[1] - p[2] < 22,
    "lid": lambda p: p[0] > 170 and 10 < p[0] - p[1] < 80 and _lum(p) > 0.5,   # piel arriba de las pestañas
    "hair": lambda p: p[0] > 110 and p[1] - p[2] > 26 and p[0] - p[2] > 40,
}
# Meshy 3 con mechones (el modelo del Maquillaje del juego): su vista de frente la hace tools/tiny3d/meshy_busto.py,
# alineada con la ficha (los ojos en el mismo lugar), sin luz. Ahí se midió (scratchpad meshy_medir.py): ojos = la
# abertura (blanco del ojo + iris azul) de la punta de afuera a la de adentro; boca = labios por color, comisuras en
# las puntas de la línea entre los labios; mejillas = el rubor pintado. Su piel es más rosada que la de la ficha
# (base 251,185,173; rubor 254,153,149) y los labios coral (253,130,122); el pelo sale de la máscara pelo.png.
MESHY = SRC / "tiny3d" / "meshy" / "busto"
MESHY_FACE = dict(CALCO_FACE)
MESHY_FACE.update({
    "mouth": (492, 415), "cheeks": ((368, 346), (614, 346)), "corners": ((440, 404), (544, 403)),
    # medidas justo en el borde del blanco, agrandadas 1-2 px (las puntas afuera, la línea de abajo más abajo): si
    # no, con el párpado cerrado queda un hilito blanco alrededor (el borde suavizado del ojo)
    # 13 puntos por línea (con 7, en la punta de afuera la curva del ojo quedaba afuera de la recta)
    "upper": [[(374, 296), (382, 283), (388, 280), (394, 277), (400, 275), (406, 279), (412, 277), (419, 276),
               (425, 278), (431, 281), (437, 287), (443, 295), (452, 312)],
              [(608, 296), (600, 283), (594, 280), (588, 277), (582, 275), (576, 277), (570, 275), (565, 277),
               (559, 277), (553, 281), (547, 285), (541, 293), (532, 310)]],
    "lower": [[(374, 296), (382, 310), (388, 316), (394, 319), (400, 321), (406, 322), (412, 324), (419, 324),
               (425, 324), (431, 324), (437, 322), (443, 320), (452, 312)],
              [(608, 296), (600, 311), (594, 317), (588, 319), (582, 320), (576, 322), (570, 324), (565, 324),
               (559, 324), (553, 323), (547, 322), (541, 320), (532, 310)]],
    "tail": 26,                # la colita de pestañas de Meshy es más larga y más alta que la de la ficha
    "lash_limit": (8, 34),
    "lash_lum": 0.45,          # sus pestañas son trazos sueltos, con huecos más claros entre uno y otro
    "lash_gap": 5,
    "skin": lambda p: p[0] > 200 and 45 <= p[0] - p[1] <= 108 and -4 <= p[1] - p[2] <= 24,
    "lip": lambda p: p[0] > 200 and p[0] - p[1] >= 112 and p[1] - p[2] < 20,
    # párpado cerrado: piel clara de arriba de las pestañas (sin el pliegue más oscuro ni el pelo de al lado)
    "lid": lambda p: p[0] > 200 and 40 < p[0] - p[1] < 110 and p[1] - p[2] < 22 and _lum(p) > 0.62,
    "hair": None,
    "not_hair": [(413, 237, 50, 17), (557, 237, 48, 17)],   # las cejas (en la máscara del pelo salen como pelo)
})
# Meshy 4: el modelo que hizo Ezequiel en la página de Meshy (13/11/2026: "es la Tiny más linda"). De pie, con los
# brazos al costado; su vista de frente la hace meshy_busto.py con TINY_MODELO=4, alineada igual (los ojos donde los
# de la ficha). Medido igual que Meshy 3 (scratchpad v10/medir4.py). Los ojos son más grandes y redondos, con una
# franja negra de pestañas arriba; la pupila llega hasta las pestañas y es igual de oscura (en sus columnas el borde
# de arriba se toma de las columnas de cada lado). Piel 250,178,166; rubor 254,157,152; labios 254,128,124 (con
# borde suave); el párpado, arriba de las pestañas, es más rosado (233,136,127).
MESHY4 = SRC / "tiny3d" / "meshy4" / "busto"
MESHY4_FACE = dict(MESHY_FACE)
MESHY4_FACE.update({
    # (los ojos: el centro de cada iris; la boca y las comisuras: las de los labios rehechos con la forma de la ficha,
    # tools/rasgos.py)
    "eyes": ((415.7, 296.0), (562.5, 295.8)), "mouth": (490, 408), "cheeks": ((368, 347), (612, 345)),
    "corners": ((432, 397), (547, 397)),
    # El recorte de la boca, más alto que el de los otros modelos (su boca está más arriba): al hablar, la piel de
    # arriba del labio se corre hasta 32 px arriba de la línea y con el recorte de siempre (desde la fila 384) ese
    # corrimiento se cortaba en seco debajo de la nariz. Y el mapa de la boca, con la línea fina (mouth_params).
    "boca_rect": (418, 372, 562, 476),
    "mouth_fine": True,
    "lip": lambda p: p[0] > 165 and p[0] - p[1] >= 98 and p[1] - p[2] < 26,
    # Las líneas de la abertura de cada ojo salen de tools/rasgos.py (la del ojo izquierdo es el espejo de la del
    # derecho; los ojos de adentro se dibujan de nuevo con esa forma), con la punta de adentro roma y un poco más
    # allá para el parpadeo (blink_lines).
    "upper": rasgos.blink_lines("4")[0],
    "lower": rasgos.blink_lines("4")[1],
    "tail": 24,
    "lash_limit": (10, 34),
    "lash_lum": 0.58,          # las pestañas de la punta de afuera son pelitos sueltos, más claros que la franja
    "lash_gap": 3,
    "lid": lambda p: p[0] > 200 and 40 < p[0] - p[1] < 112 and p[1] - p[2] < 22 and _lum(p) > 0.6,
    # El párpado cerrado, de un solo color por ojo: el de las columnas del medio (cerca del mechón que cae junto al
    # ojo izquierdo salía pardo) mezclado con la piel de la cara (la piel de arriba de las pestañas es un rosado
    # bastante más oscuro: el párpado entero de ese color era un parche).
    "lid_center": True,
    "lid_mix": (0.45, (250, 178, 166)),
    # El párpado baja desde justo arriba de la franja de pestañas dibujada (rasgos.lid_top; pasando la punta de
    # afuera se afina): el borde baja parejo. Buscando lo oscuro, como en los otros modelos, el borde saltaba donde
    # empiezan las pestañas largas de la punta de afuera. Esas pestañas se esfuman aparte al cerrar el ojo
    # (wing_cover: van en la transparencia de parpados.png).
    "lid_top": lambda i, x, out: rasgos.lid_top("4", i, x) if out <= 0 else max(1.5, 4.0 - 0.15 * out),
    "wing": True,
    "wing_s": 0.8,             # (las cortitas y tenues llegan hasta pasado el medio del párpado)
    "not_hair": [],            # (sus cejas no salen en la máscara del pelo)
    # El juego dibuja lo de adentro de los ojos con ojos_color.png: los ojos vistos de frente, agrandados (más
    # nítidos que la textura) y con los iris dibujados de nuevo a ese tamaño (tools/rasgos.py: círculos perfectos
    # con el perfil de color del iris de la ficha y los reflejos).
    "eyes_sharp": "4",         # (el modelo de tools/rasgos.py del que salen los iris)
})
# Los modelos de Meshy del juego: carpeta de assets/models/ -> de dónde salen sus vistas, cómo se mide su cara, el
# .glb original (para rehacer el relleno de la textura) y las piezas aparte que usan la misma textura.
MESHY_MODELS = {
    "tiny_meshy": {"vistas": MESHY, "face": MESHY_FACE, "original": SRC / "tiny3d" / "meshy" / "tiny_meshy3.glb",
                   "extra": ("tiny_piernas.glb",)},
    "tiny_meshy4": {"vistas": MESHY4, "face": MESHY4_FACE, "original": SRC / "tiny3d" / "meshy4" / "tiny_meshy4.glb",
                    "extra": ()},
}
# Fondo del Maquillaje (coordenadas en la ilustración "Tiny en su cuarto" a 1200 px de ancho):
# contorno de la Tiny dibujada (se borra), luces extra y recorte vertical.
ROOM_TINY = [(425, 430), (880, 430), (905, 640), (940, 980), (950, 1100), (900, 1260), (900, 1730),
             (700, 1730), (650, 1420), (540, 1300), (440, 1190), (420, 900)]
ROOM_BOKEH = [(560, 120, 18, (255, 214, 150)), (760, 95, 15, (255, 205, 140)), (300, 560, 22, (255, 190, 220)),
              (1040, 500, 20, (255, 220, 160)), (210, 980, 26, (255, 180, 210)), (1080, 940, 24, (230, 190, 255))]
ROOM_CROP = (237, 0, 1137, 1600)  # centrado donde estaba la Tiny dibujada (la tapa la Tiny 3D)

# Guion de la voz: archivo en art_source/voz/<id>.mp3 -> frase. Si se graba una voz real,
# basta con dejar cada frase con el mismo nombre de archivo.
VOZ_GUION = {
    "hola": "¡Hola! ¿A qué jugamos?",
    "memotest": "¡Memotest!",
    "rompecabezas": "¡Rompecabezas!",
    "pronto": "¡Muy pronto!",
    "cuantas_cartas": "¿Cuántas cartas querés?",
    "cuantas_piezas": "¿Cuántas piezas querés?",
    "facil": "Fácil",
    "medio": "Medio",
    "dificil": "Difícil",
    "experta": "Experta",
    "memo_inicio": "¡Encontrá los pares!",
    "puzzle_inicio": "¡Armá el rompecabezas!",
    "bien_1": "¡Bien!",
    "bien_2": "¡Genial!",
    "bien_3": "¡Eso!",
    "bien_4": "¡Qué lindo!",
    "casi": "¡Casi! Probá otra vez.",
    "memo_gane": "¡Muy bien! ¡Encontraste todos los pares!",
    "puzzle_gane": "¡Lo armaste! ¡Sos genial!",
    "otra_vez": "¿Jugamos otra vez?",
    # Maquillaje: habla Tiny (se le mueve la boca)
    "maq_hola": "¡Hola! ¿Me maquillás?",
    "maq_labial": "¡Me encanta este labial!",
    "maq_sombra": "¡Qué linda sombra!",
    "maq_ojos": "¡Mirá mis pestañas!",
    "maq_rubor": "¡Ay, me pongo coloradita!",
    "maq_pelo": "¡Mi pelo de colores!",
    "maq_brillitos": "¡Brillitos, brillitos!",
    "maq_stickers": "¡Me encantan los stickers!",
    "maq_accesorio": "¿Cómo me queda?",
    "maq_cosquillas": "¡Jiji! ¡Me hacés cosquillas!",
    "maq_otro": "¿Qué me ponemos ahora?",
    "maq_lista": "¡Quedé hermosa! ¡Gracias!",
}

KEY = (255, 0, 255)


def sync() -> None:
    """Copia a art_source/ solo los originales que usa el juego."""
    pairs = [(DESIGN_DIR / f, SRC / "diseno" / f)
             for f in [*BACKGROUNDS.values(), *PUZZLES.values(), ROOM_SRC, *TINY_3D, *HOME]]
    pairs += [(src, SRC / "musica" / f"{mid}.mp3") for mid, src in MUSIC.items()]
    pairs += [(REF_DIR / "logos" / f, SRC / "referencias" / "logos" / f) for f in LOGOS]
    pairs += [(REF_DIR / "productos" / f, SRC / "referencias" / "productos" / f) for f in DOLLS.values()]
    pairs += [(ROPA_DIR / f, SRC / "ropa" / f) for f in sorted(p.name for p in ROPA_DIR.glob("*.png"))]
    for src, dst in pairs:
        if dst.exists() and dst.stat().st_size == src.stat().st_size:
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        print("copiado", dst.relative_to(ROOT))
    n = 0
    for f in memo_icons():
        dst = SRC / "memotest" / f"{slug(f.stem)}.png"
        if dst.exists():
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        im = Image.open(f)
        im.thumbnail((1024, 1024), Image.LANCZOS)
        im.save(dst, optimize=True)
        n += 1
    print(n, "cartas del memotest copiadas")
    (SRC / ".gdignore").touch()  # que Godot no importe los originales


def slug(name: str) -> str:
    """Nombre de archivo sin tildes ni símbolos: "MAMÁ" -> "mama", "#fyp" -> "fyp"."""
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def memo_icons() -> list:
    """Las cartas que eligió Ezequiel (los PNG de la carpeta)."""
    if not MEMO_DIR.exists():
        print("no está la carpeta de cartas del memotest:", MEMO_DIR)
        return []
    return sorted(MEMO_DIR.glob("*.png"))


def memo_card(src: Path) -> Image.Image:
    """Ícono del memotest recortado a su contenido y centrado en un cuadrado, con un poco de aire."""
    im = Image.open(src).convert("RGBA")
    im = im.crop(im.getbbox())
    side = int(max(im.size) * 1.06)
    sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    sq.paste(im, ((side - im.width) // 2, (side - im.height) // 2), im)
    return sq.resize((MEMO_SIZE, MEMO_SIZE), Image.LANCZOS)


def memo_backs() -> dict:
    """Nivel -> dorso. El logo es lo que encierra su borde turquesa (el fondo se rellena desde los bordes de la
    imagen sin cruzar lo turquesa); el fondo cambia de tono y se le ajustan saturación y brillo según cómo es el
    color del nivel respecto del rosa del juego (así los trazos claros siguen siendo claros)."""
    def hsv(p):
        return colorsys.rgb_to_hsv(*(c / 255 for c in p))

    im = Image.open(SRC / "diseno" / MEMO_BACK).convert("RGB")
    im = im.resize((MEMO_BACK_W, round(MEMO_BACK_W * im.height / im.width)), Image.LANCZOS)
    w, h = im.size
    px = im.load()
    turq = Image.new("L", im.size, 0)
    tp = turq.load()
    for y in range(h):
        for x in range(w):
            hh, ss, _ = hsv(px[x, y])
            if 0.42 < hh < 0.58 and ss > 0.12:
                tp[x, y] = 255
    for corner in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        if turq.getpixel(corner) == 0:
            ImageDraw.floodfill(turq, corner, 128)
    bg = turq.load()
    base = hsv(tuple(int(MEMO_BACK_PINK[i:i + 2], 16) for i in (0, 2, 4)))
    out = {}
    for name, hexc in MEMO_BACK_COLORS.items():
        if hexc is None:
            out[name] = im
            continue
        t = hsv(tuple(int(hexc[i:i + 2], 16) for i in (0, 2, 4)))
        v2 = im.copy()
        p2 = v2.load()
        for y in range(h):
            for x in range(w):
                if bg[x, y] == 128:
                    _, ss, vv = hsv(px[x, y])
                    r, g, b = colorsys.hsv_to_rgb(t[0], min(1.0, ss * t[1] / base[1]),
                                                  min(1.0, vv * (0.75 + 0.25 * t[2] / base[2])))
                    p2[x, y] = (round(r * 255), round(g * 255), round(b * 255))
        out[name] = v2
    return out


def data_imports(folder: Path, names) -> None:
    """Que Godot importe estos mapas sin "arreglar el borde de la transparencia" (process/fix_alpha_border). Con eso
    puesto, donde el canal A vale menos de 20 (de 255) Godot pisa R, G y B con los del punto más cercano que tenga
    más, hasta 4 px. En estos mapas A es un dato más (el grosor del labio de arriba, el alto del ojo): junto a las
    comisuras la boca que habla quedaba con la línea y la abertura pisadas (una barrita de 4 px con un pico en vez de
    terminar en punta: "pareciera que se rompe", Ezequiel, 19/11/2026) y el mapa del parpadeo, con un borde de 4 px
    en escalón alrededor de cada ojo. Cambia el .import si existe; si no, lo escribe (Godot completa el resto)."""
    for name in names:
        png = folder / name
        if not png.exists():
            continue
        imp = png.with_name(png.name + ".import")
        res = "res://" + png.relative_to(ROOT).as_posix()
        if imp.exists():
            text = imp.read_text(encoding="utf-8")
            new = text.replace("process/fix_alpha_border=true", "process/fix_alpha_border=false")
            if new != text:
                imp.write_text(new, encoding="utf-8")
            continue
        lines = ["[remap]", "", 'importer="texture"', 'type="CompressedTexture2D"', "", "[deps]", "",
                 f'source_file="{res}"', "", "[params]", "", "compress/mode=0", "mipmaps/generate=false",
                 "process/fix_alpha_border=false", ""]
        imp.write_text(chr(10).join(lines), encoding="utf-8")


def lossy_imports(folder: Path, quality: float) -> None:
    """Que Godot importe las imágenes de la carpeta con pérdida (WebP): escribe su .import si todavía no existe
    (Godot completa el resto al importar) o lo cambia si estaba sin pérdida."""
    for png in folder.glob("*.png"):
        imp = png.with_name(png.name + ".import")
        res = "res://" + png.relative_to(ROOT).as_posix()
        if imp.exists():
            text = imp.read_text(encoding="utf-8")
            new = re.sub(r"compress/mode=\d+", "compress/mode=1", text)
            new = re.sub(r"compress/lossy_quality=[\d.]+", f"compress/lossy_quality={quality}", new)
            if new != text:
                imp.write_text(new, encoding="utf-8")
            continue
        imp.write_text(
            '[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\n'
            f'source_file="{res}"\n\n[params]\n\ncompress/mode=1\ncompress/high_quality=false\n'
            f'compress/lossy_quality={quality}\ncompress/uastc_level=0\ncompress/rdo_quality_loss=0.0\n'
            'compress/hdr_compression=1\ncompress/normal_map=0\ncompress/channel_pack=0\nmipmaps/generate=false\n'
            'mipmaps/limit=-1\nroughness/mode=0\nroughness/src_normal=""\nprocess/channel_remap/red=0\n'
            'process/channel_remap/green=1\nprocess/channel_remap/blue=2\nprocess/channel_remap/alpha=3\n'
            'process/fix_alpha_border=true\nprocess/premult_alpha=false\nprocess/normal_map_invert_y=false\n'
            'process/hdr_as_srgb=false\nprocess/hdr_clamp_exposure=false\nprocess/size_limit=0\n'
            'detect_3d/compress_to=1\n', encoding="utf-8")


def cutout(src: str) -> Image.Image:
    """Quita el fondo blanco rellenando desde los bordes y suaviza el contorno."""
    img = Image.open(SRC / "referencias" / "productos" / src).convert("RGB")
    w, h = img.size
    keyed = img.copy()
    for x in range(0, w, 8):
        for y in (0, h - 1):
            if keyed.getpixel((x, y)) != KEY:
                ImageDraw.floodfill(keyed, (x, y), KEY, thresh=40)
    for y in range(0, h, 8):
        for x in (0, w - 1):
            if keyed.getpixel((x, y)) != KEY:
                ImageDraw.floodfill(keyed, (x, y), KEY, thresh=40)
    mask = Image.new("L", (w, h), 255)
    mask.putdata([0 if p == KEY else 255 for p in keyed.get_flattened_data()])
    mask = mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    out = img.convert("RGBA")
    out.putalpha(mask)
    out = out.crop(out.getbbox())
    out.thumbnail((900, 900), Image.LANCZOS)
    return out


def resized(path: Path, width: int) -> Image.Image:
    img = Image.open(path)
    img.draft("RGB", (width, width * 4))  # decodifica JPEG grandes ya reducidos (más rápido)
    img = img.convert("RGB")
    return img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)


def icon_background(size: int) -> Image.Image:
    """Degradé lila -> rosa pastel."""
    top, bottom = (230, 214, 251), (251, 213, 236)
    bg = Image.new("RGBA", (size, size))
    bg.putdata([tuple(int(t + (b - t) * y / size) for t, b in zip(top, bottom)) + (255,)
                for y in range(size) for _ in range(size)])
    return bg


def icon_mark(logo: Image.Image, size: int, fraction: float) -> Image.Image:
    """Logo centrado sobre transparente, ocupando `fraction` del lado."""
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mark = logo.copy()
    mark.thumbnail((int(size * fraction), int(size * fraction)), Image.LANCZOS)
    canvas.alpha_composite(mark, ((size - mark.width) // 2, (size - mark.height) // 2))
    return canvas


def app_icon(logo: Image.Image, size: int = 1024) -> Image.Image:
    """Logo centrado sobre el degradé de la marca."""
    bg = icon_background(size)
    bg.alpha_composite(icon_mark(logo, size, 0.8))
    return bg


def splash(logo: Image.Image) -> tuple[Image.Image, Image.Image]:
    """Fondo de la pantalla de inicio y la imagen de arranque (el mismo fondo con el logo).

    Godot muestra boot_splash.png mientras arranca y después scripts/splash.gd dibuja lo mismo
    animado; el logo va en SPLASH_LOGO para que coincidan (ver LOGO_CENTER y LOGO_WIDTH ahí).
    """
    w, h = 1080, 1920
    bg = Image.open(SRC / "diseno" / BACKGROUNDS["estrellas"]).convert("RGB")
    s = max(w / bg.width, h / bg.height)
    bg = bg.resize((round(bg.width * s), round(bg.height * s)), Image.LANCZOS)
    bg = bg.crop(((bg.width - w) // 2, (bg.height - h) // 2, (bg.width - w) // 2 + w, (bg.height - h) // 2 + h))
    # Resplandor blanco suave detrás del logo.
    (cx, cy), lw = SPLASH_LOGO
    glow = Image.new("L", (w, h), 0)
    ImageDraw.Draw(glow).ellipse((cx - 470, cy - 400, cx + 470, cy + 400), fill=170)
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    bg = Image.composite(Image.new("RGB", (w, h), (255, 255, 255)), bg, glow)
    boot = bg.convert("RGBA")
    mark = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
    boot.alpha_composite(mark, (cx - mark.width // 2, cy - mark.height // 2))
    return bg, boot.convert("RGB")


def fill_holes(img: Image.Image, keep: Image.Image) -> Image.Image:
    """Rellena lo que no está en `keep` (L, 255 = se conserva) con el color de alrededor
    (pirámide "push-pull": se promedia hacia abajo y se vuelve a subir rellenando)."""
    levels = []
    color = [ImageChops.multiply(ch, keep) for ch in img.split()]
    weight = keep
    while min(weight.size) > 4:
        levels.append((color, weight))
        size = (max(1, weight.width // 2), max(1, weight.height // 2))
        color = [c.resize(size, Image.BOX) for c in color]
        weight = weight.resize(size, Image.BOX)
    # En el nivel más chico: color promedio de lo conservado.
    est = []
    for c in color:
        wsum = sum(weight.get_flattened_data()) or 1
        est.append(Image.new("L", c.size, int(sum(c.get_flattened_data()) * 255 / wsum)))
    for color, weight in reversed(levels):
        up = [e.resize(weight.size, Image.BILINEAR) for e in est]
        missing = ImageChops.invert(weight)
        est = [ImageChops.add(c, ImageChops.multiply(missing, u)) for c, u in zip(color, up)]
        # Donde el peso es parcial, normalizar sería ideal; con el desenfoque final alcanza.
    return Image.merge("RGB", est)


def puzzles() -> None:
    """Las ilustraciones del rompecabezas: assets/puzzle/<id>.png, a PUZZLE_W px de ancho. Van en PNG (sin perder nada
    al achicarlas) y Godot las importa con pérdida (WebP, PUZZLE_QUALITY): unos 0,4 MB cada una en el APK; sin pérdida
    eran 2 MB. El juego arma la lista con lo que encuentra en la carpeta: lo que no está en PUZZLES se borra. Cada
    original pesa 40 a 50 MB: solo se rehace la que cambió."""
    out = OUT / "puzzle"
    out.mkdir(parents=True, exist_ok=True)
    keep = set()
    for pid, src in PUZZLES.items():
        origin = SRC / "diseno" / src
        png = out / f"{pid}.png"
        keep.add(png.name)
        if png.exists() and png.stat().st_mtime >= origin.stat().st_mtime and Image.open(png).width == PUZZLE_W:
            continue
        resized(origin, PUZZLE_W).save(png, optimize=True)
        print("rompecabezas:", png.name, png.stat().st_size // 1024, "KB", flush=True)
    for old in [*out.glob("*.jpg"), *out.glob("*.png")]:
        if old.name not in keep:
            old.unlink()
            old.with_name(old.name + ".import").unlink(missing_ok=True)
            print("rompecabezas: fuera", old.name)
    lossy_imports(out, PUZZLE_QUALITY)
    # Las miniaturas para el menú de qué rompecabezas armar (assets/puzzle_mini/, 300 px de ancho): en otra carpeta,
    # porque el juego toma por ilustración todo lo que haya en assets/puzzle/.
    minis = OUT / "puzzle_mini"
    minis.mkdir(parents=True, exist_ok=True)
    for pid in PUZZLES:
        big, small = out / f"{pid}.png", minis / f"{pid}.png"
        if not small.exists() or small.stat().st_mtime < big.stat().st_mtime:
            im = Image.open(big).convert("RGB")
            im.resize((300, round(im.height * 300 / im.width)), Image.LANCZOS).save(small, optimize=True)
    for old in minis.glob("*.png"):
        if old.stem not in PUZZLES:
            old.unlink()
            old.with_name(old.name + ".import").unlink(missing_ok=True)
    lossy_imports(minis, 0.9)


def room_background() -> Image.Image:
    """Fondo del Maquillaje: el cuarto de Tiny (ilustración de Diseño) sin la Tiny dibujada ni el
    logo, desenfocado como en una foto, con las lucecitas como bokeh."""
    room = resized(SRC / "diseno" / ROOM_SRC, 1200)
    w, h = room.size
    k = w / 1200
    keep = Image.new("L", room.size, 255)
    d = ImageDraw.Draw(keep)
    d.rounded_rectangle([60 * k, 80 * k, 390 * k, 330 * k], radius=60 * k, fill=0)         # logo
    d.polygon([(p[0] * k, p[1] * k) for p in ROOM_TINY], fill=0)                           # la Tiny dibujada
    keep = keep.filter(ImageFilter.MinFilter(9))
    bg = fill_holes(room, keep).filter(ImageFilter.GaussianBlur(4.5 * k))  # desenfoque suave (se ve el cuarto)
    bg = ImageEnhance.Color(bg).enhance(1.15)
    bg = ImageEnhance.Brightness(bg).enhance(1.04)
    # Algunas luces suaves de más (bokeh).
    glow = Image.new("RGB", bg.size, (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for x, y, r, col in ROOM_BOKEH:
        gd.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=col)
    bg = ImageChops.screen(bg, glow.filter(ImageFilter.GaussianBlur(10 * k)))
    # Recorte vertical alrededor de la pared con los estantes, la ventana y el espejo.
    x0, y0, x1, y1 = (int(v * k) for v in ROOM_CROP)
    return bg.crop((x0, y0, x1, y1)).resize((1080, 1920), Image.LANCZOS)


def makeup_zones(front: Image.Image, f: dict = CALCO_FACE) -> Image.Image:
    """Zonas donde pinta cada herramienta del Maquillaje, sobre la vista de frente del modelo
    (a media resolución): R = labios, G = párpados, B = mejillas, A = toda la cara."""
    px = front.load()
    skin, lip = f["skin"], f["lip"]

    def zone(test, ellipses):
        m = Image.new("L", front.size, 0)
        mp = m.load()
        for cx, cy, rx, ry in ellipses:
            for y in range(int(cy - ry), int(cy + ry) + 1):
                for x in range(int(cx - rx), int(cx + rx) + 1):
                    if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 and test(px[x, y]):
                        mp[x, y] = 255
        m = m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))  # tapa agujeritos
        return m.filter(ImageFilter.GaussianBlur(2.5))

    def ellipses(items):
        m = Image.new("L", front.size, 0)
        d = ImageDraw.Draw(m)
        for cx, cy, rx, ry in items:
            d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=255)
        return m.filter(ImageFilter.GaussianBlur(6))

    lips = zone(lip, [(*f["mouth"], 62, 20)])
    face = zone(lambda p: skin(p) or lip(p), [(*f["face"], 170, 185)])
    # Párpados: una banda arriba de las pestañas que sigue la curva del ojo (más alta en el medio,
    # con colita afuera), solo sobre piel (sin cejas ni pelo).
    band = Image.new("L", front.size, 0)
    bp = band.load()
    for i in range(2):
        for x, (top, yu, yl, s) in eye_columns(front, i, f).items():
            h = (10 + 15 * math.sin(math.pi * min(1.0, max(0.0, s * 0.85 + 0.12)))) * min(1.0, 1.0 + s * 1.6)
            for y in range(int(top - 2 - h), int(top) - 1):
                bp[x, y] = 255
    lids = ImageChops.multiply(face, band.filter(ImageFilter.GaussianBlur(3)))
    # Mejillas: la piel de la cara (sin ojos ni cejas) dentro de cada óvalo.
    cheeks = ImageChops.subtract(ImageChops.multiply(face, ellipses([(*f["cheeks"][0], 54, 36),
                                                                      (*f["cheeks"][1], 54, 36)])), lips)
    out = Image.merge("RGBA", (lips, lids, cheeks, face))
    return out.resize((front.width // 2, front.height // 2), Image.LANCZOS), lips


def eye_lines(i: int, w: int, f: dict = CALCO_FACE):
    """Líneas medidas del ojo i (de la punta de afuera a la de adentro) y hacia qué lado queda afuera."""
    side = -1 if f["upper"][i][0][0] < w / 2 else 1
    return f["upper"][i], f["lower"][i], side


def makeup_zones_2(front: Image.Image, face_zone: Image.Image, silhouette: Image.Image, f: dict = CALCO_FACE,
                   hair_mask=None) -> Image.Image:
    """Más zonas, a media resolución: R = delineador (sobre la línea de las pestañas, con colita),
    G = pestañas (banda donde nacen; el juego tiñe solo lo oscuro), B = el pelo que se ve de frente (por color o,
    si viene, la máscara del pelo; con Meshy 3 sirve para contar cuánto falta pintar con la tiza y para que los
    stickers no se peguen en el pelo de atrás: qué es pelo lo dice su malla), A = silueta de la vista de frente (el
    calco no dibuja lo que mira de frente fuera de ella).
    Ojo: al achicar una imagen con transparencia, donde A vale 0 los otros canales quedan en 0 (y Godot, al
    importarla, retoca el color de lo transparente): en A no puede ir algo que valga 0 donde los otros canales
    tienen datos."""
    w, h = front.size
    liner = Image.new("L", front.size, 0)
    lash = Image.new("L", front.size, 0)
    dl, dk = ImageDraw.Draw(liner), ImageDraw.Draw(lash)
    for i in range(2):
        upper, _, side = eye_lines(i, w, f)
        n = len(upper) - 1
        # Delineador: más grueso afuera, finito hacia adentro.
        top = [(x, y - (7 - 4 * k / n)) for k, (x, y) in enumerate(upper)]
        dl.polygon(top + [(x, y + 1) for x, y in reversed(upper)], fill=255)
        ox, oy = upper[0]
        dl.polygon([(ox - side * 4, oy - 7), (ox + side * 26, oy - 17), (ox - side * 2, oy + 1)], fill=255)
        # Pestañas: banda arriba de la línea, más larga afuera, con las pestañas largas de la punta.
        lash_top = [(x + side * 10 * (1 - k / n), y - (22 - 12 * k / n)) for k, (x, y) in enumerate(upper)]
        dk.polygon([(ox + side * 24, oy - 10)] + lash_top + [(x, y + 2) for x, y in reversed(upper)], fill=255)
    if f.get("eyes_sharp"):
        # Las pestañas largas dibujadas con tools/rasgos.py (un abanico que llega más lejos que la banda de arriba):
        # la máscara las cubre enteras.
        for up in rasgos.eye_lines(f["eyes_sharp"])[0]:
            for pts, w0, _w1, _alpha in rasgos.lash_strokes(rasgos.EyeLine(up)):
                dk.line([(round(x), round(y)) for x, y in pts], fill=255, width=round(w0 + 5))
    liner = liner.filter(ImageFilter.GaussianBlur(1.0))
    lash = lash.filter(ImageFilter.GaussianBlur(1.5))

    if hair_mask is not None:
        hair = hair_mask.convert("L").resize(front.size).point(lambda v: 255 if v > 127 else 0)
    else:
        px = front.load()
        hair = Image.new("L", front.size, 0)
        hp = hair.load()
        is_hair = f["hair"]
        for y in range(h):
            for x in range(w):
                if is_hair(px[x, y]):
                    hp[x, y] = 255
    full_face = face_zone.resize(front.size).filter(ImageFilter.MaxFilter(9))
    hair = ImageChops.subtract(hair, full_face)
    if f.get("not_hair"):
        dh = ImageDraw.Draw(hair)
        for cx, cy, rx, ry in f["not_hair"]:
            dh.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=0)
    if hair_mask is not None:
        # El delineador no va donde, de frente, se ve pelo (un mechón que cruza la punta del ojo): en la capa que
        # comparten, lo que cae en la zona del delineador no cuenta como tiza, y sobre ese mechón quedaba una cuña sin
        # teñir con la forma de la colita del delineador.
        seen = hair_mask.convert("L").resize(front.size).point(lambda v: 255 if v > 127 else 0)
        seen = seen.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.0))
        liner = ImageChops.multiply(liner, ImageChops.invert(seen))
    hair = hair.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(3))
    out = Image.merge("RGBA", (liner, lash, hair, silhouette.convert("L").resize(front.size)))
    return out.resize((w // 2, h // 2), Image.LANCZOS)


# Luz de la ficha para Meshy 3 (ver ficha_light): cuánto se multiplica la luminancia de la textura de Meshy en lo
# más oscuro y en lo más iluminado de cada material, según las rampas de scripts/makeup/tiny_brillo.gdshaderinc
# (si se cambian allá, cambiar acá). El pelo tiene cuatro tramos: (luz, ganancia).
LIGHT_SKIN = (0.58, 1.19)
LIGHT_TOP = (0.78, 1.02)
LIGHT_HAIR = ((0.0, 0.6), (0.22, 0.92), (0.48, 1.27), (0.9, 1.97), (1.0, 2.1))
LIGHT_BLUR = 5.0        # px (a media resolución): desenfoque con el que se comparan la ficha y Meshy
LIGHT_BLUR_SKIN = 9.0   # ...más ancho en la piel y la remera: la cara de la ficha y la de Meshy no calzan justo (el
                        # mentón queda unos px corrido) y con poco desenfoque quedaban franjas en el cuello
LIGHT_NONE = 0.7        # la luz donde no hay con qué comparar
LIGHT_UNDER = 0.6       # la piel que de frente queda bajo el pelo recibe menos luz que la de al lado (está a su sombra)


def _linear(v: int) -> float:
    v /= 255.0
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def read_glb(path: Path) -> tuple[dict, bytes]:
    """El JSON y el binario de un .glb."""
    data = path.read_bytes()
    off, chunks = 12, []
    while off < len(data):
        size, _kind = struct.unpack("<II", data[off:off + 8])
        chunks.append(data[off + 8:off + 8 + size])
        off += 8 + size
    return json.loads(chunks[0]), chunks[1]


def glb_values(doc: dict, blob: bytes, index: int) -> array:
    """Los números de un accessor del .glb (índices, UV...), todos seguidos."""
    acc = doc["accessors"][index]
    view = doc["bufferViews"][acc["bufferView"]]
    code = {5123: "H", 5125: "I", 5126: "f"}[acc["componentType"]]
    n = acc["count"] * {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[acc["type"]]
    out = array(code)
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    out.frombytes(blob[start:start + n * out.itemsize])
    return out


def write_glb(path: Path, doc: dict, blob: bytes, replace: dict) -> None:
    """Vuelve a escribir un .glb cambiando el contenido de algunos bufferViews (índice -> bytes nuevos): acomoda los
    lugares y los largos de todos (cada uno alineado a 4 bytes) y el largo del binario."""
    views = doc["bufferViews"]
    out = bytearray()
    for i in sorted(range(len(views)), key=lambda k: views[k].get("byteOffset", 0)):
        view = views[i]
        start = view.get("byteOffset", 0)
        data = replace[i] if i in replace else blob[start:start + view["byteLength"]]
        out.extend(b"\0" * (-len(out) % 4))
        view["byteOffset"] = len(out)
        view["byteLength"] = len(data)
        out.extend(data)
    doc["buffers"][0]["byteLength"] = len(out)
    out.extend(b"\0" * (-len(out) % 4))
    text = json.dumps(doc, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    text += b" " * (-len(text) % 4)
    total = 12 + 8 + len(text) + 8 + len(out)
    path.write_bytes(b"glTF" + struct.pack("<II", 2, total) + struct.pack("<I", len(text)) + b"JSON" + text
                     + struct.pack("<I", len(out)) + b"BIN\0" + bytes(out))


def meshy_albedo(glb: Path, out: Path, extra: tuple = (), original: Path | None = None, reach: int = 48) -> None:
    """La textura del cuerpo de Meshy con el fondo de afuera de las islas rellenado.

    El atlas de Meshy deja entre isla e isla un fondo blanco y casi sin margen. Con mipmaps (la textura se ve más chica
    que su tamaño) ese blanco se cuela en los bordes de cada isla y la costura se ve como una raya clara (en la mejilla
    contra la oreja, en el cuello, entre mechones). Acá se marca qué texels usan las mallas (sus triángulos, en UV: el
    cuerpo de `glb` y las piezas de `extra`, que usan la misma textura, como las piernas) y todo lo demás toma el color
    de la isla más cercana, hasta `reach` px.

    La textura rellenada queda ADENTRO del .glb, con una marca ("relleno": cuántos triángulos se contaron) para no
    rellenarla de nuevo si nada cambió. Godot extrae la imagen del .glb a tiny_busto_Image_0.jpg cada vez que la de
    adentro cambia: con el relleno solo en el .jpg, la volvía a pisar con la original sin avisar (y volvían las rayas).
    Si hay que rehacerla (cambió una pieza), se parte de la imagen de `original` (el .glb de Meshy), no de la ya
    rellenada.

    La imagen se guarda en el formato en que vino: si el .glb la trae en PNG (Meshy 4: sin pérdida), sigue en PNG y
    Godot la extrae como tiny_busto_Image_0.png (`out` cambia de extensión y se borra la del otro formato). En JPEG,
    junto al borde de cada isla queda una franja sucia que de cerca se ve sobre las costuras."""
    from io import BytesIO

    def target(data: bytes) -> Path:
        ext = ".png" if data[:4] == b"\x89PNG" else ".jpg"
        for other in (".png", ".jpg"):
            if other != ext:
                for stale in (out.with_suffix(other), out.with_suffix(other + ".import")):
                    if stale.exists():
                        stale.unlink()
        return out.with_suffix(ext)

    doc, blob = read_glb(glb)
    # (la imagen "Image_0" y la malla "tiny_cuerpo" del modelo del juego; en otros .glb, como el del modelo con la
    # cara corregida, la primera imagen y la primera malla)
    im = next((i for i in doc["images"] if i.get("name") == "Image_0"), doc["images"][0])
    view = doc["bufferViews"][im["bufferView"]]
    start = view.get("byteOffset", 0)
    inner = blob[start:start + view["byteLength"]]
    parts = [(doc, blob, next((m for m in doc["meshes"] if m["name"] == "tiny_cuerpo"), doc["meshes"][0]))]
    for other in extra:
        if other.exists():
            odoc, oblob = read_glb(other)
            parts.append((odoc, oblob, odoc["meshes"][0]))
    mark = "+".join(str(d["accessors"][m["primitives"][0]["indices"]]["count"] // 3) for d, _b, m in parts)
    done = im.get("extras", {}).get("relleno")
    if done == mark:
        out = target(inner)
        if not out.exists() or out.read_bytes() != inner:
            out.write_bytes(inner)
        print("Textura de Meshy: ya está rellenada (adentro del .glb)")
        return
    if done:   # está rellenada con otras piezas: se rehace desde la original de Meshy
        assert original is not None and original.exists(), "hace falta el .glb original de Meshy para rehacer el relleno"
        sdoc, sblob = read_glb(original)
        sview = sdoc["bufferViews"][sdoc["images"][0]["bufferView"]]
        inner = sblob[sview.get("byteOffset", 0):sview.get("byteOffset", 0) + sview["byteLength"]]
    png = inner[:4] == b"\x89PNG"
    img = Image.open(BytesIO(inner)).convert("RGB")
    w, h = img.size
    mask = Image.new("L", img.size, 0)
    draw = ImageDraw.Draw(mask)
    for d, bl, m in parts:
        prim = m["primitives"][0]
        uv = glb_values(d, bl, prim["attributes"]["TEXCOORD_0"])
        idx = glb_values(d, bl, prim["indices"])
        for i in range(0, len(idx), 3):
            draw.polygon([(uv[2 * k] * w, uv[2 * k + 1] * h) for k in idx[i:i + 3]], fill=255, outline=255)
    cov = mask.filter(ImageFilter.MaxFilter(3))   # un texel de más: los de la orilla también son de la isla
    inside = 1.0 - cov.histogram()[0] / (w * h)
    dirs = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)]
    for _ in range(reach):
        src, grown = img.copy(), cov
        for dx, dy in dirs:
            near = ImageChops.offset(cov, dx, dy)
            new = ImageChops.subtract(near, grown)
            if new.getbbox() is not None:
                img.paste(ImageChops.offset(src, dx, dy), mask=new)
            grown = ImageChops.lighter(grown, near)
        if ImageChops.difference(grown, cov).getbbox() is None:
            break
        cov = grown
    packed = BytesIO()
    if png:
        img.save(packed, "PNG")
    else:
        img.save(packed, "JPEG", quality=97, subsampling=0)
    im["mimeType"] = "image/png" if png else "image/jpeg"
    im.setdefault("extras", {})["relleno"] = mark
    write_glb(glb, doc, blob, {im["bufferView"]: packed.getvalue()})
    out = target(packed.getvalue())
    out.write_bytes(packed.getvalue())
    print(f"Textura de Meshy: {inside:.0%} de los texels son de las mallas ({mark} triángulos); el resto toma el color"
          " de la isla más cercana (queda adentro del .glb)")


def ficha_light(ficha: Image.Image, meshy: Image.Image, alpha: Image.Image, hair_mask: Image.Image) -> tuple:
    """La luz de la ficha pasada a Meshy 3, a media resolución: para cada punto de la vista de frente, cuánta luz
    recibe (0 = sombra, 1 = bien iluminado) según lo clara u oscura que es la ficha ahí comparada con la textura de
    Meshy, que viene plana. Las dos vistas de frente están en los mismos px (los ojos en el mismo lugar), pero la
    forma no es idéntica: se comparan desenfocadas y material por material (pelo con pelo, piel con piel, remera
    con remera), así un borde corrido unos px no deja fantasmas. Devuelve dos mapas, que el juego usa como luz de
    base: el de la piel y la remera (va en el canal A de zonas.png) y el del pelo (canal A de zonas2.png), de 32 a
    255: nunca 0, para que al importarlas Godot no retoque los otros canales."""
    w, h = meshy.width // 2, meshy.height // 2
    f = ficha.convert("RGB").resize((w, h), Image.LANCZOS).load()
    m = meshy.convert("RGB").resize((w, h), Image.LANCZOS).load()
    a = alpha.convert("L").resize((w, h), Image.LANCZOS).load()
    hm = hair_mask.convert("L").resize((w, h), Image.LANCZOS).load()
    lin = [_linear(i) for i in range(256)]

    def lum(p) -> float:
        return 0.299 * lin[p[0]] + 0.587 * lin[p[1]] + 0.114 * lin[p[2]]

    def material(p, hair) -> int:   # 1 pelo, 2 piel, 3 remera, 0 otra cosa (ojos, cejas, fondo)
        r, g, b = p
        mx, mn = max(p), min(p)
        if hair is not None:
            if hair > 127:
                return 1
        elif r > 110 and g - b > 22 and r - b > 40 and mx - mn < 150 and not (r > 235 and g > 170 and g - b < 30):
            return 1
        if mx > 200 and mx - mn < 28:
            return 3
        if r > 180 and r - g > 25:
            return 2
        return 0

    kind = [[0] * w for _ in range(h)]
    num = {k: Image.new("L", (w, h), 0) for k in (1, 2, 3)}
    den = {k: Image.new("L", (w, h), 0) for k in (1, 2, 3)}
    both = {k: Image.new("L", (w, h), 0) for k in (1, 2, 3)}
    nl, dl, bl = ({k: v.load() for k, v in d.items()} for d in (num, den, both))
    for y in range(h):
        for x in range(w):
            if a[x, y] < 128:
                continue
            km = material(m[x, y], hm[x, y])
            kind[y][x] = km
            if km and km == material(f[x, y], None):
                nl[km][x, y] = int(lum(f[x, y]) * 255 + 0.5)
                dl[km][x, y] = int(lum(m[x, y]) * 255 + 0.5)
                bl[km][x, y] = 255

    def light(k: int, ratio: float) -> float:
        if k == 1:
            for (l0, g0), (l1, g1) in zip(LIGHT_HAIR, LIGHT_HAIR[1:]):
                if ratio <= g1:
                    return l0 + (l1 - l0) * max(0.0, ratio - g0) / (g1 - g0)
            return 1.0
        lo, hi = LIGHT_SKIN if k == 2 else LIGHT_TOP
        return min(1.0, max(0.0, (ratio - lo) / (hi - lo)))

    # Dos mapas: la luz de la piel y la remera, y la luz del pelo. Cada uno se completa por fuera de su material con
    # lo que tiene cerca (desenfoques cada vez más anchos): así la piel que de frente queda bajo un mechón, o el pelo
    # que queda detrás del cuerpo, siguen con una luz parecida a la de al lado y no hay saltos al girar a Tiny.
    maps = []
    for group, under, blur in (((2, 3), LIGHT_UNDER, LIGHT_BLUR_SKIN), ((1,), 1.0, LIGHT_BLUR)):
        val = Image.new("L", (w, h), 0)
        has = Image.new("L", (w, h), 0)
        vp, hp = val.load(), has.load()
        for k in group:
            fine = [img.filter(ImageFilter.GaussianBlur(blur)).load() for img in (num[k], den[k], both[k])]
            for y in range(h):
                row = kind[y]
                for x in range(w):
                    if row[x] == k and fine[2][x, y] > 24 and fine[1][x, y] > 2:
                        vp[x, y] = int(255 * light(k, fine[0][x, y] / fine[1][x, y]) + 0.5)
                        hp[x, y] = 255
        out = val.copy()
        op = out.load()
        # por fuera del material: el promedio de lo que tiene cerca, mezclando desenfoques de distinto ancho (cuanto
        # más ancho, menos pesa: manda lo más cercano, y de uno a otro se pasa sin escalones)
        blurs = []
        for sigma, weight in ((3.0, 1.0), (9.0, 0.2), (27.0, 0.04), (80.0, 0.008)):
            blurs.append((val.filter(ImageFilter.GaussianBlur(sigma)).load(),
                          has.filter(ImageFilter.GaussianBlur(sigma)).load(), weight))
        for y in range(h):
            for x in range(w):
                if hp[x, y]:
                    continue
                top = sum(bv[x, y] * k for bv, _bh, k in blurs)
                bot = sum(bh[x, y] * k for _bv, bh, k in blurs)
                # (más oscura solo donde de frente hay pelo: la piel a su sombra. Las cejas y los ojos, que tampoco
                # tienen con qué compararse, llevan la luz de la piel de al lado: oscurecidas, las cejas salían
                # apagadas y con un corte de tono donde terminaba la ceja de la ficha, y el párpado cerrado, un parche)
                u = under if hm[x, y] > 127 else 1.0
                op[x, y] = min(255, int(255.0 * u * top / bot + 0.5)) if bot > 0.02 else int(255 * LIGHT_NONE)
        out = out.filter(ImageFilter.GaussianBlur(1.2))
        maps.append(out.point(lambda v: 32 + v * 223 // 255))
    return maps[0], maps[1]


# Zona del Maquillaje -> (imagen: 0 = zonas.png, 1 = zonas2.png; canal) con la que se cuenta cuánto se pintó
# (como ZONES en scripts/makeup/makeup.gd; la tiza se cuenta con el pelo que se ve de frente).
MAKEUP_CELLS = {"labios": (0, 0), "sombra": (0, 1), "rubor": (0, 2), "delineador": (1, 0), "mascara": (1, 1),
                "tiza": (1, 2)}
MAKEUP_CELL = 4   # px de las texturas de pintura por celda (CELL en makeup.gd)


def makeup_cells(zones: Image.Image, zones2: Image.Image) -> dict:
    """Qué celdas (de 4×4 px de las texturas de pintura) son de cada zona, para saber cuánto se pintó. El juego las
    calculaba al entrar leyendo las imágenes punto por punto (tardaba): van calculadas, un byte por celda."""
    n = MAKEUP_CELL
    w, h = zones.width // n, zones.height // n
    out = {"ancho": w, "alto": h, "zonas": {}}
    for zona, (k, ch) in MAKEUP_CELLS.items():
        px = (zones, zones2)[k].split()[ch].load()
        cells = bytearray(w * h)
        for y in range(h):
            for x in range(w):
                # el medio de la celda (como achicaba la imagen el juego): el promedio de sus 4 px del centro
                a, b = n * x + n // 2 - 1, n * y + n // 2 - 1
                if px[a, b] + px[a + 1, b] + px[a, b + 1] + px[a + 1, b + 1] > 4 * 51:
                    cells[y * w + x] = 1
        out["zonas"][zona] = {"total": max(sum(cells), 1), "celdas": base64.b64encode(bytes(cells)).decode("ascii")}
    return out


def lum(p) -> float:
    return (0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2]) / 255


def poly_y(pts, x: float) -> float:
    """Altura de una línea medida (lista de puntos) en x; fuera de sus puntas, la de la punta."""
    pts = sorted(pts)
    if x <= pts[0][0]:
        return pts[0][1]
    if x >= pts[-1][0]:
        return pts[-1][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / max(x1 - x0, 1e-6)
    return pts[-1][1]


def eye_columns(front: Image.Image, i: int, f: dict = CALCO_FACE) -> dict:
    """Columnas del ojo i: x -> [arriba de las pestañas, línea de arriba, línea de abajo, s].

    s va de 0 (punta de afuera) a 1 (punta de adentro). Afuera de la punta sigue un poco (la colita de
    las pestañas). Las pestañas son lo oscuro pegado arriba de la línea: largas afuera, cortas adentro."""
    px = front.load()
    upper, lower, side = eye_lines(i, front.width, f)
    xo, yo = upper[0]
    xi, _ = upper[-1]
    x_from = min(xo, xi) - (f["tail"] if side < 0 else 0)
    x_to = max(xo, xi) + (f["tail"] if side > 0 else 0)
    cols = {}
    for x in range(int(x_from), int(x_to) + 1):
        out = max(0.0, (xo - x) * -side)  # px afuera de la punta
        s = (x - xo) / (xi - xo)
        yu, yl = (yo - out * 0.5, yo + 1 - out * 0.35) if out > 0 else (poly_y(upper, x), poly_y(lower, x))
        if f.get("lid_top"):   # el borde de arriba del párpado ya viene dado (parejo): no se buscan las pestañas
            cols[x] = [yu - f["lid_top"](i, x, out), yu, yl, s]
            continue
        lim0, lim1 = f.get("lash_limit", (6, 22))
        limit = lim0 + lim1 * (1 - min(1.0, max(0.0, s))) ** 1.5
        top, gap, y = yu, 0, int(yu) + 1
        dark, max_gap = f.get("lash_lum", 0.38), f.get("lash_gap", 2)
        while y > yu - limit:
            if lum(px[x, y]) < dark:
                top, gap = y, 0
            else:
                gap += 1
                if gap > max_gap and y < yu - 2:
                    break
            y -= 1
        cols[x] = [top, yu, yl, s]
    if f.get("lid_top"):
        return cols
    # Borde de las pestañas parejo: lo más alto de 5 columnas, promediado en 7.
    xs = sorted(cols)
    tops = [cols[x][0] for x in xs]
    hi = [min(tops[max(0, k - 2):k + 3]) for k in range(len(xs))]
    for k, x in enumerate(xs):
        win = hi[max(0, k - 3):k + 4]
        cols[x][0] = min(sum(win) / len(win) - 1.5, cols[x][1] - 2)
    return cols


def wing_cover(front: Image.Image, f: dict, hair: Image.Image | None) -> tuple[Image.Image, Image.Image]:
    """Las pestañas largas de la punta de afuera de cada ojo (recorte ojos_rect): (dónde están, la piel de abajo).
    Cuando el párpado baja parejo desde la franja de pestañas (lid_top), esas pestañas quedaban flotando arriba del
    ojo cerrado: el juego las esfuma hacia esta piel (la de alrededor, rellenada por debajo) mientras se cierra."""
    px = front.load()
    x0, y0, x1, y1 = f["ojos_rect"]
    hp = hair.convert("L").resize(front.size).load() if hair is not None else None
    mask = Image.new("L", (x1 - x0, y1 - y0), 0)
    unknown = Image.new("L", mask.size, 0)
    mp, kp = mask.load(), unknown.load()
    for i in range(2):
        upper, _, side = eye_lines(i, front.width, f)
        cols = eye_columns(front, i, f)
        (xo, yo), xi = upper[0], upper[-1][0]
        for x in range(max(x0, int(min(xo, xi)) - 34), min(x1, int(max(xo, xi)) + 35)):
            out = (xo - x) * -side     # px afuera de la punta de afuera
            s = (x - xo) / (xi - xo)
            col = cols.get(x)
            for y in range(max(y0, int(yo) - 46), min(y1, int(yo) + 34)):
                q = px[x, y]
                dark = lum(q) < 0.62 or (lum(q) < 0.735 and q[0] - q[1] < 76)   # (lo oscuro, o más claro pero pardo)
                is_hair = hp is not None and hp[x, y] >= 128
                if dark or is_hair or (col is not None and col[0] - 2 <= y <= col[2] + 3):
                    kp[x - x0, y - y0] = 255     # no sirve de muestra de piel: lo oscuro, el pelo, el ojo
                if not dark or is_hair:
                    continue
                # afuera de la punta, todo lo oscuro hasta un poco más abajo de ella; adentro (la mitad de afuera
                # del ojo), lo oscuro de arriba del párpado
                if (0 < out <= 32 and y <= yo + 5) or (out <= 0 and s <= f.get("wing_s", 0.5) and col is not None and y <= col[0] + 1):
                    mp[x - x0, y - y0] = 255
    mask = mask.filter(ImageFilter.MaxFilter(5))
    skin = rasgos.fill(front.crop((x0, y0, x1, y1)), ImageChops.lighter(unknown, mask))
    return mask.filter(ImageFilter.GaussianBlur(1.2)), skin


def eye_params(front: Image.Image, f: dict = CALCO_FACE, hair: Image.Image | None = None) -> tuple[Image.Image, Image.Image]:
    """Mapas del parpadeo (recorte OJOS_RECT, resolución completa).

    ojos: R = posición vertical en el ojo (0 = arriba de las pestañas, 1 = línea de abajo; se guarda
    (t + 0.3) / 1.6), G = dónde hay ojo, B = s (de la punta de afuera a la de adentro, con la colita
    negativa; se guarda (s + 0.3) / 1.3), A = alto del ojo en esa columna (px / 100).
    párpados: el color del párpado cerrado, la piel de justo arriba de las pestañas de cada columna,
    pareja (promedio de varias filas y columnas). El párpado baja hasta t = parpadeo. Con f["wing"], además, las
    pestañas largas de la punta de afuera (wing_cover): en A dónde están y en el color la piel de abajo."""
    px = front.load()
    x0, y0, x1, y1 = f["ojos_rect"]
    out = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    op = out.load()
    lid = Image.new("RGB", out.size, (236, 178, 160))
    lp = lid.load()
    is_lid = f["lid"]
    for i in range(2):
        cols = eye_columns(front, i, f)
        xs = sorted(cols)
        skin = {}
        for x, (top, yu, yl, s) in cols.items():
            # Se apaga en las puntas (afuera, al final de la colita; adentro, en la punta).
            fade = min(1.0, (x - xs[0] + 1) / 4, (xs[-1] - x + 1) / 4)
            for y in range(int(top) - 4, int(yl) + 6):
                t = (y - top) / max(yl - top, 1.0)
                inside = min(1.0, (y - top + 2.5) / 2.5, (yl + 4 - y) / 2.5)
                if inside <= 0:
                    continue
                op[x - x0, y - y0] = (int(max(0, min(255, (t + 0.3) / 1.6 * 255))),
                                      int(255 * inside * fade), int(255 * max(0.0, min(1.0, (s + 0.3) / 1.3))),
                                      int(min(255, (yl - top) / 100 * 255)))
            got = [px[x, y] for y in range(int(top) - 14, int(top) - 3) if is_lid(px[x, y])]
            if got:
                skin[x] = tuple(sum(c[k] for c in got) / len(got) for k in range(3))
        known = sorted(skin)
        one = None
        if f.get("lid_center") and known:   # un solo color por ojo: la mediana de las columnas del medio
            mid_x, half = (xs[0] + xs[-1]) / 2, (xs[-1] - xs[0]) * 0.22
            mid = [skin[q] for q in known if abs(q - mid_x) <= half] or [skin[q] for q in known]
            one = tuple(sorted(v[j] for v in mid)[len(mid) // 2] for j in range(3))
            if f.get("lid_mix"):
                t, ref = f["lid_mix"]
                one = tuple(one[j] + (ref[j] - one[j]) * t for j in range(3))
            one = tuple(round(v) for v in one)
            # (todo el recorte de ese lado: así el desenfoque del final no lo mezcla con otro color)
            x_side = range(0, lid.width // 2) if xs[0] - x0 < lid.width // 2 else range(lid.width // 2, lid.width)
            for x in x_side:
                for y in range(lid.height):
                    lp[x, y] = one
            continue
        for k, x in enumerate(xs):  # cada columna: promedio de las columnas cercanas que tienen piel
            near = [skin[q] for q in known if abs(q - x) <= 8] or [skin[min(known, key=lambda q: abs(q - x))]]
            c = tuple(round(sum(v[j] for v in near) / len(near)) for j in range(3))
            for y in range(lid.height):
                lp[x - x0, y] = c
    lid = lid.filter(ImageFilter.GaussianBlur(4))
    if f.get("wing"):
        # Las pestañas largas de la punta de afuera: su piel de abajo, también un poco alrededor, y en la
        # transparencia dónde están (A = 1 - 0,9 x cuánto: sin ceros, porque Godot al importar retoca el color de lo
        # transparente; una imagen sin transparencia vale "no hay").
        wing, skin = wing_cover(front, f, hair)
        # (y el párpado entero toma esa misma piel de alrededor, que arriba es la del pliegue y abajo la de la
        # ojera: de un solo color se veía como un parche con borde)
        lid = skin.filter(ImageFilter.GaussianBlur(2.5))
        lid = lid.convert("RGBA")
        lid.putalpha(wing.point(lambda v: 255 - round(v * 0.9)))
    return out, lid


EYES_SCALE = 3   # px de ojos_color.png por px de la vista de frente, cuando se puede agrandar con Real-ESRGAN
REALESRGAN = Path(os.environ.get("LOCALAPPDATA", "")) / "realesrgan" / "realesrgan-ncnn-vulkan.exe"


def sharpen4(img: Image.Image, cache: Path) -> Image.Image | None:
    """La imagen agrandada 4 veces con Real-ESRGAN (IA; gratis, usa la placa de video; el mismo programa y modelo que
    tools/tiny3d/nitidez.cmd), o None si el programa no está instalado. El resultado queda guardado junto a `cache`
    (<nombre>_x1.png, _x4.png y la huella de la imagen) y se reusa mientras la imagen de entrada no cambie."""
    if not REALESRGAN.exists():
        return None
    src, out = cache.with_name(cache.stem + "_x1.png"), cache.with_name(cache.stem + "_x4.png")
    mark = cache.with_name(cache.stem + "_x1.sha1")
    digest = hashlib.sha1(img.tobytes()).hexdigest()
    if not (out.exists() and mark.exists() and mark.read_text() == digest):
        img.save(src)
        run = subprocess.run([str(REALESRGAN), "-i", str(src), "-o", str(out), "-n", "realesrgan-x4plus", "-s", "4",
                              "-m", str(REALESRGAN.parent / "models")], capture_output=True, text=True)
        if run.returncode != 0 or not out.exists():
            print("Real-ESRGAN no pudo agrandar", src.name, "(sigue con la imagen como está):", run.stderr[-200:])
            return None
        mark.write_text(digest)
    return Image.open(out).convert("RGB")


def eyes_color(front: Image.Image, f: dict, cache: Path | None = None) -> Image.Image:
    """Los ojos vistos de frente (recorte ojos_rect), más nítidos que la textura. El juego usa esta imagen para lo
    que se ve de frente dentro del ojo (tiny_meshy.gdshader, ojos_color): la textura de Meshy tiene ahí menos de un
    texel por px de la ficha y de cerca los ojos salían borrosos. Si está Real-ESRGAN (y se da dónde guardar,
    `cache`), el recorte se agranda EYES_SCALE veces; después los iris se dibujan de nuevo a ese tamaño
    (tools/rasgos.py, draw_irises: círculos perfectos con el perfil de color del iris de la ficha, la sombra del
    párpado y los reflejos; agrandados por la IA, los bordes quedaban con ondas)."""
    x0, y0, x1, y1 = f["ojos_rect"]
    crop = front.crop((x0, y0, x1, y1))
    big = sharpen4(crop, cache) if cache is not None else None
    k = EYES_SCALE if big is not None else 1
    im = big.resize((crop.width * k, crop.height * k), Image.LANCZOS) if big is not None else crop.copy()
    m = rasgos.MODELOS[f["eyes_sharp"]]
    prof = rasgos.iris_profile(Image.open(rasgos.FICHA).convert("RGB"), m["iris_ficha"])
    # el ojo de adentro, dibujado de nuevo a este tamaño: el blanco, el iris y las líneas de los párpados
    uppers, lowers = rasgos.eye_lines(f["eyes_sharp"])
    im = rasgos.redraw_eyes(im, prof, m["iris"], uppers, lowers, None, k=k, origin=(x0, y0))
    # En la transparencia va la abertura de cada ojo (el blanco y el iris, entre las dos líneas) y la línea fina del
    # párpado de abajo: ahí el juego muestra estos colores tal cual, sin la luz de la piel (con ella, la línea de
    # abajo, que es marrón rosada y finita, salía gruesa y casi negra: un ojo con contorno de calcomanía).
    inside = Image.new("L", im.size, 0)
    ip = inside.load()
    for i in range(2):
        up, lo = rasgos.EyeLine(uppers[i]), rasgos.EyeLine(lowers[i])
        rows = range(max(0, int((min(q[1] for q in up.pts) - 2 - y0) * k)),
                     min(im.height, int((max(q[1] for q in lo.pts) + 4 - y0) * k) + 1))
        for xx in range(max(0, int((up.xa - 3 - x0) * k)), min(im.width, int((up.xb + 3 - x0) * k) + 1)):
            x = x0 + (xx + 0.5) / k
            xc = min(max(x, up.xa), up.xb)
            ya, yb = up.y(xc) + 0.8, lo.y(xc)
            tip = min(abs(x - up.xa), abs(x - up.xb)) < 4
            for yy in rows:
                y = y0 + (yy + 0.5) / k
                if up.xa <= x <= up.xb and ya <= y <= yb:
                    ip[xx, yy] = 255
                elif (tip or abs(y - yb) < 3) and lo.dist(x, y)[0] <= 1.3:
                    ip[xx, yy] = 255
    inside = inside.filter(ImageFilter.GaussianBlur(0.5 * k))
    im = im.convert("RGBA")
    im.putalpha(inside)
    print(f"Ojos: imagen nítida a escala {k}, con los iris dibujados de nuevo")
    return im


def mouth_params(front: Image.Image, lips: Image.Image, f: dict = CALCO_FACE, info: dict | None = None) -> Image.Image:
    """Mapa de la boca que habla (recorte BOCA_RECT): R = distancia a la línea entre los labios
    (px, de -40 a 40, guardada como (d + 40) / 80), G = cuánto se abre en esa columna (0 en las
    comisuras, 1 en el medio), B y A = grosor del labio de abajo y del de arriba (px / 40).
    Con f["mouth_fine"] (Meshy 4; el juego lo sabe por "boca_base" de rostro.json, que se devuelve en `info`), R
    trae en cambio la altura de la línea en esa columna: (px desde arriba del recorte - boca_base) / 16. Son 1/16 de
    px de precisión en vez de 1/3: con la distancia, los bordes de la boca abierta (los dientes) salían en
    escaloncitos. Además la línea y los grosores van más parejos, y la boca se abre desde un poco adentro de las
    comisuras, en punta: ahí la línea de los labios hace una colita chata y la abertura, que llegaba hasta la punta
    misma, terminaba en un gancho (Ezequiel, 19/11/2026: "la boca al hablar pareciera que se rompe")."""
    px = front.load()
    lp = lips.load()
    x0, y0, x1, y1 = f["boca_rect"]
    left, right = f["corners"]
    fine = bool(f.get("mouth_fine"))
    seam, th_dn, th_up = {}, {}, {}
    for x in range(left[0], right[0] + 1):
        k = (x - left[0]) / (right[0] - left[0])
        guess = left[1] + (right[1] - left[1]) * k
        ys = range(int(guess) - 8, int(guess) + 16)
        seam[x] = min(ys, key=lambda y: lum(px[x, y]) + 0.004 * abs(y - guess - 6))
        col = [y for y in range(y0, y1) if lp[x, y] > 100]
        th_dn[x] = max([y for y in col if y >= seam[x]] or [seam[x]]) - seam[x]
        th_up[x] = seam[x] - min([y for y in col if y <= seam[x]] or [seam[x]])
    xs = sorted(seam)
    for d in (seam, th_dn, th_up):  # parejo de columna a columna
        for _ in range(3 if fine else 1):
            v = [d[x] for x in xs]
            for k, x in enumerate(xs):
                win = v[max(0, k - 4):k + 5]
                d[x] = sum(win) / len(win)
    base = 0.0
    if fine:
        rel = [seam[x] - y0 for x in xs]
        base = math.floor(min(rel)) - 2.0
        assert max(rel) - base < 15.5, ("la línea de los labios no entra en 16 px", min(rel), max(rel))
        if info is not None:
            info["boca_base"] = base
    out = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    op = out.load()
    for x in range(x0, x1):
        xc = min(max(x, xs[0]), xs[-1])
        k = (x - left[0]) / (right[0] - left[0])
        if fine:
            # (arranca de a poco: con el arranque derecho de un seno la abertura aparecía de golpe, ya de 1 px de alto,
            # y cada punta terminaba en una barrita en vez de afinarse)
            k = (k - 0.05) / 0.90
            ease = min(1.0, max(0.0, min(k, 1 - k) / 0.18))
            opening = math.sin(math.pi * k) ** 0.9 * ease * ease * (3 - 2 * ease) if 0 < k < 1 else 0.0
        else:
            opening = math.sin(math.pi * min(1.0, max(0.0, k))) ** 0.8 if 0 < k < 1 else 0.0
        red = round((seam[xc] - y0 - base) / 16 * 255) if fine else None
        for y in range(y0, y1):
            d = y - seam[xc]
            # (A nunca en 0, por las dudas; lo que importa es que Godot no "arregle" lo casi transparente: data_imports)
            op[x - x0, y - y0] = (red if fine else int(max(0, min(255, (d + 40) / 80 * 255))), int(255 * opening),
                                  int(min(255, th_dn[xc] / 40 * 255)), max(1, int(min(255, th_up[xc] / 40 * 255))))
    return out


def meshy_models(ficha_front: Image.Image, only: list | None = None) -> None:
    """Los mapas del Maquillaje de cada modelo de Meshy (MESHY_MODELS), medidos sobre su vista de frente (frente.png
    y pelo.png, que deja tools/tiny3d/meshy_busto.py): zonas, luz de la ficha, celdas, parpadeo y boca, en
    assets/models/<nombre>/. `only`: solo esos modelos."""
    for name, m in MESHY_MODELS.items():
        views, face = m["vistas"], m["face"]
        if (only and name not in only) or not (views / "frente.png").exists():
            continue
        mdir = OUT / "models" / name
        mdir.mkdir(parents=True, exist_ok=True)
        rgba = Image.open(views / "frente.png").convert("RGBA")
        front_m = Image.new("RGB", rgba.size, (0, 0, 0))
        front_m.paste(rgba, mask=rgba.split()[3])
        hair_mask = Image.open(views / "pelo.png")
        zones_m, lips_m = makeup_zones(front_m, face)
        zones2_m = makeup_zones_2(front_m, zones_m.split()[3], rgba.split()[3], face, hair_mask=hair_mask)
        # en el canal A de las dos (que el juego no usaba) va la luz de la ficha: la de la piel y la del pelo
        light_skin, light_hair = ficha_light(ficha_front, front_m, rgba.split()[3], hair_mask)
        zones_m = Image.merge("RGBA", (*zones_m.split()[:3], light_skin))
        zones2_m = Image.merge("RGBA", (*zones2_m.split()[:3], light_hair))
        zones_m.save(mdir / "zonas.png")
        zones2_m.save(mdir / "zonas2.png")
        light_skin.save(views / "luz_piel.png")   # control
        light_hair.save(views / "luz_pelo.png")
        cells = makeup_cells(zones_m, zones2_m)
        (mdir / "celdas.json").write_text(json.dumps(cells), encoding="utf-8")
        print(f"Maquillaje ({name}): celdas por zona", {z: c["total"] for z, c in cells["zonas"].items()})
        ojos_m, lids_m = eye_params(front_m, face, hair_mask)
        ojos_m.save(mdir / "ojos.png")
        lids_m.save(mdir / "parpados.png")
        mouth_info = {}
        mouth_params(front_m, lips_m, face, mouth_info).save(mdir / "boca.png")
        # la boca vista de frente (la textura de Meshy va por UV: para correr el labio al hablar hace falta en px)
        front_m.crop(face["boca_rect"]).save(mdir / "boca_color.png")
        # los ojos vistos de frente, más nítidos (solo los modelos que lo piden)
        if face.get("eyes_sharp"):
            eyes_color(front_m, face, views / "ojos_color").save(mdir / "ojos_color.png")
            # con mipmaps (es más grande que como se ve casi siempre: sin ellos, de lejos los ojos titilaban)
            imp = mdir / "ojos_color.png.import"
            if imp.exists():
                text = imp.read_text(encoding="utf-8")
                if "mipmaps/generate=false" in text:
                    imp.write_text(text.replace("mipmaps/generate=false", "mipmaps/generate=true"), encoding="utf-8")
        rostro_m = {"ojos": face["ojos_rect"], "boca": face["boca_rect"], "centro_ojos": face["eyes"],
                    "centro_boca": face["mouth"], "mejillas": face["cheeks"]}
        if face.get("wing"):   # parpados.png trae las pestañas largas de la punta del ojo (el juego: ala_on)
            rostro_m["ala"] = True
        rostro_m.update(mouth_info)   # ("boca_base", con el mapa fino de la boca)
        data_imports(mdir, ("boca.png", "ojos.png", "parpados.png", "zonas.png", "zonas2.png"))
        (mdir / "rostro.json").write_text(json.dumps(rostro_m, indent=1), encoding="utf-8")
        print(f"Maquillaje ({name}): mapas en", mdir)
        if (mdir / "tiny_busto.glb").exists():
            meshy_albedo(mdir / "tiny_busto.glb", mdir / "tiny_busto_Image_0.jpg",
                         extra=tuple(mdir / piece for piece in m["extra"]), original=m["original"])


# Carrera: la Tiny con esqueleto, pelo con física y mechones (tools/tiny3d: meshy_pesos.py -> meshy_pelo4.py ->
# meshy_mechones4.py; ver CLAUDE.md, "Tiny nueva: Meshy 4"), con todas sus animaciones.
CARRERA_TINY = SRC / "tiny3d" / "meshy4" / "tiny_meshy4_corre.glb"
# Los conjuntos que Tiny se puede poner en la Carrera ("skins"), en el orden en que se eligen. Cada uno se exporta con
# tools/tiny3d/ropa_conjunto.py (ROPA_SKIN=1 ROPA_LOOK=<id>) a art_source/ropa3d/<id>/skin_<id>.*; los que falten no van.
CARRERA_SKINS = ["deportiva", "adventure", "lucy", "galaxia", "color", "bailarina"]


def fresh_glb(src: Path, dst: Path) -> bool:
    """Copia un .glb de ropa a assets/. Si cambió, antes borra las texturas que Godot había sacado del anterior
    (<nombre>_*.jpg, con su .import): al importar las vuelve a sacar, y las que el nuevo ya no trae (o trae con otro
    nombre: al sumarle el mapa de relieve, la del calzado pasó de _Image_0_1 a _Image_0_2) quedaban al lado y se iban
    al APK. Devuelve si cambió (entonces hay que importar, correr esto otra vez e importar de nuevo: las texturas
    nuevas nacen sin pérdida)."""
    if dst.exists() and dst.read_bytes() == src.read_bytes():
        return False
    for old in list(dst.parent.glob(dst.stem + "_*.jpg")) + list(dst.parent.glob(dst.stem + "_*.jpg.import")):
        old.unlink()
    shutil.copy2(src, dst)
    return True


def light_glb_import(glb: Path, tangents: bool = False, lods: bool = False) -> None:
    """Que Godot importe ese .glb sin niveles de detalle, sin mallas de sombra y sin tangentes: es más liviano y no
    cambia de malla con la distancia. Con `tangents`, con tangentes (las piden las prendas, que llevan su mapa de
    relieve). Con `lods`, con niveles de detalle (los modelos de los lugares de la Carrera: de lejos se dibujan con
    menos triángulos; ver CarreraLugar y carrera.gd, LOD_PX). Cambia el .import si ya existe (la primera vez hay que
    importar, correr esto de nuevo y volver a importar)."""
    imp = glb.with_name(glb.name + ".import")
    if imp.exists():
        text = imp.read_text(encoding="utf-8")
        for key, value in (("meshes/ensure_tangents", "true" if tangents else "false"), ("meshes/generate_lods", "true" if lods else "false"),
                           ("meshes/create_shadow_meshes", "false")):
            text = re.sub(r"(?m)^%s=.*$" % re.escape(key), "%s=%s" % (key, value), text)
        imp.write_text(text, encoding="utf-8", newline=chr(10))


def texture_import(path: Path, mipmaps: bool) -> None:
    """El .import de una textura suelta que usa un shader de 3D: sin pérdida y con o sin mipmaps (si no existe, lo
    escribe y Godot completa el resto)."""
    imp = path.with_name(path.name + ".import")
    flag = "true" if mipmaps else "false"
    if imp.exists():
        text = imp.read_text(encoding="utf-8")
        new = re.sub(r"mipmaps/generate=\w+", "mipmaps/generate=" + flag, text)
        if new != text:
            imp.write_text(new, encoding="utf-8", newline=chr(10))
        return
    res = "res://" + path.relative_to(ROOT).as_posix()
    lines = ['[remap]', '', 'importer="texture"', 'type="CompressedTexture2D"', '', '[deps]', '', 'source_file="%s"', '', '[params]', '', 'compress/mode=0', 'compress/high_quality=false', 'compress/lossy_quality=0.7', 'compress/uastc_level=0', 'compress/rdo_quality_loss=0.0', 'compress/hdr_compression=1', 'compress/normal_map=0', 'compress/channel_pack=0', 'mipmaps/generate=%s', 'mipmaps/limit=-1', 'roughness/mode=0', 'roughness/src_normal=""', 'process/channel_remap/red=0', 'process/channel_remap/green=1', 'process/channel_remap/blue=2', 'process/channel_remap/alpha=3', 'process/fix_alpha_border=true', 'process/premult_alpha=false', 'process/normal_map_invert_y=false', 'process/hdr_as_srgb=false', 'process/hdr_clamp_exposure=false', 'process/size_limit=0', 'detect_3d/compress_to=0', '']
    imp.write_text(chr(10).join(lines) % (res, flag), encoding="utf-8", newline=chr(10))


def image_import(path: Path) -> None:
    """El .import de una imagen que el juego lee como datos (un `Image`, no una textura: no va a la placa de video y
    se puede cargar y leer en otro hilo). Si no existe o es de otro tipo, lo escribe y Godot completa el resto."""
    imp = path.with_name(path.name + ".import")
    if imp.exists() and 'importer="image"' in imp.read_text(encoding="utf-8"):
        return
    res = "res://" + path.relative_to(ROOT).as_posix()
    lines = ["[remap]", "", 'importer="image"', 'type="Image"', "", "[deps]", "", f'source_file="{res}"', "", "[params]", "", ""]
    imp.write_text(chr(10).join(lines), encoding="utf-8", newline=chr(10))


# La ropa del Maquillaje: conjunto -> color de su tarjeta. (La bailarina no va todavía: sus medias y sus zapatillas son
# pintura sobre la textura del cuerpo de la Carrera, no prendas.)
MAQ_LOOKS = {"deportiva": "d9d0f5", "adventure": "b8f0e0", "lucy": "ffd3e8", "galaxia": "c7a8ff", "color": "bfe6ff"}


def lossy_3d_textures(folder: Path, quality: float = 0.9) -> int:
    """Las texturas que Godot saca de los .glb de una carpeta (los .jpg que deja al lado), importadas con pérdida
    (WebP): por defecto las guarda sin pérdida, 4 a 8 MB cada una (con la ropa modelada, el APK pasó de 163 a 237
    MB). Solo cambia los .import que ya existen (Godot los escribe la primera vez que importa el .glb: por eso, con un
    .glb nuevo, hay que importar, correr esto e importar otra vez). Devuelve cuántos cambió.
    Además les apaga `detect_3d/compress_to`: con eso prendido (así nacen), la primera vez que Godot usa la textura
    en 3D (al exportar, horneando los shaders) la pasa sola a comprimida para la placa (ETC2: se ve peor y pesa más
    en el APK), y la exportación siguiente sale con eso. Pasó el 02/12/2026 con las 15 texturas de los conjuntos
    recién rehechos."""
    n = 0
    # (también las .png que Godot saca de un .glb de los lugares de la Carrera, "<modelo>_Image_<n>.png": la de los
    # rollers vino así de la malla rehecha por Meshy. En las otras carpetas hay .png que no son texturas de un modelo)
    cuales = list(folder.glob("*.jpg.import"))
    if "carrera" in folder.parts:
        cuales += list(folder.glob("*_Image_*.png.import"))
    for imp in cuales:
        text = imp.read_text(encoding="utf-8")
        new = re.sub(r"compress/mode=\d+", "compress/mode=1", text)
        new = re.sub(r"compress/lossy_quality=[\d.]+", f"compress/lossy_quality={quality}", new)
        new = re.sub(r"detect_3d/compress_to=\d+", "detect_3d/compress_to=0", new)
        if new != text:
            imp.write_text(new, encoding="utf-8", newline=chr(10))
            n += 1
    return n


def plain_3d_textures(folder: Path, pattern: str) -> int:
    """Las texturas sacadas de un .glb que van sin pérdida (el cuerpo y las hebras de la Tiny de la Carrera): que
    Godot no las pase solo a comprimidas para la placa (ver lossy_3d_textures). Devuelve cuántas cambió."""
    n = 0
    for imp in folder.glob(pattern):
        text = imp.read_text(encoding="utf-8")
        new = re.sub(r"compress/mode=2", "compress/mode=0", text)
        new = re.sub(r"detect_3d/compress_to=\d+", "detect_3d/compress_to=0", new)
        if new != text:
            imp.write_text(new, encoding="utf-8", newline=chr(10))
            n += 1
    return n


# Las cosas de los lugares de la Carrera (modelos de Meshy, tools/tiny3d/meshy_escena.py): lugar -> cosa -> cómo va en
# el juego. "alto" o "ancho": la medida en metros que manda (lo demás sale en proporción); "estira": de más en x, y,
# z (la tabla de surf: más alta y más gruesa de lo que sale a ese ancho, para que se lea como valla).
# Las texturas van como vinieron de Meshy (2048 px), sin tocar: "No achiques texturas nunca, dejémoslo original y
# testeamos" (Ezequiel, 01/12/2026).
# "sin_copa" (la sombrilla): Meshy pinta bien solo lo que se ve en la imagen de frente; el resto de la copa salió
# borroneado. Se le saca la copa y el juego le pone una armada por cuenta, con sus paños limpios todo alrededor
# (CarreraPlaya._copa); acá se mide dónde iba (la punta, el eje, el radio del borde). Por lo mismo la pelota de
# Meshy no se usa: el juego arma la suya (CarreraPlaya._pelota). Pedido de Ezequiel: "Corregí la pelota y sombrilla".
# Cómo van a la memoria de video las texturas de esos modelos (siempre a su resolución original). False: sin comprimir
# (unos 22 MB cada una de 2048 px; en el APK van con pérdida, WebP). True: comprimidas para la placa (ASTC 4x4 de
# calidad alta: unos 5,6 MB cada una). En prueba desde el 01/12/2026: con las 11 sin comprimir, la Carrera pasó de
# 0,93 a 1,2-1,3 GB en el celular.
LUGARES_EN_PLACA = False
LUGARES_COSAS = {
    # lo que se junta en todos los lugares. "centro": el origen va en el medio de la pieza (giran sobre sí mismas);
    # "espejo": Meshy pinta y modela bien solo la cara que se ve en la imagen (la moneda vino lisa por detrás): se
    # corta la pieza por el medio de su espesor y la mitad de adelante se repite, espejada, hacia atrás.
    "comun": {
        "moneda": {"alto": 0.46, "centro": True, "espejo": True},
        "corazon": {"alto": 0.78, "centro": True, "espejo": True},
        # los rollers (tools/tiny3d/rollers_modelo.py): el patín a su tamaño de verdad (25 cm de largo), apoyado en el
        # piso y centrado en su base: así se lo ata al pie de Tiny; lo que se junta en el camino es el par, agrandado
        # en el juego.
        "rollers": {"alto": 0.2225},
    },
    "playa": {
        "palmera_0": {"alto": 4.8}, "palmera_1": {"alto": 3.3}, "sombrilla": {"alto": 2.5, "sin_copa": True},
        "castillo": {"ancho": 1.42}, "flotador": {"ancho": 1.44}, "tabla": {"ancho": 1.14, "estira": (1.0, 1.4, 1.15)},
        "caseta": {"alto": 3.0}, "velero": {"alto": 3.0}, "faro": {"alto": 8.0},
        "heladeria": {"alto": 3.4}, "guardavidas": {"alto": 3.4},
        # lo que cruza de costado: 5 m de punta a punta; "piso": dónde queda lo más bajo respecto de la línea por la
        # que cruza (el mundo la pone a 1,42 m del piso)
        "pasa": {"ancho": 5.0, "piso": -0.6},
    },
    # Dulces y Nieve (15/12/2026): cada modelo entra con la medida de la pieza armada a mano que reemplaza
    # (art_source/carrera/medidas_piezas.json, que escribe el scratchpad meshy/medir_piezas.gd), así el decorado y los
    # choques quedan como estaban. "max_ancho": los obstáculos altos no pasan de eso (lo que choca mide 1,44).
    "dulces": {
        "cupcake": {"alto": 1.6, "max_ancho": 1.42}, "donas": {"alto": 1.35, "max_ancho": 1.42},
        "gomita": {"alto": 1.35, "max_ancho": 1.42}, "macarons": {"alto": 1.8, "max_ancho": 1.42},
        "osito": {"alto": 1.55, "max_ancho": 1.42}, "barra": {"ancho": 1.2}, "rodante": {"alto": 1.1},
        "pasa": {"ancho": 4.9, "piso": -0.62},
        "chupetin": {"alto": 2.7}, "paleta": {"alto": 2.5}, "algodon": {"alto": 2.7}, "caramelo": {"ancho": 1.26},
        "helado": {"alto": 3.1}, "casita": {"alto": 2.85}, "torta": {"alto": 2.85}, "fuente": {"alto": 2.3},
        "arco": {"alto": 3.4}, "dona": {"alto": 1.8}, "malvavisco": {"alto": 1.1}, "galleta": {"alto": 1.0},
        "cerezas": {"alto": 1.2}, "frutilla": {"alto": 1.5},
        "baston": {"alto": 2.45, "de": "nieve/baston"},  # ("de": el modelo es el de otro lugar)
    },
    "nieve": {
        "muneco": {"alto": 2.3, "max_ancho": 1.42}, "regalo": {"alto": 1.3, "max_ancho": 1.42},
        "trineo": {"alto": 1.7, "max_ancho": 1.42}, "baston": {"alto": 2.9},
        "valla": {"alto": 0.66, "estira": (1.2, 1.0, 1.0)},  # (con los postes a 0,8 m no se leía como algo que se salta)
        "rodante": {"ancho": 1.1},  # (la bola mide eso; arriba lleva la tapita con su aro)
        # ("gira": el trineo vino mirando hacia la cámara; lo que cruza de costado mira hacia +x)
        "pasa": {"ancho": 4.1, "piso": -0.43, "gira": 90},
        "arbol": {"alto": 3.5}, "reno": {"alto": 2.0}, "santa": {"alto": 2.05}, "pino": {"alto": 2.8},
        "farol": {"alto": 2.3}, "casita": {"alto": 2.9}, "iglu": {"ancho": 2.6}, "isla": {"alto": 2.2},
    },
    # El Fondo del mar (21/12/2026): igual. Lo que nada o flota lleva "piso" (dónde queda lo más bajo respecto del
    # origen, que va en el cuerpo) y tiene que mirar hacia +x ("gira", si vino mirando para otro lado).
    "mar": {
        "cofre": {"alto": 1.21, "max_ancho": 1.42}, "coral": {"alto": 0.87},
        "ancla": {"alto": 1.92, "max_ancho": 1.42}, "anfora": {"alto": 1.69, "max_ancho": 1.42},
        "almeja": {"ancho": 1.09}, "rodante": {"ancho": 1.23},
        # (las criaturas vinieron todas mirando de frente: un cuarto de vuelta y miran hacia +x; "ancho" es su largo)
        "pececito": {"ancho": 0.42, "piso": -0.16, "gira": 90}, "pez": {"ancho": 1.32, "piso": -0.55, "gira": 90},
        "mantarraya": {"ancho": 2.2, "piso": -0.2, "gira": 90}, "tortuga": {"ancho": 1.9, "piso": -0.3, "gira": 90},
        # (la ballena es regordeta: con el largo de la armada a mano, 8 m, medía 5 de alto)
        "ballena": {"alto": 3.2, "piso": -1.6, "gira": 90}, "medusa": {"alto": 1.71, "piso": -1.29},
        "alga": {"alto": 2.4}, "roca": {"ancho": 1.76},
        "estrella": {"ancho": 0.68, "vuelca": -90},  # (vino parada, de frente: va acostada en la arena)
        "barco": {"alto": 4.47, "piso": -0.3}, "anemona": {"alto": 1.02}, "cerebro": {"ancho": 1.12},
        # (el coral de tubos, la caracola y la columna rota vinieron mostrando la espalda: media vuelta)
        "tubos": {"alto": 0.98, "gira": 180}, "abanico": {"alto": 1.29}, "caracola": {"ancho": 1.11, "gira": 180},
        "perla": {"alto": 1.0},
        "columna": {"alto": 3.22}, "columna_rota": {"alto": 1.81, "gira": 180}, "burbujero": {"ancho": 0.84},
        "pulpo": {"ancho": 1.71}, "cofre_abierto": {"alto": 1.34},
    },
    # El Parque (21/12/2026): igual, con las medidas de sus piezas armadas a mano. Las variantes de color (regalo,
    # árbol, casita, globo aerostático) salen del mismo modelo en el juego (CarreraLugar.RECETAS). Los banderines y
    # el arco de la llegada (que arma CarreraMundo para todos los lugares) todavía no se usan.
    "parque": {
        "regalo": {"alto": 1.44, "max_ancho": 1.42}, "torre": {"alto": 2.04, "max_ancho": 1.42, "estira": (1.15, 1.0, 1.15), "gira": -35},  # (girada: la estrella del cubo de abajo quedaba de costado)
        "valla": {"alto": 0.68, "estira": (1.3, 1.0, 1.0)}, "rodante": {"ancho": 1.0},
        "pasa": {"ancho": 5.0, "piso": -0.54},
        "arbol": {"alto": 3.06}, "pino": {"alto": 2.63}, "casita": {"alto": 2.85}, "arbusto": {"ancho": 1.63},
        "globos": {"alto": 2.55}, "banco": {"ancho": 1.3}, "farol": {"alto": 2.42}, "fuente": {"ancho": 2.3},
        "flores": {"ancho": 0.74}, "molinete": {"alto": 1.92}, "calesita": {"alto": 3.62},
        "glorieta": {"alto": 3.43},
        "globo": {"alto": 3.05, "piso": -0.63},  # (va por el cielo: el origen, donde lo tenía la pieza armada a mano)
    },
}


def medir_copa(pts: list, tris: list) -> tuple[list, dict]:
    """La copa de la sombrilla de Meshy: qué triángulos son (para sacarlos) y dónde está: el centro y el eje del
    borde, su radio y el alto hasta la punta, en las medidas del modelo como vino."""
    def resta(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
    def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
    def cruz(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    def norma(a):
        l = math.sqrt(dot(a, a)) or 1.0
        return (a[0] / l, a[1] / l, a[2] / l)

    y0 = min(p[1] for p in pts)
    y1 = max(p[1] for p in pts)
    corte = y0 + 0.468 * (y1 - y0)  # (la copa empieza arriba de la reposera)
    arriba = [i for i, p in enumerate(pts) if p[1] > corte]
    eje = (0.0, 1.0, 0.0)
    centro = (sum(pts[i][0] for i in arriba) / len(arriba), corte, sum(pts[i][2] for i in arriba) / len(arriba))
    radio = 0.0
    for vuelta in range(4):  # el borde: lo más alejado del eje en cada dirección; su plano da el eje de verdad
        u = norma(cruz(eje, (0.0, 0.0, 1.0)))
        w = cruz(eje, u)
        mejores = {}
        for i in arriba:
            q = resta(pts[i], centro)
            a, b = dot(q, u), dot(q, w)
            sector = int((math.degrees(math.atan2(b, a)) % 360) // 10)
            r = math.hypot(a, b)
            if sector not in mejores or r > mejores[sector][0]:
                mejores[sector] = (r, pts[i])
        borde = [v[1] for v in mejores.values()]
        centro = tuple(sum(p[k] for p in borde) / len(borde) for k in range(3))
        # las dos direcciones en que más se extiende el borde (iteración de potencias sobre su covarianza)
        cov = [[sum((p[a] - centro[a]) * (p[b] - centro[b]) for p in borde) for b in range(3)] for a in range(3)]
        def potencia(m, v):
            for _ in range(60):
                v = norma(tuple(sum(m[a][b] * v[b] for b in range(3)) for a in range(3)))
            return v
        e1 = potencia(cov, (1.0, 0.2, 0.3))
        l1 = dot(e1, tuple(sum(cov[a][b] * e1[b] for b in range(3)) for a in range(3)))
        cov2 = [[cov[a][b] - l1 * e1[a] * e1[b] for b in range(3)] for a in range(3)]
        e2 = potencia(cov2, (0.3, 0.1, 1.0))
        eje = norma(cruz(e1, e2))
        if eje[1] < 0:
            eje = (-eje[0], -eje[1], -eje[2])
        radio = sum(math.sqrt(max(dot(resta(p, centro), resta(p, centro)) - dot(resta(p, centro), eje) ** 2, 0.0)) for p in borde) / len(borde)

    def lejos_del_eje(p):
        q = resta(p, centro)
        return math.sqrt(max(dot(q, q) - dot(q, eje) ** 2, 0.0))

    # la punta de la copa: lo más alto de la cúpula cerca del eje (sin el remate, que está sobre el eje mismo)
    alto = max(dot(resta(pts[i], centro), eje) for i in arriba if 0.12 * radio < lejos_del_eje(pts[i]) < 0.3 * radio)
    # el caño: pegado al eje y por debajo de la cúpula
    cano = {i for i in arriba if lejos_del_eje(pts[i]) < 0.13 * radio and dot(resta(pts[i], centro), eje) < alto - 0.12 * radio}
    de_arriba = set(arriba)
    quedan = [tr for tr in tris if not (all(i in de_arriba for i in tr) and not all(i in cano for i in tr))]
    return quedan, {"centro": centro, "eje": eje, "radio": radio, "alto": alto + 0.02 * radio}


def espejar(pts: list, nor: list, uvs: list, tris: list) -> tuple[list, list, list, list]:
    """Arma la pieza con su cara de adelante más el espejo de esa cara hacia atrás: las dos caras iguales, sin la que
    Meshy inventó. Se corta con un plano justo por detrás de lo más hundido de la cara de adelante (por el medio
    del espesor no sirve: el fondo de la moneda, entre el borde y el corazón, queda más hundido que el medio y se
    perdía: un aro con el corazón flotando). Los triángulos que cruzan el plano se recortan ahí (la unión queda
    cerrada). Devuelve posiciones, normales, uv y triángulos nuevos."""
    zmin = min(p[2] for p in pts)
    zmax = max(p[2] for p in pts)
    de_frente = sorted(pts[i][2] for i in range(len(pts)) if nor[i][2] > 0.5)
    z0 = de_frente[len(de_frente) // 100] - 0.07 * (zmax - zmin)
    z0 = max(z0, zmin + 0.02 * (zmax - zmin))
    vp, vn, vu, vt = [], [], [], []

    def mete(p, n, u):
        vp.append(p)
        vn.append(n)
        vu.append(u)
        return len(vp) - 1

    for tr in tris:
        poli = [(pts[i], nor[i], uvs[i]) for i in tr]
        dentro = [v[0][2] >= z0 for v in poli]
        if not any(dentro):
            continue
        if not all(dentro):  # recorte del triángulo contra el plano (queda un triángulo o un cuadrilátero)
            nuevo = []
            for k in range(3):
                a, b = poli[k], poli[(k + 1) % 3]
                if a[0][2] >= z0:
                    nuevo.append(a)
                if (a[0][2] >= z0) != (b[0][2] >= z0):
                    f = (z0 - a[0][2]) / (b[0][2] - a[0][2])
                    mezcla = lambda x, y: tuple(x[c] + (y[c] - x[c]) * f for c in range(len(x)))
                    p = mezcla(a[0], b[0])
                    nuevo.append(((p[0], p[1], z0), mezcla(a[1], b[1]), mezcla(a[2], b[2])))
            poli = nuevo
        ids = [mete(*v) for v in poli]
        for k in range(1, len(ids) - 1):
            vt.append((ids[0], ids[k], ids[k + 1]))
    # el espejo: mismos puntos con z del otro lado del plano, la normal dada vuelta en z y los triángulos al revés
    n = len(vp)
    for i in range(n):
        p, q = vp[i], vn[i]
        vp.append((p[0], p[1], 2.0 * z0 - p[2]))
        vn.append((q[0], q[1], -q[2]))
        vu.append(vu[i])
    vt += [(a + n, c + n, b + n) for a, b, c in list(vt)]
    return vp, vn, vu, vt


def glb_listo(src: Path, cfg: dict) -> tuple[bytes, dict]:
    """Un modelo de Meshy (.glb: una malla, una textura de color) listo para el juego: a su medida en metros, apoyado
    en el piso (y = 0) y centrado en su base. La textura no se toca (va tal cual vino). Devuelve el .glb nuevo y sus
    medidas."""
    import struct
    data = src.read_bytes()
    n = struct.unpack_from("<I", data, 12)[0]
    j = json.loads(data[20:20 + n])
    binario = bytearray(data[20 + n + 8:])
    prim = j["meshes"][0]["primitives"][0]
    assert len(j["meshes"]) == 1 and len(j["meshes"][0]["primitives"]) == 1, src

    def lugar_de(nombre):
        acc = j["accessors"][prim["attributes"][nombre]]
        bv = j["bufferViews"][acc["bufferView"]]
        assert acc["componentType"] == 5126 and acc["type"] == "VEC3", (src, nombre)
        return acc, bv.get("byteOffset", 0) + acc.get("byteOffset", 0), bv.get("byteStride") or 12

    acc, off, paso = lugar_de("POSITION")
    pts = [struct.unpack_from("<3f", binario, off + paso * k) for k in range(acc["count"])]
    if cfg.get("vuelca"):  # (grados alrededor del eje x, antes de girar: lo que vino parado y va acostado, como la estrella de mar: -90 deja hacia arriba lo que miraba al frente)
        co, si = math.cos(math.radians(cfg["vuelca"])), math.sin(math.radians(cfg["vuelca"]))
        pts = [(p[0], p[1] * co - p[2] * si, p[1] * si + p[2] * co) for p in pts]
        gacc, goff, gpaso = lugar_de("NORMAL")
        for i in range(gacc["count"]):
            x, y, z = struct.unpack_from("<3f", binario, goff + gpaso * i)
            struct.pack_into("<3f", binario, goff + gpaso * i, x, y * co - z * si, y * si + z * co)
    if cfg.get("gira"):  # (grados alrededor del eje vertical: el modelo vino mirando para otro lado)
        co, si = math.cos(math.radians(cfg["gira"])), math.sin(math.radians(cfg["gira"]))
        pts = [(p[0] * co + p[2] * si, p[1], -p[0] * si + p[2] * co) for p in pts]
        gacc, goff, gpaso = lugar_de("NORMAL")
        for i in range(gacc["count"]):
            x, y, z = struct.unpack_from("<3f", binario, goff + gpaso * i)
            struct.pack_into("<3f", binario, goff + gpaso * i, x * co + z * si, y, -x * si + z * co)
    reemplazos = {}  # tramos del binario que cambian de contenido (si se sacan o se agregan triángulos)
    if cfg.get("espejo"):
        nacc, noff, npaso = lugar_de("NORMAL")
        uacc = j["accessors"][prim["attributes"]["TEXCOORD_0"]]
        ubv = j["bufferViews"][uacc["bufferView"]]
        assert uacc["componentType"] == 5126, src
        uoff, upaso = ubv.get("byteOffset", 0) + uacc.get("byteOffset", 0), ubv.get("byteStride") or 8
        nor = [struct.unpack_from("<3f", binario, noff + npaso * k) for k in range(nacc["count"])]
        uvs = [struct.unpack_from("<2f", binario, uoff + upaso * k) for k in range(uacc["count"])]
        iacc = j["accessors"][prim["indices"]]
        ibv = j["bufferViews"][iacc["bufferView"]]
        ifmt = {5123: "<H", 5125: "<I"}[iacc["componentType"]]
        ioff = ibv.get("byteOffset", 0) + iacc.get("byteOffset", 0)
        idx = [struct.unpack_from(ifmt, binario, ioff + struct.calcsize(ifmt) * i)[0] for i in range(iacc["count"])]
        pts, nor, uvs, tris = espejar(pts, nor, uvs, [tuple(idx[i:i + 3]) for i in range(0, len(idx), 3)])
        # cada dato pasa a su propio tramo nuevo (las posiciones se escriben más abajo, ya a su medida)
        for a, datos, fmt in ((nacc, nor, "<3f"), (uacc, uvs, "<2f")):
            reemplazos[a["bufferView"]] = b"".join(struct.pack(fmt, *v) for v in datos)
            a["count"] = len(datos)
            a["byteOffset"] = 0
            j["bufferViews"][a["bufferView"]].pop("byteStride", None)
        iacc["componentType"] = 5125
        iacc["count"] = len(tris) * 3
        iacc["byteOffset"] = 0
        reemplazos[iacc["bufferView"]] = b"".join(struct.pack("<3I", *tr) for tr in tris)
        acc["count"] = len(pts)
        acc["byteOffset"] = 0
        j["bufferViews"][acc["bufferView"]].pop("byteStride", None)
        binario_pos = bytearray(12 * len(pts))
    y0 = min(p[1] for p in pts)
    y1 = max(p[1] for p in pts)
    base = [p for p in pts if p[1] < y0 + 0.06 * (y1 - y0)]
    cx = sum(p[0] for p in base) / len(base)
    cz = sum(p[2] for p in base) / len(base)
    ancho = max(p[0] for p in pts) - min(p[0] for p in pts)
    k = cfg["alto"] / (y1 - y0) if "alto" in cfg else cfg["ancho"] / ancho
    if "max_ancho" in cfg:
        k = min(k, cfg["max_ancho"] / ancho)
    ex, ey, ez = cfg.get("estira", (1.0, 1.0, 1.0))
    if cfg.get("centro"):  # el origen, en el medio de la pieza
        cx = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2.0
        cz = (min(p[2] for p in pts) + max(p[2] for p in pts)) / 2.0
        y0 = (y0 + y1) / 2.0
    piso = cfg.get("piso", 0.0)  # (a qué altura queda lo más bajo: 0 = apoyado en el piso)
    nuevos = [((p[0] - cx) * k * ex, (p[1] - y0) * k * ey + piso, (p[2] - cz) * k * ez) for p in pts]
    copa = None
    if cfg.get("sin_copa"):
        iacc = j["accessors"][prim["indices"]]
        ibv = j["bufferViews"][iacc["bufferView"]]
        ifmt = {5123: "<H", 5125: "<I"}[iacc["componentType"]]
        ioff = ibv.get("byteOffset", 0) + iacc.get("byteOffset", 0)
        idx = [struct.unpack_from(ifmt, binario, ioff + struct.calcsize(ifmt) * i)[0] for i in range(iacc["count"])]
        tris = [tuple(idx[i:i + 3]) for i in range(0, len(idx), 3)]
        quedan, m = medir_copa(pts, tris)
        reemplazos[iacc["bufferView"]] = b"".join(struct.pack(ifmt, i) for tr in quedan for i in tr)
        iacc["count"] = len(quedan) * 3
        iacc["byteOffset"] = 0
        c = m["centro"]
        copa = {"centro": [round((c[0] - cx) * k, 4), round((c[1] - y0) * k, 4), round((c[2] - cz) * k, 4)],
                "eje": [round(v, 4) for v in m["eje"]], "radio": round(m["radio"] * k, 4), "alto": round(m["alto"] * k, 4),
                "triangulos_sacados": len(tris) - len(quedan)}
    if cfg.get("espejo"):
        for i, p in enumerate(nuevos):
            struct.pack_into("<3f", binario_pos, 12 * i, *p)
        reemplazos[acc["bufferView"]] = bytes(binario_pos)
    else:
        for i, p in enumerate(nuevos):
            struct.pack_into("<3f", binario, off + paso * i, *p)
    acc["min"] = [min(p[c] for p in nuevos) for c in range(3)]
    acc["max"] = [max(p[c] for p in nuevos) for c in range(3)]
    if (ex, ey, ez) != (1.0, 1.0, 1.0):  # (estirada: las normales se inclinan al revés)
        nacc, noff, npaso = lugar_de("NORMAL")
        for i in range(nacc["count"]):
            x, y, z = struct.unpack_from("<3f", binario, noff + npaso * i)
            x, y, z = x / ex, y / ey, z / ez
            largo = math.sqrt(x * x + y * y + z * z) or 1.0
            struct.pack_into("<3f", binario, noff + npaso * i, x / largo, y / largo, z / largo)
    # La oclusión horneada (tools/tiny3d/lugares_ao.py: un byte por vértice, al lado del modelo) pasa al color de los
    # vértices: el juego la lee para oscurecer los huecos, que la textura de Meshy trae sin sombra. Una pieza armada
    # en espejo cambia sus vértices: va sin ella.
    oclusion = src.with_name("oclusion.bin")
    if oclusion.exists() and not cfg.get("espejo"):
        aire = oclusion.read_bytes()
        if len(aire) == acc["count"]:
            j["bufferViews"].append({"buffer": 0, "byteOffset": 0, "byteLength": 0, "target": 34962})
            reemplazos[len(j["bufferViews"]) - 1] = b"".join(bytes((v, v, v, 255)) for v in aire)
            j["accessors"].append({"bufferView": len(j["bufferViews"]) - 1, "componentType": 5121, "normalized": True,
                                   "count": len(aire), "type": "VEC4"})
            prim["attributes"]["COLOR_0"] = len(j["accessors"]) - 1
        else:
            print(f"  ({src.parent.name}: oclusion.bin no es de este modelo: {len(aire)} valores, {acc['count']} vértices)")
    # el binario, rearmado tramo por tramo (la textura va tal cual vino, sin achicar ni volver a comprimir)
    salida = bytearray()
    for i, bv in enumerate(j["bufferViews"]):
        trozo = reemplazos.get(i) or bytes(binario[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]])
        while len(salida) % 4:
            salida.append(0)
        bv["byteOffset"] = len(salida)
        bv["byteLength"] = len(trozo)
        salida += trozo
    while len(salida) % 4:
        salida.append(0)
    j["buffers"][0]["byteLength"] = len(salida)
    texto = json.dumps(j, separators=(",", ":")).encode("utf-8")
    texto += b" " * (-len(texto) % 4)
    total = 12 + 8 + len(texto) + 8 + len(salida)
    glb = (struct.pack("<4sII", b"glTF", 2, total) + struct.pack("<I4s", len(texto), b"JSON") + texto
           + struct.pack("<I4s", len(salida), b"BIN\0") + bytes(salida))
    medidas = {"ancho": round(acc["max"][0] - acc["min"][0], 2), "alto": round(acc["max"][1] - acc["min"][1], 2),
               "fondo": round(acc["max"][2] - acc["min"][2], 2), "triangulos": j["accessors"][prim["indices"]]["count"] // 3}
    if copa is not None:
        medidas["copa"] = copa
    return glb, medidas


def lugares() -> None:
    """Las cosas de los lugares de la Carrera, en assets/carrera/<lugar>/: <cosa>.glb (de
    art_source/carrera/<lugar>/<cosa>/modelo.glb, con glb_listo) y cosas.json (las medidas de cada una). Godot saca
    la textura de cada .glb al lado: la primera vez hay que importar, correr esto de nuevo (para que esas texturas
    vayan con pérdida y los modelos sin niveles de detalle) e importar otra vez."""
    for lugar, cosas in LUGARES_COSAS.items():
        out = OUT / "carrera" / lugar
        out.mkdir(parents=True, exist_ok=True)
        for viejo in out.glob("*.glb"):  # (lo que ya no está en la lista se saca, con su textura)
            if viejo.stem not in cosas:
                for f in list(out.glob(viejo.stem + ".glb*")) + list(out.glob(viejo.stem + "_*.jpg*")):
                    f.unlink()
        medidas = {}
        for cosa, cfg in cosas.items():
            src = ROOT / "art_source" / "carrera" / cfg.get("de", f"{lugar}/{cosa}") / "modelo.glb"
            if not src.exists():
                print(f"  falta {lugar}/{cosa}")
                continue
            glb, medidas[cosa] = glb_listo(src, cfg)
            dst = out / f"{cosa}.glb"
            if not dst.exists() or dst.read_bytes() != glb:
                for old in list(out.glob(cosa + "_*.jpg")) + list(out.glob(cosa + "_*.jpg.import")):
                    old.unlink()
                dst.write_bytes(glb)
            light_glb_import(dst, lods=True)  # (con niveles de detalle: 21/12/2026, por el celular)
            print(f"  {lugar}/{cosa}: {medidas[cosa]} · {len(glb) // 1024} KB")
        (out / "cosas.json").write_text(json.dumps(medidas, indent=1), encoding="utf-8", newline=chr(10))
        if LUGARES_EN_PLACA:
            print(f"  {lugar}: texturas pasadas a comprimidas para la placa: {vram_3d_textures(out)}")
        else:
            print(f"  {lugar}: texturas pasadas a con pérdida: {lossy_3d_textures(out)}")


def vram_3d_textures(folder: Path) -> int:
    """Las texturas que Godot saca de los .glb de una carpeta, importadas comprimidas para la placa de video con la
    calidad alta (ASTC 4x4 en el celular, BPTC en la PC): la misma resolución, pero en la memoria de video ocupan la
    cuarta parte que sin comprimir (una de 2048 px: 5,6 MB con sus niveles en vez de 22). Como
    lossy_3d_textures, solo cambia los .import que ya existen. Devuelve cuántos cambió."""
    n = 0
    for imp in folder.glob("*.jpg.import"):
        text = imp.read_text(encoding="utf-8")
        new = re.sub(r"compress/mode=\d+", "compress/mode=2", text)
        new = re.sub(r"compress/high_quality=\w+", "compress/high_quality=true", new)
        if new != text:
            imp.write_text(new, encoding="utf-8", newline=chr(10))
            n += 1
    return n


def ropa_maquillaje() -> None:
    """La ropa modelada del Maquillaje, en assets/ropa/: de cada conjunto, <id>.glb (prendas y calzado quietos, en el
    espacio del modelo del juego, con su color, su relieve y su sombra propia en los vértices) y <id>_mascara.png (qué
    parte del cuerpo no se dibuja: lo que queda dentro del calzado o debajo de la ropa; el juego la lee como datos y
    le saca esos triángulos a la malla del cuerpo), los dos de
    art_source/ropa3d/<id>/maq_<id>.* (tools/tiny3d/ropa_conjunto.py con ROPA_MAQ=1); mini_<id>.png (la tarjeta: la
    miniatura de la Carrera, recortada) y looks.json (el orden y, de cada uno, el color de la tarjeta, los px que la
    levanta el calzado y si debajo la remera de siempre pasa a piel)."""
    out = OUT / "ropa"
    out.mkdir(parents=True, exist_ok=True)
    looks = {}
    for sid, color in MAQ_LOOKS.items():
        d = ROOT / "art_source" / "ropa3d" / sid
        src = d / f"maq_{sid}.glb"
        if not src.exists():
            print("ropa del Maquillaje: falta", src)
            continue
        if fresh_glb(src, out / f"{sid}.glb"):
            print("ropa del Maquillaje: conjunto nuevo o cambiado:", sid, "(importar, correr esto otra vez e importar de nuevo)")
        info = json.loads((d / f"maq_{sid}.json").read_text(encoding="utf-8"))
        # (rojo: qué parte del cuerpo no se dibuja; verde: la sombra que la ropa le hace al cuerpo)
        Image.open(d / f"maq_{sid}_mascara.png").convert("RGB").save(out / f"{sid}_mascara.png", optimize=True)
        image_import(out / f"{sid}_mascara.png")
        mini = OUT / "models" / "tiny_carrera" / "skins" / f"{sid}_mini.png"
        if mini.exists():
            im = Image.open(mini).convert("RGBA")
            im = im.crop(im.getchannel("A").getbbox())
            im.resize((max(1, round(im.width * 320 / im.height)), 320), Image.LANCZOS).save(out / f"mini_{sid}.png", optimize=True)
        looks[sid] = {"color": color, "alza": info.get("alza_px", 0.0), "sin_remera": bool(info.get("cuerpo"))}
    piel = ROOT / "art_source" / "ropa3d" / "maq_cuerpo_piel.png"     # el cuerpo con la remera repintada como piel
    if piel.exists():
        Image.open(piel).convert("RGBA").save(out / "cuerpo_piel.png", optimize=True)
        texture_import(out / "cuerpo_piel.png", False)
    # el cuerpo "limado" para debajo de los vestidos: sin el relieve de la remera y con la luz de esa piel en el borde
    # (tools/tiny3d/maq_liso.py, en Blender; el juego lo aplica al armar la malla recortada: makeup.gd, _buscar_liso)
    liso = ROOT / "art_source" / "ropa3d" / "maq_cuerpo_liso.json"
    if liso.exists():
        shutil.copyfile(liso, out / "cuerpo_liso.json")
    (out / "looks.json").write_text(json.dumps({"orden": list(looks), "looks": looks}, indent=1) + chr(10), encoding="utf-8")
    print("ropa del Maquillaje:", {k: (out / f"{k}.glb").stat().st_size // 1024 for k in looks}, "KB; texturas pasadas a con pérdida:",
          lossy_3d_textures(out))


def carrera() -> None:
    """Lo de la Carrera, en assets/models/tiny_carrera/: la Tiny que corre (cuerpo, pelo, esqueleto y animaciones,
    copiada tal cual) y, en skins/, los conjuntos que se puede poner. De cada conjunto: <id>.glb (las prendas y el
    calzado con su esqueleto y sus animaciones: en el juego le prestan el esqueleto al cuerpo y al pelo),
    <id>_mascara.png (qué parte del cuerpo queda escondida en el calzado y no se dibuja) y, si la lleva, la textura
    del cuerpo de ese look (cuerpo_<nombre>.jpg, de art_source/ropa3d/textura_<nombre>.png). skins.json dice el
    orden, la textura, si hay máscara y cuánto la levanta el calzado ("alza", m). Las miniaturas (<id>_mini.png) las
    saca el juego mismo: `--scene=carrera --skin=<id> --mini=<ruta>`. Además, si existe, <id>_sombra.glb: la malla
    liviana con la que el conjunto hace sombra (de art_source/ropa3d/<id>/sombra_<id>.glb, que arma
    tools/tiny3d/sombra_silueta.py)."""
    out = OUT / "models" / "tiny_carrera"
    (out / "skins").mkdir(parents=True, exist_ok=True)
    glb = out / "tiny_carrera.glb"
    shutil.copy2(CARRERA_TINY, glb)
    light_glb_import(glb, lods=True)  # (con niveles de detalle desde el 21/12/2026: ver CarreraTiny.LOD)
    orden, skins, cuerpos = [], {}, set()
    for sid in CARRERA_SKINS:
        d = SRC / "ropa3d" / sid
        if not (d / f"skin_{sid}.glb").exists():
            continue
        info = json.loads((d / f"skin_{sid}.json").read_text(encoding="utf-8"))
        dst = out / "skins" / f"{sid}.glb"
        if fresh_glb(d / f"skin_{sid}.glb", dst):
            print("carrera: skin nueva o cambiada:", sid, "(importar, correr esto otra vez e importar de nuevo)")
        light_glb_import(dst, tangents=True, lods=True)
        som = d / f"sombra_{sid}.glb"       # la silueta de su sombra (tools/tiny3d/sombra_silueta.py): una malla liviana
        if som.exists():
            dst2 = out / "skins" / f"{sid}_sombra.glb"
            if not dst2.exists() or dst2.read_bytes() != som.read_bytes():
                shutil.copy2(som, dst2)
            light_glb_import(dst2)          # (sin niveles de detalle: ya es liviana; la primera vez, importar y correr esto otra vez)
        if info["mascara"]:
            mask = out / "skins" / f"{sid}_mascara.png"
            Image.open(d / f"skin_{sid}_mascara.png").convert("RGB").save(mask, optimize=True)
            texture_import(mask, False)
        if info["cuerpo"]:
            cuerpos.add(info["cuerpo"])
        orden.append(sid)
        skins[sid] = {"cuerpo": info["cuerpo"], "mascara": bool(info["mascara"]), "alza": info["alza"]}
    for c in sorted(cuerpos):
        jpg = out / "skins" / f"cuerpo_{c}.jpg"
        Image.open(SRC / "ropa3d" / f"textura_{c}.png").convert("RGB").save(jpg, quality=92)
        texture_import(jpg, True)
    print("carrera: texturas de las skins pasadas a con pérdida:", lossy_3d_textures(out / "skins"))
    print("carrera: texturas de Tiny que Godot había pasado solo a comprimidas para la placa, devueltas:",
          plain_3d_textures(out, "tiny_carrera_*.import"))
    (out / "skins.json").write_text(json.dumps({"orden": orden, "skins": skins}, indent=1), encoding="utf-8", newline=chr(10))
    print("carrera:", glb, glb.stat().st_size // 1024, "KB; skins:",
          {s: (out / "skins" / f"{s}.glb").stat().st_size // 1024 for s in orden}, "; cuerpos:", sorted(cuerpos))


def main() -> None:
    carrera()
    for d in ("brand", "backgrounds", "cards", "dolls", "puzzle"):
        (OUT / d).mkdir(parents=True, exist_ok=True)
    logos = SRC / "referencias" / "logos"
    logo = Image.open(logos / "tiny_logo_rosa_turquesa_710px.png").convert("RGBA")
    logo.save(OUT / "brand" / "tiny_logo.png")
    Image.open(logos / "tiny_world_450px.png").save(OUT / "brand" / "tiny_world.png")
    app_icon(logo).save(OUT / "brand" / "app_icon.png")
    # Ícono adaptativo de Android: el sistema recorta el frente; el logo va en la zona segura (~60%).
    icon_mark(logo, 432, 0.6).save(OUT / "brand" / "app_icon_fg.png")
    icon_background(432).save(OUT / "brand" / "app_icon_bg.png")
    splash_bg, boot = splash(logo)
    splash_bg.save(OUT / "brand" / "splash_bg.jpg", quality=90)
    boot.save(OUT / "brand" / "boot_splash.png", optimize=True)
    print("color de fondo del arranque:", "#%02x%02x%02x" % boot.resize((1, 1), Image.BOX).getpixel((0, 0)))
    for bid, src in BACKGROUNDS.items():
        resized(SRC / "diseno" / src, 1080).save(OUT / "backgrounds" / f"{bid}.jpg", quality=88)
    room_background().save(OUT / "backgrounds" / "cuarto.jpg", quality=88)
    puzzles()
    album()
    # Memotest: las cartas que eligió Ezequiel (las que no están en art_source/memotest se borran) y el dorso.
    keep = set()
    for f in sorted((SRC / "memotest").glob("*.png")):
        name = f"{f.stem}.png"
        keep.add(name)
        memo_card(f).save(OUT / "cards" / name, optimize=True)
    (OUT / "memotest").mkdir(exist_ok=True)
    (OUT / "memotest" / "dorso.jpg").unlink(missing_ok=True)   # el de un solo color (antes)
    (OUT / "memotest" / "dorso.jpg.import").unlink(missing_ok=True)
    for name, img in memo_backs().items():
        img.save(OUT / "memotest" / f"dorso_{name}.jpg", quality=90)
    (OUT / "audio" / "musica").mkdir(parents=True, exist_ok=True)
    for mid in MUSIC:
        shutil.copy2(SRC / "musica" / f"{mid}.mp3", OUT / "audio" / "musica" / f"{mid}.mp3")
    for old in (OUT / "cards").glob("*.png"):
        if old.name not in keep:
            old.unlink()
            old.with_name(old.name + ".import").unlink(missing_ok=True)
    lossy_imports(OUT / "cards", MEMO_QUALITY)
    # Ropa del Maquillaje. La ropa proyectada de frente sobre el busto (tools/ropa.py: los looks de Diseño) quedó
    # descartada el 13/11/2026 (Ezequiel: "hay que modelar la ropa"): ya no se genera. El juego sigue leyendo
    # assets/ropa/looks.json; vacío, la solapa Ropa no muestra looks. Para volver a verla: python tools/ropa.py
    ropa_wrong = []
    (OUT / "ropa").mkdir(exist_ok=True)
    if not (OUT / "ropa" / "looks.json").exists():
        (OUT / "ropa" / "looks.json").write_text('{"orden": [], "looks": {}}\n', encoding="utf-8")
    for did, src in DOLLS.items():
        cutout(src).save(OUT / "dolls" / f"{did}.png")
    # Tiny 3D: texturas proyectadas y zonas del Maquillaje (la malla la exporta tiny_calco.py).
    tiny_dir = OUT / "models" / "tiny"
    tiny_dir.mkdir(parents=True, exist_ok=True)
    for v in CALCO_VIEWS:
        tex = Image.open(CALCO / f"textura_{v}.png").convert("RGB")
        sharp = CALCO / f"textura_{v}_x4.png"  # agrandada con IA (tools/tiny3d/nitidez.cmd): al doble
        if sharp.exists():
            tex = Image.open(sharp).convert("RGB").resize((tex.width * 2, tex.height * 2), Image.LANCZOS)
        tex.save(tiny_dir / f"{v}.jpg", quality=92)
    front = Image.open(CALCO / "frente.png").convert("RGB")
    zones, lips = makeup_zones(front)
    zones.save(tiny_dir / "zonas.png")
    makeup_zones_2(front, zones.split()[3], Image.open(CALCO / "silueta_frente.png")).save(tiny_dir / "zonas2.png")
    ojos, lids = eye_params(front)
    ojos.save(tiny_dir / "ojos.png")
    lids.save(tiny_dir / "parpados.png")
    mouth_params(front, lips).save(tiny_dir / "boca.png")
    rostro = {"ojos": OJOS_RECT, "boca": BOCA_RECT}
    (tiny_dir / "rostro.json").write_text(json.dumps(rostro, indent=1), encoding="utf-8")
    # Los modelos de Meshy (el Maquillaje del juego; la malla la exporta tools/tiny3d/meshy_busto.py): los mismos
    # mapas, medidos sobre la vista de frente de cada uno (alineada con la ficha).
    meshy_models(front)
    # Voces (generadas con la voz "Annie"; se reemplazan dejando otro mp3 con el mismo nombre).
    (OUT / "audio" / "voz").mkdir(parents=True, exist_ok=True)
    for mp3 in (SRC / "voz").glob("*.mp3"):
        shutil.copy2(mp3, OUT / "audio" / "voz" / mp3.name)
    import home_layers  # el home de Diseño separado en capas animadas (tools/home_layers.py)
    home_layers.main()
    print(f"{len(BACKGROUNDS)} fondos, {len(PUZZLES)} rompecabezas, {len(keep)} cartas del memotest,"
          f" {len(MUSIC)} temas de música y {len(DOLLS)} muñecas")
    if ropa_wrong:   # (no corta los demás pasos, pero que se note)
        sys.exit("Ropa: no se pudieron generar: " + ", ".join(ropa_wrong))


# ------------------------------------------------------------------------------------------- el álbum de figuritas
# Las recompensas del juego (Ezequiel, 22/12/2026: "Sí, el álbum"): cada día que se entra y cada "carrera del día"
# dan un sobre con figuritas para un álbum de Tiny (scripts/recompensas.gd). Las figuritas salen de arte que ya
# hay: los looks de Diseño (art_source/ropa), los íconos que Ezequiel eligió para el memotest (art_source/memotest)
# y las imágenes de diseño de los modelos de los lugares de la Carrera (art_source/carrera/<lugar>/<cosa>/imagen.png,
# con el fondo liso recortado). Cuando él pase la carpeta de íconos de Diseño (unos 700, en 41 temas), se suman
# páginas acá. Cada figurita va a assets/album/<página>_<id>.png, cuadrada, con el borde blanco de una figurita
# troquelada; album.json dice qué hay en cada página. Godot las importa con pérdida.
ALBUM_LADO = 280
ALBUM_QUALITY = 0.88
ALBUM = [   # página, nombre, color de la página (uno de los de la interfaz), carpeta de art_source
    ("looks", "Los looks de Tiny", "rosa", "ropa"),
    ("tesoros", "Mis favoritos", "lila", "memotest"),
    ("parque", "El parque", "verde", "carrera/parque"),
    ("playa", "La playa", "amarillo", "carrera/playa"),
    ("dulces", "Reino de dulces", "rosa", "carrera/dulces"),
    ("nieve", "La Navidad", "turquesa", "carrera/nieve"),
    ("mar", "El fondo del mar", "violeta", "carrera/mar"),
]


def album_recorte(im: Image.Image, t0: float = 14.0, t1: float = 46.0) -> Image.Image:
    """Saca el fondo liso de una imagen de diseño: lo parecido al color del marco y conectado con el marco (con margen
    para la sombra suave del piso). Lo claro de adentro del dibujo, que no toca el marco, queda."""
    im = im.convert("RGB")
    w, h = im.size
    # El fondo no es de un solo color: viene con un degradé de arriba a abajo. Se toma, fila por fila, el color de
    # los dos costados del marco (si en alguna fila el dibujo toca el costado, esa fila usa el de la fila anterior).
    filas = list(Image.blend(im.crop((0, 0, 6, h)).resize((1, h), Image.BOX),
                             im.crop((w - 6, 0, w, h)).resize((1, h), Image.BOX), 0.5).getdata())
    medio = sorted(filas, key=sum)[h // 2]
    ultimo = medio
    for y, c in enumerate(filas):
        if max(abs(c[k] - medio[k]) for k in range(3)) > 48:
            filas[y] = ultimo
        else:
            ultimo = c
    tira = Image.new("RGB", (1, h))
    tira.putdata(filas)
    fondo_liso = tira.filter(ImageFilter.GaussianBlur(6)).resize((w, h), Image.BILINEAR)
    dif = ImageChops.difference(im, fondo_liso).split()
    d = ImageChops.lighter(ImageChops.lighter(dif[0], dif[1]), dif[2])
    cerca = d.point(lambda v: 255 if v < t1 else 0)
    for xy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)):
        if cerca.getpixel(xy) == 255:
            ImageDraw.floodfill(cerca, xy, 128)
    fondo = cerca.point(lambda v: 255 if v == 128 else 0)
    suave = d.point(lambda v: int(max(0.0, min(1.0, (v - t0) / (t1 - t0))) * 255))
    alfa = ImageChops.lighter(ImageChops.invert(fondo), ImageChops.multiply(suave, fondo))
    out = im.convert("RGBA")
    out.putalpha(alfa.filter(ImageFilter.GaussianBlur(0.8)))
    return out


def figurita(im: Image.Image) -> Image.Image:
    """Una imagen con transparencia como figurita: recortada a su contenido, centrada en el cuadro y con el borde
    blanco de las figuritas troqueladas."""
    im = im.convert("RGBA")
    caja = im.split()[3].point(lambda v: 255 if v > 24 else 0).getbbox()
    im = im.crop(caja)
    borde = 8
    lugar = ALBUM_LADO - 2 * (borde + 6)
    k = lugar / max(im.size)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    lienzo = Image.new("RGBA", (ALBUM_LADO, ALBUM_LADO), (0, 0, 0, 0))
    lienzo.paste(im, ((ALBUM_LADO - im.width) // 2, (ALBUM_LADO - im.height) // 2), im)
    # el borde blanco: la silueta engordada (desenfocada y vuelta a cortar: engorda en redondo)
    gordo = lienzo.split()[3].point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.GaussianBlur(borde * 0.7))
    gordo = gordo.point(lambda v: 255 if v > 26 else 0).filter(ImageFilter.GaussianBlur(1.1))
    blanco = Image.new("RGBA", lienzo.size, (255, 255, 255, 0))
    blanco.putalpha(gordo)
    return Image.alpha_composite(blanco, lienzo)


def album() -> None:
    out = OUT / "album"
    out.mkdir(parents=True, exist_ok=True)
    paginas, hechas = [], set()
    for pid, nombre, color, carpeta in ALBUM:
        src = SRC / carpeta
        figus = []
        if carpeta.startswith("carrera/"):
            # (la imagen que se usó para el modelo: si se repitió, la última, imagen_2.png, imagen_3.png...)
            fuentes = [(d.name, sorted(d.glob("imagen*.png"))[-1]) for d in sorted(src.iterdir())
                       if d.is_dir() and list(d.glob("imagen*.png"))]
        else:
            fuentes = [(f.stem.lower(), f) for f in sorted(src.glob("*.png"))]
        for fid, ruta in fuentes:
            im = Image.open(ruta)
            if carpeta.startswith("carrera/"):
                im = album_recorte(im)
            nombre_png = f"{pid}_{fid}.png"
            figurita(im).save(out / nombre_png, optimize=True)
            hechas.add(nombre_png)
            figus.append(f"{pid}_{fid}")
        paginas.append({"id": pid, "nombre": nombre, "color": color, "figus": figus})
    for viejo in out.glob("*.png"):
        if viejo.name not in hechas:
            viejo.unlink()
            viejo.with_name(viejo.name + ".import").unlink(missing_ok=True)
    (out / "album.json").write_text(json.dumps({"paginas": paginas}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    lossy_imports(out, ALBUM_QUALITY)
    print("álbum:", ", ".join(f"{p['id']} {len(p['figus'])}" for p in paginas), "·", len(hechas), "figuritas")


if __name__ == "__main__":
    if "--sync" in sys.argv:
        sync()
    elif "--puzzle" in sys.argv:    # solo las ilustraciones del rompecabezas
        puzzles()
    elif "--album" in sys.argv:     # solo las figuritas del álbum (después, importar)
        album()
    elif "--ropa" in sys.argv:      # solo la ropa del Maquillaje
        ropa_maquillaje()
    elif "--carrera" in sys.argv:   # solo lo de la Carrera
        carrera()
    elif "--lugares" in sys.argv:   # solo los modelos de los lugares de la Carrera (la playa)
        lugares()
    elif "--tiny" in sys.argv:   # solo los mapas de los modelos de Meshy (todos, o los que se nombren después)
        meshy_models(Image.open(CALCO / "frente.png").convert("RGB"), sys.argv[sys.argv.index("--tiny") + 1:])
    else:
        main()
