class_name MakeupTray
extends Control
## La bandeja de abajo del Maquillaje. Rediseñada el 02/12/2026, dos veces: primero porque Ezequiel la encontró
## incómoda y fea ("rediseñá bien el menu / interfaz de iconos"), y ese mismo día, después de una reunión con Santi:
## "desactivamos la parte de vestir", "que se vaya guiando al jugador, que del menu de maquillajes, se pueda tocar
## solamente el que tiene el objetivo [...] los demas maquillajes quedan bloqueados (color apagado)" y "Mejores
## diseños de interfaz y logos más claros de maquillaje".
## Abajo, siempre a la vista, una fila de siete botones blancos con el producto dibujado a color (tools/ui_kit.py,
## maquillajes()): labial, sombra, delineador, máscara, rubor, pelo y adornos. Tocar uno lo deja en la mano y abre
## arriba su repisa, una ficha de gelatina de su color que sale de atrás de la fila, con los colores en pastillas
## grandes (los adornos, además, una fila con sus tres productos: brillitos, stickers y accesorios). Tocar el que está
## abierto cierra la repisa y Tiny queda más grande. A los costados, justo arriba de la bandeja, flotan los botones
## de girar (uno de cada lado), la goma (a la izquierda) y la lupa (a la derecha).
## Maquillaje guiado (set_guia): cada producto puede estar "hecho" (con un tilde), ser el que "toca" (late) o estar
## en "espera" (apagado, en grises); solo se puede tocar el que toca. Sin guía, todo se puede tocar.
## El alto es un solo número animado (shown_h): el Maquillaje lo lee para encuadrar a Tiny en el lugar que queda libre.
## La ropa ya no se elige acá (se elige una Tiny vestida al entrar: makeup_elegir.gd). `tab` queda para el
## Maquillaje y las pruebas: "ropa" es Tiny de cuerpo entero, sin pintar.

signal tool_picked(i: int)
signal look_picked(id: String)
signal tab_changed(id: String)
signal zoomed(step: int)   ## 0: el botón de la lupa (acerca o aleja, según cómo esté)

const FULL := 900.0        ## el fondo sigue por debajo del borde de la pantalla (no se ve un hueco al rebotar)
const BAR := 160.0         ## alto de la fila de productos
const BTN := 142.0         ## lado de cada botón de la fila
const TOP_PAD := 22.0
const BOTTOM_PAD := 40.0   ## el borde de abajo, sin nada que se toque
const GAP := 14.0          ## entre la repisa y la fila
const SIDE := 22.0
const FOLDED_H := BAR + TOP_PAD + BOTTOM_PAD   ## lo que se ve con la repisa cerrada
const FLOAT := 128.0       ## lado de los botones que flotan arriba de la bandeja

## La fila. "tools": índices de las herramientas del Maquillaje (TOOLS de makeup.gd); con uno solo, el botón es el
## producto; con varios (los adornos), la repisa muestra además una fila con ellos.
## (En el orden de la guía del Maquillaje, de izquierda a derecha: labios, pelo y después el resto; Ezequiel, 09/12/2026.)
const GROUPS := [
	{"id": "boca", "dibujo": "maq_labial", "color": UI.PINK, "tools": [0]},
	{"id": "pelo", "dibujo": "maq_pelo", "color": UI.YELLOW, "tools": [7]},
	{"id": "sombra", "dibujo": "maq_sombra", "color": UI.VIOLET, "tools": [1]},
	{"id": "delineador", "dibujo": "maq_delineador", "color": UI.LILAC, "tools": [2]},
	{"id": "mascara", "dibujo": "maq_mascara", "color": UI.TURQ, "tools": [3]},
	{"id": "piel", "dibujo": "maq_rubor", "color": UI.CORAL, "tools": [4]},
	{"id": "adornos", "dibujo": "maq_brillos", "color": UI.GREEN, "tools": [5, 6, 8]},
]
const DIBUJOS := {"brillitos": "maq_brillitos", "stickers": "maq_stickers", "accesorios": "corona"}  ## los productos de los adornos
const GOMA := 9            ## la herramienta de la goma (flota a la izquierda)
const TAP_GAP := 350       ## ms: dos toques seguidos en lo mismo cuentan como uno (abrir y cerrar sin querer)

var groups: Array = GROUPS
var tab := "maquillaje"
var folded := true                        ## la repisa está cerrada
var group := 0                            ## el grupo del producto que está en la mano (-1: la goma)
var tool_buttons: Array[IconButton] = []  ## uno por herramienta, con los mismos índices que TOOLS
var swatch_row: HBoxContainer             ## colores, stickers o accesorios del producto en la mano
var back: BackCatcher                     ## el Atrás de Android: cierra la repisa
var shown_h := FOLDED_H:
	set(v):
		shown_h = v
		offset_top = -v
		offset_bottom = FULL - v
		_place()

var painting := Callable()                ## la pone el Maquillaje: ¿hay un trazo en curso?
var target_h := FOLDED_H                  ## hacia dónde va shown_h (lo que la bandeja tapa seguro es el menor de los dos)
var _tool_ids: Array = []
var _fondo: Panel
var _clip: Control
var _bar: HBoxContainer
var _group_buttons: Array[IconButton] = []
var _products := {}                       # grupo -> fila de productos
var _shelf: Shelf
var _look := ""
var _group_tool := {}                     # grupo -> último producto que se usó
var _paint_tool := 0                      # última herramienta que pinta (al volver de "ropa")
var _current_tool := 0                    # la herramienta en la mano
var _slide_tween: Tween
var _last_tap := {}
var _turn_buttons := {}                   # -1.0 / 1.0 -> botón de girar a la izquierda / a la derecha
var _zoom_button: IconButton
var _goma: IconButton
var _auto_ms := -10000                    # cuándo se abrió o se cerró sola (fold)
var _guia := {}                           # herramienta -> "hecho", "toca" o "espera" (vacío: sin guía)


## tool_ids / tool_colors: id y color de cada herramienta (TOOLS del Maquillaje); con_color: qué herramientas tienen
## colores (su botón lleva una gotita del elegido). `_looks` ya no se usa (la ropa no se elige en la bandeja).
func build(tool_ids: Array, tool_colors: Array, _looks: Dictionary = {}, con_color: Array = []) -> void:
	_tool_ids = tool_ids
	tool_buttons.resize(tool_ids.size())
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(PRESET_BOTTOM_WIDE)
	_fondo = Panel.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color("fdfbff")  # opaca: detrás, lo que tapa no se dibuja (ver la "tapa" en makeup.gd)
	sb.corner_radius_top_left = 56
	sb.corner_radius_top_right = 56
	sb.shadow_color = Color(UI.INK, 0.2)
	sb.shadow_size = 18
	sb.border_color = Color.WHITE
	sb.border_width_top = 6
	_fondo.add_theme_stylebox_override("panel", sb)
	_fondo.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(_fondo)
	_clip = Control.new()
	_clip.clip_contents = true  # la repisa sale de atrás de la fila: lo que todavía no entra no se ve
	_clip.mouse_filter = MOUSE_FILTER_IGNORE
	_clip.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(_clip)
	_build_shelf(con_color)
	_build_bar(con_color)
	_build_floating()
	back = BackCatcher.new()
	back.closing.connect(_on_back)
	shown_h = FOLDED_H
	refresh(false)


func _build_bar(con_color: Array) -> void:
	_bar = HBoxContainer.new()
	_bar.alignment = BoxContainer.ALIGNMENT_CENTER
	_bar.add_theme_constant_override("separation", 0)
	_bar.mouse_filter = MOUSE_FILTER_IGNORE
	_clip.add_child(_bar)
	for g in groups.size():
		var spec: Dictionary = groups[g]
		var b := IconButton.con_dibujo(spec.dibujo, BTN)
		b.size_flags_horizontal = SIZE_EXPAND_FILL
		b.size_flags_vertical = SIZE_SHRINK_CENTER
		b.pressed.connect(_on_group.bind(g))
		_bar.add_child(b)
		_group_buttons.append(b)
		var tools: Array = spec.tools
		if tools.size() == 1:  # un grupo de un solo producto es el botón del producto
			tool_buttons[tools[0]] = b
			b.badge = tools[0] < con_color.size() and bool(con_color[tools[0]])


func _build_shelf(con_color: Array) -> void:
	_shelf = Shelf.new()
	_shelf.visible = false
	_clip.add_child(_shelf)
	var inner := VBoxContainer.new()
	inner.add_theme_constant_override("separation", 10)
	_shelf.add_child(inner)
	# los productos de los grupos que tienen varios (los adornos)
	for spec: Dictionary in groups:
		if spec.tools.size() < 2:
			continue
		var row := HBoxContainer.new()
		row.alignment = BoxContainer.ALIGNMENT_CENTER
		row.add_theme_constant_override("separation", 44)
		inner.add_child(row)
		_products[spec.id] = row
		for t: int in spec.tools:
			var b := IconButton.con_dibujo(DIBUJOS.get(_tool_ids[t], "maq_brillos"), 118)
			b.pressed.connect(_on_product.bind(t))
			b.badge = t < con_color.size() and bool(con_color[t])
			tool_buttons[t] = b
			row.add_child(b)
	swatch_row = HBoxContainer.new()
	swatch_row.alignment = BoxContainer.ALIGNMENT_CENTER
	swatch_row.add_theme_constant_override("separation", 0)
	swatch_row.custom_minimum_size = Vector2(0, 124)
	inner.add_child(swatch_row)


## Girar, la goma y la lupa: flotan a los costados, justo arriba de la bandeja (suben y bajan con ella).
func _build_floating() -> void:
	for spec in [["girar_izq", UI.TURQ], ["girar_der", UI.TURQ], ["acercar", UI.VIOLET]]:
		var b := IconButton.make(spec[0], spec[1], FLOAT)
		b.size = Vector2(FLOAT, FLOAT)
		add_child(b)
		match spec[0]:
			"girar_izq":
				_turn_buttons[-1.0] = b
			"girar_der":
				_turn_buttons[1.0] = b
			"acercar":
				_zoom_button = b
				b.pressed.connect(func() -> void: zoomed.emit(0))
	_goma = IconButton.con_dibujo("maq_goma", FLOAT)
	_goma.size = Vector2(FLOAT, FLOAT)
	_goma.pressed.connect(_on_goma)
	add_child(_goma)
	if GOMA < tool_buttons.size():
		tool_buttons[GOMA] = _goma


func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED:
		_place()


## Acomoda lo que no va en un contenedor: la fila (pegada abajo de lo que se ve), la repisa (pegada arriba) y los
## botones que flotan.
func _place() -> void:
	if _bar == null:
		return
	var w := size.x
	_bar.position = Vector2(SIDE, shown_h - BOTTOM_PAD - BAR)
	_bar.size = Vector2(w - SIDE * 2.0, BAR)
	_shelf.position = Vector2(SIDE, TOP_PAD)
	_shelf.size = Vector2(w - SIDE * 2.0, 0.0)  # (el alto, el que pida su contenido)
	var y := -FLOAT - 16.0
	if _goma != null:
		(_turn_buttons[-1.0] as Control).position = Vector2(18.0, y)
		(_turn_buttons[1.0] as Control).position = Vector2(w - FLOAT - 18.0, y)
		_zoom_button.position = Vector2(w - FLOAT - 18.0, y - FLOAT - 14.0)
		_goma.position = Vector2(18.0, y - FLOAT - 14.0)


# --- Estado -------------------------------------------------------------------------------------------------------

func _spec() -> Dictionary:
	return groups[clampi(group, 0, groups.size() - 1)]


func _group_of(id: String) -> int:
	for g in groups.size():
		if groups[g].id == id:
			return g
	return -1


## ¿Hay repisa a la vista? (con la goma en la mano no: no tiene nada que elegir)
func _shelf_on() -> bool:
	return not folded and group >= 0 and tab == "maquillaje"


## Muestra lo que corresponde al estado (producto en la mano, repisa abierta o no) y mueve la bandeja a su alto.
func refresh(animate := true) -> void:
	var open := _shelf_on()
	back.visible = open
	# El aro de elección: el producto que está en la mano (y, en la repisa de los adornos, cuál de los tres).
	for g in _group_buttons.size():
		_group_buttons[g].selected = g == group
	for k in tool_buttons.size():
		if tool_buttons[k] != null and not (tool_buttons[k] in _group_buttons):
			tool_buttons[k].selected = k == _current_tool
	if open:
		var spec := _spec()
		_shelf.visible = true
		_shelf.tint = spec.color
		for id in _products:
			_products[id].visible = id == spec.id
		_shelf.size = Vector2(size.x - SIDE * 2.0, 0.0)
	_slide(0.36 if animate else 0.0)


func _target_h() -> float:
	if not _shelf_on():
		return FOLDED_H
	return TOP_PAD + _shelf.get_combined_minimum_size().y + GAP + BAR + BOTTOM_PAD


func _slide(duration: float) -> void:
	if _slide_tween != null:
		_slide_tween.kill()
	var to := _target_h()
	target_h = to
	var closing := to <= FOLDED_H + 0.5
	if duration <= 0.0:
		shown_h = to
		_shelf.visible = not closing
		return
	_slide_tween = create_tween()
	_slide_tween.tween_property(self, "shown_h", to, duration) \
		.set_trans(Tween.TRANS_BACK if to > shown_h else Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	if closing:  # (cerrada, la repisa no se dibuja: queda detrás de la fila)
		_slide_tween.tween_callback(func() -> void: _shelf.visible = false)


## Hacia dónde hay que girar a Tiny ahora: -1 o 1 mientras uno de los botones de girar está apretado (gira todo el
## tiempo que se lo tenga apretado), 0 si no.
func turn_dir() -> float:
	for dir: float in _turn_buttons:
		if _turn_buttons[dir].button_pressed:
			return dir
	return 0.0


## La lupa muestra lo que va a hacer: acercar (más) o alejar (menos).
func set_zoom_in(acerca: bool) -> void:
	if _zoom_button != null and _zoom_button.icon_id != ("acercar" if acerca else "alejar"):
		_zoom_button.icon_id = "acercar" if acerca else "alejar"
		_zoom_button.queue_redraw()


## El maquillaje guiado: qué pasa con cada herramienta ("hecho", "toca" o "espera"; las que no figuran, en espera).
## Con un diccionario vacío no hay guía: todo se puede tocar.
func set_guia(estados: Dictionary) -> void:
	_guia = estados
	for k in tool_buttons.size():
		var b := tool_buttons[k]
		if b == null:
			continue
		var e := _estado(k)
		b.apagado = e == "espera"
		b.hecho = e == "hecho"
		b.late = e == "toca"
	for g in _group_buttons.size():  # (el botón de los adornos: apagado mientras lo estén sus tres productos)
		var tools: Array = groups[g].tools
		if tools.size() > 1:
			_group_buttons[g].apagado = tools.all(func(t: int) -> bool: return _estado(t) == "espera")


func _estado(tool_i: int) -> String:
	if _guia.is_empty():
		return ""
	return String(_guia.get(tool_i, "espera"))


## ¿Se puede tocar esa herramienta ahora? Si no, lo que toca late más fuerte un momento (para que se vea adónde ir).
func _permitida(tool_i: int) -> bool:
	if _guia.is_empty() or _estado(tool_i) == "toca":
		return true
	Sfx.play("boing")
	for k in tool_buttons.size():
		if tool_buttons[k] != null and _estado(k) == "toca":
			var b := tool_buttons[k]
			b.pivot_offset = b.size / 2.0
			var tw := b.create_tween()
			tw.tween_property(b, "scale", Vector2(1.25, 1.25), 0.12)
			tw.tween_property(b, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	return false


## Dos toques seguidos en lo mismo cuentan como uno.
func _debounced(key: String) -> bool:
	var now := Time.get_ticks_msec()
	if now - int(_last_tap.get(key, -10000)) < TAP_GAP:
		return true
	_last_tap[key] = now
	return false


func _set_tab(id: String) -> void:
	if id != tab:
		tab = id
		tab_changed.emit(id)


# --- Lo que se toca -----------------------------------------------------------------------------------------------

func _on_group(g: int) -> void:
	# Mientras se pinta, la fila no responde: a ese toque solo se llega con el pulgar que ya estaba apoyado ahí (al
	# levantarlo, la repisa se cerraba o cambiaba el producto a mitad del trazo).
	if painting.is_valid() and painting.call():
		return
	# (un toque justo cuando la repisa se abrió sola, al entrar, la volvía a cerrar)
	if _debounced("g%d" % g) or Time.get_ticks_msec() - _auto_ms < 600:
		return
	var spec: Dictionary = groups[g]
	var t: int = _group_tool.get(spec.id, spec.tools[0])
	if spec.tools.size() == 1 and not _permitida(t):
		return
	if spec.tools.size() > 1 and not _guia.is_empty() and not (spec.tools as Array).any(func(k: int) -> bool: return _estado(k) == "toca"):
		_permitida(t)
		return
	if g == group and not folded and tab == "maquillaje":  # el que está abierto: tocarlo cierra la repisa
		folded = true
		Sfx.play("tap")
		refresh()
		return
	folded = false
	Sfx.play("pop")
	tool_picked.emit(t)  # (el Maquillaje cambia de herramienta y llama a on_tool, que acomoda todo)


func _on_product(t: int) -> void:
	if _permitida(t):
		tool_picked.emit(t)


func _on_goma() -> void:
	if painting.is_valid() and painting.call():
		return
	if _permitida(GOMA):
		Sfx.play("pop")
		tool_picked.emit(GOMA)


func _on_look(id: String) -> void:
	if id == _look:
		return
	set_look(id)
	look_picked.emit(id)


## Qué conjunto tiene puesto Tiny (lo anota el Maquillaje; la bandeja ya no lo muestra).
func set_look(id: String) -> void:
	_look = id


func _on_back() -> void:
	folded = true
	refresh()


## Lo llama el Maquillaje cuando cambia de herramienta (con la bandeja o por código): queda en la mano, con su botón
## marcado (y su repisa a la vista, si la bandeja está abierta).
func on_tool(i: int) -> void:
	_current_tool = i
	group = -1
	for g in groups.size():
		var spec: Dictionary = groups[g]
		if i in spec.tools:
			group = g
			_group_tool[spec.id] = i
	if i != GOMA and _tool_ids[i] != "accesorios":
		_paint_tool = i
	_set_tab("maquillaje")
	refresh()


func fold(value: bool, animate := true) -> void:
	if folded == value:
		return
	folded = value
	_auto_ms = Time.get_ticks_msec()
	refresh(animate)


## Como las solapas de antes (lo usan el Maquillaje y las pruebas): "ropa" deja a Tiny de cuerpo entero, sin pintar
## (la repisa se cierra); "maquillaje" vuelve al último producto.
func _on_tab(id: String) -> void:
	if id == "ropa":
		_set_tab("ropa")
		refresh()
	else:
		folded = false
		tool_picked.emit(_paint_tool)


## Para las capturas de prueba: estado directo, sin animación. `tab_id`: "maquillaje" o "ropa"; `group_id`: boca,
## sombra (u ojos), delineador, mascara, piel, pelo, adornos, accesorios o goma.
func apply_test(tab_id: String, group_id: String, fold_it: bool) -> void:
	folded = false
	match group_id:
		"":
			if tab_id == "ropa":
				_on_tab("ropa")
		"ropa":
			_on_tab("ropa")
		"accesorios":
			tool_picked.emit(_tool_ids.find("accesorios"))
		"goma":
			tool_picked.emit(GOMA)
		_:
			var g := _group_of("sombra" if group_id == "ojos" else group_id)
			if g >= 0:
				tool_picked.emit(groups[g].tools[0])
	folded = fold_it
	refresh(false)


# --- Piezas -------------------------------------------------------------------------------------------------------

## El Atrás de Android (Game lo busca en el grupo "cierra_con_atras"): solo "está" con la repisa abierta.
class BackCatcher extends Control:
	signal closing

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		add_to_group("cierra_con_atras")

	func close() -> void:
		closing.emit()


## La repisa del producto abierto: una ficha de gelatina de su color (como las miniaturas del home).
class Shelf extends PanelContainer:
	var tint := Color.BLACK:
		set(v):
			if not v.is_equal_approx(tint):
				tint = v
				var sb := UI.ficha(v, Color.WHITE, true)
				for side in [SIDE_LEFT, SIDE_RIGHT]:
					sb.set_content_margin(side, 26)
				sb.set_content_margin(SIDE_TOP, 20)
				sb.set_content_margin(SIDE_BOTTOM, 18)
				add_theme_stylebox_override("panel", sb)

	func _init() -> void:
		tint = UI.PINK
