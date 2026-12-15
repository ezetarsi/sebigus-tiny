extends Control
## Memotest: dar vuelta cartas y encontrar los pares. Las cartas son los íconos de Diseño que eligió Ezequiel
## (assets/cards/, unas 20): se reparten de una bolsa mezclada, así van rotando (en la dificultad máxima entran 8) y
## en pocas partidas salen todas. El dorso es el diseño de Ezequiel, del color de cada nivel. Sin reloj ni castigos:
## equivocarse solo da vuelta las cartas de nuevo.

const LEVELS := [
	{"name": "Fácil", "pairs": 2, "cols": 2, "color": UI.TURQ, "dorso": "turquesa"},
	{"name": "Medio", "pairs": 4, "cols": 2, "color": UI.PINK, "dorso": "rosa"},
	{"name": "Difícil", "pairs": 6, "cols": 3, "color": UI.VIOLET, "dorso": "violeta"},
	{"name": "Experta", "pairs": 8, "cols": 4, "color": UI.LILAC, "dorso": "lila"},
]
## Las cartas que faltan salir en esta ronda de la bolsa (dura mientras el juego está abierto).
static var _bag: Array = []
const GAP := 26.0

var level := 0
var cards: Array[MemoCard] = []
var first: MemoCard
var busy := false
var found := 0
var misses := 0
var _empezo := 0  ## cuándo se tocó la primera carta de la partida (ms): de ahí se cuenta el tiempo
var _fichas: Array[Button] = []

var board: Control
var stars: StarBar
var level_panel: Overlay
var win_panel: Festejo  ## al terminar no hay cartel: Tiny festeja y abajo quedan los botones (scripts/ui/festejo.gd)


func _ready() -> void:
	add_child(BrandBackground.new("home"))
	var col := VBoxContainer.new()
	col.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	col.offset_left = 40
	col.offset_right = -40
	col.offset_top = 70
	col.offset_bottom = -50
	col.add_theme_constant_override("separation", 16)
	add_child(col)

	var bar := HBoxContainer.new()
	bar.add_theme_constant_override("separation", 24)
	col.add_child(bar)
	bar.add_child(UI.hueco_volver())  # (el botón de volver va aparte, por encima de los carteles: ver abajo)
	var title := UI.label("Memotest", 84, UI.TEXT, 20, Color.WHITE)
	title.size_flags_horizontal = SIZE_EXPAND_FILL
	bar.add_child(title)
	var levels_btn := IconButton.make("grid", UI.PINK)
	levels_btn.pressed.connect(_show_levels)
	bar.add_child(levels_btn)

	stars = StarBar.new()
	stars.custom_minimum_size = Vector2(0, 100)
	col.add_child(stars)
	board = Control.new()
	board.size_flags_vertical = SIZE_EXPAND_FILL
	board.resized.connect(_layout_cards)
	col.add_child(board)

	_build_level_panel()
	_build_win_panel()
	UI.volver(self)
	if Game.args.has("level"):
		start_level.call_deferred(int(Game.args["level"]))
	else:
		_show_levels.call_deferred()


func _show_levels() -> void:
	level_panel.open()
	Sfx.say("cuantas_cartas")
	# Tiny (la del festejo) se carga y se arma mientras se elige el nivel, con la pantalla quieta: cuando el cartel
	# ya terminó de aparecer.
	get_tree().create_timer(0.6).timeout.connect(win_panel.preparar)


func _build_level_panel() -> void:
	level_panel = Overlay.new()
	add_child(level_panel)
	level_panel.box.add_child(UI.label("¿Cuántas cartas?", 76, UI.TEXT, 18, Color.WHITE))
	# Una ficha por nivel, de a dos, como las miniaturas del home: el dibujo muestra cuántas cartas son.
	var grid := UI.level_grid()
	for i in LEVELS.size():
		var lv: Dictionary = LEVELS[i]
		var b := UI.level_tile(lv.name, lv.color, UI.pieza("nivel_memotest_%d" % i))
		b.pressed.connect(start_level.bind(i))
		grid.add_child(b)
		_fichas.append(b)
	level_panel.box.add_child(grid)
	_mostrar_records()


## El mejor tiempo de cada nivel, en una insignia sobre su ficha (nada si todavía no se jugó).
func _mostrar_records() -> void:
	for i in _fichas.size():
		var t := Records.mejor("memotest", i)
		UI.insignia(_fichas[i], "reloj", Records.texto(t) if t > 0.0 else "")


func _build_win_panel() -> void:
	win_panel = Festejo.new()
	add_child(win_panel)
	win_panel.otra_vez.connect(func() -> void: start_level(level))
	win_panel.siguiente.connect(func() -> void: start_level(mini(level + 1, LEVELS.size() - 1)))


func start_level(i: int) -> void:
	level = i
	level_panel.close()
	win_panel.close()
	for c in cards:
		c.queue_free()
	cards.clear()
	first = null
	busy = false
	found = 0
	_empezo = 0
	var lv: Dictionary = LEVELS[i]
	var faces := _deal(lv.pairs)
	var deck := faces + faces
	deck.shuffle()
	for face in deck:
		var card := MemoCard.new()
		card.setup(face, lv.color, lv.dorso)
		card.tapped.connect(_on_card_tapped)
		board.add_child(card)
		cards.append(card)
	stars.reset(lv.pairs)
	win_panel.preparar()  # (por si se entró sin pasar por el cartel de niveles)
	win_panel.agitar()    # se reparten las cartas: si Tiny todavía no empezó a armarse, que espere un rato
	_layout_cards()
	for k in cards.size():
		cards[k].scale = Vector2.ZERO
		create_tween().tween_property(cards[k], "scale", Vector2.ONE, 0.35) \
			.set_delay(0.05 * k).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	Sfx.say("memo_inicio", true)
	if Game.args.has("autoplay"):
		_autoplay(int(Game.args["autoplay"]))


## Saca n cartas distintas de la bolsa; cuando se vacía, se vuelven a mezclar todas.
func _deal(n: int) -> Array:
	var all := Array(UI.list_images("res://assets/cards"))
	var out := []
	while out.size() < mini(n, all.size()):
		if _bag.is_empty():
			_bag = all.duplicate()
			_bag.shuffle()
		var f: String = _bag.pop_back()
		if f not in out:
			out.append(f)
	return out


func _layout_cards() -> void:
	if cards.is_empty():
		return
	var cols: int = LEVELS[level].cols
	var rows := ceili(cards.size() / float(cols))
	var area := board.size
	var w := minf((area.x - GAP * (cols - 1)) / cols, ((area.y - GAP * (rows - 1)) / rows) * 0.78)
	w = minf(w, 400.0)
	var h := w / 0.78
	var total := Vector2(cols * w + (cols - 1) * GAP, rows * h + (rows - 1) * GAP)
	var origin := (area - total) / 2.0
	for i in cards.size():
		var cell := Vector2(i % cols, int(float(i) / cols))
		cards[i].position = origin + cell * Vector2(w + GAP, h + GAP)
		cards[i].size = Vector2(w, h)
		cards[i].pivot_offset = cards[i].size / 2.0


func _on_card_tapped(card: MemoCard) -> void:
	if busy or card.face_up or card.matched:
		return
	if _empezo == 0:
		_empezo = Time.get_ticks_msec()
	card.flip(true)
	Sfx.play("flip")
	if first == null:
		first = card
		return
	var a := first
	first = null
	busy = true
	await get_tree().create_timer(0.45).timeout
	if not is_instance_valid(a) or not is_instance_valid(card):
		return
	if a.face == card.face:
		a.celebrate()
		card.celebrate()
		Sfx.play("match")
		if found + 1 < LEVELS[level].pairs:
			Sfx.say_one(UI.CHEERS)
		Fx.burst(board, a.position + a.size / 2.0)
		Fx.burst(board, card.position + card.size / 2.0)
		found += 1
		stars.fill(found)
		busy = false
		if found == LEVELS[level].pairs:
			var tiempo := snappedf((Time.get_ticks_msec() - _empezo) / 1000.0, 0.01)
			await get_tree().create_timer(0.8).timeout
			_win(tiempo)
	else:
		await get_tree().create_timer(0.5).timeout
		if not is_instance_valid(a) or not is_instance_valid(card):
			return
		Sfx.play("miss")
		misses += 1
		if misses % 3 == 0:
			Sfx.say("casi")
		a.flip(false)
		card.flip(false)
		await get_tree().create_timer(0.25).timeout
		busy = false


func _win(tiempo: float) -> void:
	Sfx.play("win")
	Sfx.say("memo_gane")
	Sfx.say("otra_vez", true)
	var nuevo := Records.anotar("memotest", level, tiempo)
	Ranking.enviar("memotest", level, tiempo)
	_mostrar_records()
	win_panel.open(tiempo, Records.mejor("memotest", level), nuevo)
	Fx.confetti(self)


## Solo para pruebas: resuelve n pares solo (opción --autoplay=n).
func _autoplay(n: int) -> void:
	await get_tree().create_timer(1.2).timeout
	var done := {}
	for card in cards:
		if n <= 0:
			break
		if done.has(card.face):
			continue
		done[card.face] = true
		var pair := cards.filter(func(c: MemoCard) -> bool: return c.face == card.face)
		_on_card_tapped(pair[0])
		_on_card_tapped(pair[1])
		await get_tree().create_timer(1.0).timeout
		n -= 1
	if Game.args.has("peek"):
		for card in cards:
			if not card.matched:
				_on_card_tapped(card)
				break


## Fila de estrellas: una por par; se llenan al encontrar cada par.
class StarBar extends Control:
	var total := 0
	var filled := 0
	var _pop := 1.0

	func reset(n: int) -> void:
		total = n
		filled = 0
		queue_redraw()

	func fill(n: int) -> void:
		filled = n
		create_tween().tween_method(func(v: float) -> void:
			_pop = v
			queue_redraw(), 1.8, 1.0, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

	func _draw() -> void:
		if total == 0:
			return
		var r := minf(size.y * 0.42, size.x / (total * 2.7))
		var step := r * 2.5
		var x0 := size.x / 2.0 - step * (total - 1) / 2.0
		for i in total:
			var on := i < filled
			var rr := r * (_pop if i == filled - 1 else 1.0)
			UI.draw_pieza(self, "estrella" if on else "estrella_vacia", Vector2(x0 + step * i, size.y / 2.0), rr * 2.5)
