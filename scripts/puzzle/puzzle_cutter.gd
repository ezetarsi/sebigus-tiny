class_name PuzzleCutter
## Corta una imagen en piezas de rompecabezas distintas en cada partida:
## corre un poco las líneas de la grilla y sortea el estilo de corte y la
## forma, el tamaño y el lado de cada orejita.

const STYLES := ["clasico", "clasico", "redondo", "ondas"]


## Devuelve el contorno de cada pieza (en píxeles de la imagen), fila por fila.
static func cut(img: Vector2, cols: int, rows: int, style := "") -> Array[PackedVector2Array]:
	if style == "":
		style = STYLES.pick_random()
	var cell := img / Vector2(cols, rows)
	var jitter := 0.12 if cols * rows > 4 else 0.07

	# Esquinas de la grilla; las interiores se corren al azar.
	var corners := []
	for y in rows + 1:
		var row := []
		for x in cols + 1:
			var p := Vector2(x, y) * cell
			if x > 0 and x < cols:
				p.x += randf_range(-jitter, jitter) * cell.x
			if y > 0 and y < rows:
				p.y += randf_range(-jitter, jitter) * cell.y
			row.append(p)
		corners.append(row)

	# Cada borde se genera una sola vez y lo comparten las dos piezas vecinas.
	var horiz := []  # horiz[y][x]: de corners[y][x] a corners[y][x + 1]
	for y in rows + 1:
		var row := []
		for x in cols:
			row.append(_edge(corners[y][x], corners[y][x + 1], style, y > 0 and y < rows))
		horiz.append(row)
	var vert := []  # vert[y][x]: de corners[y][x] a corners[y + 1][x]
	for y in rows:
		var row := []
		for x in cols + 1:
			row.append(_edge(corners[y][x], corners[y + 1][x], style, x > 0 and x < cols))
		vert.append(row)

	var out: Array[PackedVector2Array] = []
	for y in rows:
		for x in cols:
			var pts := PackedVector2Array()
			pts.append_array(_open(horiz[y][x]))
			pts.append_array(_open(vert[y][x + 1]))
			pts.append_array(_open(_reversed(horiz[y + 1][x])))
			pts.append_array(_open(_reversed(vert[y][x])))
			out.append(pts)
	return out


static func _edge(a: Vector2, b: Vector2, style: String, inner: bool) -> PackedVector2Array:
	if not inner:
		return PackedVector2Array([a, b])
	var d := b - a
	var n := d.orthogonal().normalized() * d.length() * (1.0 if randf() < 0.5 else -1.0)
	var out := PackedVector2Array()
	for q in _profile(style):
		out.append(a + d * q.x + n * q.y)
	return out


## Forma de un borde en coordenadas (avance, altura), de (0, 0) a (1, 0),
## medidas en largos de borde.
static func _profile(style: String) -> PackedVector2Array:
	var pts := PackedVector2Array([Vector2.ZERO])
	var c := randf_range(0.42, 0.58)
	match style:
		"clasico":
			var r := randf_range(0.12, 0.15)
			var neck := r * randf_range(0.5, 0.62)
			var att := r * 0.25
			var cy := att + sqrt(r * r - neck * neck)
			pts.append(Vector2(c - neck - r * 0.35, 0.0))
			pts.append(Vector2(c - neck, att * 0.6))
			var a0 := atan2(att - cy, -neck) + TAU
			var a1 := atan2(att - cy, neck)
			for i in 21:
				var a := lerpf(a0, a1, i / 20.0)
				pts.append(Vector2(c + r * cos(a), cy + r * sin(a)))
			pts.append(Vector2(c + neck, att * 0.6))
			pts.append(Vector2(c + neck + r * 0.35, 0.0))
		"redondo":
			var r := randf_range(0.14, 0.18)
			for i in 17:
				var a := lerpf(PI, 0.0, i / 16.0)
				pts.append(Vector2(c + r * cos(a), r * sin(a) * 1.1))
		"ondas":
			var amp := randf_range(0.1, 0.15)
			var ripple := randf_range(-0.05, 0.05)
			for i in range(1, 24):
				var t := i / 24.0
				pts.append(Vector2(t, amp * sin(PI * t) + ripple * sin(3.0 * PI * t)))
	pts.append(Vector2(1.0, 0.0))
	return pts


## Saca el último punto, que es el primero del borde siguiente.
static func _open(edge: PackedVector2Array) -> PackedVector2Array:
	return edge.slice(0, edge.size() - 1)


static func _reversed(edge: PackedVector2Array) -> PackedVector2Array:
	var r := edge.duplicate()
	r.reverse()
	return r
