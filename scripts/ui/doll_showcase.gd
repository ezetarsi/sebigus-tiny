class_name DollShowcase
extends Control
## Muñecas Tiny (fotos recortadas) que se balancean; si las tocan, saltan.

var dance := false
var _dolls: Array[Texture2D] = []
var _jumps: Array[float] = []
var _t := 0.0


func _init(paths: PackedStringArray = PackedStringArray()) -> void:
	for p in paths:
		_dolls.append(load(p))
		_jumps.append(0.0)
	mouse_filter = MOUSE_FILTER_STOP


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and not _dolls.is_empty():
		var i := clampi(int(event.position.x / size.x * _dolls.size()), 0, _dolls.size() - 1)
		Sfx.play("boing")
		var tw := create_tween()
		tw.tween_method(func(v: float) -> void: _jumps[i] = v, 0.0, 1.0, 0.18) \
			.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_method(func(v: float) -> void: _jumps[i] = v, 1.0, 0.0, 0.5) \
			.set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)


func _draw() -> void:
	var n := _dolls.size()
	if n == 0:
		return
	# La del medio va adelante y más grande; las de los costados, detrás.
	var order := range(n)
	order.sort_custom(func(a: int, b: int) -> bool: return absi(a - n / 2) > absi(b - n / 2))
	for i: int in order:
		var front := i == n / 2
		var h := size.y * (0.92 if front else 0.74)
		var tex := _dolls[i]
		var w := h * tex.get_width() / tex.get_height()
		var cx := size.x * (i + 0.5) / n
		var speed := 8.0 if dance else 2.4
		var bob := absf(sin(_t * speed + i * 1.3)) * h * (0.06 if dance else 0.025) + _jumps[i] * h * 0.25
		var bottom := size.y * 0.97
		draw_colored_polygon(Doodles.ellipse(Vector2(cx, bottom), w * 0.4, 16.0), Color(UI.INK, 0.15))
		var tilt := sin(_t * speed * 0.5 + i) * (0.08 if dance else 0.03)
		draw_set_transform(Vector2(cx, bottom - bob), tilt)
		draw_texture_rect(tex, Rect2(-w / 2.0, -h, w, h), false)
		draw_set_transform(Vector2.ZERO)
