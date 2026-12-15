class_name GridIcon
extends Control
## Dibujito de una grilla de cartas o piezas, para elegir el nivel sin leer.

var cols := 2
var rows := 2


func _draw() -> void:
	var cell := minf(size.x / cols, size.y / rows)
	var gap := cell * 0.14
	var origin := (size - Vector2(cols, rows) * cell) / 2.0
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color.WHITE
	sb.set_corner_radius_all(int(cell * 0.2))
	for y in rows:
		for x in cols:
			draw_style_box(sb, Rect2(origin + Vector2(x, y) * cell + Vector2(gap, gap) / 2.0,
				Vector2(cell - gap, cell - gap)))
