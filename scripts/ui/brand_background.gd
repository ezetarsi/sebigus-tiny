class_name BrandBackground
extends Control
## Fondo de Diseño cubriendo la pantalla ("home" = el degradé pastel del home; si no, uno de
## assets/backgrounds), con brillitos y corazoncitos que titilan encima, suaves.

var _texture: Texture2D
var _sparkles := []
var _t := 0.0


func _init(bg_id := "estrellas") -> void:
	_texture = load("res://assets/home/fondo.jpg" if bg_id == "home" else "res://assets/backgrounds/%s.jpg" % bg_id)
	mouse_filter = MOUSE_FILTER_IGNORE
	for i in 12:
		_sparkles.append({
			"x": randf(), "y": randf(), "r": randf_range(7, 16),
			"ph": randf() * TAU, "heart": i % 5 == 0,
		})


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	# "Cubrir": escala la imagen para llenar la pantalla sin deformarla.
	var tex_size := _texture.get_size()
	var s := maxf(size.x / tex_size.x, size.y / tex_size.y)
	draw_texture_rect(_texture, Rect2((size - tex_size * s) / 2.0, tex_size * s), false)
	for sp in _sparkles:
		var p := Vector2(sp.x * size.x, sp.y * size.y)
		var k := 0.5 + 0.5 * sin(_t * 1.1 + sp.ph)
		if k < 0.08 or sp.r * k < 1.5:
			continue  # apagado (y un polígono de tamaño casi 0 no se puede dibujar: "triangulation failed")
		if sp.heart:
			draw_colored_polygon(Doodles.heart(p, sp.r * k), Color(1, 1, 1, 0.35 * k))
		else:
			_twinkle(p, sp.r * k, Color(1, 1, 1, 0.6 * k))


## Destello de 4 puntas como los de los banners.
func _twinkle(c: Vector2, r: float, color: Color) -> void:
	if r < 1.5:
		return  # (tan chico no se ve, y a veces no se puede armar el polígono: "triangulation failed")
	var pts := PackedVector2Array()
	for i in 8:
		var rr := r if i % 2 == 0 else r * 0.22
		pts.append(c + Vector2.from_angle(TAU * i / 8.0 - PI / 2.0) * rr)
	draw_colored_polygon(pts, color)
