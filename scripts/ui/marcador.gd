class_name Marcador
extends PanelContainer
## El tiempo de una partida y el récord de ese nivel, en una fichita blanca: el reloj con el tiempo y la coronita con
## el mejor. Si es récord nuevo, la coronita salta y suena. Va en el final del Memotest (debajo de Tiny) y del
## Rompecabezas (debajo de la imagen).

var _tiempo: Label
var _mejor: Label
var _corona: TextureRect


func _init() -> void:
	visible = false
	mouse_filter = MOUSE_FILTER_IGNORE
	var sb := UI.ficha("blanco", Color.WHITE, true)
	sb.content_margin_left = 44
	sb.content_margin_right = 48
	sb.content_margin_top = 20
	sb.content_margin_bottom = 22
	add_theme_stylebox_override("panel", sb)
	var fila := HBoxContainer.new()
	fila.alignment = BoxContainer.ALIGNMENT_CENTER
	fila.add_theme_constant_override("separation", 14)
	fila.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(fila)
	fila.add_child(_dibujo("reloj", 96))
	_tiempo = UI.label("0:00", 88, UI.PINK, 18, Color.WHITE)
	fila.add_child(_tiempo)
	var aire := Control.new()
	aire.custom_minimum_size = Vector2(34, 0)
	fila.add_child(aire)
	_corona = _dibujo("corona", 78)
	fila.add_child(_corona)
	_mejor = UI.label("0:00", 60, UI.TEXT, 14, Color.WHITE)
	fila.add_child(_mejor)


func _dibujo(pieza: String, lado: float) -> TextureRect:
	var t := TextureRect.new()
	t.texture = UI.pieza(pieza)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.custom_minimum_size = Vector2(lado, lado)
	t.mouse_filter = MOUSE_FILTER_IGNORE
	return t


## Lo muestra (con rebote) centrado en `centro`. `tiempo` y `mejor` en segundos; `nuevo`: es récord.
func mostrar(tiempo: float, mejor: float, nuevo: bool, centro: Vector2, espera := 0.0) -> void:
	if tiempo <= 0.0:
		visible = false
		return
	_tiempo.text = Records.texto(tiempo)
	_mejor.text = Records.texto(mejor if mejor > 0.0 else tiempo)
	visible = true
	reset_size()
	position = centro - size / 2.0
	pivot_offset = size / 2.0
	scale = Vector2.ZERO
	var tw := create_tween()
	tw.tween_interval(espera)
	tw.tween_property(self, "scale", Vector2.ONE, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_corona.pivot_offset = _corona.custom_minimum_size / 2.0
	_corona.scale = Vector2.ONE
	if nuevo:  # la coronita salta dos veces
		tw.tween_callback(Sfx.play.bind("brillo"))
		for k in 2:
			tw.tween_property(_corona, "scale", Vector2(1.5, 1.5), 0.16).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
			tw.tween_property(_corona, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func ocultar() -> void:
	visible = false
