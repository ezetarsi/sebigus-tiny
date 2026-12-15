class_name Doodles
## Dibujos vectoriales en estilo "sticker" con borde oscuro, para íconos y
## decoración (las cartas del memotest usan fotos de las muñecas).


static func draw(ci: CanvasItem, id: String, c: Vector2, r: float) -> void:
	var w := maxf(2.0, r * 0.07)
	match id:
		"heart":
			fill(ci, heart(c, r), Color("ff5c8a"), w)
			shine(ci, c + Vector2(-0.42, -0.32) * r, r)
		"butterfly":
			for side in [-1.0, 1.0]:
				fill(ci, ellipse(c + Vector2(side * 0.48, -0.3) * r, 0.48 * r, 0.4 * r, side * 0.5), Color("b58cff"), w)
				fill(ci, ellipse(c + Vector2(side * 0.36, 0.38) * r, 0.32 * r, 0.27 * r, -side * 0.5), Color("ff8fd0"), w)
				ci.draw_circle(c + Vector2(side * 0.5, -0.32) * r, 0.12 * r, Color(1, 1, 1, 0.8), true, -1.0, true)
				ci.draw_line(c + Vector2(0, -0.45) * r, c + Vector2(side * 0.3, -0.95) * r, UI.INK, w, true)
			fill(ci, ellipse(c + Vector2(0, 0.05) * r, 0.12 * r, 0.55 * r), Color("6b4a8a"), w)
		"rainbow":
			var bands := [Color("ff5c6c"), Color("ffa53d"), Color("ffe14d"), Color("5fd38a"), Color("4fb3ff"), Color("b06bff")]
			for i in bands.size():
				var rr := r * (0.95 - i * 0.11)
				ci.draw_arc(c + Vector2(0, 0.35) * r, rr, PI, TAU, 32, bands[i], r * 0.11, true)
			ci.draw_arc(c + Vector2(0, 0.35) * r, r * 1.0, PI, TAU, 32, UI.INK, w, true)
			for side in [-1.0, 1.0]:
				circle(ci, c + Vector2(side * 0.62, 0.38) * r, 0.24 * r, Color.WHITE, w)
				circle(ci, c + Vector2(side * 0.84, 0.42) * r, 0.18 * r, Color.WHITE, w)
		"star":
			star(ci, c + Vector2(0, 0.06) * r, r, UI.YELLOW)
			face(ci, c + Vector2(0, 0.12) * r, r * 0.45)
		"sun":
			for i in 10:
				var d := Vector2.from_angle(TAU * i / 10.0)
				var p := d.orthogonal() * r * 0.17
				fill(ci, PackedVector2Array([c + d * r, c + d * r * 0.55 + p, c + d * r * 0.55 - p]),
					Color("ff9f2e"), w)
			circle(ci, c, r * 0.62, Color("ffd23f"), w)
			face(ci, c, r * 0.62)
		"flower":
			draw_line_stroke(ci, c + Vector2(0, 0.3) * r, c + Vector2(0, 1.0) * r, Color("5fcf7f"), w * 2.2)
			for i in 6:
				circle(ci, c + Vector2.from_angle(TAU * i / 6.0 - PI / 2.0) * r * 0.48, r * 0.32,
					Color("ff8fd0"), w)
			circle(ci, c, r * 0.34, Color("ffd23f"), w)
			face(ci, c, r * 0.34)
		"apple":
			draw_line_stroke(ci, c + Vector2(0, -0.5) * r, c + Vector2(0.12, -0.95) * r, Color("8a5a3c"), w * 2.0)
			fill(ci, ellipse(c + Vector2(0.32, -0.78) * r, 0.3 * r, 0.13 * r, -0.5), Color("5fcf7f"), w)
			fill(ci, ellipse(c + Vector2(0, 0.12) * r, 0.8 * r, 0.74 * r), Color("ff4b4b"), w)
			shine(ci, c + Vector2(-0.38, -0.15) * r, r)
		"fish":
			fill(ci, PackedVector2Array([c + Vector2(0.35, 0) * r, c + Vector2(0.98, -0.5) * r,
				c + Vector2(0.98, 0.5) * r]), Color("ffa63d"), w)
			fill(ci, ellipse(c + Vector2(-0.12, 0) * r, 0.66 * r, 0.46 * r), Color("4fb3ff"), w)
			circle(ci, c + Vector2(-0.42, -0.1) * r, 0.14 * r, Color.WHITE, w)
			ci.draw_circle(c + Vector2(-0.44, -0.08) * r, 0.07 * r, UI.INK, true, -1.0, true)
			ci.draw_arc(c + Vector2(-0.1, 0.0) * r, 0.22 * r, -0.4 * PI, 0.4 * PI, 12, UI.INK, w, true)
			circle(ci, c + Vector2(-0.75, -0.65) * r, 0.1 * r, Color(1, 1, 1, 0.8), w * 0.6)
		"balloon":
			var s := PackedVector2Array()
			for i in 9:
				var k := i / 8.0
				s.append(c + Vector2(sin(k * TAU * 1.5) * 0.1, 0.55 + k * 0.45) * r)
			ci.draw_polyline(s, UI.INK, w * 0.8, true)
			fill(ci, ellipse(c + Vector2(0, -0.18) * r, 0.62 * r, 0.74 * r), Color("b06bff"), w)
			fill(ci, PackedVector2Array([c + Vector2(0, 0.52) * r, c + Vector2(-0.12, 0.66) * r,
				c + Vector2(0.12, 0.66) * r]), Color("b06bff"), w * 0.8)
			shine(ci, c + Vector2(-0.3, -0.45) * r, r)
		"moon":
			var outer := ellipse(c + Vector2(-0.05, 0) * r, 0.78 * r, 0.78 * r)
			var inner := ellipse(c + Vector2(0.38, -0.22) * r, 0.62 * r, 0.62 * r)
			for poly in Geometry2D.clip_polygons(outer, inner):
				fill(ci, poly, Color("ffe066"), w)
			star(ci, c + Vector2(0.55, 0.45) * r, r * 0.26, UI.YELLOW)
			ci.draw_arc(c + Vector2(-0.45, -0.05) * r, 0.1 * r, 0.1 * PI, 0.9 * PI, 10, UI.INK, w, true)


# --- Primitivas -------------------------------------------------------------

## Polígono relleno con borde oscuro.
static func fill(ci: CanvasItem, pts: PackedVector2Array, color: Color, w: float) -> void:
	ci.draw_colored_polygon(pts, color)
	var closed := pts.duplicate()
	closed.append(pts[0])
	ci.draw_polyline(closed, UI.INK, w, true)


static func circle(ci: CanvasItem, c: Vector2, r: float, color: Color, w: float) -> void:
	ci.draw_circle(c, r, color, true, -1.0, true)
	ci.draw_arc(c, r, 0, TAU, 48, UI.INK, w, true)


static func star(ci: CanvasItem, c: Vector2, r: float, color: Color) -> void:
	var pts := PackedVector2Array()
	for i in 10:
		var rr := r if i % 2 == 0 else r * 0.48
		pts.append(c + Vector2.from_angle(-PI / 2.0 + TAU * i / 10.0) * rr)
	fill(ci, pts, color, maxf(2.0, r * 0.08))


static func ellipse(c: Vector2, rx: float, ry: float, rot := 0.0, n := 40) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in n:
		var a := TAU * i / n
		pts.append(c + Vector2(cos(a) * rx, sin(a) * ry).rotated(rot))
	return pts


static func rect(c: Vector2, hx: float, hy: float) -> PackedVector2Array:
	return PackedVector2Array([c + Vector2(-hx, -hy), c + Vector2(hx, -hy), c + Vector2(hx, hy), c + Vector2(-hx, hy)])


static func heart(c: Vector2, r: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in 48:
		var t := TAU * i / 48.0
		var x := 16.0 * pow(sin(t), 3)
		var y := 13.0 * cos(t) - 5.0 * cos(2 * t) - 2.0 * cos(3 * t) - cos(4 * t)
		pts.append(c + Vector2(x, -y - 2.5) * (r / 17.0))
	return pts


## Carita simple (ojos y sonrisa) para soles, flores y estrellas.
static func face(ci: CanvasItem, c: Vector2, s: float) -> void:
	var w := maxf(2.0, s * 0.1)
	for side in [-1.0, 1.0]:
		ci.draw_circle(c + Vector2(0.32 * side, -0.12) * s, 0.1 * s, UI.INK, true, -1.0, true)
		ci.draw_circle(c + Vector2(0.55 * side, 0.18) * s, 0.12 * s, Color(1, 0.4, 0.6, 0.45), true, -1.0, true)
	ci.draw_arc(c + Vector2(0, 0.08) * s, 0.22 * s, 0.15 * PI, 0.85 * PI, 12, UI.INK, w, true)


static func shine(ci: CanvasItem, c: Vector2, r: float) -> void:
	ci.draw_colored_polygon(ellipse(c, 0.14 * r, 0.08 * r, -0.7), Color(1, 1, 1, 0.75))


## Rectángulo con esquinas redondeadas como polígono (para recortar fotos).
static func rounded_rect(r: Rect2, radius: float, segs := 6) -> PackedVector2Array:
	var pts := PackedVector2Array()
	radius = minf(radius, minf(r.size.x, r.size.y) / 2.0)
	var corners := [
		[r.position + Vector2(r.size.x - radius, radius), -PI / 2.0],
		[r.end - Vector2(radius, radius), 0.0],
		[r.position + Vector2(radius, r.size.y - radius), PI / 2.0],
		[r.position + Vector2(radius, radius), PI],
	]
	for corner in corners:
		for i in segs + 1:
			pts.append(corner[0] + Vector2.from_angle(corner[1] + PI / 2.0 * i / segs) * radius)
	return pts


## Dibuja una textura recortada con esquinas redondeadas, cubriendo el rectángulo.
static func photo(ci: CanvasItem, tex: Texture2D, r: Rect2, radius: float) -> void:
	var pts := rounded_rect(r, radius)
	var uvs := PackedVector2Array()
	var aspect := float(tex.get_width()) / tex.get_height()
	var scale := Vector2(r.size.x, r.size.x / aspect) if r.size.x / r.size.y > aspect \
		else Vector2(r.size.y * aspect, r.size.y)
	for p in pts:
		uvs.append((p - r.get_center()) / scale + Vector2(0.5, 0.5))
	ci.draw_polygon(pts, PackedColorArray([Color.WHITE]), uvs, tex)


static func draw_line_stroke(ci: CanvasItem, a: Vector2, b: Vector2, color: Color, w: float) -> void:
	ci.draw_line(a, b, UI.INK, w * 1.6, true)
	ci.draw_line(a, b, color, w, true)
