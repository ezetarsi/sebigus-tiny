extends Control
## Carrera: Tiny corre de espaldas a la cámara por un paseo de tres carriles; hay que cambiar de carril para
## esquivar regalos y torres de cubos, saltar las vallas y juntar moneditas hasta la llegada.
## Deslizar el dedo hacia un costado cambia de carril, hacia arriba salta y hacia abajo se agacha (Tiny se tira y se
## desliza por el piso: así pasa por debajo de lo que cruza de costado a la altura de la cabeza); también sirve un
## toque (a la izquierda, a la derecha o en el medio). Sin reloj. Hay tres vidas (pedido de Ezequiel, 24/11/2026: "Se puede chocar contra
## objetos 3 veces nomás y se puede encontrar vidas 1 vez por nivel"): cada choque gasta una (el obstáculo sale
## volando y Tiny sigue) y con el tercero la carrera termina ahí, sin susto: Tiny frena, se da vuelta y se puede
## volver a intentar. En el camino hay un corazón por carrera que devuelve una vida. Puntaje: 10 por monedita, y al
## llegar 200 más 100 por cada vida que quedó; las estrellas salen de esos puntos y el mejor de cada nivel queda
## guardado (user://carrera.cfg).
## El mundo (CarreraMundo) y Tiny (CarreraTiny) van en una vista 3D propia, con el cielo dibujado detrás.

signal listo  ## la pantalla ya está armada y dibujada (la espera el corazón de Game.heart_to)

## ("movil" = algo que viene de frente por el carril; movil_k: cuánto avanza por cada metro de Tiny, si no 0,7;
## "pasa" = algo que cruza de costado a la altura de la cabeza, sobre los tres carriles: hay que agacharse)
## vel: m/s; largo: m hasta la llegada; pausa: segundos entre una fila de obstáculos y la otra; tipos: qué filas
## salen y cuánto (ver CarreraMundo._generar); monedas: cada cuántos metros hay un grupito suelto ("cada"), cuántos
## segundos antes de un obstáculo alto termina una fila de moneditas comunes en su carril ("margen"), en qué
## parte de las vallas hay un arco para juntar saltando ("arcos") y, por cada obstáculo alto, la chance de que tenga
## moneditas difíciles (al filo: hay que salir del carril enseguida) o tramposas (si se agarran, se choca casi
## seguro): ver CarreraMundo._sembrar.
const LEVELS := [
	{"name": "Fácil", "color": UI.TURQ, "lugar": "parque", "vel": 6.0, "largo": 240.0, "pausa": 2.3, "tipos": {"uno": 5, "valla": 3, "movil": 1, "pasa": 1}, "movil_k": 0.5,
		"monedas": {"cada": 14.0, "margen": 0.6, "arcos": 0.3, "dificiles": 0.0, "trampas": 0.0}},
	{"name": "Medio", "color": UI.PINK, "lugar": "playa", "vel": 7.0, "largo": 300.0, "pausa": 1.9,
		"tipos": {"uno": 4, "dos": 3, "valla": 3, "valla3": 1, "movil": 2, "pasa": 2},
		"monedas": {"cada": 16.0, "margen": 0.55, "arcos": 0.3, "dificiles": 0.1, "trampas": 0.0}},
	{"name": "Difícil", "color": UI.VIOLET, "lugar": "dulces", "vel": 8.0, "largo": 360.0, "pausa": 1.6,
		"tipos": {"uno": 3, "dos": 4, "valla": 2, "valla3": 2, "mixto": 1, "movil": 3, "pasa": 2},
		"monedas": {"cada": 17.0, "margen": 0.5, "arcos": 0.3, "dificiles": 0.16, "trampas": 0.07}},
	{"name": "Experta", "color": UI.LILAC, "lugar": "nieve", "vel": 9.0, "largo": 430.0, "pausa": 1.35,
		"tipos": {"uno": 2, "dos": 4, "valla": 2, "valla3": 2, "mixto": 3, "movil": 3, "pasa": 3},
		"monedas": {"cada": 18.0, "margen": 0.45, "arcos": 0.3, "dificiles": 0.2, "trampas": 0.12}},
]
const VIDAS := 3               ## cuántas veces se puede chocar
## Mirar un anuncio para seguir (Ezequiel, 21/12/2026: "cuando el jugador pierde, que pueda ver un anuncio para
## retomar la carrera"). Decisiones mías, que se pueden cambiar: una sola vez por carrera; vuelve con todas las vidas
## (mirar un anuncio entero para volver con una sola y perder a los tres segundos sería un castigo); arranca de parada
## y los primeros instantes no choca. El botón solo aparece si hay un anuncio listo (Anuncios.hay()).
const VIDAS_AL_SEGUIR := VIDAS
const SEGUIR_INMUNE := 1.6     ## segundos sin chocar al retomar
const PUNTOS_MONEDA := 10
const PUNTOS_LLEGAR := 200
const PUNTOS_VIDA := 100       ## por cada vida que queda al llegar
const PUNTOS_TRES_VIDAS := 200 ## de premio por llegar sin haber perdido ninguna (Ezequiel, 30/11/2026: "bonus por 3 vidas")
const PUNTOS_PUESTO := 150     ## modo libre: por cada puesto de control que se pasa
const LIBRE_TRAMO := 168.0     ## modo libre: metros entre un puesto de control y el otro (múltiplo del largo de un tramo del piso: el lugar cambia justo en el arco)
const LIBRE_LUGARES := ["parque", "playa", "dulces", "bosque", "mar", "nieve", "pop"]  ## modo libre: el lugar de cada vuelta, en ronda
const PUNTOS_VIDA_DE_MAS := 50 ## el corazón del camino, si ya se tenían las tres
## Los rollers (Ezequiel, 21/12/2026: "agreguemos rollers como un objeto que nos podemos encontrar en el juego de
## carrera, y que duplique los puntos pero que tiny vaya mucho más rápido", "y con un efecto de velocidad, hay que
## animarla andando en rollers"). Un par de rollers por carrera en el camino (CarreraMundo); al juntarlos Tiny se los
## pone y patina (CarreraTiny.rollers). Lo demás es decisión mía, y se puede cambiar: duran ROLLERS_DURA segundos (un
## aro alrededor del "x2" se va vaciando, sin números); va ROLLERS_VEL veces más rápido, sin pasar de ROLLERS_VEL_MAX
## m/s; cada monedita cuenta por ROLLERS_VALE (también el corazón que sobra); chocar cuesta una vida como siempre y
## los rollers siguen puestos; se los saca al llegar o al quedarse sin vidas. Prueba: --rollers (los pone a los 14 m,
## en el carril del medio) y --rollers=<segundos> (además, cuánto duran).
const ROLLERS_DURA := 8.0
const ROLLERS_VEL := 1.5
const ROLLERS_VEL_MAX := 13.5
const ROLLERS_VALE := 2
const ESTRELLAS := [0.55, 0.8] ## parte del puntaje "ideal" (todas las moneditas que no son trampa, sin chocar) para la 2ª y la 3ª
const RECORDS := "user://carrera.cfg"  ## el mejor puntaje y las estrellas de cada nivel
const ANCHO_NIVELES := 878.0   ## ancho del cartel de niveles por dentro: dos fichas, o la fila de conjuntos
## Desde qué error en pantalla (px) un modelo pasa a su versión más liviana (los niveles de detalle que Godot arma al
## importar los modelos de los lugares). Con 1 (lo de fábrica) casi no cambia nada; con 4 lo lejano se dibuja con
## bastante menos triángulos y de cerca no se nota (en el celular: 21,5 ms con 2,5 y 18,6 con 6, el Parque). Prueba: --lod=<px>.
const LOD_PX := 4.0
const PIXELS_3D := 2500000.0   ## cuántos pixeles pinta como mucho la vista 3D (como en el Maquillaje)
const DESLIZ := 55.0           ## px de diseño que se tiene que mover el dedo para que cuente como deslizar
## Un deslizamiento = un movimiento (Ezequiel, 21/12/2026: "Hoy un swipe la hace mover 2 carriles al mismo tiempo
## casi, es muy sensible, debería ser o un carril a la vez o ser muuy largo el swipe para que se mueva 2 carriles").
## Antes cada 55 px contaban otro paso: un gesto normal del dedo (2 o 3 cm) eran varios. Ahora, sin levantar el dedo,
## el segundo movimiento pide además todo esto (un tercio largo del ancho de la pantalla: unos 2,6 cm en su celular).
const DESLIZ_OTRO := 400.0
## Hacia dónde está el sol de verdad (el de la playa): como el que usan los shaders de Tiny y del parque
## (-0.42, 0.78, 0.46), pero más de costado, así las sombras caen al lado de cada cosa y se ven.
## (21/12/2026: más alto que antes, que era (-0.62, 0.7, 0.36): la sombra de Tiny quedaba larga y lejos de sus pies,
## tapando el carril de al lado; ahora mide algo menos de un metro y sale pegada a ella.)
const SOL_PLAYA := Vector3(-0.5, 0.84, 0.22)
const CAM_CORRE := [Vector3(0, 2.5, 4.1), Vector3(0, 0.8, -5.9)]   ## dónde está la cámara y adónde mira, corriendo
const CAM_FIN := [Vector3(0, 1.45, 3.5), Vector3(0, 0.05, 0.0)]     ## en el festejo: más cerca, con Tiny arriba

enum Estado { ELEGIR, LARGADA, CORRIENDO, LLEGANDO, SIN_VIDAS, FIN }

var level := 0
var estado := Estado.ELEGIR
var dist := 0.0       ## metros corridos
var vel := 0.0        ## m/s en este momento
var monedas := 0
var choques := 0
var vidas := VIDAS
var extra := 0        ## puntos que no vienen de las moneditas (el corazón del camino cuando sobra)
var llego := false
## El modo libre (Ezequiel, 30/11/2026: "se juega hasta que se pierde y cada "vuelta" o cada checkpoint por así
## decirlo, aumenta la dificultad"): no hay llegada; cada LIBRE_TRAMO metros hay un puesto de control (un arco como el
## de la llegada) y de ahí en más se corre más rápido y con filas más seguidas y más difíciles (_nivel_libre).
var libre := false
var vuelta := 0       ## puestos de control pasados
var _nivel := {}      ## con qué se está corriendo: el nivel elegido o, en el modo libre, el de esta vuelta
var _puesto := 0.0    ## dónde está el próximo puesto de control (modo libre)
var _vuelta_desde := 0.0
var _vel_libre := 0.0

var view: SubViewport
var view_rect: TextureRect
var camara: Camera3D
var mundo: CarreraMundo
var cielo: Cielo
var sol: DirectionalLight3D  ## el sol con sombras de verdad: solo se prende en los lugares que lo usan (la playa)
var tiny: CarreraTiny
var contador: Contador
var avance: Avance
var pista: Pista
var level_panel: Overlay
var fin_panel: Control
var fin_estrellas: Estrellas
var fin_monedas: Label
var fin_sigue: IconButton  ## "el nivel que sigue": no va en el último (repetiría el mismo) ni si no se llegó
var fin_seguir: IconButton ## "mirar un anuncio y seguir": solo sin vidas, una vez por carrera y si hay anuncio
var _siguio := false       ## ya se retomó esta carrera con un anuncio
var _viendo := false       ## hay un anuncio en pantalla
var _rollers := 0.0        ## segundos que quedan con los rollers puestos
var _rollers_v := 0.0      ## de 0 a 1: cuánto del envión de los rollers (entra y sale de a poco)
var multi: Multi           ## el "x2" con el aro que se va vaciando
var rapido: Rapido         ## las rayitas de velocidad
var vidas_ui: Vidas
var fin_vidas: Vidas
var fin_puntos: Label
var fin_record: Label
var fin_corona: Corona
var fin_bonus: Label       ## "+200": el premio por llegar con las tres vidas
var fin_vueltas: Control   ## modo libre: en vez de las estrellas, la bandera con cuántos puestos de control se pasaron
var fin_vueltas_n: Label
var vueltas_ui: Contador   ## modo libre: la bandera con los puestos pasados, debajo de las moneditas
var ficha_libre: Button
## La carrera del día (ver Recompensas): la ficha "Hoy" del cartel de niveles. El recorrido es el mismo para todos
## ese día (la semilla sale de la fecha), en el lugar que toca ese día, con las medidas del nivel DEL_DIA_NIVEL.
## Terminarla (se llegue o no) da un sobre de figuritas, una vez por día. No deja récords ni va a las tablas.
const DEL_DIA_NIVEL := 1
var ficha_dia: Button
var del_dia := false          ## se está corriendo la carrera del día
var _pide_del_dia := false
var _sobre_ganado := false    ## en esta carrera se ganó el sobre del día
var fin_sobre: TextureRect    ## el sobre ganado, en el cartel del final

var _t := 0.0          ## segundos en el estado actual
var _freno := 1.0      ## después de un choque corre más despacio un momento
var _inmune := 0.0
var _racha := 0
var _quiere_saltar := 0.0
var _quiere_agachar := 0.0
var _agachadas := 0    ## cuántas veces se agachó en esta carrera (las primeras, una flecha avisa cuándo)
var _dedo := Vector2.ZERO
var _dedo_abajo := false
var _deslizo := false
var _pasos := 0         ## movimientos hechos en este gesto (sin levantar el dedo)
var _hilo_ok := false  ## ya se pueden armar los lugares en el otro hilo (la pantalla ya entró)
var _tarea_tiny := -1  ## la tarea que arma a Tiny en otro hilo al entrar (-1 = ninguna)
var _cargando_nivel := false  ## se eligió un nivel y se están cargando los modelos de su lugar (el cartel sigue en pantalla)
var _espera: Control   ## el corazón que late mientras tanto
var _tiny_lista := false  ## Tiny ya está armada, vestida y en la vista
var _piloto := 0       ## --autoplay: 1 esquiva y salta solo; 2 no hace nada (se queda sin vidas); 3 prueba los gestos; 4 va a las moneditas sin mirar
var _records := ConfigFile.new()
var _mini_modo := false  ## sacando una miniatura (--mini): la cámara y la vista quedan como las puso _sacar_mini
var _mini: Array[MiniEstrellas] = []
var _cartas: Array[SkinCarta] = []
var _cartas_scroll: ScrollContainer
var _piloto_t := 0.0
var _cam_x := 0.0
var _niebla := Color("ffdfe4")
var _niebla_cerca := Vector2(36.0, 80.0)
var _niebla_tw: Tween
var _aire: CPUParticles3D  ## lo que flota en el aire del lugar (copos, luciérnagas, burbujas...)
var _aire_cual := ""
var _prepara_t := 0.0      ## cuenta para ir armando los lugares de a uno con el cartel de niveles en pantalla
var _cam_fin := 0.0    ## de 0 (corriendo) a 1 (festejo)
var _tiembla := 0.0
var _cuenta_t := 0.0   ## (prueba, --cuenta) segundos desde la última vez que se escribió cuánto se dibuja


## La pantalla se arma en pasos, de a un cuadro, y Tiny en otro hilo: armado todo de un saque, el corazón de la
## entrada se quedaba quieto un segundo en el celular (927 ms, medido el 11/12/2026: un tercio, armar las mallas del
## parque; otro tercio, cargar el conjunto elegido; el resto, crear a Tiny y los carteles).
func _ready() -> void:
	Game.mark("carrera: empieza")
	Anuncios.arrancar()  # (la red de anuncios se inicia recién acá, y deja uno cargándose para el final de la carrera)
	set_process(false)  # (hasta que Tiny esté en la vista: ver _armar_tiny)
	cielo = Cielo.new()
	add_child(cielo)
	_records.load(RECORDS)  # (si todavía no existe, queda vacío)
	tiny = CarreraTiny.new()
	var conjunto := _skin_elegida()
	tiny.precargar(conjunto, true)  # (lo que no trajo ya el corazón, Game.de_paso, se carga en otro hilo desde ahora)
	_build_view()
	Game.mark("  vista y mundo")
	_armar_tiny(conjunto, mundo.mat_sombra)  # (sigue por su cuenta mientras acá se arma lo demás)
	await get_tree().process_frame
	_build_aire()
	_build_hud()
	Game.mark("  aire, sol y marcador")
	await get_tree().process_frame
	_build_level_panel(conjunto)
	_build_fin_panel()
	UI.volver(self)  # (al final: queda por encima del cartel de niveles y del cartel del final)
	Game.mark("  carteles")
	await get_tree().process_frame
	mundo.preparar_lugar("parque")  # (el lugar del cartel de niveles y de Fácil: en su propio cuadro)
	Game.mark("  parque")
	while not _tiny_lista:
		await get_tree().process_frame
	Game.mark("  Tiny")
	set_process(true)
	_piloto = int(Game.args.get("autoplay", "0"))
	if _piloto == 3:
		_probar_dedo()
	elif _piloto == 5:
		_probar_skins()
	if Game.args.has("piezas"):
		_sacar_piezas()
	elif Game.args.has("mini"):
		_sacar_mini()
	elif String(Game.args.get("level", "")) == "hoy":  # prueba: la carrera del día
		start_del_dia.call_deferred()
	elif Game.args.has("level"):
		start_level.call_deferred(clampi(int(Game.args["level"]), 0, LEVELS.size()))  # (el que sigue al último: libre)
	else:
		mundo.preparar(LEVELS[0], 1)
		Sfx.ambiente("parque")  # (detrás del cartel de niveles se ve el parque)
		level_panel.open.call_deferred()
		_mostrar_carta.call_deferred()
		if Game.args.has("elige"):
			# prueba: elige ese nivel desde el cartel a los tantos segundos (el camino de verdad: con los lugares
			# armándose en el otro hilo); --elige=4,1 es el modo libre al segundo de aparecer el cartel
			var p := String(Game.args["elige"]).split(",")
			get_tree().create_timer(float(p[1]) if p.size() > 1 else 2.5).timeout.connect(
					start_level.bind(clampi(int(p[0]), 0, LEVELS.size())))
	Game.mark("carrera: armada")
	if Game.args.has("shot") and Game.args.has("vista3d"):
		# prueba: guarda aparte la vista 3D sola, al tamaño pedido (para mirarla como se ve en el celular)
		get_tree().create_timer(float(Game.args.get("wait", "2")) - 0.05).timeout.connect(func() -> void:
			view.get_texture().get_image().save_png(String(Game.args["shot"]).get_basename() + "_3d.png"))
	# (unos cuadros después: Game.heart_to se engancha a la señal recién cuando la pantalla ya entró, y así lo
	# primero que se dibuja, que en el celular traba, pasa con el telón cerrado)
	for i in 4:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	listo.emit()
	# (los modelos de la playa ya no se piden acá: como los de Dulces y Nieve, recién cuando se va a correr ahí)
	_hilo_ok = true  # (y los demás lugares se arman en otro hilo, desde el cartel de niveles: ver ELEGIR)


func _build_view() -> void:
	view = SubViewport.new()
	view.transparent_bg = true
	view.own_world_3d = true
	view.msaa_3d = Viewport.MSAA_2X
	view.mesh_lod_threshold = float(Game.args.get("lod", LOD_PX))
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
	view_rect.mouse_filter = MOUSE_FILTER_STOP
	view_rect.gui_input.connect(_on_input)
	view_rect.resized.connect(_fit_view)
	add_child(view_rect)
	mundo = CarreraMundo.new()
	view.add_child(mundo)
	mundo.set_niebla(CarreraMundo.LUGARES["parque"].niebla)


## Lo que flota en el aire, el sol y la cámara (un cuadro después de la vista: ver _ready).
func _build_aire() -> void:
	# Lo que flota en el aire (ver _aire_de): puntitos redondos y suaves, siempre de cara a la cámara.
	_aire = CPUParticles3D.new()
	_aire.emitting = false
	_aire.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_aire.direction = Vector3(0, 0, 1)
	_aire.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var punto := GradientTexture2D.new()
	punto.fill = GradientTexture2D.FILL_RADIAL
	punto.fill_from = Vector2(0.5, 0.5)
	punto.fill_to = Vector2(1.0, 0.5)
	punto.width = 48
	punto.height = 48
	var degrade := Gradient.new()
	degrade.set_color(0, Color(1, 1, 1, 1))
	degrade.set_color(1, Color(1, 1, 1, 0))
	degrade.add_point(0.45, Color(1, 1, 1, 0.75))
	punto.gradient = degrade
	var cuadro := QuadMesh.new()
	cuadro.size = Vector2(0.14, 0.14)
	var mat_aire := StandardMaterial3D.new()
	mat_aire.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat_aire.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat_aire.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	mat_aire.billboard_keep_scale = true
	mat_aire.vertex_color_use_as_albedo = true
	mat_aire.albedo_texture = punto
	cuadro.material = mat_aire
	_aire.mesh = cuadro
	view.add_child(_aire)
	# El sol: una luz de verdad, con sombras, para los lugares que la usan. Apagada no cuesta nada.
	sol = DirectionalLight3D.new()
	sol.light_color = Color("fff4e0")
	sol.shadow_enabled = "sombras" not in String(Game.args.get("sin", ""))
	sol.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	# (el mapa cubre 28 m, eran 38: en el celular el mapa volvió a 2048 px, ver project.godot)
	# (21/12/2026: el mapa de sombras cubre menos metros, así cada sombra tiene más detalle; menos desenfoque y menos
	# corrimiento, para que no se coma los brazos y las piernas. El tamaño del mapa y el filtro son ajustes del
	# proyecto: ver project.godot, [rendering].)
	sol.directional_shadow_max_distance = 28.0
	sol.directional_shadow_fade_start = 0.8
	sol.shadow_bias = 0.05
	sol.shadow_normal_bias = 0.9
	sol.shadow_blur = 0.9
	sol.visible = false
	# prueba: --sombras=<tamaño del mapa>,<filtro 0-5> pone esos ajustes de sombra del motor. En el celular Godot usa
	# otros que en la PC (ver project.godot): --sombras=2048,0 muestra en la PC lo que se veía en el celular hasta la
	# 0.26.3 (mapa de 2048 px y filtro duro).
	# Con ",antes" al final (--sombras=2048,0,antes), además, todo lo demás como era: el sol más bajo, la sombra
	# clara sobre el piso y sin la sombra de apoyo de Tiny. Sirve para comparar en el mismo celular y con la misma build.
	if Game.args.has("sombras"):
		var ps := String(Game.args["sombras"]).split(",")
		RenderingServer.directional_shadow_atlas_set_size(int(ps[0]), true)
		RenderingServer.directional_soft_shadow_filter_set_quality((int(ps[1]) if ps.size() > 1 else 0) as RenderingServer.ShadowQuality)
	view.add_child(sol)
	sol.look_at_from_position(Vector3.ZERO, -SOL_PLAYA)
	if String(Game.args.get("sombras", "")).ends_with("antes"):  # prueba: el sol y sus sombras como hasta la 0.26.3
		sol.directional_shadow_max_distance = 38.0
		sol.shadow_bias = 0.06
		sol.shadow_normal_bias = 1.2
		sol.shadow_blur = 1.2
		sol.look_at_from_position(Vector3.ZERO, -Vector3(-0.62, 0.7, 0.36))
	camara = Camera3D.new()
	camara.keep_aspect = Camera3D.KEEP_WIDTH  # el ancho que se ve es siempre el mismo: los tres carriles
	camara.fov = 38.0
	camara.near = 0.3
	camara.far = 150.0
	view.add_child(camara)
	_apply_camera()
	_fit_view.call_deferred()


## Tiny, al entrar: cuando terminó de cargarse lo suyo (casi siempre ya lo trajo el corazón), se la arma y se la
## viste en otro hilo, fuera del árbol (crear el esqueleto, las piezas y los materiales lleva décimas de segundo), y
## recién armada se la cuelga de la vista. Nunca se espera trabado a ese hilo: se lo mira de a un cuadro.
## (Prueba: --sin=hilo la arma en el hilo del juego, como antes.)
func _armar_tiny(conjunto: String, sombra: Material) -> void:
	while tiny.cargando():
		await get_tree().process_frame
	tiny.retirar()
	if "hilo" in String(Game.args.get("sin", "")):
		_armar_fuera(conjunto, sombra)
	else:
		_tarea_tiny = WorkerThreadPool.add_task(_armar_fuera.bind(conjunto, sombra), false, "Tiny de la Carrera")
		while not WorkerThreadPool.is_task_completed(_tarea_tiny):
			await get_tree().process_frame
		WorkerThreadPool.wait_for_task_completion(_tarea_tiny)
		_tarea_tiny = -1
	view.add_child(tiny)
	tiny.despejar()
	Game.de_paso.clear()  # (lo que trajo el corazón para entrar ya está puesto)
	_tiny_lista = true


## Lo pesado: corre en otro hilo, con Tiny todavía fuera del árbol (no toca nada de esta pantalla).
func _armar_fuera(conjunto: String, sombra: Material) -> void:
	tiny.armar(sombra)
	tiny.vestir(conjunto)


func _exit_tree() -> void:
	Sfx.ambiente("")  # (el sonido de fondo del lugar se va con la Carrera)
	# (se sale con Tiny a medio cargar o a medio armar: se espera, con tope, a que el otro hilo termine,
	# atendiéndole mientras tanto lo que le pida a la placa de video, y se la libera: todavía no colgaba de nada.
	# En el juego no pasa: se entra con el corazón, con todo cargado, y hasta que el telón se abre no se puede
	# salir; pasa en las pruebas que cierran enseguida)
	var tope := Time.get_ticks_msec() + 4000
	while tiny != null and _tarea_tiny == -1 and not _tiny_lista and tiny.cargando() and Time.get_ticks_msec() < tope:
		RenderingServer.force_sync()
		OS.delay_msec(2)
	if _tarea_tiny != -1:
		while not WorkerThreadPool.is_task_completed(_tarea_tiny) and Time.get_ticks_msec() < tope:
			RenderingServer.force_sync()
			OS.delay_msec(2)
		if WorkerThreadPool.is_task_completed(_tarea_tiny):
			WorkerThreadPool.wait_for_task_completion(_tarea_tiny)
			_tarea_tiny = -1
	if tiny != null and not tiny.is_inside_tree() and _tarea_tiny == -1:
		tiny.soltar()
		tiny.free()
		tiny = null


## El conjunto con el que arranca: el de la prueba (--skin=<id>), el último que se eligió (si todavía se ofrece: la
## ropa blanca de base ya no) o el primero de la lista.
func _skin_elegida() -> String:
	return tiny.conjunto_para(String(_records.get_value("carrera", "skin", "")), String(Game.args.get("skin", "")))


## Solo para armar el juego (--skin=<id> --mini=<png>): guarda la miniatura de ese conjunto, Tiny de frente sobre
## transparente, tal como se ve en el juego, y cierra. Las usa el selector de conjuntos.
func _sacar_mini() -> void:
	_mini_modo = true
	mundo.visible = false
	tiny.posar(float(Game.args.get("gira", "0")))  # (--gira=<grados>: de costado o de espaldas, para revisar un conjunto)
	if Game.args.has("rollers"):  # (prueba: con los rollers puestos; la cámara, en los pies)
		tiny.rollers(true)
	tiny.get_child(1).visible = false  # (su sombra)
	view.size = Vector2i(360, 640)
	view.scaling_3d_scale = 1.0
	view.msaa_3d = Viewport.MSAA_4X
	camara.fov = 14.0
	camara.position = Vector3(0, 0.83, 4.3)
	camara.look_at(Vector3(0, 0.83, 0))
	if Game.args.has("rollers"):
		camara.position = Vector3(0, 0.34, 2.5)
		camara.look_at(Vector3(0, 0.3, 0))
	for i in 20:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	view.get_texture().get_image().save_png(String(Game.args["mini"]))
	get_tree().quit()


## Solo para armar comparaciones (--piezas=<lugar>,<carpeta>): guarda una imagen de cada pieza de ese lugar, con la
## armada a mano a la izquierda y el modelo de Meshy a la derecha, a la misma escala y con la luz del lugar, y cierra.
func _sacar_piezas() -> void:
	_mini_modo = true
	var p := String(Game.args["piezas"]).split(",", true, 1)
	var cual := p[0]
	var carpeta := p[1] if p.size() > 1 else "user://"
	mundo.pedir_modelos([cual])
	while not mundo.modelos_listos():
		await get_tree().process_frame
	var l: CarreraLugar = mundo.lugares.get(cual)
	if l == null:
		print("piezas: no hay un lugar con luz que se llame ", cual)
		get_tree().quit()
		return
	_ambiente(cual, 0.0)
	mundo.visible = false
	tiny.visible = false
	_aire.visible = false
	sol.visible = true
	sol.look_at_from_position(Vector3.ZERO, -Vector3(-0.45, 0.8, 0.7))
	for m in l.mats:  # (lo que nada o cruza el cielo se queda en su lugar; sin la curva del camino)
		m.set_shader_parameter("rango", 0.0)
		m.set_shader_parameter("curva", Vector2.ZERO)
		m.set_shader_parameter("niebla_desde", 900.0)
		m.set_shader_parameter("niebla_hasta", 1000.0)
	view.size = Vector2i(1100, 560)
	view.scaling_3d_scale = 1.0
	view.msaa_3d = Viewport.MSAA_4X
	camara.fov = 22.0
	var pares := l.pares()
	for nombre: String in pares:
		var mallas: Array = pares[nombre]
		var ancho := 0.1
		var arriba := 0.1
		var abajo := 0.0
		for malla: Mesh in mallas:
			var caja := malla.get_aabb()
			ancho = maxf(ancho, maxf(caja.size.x, caja.size.z))
			arriba = maxf(arriba, caja.end.y)
			abajo = minf(abajo, caja.position.y)
		var nodos: Array[MeshInstance3D] = []
		for k in 2:
			var malla: Mesh = mallas[k]
			var n := MeshInstance3D.new()
			n.mesh = malla
			var caja := malla.get_aabb()
			n.position = Vector3((ancho * 0.62) * (-1.0 if k == 0 else 1.0) - caja.get_center().x, 0, -caja.get_center().z)
			n.extra_cull_margin = 30.0
			view.add_child(n)
			nodos.append(n)
		var medio := Vector3(0, (arriba + abajo) / 2.0, 0)
		# (la cámara mide su ángulo a lo ancho: lejos lo justo para que entren las dos, a lo ancho y a lo alto)
		var medio_ang := tan(deg_to_rad(camara.fov * 0.5))
		var a_lo_ancho := (ancho * 2.75) * 0.5 / medio_ang
		var a_lo_alto := (arriba - abajo + ancho * 0.3) * 1.06 * 0.5 / (medio_ang * float(view.size.y) / float(view.size.x))
		camara.position = medio + Vector3(0.28, 0.3, 1.0).normalized() * maxf(maxf(a_lo_ancho, a_lo_alto), 1.5)
		camara.look_at(medio)
		for i in 3:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		view.get_texture().get_image().save_png(carpeta.path_join("%s_%s.png" % [cual, nombre]))
		for n in nodos:
			n.queue_free()
	print("piezas: ", cual, ", ", pares.size(), " comparadas")
	get_tree().quit()


## La vista 3D se dibuja a la resolución real de la pantalla (hasta PIXELS_3D; más que eso, un poco más chica).
func _fit_view() -> void:
	if view_rect.size.x < 2.0 or _mini_modo:
		return
	var screen := Game.px_reales(self)  # px de diseño -> px reales
	if Game.args.has("vista3d"):  # prueba: la vista 3D con ese ancho en px (el del celular: 1220), ver _ready
		screen = float(Game.args["vista3d"]) / view_rect.size.x
	view.size = Vector2i((view_rect.size * screen).round())
	if not Game.args.has("escala"):
		view.scaling_3d_scale = clampf(sqrt(PIXELS_3D / maxf(float(view.size.x) * float(view.size.y), 1.0)), 0.75, 1.0)


func _apply_camera() -> void:
	if _mini_modo:
		return
	var k := smoothstep(0.0, 1.0, _cam_fin)
	var pos: Vector3 = (CAM_CORRE[0] as Vector3).lerp(CAM_FIN[0], k)
	var mira: Vector3 = (CAM_CORRE[1] as Vector3).lerp(CAM_FIN[1], k)
	var corre := 1.0 - k
	# (con los rollers la cámara se va un poco atrás y abre el ángulo: se siente más rápido)
	var envion := smoothstep(0.0, 1.0, _rollers_v) * corre
	pos += Vector3(0, 0.05, 0.25) * envion
	camara.fov = 38.0 + 3.5 * envion
	pos.x += _cam_x * corre
	mira.x += _cam_x * 0.8 * corre
	if _tiembla > 0.0:
		pos += Vector3(sin(_tiembla * 70.0), cos(_tiembla * 55.0), 0) * 0.06 * _tiembla
	camara.position = pos + Vector3(tiny.x * k, 0, 0)
	camara.look_at(mira + Vector3(tiny.x * k, 0, 0))


func _build_hud() -> void:
	rapido = Rapido.new()
	rapido.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(rapido)
	contador = Contador.new()
	contador.set_anchors_and_offsets_preset(PRESET_TOP_RIGHT)
	contador.offset_left = -330
	contador.offset_right = -40
	contador.offset_top = 86
	contador.offset_bottom = 204
	add_child(contador)
	vueltas_ui = Contador.new()
	vueltas_ui.pieza = "bandera"
	vueltas_ui.set_anchors_and_offsets_preset(PRESET_TOP_RIGHT)
	vueltas_ui.offset_left = -330
	vueltas_ui.offset_right = -40
	vueltas_ui.offset_top = 206
	vueltas_ui.offset_bottom = 324
	vueltas_ui.visible = false
	add_child(vueltas_ui)
	vidas_ui = Vidas.new()
	vidas_ui.anchor_left = 0.5
	vidas_ui.anchor_right = 0.5
	vidas_ui.offset_left = -170
	vidas_ui.offset_right = 170
	vidas_ui.offset_top = 92
	vidas_ui.offset_bottom = 200
	add_child(vidas_ui)
	avance = Avance.new()
	avance.anchor_left = 0.5
	avance.anchor_right = 0.5
	avance.offset_left = -250
	avance.offset_right = 250
	avance.offset_top = 250
	avance.offset_bottom = 310
	add_child(avance)
	multi = Multi.new()
	multi.anchor_left = 0.5
	multi.anchor_right = 0.5
	multi.offset_left = -90
	multi.offset_right = 90
	multi.offset_top = 326
	multi.offset_bottom = 506
	add_child(multi)
	pista = Pista.new()
	pista.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(pista)


func _build_level_panel(conjunto: String) -> void:
	level_panel = Overlay.new()
	add_child(level_panel)
	level_panel.box.add_child(UI.label("¡A correr!", 80, UI.TEXT, 18, Color.WHITE))
	# El selector de conjuntos: una tarjeta por cada uno, con Tiny vestida así (la elegida lleva borde rosa). Con
	# más de tres, la fila se desliza de costado (la tarjeta que asoma cortada avisa que hay más).
	var lista := tiny.conjuntos()
	if lista.size() > 1:
		var fila := HBoxContainer.new()
		fila.alignment = BoxContainer.ALIGNMENT_CENTER
		fila.add_theme_constant_override("separation", 12)
		_cartas_scroll = ScrollContainer.new()
		_cartas_scroll.custom_minimum_size = Vector2(ANCHO_NIVELES, 372)
		_cartas_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		_cartas_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
		_cartas_scroll.add_child(fila)
		for id: String in lista:
			var carta := SkinCarta.new()
			carta.id = id
			var mini := CarreraTiny.SKINS + id + "_mini.png"
			if ResourceLoader.exists(mini):
				carta.imagen = load(mini)
			carta.elegida = id == conjunto
			carta.candado = Premium.bloqueado("conjunto", id)
			# (con más de cuatro, la que asoma cortada avisa que la fila se desliza)
			carta.custom_minimum_size = Vector2((ANCHO_NIVELES - 36.0) / 4.0 if lista.size() <= 4 else 190.0, 360)
			carta.tocada.connect(_elegir_skin)
			fila.add_child(carta)
			_cartas.append(carta)
		if lista.size() <= 4:
			fila.custom_minimum_size.x = ANCHO_NIVELES
		level_panel.box.add_child(_cartas_scroll)
	# Una ficha por nivel, de a dos, como las miniaturas del home: las flechitas dicen cuán rápido se corre.
	var grid := UI.level_grid()
	for i in LEVELS.size():
		var lv: Dictionary = LEVELS[i]
		var flechas := Flechas.new()
		flechas.cuantas = i + 1
		var b := UI.level_tile(String(lv.name), lv.color, flechas, Vector2((ANCHO_NIVELES - 30.0) / 2.0, 292))
		b.pressed.connect(start_level.bind(i))
		var mini := MiniEstrellas.new()  # las estrellas ya ganadas en ese nivel, como una insignia arriba de la ficha
		mini.size = Vector2(190, 64)
		mini.position = Vector2((b.custom_minimum_size.x - mini.size.x) / 2.0, -30)
		b.add_child(mini)
		_mini.append(mini)
		grid.add_child(b)
	level_panel.box.add_child(grid)
	# El modo libre: una ficha a todo el ancho, con el infinito. Arriba, la coronita con su mejor puntaje.
	# Al lado, si están las figuritas del álbum, la carrera del día ("Hoy"), que da un sobre.
	var con_dia := not Recompensas.todas().is_empty()
	var ancho_modo := (ANCHO_NIVELES - 30.0) / 2.0 if con_dia else ANCHO_NIVELES
	ficha_libre = _ficha_modo("Libre", UI.YELLOW, "infinito", ancho_modo)
	ficha_libre.pressed.connect(start_level.bind(LEVELS.size()))
	if con_dia:
		var modos := HBoxContainer.new()
		modos.add_theme_constant_override("separation", 30)
		modos.add_child(ficha_libre)
		ficha_dia = _ficha_modo("Hoy", UI.GREEN, "sobre", ancho_modo)
		ficha_dia.pressed.connect(start_del_dia)
		modos.add_child(ficha_dia)
		level_panel.box.add_child(modos)
		if Game.recuerdos.get("carrera_del_dia", false):  # (se vino desde el álbum a correrla: la ficha late)
			Game.recuerdos.erase("carrera_del_dia")
			var tw := ficha_dia.create_tween().set_loops(5)
			tw.tween_property(ficha_dia, "scale", Vector2(1.07, 1.07), 0.32).set_trans(Tween.TRANS_SINE)
			tw.tween_property(ficha_dia, "scale", Vector2.ONE, 0.32).set_trans(Tween.TRANS_SINE)
	else:
		level_panel.box.add_child(ficha_libre)
	_refrescar_niveles()


## Una ficha de modo (Libre, Hoy): el dibujo a la izquierda y el nombre.
func _ficha_modo(texto: String, color: Color, pieza: String, ancho: float) -> Button:
	var b := Button.new()
	b.custom_minimum_size = Vector2(ancho, 176)
	UI.style_button(b, color, 0.0, 60)
	b.text = "       " + texto  # (el lugar del dibujo)
	var dib := TextureRect.new()
	dib.name = "Dibujo"
	dib.texture = UI.pieza(pieza)
	dib.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	dib.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	dib.mouse_filter = MOUSE_FILTER_IGNORE
	dib.position = Vector2(ancho / 2.0 - (236.0 if ancho > 500.0 else 176.0), 12)
	dib.size = Vector2(150, 150)
	b.add_child(dib)
	return b


## La carrera del día (la ficha "Hoy").
func start_del_dia() -> void:
	if _cargando_nivel:
		return
	_pide_del_dia = true
	start_level(DEL_DIA_NIVEL)


## Corre la fila de tarjetas hasta que se vea la del conjunto elegido. Se llama con el cartel ya abierto y espera a
## que la fila se acomode: llamada al armarlo, con el cartel todavía escondido, la fila no tenía medidas y no se
## corría nada (la tarjeta elegida, si era de las últimas, quedaba cortada o afuera). La cuenta va en medidas de la
## fila y no con ensure_control_visible, que usa medidas en pantalla y el cartel se está agrandando al abrirse.
func _mostrar_carta() -> void:
	if _cartas_scroll == null:
		return
	for i in 2:
		await get_tree().process_frame
	for c in _cartas:
		if c.elegida:
			var hasta := c.position.x + c.size.x + 12.0 - _cartas_scroll.size.x
			_cartas_scroll.scroll_horizontal = int(clampf(hasta, 0.0, maxf(c.position.x - 12.0, 0.0)))


func _elegir_skin(id: String) -> void:
	if Premium.bloqueado("conjunto", id):  # con candado: se abre el cartel del pase (y, si se compra, se abren todos)
		Sfx.play("pop")
		Premium.ofrecer(self, func(_compro: bool) -> void:
			for c in _cartas:
				c.candado = Premium.bloqueado("conjunto", c.id))
		return
	if id == (tiny.pedida if tiny.pedida != "" else tiny.skin):
		return
	Sfx.play("pop")
	tiny.pedir(id)  # (se carga en otro hilo y aparece cuando termina: en el celular, vestir() trababa)
	for c in _cartas:
		c.elegida = c.id == id
	_records.set_value("carrera", "skin", id)
	if _piloto == 0 and not Game.args.has("shot"):  # (las pruebas no cambian lo guardado)
		_records.save(RECORDS)


func _refrescar_niveles() -> void:
	for i in _mini.size():
		_mini[i].cuantas = int(_record(i).estrellas)
	var mejor := int(_records.get_value("records", "puntos_libre", 0))
	UI.insignia(ficha_libre, "corona", str(mejor) if mejor > 0 else "")
	if ficha_dia != null:  # la de hoy: lo que da (un sobre) o, ya corrida, el sol del día cumplido
		var hecha := Recompensas.carrera_hecha()
		(ficha_dia.get_node("Dibujo") as TextureRect).texture = UI.pieza("sol" if hecha else "sobre")
		UI.insignia(ficha_dia, "sobre", "" if hecha else "+1")


func _record(nivel: int) -> Dictionary:
	return {"puntos": int(_records.get_value("records", "puntos_%d" % nivel, 0)),
		"estrellas": int(_records.get_value("records", "estrellas_%d" % nivel, 0))}


func _guardar_record(nivel: int, puntos: int, estrellas: int) -> void:
	_records.set_value("records", "puntos_%d" % nivel, puntos)
	_records.set_value("records", "estrellas_%d" % nivel, estrellas)
	if _piloto == 0 and not Game.args.has("shot"):  # (las pruebas no dejan récords)
		_records.save(RECORDS)
	_refrescar_niveles()


## El cartel del final: abajo, para que arriba se vea a Tiny. Estrellas, lo juntado (moneditas y vidas que quedaron),
## los puntos y, con la coronita, el récord de ese nivel.
func _build_fin_panel() -> void:
	fin_panel = Control.new()
	fin_panel.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	fin_panel.mouse_filter = MOUSE_FILTER_IGNORE
	fin_panel.visible = false
	add_child(fin_panel)
	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel", Overlay.cartel(44))
	card.anchor_left = 0.5
	card.anchor_right = 0.5
	card.anchor_top = 1.0
	card.anchor_bottom = 1.0
	card.offset_left = -470
	card.offset_right = 470
	card.offset_top = -930
	card.offset_bottom = -70
	card.name = "Tarjeta"
	fin_panel.add_child(card)
	var box := VBoxContainer.new()
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	box.add_theme_constant_override("separation", 14)
	card.add_child(box)
	fin_estrellas = Estrellas.new()
	fin_estrellas.custom_minimum_size = Vector2(0, 230)
	box.add_child(fin_estrellas)
	var vueltas := HBoxContainer.new()
	vueltas.alignment = BoxContainer.ALIGNMENT_CENTER
	vueltas.add_theme_constant_override("separation", 20)
	vueltas.custom_minimum_size = Vector2(0, 230)
	vueltas.visible = false
	var bandera := TextureRect.new()
	bandera.texture = UI.pieza("bandera")
	bandera.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bandera.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	bandera.custom_minimum_size = Vector2(210, 210)
	vueltas.add_child(bandera)
	fin_vueltas_n = UI.label("0", 170, UI.VIOLET, 24, Color.WHITE)
	vueltas.add_child(fin_vueltas_n)
	box.add_child(vueltas)
	fin_vueltas = vueltas
	var fila := HBoxContainer.new()
	fila.alignment = BoxContainer.ALIGNMENT_CENTER
	fila.add_theme_constant_override("separation", 18)
	box.add_child(fila)
	var moneda := Contador.new()
	moneda.solo_moneda = true
	moneda.custom_minimum_size = Vector2(96, 96)
	fila.add_child(moneda)
	fin_monedas = UI.label("0", 84, UI.TEXT, 16, Color.WHITE)
	fila.add_child(fin_monedas)
	var aire := Control.new()
	aire.custom_minimum_size = Vector2(44, 0)
	fila.add_child(aire)
	fin_vidas = Vidas.new()
	fin_vidas.lado = 86.0
	fin_vidas.custom_minimum_size = Vector2(86.0 * VIDAS + 16.0, 96)
	fila.add_child(fin_vidas)
	fin_bonus = UI.label("+%d" % PUNTOS_TRES_VIDAS, 60, UI.YELLOW, 16, Color("e58a1a"))
	fin_bonus.visible = false
	fila.add_child(fin_bonus)
	var fila2 := HBoxContainer.new()
	fila2.alignment = BoxContainer.ALIGNMENT_CENTER
	fila2.add_theme_constant_override("separation", 16)
	box.add_child(fila2)
	fin_puntos = UI.label("0", 132, UI.PINK, 22, Color.WHITE)
	fila2.add_child(fin_puntos)
	var aire2 := Control.new()
	aire2.custom_minimum_size = Vector2(36, 0)
	fila2.add_child(aire2)
	fin_corona = Corona.new()
	fin_corona.custom_minimum_size = Vector2(92, 92)
	fila2.add_child(fin_corona)
	fin_record = UI.label("0", 64, UI.TEXT, 14, Color.WHITE)
	fila2.add_child(fin_record)
	fin_sobre = TextureRect.new()  # la carrera del día: el sobre que se ganó
	fin_sobre.texture = UI.pieza("sobre")
	fin_sobre.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	fin_sobre.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	fin_sobre.custom_minimum_size = Vector2(124, 124)
	fin_sobre.visible = false
	fila2.add_child(fin_sobre)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 40)
	box.add_child(row)
	# Mirar un anuncio y seguir: la pantalla con el triángulo de reproducir y, en la esquina, lo que se gana (un
	# corazón). Va primero; sin anuncio para mostrar, no aparece.
	fin_seguir = IconButton.make("video", UI.PINK, 190)
	fin_seguir.visible = false
	fin_seguir.pressed.connect(_pedir_seguir)
	row.add_child(fin_seguir)
	var premio := TextureRect.new()
	premio.texture = UI.pieza("corazon")
	premio.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	premio.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	premio.mouse_filter = MOUSE_FILTER_IGNORE
	premio.size = Vector2(96, 96)
	premio.position = Vector2(190 - 66, -30)
	premio.name = "Premio"
	fin_seguir.add_child(premio)
	var again := IconButton.make("replay", UI.TURQ, 190)
	again.pressed.connect(func() -> void:
		if del_dia:
			start_del_dia()
		else:
			start_level(LEVELS.size() if libre else level))
	row.add_child(again)
	fin_sigue = IconButton.make("next", UI.PINK, 190)
	fin_sigue.pressed.connect(func() -> void: start_level(mini(level + 1, LEVELS.size() - 1)))
	row.add_child(fin_sigue)
	var home := IconButton.make("home", UI.VIOLET, 190)
	home.pressed.connect(Game.go.bind("menu"))
	row.add_child(home)


func start_level(i: int) -> void:
	if _cargando_nivel:  # (ya se eligió uno y se está cargando)
		return
	tiny.terminar_pedido()  # (un conjunto recién tocado que todavía se estaba cargando)
	tiny.alistar_rollers()
	libre = i >= LEVELS.size()
	level = mini(i, LEVELS.size() - 1)
	del_dia = _pide_del_dia and not libre
	_pide_del_dia = false
	_sobre_ganado = false
	vuelta = 0
	_nivel = _nivel_libre(0) if libre else _con_lugar(LEVELS[level])
	if del_dia and not CarreraMundo.LUGARES.has(String(Game.args.get("lugar", ""))):
		_nivel = _nivel.duplicate(true)
		_nivel["lugar"] = Recompensas.lugar_del_dia()
	if libre:
		# En el modo libre se pasa por todos los lugares, pero de a uno (uno cada 168 m): acá se pide solo el
		# segundo (hace falta a los 68 m; más abajo, con los modelos) y los demás los sigue armando el otro hilo
		# mientras se corre. Armarlos todos acá antes de largar era una espera de varios segundos.
		pass
	else:
		mundo.cortar()  # (el otro hilo deja de armar lugares: el de esta carrera, si falta, se arma acá)
	# Los modelos del lugar (los de Meshy) se cargan recién ahora, en otro hilo, y solo los de este lugar: mientras
	# tanto el cartel sigue en pantalla con un corazón que late. En el modo libre, también los de la vuelta que sigue
	# (los demás se van pidiendo al pasar cada puesto).
	var hacen_falta: Array = [String(_nivel.lugar)]
	if libre:
		hacen_falta.append(String(_nivel_libre(1).lugar))
	mundo.pedir_modelos(hacen_falta)
	if not mundo.modelos_listos():
		_cargando_nivel = true
		_esperar(true)
		while not mundo.modelos_listos():
			await get_tree().process_frame
		_esperar(false)
		_cargando_nivel = false
	level_panel.close()
	fin_panel.visible = false
	# (en las pruebas la carrera es siempre la misma: las capturas se pueden comparar)
	var semilla := 20261123 + i if Game.args.has("shot") else randi()
	mundo.preparar(_nivel, Recompensas.semilla_del_dia() if del_dia else semilla)
	_ambiente(String(_nivel.lugar), 0.0)
	_puesto = mundo.largo
	_vuelta_desde = 0.0
	_vel_libre = float(_nivel.vel)
	vueltas_ui.visible = libre
	vueltas_ui.valor = 0
	dist = 0.0
	vel = 0.0
	monedas = 0
	choques = 0
	vidas = VIDAS
	vidas_ui.llenar(VIDAS)
	extra = 0
	llego = false
	_siguio = false
	_viendo = false
	_racha = 0
	_freno = 1.0
	_inmune = 0.0
	_quiere_saltar = 0.0
	_quiere_agachar = 0.0
	_agachadas = 0
	_rollers = 0.0
	_rollers_v = 0.0
	multi.ocultar(true)
	_cam_x = 0.0
	_cam_fin = 0.0
	tiny.carril = 0
	tiny.x = 0.0
	tiny.position.x = 0.0
	tiny.quieta()
	contador.valor = 0
	avance.fraccion = 0.0
	pista.mostrar()
	_estado(Estado.LARGADA)
	if Game.args.has("avanza") and not libre:  # prueba: arranca ya corrida esa cantidad de metros
		dist = float(Game.args["avanza"])


## El corazón que late sobre el cartel de niveles mientras se cargan los modelos del lugar elegido.
func _esperar(si: bool) -> void:
	if not si:
		if _espera != null:
			_espera.queue_free()
			_espera = null
		return
	_espera = Control.new()
	_espera.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_espera.mouse_filter = MOUSE_FILTER_STOP  # (mientras tanto no se toca nada)
	add_child(_espera)
	var c := TextureRect.new()
	c.texture = UI.pieza("corazon")
	c.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	c.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	c.mouse_filter = MOUSE_FILTER_IGNORE
	c.size = Vector2(220, 220)
	c.pivot_offset = c.size / 2.0
	c.position = Vector2(size.x / 2.0 - 110.0, size.y * 0.86 - 110.0)
	c.modulate.a = 0.0
	_espera.add_child(c)
	var tw := c.create_tween().set_loops()
	tw.tween_property(c, "scale", Vector2(1.18, 1.18), 0.22).set_trans(Tween.TRANS_SINE)
	tw.tween_property(c, "scale", Vector2.ONE, 0.38).set_trans(Tween.TRANS_SINE)
	c.create_tween().tween_property(c, "modulate:a", 1.0, 0.2).set_delay(0.15)  # (si carga enseguida, ni se ve)


## Modo libre: con qué se corre la vuelta `n` (0 = la primera). Arranca como Fácil y en cada puesto de control sube:
## más rápido, las filas más seguidas y, vuelta a vuelta, las filas y las moneditas de Medio, Difícil y Experta.
func _nivel_libre(n: int) -> Dictionary:
	var nivel: Dictionary = (LEVELS[mini(n, LEVELS.size() - 1)] as Dictionary).duplicate(true)
	nivel["vel"] = minf(6.0 + 0.6 * n, 12.0)
	nivel["pausa"] = maxf(2.3 * pow(0.9, n), 1.15)
	nivel["largo"] = LIBRE_TRAMO
	nivel["lugar"] = LIBRE_LUGARES[n % LIBRE_LUGARES.size()]
	return _con_lugar(nivel)


## El nivel con el lugar de la prueba, si hay (--lugar=<parque|playa>): para ver cualquier nivel en cualquier lugar.
func _con_lugar(nivel: Dictionary) -> Dictionary:
	var pedido := String(Game.args.get("lugar", ""))
	var solo := String(Game.args.get("solo", ""))  # prueba: todas las filas de ese tipo (--solo=movil)
	if not CarreraMundo.LUGARES.has(pedido) and solo == "":
		return nivel
	var copia := nivel.duplicate(true)
	if CarreraMundo.LUGARES.has(pedido):
		copia["lugar"] = pedido
	if solo != "":
		copia["tipos"] = {solo: 1}
	return copia


## El cielo y la niebla del lugar: de un saque (al empezar) o de a poco (al pasar de un lugar a otro).
func _ambiente(lugar: String, segundos: float) -> void:
	var datos: Dictionary = CarreraMundo.LUGARES[lugar]
	Sfx.ambiente(lugar)  # (el sonido de fondo del lugar: se funde con el del anterior)
	# (pruebas, para medir en el celular: --sin=cielo, sin lo que se dibuja en el cielo; --sin=aire, sin lo que flota)
	var sin := String(Game.args.get("sin", ""))
	cielo.ir_a(datos.cielo, segundos, float(datos.get("nubes", 1.0)), bool(datos.get("estrellas", false)),
		"" if "cielo" in sin else String(datos.get("cielo_extra", "")))
	_aire_de("" if "aire" in sin else String(datos.get("aire", "")))
	var cerca: Array = datos.get("niebla_cerca", [36.0, 80.0])
	var hasta := Vector2(cerca[0], cerca[1])
	if _niebla_tw != null:
		_niebla_tw.kill()
	if segundos <= 0.0:
		_niebla = datos.niebla
		_niebla_cerca = hasta
		mundo.set_niebla(_niebla, hasta)
		return
	var desde_color := _niebla
	var desde_cerca := _niebla_cerca
	_niebla_tw = create_tween()
	_niebla_tw.tween_method(func(k: float) -> void:
		_niebla = desde_color.lerp(datos.niebla as Color, k)
		_niebla_cerca = desde_cerca.lerp(hasta, k)
		mundo.set_niebla(_niebla, _niebla_cerca), 0.0, 1.0, segundos)


## Lo que flota en el aire de cada lugar (copos de nieve, luciérnagas, burbujas, brillos): una sola fuente de
## partículas delante de la cámara, que vienen hacia ella a la velocidad a la que se corre.
func _aire_de(cual: String) -> void:
	if cual == _aire_cual:
		return
	_aire_cual = cual
	_aire.emitting = false
	if cual == "":
		return
	var m: StandardMaterial3D = (_aire.mesh as QuadMesh).material
	m.blend_mode = BaseMaterial3D.BLEND_MODE_MIX if cual in ["nieve", "burbujas", "confeti", "petalos"] else BaseMaterial3D.BLEND_MODE_ADD
	_aire.gravity = Vector3.ZERO
	_aire.color_initial_ramp = null
	_aire.position = Vector3(0, 3.0, -15.0)
	_aire.emission_box_extents = Vector3(5.5, 2.4, 15.0)
	_aire.lifetime = 4.0
	_aire.spread = 10.0
	match cual:
		"hadas", "confeti":  # motas de luz de colores (el bosque de hadas) y papelitos (el show)
			var rampa := Gradient.new()
			rampa.offsets = PackedFloat32Array([0.0, 0.25, 0.5, 0.75, 1.0])
			rampa.colors = PackedColorArray([Color("ff8fd6"), Color("8fe8ff"), Color("fff0a0"), Color("b99aff"), Color("8fffc0")])
			_aire.color_initial_ramp = rampa
			_aire.color = Color(1, 1, 1, 0.95)
			_aire.amount = 90 if cual == "hadas" else 56  # (el confeti del show costaba 1,5 ms en el celular)
			_aire.spread = 25.0
			if cual == "hadas":
				_aire.position.y = 1.9
				_aire.scale_amount_min = 0.7
				_aire.scale_amount_max = 1.6
			else:
				_aire.position.y = 4.5
				_aire.gravity = Vector3(0, -0.9, 0)
				_aire.scale_amount_min = 0.5
				_aire.scale_amount_max = 1.1
		"petalos":  # pétalos rosas y blancos que caen despacio, un poco de costado (el parque)
			var petalos := Gradient.new()
			petalos.offsets = PackedFloat32Array([0.0, 0.5, 1.0])
			petalos.colors = PackedColorArray([Color("ffb7d9"), Color("ffffff"), Color("ffd6ec")])
			_aire.color_initial_ramp = petalos
			_aire.color = Color(1, 1, 1, 0.92)
			_aire.amount = 38
			_aire.position.y = 4.2
			_aire.gravity = Vector3(0.3, -0.7, 0)
			_aire.spread = 25.0
			_aire.scale_amount_min = 0.5
			_aire.scale_amount_max = 1.0
		"nieve":
			_aire.amount = 150
			_aire.position.y = 5.0
			_aire.gravity = Vector3(0, -1.6, 0)
			_aire.color = Color(1, 1, 1, 0.9)
			_aire.scale_amount_min = 0.5
			_aire.scale_amount_max = 1.0
		"luciernagas":
			_aire.amount = 46
			_aire.position.y = 1.9
			_aire.spread = 25.0
			_aire.color = Color(0.95, 1.0, 0.55, 0.9)
			_aire.scale_amount_min = 0.6
			_aire.scale_amount_max = 1.3
		"burbujas":
			_aire.amount = 90
			_aire.position.y = 1.2
			_aire.gravity = Vector3(0, 1.3, 0)
			_aire.color = Color(0.85, 1.0, 1.0, 0.55)
			_aire.scale_amount_min = 0.6
			_aire.scale_amount_max = 1.6
		"brillos":
			_aire.amount = 60
			_aire.gravity = Vector3(0, 0.3, 0)
			_aire.color = Color(1.0, 0.6, 0.95, 0.9)
			_aire.scale_amount_min = 0.4
			_aire.scale_amount_max = 1.0
		_:  # azúcar: brillitos claros que caen despacio
			_aire.amount = 40
			_aire.position.y = 4.0
			_aire.gravity = Vector3(0, -0.5, 0)
			_aire.color = Color(1.0, 0.97, 0.85, 0.85)
			_aire.scale_amount_min = 0.35
			_aire.scale_amount_max = 0.8
	_aire.restart()
	_aire.emitting = true


## Modo libre: pasó un puesto de control. Suma puntos y desde acá corre con la dificultad de la vuelta que sigue.
func _pasar_puesto() -> void:
	vuelta += 1
	extra += PUNTOS_PUESTO
	_nivel = _nivel_libre(vuelta)
	# (los modelos: los del lugar de esta vuelta y los del que sigue, que se cargan mientras se corre esta)
	mundo.pedir_modelos([String(_nivel.lugar), String(_nivel_libre(vuelta + 1).lugar)])
	_ambiente(String(_nivel.lugar), 2.5)
	_vuelta_desde = _puesto
	_puesto = mundo.largo
	vueltas_ui.valor = vuelta
	Sfx.play("brillo")
	Fx.confetti(self)
	if not Sfx.speaking():
		Sfx.say_one(UI.CHEERS)
	if OS.is_debug_build():
		print("carrera: puesto de control ", vuelta, " a los ", int(dist), " m · ahora a ", _nivel.vel, " m/s, una fila cada ",
			snappedf(float(_nivel.pausa), 0.01), " s")


func _estado(e: Estado) -> void:
	estado = e
	_t = 0.0


func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	_t += delta
	_tiembla = maxf(_tiembla - delta * 2.5, 0.0)
	var lv: Dictionary = _nivel if not _nivel.is_empty() else LEVELS[level]
	match estado:
		Estado.ELEGIR:
			tiny.avanzar(delta, CarreraMundo.CARRIL, 1.0)
			# (los lugares se arman acá, de a uno, con el cartel de niveles quieto en pantalla: armados en plena
			# carrera eran un tirón. La playa, apenas terminan de cargarse sus modelos. Nunca mientras el telón del
			# corazón se está abriendo: armar la playa es un cuadro de 0,1 s y se veía como un tirón del telón.)
			_prepara_t += delta
			if _prepara_t > 0.3 and not Game.en_transicion() and not _cargando_nivel:
				_prepara_t = 0.0
				mundo.recoger()  # (los que arma el otro hilo)
				# (la playa ya no se arma acá: sus modelos se cargan al elegir un nivel que pasa por ella)
				if _hilo_ok:
					mundo.preparar_todos()  # (la primera vez, y cada vez que se vuelve al cartel con lugares sin armar)
		Estado.LARGADA:
			tiny.avanzar(delta, CarreraMundo.CARRIL, 1.0)
			mundo.avanzar(dist, delta)
			if _t > 0.7:
				tiny.a_correr()
				_estado(Estado.CORRIENDO)
		Estado.CORRIENDO:
			if libre and _hilo_ok:  # (los lugares que faltan se siguen armando en el otro hilo)
				_prepara_t += delta
				if _prepara_t > 0.3:
					_prepara_t = 0.0
					mundo.recoger()
					mundo.preparar_todos()
					mundo.modelos_listos()  # (los del lugar que sigue, apenas terminan de cargarse)
			_freno = move_toward(_freno, 1.0, delta * 0.85)
			_inmune = maxf(_inmune - delta, 0.0)
			if libre:
				# (la velocidad de cada vuelta se alcanza de a poco; el tramo que sigue se arma antes de que se vea)
				_vel_libre = move_toward(_vel_libre, float(lv.vel), delta * 0.5)
				vel = _vel_libre * smoothstep(0.0, 1.3, _t) * _freno
				if mundo.largo <= _puesto and dist >= _puesto - 100.0:
					mundo.extender(_nivel_libre(vuelta + 1), dist)
			else:
				# (arranca de a poco y hacia el final va un poquito más rápido)
				vel = float(lv.vel) * (1.0 + 0.12 * dist / mundo.largo) * smoothstep(0.0, 1.3, _t) * _freno
			_con_rollers(delta)
			_correr(delta)
			if _piloto == 1:
				_pilotear(delta)
			elif _piloto == 4:
				_codiciar(delta)
			if libre:
				if dist >= _puesto:
					_pasar_puesto()
			elif dist >= mundo.largo:
				_llegar()
		Estado.LLEGANDO:
			vel = move_toward(vel, 0.0, delta * float(lv.vel) / 1.1)
			_correr(delta)
			if vel < 0.4:
				vel = 0.0
				tiny.festejar()
				Fx.confetti(self)
				_estado(Estado.FIN)
		Estado.SIN_VIDAS:  # frena y se da vuelta: la carrera terminó ahí
			vel = move_toward(vel, 0.0, delta * float(lv.vel) / 0.7)
			_correr(delta)
			if vel < 0.4:
				vel = 0.0
				tiny.descansar()
				_estado(Estado.FIN)
		Estado.FIN:
			tiny.avanzar(delta, CarreraMundo.CARRIL, 1.0)
			_cam_fin = minf(_cam_fin + delta / 0.9, 1.0)
			if _t > 1.0 and not fin_panel.visible:
				_mostrar_fin()
	if estado == Estado.LARGADA or estado == Estado.CORRIENDO:
		_cam_fin = maxf(_cam_fin - delta / 0.7, 0.0)  # (solo hay algo que bajar al retomar después de un anuncio)
	if estado != Estado.CORRIENDO and _rollers_v > 0.0:  # (el envión se va al terminar)
		_rollers_v = maxf(_rollers_v - delta / 0.5, 0.0)
	rapido.fuerza = _rollers_v if estado != Estado.ELEGIR else 0.0
	_cam_x = lerpf(_cam_x, tiny.x * 0.55, 1.0 - exp(-delta * 7.0))
	_apply_camera()
	if Game.args.has("cuenta"):  # prueba: cada 3 s, cuánto se dibuja (lo que se ve y lo que hace sombra)
		_cuenta_t += delta
		if _cuenta_t >= 3.0:
			_cuenta_t = 0.0
			var v := view.get_viewport_rid()
			var ve := RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE
			var so := RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW
			print("carrera: a los %d m (%s) · se ve: %d dibujos, %d mil triángulos, %d objetos · sombras: %d dibujos, %d mil triángulos · texturas: %d MB, mallas: %d MB" % [
				int(dist), mundo.lugar_en(dist),
				RenderingServer.viewport_get_render_info(v, ve, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME),
				RenderingServer.viewport_get_render_info(v, ve, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME) / 1000,
				RenderingServer.viewport_get_render_info(v, ve, RenderingServer.VIEWPORT_RENDER_INFO_OBJECTS_IN_FRAME),
				RenderingServer.viewport_get_render_info(v, so, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME),
				RenderingServer.viewport_get_render_info(v, so, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME) / 1000,
				RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576,
				RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED) / 1048576])
	# lo que flota en el aire viene hacia la cámara a la velocidad a la que se corre
	_aire.initial_velocity_min = maxf(vel, 0.6) * 0.9
	_aire.initial_velocity_max = maxf(vel, 0.6) * 1.1 + 0.4
	var con_luz := mundo.con_luz(dist)
	if con_luz != sol.visible and not _mini_modo:  # (sacando miniaturas o piezas, el sol queda como se lo puso)
		sol.visible = con_luz
		tiny.sombra_real(con_luz and sol.shadow_enabled)


func _correr(delta: float) -> void:
	dist += vel * delta
	_quiere_saltar = maxf(_quiere_saltar - delta, 0.0)
	if _quiere_saltar > 0.0 and estado == Estado.CORRIENDO and tiny.saltar():
		_quiere_saltar = 0.0
		_quiere_agachar = 0.0
		Sfx.play("salto")
	_quiere_agachar = maxf(_quiere_agachar - delta, 0.0)
	if _quiere_agachar > 0.0 and estado == Estado.CORRIENDO and tiny.deslizar():
		_quiere_agachar = 0.0
		_agachadas += 1
		Sfx.play("desliza")
	# (las primeras veces, una flecha hacia abajo avisa que viene algo de costado)
	# (aparece cuando ya es hora: agachándose antes, Tiny se levantaría justo debajo)
	pista.abajo = estado == Estado.CORRIENDO and _agachadas < 3 and not tiny.deslizando and mundo.pasa_cerca(dist, vel * 0.8)
	tiny.avanzar(delta, CarreraMundo.CARRIL, vel / CarreraTiny.VEL_ANIM)
	mundo.avanzar(dist, delta)
	# (en el modo libre la barrita muestra cuánto falta para el próximo puesto de control)
	avance.fraccion = clampf((dist - _vuelta_desde) / maxf(_puesto - _vuelta_desde, 1.0), 0.0, 1.0)
	var n := mundo.juntar(dist, tiny.x, tiny.pies)
	if n > 0:
		monedas += n * (ROLLERS_VALE if _rollers > 0.0 else 1)
		contador.valor = monedas
		Sfx.play("moneda")
		_racha += n
		if _racha >= 12 and not Sfx.speaking():
			_racha = 0
			Sfx.say_one(UI.CHEERS)
	if _inmune <= 0.0 and estado == Estado.CORRIENDO:
		var o := mundo.chocar(dist, tiny.x, tiny.pies, tiny.agachada)
		if not o.is_empty():
			choques += 1
			_racha = 0
			_inmune = 0.8
			_freno = 0.45
			_tiembla = 1.0
			tiny.chocar()
			Sfx.play("choque")
			vidas -= 1
			vidas_ui.cuantas = vidas
			if vidas <= 0:
				_sacar_rollers()
				_estado(Estado.SIN_VIDAS)
				pista.ocultar()
				Sfx.play("miss")
	if estado == Estado.CORRIENDO and mundo.juntar_rollers(dist, tiny.x):
		_ponerse_rollers()
	if estado == Estado.CORRIENDO and mundo.juntar_vida(dist, tiny.x):  # el corazón del camino
		Sfx.play("vida")
		if vidas < VIDAS:
			vidas += 1
			vidas_ui.cuantas = vidas
		else:  # ya tenía las tres: vale puntos
			extra += PUNTOS_VIDA_DE_MAS * (ROLLERS_VALE if _rollers > 0.0 else 1)
			vidas_ui.latir()


## Con los rollers puestos: el tiempo que queda y el envión (la velocidad sube y baja de a poco).
func _con_rollers(delta: float) -> void:
	if _rollers > 0.0:
		_rollers = maxf(_rollers - delta, 0.0)
		multi.queda = _rollers / _rollers_dura()
		if _rollers <= 0.0:
			_sacar_rollers(true)
	_rollers_v = move_toward(_rollers_v, 1.0 if _rollers > 0.0 else 0.0, delta / (0.45 if _rollers > 0.0 else 0.9))
	if _rollers_v > 0.0:
		var rapida := clampf(vel * ROLLERS_VEL, vel * 1.15, maxf(ROLLERS_VEL_MAX, vel * 1.15))
		vel = lerpf(vel, rapida, _rollers_v)


func _rollers_dura() -> float:
	var prueba := String(Game.args.get("rollers", ""))
	return float(prueba) if prueba.is_valid_float() and float(prueba) > 0.0 else ROLLERS_DURA


func _ponerse_rollers() -> void:
	_rollers = _rollers_dura()
	_inmune = maxf(_inmune, 0.9)  # (un momento sin chocar, mientras toma velocidad)
	tiny.rollers(true)
	multi.mostrar()
	Sfx.play("rollers")
	if OS.is_debug_build():
		print("carrera: rollers a los %d m · %.1f s · patina: %s · iba a %.1f m/s" % [int(dist), _rollers, tiny.con_rollers, vel])


func _sacar_rollers(avisa := false) -> void:
	if _rollers <= 0.0 and not tiny.con_rollers:
		return
	_rollers = 0.0
	tiny.rollers(false)
	multi.ocultar()
	if avisa:  # (se terminaron solos: un "pop" suave avisa)
		Sfx.play("pop")
	if OS.is_debug_build():
		print("carrera: se sacó los rollers a los %d m · iba a %.1f m/s · moneditas %d" % [int(dist), vel, monedas])


func _llegar() -> void:
	_estado(Estado.LLEGANDO)
	_sacar_rollers()
	llego = true
	pista.ocultar()
	Sfx.play("win")


func _mostrar_fin() -> void:
	var puntos := monedas * PUNTOS_MONEDA + extra
	var bonus := llego and vidas >= VIDAS  # llegó sin perder ninguna vida
	if llego:
		puntos += PUNTOS_LLEGAR + vidas * PUNTOS_VIDA + (PUNTOS_TRES_VIDAS if bonus else 0)
	# lo "ideal": todas las moneditas que no son trampa, sin chocar ni una vez
	var ideal := float(mundo.total_ok * PUNTOS_MONEDA + PUNTOS_LLEGAR + VIDAS * PUNTOS_VIDA + PUNTOS_TRES_VIDAS)
	var estrellas := 0
	if llego:
		estrellas = 1 + int(puntos >= ESTRELLAS[0] * ideal) + int(puntos >= ESTRELLAS[1] * ideal)
	var antes := _record(level)
	if libre:  # el récord del modo libre: los puntos (y, aparte, hasta qué puesto se llegó)
		antes = {"puntos": int(_records.get_value("records", "puntos_libre", 0)), "estrellas": 0}
	if del_dia:  # la carrera del día no deja récords ni va a las tablas: da su sobre, se llegue o no
		antes = {"puntos": 0, "estrellas": 0}
		if Recompensas.anotar_carrera():
			_sobre_ganado = true
		_refrescar_niveles()
	var supera: bool = puntos > int(antes.puntos) and not del_dia
	if not del_dia:
		Ranking.enviar("carrera", "libre" if libre else str(level), puntos)
	if del_dia:
		pass
	elif libre:
		if supera or vuelta > int(_records.get_value("records", "vueltas_libre", 0)):
			_records.set_value("records", "puntos_libre", maxi(puntos, int(antes.puntos)))
			_records.set_value("records", "vueltas_libre", maxi(vuelta, int(_records.get_value("records", "vueltas_libre", 0))))
			if _piloto == 0 and not Game.args.has("shot"):  # (las pruebas no dejan récords)
				_records.save(RECORDS)
			_refrescar_niveles()
	elif supera or estrellas > int(antes.estrellas):
		_guardar_record(level, maxi(puntos, int(antes.puntos)), maxi(estrellas, int(antes.estrellas)))
	fin_estrellas.visible = not libre
	fin_vueltas.visible = libre
	fin_vueltas_n.text = str(vuelta)
	fin_bonus.visible = bonus
	fin_monedas.text = str(monedas)
	fin_vidas.llenar(vidas)
	fin_puntos.text = str(puntos)
	fin_record.text = str(maxi(puntos, int(antes.puntos)))
	fin_corona.festejar(supera)
	fin_corona.visible = not del_dia
	fin_record.visible = not del_dia
	fin_sobre.visible = del_dia and _sobre_ganado
	fin_sigue.visible = llego and not libre and not del_dia and level < LEVELS.size() - 1
	# Seguir: con el premium, gratis (un corazón, sin anuncio); si no, mirando un anuncio, si hay uno listo.
	var gratis := Premium.tiene()
	fin_seguir.visible = not llego and not _siguio and (gratis or Anuncios.hay())
	fin_seguir.icon_id = "lista" if gratis else "video"
	fin_seguir.get_node("Premio").visible = not gratis
	fin_seguir.queue_redraw()
	fin_panel.visible = true
	var card: Control = fin_panel.get_node("Tarjeta")
	card.pivot_offset = card.size / 2.0
	card.scale = Vector2(0.7, 0.7)
	card.modulate.a = 0.0
	var tw := create_tween().set_parallel()
	tw.tween_property(card, "modulate:a", 1.0, 0.15)
	tw.tween_property(card, "scale", Vector2.ONE, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	if not libre:
		fin_estrellas.mostrar(estrellas)
	if llego or (libre and vuelta > 0):
		Sfx.say_one(UI.CHEERS)
		Sfx.say("otra_vez", true)
	else:
		Sfx.say("otra_vez")
	if OS.is_debug_build():
		print("carrera: ", "modo libre, %d puestos" % vuelta if libre else ("del día (%s)" % _nivel.lugar if del_dia else "nivel %d" % level), " · ", "llegó" if llego else "sin vidas a los %d m" % int(dist), " · moneditas ", monedas, " de ",
			mundo.total_monedas, " (", mundo.total_dificiles, " difíciles, ", mundo.total_trampas, " tramposas) · choques ", choques,
			" · vidas ", vidas, " · puntos ", puntos, " de ", int(ideal), " · estrellas ", estrellas, " · récord ", fin_record.text,
			(" · se ofrece seguir gratis (premium)" if gratis else " · se ofrece seguir con un anuncio") if fin_seguir.visible else "")
	if fin_seguir.visible and Game.args.has("seguir"):  # prueba: toca el botón de seguir, con un toque de verdad
		_probar_seguir()


## Se tocó "mirar un anuncio y seguir": se muestra el anuncio y, si se lo miró entero, se retoma la carrera.
func _pedir_seguir() -> void:
	if _viendo or _siguio or estado != Estado.FIN or llego:
		return
	if Premium.tiene():  # con el premium se sigue sin mirar nada (Ezequiel, 22/12/2026)
		_seguir()
		return
	_viendo = true
	Anuncios.ver(self, _volvio_del_anuncio)


func _volvio_del_anuncio(gano: bool) -> void:
	_viendo = false
	if OS.is_debug_build():
		print("carrera: volvió del anuncio · ", "lo miró entero" if gano else "lo cerró antes: no sigue")
	if gano and estado == Estado.FIN and not llego:
		_seguir()


## Retoma la carrera donde quedó, con las moneditas y los puntos que tenía: se le devuelven las vidas, Tiny gira otra
## vez de espaldas y larga de parada, y los primeros instantes no choca. Una sola vez por carrera.
func _seguir() -> void:
	_siguio = true
	fin_panel.visible = false
	vidas = VIDAS_AL_SEGUIR
	vidas_ui.llenar(vidas)
	vidas_ui.latir()
	_racha = 0
	_freno = 1.0
	_inmune = SEGUIR_INMUNE
	_quiere_saltar = 0.0
	_quiere_agachar = 0.0
	vel = 0.0
	tiny.retomar()
	Sfx.play("vida")
	_estado(Estado.LARGADA)
	if OS.is_debug_build():
		print("carrera: sigue a los ", int(dist), " m con ", vidas, " vidas")


## Solo para pruebas (--seguir, con --anuncios=simulado): toca de verdad el botón de seguir cuando aparece el cartel.
func _probar_seguir() -> void:
	await get_tree().create_timer(1.2).timeout
	await _deslizar(fin_seguir.get_global_rect().get_center(), Vector2.ZERO)
	print("carrera: toque en seguir -> anuncio en pantalla ", _viendo)


# ------------------------------------------------------------------------------------------------- los controles

func _mover(dir: int) -> void:
	if estado != Estado.CORRIENDO:
		return
	if tiny.mover(dir):
		Sfx.play("flip")
		pista.usada()


func _saltar() -> void:
	if estado != Estado.CORRIENDO:
		return
	_quiere_saltar = 0.2  # si justo está en el aire, salta apenas apoya
	pista.usada()


## Agacharse: Tiny se tira y se desliza por el piso (si justo está en el aire, cae enseguida y se desliza).
func _agachar() -> void:
	if estado != Estado.CORRIENDO:
		return
	_quiere_agachar = 0.5
	_quiere_saltar = 0.0
	pista.usada()


func _on_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		if e.pressed:
			_dedo = e.position
			_dedo_abajo = true
			_deslizo = false
			_pasos = 0
		else:
			if _dedo_abajo and not _deslizo:  # un toque: a los costados cambia de carril, en el medio salta
				var k: float = e.position.x / maxf(view_rect.size.x, 1.0)
				if k < 0.36:
					_mover(-1)
				elif k > 0.64:
					_mover(1)
				else:
					_saltar()
			_dedo_abajo = false
	elif e is InputEventMouseMotion and _dedo_abajo:
		var d: Vector2 = e.position - _dedo
		if d.length() >= (DESLIZ if _pasos == 0 else DESLIZ_OTRO):
			_deslizo = true
			_pasos += 1
			_dedo = e.position  # (sin levantar el dedo se puede seguir, pero el que sigue pide un gesto muy largo)
			if absf(d.x) > absf(d.y):
				_mover(1 if d.x > 0.0 else -1)
			elif d.y < 0.0:
				_saltar()
			else:
				_agachar()


func _unhandled_key_input(e: InputEvent) -> void:
	if not e.is_pressed() or e.is_echo():
		return
	match (e as InputEventKey).keycode:
		KEY_LEFT, KEY_A:
			_mover(-1)
		KEY_RIGHT, KEY_D:
			_mover(1)
		KEY_UP, KEY_W, KEY_SPACE:
			_saltar()
		KEY_DOWN, KEY_S:
			_agachar()


## Solo para pruebas (--autoplay=1): va al carril libre y salta las vallas, como jugaría alguien que no falla.
func _pilotear(delta: float) -> void:
	_piloto_t -= delta
	var f := mundo.fila_proxima(dist)
	if f.is_empty():
		return
	var falta := float(f.s) - dist
	var guia := int(f.guia) - 1
	if falta < vel * 1.05 and tiny.carril != guia and _piloto_t <= 0.0:
		_mover(signi(guia - tiny.carril))
		_piloto_t = 0.2
	var celdas: Array = f.celdas
	if celdas[tiny.carril + 1] == "bajo" and falta > 0.0 and falta < vel * 0.42:
		_saltar()
	if celdas[tiny.carril + 1] == "pasa" and falta > 0.0 and falta < vel * 0.4 and not tiny.deslizando:
		_agachar()


## Solo para pruebas (--autoplay=4): va derecho a la monedita más cercana sin mirar los obstáculos, como alguien que
## las quiere todas: sirve para ver que las tramposas hacen chocar y cómo termina la carrera sin vidas.
func _codiciar(delta: float) -> void:
	_piloto_t -= delta
	var m := mundo.moneda_proxima(dist, 7.0)
	var r := mundo.rollers_proximos(dist, 9.0)  # (los rollers, antes que las moneditas)
	if not r.is_empty():
		m = {"s": r.s, "x": r.x, "y": CarreraMundo.MONEDA_Y}
	if m.is_empty():
		return
	var c := clampi(roundi(float(m.x) / CarreraMundo.CARRIL), -1, 1)
	if tiny.carril != c and _piloto_t <= 0.0:
		_mover(signi(c - tiny.carril))
		_piloto_t = 0.18
	if float(m.y) > CarreraMundo.MONEDA_Y + 0.3 and float(m.s) - dist < vel * 0.3:
		_saltar()


## Solo para pruebas (--autoplay=5): toca de verdad cada tarjeta del selector de conjuntos, escribe cuál quedó puesto
## y larga en Fácil con el último.
func _probar_skins() -> void:
	await get_tree().create_timer(1.6).timeout
	for c in _cartas:
		_cartas_scroll.ensure_control_visible(c)
		await get_tree().process_frame
		await _deslizar(c.get_global_rect().get_center(), Vector2.ZERO)
		await get_tree().create_timer(1.0).timeout
		print("carrera: toque en la tarjeta ", c.id, " -> lleva puesto ", tiny.skin, " (animación ", tiny.anim.current_animation, ")")
	var b := _mini[0].get_parent() as Button  # (la ficha del primer nivel)
	await _deslizar(b.get_global_rect().get_center(), Vector2.ZERO)
	print("carrera: toque en el primer nivel -> estado ", Estado.keys()[estado])


## Solo para pruebas (--autoplay=3): desliza y toca de verdad (eventos del ratón, que es como le llega el dedo) y
## escribe qué pasó con cada gesto.
func _probar_dedo() -> void:
	await get_tree().create_timer(2.4).timeout
	var c := size / 2.0
	await _deslizar(c, Vector2(90, 6))
	print("carrera: deslizar a la derecha -> carril ", tiny.carril)
	await _deslizar(c, Vector2(-90, 0))
	await _deslizar(c, Vector2(-90, 8))
	print("carrera: deslizar dos veces a la izquierda -> carril ", tiny.carril)
	await _deslizar(c, Vector2(5, -90))
	print("carrera: deslizar hacia arriba -> saltando ", tiny.saltando)
	await get_tree().create_timer(1.1).timeout
	await _deslizar(c, Vector2(-4, 90))
	for i in 6:
		await get_tree().process_frame
	print("carrera: deslizar hacia abajo -> deslizando ", tiny.deslizando, " (animación ", tiny.anim.current_animation, ")")
	await get_tree().create_timer(1.4).timeout
	print("carrera: después de la deslizada -> deslizando ", tiny.deslizando, " (animación ", tiny.anim.current_animation, ")")
	await _deslizar(Vector2(size.x * 0.85, size.y * 0.7), Vector2.ZERO)
	print("carrera: toque a la derecha -> carril ", tiny.carril)
	await _deslizar(Vector2(size.x * 0.5, size.y * 0.7), Vector2.ZERO)
	print("carrera: toque en el medio -> saltando ", tiny.saltando)
	# un deslizamiento largo es un solo carril; para dos hace falta uno muy largo (ver DESLIZ_OTRO)
	await get_tree().create_timer(1.2).timeout
	await _deslizar(c, Vector2(-90, 0))
	await _deslizar(c, Vector2(-90, 0))
	var desde := tiny.carril
	await _deslizar(Vector2(size.x * 0.2, size.y * 0.6), Vector2(300, 10))
	print("carrera: deslizamiento largo (300 px) desde el carril ", desde, " -> carril ", tiny.carril)
	await _deslizar(c, Vector2(-90, 0))
	await _deslizar(c, Vector2(-90, 0))
	desde = tiny.carril
	await _deslizar(Vector2(size.x * 0.1, size.y * 0.6), Vector2(830, 10))
	print("carrera: deslizamiento muy largo (830 px) desde el carril ", desde, " -> carril ", tiny.carril)


func _deslizar(desde: Vector2, cuanto: Vector2) -> void:
	await _raton(desde, true, false)
	if cuanto != Vector2.ZERO:
		await _raton(desde + cuanto * 0.5, true, true)
		await _raton(desde + cuanto, true, true)
	await _raton(desde + cuanto, false, false)
	for i in 3:
		await get_tree().process_frame


func _raton(pos: Vector2, apretado: bool, mueve: bool) -> void:
	var e: InputEventMouse
	if mueve:
		var m := InputEventMouseMotion.new()
		m.button_mask = MOUSE_BUTTON_MASK_LEFT
		e = m
	else:
		var b := InputEventMouseButton.new()
		b.button_index = MOUSE_BUTTON_LEFT
		b.pressed = apretado
		e = b
	e.position = get_viewport().get_final_transform() * pos
	e.global_position = e.position
	Input.parse_input_event(e)
	await get_tree().process_frame


# ---------------------------------------------------------------------------------------------- lo que se dibuja

## El cielo: de lila arriba a rosa y crema en el horizonte, con nubes que pasan despacio. Va detrás de la vista 3D
## (que es transparente): lo lejano del mundo se pierde hacia el color de abajo.
class Cielo extends Control:
	const ALTURAS := [0.0, 0.15, 0.28, 0.4]  # parte del alto de la pantalla donde va cada color
	var colores: Array = (CarreraMundo.LUGARES["parque"].cielo as Array).duplicate()  # de arriba hacia el horizonte
	var nubes := 1.0      # cuánto se ven las nubes
	var estrellas := 0.0  # cuánto se ven las estrellas (de noche)
	var extra := ""       # lo propio del cielo de un lugar: aurora, luna, rayos, fuegos, arcoiris
	var _extra_a := ""
	var _extra_k := 0.0   # cuánto se ve (aparece y se va de a poco al cambiar de lugar)
	var _nubes_a := 1.0
	var _estrellas_a := 0.0
	var _puntos: Array[Vector3] = []  # las estrellas: x, y (0-1) y tamaño
	var _desde: Array = []
	var _hacia: Array = []
	var _mezcla := 1.0
	var _dura := 1.0
	var _t := 0.0
	var _nubes: Array[Vector3] = []  # x (0-1), y (0-1), tamaño

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		var azar := RandomNumberGenerator.new()
		azar.seed = 5
		for k in 7:
			_nubes.append(Vector3(azar.randf(), azar.randf_range(0.05, 0.3), azar.randf_range(0.7, 1.3)))
		for k in 46:
			_puntos.append(Vector3(azar.randf(), azar.randf(), azar.randf()))

	func _ready() -> void:
		set_anchors_and_offsets_preset(PRESET_FULL_RECT)

	## Pasa a los colores de otro lugar: de un saque (0 segundos) o de a poco. `con_nubes`: cuánto se ven las
	## nubes; `con_estrellas`: si es de noche.
	func ir_a(nuevos: Array, segundos: float, con_nubes := 1.0, con_estrellas := false, con_extra := "") -> void:
		_nubes_a = con_nubes
		_estrellas_a = 1.0 if con_estrellas else 0.0
		_extra_a = con_extra
		if segundos <= 0.0:
			colores = nuevos.duplicate()
			nubes = _nubes_a
			estrellas = _estrellas_a
			extra = con_extra
			_extra_k = 1.0
			_mezcla = 1.0
			return
		_desde = colores.duplicate()
		_hacia = nuevos
		_mezcla = 0.0
		_dura = segundos

	func _process(delta: float) -> void:
		_t += delta
		nubes = move_toward(nubes, _nubes_a, delta / 2.0)
		estrellas = move_toward(estrellas, _estrellas_a, delta / 2.0)
		if extra != _extra_a:  # (lo del lugar anterior se va y recién después aparece lo del nuevo)
			_extra_k = maxf(_extra_k - delta, 0.0)
			if _extra_k <= 0.0:
				extra = _extra_a
		else:
			_extra_k = minf(_extra_k + delta / 1.5, 1.0)
		if _mezcla < 1.0:
			_mezcla = minf(_mezcla + delta / _dura, 1.0)
			for k in colores.size():
				colores[k] = (_desde[k] as Color).lerp(_hacia[k], smoothstep(0.0, 1.0, _mezcla))
		queue_redraw()

	func _draw() -> void:
		for k in colores.size() - 1:
			var y0: float = ALTURAS[k] * size.y
			var y1: float = ALTURAS[k + 1] * size.y
			draw_polygon(PackedVector2Array([Vector2(0, y0), Vector2(size.x, y0), Vector2(size.x, y1), Vector2(0, y1)]),
				PackedColorArray([colores[k], colores[k], colores[k + 1], colores[k + 1]]))
		draw_rect(Rect2(0, ALTURAS[-1] * size.y, size.x, size.y), colores[-1])
		if estrellas > 0.01:
			# (todas en un solo dibujo, cada una una crucecita: de a un círculo por estrella eran 46 dibujos por
			# cuadro, y en el celular lo que se dibuja en el cielo del show costaba 2 ms)
			var rayas := PackedVector2Array()
			var tonos := PackedColorArray()
			for p in _puntos:
				var titila := 0.6 + 0.4 * sin(_t * (1.0 + p.z) + p.x * 40.0)
				var c := Vector2(p.x * size.x, p.y * size.y * 0.42)
				var r := 2.4 + 3.0 * p.z
				var color := Color(1, 1, 1, estrellas * titila)
				rayas.append_array([c - Vector2(r, 0), c + Vector2(r, 0), c - Vector2(0, r), c + Vector2(0, r)])
				tonos.append_array([color, color])
			draw_multiline_colors(rayas, tonos, 2.6)
		if extra != "" and _extra_k > 0.01:
			_dibujar_extra(_extra_k)
		if nubes <= 0.01:
			return
		for n in _nubes:
			var x := fposmod(n.x + _t * 0.006 * n.z, 1.3) - 0.15
			var c := Vector2(x * size.x, n.y * size.y)
			var r := 46.0 * n.z
			var blanco := Color(1, 1, 1, 0.55 * nubes)
			draw_circle(c, r, blanco)
			draw_circle(c + Vector2(-r * 1.0, r * 0.25), r * 0.7, blanco)
			draw_circle(c + Vector2(r * 1.05, r * 0.2), r * 0.78, blanco)
			draw_circle(c + Vector2(r * 0.3, -r * 0.45), r * 0.62, blanco)


	## Lo propio del cielo de cada lugar, dibujado en 2D detrás del mundo (no cuesta casi nada).
	func _dibujar_extra(k: float) -> void:
		var w := size.x
		var h := size.y
		match extra:
			"aurora":  # tres cintas de luz que ondulan (la nieve)
				var tonos := [Color("5dffb4"), Color("ff8fd0"), Color("9a8cff")]
				for b in 3:
					var c: Color = tonos[b]
					var antes := PackedVector2Array()
					for j in 15:
						var x := j / 14.0
						var yc := (0.075 + 0.07 * b + 0.03 * sin(x * 5.0 + _t * 0.35 + b * 2.0)) * h
						var alto := (0.07 + 0.03 * sin(x * 7.0 + _t * 0.5 + b)) * h
						var ahora := PackedVector2Array([Vector2(x * w, yc - alto), Vector2(x * w, yc), Vector2(x * w, yc + alto * 0.35)])
						if j > 0:
							var claro := Color(c.r, c.g, c.b, 0.0)
							var lleno := Color(c.r, c.g, c.b, (0.4 + 0.12 * sin(x * 9.0 + _t * 0.8 + b * 3.0)) * k)
							draw_polygon(PackedVector2Array([antes[0], ahora[0], ahora[1], antes[1]]),
								PackedColorArray([claro, claro, lleno, lleno]))
							draw_polygon(PackedVector2Array([antes[1], ahora[1], ahora[2], antes[2]]),
								PackedColorArray([lleno, lleno, claro, claro]))
						antes = ahora
			"luna":  # una luna grande con su resplandor (el bosque de hadas)
				var c := Vector2(0.76 * w, 0.115 * h)
				var r := 0.085 * w
				for j in 4:
					draw_circle(c, r * (2.6 - 0.4 * j), Color(1.0, 0.9, 1.0, 0.05 * k))
				draw_circle(c, r, Color(1.0, 0.97, 0.9, 0.95 * k))
				draw_circle(c + Vector2(-r * 0.3, -r * 0.2), r * 0.2, Color(0.96, 0.88, 0.94, 0.5 * k))
				draw_circle(c + Vector2(r * 0.25, r * 0.3), r * 0.14, Color(0.96, 0.88, 0.94, 0.5 * k))
			"rayos":  # la luz que baja desde la superficie (el fondo del mar)
				for j in 6:
					var x := (0.08 + 0.17 * j + 0.03 * sin(_t * 0.3 + j * 1.7)) * w
					var ancho := (0.035 + 0.02 * sin(j * 2.3)) * w
					var corre := (0.1 + 0.04 * sin(_t * 0.22 + j)) * w
					var a := (0.2 + 0.08 * sin(_t * 0.6 + j * 2.1)) * k
					draw_polygon(PackedVector2Array([Vector2(x - ancho, 0), Vector2(x + ancho, 0),
						Vector2(x + corre + ancho * 2.4, 0.44 * h), Vector2(x + corre - ancho * 2.4, 0.44 * h)]),
						PackedColorArray([Color(0.8, 1, 1, a), Color(0.8, 1, 1, a), Color(0.8, 1, 1, 0), Color(0.8, 1, 1, 0)]))
			"fuegos":  # reflectores que barren el cielo y fuegos artificiales (el show de noche)
				var tonos := [Color("ff6fb5"), Color("57e0e0"), Color("ffd35c"), Color("b99aff"), Color("ffffff")]
				for j in 5:
					var base := Vector2((0.1 + 0.2 * j) * w, 0.42 * h)
					var ang := -PI / 2.0 + 0.5 * sin(_t * 0.55 + j * 1.9)
					var punta := base + Vector2.from_angle(ang) * 0.5 * h
					var lado := Vector2.from_angle(ang + PI / 2.0) * 0.06 * w
					var c: Color = tonos[j % 4]
					draw_polygon(PackedVector2Array([base, punta - lado, punta + lado]),
						PackedColorArray([Color(c.r, c.g, c.b, 0.3 * k), Color(c.r, c.g, c.b, 0.0), Color(c.r, c.g, c.b, 0.0)]))
				for j in 4:
					var cada := 2.4 + 0.35 * j
					var vez := floorf((_t + j * 0.83) / cada)
					var t := fposmod(_t + j * 0.83, cada) / cada
					var cx := fposmod(sin(vez * 12.9898 + j * 78.233) * 43758.5453, 1.0)
					var cy := fposmod(sin(vez * 39.346 + j * 11.135) * 24634.6345, 1.0)
					var centro := Vector2((0.1 + 0.8 * cx) * w, (0.05 + 0.2 * cy) * h)
					var radio := (1.0 - pow(1.0 - t, 3.0)) * (0.12 + 0.05 * cy) * w
					var c: Color = tonos[int(vez + j) % 5]
					var a := (1.0 - t) * (1.0 - t) * k
					# (cada fuego, dos dibujos: las estelas de color y las chispas blancas de adentro; con un círculo
					# por chispa eran 112 dibujos por cuadro)
					var cae := Vector2(0, 0.03 * h * t * t)
					var afuera := PackedVector2Array()
					var adentro := PackedVector2Array()
					for q in 14:
						var dir := Vector2.from_angle(TAU * q / 14.0 + vez)
						afuera.append_array([centro + dir * radio * 0.8 + cae, centro + dir * radio * 1.04 + cae])
						adentro.append_array([centro + dir * radio * 0.52 + cae, centro + dir * radio * 0.66 + cae])
					draw_multiline(afuera, Color(c.r, c.g, c.b, a), 8.0 - 4.0 * t)
					draw_multiline(adentro, Color(1, 1, 1, a * 0.7), 5.0 - 2.5 * t)
			"arcoiris":  # un arcoíris de caramelo (el reino de dulces)
				var tonos := [Color("ff8fb8"), Color("ffc38f"), Color("fff0a0"), Color("b6f0c0"), Color("a8dcff"), Color("d2b6ff")]
				var centro := Vector2(0.5 * w, 0.47 * h)
				for j in 6:
					var c: Color = tonos[j]
					draw_arc(centro, (0.74 - 0.045 * j) * w, PI, TAU, 48, Color(c.r, c.g, c.b, 0.5 * k), 0.046 * w, true)


## El contador de moneditas: una monedita dibujada y el número, que salta cada vez que cambia.
class Contador extends Control:
	var solo_moneda := false
	var pieza := "moneda"  ## qué dibujito lleva (la bandera: los puestos de control del modo libre)
	var valor := 0:
		set(v):
			if v != valor:
				valor = v
				_salto = 1.0
				queue_redraw()
	var _salto := 0.0

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func _process(delta: float) -> void:
		if _salto > 0.0:
			_salto = maxf(_salto - delta * 5.0, 0.0)
			queue_redraw()

	func _draw() -> void:
		var r := minf(size.y, 118.0) * 0.42
		var c := Vector2(r + 8.0, size.y / 2.0) if not solo_moneda else size / 2.0
		var k := 1.0 + 0.22 * _salto
		UI.draw_pieza(self, pieza, c, r * k * 2.5)
		if solo_moneda:
			return
		var font := get_theme_default_font()
		var texto := str(valor)
		var alto := 84
		var pos := Vector2(c.x + r + 22.0, size.y / 2.0 + alto * 0.35)
		draw_string_outline(font, pos, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, alto, 18, Color.WHITE)
		draw_string(font, pos, texto, HORIZONTAL_ALIGNMENT_LEFT, -1, alto, UI.TEXT)


## Cuánto falta: una barrita con un corazón que avanza hasta la bandera de la llegada.
class Avance extends Control:
	var fraccion := 0.0:
		set(v):
			fraccion = v
			queue_redraw()

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var y := size.y / 2.0
		var x0 := 24.0
		var x1 := size.x - 44.0
		draw_line(Vector2(x0, y), Vector2(x1, y), Color.WHITE, 26.0, true)
		draw_circle(Vector2(x0, y), 13.0, Color.WHITE, true, -1.0, true)
		draw_circle(Vector2(x1, y), 13.0, Color.WHITE, true, -1.0, true)
		draw_line(Vector2(x0, y), Vector2(x1, y), Color(UI.LILAC, 0.55), 14.0, true)
		var x := lerpf(x0, x1, fraccion)
		draw_line(Vector2(x0, y), Vector2(x, y), UI.PINK, 14.0, true)
		# la bandera de la llegada
		var p := Vector2(x1 + 16.0, y)
		draw_line(p + Vector2(0, 22), p + Vector2(0, -30), Color.WHITE, 10.0, true)
		draw_line(p + Vector2(0, 22), p + Vector2(0, -30), UI.VIOLET, 5.0, true)
		draw_colored_polygon(PackedVector2Array([p + Vector2(0, -32), p + Vector2(32, -19), p + Vector2(0, -6)]), UI.TURQ)
		UI.draw_pieza(self, "corazon", Vector2(x, y), 66.0)


## Las flechitas que dicen cómo se juega (deslizar a los costados, hacia arriba y hacia abajo): aparecen al largar y
## se van apenas se usan los controles un par de veces. Aparte, las primeras veces que viene algo de costado, una
## flecha grande hacia abajo avisa que hay que agacharse (`abajo`).
class Pista extends Control:
	var abajo := false  ## viene algo de costado: una flecha grande hacia abajo avisa que hay que agacharse
	var _abajo := 0.0
	var _alfa := 0.0
	var _quiere := 0.0
	var _usos := 0
	var _t := 0.0

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func mostrar() -> void:
		_usos = 0
		_quiere = 1.0
		abajo = false

	func ocultar() -> void:
		_quiere = 0.0
		abajo = false

	func usada() -> void:
		_usos += 1
		if _usos >= 2:
			_quiere = 0.0

	func _process(delta: float) -> void:
		_t += delta
		if _quiere > 0.0 and _t > 9.0 and _usos > 0:
			_quiere = 0.0
		var alfa_antes := _alfa
		_alfa = move_toward(_alfa, _quiere, delta * 2.5)
		var antes := _abajo
		_abajo = move_toward(_abajo, 1.0 if abajo else 0.0, delta * 5.0)
		# (también el cuadro en que llegan a cero: sin ese último dibujo quedaban las flechas como un fantasma tenue)
		if _alfa > 0.0 or alfa_antes > 0.0 or _quiere > 0.0 or _abajo > 0.0 or antes > 0.0:
			queue_redraw()

	func _draw() -> void:
		var c := Vector2(size.x / 2.0, size.y * 0.88)
		if _abajo > 0.01:  # la de agacharse: grande, en el medio, latiendo
			var guarda := _alfa
			_alfa = _abajo
			_flecha(Vector2(size.x / 2.0, size.y * 0.74 + 26.0 * sin(_t * 9.0)), Vector2.DOWN, 96.0)
			_alfa = guarda
		if _alfa <= 0.01:
			return
		var late := 10.0 * sin(_t * 5.0)
		for dir: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
			var en := c + dir * (310.0 + late) if dir.y == 0.0 else c + dir * (78.0 + late)
			_flecha(en, dir, 62.0)

	func _flecha(en: Vector2, dir: Vector2, r: float) -> void:
		var lado := dir.orthogonal()
		var pts := PackedVector2Array([en + dir * r, en + lado * r * 0.85 - dir * r * 0.35, en + lado * r * 0.36 - dir * r * 0.35,
			en + lado * r * 0.36 - dir * r, en - lado * r * 0.36 - dir * r, en - lado * r * 0.36 - dir * r * 0.35,
			en - lado * r * 0.85 - dir * r * 0.35])
		draw_colored_polygon(pts, Color(1, 1, 1, 0.85 * _alfa))
		pts.append(pts[0])
		draw_polyline(pts, Color(UI.VIOLET, _alfa), 7.0, true)


## Las flechitas de cada botón de nivel: cuantas más, más rápido.
class Flechas extends Control:
	var cuantas := 1

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var lado := minf(size.y * 1.05, size.x / 2.9)
		var paso := lado * 0.56
		var x := size.x / 2.0 - paso * 1.5
		for k in 4:
			UI.draw_pieza(self, "flecha" if k < cuantas else "flecha_vacia", Vector2(x + paso * k, size.y * 0.5), lado)


## Las tres estrellas del final: aparecen de a una, con un saltito.
class Estrellas extends Control:
	var _llenas := 0
	var _escala := [0.0, 0.0, 0.0]

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func mostrar(llenas: int) -> void:
		_llenas = llenas
		_escala = [0.0, 0.0, 0.0]
		for k in 3:
			var tw := create_tween()
			tw.tween_interval(0.35 + 0.3 * k)
			if k < llenas:
				tw.tween_callback(Sfx.play.bind("brillo"))
			tw.tween_method(func(v: float) -> void:
				_escala[k] = v
				queue_redraw(), 0.0, 1.0, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

	func _draw() -> void:
		for k in 3:
			var s: float = _escala[k]
			if s <= 0.01:
				continue
			var r := (104.0 if k == 1 else 88.0) * s
			var c := Vector2(size.x / 2.0 + (k - 1) * 230.0, size.y / 2.0 + (0.0 if k == 1 else 22.0))
			UI.draw_pieza(self, "estrella_g" if k < _llenas else "estrella_vacia_g", c, r * 2.45)


## Las vidas: tres corazones. Uno se vacía con cada choque (tiembla) y se vuelve a llenar con el corazón del camino
## (salta). También va, más chico, en el cartel del final.
class Vidas extends Control:
	var total := 3
	var lado := 104.0
	var cuantas := 3:
		set(v):
			if v < cuantas:
				_tiembla = 1.0
			elif v > cuantas:
				_salta = 1.0
			cuantas = v
			queue_redraw()
	var _tiembla := 0.0
	var _salta := 0.0
	var _late := 0.0

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	## Las pone sin animación (al empezar una carrera, en el cartel del final).
	func llenar(v: int) -> void:
		cuantas = v
		_tiembla = 0.0
		_salta = 0.0
		queue_redraw()

	## Todas laten una vez (se agarró el corazón del camino teniendo las tres).
	func latir() -> void:
		_late = 1.0

	func _process(delta: float) -> void:
		if _tiembla > 0.0 or _salta > 0.0 or _late > 0.0:
			_tiembla = maxf(_tiembla - delta * 2.2, 0.0)
			_salta = maxf(_salta - delta * 3.0, 0.0)
			_late = maxf(_late - delta * 3.0, 0.0)
			queue_redraw()

	func _draw() -> void:
		var x0 := size.x / 2.0 - lado * (total - 1) / 2.0
		for k in total:
			var c := Vector2(x0 + lado * k, size.y / 2.0)
			var r := lado * 0.4 * (1.0 + 0.25 * sin(_late * PI))
			if k == cuantas and _tiembla > 0.0:  # la que se acaba de perder
				c.x += sin(_tiembla * 38.0) * 12.0 * _tiembla
			if k == cuantas - 1 and _salta > 0.0:  # la que se acaba de ganar
				r *= 1.0 + 0.4 * sin(_salta * PI)
			UI.draw_pieza(self, "corazon" if k < cuantas else "corazon_vacio", c, r * 2.75)


## La coronita del récord (al lado va el mejor puntaje de ese nivel): salta cuando se lo supera.
class Corona extends Control:
	var _salto := 0.0

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func festejar(supera: bool) -> void:
		_salto = 0.0
		queue_redraw()
		if supera:
			var tw := create_tween()
			tw.tween_interval(1.5)
			tw.tween_callback(Sfx.play.bind("brillo"))
			tw.tween_method(func(v: float) -> void:
				_salto = sin(v * PI)
				queue_redraw(), 0.0, 1.0, 0.7)

	func _draw() -> void:
		var c := size / 2.0 + Vector2(0, 6.0 - 22.0 * _salto)
		var r := minf(size.x, size.y) * 0.44 * (1.0 + 0.3 * _salto)
		UI.draw_pieza(self, "corona", c, r * 2.6)


## Las estrellas ya ganadas en un nivel, chiquitas, sobre su botón (nada si todavía no se llegó nunca).
class MiniEstrellas extends Control:
	var cuantas := 0:
		set(v):
			cuantas = v
			queue_redraw()

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func _draw() -> void:
		if cuantas <= 0:
			return
		for k in 3:
			UI.draw_pieza(self, "estrella" if k < cuantas else "estrella_vacia", Vector2(33.0 + 62.0 * k, size.y / 2.0), 70.0)


## Una tarjeta del selector de conjuntos: la miniatura de Tiny vestida así (la saca el juego mismo, ver
## _sacar_mini). La elegida lleva el borde rosa.
class SkinCarta extends Control:
	signal tocada(id: String)
	var id := ""
	var imagen: Texture2D
	var elegida := false:
		set(v):
			elegida = v
			queue_redraw()

	var candado := false:  ## premium que todavía no se tiene
		set(v):
			candado = v
			queue_redraw()

	var _desde := Vector2.INF  ## dónde se apoyó el dedo (deslizar la fila no cuenta como tocar la tarjeta)

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_PASS  # (que el toque también le llegue a la fila, para deslizarla)

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed:
				_desde = e.global_position
			elif _desde.distance_to(e.global_position) < 36.0 and Rect2(Vector2.ZERO, size).has_point(e.position):
				tocada.emit(id)

	func _draw() -> void:
		var r := Rect2(Vector2(5, 5), size - Vector2(10, 10))
		draw_style_box(UI.ficha("rosa" if elegida else "blanco", Color.WHITE, true), r)
		if imagen != null:
			# (la miniatura trae aire a los costados: se muestra la franja del medio, del alto de la tarjeta)
			var alto := float(imagen.get_height()) * 0.97
			var ancho := alto * r.size.x / r.size.y
			draw_texture_rect_region(imagen, r.grow(-10.0),
				Rect2((imagen.get_width() - ancho) / 2.0, imagen.get_height() - alto, ancho, alto))
		if candado:
			UI.draw_pieza(self, "candado", Vector2(r.end.x - 46.0, r.position.y + 50.0), 92.0)


## El "x2" de los rollers: lo que se junta vale doble mientras el aro tenga color (se va vaciando: sin números ni
## cuenta regresiva). Al final late un poquito.
class Multi extends Control:
	var queda := 1.0
	var _entra := 0.0
	var _t := 0.0
	var _puesto := false

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		visible = false

	func mostrar() -> void:
		visible = true
		_puesto = true
		queda = 1.0
		_t = 0.0

	func ocultar(ya := false) -> void:
		_puesto = false
		if ya:
			_entra = 0.0
			visible = false

	func _process(delta: float) -> void:
		if not visible:
			return
		_t += delta
		_entra = move_toward(_entra, 1.0 if _puesto else 0.0, delta / 0.2)
		if not _puesto and _entra <= 0.0:
			visible = false
		queue_redraw()

	func _draw() -> void:
		var c := size / 2.0
		var k := _entra + 0.22 * sin(_entra * PI)  # entra con un rebote
		if queda < 0.25 and _puesto:
			k *= 1.0 + 0.05 * sin(_t * 10.0)
		var r := minf(size.x, size.y) * 0.5 * 0.78 * k
		if r < 2.0:
			return
		draw_circle(c + Vector2(0, 7), r + 11.0, Color(0.29, 0.16, 0.43, 0.2))
		draw_circle(c, r + 11.0, Color.WHITE)
		draw_circle(c, r, UI.PINK)
		draw_arc(c, r * 0.74, deg_to_rad(205.0), deg_to_rad(262.0), 14, Color(1, 1, 1, 0.5), r * 0.13, true)
		if queda > 0.0:
			draw_arc(c, r + 5.5, -PI / 2.0, -PI / 2.0 + TAU * queda, 56, UI.TURQ, 9.0, true)
		var font := get_theme_default_font()
		var alto := int(r * 0.98)
		var ancho := font.get_string_size("x2", HORIZONTAL_ALIGNMENT_LEFT, -1, alto).x
		var pos := c + Vector2(-ancho / 2.0, alto * 0.33)
		draw_string_outline(font, pos, "x2", HORIZONTAL_ALIGNMENT_LEFT, -1, alto, 10, Color("b23c86"))
		draw_string(font, pos, "x2", HORIZONTAL_ALIGNMENT_LEFT, -1, alto, Color.WHITE)


## Las rayitas de velocidad de cuando va con los rollers: salen del medio hacia los bordes de la pantalla (ahí no
## tapan ni a Tiny ni el camino). Un solo dibujo de unas pocas líneas: no cuesta nada.
class Rapido extends Control:
	const N := 36
	var fuerza := 0.0
	var _t := 0.0

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		visible = false

	func _process(delta: float) -> void:
		var se_ve := fuerza > 0.01
		if se_ve != visible:
			visible = se_ve
		if se_ve:
			_t += delta
			queue_redraw()

	func _draw() -> void:
		var c := Vector2(size.x * 0.5, size.y * 0.47)
		var largo := size.length() * 0.5
		var puntos := PackedVector2Array()
		var colores := PackedColorArray()
		for i in N:
			var h := fposmod(sin(float(i) * 12.9898) * 43758.5453, 1.0)
			var h2 := fposmod(sin(float(i) * 78.233) * 12345.678, 1.0)
			var ang := (float(i) + h * 0.8) / float(N) * TAU
			var fase := fposmod(_t * (1.5 + h2 * 1.3) + h2, 1.0)
			var dir := Vector2(cos(ang), sin(ang))
			var d0 := largo * (0.44 + 0.5 * fase)
			var d1 := d0 + largo * (0.1 + 0.2 * fase)
			puntos.append(c + dir * d0)
			puntos.append(c + dir * d1)
			# (dos de cada tres, blancas; la otra, lila: sobre la nieve o un cielo claro las blancas solas no se ven)
			var tono := Color(1, 1, 1, 0.8) if i % 3 != 0 else Color(0.74, 0.6, 1.0, 0.7)
			tono.a *= fuerza * sin(fase * PI)
			colores.append(tono)
		draw_multiline_colors(puntos, colores, 7.0)
