r"""Ropa 3D para Tiny con Meshy (https://docs.meshy.ai). GASTA CRÉDITOS: solo con OK escrito de Ezequiel (CLAUDE.md).
Cada prenda sale de un look de Diseño (art_source/ropa/<LOOK>.png) en tres pasos:
  vestir  (Image to Image, 9 créditos): la Tiny de verdad (art_source/ropa3d/tiny_frente.png, de ropa_vistas.py) con la
          prenda del look puesta, en su misma pose y encuadre -> <look>/vestida.png. Sirve de muestra y para saber
          dónde va la prenda sobre ESTE cuerpo.
  prenda  (Image to Image, 9): la prenda sola, sin Tiny, como en un maniquí invisible -> <look>/prenda.png
  modelo  (Image to 3D, 35: Meshy 7.1, geometría Ultra, textura 4K con PBR, sin rehacer la malla) -> <look>/prenda.glb
          y sus vistas de muestra. De ahí sigue ropa_ajuste.py (Blender), que la pone sobre el cuerpo.
  textura (Retexture, 10; optativo): la misma malla y el mismo UV con otra textura, descrita con un texto ("textura" en
          LOOKS) -> <look>/retexturada.glb. ropa_ajuste.py toma de ahí las imágenes si el archivo está.
  remalla (Remesh, 5; optativo): la malla rehecha por Meshy con menos triángulos ("caras" en LOOKS; 70 mil) y la
          textura vuelta a hornear -> <look>/remallada.glb. Para prendas que vienen con millones de caras (tul,
          volados): alivianadas en Blender quedan arrugadas como papel de aluminio. ropa_ajuste.py la usa si está.
    python tools/tiny3d/meshy_ropa.py <look> <paso> [otra]
Cada pedido se hace una sola vez (el id queda en art_source/ropa3d/<look>/tareas.json; si ya está, solo se espera y se
baja). Con "otra" se pide de nuevo ese paso (queda como <paso>_2, _3...) y pasa a ser el que usan los pasos que siguen.
Antes de pedir se mira el tope (BUDGET) contra lo gastado en todos los looks, y si Meshy cobra más de lo previsto el
pedido se borra enseguida (mientras está en cola, Meshy lo devuelve).
"""
import base64
import io
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from meshy_tiny import call  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "art_source" / "ropa"
OUT = ROOT / "art_source" / "ropa3d"
API = "https://api.meshy.ai/openapi/v1/"
# Tope de créditos. El 15/11/2026 Ezequiel dio el OK ("ok") con un tope de 150 para las dos primeras prendas y después,
# al pedir las botas, las correcciones y la física: "No importa el consumo de créditos". Queda un tope alto, para que
# un error del script no gaste de más (el 24/11/2026, con el LUCY_TEEN, iban 536 de 600: pasó a 1.000)
BUDGET = 1000
COST = {"vestir": 9, "prenda": 9, "modelo": 35, "textura": 10, "remalla": 5}     # lo que se espera que cobre cada paso
IMG_MODEL = "nano-banana-pro"
KEEP = ("Keep image 1 unchanged in everything else: the same doll, same face, same long blonde hair, same standing pose "
        "with both arms down at her sides, same body proportions, same camera, same framing and the same plain white "
        "background.")
ALONE = ("Product photo of only the {what} from this image. Remove the doll completely: no body, no head, no hair, no "
         "arms, no hands, no legs, no feet. Show the {what} alone, exactly as worn in the image: same shape, same folds, "
         "same size and same position in the frame, as if worn by an invisible ghost mannequin. The neck opening and "
         "the armholes are empty, and the inside of the back of the garment is visible through them. Straight front "
         "view, pure white background, soft even lighting, no shadow on the background, no hanger, no text.")
LOOKS = {
    "galaxia": {
        "fuente": "FASHION_GALAXY.png",
        "vestir": ("Image 1 is a 3D doll standing straight with her arms down, on a white background. Image 2 shows the "
                   "same doll character wearing a purple galaxy dress. Redraw image 1 with the doll wearing that exact "
                   "dress instead of her white sports top and white shorts. " + KEEP + " Bare legs and bare feet. The "
                   "dress must match image 2 exactly: sleeveless, purple and pink galaxy print fabric with tiny stars, "
                   "wide shoulder straps with a scoop neckline, a fitted bodice, a waist seam and a flared skater skirt "
                   "with soft folds that ends above the knees. No boots, no shoes, no jewelry, no accessories."),
        "prenda": ALONE.format(what="dress"),
    },
    # Las botas del look galaxia: botines lila con brillo y TACO cuadrado, como los de Diseño. (El primer intento,
    # "prenda" y "modelo" sin número en tareas.json, eran chatas, para que calzaran en el pie apoyado de Tiny: Ezequiel
    # las rechazó, "no son ni parecidas las botas, tienen taco las originales".) Se pide UNA sola bota, sacada derecho
    # del recorte del look de Diseño (original_botas.jpg), y ropa_calzado.py la espeja para el otro pie
    "botas_galaxia": {
        "fuente": "FASHION_GALAXY.png",
        "prenda_de": "original_botas.jpg",
        "formato": "1:1",
        "prenda": ("Image 1 shows the legs of a 3D doll wearing a pair of lilac glitter ankle boots with heels. Make a "
                   "product photo of ONE single boot of that pair, alone and empty: no leg, no foot, no doll, no second "
                   "boot. Copy the design of the boots in image 1 exactly: a high-heeled ankle boot covered all over in "
                   "lavender-lilac holographic glitter fabric with tiny sparkles; a chunky straight block heel, about "
                   "one third of the total height of the boot, covered in the same lilac glitter; a thin dark charcoal "
                   "outsole under the forefoot and a thin dark heel tip, with a clear arch gap between the heel and "
                   "the forefoot; a slim almond-shaped toe; a fine vertical zipper seam down the inner side; a plain, "
                   "straight top edge a little above the ankle, with a narrow shaft that fits close to the ankle. The "
                   "boot is hollow: the round opening at the top is empty and shows the lilac lining inside. Camera: "
                   "side three-quarter view from the outer side and slightly above; the toe points to the left and a "
                   "little towards the camera; the whole boot is in frame with some margin, standing upright on its "
                   "forefoot sole and its heel. Pure white background, soft even studio lighting, no cast shadow, no "
                   "text."),
    },
    # El vestido tornasolado del look FASHION_COLOR (24/11/2026, para las skins de la Carrera). Va con las botas del
    # galaxia, que en el dibujo son las mismas en un tono más claro
    "color": {
        "fuente": "FASHION_COLOR.png",
        "vestir": ("Image 1 is a 3D doll standing straight with her arms down, on a white background. Image 2 shows the "
                   "same doll character wearing a pastel iridescent party dress. Redraw image 1 with the doll wearing "
                   "that exact dress instead of her white sports top and white shorts. " + KEEP + " Bare legs and bare "
                   "feet. The dress must match image 2 exactly: strapless, with a fitted bodice in shiny holographic "
                   "satin that shifts between pale lilac, baby blue and pink, a ruffled sweetheart neckline, a satin "
                   "bow at the waist, and a short, full skirt made of three stacked tiers of the same iridescent "
                   "satin, each tier with a ruffle of purple tulle peeking out under its hem; the skirt ends well "
                   "above the knees. No boots, no shoes, no jewelry, no accessories."),
        # (con el texto de siempre, que habla de sisas, lo dibujó con breteles: este vestido es strapless)
        "prenda": ("Product photo of only the dress from this image. Remove the doll completely: no body, no head, no "
                   "hair, no arms, no hands, no legs, no feet. Show the dress alone, exactly as worn in the image: same "
                   "shape, same folds, same size and same position in the frame, as if worn by an invisible ghost "
                   "mannequin. It is a STRAPLESS dress: no shoulder straps, no sleeves, no armholes, nothing above the "
                   "ruffled sweetheart neckline. The top of the bodice is an open tube: its top edge is the ruffle, "
                   "and the inside of the back of the bodice is visible through the opening. Keep the satin bow at the "
                   "waist and the three tiers of the skirt with their purple tulle ruffles. Straight front view, pure "
                   "white background, soft even lighting, no shadow on the background, no hanger, no text."),
    },
    # El conjunto del look ADVENTURE entero, en una sola pieza (24/11/2026): remera amarilla de mangas largas, chaleco
    # menta abierto, riñonera lila cruzada y jogger cargo lila. Va con las zapatillas. Como tiene mangas y piernas, se
    # dibuja sobre la Tiny en pose A ("base": tools/tiny3d/ropa_vistas.py con ROPA_POSE=A): con los brazos pegados al
    # cuerpo, Meshy le pega la manga al torso. Los anteojos y la cola de caballo del dibujo no van (son del pelo)
    "adventure": {
        "fuente": "ADVENTURE.png",
        "base": "tiny_frente_A.png",
        "caras": 90000,
        "vestir": ("Image 1 is a 3D doll standing in an A-pose (arms held straight out away from her body, legs "
                   "apart), on a white background. Image 2 shows the same doll character wearing a pastel sporty "
                   "outfit. Redraw image 1 with the doll wearing that exact outfit instead of her white sports top and "
                   "white shorts. Keep image 1 unchanged in everything else: the same doll, same face, same long "
                   "blonde hair worn loose (no ponytail), same A-pose with both arms held straight out away from her "
                   "body and her legs apart, same body proportions, same camera, same framing and the same plain "
                   "white background. Bare feet, no shoes, no sunglasses. The outfit must match image 2 exactly: a "
                   "pale yellow long-sleeved crew-neck t-shirt with slim sleeves down to the wrists; over it a mint "
                   "aqua sleeveless padded vest with a stand-up collar, worn open at the front, with a mint zipper "
                   "along both front edges, a horizontal seam across the chest and an elastic drawcord hem at the "
                   "hips; a small lilac crossbody bag hanging at her right hip (the left side of the picture), its "
                   "lilac strap running diagonally across her chest up to her left shoulder; and lilac lavender "
                   "baggy cargo jogger pants with an elastic waistband and drawstring, a large cargo pocket with a "
                   "flap on the side of each thigh, and loose legs gathered by elastic cuffs at the ankles."),
        "prenda": ("Product photo of only the clothes from this image, the complete outfit as one set. Remove the "
                   "doll completely: no body, no head, no hair, no neck, no hands, no legs, no feet. Show the outfit "
                   "alone, exactly as worn in the image: same shapes, same folds, same size and same position in the "
                   "frame, as if worn by an invisible ghost mannequin standing in the same A-pose, with the two "
                   "sleeves held straight out away from the body and the two trouser legs apart. Keep every piece: "
                   "the pale yellow long-sleeved t-shirt, the open mint aqua padded vest with its stand-up collar, "
                   "the lilac crossbody bag with its strap across the chest, and the lilac baggy cargo jogger pants "
                   "with cargo pockets and gathered ankle cuffs. The neck opening, the two sleeve cuffs and the two "
                   "ankle cuffs are empty openings, and the inside of the fabric is visible through them. Straight "
                   "front view, pure white background, soft even lighting, no shadow on the background, no hanger, "
                   "no text."),
    },
    # Las zapatillas de correr del look ADVENTURE, para la Carrera (24/11/2026; Ezequiel: "las zapas las quiero
    # perfectas en 3D, no pintadas solamente"). Como las botas: UNA sola, sacada del recorte del look
    # (original_zapatillas.jpg), y ropa_calzado.py la espeja para el otro pie
    "zapatillas": {
        "fuente": "ADVENTURE.png",
        "prenda_de": "original_zapatillas.jpg",
        "formato": "1:1",
        "prenda": ("Image 1 shows the feet of a 3D doll wearing a pair of pastel running sneakers under lilac jogger "
                   "pants. Make a product photo of ONE single sneaker of that pair, alone and empty: no leg, no foot, no "
                   "sock, no doll, no pants, no elastic drawstring cord, no second shoe. Copy the design of the sneakers "
                   "in image 1 exactly: a chunky low-top running sneaker in soft pastel colors; pale lilac mesh panels "
                   "on the sides and on the toe box; light grey-lilac suede overlays on the toe bumper and around the "
                   "heel; pastel aqua-turquoise overlay stripes that run diagonally across the side and along the "
                   "eyestay; a pastel pink panel on the side of the heel collar; a pale yellow piece at the top of the "
                   "heel and a pale yellow tip on the tongue; flat aqua-turquoise laces through small pastel pink and "
                   "yellow lace loops; a padded grey-lilac collar and tongue; a thick, sculpted white midsole; and a "
                   "lilac-purple rubber outsole with chunky lugs that wraps up a little over the tip of the toe. The "
                   "shoe is hollow: the opening at the top is empty and shows the pale lilac lining inside, with the "
                   "laces tied in a small neat bow. Camera: side three-quarter view from the outer side and slightly "
                   "above; the toe points to the left and a little towards the camera; the whole sneaker is in frame "
                   "with some margin, standing flat on its sole. Stylized 3D cartoon render, matte soft materials, like "
                   "image 1. Pure white background, soft even studio lighting, no cast shadow, no text, no logo."),
    },
    # El look LUCY_TEEN en una pieza (24/11/2026, skin de la Carrera): suéter tejido a rayas pastel, de mangas globo,
    # metido en una pollera lila acampanada. El suéter va holgado y la pollera lleva física (ropa_ajuste.py y
    # ropa_conjunto.py). La cola de caballo y los aros del dibujo no van. Sobre la Tiny en pose T (tiny_frente_T.png,
    # ropa_vistas.py con ROPA_POSE=T): el primer intento fue en pose A, como el ADVENTURE (en tareas.json, los
    # pedidos "A_..."; sus archivos, en lucy/pose_A), y Meshy unió cada manga con el torso hasta casi la cintura, como
    # un ala de murciélago: con los brazos arriba (el festejo) la tela se abría en abanico
    "lucy": {
        "fuente": "LUCY_TEEN.png",
        "base": "tiny_frente_T.png",
        "formato_vestir": "1:1",
        "formato": "1:1",
        "caras": 90000,
        "vestir": ("Image 1 is a 3D doll standing in a T-pose (both arms stretched straight out horizontally to the "
                   "sides, legs slightly apart), on a white background. Image 2 shows the same doll character wearing "
                   "a pastel striped "
                   "knitted sweater and a lilac skirt. Redraw image 1 with the doll wearing that exact outfit instead "
                   "of her white sports top and white shorts. Keep image 1 unchanged in everything else: the same "
                   "doll, same face, same long blonde hair worn loose (no ponytail), same T-pose with both arms "
                   "stretched straight out horizontally to the sides and her legs slightly apart, same body "
                   "proportions, same camera, same framing and the same plain white background. The sleeves follow "
                   "the horizontal arms: each sleeve is a separate straight tube around its arm, clearly apart from "
                   "the body of the sweater below the armpit. Bare legs and bare feet: no shoes, no socks, no "
                   "tights. No earrings. The outfit must match image 2 exactly: an oversized chunky knitted crew-neck "
                   "sweater with a ribbed neckband, dropped shoulders and long balloon sleeves gathered into ribbed "
                   "cuffs at the wrists, in wide horizontal pastel stripes: from top to bottom lilac across the "
                   "shoulders and neckband, then pink, pale yellow, mint aqua and light periwinkle blue; each sleeve "
                   "carries the same stripes and ends in a lilac puff with a lilac ribbed cuff. The bottom of the "
                   "sweater is tucked into the skirt and blouses softly over its waistband. And a plain pastel lilac "
                   "high-waisted skater skirt: a smooth flat waistband at the natural waist and a short flared circle "
                   "skirt with soft folds that ends at mid-thigh, well above the knees."),
        "prenda": ("Product photo of only the clothes from this image, the complete outfit as one set. Remove the "
                   "doll completely: no body, no head, no hair, no neck, no hands, no legs, no feet. Show the outfit "
                   "alone, exactly as worn in the image: same shapes, same folds, same size and same position in the "
                   "frame, as if worn by an invisible ghost mannequin standing in the same T-pose, with the two "
                   "sleeves stretched straight out horizontally to the sides, each one a separate tube that joins "
                   "the body of the sweater only at the shoulder and the armpit. Keep both pieces: the oversized knitted sweater in "
                   "pastel stripes (lilac, pink, pale yellow, mint aqua, light blue) with its ribbed neckband and its "
                   "balloon sleeves ending in lilac ribbed cuffs, tucked into the lilac high-waisted flared skater "
                   "skirt with its flat waistband. The hair is gone, so the whole front of the sweater is visible, "
                   "with its stripes running straight across the chest and the shoulders. The neck opening and the "
                   "two sleeve cuffs are empty openings, and the inside of the knit is visible through them. The "
                   "skirt is SHORT, a mini skirt, exactly as in the image: keep its length, its width and its "
                   "outline unchanged; from the waistband to the hem it is shorter than the sweater is tall, and its "
                   "hem is one level, nearly straight horizontal line at the same height in the frame as in the "
                   "image (where the doll's mid-thighs were). Do not lengthen the skirt, do not make a high-low hem "
                   "and do not show the inside of the skirt. Everything below the hem of the skirt is plain white "
                   "background. Straight front view at the height of the waist, pure white background, soft even "
                   "lighting, no shadow on the background, no hanger, no text."),
        # (la primera vez, con "la pollera es una campana abierta: debajo del ruedo solo se ve su interior", la
        # dibujó larga hasta la rodilla y con el ruedo más largo atrás)
    },
    # Las zapatillas del look LUCY_TEEN: bajas, lisas, todas lilas. UNA sola, del recorte del look
    # (original_zapatillas_lila.jpg); ropa_calzado.py la espeja para el otro pie
    # Los rollers (21/12/2026; Ezequiel: "hay que hacer el modelo de rollers", "diseñá vos"). No hay dibujo de Diseño:
    # la imagen es un diseño propio (bota blanca, puntera y talón rosa, cordones lila, corazón, ruedas turquesa), hecha
    # con meshy_escena.py (comun/rollers) y copiada acá como prenda.png. Solo se pide el paso "modelo": el mismo modelo
    # sirve para los patines puestos y, alivianado, para el objeto que se junta en el camino.
    "rollers": {"fuente": None, "caras": 9000},   # (la malla rehecha: va al juego tal cual, sin alivianar en Blender)
    "zapatillas_lila": {
        "fuente": "LUCY_TEEN.png",
        "prenda_de": "original_zapatillas_lila.jpg",
        "formato": "1:1",
        "prenda": ("Image 1 shows the feet of a 3D doll wearing a pair of plain pastel lilac low-top sneakers. Make a "
                   "product photo of ONE single sneaker of that pair, alone and empty: no leg, no foot, no sock, no "
                   "doll, no second shoe. Copy the design of the sneakers in image 1 exactly: a simple, clean, "
                   "classic low-top lace-up court sneaker, all in one soft pastel lilac-lavender color, in smooth "
                   "matte leather; a plain rounded toe with no cap and no perforations; a lilac eyestay with five "
                   "pairs of small eyelets and flat lilac laces in the same color, tied in a small neat bow; a short "
                   "padded lilac tongue and a low padded lilac collar; and a flat cupsole of even thickness in a "
                   "slightly lighter lilac-white, with one fine stitched line running around its top edge. No logo, "
                   "no stripes, no patches, no other colors. The shoe is hollow: the opening at the top is empty and "
                   "shows the pale lilac lining inside. Camera: side three-quarter view from the outer side and "
                   "slightly above; the toe points to the left and a little towards the camera; the whole sneaker is "
                   "in frame with some margin, standing flat on its sole. Stylized 3D cartoon render, matte soft "
                   "materials, like image 1. Pure white background, soft even studio lighting, no cast shadow, no "
                   "text, no logo."),
    },
    "bailarina": {
        "fuente": "BAILARINA.png",
        "textura": ("Classic ballet costume. The leotard bodice and its thin straps are smooth plain pink satin. The "
                    "tutu skirt is made of layers of fine soft pink tulle, the upper layers the same pink as the "
                    "leotard and the lowest layers pale pink, almost white. Clean, even colors: no stains, no dark "
                    "patches, no painted shadows, no patterns."),
        "vestir": ("Image 1 is a 3D doll standing straight with her arms down, on a white background. Image 2 shows the "
                   "same doll character dressed as a ballerina. Redraw image 1 with the doll wearing that exact ballet "
                   "outfit instead of her white sports top and white shorts. " + KEEP + " The outfit must match image 2 "
                   "exactly: a pink ballet leotard with thin spaghetti straps and a soft sweetheart neckline, a short, "
                   "wide, fluffy pink tulle tutu skirt at the waist, sheer light pink ballet tights on her legs and "
                   "pink satin ballet slippers on her feet. Her hands rest lightly on top of the tutu. No jewelry."),
        "prenda": ALONE.format(what="pink leotard with its tulle tutu skirt (one piece, without the tights and without "
                                    "the slippers)"),
    },
}


def uri(im, side=1536, kind="JPEG"):
    """Una imagen como texto para mandarle a Meshy (achicada si hace falta; sobre blanco si trae transparencia)."""
    im = Image.open(im) if not isinstance(im, Image.Image) else im
    if im.mode == "RGBA":
        box = im.getchannel("A").getbbox()
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        im = bg.crop((max(box[0] - 40, 0), max(box[1] - 40, 0), min(box[2] + 40, im.width), min(box[3] + 40, im.height)))
    im = im.convert("RGB")
    if max(im.size) > side:
        k = side / max(im.size)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, kind, **({"quality": 93} if kind == "JPEG" else {}))
    return f"data:image/{kind.lower()};base64," + base64.b64encode(buf.getvalue()).decode()


def spent() -> int:
    return sum(t.get("creditos", 0) for f in OUT.glob("*/tareas.json") for t in json.loads(f.read_text()).values())


def latest(tasks, step):
    """El último pedido de un paso ("vestir", "vestir_2"...): (clave, nombre de su archivo sin la extensión)."""
    keys = sorted((k for k in tasks if k == step or k.startswith(step + "_")), key=lambda k: int(k.split("_")[1]) if "_" in k else 1)
    if not keys:
        return None, None
    k = keys[-1]
    return k, {"vestir": "vestida", "prenda": "prenda", "modelo": "prenda", "textura": "retexturada",
               "remalla": "remallada"}[step] + k[len(step):]


def request(look, step, tasks, key, book):
    cfg, d = LOOKS[look], OUT / look
    if spent() + COST[step] > BUDGET:
        raise SystemExit(f"tope: van {spent()} créditos de {BUDGET} y este paso cuesta {COST[step]}")
    if step == "vestir":
        url, body = API + "image-to-image", {"ai_model": IMG_MODEL, "prompt": cfg["vestir"], "aspect_ratio": cfg.get("formato_vestir", "3:4"),
                                             "reference_image_urls": [uri(OUT / cfg.get("base", "tiny_frente.png")), uri(SRC / cfg["fuente"], 1280)]}
    elif step == "textura":         # la misma malla (y su UV) con otra textura, descrita con un texto
        url, body = API + "retexture", {"input_task_id": tasks[latest(tasks, "modelo")[0]]["id"], "text_style_prompt": cfg["textura"],
                                        "ai_model": "latest", "enable_original_uv": True, "enable_pbr": True,
                                        "texture_resolution": "4k", "target_formats": ["glb"]}
    elif step == "remalla":         # la malla del último modelo, rehecha más liviana (triángulos), con su textura
        url, body = API + "remesh", {"input_task_id": tasks[latest(tasks, "modelo")[0]]["id"], "target_formats": ["glb"],
                                     "topology": "triangle", "target_polycount": cfg.get("caras", 70000)}
    elif step == "prenda":          # de la Tiny vestida o, si el look lo dice ("prenda_de"), de otra imagen de su carpeta
        ref = d / cfg["prenda_de"] if cfg.get("prenda_de") else d / f"{latest(tasks, 'vestir')[1]}.png"
        url, body = API + "image-to-image", {"ai_model": IMG_MODEL, "prompt": cfg["prenda"], "aspect_ratio": cfg.get("formato", "3:4"),
                                             "reference_image_urls": [uri(ref)]}
    else:
        _k, stem = latest(tasks, "prenda")
        url, body = API + "image-to-3d", {"image_url": uri(d / f"{stem}.png", 2048, "PNG"), "ai_model": "latest",
                                          "geometry_resolution": "4k", "should_texture": True, "texture_resolution": "4k",
                                          "enable_pbr": True, "should_remesh": False, "image_enhancement": True,
                                          "target_formats": ["glb"], "multi_view_thumbnails": True}
    t0 = time.time()
    try:
        tid = call("POST", url, body)["result"]
    except (TimeoutError, urllib.error.URLError) as e:
        # (24/11/2026: el pedido del modelo de LUCY_TEEN se cortó acá por tiempo de espera y Meshy lo hizo y lo cobró
        # igual. Antes de dar el error se busca en la lista de pedidos uno creado recién)
        print("el pedido se cortó (", e, "): busco si Meshy lo creó igual", flush=True)
        time.sleep(15)
        rows = call("GET", f"{url}?page_num=1&page_size=5&sort_by=-created_at")
        rows = rows if isinstance(rows, list) else rows.get("result", [])
        new = [r for r in rows if r.get("created_at", 0) / 1000 > t0 - 10]
        if not new:
            raise
        tid = new[0]["id"]
        print("recuperado:", tid, flush=True)
    tasks[key] = {"id": tid, "api": url.rsplit("/", 1)[1], "creado": time.strftime("%Y-%m-%d %H:%M"), "creditos": COST[step]}
    book.write_text(json.dumps(tasks, indent=1))
    used = call("GET", f"{url}/{tid}").get("consumed_credits")
    print(f"pedido hecho: {look} {key} {tid}; Meshy cobra {used} créditos", flush=True)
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
    look, step = sys.argv[1], sys.argv[2]
    d = OUT / look
    d.mkdir(parents=True, exist_ok=True)
    book = d / "tareas.json"
    tasks = json.loads(book.read_text()) if book.exists() else {}
    key, _stem = latest(tasks, step)
    if key is None or "otra" in sys.argv[3:]:
        n = 1 + sum(1 for k in tasks if k == step or k.startswith(step + "_"))
        key = step if n == 1 else f"{step}_{n}"
        request(look, step, tasks, key, book)
    else:
        print("pedido ya hecho:", look, key, tasks[key]["id"])
    url = API + tasks[key]["api"]
    while True:
        t = call("GET", f"{url}/{tasks[key]['id']}")
        if t["status"] in ("SUCCEEDED", "FAILED", "CANCELED"):
            break
        print(key, "estado:", t["status"], t.get("progress"), flush=True)
        time.sleep(8 if step in ("vestir", "prenda") else 20)
    tasks[key]["creditos"] = t.get("consumed_credits", 0) if t["status"] == "SUCCEEDED" else 0
    tasks[key]["estado"] = t["status"]
    book.write_text(json.dumps(tasks, indent=1))
    if t["status"] != "SUCCEEDED":
        raise SystemExit("ERROR " + json.dumps(t.get("task_error", t))[:400])
    _k, stem = latest(tasks, step)
    if step in ("modelo", "textura", "remalla"):
        dst = d / f"{stem}.glb"
        urllib.request.urlretrieve(t["model_urls"]["glb"], dst)
        for name, u in (t.get("thumbnail_urls") or {}).items():
            urllib.request.urlretrieve(u, d / f"{stem}_muestra_{name}.png")
        print(dst.name, round(dst.stat().st_size / 1e6, 1), "MB; texturas:", sorted((t.get("texture_urls") or [{}])[0]),
              "; créditos:", t.get("consumed_credits"))
    else:
        for i, u in enumerate(t["image_urls"]):
            dst = d / (f"{stem}.png" if i == 0 else f"{stem}_{chr(97 + i)}.png")
            urllib.request.urlretrieve(u, dst)
            im = Image.open(dst)
            print(dst.name, im.size, im.mode, "; créditos:", t.get("consumed_credits"))
    print("gastado en ropa:", spent(), "de", BUDGET, "; saldo:", call("GET", API + "balance"))


if __name__ == "__main__":
    main()
