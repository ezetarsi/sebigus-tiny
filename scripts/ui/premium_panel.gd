class_name PremiumPanel
extends Overlay
## El cartel del pase premium (ver Premium): qué trae, que es una sola compra y el botón con el precio. El botón no
## compra: abre la pantalla para grandes (ParaGrandes) y recién después la tienda. Con el pase ya comprado, en lugar
## del botón dice que ya es tuyo. Es el único cartel del juego con texto corrido: es para la persona grande que va a
## comprar, y la política de Familias pide precio y condiciones claros antes de la compra. Nunca se abre solo: lo abre
## un candado o la corona del inicio. Tocar afuera o el Atrás lo cierran.
## Pruebas: --premium=simulado,compra toca solo el botón (con --grandes=ok pasa la pantalla para grandes).

signal cerrado(compro: bool)

const LINEAS := [
	["candado", "Todos los conjuntos y rompecabezas"],
	["corazon", "Seguir gratis en cada carrera, sin anuncio"],
	["estrella", "Todo lo nuevo que vaya llegando"],
]
const MINIS := 5  ## cuántas miniaturas de lo premium entran en la fila

var _compro := false
var _comprar: Button
var _tuyo: Control
var _nota: Label
var _una: Label
var _grandes: ParaGrandes


func _init() -> void:
	super()
	box.add_theme_constant_override("separation", 22)
	box.add_child(_dibujo(UI.pieza("corona"), 150.0))
	box.add_child(UI.label("Tiny Premium", 88, UI.TEXT, 18, Color.WHITE))
	var fila := _minis()
	if fila != null:
		box.add_child(fila)
	var lista := VBoxContainer.new()
	lista.add_theme_constant_override("separation", 10)
	for l in LINEAS:
		var renglon := HBoxContainer.new()
		renglon.add_theme_constant_override("separation", 20)
		renglon.add_child(_dibujo(UI.pieza(String(l[0])), 78.0))
		var texto := UI.label(String(l[1]), 40, UI.TEXT, 0)
		texto.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		renglon.add_child(texto)
		lista.add_child(renglon)
	var centro := CenterContainer.new()
	centro.add_child(lista)
	box.add_child(centro)
	_una = UI.label("Una sola compra, para siempre", 46, UI.PINK, 12, Color.WHITE)
	box.add_child(_una)
	_comprar = Button.new()
	_comprar.custom_minimum_size = Vector2(560, 176)
	UI.style_button(_comprar, UI.PINK, 0.0, 84)
	_comprar.pressed.connect(_tocar_comprar)
	var c2 := CenterContainer.new()
	c2.add_child(_comprar)
	box.add_child(c2)
	_tuyo = HBoxContainer.new()
	(_tuyo as HBoxContainer).alignment = BoxContainer.ALIGNMENT_CENTER
	_tuyo.add_theme_constant_override("separation", 24)
	_tuyo.add_child(_dibujo(UI.pieza("corazon"), 110.0))
	_tuyo.add_child(UI.label("¡Ya es tuyo!", 72, UI.GREEN, 16, Color.WHITE))
	box.add_child(_tuyo)
	_nota = UI.label("La compra la hace una persona grande", 34, Color(UI.TEXT, 0.75), 0)
	box.add_child(_nota)
	_grandes = ParaGrandes.new()
	_grandes.add_to_group("cierra_con_atras")
	_grandes.paso.connect(_paso_grandes)
	add_child(_grandes)
	gui_input.connect(func(e: InputEvent) -> void:  # tocar afuera: se cierra
		if (e is InputEventScreenTouch or e is InputEventMouseButton) and e.pressed:
			close())


func _dibujo(tex: Texture2D, lado: float) -> TextureRect:
	var t := TextureRect.new()
	t.texture = tex
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.custom_minimum_size = Vector2(lado, lado)
	t.mouse_filter = MOUSE_FILTER_IGNORE
	return t


## Una fila con miniaturas de lo premium (los conjuntos primero y después los rompecabezas); sin nada premium, nada.
func _minis() -> Control:
	var rutas: Array[String] = []
	for id: String in Premium.lista("conjunto"):
		var r := CarreraTiny.SKINS + id + "_mini.png"
		if ResourceLoader.exists(r):
			rutas.append(r)
	var conjuntos := rutas.size()
	for id: String in Premium.lista("puzzle"):
		var r := "res://assets/puzzle_mini/" + id + ".png"
		if ResourceLoader.exists(r):
			rutas.append(r)
	if rutas.is_empty():
		return null
	# (de los dos tipos, si los hay: tres conjuntos y dos rompecabezas)
	var salen: Array[String] = []
	var de_conjuntos := mini(conjuntos, MINIS - mini(rutas.size() - conjuntos, 2))
	for i in de_conjuntos:
		salen.append(rutas[i])
	for i in range(conjuntos, rutas.size()):
		if salen.size() < MINIS:
			salen.append(rutas[i])
	var fila := HBoxContainer.new()
	fila.alignment = BoxContainer.ALIGNMENT_CENTER
	fila.add_theme_constant_override("separation", 10)
	for k in salen.size():
		var m := Mini.new()
		m.tex = load(salen[k])
		m.recorta = k < de_conjuntos
		fila.add_child(m)
	return fila


func open() -> void:
	_refrescar()
	super()
	if Game.args.has("premium") and "compra" in String(Game.args.get("premium", "")) and not Premium.tiene():
		get_tree().create_timer(1.0).timeout.connect(_tocar_comprar)


func close() -> void:
	if not visible:
		return
	super()
	cerrado.emit(_compro)


func _refrescar() -> void:
	var tiene := Premium.tiene()
	_comprar.text = Premium.precio()
	_comprar.get_parent().visible = not tiene and Premium.hay_tienda()
	_nota.visible = _comprar.get_parent().visible
	_tuyo.visible = tiene
	_una.visible = not tiene


func _tocar_comprar() -> void:
	if Premium.tiene() or _grandes.visible:
		return
	_grandes.open()


func _paso_grandes(bien: bool) -> void:
	if OS.is_debug_build():
		print("premium: pantalla para grandes · ", "pasó" if bien else "no pasó")
	if bien:
		Premium.comprar(self, _volvio_de_la_tienda)


func _volvio_de_la_tienda(compro: bool) -> void:
	if not compro:
		return
	_compro = true
	_refrescar()
	Sfx.play("win")
	Fx.confetti(self)


## Una miniatura de lo premium: una fichita blanca con la imagen adentro (de un conjunto, la franja del medio).
class Mini extends Control:
	var tex: Texture2D
	var recorta := false

	func _init() -> void:
		custom_minimum_size = Vector2(150, 214)
		mouse_filter = MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var r := Rect2(Vector2(4, 4), size - Vector2(8, 8))
		draw_style_box(UI.ficha("blanco", Color.WHITE, true), r)
		if tex == null:
			return
		var lugar := r.grow(-9.0)
		if recorta:
			var alto := float(tex.get_height()) * 0.97
			var ancho := alto * lugar.size.x / lugar.size.y
			draw_texture_rect_region(tex, lugar, Rect2((tex.get_width() - ancho) / 2.0, tex.get_height() - alto, ancho, alto))
		else:
			draw_texture_rect(tex, lugar, false)
