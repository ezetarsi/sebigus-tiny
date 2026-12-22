extends Control
## Maquillaje: Tiny en 3D para maquillar. Es Meshy 3 con mechones (tools/tiny3d/meshy_busto.py): un busto quieto
## alineado con la vista de frente de la ficha técnica (los ojos en el mismo lugar) y en px de esa vista, como el
## calco de antes (assets/models/tiny/, tiny_calco.gdshader), así que todas las cuentas de acá siguen igual.
##
## Maquillaje guiado: cada producto tiene su zona (labios, párpados, mejillas, delineador, pestañas,
## pelo). Lo que pinta el dedo queda en capas de pintura (en el espacio de la vista de frente de la ficha) con el
## color elegido en ese momento: si después se elige otro color, lo ya pintado no cambia; el nuevo hay que pintarlo.
## Cada trazo cae solo adentro de su zona y el acabado lo pone el shader de Tiny, así siempre queda prolijo. Cuando ya
## falta poco, la zona se termina sola (con el color elegido, por debajo de lo ya pintado). Brillitos y stickers van
## aparte, libres sobre Tiny; los accesorios son dibujos en 3D que se ponen y se sacan. Tiny se gira y se acerca con
## los botones de abajo (mientras se pinta no se mueve), parpadea y habla: la boca sigue la voz.

## Ya se dibujó (los shaders están compilados): la transición del corazón espera esto para abrirse.
signal listo

## La carpeta del modelo de Tiny (assets/models/...): lo elige Game (TINY_MODEL, o --modelo=<3|4> para probar).
var model_dir: String = Game.tiny_dir()
const ROPA := "res://assets/ropa/"
## Parámetros que también van a los mechones (la tiza tiñe el pelo y sus mechones).
const CARD_PARAMS := ["color_tiza", "completo_b"]
const PAINT := Vector2i(552, 692)   ## texturas de pintura: mitad de la vista de frente de la ficha
const CELL := 4                     ## celdas de 4×4 px para medir cuánto de cada zona se pintó
const TURN_SPEED := 120.0           ## grados por segundo mientras el botón de girar está apretado (gira sin tope)
const TURN_TAP := 15.0              ## un toque corto en el botón gira por lo menos esto
const TURN_STEP := 7.5              ## paso de _turn_by (para las pruebas)
const FRONT_MIN := 0.15             ## cuánto tiene que mirar de frente lo que se toca para maquillarlo (0 = de costado)
const ZOOMS := [0.66, 0.56, 0.3]    ## ancho que se ve (m): un poco más lejos, normal y la cara de cerca
const ZOOM_NORMAL := 1
const FACE_ROW := 362.0             ## fila de la ficha que queda en el medio con la cara de cerca
const TOP_BAR := 240.0              ## alto de la barra de arriba (px de diseño)
const FOLDED := MakeupTray.FOLDED_H  ## lo que asoma la bandeja plegada: la vista 3D llega hasta ahí
## Hasta qué fila de la ficha se deja ver el busto. Termina en la 1650 (CUT en tools/tiny3d/meshy_busto.py), pero desde
## la ~1510 se separan las piernas (una pollera proyectada quedaría con un tajo en el medio) y las prendas cortas
## terminan cerca de la 1560 (debajo asoma el short blanco): se muestra hasta antes de todo eso.
const BUSTO_PIE := 1470.0
const PIE_AIRE := 36.0               ## filas de aire debajo de los pies, con Tiny de cuerpo entero
const TAPA_MARGEN := 90.0            ## px debajo del borde de la bandeja donde empieza la tapa (esquinas redondeadas)
const PIXELS_3D := 2500000.0         ## cuántos pixeles pinta como mucho la vista 3D (más que eso, se achica y se estira)
## zona -> [completo_a o completo_b (0, 1), canal (de "completo" y de la imagen de zonas), imagen de zonas
##          (1 = zonas.png, 2 = zonas2.png), parte pintada con la que se termina sola, uniform del color de
##          relleno, frase de Tiny, parte pintada con la que Tiny dice la frase, capa de pintura]
## La tiza puede caer en cualquier lado menos en el delineador, con el que comparte capa (ver _build_paint): la malla
## sabe qué es pelo, y así se tiñe también el pelo que de frente queda tapado. Cuánto falta se cuenta con el pelo que
## se ve de frente (canal B de zonas2.png).
const ZONES := {
	"labios": [0, 0, 1, 0.72, "color_labios", "maq_labial", 0.35, 0],
	"sombra": [0, 1, 1, 0.66, "color_sombra", "maq_sombra", 0.35, 0],
	"rubor": [0, 2, 1, 0.68, "color_rubor", "maq_rubor", 0.3, 0],
	"delineador": [1, 0, 2, 0.62, "color_delineador", "maq_ojos", 0.4, 1],
	"mascara": [1, 1, 2, 0.66, "color_mascara", "maq_ojos", 0.4, 2],
	"tiza": [1, 2, 2, 0.97, "color_tiza", "maq_pelo", 0.08, 1],
}
## Capas de pintura: 0 = labios, párpados y mejillas (zonas que no se tocan), 1 = delineador y tiza, 2 = máscara
## (el delineador y las pestañas se pisan con los párpados y entre sí).
const LAYERS := 3
## size: diámetro del pincel (px de las texturas de pintura, con el zoom normal).
## El labial (Ezequiel, 16/12/2026: "Que sea un poco más fácil el área de colorear (el hitbox) los labios"): los
## labios son 40 celdas en 5 filas y, de cerca, con el pincel de 22 una pasada de lado a lado pintaba como mucho el
## 75 %, y solo si iba justo por el medio (a 12 px de diseño ya caía al 43 a 58 %); hacía falta el 80 %. Con 30 y el
## 72 %, una pasada por el medio alcanza y dos por cualquier parte del labio también (prueba: --autoplay=10).
## iman: lo que perdona un toque que cae afuera de la zona pero pegado a ella (px de las texturas de pintura, con
## el zoom normal): se pinta como si hubiera caído en el borde (ver _hacia_zona). Debajo del dedo no se ve nada, y
## los labios de cerca miden 5 mm de alto en el celular.
## Las otras cuatro zonas de la cara (Ezequiel, 17/12/2026, a mi pregunta de si también las agrandaba: "Sí, pero
## levemente, que sea fácil"): sombra 26 -> 32, delineador 14 -> 18, máscara 18 -> 24 y rubor 40 -> 44, con un imán
## corto en las tres de los ojos, y se terminan solas con un poco menos (ver ZONES: sombra y máscara 0,66, delineador
## 0,62, rubor 0,68; eran 0,75 y 0,7). La vara: imitando las pasadas de la demostración con el dedo corrido 24 px de
## diseño (1,5 mm en el celular) para arriba o para abajo, cada ojo y cada mejilla se completan; antes, el delineador
## a 24 px pintaba el 13 % y la máscara la mitad. El trazo se sigue viendo solo adentro de su zona: el pincel más
## grande no engrosa nada, cubre más rápido. Lo que no cambia: del delineador del ojo derecho se ven 9 celdas (el
## mechón tapa el resto).
const TOOLS := [
	{"id": "labial", "zona": "labios", "size": 30.0, "iman": 11.0,
		"colors": ["ff2d7a", "ff4f6b", "e0193e", "ff7f50", "b5179e", "ff3fd0", "d63af9", "c2185b"]},
	{"id": "sombra", "zona": "sombra", "size": 32.0, "iman": 8.0,
		"colors": ["b06cff", "41c9ff", "ff79d1", "2fe0c0", "ffd23f", "8f7bff", "ff9e5e", "00c2d1"]},
	{"id": "delineador", "zona": "delineador", "size": 18.0, "iman": 10.0,
		"colors": ["241628", "6a32c9", "1f7bff", "00b8a9", "ff2d95", "d4a017", "6b3a2a", "2bb24c"]},
	{"id": "mascara", "zona": "mascara", "size": 24.0, "iman": 10.0,
		"colors": ["140c16", "5a3418", "2f5bff", "8a2be2", "ff3fa4", "00a884", "0097a7", "7a1f3d"]},
	{"id": "rubor", "zona": "rubor", "size": 44.0,
		"colors": ["ff6fa0", "ff8f7a", "ff4f9a", "ffa8c8", "e57bff", "ff6b6b", "f7a072", "d96fbf"]},
	{"id": "brillitos", "size": 12.0,
		"colors": ["ffffff", "ffe14d", "8fe9ff", "ffb3ec", "cfa8ff", "b6ffd6", "ffcf8f", "ff8fd1"]},
	{"id": "stickers", "size": 30.0, "items": ["heart", "star", "flower", "butterfly", "moon", "rainbow"]},
	{"id": "pelo", "zona": "tiza", "size": 56.0,
		"colors": ["ff5fb4", "6fd2ff", "b58cff", "4fe3c1", "ffd24a", "ff7a59", "ff4d6d", "7cff6b"]},
	{"id": "accesorios", "items": AccessoryArt.IDS},
	{"id": "goma", "size": 40.0},
]
## El maquillaje guiado (Ezequiel, 02/12/2026, después de una reunión con Santi: "que se vaya guiando al jugador, que
## del menu de maquillajes, se pueda tocar solamente el que tiene el objetivo [...] el color a usar: libre. Se
## habilita el siguiente maquillaje cuando saltan los brillitos de que se completó la tarea (o superficie pintada).
## Zoom en la cara cuando empieza, pero después libre. En el objetivo de teñir, zoom out automático"): las
## herramientas de TOOLS, en el orden en que se van habilitando. Cada objetivo se cumple cuando su zona se termina
## sola (los brillitos); el pelo, que recién se termina solo con casi todo teñido, cuando llega a GUIA_PARTE. Con
## los seis cumplidos, Tiny festeja y queda todo libre (también los adornos y la goma).
## Sobre Tiny no se marca nada (hubo unos aros que latían en la boca, los ojos o el pelo, en la 0.23.0; Ezequiel, ese
## día: "no marcar con un circulo en la cara o pelo lo que hay que pintar, ya el maquillaje y su logo es bastante (o
## tiene que ser) claro"): lo que guía es el producto de la bandeja, con color y su aro.
## El orden (Ezequiel, 09/12/2026: "que los labios sean el primero y el pelo el segundo, después el resto"): labial,
## pelo, sombra, delineador, máscara y rubor. Arriba, el avance del objetivo que toca (MakeupAvance: "pongamos algún
## % de completado en los objetivos").
const GUIA := [0, 7, 1, 2, 3, 4]
const GUIA_PARTE := {"tiza": 0.45}
## La demostración (makeup_demo.gd; Ezequiel, 16/12/2026): al empezar cada objetivo de la guía, el cursor con el
## producto se frota solo por la zona que toca, hasta que quien juega empieza; y vuelve a mostrarse cuando pasan
## DEMO_ESPERA segundos sin que nadie toque nada ("si pasan 3 segundos sin actividad, que otra vez muestre lo que
## tiene que hacer o donde"). Con algo ya pintado, pasa por lo que falta.
const DEMO_ESPERA := 3.0        ## s sin actividad para que vuelva a mostrarse
const DEMO_AL_EMPEZAR := 1.0    ## s desde que empieza un objetivo hasta la primera demostración (la cámara llega antes)
const DEMO_GIRO := 25.0         ## grados: girada más que esto, antes de mostrarla Tiny vuelve a mirar de frente
const DEMO_ANCHO := 26          ## celdas: lo más largo de una pasada (el pelo se muestra de a un pedazo)
const DEMO_ALTO := 12
const TOOL_COLORS := [UI.PINK, UI.VIOLET, UI.TURQ, UI.LILAC, UI.PINK, UI.YELLOW, UI.TURQ, UI.VIOLET, UI.YELLOW, UI.LILAC]

var data: Dictionary
var rostro: Dictionary
var tiny_root: Node3D
var tiny_mesh: MeshInstance3D
var tiny_mat: ShaderMaterial
var cards_mat: ShaderMaterial          # los mechones (pueden no estar)
var camera: Camera3D
var view: SubViewport
var view_rect: TextureRect
var layers: Array[SubViewport] = []     # capas de pintura (color de cada trazo, por la opacidad)
var layer_erase: Array[Stamps] = []
var layer_fill: Array[Filler] = []      # al terminarse sola una zona, rellena la capa por debajo de lo pintado
var zone_paint := {}                    # zona -> Stamps (trazos del color elegido, solo adentro de la zona)
var zone_mask := {}                     # zona -> [imagen de zonas, canal, base] (dónde puede caer su pintura)
var deco: SubViewport                   # brillitos y stickers
var deco_paint: Stamps
var deco_erase: Stamps
var zone_cells := {}                    # zona -> PackedByteArray (1 = la celda es de la zona)
var zone_total := {}
var painted := {}                       # zona -> PackedByteArray (1 = ya se pintó)
var painted_n := {}
var done := {}                          # zona -> ya se completó
var colors := {}                        # zona -> color elegido
## Para los desafíos ("Copiá el look"): con qué color quedó cada celda de cada zona (0 = sin pintar; k = el color
## k - 1 de la paleta de su producto) y cuántas celdas tiene cada color. Así se sabe en el momento si una zona quedó
## del color pedido, sin recorrer las celdas.
var cell_color := {}                    # zona -> PackedByteArray
var color_n := {}                       # zona -> PackedInt32Array (9: sin pintar y los 8 colores)
var color_idx := 0                      # qué color de la paleta del producto está en la mano (0 a 7)
var stickers_n := {}                    # sticker -> cuántos se pegaron
var glitter_n := PackedInt32Array([0, 0, 0, 0, 0, 0, 0, 0])  # brillitos puestos de cada color
var desafio: MakeupDesafio              ## los desafíos con tiempo (makeup_desafio.gd): apagados desde la guía, quedan para las pruebas
var elegir: MakeupElegir                ## el cartel de entrada: cuál Tiny, ya vestida, se maquilla (makeup_elegir.gd)
var avance: MakeupAvance                ## el avance del objetivo que toca, arriba al medio (makeup_avance.gd)
var demo: MakeupDemo                    ## la demostración: el cursor que se frota solo por la zona que toca (makeup_demo.gd)
var _quieto := 0.0                      # segundos que pasaron sin que nadie toque nada
var paso := -1                          ## qué objetivo de GUIA toca (-1: sin guía, todo libre)
var _pasando := false                   # un objetivo recién cumplido: en un momento pasa al que sigue
var top_bar := TOP_BAR                  ## alto de lo que hay arriba (con un desafío, además el pedido y el tiempo)
var completing: Array[Vector3] = [Vector3.ZERO, Vector3.ZERO]
var _complete_tw := {}                  # zona -> Tween de la animación de terminarse sola
var accessories := {}                   # id -> Sprite3D
var tool := 0
var look := ""                          ## el look puesto ("" = la ropa de siempre)
var _looks_requested: Array[String] = []  ## prendas que se pidieron cargar en otro hilo y todavía no se retiraron
var _look_cache := {}                   ## ruta -> lo cargado (la escena de las prendas, la máscara)
var _malla_base: Mesh                    ## la malla del cuerpo entera (con un conjunto puesto va una recortada)
var _malla_datos: Array = []            ## sus datos (posiciones, UV, colores, índices...), leídos una sola vez
var _cortes := {}                       ## conjunto -> [índices de la malla del cuerpo sin lo que su ropa esconde, sombra de la ropa por vértice (UV2)]
var _cortes_tareas := {}                ## conjunto -> la tarea que los está calculando en otro hilo
## El cuerpo "limado" para debajo de los vestidos (ver _buscar_liso): [índices en la malla del juego, posiciones,
## normales, luz, peso de esa luz], ya ubicado en la malla (se busca una sola vez, en el hilo del primer conjunto que
## lo usa).
var _liso_listo: Array = []
var _prenda_piezas: Array[MeshInstance3D] = []  ## sus mallas (las que quedan detrás de la bandeja no se dibujan)
var _prenda: Node3D                     ## las prendas puestas (hijas de tiny_root: giran y se mueven con Tiny)
var _alza := 0.0                        ## px que la levanta el calzado puesto (para que entre entera en la vista)
var _albedo_base: Texture2D             ## la textura del cuerpo de siempre (debajo de un vestido va otra: la remera, piel)
var _look_wait := ""                    ## el conjunto que se está cargando en otro hilo (se pone cuando termina)
var _looks_prefetched := false
var tool_color := Color.WHITE
var sticker := "heart"
var tray: MakeupTray
var tab_name := "maquillaje"
var _tab_zoom := {}                     # solapa -> zoom que tenía al dejarla
var tool_buttons: Array[IconButton] = []
var swatch_row: HBoxContainer
var cursor: ToolCursor
var sparkles: CPUParticles2D
var _painting := false
var _turn := 0.0
var _turn_target := 0.0
var pie := 0.0                          ## fila de la ficha de la planta de los pies (0 = no están las piernas)
var _spin := 0.0                        # hacia dónde gira con el botón apretado (-1, 0, 1)
var _spin_from := 0.0                   # dónde estaba cuando se apretó
var _spin_t := 0.0                      # cuánto hace que está apretado
var _turn_tw: Tween
var _hit_front := 1.0                   # cuánto mira de frente (en Tiny) lo último que tocó _face_point
var _zoom := ZOOM_NORMAL
var _cam_size: float = ZOOMS[ZOOM_NORMAL]
var _eff_size: float = ZOOMS[ZOOM_NORMAL]  # el ancho que se ve de verdad (el zoom, sin mostrar dónde termina el busto)
var _finger := -1                       # el dedo que está pintando (el primero que toca a Tiny)
var _ropa_fit := 0.0                    # 1 = en la Ropa y de lejos: el zoom se abre hasta que entra toda la prenda
var _tapa: MeshInstance3D               # rectángulo liso delante de lo que tapa la bandeja (para no pintarlo)
var _looks_info: Dictionary = {}        # assets/ropa/looks.json, leído una vez
var _cam_focus := 0.0                   # 0 = la cabeza arriba, 1 = la cara en el medio
var _sway := 1.0                        # vaivén de "está viva" (se apaga mientras se pinta)
var _talk := 0.0
var _last := Vector2.INF
var _last_screen := Vector2.ZERO
var _t := 0.0
var _pop := 1.0
var _hop := 0.0
var _blink_in := 2.5
var _swish := 0.0
var _said := {}                         # frases que Tiny ya dijo (para no repetirlas a cada rato)
var _tickle_in := 0.0
var _glitter := 0


func _ready() -> void:
	set_process(false)
	Game.mark("maquillaje: empieza")
	add_child(BrandBackground.new("cuarto"))
	data = load(model_dir + "tiny_busto.json").data
	rostro = load(model_dir + "rostro.json").data
	Game.mark("  fondo y datos")
	# Tiny entra ya vestida con la primera de las tres que va a ofrecer el cartel (ver más abajo, antes de avisar que
	# la pantalla está lista). Se sortean ya, y las prendas de esa primera se empiezan a cargar en otro hilo mientras
	# se arma el resto de la pantalla: cargadas al final, de un saque, en el celular eran un cuadro de 0,67 s con el
	# corazón quieto (build 0.23.2). (Las capturas de prueba siguen con la ropa de siempre, salvo que pidan otra cosa.)
	var primera := ""
	if not Game.args.has("shot") and not Game.args.has("desafio"):
		primera = String(Game.args.get("tiny", ""))
		if primera == "":
			elegir = MakeupElegir.new()  # (el cartel: se cuelga más abajo, con el resto de la interfaz)
			var sorteadas := elegir.sortear(load(ROPA + "looks.json").data as Dictionary)
			if not sorteadas.is_empty():
				primera = String(sorteadas[0])
		_pedir_look(primera)
	# Se arma en pocos pasos, con un cuadro entre uno y otro (todo junto era un cuadro larguísimo). La transición
	# del corazón lo hace mientras el corazón está quieto, entre latido y latido (ver Game.heart_to): así no se nota.
	# Recién al final, con todo dibujado, avisa que está lista (el corazón se abre) y Tiny saluda.
	_build_paint()
	Game.mark("maquillaje: capas de pintura")
	await get_tree().process_frame
	_build_view()
	set_process(true)
	Game.mark("maquillaje: Tiny")
	_pedir_corte(primera)  # (el cuerpo sin lo que esa ropa esconde: también en otro hilo, ya con la malla armada)
	await get_tree().process_frame
	_build_ui()
	_select_tool(0)
	Game.mark("maquillaje: botones")
	await _build_accessories()
	Game.mark("maquillaje: accesorios")
	# La primera vez que se dibuja cada cosa, el celular arma su programa de dibujo y eso traba un cuadro (queda
	# guardado para las próximas veces): se dibuja todo una vez, invisible, y se espera a que salgan dos cuadros
	# seguidos rápidos, todavía detrás del telón.
	# ("Rápido" es menos de 60 ms o, en un celular lento, hasta el doble del cuadro más corto que salió, sin pasar
	# de 250 ms. Y con tope: lo que haya que armar se arma en los primeros cuadros.)
	var shown := _warm_draws(true, [])
	var fast := 0
	var best := 100000
	var last := Time.get_ticks_msec()
	var limit := last + 4000
	while fast < 2 and last < limit:
		await RenderingServer.frame_post_draw
		var now := Time.get_ticks_msec()
		best = mini(best, now - last)
		fast = fast + 1 if now - last <= maxi(60, mini(best * 2, 250)) else 0
		last = now
	_warm_draws(false, shown)
	Game.mark("maquillaje: primeros cuadros")
	# Tiny no se ve nunca con su ropa blanca de siempre (Ezequiel, 02/12/2026: "Nunca ofrecer el skin base de tiny
	# (ropa blanca)"): entra ya vestida con la primera de las tres que va a ofrecer el cartel. Se la pone acá, todavía
	# detrás del telón, y se dibuja unos cuadros antes de avisar que está lista. Sus prendas y el recorte del cuerpo
	# se pidieron en otro hilo al empezar: si todavía no terminaron se los espera de a un cuadro (el corazón sigue
	# latiendo), con tope.
	if primera != "":
		var tope := Time.get_ticks_msec() + 5000
		while Time.get_ticks_msec() < tope and (_cortes_tareas.has(primera) or _cargando_looks()):
			await get_tree().process_frame
		Game.mark("maquillaje: prendas cargadas")
		_set_look(primera, true)
		for i in 3:
			await RenderingServer.frame_post_draw
		Game.mark("maquillaje: vestida (" + primera + ")")
	_intro()
	if Game.args.has("autoplay"):
		_autoplay.call_deferred(int(Game.args["autoplay"]))
	listo.emit()


## Dibuja una vez, invisible, cada cosa que después se dibuja jugando (un trazo de cada producto, la goma, el relleno
## de una zona, un brillito, un sticker, los accesorios): así el celular arma esos programas de dibujo ahora, detrás
## del telón, y no en el primer trazo. Con on = false deja todo como estaba (shown: los accesorios que se veían).
func _warm_draws(on: bool, shown: Array) -> Array:
	if not on:
		for id in accessories:
			accessories[id].modulate.a = 1.0
			accessories[id].visible = id in shown
		deco_erase.add({"kind": "fill", "color": Color.WHITE})  # borra el brillito y el sticker de prueba
		_flush()
		return []
	var corner := Vector2(3, 3)
	var none := Color(1, 1, 1, 0)
	for zona in zone_paint:
		zone_paint[zona].add({"kind": "soft", "p": corner, "r": 2.0, "color": none})
	for e in layer_erase:
		e.add({"kind": "soft", "p": corner, "r": 2.0, "color": none})
	deco_paint.add({"kind": "star", "p": corner, "r": 1.0, "color": none})
	deco_paint.add({"kind": "sticker", "id": "heart", "p": corner, "r": 1.0})
	# el relleno, sin zona: vuelve a escribir la capa tal como está
	layer_fill[0].fill(layers[0].get_texture().get_image(), zone_mask["labios"][0], Vector4.ZERO, 0.0, Color.WHITE)
	_flush()
	for id in accessories:
		var spr: Sprite3D = accessories[id]
		if spr.visible:
			shown.append(id)
		else:
			spr.modulate.a = 0.0
			spr.visible = true
	return shown


## Tiny aparece con un saltito y saluda.
func _intro() -> void:
	if Game.args.has("shot"):
		_apply_test_args()
		if Game.args.has("vivo"):  # prueba: además se mueve, parpadea y saluda (para grabar un GIF con --frames)
			# el saludo empieza medio segundo después de la primera captura (--wait, contado desde el arranque)
			var delay := maxf(0.3, float(Game.args.get("wait", "2")) + 0.5 - Time.get_ticks_msec() / 1000.0)
			_sway = 1.0
			_blink_in = delay + 2.2
			get_tree().create_timer(delay).timeout.connect(Sfx.say.bind("maq_hola"))
		return
	_pop = 0.9
	var tw := create_tween()
	tw.tween_interval(0.25)
	tw.tween_property(self, "_pop", 1.0, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_callback(func() -> void: Fx.burst(self, Vector2(size.x / 2.0, size.y * 0.32)))
	get_tree().create_timer(0.7).timeout.connect(Sfx.say.bind("maq_hola"))
	# Después del saludo se elige cómo jugar (Libre o un desafío): al elegir se abre la bandeja (ver _on_modo).
	if Game.args.has("desafio"):  # (prueba: derecho a ese desafío con tiempo)
		get_tree().create_timer(1.1).timeout.connect(_on_modo.bind(int(Game.args["desafio"])))
	elif Game.args.has("tiny"):  # (prueba: derecho a la guía con ese conjunto)
		get_tree().create_timer(1.1).timeout.connect(_on_tiny_elegida.bind(String(Game.args["tiny"])))
	else:
		get_tree().create_timer(1.1).timeout.connect(_abrir_elegir.bind(false))  # (las tres ya sorteadas al entrar)


## Para las capturas de prueba: --turn=<grados> --zoom=<0-2> --blink=<0-1> --talk=<0-1>.
func _apply_test_args() -> void:
	_sway = 0.0
	_blink_in = 1e9  # sin parpadeos al azar en las capturas
	if Game.args.has("turn"):
		_turn = float(Game.args["turn"])
		_turn_target = _turn
	if Game.args.has("zoom"):
		_zoom = clampi(int(Game.args["zoom"]), 0, ZOOMS.size() - 1)
		_cam_size = ZOOMS[_zoom]
		_cam_focus = 1.0 if _zoom == ZOOMS.size() - 1 else 0.0
	if Game.args.has("blink"):
		_set_blink(float(Game.args["blink"]))
	if Game.args.has("look"):
		_set_look(Game.args["look"], true)
	if "bandeja" in Game.args.get("sin", ""):  # prueba: --sin=bandeja la deja casi transparente (se ve qué hay detrás)
		tray.modulate.a = 0.3
	# la bandeja, desplegada (o como se pida: --tab=ropa --grupo=ojos --bandeja=plegada)
	tray.apply_test(Game.args.get("tab", ""), Game.args.get("grupo", ""), Game.args.get("bandeja", "") == "plegada")
	# --desafio=<0-3>: empieza ese desafío; --modos: el cartel de Libre o Desafíos
	if Game.args.has("desafio"):
		_on_modo(int(Game.args["desafio"]))
	if Game.args.has("modos"):
		desafio.abrir_modos()
	# --tiny=<conjunto>: la guía con esa Tiny; --guia=<0-5>: en ese objetivo; --elegir: el cartel de las Tiny
	if Game.args.has("tiny"):
		_set_look(String(Game.args["tiny"]), true)
	if Game.args.has("tiny") or Game.args.has("guia"):
		_empezar_guia(int(Game.args.get("guia", "0")))
	if Game.args.has("elegir"):
		_abrir_elegir()
		if look == "" and not elegir.ofrecidas.is_empty():  # (como al entrar de verdad: ya vestida con la primera)
			_set_look(String(elegir.ofrecidas[0]), true)
	# --demo: la demostración del producto que está en la mano, ya (en las capturas no sale sola); --demo=<segundos>:
	# clavada en ese instante de su ciclo
	if Game.args.has("demo"):
		_quieto = DEMO_ESPERA
		if String(Game.args["demo"]) != "":
			demo.fijo = float(Game.args["demo"])


# --- Tiny en 3D ---------------------------------------------------------------

func _build_view() -> void:
	# La vista 3D se dibuja a la resolución real de la pantalla (ver _fit_view).
	view = SubViewport.new()
	view.transparent_bg = true
	view.own_world_3d = true
	view.msaa_3d = Viewport.MSAA_2X
	# pruebas de rendimiento: --escala=0.9 dibuja la vista 3D a menos resolución y --sin=msaa le saca el suavizado
	if Game.args.has("escala"):
		view.scaling_3d_scale = clampf(float(Game.args["escala"]), 0.5, 1.0)
	if "msaa" in Game.args.get("sin", ""):
		view.msaa_3d = Viewport.MSAA_DISABLED
	add_child(view)
	view_rect = TextureRect.new()
	view_rect.texture = view.get_texture()
	view_rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	view_rect.stretch_mode = TextureRect.STRETCH_SCALE
	view_rect.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	view_rect.offset_bottom = -FOLDED + 40.0  # llega hasta la bandeja plegada (y un poco detrás de su borde)
	view_rect.mouse_filter = MOUSE_FILTER_STOP
	view_rect.gui_input.connect(_on_view_input)
	view_rect.resized.connect(_fit_view)
	add_child(view_rect)

	Game.mark("  vista")
	tiny_root = (load(model_dir + "tiny_busto.glb") as PackedScene).instantiate()
	view.add_child(tiny_root)
	Game.mark("  modelo")
	var cards: MeshInstance3D = null
	for m: MeshInstance3D in tiny_root.find_children("*", "MeshInstance3D"):
		if String(m.name).begins_with("mechones"):
			cards = m
		else:
			tiny_mesh = m
	var skin := tiny_mesh.mesh.surface_get_material(0) as BaseMaterial3D  # la textura de Meshy
	tiny_mat = ShaderMaterial.new()
	tiny_mat.shader = load("res://scripts/makeup/tiny_meshy.gdshader")
	var v: Dictionary = data.vistas
	var o: Array = rostro.ojos
	var b: Array = rostro.boca
	var params := {
		"albedo_tex": skin.albedo_texture,
		"zonas": load(model_dir + "zonas.png"), "zonas2": load(model_dir + "zonas2.png"),
		"ojos": load(model_dir + "ojos.png"), "parpados": load(model_dir + "parpados.png"), "boca": load(model_dir + "boca.png"),
		"boca_color": load(model_dir + "boca_color.png"),
		"ojos_rect": Vector4(o[0], o[1], o[2] - o[0], o[3] - o[1]),
		"ojos_centro": Vector4(rostro.centro_ojos[0][0], rostro.centro_ojos[0][1],
			rostro.centro_ojos[1][0], rostro.centro_ojos[1][1]),
		"boca_rect": Vector4(b[0], b[1], b[2] - b[0], b[3] - b[1]),
		"boca_base": float(rostro.get("boca_base", -1.0)),  # (el mapa nuevo de la boca: ver tiny_meshy.gdshader)
		"trazos_a": layers[0].get_texture(), "trazos_b": layers[1].get_texture(), "trazos_c": layers[2].get_texture(),
		"adornos": deco.get_texture(),
		"alto": float(data.alto), "eje": float(v.frente.eje), "ancho": float(v.frente.ancho),
	}
	if rostro.get("ala", false):  # parpados.png trae las pestañas largas de la punta del ojo: se esfuman al cerrarlo
		params["ala_on"] = 1.0
	if ResourceLoader.exists(model_dir + "ojos_color.png"):  # los ojos vistos de frente (Meshy 4: pupila arreglada)
		params["ojos_color"] = load(model_dir + "ojos_color.png")
		params["ojos_color_on"] = 1.0
	for k in params:
		_param(k, params[k])
	# Ajustes del sombreado propios de este modelo (tiny_busto.json, "ajustes": uniforme -> valor). Para probar a
	# mano: --pelo=<detalle>,<relieve>,<desenfoque>.
	var tune: Dictionary = data.get("ajustes", {})
	for k: String in tune:
		_param(k, tune[k])
	var hair_test := String(Game.args.get("pelo", "")).split(",", false)
	for i in mini(hair_test.size(), 3):
		_param(["pelo_detalle", "pelo_relieve", "pelo_lod"][i], float(hair_test[i]))
	tiny_mesh.material_override = tiny_mat
	Game.mark("  material de Tiny")
	if cards != null:
		cards_mat = ShaderMaterial.new()
		cards_mat.shader = load("res://scripts/makeup/tiny_meshy_mechones.gdshader")
		cards_mat.set_shader_parameter("hebras", (cards.mesh.surface_get_material(0) as BaseMaterial3D).albedo_texture)
		for k in ["zonas2", "trazos_b", "alto", "eje", "ancho"]:
			cards_mat.set_shader_parameter(k, params[k])
		cards.material_override = cards_mat
		cards.visible = not ("mechones" in Game.args.get("sin", ""))  # prueba: --sin=mechones
	for t in TOOLS:
		if t.has("zona"):
			colors[t.zona] = Color(t.colors[0])
			_param(ZONES[t.zona][4], colors[t.zona])
	Game.mark("  material de los mechones")
	pie = float(data.get("pie", 0.0))  # (un modelo de cuerpo entero en una sola malla, como Meshy 4, lo trae acá)
	# Las piernas (tools/tiny3d/meshy_piernas.py): la parte de abajo del mismo modelo de Meshy, que el busto corta.
	# Pieza aparte, con el mismo material; con ella Tiny se ve de cuerpo entero en la Ropa.
	if ResourceLoader.exists(model_dir + "tiny_piernas.glb") and not ("piernas" in Game.args.get("sin", "")):
		var legs: Node3D = (load(model_dir + "tiny_piernas.glb") as PackedScene).instantiate()
		tiny_root.add_child(legs)
		for m: MeshInstance3D in legs.find_children("*", "MeshInstance3D"):
			m.material_override = tiny_mat
		pie = float((load(model_dir + "tiny_piernas.json").data as Dictionary).pie)
		Game.mark("  piernas")
	# No hay luces del motor: la luz de Tiny la calculan sus shaders (tiny_brillo.gdshaderinc), con las sombras
	# suaves y los brillos de la ficha. Con las luces comunes (1,0 + 0,3 + ambiente 0,48) lo que mira de frente
	# recibía una vez y media su color y se lavaba: por eso se veía pálida.
	# Para saber qué punto de Tiny se toca: la forma ya viene en el modelo ("toque", una malla liviana que Godot
	# importa como forma de choque y se carga en el otro hilo; armarla acá con la malla entera tardaba).
	if tiny_root.find_children("*", "CollisionShape3D").is_empty():
		var body := StaticBody3D.new()
		var shape := CollisionShape3D.new()
		shape.shape = tiny_mesh.mesh.create_trimesh_shape()
		body.add_child(shape)
		tiny_mesh.add_child(body)

	# Cámara ortográfica, como las vistas de la ficha: el calco se ve igual que el dibujo.
	camera = Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.keep_aspect = Camera3D.KEEP_WIDTH
	camera.size = _cam_size
	camera.far = 20.0
	view.add_child(camera)
	# Lo que tapa la bandeja no hace falta pintarlo. La vista 3D llega hasta la bandeja plegada; desplegada, se
	# calculaba el color de un 20 % de Tiny que no se ve (y en el celular cada cuadro tardaba más). Un rectángulo
	# liso pegado a la cámara, del alto de lo que tapa la bandeja, se dibuja primero (lo opaco va de adelante hacia
	# atrás) y la prueba de profundidad descarta lo de Tiny que queda detrás antes de calcular su color.
	if not ("tapa" in Game.args.get("sin", "")):  # prueba: --sin=tapa
		_tapa = MeshInstance3D.new()
		var quad := QuadMesh.new()
		quad.size = Vector2.ONE
		_tapa.mesh = quad
		var plain := StandardMaterial3D.new()
		plain.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		plain.albedo_color = Color.WHITE
		_tapa.material_override = plain
		camera.add_child(_tapa)
	_fit_view.call_deferred()


## Un parámetro del maquillaje: a Tiny y, si es del pelo, también a sus mechones.
func _param(key: String, value: Variant) -> void:
	tiny_mat.set_shader_parameter(key, value)
	if cards_mat != null and key in CARD_PARAMS:
		cards_mat.set_shader_parameter(key, value)


func _fit_view() -> void:
	if view_rect.size.x < 2.0 or camera == null:
		return
	var screen := Game.px_reales(self)  # px de diseño -> px reales
	view.size = Vector2i((view_rect.size * screen).round())
	# En pantallas de muchísimos pixeles (el celular de Ezequiel: 1220 x 2712) la vista 3D se dibuja un poco más chica y
	# se estira: ahí el tiempo de cada cuadro depende casi todo de cuántos pixeles se pintan. Medido en ese celular,
	# de 1 a 0,9: de 20,4 a 18,2 ms por cuadro con el zoom normal y de 24,8 a 21,6 de cerca, y la nitidez casi no
	# cambia (a 0,8 ya se nota un poco). Hasta PIXELS_3D va entera.
	if not Game.args.has("escala"):
		view.scaling_3d_scale = clampf(sqrt(PIXELS_3D / maxf(float(view.size.x) * float(view.size.y), 1.0)), 0.75, 1.0)
	_apply_camera()


## Encuadre: con el zoom normal o lejos, la cabeza arriba (justo debajo de la barra) y el busto hacia
## abajo; de cerca, la cara en el medio del lugar libre entre la barra y los botones.
func _apply_camera() -> void:
	if view_rect.size.x < 2.0 or camera == null:
		return
	var tray_h := tray.shown_h if tray != null else FOLDED
	var px := float(data.px)
	var head_top := (float(data.alto) + float(data.get("domo", 0))) * px
	var cut := _cut_size(tray_h)
	var want := _cam_size
	if _ropa_fit > 0.001:
		# En la Ropa, de lejos: el zoom se abre hasta el límite, que con las piernas es el cuerpo entero (de la cabeza
		# a los pies arriba de la bandeja), igual en todos los formatos.
		want = lerpf(want, maxf(want, cut), _ropa_fit)
	_eff_size = minf(want, cut)
	var h := view_rect.size.y
	var vh := _eff_size * h / view_rect.size.x  # alto que se ve (m)
	var framed := head_top + 0.025 + vh * top_bar / h - vh / 2.0
	var mid := (top_bar + h + FOLDED - 40.0 - tray_h) / 2.0  # el medio del lugar que deja libre la bandeja
	var face := (float(data.alto) - FACE_ROW) * px + (mid - h / 2.0) * vh / h
	camera.size = _eff_size
	camera.position = Vector3(0, lerpf(framed, face, _cam_focus), 3.0)
	if Game.args.has("shot") and Game.args.has("lupa"):
		# prueba: --lupa=<x>,<y>,<ancho> encuadra ese punto de la vista de frente (px de la ficha) con ese ancho a la
		# vista (px de la ficha): para mirar un detalle mucho más grande de lo que deja el zoom
		var lupa: PackedStringArray = str(Game.args["lupa"]).split(",")
		if lupa.size() == 3:
			var eje := float(data.vistas.frente.eje)
			camera.size = float(lupa[2]) * px
			camera.position = Vector3((float(lupa[0]) - eje) * px, (float(data.alto) - float(lupa[1])) * px, 3.0)
	# La tapa: cubre lo que la bandeja tapa del todo (ver _build_view). Siempre está (así su programa de dibujo se
	# arma al entrar, detrás del telón); sin nada que tapar queda de alto casi cero.
	if _tapa != null:
		# (lo que la bandeja tapa seguro: el menor entre su alto de ahora y el alto al que va. Al plegarla, la tapa
		# se retira en el mismo cuadro del toque y nunca asoma)
		var cover_h := minf(tray_h, tray.target_h) if tray != null else FOLDED
		var covered := maxf(cover_h - FOLDED + 40.0 - TAPA_MARGEN, 0.5) * vh / h  # en metros
		_tapa.scale = Vector3(_eff_size, covered, 1.0)
		_tapa.position = Vector3(0, -vh / 2.0 + covered / 2.0, -0.5)
		# Las prendas que quedan enteras detrás de lo que la bandeja tapa no se dibujan (de cerca, un vestido sin
		# breteles o el calzado): la tapa les descartaba los puntos, pero sus triángulos se procesaban igual y en el
		# celular, de cerca, todos los cuadros pasaban de 16,7 ms (33 ms por cuadro con el vestido "color").
		if _prenda != null:
			var borde := camera.global_position.y - vh / 2.0 + covered + 0.01
			var lupa_on := Game.args.has("shot") and Game.args.has("lupa")
			for mi: MeshInstance3D in _prenda_piezas:
				mi.visible = lupa_on or (mi.global_transform * mi.get_aabb()).end.y > borde


## El ancho más grande que se puede ver: con el que Tiny entra entera, de la cabeza a los pies, arriba de la bandeja
## (más lejos no hay nada que ver). Sin las piernas (solo el busto), el ancho con el que no se llega a ver dónde
## termina el busto.
func _cut_size(tray_h: float) -> float:
	var px := float(data.px)
	if pie > 0.0:
		return (0.025 + (pie + _alza + PIE_AIRE + float(data.get("domo", 0))) * px) * view_rect.size.x \
			/ maxf(size.y - tray_h - top_bar, 1.0)
	return (0.025 + (BUSTO_PIE + float(data.get("domo", 0))) * px) * view_rect.size.x \
		/ maxf(size.y - tray_h + 20.0 - top_bar, 1.0)


## Cuánto más chico se ve todo con el zoom actual (1 = normal): los pinceles se achican al acercar.
func _zoom_scale() -> float:
	return _eff_size / ZOOMS[ZOOM_NORMAL]


func _process(delta: float) -> void:
	_t += delta
	if (_look_wait != "" and not _cortes_tareas.has(_look_wait)
			and ResourceLoader.load_threaded_get_status(ROPA + _look_wait + ".glb") != ResourceLoader.THREAD_LOAD_IN_PROGRESS):
		var ready_look := _look_wait
		_look_wait = ""
		if look == ready_look:
			_wear(ready_look)
	_swish -= delta
	_tickle_in -= delta
	# Mientras se pinta, Tiny se queda quieta (si no, la zona se corre debajo del dedo).
	if not Game.args.has("shot"):
		_sway = move_toward(_sway, 0.0 if _painting else 1.0, delta * 1.5)
	# Girar: mientras el botón esté apretado, sin tope (da toda la vuelta); un toque corto completa un pasito.
	var dir := tray.turn_dir() if tray != null and not _painting else 0.0  # (mientras se pinta no gira)
	if dir != 0.0:
		if _spin == 0.0:
			_spin_from = _turn
			_spin_t = 0.0
			if _turn_tw != null:
				_turn_tw.kill()
		_spin_t += delta
		_turn += dir * TURN_SPEED * minf(1.0, 0.4 + _spin_t * 2.5) * delta  # (arranca suave)
	elif _spin != 0.0:
		_turn_target = _turn
		if absf(_turn - _spin_from) < TURN_TAP:
			_turn_target = _spin_from + _spin * TURN_TAP
			_turn_tw = create_tween()
			_turn_tw.tween_property(self, "_turn", _turn_target, 0.2).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	_spin = dir
	var yaw := _turn + 1.5 * _sway * sin(_t * 0.6)
	if accessories.has("lentes") and accessories["lentes"].visible:
		accessories["lentes"].modulate.a = smoothstep(0.05, 0.3, cos(deg_to_rad(yaw)))
	var rot := Vector3(0, deg_to_rad(yaw), deg_to_rad(0.8 * _sway * sin(_t * 0.45)))
	tiny_root.rotation = rot
	tiny_root.scale = Vector3.ONE * float(data.px) * _pop
	# Gira sobre su propio eje (el del cuello, "eje_giro" px detrás de los ojos), no sobre el plano de los ojos, que
	# es donde está el origen de la malla: con el giro completo, de perfil quedaba corrida hacia un costado (un 18 %
	# del ancho de la pantalla) y parecía dar vueltas alrededor de un poste.
	var pivot := Vector3(0, 0, -float(data.get("eje_giro", 0.0)) * float(data.px) * _pop)
	tiny_root.position = pivot - Basis.from_euler(rot) * pivot + Vector3(0, 0.003 * _sway * sin(_t * 1.4) + _hop, 0)
	_ropa_fit = move_toward(_ropa_fit, 1.0 if tab_name == "ropa" and _zoom == 0 else 0.0, delta * 2.5)
	_apply_camera()
	_demo_tick(delta)
	# La boca sigue el volumen de la voz (abre rápido, cierra un poco más lento).
	var target := clampf((Sfx.voice_level() - 0.03) * 4.0, 0.0, 1.0)
	if Game.args.has("talk"):
		target = float(Game.args["talk"])
	_talk = lerpf(_talk, target, 1.0 - exp(-delta * (30.0 if target > _talk else 14.0)))
	_param("habla", _talk)
	_blink_in -= delta
	if _blink_in <= 0.0:
		_blink()
		_blink_in = randf_range(2.5, 5.0)


func _blink(hold := 0.05, amount := 1.0) -> void:
	var tw := create_tween()
	tw.tween_method(_set_blink, 0.0, amount, 0.08)
	tw.tween_interval(hold)
	tw.tween_method(_set_blink, amount, 0.0, 0.12)


func _set_blink(v: float) -> void:
	_param("parpadeo", v)


## Punto de Tiny (en px de las texturas de pintura) bajo la posición dada de la vista, o null.
func _face_point(pos: Vector2) -> Variant:
	var vp_pos := pos * Vector2(view.size) / view_rect.size
	var from := camera.project_ray_origin(vp_pos)
	var to := from + camera.project_ray_normal(vp_pos) * 10.0
	var hit := camera.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, to))
	if hit.is_empty():
		return null
	var local := tiny_mesh.to_local(hit.position)  # px de la ficha (Y arriba, Z adelante)
	_hit_front = (tiny_mesh.global_transform.basis.inverse() * (hit.normal as Vector3)).normalized().z
	var v: Dictionary = data.vistas
	return Vector2((float(v.frente.eje) + local.x) / float(v.frente.ancho),
		(float(data.alto) - local.y) / float(data.alto)) * Vector2(PAINT)


## Un punto de las texturas de pintura (la vista de frente de la ficha, a la mitad) -> el punto de la superficie de
## Tiny que le toca, en el espacio de su malla (un poco por delante), o null si ahí no hay Tiny.
func _en_tiny(paint: Vector2) -> Variant:
	var z: Variant = _surface_z(paint * 2.0)
	if z == null:
		return null
	return Vector3(paint.x * 2.0 - float(data.vistas.frente.eje), float(data.alto) - paint.y * 2.0, float(z) + 3.0)


## Un punto de Tiny (en el espacio de su malla) -> dónde se ve en la pantalla (px de diseño, de esta pantalla).
func _a_pantalla(local: Vector3) -> Vector2:
	var en := camera.unproject_position(tiny_mesh.to_global(local))
	return view_rect.position + en * view_rect.size / Vector2(view.size)


## Un punto de las texturas de pintura -> dónde se ve en la pantalla (si ahí no hay Tiny, el medio de la vista).
func _en_pantalla(paint: Vector2) -> Vector2:
	var local: Variant = _en_tiny(paint)
	return view_rect.size / 2.0 if local == null else _a_pantalla(local)


## Profundidad (z local, px de la ficha) de la superficie de Tiny que se ve de frente en ese punto de
## la vista de frente, o null.
func _surface_z(front_px: Vector2) -> Variant:
	var v: Dictionary = data.vistas
	var local := Vector3(front_px.x - float(v.frente.eje), float(data.alto) - front_px.y, 2000.0)
	var from := tiny_mesh.to_global(local)
	var to := tiny_mesh.to_global(local - Vector3(0, 0, 4000.0))
	var hit := camera.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, to))
	return null if hit.is_empty() else tiny_mesh.to_local(hit.position).z


# --- Ropa ---------------------------------------------------------------------------

## Pone el look `id` ("" = la ropa de siempre): las prendas y el calzado modelados (assets/ropa/<id>.glb, quietos y en
## el espacio del modelo: van de hijos de tiny_root), la máscara del cuerpo (lo que queda dentro del calzado o debajo
## de la ropa no se dibuja) y, debajo de un vestido, la remera de siempre pasa a piel.
## Las prendas de un conjunto se cargan recién al tocar su tarjeta, en otro hilo (aparecen cuando terminan: ver
## _process), y en memoria queda un conjunto solo: cada uno trae cuatro texturas de 2048 px.
func _set_look(id: String, quiet := false) -> void:
	look = id
	tray.set_look(id)
	_look_wait = ""
	var glb := ROPA + id + ".glb"
	if id != "" and not quiet and ResourceLoader.exists(glb) and (not _look_cache.has(glb) or not _corte_listo(id)):
		_pedir_look(id)
		_pedir_corte(id)
		_look_wait = id
	else:
		_wear(id)
	if quiet:
		return
	Sfx.play("pop")
	Fx.burst(self, Vector2(size.x / 2.0, size.y * 0.42))
	var tw := create_tween()
	tw.tween_property(self, "_hop", 0.012, 0.12).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	tw.tween_property(self, "_hop", 0.0, 0.4).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
	if id != "":
		if not _said.has("look") or randf() < 0.5:
			_said["look"] = true
			Sfx.say("maq_accesorio")  # "¿Cómo me queda?"
		else:
			Sfx.say_one(UI.CHEERS)


## Empieza a cargar en otro hilo lo que hace falta para ponerle un conjunto: la escena de sus prendas y, si va
## debajo de un vestido, la textura del cuerpo con la remera pasada a piel. Lo retira _look_res.
func _pedir_look(id: String) -> void:
	if id == "" or not ResourceLoader.exists(ROPA + id + ".glb"):
		return
	if _looks_info.is_empty():
		_looks_info = (load(ROPA + "looks.json").data as Dictionary).looks
	var rutas: Array[String] = [ROPA + id + ".glb"]
	if bool((_looks_info.get(id, {}) as Dictionary).get("sin_remera", false)):
		rutas.append(ROPA + "cuerpo_piel.png")
	for ruta in rutas:
		if ResourceLoader.exists(ruta) and not _look_cache.has(ruta) and not (ruta in _looks_requested):
			_looks_requested.append(ruta)
			ResourceLoader.load_threaded_request(ruta)


## ¿Sigue cargándose en otro hilo algo de lo pedido para un conjunto?
func _cargando_looks() -> bool:
	for ruta in _looks_requested:
		if ResourceLoader.load_threaded_get_status(ruta) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			return true
	return false


## Le pone a Tiny el conjunto `id` (ya cargado, o lo carga acá mismo) y suelta lo de los demás.
func _wear(id: String) -> void:
	if _prenda != null:
		_prenda.queue_free()
		_prenda = null
		_prenda_piezas.clear()
	_alza = 0.0
	if _albedo_base == null:
		_albedo_base = tiny_mat.get_shader_parameter("albedo_tex")
	_param("albedo_tex", _albedo_base)
	if id == "" or not ResourceLoader.exists(ROPA + id + ".glb"):
		_param("sin_remera", 0.0)
	else:
		if _looks_info.is_empty():
			_looks_info = (load(ROPA + "looks.json").data as Dictionary).looks
		var info: Dictionary = _looks_info.get(id, {})
		_prenda = (_look_res(ROPA + id + ".glb") as PackedScene).instantiate()
		tiny_root.add_child(_prenda)
		_prenda_piezas.assign(_prenda.find_children("*", "MeshInstance3D", true, false))
		for mi: MeshInstance3D in _prenda.find_children("*", "MeshInstance3D", true, false):
			var src := mi.mesh.surface_get_material(0) as BaseMaterial3D
			var mat := ShaderMaterial.new()
			mat.shader = load("res://scripts/makeup/tiny_prenda.gdshader")
			if src != null:
				mat.set_shader_parameter("albedo_tex", src.albedo_texture)
				if src.normal_enabled and src.normal_texture != null and not ("relieve" in Game.args.get("sin", "")):
					mat.set_shader_parameter("relieve_tex", src.normal_texture)
					mat.set_shader_parameter("con_relieve", 1.0)
			mi.material_override = mat
		var sin_remera: bool = info.get("sin_remera", false) and ResourceLoader.exists(ROPA + "cuerpo_piel.png")
		_param("sin_remera", 1.0 if sin_remera else 0.0)
		if sin_remera:
			_param("albedo_tex", _look_res(ROPA + "cuerpo_piel.png"))
		_alza = float(info.get("alza", 0.0))
	# el cuerpo, sin lo que la ropa esconde (lo que queda dentro del calzado o debajo de una prenda que tapa)
	if _tiene_mascara(id):
		if not _cortes.has(id):  # (sin pedir antes: modo captura con --look, o una carga que no esperó)
			_esperar_corte(id)
			if not _cortes.has(id):
				_corte_hecho(id, _corte_completo(ROPA + id + "_mascara.png", _datos_malla(), _liso_de(id), _liso_listo))
		var datos := _datos_malla().duplicate()
		var corte: Array = _cortes[id]
		datos[Mesh.ARRAY_INDEX] = corte[0]
		# UV2.x: la sombra de la ropa sobre el cuerpo (ver tiny_meshy.gdshader)
		var uv2: PackedVector2Array = corte[1]
		if "sombra" in Game.args.get("sin", ""):
			uv2 = uv2.duplicate()
			for i in uv2.size():
				uv2[i] = Vector2(0.0, uv2[i].y)
		datos[Mesh.ARRAY_TEX_UV2] = uv2
		# debajo de un vestido, el cuerpo sin el relieve de la remera (ver _buscar_liso)
		var liso: bool = corte[2] and _liso_listo.size() == 5
		var formato := 0
		if liso:
			var idx: PackedInt32Array = _liso_listo[0]
			var pos: PackedVector3Array = _liso_listo[1]
			var nor: PackedVector3Array = _liso_listo[2]
			var verts: PackedVector3Array = (datos[Mesh.ARRAY_VERTEX] as PackedVector3Array).duplicate()
			var normales: PackedVector3Array = (datos[Mesh.ARRAY_NORMAL] as PackedVector3Array).duplicate()
			for k in idx.size():
				verts[idx[k]] = pos[k]
				normales[idx[k]] = nor[k]
			datos[Mesh.ARRAY_VERTEX] = verts
			datos[Mesh.ARRAY_NORMAL] = normales
			# ...y la luz de esa piel con su peso, dos números por vértice (CUSTOM0 en el shader: ver luz_bajo)
			datos[Mesh.ARRAY_CUSTOM0] = corte[3]
			formato = Mesh.ARRAY_CUSTOM_RG_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
		_param("con_luz_bajo", 1.0 if liso else 0.0)
		var malla := ArrayMesh.new()
		malla.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, datos, [], {}, formato)
		tiny_mesh.mesh = malla
	else:
		_param("con_luz_bajo", 0.0)
		if _malla_base != null and tiny_mesh.mesh != _malla_base:
			tiny_mesh.mesh = _malla_base
	for path: String in _look_cache.keys():
		if not path.begins_with(ROPA + id + ".") and not path.begins_with(ROPA + id + "_") and path != ROPA + "cuerpo_piel.png":
			_look_cache.erase(path)


## ¿El conjunto lleva máscara (qué parte del cuerpo queda escondida debajo de su ropa)? Con --sin=mascara, ninguno.
func _tiene_mascara(id: String) -> bool:
	return id != "" and not ("mascara" in Game.args.get("sin", "")) and ResourceLoader.exists(ROPA + id + "_mascara.png")


## (para las pruebas) Cuántos vértices del cuerpo reciben sombra de la ropa del conjunto.
func _con_sombra(id: String) -> int:
	var cuantos := 0
	if _cortes.has(id):
		for q: Vector2 in (_cortes[id] as Array)[1]:
			if q.x > 0.1:
				cuantos += 1
	return cuantos


func _corte_listo(id: String) -> bool:
	return not _tiene_mascara(id) or _cortes.has(id)


## Los datos de la malla del cuerpo (se leen una sola vez: vuelven de la placa de video).
func _datos_malla() -> Array:
	if _malla_datos.is_empty():
		_malla_base = tiny_mesh.mesh
		_malla_datos = _malla_base.surface_get_arrays(0)
	return _malla_datos


## Pide, en otro hilo, los índices de la malla del cuerpo sin lo que esconde la ropa del conjunto (140 mil triángulos
## contra su máscara: en el hilo del juego sería una trabada). _process espera a que termine para ponérselo.
func _pedir_corte(id: String) -> void:
	if not _tiene_mascara(id) or _cortes.has(id) or _cortes_tareas.has(id):
		return
	var datos := _datos_malla()
	var ruta := ROPA + id + "_mascara.png"
	var liso := _liso_de(id)
	var listo := _liso_listo
	_cortes_tareas[id] = WorkerThreadPool.add_task(func() -> void:
		var corte := _corte_completo(ruta, datos, liso, listo)
		_corte_hecho.call_deferred(id, corte))


## Llega un corte: [índices, UV2, si lleva el cuerpo limado, el cuerpo limado ya ubicado en la malla (si se buscó), la
## luz de la piel donde estaba la remera].
func _corte_hecho(id: String, corte: Array) -> void:
	if _liso_listo.is_empty() and (corte[3] as Array).size() == 5:
		_liso_listo = corte[3]
	_cortes[id] = [corte[0], corte[1], corte[2], corte[4]]
	_esperar_corte(id)


## De dónde sale el cuerpo limado de un conjunto: los que van "sin remera" (debajo de un vestido, la remera de
## siempre pasa a piel) lo llevan; los demás, no (""). Con --sin=liso, ninguno (para comparar).
func _liso_de(id: String) -> String:
	if _looks_info.is_empty():
		_looks_info = (load(ROPA + "looks.json").data as Dictionary).looks
	var ruta := ROPA + "cuerpo_liso.json"
	if (bool((_looks_info.get(id, {}) as Dictionary).get("sin_remera", false)) and ResourceLoader.exists(ruta)
			and not ("liso" in String(Game.args.get("sin", "")))):
		return ruta
	return ""


## Todo lo que un conjunto le cambia a la malla del cuerpo (corre en otro hilo: no toca nada del juego): lo de
## _recortar y, si va sin remera, el cuerpo limado ubicado en la malla (si `listo` viene vacío se busca acá: ver
## _buscar_liso) y la luz de la piel donde estaba la remera: dos números por vértice, la luz ya multiplicada por su
## peso y el peso (así se pueden mezclar bien entre vértice y vértice).
## Devuelve [índices, UV2, si va limado, lo ubicado, esa luz].
static func _corte_completo(mascara: String, datos: Array, liso: String, listo: Array) -> Array:
	var corte := _recortar(load(mascara) as Image, datos)
	if liso == "":
		return [corte[0], corte[1], false, [], PackedFloat32Array()]
	if listo.size() != 5:
		listo = _buscar_liso((load(liso) as JSON).data, datos)
	if listo.size() != 5:
		return [corte[0], corte[1], false, [], PackedFloat32Array()]
	var idx: PackedInt32Array = listo[0]
	var luz: PackedFloat32Array = listo[3]
	var peso: PackedFloat32Array = listo[4]
	var bajo := PackedFloat32Array()
	bajo.resize((datos[Mesh.ARRAY_VERTEX] as PackedVector3Array).size() * 2)  # (todo en cero: sin esa luz)
	for k in idx.size():
		bajo[idx[k] * 2] = luz[k] * peso[k]
		bajo[idx[k] * 2 + 1] = peso[k]
	return [corte[0], corte[1], true, listo, bajo]


## El cuerpo "limado" para debajo de los vestidos (assets/ropa/cuerpo_liso.json, de tools/tiny3d/maq_liso.py; pedido
## de Ezequiel, 09/12/2026: "limá ese relieve y dejalo a la misma altura que el resto del cuerpo"). Tiny trae modelada
## su remera blanca, 1 mm por encima de la piel: con la remera pasada a piel ese escalón se veía en el pecho con la
## forma de la musculosa. El archivo trae, de cada vértice que cambia, su posición de siempre, la nueva (sin el
## relieve), la normal nueva y la luz de esa piel con su peso (cuánto reemplaza a la del mapa de la ficha). Acá se
## ubica cada uno en la malla del juego por su posición (Godot reordena los vértices al importar el .glb, y los guarda
## redondeados: se busca con un margen). Devuelve [índices, posiciones, normales, luz, peso] o, si no los encuentra a
## todos, nada (el cuerpo queda como siempre). Corre en otro hilo.
static func _buscar_liso(liso: Dictionary, datos: Array) -> Array:
	var pos0 := Marshalls.base64_to_raw(String(liso.get("pos0", ""))).to_float32_array()
	var pos := Marshalls.base64_to_raw(String(liso.get("pos", ""))).to_float32_array()
	var nor := Marshalls.base64_to_raw(String(liso.get("nor", ""))).to_float32_array()
	var luz := Marshalls.base64_to_raw(String(liso.get("luz", ""))).to_float32_array()
	var peso := Marshalls.base64_to_raw(String(liso.get("peso", ""))).to_float32_array()
	var n := int(liso.get("cuantos", 0))
	if n == 0 or pos0.size() != n * 3 or pos.size() != n * 3 or nor.size() != n * 3 or luz.size() != n or peso.size() != n:
		return []
	# celdas de medio px: cada vértice del archivo va en la suya y, si cae cerca de un borde, también en las de al lado
	var celdas := {}
	for k in n:
		var c := Vector3(pos0[k * 3], pos0[k * 3 + 1], pos0[k * 3 + 2]) * 2.0
		var r := c.round()
		var xs := [int(r.x)]
		var ys := [int(r.y)]
		var zs := [int(r.z)]
		if absf(c.x - r.x) > 0.3:
			xs.append(int(r.x) + (1 if c.x > r.x else -1))
		if absf(c.y - r.y) > 0.3:
			ys.append(int(r.y) + (1 if c.y > r.y else -1))
		if absf(c.z - r.z) > 0.3:
			zs.append(int(r.z) + (1 if c.z > r.z else -1))
		for x: int in xs:
			for y: int in ys:
				for z: int in zs:
					var clave := Vector3i(x, y, z)
					if celdas.has(clave):
						(celdas[clave] as Array).append(k)
					else:
						celdas[clave] = [k]
	var caja: Array = liso.get("caja", [-1.0e9, 1.0e9])
	var y0 := float(caja[0])
	var y1 := float(caja[1])
	var verts: PackedVector3Array = datos[Mesh.ARRAY_VERTEX]
	var idx := PackedInt32Array()
	var p := PackedVector3Array()
	var nn := PackedVector3Array()
	var l := PackedFloat32Array()
	var w := PackedFloat32Array()
	var vistos := {}
	for i in verts.size():
		var v := verts[i]
		if v.y < y0 or v.y > y1:
			continue
		var clave := Vector3i((v * 2.0).round())
		if not celdas.has(clave):
			continue
		for k: int in celdas[clave]:
			if v.distance_squared_to(Vector3(pos0[k * 3], pos0[k * 3 + 1], pos0[k * 3 + 2])) < 0.0225:  # (a menos de 0,15 px)
				idx.append(i)
				p.append(Vector3(pos[k * 3], pos[k * 3 + 1], pos[k * 3 + 2]))
				nn.append(Vector3(nor[k * 3], nor[k * 3 + 1], nor[k * 3 + 2]))
				l.append(luz[k])
				w.append(peso[k])
				vistos[k] = true
				break
	if OS.is_debug_build():
		print("cuerpo limado: %d vértices del archivo, %d encontrados (%d de la malla)" % [n, vistos.size(), idx.size()])
	if vistos.size() != n:  # (un archivo de otro modelo: mejor el cuerpo de siempre que uno a medio limar)
		return []
	return [idx, p, nn, l, w]


## Cierra la tarea de un corte (si todavía está calculando, espera a que termine).
func _esperar_corte(id: String) -> void:
	if _cortes_tareas.has(id):
		var tarea: int = _cortes_tareas[id]
		_cortes_tareas.erase(id)
		WorkerThreadPool.wait_for_task_completion(tarea)


## Lo que la máscara de un conjunto le cambia a la malla del cuerpo (en el UV del cuerpo). Devuelve dos cosas:
## [0] los índices sin los triángulos que la máscara esconde (canal rojo: negro = escondido). Un triángulo se va solo si
## la máscara es negra en su centro y a mitad de camino hacia cada vértice (uno más chico que un punto de la máscara,
## pegado a lo escondido, se queda), y nunca si alguno de sus vértices es pelo (color de los vértices, R: el pelo que
## cae sobre los hombros tiene el buzo "encima" y la máscara lo agujereaba).
## [1] la sombra que la ropa le hace a cada vértice (canal verde: 1 = sin sombra), como UV2 (x: de 0, nada, a 1, toda).
## Corre en otro hilo: no toca nada del juego.
static func _recortar(mascara: Image, datos: Array) -> Array:
	var indices: PackedInt32Array = datos[Mesh.ARRAY_INDEX]
	var uv: PackedVector2Array = datos[Mesh.ARRAY_TEX_UV]
	var sombra := PackedVector2Array()
	sombra.resize(uv.size())  # (todo en cero: sin sombra)
	if mascara == null:
		return [indices, sombra]
	# (una máscara de antes, de un solo canal: esconde pero no trae sombra)
	var con_sombra := mascara.get_format() != Image.FORMAT_L8
	if con_sombra and mascara.get_format() != Image.FORMAT_RGB8:
		mascara = mascara.duplicate()
		mascara.convert(Image.FORMAT_RGB8)
	var paso := 3 if con_sombra else 1
	var con_color: bool = datos[Mesh.ARRAY_COLOR] != null
	var color: PackedColorArray = datos[Mesh.ARRAY_COLOR] if con_color else PackedColorArray()
	var w := mascara.get_width()
	var h := mascara.get_height()
	var px := mascara.get_data()
	var escala := Vector2(w, h)
	var out := PackedInt32Array()
	out.resize(indices.size())
	var n := 0
	# (la sombra de cada vértice se lee un poco adentro de cada uno de sus triángulos, no justo en su UV: en el atlas
	# de Meshy las islas se tocan sin margen, y un vértice del borde leía la sombra de la isla de al lado: rayitas)
	var suma := PackedFloat32Array()
	var veces := PackedInt32Array()
	suma.resize(uv.size())
	veces.resize(uv.size())
	for i in range(0, indices.size(), 3):
		var a := indices[i]
		var b := indices[i + 1]
		var c := indices[i + 2]
		var fuera := not con_color or (color[a].r < 0.5 and color[b].r < 0.5 and color[c].r < 0.5)
		var centro := (uv[a] + uv[b] + uv[c]) / 3.0
		if con_sombra and fuera:
			for k: int in [a, b, c]:
				var ts := (uv[k] * 0.7 + centro * 0.3) * escala
				suma[k] += 255.0 - float(px[(clampi(int(ts.y), 0, h - 1) * w + clampi(int(ts.x), 0, w - 1)) * paso + 1])
				veces[k] += 1
		if fuera:
			for q: Vector2 in [centro, (centro + uv[a]) * 0.5, (centro + uv[b]) * 0.5, (centro + uv[c]) * 0.5]:
				var t := q * escala
				if px[(clampi(int(t.y), 0, h - 1) * w + clampi(int(t.x), 0, w - 1)) * paso] >= 128:
					fuera = false
					break
		if not fuera:
			out[n] = a
			out[n + 1] = b
			out[n + 2] = c
			n += 3
	out.resize(n)
	if con_sombra:
		for v in uv.size():
			if veces[v] > 0 and suma[v] > 5.0 * veces[v]:
				sombra[v] = Vector2(suma[v] / (255.0 * veces[v]), 0.0)
	return [out, sombra]


## (Antes pedía acá, al abrir la solapa Ropa, todas las prendas: con la ropa modelada son muchos MB. Ahora cada
## conjunto se carga al tocar su tarjeta: ver _set_look.)
func _prefetch_looks() -> void:
	if true:
		return
	_looks_prefetched = true
	for id: String in (load(ROPA + "looks.json").data as Dictionary).get("orden", []):
		for path: String in [ROPA + id + ".glb", ROPA + "cuerpo_piel.png"]:
			if not _look_cache.has(path) and ResourceLoader.exists(path):
				_looks_requested.append(path)
				ResourceLoader.load_threaded_request(path)


## Algo de un look (la escena de sus prendas, su máscara). Lo pedido en otro hilo se retira una sola vez (un segundo
## load_threaded_get del mismo pedido devuelve null: al volver a ponerse un look ya usado, la prenda desaparecía):
## queda guardado acá.
func _look_res(path: String) -> Resource:
	if not _look_cache.has(path):
		var res: Resource = null
		if path in _looks_requested:
			res = ResourceLoader.load_threaded_get(path)  # espera si todavía no terminó
			_looks_requested.erase(path)
		if res == null:
			res = load(path)
		_look_cache[path] = res
	return _look_cache[path]


func _exit_tree() -> void:
	for id: String in _cortes_tareas.keys():  # un corte todavía en marcha: se espera (son décimas de segundo)
		_esperar_corte(id)
	# Lo que se pidió en otro hilo y nadie usó se retira (si no, queda en memoria hasta cerrar el juego). Lo que
	# todavía se está cargando se deja: retirarlo ahora frenaría la salida.
	for path in _looks_requested:
		if ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_LOADED:
			ResourceLoader.load_threaded_get(path)


# --- Giro y zoom --------------------------------------------------------------------

## Un paso de giro (lo usan las pruebas; con los botones se gira manteniéndolos apretados: ver _process).
func _turn_by(dir: float) -> void:
	_turn_target += dir * TURN_STEP
	if _turn_tw != null:
		_turn_tw.kill()
	_turn_tw = create_tween()
	_turn_tw.tween_property(self, "_turn", _turn_target, 0.4).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


## El botón de la lupa: en el maquillaje va y viene entre el busto y la cara de cerca; con los vestidos, entre el
## cuerpo entero y el busto.
func _zoom_toggle() -> void:
	if tab_name == "ropa":
		_zoom_to(ZOOM_NORMAL if _zoom == 0 else 0)
	else:
		_zoom_to(ZOOMS.size() - 1 if _zoom != ZOOMS.size() - 1 else ZOOM_NORMAL)


func _zoom_by(step: int) -> void:
	if step == 0:
		_zoom_toggle()
		return
	# En celulares altos, con la bandeja baja, el zoom de lejos se ve igual que el normal (el encuadre no deja ver
	# dónde termina el busto: ver _cut_size). Se saltean los pasos que no cambian nada: cada toque hace algo o avisa
	# con el saltito que no se puede más.
	var cut := _cut_size(tray.shown_h)
	var to := _zoom + step
	while to >= 0 and to < ZOOMS.size() and absf(minf(ZOOMS[to], cut) - minf(ZOOMS[_zoom], cut)) < 0.01:
		to += step
	if to < 0 or to >= ZOOMS.size():
		_nudge()
		return
	_zoom_to(to)


func _zoom_to(to: int) -> void:
	if to == _zoom:
		return
	_zoom = to
	if tray != null:  # (la lupa muestra lo que va a hacer el próximo toque)
		tray.set_zoom_in(_zoom == 0 if tab_name == "ropa" else _zoom != ZOOMS.size() - 1)
	Sfx.play("tap")
	var tw := create_tween().set_parallel().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.tween_property(self, "_cam_size", ZOOMS[to], 0.5)
	tw.tween_property(self, "_cam_focus", 1.0 if to == ZOOMS.size() - 1 else 0.0, 0.5)


## Ya no se puede más: un saltito para que se note.
func _nudge() -> void:
	Sfx.play("boing")
	var tw := create_tween()
	tw.tween_property(self, "_hop", 0.008, 0.08)
	tw.tween_property(self, "_hop", 0.0, 0.25).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)


# --- Accesorios -------------------------------------------------------------------

func _build_accessories() -> void:
	# La profundidad de cada uno sale de la superficie de Tiny en ese punto (así no "flota" al girar):
	# se espera a que la física tenga la forma de Tiny.
	await get_tree().physics_frame
	await get_tree().physics_frame
	var v: Dictionary = data.vistas
	for id in AccessoryArt.IDS:
		var place: Array = AccessoryArt.PLACE[id]
		var tex := Vector2i(512, int(512 * AccessoryArt.ASPECT[id]))
		var vp := SubViewport.new()
		vp.size = tex
		vp.transparent_bg = true
		vp.disable_3d = true
		vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		var art := ArtNode.new()
		art.id = id
		art.area = Rect2(Vector2(10, 10), Vector2(tex) - Vector2(20, 20))
		vp.add_child(art)
		add_child(vp)
		var spr := Sprite3D.new()
		spr.texture = vp.get_texture()
		spr.pixel_size = float(place[1]) / tex.x  # Tiny está en px de la ficha (la escala va en el nodo)
		var anchor: Vector2 = place[3]
		var z: Variant = _surface_z(anchor)
		spr.position = Vector3(place[0].x - float(v.frente.eje), float(data.alto) - place[0].y,
			(float(z) if z != null else 0.0) + float(place[2]))
		# Tiny da toda la vuelta. Los de la cabeza (corona, vincha, orejas) van sobre el eje y miran siempre a la
		# cámara, encima de todo: se ven igual desde cualquier lado. El moño y la hebilla van pegados al pelo y también
		# miran a la cámara, pero la cabeza los tapa cuando quedan del otro lado. Los lentes quedan fijos en la cara:
		# se van cuando la cara se da vuelta (ver _process).
		if id in AccessoryArt.HEAD:
			spr.position.z = 0.0
			spr.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
			spr.no_depth_test = true
		elif id != "lentes":
			spr.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
		spr.render_priority = 2
		spr.visible = false
		tiny_root.add_child(spr)
		accessories[id] = spr
	if Game.args.has("accesorio"):  # pruebas: --accesorio=vincha,lentes
		for id in Game.args["accesorio"].split(","):
			_toggle_accessory(id)


func _toggle_accessory(id: String) -> void:
	if not accessories.has(id):
		return
	var spr: Sprite3D = accessories[id]
	var on := not spr.visible
	if on and id in AccessoryArt.HEAD:  # una sola cosa en la cabeza
		for other in AccessoryArt.HEAD:
			accessories[other].visible = false
	spr.visible = on
	if on:
		Sfx.play("pop")
		spr.scale = Vector3.ONE * 0.3
		spr.create_tween().tween_property(spr, "scale", Vector3.ONE, 0.35) \
			.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		if not _said.has("accesorio") or randf() < 0.5:
			_said["accesorio"] = true
			Sfx.say("maq_accesorio")
		else:
			Sfx.say_one(UI.CHEERS)
	else:
		Sfx.play("tap")
	_refresh_swatches()


# --- Pintura --------------------------------------------------------------------

func _build_paint() -> void:
	var masks := {1: load(model_dir + "zonas.png"), 2: load(model_dir + "zonas2.png")}
	for i in LAYERS:
		layers.append(_paint_viewport())
		var fill := Filler.new()  # lo primero de la capa: los trazos nuevos se dibujan encima
		fill.material = ShaderMaterial.new()
		fill.material.shader = load("res://scripts/makeup/rellenar.gdshader")
		layers[i].add_child(fill)
		layer_fill.append(fill)
	for zona in ZONES:
		var z: Array = ZONES[zona]
		var canal := Vector4.ZERO
		canal[z[1]] = 1.0
		var base := 0.0
		if zona == "tiza":  # en cualquier lado menos en el delineador (canal R de zonas2.png)
			canal = Vector4(-6.0, 0.0, 0.0, 0.0)
			base = 1.0
		var paint := Stamps.new()
		paint.material = ShaderMaterial.new()
		paint.material.shader = load("res://scripts/makeup/trazo.gdshader")
		paint.material.set_shader_parameter("zona", masks[z[2]])
		paint.material.set_shader_parameter("canal", canal)
		paint.material.set_shader_parameter("base", base)
		# (la tiza, además, a un texel del delineador: ver trazo.gdshader; prueba: --sin=margen)
		paint.material.set_shader_parameter("margen", 1.0 if zona == "tiza" and not ("margen" in Game.args.get("sin", "")) else 0.0)
		layers[z[7]].add_child(paint)
		zone_paint[zona] = paint
		zone_mask[zona] = [masks[z[2]], canal, base]
	Game.mark("  capas y pinceles")
	for vp in layers:
		var erase := Stamps.new()
		erase.material = ShaderMaterial.new()
		erase.material.shader = load("res://scripts/makeup/eraser.gdshader")
		vp.add_child(erase)
		layer_erase.append(erase)
	deco = _paint_viewport()
	deco_paint = Stamps.new()
	deco.add_child(deco_paint)
	deco_erase = Stamps.new()
	deco_erase.material = ShaderMaterial.new()
	deco_erase.material.shader = load("res://scripts/makeup/eraser.gdshader")
	deco.add_child(deco_erase)
	Game.mark("  gomas y adornos")
	_load_zones()


func _paint_viewport() -> SubViewport:
	var vp := SubViewport.new()
	vp.size = PAINT
	vp.transparent_bg = true
	vp.disable_3d = true
	vp.render_target_clear_mode = SubViewport.CLEAR_MODE_ONCE
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	add_child(vp)
	return vp


## Dibuja lo pendiente. Se redibujan TODOS los pinceles (los que no tienen nada nuevo quedan vacíos):
## si no, al actualizar la textura se volverían a pintar las pinceladas anteriores.
func _flush() -> void:
	for s in zone_paint.values() + layer_fill + layer_erase + [deco_paint, deco_erase]:
		s.queue_redraw()
	for vp in layers + [deco]:
		vp.render_target_clear_mode = SubViewport.CLEAR_MODE_NEVER
		vp.render_target_update_mode = SubViewport.UPDATE_ONCE


## Qué celdas son de cada zona (para saber cuánto se pintó). Vienen calculadas (celdas.json, lo arma
## tools/build_assets.py): leer acá las imágenes de zonas punto por punto tardaba.
func _load_zones() -> void:
	var cells: Dictionary = load(model_dir + "celdas.json").data
	var n := PAINT.x / CELL * (PAINT.y / CELL)
	for zona in ZONES:
		var c: Dictionary = cells.zonas[zona]
		zone_cells[zona] = Marshalls.base64_to_raw(c.celdas)
		assert(zone_cells[zona].size() == n, "celdas.json no coincide con el tamaño de las texturas de pintura")
		zone_total[zona] = maxi(int(c.total), 1)
		var empty := PackedByteArray()
		empty.resize(n)
		painted[zona] = empty
		painted_n[zona] = 0
		done[zona] = false
		_sin_colores(zona)


## Deja una zona sin ningún color anotado (ver cell_color).
func _sin_colores(zona: String) -> void:
	var vacio := PackedByteArray()
	vacio.resize(PAINT.x / CELL * (PAINT.y / CELL))
	cell_color[zona] = vacio
	var cuenta := PackedInt32Array()
	cuenta.resize(9)
	color_n[zona] = cuenta


## Qué parte de una zona está pintada con el color `idx` de la paleta de su producto (0 a 1).
func parte_con_color(zona: String, idx: int) -> float:
	return float((color_n[zona] as PackedInt32Array)[idx + 1]) / zone_total[zona]


func _on_view_input(event: InputEvent) -> void:
	if event is InputEventMouse and event.device == InputEvent.DEVICE_ID_EMULATION:
		return  # el mismo toque ya llega como InputEventScreenTouch / ScreenDrag
	if event is InputEventScreenTouch:
		# pinta el primer dedo que toca a Tiny (no siempre es el 0: con el pulgar apoyado en la bandeja es el 1)
		if event.pressed:
			if _finger == -1:
				_finger = event.index
				_drag_start(event.position)
		elif event.index == _finger:
			_finger = -1
			_drag_end(event.position, event.canceled)  # (un toque que cancela el sistema no pega nada)
	elif event is InputEventMouseButton:
		if event.button_index != MOUSE_BUTTON_LEFT:
			return
		if event.pressed:
			_drag_start(event.position)
		else:
			_drag_end(event.position)
	elif event is InputEventScreenDrag:
		if event.index == _finger and _painting:
			_drag_to(event.position)
	elif event is InputEventMouseMotion:
		if _painting:
			_drag_to(event.position)


func _drag_start(pos: Vector2) -> void:
	if tab_name == "ropa":  # en la Ropa no se pinta: tocar a Tiny le hace cosquillas
		if _face_point(pos) != null:
			_tickle()
		return
	_painting = true
	_actividad()
	_last = Vector2.INF
	var t: Dictionary = TOOLS[tool]
	match t.id:
		"stickers":  # el sticker sigue al dedo y se pega al soltar
			cursor.show_sticker(sticker, _paint_to_screen(t.size * _zoom_scale()))
			cursor.place(pos)
			return
		"accesorios":  # se ponen desde la bandeja; tocarla le hace cosquillas
			if _face_point(pos) != null:
				_tickle()
			return
	_drag_to(pos)


func _drag_to(pos: Vector2) -> void:
	var t: Dictionary = TOOLS[tool]
	if t.id == "accesorios":
		return
	if t.id != "stickers":
		cursor.show_tool(t.id, _color_cursor())
	cursor.place(pos)
	if t.id == "stickers":
		cursor.visible = not _behind_tray(pos)  # (sobre la bandeja no se pega: que no parezca que sí)
		return
	var p: Variant = null if _behind_tray(pos) else _face_point(pos)
	# El maquillaje se pinta en la vista de frente: con Tiny girada, lo que se toca de costado o de atrás no se
	# maquilla (tocando la nuca se pintaban los labios, que de frente quedan en la misma recta). La tiza sí: tiñe
	# todo el pelo de esa recta, también el de atrás.
	if p != null and _hit_front < FRONT_MIN and t.id != "pelo":
		p = null
	if p == null:
		_last = Vector2.INF
		sparkles.emitting = false
		return
	_stroke(p, pos)


## ¿La posición cae sobre la bandeja? Tiny sigue detrás de ella: ahí no se pinta ni se pega nada (un sticker soltado
## sobre la bandeja quedaba pegado donde no se ve).
func _behind_tray(pos: Vector2) -> bool:
	return pos.y > size.y - tray.shown_h


func _drag_end(pos: Vector2, canceled := false) -> void:
	if _painting and TOOLS[tool].id == "stickers" and not canceled and not _behind_tray(pos):
		var p: Variant = _face_point(pos)
		if p != null and _in_paint(p) and _hit_front >= FRONT_MIN:
			deco_paint.add({"kind": "sticker", "id": sticker, "p": p, "r": TOOLS[tool].size * _zoom_scale()})
			stickers_n[sticker] = int(stickers_n.get(sticker, 0)) + 1
			_flush()
			Sfx.play("pop")
			Fx.burst(self, pos)
			if not _said.has("stickers"):
				_said["stickers"] = true
				Sfx.say_soon("maq_stickers")
	_painting = false
	_last = Vector2.INF
	cursor.visible = false
	sparkles.emitting = false


## ¿El punto cae adentro de las texturas de pintura? El modelo sigue más abajo que la vista de frente de la ficha
## (en celulares altos se ve, con el zoom de lejos): ahí no hay dónde pintar.
func _in_paint(p: Vector2) -> bool:
	return Rect2(Vector2.ZERO, Vector2(PAINT)).has_point(p)


## Px de las texturas de pintura -> px de diseño en la pantalla (con el zoom actual).
func _paint_to_screen(paint_px: float) -> float:
	return paint_px * 2.0 * float(data.px) * view_rect.size.x / _eff_size


func _stroke(p: Vector2, screen_pos: Vector2) -> void:
	var t: Dictionary = TOOLS[tool]
	var k := _zoom_scale()
	_last_screen = screen_pos
	_actividad()
	cursor.show_tool(t.id, _color_cursor())
	sparkles.position = screen_pos
	sparkles.emitting = true
	var size: float = t.size * k
	var step := 12.0 * k if t.id == "brillitos" else maxf(2.0, size * 0.25)
	var pts: Array[Vector2] = [p]
	if _last != Vector2.INF:  # trazo continuo aunque el dedo vaya rápido
		pts.clear()
		var n := int(_last.distance_to(p) / step)
		for i in range(1, n + 1):
			pts.append(_last.lerp(p, float(i) / n))
		if pts.is_empty():
			return
	_last = p
	match t.id:
		"brillitos":
			for q in pts:
				if _in_paint(q):
					deco_paint.add({"kind": "star", "p": q, "r": size, "color": tool_color})
					_glitter += 1
					glitter_n[color_idx] += 1
			if _glitter > 30 and not _said.has("brillitos"):
				_said["brillitos"] = true
				Sfx.say_soon("maq_brillitos")
		"goma":
			for q in pts:
				for e in layer_erase:
					e.add({"kind": "soft", "p": q, "r": size, "color": Color.WHITE})
				deco_erase.add({"kind": "soft", "p": q, "r": size, "color": Color.WHITE})
				_unpaint(q, size)
		_:  # productos con zona: cada trazo con el color elegido ahora, solo adentro de su zona
			var iman := float(t.get("iman", 0.0)) * k
			for q in pts:
				if iman > 0.0:
					q = _hacia_zona(t.zona, q, iman)
				zone_paint[t.zona].add({"kind": "soft", "p": q, "r": size, "color": Color(tool_color, 0.9)})
				_mark(t.zona, q, size)
			if t.zona == "delineador":
				_param("color_delineador", tool_color)  # la línea del ojo cerrado toma el último que se pintó
	_flush()
	if _swish <= 0.0:
		Sfx.play("pincel")
		_swish = 0.14


## El imán de una zona chica: un punto que cae afuera de la zona pero cerca se corre hacia su celda más cercana,
## hasta `hasta` px (de las texturas de pintura). Adentro de la zona no cambia nada.
func _hacia_zona(zona: String, q: Vector2, hasta: float) -> Vector2:
	var w := PAINT.x / CELL
	var h := PAINT.y / CELL
	var cells: PackedByteArray = zone_cells[zona]
	var c := Vector2i(int(q.x / CELL), int(q.y / CELL))
	if c.x >= 0 and c.x < w and c.y >= 0 and c.y < h and cells[c.y * w + c.x] == 1:
		return q
	var alcance := int(ceil(hasta / CELL)) + 2
	var cerca := Vector2.INF
	var d_cerca := INF
	for y in range(maxi(0, c.y - alcance), mini(h, c.y + alcance + 1)):
		for x in range(maxi(0, c.x - alcance), mini(w, c.x + alcance + 1)):
			if cells[y * w + x] == 1:
				var centro := Vector2(x + 0.5, y + 0.5) * CELL
				var d := centro.distance_squared_to(q)
				if d < d_cerca:
					d_cerca = d
					cerca = centro
	return q if cerca == Vector2.INF else q.move_toward(cerca, hasta)


func _mark(zona: String, q: Vector2, size: float) -> void:
	var w := PAINT.x / CELL
	var h := PAINT.y / CELL
	var cells: PackedByteArray = zone_cells[zona]
	var pt: PackedByteArray = painted[zona]
	var cc: PackedByteArray = cell_color[zona]
	var cn: PackedInt32Array = color_n[zona]
	var k := color_idx + 1
	var rr := size * 0.42 / CELL
	var c := q / CELL  # (cada celda cuenta por su centro)
	for y in range(maxi(0, int(c.y - rr)), mini(h, int(c.y + rr) + 1)):
		for x in range(maxi(0, int(c.x - rr)), mini(w, int(c.x + rr) + 1)):
			var i := y * w + x
			if cells[i] == 1 and Vector2(x + 0.5 - c.x, y + 0.5 - c.y).length() <= rr:
				if pt[i] == 0:
					pt[i] = 1
					painted_n[zona] += 1
				if cc[i] != k:  # (lo que se pinta encima con otro color pasa a ser de ese color)
					cn[cc[i]] -= 1
					cc[i] = k
					cn[k] += 1
	painted[zona] = pt
	cell_color[zona] = cc
	color_n[zona] = cn
	var part: float = float(painted_n[zona]) / zone_total[zona]
	if zona == "delineador":
		_param("delineado", minf(1.0, part / 0.5))
	if not _said.has(zona) and part >= ZONES[zona][6]:
		_said[zona] = true
		Sfx.say_soon(ZONES[zona][5])
	if not done[zona] and part >= ZONES[zona][3]:
		_complete(zona)
	elif GUIA_PARTE.has(zona) and part >= float(GUIA_PARTE[zona]) and paso >= 0 and not _pasando \
			and paso < GUIA.size() and String(TOOLS[GUIA[paso]].get("zona", "")) == zona:
		# (el pelo: el objetivo se cumple con una buena parte teñida; con brillitos, como las demás)
		Sfx.play("brillo")
		Fx.burst(self, _last_screen)
		_objetivo_cumplido(zona)
	_avance_al_dia()


func _unpaint(q: Vector2, size: float) -> void:
	var w := PAINT.x / CELL
	var h := PAINT.y / CELL
	var rr := size * 0.42 / CELL
	var c := q / CELL
	for zona in ZONES:
		var pt: PackedByteArray = painted[zona]
		var cc: PackedByteArray = cell_color[zona]
		var cn: PackedInt32Array = color_n[zona]
		for y in range(maxi(0, int(c.y - rr)), mini(h, int(c.y + rr) + 1)):
			for x in range(maxi(0, int(c.x - rr)), mini(w, int(c.x + rr) + 1)):
				var i := y * w + x
				if pt[i] == 1 and Vector2(x + 0.5 - c.x, y + 0.5 - c.y).length() <= rr:
					pt[i] = 0
					painted_n[zona] -= 1
					cn[cc[i]] -= 1
					cc[i] = 0
		painted[zona] = pt
		cell_color[zona] = cc
		color_n[zona] = cn
		if done[zona] and float(painted_n[zona]) / zone_total[zona] < ZONES[zona][3] * 0.6:
			done[zona] = false
			if _complete_tw.has(zona) and _complete_tw[zona].is_valid():  # se estaba terminando sola: se corta
				_complete_tw[zona].kill()
				_set_completing(0.0, ZONES[zona][0], ZONES[zona][1])
	if float(painted_n["delineador"]) / zone_total["delineador"] < 0.5:
		_param("delineado", float(painted_n["delineador"]) / zone_total["delineador"] / 0.5)
	_avance_al_dia()


## Ya falta poco: lo que queda de la zona se pinta solo, prolijo, con brillito.
func _complete(zona: String) -> void:
	done[zona] = true
	_objetivo_cumplido(zona)
	var z: Array = ZONES[zona]
	Sfx.play("brillo")
	Fx.burst(self, _last_screen)
	if not _said.has(zona):
		_said[zona] = true
		Sfx.say_soon(z[5])
	elif randf() < 0.5:
		Sfx.say_soon(UI.CHEERS.pick_random())
	# Lo que falta se termina con el color elegido ahora, por debajo de lo ya pintado (otros colores quedan).
	var col := tool_color
	_param(z[4], col)
	var tw := create_tween()
	tw.tween_method(_set_completing.bind(z[0], z[1]), 0.0, 1.0, 0.6)
	_complete_tw[zona] = tw
	tw.tween_callback(_fill_under.bind(zona, col, color_idx))
	tw.tween_interval(0.15)
	tw.tween_callback(func() -> void: _set_completing(0.0, z[0], z[1]))
	if zona == "delineador":
		_param("delineado", 1.0)
	# A veces Tiny pide otra cosa.
	if randf() < 0.35:
		get_tree().create_timer(2.5).timeout.connect(func() -> void:
			if not Sfx.speaking() and not _painting:
				Sfx.say("maq_otro"))


## Lo que falta de una zona se pinta por debajo de lo ya pintado. La capa se escribe de nuevo a partir de una foto
## de cómo está ahora (ver rellenar.gdshader); si justo se está rellenando otra zona de la misma capa, espera.
func _fill_under(zona: String, color: Color, idx := 0) -> void:
	var i: int = ZONES[zona][7]
	var fill := layer_fill[i]
	while fill.busy:
		await get_tree().process_frame
	if not done[zona]:  # mientras tanto se borró todo (o la goma sacó casi toda la zona): ya no hay que rellenar
		return
	painted[zona] = zone_cells[zona].duplicate()  # ahora sí: toda la zona queda pintada
	painted_n[zona] = zone_total[zona]
	# (lo que faltaba queda anotado con el color con el que se rellenó)
	var cells: PackedByteArray = zone_cells[zona]
	var cc: PackedByteArray = cell_color[zona]
	var cn: PackedInt32Array = color_n[zona]
	for j in cells.size():
		if cells[j] == 1 and cc[j] == 0:
			cc[j] = idx + 1
			cn[idx + 1] += 1
	cell_color[zona] = cc
	color_n[zona] = cn
	fill.busy = true
	var m: Array = zone_mask[zona]
	fill.fill(layers[i].get_texture().get_image(), m[0], m[1], m[2], color)
	_flush()
	await RenderingServer.frame_post_draw
	fill.busy = false


func _set_completing(value: float, which: int, channel: int) -> void:
	var v: Vector3 = completing[which]
	v[channel] = value
	completing[which] = v
	_param("completo_a" if which == 0 else "completo_b", v)


func _clear_all(quiet := false) -> void:
	for zona in _complete_tw:  # si alguna zona se estaba terminando sola, se corta ahí
		if _complete_tw[zona].is_valid():
			_complete_tw[zona].kill()
	_complete_tw.clear()
	completing = [Vector3.ZERO, Vector3.ZERO]
	_param("completo_a", Vector3.ZERO)
	_param("completo_b", Vector3.ZERO)
	for e in layer_erase:
		e.add({"kind": "fill", "color": Color.WHITE})
	deco_erase.add({"kind": "fill", "color": Color.WHITE})
	_flush()
	for zona in ZONES:
		var empty := PackedByteArray()
		empty.resize(PAINT.x / CELL * (PAINT.y / CELL))
		painted[zona] = empty
		painted_n[zona] = 0
		done[zona] = false
		_sin_colores(zona)
	stickers_n.clear()
	glitter_n.fill(0)
	for id in accessories:
		accessories[id].visible = false
	_param("delineado", 0.0)
	_said.clear()
	_glitter = 0
	_refresh_swatches()  # (los accesorios sacados pierden su aro; la herramienta y la solapa quedan como estaban)
	_avance_al_dia()
	if not quiet:
		Sfx.play("boing")


## Tocarla con la mano (sin producto): se ríe y cierra los ojitos.
func _tickle() -> void:
	if _tickle_in > 0.0:
		return
	_tickle_in = 4.0
	Sfx.say("maq_cosquillas")
	_blink(0.7, 0.8)
	var tw := create_tween()
	tw.tween_property(self, "_hop", 0.012, 0.12)
	tw.tween_property(self, "_hop", 0.0, 0.4).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)


func _celebrate() -> void:
	tray.fold(true)  # la bandeja se pliega: Tiny se luce
	Sfx.play("win")
	Sfx.say("maq_lista")
	Fx.confetti(self)
	_blink(0.9)  # ojitos felices
	var tw := create_tween()
	tw.tween_property(self, "_hop", 0.03, 0.18).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	tw.tween_property(self, "_hop", 0.0, 0.5).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)


# --- Bandeja de herramientas ---------------------------------------------------

func _build_ui() -> void:
	# La demostración va debajo de todo lo demás (la barra, el avance, la bandeja, los carteles): solo sobre Tiny.
	demo = MakeupDemo.new()
	demo.a_pantalla = _a_pantalla
	add_child(demo)
	var bar := HBoxContainer.new()
	bar.set_anchors_and_offsets_preset(PRESET_TOP_WIDE)
	bar.offset_left = 40
	bar.offset_right = -40
	bar.offset_top = 70
	bar.add_theme_constant_override("separation", 40)
	bar.mouse_filter = MOUSE_FILTER_IGNORE  # los huecos de la barra no se tragan los toques sobre Tiny
	add_child(bar)
	var home := IconButton.make("volver", UI.VIOLET)
	home.pressed.connect(Game.go.bind("menu"))
	bar.add_child(home)
	var otra := IconButton.make("grid", UI.PINK)  # elegir otra Tiny (empieza de nuevo)
	otra.pressed.connect(_abrir_elegir)
	bar.add_child(otra)
	var gap := Control.new()
	gap.size_flags_horizontal = SIZE_EXPAND_FILL
	gap.mouse_filter = MOUSE_FILTER_IGNORE
	bar.add_child(gap)
	avance = MakeupAvance.new()
	avance.set_anchors_and_offsets_preset(PRESET_CENTER_TOP)
	avance.offset_left = -120
	avance.offset_right = 120
	avance.offset_top = 50
	avance.offset_bottom = 290
	avance.visible = false
	add_child(avance)
	var again := IconButton.make("replay", UI.TURQ)
	again.pressed.connect(func() -> void:
		_clear_all()
		if paso >= 0:  # (con la guía, se empieza de nuevo desde el primer objetivo)
			_empezar_guia())
	bar.add_child(again)
	var lista := IconButton.make("lista", UI.GREEN)
	lista.pressed.connect(_on_lista)
	bar.add_child(lista)

	# La bandeja de abajo: la fila de grupos, la repisa del que está abierto y, flotando arriba, girar y acercar
	# (makeup_tray.gd)
	tray = MakeupTray.new()
	var tool_ids := []
	var con_color := []
	for t in TOOLS:
		tool_ids.append(t.id)
		con_color.append(t.has("colors"))
	tray.build(tool_ids, TOOL_COLORS, (load(ROPA + "looks.json").data as Dictionary), con_color)
	tray.tool_picked.connect(_select_tool)
	tray.look_picked.connect(_set_look)
	tray.tab_changed.connect(_on_tab_changed)

	tray.zoomed.connect(_zoom_by)
	tray.painting = func() -> bool: return _painting
	tool_buttons = tray.tool_buttons
	swatch_row = tray.swatch_row
	add_child(tray)
	add_child(tray.back)

	sparkles = _sparkle_trail()
	add_child(sparkles)
	cursor = ToolCursor.new()
	add_child(cursor)
	# Los desafíos y el cartel para elegir cómo jugar (makeup_desafio.gd). La barra de arriba va por encima: con el
	# cartel abierto también se puede volver al menú.
	desafio = MakeupDesafio.new(self)
	add_child(desafio)
	desafio.modo_elegido.connect(_on_modo)
	desafio.terminado.connect(_celebrate)
	if elegir == null:  # (al entrar de verdad ya se creó, para sortear las tres: ver _ready)
		elegir = MakeupElegir.new()
	add_child(elegir)
	elegir.elegida.connect(_on_tiny_elegida)
	move_child(bar, -1)


# --- El maquillaje guiado ---------------------------------------------------------------------------------------

## Abre el cartel: cuál Tiny se maquilla (tres, ya vestidas, que van rotando). `nuevas`: sortea otras tres (al
## entrar no: son las que se sortearon para vestirla, ver _ready).
func _abrir_elegir(nuevas := true) -> void:
	desafio.detener()
	if nuevas or elegir.ofrecidas.is_empty():
		elegir.sortear(load(ROPA + "looks.json").data as Dictionary)
	if elegir.ofrecidas.is_empty():  # (sin conjuntos para ofrecer: derecho a la guía)
		_empezar_guia()
		return
	elegir.abrir()
	if not Game.args.has("shot"):
		Sfx.say_soon("maq_otro")


## Se eligió una Tiny: se pone ese conjunto (si no es el que ya tiene: se carga en otro hilo y aparece con su
## saltito y "¿Cómo me queda?"), arranca sin maquillaje y empieza la guía. Si cambió de ropa, la cámara espera un
## momento antes de ir a la cara, para que se vea el conjunto.
func _on_tiny_elegida(id: String) -> void:
	desafio.detener()
	top_bar = TOP_BAR
	_clear_all(true)
	var cambia := id != look
	if cambia:
		_set_look(id)
	_empezar_guia(0, 0.9 if cambia and not Game.args.has("shot") else 0.0)


## Empieza la guía (en el objetivo `desde`): solo se puede tocar el producto que toca, y la cámara va a la cara
## (enseguida o a los `zoom_en` segundos).
func _empezar_guia(desde := 0, zoom_en := 0.0) -> void:
	paso = clampi(desde, 0, GUIA.size() - 1)
	_pasando = false
	_guia_al_dia()
	if tray.tab == "ropa":
		tray._on_tab("maquillaje")
	_select_tool(GUIA[paso])
	tray.fold(false)
	_demo_pronto(zoom_en)
	if zoom_en > 0.0:
		var este := paso
		get_tree().create_timer(zoom_en).timeout.connect(func() -> void:
			if paso == este and not _pasando:
				_zoom_guia())
	else:
		_zoom_guia()


## La bandeja muestra cómo va la guía: lo hecho, lo que toca y lo que espera (sin guía, todo libre). Arriba, el
## avance del objetivo que toca.
func _guia_al_dia() -> void:
	if paso < 0 or paso >= GUIA.size():
		tray.set_guia({})
		avance.visible = false
		return
	var estados := {}
	for k in GUIA.size():
		estados[GUIA[k]] = "hecho" if k < paso else ("toca" if k == paso else "espera")
	tray.set_guia(estados)
	avance.visible = true
	avance.mostrar("maq_" + String(TOOLS[GUIA[paso]].id))
	_avance_al_dia()


## Cuánto va del objetivo que toca, de 0 a 1: lo pintado de su zona sobre lo que hace falta para cumplirlo (la parte
## con la que la zona se termina sola o, para el pelo, GUIA_PARTE). Cumplido, 1.
func avance_objetivo() -> float:
	if paso < 0 or paso >= GUIA.size():
		return 0.0
	var zona := String(TOOLS[GUIA[paso]].get("zona", ""))
	if zona == "" or not zone_total.has(zona):
		return 0.0
	if _pasando or done[zona]:
		return 1.0
	var meta := float(GUIA_PARTE.get(zona, ZONES[zona][3]))
	return clampf(float(painted_n[zona]) / maxf(float(zone_total[zona]), 1.0) / meta, 0.0, 1.0)


func _avance_al_dia() -> void:
	if avance != null and avance.visible:
		avance.poner(avance_objetivo())


## El zoom de cada objetivo: la cara de cerca; para teñir el pelo se aleja sola. Después la lupa queda libre (la
## cámara solo se mueve sola al empezar, al llegar al pelo y al salir de él).
func _zoom_guia() -> void:
	var a := ZOOM_NORMAL if TOOLS[GUIA[paso]].id == "pelo" else ZOOMS.size() - 1
	if Game.args.has("shot") and not Game.args.has("zoom"):  # (en las capturas, sin esperar la animación)
		_zoom = a
		_cam_size = ZOOMS[a]
		_cam_focus = 1.0 if a == ZOOMS.size() - 1 else 0.0
		tray.set_zoom_in(a != ZOOMS.size() - 1)
	else:
		_zoom_to(a)


## La zona del objetivo que toca quedó hecha (saltaron los brillitos): un momento después se habilita el que sigue.
func _objetivo_cumplido(zona: String) -> void:
	if paso < 0 or paso >= GUIA.size() or _pasando or String(TOOLS[GUIA[paso]].get("zona", "")) != zona:
		return
	_pasando = true
	var este := paso
	_avance_al_dia()  # (100 %, con su tilde, mientras espera)
	Sfx.play("match")
	await get_tree().create_timer(1.0).timeout
	while _painting:  # (si todavía está pintando, espera a que levante el dedo)
		await get_tree().process_frame
	if paso != este or not _pasando:  # (mientras tanto se eligió otra Tiny o se empezó de nuevo)
		return
	_pasando = false
	paso += 1
	_guia_al_dia()
	if OS.is_debug_build():
		print("guía: objetivo ", este + 1, " de ", GUIA.size(), " cumplido (", zona, ")")
	if paso < GUIA.size():
		_select_tool(GUIA[paso])
		tray.fold(false)
		_demo_pronto()
		# (la cámara: se aleja sola al llegar al pelo y vuelve a la cara al salir de él; entre los demás, como la
		# haya dejado quien juega)
		if TOOLS[GUIA[paso]].id == "pelo" or TOOLS[GUIA[este]].id == "pelo":
			_zoom_guia()
	else:  # los seis: Tiny festeja y queda todo libre, con los adornos a mano
		Sfx.play("win")
		Sfx.say("maq_lista")
		Fx.confetti(self)
		_blink(0.9)
		_select_tool(5)
		tray.fold(false)
		_zoom_to(ZOOM_NORMAL)


# --- La demostración ----------------------------------------------------------------------------------------------

## Alguien tocó algo: la demostración se va y la cuenta de "nadie toca nada" empieza de nuevo.
func _actividad() -> void:
	_quieto = 0.0
	if demo != null and demo.activa:
		demo.ocultar()


func _input(event: InputEvent) -> void:
	if (event is InputEventScreenTouch and event.pressed) or event is InputEventScreenDrag \
			or (event is InputEventMouseButton and event.pressed):
		_actividad()


## Empieza un objetivo: la demostración sale enseguida (DEMO_AL_EMPEZAR; `despues`: segundos de más).
func _demo_pronto(despues := 0.0) -> void:
	_quieto = DEMO_ESPERA - DEMO_AL_EMPEZAR - despues
	if demo != null and demo.activa:
		demo.ocultar()


## El color que muestra el cursor (la goma no tiene).
func _color_cursor() -> Color:
	return tool_color if TOOLS[tool].has("colors") else Color(0, 0, 0, 0)


## La zona que habría que mostrar cómo se pinta, o "": la del objetivo que toca en la guía, mientras no esté hecha y no
## haya un cartel abierto. (Con todo libre no hay demostración; en las capturas de prueba, solo con --demo.)
func _demo_zona() -> String:
	if tray == null or tab_name != "maquillaje" or _painting:
		return ""
	var pedida := Game.args.has("demo")
	if Game.args.has("shot") and not pedida:
		return ""
	if elegir != null and elegir.visible:
		return ""
	if desafio != null and (desafio.nivel >= 0 or (desafio.modos != null and desafio.modos.visible)):
		return ""
	if not pedida and (paso < 0 or paso >= GUIA.size() or _pasando or tool != GUIA[paso]):
		return ""
	var zona := String(TOOLS[tool].get("zona", ""))
	if zona == "" or not done.has(zona) or done[zona]:
		return ""
	return zona


## En cada cuadro: lleva la cuenta de cuánto hace que nadie toca nada y muestra o saca la demostración.
func _demo_tick(delta: float) -> void:
	if demo == null:
		return
	if _painting or (tray != null and tray.turn_dir() != 0.0):
		_quieto = 0.0
	else:
		_quieto += delta
	var zona := _demo_zona()
	if zona == "" or _quieto < DEMO_ESPERA:
		if demo.activa:
			demo.ocultar()
		return
	if demo.activa and demo.zona == zona:
		return
	# Antes de mostrarla: Tiny de frente (el recorrido está en la vista de frente) y, para el pelo, sin la cara de
	# cerca (no se vería); y con la cámara ya quieta.
	var giro := wrapf(_turn, -180.0, 180.0)
	if absf(giro) > DEMO_GIRO:
		if _turn_tw == null or not _turn_tw.is_valid() or not _turn_tw.is_running():
			_turn_target = _turn - giro
			_turn_tw = create_tween()
			_turn_tw.tween_property(self, "_turn", _turn_target, 0.45).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		return
	if zona == "tiza" and _zoom == ZOOMS.size() - 1 and not Game.args.has("shot"):
		_zoom_to(ZOOM_NORMAL)
		return
	if absf(_cam_size - float(ZOOMS[_zoom])) > 0.004:
		return
	var partes := _demo_partes(zona)
	if partes.is_empty():
		_quieto = 0.0  # (no hay por dónde pasar: se prueba de nuevo en un rato)
		return
	var t: Dictionary = TOOLS[tool]
	demo.mostrar(zona, "maq_" + String(t.id), tool_color, _paint_to_screen(float(t.size) * _zoom_scale()), partes)
	if OS.is_debug_build():
		var cuantas := 0
		for parte: Array in partes:
			cuantas += parte.size()
		print("demo: ", zona, " · partes ", partes.size(), " · pasadas ", cuantas, " · empieza en ",
			_a_pantalla((partes[0][0] as PackedVector3Array)[0]).round(), " · falta pintar ",
			int(round(100.0 - 100.0 * painted_n[zona] / zone_total[zona])), " %")


## Por dónde se frota en la demostración de una zona: sus partes (una, o dos: los dos ojos, las dos mejillas), cada
## una con sus pasadas de ida y vuelta, en puntos de la superficie de Tiny. Pasa por lo que todavía falta pintar: al
## principio es la zona entera; con algo ya pintado, muestra dónde falta. Una zona grande (el pelo) se muestra de a un
## pedazo de cada lado de la cara, donde más falte.
func _demo_partes(zona: String) -> Array:
	var w := PAINT.x / CELL
	var h := PAINT.y / CELL
	var cells: PackedByteArray = zone_cells[zona]
	var pt: PackedByteArray = painted[zona]
	var falta := PackedByteArray()
	falta.resize(w * h)
	var caja := Rect2i()
	for i in w * h:
		if cells[i] == 1 and pt[i] == 0:
			falta[i] = 1
			var en := Rect2i(i % w, i / w, 1, 1)
			caja = en if caja.size.x == 0 else caja.merge(en)
	if caja.size.x == 0:
		return []
	var grupos: Array = []
	if caja.size.x > DEMO_ANCHO + 8 or caja.size.y > DEMO_ALTO + 8:
		var eje := clampi(int(float(data.vistas.frente.eje) / 2.0 / CELL), 1, w - 1)
		var desde := maxi(0, int(float(rostro.centro_ojos[0][1]) / 2.0 / CELL) - DEMO_ALTO)  # (no la coronilla: ahí arriba está la barra)
		var ventanas: Array = []
		for lado in 2:
			var v := _demo_ventana(falta, w, h, 0 if lado == 0 else eje, eje if lado == 0 else w, desde)
			if int(v[1]) < 6:
				v = _demo_ventana(falta, w, h, 0 if lado == 0 else eje, eje if lado == 0 else w, 0)
			ventanas.append(v)
		var mas := maxi(int(ventanas[0][1]), int(ventanas[1][1]))
		for v: Array in ventanas:
			if int(v[1]) >= maxi(3, int(mas * 0.4)):
				var dentro := _demo_grupos(falta, w, v[0])
				if not dentro.is_empty():
					grupos.append(dentro[0])
	else:
		var todos := _demo_grupos(falta, w, caja)
		for g: Array in todos:
			if grupos.size() < 2 and g.size() >= maxi(2, int((todos[0] as Array).size() * 0.25)):
				grupos.append(g)
		if grupos.is_empty():
			grupos.append(todos[0])
	grupos.sort_custom(func(a: Array, b: Array) -> bool: return _demo_medio_x(a) < _demo_medio_x(b))
	var partes: Array = []
	for g: Array in grupos:
		var pasadas: Array = []
		for linea: PackedVector2Array in _demo_pasadas(g, 2 if grupos.size() > 1 else 4):
			var en_tiny := PackedVector3Array()
			for q in linea:
				var local: Variant = _en_tiny(q)
				if local != null:
					en_tiny.append(local)
			if en_tiny.size() >= 2:
				pasadas.append(en_tiny)
		if not pasadas.is_empty():
			partes.append(pasadas)
	return partes


func _demo_medio_x(celdas: Array) -> float:
	var suma := 0.0
	for c: Vector2i in celdas:
		suma += c.x
	return suma / maxf(celdas.size(), 1.0)


## Los grupos de celdas pegadas entre sí (también en diagonal) de una máscara, adentro de un rectángulo: del más
## grande al más chico. Cada grupo, sus celdas (Vector2i).
func _demo_grupos(mask: PackedByteArray, w: int, r: Rect2i) -> Array:
	var visto := {}
	var grupos: Array = []
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			if mask[y * w + x] == 0 or visto.has(Vector2i(x, y)):
				continue
			var grupo: Array = []
			var cola: Array[Vector2i] = [Vector2i(x, y)]
			visto[Vector2i(x, y)] = true
			while not cola.is_empty():
				var c: Vector2i = cola.pop_back()
				grupo.append(c)
				for dy in [-1, 0, 1]:
					for dx in [-1, 0, 1]:
						var v := Vector2i(c.x + dx, c.y + dy)
						if r.has_point(v) and mask[v.y * w + v.x] == 1 and not visto.has(v):
							visto[v] = true
							cola.append(v)
			grupos.append(grupo)
	grupos.sort_custom(func(a: Array, b: Array) -> bool: return a.size() > b.size())
	return grupos


## El rectángulo de DEMO_ANCHO x DEMO_ALTO celdas con más celdas de la máscara, entre las columnas xa y xb y de la
## fila `desde` para abajo: [rectángulo, cuántas].
func _demo_ventana(mask: PackedByteArray, w: int, h: int, xa: int, xb: int, desde: int) -> Array:
	# cuántas hay arriba y a la izquierda de cada celda (así contar un rectángulo son cuatro sumas)
	var acum := PackedInt32Array()
	acum.resize((w + 1) * (h + 1))
	for y in h:
		var fila := 0
		for x in w:
			fila += mask[y * w + x]
			acum[(y + 1) * (w + 1) + x + 1] = acum[y * (w + 1) + x + 1] + fila
	var mejor := Rect2i()
	var mejor_n := 0
	var ancho := mini(DEMO_ANCHO, xb - xa)
	var alto := mini(DEMO_ALTO, h - desde)
	for y in range(desde, h - alto + 1, 2):
		for x in range(xa, xb - ancho + 1, 2):
			var cuantas := acum[(y + alto) * (w + 1) + x + ancho] - acum[y * (w + 1) + x + ancho] \
				- acum[(y + alto) * (w + 1) + x] + acum[y * (w + 1) + x]
			if cuantas > mejor_n:
				mejor_n = cuantas
				mejor = Rect2i(x, y, ancho, alto)
	return [mejor, mejor_n]


## Las pasadas por un grupo de celdas (px de las texturas de pintura): de punta a punta siguiendo su forma, ida y
## vuelta; si es alto, una pasada por arriba y otra por abajo (los labios); si es una línea (el delineador), por ella.
func _demo_pasadas(celdas: Array, cuantas: int) -> Array:
	var arriba := {}
	var abajo := {}
	for c: Vector2i in celdas:
		arriba[c.x] = mini(int(arriba.get(c.x, c.y)), c.y)
		abajo[c.x] = maxi(int(abajo.get(c.x, c.y)), c.y)
	var xs: Array = arriba.keys()
	xs.sort()
	if xs.size() > DEMO_ANCHO:  # (un grupo muy largo: el tramo del medio)
		xs = xs.slice((xs.size() - DEMO_ANCHO) / 2, (xs.size() - DEMO_ANCHO) / 2 + DEMO_ANCHO)
	var gruesos: Array = []
	for x: int in xs:
		gruesos.append(int(abajo[x]) - int(arriba[x]) + 1)
	gruesos.sort()
	var grueso: int = gruesos[gruesos.size() / 2]
	var partes: Array = [0.5, 0.5, 0.5] if grueso <= 2 else [0.3, 0.72, 0.3, 0.72]
	var pasadas: Array = []
	for k in mini(cuantas, partes.size()):
		var linea := PackedVector2Array()
		if xs.size() < 4:  # una manchita: se frota ahí, cortito
			var c := Vector2(float(xs[xs.size() / 2]) + 0.5,
				(int(arriba[xs[xs.size() / 2]]) + int(abajo[xs[xs.size() / 2]])) / 2.0 + 0.5)
			linea.append((c + Vector2(-1.6, 0)) * CELL)
			linea.append((c + Vector2(1.6, 0)) * CELL)
		else:
			var borde := 1 if xs.size() >= 7 else 0
			var n := clampi(xs.size() - 2 * borde, 2, 7)
			for j in n:
				var i := borde + int(round(float(j) * (xs.size() - 1 - 2 * borde) / (n - 1)))
				# (la altura, emparejada con las columnas de al lado: una línea, no un serrucho)
				var y := 0.0
				var peso := 0.0
				for v in range(maxi(0, i - 1), mini(xs.size(), i + 2)):
					y += float(arriba[xs[v]]) + float(partes[k]) * (float(abajo[xs[v]]) - float(arriba[xs[v]]))
					peso += 1.0
				linea.append(Vector2(float(xs[i]) + 0.5, y / peso + 0.5) * CELL)
		if k % 2 == 1:
			linea.reverse()
		pasadas.append(linea)
	return pasadas


## Se eligió cómo jugar: Libre (n = MakeupDesafio.LIBRE) o un desafío (0 a 3). Tiny arranca sin nada puesto, y con un
## desafío la vista le deja lugar arriba al pedido y al tiempo.
func _on_modo(n: int) -> void:
	_clear_all(true)
	if look != "":
		_set_look("", true)
	var arriba := TOP_BAR
	if n == MakeupDesafio.LIBRE:
		desafio.detener()
	else:
		desafio.empezar(n)
		arriba = TOP_BAR + MakeupDesafio.ALTO
	if Game.args.has("shot"):
		top_bar = arriba
	else:
		create_tween().tween_property(self, "top_bar", arriba, 0.4).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	if tray.tab == "ropa":
		tray._on_tab("maquillaje")
	tray.fold(false)
	if OS.is_debug_build() and n >= 0:
		print("desafío: nivel ", n, " · pedido: ", desafio.describir())


## El botón del corazón: en Libre, Tiny festeja; en un desafío, lo termina (se puntúa lo hecho y el tiempo que sobra).
func _on_lista() -> void:
	if desafio != null and desafio.nivel >= 0:
		desafio.terminar()
	else:
		_celebrate()


## Cambió la solapa de la bandeja: la Ropa se mira de más lejos (se ve la prenda) y en ella no se pinta.
func _on_tab_changed(id: String) -> void:
	if _painting:  # (con dos dedos se puede cambiar de solapa a mitad de un trazo: se corta ahí)
		_painting = false
		_last = Vector2.INF
		cursor.visible = false
		sparkles.emitting = false
	_tab_zoom[tab_name] = _zoom
	tab_name = id
	if not (Game.args.has("shot") and Game.args.has("zoom")):  # (en las capturas de prueba manda el zoom pedido)
		_zoom_to(_tab_zoom.get(id, 0 if id == "ropa" else ZOOM_NORMAL))
	tray.set_zoom_in(_zoom == 0 if id == "ropa" else _zoom != ZOOMS.size() - 1)
	if id == "ropa":
		_prefetch_looks()
		if not _said.has("ropa") and not Game.args.has("shot"):
			_said["ropa"] = true
			Sfx.say_soon("maq_otro")  # "¿Qué me ponemos ahora?"


func _select_tool(i: int) -> void:
	tool = i
	for c in swatch_row.get_children():
		swatch_row.remove_child(c)
		c.queue_free()
	var t: Dictionary = TOOLS[i]
	var first: Swatch = null
	if t.has("colors"):
		# el color que ya tiene esa zona o, en lo que no tiene zona (brillitos), el último que se eligió
		var current: Color = colors.get(t.zona if t.has("zona") else t.id, Color(t.colors[0]))
		for hex in t.colors:
			var s := _swatch("color", Color(hex), "")
			if Color(hex).is_equal_approx(current):
				first = s
	elif t.has("items"):
		for item in t.items:
			_swatch("sticker" if t.id == "stickers" else "accesorio", Color.WHITE, item)
	if t.id == "stickers":
		first = swatch_row.get_child(maxi(0, t.items.find(sticker)))
	if first == null and t.has("colors"):
		first = swatch_row.get_child(0)
	if first != null:
		_select_swatch(first, true)
	_refresh_swatches()
	if tray != null:
		tray.on_tool(i)  # abre el grupo de la herramienta


func _swatch(kind: String, color: Color, item: String) -> Swatch:
	var s := Swatch.new()
	s.kind = kind
	s.color = color
	s.item = item
	s.pressed.connect(func() -> void: _select_swatch(s))
	swatch_row.add_child(s)
	return s


func _select_swatch(s: Swatch, quiet := false) -> void:
	var t: Dictionary = TOOLS[tool]
	match s.kind:
		"color":
			tool_color = s.color
			color_idx = clampi(s.get_index(), 0, 7)
			if t.has("zona"):
				colors[t.zona] = s.color  # queda elegido para lo que se pinte de ahora en más (lo ya pintado no cambia)
			else:
				colors[t.id] = s.color
			tool_buttons[tool].tint = s.color
			tool_buttons[tool].queue_redraw()
		"sticker":
			sticker = s.item
		"accesorio":
			if not quiet:
				_toggle_accessory(s.item)
	for c in swatch_row.get_children():
		if c is Swatch and c.kind != "accesorio":
			c.selected = c == s
	_refresh_swatches()


func _refresh_swatches() -> void:
	for c in swatch_row.get_children():
		if c is Swatch:
			if c.kind == "accesorio":
				c.selected = accessories.has(c.item) and accessories[c.item].visible
			c.queue_redraw()


func _sparkle_trail() -> CPUParticles2D:
	var p := CPUParticles2D.new()
	p.amount = 24
	p.lifetime = 0.6
	p.emitting = false
	p.local_coords = false
	p.spread = 180.0
	p.initial_velocity_min = 40.0
	p.initial_velocity_max = 150.0
	p.gravity = Vector2(0, 160)
	p.scale_amount_min = 0.25
	p.scale_amount_max = 0.6
	var g := Gradient.new()
	g.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0)])
	p.color_ramp = g
	var dot := GradientTexture2D.new()
	var dg := Gradient.new()
	dg.colors = PackedColorArray([Color(1, 1, 0.9), Color(1, 1, 1, 0)])
	dot.gradient = dg
	dot.fill = GradientTexture2D.FILL_RADIAL
	dot.fill_from = Vector2(0.5, 0.5)
	dot.fill_to = Vector2(1.0, 0.5)
	dot.width = 32
	dot.height = 32
	p.texture = dot
	return p


## Solo para pruebas (--autoplay=1 maquilla solo; --autoplay=2 prueba el toque de verdad).
func _autoplay(mode: int) -> void:
	await get_tree().create_timer(0.6).timeout
	if mode == 2:
		await _touch_test()
		return
	if mode == 3:  # dos colores en los labios: lo pintado con el primero no cambia al elegir el segundo
		var mid := float(rostro.get("centro_boca", [490, 0])[0]) / 2.0
		_select_tool(0)
		for half in 2:
			_select_swatch(swatch_row.get_child(0 if half == 0 else 4))
			for line in _zone_lines("labios"):
				_last = Vector2.INF
				for q: Vector2 in line:
					if (q.x < mid) == (half == 0):
						_stroke(q, view_rect.size / 2.0)
			await get_tree().create_timer(0.3).timeout
		print("labios: ", snappedf(float(painted_n["labios"]) / zone_total["labios"], 0.01), " completo: ", done["labios"])
		return
	if mode == 12 or mode == 13:  # 12: una pasada por arriba de los labios y la demostración (--demo), que tiene que ir
		# por lo que falta; 13: el dedo apoyado en los labios, sin soltar: se ve el cursor que sigue al dedo
		await get_tree().create_timer(0.8).timeout
		var boca := _en_pantalla(Vector2(rostro.centro_boca[0], rostro.centro_boca[1]) / 2.0)
		_select_tool(GUIA[paso] if paso >= 0 and paso < GUIA.size() else 0)
		_drag_start(boca + Vector2(-130, -30))
		for dx in range(-130, (20 if mode == 13 else 131), 8):
			_drag_to(boca + Vector2(dx, -30 if mode == 12 else 0))
		if mode == 12:
			_drag_end(boca + Vector2(130, -30))
			_quieto = DEMO_ESPERA
		print("labios pintados: ", int(round(100.0 * painted_n["labios"] / zone_total["labios"])), " % · completa ", done["labios"])
		return
	if mode == 11:  # la demostración en la guía de verdad (--tiny=<conjunto>, sin captura): sale sola al empezar, se va
		# cuando se toca la pantalla, vuelve a los 3 s sin que nadie toque nada, y sale otra vez en el objetivo que sigue
		var to_window := get_viewport().get_final_transform()
		for vuelta in 2:
			var espera := 0.0
			while not demo.activa and espera < 8.0:
				await get_tree().create_timer(0.1).timeout
				espera += 0.1
			print("demo (", TOOLS[tool].id, "): a la vista ", demo.activa, " a los ", snappedf(espera, 0.1), " s de esperarla · zona ", demo.zona,
				" · zoom ", _zoom)
			await get_tree().create_timer(1.0).timeout
			var en := _en_pantalla(Vector2(rostro.centro_boca[0], rostro.centro_boca[1]) / 2.0 + Vector2(0, 60))  # (el mentón: no pinta nada)
			await _send_touch(to_window * en, true)
			await _send_touch(to_window * en, false)
			await get_tree().create_timer(0.4).timeout
			print("  después de un toque: a la vista ", demo.activa, " (visible ", demo.visible, ")")
			await get_tree().create_timer(2.2).timeout
			print("  a los 2,6 s del toque: a la vista ", demo.activa)
			await get_tree().create_timer(0.9).timeout
			print("  a los 3,5 s del toque: a la vista ", demo.activa, " · zona ", demo.zona)
			if vuelta == 0:  # se pintan los labios con toques de verdad: pasa al pelo (la cámara se aleja)
				var boca := _en_pantalla(Vector2(rostro.centro_boca[0], rostro.centro_boca[1]) / 2.0)
				for dy in [-14, 14]:
					await _send_touch(to_window * (boca + Vector2(-130, dy)), true)
					for dx in range(-130, 131, 10):
						await _send_drag(to_window * (boca + Vector2(dx, dy)))
					await _send_touch(to_window * (boca + Vector2(130, dy)), false)
				print("  labios pintados con dos pasadas del dedo: ", int(round(100.0 * painted_n["labios"] / zone_total["labios"])),
					" % · completa ", done["labios"], " · demo a la vista ", demo.activa)
				await get_tree().create_timer(1.3).timeout
				print("  objetivo que toca ahora: ", TOOLS[GUIA[paso]].id if paso < GUIA.size() else "ninguno")
		return
	if mode == 10:  # cuánto perdona el área de cada zona de la cara: una pasada de lado a lado a cada altura, y qué
		# parte pinta (de los labios; de las demás, de cada mitad por separado: un ojo, una mejilla), con tres gestos: una
		# pasada recta, las pasadas de la demostración con el dedo corrido, y frotando de lado a lado. Sin la guía: --zoom=2.
		await get_tree().create_timer(1.2).timeout
		var w := PAINT.x / CELL
		var eje_c := float(data.vistas.frente.eje) / 2.0 / CELL
		print("área de cada zona · zoom ", _zoom, " · una celda = ", snappedf(_paint_to_screen(float(CELL)), 0.1), " px de diseño")
		for caso: Array in [[0, 0], [1, 0], [1, 1], [2, 0], [2, 1], [3, 0], [3, 1], [4, 0], [4, 1]]:
			var i: int = caso[0]
			var lado: int = caso[1]  # (0: la mitad izquierda de la imagen; 1: la derecha)
			var t: Dictionary = TOOLS[i]
			var zona := String(t.zona)
			var cells: PackedByteArray = zone_cells[zona]
			var parte: Array[int] = []
			var medio := Vector2.ZERO
			var arriba := 100000
			var abajo := 0
			for ci in cells.size():
				if cells[ci] == 1 and (zona == "labios" or (float(ci % w) < eje_c) == (lado == 0)):
					parte.append(ci)
					medio += Vector2(ci % w + 0.5, ci / w + 0.5) * CELL
					arriba = mini(arriba, ci / w)
					abajo = maxi(abajo, ci / w)
			medio /= float(parte.size())
			var centro := _en_pantalla(medio)
			print(zona, "" if zona == "labios" else (" (izquierda)" if lado == 0 else " (derecha)"), ": ", parte.size(),
				" celdas en ", abajo - arriba + 1, " filas · pincel ",
				snappedf(_paint_to_screen(float(t.size) * _zoom_scale()), 0.1), " px · se termina sola con ", ZONES[zona][3],
				" · una pasada a tantos px del medio pinta:")
			_select_tool(i)
			var linea := ""
			for dy in range(-96, 97, 12):
				_clear_all(true)
				await get_tree().process_frame
				_drag_start(centro + Vector2(-130, dy))
				for dx in range(-130, 131, 6):
					_drag_to(centro + Vector2(dx, dy))
				_drag_end(centro + Vector2(130, dy))
				var n := 0
				for ci in parte:
					n += (painted[zona] as PackedByteArray)[ci]
				linea += "%d:%d%%  " % [dy, int(round(100.0 * n / parte.size()))]
			print("   ", linea)
			# imitando la demostración (sus pasadas por esa parte) con el dedo corrido tantos px para arriba o abajo
			var mask := PackedByteArray()
			mask.resize(cells.size())
			var izq := 100000
			var der := 0
			for ci in parte:
				mask[ci] = 1
				izq = mini(izq, ci % w)
				der = maxi(der, ci % w)
			var grupos := _demo_grupos(mask, w, Rect2i(0, 0, w, PAINT.y / CELL))
			var pasadas := _demo_pasadas(grupos[0], 4 if zona == "labios" else 2)
			linea = ""
			for dy in range(-60, 61, 12):
				_clear_all(true)
				await get_tree().process_frame
				for pasada: PackedVector2Array in pasadas:
					var antes := _en_pantalla(pasada[0]) + Vector2(0, dy)
					_drag_start(antes)
					for j in range(1, pasada.size()):
						var hasta := _en_pantalla(pasada[j]) + Vector2(0, dy)
						var pasos := maxi(1, int(antes.distance_to(hasta) / 6.0))
						for s in range(1, pasos + 1):
							_drag_to(antes.lerp(hasta, float(s) / pasos))
						antes = hasta
					_drag_end(antes)
				var n := 0
				for ci in parte:
					n += (painted[zona] as PackedByteArray)[ci]
				linea += "%d:%d%%  " % [dy, int(round(100.0 * n / parte.size()))]
			print("   imitando la demostración (", pasadas.size(), " pasadas), con el dedo corrido: ", linea)
			# frotando de lado a lado sin seguir la forma: tres pasadas rectas (arriba, al medio y abajo de esa parte)
			var caja := _en_pantalla(Vector2(izq + der + 1, arriba + abajo + 1) * 0.5 * CELL)
			var alto_px := _paint_to_screen(float((abajo - arriba + 1) * CELL))
			var medio_ancho := _paint_to_screen(float((der - izq + 1) * CELL)) * 0.5 + 30.0
			linea = ""
			for corr in [-36, -24, -12, 0, 12, 24, 36]:
				_clear_all(true)
				await get_tree().process_frame
				for f: float in [-0.3, 0.0, 0.3]:
					var y: float = corr + f * alto_px
					_drag_start(caja + Vector2(-medio_ancho, y))
					for dx in range(int(-medio_ancho), int(medio_ancho) + 1, 6):
						_drag_to(caja + Vector2(dx, y))
					_drag_end(caja + Vector2(medio_ancho, y))
				var n := 0
				for ci in parte:
					n += (painted[zona] as PackedByteArray)[ci]
				linea += "%d:%d%%  " % [corr, int(round(100.0 * n / parte.size()))]
			print("   frotando de lado a lado (3 pasadas rectas; alto ", snappedf(alto_px, 1.0), " px, ancho ",
				snappedf(medio_ancho * 2.0 - 60.0, 1.0), " px), corrido: ", linea)
		# y dónde un toque no llega a Tiny o cae de canto (ahí el trazo se corta), alrededor de la boca
		var boca := _en_pantalla(Vector2(rostro.centro_boca[0], rostro.centro_boca[1]) / 2.0)
		var filas := PackedStringArray()
		for y in range(-66, 67, 12):
			var fila := ""
			for x in range(-150, 151, 12):
				var p: Variant = _face_point(boca + Vector2(x, y))
				if p == null:
					fila += " "
				elif _hit_front < FRONT_MIN:
					fila += "x"
				else:
					var ci := int(p.y / CELL) * w + int(p.x / CELL)
					fila += "#" if _in_paint(p) and (zone_cells["labios"] as PackedByteArray)[ci] == 1 else "."
			filas.append(fila)
		print("toques alrededor de la boca (# labio, . piel, x de canto, espacio: no toca a Tiny):\n  ", "\n  ".join(filas))
		_clear_all(true)
		_select_tool(0)
		return
	if mode == 14:  # la guía pintada de a poco, como con el dedo (--tiny=<conjunto>; para grabar video): el cursor
		# recorre cada zona con pasadas que siguen su forma, y el pelo se tiñe por mechones, de la raíz a las puntas,
		# con dos colores y desparejo (el piloto 9 lo teñía fila por fila desde arriba: una banda de borde recto)
		await get_tree().create_timer(1.6).timeout
		for vuelta in GUIA.size():
			if paso < 0 or paso >= GUIA.size():
				break
			var este := paso
			var t: Dictionary = TOOLS[GUIA[paso]]
			_select_swatch(swatch_row.get_child(vuelta % 8))
			await get_tree().create_timer(0.7).timeout
			if t.id == "pelo":
				_painting = true  # (no levanta el dedo entre mechón y mechón: la guía espera a que termine de teñir)
				for m: Array in PILOTO_MECHONES:
					if paso != este:
						break
					_select_swatch(swatch_row.get_child(int(m[3])))
					var linea := _piloto_corona() if int(m[0]) < 0 else _piloto_mechon(int(m[0]), float(m[1]), float(m[2]))
					await _piloto_trazo(linea, 430.0, false)
					cursor.visible = false
					await get_tree().create_timer(0.18).timeout
				_drag_end(Vector2.ZERO)
			else:
				for ronda in 3:
					if paso != este or _pasando:
						break
					for linea: PackedVector2Array in _piloto_pasadas(String(t.zona)):
						if paso != este or _pasando:
							break
						await _piloto_trazo(linea, 105.0, true)
						await get_tree().create_timer(0.12).timeout
			print("guía pintada: ", t.id, " · avance ", int(avance_objetivo() * 100.0), " % · pintado ",
				int(round(100.0 * painted_n[t.zona] / zone_total[t.zona])), " % de la zona")
			var espera := 0.0
			while paso == este and espera < 5.0:  # los brillitos, y pasa al objetivo que sigue
				await get_tree().create_timer(0.1).timeout
				espera += 0.1
			await get_tree().create_timer(0.5).timeout
		print("guía terminada: paso ", paso, " · en la mano ", TOOLS[tool].id, " · zoom ", _zoom)
		return
	if mode == 9:  # la guía sola (--tiny=<conjunto>): pinta cada objetivo cuando le toca, hasta terminarla
		await get_tree().create_timer(1.6).timeout
		if elegir.visible:  # (con --elegir) toques de verdad: la segunda Tiny del cartel y un producto bloqueado
			var to_window := get_viewport().get_final_transform()
			var c := (elegir._fila.get_child(1) as Control).get_global_rect().get_center()
			await _send_touch(to_window * c, true)
			await _send_touch(to_window * c, false)
			await get_tree().create_timer(2.2).timeout
			print("guía: cartel abierto ", elegir.visible, " · conjunto ", look, " (cargando: ", _look_wait, ") · paso ", paso,
				" · en la mano ", TOOLS[tool].id)
			var cb := (tray.tool_buttons[3] as Control).get_global_rect().get_center()
			await _send_touch(to_window * cb, true)
			await _send_touch(to_window * cb, false)
			await get_tree().create_timer(0.5).timeout
			print("guía: toque en la máscara, que todavía no toca · en la mano ", TOOLS[tool].id)
		for vuelta in GUIA.size():
			if paso < 0 or paso >= GUIA.size():
				break
			var este := paso
			var t: Dictionary = TOOLS[GUIA[paso]]
			print("guía: toca ", t.id, " · en la mano ", TOOLS[tool].id, " · zoom ", _zoom, " · avance ", int(avance_objetivo() * 100.0), " %")
			_select_swatch(swatch_row.get_child(vuelta % 8))
			for line in _zone_lines(t.zona, 1):  # (de cerca los pinceles son más finos: todas las filas)
				if paso != este or _pasando:
					break
				_last = Vector2.INF
				for k in range(1, line.size() + 1):
					var a: Vector2 = line[k - 1]
					var b: Vector2 = line[mini(k, line.size() - 1)]
					for f in 6:
						_stroke(a.lerp(b, f / 6.0), view_rect.size / 2.0)
			_drag_end(Vector2.ZERO)
			await get_tree().create_timer(2.0).timeout
		print("guía terminada: paso ", paso, " · en la mano ", TOOLS[tool].id, " · zoom ", _zoom)
		return
	if mode == 8:  # resuelve solo el desafío en curso (--desafio=<0-3>), objetivo por objetivo, y lo termina
		await get_tree().create_timer(1.6).timeout
		for o: Dictionary in desafio.pedido:
			match String(o.tipo):
				"zona":
					_select_tool(int(o.tool))
					_select_swatch(swatch_row.get_child(int(o.idx)))
					for line in _zone_lines(o.zona):
						_last = Vector2.INF
						for k in range(1, line.size() + 1):
							var a: Vector2 = line[k - 1]
							var b: Vector2 = line[mini(k, line.size() - 1)]
							for f in 6:
								_stroke(a.lerp(b, f / 6.0), view_rect.size / 2.0)
				"accesorio":
					_select_tool(8)
					_toggle_accessory(o.item)
				"sticker":
					_select_tool(6)
					_select_swatch(swatch_row.get_child((TOOLS[6].items as Array).find(o.item)))
					deco_paint.add({"kind": "sticker", "id": sticker, "p": Vector2(190, 196), "r": TOOLS[6].size})
					stickers_n[sticker] = int(stickers_n.get(sticker, 0)) + 1
					_flush()
				"ropa":
					tray._on_tab("ropa")
					tray._on_look(o.look)
			_drag_end(Vector2.ZERO)
			await get_tree().create_timer(1.3).timeout
		print("desafío resuelto por el piloto: cumplidos ", desafio._revisar(), " de ", desafio.pedido.size(),
			" · quedan ", snappedf(desafio.tiempo, 0.1), " s")
		if not Game.args.has("modos"):
			_on_lista()
		return
	if mode == 7:  # los labios enteros de un solo color (el violeta): para mirar la boca pintada al hablar (--talk)
		_select_tool(0)
		_select_swatch(swatch_row.get_child(4))
		for line in _zone_lines("labios"):
			_last = Vector2.INF
			for q: Vector2 in line:
				_stroke(q, view_rect.size / 2.0)
		await get_tree().create_timer(0.3).timeout
		return
	if mode == 6:  # la tiza verde pasada por encima de los dos ojos, como un dedo que se va del pelo: sobre la línea
		# de pestañas no tiene que quedar nada de su color (comparte la capa con el delineador)
		_select_tool(7)
		_select_swatch(swatch_row.get_child(7))
		for e: Array in rostro.get("centro_ojos", [[415, 292], [562, 292]]):
			for dy in [-34, -24, -14, -4, 6]:
				_last = Vector2.INF
				for dx in range(-64, 65, 4):
					_stroke(Vector2(float(e[0]) + dx, float(e[1]) + dy) / 2.0, view_rect.size / 2.0)
		await get_tree().create_timer(0.5).timeout
		return
	if mode == 5:  # la solapa Ropa, como con los dedos: la abre (cuerpo entero), se pone looks si hay, y vuelve
		tray._on_tab("ropa")
		await get_tree().create_timer(1.2).timeout
		print("ropa: solapa ", tray.tab, " · herramienta ", TOOLS[tool].id, " · zoom ", _zoom,
			" · ancho a la vista ", snappedf(_eff_size, 0.001))
		var ids: Array = (load(ROPA + "looks.json").data as Dictionary).get("orden", [])
		for id: String in (ids + [ids[0], ""] if ids.size() > 1 else []):
			tray._on_look(id)
			await get_tree().create_timer(1.4).timeout
			var piezas := 0 if _prenda == null else _prenda.find_children("*", "MeshInstance3D", true, false).size()
			print("look ", id if id != "" else "(la ropa de siempre)", ": piezas puestas ", piezas,
				" · triángulos del cuerpo ", (tiny_mesh.mesh as ArrayMesh).surface_get_array_index_len(0) / 3,
				" · vértices con sombra de la ropa ", _con_sombra(id),
				" · sin remera ", tiny_mat.get_shader_parameter("sin_remera"),
				" · en la bandeja: ", tray._look, " · zoom ", _zoom)
		tray._on_tab("maquillaje")
		await get_tree().create_timer(0.6).timeout
		print("de vuelta en maquillaje: solapa ", tray.tab, " · herramienta ", TOOLS[tool].id, " · zoom ", _zoom)
		return
	# herramienta -> trazos (px de las texturas de pintura) y color: los productos de la cara recorren su zona
	# (sirve para cualquier modelo); la tiza, dos pasadas a los costados del pelo.
	var strokes := {7: [[[Vector2(90, 300), Vector2(70, 420)], [Vector2(440, 300), Vector2(460, 420)]], 1]}
	for i in [0, 1, 2, 3, 4]:
		strokes[i] = [_zone_lines(TOOLS[i].zona), 0]
	if mode == 4:  # todo el pelo con tiza (se termina solo: tiene que quedar teñido también el que de frente no se ve)
		strokes[7] = [_zone_lines("tiza"), 1]
	for i in [0, 1, 2, 3, 4, 7]:
		_select_tool(i)
		_select_swatch(swatch_row.get_child(strokes[i][1]))
		for line in strokes[i][0]:
			_last = Vector2.INF
			for k in range(1, line.size() + 1):
				var a: Vector2 = line[k - 1]
				var b: Vector2 = line[mini(k, line.size() - 1)]
				for f in 6:
					_stroke(a.lerp(b, f / 6.0), view_rect.size / 2.0)
		await get_tree().create_timer(0.8).timeout
	_select_tool(6)
	for q in [Vector2(190, 196), Vector2(306, 192)]:
		deco_paint.add({"kind": "sticker", "id": sticker, "p": q, "r": TOOLS[6].size})
	_select_tool(5)
	_last = Vector2.INF
	for q in [Vector2(320, 100), Vector2(340, 110), Vector2(360, 100)]:
		_stroke(q, view_rect.size / 2.0)
	_toggle_accessory("corona")
	_drag_end(Vector2.ZERO)
	_select_tool(0)  # (termina como empezó, con el labial y la repisa de la boca: las capturas se comparan entre sí)


## Para el autoplay: líneas horizontales (px de las texturas de pintura) por adentro de la zona, cada 2 celdas
## (o cada `cada`).
func _zone_lines(zona: String, cada := 2) -> Array:
	var w := PAINT.x / CELL
	var h := PAINT.y / CELL
	var cells: PackedByteArray = zone_cells[zona]
	var lines := []
	for y in range(0, h, cada):
		var line: Array[Vector2] = []
		for x in w + 1:
			if x < w and cells[y * w + x] == 1:
				line.append(Vector2(x + 0.5, y + 0.5) * CELL)
			elif not line.is_empty():
				lines.append(line)
				line = []
	return lines


## Los mechones que tiñe el piloto que graba (--autoplay=14), en orden: [lado (0 = izquierda de la imagen, 1 = derecha,
## -1 = la coronilla), por dónde baja (0 = el borde de afuera del pelo, 1 = junto a la cara), hasta qué parte del largo,
## qué color de la paleta]. Desparejo a propósito: unos llegan a las puntas y otros no, y queda rubio entre uno y otro.
const PILOTO_MECHONES := [[0, 0.5, 1.0, 1], [1, 0.45, 1.0, 1], [-1, 0.0, 1.0, 1], [0, 0.9, 0.8, 0], [1, 0.12, 0.62, 0],
	[1, 0.92, 0.7, 1]]


## Un trazo del piloto que graba: recorre la línea (px de las texturas de pintura) a `vel` px por segundo, con el cursor
## del producto encima, pintando como con el dedo. Con `suelta`, al final levanta el dedo.
func _piloto_trazo(linea: PackedVector2Array, vel: float, suelta: bool) -> void:
	if linea.size() < 2:
		return
	var t: Dictionary = TOOLS[tool]
	_painting = true
	_last = Vector2.INF
	for k in range(1, linea.size()):
		var pasos := maxi(1, int(ceil(linea[k - 1].distance_to(linea[k]) / maxf(vel / 30.0, 1.0))))
		for i in pasos:
			var q := linea[k - 1].lerp(linea[k], float(i + 1) / pasos)
			var en := _en_pantalla(q)
			cursor.show_tool(t.id, _color_cursor())
			cursor.place(en)
			_stroke(q, en)
			await get_tree().process_frame
	_last = Vector2.INF
	sparkles.emitting = false
	if suelta:
		_drag_end(Vector2.ZERO)


## Las pasadas del piloto que graba por lo que falta pintar de una zona de la cara: por cada grupo de celdas (cada ojo,
## cada mejilla), de izquierda a derecha, las mismas que muestra la demostración.
func _piloto_pasadas(zona: String) -> Array:
	var w := PAINT.x / CELL
	var h := PAINT.y / CELL
	var cells: PackedByteArray = zone_cells[zona]
	var pt: PackedByteArray = painted[zona]
	var falta := PackedByteArray()
	falta.resize(w * h)
	var caja := Rect2i()
	for i in w * h:
		if cells[i] == 1 and pt[i] == 0:
			falta[i] = 1
			var en := Rect2i(i % w, i / w, 1, 1)
			caja = en if caja.size.x == 0 else caja.merge(en)
	if caja.size.x == 0:
		return []
	var grupos := _demo_grupos(falta, w, caja)
	var grande := (grupos[0] as Array).size()
	grupos = grupos.filter(func(g: Array) -> bool: return g.size() >= maxi(1, int(grande * 0.12)))
	grupos.sort_custom(func(a: Array, b: Array) -> bool: return _demo_medio_x(a) < _demo_medio_x(b))
	var pasadas: Array = []
	for g: Array in grupos:
		pasadas.append_array(_demo_pasadas(g, 2))
	return pasadas


## Un mechón para teñir: la línea que baja por el pelo de un lado de la cara siguiendo su forma (en cada fila, entre el
## borde de afuera del pelo y el de adentro, según `donde`), desde arriba hasta `hasta` de su largo. Px de pintura.
func _piloto_mechon(lado: int, donde: float, hasta: float) -> PackedVector2Array:
	var w := PAINT.x / CELL
	var h := PAINT.y / CELL
	var cells: PackedByteArray = zone_cells["tiza"]
	var eje := clampi(int(float(data.vistas.frente.eje) / 2.0 / CELL), 1, w - 1)
	var xa := 0 if lado == 0 else eje
	var xb := eje if lado == 0 else w
	var xs: Array[float] = []
	var ys: Array[int] = []
	var antes := -1.0
	for y in h:
		var mejor := Vector2i(-1, -1)  # el tramo de pelo de esta fila que sigue al de arriba (el más ancho, al empezar)
		var mejor_v := INF
		var desde := -1
		for cx in range(xa, xb + 1):
			var hay := cx < xb and cells[y * w + cx] == 1
			if hay and desde < 0:
				desde = cx
			elif not hay and desde >= 0:
				var v := -float(cx - desde) if antes < 0.0 else maxf(maxf(float(desde) - antes, antes - float(cx - 1)), 0.0)
				if v < mejor_v:
					mejor_v = v
					mejor = Vector2i(desde, cx - 1)
				desde = -1
		if mejor.x < 0 or (antes >= 0.0 and mejor_v > 6.0):
			if antes >= 0.0:
				break  # (se terminó el mechón)
			continue
		if antes < 0.0 and mejor.y - mejor.x < 5:
			continue  # (arriba de todo, una puntita: todavía no)
		var afuera := float(mejor.x if lado == 0 else mejor.y)
		var adentro := float(mejor.y if lado == 0 else mejor.x)
		var xm := lerpf(afuera, adentro, donde)
		if antes >= 0.0:
			xm = clampf(xm, antes - 1.6, antes + 1.6)
		antes = xm
		xs.append(xm)
		ys.append(y)
	var linea := PackedVector2Array()
	var n := int(xs.size() * clampf(hasta, 0.1, 1.0))
	for i in range(0, n, 3):
		var suma := 0.0  # (emparejada con las filas de al lado: una línea, no un serrucho)
		var peso := 0.0
		for v in range(maxi(0, i - 4), mini(xs.size(), i + 5)):
			suma += xs[v]
			peso += 1.0
		linea.append(Vector2(suma / peso + 0.5, float(ys[i]) + 0.5) * CELL)
	return linea


## La coronilla, para el piloto que graba: un arco por arriba de la cabeza, de un lado al otro de la raya.
func _piloto_corona() -> PackedVector2Array:
	var w := PAINT.x / CELL
	var h := PAINT.y / CELL
	var cells: PackedByteArray = zone_cells["tiza"]
	var eje := clampi(int(float(data.vistas.frente.eje) / 2.0 / CELL), 1, w - 1)
	var linea := PackedVector2Array()
	for x in range(maxi(0, eje - 20), mini(w, eje + 21), 4):
		for y in h:
			if cells[y * w + x] == 1:
				linea.append(Vector2(float(x) + 0.5, float(y) + 5.5) * CELL)
				break
	return linea


## Toca de verdad (eventos de pantalla, como un dedo): una pasada por los labios pinta una parte,
## después se termina de pintar; también prueba los botones de giro.
func _touch_test() -> void:
	var lips := Vector2(245, 212)
	if rostro.has("centro_boca"):  # px de la vista de frente -> px de pintura (la mitad)
		lips = Vector2(rostro.centro_boca[0], rostro.centro_boca[1]) / 2.0
	var best := Vector2.ZERO
	var best_d := INF
	for y in range(0, int(view_rect.size.y), 6):
		for x in range(0, int(view_rect.size.x), 6):
			var p: Variant = _face_point(Vector2(x, y))
			if p != null and p.distance_to(lips) < best_d:
				best_d = p.distance_to(lips)
				best = Vector2(x, y)
	print("labios en la pantalla: ", best, " (error ", best_d, " px)")
	_select_tool(0)
	var to_window := get_viewport().get_final_transform()
	await _send_touch(to_window * (best + Vector2(-50, 0)), true)
	for dx in [-40, -30, -20, -10, 0]:
		await _send_drag(to_window * (best + Vector2(dx, 0)))
	await _send_touch(to_window * best, false)
	print("media pasada: ", snappedf(float(painted_n["labios"]) / zone_total["labios"], 0.01), " completo: ", done["labios"])
	for dy in [-8, 0, 8]:
		await _send_touch(to_window * (best + Vector2(-60, dy)), true)
		for dx in range(-60, 61, 10):
			await _send_drag(to_window * (best + Vector2(dx, dy)))
		await _send_touch(to_window * (best + Vector2(60, dy)), false)
	await get_tree().create_timer(0.8).timeout
	print("labios pintados: ", snappedf(float(painted_n["labios"]) / zone_total["labios"], 0.01),
		" completo: ", done["labios"], " · párpados: ", painted_n["sombra"])
	# Un sticker: se apoya el dedo en la mejilla y se suelta.
	_select_tool(6)
	var cheek := best + Vector2(-90, -60)
	await _send_touch(to_window * cheek, true)
	await _send_drag(to_window * (cheek + Vector2(4, 2)))
	await _send_touch(to_window * (cheek + Vector2(4, 2)), false)
	print("sticker pegado en: ", _face_point(cheek + Vector2(4, 2)))
	# Girar como con el dedo: el botón de girar apretado 1 segundo (gira mientras dure) y después un toque corto
	# (un paso de 15 grados). Antes se espera a que la bandeja termine de acomodarse (al elegir el sticker cambia de
	# alto y el botón se mueve).
	await get_tree().create_timer(0.6).timeout
	var turn_btn: Control = tray._turn_buttons[1.0]
	var at := to_window * (turn_btn.global_position + turn_btn.size / 2.0)
	var from := _turn
	await _send_touch(at, true)
	await get_tree().create_timer(1.0).timeout
	await _send_touch(at, false)
	await get_tree().create_timer(0.3).timeout
	var held := _turn - from
	from = _turn
	await _send_touch(at, true)
	await get_tree().create_timer(0.05).timeout
	await _send_touch(at, false)
	await get_tree().create_timer(0.5).timeout
	print("giro con el botón apretado 1 s: ", snappedf(held, 0.1), "° · con un toque corto: ", snappedf(_turn - from, 0.1), "°")
	_zoom_by(1)
	await get_tree().create_timer(0.7).timeout
	print("giro: ", snappedf(_turn, 0.1), "° · zoom: ", _zoom, " (", snappedf(_cam_size, 0.01), " m)")


func _send_touch(pos: Vector2, pressed: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = 0
	e.position = pos
	e.pressed = pressed
	Input.parse_input_event(e)
	await get_tree().process_frame


func _send_drag(pos: Vector2) -> void:
	var e := InputEventScreenDrag.new()
	e.index = 0
	e.position = pos
	Input.parse_input_event(e)
	await get_tree().process_frame


## Dibuja lo nuevo en una textura de pintura (que nunca se borra sola).
class Stamps extends Node2D:
	var _items := []
	var _shown := []       # lo que ya se dibujó en este cuadro
	var _shown_frame := -1
	var _soft: Texture2D

	func _init() -> void:
		var g := Gradient.new()
		g.offsets = PackedFloat32Array([0.0, 0.6, 1.0])
		g.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0.85), Color(1, 1, 1, 0)])
		var tex := GradientTexture2D.new()
		tex.gradient = g
		tex.fill = GradientTexture2D.FILL_RADIAL
		tex.fill_from = Vector2(0.5, 0.5)
		tex.fill_to = Vector2(1.0, 0.5)
		tex.width = 64
		tex.height = 64
		_soft = tex

	func add(item: Dictionary) -> void:
		_items.append(item)

	func _draw() -> void:
		# Si en un mismo cuadro se pide dibujar dos veces (un trazo y, más tarde, el relleno de una zona), la segunda
		# vez reemplaza a la primera antes de que llegue a la textura: se repite lo de este cuadro para no perderlo.
		var frame := Engine.get_frames_drawn()
		if frame != _shown_frame:
			_shown_frame = frame
			_shown.clear()
		_shown.append_array(_items)
		_items.clear()
		for it in _shown:
			match it.kind:
				"soft":
					var r: float = it.r
					draw_texture_rect(_soft, Rect2(it.p - Vector2(r, r) / 2.0, Vector2(r, r)), false, it.color)
				"star":
					var r: float = it.r * randf_range(0.6, 1.2)
					var c: Vector2 = it.p + Vector2(randf_range(-8, 8), randf_range(-8, 8))
					var pts := PackedVector2Array()
					var spin := randf() * TAU
					for i in 8:
						pts.append(c + Vector2.from_angle(TAU * i / 8.0 + spin) * (r if i % 2 == 0 else r * 0.3))
					draw_colored_polygon(pts, it.color)
					draw_circle(c, r * 0.22, Color.WHITE)
				"sticker":
					Doodles.draw(self, it.id, it.p, it.r)
				"fill":
					draw_rect(Rect2(Vector2.ZERO, Vector2(PAINT)), it.color)


## Rellena por debajo lo que falta de una zona cuando se termina sola: dibuja la foto de la capa (como estaba) con
## rellenar.gdshader, que le suma el color donde falta; así la capa queda escrita de nuevo, entera.
class Filler extends Node2D:
	var busy := false
	var _photo: ImageTexture
	var _pending := false
	var _frame := -1  # el cuadro en el que le toca dibujar (si se redibuja en ese mismo cuadro, vuelve a hacerlo)

	func _init() -> void:
		texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST

	func fill(photo: Image, mask: Texture2D, channel: Vector4, base: float, color: Color) -> void:
		if _photo == null or _photo.get_size() != Vector2(photo.get_size()) or _photo.get_format() != photo.get_format():
			_photo = ImageTexture.create_from_image(photo)
		else:
			_photo.update(photo)
		var m := material as ShaderMaterial
		m.set_shader_parameter("zona", mask)
		m.set_shader_parameter("canal", channel)
		m.set_shader_parameter("base", base)
		m.set_shader_parameter("color", Vector3(color.r, color.g, color.b))
		_pending = true

	func _draw() -> void:
		if _pending:
			_pending = false
			_frame = Engine.get_frames_drawn()
		if _frame == Engine.get_frames_drawn():
			draw_texture_rect(_photo, Rect2(Vector2.ZERO, Vector2(PAINT)), false)


## Dibujo de un accesorio, para su textura.
class ArtNode extends Node2D:
	var id := ""
	var area := Rect2()

	func _draw() -> void:
		AccessoryArt.draw(self, id, area)


## El producto en la mano mientras se pinta (arriba del dedo, para que se vea), o el sticker que se
## va a pegar (debajo del dedo, del tamaño que va a quedar).
class ToolCursor extends Control:
	var id := "labial"
	var tint := Color.WHITE
	var sticker := ""
	var radius := 40.0

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		size = Vector2(170, 170)
		visible = false
		z_index = 10

	func show_tool(tool_id: String, color: Color) -> void:
		if tool_id != id or not color.is_equal_approx(tint) or not visible or sticker != "":
			id = tool_id
			tint = color
			sticker = ""
			visible = true
			queue_redraw()

	func show_sticker(sticker_id: String, r: float) -> void:
		sticker = sticker_id
		radius = r
		visible = true
		queue_redraw()

	func place(pos: Vector2) -> void:
		position = pos - size / 2.0 if sticker != "" else pos + Vector2(-10, -175)

	func _draw() -> void:
		if sticker != "":
			Doodles.draw(self, sticker, size / 2.0, radius)
			return
		if UI.pieza("maq_" + id) != null:  # la burbuja blanca con el producto a color, como en la bandeja
			MakeupDemo.burbuja(self, "maq_" + id, Vector2(95, 85), 62.0, tint)
			return
		draw_set_transform(Vector2(95, 85), -0.35, Vector2.ONE)
		draw_circle(Vector2.ZERO, 62, Color(1, 1, 1, 0.55), true, -1.0, true)
		IconButton.draw_icon(self, id, Vector2.ZERO, 48.0, tint)


## Pastilla para elegir color, sticker o accesorio.
class Swatch extends Button:
	var kind := "color"
	var color := Color.WHITE
	var item := ""
	var selected := false

	func _init() -> void:
		flat = true
		focus_mode = FOCUS_NONE
		custom_minimum_size = Vector2(0, 124)         # toques grandes y sin huecos: llenan la fila
		size_flags_horizontal = SIZE_EXPAND_FILL
		pressed.connect(func() -> void: Sfx.play("tap"))

	## Una pastilla de gelatina como los botones del home: el disco blanco con su sombra, el color y, encima, el
	## brillo (assets/ui/pastilla_base.png y pastilla_brillo.png, de tools/ui_kit.py). La elegida es más grande y
	## lleva un aro violeta.
	func _draw() -> void:
		var c := size / 2.0
		var lado := minf(size.x, size.y) * (0.98 if selected else 0.84)
		var r := lado / 2.0
		if selected:
			draw_arc(c, r + 5.0, 0.0, TAU, 48, UI.VIOLET, 7.0, true)
		var cuadro := Rect2(c - Vector2(r, r), Vector2(lado, lado))
		IconButton.draw_base(self, UI.pieza("pastilla_base"), cuadro)
		match kind:
			"color":
				draw_circle(c, r * 0.9, color, true, -1.0, true)
				IconButton.draw_base(self, UI.pieza("pastilla_brillo"), cuadro)
			"sticker":
				Doodles.draw(self, item, c, r * 0.62)
			"accesorio":
				var a: float = AccessoryArt.ASPECT[item]
				var half := Vector2(r * 0.82, r * 0.82 * a)
				AccessoryArt.draw(self, item, Rect2(c - half, half * 2.0))
