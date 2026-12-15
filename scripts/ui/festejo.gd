class_name Festejo
extends Control
## El final del Memotest (el del Rompecabezas es otro: ahí Tiny tapaba la imagen, ver puzzle.gd): en vez de un cartel, Tiny festeja en el medio de la pantalla (la del
## modelo nuevo, con esqueleto: la misma de la Carrera, con el conjunto que se eligió ahí) y abajo quedan los botones
## para seguir: repetir, el nivel que sigue y la casita. Pedido de Ezequiel (30/11/2026): "Saquemos este cartel de
## "Muy bien" cuando termina un juego. Que aparezca la nueva Tiny festejando".
## El modelo es pesado: preparar() lo pide en otro hilo (el juego la llama con el cartel de niveles en pantalla) y,
## cuando llega, también se arma en otro hilo, fuera del árbol (crear el esqueleto y las piezas era un cuadro de 0,1 s
## en el celular, con el juego ya en marcha: medido el 01/12/2026); en el hilo del juego solo se la cuelga de la
## vista 3D y se la dibuja una vez sin mostrarla (lo que el celular arma la primera vez que dibuja algo, lo arma ahí
## y no al festejar), de a un paso por cuadro (_armar_paso). Si el juego avisa que empezó a mover cosas (agitar(): se
## reparten las cartas) y Tiny todavía no empezó a armarse, se espera CALMA segundos. Si se gana antes de que esté,
## los botones salen igual y Tiny aparece apenas termina.

signal otra_vez
signal siguiente

const SHADERS := ["res://scripts/carrera/sombra.gdshader", "res://scripts/carrera/tiny_carrera.gdshader",
	"res://scripts/carrera/tiny_carrera_mechones.gdshader", "res://scripts/carrera/tiny_carrera_finos.gdshader",
	"res://scripts/carrera/tiny_carrera_calzado.gdshader", "res://scripts/carrera/tiny_carrera_prenda.gdshader"]
const RECORDS := "user://carrera.cfg"  ## de ahí sale el conjunto elegido en la Carrera (acá solo se lee)
const DISTANCIA := 7.4       ## de la cámara a Tiny (m): de lejos y con poco ángulo, casi sin perspectiva
const PIES := 0.67           ## parte del alto de la pantalla donde apoya los pies
const VISTA := 0.74          ## parte del alto de la pantalla que ocupa la vista 3D (desde arriba)
const PX_POR_M := 700.0      ## tamaño de Tiny: px de diseño por metro (menos si la pantalla es baja)
const ALTO_FESTEJO := 2.5    ## hasta dónde llega saltando con los brazos arriba (m): tiene que entrar
const PIXELS_3D := 2500000.0
const FILA_ARRIBA := 392     ## px desde abajo de la pantalla hasta el borde de arriba de los botones
const CALMA := 2.6           ## segundos desde agitar() hasta empezar a armar a Tiny (si no hace falta antes)

var boton_sigue: IconButton  ## el del nivel que sigue (el juego lo esconde en el último nivel, si quiere)

var _fondo: ColorRect
var _halo: TextureRect
var _view: SubViewport
var _rect: TextureRect
var _fila: HBoxContainer
var _marcador: Marcador  ## el tiempo de la partida y el récord del nivel (si el juego los pasa)
var _camara: Camera3D
var _tiny: CarreraTiny
var _skin := ""
var _pedidos: Array[String] = []
var _guardados: Array[Resource] = []  ## lo cargado, a mano: así load() lo encuentra ya en memoria
var _estado := 0   ## 0 sin pedir, 1 cargando o armándose, 2 armada
var _paso := 0     ## por dónde va el armado (ver _armar_paso)
var _calma_ms := 0 ## antes de ese momento no se empieza a armar (ver agitar())
var _tarea := -1   ## la tarea que arma a Tiny en otro hilo (-1 = ninguna)
var _armado_ms := 0.0  ## lo que tardó esa tarea
var _abierto := false
var _ms := 0
var _probado := false


func _init() -> void:
	visible = false
	mouse_filter = MOUSE_FILTER_STOP  # mientras festeja no se toca el juego de abajo
	_fondo = ColorRect.new()
	_fondo.color = Color("6b4aa6", 0.5)
	_fondo.mouse_filter = MOUSE_FILTER_IGNORE
	_fondo.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(_fondo)
	# Una luz suave detrás de Tiny, para que se despegue del juego que queda atrás.
	_halo = TextureRect.new()
	var g := GradientTexture2D.new()
	g.fill = GradientTexture2D.FILL_RADIAL
	g.fill_from = Vector2(0.5, 0.5)
	g.fill_to = Vector2(1.0, 0.5)
	g.width = 256
	g.height = 256
	var gr := Gradient.new()
	gr.set_color(0, Color(1.0, 0.98, 1.0, 0.95))
	gr.set_color(1, Color(1.0, 0.92, 1.0, 0.0))
	gr.add_point(0.5, Color(1.0, 0.94, 1.0, 0.6))
	g.gradient = gr
	_halo.texture = g
	_halo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_halo.stretch_mode = TextureRect.STRETCH_SCALE
	_halo.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_halo)
	_view = SubViewport.new()
	_view.transparent_bg = true
	_view.own_world_3d = true
	_view.msaa_3d = Viewport.MSAA_2X
	_view.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_view.size = Vector2i(64, 64)
	add_child(_view)
	_camara = Camera3D.new()
	_camara.keep_aspect = Camera3D.KEEP_WIDTH
	_camara.near = 0.5
	_camara.far = 30.0
	_view.add_child(_camara)
	_rect = TextureRect.new()
	_rect.texture = _view.get_texture()
	_rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_rect.stretch_mode = TextureRect.STRETCH_SCALE
	_rect.mouse_filter = MOUSE_FILTER_IGNORE
	_rect.modulate.a = 0.0
	add_child(_rect)
	_fila = fila_botones(func() -> void: otra_vez.emit(), func() -> void: siguiente.emit())
	add_child(_fila)
	boton_sigue = _fila.get_child(1)
	_marcador = Marcador.new()
	add_child(_marcador)
	set_process(false)


## Los botones del final de un juego, abajo y al medio: repetir, el nivel que sigue y la casita (también los usa el
## final del Rompecabezas).
static func fila_botones(otra: Callable, sigue: Callable) -> HBoxContainer:
	var fila := HBoxContainer.new()
	fila.alignment = BoxContainer.ALIGNMENT_CENTER
	fila.add_theme_constant_override("separation", 56)
	fila.anchor_left = 0.0
	fila.anchor_right = 1.0
	fila.anchor_top = 1.0
	fila.anchor_bottom = 1.0
	fila.offset_top = -FILA_ARRIBA
	fila.offset_bottom = -FILA_ARRIBA + 200
	var b_otra := IconButton.make("replay", UI.TURQ, 200)
	b_otra.pressed.connect(otra)
	fila.add_child(b_otra)
	var b_sigue := IconButton.make("next", UI.PINK, 200)
	b_sigue.pressed.connect(sigue)
	fila.add_child(b_sigue)
	var casa := IconButton.make("home", UI.VIOLET, 200)
	casa.pressed.connect(Game.go.bind("menu"))
	fila.add_child(casa)
	return fila


## Los botones de la fila aparecen de a uno, con rebote, después de `espera` segundos.
static func aparecer(fila: HBoxContainer, espera := 0.35) -> void:
	var k := 0
	for b: Control in fila.get_children():
		if not b.visible:
			continue
		b.scale = Vector2.ZERO
		b.create_tween().tween_property(b, "scale", Vector2.ONE, 0.4).set_delay(espera + 0.1 * k) \
			.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		k += 1


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	resized.connect(_acomodar)
	_acomodar.call_deferred()


## Lo que hace falta para mostrar a Tiny: el modelo, sus shaders y el conjunto elegido en la Carrera.
func _rutas() -> Array[String]:
	var out: Array[String] = [CarreraTiny.MODELO]
	for s: String in SHADERS:
		out.append(s)
	_skin = ""
	if ResourceLoader.exists(CarreraTiny.SKINS_DATOS):
		var datos: Dictionary = load(CarreraTiny.SKINS_DATOS).data
		var cfg := ConfigFile.new()
		cfg.load(RECORDS)  # (si no existe queda vacío)
		# (el guardado si todavía se ofrece; si no, el primero: nunca el de base, la ropa blanca)
		var id := CarreraTiny.elegido(datos, String(cfg.get_value("carrera", "skin", "")), String(Game.args.get("skin", "")))
		var info: Dictionary = (datos.get("skins", {}) as Dictionary).get(id, {})
		if id != "" and not info.is_empty() and ResourceLoader.exists(CarreraTiny.SKINS + id + ".glb"):
			_skin = id
			out.append(CarreraTiny.SKINS + id + ".glb")
			if String(info.get("cuerpo", "")) != "":
				out.append(CarreraTiny.SKINS + "cuerpo_%s.jpg" % String(info.cuerpo))
			if bool(info.get("mascara", false)):
				out.append(CarreraTiny.SKINS + id + "_mascara.png")
	return out


## Empieza a cargar a Tiny en otro hilo (llamarla al empezar la partida: cuando se gana ya está lista).
func preparar() -> void:
	if _estado != 0 or DisplayServer.get_name() == "headless":
		return
	_estado = 1
	_ms = Time.get_ticks_msec()
	for r in _rutas():
		if not ResourceLoader.has_cached(r):
			ResourceLoader.load_threaded_request(r)
			_pedidos.append(r)
	set_process(true)


## El juego avisa que empezó a mover cosas (se reparten las cartas): si Tiny todavía no empezó a armarse, se espera
## CALMA segundos antes de empezar.
func agitar() -> void:
	_calma_ms = Time.get_ticks_msec() + int(CALMA * 1000.0)


func _process(delta: float) -> void:
	if _estado == 1:
		if _paso == 0:
			if not _abierto and Time.get_ticks_msec() < _calma_ms:
				return
			for r in _pedidos:
				if ResourceLoader.load_threaded_get_status(r) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
					return
		_armar_paso()
		# (prueba: --sin=pasos la arma de un saque, en un solo cuadro, como antes)
		while _estado == 1 and "pasos" in String(Game.args.get("sin", "")):
			_armar_paso()
	elif _estado == 2 and _abierto:
		_tiny.avanzar(delta, 1.0, 1.0)


## El armado de Tiny, de a un paso por cuadro para que ninguno trabe: (0) se lanza en otro hilo lo pesado (crear el
## modelo y el conjunto, fuera del árbol: ahí no se dibuja ni se anima nada); (1) cuando terminó, entra a la vista 3D;
## (2) se dibuja una vez sin mostrarla; (3) lista.
func _armar_paso() -> void:
	var de_un_saque := "pasos" in String(Game.args.get("sin", ""))  # (prueba: todo en el hilo del juego, como antes)
	var t := Time.get_ticks_usec()
	match _paso:
		0:
			for r in _pedidos:
				if ResourceLoader.load_threaded_get_status(r) == ResourceLoader.THREAD_LOAD_LOADED:
					_guardados.append(ResourceLoader.load_threaded_get(r))
			_pedidos.clear()
			var sombra := ShaderMaterial.new()
			sombra.shader = load("res://scripts/carrera/sombra.gdshader")
			sombra.set_shader_parameter("curva", Vector2.ZERO)
			sombra.set_shader_parameter("fuerza", 0.16)
			_tiny = CarreraTiny.new()
			if de_un_saque:
				_armar_fuera(sombra)
			else:
				_tarea = WorkerThreadPool.add_task(_armar_fuera.bind(sombra), false, "Tiny del festejo")
		1:
			if _tarea != -1:
				if not WorkerThreadPool.is_task_completed(_tarea):
					return  # (todavía se está armando: se vuelve a mirar en el cuadro que viene)
				WorkerThreadPool.wait_for_task_completion(_tarea)
				_tarea = -1
			_view.add_child(_tiny)
			_acomodar()
		2:
			if not _abierto:
				_view.render_target_update_mode = SubViewport.UPDATE_ONCE
		_:
			_estado = 2
			if OS.is_debug_build():
				print("[tiempos] festejo: Tiny lista en %d ms (conjunto: %s; armarla, %.1f ms%s)" % [
					Time.get_ticks_msec() - _ms, _skin, _armado_ms, " en el hilo del juego" if de_un_saque else " en otro hilo"])
			if _abierto:
				_mostrar_tiny()
	if OS.is_debug_build() and _paso < 3:
		print("[tiempos] festejo: paso %d en %.1f ms" % [_paso, (Time.get_ticks_usec() - t) / 1000.0])
	_paso += 1


## Lo pesado del armado: el modelo, el conjunto y la pose. Corre en otro hilo, con Tiny todavía fuera del árbol (los
## nodos que no están en el árbol se pueden armar desde cualquier hilo).
func _armar_fuera(sombra: Material) -> void:
	var t := Time.get_ticks_usec()
	_tiny.armar(sombra)
	_tiny.vestir(_skin)
	_tiny.posar(0.0)
	_armado_ms = (Time.get_ticks_usec() - t) / 1000.0


## La vista 3D ocupa la parte de arriba de la pantalla, a la resolución real; Tiny apoya los pies en PIES.
func _acomodar() -> void:
	if size.x < 2.0:
		return
	_rect.position = Vector2.ZERO
	_rect.size = Vector2(size.x, size.y * VISTA)
	var pies_y := size.y * PIES
	var ppm := minf(PX_POR_M, (pies_y - 40.0) / ALTO_FESTEJO)
	_rect.pivot_offset = Vector2(size.x / 2.0, pies_y)
	var pantalla := get_viewport().get_final_transform().get_scale().x  # px de diseño -> px reales
	_view.size = Vector2i((_rect.size * pantalla).round())
	_view.scaling_3d_scale = clampf(sqrt(PIXELS_3D / maxf(float(_view.size.x) * float(_view.size.y), 1.0)), 0.75, 1.0)
	var mira := (pies_y - _rect.size.y / 2.0) / ppm  # a qué altura (m) queda el medio de la vista
	_camara.fov = rad_to_deg(2.0 * atan(size.x / ppm / 2.0 / DISTANCIA))
	_camara.position = Vector3(0, mira, DISTANCIA)
	_camara.look_at(Vector3(0, mira, 0))
	var lado := 1.75 * ppm * 1.5
	_halo.size = Vector2(lado, lado)
	_halo.position = Vector2(size.x / 2.0 - lado / 2.0, pies_y - 0.95 * ppm - lado / 2.0)


func _mostrar_tiny() -> void:
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_tiny.posar(0.0)
	_tiny.anim.play("festejo", 0.0)
	_tiny.anim.seek(0.0, true)
	_rect.scale = Vector2(0.7, 0.7)
	var tw := create_tween().set_parallel()
	tw.tween_property(_rect, "modulate:a", 1.0, 0.18)
	tw.tween_property(_rect, "scale", Vector2.ONE, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## `tiempo`: lo que se tardó (segundos; 0 = no se muestra); `mejor`: el récord del nivel; `nuevo`: se lo superó.
func open(tiempo := 0.0, mejor := 0.0, nuevo := false) -> void:
	if _abierto:
		return
	_abierto = true
	visible = true
	# el marcador, entre los pies de Tiny y los botones
	_marcador.mostrar(tiempo, mejor, nuevo, Vector2(size.x / 2.0, (size.y * PIES + size.y - FILA_ARRIBA) / 2.0 + 18.0), 0.7)
	preparar()  # (por si el juego no la pidió antes)
	_rect.modulate.a = 0.0
	_fondo.modulate.a = 0.0
	_halo.modulate.a = 0.0
	var tw := create_tween().set_parallel()
	tw.tween_property(_fondo, "modulate:a", 1.0, 0.2)
	tw.tween_property(_halo, "modulate:a", 1.0, 0.5)
	aparecer(_fila)
	if _estado == 2:
		_mostrar_tiny()
	# (prueba: --festejo=otra o --festejo=sigue tocan solos ese botón a los 2,5 s, una vez)
	var prueba := String(Game.args.get("festejo", ""))
	if prueba != "" and not _probado:
		_probado = true
		await get_tree().create_timer(2.5).timeout
		print("festejo: prueba ", prueba)
		if prueba == "sigue":
			siguiente.emit()
		else:
			otra_vez.emit()


func close() -> void:
	if not _abierto:
		return
	_abierto = false
	visible = false
	_view.render_target_update_mode = SubViewport.UPDATE_DISABLED
	if _estado == 2:
		_tiny.posar(0.0)


func _exit_tree() -> void:
	for r in _pedidos:  # lo pedido que no se llegó a usar se retira (si no, queda en memoria hasta cerrar el juego)
		if ResourceLoader.load_threaded_get_status(r) == ResourceLoader.THREAD_LOAD_LOADED:
			ResourceLoader.load_threaded_get(r)
	if _tarea != -1:  # (se sale con Tiny a medio armar: se espera a que el otro hilo termine)
		WorkerThreadPool.wait_for_task_completion(_tarea)
		_tarea = -1
	if _tiny != null and not _tiny.is_inside_tree():  # (todavía no colgaba de nada)
		_tiny.free()
		_tiny = null
