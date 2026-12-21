"""Los modelos de los lugares de la Carrera (la playa: palmeras, sombrillas, pelotas...) pedidos a Meshy.

    python tools/tiny3d/meshy_escena.py --lista                 # qué hay, qué se pidió y cuánto costaría lo que falta (gratis)
    python tools/tiny3d/meshy_escena.py playa palmera imagen    # la imagen de diseño (9 créditos)
    python tools/tiny3d/meshy_escena.py playa palmera modelo    # el modelo 3D con textura, a partir de esa imagen (30)
    (agregando "otra" se repite el paso aunque ya esté hecho)

GASTA CRÉDITOS: cada pedido necesita el OK escrito de Ezequiel con el costo a la vista (CLAUDE.md, "Meshy").
Pedido de Ezequiel (01/12/2026): "Usemos modelos bien lindos para las cosas [...] sombrillas, pelotas de playa,
palmeras, verano playa!".

Cada cosa va en dos pasos, como la ropa: primero la imagen (Text to Image, nano-banana-pro), que se mira contra la
paleta de Tiny antes de seguir; después el modelo (Image to 3D, Meshy 7.1, textura 2K sin la luz pintada, malla
rehecha liviana: son cosas que se repiten muchas veces en pantalla, en un celular). Todo queda en
art_source/carrera/<lugar>/<cosa>/ (imagen.png, modelo.glb, tareas.json con los pedidos y lo gastado).
"""
import json
import os
import socket
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from meshy_ropa import API, call, uri  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
socket.setdefaulttimeout(180)  # (sin tope, una descarga con la conexión cortada quedaba esperando para siempre)
OUT = Path(__file__).resolve().parents[2] / "art_source" / "carrera"
COST = {"imagen": 9, "modelo": 30}
# Tope de este script (todo lo de los lugares de la Carrera): los 546 de la playa, la monedita y el corazón, más los
# 1.482 de Dulces, Nieve y lo que cruza en la playa (38 cosas; OK de Ezequiel del 15/12/2026: "Y sí, pedí"), más los
# 780 del Parque (20 cosas; Ezequiel, 21/12/2026: "ya recargué los créditos de Meshy, completemos todos los modelos
# que falten"; ese día el saldo era de 2.033 y lo que falta entre Parque, Bosque, Show y Mar, 2.847: se sube el tope
# de a un lugar, a medida que se pide). Más 9: la imagen de la torre del Parque se repitió (vino con un paisaje de fondo).
# Más 1.053: el Fondo del mar entero (27 cosas; Ezequiel, 21/12/2026: "El Mar quiero que sea el primero y el más
# completo, después bosque y rollers y después show"); ese día quedaban 1.244.
# Más 39: los rollers que se juntan en el camino (comun/rollers).
BUDGET = 3918  # (más 9: la imagen de la medusa se repitió: vino con corales y piedritas debajo, y en el juego flota)
IMG_MODEL = "nano-banana-pro"

STYLE = ("Stylized 3D game asset for a cute children's mobile game about a fashion doll, in a sunny summer beach "
         "world. Toy-like and adorable: soft, rounded, chunky shapes with thick parts (nothing thin or wispy), smooth "
         "matte surfaces with gentle hand-painted shading, clean bright candy colors (bubblegum pink, turquoise, "
         "lilac, warm yellow, cream white, golden sand, fresh green). No realism, no dirt, no wear, no text, no "
         "letters, no logo, no people, no animals. One single object, centered, the whole object inside the frame with "
         "a margin around it, seen in a three-quarter view from slightly above. Pure white background, soft even "
         "studio lighting, no cast shadow on the floor.")

# El mundo y la paleta de cada lugar (la playa usa STYLE tal cual). El fondo de la nieve no es blanco: con nieve
# blanca sobre fondo blanco, al pasar la imagen a 3D se pierde el borde.
MUNDOS = {
    "parque": ("in a cheerful pastel toy park on a sunny day",
               "bubblegum pink, turquoise, lilac, warm yellow, cream white, mint green", "Pure white background"),
    "dulces": ("in a pastel candy land where everything is made of sweets",
               "bubblegum pink, turquoise, lilac, warm yellow, cream white, mint green, strawberry red, milk "
               "chocolate brown", "Pure white background"),
    "nieve": ("in a snowy Christmas village",
              "Christmas red, pine green, snow white, gold, bubblegum pink, turquoise, lilac",
              "Plain flat light blue-grey background"),
    "mar": ("at the bottom of a magical pastel sea, underwater",
            "turquoise, aqua blue, coral pink, bubblegum pink, lilac, warm yellow, cream white, golden sand, seafoam "
            "green", "Plain flat light warm grey background"),
}


def estilo_de(lugar, cfg):
    if cfg.get("frente"):
        return STYLE_FRENTE
    e = STYLE
    if lugar in MUNDOS:
        mundo, paleta, fondo = MUNDOS[lugar]
        a, b = "in a sunny summer beach world", ("bubblegum pink, turquoise, lilac, warm yellow, cream white, golden "
                                                 "sand, fresh green")
        assert a in e and b in e and "Pure white background" in e
        e = e.replace(a, mundo).replace(b, paleta).replace("Pure white background", fondo)
    if cfg.get("ser"):  # (un personaje o un animal de juguete: se saca el "sin personas ni animales")
        assert ", no people, no animals" in e
        e = e.replace(", no people, no animals", "")
    return e


# Para las piezas chatas y simétricas (la monedita, el corazón): de frente exacto. Meshy pinta bien solo lo que se ve
# en la imagen, así que después la mitad de adelante se espeja hacia atrás (build_assets, "espejo").
STYLE_FRENTE = ("Stylized 3D game collectible for a cute children's mobile game about a fashion doll. Toy-like and "
                "adorable: chunky, rounded, glossy, like polished candy or a toy treasure, with soft clean highlights. "
                "No realism, no dirt, no wear, no text, no letters, no numbers, no logo. One single object, centered, "
                "the whole object inside the frame with a margin around it, seen exactly from the front, perfectly "
                "symmetrical, standing upright. Pure white background, soft even studio lighting, no cast shadow.")

# cosa -> {"que": la descripción para la imagen, "caras": cuántos triángulos para el juego, "alto": metros en el juego}
COSAS = {
    "comun": {  # lo que se junta en todos los lugares
        "moneda": {"alto": 0.46, "caras": 3000, "frente": True, "que": (
            "A thick, chunky gold coin, perfectly round, facing the camera. A raised, smooth, rounded rim, and in "
            "the center a big puffy embossed heart in glossy bubblegum pink. Polished shiny warm gold.")},
        "corazon": {"alto": 0.8, "caras": 3000, "frente": True, "que": (
            "A big puffy heart, like an inflated glossy candy heart, in bubblegum pink with a lighter pink shine "
            "near the top left, and a thin, smooth, shiny white rim all around its edge.")},
        # Los rollers que se encuentran en el camino (Ezequiel, 21/12/2026: "agreguemos rollers como un objeto que nos
        # podemos encontrar en el juego de carrera"; "hay que hacer el modelo de rollers"; "diseñá vos"). Diseño mío:
        # patín de cuatro ruedas, bota blanca que combina con todos los conjuntos, con la paleta de Tiny.
        "rollers": {"alto": 0.75, "caras": 5000, "que": (
            "One single classic quad roller skate, a toy for a doll: a chunky white high-top boot with a bubblegum "
            "pink toe cap and a bubblegum pink heel, lilac laces tied in a small bow, a small pink heart on its side, "
            "a lilac sole plate, four big chunky turquoise wheels with warm yellow hubs (two at the front, two at the "
            "back) and a round pink toe stop at the front. Glossy and cute. Seen from its side, a little from the "
            "front and from above, the toe pointing to the left. Only one skate, nothing else.")},
    },
    "playa": {
        "palmera_0": {"alto": 4.6, "caras": 9000, "que": (
            "A tall tropical palm tree. A gently curved light brown trunk with soft horizontal rings, getting "
            "slightly thinner towards the top. A full crown of eight broad, thick, glossy green palm fronds that "
            "arch outwards and droop at the tips, each frond a single thick leaf shape with a few big notches, and "
            "three small brown coconuts under the crown. A tiny mound of golden sand at the base.")},
        "palmera_1": {"alto": 3.2, "caras": 8000, "que": (
            "A short, chubby tropical palm tree leaning to one side. A thick light brown trunk with soft rings, "
            "wider at the base. A crown of six big, thick, rounded green palm fronds, and two coconuts. A tiny mound "
            "of golden sand at the base.")},
        "sombrilla": {"alto": 2.4, "caras": 8000, "que": (
            "A beach set: a big beach umbrella with wide bubblegum pink and white stripes and a scalloped edge, on a "
            "white pole planted in the sand, and under it a wooden deck chair with turquoise and white striped "
            "fabric, standing on a small round patch of golden sand. Next to the chair, a yellow toy bucket.")},
        "pelota": {"alto": 1.25, "caras": 3000, "que": (
            "A big inflatable beach ball, perfectly round, with six glossy vertical segments: bubblegum pink, white, "
            "turquoise, white, warm yellow, white, and a small white round cap on top. Nothing else.")},
        "castillo": {"alto": 1.7, "caras": 9000, "que": (
            "A big toy-like sand castle made of smooth golden sand: a square base with battlements, four round "
            "corner towers with cone tops, and a taller round central tower. A small arched door. Little triangular "
            "flags on the towers, pink and turquoise. A turquoise toy bucket and a pink toy shovel leaning on it.")},
        "flotador": {"alto": 1.6, "caras": 8000, "que": (
            "A giant inflatable pool float shaped like a flamingo, standing upright on the ground: a big chubby "
            "bubblegum pink ring, with a tall curved neck and a round head with a yellow and black beak and a cute "
            "simple eye, and two small rounded wings. Glossy vinyl with soft highlights and visible seams.")},
        "tabla": {"alto": 0.55, "caras": 5000, "que": (
            "A low hurdle made with a surfboard: a short, wide, bubblegum pink surfboard with one white and one "
            "turquoise stripe along it, lying flat and horizontal across two small, low wooden trestles. The board is "
            "seen from its long side. It is low: about knee height.")},
        "caseta": {"alto": 2.9, "caras": 7000, "que": (
            "A small wooden beach hut with wide vertical turquoise and white stripes, a pitched white roof with a "
            "scalloped pink trim, a small pink door with a heart-shaped window, one round window, and a pink and "
            "white lifebuoy hanging on the front wall. Standing on a low wooden deck.")},
        "velero": {"alto": 2.8, "caras": 5000, "que": (
            "A small toy sailboat: a rounded cream white hull with a turquoise stripe, a short wooden mast, a big "
            "bubblegum pink triangular mainsail and a small white front sail, and a tiny yellow pennant on top. "
            "Thick sails, like a bath toy. The whole hull is visible (no water).")},
        "faro": {"alto": 7.5, "caras": 7000, "que": (
            "A cute lighthouse standing on a small rounded grey rock: a tapering round tower with wide bubblegum "
            "pink and white horizontal stripes, a balcony with a railing, a glass lantern room with a warm yellow "
            "light inside and a turquoise domed roof with a little ball on top, and a small arched door.")},
        "heladeria": {"alto": 3.3, "caras": 9000, "que": (
            "A small ice cream stand kiosk: a little cream white wooden booth with a counter, a bubblegum pink and "
            "white striped awning with a scalloped edge, and on its roof a giant ice cream cone with three scoops "
            "(pink, turquoise and vanilla) and a red cherry on top. A small menu board with only little ice cream "
            "drawings (no letters).")},
        "guardavidas": {"alto": 3.4, "caras": 7000, "que": (
            "A lifeguard tower chair: a tall white wooden chair on four splayed legs with a small ladder in front, a "
            "turquoise seat, a small bubblegum pink sunshade roof, a pink and white lifebuoy hanging on its side and "
            "a small warm yellow flag on a pole.")},
        # lo que cruza de costado a la altura de la cabeza (hay que agacharse): 4,2 m de punta a punta
        "pasa": {"alto": 1.3, "caras": 10000, "ser": True, "que": (
            "Two cute chubby white toy seagulls flying side by side, far apart, with their thick rounded wings "
            "spread, each one holding in its yellow beak one end of a thick, chunky bunting: a fat rope with big "
            "thick triangular pennant flags in bubblegum pink, turquoise, warm yellow and lilac hanging close "
            "together. In the middle of the bunting hangs a big round smiling sun sign in warm yellow with short "
            "thick rays. One long horizontal object, much wider than tall, seen from the front.")},
    },
    "dulces": {
        "cupcake": {"alto": 1.5, "caras": 6000, "que": (
            "A giant cupcake: a pleated turquoise paper cup and a big swirl of bubblegum pink frosting piled high "
            "in three thick rings, with a few chunky colorful sprinkles and a shiny red cherry on top.")},
        "donas": {"alto": 1.5, "caras": 7000, "que": (
            "A stack of three giant donuts lying flat one on top of the other, slightly offset: the bottom one with "
            "milk chocolate glaze, the middle one with bubblegum pink glaze, the top one with white glaze. Each "
            "glaze drips a little over the golden dough and has chunky colorful sprinkles.")},
        "gomita": {"alto": 1.3, "caras": 4000, "que": (
            "A giant gumdrop candy: a tall rounded jelly dome with a flat base, glossy raspberry red, coated all "
            "over with big sparkling white sugar crystals. Squishy and shiny. Nothing else.")},
        "macarons": {"alto": 1.5, "caras": 6000, "que": (
            "A tower of five giant macarons stacked one on top of the other, a little crooked like a playful pile, "
            "each a different pastel color from bottom to top: bubblegum pink, mint green, lilac, warm yellow, "
            "turquoise. Each macaron has a thick ruffled edge and a thick cream filling in the middle.")},
        "osito": {"alto": 1.5, "caras": 7000, "ser": True, "que": (
            "A giant gummy bear candy standing upright: a chubby jelly bear with round ears, short arms and legs "
            "and a simple cute face molded into the jelly, all in one single glossy strawberry red color, like a "
            "real gummy bear sweet. Nothing else.")},
        "barra": {"alto": 0.55, "caras": 4000, "que": (
            "A low hurdle made with a giant chocolate bar: a long, thick bar of milk chocolate divided into chunky "
            "squares, half unwrapped from a bubblegum pink wrapper with a silver foil edge, standing horizontally "
            "on its long edge across two short fat white marshmallows. It is low: about knee height, much wider "
            "than tall. Seen from its long side.")},
        "rodante": {"alto": 1.1, "caras": 3000, "que": (
            "A giant gumball, perfectly round and glossy, bubblegum pink with one thick white swirl stripe going "
            "around it like a spiral and a few big turquoise and warm yellow dots. Nothing else.")},
        "pasa": {"alto": 1.3, "caras": 10000, "que": (
            "Two chubby cotton candy clouds, one bubblegum pink and one turquoise, floating side by side far apart, "
            "joined by a thick, chunky hanging garland made of big wrapped candies, lollipops and gumdrops touching "
            "each other in a row, sagging a little in the middle. One long horizontal object, much wider than tall, "
            "seen from the front.")},
        "chupetin": {"alto": 2.4, "caras": 5000, "que": (
            "A giant swirl lollipop standing upright: a big, thick, round flat candy disc with a spiral of bubblegum "
            "pink and white, on a thick white stick with a turquoise ribbon bow tied under the candy. The stick is "
            "planted in a small mound of whipped cream.")},
        "paleta": {"alto": 2.4, "caras": 5000, "que": (
            "A giant heart-shaped lollipop standing upright: a thick, glossy strawberry red heart candy with a soft "
            "lighter shine, on a thick white stick with a lilac ribbon bow tied under the heart. The stick is "
            "planted in a small mound of whipped cream.")},
        "algodon": {"alto": 2.6, "caras": 5000, "que": (
            "A giant cotton candy standing upright: a huge fluffy puff made of big, soft, rounded lumps, bubblegum "
            "pink blending to lilac at the top, on a thick white paper cone with turquoise stripes.")},
        "caramelo": {"alto": 0.7, "caras": 3000, "que": (
            "A giant wrapped hard candy lying on the ground: a chubby round candy wrapped in glossy lilac paper "
            "with white polka dots, twisted at both ends into two thick fan-shaped wrapper ends. Nothing else.")},
        "helado": {"alto": 2.8, "caras": 6000, "que": (
            "A giant ice cream cone standing upright, its tip planted in a small mound of whipped cream: a golden "
            "waffle cone with a diamond pattern and three big round scoops stacked: bubblegum pink, mint green and "
            "vanilla, with thick melted drips, chocolate sauce on top, chunky colorful sprinkles and a red cherry.")},
        "casita": {"alto": 3.0, "caras": 9000, "que": (
            "A cute gingerbread house: walls of golden brown biscuit, a pitched roof covered with thick pink and "
            "white frosting that drips over the edges in scallops, a round door made of a chocolate cookie, two "
            "windows with white icing frames and heart-shaped panes, gumdrops and candy canes decorating the "
            "corners, and a small chimney with a puff of whipped cream on top.")},
        "torta": {"alto": 3.0, "caras": 9000, "que": (
            "A giant three-tier birthday cake: the bottom tier bubblegum pink, the middle tier turquoise, the top "
            "tier lilac, each tier with thick white frosting drips and a ring of cream puffs, decorated with "
            "strawberries and chunky sprinkles, and five thick striped candles on top with simple rounded yellow "
            "flames.")},
        "fuente": {"alto": 2.6, "caras": 9000, "que": (
            "A chocolate fountain with three round tiers, made of cream white porcelain with pink trim: thick, "
            "smooth milk chocolate flows from the top over each tier in a solid curtain into a round basin full of "
            "chocolate. Four chocolate-dipped strawberries stand on the rim of the basin.")},
        "arco": {"alto": 4.0, "caras": 8000, "que": (
            "A big archway made of two giant twisted licorice ropes, bubblegum pink and turquoise braided together, "
            "forming a rounded arch like a rainbow. Each foot of the arch is planted in a big scoop of whipped "
            "cream with a few gumdrops.")},
        "dona": {"alto": 1.6, "caras": 4000, "que": (
            "A giant donut standing upright on its edge like a wheel: golden dough with thick bubblegum pink glaze "
            "that drips, decorated with chunky colorful sprinkles. Nothing else.")},
        "malvavisco": {"alto": 0.9, "caras": 3000, "que": (
            "A big marshmallow: a chubby soft cylinder with rounded edges, with twisted stripes in pastel pink and "
            "white, squishy and matte. Nothing else.")},
        "galleta": {"alto": 0.9, "caras": 3000, "que": (
            "A giant round chocolate chip cookie standing upright on its edge, leaning a little: a thick golden "
            "biscuit with big dark chocolate chips and a bite taken out of one side. Nothing else.")},
        "cerezas": {"alto": 1.0, "caras": 3000, "que": (
            "A pair of giant glossy red cherries sitting on the ground, joined by two thick green stems that meet "
            "at the top, with one thick green leaf. Nothing else.")},
        "frutilla": {"alto": 1.2, "caras": 4000, "que": (
            "A giant strawberry sitting upright: plump and glossy, strawberry red with small yellow seeds and a "
            "crown of thick green leaves on top. Its bottom half is dipped in pink chocolate glaze with white "
            "sprinkles.")},
    },
    "nieve": {
        "muneco": {"alto": 1.7, "caras": 7000, "ser": True, "que": (
            "A cute snowman made of three chubby snowballs, wearing a red Santa hat with white fur trim and a white "
            "pompom and a turquoise scarf with fringe. A carrot nose, a happy smile and eyes made of black buttons, "
            "three round pink buttons on its belly, and two short thick stick arms with red mittens.")},
        "regalo": {"alto": 1.3, "caras": 4000, "que": (
            "A big Christmas gift box: a chunky cube wrapped in Christmas red paper with white snowflake dots, tied "
            "with a thick gold ribbon and a big puffy gold bow on top, with a soft cap of snow resting on the lid.")},
        "trineo": {"alto": 1.5, "caras": 9000, "que": (
            "A wooden toy sleigh loaded with Christmas presents: a red sleigh with curved golden runners, piled "
            "with four gift boxes of different sizes (pink, turquoise, lilac and green) with ribbons and bows, a "
            "small decorated Christmas tree sticking out, and a little snow on top.")},
        "baston": {"alto": 2.2, "caras": 3000, "que": (
            "A giant candy cane standing upright: a thick cane with a rounded hook at the top, with wide red and "
            "white diagonal stripes, glossy, and a green ribbon bow with a small gold bell tied below the hook. "
            "Nothing else.")},
        "valla": {"alto": 0.55, "caras": 5000, "que": (
            "A low hurdle: two short fat posts with red and white candy stripes and a round gold ball on top, "
            "joined by a thick fluffy green pine garland that hangs between them, with a big red bow in the middle "
            "and a few round ornaments in pink, gold and turquoise. It is low: about knee height, much wider than "
            "tall. Seen from its long side.")},
        "rodante": {"alto": 1.1, "caras": 3000, "que": (
            "A giant Christmas tree ball ornament, perfectly round and glossy, Christmas red with one wide gold "
            "zigzag band around its middle and big white snowflakes and stars, and a small gold cap with a ring on "
            "top. Nothing else.")},
        "pasa": {"alto": 1.5, "caras": 14000, "ser": True, "que": (
            "Santa Claus's flying sleigh pulled by three reindeer in a single row: a big red sleigh with gold trim "
            "and curved runners, full of gift boxes and a big sack, with a chubby cute Santa Claus sitting in it "
            "holding thick red reins, and in front of it three chubby cute brown toy reindeer with red harnesses "
            "and gold bells, the first one with a big round red nose, all in a galloping pose. One long horizontal "
            "object, much wider than tall, seen from the side.")},
        "arbol": {"alto": 3.0, "caras": 9000, "que": (
            "A chubby decorated Christmas tree: three thick rounded layers of pine green branches with snow "
            "resting on the edges, decorated with big round ornaments in red, gold, pink and turquoise, a thick gold "
            "garland spiraling around it and a big gold star on top. A short brown trunk in a small mound of snow, "
            "with two small gift boxes at its base.")},
        "reno": {"alto": 1.6, "caras": 8000, "ser": True, "que": (
            "A cute chubby toy reindeer standing: light brown with a cream belly, a big round shiny red nose, big "
            "friendly eyes, short thick rounded antlers, a red collar with a gold bell and a green scarf.")},
        "santa": {"alto": 1.9, "caras": 9000, "ser": True, "que": (
            "Santa Claus standing and waving one hand: a chubby cute cartoon toy Santa with a big fluffy white "
            "beard, rosy cheeks, a red suit with white fur trim, a black belt with a gold buckle, black boots and a "
            "red hat with a white pompom, carrying a big brown sack full of gifts over his shoulder.")},
        "pino": {"alto": 3.0, "caras": 6000, "que": (
            "A snowy pine tree: three thick rounded cone layers of dark pine green, each one covered with a thick "
            "soft cap of white snow that hangs over its edge, and a short brown trunk in a small mound of snow.")},
        "farol": {"alto": 2.6, "caras": 5000, "que": (
            "A Christmas street lamp: a thick dark green iron post wrapped with a spiral of red ribbon like a candy "
            "cane, with a classic lantern on top with warm yellow glass and snow resting on its roof, and a big red "
            "bow with pine leaves and a gold bell tied under the lantern.")},
        "casita": {"alto": 3.2, "caras": 9000, "que": (
            "A cozy little Christmas cottage: cream walls, a rounded red door with a green wreath, two windows "
            "glowing warm yellow, a steep roof covered with a thick blanket of snow with short thick icicles, a "
            "string of big colorful Christmas light bulbs along the edge of the roof, and a brick chimney with snow "
            "on top.")},
        "iglu": {"alto": 1.6, "caras": 5000, "que": (
            "An igloo made of big rounded blocks of light blue ice: a dome with a small arched entrance tunnel, a "
            "tiny red pennant flag on top and a string of big colorful Christmas bulbs over the entrance.")},
        "isla": {"alto": 1.0, "caras": 4000, "que": (
            "A small floating iceberg: a chunky block of light turquoise ice with rounded faceted sides and a flat "
            "top covered in thick white snow, with a tiny snowy pine tree and a little red gift box on top.")},
    },
    # El Fondo del mar (21/12/2026; Ezequiel: "El Mar quiero que sea el primero y el más completo"). Los 27 de la lista
    # que vio (docs/carrera_modelos_por_mapa.md). Los cardúmenes y el cardumen largo que cruza de costado salen de
    # copias del pececito; las variantes de color (coral, pez, medusa, anémona, tubos, abanico), del mismo modelo con
    # el matiz corrido. Lo que nada va de costado, mirando a la derecha (así entra a su lugar sin girarlo a ojo).
    "mar": {
        "cofre": {"alto": 1.2, "caras": 4000, "que": (
            "A closed pirate treasure chest: a chunky wooden chest painted lilac with thick golden bands, a rounded "
            "lid, and a big golden heart-shaped lock on the front, with two pink starfish and a few tiny shells "
            "stuck on it. Nothing else.")},
        "coral": {"alto": 0.9, "caras": 4000, "que": (
            "A branching coral: a chubby little coral tree with thick rounded branches like fat fingers, in coral "
            "pink with lighter pink rounded tips, growing from a small rounded sandy base. Nothing else.")},
        "ancla": {"alto": 1.9, "caras": 4000, "que": (
            "A big old ship anchor standing upright, stuck a little into a small mound of sand: thick and chunky, "
            "in soft turquoise metal, with a golden ring on top and a piece of thick cream rope tied to the ring "
            "and wrapped once around the anchor, and two pink starfish stuck on it.")},
        "anfora": {"alto": 1.7, "caras": 4000, "que": (
            "An ancient amphora, a tall clay vase with two handles, standing a little tilted in a small mound of "
            "sand: chubby, in warm cream and peach clay with a turquoise wavy band painted around its belly, and a "
            "small pink coral growing on its side.")},
        "almeja": {"alto": 0.6, "caras": 3000, "que": (
            "A giant clam shell, closed, lying on the sea floor: two thick ribbed wavy shells in lilac with a "
            "bubblegum pink wavy edge. It is low and wide: much wider than tall. Nothing else.")},
        "rodante": {"alto": 1.2, "caras": 4000, "ser": True, "que": (
            "A cute puffer fish inflated like a ball: a chubby sphere in warm yellow with a cream belly, covered in "
            "short, soft, rounded spikes, with big happy shiny eyes, a tiny smiling mouth with puffed cheeks, two "
            "tiny fins on its sides and a small tail. Only one fish.")},
        "pececito": {"alto": 0.4, "caras": 1200, "ser": True, "que": (
            "One tiny cute tropical fish, seen exactly from its side, swimming to the right: chubby and rounded, "
            "turquoise with one bubblegum pink stripe and a warm yellow tail, a big shiny eye and a little smile. "
            "Only one fish, nothing else.")},
        "pez": {"alto": 0.8, "caras": 2500, "ser": True, "que": (
            "One big cute tropical angelfish, seen exactly from its side, swimming to the right: chubby and "
            "rounded, with tall soft rounded fins, in bubblegum pink with lilac stripes and a warm yellow tail, a "
            "big shiny eye with long eyelashes and a little smile. Only one fish, nothing else.")},
        "mantarraya": {"alto": 0.4, "caras": 4000, "ser": True, "que": (
            "A cute manta ray gliding, seen from above and a little from the front: wide rounded wings, lilac on "
            "top with lighter round spots, two little rounded horns at the front, a long thick tail, and a tiny "
            "happy face with big shiny eyes. Thick and chubby, not thin.")},
        "tortuga": {"alto": 0.6, "caras": 4000, "ser": True, "que": (
            "A cute sea turtle swimming, seen from above and a little from its side: a chubby turtle with a "
            "rounded shell in mint green with pink heart-shaped plates, soft turquoise skin with lighter spots, "
            "four big rounded flippers spread out, and a big head with big shiny eyes and a smile.")},
        "ballena": {"alto": 2.3, "caras": 6000, "ser": True, "que": (
            "A cute chubby whale, seen exactly from its side, swimming to the right: a big rounded body in soft sky "
            "blue with a cream white ribbed belly, a small smiling mouth, a big shiny eye with eyelashes, pink "
            "blush on its cheek, two small flippers and a big tail fin raised. Only one whale, nothing else.")},
        "medusa": {"alto": 1.7, "caras": 3000, "ser": True, "que": (
            "A cute jellyfish: a rounded dome like a puffy mushroom cap in glossy bubblegum pink with lighter round "
            "spots and a frilly wavy edge, a tiny happy face with big shiny eyes on the dome, and six thick, "
            "short, curly tentacles hanging below it, in pink and lilac. The jellyfish floats alone: nothing below "
            "or around it, no ground, no corals, no rocks, no pebbles, no base.")},
        "alga": {"alto": 2.4, "caras": 2500, "que": (
            "A tall seaweed plant: three thick, wavy, ribbon-like leaves in seafoam green and turquoise rising from "
            "a small rounded sandy base with two pebbles. Tall and narrow. Nothing else.")},
        "roca": {"alto": 1.15, "caras": 3000, "que": (
            "A group of three smooth rounded sea rocks of different sizes piled together, in soft lilac grey, with "
            "patches of mint green moss, two small pink corals and a tiny yellow starfish on them.")},
        "estrella": {"alto": 0.2, "caras": 1500, "ser": True, "que": (
            "A chubby starfish lying flat, seen from above and a little from the side: five fat rounded arms, in "
            "bubblegum pink with small lighter round dots and a tiny happy face in the middle. Nothing else.")},
        "barco": {"alto": 4.4, "caras": 9000, "que": (
            "A small sunken wooden toy ship resting tilted on the sea floor: a chubby rounded hull in warm brown "
            "wood with a pink stripe, round portholes with golden rims, a hole in the hull, a broken mast with a "
            "torn lilac sail, and corals, seaweed and starfish growing on it.")},
        "anemona": {"alto": 1.0, "caras": 3000, "ser": True, "que": (
            "A sea anemone: a short fat rounded base and, on top, a big tuft of many thick, soft, rounded tentacles "
            "like fat fingers, in bubblegum pink with lilac tips. Nothing else.")},
        "cerebro": {"alto": 0.9, "caras": 3000, "que": (
            "A brain coral: a big rounded dome like half a ball, covered in a maze of thick, soft, wavy grooves, in "
            "warm yellow with turquoise inside the grooves, on a small sandy base. Nothing else.")},
        "tubos": {"alto": 1.0, "caras": 3000, "que": (
            "A tube coral: a cluster of seven fat rounded tubes of different heights standing together like organ "
            "pipes, open at the top, in lilac with turquoise rims, on a small rounded base. Nothing else.")},
        "abanico": {"alto": 1.3, "caras": 2500, "que": (
            "A sea fan coral, seen from the front: a wide, flat, rounded fan like a big leaf made of a thick lace "
            "of chunky branches, in coral pink, standing upright on a short thick stem with a small rounded base. "
            "Thick and chunky. Nothing else.")},
        "caracola": {"alto": 0.6, "caras": 2500, "que": (
            "A big spiral conch seashell lying on its side: chunky, with a pointed spiral tip and a wide rounded "
            "opening, peach and cream outside with soft stripes and a glossy bubblegum pink inside. Nothing else.")},
        "perla": {"alto": 1.0, "caras": 3000, "que": (
            "A giant clam shell wide open, like an open treasure: the lower shell lies flat and the upper shell "
            "stands open behind it, thick ribbed wavy shells in lilac with a soft pink inside, and resting inside, "
            "on a little pink cushion, one big, round, shiny white pearl.")},
        "columna": {"alto": 3.2, "caras": 3000, "que": (
            "An ancient Greek-style stone column from sunken ruins, standing upright: a thick fluted shaft in cream "
            "stone with a wide square base and a wide carved top, with seafoam green seaweed wrapped around it and "
            "pink corals growing at its base. Tall. Nothing else.")},
        "columna_rota": {"alto": 1.8, "caras": 4000, "que": (
            "A broken ancient stone column from sunken ruins: the bottom half of a thick fluted cream stone column "
            "still standing on its square base, and its broken top piece fallen beside it, with seaweed, a pink "
            "coral and a starfish on them.")},
        "burbujero": {"alto": 0.45, "caras": 2000, "que": (
            "A small underwater vent on the sea floor: a low rounded mound like a tiny chubby volcano made of "
            "smooth lilac and pink rock, with a round dark opening at the top and a few round pebbles around it. "
            "Low and wide. No bubbles, nothing else.")},
        "pulpo": {"alto": 1.1, "caras": 4000, "ser": True, "que": (
            "A cute octopus sitting on the sea floor: a big round head in lilac with pink blush cheeks, big shiny "
            "happy eyes and a little smile, and eight thick curly arms with round pink suckers spread around it.")},
        "cofre_abierto": {"alto": 1.35, "caras": 5000, "que": (
            "An open pirate treasure chest overflowing with treasure: a chunky wooden chest painted lilac with "
            "thick golden bands and its rounded lid wide open, full to the top with a heap of shiny gold coins, "
            "with a pearl necklace hanging over its edge, and a pink heart gem and a small golden crown on top of "
            "the heap.")},
    },
    # El Parque (el primer nivel). Pedido entero el 21/12/2026 (antes, SIN PEDIR: el 15/12 quedaban 33 créditos). Los doce primeros son los de la
    # lista que vio Ezequiel (468); los ocho de abajo, las piezas nuevas que se le sumaron al parque ese día (312).
    # Las variantes de color (regalo, árbol, casita, globo) salen del mismo modelo, con el matiz corrido en el juego.
    "parque": {
        "regalo": {"alto": 1.3, "caras": 4000, "que": (
            "A big gift box: a chunky cube wrapped in bubblegum pink paper with big white polka dots, tied with a "
            "thick white ribbon and a big puffy white bow on top. Nothing else.")},
        "torre": {"alto": 1.9, "caras": 6000, "que": (
            "A tower of two big toy blocks stacked a little crooked, like chunky wooden baby blocks with rounded "
            "corners: the bottom one warm yellow with a big pink star embossed on its front, the top one turquoise "
            "with a big white heart embossed on its front, and a bubblegum pink ball resting on top. Only the "
            "blocks, isolated: no scenery, no landscape and no other objects behind or around them.")},
        "valla": {"alto": 0.6, "caras": 4000, "que": (
            "A low toy hurdle: two short fat white posts with a turquoise ball on top, joined by one thick "
            "horizontal bar with wide bubblegum pink and white stripes. It is low: about knee height, much wider "
            "than tall. Seen from its long side.")},
        "rodante": {"alto": 1.0, "caras": 3000, "que": (
            "A big toy ball, perfectly round and glossy, with eight vertical segments that alternate a color and "
            "white: bubblegum pink, white, turquoise, white, warm yellow, white, lilac, white. Nothing else.")},
        "pasa": {"alto": 1.3, "caras": 10000, "que": (
            "A festive bunting carried by balloons: on the left and on the right, far apart, a bunch of three round "
            "glossy balloons in pink, turquoise, lilac and yellow, and between the two bunches a thick, chunky rope "
            "with big thick triangular pennant flags in pink, turquoise, yellow and lilac hanging close together, "
            "sagging a little in the middle. One long horizontal object, much wider than tall, seen from the front.")},
        "arbol": {"alto": 2.9, "caras": 7000, "que": (
            "A cute round toy tree: a short thick light brown trunk and a big fluffy crown made of four soft rounded "
            "lumps in bubblegum pink, like cotton candy, sprinkled with small white blossoms. A tiny patch of mint "
            "green grass at its base.")},
        "pino": {"alto": 2.6, "caras": 6000, "que": (
            "A cute toy pine tree: three thick rounded cone layers in fresh mint green, each one a little lighter "
            "than the one below, and a short light brown trunk. A tiny patch of mint green grass at its base.")},
        "casita": {"alto": 2.9, "caras": 9000, "que": (
            "A cute little toy cottage: cream white walls with rounded corners, a steep bubblegum pink roof with "
            "scalloped tiles, a rounded lilac door with a heart-shaped window, two windows with warm yellow panes "
            "and little flower boxes full of pink flowers, and a small chimney.")},
        "arbusto": {"alto": 0.8, "caras": 4000, "que": (
            "A round toy bush made of three soft rounded lumps in fresh mint green, dotted with small chunky "
            "flowers in pink, yellow and white. Nothing else.")},
        "globos": {"alto": 2.5, "caras": 5000, "que": (
            "A bunch of five big round glossy balloons (pink, yellow, lilac, turquoise and white) on thick strings "
            "tied to a small pink gift box that sits on the ground, with a big yellow star-shaped balloon on top of "
            "the bunch.")},
        "banderines": {"alto": 5.0, "caras": 8000, "que": (
            "A festive gateway: two tall white poles with a pink ball on top, far apart, joined near the top by a "
            "thick sagging rope with thirteen big thick triangular pennant flags in pink, turquoise, lilac and "
            "yellow hanging close together. Seen from the front.")},
        "meta": {"alto": 4.8, "caras": 10000, "que": (
            "A finish line arch made of balloons: two columns of big round glossy balloons joined at the top by an "
            "arch of balloons, all packed tightly together, in bubblegum pink, turquoise, lilac and warm yellow. "
            "Seen from the front.")},
        # las piezas nuevas del parque (15/12/2026)
        "banco": {"alto": 1.0, "caras": 5000, "que": (
            "A cute park bench made of thick wooden slats painted bubblegum pink and white, with turquoise side "
            "supports and armrests with rounded ends.")},
        "farol": {"alto": 2.4, "caras": 5000, "que": (
            "A cute park street lamp: a thick white post on a rounded base with two curved arms at the top, each "
            "holding a round glass globe glowing warm yellow under a small pink cap, and a pink ball on top of the "
            "post.")},
        "fuente": {"alto": 2.0, "caras": 9000, "que": (
            "A cute park fountain: a round cream white basin with a pink rim, full of turquoise water, a central "
            "column holding a smaller pink bowl, thick smooth streams of turquoise water falling from the bowl into "
            "the basin, and a rounded jet of water on top.")},
        "flores": {"alto": 0.5, "caras": 4000, "que": (
            "A small flower bed: a low rounded mound of mint green leaves with seven chunky daisy-like flowers on "
            "short thick stems, in pink, yellow, white and lilac, each with a round yellow center.")},
        "molinete": {"alto": 1.6, "caras": 4000, "que": (
            "A toy pinwheel: a thick white stick planted in a tiny mound of grass, with a big pinwheel of four thick "
            "curled blades in pink, turquoise, yellow and lilac and a white button in the center.")},
        "calesita": {"alto": 3.6, "caras": 12000, "que": (
            "A cute toy carousel: a round pink platform, a central white column, a cone roof with wide pink and "
            "white stripes and a scalloped turquoise edge with small round light bulbs, a gold ball on top, and six "
            "chunky little toy horses in pastel colors on golden poles.")},
        "glorieta": {"alto": 3.4, "caras": 9000, "que": (
            "A cute white park gazebo: a round raised floor, eight thick white columns with a low railing between "
            "them, and a bubblegum pink dome roof with a scalloped edge and a gold ball on top.")},
        "globo": {"alto": 3.0, "caras": 6000, "que": (
            "A cute hot air balloon: a big round balloon with wide vertical stripes in bubblegum pink and white and "
            "a scalloped turquoise band around its widest part, with a small wicker basket hanging below it by four "
            "thick ropes.")},
    },
}


def spent() -> int:
    return sum(t.get("creditos", 0) for f in OUT.glob("*/*/tareas.json") for t in json.loads(f.read_text()).values())


def book_of(lugar, cosa):
    d = OUT / lugar / cosa
    f = d / "tareas.json"
    return d, f, (json.loads(f.read_text()) if f.exists() else {})


def last(tasks, step):
    keys = sorted((k for k in tasks if k == step or k.startswith(step + "_")), key=lambda k: int(k.split("_")[1]) if "_" in k else 1)
    return keys[-1] if keys else None


def lista():
    falta = 0
    for lugar, cosas in COSAS.items():
        for cosa in cosas:
            _d, _f, tasks = book_of(lugar, cosa)
            hecho = {s: (tasks[last(tasks, s)].get("estado") == "SUCCEEDED" if last(tasks, s) else False) for s in COST}
            falta += sum(COST[s] for s in COST if not hecho[s])
            print(f"{lugar}/{cosa:13} imagen: {'sí' if hecho['imagen'] else 'no'} · modelo: {'sí' if hecho['modelo'] else 'no'}")
    print("gastado en lugares:", spent(), "de", BUDGET, "· falta pedir:", falta, "· saldo:", call("GET", API + "balance"))


def request(lugar, cosa, step, tasks, key, d, book):
    if spent() + COST[step] > BUDGET:
        raise SystemExit(f"tope de {BUDGET} créditos: van {spent()}")
    cfg = COSAS[lugar][cosa]
    if step == "imagen":
        estilo = estilo_de(lugar, cfg)
        url, body = API + "text-to-image", {"ai_model": IMG_MODEL, "prompt": cfg["que"] + " " + estilo, "aspect_ratio": "1:1"}
    else:
        img = d / (("imagen" + last(tasks, "imagen")[len("imagen"):]) + ".png")
        url, body = API + "image-to-3d", {
            "image_url": uri(img, 2048, "PNG"), "ai_model": "latest", "should_texture": True, "texture_resolution": "2k",
            "enable_pbr": False, "remove_lighting": True, "should_remesh": True, "topology": "triangle",
            "target_polycount": cfg["caras"], "save_pre_remeshed_model": True, "image_enhancement": True,
            "target_formats": ["glb"], "multi_view_thumbnails": True}
    t0 = time.time()
    try:
        tid = call("POST", url, body)["result"]
    except (TimeoutError, urllib.error.URLError) as e:
        # (si el pedido se corta por tiempo de espera, Meshy puede haberlo hecho y cobrado igual: se lo busca)
        print("el pedido se cortó (", e, "): busco si Meshy lo creó igual", flush=True)
        time.sleep(15)
        rows = call("GET", f"{url}?page_num=1&page_size=5&sort_by=-created_at")
        rows = rows if isinstance(rows, list) else rows.get("result", [])
        new = [r for r in rows if r.get("created_at", 0) / 1000 > t0 - 10]
        if not new:
            raise
        tid = new[0]["id"]
    tasks[key] = {"id": tid, "api": url.rsplit("/", 1)[1], "creado": time.strftime("%Y-%m-%d %H:%M"), "creditos": COST[step]}
    book.write_text(json.dumps(tasks, indent=1))
    used = call("GET", f"{url}/{tid}").get("consumed_credits")
    print(f"pedido hecho: {lugar}/{cosa} {key} {tid}; Meshy cobra {used} créditos", flush=True)
    if used is not None and used > COST[step]:
        try:
            call("DELETE", f"{url}/{tid}")
        except urllib.error.HTTPError as e:
            tasks[key]["creditos"] = used
            book.write_text(json.dumps(tasks, indent=1))
            print("OJO: cobró de más y ya no se pudo borrar:", e, flush=True)
            return
        tasks[key].update(creditos=0, borrado=True)
        book.write_text(json.dumps(tasks, indent=1))
        raise SystemExit(f"cobraba {used} (se esperaban {COST[step]}): pedido borrado")


def main():
    if len(sys.argv) < 4:
        return lista()
    lugar, cosa, step = sys.argv[1], sys.argv[2], sys.argv[3]
    assert step in COST and cosa in COSAS[lugar], "uso: meshy_escena.py <lugar> <cosa> imagen|modelo [otra]"
    d, book, tasks = book_of(lugar, cosa)
    d.mkdir(parents=True, exist_ok=True)
    key = last(tasks, step)
    if key is None or "otra" in sys.argv[4:]:
        n = 1 + sum(1 for k in tasks if k == step or k.startswith(step + "_"))
        key = step if n == 1 else f"{step}_{n}"
        request(lugar, cosa, step, tasks, key, d, book)
    else:
        print("pedido ya hecho:", lugar, cosa, key, tasks[key]["id"])
    url = API + tasks[key]["api"]
    while True:
        t = call("GET", f"{url}/{tasks[key]['id']}")
        if t["status"] in ("SUCCEEDED", "FAILED", "CANCELED"):
            break
        print(key, "estado:", t["status"], t.get("progress"), flush=True)
        time.sleep(8 if step == "imagen" else 20)
    tasks[key]["creditos"] = t.get("consumed_credits", 0) if t["status"] == "SUCCEEDED" else 0
    tasks[key]["estado"] = t["status"]
    book.write_text(json.dumps(tasks, indent=1))
    if t["status"] != "SUCCEEDED":
        raise SystemExit("ERROR " + json.dumps(t.get("task_error", t))[:400])
    stem = step + key[len(step):]
    if step == "modelo":
        dst = d / f"{stem}.glb"
        urllib.request.urlretrieve(t["model_urls"]["glb"], dst)
        # (el modelo como salió, antes de rehacerle la malla: 47 MB que el juego no usa; con MESHY_SIN_ORIGINAL=1 no
        # se baja: el 15/12/2026, con la conexión lenta, cada uno tardaba más de diez minutos)
        if t["model_urls"].get("pre_remeshed_glb") and not os.environ.get("MESHY_SIN_ORIGINAL"):
            urllib.request.urlretrieve(t["model_urls"]["pre_remeshed_glb"], d / f"{stem}_original.glb")
        for name, u in (t.get("thumbnail_urls") or {}).items():
            urllib.request.urlretrieve(u, d / f"{stem}_muestra_{name}.png")
        print(dst.name, round(dst.stat().st_size / 1e6, 1), "MB; créditos:", t.get("consumed_credits"))
    else:
        for i, u in enumerate(t["image_urls"]):
            dst = d / (f"{stem}.png" if i == 0 else f"{stem}_{chr(97 + i)}.png")
            urllib.request.urlretrieve(u, dst)
            im = Image.open(dst)
            print(dst.name, im.size, im.mode, "; créditos:", t.get("consumed_credits"))
    print("gastado en lugares:", spent(), "de", BUDGET, "; saldo:", call("GET", API + "balance"))


if __name__ == "__main__":
    main()
