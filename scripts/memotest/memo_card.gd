class_name MemoCard
extends Control
## Una carta del memotest. El frente es un ícono de Diseño (con transparencia), entero y centrado sobre la carta
## blanca con un halo del color del nivel. El dorso es el diseño que mandó Ezequiel (trazos y el logo de Tiny), del
## color del nivel (assets/memotest/dorso_<color>.jpg), con el borde blanco de la carta. Se da vuelta con un giro en X.

signal tapped(card: MemoCard)

var face := ""  ## ruta del ícono; dos cartas son par si tienen el mismo
var face_up := false
var matched := false
var back_color := UI.VIOLET
var _texture: Texture2D
var _back: Texture2D
var _showing_face := false
var _glow := 0.0


func setup(face_path: String, color: Color, back := "rosa") -> void:
	face = face_path
	back_color = color
	_texture = load(face_path)
	_back = load("res://assets/memotest/dorso_%s.jpg" % back)


func _ready() -> void:
	resized.connect(func() -> void: pivot_offset = size / 2.0)


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		tapped.emit(self)


func flip(up: bool) -> void:
	face_up = up
	var tw := create_tween()
	tw.tween_property(self, "scale:x", 0.0, 0.11).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	tw.tween_callback(func() -> void:
		_showing_face = up
		queue_redraw())
	tw.tween_property(self, "scale:x", 1.0, 0.11).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)


func celebrate() -> void:
	matched = true
	var tw := create_tween().set_parallel()
	tw.tween_property(self, "scale", Vector2(1.12, 1.12), 0.15).set_trans(Tween.TRANS_BACK)
	tw.tween_method(func(v: float) -> void:
		_glow = v
		queue_redraw(), 0.0, 1.0, 0.3)
	tw.chain().tween_property(self, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _draw() -> void:
	var rect := Rect2(Vector2.ZERO, size)
	var radius := size.x * 0.12
	if not _showing_face:
		draw_style_box(_box(Color.WHITE, Color.WHITE, radius), rect)
		Doodles.photo(self, _back, Rect2(Vector2(10, 10), size - Vector2(20, 26)), radius * 0.8)
	else:
		if _glow > 0.0:
			draw_style_box(_box(Color(UI.YELLOW, 0.6 * _glow), Color(UI.YELLOW, 0.0), radius * 1.3),
				rect.grow(16.0 * _glow))
		var border := UI.YELLOW if matched else back_color
		draw_style_box(_box(Color.WHITE, border, radius), rect)
		var inner := rect.grow(-size.x * 0.1)
		var side := minf(inner.size.x, inner.size.y)
		var ic := inner.get_center()
		draw_circle(ic, side * 0.5, Color(back_color, 0.13), true, -1.0, true)
		draw_texture_rect(_texture, Rect2(ic - Vector2(side, side) / 2.0, Vector2(side, side)), false)
		if matched:
			UI.draw_pieza(self, "estrella", Vector2(size.x * 0.15, size.y * 0.105), size.x * 0.24)
			UI.draw_pieza(self, "corazon", Vector2(size.x * 0.85, size.y * 0.895), size.x * 0.24)


func _box(bg: Color, border: Color, radius: float) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.set_corner_radius_all(int(radius))
	sb.border_color = border
	sb.set_border_width_all(10)
	sb.border_width_bottom = 16
	sb.shadow_color = Color(UI.INK, 0.18)
	sb.shadow_size = 8
	sb.shadow_offset = Vector2(0, 6)
	return sb
