extends Node
## Autoload "Game": navegación entre pantallas, botón Atrás de Android y
## opciones de prueba por línea de comando (ver CLAUDE.md).

const SCENES := {
	"splash": "res://scenes/splash.tscn",
	"menu": "res://scenes/main_menu.tscn",
	"memotest": "res://scenes/memotest/memotest.tscn",
	"puzzle": "res://scenes/puzzle/puzzle.tscn",
	"makeup": "res://scenes/makeup/makeup.tscn",
	"carrera": "res://scenes/carrera/carrera.tscn",
}

var current := "splash"
var greeted := false  ## el saludo del menú suena una sola vez por sesión
var args := {}
var preloaded := []  ## lo que precarga la pantalla de inicio (se guarda para que quede en memoria)
## Lo pesado de cada pantalla: se carga en otro hilo mientras se cierra el corazón (ver heart_to).
## Los modelos de Tiny del Maquillaje (carpetas con el mismo juego de archivos): "3" = Meshy 3 (pose A, busto +
## piernas), "4" = Meshy 4 (el que hizo Ezequiel en la página de Meshy: brazos al costado, cuerpo entero en una
## malla). Va TINY_MODEL; para probar el otro, --modelo=<3|4>.
const TINY_MODELS := {"3": "res://assets/models/tiny_meshy/", "4": "res://assets/models/tiny_meshy4/"}
const TINY_MODEL := "4"
## Los archivos del modelo que conviene cargar por adelantado (los que estén).
const TINY_FILES := ["tiny_busto.glb", "tiny_piernas.glb", "tiny_piernas.json", "zonas.png", "zonas2.png", "ojos.png",
	"parpados.png", "boca.png", "boca_color.png", "ojos_color.png", "celdas.json", "tiny_busto.json", "rostro.json"]
const HEAVY := {
	"makeup": ["res://assets/backgrounds/cuarto.jpg",
		"res://scripts/makeup/tiny_meshy.gdshader", "res://scripts/makeup/tiny_meshy_mechones.gdshader", "res://scripts/makeup/tiny_prenda.gdshader",
		"res://scripts/makeup/trazo.gdshader", "res://scripts/makeup/rellenar.gdshader",
		"res://scripts/makeup/eraser.gdshader"],
	"carrera": ["res://assets/models/tiny_carrera/tiny_carrera.glb",
		"res://assets/carrera/comun/moneda.glb", "res://assets/carrera/comun/corazon.glb",
		"res://scripts/carrera/moneda.gdshader", "res://scripts/carrera/destello.gdshader",
		"res://scripts/carrera/mundo.gdshader", "res://scripts/carrera/sombra.gdshader",
		"res://scripts/carrera/tiny_carrera.gdshader", "res://scripts/carrera/tiny_carrera_mechones.gdshader",
		"res://scripts/carrera/tiny_carrera_finos.gdshader", "res://scripts/carrera/tiny_carrera_calzado.gdshader",
		"res://scripts/carrera/tiny_carrera_prenda.gdshader"],
}
const TEST_FILE := "user://prueba.txt"  ## opciones de prueba para el celular (solo en las versiones de prueba)
var _loading := {}  ## lo que ya se pidió cargar en otro hilo y todavía no se retiró
## Lo que se cargó solo para la pantalla que está entrando (en la Carrera, el conjunto elegido): ella lo usa y lo
## vacía. No va a `preloaded`, que queda en memoria para siempre: cada conjunto son cuatro texturas de 2048 px.
var de_paso := []
## Lo que una pantalla quiere recordar mientras el juego esté abierto (la bolsa de las Tiny del Maquillaje). Va acá y
## no en una `static var` de su script: con una en makeup_elegir.gd (que el menú carga por adelantado en otro hilo,
## con el Maquillaje), al cerrar el juego quedaban sin liberar seis scripts de la interfaz y sus texturas (02/12/2026;
## las `static var` de otros scripts no lo hacen: no se sabe por qué esa sí).
var recuerdos := {}
var _mark_ms := 0
var _back_ms := -10000
var _frame_ms := 0
var _avg_ms := 0
var _avg_frames := 0
var _largo := 80  ## desde cuántos ms se avisa de un cuadro largo (prueba: --largo=<ms>, para ver trabas más chicas)
var _changing := false  ## hay una transición del corazón en marcha (mientras tanto no se cambia de pantalla)


func _ready() -> void:
	get_tree().root.theme = UI.make_theme()
	set_process(OS.is_debug_build())
	# Se leen también los argumentos del motor: PowerShell se come el "--"
	# que separa los argumentos del juego (ver tools/run_limited.ps1).
	var given := OS.get_cmdline_args() + OS.get_cmdline_user_args()
	# En las versiones de prueba también se leen de user://prueba.txt (separadas por espacios o renglones): al celular
	# no le llegan por la línea de comandos; el archivo se escribe con adb (ver CLAUDE.md, "Probar en el celular").
	if OS.is_debug_build() and FileAccess.file_exists(TEST_FILE):
		given.append_array(FileAccess.get_file_as_string(TEST_FILE).replace("\n", " ").split(" ", false))
	for a in given:
		var kv := a.strip_edges().trim_prefix("--").split("=", true, 1)
		if kv[0] in ["scene", "shot", "wait", "level", "autoplay", "peek", "turn", "zoom", "blink", "talk", "accesorio",
				"via", "frames", "every", "ajustes", "sin", "look", "tab", "bandeja", "grupo", "escala", "modelo", "pelo", "vivo",
				"lupa", "avanza", "vista3d", "skin", "mini", "gira", "imagen", "rota", "festejo", "record", "ranking", "edad", "records", "pregunta", "largo", "lugar", "elige", "solo", "cuenta", "desafio", "modos", "cual", "tiny", "guia", "elegir", "piezas", "demo", "grande", "anuncios", "seguir", "sombras", "lod", "tinylod", "rollers", "luz", "premium", "grandes", "album", "avisos"]:
			args[kv[0]] = kv[1] if kv.size() > 1 else ""
	_largo = int(args.get("largo", _largo))
	# Capturas a 1080 x 1920 aunque la ventana sea más chica (para la ficha de Play; las pantallas de la PC miden 1080
	# de alto): con --grande y --resolution 540x960 la pantalla entera se dibuja al tamaño de diseño y se achica para
	# mostrarla; la captura sale de 1080 x 1920.
	if args.has("grande"):
		get_tree().root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	# Las tablas con otros jugadores: solo si ya se pasó la pantalla de edad como grande (un cuadro después: ya
	# están todos los autoloads).
	Ranking.arrancar.call_deferred()
	Premium.arrancar.call_deferred()
	if args.has("scene"):
		if args.get("via") == "corazon":  # prueba de la transición: desde el menú, con el corazón
			go.call_deferred("menu")
			get_tree().create_timer(0.8).timeout.connect(heart_to.bind(args["scene"]))
		else:
			go.call_deferred(args["scene"])
	if args.has("shot"):
		_take_shot()


## Carga por adelantado, en otro hilo, lo pesado de una pantalla (la pide el menú cuando ya está quieto): al entrar
## ya está en memoria y el corazón casi no espera.
func warm_up(scene_id: String) -> void:
	for p in [SCENES[scene_id]] + _heavy(scene_id):
		_request(p)


## Lo pesado de una pantalla: la lista fija (HEAVY) y, en el Maquillaje, las tarjetas de la ropa (según looks.json).
func _heavy(scene_id: String) -> Array:
	var out: Array = HEAVY.get(scene_id, []).duplicate()
	if scene_id == "makeup":
		for f: String in TINY_FILES:
			if ResourceLoader.exists(tiny_dir() + f):
				out.append(tiny_dir() + f)
	var looks := "res://assets/ropa/looks.json"
	if scene_id == "makeup" and ResourceLoader.exists(looks):
		out.append("res://scripts/makeup/makeup_tray.gd")
		out.append(looks)
		for id: String in (load(looks).data as Dictionary).get("orden", []):
			out.append("res://assets/ropa/mini_%s.png" % id)
	return out


## ¿Hay una transición del corazón en marcha? (Mientras el telón se mueve, la pantalla que entra no hace nada pesado.)
func en_transicion() -> bool:
	return _changing


## Lo que una pantalla necesita apenas entra y no conviene dejar en memoria después (ver de_paso).
func _de_paso(scene_id: String) -> Array:
	if scene_id == "carrera":
		return CarreraTiny.rutas_de_entrada(String(args.get("skin", "")))
	return []


## La carpeta del modelo de Tiny en uso.
func tiny_dir() -> String:
	var dir: String = TINY_MODELS.get(args.get("modelo", TINY_MODEL), TINY_MODELS[TINY_MODEL])
	# (el APK lleva solo el modelo en uso: si se pide el otro y no está, va el de siempre)
	return dir if ResourceLoader.exists(dir + "tiny_busto.json") else TINY_MODELS[TINY_MODEL]


func _request(path: String) -> void:
	if not _loading.has(path):
		_loading[path] = true
		ResourceLoader.load_threaded_request(path)


## Cuántos px reales mide un px de diseño en la pantalla de ese nodo: las vistas 3D se dibujan a esa resolución.
## (Con --grande la pantalla se dibuja al tamaño de diseño: 1.)
func px_reales(de: Node) -> float:
	return 1.0 if args.has("grande") else de.get_viewport().get_final_transform().get_scale().x


## Para medir dónde se va el tiempo al entrar a una pantalla (solo en las versiones de prueba): escribe cuánto pasó
## desde la marca anterior.
func mark(label: String) -> void:
	if not OS.is_debug_build():
		return
	var now := Time.get_ticks_msec()
	print("[tiempos] %s: %d ms" % [label, now - _mark_ms])
	_mark_ms = now


## En las versiones de prueba, avisa de cada cuadro que tarda mucho (más de 80 ms) y, cada 3 segundos, de cuánto
## tarda un cuadro en promedio en la pantalla en la que se está: sirve para encontrar trabas y ver si va fluido en
## el celular (adb logcat -s godot).
func _process(_delta: float) -> void:
	var now := Time.get_ticks_msec()
	var ms := now - _frame_ms
	_frame_ms = now
	if ms > _largo and ms < 5000:
		print("[tiempos] cuadro largo: %d ms (%s)" % [ms, current])
	_avg_frames += 1
	if now - _avg_ms >= 3000:
		print("[tiempos] %s: %.1f ms por cuadro" % [current, float(now - _avg_ms) / _avg_frames])
		_avg_ms = now
		_avg_frames = 0


func go(scene_id: String) -> void:
	current = scene_id
	Sfx.music_for(scene_id)
	get_tree().change_scene_to_file(SCENES[scene_id])


## Cambia de pantalla fundiendo a rosa claro y de vuelta.
func fade_to(scene_id: String) -> void:
	var layer := CanvasLayer.new()
	layer.layer = 100
	add_child(layer)
	var curtain := ColorRect.new()
	curtain.color = Color("fbe3ef", 0.0)
	curtain.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	layer.add_child(curtain)
	var tw := create_tween()
	tw.tween_property(curtain, "color:a", 1.0, 0.3)
	tw.tween_callback(go.bind(scene_id))
	tw.tween_property(curtain, "color:a", 0.0, 0.45).set_delay(0.05)
	tw.tween_callback(layer.queue_free)


## Transición con un corazón: el telón se cierra sobre la pantalla con brillitos y en el medio aparece un corazón
## blanco que late. Lo pesado de la pantalla nueva se carga en otro hilo (el menú ya lo pide por adelantado, ver
## warm_up). Armar la pantalla y dibujarla por primera vez traba algunos cuadros (más la primera vez después de
## instalar, que el celular arma sus programas de dibujo): eso se hace con el corazón quieto, entre un latido y el
## otro, así lo que se ve moverse nunca va a los saltos. Cuando la pantalla avisa que está lista (señal "listo"),
## termina el latido y el telón se abre.
func heart_to(scene_id: String) -> void:
	if _changing:  # ya hay una en marcha (dos toques seguidos)
		return
	_changing = true
	var path: String = SCENES[scene_id]
	var heavy: Array = _heavy(scene_id)
	var paso: Array = _de_paso(scene_id)
	mark("corazón: empieza")
	for p in [path] + heavy + paso:
		_request(p)
	var layer := CanvasLayer.new()
	layer.layer = 100
	add_child(layer)
	var curtain := ColorRect.new()
	curtain.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	curtain.mouse_filter = Control.MOUSE_FILTER_STOP  # mientras tanto no se toca nada
	var mat := ShaderMaterial.new()
	mat.shader = load("res://scripts/ui/heart_iris.gdshader")
	curtain.material = mat
	layer.add_child(curtain)
	var waiting := LoadingHeart.new()  # late en el medio mientras se carga
	waiting.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	waiting.mouse_filter = Control.MOUSE_FILTER_IGNORE
	waiting.modulate.a = 0.0
	layer.add_child(waiting)
	var view := get_viewport().get_visible_rect().size
	mat.set_shader_parameter("aspecto", view.x / view.y)
	var sparkles := _iris_sparkles(view)
	layer.add_child(sparkles)
	Sfx.play("brillo")
	var set_size := func(v: float) -> void: mat.set_shader_parameter("tam", v)
	# El tamaño con el que el agujero justo deja de tocar la pantalla (lo último que destapa son las esquinas de
	# abajo): con uno fijo más grande, al cerrar no se veía nada al principio y al abrir quedaba tapando los toques
	# un rato después de haberse abierto.
	var full := (1.0 + view.x / view.y) / 1.1 * 1.02
	set_size.call(full)
	var tw := create_tween()
	tw.tween_method(set_size, full, 0.0, 0.5).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	# El corazón blanco aparece y da su primer latido mientras el telón se cierra hacia él: cuando termina de
	# cerrarse, queda quieto y ahí se arma la pantalla nueva.
	get_tree().create_timer(0.5 - LoadingHeart.ACTIVE * LoadingHeart.BEAT).timeout.connect(waiting.appear)
	await tw.finished
	mark("corazón: cerrado")
	de_paso.clear()
	for p in [path] + heavy + paso:
		while ResourceLoader.load_threaded_get_status(p) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			await get_tree().process_frame
		if p != path and ResourceLoader.load_threaded_get_status(p) == ResourceLoader.THREAD_LOAD_LOADED:
			# así load() la encuentra ya cargada
			(de_paso if p in paso else preloaded).append(ResourceLoader.load_threaded_get(p))
			_loading.erase(p)
	mark("corazón: todo cargado")
	# Armar la pantalla nueva traba algunos cuadros: se hace con el corazón quieto, entre un latido y el otro
	# (antes caía justo cuando aparecía y latía, y se veía a los saltos).
	await waiting.wait_beat(0.4)
	mark("corazón: latido")
	current = scene_id
	Sfx.music_for(scene_id)
	var scene := ResourceLoader.load_threaded_get(path) as PackedScene
	_loading.erase(path)
	if scene != null:
		get_tree().change_scene_to_packed(scene)
	else:
		get_tree().change_scene_to_file(path)
	# La pantalla nueva entra al final de este cuadro o del que sigue (según en qué momento del cuadro se pidió):
	# si se miraba una sola vez, a veces todavía no estaba y el corazón se abría antes de tiempo.
	for i in 10:
		await get_tree().process_frame
		if get_tree().current_scene != null:
			break
	var node := get_tree().current_scene
	if node != null and node.has_signal("listo"):
		var timeout := get_tree().create_timer(10.0)
		var done := [false]
		node.listo.connect(func() -> void: done[0] = true, CONNECT_ONE_SHOT)
		while not done[0] and timeout.time_left > 0.0:
			await get_tree().process_frame
	await RenderingServer.frame_post_draw
	mark("corazón: pantalla lista")
	if OS.is_debug_build():
		print("[tiempos] corazón latiendo: %d cuadros, %d de más de 34 ms, el más largo %d ms"
			% [waiting.frames, waiting.slow, int(waiting.worst)])
	await waiting.wait_beat()
	var open_us := Time.get_ticks_usec()
	var out := waiting.create_tween().set_parallel()  # el corazón blanco se agranda y se va: "se abre"
	out.tween_property(waiting, "modulate:a", 0.0, 0.22)
	out.tween_property(waiting, "_grow", 1.9, 0.22)
	sparkles.restart()
	tw = create_tween()
	tw.tween_method(set_size, 0.0, full, 0.6).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	await tw.finished
	layer.queue_free()
	_changing = false
	if OS.is_debug_build():  # ¿se trabó algún cuadro mientras se abría?
		print("[tiempos] corazón abriéndose: el cuadro más largo, %d ms" % int(waiting.worst_since(open_us)))


## Corazón blanco que late en el medio del telón mientras se carga la pantalla nueva: aparece con un rebote y late
## de a dos golpes, como un corazón de verdad.
class LoadingHeart extends Control:
	const BEAT := 0.9     ## segundos por latido
	const ACTIVE := 0.42  ## parte del latido en la que algo se mueve (después queda quieto hasta el siguiente)
	var frames := 0     ## para medir si se traba (ver Game.mark): cuadros, cuántos largos y el más largo (ms)
	var slow := 0
	var worst := 0.0
	var _t := 0.0
	var _grow := 0.0
	var _on := false
	var _start_us := 0
	var _last_us := 0
	var _long: Array[Vector2] = []  ## cuadros largos: cuándo (us) y cuánto (ms)

	## El cuadro más largo (ms) desde ese momento (us).
	func worst_since(us: int) -> float:
		var w := 0.0
		for f in _long:
			if f.x >= us:
				w = maxf(w, f.y)
		return w

	func appear() -> void:
		_on = true
		_t = 0.0
		_start_us = Time.get_ticks_usec()
		_last_us = _start_us
		modulate.a = 1.0
		create_tween().tween_property(self, "_grow", 1.0, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

	## Espera a que termine el latido que está dando (así no se corta a la mitad; si recién aparece, da uno). Con
	## "quieto", además pide que por delante queden al menos esos segundos de corazón quieto: si no, espera al
	## final del latido que sigue (para lo pesado, que tiene que caber en la pausa).
	func wait_beat(quieto := 0.0) -> void:
		var ph := fmod((Time.get_ticks_usec() - _start_us) / 1e6, BEAT)
		var falta := 0.0
		if ph < ACTIVE * BEAT:
			falta = ACTIVE * BEAT - ph
		elif BEAT - ph < quieto:
			falta = BEAT - ph + ACTIVE * BEAT
		if falta > 0.0:
			await get_tree().create_timer(falta).timeout

	func _process(_delta: float) -> void:
		if not _on:
			return
		# Late con el reloj de verdad: si un cuadro tarda, el latido sigue a tiempo (con el tiempo del motor, que
		# recorta los cuadros largos, se atrasaba y se veía en cámara lenta).
		var now := Time.get_ticks_usec()
		var ms := (now - _last_us) / 1000.0
		_last_us = now
		_t = (now - _start_us) / 1e6
		frames += 1
		worst = maxf(worst, ms)
		if ms > 34.0:
			slow += 1
			_long.append(Vector2(now, ms))
		queue_redraw()

	func _bump(x: float, at: float) -> float:
		return exp(-pow((x - at) / 0.07, 2.0))

	func _draw() -> void:
		if not _on:
			return
		var ph := fmod(_t, BEAT) / BEAT
		var k := _grow * (1.0 + 0.2 * _bump(ph, 0.09) + 0.12 * _bump(ph, 0.28))
		if k < 0.02:  # todavía no creció (un corazón de tamaño 0 no se puede dibujar)
			return
		var c := size / 2.0
		# Un halo que se abre con cada latido. Todo lo que se mueve pasa en la primera mitad del latido: en la
		# segunda el corazón queda quieto, y ahí es cuando se arma la pantalla nueva.
		var ring := smoothstep(0.08, ACTIVE, ph)
		if ring > 0.0 and ring < 1.0:
			draw_arc(c + Vector2(0, -10), 134.0 + 90.0 * ring, 0.0, TAU, 48,
				Color(1, 1, 1, 0.4 * (1.0 - ring) * _grow), 10.0, true)
		Doodles.fill(self, Doodles.heart(c, 112.0 * k), Color(1, 1, 1, 0.95), 6.0)


func _iris_sparkles(view: Vector2) -> CPUParticles2D:
	var p := CPUParticles2D.new()
	p.position = view / 2.0
	p.amount = 40
	p.lifetime = 0.9
	p.one_shot = true
	p.explosiveness = 0.6
	p.emission_shape = CPUParticles2D.EMISSION_SHAPE_SPHERE
	p.emission_sphere_radius = 160.0
	p.spread = 180.0
	p.gravity = Vector2.ZERO
	p.initial_velocity_min = 250.0
	p.initial_velocity_max = 650.0
	p.scale_amount_min = 0.4
	p.scale_amount_max = 1.1
	var g := Gradient.new()
	g.colors = PackedColorArray([Color.WHITE, Color(1, 0.9, 0.6, 0)])
	p.color_ramp = g
	var dot := GradientTexture2D.new()
	var dg := Gradient.new()
	dg.colors = PackedColorArray([Color(1, 1, 0.95), Color(1, 1, 1, 0)])
	dot.gradient = dg
	dot.fill = GradientTexture2D.FILL_RADIAL
	dot.fill_from = Vector2(0.5, 0.5)
	dot.fill_to = Vector2(1.0, 0.5)
	dot.width = 48
	dot.height = 48
	p.texture = dot
	p.emitting = true
	return p


func _notification(what: int) -> void:
	# Botón/gesto "Atrás" de Android: desde un juego vuelve al menú.
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		# Un mismo "Atrás" puede llegar dos veces seguidas (el segundo encontraba ya el menú y cerraba el juego).
		var now := Time.get_ticks_msec()
		var again := now - _back_ms < 600
		_back_ms = now
		if OS.is_debug_build():
			print("[atrás] desde ", current, " (repetido)" if again else "")
		if again or _changing:
			return
		for o in get_tree().get_nodes_in_group("cierra_con_atras"):  # un panel abierto: Atrás lo cierra
			if o.visible:
				o.close()
				return
		if current in ["menu", "splash"]:
			get_tree().quit()
		else:
			go("menu")


## Captura de prueba; con --frames=N guarda N seguidas (cada --every segundos) para armar un GIF.
func _take_shot() -> void:
	await get_tree().create_timer(float(args.get("wait", "2"))).timeout
	var n := int(args.get("frames", "1"))
	for i in n:
		await RenderingServer.frame_post_draw
		var path: String = args["shot"]
		if n > 1:
			path = path.get_basename() + "_%03d.png" % i
		get_viewport().get_texture().get_image().save_png(path)
		if i < n - 1:
			await get_tree().create_timer(float(args.get("every", "0.1"))).timeout
	# Lo que se pidió por adelantado en otro hilo y nadie retiró (el menú pide el Maquillaje y la Carrera) se retira
	# antes de cerrar: si no, al salir queda como "resources still in use" y tapa los avisos de verdad.
	for p: String in _loading.keys():
		if ResourceLoader.load_threaded_get_status(p) == ResourceLoader.THREAD_LOAD_LOADED:
			ResourceLoader.load_threaded_get(p)
	_loading.clear()
	get_tree().quit()
