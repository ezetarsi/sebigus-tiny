extends Control
## Rompecabezas: arrastrar las piezas a su lugar sobre la imagen guía.
## Cada partida se corta distinto (ver PuzzleCutter); si una pieza se suelta
## lejos de su lugar, vuelve sola a la bandeja.

const LEVELS := [
	{"name": "Fácil", "cols": 2, "rows": 2, "color": UI.TURQ, "ghost": 0.45},
	{"name": "Medio", "cols": 2, "rows": 3, "color": UI.PINK, "ghost": 0.35},
	{"name": "Difícil", "cols": 3, "rows": 4, "color": UI.VIOLET, "ghost": 0.25},
	{"name": "Experta", "cols": 4, "rows": 6, "color": UI.LILAC, "ghost": 0.15},
]
const BOARD_HEIGHT := 0.64  ## parte del área de juego que ocupa el tablero
const SNAP := 0.35          ## qué tan cerca hay que soltar, en tamaños de celda
const TRAY_MAX := 8         ## piezas a la vista; las demás esperan su turno (así se ven grandes)

var level := 0
var texture: Texture2D
var pieces: Array[PuzzlePiece] = []
var placed := 0
var board_scale := 1.0
var _waiting: Array[PuzzlePiece] = []
var _empezo := 0  ## cuándo quedaron las piezas en la bandeja (ms): de ahí se cuenta el tiempo
var _fichas: Array[Button] = []
## Las ilustraciones salen de una bolsa mezclada (como las cartas del memotest): van rotando y no se repite ninguna
## hasta que salieron todas, aunque se salga al menú y se vuelva a entrar.
static var _bag: Array = []
static var _last_image := ""

var play: Control
var board: Board
var level_panel: Overlay
var pick_panel: Overlay  ## después de la dificultad: cuál de las ilustraciones armar (Ezequiel, 02/12/2026)
var _cartas: Array[Carta] = []
var win_panel: Final  ## al terminar no hay cartel: la imagen armada, grande y con brillitos; después, los botones


func _ready() -> void:
	add_child(BrandBackground.new("home"))
	var col := VBoxContainer.new()
	col.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	col.offset_left = 40
	col.offset_right = -40
	col.offset_top = 70
	col.offset_bottom = -40
	col.add_theme_constant_override("separation", 30)
	add_child(col)

	var bar := HBoxContainer.new()
	bar.add_theme_constant_override("separation", 24)
	col.add_child(bar)
	bar.add_child(UI.hueco_volver())  # (el botón de volver va aparte, por encima de los carteles: ver abajo)
	var title := UI.label("Rompecabezas", 76, UI.TEXT, 20, Color.WHITE)
	title.size_flags_horizontal = SIZE_EXPAND_FILL
	bar.add_child(title)
	var levels_btn := IconButton.make("grid", UI.PINK)
	levels_btn.pressed.connect(_show_levels)
	bar.add_child(levels_btn)

	play = Control.new()
	play.size_flags_vertical = SIZE_EXPAND_FILL
	play.resized.connect(_layout)
	col.add_child(play)
	board = Board.new()
	play.add_child(board)

	_build_level_panel()
	_build_pick_panel()
	_build_win_panel()
	UI.volver(self)
	if Game.args.has("rota"):  # (prueba) qué ilustraciones saldrían en las próximas partidas
		var nombres := []
		for k in int(Game.args["rota"]):
			nombres.append(_next_image().get_file().get_basename())
		print("puzzle: rotación ", nombres)
	if Game.args.has("cual"):  # (prueba) el menú de qué rompecabezas armar, para ese nivel
		_elegir_imagen.call_deferred(int(Game.args.get("level", "0")))
	elif Game.args.has("level"):
		start_level.call_deferred(int(Game.args["level"]))
	else:
		_show_levels.call_deferred()


func _show_levels() -> void:
	level_panel.open()
	Sfx.say("cuantas_piezas")


func _build_level_panel() -> void:
	level_panel = Overlay.new()
	add_child(level_panel)
	level_panel.box.add_child(UI.label("¿Cuántas piezas?", 76, UI.TEXT, 18, Color.WHITE))
	# Una ficha por nivel, de a dos, como las miniaturas del home: el dibujo muestra cuántas piezas son.
	var grid := UI.level_grid()
	for i in LEVELS.size():
		var lv: Dictionary = LEVELS[i]
		var b := UI.level_tile(lv.name, lv.color, UI.pieza("nivel_puzzle_%d" % i))
		b.pressed.connect(_elegir_imagen.bind(i))
		grid.add_child(b)
		_fichas.append(b)
	level_panel.box.add_child(grid)
	_mostrar_records()


## El mejor tiempo de cada nivel, en una insignia sobre su ficha (nada si todavía no se jugó).
func _mostrar_records() -> void:
	for i in _fichas.size():
		var t := Records.mejor("puzzle", i)
		UI.insignia(_fichas[i], "reloj", Records.texto(t) if t > 0.0 else "")


## El menú de qué rompecabezas armar (pedido de Ezequiel, 02/12/2026: "Después de elegir la dificultad, que permita
## elegir en un menú interactivo que rompecabezas armar"): una carta por ilustración, de a cuatro, y una última con
## un signo de pregunta, que arma la que toque (la bolsa mezclada de siempre). Las miniaturas son las de
## assets/puzzle_mini/ (tools/build_assets.py, puzzles()).
func _build_pick_panel() -> void:
	pick_panel = Overlay.new()
	add_child(pick_panel)
	pick_panel.box.add_theme_constant_override("separation", 26)
	pick_panel.box.add_child(UI.label("¿Cuál armamos?", 76, UI.TEXT, 18, Color.WHITE))
	var grid := GridContainer.new()
	grid.columns = 4
	grid.add_theme_constant_override("h_separation", 14)
	grid.add_theme_constant_override("v_separation", 14)
	# (lo premium que todavía no se tiene va al final, con su candado: ver Premium)
	var rutas := Array(UI.list_images("res://assets/puzzle")).filter(func(r: String) -> bool:
		return Premium.se_ofrece("puzzle", r.get_file().get_basename()))
	var libres := rutas.filter(func(r: String) -> bool: return not Premium.bloqueado("puzzle", r.get_file().get_basename()))
	var con_candado := rutas.filter(func(r: String) -> bool: return Premium.bloqueado("puzzle", r.get_file().get_basename()))
	for ruta: String in libres + con_candado:
		var c := Carta.new()
		var mini := "res://assets/puzzle_mini/" + ruta.get_file()
		c.tex = load(mini if ResourceLoader.exists(mini) else ruta)
		c.id = ruta.get_file().get_basename()
		c.candado = Premium.bloqueado("puzzle", c.id)
		c.pressed.connect(_elegida.bind(ruta))
		grid.add_child(c)
		_cartas.append(c)
	var sorpresa := Carta.new()  # la que toque
	sorpresa.pressed.connect(_elegida.bind(""))
	grid.add_child(sorpresa)
	_cartas.append(sorpresa)
	pick_panel.box.add_child(grid)


## Se eligió la dificultad `i` (o se quiere otra partida): se abre el menú de las ilustraciones.
func _elegir_imagen(i: int) -> void:
	level = i
	level_panel.close()
	win_panel.close()
	pick_panel.open()
	for k in _cartas.size():  # las cartas aparecen de a una
		_cartas[k].aparecer(0.12 + 0.035 * k)


func _elegida(ruta: String) -> void:
	if ruta != "" and Premium.bloqueado("puzzle", ruta.get_file().get_basename()):
		Premium.ofrecer(self, func(_compro: bool) -> void:  # con candado: el cartel del pase
			for c in _cartas:
				c.candado = c.id != "" and Premium.bloqueado("puzzle", c.id))
		return
	pick_panel.close()
	start_level(level, ruta)


func _build_win_panel() -> void:
	win_panel = Final.new()
	add_child(win_panel)
	win_panel.otra_vez.connect(func() -> void: _elegir_imagen(level))
	win_panel.siguiente.connect(func() -> void: _elegir_imagen(mini(level + 1, LEVELS.size() - 1)))


## Empieza una partida de esa dificultad con esa ilustración (sin `ruta`, la que toque).
func start_level(i: int, ruta := "") -> void:
	level = i
	level_panel.close()
	pick_panel.close()
	win_panel.close()
	for p in pieces:
		p.queue_free()
	pieces.clear()
	placed = 0
	play.modulate.a = 1.0

	# La imagen elegida (o la que toque); el corte siempre es nuevo.
	texture = load(ruta if ruta != "" else _next_image())
	var lv: Dictionary = LEVELS[i]
	board.texture = texture
	board.ghost = lv.ghost
	for outline in PuzzleCutter.cut(texture.get_size(), lv.cols, lv.rows):
		var piece := PuzzlePiece.new()
		piece.setup(texture, outline)
		piece.mouse_filter = MOUSE_FILTER_IGNORE  # hasta que termine la presentación
		piece.dropped.connect(_on_dropped)
		play.add_child(piece)
		pieces.append(piece)
	var order := pieces.duplicate()
	order.shuffle()
	_waiting.clear()
	for k in order.size():
		if k < TRAY_MAX:
			order[k].slot = k
		else:
			_waiting.append(order[k])
	_layout()
	_intro()
	Sfx.say("puzzle_inicio", true)


## La ilustración que toca: la próxima de la bolsa (que se vuelve a llenar, mezclada, cuando se vacía; la primera de
## una vuelta nunca es la última de la anterior). Para las pruebas, --imagen=<parte del nombre> pide una.
func _next_image() -> String:
	var all := Array(UI.list_images("res://assets/puzzle")).filter(func(f: String) -> bool:
		return not Premium.bloqueado("puzzle", f.get_file().get_basename()))  # (la que toque nunca es una con candado)
	var pedida := String(Game.args.get("imagen", ""))
	if pedida != "":
		for f: String in all:
			if pedida in f.get_file():
				return f
	if _bag.is_empty():
		_bag = all.duplicate()
		_bag.shuffle()
		if _bag.size() > 1 and _bag.back() == _last_image:
			_bag.push_front(_bag.pop_back())
	_last_image = _bag.pop_back()
	return _last_image


## Muestra la imagen armada y después las piezas vuelan a la bandeja.
func _intro() -> void:
	for p in pieces:
		p.position = p.target
		p.scale = Vector2.ONE
	await get_tree().create_timer(1.1).timeout
	Sfx.play("flip")
	var k := 0
	for p in pieces:
		if p.slot >= 0:
			p.go_to_tray(0.05 * k)
			k += 1
		else:
			var tw := p.create_tween()
			tw.tween_property(p, "modulate:a", 0.0, 0.3)
			tw.tween_callback(p.hide)
	await get_tree().create_timer(0.5 + 0.05 * k).timeout
	for p in pieces:
		if p.slot >= 0:
			p.mouse_filter = MOUSE_FILTER_STOP
	_empezo = Time.get_ticks_msec()
	if Game.args.has("autoplay"):
		_autoplay(int(Game.args["autoplay"]))


func _layout() -> void:
	if texture == null:
		return
	var area := play.size
	var img := texture.get_size()
	var bh := area.y * BOARD_HEIGHT
	var bw := bh * img.x / img.y
	if bw > area.x - 20.0:
		bw = area.x - 20.0
		bh = bw * img.y / img.x
	board_scale = bw / img.x
	board.position = Vector2((area.x - bw) / 2.0, 0.0)
	board.size = Vector2(bw, bh)
	board.set_outlines(pieces, board_scale)

	# Bandeja: grilla de lugares debajo del tablero, una pieza por lugar.
	var tray := Rect2(0.0, bh + 34.0, area.x, area.y - bh - 34.0)
	var n := mini(pieces.size(), TRAY_MAX)
	var tcols := clampi(ceili(sqrt(n * tray.size.x / tray.size.y)), 1, n)
	var trows := ceili(n / float(tcols))
	var slot := tray.size / Vector2(tcols, trows)
	var biggest := Vector2.ONE
	for p in pieces:
		biggest = biggest.max(p.bbox.size * board_scale)
	var tray_scale := minf(1.0, minf(slot.x / biggest.x, slot.y / biggest.y) * 0.95)
	for p in pieces:
		p.set_board_scale(board_scale)
		p.target = board.position + p.bbox.position * board_scale
		p.tray_scale = tray_scale
		if p.slot >= 0:
			var cell := Vector2(p.slot % tcols, int(float(p.slot) / tcols))
			p.tray_pos = tray.position + slot * (cell + Vector2(0.5, 0.5)) - p.size * tray_scale / 2.0
		if p.placed:
			p.position = p.target
		elif p.slot >= 0 and not p.dragging:
			p.position = p.tray_pos
			p.scale = Vector2.ONE * tray_scale


func _on_dropped(p: PuzzlePiece) -> void:
	var lv: Dictionary = LEVELS[level]
	var cell := texture.get_size() / Vector2(lv.cols, lv.rows) * board_scale
	if p.position.distance_to(p.target) < minf(cell.x, cell.y) * SNAP:
		p.snap()
		play.move_child(p, 1)  # las piezas puestas quedan debajo de las sueltas
		Sfx.play("snap")
		if placed + 1 < pieces.size() and randf() < 0.4:
			Sfx.say_one(UI.CHEERS)
		Fx.burst(play, p.target + p.size / 2.0)
		placed += 1
		_refill(p.slot)
		p.slot = -1
		if placed == pieces.size():
			var tiempo := snappedf((Time.get_ticks_msec() - _empezo) / 1000.0, 0.01)
			await get_tree().create_timer(0.9).timeout
			_win(tiempo)
	else:
		Sfx.play("flip")
		p.go_to_tray()


## Cuando se libera un lugar en la bandeja, aparece la próxima pieza.
func _refill(slot: int) -> void:
	if _waiting.is_empty():
		return
	var next: PuzzlePiece = _waiting.pop_front()
	next.slot = slot
	_layout()
	next.position = next.tray_pos
	next.modulate.a = 1.0
	next.scale = Vector2.ZERO
	next.show()
	next.move_to_front()
	next.mouse_filter = MOUSE_FILTER_STOP
	next.go_to_tray()


func _win(tiempo: float) -> void:
	Sfx.play("win")
	Sfx.say("puzzle_gane")
	Sfx.say("otra_vez", true)
	var nuevo := Records.anotar("puzzle", level, tiempo)
	Ranking.enviar("puzzle", level, tiempo)
	_mostrar_records()
	win_panel.open(texture, board.get_global_rect(), tiempo, Records.mejor("puzzle", level), nuevo)
	create_tween().tween_property(play, "modulate:a", 0.0, 0.3)  # (el tablero de atrás no asoma detrás de la imagen)


## Solo para pruebas: coloca n piezas solas (opción --autoplay=n).
func _autoplay(n: int) -> void:
	for i in n:
		var free := pieces.filter(func(q: PuzzlePiece) -> bool: return q.slot >= 0 and not q.placed)
		if free.is_empty():
			break
		var p: PuzzlePiece = free[0]
		p.position = p.target + Vector2(12, -9)
		p.scale = Vector2.ONE
		_on_dropped(p)
		await get_tree().create_timer(0.25).timeout


## Tablero: la imagen tenue como guía y el dibujo de dónde va cada pieza.
class Board extends Control:
	var texture: Texture2D
	var ghost := 0.3
	var _outlines: Array[PackedVector2Array] = []

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func set_outlines(pieces: Array[PuzzlePiece], s: float) -> void:
		_outlines.clear()
		for p in pieces:
			var pts := PackedVector2Array()
			for q in p.outline:
				pts.append(q * s)
			pts.append(pts[0])
			_outlines.append(pts)
		queue_redraw()

	func _draw() -> void:
		if texture == null:
			return
		var r := Rect2(Vector2.ZERO, size)
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(1, 1, 1, 0.8)
		sb.set_corner_radius_all(28)
		sb.border_color = Color.WHITE
		sb.set_border_width_all(10)
		sb.shadow_color = Color(UI.INK, 0.2)
		sb.shadow_size = 14
		draw_style_box(sb, r.grow(16))
		draw_texture_rect(texture, r, false, Color(1, 1, 1, ghost))
		for o in _outlines:
			draw_polyline(o, Color(UI.VIOLET, 0.35), 3.0, true)


## El final: el rompecabezas armado crece hasta ocupar casi toda la pantalla y brilla unos segundos; después aparecen
## los botones de siempre (repetir, el nivel que sigue y la casita). Sin cartel y sin Tiny festejando: tapaba la
## imagen (Ezequiel, 30/11/2026: "Dejemos en pantalla completa el rompecabezas unos segundos con brillitos (partículas)
## o algo así. Y después los botones de siempre para volver o repetir"). Un toque adelanta los botones.
class Final extends Control:
	signal otra_vez
	signal siguiente

	## Segundos de brillitos antes de que aparezcan los botones. Eran 3,4; Ezequiel, 02/12/2026: "La trancisión
	## después de haber completado un puzzle hasta que aparecen los botones del menú, más rápida".
	const ESPERA := 1.1
	const ARRIBA := 236.0   ## la imagen no sube de acá (arriba queda el botón de volver)
	const MARCADOR := 196.0 ## alto que se guarda entre la imagen y los botones para el tiempo y el récord

	var boton_sigue: IconButton
	var _fondo: ColorRect
	var _foto: Foto
	var _brillos: Brillitos
	var _fila: HBoxContainer
	var _marcador: Marcador
	var _tiempo := [0.0, 0.0, false]  ## lo que se tardó, el récord del nivel y si se lo superó
	var _desde := Rect2()
	var _vez := 0           ## cuántas veces se abrió (un temporizador viejo no muestra los botones de la partida nueva)
	var _botones := false
	var _probado := false

	func _init() -> void:
		visible = false
		mouse_filter = MOUSE_FILTER_STOP  # mientras tanto no se toca el juego de abajo
		_fondo = ColorRect.new()
		_fondo.color = Color("6b4aa6", 0.62)
		_fondo.mouse_filter = MOUSE_FILTER_IGNORE
		_fondo.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		add_child(_fondo)
		_foto = Foto.new()
		add_child(_foto)
		_brillos = Brillitos.new()
		add_child(_brillos)
		_fila = Festejo.fila_botones(func() -> void: otra_vez.emit(), func() -> void: siguiente.emit())
		add_child(_fila)
		boton_sigue = _fila.get_child(1)
		_marcador = Marcador.new()
		add_child(_marcador)

	func _ready() -> void:
		set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		resized.connect(_acomodar)

	## Dónde queda la imagen grande: lo más que entra entre el botón de volver y el marcador y los botones de abajo.
	func _hasta() -> Rect2:
		var zona := Rect2(36.0, ARRIBA, size.x - 72.0, size.y - Festejo.FILA_ARRIBA - MARCADOR - 30.0 - ARRIBA)
		var img := _foto.texture.get_size()
		var k := minf(zona.size.x / img.x, zona.size.y / img.y)
		var lado := img * k
		return Rect2(zona.position + (zona.size - lado) / 2.0, lado)

	func _poner(k: float) -> void:
		var a := _desde
		var b := _hasta()
		_foto.position = a.position.lerp(b.position, k)
		_foto.size = a.size.lerp(b.size, k)
		_brillos.position = _foto.position
		_brillos.size = _foto.size

	func _acomodar() -> void:
		if visible and _foto.texture != null:
			_poner(1.0)

	## `desde`: dónde está el tablero en la pantalla (la imagen crece desde ahí). `tiempo`, `mejor` y `nuevo`: lo que
	## se tardó, el récord del nivel y si se lo superó (aparecen con los botones).
	func open(tex: Texture2D, desde: Rect2, tiempo := 0.0, mejor := 0.0, nuevo := false) -> void:
		_vez += 1
		_botones = false
		_tiempo = [tiempo, mejor, nuevo]
		_marcador.ocultar()
		_foto.texture = tex
		_desde = Rect2(desde.position - global_position, desde.size)
		visible = true
		_fila.visible = false
		_fondo.modulate.a = 0.0
		_poner(0.0)
		var tw := create_tween().set_parallel()
		tw.tween_property(_fondo, "modulate:a", 1.0, 0.25)
		tw.tween_method(_poner, 0.0, 1.0, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		_brillos.empezar()
		Sfx.play("brillo")
		var vez := _vez
		get_tree().create_timer(ESPERA).timeout.connect(func() -> void:
			if vez == _vez:
				_mostrar_botones())

	func _mostrar_botones() -> void:
		if _botones or not visible:
			return
		_botones = true
		_brillos.calmar()
		_fila.visible = true
		Festejo.aparecer(_fila, 0.0)
		var foto := _hasta()
		_marcador.mostrar(_tiempo[0], _tiempo[1], _tiempo[2],
			Vector2(size.x / 2.0, (foto.end.y + size.y - Festejo.FILA_ARRIBA) / 2.0 + 6.0), 0.1)
		# (prueba: --festejo=otra o --festejo=sigue tocan solos ese botón un rato después, una vez)
		var prueba := String(Game.args.get("festejo", ""))
		if prueba != "" and not _probado:
			_probado = true
			await get_tree().create_timer(1.5).timeout
			print("final: prueba ", prueba)
			if prueba == "sigue":
				siguiente.emit()
			else:
				otra_vez.emit()

	func close() -> void:
		_vez += 1
		visible = false
		_brillos.parar()

	func _gui_input(e: InputEvent) -> void:  # un toque en cualquier lado: los botones, ya
		if (e is InputEventMouseButton or e is InputEventScreenTouch) and e.pressed:
			_mostrar_botones()


## Una carta del menú de ilustraciones: una fichita blanca con la miniatura (o un signo de pregunta: la que toque).
class Carta extends Button:
	var tex: Texture2D
	var id := ""           ## qué ilustración es ("" = la que toque)
	var candado := false:  ## premium que todavía no se tiene
		set(v):
			candado = v
			queue_redraw()

	func _init() -> void:
		flat = true
		focus_mode = FOCUS_NONE
		custom_minimum_size = Vector2(205, 302)
		pressed.connect(func() -> void: Sfx.play("pop"))

	func aparecer(espera: float) -> void:
		pivot_offset = custom_minimum_size / 2.0
		scale = Vector2.ZERO
		var tw := create_tween()
		tw.tween_interval(espera)
		tw.tween_property(self, "scale", Vector2.ONE, 0.26).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

	func _draw() -> void:
		var abajo := get_draw_mode() in [DRAW_PRESSED, DRAW_HOVER_PRESSED]
		var tinte := Color(0.9, 0.9, 0.93) if abajo else Color.WHITE
		draw_style_box(UI.ficha("blanco" if tex != null else "lila", tinte, true), Rect2(Vector2.ZERO, size))
		if tex != null:
			draw_texture_rect(tex, Rect2(Vector2(12, 12), size - Vector2(24, 24)), false, tinte)
			if candado:
				UI.draw_pieza(self, "candado", Vector2(size.x - 46.0, 48.0), 88.0)
		else:
			var font := get_theme_default_font()
			draw_string_outline(font, Vector2(0, size.y / 2.0 + 50.0), "?", HORIZONTAL_ALIGNMENT_CENTER, size.x, 150, 18, UI.tono(UI.LILAC))
			draw_string(font, Vector2(0, size.y / 2.0 + 50.0), "?", HORIZONTAL_ALIGNMENT_CENTER, size.x, 150, Color.WHITE)


## La imagen armada, con su marco blanco (como el del tablero).
class Foto extends Control:
	var texture: Texture2D

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		resized.connect(queue_redraw)

	func _draw() -> void:
		if texture == null:
			return
		var r := Rect2(Vector2.ZERO, size)
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color.WHITE
		sb.set_corner_radius_all(30)
		sb.shadow_color = Color("3f2470", 0.35)
		sb.shadow_size = 26
		draw_style_box(sb, r.grow(14))
		draw_texture_rect(texture, r, false)


## Brillitos sobre la imagen: destellos de cuatro puntas que aparecen, crecen y se apagan, de a muchos mientras se la
## mira y después unos pocos.
class Brillitos extends Control:
	const COLORES := [Color.WHITE, Color("fff3b0"), Color("ffd6f1"), Color("d6f6ff")]
	var _vivos: Array[Dictionary] = []
	var _ritmo := 0.0     ## cuántos nacen por segundo
	var _debe := 0.0
	var _t := 0.0

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		set_process(false)

	func empezar() -> void:
		_vivos.clear()
		_ritmo = 22.0
		_debe = 10.0   # (arranca con unos cuantos de golpe)
		set_process(true)

	func calmar() -> void:
		_ritmo = 3.5

	func parar() -> void:
		_vivos.clear()
		set_process(false)

	func _process(delta: float) -> void:
		_t += delta
		_debe += _ritmo * delta
		while _debe >= 1.0:
			_debe -= 1.0
			_vivos.append({"p": Vector2(randf_range(-0.02, 1.02), randf_range(-0.02, 1.02)), "nace": _t,
				"vive": randf_range(0.7, 1.4), "r": randf_range(26.0, 70.0) * (1.9 if randf() < 0.14 else 1.0),
				"color": COLORES.pick_random(), "giro": randf_range(-0.25, 0.25)})
		_vivos = _vivos.filter(func(b: Dictionary) -> bool: return _t - float(b.nace) < float(b.vive))
		queue_redraw()

	func _draw() -> void:
		for b in _vivos:
			var k := sin(PI * (_t - float(b.nace)) / float(b.vive))
			var r := float(b.r) * k
			if r < 2.0:
				continue  # (un polígono de tamaño casi 0 no se puede dibujar)
			var c := Vector2(b.p) * size
			var color: Color = b.color
			draw_circle(c, r * 0.6, Color(color, 0.22 * k), true, -1.0, true)
			_destello(c, r, float(b.giro) + _t * 0.6, Color(color, 0.95 * k))
			_destello(c, r * 0.5, float(b.giro) + _t * 0.6 + PI / 4.0, Color(1, 1, 1, 0.8 * k))

	func _destello(c: Vector2, r: float, giro: float, color: Color) -> void:
		if r < 2.0:
			return
		var pts := PackedVector2Array()
		for i in 8:
			var rr := r if i % 2 == 0 else r * 0.2
			pts.append(c + Vector2.from_angle(TAU * i / 8.0 + giro) * rr)
		draw_colored_polygon(pts, color)

