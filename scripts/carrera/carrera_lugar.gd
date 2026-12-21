class_name CarreraLugar
extends RefCounted
## Un lugar con luz de verdad de la Carrera: la playa, la nieve, el reino de dulces, el bosque de hadas, el fondo del
## mar y el show de noche. Pedidos de Ezequiel (01/12/2026): "Hagamos más escenarios", "Usemos modelos bien lindos
## para las cosas, linda agua, linda arena [...] Iluminación dinámica" y "Seguí con el resto de los mapas [...] todos
## juntos".
## Todos comparten lo mismo: un camino de tres carriles (lugar_camino.gdshader, un estilo por lugar), el terreno de
## los costados con lomas (lugar_terreno), a veces algo líquido a la izquierda (lugar_liquido: mar, río, lago helado),
## un borde que va con cada tramo del piso y hace sombra (postes, hongos, tubos de luz) y las cosas (lugar_cosa). La
## luz es un sol con sombras que pone carrera.gd; cada lugar dice de qué color es lo iluminado y lo que queda a la
## sombra. Lo que cambia de un lugar a otro está en DEFS; la playa, además, tiene su clase (CarreraPlaya) porque sus
## cosas ya son modelos de Meshy. En los demás las cosas son piezas provisorias (CarreraPiezas) hasta tener los
## modelos.

## Por dónde se corta el terreno de costado (m desde el medio del camino): más fino cerca, donde se ve de cerca.
const TERRENO := [2.05, 3.0, 4.5, 6.5, 9.0, 12.0, 16.0, 22.0, 30.0, 42.0, 60.0]
const ORILLA := [-2.05, -2.8, -3.6, -4.4, -5.2, -6.2, -7.5, -9.0]  # a la izquierda, cuando hay algo líquido
const LIQUIDO := [-3.2, -4.0, -4.8, -5.6, -6.6, -8.0, -10.0, -13.0, -17.0, -23.0, -31.0, -43.0, -60.0]
const MAREA := 0.035  ## cuánto sube y baja lo líquido (m)

## Lo propio de cada lugar. `lomas`: cuánto se levanta el terreno lejos del camino (derecha, izquierda); `baja`:
## cuánto baja a la izquierda hacia lo líquido (0 = no hay); `luz_sol` y `luz_sombra`: el color de lo iluminado y de
## lo que queda a la sombra; `terreno`, `liquido`, `camino`: los valores de cada material (ver su shader);
## `decorado`: qué se pone a los costados; por zona, entre qué x, con qué chance y qué cosas ([nombre, peso, escala
## mínima, escala máxima, y opcional entre qué giros]); `y`: a esa altura en vez de apoyada en el terreno.
const DEFS := {
	# El parque (el primer lugar: Fácil). Hasta el 15/12/2026 era el único con formas de un color y luz pintada;
	# Ezequiel: "El parque dejalo bien lindo". Pasto con florcitas a los dos lados, paseo de baldosones rosas, y
	# cuatro franjas de cosas por lado, de las flores del borde a las casitas del fondo.
	"parque": {
		"lomas": Vector2(1.1, 1.1), "baja": 0.0,
		"luz_sol": Vector3(1.1, 1.05, 0.98), "luz_sombra": Vector3(0.66, 0.63, 0.9),
		"modelo": {"modelo_hueco": 0.8, "modelo_sombra": 1.15},  # (la luz de sus modelos, medida contra sus diseños)
		"terreno": {"clara": Color("c6f3d3"), "oscura": Color("9fe4b7"), "mojada": Color("9fe4b7"), "motas": 0.75, "relieve": 0.4},
		"fx": {"tono0": Color("fff6c9"), "tono1": Color("ff9ad6"), "tono2": Color("9af0ff"), "tono3": Color("d2b6ff")},
		"nada": {"rango": 1.5, "paso": 0.5},  # (las mariposas van y vienen sobre las flores de los costados)
		"camino": {"estilo": 6, "clara": Color("ffdcea"), "oscura": Color("ffc9df"), "raya_color": Color("ffffff")},
		"decorado": [
			{"x": [2.75, 3.15], "prob": 0.8, "cosas": [["flores", 4, 0.8, 1.3], ["arbusto", 2, 0.45, 0.7], ["farol", 1.3, 0.95, 1.05, [0, 0]], ["banco", 1.3, 0.9, 1.0, [-95, -85]], ["molinete", 1.0, 0.7, 0.9]]},
			{"x": [3.7, 5.4], "prob": 0.95, "cosas": [["arbol_0", 2, 0.85, 1.2], ["arbol_1", 2, 0.85, 1.2], ["arbol_2", 2, 0.85, 1.2], ["pino", 1.5, 0.85, 1.2], ["arbusto", 2, 0.9, 1.4], ["globos", 1.2, 1.0, 1.1], ["fuente", 0.7, 0.8, 0.95], ["flores", 1.5, 1.2, 1.8]]},
			{"x": [6.2, 9.5], "prob": 0.9, "largo": 3.0, "cosas": [["casita_0", 1.2, 0.9, 1.15, [-65, -35]], ["casita_1", 1.2, 0.9, 1.15, [-65, -35]], ["casita_2", 1.2, 0.9, 1.15, [-65, -35]], ["arbol_0", 1.2, 1.0, 1.5], ["arbol_1", 1.2, 1.0, 1.5], ["arbol_2", 1.2, 1.0, 1.5], ["calesita", 0.9, 0.85, 1.0], ["glorieta", 0.8, 0.9, 1.1]]},
			{"x": [10.5, 17.0], "prob": 0.95, "largo": 3.0, "cosas": [["arbol_0", 2, 1.4, 2.2], ["arbol_1", 2, 1.4, 2.2], ["arbol_2", 2, 1.4, 2.2], ["pino", 2.5, 1.3, 2.0], ["casita_0", 1, 1.1, 1.35, [-65, -35]], ["casita_1", 1, 1.1, 1.35, [-65, -35]], ["casita_2", 1, 1.1, 1.35, [-65, -35]]]},
			{"x": [-3.15, -2.75], "prob": 0.8, "cosas": [["flores", 4, 0.8, 1.3], ["arbusto", 2, 0.45, 0.7], ["farol", 1.3, 0.95, 1.05, [0, 0]], ["banco", 1.3, 0.9, 1.0, [85, 95]], ["molinete", 1.0, 0.7, 0.9]]},
			{"x": [-5.4, -3.7], "prob": 0.95, "cosas": [["arbol_0", 2, 0.85, 1.2], ["arbol_1", 2, 0.85, 1.2], ["arbol_2", 2, 0.85, 1.2], ["pino", 1.5, 0.85, 1.2], ["arbusto", 2, 0.9, 1.4], ["globos", 1.2, 1.0, 1.1], ["fuente", 0.7, 0.8, 0.95], ["flores", 1.5, 1.2, 1.8]]},
			{"x": [-9.5, -6.2], "prob": 0.9, "largo": 3.0, "cosas": [["casita_0", 1.2, 0.9, 1.15, [35, 65]], ["casita_1", 1.2, 0.9, 1.15, [35, 65]], ["casita_2", 1.2, 0.9, 1.15, [35, 65]], ["arbol_0", 1.2, 1.0, 1.5], ["arbol_1", 1.2, 1.0, 1.5], ["arbol_2", 1.2, 1.0, 1.5], ["calesita", 0.9, 0.85, 1.0], ["glorieta", 0.8, 0.9, 1.1]]},
			{"x": [-17.0, -10.5], "prob": 0.95, "largo": 3.0, "cosas": [["arbol_0", 2, 1.4, 2.2], ["arbol_1", 2, 1.4, 2.2], ["arbol_2", 2, 1.4, 2.2], ["pino", 2.5, 1.3, 2.0], ["casita_0", 1, 1.1, 1.35, [35, 65]], ["casita_1", 1, 1.1, 1.35, [35, 65]], ["casita_2", 1, 1.1, 1.35, [35, 65]]]},
			{"x": [6.0, 20.0], "prob": 0.1, "y": 7.5, "cosas": [["globo_0", 1, 1.0, 1.5, [0, 0]], ["globo_1", 1, 1.0, 1.5, [0, 0]]]},
			{"x": [-20.0, -6.0], "prob": 0.1, "y": 7.5, "cosas": [["globo_0", 1, 1.0, 1.5, [0, 0]], ["globo_1", 1, 1.0, 1.5, [0, 0]]]},
			{"x": [4.0, 8.0], "prob": 0.3, "y": 1.3, "cosas": [["mariposas", 1, 0.8, 1.2, [0, 0]]]},
			{"x": [-8.0, -4.0], "prob": 0.3, "y": 1.3, "cosas": [["mariposas", 1, 0.8, 1.2, [0, 0]]]},
		],
	},
	"playa": {
		"lomas": Vector2(1.0, 0.0), "baja": 0.42,
		"luz_sol": Vector3(1.1, 1.05, 0.97), "luz_sombra": Vector3(0.6, 0.6, 0.84),
		"modelo": {"modelo_hueco": 0.8, "modelo_sombra": 1.15},  # (como el Parque: la misma luz de día)
		"terreno": {"clara": Color(1.0, 0.9, 0.7), "oscura": Color(0.96, 0.79, 0.56), "mojada": Color(0.8, 0.62, 0.43)},
		"liquido": {},
		"camino": {"estilo": 0},
	},
	"nieve": {
		"lomas": Vector2(1.25, 0.0), "baja": 0.36,
		"luz_sol": Vector3(1.05, 1.02, 1.08), "luz_sombra": Vector3(0.55, 0.62, 1.0),
		# (sus diseños, sobre fondo oscuro: más color, sombras menos hondas y los blancos sin quemar)
		"viveza_modelo": 0.86, "modelo": {"modelo_hueco": 0.75, "modelo_sombra": 1.28, "modelo_sol": 0.95, "modelo_brillo": 0.6},
		"terreno": {"clara": Color("ffffff"), "oscura": Color("dfe6fb"), "mojada": Color("c6d6f5"), "brillitos": 1.3, "relieve": 0.6},
		"liquido": {"orilla": Color("f1f9ff"), "media": Color("bfdcf8"), "honda": Color("8cb8ee"), "olas": 0.0, "destella": 1.5},
		"camino": {"estilo": 2, "clara": Color("f6faff"), "oscura": Color("d3def6"), "raya_color": Color("ef6a86")},
		"fx": {"tono0": Color("ffe08a"), "tono1": Color("ff6a7c"), "tono2": Color("7dffa6"), "tono3": Color("8fd0ff")},
		"nada": {"rango": 11.0, "paso": 0.16},
		"decorado": [
			{"x": [3.2, 4.4], "prob": 0.88, "cosas": [["arbol", 4, 0.5, 0.75], ["baston", 3, 0.7, 1.0], ["farol", 1.5, 0.9, 1.0], ["regalos", 2.5, 0.8, 1.1], ["muneco", 1.5, 0.55, 0.7], ["reno", 1.8, 0.8, 1.0]]},
			{"x": [5.2, 7.5], "prob": 0.75, "cosas": [["arbol", 5, 0.9, 1.3], ["santa", 1.0, 0.95, 1.15, [-50, -10]], ["reno", 1.5, 0.9, 1.1], ["baston", 2, 1.1, 1.5], ["pino", 2, 0.8, 1.1]]},
			{"x": [8.5, 16.0], "prob": 0.95, "largo": 3.0, "cosas": [["arbol", 4, 1.4, 2.2], ["pino", 4, 1.1, 1.7], ["casita", 3.5, 0.95, 1.2, [-65, -35]], ["iglu", 1, 0.9, 1.2, [-70, -40]]]},
			{"x": [-3.7, -3.0], "prob": 0.65, "cosas": [["baston", 3, 0.6, 0.8], ["arbol", 2, 0.42, 0.55], ["muneco", 1.5, 0.5, 0.65], ["farol", 1.0, 0.85, 0.95], ["regalos", 2, 0.6, 0.8]]},
			{"x": [-30.0, -11.0], "prob": 0.12, "y": -0.2, "largo": 3.0, "cosas": [["isla", 1, 0.9, 1.6]]},
			{"x": [-4.0, 4.0], "prob": 0.07, "y": 7.5, "cosas": [["trineo_volador", 1, 1.0, 1.3, [0, 0]]]},
		],
	},
	"dulces": {
		"lomas": Vector2(1.3, 0.0), "baja": 0.4,
		"luz_sol": Vector3(1.1, 1.04, 1.0), "luz_sombra": Vector3(0.72, 0.6, 0.86),
		# (sus diseños son más claros y más brillosos, de golosina: sombras menos hondas y más brillo)
		"modelo": {"modelo_hueco": 0.55, "modelo_sombra": 1.26, "modelo_brillo": 1.8},
		"terreno": {"clara": Color("fff4e2"), "oscura": Color("ffd9ea"), "mojada": Color("f7a7cb"), "motas": 1.0, "brillitos": 0.9, "relieve": 0.45},
		"fx": {"tono0": Color("fff3c9"), "tono1": Color("ff9ad6"), "tono2": Color("9af0ff"), "tono3": Color("d2b6ff")},
		"liquido": {"orilla": Color("ffd0e4"), "media": Color("fa8fc0"), "honda": Color("ec5fa4"), "espuma_color": Color("fff6ea"), "destella": 0.7},
		"camino": {"estilo": 1, "clara": Color("f3c98b"), "oscura": Color("dba765"), "raya_color": Color("fffaf2")},
		"decorado": [
			{"x": [2.7, 3.05], "prob": 0.75, "cosas": [["gomitas", 4, 0.8, 1.2], ["caramelo", 2, 0.5, 0.7], ["caramelo_b", 2, 0.5, 0.7], ["cerezas", 2, 0.45, 0.65], ["galleta", 2, 0.5, 0.7]]},
			{"x": [3.5, 4.4], "prob": 0.95, "cosas": [["chupetin", 3, 0.8, 1.1], ["paleta", 3, 0.8, 1.1], ["baston", 2.5, 0.75, 1.0], ["osito_b", 1.5, 0.6, 0.85], ["osito_c", 1.5, 0.6, 0.85], ["frutilla", 1.5, 0.7, 1.0], ["dona", 1.5, 0.7, 0.95], ["cupcake", 1.2, 0.55, 0.75]]},
			{"x": [4.8, 6.4], "prob": 0.9, "cosas": [["algodon", 3, 0.9, 1.3], ["helado", 2.5, 0.8, 1.1], ["macarons", 1.5, 0.8, 1.1], ["dona_b", 1.5, 0.9, 1.3], ["chupetin", 2, 1.1, 1.5], ["paleta", 2, 1.1, 1.5], ["fuente", 1.2, 0.8, 1.0], ["torta", 1.5, 0.6, 0.85]]},
			{"x": [7.5, 10.5], "prob": 0.9, "largo": 3.0, "cosas": [["torta", 3, 1.1, 1.6], ["algodon", 3, 1.4, 2.0], ["helado", 2.5, 1.4, 2.0], ["chupetin", 2, 1.6, 2.2], ["osito", 1.5, 1.4, 2.0], ["casita", 2.5, 1.0, 1.25, [-65, -35]]]},
			{"x": [11.5, 18.0], "prob": 0.95, "largo": 3.0, "cosas": [["arco", 2.5, 1.0, 1.5, [-35, 35]], ["torta", 3, 1.8, 2.6], ["helado", 2.5, 2.0, 2.8], ["casita", 2, 1.1, 1.4, [-65, -35]], ["algodon", 3, 2.0, 2.8]]},
			{"x": [-3.7, -2.7], "prob": 0.9, "cosas": [["chupetin", 2, 0.55, 0.75], ["paleta", 2, 0.55, 0.75], ["caramelo", 2, 0.6, 0.9], ["gomitas", 3, 0.8, 1.1], ["cupcake", 1, 0.4, 0.5], ["baston", 2, 0.55, 0.75], ["cerezas", 1.5, 0.5, 0.7], ["galleta", 1.5, 0.5, 0.7]]},
			{"x": [-26.0, -8.5], "prob": 0.4, "y": -0.24, "largo": 3.0, "cosas": [["malvavisco", 2, 0.9, 1.5], ["dona_flota", 2.5, 1.0, 1.7]]},
		],
	},
	"bosque": {
		"lomas": Vector2(1.1, 1.0), "baja": 0.0,
		"luz_sol": Vector3(1.0, 1.0, 1.1), "luz_sombra": Vector3(0.5, 0.44, 0.92),
		"sombra_piso": Vector3(0.88, 0.86, 0.95),  # (más suave: las copas ya manchan todo el sendero)
		"terreno": {"clara": Color("7fe8c8"), "oscura": Color("6f9cf0"), "mojada": Color("5a7fd8"), "brillitos": 1.6, "relieve": 0.9},
		"camino": {"estilo": 3, "clara": Color("d6c2f2"), "oscura": Color("b39be2"), "raya_color": Color("fff7d6")},
		"fx": {"tono0": Color("fff0a0"), "tono1": Color("ff8fd6"), "tono2": Color("8fe8ff"), "tono3": Color("b99aff"), "sube": 2.6},
		"decorado": [
			{"x": [2.7, 3.1], "prob": 0.6, "cosas": [["aro", 3, 0.6, 0.9], ["flor_a", 2, 0.5, 0.75], ["flor_b", 2, 0.5, 0.75], ["hongo_rosa", 1, 0.25, 0.38], ["hongo_azul", 1, 0.25, 0.38]]},
			{"x": [3.6, 5.2], "prob": 0.95, "cosas": [["hongo_rosa", 2.5, 0.6, 1.05], ["hongo_azul", 2.5, 0.6, 1.05], ["hongo_violeta", 2.5, 0.6, 1.05], ["hongo_menta", 1.5, 0.6, 1.05], ["cristales_a", 1.5, 0.8, 1.2], ["cristales_b", 1.5, 0.8, 1.2], ["flor_a", 1.5, 1.0, 1.5], ["flor_b", 1.5, 1.0, 1.5], ["farol", 1.5, 0.9, 1.05]]},
			{"x": [5.8, 8.2], "prob": 0.9, "cosas": [["hongo_rosa", 2, 1.3, 2.0], ["hongo_azul", 2, 1.3, 2.0], ["hongo_violeta", 2, 1.3, 2.0], ["arbol_rosa", 2, 0.9, 1.2], ["arbol_azul", 2, 0.9, 1.2], ["arbol_violeta", 2, 0.9, 1.2], ["cristales_c", 1.5, 1.3, 1.9], ["casita", 1.5, 0.9, 1.1, [-65, -35]]]},
			{"x": [9.5, 17.0], "prob": 0.95, "largo": 3.0, "cosas": [["hongo_rosa", 2, 2.4, 3.6], ["hongo_azul", 2, 2.4, 3.6], ["hongo_violeta", 2, 2.4, 3.6], ["hongo_menta", 1, 2.4, 3.4], ["arbol_rosa", 1.5, 1.4, 2.0], ["arbol_azul", 1.5, 1.4, 2.0], ["arbol_violeta", 1.5, 1.4, 2.0], ["casita", 1.5, 1.2, 1.5, [-65, -35]]]},
			{"x": [-3.1, -2.7], "prob": 0.6, "cosas": [["aro", 3, 0.6, 0.9], ["flor_a", 2, 0.5, 0.75], ["flor_b", 2, 0.5, 0.75], ["hongo_violeta", 1, 0.25, 0.38], ["hongo_menta", 1, 0.25, 0.38]]},
			{"x": [-5.2, -3.6], "prob": 0.95, "cosas": [["hongo_rosa", 2.5, 0.6, 1.05], ["hongo_azul", 2.5, 0.6, 1.05], ["hongo_violeta", 2.5, 0.6, 1.05], ["hongo_menta", 1.5, 0.6, 1.05], ["cristales_a", 1.5, 0.8, 1.2], ["cristales_c", 1.5, 0.8, 1.2], ["flor_a", 1.5, 1.0, 1.5], ["flor_b", 1.5, 1.0, 1.5], ["farol", 1.5, 0.9, 1.05]]},
			{"x": [-8.2, -5.8], "prob": 0.9, "cosas": [["hongo_rosa", 2, 1.3, 2.0], ["hongo_azul", 2, 1.3, 2.0], ["hongo_violeta", 2, 1.3, 2.0], ["arbol_rosa", 2, 0.9, 1.2], ["arbol_azul", 2, 0.9, 1.2], ["arbol_violeta", 2, 0.9, 1.2], ["cristales_b", 1.5, 1.3, 1.9], ["casita", 1.5, 0.9, 1.1, [35, 65]]]},
			{"x": [-17.0, -9.5], "prob": 0.95, "largo": 3.0, "cosas": [["hongo_rosa", 2, 2.4, 3.6], ["hongo_azul", 2, 2.4, 3.6], ["hongo_violeta", 2, 2.4, 3.6], ["hongo_menta", 1, 2.4, 3.4], ["arbol_rosa", 1.5, 1.4, 2.0], ["arbol_azul", 1.5, 1.4, 2.0], ["arbol_violeta", 1.5, 1.4, 2.0], ["casita", 1.5, 1.2, 1.5, [35, 65]]]},
		],
	},
	"mar": {
		"lomas": Vector2(1.5, 1.4), "baja": 0.0,
		"luz_sol": Vector3(0.9, 1.1, 1.12), "luz_sombra": Vector3(0.36, 0.6, 0.86),
		"viveza_modelo": 0.87,  # (su luz verdosa apaga los colores cálidos: sus modelos, con más color)
		"sombra_piso": Vector3(0.92, 0.92, 0.96),  # (más suave: bajo el agua la luz es pareja, y lo que nada por arriba tapaba la sombra de Tiny)
		"terreno": {"clara": Color("f3e3b4"), "oscura": Color("d8c896"), "mojada": Color("c9b784"), "causticas": 1.0, "relieve": 0.8},
		"camino": {"estilo": 5, "clara": Color("fff0c6"), "oscura": Color("ecd9a4"), "raya_color": Color("ffffff")},
		"fx": {"tono0": Color("ffffff"), "tono1": Color("ff9ad6"), "tono2": Color("9af0ff"), "tono3": Color("ffe08a"), "sube": 3.2, "burbuja": 1.0},
		"haz": {"barre": 0.8, "fuerza": 0.33},
		"nada": {"rango": 8.0, "paso": 0.2},
		"decorado": [
			{"x": [2.6, 3.1], "prob": 0.85, "cosas": [["estrella", 3, 0.7, 1.1], ["caracola", 3, 0.6, 0.9], ["burbujero", 2.5, 0.6, 0.9], ["perla", 1.5, 0.5, 0.7], ["coral", 1.5, 0.35, 0.5], ["coral_b", 1.5, 0.35, 0.5]]},
			{"x": [3.5, 5.0], "prob": 0.95, "cosas": [["alga", 3, 0.8, 1.3], ["coral", 2, 0.7, 1.1], ["coral_b", 2, 0.7, 1.1], ["anemona", 2.5, 0.8, 1.2], ["anemona_b", 2.5, 0.8, 1.2], ["tubos", 2, 0.7, 1.1], ["abanico", 2, 0.8, 1.2], ["cerebro", 2, 0.7, 1.1], ["roca", 1.2, 0.6, 1.0], ["pulpo", 1.2, 0.7, 0.9], ["perla", 1.2, 0.8, 1.1]]},
			{"x": [5.4, 8.0], "prob": 0.92, "cosas": [["coral", 2.5, 1.2, 1.8], ["tubos_b", 2, 1.2, 1.8], ["abanico_b", 2, 1.3, 1.9], ["alga", 3, 1.4, 2.0], ["columna", 1.5, 0.9, 1.2], ["columna_rota", 1.5, 0.9, 1.2], ["cofre_abierto", 1.2, 0.9, 1.1, [-60, -20]], ["cerebro", 2, 1.2, 1.8], ["roca", 1.5, 1.2, 2.0]]},
			{"x": [9.0, 17.0], "prob": 0.95, "largo": 3.0, "cosas": [["coral", 3, 2.0, 3.0], ["coral_b", 3, 2.0, 3.0], ["alga", 3, 2.0, 3.0], ["roca", 2.5, 1.8, 3.0], ["barco", 1.2, 1.0, 1.3, [-60, -30]], ["columna", 2, 1.4, 2.0], ["tubos", 2, 2.0, 3.0]]},
			{"x": [-3.1, -2.6], "prob": 0.85, "cosas": [["estrella", 3, 0.7, 1.1], ["caracola", 3, 0.6, 0.9], ["burbujero", 2.5, 0.6, 0.9], ["perla", 1.5, 0.5, 0.7], ["coral", 1.5, 0.35, 0.5], ["coral_b", 1.5, 0.35, 0.5]]},
			{"x": [-5.0, -3.5], "prob": 0.95, "cosas": [["alga", 3, 0.8, 1.3], ["coral", 2, 0.7, 1.1], ["coral_b", 2, 0.7, 1.1], ["anemona", 2.5, 0.8, 1.2], ["anemona_b", 2.5, 0.8, 1.2], ["tubos_b", 2, 0.7, 1.1], ["abanico_b", 2, 0.8, 1.2], ["cerebro", 2, 0.7, 1.1], ["roca", 1.2, 0.6, 1.0], ["pulpo", 1.2, 0.7, 0.9], ["perla", 1.2, 0.8, 1.1]]},
			{"x": [-8.0, -5.4], "prob": 0.92, "cosas": [["coral_b", 2.5, 1.2, 1.8], ["tubos", 2, 1.2, 1.8], ["abanico", 2, 1.3, 1.9], ["alga", 3, 1.4, 2.0], ["columna", 1.5, 0.9, 1.2], ["columna_rota", 1.5, 0.9, 1.2], ["cofre_abierto", 1.2, 0.9, 1.1, [20, 60]], ["cerebro", 2, 1.2, 1.8], ["roca", 1.5, 1.2, 2.0]]},
			{"x": [-17.0, -9.0], "prob": 0.95, "largo": 3.0, "cosas": [["coral", 3, 2.0, 3.0], ["coral_b", 3, 2.0, 3.0], ["alga", 3, 2.0, 3.0], ["roca", 2.5, 1.8, 3.0], ["columna", 2, 1.4, 2.0], ["tubos_b", 2, 2.0, 3.0]]},
			{"x": [-6.0, 6.0], "prob": 0.85, "y": 3.8, "cosas": [["cardumen", 3, 1.3, 1.9, [0, 0]], ["cardumen_b", 3, 1.3, 1.9, [0, 0]], ["pez_a", 1.5, 0.9, 1.25, [0, 0]], ["pez_b", 1.5, 0.9, 1.25, [0, 0]]]},
			{"x": [-7.0, 7.0], "prob": 0.5, "y": 5.4, "cosas": [["mantarraya", 2, 1.1, 1.6, [0, 0]], ["tortuga", 2, 1.0, 1.4, [0, 0]], ["cardumen", 1.5, 1.5, 2.0, [0, 0]], ["cardumen_b", 1.5, 1.5, 2.0, [0, 0]]]},
			{"x": [3.4, 7.5], "prob": 0.3, "y": 2.4, "cosas": [["medusa", 1, 0.7, 1.1, [0, 0]], ["medusa_b", 1, 0.7, 1.1, [0, 0]]]},
			{"x": [-7.5, -3.4], "prob": 0.3, "y": 2.4, "cosas": [["medusa", 1, 0.7, 1.1, [0, 0]], ["medusa_b", 1, 0.7, 1.1, [0, 0]]]},
			{"x": [-9.0, 9.0], "prob": 0.3, "cosas": [["rayo", 1, 0.9, 1.3, [0, 0]]]},
			{"x": [13.0, 20.0], "prob": 0.07, "y": 7.0, "cosas": [["ballena", 1, 1.0, 1.4, [0, 0]]]},
			{"x": [-20.0, -13.0], "prob": 0.07, "y": 7.0, "cosas": [["ballena", 1, 1.0, 1.4, [0, 0]]]},
		],
	},
	"pop": {
		"lomas": Vector2(0.0, 0.0), "baja": 0.0,
		"luz_sol": Vector3(0.95, 0.85, 1.1), "luz_sombra": Vector3(0.3, 0.26, 0.6),
		"terreno": {"clara": Color("3a2a78"), "oscura": Color("241a55"), "mojada": Color("241a55"), "brillitos": 2.4, "relieve": 0.3},
		"camino": {"estilo": 4, "clara": Color("2a1d5e"), "oscura": Color("1c1344"), "raya_color": Color("ffffff")},
		"fx": {"tono0": Color("fff3c9"), "tono1": Color("ff6fb5"), "tono2": Color("57e0e0"), "tono3": Color("b99aff"), "sube": 2.8, "apuro": 2.6},
		"haz": {"barre": 2.4, "fuerza": 0.56},
		"decorado": [
			{"x": [2.7, 3.1], "prob": 0.75, "cosas": [["chispero", 3.5, 0.8, 1.1], ["globos", 2, 0.7, 0.9], ["parlante", 2, 0.45, 0.6], ["neon_estrella", 2, 0.5, 0.7]]},
			{"x": [3.6, 5.0], "prob": 0.95, "cosas": [["foco", 2, 0.9, 1.1], ["foco_b", 2, 0.9, 1.1], ["foco_c", 2, 0.9, 1.1], ["neon_corazon", 2, 0.8, 1.1], ["neon_estrella", 2, 0.8, 1.1], ["neon_nota", 2, 0.8, 1.1], ["neon_rayo", 1.5, 0.8, 1.1], ["bola", 2, 0.8, 1.0], ["parlante", 1.5, 0.7, 0.9], ["globos", 1.5, 0.9, 1.2]]},
			{"x": [5.8, 8.6], "prob": 0.95, "sombra": false, "cosas": [["publico", 5, 0.9, 1.1, [-90, -90]], ["torre", 2.5, 0.9, 1.2], ["pantalla", 2, 0.8, 1.0, [-60, -30]], ["bola", 1.5, 1.2, 1.6], ["neon_corazon", 1.5, 1.4, 1.9], ["neon_nota", 1.5, 1.4, 1.9]]},
			{"x": [10.0, 16.0], "prob": 0.95, "largo": 3.0, "sombra": false, "cosas": [["publico", 4, 1.1, 1.4, [-90, -90]], ["torre", 3, 1.2, 1.7], ["pantalla", 2.5, 1.3, 1.8, [-60, -30]], ["escenario", 1.6, 1.0, 1.3, [-70, -50]]]},
			{"x": [-3.1, -2.7], "prob": 0.75, "cosas": [["chispero", 3.5, 0.8, 1.1], ["globos", 2, 0.7, 0.9], ["parlante", 2, 0.45, 0.6], ["neon_estrella", 2, 0.5, 0.7]]},
			{"x": [-5.0, -3.6], "prob": 0.95, "cosas": [["foco", 2, 0.9, 1.1], ["foco_b", 2, 0.9, 1.1], ["foco_c", 2, 0.9, 1.1], ["neon_corazon", 2, 0.8, 1.1], ["neon_estrella", 2, 0.8, 1.1], ["neon_nota", 2, 0.8, 1.1], ["neon_rayo", 1.5, 0.8, 1.1], ["bola", 2, 0.8, 1.0], ["parlante", 1.5, 0.7, 0.9], ["globos", 1.5, 0.9, 1.2]]},
			{"x": [-8.6, -5.8], "prob": 0.95, "sombra": false, "cosas": [["publico", 5, 0.9, 1.1, [90, 90]], ["torre", 2.5, 0.9, 1.2], ["pantalla", 2, 0.8, 1.0, [30, 60]], ["bola", 1.5, 1.2, 1.6], ["neon_corazon", 1.5, 1.4, 1.9], ["neon_nota", 1.5, 1.4, 1.9]]},
			{"x": [-16.0, -10.0], "prob": 0.95, "largo": 3.0, "sombra": false, "cosas": [["publico", 4, 1.1, 1.4, [90, 90]], ["torre", 3, 1.2, 1.7], ["pantalla", 2.5, 1.3, 1.8, [30, 60]], ["escenario", 1.6, 1.0, 1.3, [50, 70]]]},
			{"x": [0.0, 0.0], "prob": 0.14, "y": 0.0, "cosas": [["arco", 1, 1.0, 1.0, [0, 0]]]},
		],
	},
}

## Los modelos de Meshy de los lugares (tools/tiny3d/meshy_escena.py; los deja listos tools/build_assets.py
## --lugares): assets/carrera/<lugar>/<cosa>.glb y cosas.json, que dice cuáles hay.
const CARPETA := "res://assets/carrera/"
## Cuánta saturación llevan los modelos en el juego (1 = la de su textura). Eran 1,1 y 0,82: medido contra las
## imágenes de diseño el 21/12/2026, salían mucho más fuertes (el rosa pastel, fucsia). Ver luz_modelo. Un lugar puede
## llevar la suya (`viveza_modelo` en DEFS: el Mar, más, porque su luz verdosa apaga los colores cálidos) y sus
## valores de la luz de los modelos (`modelo` en DEFS: los uniformes `modelo_*` de lugar.gdshaderinc), medidos contra
## sus diseños con el scratchpad `luz/tres.sh`.
const VIVEZA_MODELO := 0.74
## Cuánto del decorado se pone en un lugar cuando va con modelos de Meshy (1 = todo lo que dice DEFS). El Parque se
## había armado muy cargado con piezas livianas; con modelos, en el celular de Ezequiel daba 20 ms por cuadro y con la
## mitad, 16,8 (medido el 21/12/2026): va al 60 %.
const DENSIDAD_MODELOS := {"parque": 0.6}
const VIVEZA_VARIANTE := 0.88  ## las variantes de color (con el matiz corrido), un poco menos todavía: por esto
## Con modelos, las piezas que no son "el modelo de ese nombre tal cual": copias de un modelo movidas, giradas, de
## otro tamaño o con el matiz corrido. Así un modelo sirve para sus variantes de color (el osito rojo, verde y
## amarillo), sus pilas (los regalos) y sus grupos (las gomitas), sin pedir más modelos.
## nombre -> [[modelo, dónde, giro en grados, escala, matiz en vueltas], ...]
const RECETAS := {
	"dulces": {
		"osito_b": [["osito", Vector3.ZERO, Vector3.ZERO, 1.0, 0.4]],
		"osito_c": [["osito", Vector3.ZERO, Vector3.ZERO, 1.0, 0.2]],
		"caramelo_b": [["caramelo", Vector3.ZERO, Vector3.ZERO, 1.0, 0.72]],
		"dona_b": [["dona", Vector3.ZERO, Vector3.ZERO, 1.0, 0.0]],
		"dona_flota": [["dona", Vector3(0, 0.12, 1.03), Vector3(-90, 0, 0), 1.15, 0.0]],
		"gomitas": [["gomita", Vector3(-0.33, 0, 0.08), Vector3(0, 30, 0), 0.27, 0.0],
			["gomita", Vector3(0.02, 0, -0.2), Vector3(0, 140, 0), 0.3, 0.38],
			["gomita", Vector3(0.36, 0, 0.1), Vector3(0, 250, 0), 0.25, 0.18],
			["gomita", Vector3(0.0, 0, 0.24), Vector3(0, 80, 0), 0.22, 0.8]],
	},
	"nieve": {
		"bastones": [["baston", Vector3(0.3, -0.06, 0.05), Vector3(0, 0, 22), 0.7, 0.0],
			["baston", Vector3(-0.3, -0.06, -0.05), Vector3(0, 180, 22), 0.7, 0.0]],
		"regalos": [["regalo", Vector3(-0.38, 0, 0.05), Vector3(0, 18, 0), 0.52, 0.0],
			["regalo", Vector3(0.36, 0, 0.12), Vector3(0, -28, 0), 0.44, 0.4],
			["regalo", Vector3(-0.02, 0, -0.42), Vector3(0, 50, 0), 0.6, 0.62]],
		"trineo_volador": [["pasa", Vector3(0, 0.34, 0), Vector3.ZERO, 0.8, 0.0]],
	},
	# El Parque (21/12/2026): los regalos, los árboles y las casitas de tres colores salen de un modelo cada uno (rosa
	# como vino, turquesa y lila), y los dos globos aerostáticos, del mismo.
	# El Fondo del mar (21/12/2026). Las variantes de color salen del mismo modelo con el matiz corrido (el coral
	# naranja rosado como vino, lila y rosa; el pez rosa y azul; la medusa rosa y celeste...). Los cardúmenes y el
	# cardumen largo que cruza de costado ("pasa") son copias del pececito, que mira hacia +x.
	"mar": {
		"coral_b": [["coral", Vector3.ZERO, Vector3.ZERO, 1.0, 0.73]],
		"coral_alto": [["coral", Vector3.ZERO, Vector3.ZERO, 1.5, 0.89]],
		"anemona_b": [["anemona", Vector3.ZERO, Vector3.ZERO, 1.0, 0.76]],
		"tubos_b": [["tubos", Vector3.ZERO, Vector3.ZERO, 1.0, 0.3]],
		"abanico_b": [["abanico", Vector3.ZERO, Vector3.ZERO, 1.0, 0.74]],
		"pez_a": [["pez", Vector3.ZERO, Vector3.ZERO, 1.0, 0.0]],
		"pez_b": [["pez", Vector3.ZERO, Vector3.ZERO, 1.0, 0.68]],
		"medusa_b": [["medusa", Vector3.ZERO, Vector3.ZERO, 1.0, 0.667]],
		"cardumen": [["pececito", Vector3(1.05, 0.1, 0.0), Vector3.ZERO, 1.0, 0.0],
			["pececito", Vector3(0.55, -0.22, 0.3), Vector3.ZERO, 0.85, 0.0],
			["pececito", Vector3(0.5, 0.3, -0.32), Vector3.ZERO, 0.9, 0.0],
			["pececito", Vector3(0.0, 0.02, 0.05), Vector3.ZERO, 1.1, 0.0],
			["pececito", Vector3(-0.1, -0.3, -0.38), Vector3.ZERO, 0.8, 0.0],
			["pececito", Vector3(-0.55, 0.25, 0.36), Vector3.ZERO, 0.9, 0.0],
			["pececito", Vector3(-0.65, -0.12, -0.1), Vector3.ZERO, 1.0, 0.0],
			["pececito", Vector3(-1.1, 0.08, 0.2), Vector3.ZERO, 0.85, 0.0]],
		"cardumen_b": [["pececito", Vector3(1.05, -0.05, 0.1), Vector3.ZERO, 0.95, 0.45],
			["pececito", Vector3(0.6, 0.26, -0.28), Vector3.ZERO, 0.85, 0.45],
			["pececito", Vector3(0.45, -0.25, 0.32), Vector3.ZERO, 1.0, 0.45],
			["pececito", Vector3(0.0, 0.1, -0.05), Vector3.ZERO, 1.1, 0.45],
			["pececito", Vector3(-0.2, -0.28, 0.38), Vector3.ZERO, 0.8, 0.45],
			["pececito", Vector3(-0.5, 0.3, -0.34), Vector3.ZERO, 0.9, 0.45],
			["pececito", Vector3(-0.7, -0.08, 0.12), Vector3.ZERO, 1.0, 0.45],
			["pececito", Vector3(-1.1, 0.12, -0.18), Vector3.ZERO, 0.85, 0.45]],
		"pasa": [["pececito", Vector3(-2.0, 0.05, 0.0), Vector3.ZERO, 1.0, 0.0],
			["pececito", Vector3(-1.7, -0.3, 0.14), Vector3.ZERO, 0.85, 0.45],
			["pececito", Vector3(-1.4, 0.26, -0.12), Vector3.ZERO, 0.9, 0.0],
			["pececito", Vector3(-1.1, -0.08, 0.1), Vector3.ZERO, 1.05, 0.2],
			["pececito", Vector3(-0.8, -0.36, -0.14), Vector3.ZERO, 0.85, 0.0],
			["pececito", Vector3(-0.5, 0.2, 0.12), Vector3.ZERO, 0.95, 0.45],
			["pececito", Vector3(-0.2, -0.12, -0.1), Vector3.ZERO, 1.1, 0.0],
			["pececito", Vector3(0.1, 0.3, 0.14), Vector3.ZERO, 0.85, 0.2],
			["pececito", Vector3(0.4, -0.3, 0.0), Vector3.ZERO, 0.95, 0.0],
			["pececito", Vector3(0.7, 0.04, -0.14), Vector3.ZERO, 1.05, 0.45],
			["pececito", Vector3(1.0, 0.32, 0.1), Vector3.ZERO, 0.85, 0.0],
			["pececito", Vector3(1.3, -0.22, -0.08), Vector3.ZERO, 0.95, 0.2],
			["pececito", Vector3(1.6, 0.1, 0.12), Vector3.ZERO, 1.0, 0.0],
			["pececito", Vector3(1.95, -0.1, -0.04), Vector3.ZERO, 0.9, 0.45]],
	},
	"parque": {
		"regalo_0": [["regalo", Vector3.ZERO, Vector3.ZERO, 1.0, 0.0]],
		"regalo_1": [["regalo", Vector3.ZERO, Vector3.ZERO, 1.0, 0.57]],
		"regalo_2": [["regalo", Vector3.ZERO, Vector3.ZERO, 1.0, 0.83]],
		"arbol_0": [["arbol", Vector3.ZERO, Vector3.ZERO, 1.0, 0.0]],
		"arbol_1": [["arbol", Vector3.ZERO, Vector3.ZERO, 1.0, 0.57]],
		"arbol_2": [["arbol", Vector3.ZERO, Vector3.ZERO, 1.0, 0.83]],
		"casita_0": [["casita", Vector3.ZERO, Vector3.ZERO, 1.0, 0.0]],
		"casita_1": [["casita", Vector3.ZERO, Vector3.ZERO, 1.0, 0.57]],
		"casita_2": [["casita", Vector3.ZERO, Vector3.ZERO, 1.0, 0.83]],
		"globo_0": [["globo", Vector3.ZERO, Vector3.ZERO, 1.0, 0.0]],
		"globo_1": [["globo", Vector3.ZERO, Vector3.ZERO, 1.0, 0.0]],
	},
}
## Cómo se mueve cada pieza hecha con modelos (lo que no figura va quieto): "nada" (va y viene de costado y se da
## vuelta en la punta: mira hacia +x), "flota" (sube y baja latiendo: las medusas), "deriva" (va a la deriva por el
## cielo: los globos) y "mece" (se hamaca con la corriente: las algas).
const MODOS := {
	"nieve": {"trineo_volador": "nada"},
	"parque": {"globo_0": "deriva", "globo_1": "deriva"},
	"mar": {"pez_a": "nada", "pez_b": "nada", "cardumen": "nada", "cardumen_b": "nada", "mantarraya": "nada",
		"tortuga": "nada", "ballena": "nada", "medusa": "flota", "medusa_b": "flota",
		"alga": "mece", "anemona": "mece", "anemona_b": "mece", "abanico": "mece", "abanico_b": "mece"},
}

var id := ""
var datos: Dictionary
var _lods := {}  ## malla de un modelo -> sus niveles de detalle (ver _lods_de)
var piso: ArrayMesh          ## un tramo del piso: el camino, el terreno y lo líquido (una superficie cada uno)
var borde: ArrayMesh         ## lo que va con cada tramo y hace sombra: los bordes del camino
var cosas := {}              ## nombre ("<lugar>/<cosa>") -> Mesh con sus materiales puestos
var mats: Array[ShaderMaterial] = []  ## todos los materiales del lugar (el mundo les pasa la curva, la niebla y lo corrido)
var mat_terreno: ShaderMaterial
var mat_liquido: ShaderMaterial      ## null si el lugar no tiene nada líquido
var mat_camino: ShaderMaterial
var mat_color: ShaderMaterial        ## las piezas con el color en los vértices
var mat_mece: ShaderMaterial         ## lo mismo, hamacándose (las algas)
var mat_fx: ShaderMaterial           ## las chispas: estrellas que titilan, esporas y burbujas que suben, resplandores
var mat_haz: ShaderMaterial          ## los haces de luz (reflectores, rayos que bajan en el mar)
var mat_nada: ShaderMaterial         ## lo que nada de un lado al otro (peces, el trineo que cruza el cielo)
var mat_flota: ShaderMaterial        ## lo que flota subiendo y bajando (medusas)
var mat_deriva: ShaderMaterial       ## lo que va a la deriva por el aire sin deformarse (los globos del parque)
var con_modelos := false             ## las cosas son los modelos de Meshy (si no, las piezas armadas a mano)
var _a_mano := {}                    ## nombre de la pieza -> su malla armada a mano
var _fx := {}                        ## nombre -> [[Formas, material]]: sus chispas y sus haces, que también van sobre el modelo
var _pedidos: Array[String] = []     ## los modelos pedidos en otro hilo y todavía sin retirar
var _mats_modelos := {}              ## los materiales de los modelos (una textura, un matiz): se sueltan al sacarlos
var _t := 0.0

static var _grano: NoiseTexture2D
static var _ondas: NoiseTexture2D


## Las dos texturas de ruido que comparten todos los lugares (hay que llamarla en el hilo del juego antes de armar
## lugares en otro hilo).
static func texturas() -> void:
	if _grano == null:
		_grano = _ruido(0.035, false)
		_ondas = _ruido(0.05, true)


func _init(cual: String) -> void:
	id = cual
	datos = DEFS[cual]
	texturas()
	mat_terreno = _mat("res://scripts/carrera/lugar_terreno.gdshader", datos.get("terreno", {}))
	mat_camino = _mat("res://scripts/carrera/lugar_camino.gdshader", datos.get("camino", {}))
	if datos.has("liquido"):
		mat_liquido = _mat("res://scripts/carrera/lugar_liquido.gdshader", datos.liquido)
	mat_color = _mat("res://scripts/carrera/lugar_cosa.gdshader", {})
	mat_mece = _mat("res://scripts/carrera/lugar_cosa.gdshader", {"mece": 1.0})
	mat_fx = _mat("res://scripts/carrera/lugar_fx.gdshader", datos.get("fx", {}))
	mat_haz = _mat("res://scripts/carrera/lugar_haz.gdshader", datos.get("haz", {}))
	mat_nada = _mat("res://scripts/carrera/lugar_nada.gdshader", datos.get("nada", {}))
	var flota: Dictionary = (datos.get("nada", {}) as Dictionary).duplicate()
	flota["flota"] = 1.0
	mat_flota = _mat("res://scripts/carrera/lugar_nada.gdshader", flota)
	var deriva := flota.duplicate()
	deriva["flota"] = 2.0
	mat_deriva = _mat("res://scripts/carrera/lugar_nada.gdshader", deriva)
	for m: ShaderMaterial in [mat_terreno, mat_camino, mat_liquido]:
		if m != null:
			m.set_shader_parameter("grano", _grano)
	mat_terreno.set_shader_parameter("ondas", _ondas)
	if mat_liquido != null:
		mat_liquido.set_shader_parameter("ondas", _ondas)
	mat_camino.set_shader_parameter("carril", CarreraMundo.CARRIL)
	_armar_piso()
	_armar_cosas()


## Un material del lugar, con lo común (la forma del terreno y la luz) y sus valores.
func _mat(shader: String, valores: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load(shader)
	m.set_shader_parameter("lomas", datos.lomas)
	m.set_shader_parameter("baja", float(datos.baja))
	m.set_shader_parameter("luz_sol", datos.luz_sol)
	m.set_shader_parameter("luz_sombra", datos.luz_sombra)
	if datos.has("sombra_piso"):  # (cuánto más honda es la sombra que cae sobre el piso: si no, la del shader)
		m.set_shader_parameter("sombra_piso", datos.sombra_piso)
	if String(Game.args.get("sombras", "")).ends_with("antes"):  # prueba: la sombra sobre el piso como hasta la 0.26.3
		m.set_shader_parameter("sombra_piso", Vector3.ONE)
	var de_modelos: Dictionary = datos.get("modelo", {})  # (la luz de los modelos de Meshy en este lugar)
	for clave: String in de_modelos:
		m.set_shader_parameter(clave, de_modelos[clave])
	for clave: String in valores:
		m.set_shader_parameter(clave, valores[clave])
	for par in String(Game.args.get("luz", "")).split(",", false):  # prueba: --luz=modelo_hueco=0.7,viveza=0.8
		var kv := par.split("=")
		if kv.size() == 2 and kv[0] != "viveza":
			m.set_shader_parameter(kv[0], float(kv[1]))
	mats.append(m)
	return m


## Cuánta saturación lleva un modelo en este lugar (una variante de color, con el matiz corrido, un poco menos: el
## osito verde salía fluorescente).
func viveza_modelo(variante := false) -> float:
	var v := float(datos.get("viveza_modelo", VIVEZA_MODELO))
	for par in String(Game.args.get("luz", "")).split(",", false):
		var kv := par.split("=")
		if kv.size() == 2 and kv[0] == "viveza":
			v = float(kv[1])
	return v * VIVEZA_VARIANTE if variante else v


static func _ruido(frecuencia: float, relieve: bool) -> NoiseTexture2D:
	var n := FastNoiseLite.new()
	n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	n.frequency = frecuencia
	n.fractal_octaves = 4
	n.seed = 11 if relieve else 3
	var t := NoiseTexture2D.new()
	t.width = 256
	t.height = 256
	t.seamless = true
	t.generate_mipmaps = true
	t.as_normal_map = relieve
	t.bump_strength = 5.0
	t.noise = n
	return t


## Lo líquido sube y baja despacio (la orilla avanza y retrocede); si está quieto (hielo), no.
func avanzar(delta: float) -> void:
	if mat_liquido == null or float((datos.liquido as Dictionary).get("olas", 1.0)) <= 0.0:
		return
	_t += delta
	var marea := MAREA * sin(_t * 0.75)
	mat_terreno.set_shader_parameter("marea", marea)
	mat_liquido.set_shader_parameter("marea", marea)


## La altura del terreno en ese punto (x: de costado; s: metros desde la largada). Es la misma cuenta que
## alto_terreno() en lugar.gdshaderinc: si cambia una, cambia la otra (si no, las cosas flotan o se hunden).
func alto(x: float, s: float) -> float:
	var lomas: Vector2 = datos.lomas
	var lado := smoothstep(4.5, 16.0, x) * lomas.x + smoothstep(4.5, 16.0, -x) * lomas.y
	var h := lado * (0.55 + 0.45 * sin(x * 0.23 + s * 0.05)) * (0.9 + 0.7 * sin(s * 0.11 + x * 0.31 + 1.7)) * 0.9
	return h - smoothstep(2.6, 7.5, -x) * float(datos.baja) - 0.05


## El piso: un tramo de TRAMO metros, cortado cada metro para que siga la curva del camino.
func _armar_piso() -> void:
	var largo := int(CarreraMundo.TRAMO)
	var ancho := CarreraMundo.ANCHO
	var camino := Formas.new()
	var terreno := Formas.new()
	var liquido := Formas.new()
	for k in largo:
		var z0 := -float(k + 1)
		var z1 := -float(k)
		camino.plano(-ancho, ancho, z0, z1, 0.0, Color.WHITE)
		for j in TERRENO.size() - 1:
			terreno.plano(TERRENO[j], TERRENO[j + 1], z0, z1, 0.0, Color.WHITE)
			if mat_liquido == null:  # (sin nada líquido, la izquierda es como la derecha)
				terreno.plano(-TERRENO[j], -TERRENO[j + 1], z0, z1, 0.0, Color.WHITE)
		if mat_liquido != null:
			for j in ORILLA.size() - 1:
				terreno.plano(ORILLA[j], ORILLA[j + 1], z0, z1, 0.0, Color.WHITE)
			for j in LIQUIDO.size() - 1:
				liquido.plano(LIQUIDO[j], LIQUIDO[j + 1], z0, z1, 0.0, Color.WHITE)
	piso = ArrayMesh.new()
	camino.en_malla(piso, mat_camino)
	terreno.en_malla(piso, mat_terreno)
	if mat_liquido != null:
		liquido.en_malla(piso, mat_liquido)
	borde = ArrayMesh.new()
	var chispas := Formas.new()
	CarreraPiezas.borde(id, chispas).en_malla(borde, mat_color)
	if chispas.triangulos() > 0 and not ("chispas" in String(Game.args.get("sin", ""))):
		chispas.en_malla(borde, mat_fx)


## Las cosas del lugar. Acá, las piezas provisorias (CarreraPiezas); la playa pone sus modelos.
func _armar_cosas() -> void:
	var piezas := CarreraPiezas.de(id)
	# (pruebas, para medir cuánto cuesta cada cosa en el celular: --sin=haces, sin los haces de luz; --sin=chispas,
	# sin las chispas y los resplandores; --cuenta escribe los triángulos de cada pieza)
	var sin := String(Game.args.get("sin", ""))
	var cuenta := []
	for nombre: String in piezas:
		# una pieza es una Formas (todo con el color en los vértices) o varias partes, cada una con su material:
		# "base", "mece" (se hamaca), "fx" (chispas), "haz" (haces de luz), "nada" y "flota" (lo que nada o flota)
		var partes: Dictionary = piezas[nombre] if piezas[nombre] is Dictionary else {"base": piezas[nombre]}
		var m := ArrayMesh.new()
		for parte: String in partes:
			var f: Formas = partes[parte]
			if f.triangulos() == 0 or (parte == "haz" and "haces" in sin) or (parte == "fx" and "chispas" in sin):
				continue
			cuenta.append("%s.%s %d" % [nombre, parte, f.triangulos()])
			var material := mat_color
			match parte:
				"base":
					material = mat_mece if nombre in CarreraPiezas.SE_MECEN else mat_color
				"mece":
					material = mat_mece
				"fx":
					material = mat_fx
				"haz":
					material = mat_haz
				"nada":
					material = mat_nada
				"flota":
					material = mat_flota
				"deriva":
					material = mat_deriva
			f.en_malla(m, material)
			if parte in ["fx", "haz"]:
				if not _fx.has(nombre):
					_fx[nombre] = []
				(_fx[nombre] as Array).append([f, material])
		cosas[id + "/" + nombre] = m
		_a_mano[nombre] = m
	if Game.args.has("cuenta"):
		print("lugar ", id, ": triángulos por pieza ", cuenta)


# ------------------------------------------------------------------------------------------ los modelos de Meshy
# Se cargan solo para el lugar en el que se va a correr (cada lugar son 15 a 22 texturas de 2048 px: con todos a la
# vez no alcanza la memoria de un celular) y se sacan al pasar a otro: lo decide CarreraMundo.pedir_modelos().
# Mientras no están, el lugar se ve con sus piezas armadas a mano, del mismo tamaño.

## ¿Hay modelos de este lugar en el juego? (La playa maneja los suyos: CarreraPlaya.)
func tiene_modelos() -> bool:
	return id != "playa" and ResourceLoader.exists(CARPETA + id + "/cosas.json") and not ("modelos" in String(Game.args.get("sin", "")))


func _rutas_modelos() -> Array[String]:
	var out: Array[String] = []
	var hay: Dictionary = (load(CARPETA + id + "/cosas.json") as JSON).data
	for cosa: String in hay:
		if ResourceLoader.exists(CARPETA + id + "/" + cosa + ".glb"):
			out.append(CARPETA + id + "/" + cosa + ".glb")
	return out


## Empieza a cargar los modelos en otro hilo.
func pedir_modelos() -> void:
	if con_modelos or not tiene_modelos():
		return
	for ruta in _rutas_modelos():
		if not ResourceLoader.has_cached(ruta) and not (ruta in _pedidos):
			ResourceLoader.load_threaded_request(ruta)
			_pedidos.append(ruta)


func modelos_cargados() -> bool:
	for ruta in _pedidos:
		if ResourceLoader.load_threaded_get_status(ruta) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			return false
	return true


## Pone los modelos en lugar de las piezas armadas a mano (en el hilo del juego, con todo ya cargado: ver
## modelos_cargados). Lo que ya está colocado en el mundo sigue con la malla que tenía; lo que se coloque desde
## ahora sale con el modelo.
func poner_modelos() -> void:
	if con_modelos or not tiene_modelos():
		return
	var t0 := Time.get_ticks_msec()
	var mallas := {}    # modelo -> su malla
	var texturas := {}  # modelo -> su textura de color
	for ruta in _rutas_modelos():
		var escena: PackedScene
		if ruta in _pedidos:
			_pedidos.erase(ruta)
			escena = ResourceLoader.load_threaded_get(ruta)
		else:
			escena = load(ruta)
		if escena == null:
			continue
		var nodo := escena.instantiate()
		var piezas := nodo.find_children("*", "MeshInstance3D", true, false)
		if not piezas.is_empty():
			var malla := (piezas[0] as MeshInstance3D).mesh as ArrayMesh
			var cosa := ruta.get_file().get_basename()
			# (la textura sale del material con el que vino; si la malla seguía en memoria de una vez anterior, del
			# material que se le puso entonces)
			var puesto := malla.surface_get_material(0)
			if puesto is BaseMaterial3D:
				texturas[cosa] = (puesto as BaseMaterial3D).albedo_texture
			elif puesto is ShaderMaterial:
				texturas[cosa] = (puesto as ShaderMaterial).get_shader_parameter("albedo_tex")
			mallas[cosa] = malla
		nodo.free()
	var recetas: Dictionary = RECETAS.get(id, {})
	var puestas := 0
	var modos: Dictionary = MODOS.get(id, {})
	for nombre: String in _a_mano:
		var m: ArrayMesh = null
		var modo := String(modos.get(nombre, ""))
		if recetas.has(nombre):
			m = _armar_receta(recetas[nombre], mallas, texturas, modo)
		elif mallas.has(nombre) and modo != "":  # (el modelo tal cual, pero se mueve: con su propio material)
			m = _armar_receta([[nombre, Vector3.ZERO, Vector3.ZERO, 1.0, 0.0]], mallas, texturas, modo)
		elif mallas.has(nombre):
			m = mallas[nombre]
			m.surface_set_material(0, _mat_modelo(texturas.get(nombre), 0.0))
			while m.get_surface_count() > 1:  # (las chispas de una vez anterior)
				m.surface_remove(m.get_surface_count() - 1)
		if m == null:
			continue
		for par: Array in _fx.get(nombre, []):  # sus chispas y sus haces, encima
			(par[0] as Formas).en_malla(m, par[1])
		cosas[id + "/" + nombre] = m
		puestas += 1
	con_modelos = true
	if OS.is_debug_build():
		print("[tiempos] carrera: ", id, ", modelos puestos en ", Time.get_ticks_msec() - t0, " ms (", mallas.size(),
			" modelos, ", puestas, " piezas de ", _a_mano.size(), ")")


## Vuelve a las piezas armadas a mano y suelta los modelos (sus texturas se liberan cuando ya nada las usa).
func sacar_modelos() -> void:
	for ruta in _pedidos:  # (lo pedido que no se llegó a poner se retira: si no, queda en memoria)
		if ResourceLoader.load_threaded_get_status(ruta) == ResourceLoader.THREAD_LOAD_LOADED:
			ResourceLoader.load_threaded_get(ruta)
	_pedidos.clear()
	if not con_modelos:
		return
	for nombre: String in _a_mano:
		cosas[id + "/" + nombre] = _a_mano[nombre]
	for m: ShaderMaterial in _mats_modelos.values():
		mats.erase(m)
	_mats_modelos.clear()
	con_modelos = false


## Para comparar (prueba --piezas): de cada pieza, su malla armada a mano y la que tiene puesta ahora (el modelo de
## Meshy, si hay y ya se pusieron).
func pares() -> Dictionary:
	var out := {}
	for nombre: String in _a_mano:
		out[nombre] = [_a_mano[nombre], cosas[id + "/" + nombre]]
	return out


## El material de un modelo: su textura, con el matiz corrido si es una variante de color.
func _mat_modelo(textura: Texture2D, matiz: float, modo := "") -> ShaderMaterial:
	var nada := modo in ["nada", "flota", "deriva"]
	var clave := "%d/%.3f/%s" % [textura.get_instance_id() if textura != null else 0, matiz, modo]
	if not _mats_modelos.has(clave):
		var valores := {"con_textura": 1.0, "viveza": viveza_modelo(matiz != 0.0)}
		if nada:
			valores.merge(datos.get("nada", {}))
			valores["flota"] = {"nada": 0.0, "flota": 1.0, "deriva": 2.0}[modo]
		elif modo == "mece":
			valores["mece"] = 1.0
		valores["matiz"] = matiz
		var m := _mat("res://scripts/carrera/lugar_nada.gdshader" if nada else "res://scripts/carrera/lugar_cosa.gdshader", valores)
		m.set_shader_parameter("albedo_tex", textura)
		_mats_modelos[clave] = m
	return _mats_modelos[clave]


## Una pieza hecha con copias de modelos (ver RECETAS): cada copia movida, girada y a su tamaño; las del mismo modelo
## y el mismo matiz van juntas en una superficie.
func _armar_receta(receta: Array, mallas: Dictionary, texturas: Dictionary, modo := "") -> ArrayMesh:
	var grupos := {}  # material -> los datos juntos: [vértices, normales, uv, índices]
	for copia: Array in receta:
		var modelo := String(copia[0])
		if not mallas.has(modelo):
			return null
		var a: Array = (mallas[modelo] as ArrayMesh).surface_get_arrays(0)
		var material := _mat_modelo(texturas.get(modelo), float(copia[4]), modo)
		if not grupos.has(material):
			grupos[material] = [PackedVector3Array(), PackedVector3Array(), PackedVector2Array(), PackedInt32Array()]
		var g: Array = grupos[material]
		var giro := Basis.from_euler((copia[2] as Vector3) * (PI / 180.0))
		var xf := Transform3D(giro * Basis.from_scale(Vector3.ONE * float(copia[3])), copia[1])
		# (los datos juntos se sacan de la lista, se les suma la copia y se vuelven a guardar: sumándoles ahí
		# mismo, con un `as`, se le sumaba a una copia y la pieza quedaba vacía)
		var gv: PackedVector3Array = g[0]
		var gn: PackedVector3Array = g[1]
		var gu: PackedVector2Array = g[2]
		var gi: PackedInt32Array = g[3]
		var gc: PackedColorArray = g[6] if g.size() > 6 else PackedColorArray()
		var desde := gv.size()
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		for k in v.size():
			gv.append(xf * v[k])
			gn.append(giro * n[k])
		gu.append_array(a[Mesh.ARRAY_TEX_UV])
		# (el color de los vértices del modelo: su oclusión horneada; si el modelo no la trae, todo al aire)
		var colores: PackedColorArray = a[Mesh.ARRAY_COLOR] if a[Mesh.ARRAY_COLOR] is PackedColorArray else PackedColorArray()
		if colores.size() != v.size():
			colores.resize(v.size())
			colores.fill(Color.WHITE)
		gc.append_array(colores)
		for k: int in a[Mesh.ARRAY_INDEX]:
			gi.append(desde + k)
		# Los niveles de detalle del modelo (los arma Godot al importarlo) pasan a la pieza: los mismos índices,
		# corridos a donde quedó esta copia. Solo si todas las copias del grupo son del mismo modelo.
		var gl: Dictionary = g[4] if g.size() > 4 else {}
		var de_quien := String(g[5]) if g.size() > 5 else modelo
		if de_quien != modelo:
			gl = {}
			de_quien = "*"
		elif de_quien != "*":
			for par: Array in _lods_de(mallas[modelo]):
				var lista: PackedInt32Array = gl.get(par[0], PackedInt32Array())
				for k: int in par[1]:
					lista.append(desde + k)
				gl[par[0]] = lista
		grupos[material] = [gv, gn, gu, gi, gl, de_quien, gc]
	var m := ArrayMesh.new()
	for material: ShaderMaterial in grupos:
		var g: Array = grupos[material]
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = g[0]
		arrays[Mesh.ARRAY_NORMAL] = g[1]
		arrays[Mesh.ARRAY_TEX_UV] = g[2]
		arrays[Mesh.ARRAY_INDEX] = g[3]
		if g.size() > 6:
			arrays[Mesh.ARRAY_COLOR] = g[6]
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], g[4] if g.size() > 4 else {})
		m.surface_set_material(m.get_surface_count() - 1, material)
	return m


## Los niveles de detalle de un modelo importado: [[largo de arista, índices], ...] (vacío si no tiene).
func _lods_de(malla: ArrayMesh) -> Array:
	var id_malla := malla.get_instance_id()
	if not _lods.has(id_malla):
		var out := []
		var sup: Dictionary = RenderingServer.mesh_get_surface(malla.get_rid(), 0)
		var de32: bool = int(sup.get("vertex_count", 0)) > 65536
		for nivel: Dictionary in sup.get("lods", []):
			var bytes: PackedByteArray = nivel.get("index_data", PackedByteArray())
			var indices := PackedInt32Array()
			if de32:
				indices = bytes.to_int32_array()
			else:
				for k in bytes.size() / 2:
					indices.append(bytes.decode_u16(k * 2))
			if not indices.is_empty():
				out.append([float(nivel.get("edge_length", 0.0)), indices])
		_lods[id_malla] = out
	return _lods[id_malla]


## El decorado a esa altura del recorrido, según `decorado` de DEFS.
func decorar(mundo: CarreraMundo, s: float, rng: RandomNumberGenerator) -> void:
	var menos := 0.5 if "mitad" in String(Game.args.get("sin", "")) else 1.0  # (prueba: --sin=mitad, la mitad del decorado)
	if tiene_modelos():  # (con modelos, algunos lugares llevan menos cosas: ver DENSIDAD_MODELOS)
		menos *= float(DENSIDAD_MODELOS.get(id, 1.0))
	for zona: Dictionary in datos.get("decorado", []):
		if rng.randf() > float(zona.prob) * menos:
			continue
		var x := rng.randf_range(zona.x[0], zona.x[1])
		var sl := s + rng.randf() * float(zona.get("largo", 0.0))
		var total := 0.0
		for c: Array in zona.cosas:
			total += float(c[1])
		var r := rng.randf() * total
		for c: Array in zona.cosas:
			r -= float(c[1])
			if r > 0.0:
				continue
			var nombre := id + "/" + String(c[0])
			if cosas.has(nombre):
				var giro := rng.randf() * 360.0 if c.size() < 5 else rng.randf_range(c[4][0], c[4][1])
				# Con modelos de Meshy, el frente mira hacia quien corre (un poco hacia el camino, con algo de azar):
				# el frente es lo que se ve en la imagen de diseño, y la espalda sale más pobre (21/12/2026: "Que los
				# modelos sean lo MÁS parecido posible a tus diseños"). Girados al azar, la mitad se veía de atrás.
				if c.size() < 5 and tiene_modelos():
					giro = (22.0 if x < 0.0 else -22.0) + rng.randf_range(-28.0, 28.0)
				var y := float(zona.y) if zona.has("y") else alto(x, sl)
				var nodo := mundo.decorar(nombre, Vector3(x, y, -sl), giro, rng.randf_range(c[2], c[3]), Vector2.ZERO)
				# Sin sombra: lo de lejos, de noche (no se ve y se paga igual) y lo que va por el aire (lo que nada por
				# arriba en el mar, los globos, el trineo): su sombra caía como una mancha enorme sobre el camino y
				# tapaba la de Tiny (visto el 21/12/2026 en el mar: un octógono oscuro de tres carriles de ancho).
				# Tampoco lo que queda lejos del camino (más de 8 m a la izquierda, de donde viene el sol, o más de 5 a
				# la derecha): su sombra cae lejos y en el celular cada cosa que hace sombra se dibuja dos veces
				# (21/12/2026: las sombras eran lo que frenaba; ver CarreraTiny.SILUETA).
				if not bool(zona.get("sombra", true)) or float(zona.get("y", 0.0)) > 2.0 or x > 5.0 or x < -8.0:
					nodo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			break
