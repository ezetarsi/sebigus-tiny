class_name PuzzlePiece
extends Control
## Una pieza: el polígono recortado de la imagen. Se arrastra con el dedo;
## en la bandeja se ve más chica y al levantarla crece a su tamaño real.

signal dropped(piece: PuzzlePiece)

var texture: Texture2D
var outline: PackedVector2Array  ## contorno en píxeles de la imagen
var bbox: Rect2                  ## caja del contorno, en píxeles de la imagen
var target := Vector2.ZERO       ## su lugar en el tablero (coordenadas del padre)
var tray_pos := Vector2.ZERO
var tray_scale := 1.0
var slot := -1                   ## lugar en la bandeja; -1 si espera su turno o ya está puesta
var placed := false
var dragging := false
var _local := PackedVector2Array()
var _uvs := PackedVector2Array()
var _grab := Vector2.ZERO
var _glow := 0.0


func setup(tex: Texture2D, pts: PackedVector2Array) -> void:
	texture = tex
	outline = pts
	bbox = Rect2(pts[0], Vector2.ZERO)
	for p in pts:
		bbox = bbox.expand(p)
	var img := tex.get_size()
	for p in pts:
		_uvs.append(p / img)


## Ajusta el dibujo a la escala del tablero (píxeles de pantalla por píxel de imagen).
func set_board_scale(s: float) -> void:
	_local.clear()
	for p in outline:
		_local.append((p - bbox.position) * s)
	size = bbox.size * s
	queue_redraw()


func _has_point(point: Vector2) -> bool:
	return Geometry2D.is_point_in_polygon(point, _local)


func _gui_input(event: InputEvent) -> void:
	if placed:
		return
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		if event.pressed:
			dragging = true
			move_to_front()
			_grab = (get_parent().get_local_mouse_position() - position) / scale.x
			Sfx.play("tap")
			create_tween().tween_property(self, "scale", Vector2.ONE, 0.12)
		elif dragging:
			dragging = false
			dropped.emit(self)
	elif event is InputEventMouseMotion and dragging:
		accept_event()
		position = get_parent().get_local_mouse_position() - _grab * scale.x


func snap() -> void:
	placed = true
	dragging = false
	mouse_filter = MOUSE_FILTER_IGNORE
	var tw := create_tween().set_parallel()
	tw.tween_property(self, "position", target, 0.15).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(self, "scale", Vector2.ONE, 0.15)
	tw.tween_method(func(v: float) -> void:
		_glow = v
		queue_redraw(), 1.0, 0.0, 0.9)


func go_to_tray(delay := 0.0) -> void:
	var tw := create_tween().set_parallel()
	tw.tween_property(self, "position", tray_pos, 0.45).set_delay(delay) \
		.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(self, "scale", Vector2.ONE * tray_scale, 0.45).set_delay(delay)


func _draw() -> void:
	if _local.size() < 3:
		return
	if not placed:
		var shadow := PackedVector2Array()
		for p in _local:
			shadow.append(p + Vector2(5, 8))
		draw_colored_polygon(shadow, Color(UI.INK, 0.25))
	draw_polygon(_local, PackedColorArray([Color.WHITE]), _uvs, texture)
	var closed := _local.duplicate()
	closed.append(_local[0])
	if not placed:
		draw_polyline(closed, Color.WHITE, 4.0, true)
	elif _glow > 0.0:
		draw_polyline(closed, Color(UI.YELLOW, _glow), 2.0 + 8.0 * _glow, true)
