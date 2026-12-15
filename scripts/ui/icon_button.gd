class_name IconButton
extends Button
## Botón redondo como los del home (la casita y el engranaje): el círculo con aro blanco (assets/ui/
## redondo_<color>.png) y el ícono blanco liso con su sombra (icono_<id>.png: volver, casa, repetir, niveles, sigue,
## música, sonidos, lista, girar, acercar y, desde el 02/12/2026, los grupos y los productos del Maquillaje: los
## dibuja tools/ui_kit.py). draw_icon queda para el producto que sigue al dedo mientras se pinta, con su color.

var icon_id := "home"
var tint := UI.PINK  ## color del producto en los íconos del Maquillaje
var base: Texture2D  ## el círculo de su color
var selected := false:  ## el botón elegido lleva un aro violeta
	set(v):
		if v != selected:
			selected = v
			queue_redraw()
var badge := false      ## lleva abajo a la derecha una gotita del color elegido (`tint`): los productos del Maquillaje
## Los productos del Maquillaje van dibujados a color sobre un botón blanco (`dibujo`: una pieza de assets/ui, como
## "maq_labial"; ver con_dibujo). En el maquillaje guiado, además: `apagado` (todavía no toca: en grises), `hecho`
## (ya está: un tilde verde) y `late` (es lo que toca ahora: un aro rosa que late).
var dibujo := ""
var apagado := false:
	set(v):
		if v != apagado:
			apagado = v
			queue_redraw()
var hecho := false:
	set(v):
		if v != hecho:
			hecho = v
			queue_redraw()
var late := false:
	set(v):
		if v != late:
			late = v
			set_process(v)
			queue_redraw()


static func make(id: String, color: Color, side := 150.0) -> IconButton:
	var b := IconButton.new()
	b.icon_id = id
	b.custom_minimum_size = Vector2(side, side)
	vestir(b, color)
	return b


## Un botón blanco con un dibujo a color (los productos del Maquillaje).
static func con_dibujo(pieza: String, side := 150.0) -> IconButton:
	var b := make(pieza, UI.LILAC, side)
	b.base = UI.pieza("redondo_blanco")
	b.dibujo = pieza
	return b


func _ready() -> void:
	set_process(late)


func _process(_delta: float) -> void:
	queue_redraw()  # (solo mientras late)


## Le da a un botón el comportamiento de los botones (sonido y rebote) y el círculo de ese color, sin fondo propio.
static func vestir(b: IconButton, color: Color) -> void:
	UI.style_button(b, color)
	b.base = UI.pieza("redondo_" + UI.gloss_name(color))
	for st in ["normal", "hover", "pressed", "hover_pressed"]:
		b.add_theme_stylebox_override(st, StyleBoxEmpty.new())


func _draw() -> void:
	var down := get_draw_mode() in [DRAW_PRESSED, DRAW_HOVER_PRESSED]
	if selected:
		var ring := minf(size.x, size.y) * 0.5 + 2.0
		draw_arc(size / 2.0, ring + 5.0, 0.0, TAU, 56, UI.VIOLET, 8.0, true)
		draw_arc(size / 2.0, ring + 11.0, 0.0, TAU, 56, Color.WHITE, 4.0, true)
	if late:
		var pulso := 0.5 + 0.5 * sin(Time.get_ticks_msec() / 170.0)
		var radio := minf(size.x, size.y) * 0.5 + 5.0 + 7.0 * pulso
		draw_arc(size / 2.0, radio, 0.0, TAU, 56, Color(UI.PINK, 0.95 - 0.45 * pulso), 9.0, true)
	draw_base(self, base, Rect2(Vector2.ZERO, size), down)
	var sunk := 5.0 if down else 0.0
	var c := Vector2(size.x / 2.0, size.y / 2.0 + sunk)
	var hay_dibujo := false
	if dibujo != "":
		var tex := UI.pieza(dibujo + "_gris") if apagado else UI.pieza(dibujo)
		if tex == null:
			tex = UI.pieza(dibujo)
		if tex != null:
			var lado_d := minf(size.x, size.y) * 0.74
			draw_texture_rect(tex, Rect2(c - Vector2(lado_d, lado_d) / 2.0, Vector2(lado_d, lado_d)), false,
				Color(1, 1, 1, 0.8) if apagado else Color.WHITE)
			hay_dibujo = true
	if not hay_dibujo and not draw_blanco(self, icon_id, c, minf(size.x, size.y)):
		draw_icon(self, icon_id, c, minf(size.x, size.y) * 0.26, tint)
	if hecho:
		var lado_t := minf(size.x, size.y) * 0.4
		var en_t := Vector2(size.x / 2.0 + lado_t * 0.82, size.y / 2.0 - lado_t * 0.82 + sunk)
		draw_base(self, UI.pieza("redondo_verde"), Rect2(en_t - Vector2(lado_t, lado_t) / 2.0, Vector2(lado_t, lado_t)))
		draw_blanco(self, "ok", en_t, lado_t)
	if badge and not apagado:
		var lado := minf(size.x, size.y)
		var en := Vector2(size.x / 2.0 + lado * 0.33, size.y / 2.0 + lado * 0.33 + sunk)
		draw_circle(en, lado * 0.17, Color.WHITE, true, -1.0, true)
		draw_circle(en, lado * 0.125, tint, true, -1.0, true)
		draw_arc(en, lado * 0.125, 0.0, TAU, 28, Color(UI.INK, 0.18), 2.0, true)


## El círculo de un botón dentro de `r` (en la imagen el círculo ocupa el 80 %: alrededor va su sombra).
static func draw_base(ci: CanvasItem, tex: Texture2D, r: Rect2, down := false) -> void:
	if tex != null:
		ci.draw_texture_rect(tex, r.grow(minf(r.size.x, r.size.y) * 0.125), false,
			Color(0.88, 0.88, 0.91) if down else Color.WHITE)


## El ícono blanco `id` (si lo hay en assets/ui) centrado en `c`, para un botón de `lado` px. Devuelve si lo dibujó.
static func draw_blanco(ci: CanvasItem, id: String, c: Vector2, lado: float) -> bool:
	var tex := UI.pieza("icono_" + id)
	if tex == null:
		return false
	var s := lado * 0.66
	ci.draw_texture_rect(tex, Rect2(c - Vector2(s, s) / 2.0 + Vector2(0, s * 0.035), Vector2(s, s)), false)
	return true


## Dibuja el ícono `id` centrado en `c` con radio `r` (también lo usa el cursor del Maquillaje).
static func draw_icon(ci: CanvasItem, id: String, c: Vector2, r: float, tint := UI.PINK) -> void:
	var w := maxf(3.0, r * 0.14)
	match id:
		"home":
			Doodles.fill(ci, PackedVector2Array([
				c + Vector2(-1.0, -0.05) * r, c + Vector2(0, -0.95) * r, c + Vector2(1.0, -0.05) * r,
				c + Vector2(0.72, -0.05) * r, c + Vector2(0.72, 0.85) * r,
				c + Vector2(-0.72, 0.85) * r, c + Vector2(-0.72, -0.05) * r]), Color.WHITE, w)
			Doodles.fill(ci, Doodles.rect(c + Vector2(0, 0.42) * r, 0.22 * r, 0.43 * r), UI.YELLOW, w)
		"replay":
			ci.draw_arc(c, r * 0.8, 0.3 * PI, 1.9 * PI, 32, UI.INK, w * 3.2, true)
			ci.draw_arc(c, r * 0.8, 0.3 * PI, 1.9 * PI, 32, Color.WHITE, w * 1.6, true)
			var tip := c + Vector2.from_angle(1.9 * PI) * r * 0.8
			Doodles.fill(ci, PackedVector2Array([
				tip + Vector2(-0.45, -0.1) * r, tip + Vector2(0.45, -0.1) * r, tip + Vector2(0.0, 0.45) * r]),
				Color.WHITE, w)
		"grid":
			for o in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
				Doodles.fill(ci, Doodles.rect(c + o * r * 0.45, r * 0.36, r * 0.36), Color.WHITE, w)
		"next":
			Doodles.fill(ci, PackedVector2Array([
				c + Vector2(-0.55, -0.8) * r, c + Vector2(0.85, 0) * r, c + Vector2(-0.55, 0.8) * r]),
				Color.WHITE, w)
		"music", "music_off":
			# Corchea; tachada si la música está apagada.
			Doodles.draw_line_stroke(ci, c + Vector2(0.25, 0.55) * r, c + Vector2(0.25, -0.85) * r, Color.WHITE, w * 1.3)
			Doodles.draw_line_stroke(ci, c + Vector2(0.25, -0.85) * r, c + Vector2(0.8, -0.45) * r, Color.WHITE, w * 1.3)
			Doodles.fill(ci, Doodles.ellipse(c + Vector2(-0.1, 0.6) * r, 0.38 * r, 0.28 * r, -0.4), Color.WHITE, w)
			if id == "music_off":
				ci.draw_line(c + Vector2(-0.9, -0.9) * r, c + Vector2(0.9, 0.9) * r, UI.INK, w * 3.0, true)
				ci.draw_line(c + Vector2(-0.9, -0.9) * r, c + Vector2(0.9, 0.9) * r, UI.PINK, w * 1.6, true)
		"sound", "sound_off":
			# Parlante con ondas; tachado si los sonidos están apagados.
			Doodles.fill(ci, PackedVector2Array([
				c + Vector2(-0.9, -0.3) * r, c + Vector2(-0.5, -0.3) * r, c + Vector2(-0.02, -0.75) * r,
				c + Vector2(-0.02, 0.75) * r, c + Vector2(-0.5, 0.3) * r, c + Vector2(-0.9, 0.3) * r]), Color.WHITE, w)
			if id == "sound":
				for k in 2:
					var rr := (0.4 + 0.32 * k) * r
					ci.draw_arc(c + Vector2(0.1, 0) * r, rr, -0.85, 0.85, 16, UI.INK, w * 2.6, true)
					ci.draw_arc(c + Vector2(0.1, 0) * r, rr, -0.85, 0.85, 16, Color.WHITE, w * 1.3, true)
			else:
				ci.draw_line(c + Vector2(-0.9, -0.9) * r, c + Vector2(0.9, 0.9) * r, UI.INK, w * 3.0, true)
				ci.draw_line(c + Vector2(-0.9, -0.9) * r, c + Vector2(0.9, 0.9) * r, UI.PINK, w * 1.6, true)
		"labial":  # herramientas del Maquillaje
			Doodles.fill(ci, Doodles.rect(c + Vector2(0, 0.55) * r, 0.42 * r, 0.42 * r), UI.YELLOW, w)
			Doodles.fill(ci, Doodles.rect(c + Vector2(0, 0.02) * r, 0.3 * r, 0.14 * r), Color.WHITE, w)
			Doodles.fill(ci, PackedVector2Array([c + Vector2(-0.26, -0.1) * r, c + Vector2(0.26, -0.1) * r,
				c + Vector2(0.26, -0.62) * r, c + Vector2(-0.26, -0.95) * r]), tint, w)
		"sombra":  # paleta de sombras: cuatro colores en un estuche
			Doodles.fill(ci, Doodles.rounded_rect(Rect2(c - Vector2(0.95, 0.8) * r, Vector2(1.9, 1.6) * r), r * 0.32),
				Color.WHITE, w)
			var pans := [tint, tint.lightened(0.4), Color.from_hsv(fposmod(tint.h + 0.12, 1.0), tint.s, tint.v),
				tint.darkened(0.3)]
			for i in 4:
				var q := c + Vector2(-0.44 + 0.88 * (i % 2), -0.38 + 0.76 * floorf(i / 2.0)) * r
				Doodles.circle(ci, q, r * 0.32, pans[i], w * 0.8)
				Doodles.shine(ci, q + Vector2(-0.12, -0.12) * r, r * 0.35)
		"delineador":
			_rotated_rect(ci, c + Vector2(0.15, 0.1) * r, Vector2(0.24, 0.85) * r, -0.6, Color.WHITE, w)
			Doodles.fill(ci, _rotated(PackedVector2Array([c + Vector2(-0.24, -0.75) * r, c + Vector2(0.24, -0.75) * r,
				c + Vector2(0.0, -1.15) * r]), c + Vector2(0.15, 0.1) * r, -0.6), tint, w)
			_rotated_rect(ci, c + Vector2(0.15, 0.1) * r, Vector2(0.24, 0.2) * r, -0.6, tint, w, Vector2(0, 0.55) * r)
		"mascara":
			_rotated_rect(ci, c + Vector2(0.3, 0.35) * r, Vector2(0.26, 0.6) * r, -0.6, tint, w)
			Doodles.draw_line_stroke(ci, c + Vector2(0.05, 0.0) * r, c + Vector2(-0.55, -0.6) * r, Color("c9c9d6"), w)
			for i in 6:  # cepillito
				var q := c + Vector2(-0.18 - 0.08 * i, -0.24 - 0.08 * i) * r
				ci.draw_line(q + Vector2(-0.16, 0.16) * r, q + Vector2(0.16, -0.16) * r, UI.INK, w * 1.1, true)
		"rubor":  # estuche redondo de rubor y una brocha
			Doodles.circle(ci, c + Vector2(0.22, 0.25) * r, r * 0.7, Color.WHITE, w)
			Doodles.circle(ci, c + Vector2(0.22, 0.25) * r, r * 0.5, tint, w * 0.8)
			Doodles.shine(ci, c + Vector2(0.02, 0.05) * r, r * 0.6)
			Doodles.draw_line_stroke(ci, c + Vector2(-0.2, -0.2) * r, c + Vector2(-0.85, -0.85) * r, UI.YELLOW, w * 1.6)
			for q in [Vector2(-0.12, -0.42), Vector2(-0.42, -0.12), Vector2(-0.2, -0.2)]:
				Doodles.circle(ci, c + q * r, r * 0.26, tint.lightened(0.35), w * 0.7)
		"brillitos":
			Doodles.star(ci, c + Vector2(-0.12, 0.08) * r, r * 0.8, tint)
			Doodles.star(ci, c + Vector2(0.7, -0.68) * r, r * 0.3, Color.WHITE)
		"stickers":
			Doodles.fill(ci, Doodles.rounded_rect(Rect2(c - Vector2(0.9, 0.9) * r, Vector2(1.8, 1.8) * r), r * 0.35),
				Color.WHITE, w)
			Doodles.fill(ci, Doodles.heart(c + Vector2(0, 0.02) * r, r * 0.62), Color("ff5c8a"), w * 0.8)
			Doodles.fill(ci, PackedVector2Array([c + Vector2(0.9, 0.35) * r, c + Vector2(0.35, 0.9) * r,
				c + Vector2(0.5, 0.5) * r]), Color("ffd9ec"), w * 0.8)  # puntita despegada
		"pelo":  # mechón rubio con una mecha de color y la tiza
			var lock := PackedVector2Array()
			for i in 9:
				var k := i / 8.0
				lock.append(c + Vector2(-0.62 + 0.22 * sin(k * TAU * 1.1), -0.95 + 1.85 * k) * r)
			for i in range(8, -1, -1):
				var k := i / 8.0
				lock.append(c + Vector2(0.22 + 0.22 * sin(k * TAU * 1.1 + 0.4), -0.95 + 1.85 * k) * r)
			Doodles.fill(ci, lock, Color("facba7"), w)
			var streak := PackedVector2Array()
			for i in 9:
				var k := i / 8.0
				streak.append(c + Vector2(-0.3 + 0.22 * sin(k * TAU * 1.1 + 0.2), -0.85 + 1.7 * k) * r)
			ci.draw_polyline(streak, tint, w * 2.2, true)
			_rotated_rect(ci, c + Vector2(0.6, 0.45) * r, Vector2(0.17, 0.42) * r, 0.5, tint, w)
		"accesorios":
			AccessoryArt.draw(ci, "corona", Rect2(c - Vector2(1.0, 0.75) * r, Vector2(2.0, 1.5) * r))
		"maquillaje":  # solapa del Maquillaje: el labial y un destello
			draw_icon(ci, "labial", c + Vector2(-0.14, 0.08) * r, r * 0.95, tint)
			Doodles.star(ci, c + Vector2(0.66, -0.66) * r, r * 0.36, Color.WHITE)
			Doodles.star(ci, c + Vector2(0.9, 0.05) * r, r * 0.18, UI.YELLOW)
		"ropa":  # solapa de la Ropa: un vestidito en su percha
			var hook := c + Vector2(0.04, -0.86) * r
			ci.draw_arc(hook, 0.2 * r, PI * 0.85, PI * 2.5, 16, UI.INK, w * 2.6, true)
			ci.draw_arc(hook, 0.2 * r, PI * 0.85, PI * 2.5, 16, Color.WHITE, w * 1.3, true)
			var bar := PackedVector2Array([c + Vector2(-0.95, -0.12) * r, c + Vector2(0.0, -0.66) * r,
				c + Vector2(0.95, -0.12) * r])
			ci.draw_polyline(bar, UI.INK, w * 2.6, true)
			ci.draw_polyline(bar, Color.WHITE, w * 1.3, true)
			Doodles.fill(ci, PackedVector2Array([c + Vector2(-0.34, -0.14) * r, c + Vector2(-0.16, -0.14) * r,
				c + Vector2(0.0, 0.04) * r, c + Vector2(0.16, -0.14) * r, c + Vector2(0.34, -0.14) * r,
				c + Vector2(0.4, 0.26) * r, c + Vector2(0.88, 0.96) * r, c + Vector2(-0.88, 0.96) * r,
				c + Vector2(-0.4, 0.26) * r]), tint, w)
			ci.draw_line(c + Vector2(-0.4, 0.26) * r, c + Vector2(0.4, 0.26) * r, Color.WHITE, w * 1.4, true)
			Doodles.shine(ci, c + Vector2(-0.45, 0.55) * r, r * 1.2)
		"vestido":  # grupo Ropa: un vestido solo (sin la percha de la solapa)
			for side in [-1.0, 1.0]:
				ci.draw_line(c + Vector2(side * 0.3, -0.95) * r, c + Vector2(side * 0.22, -0.4) * r, UI.INK, w * 2.6, true)
				ci.draw_line(c + Vector2(side * 0.3, -0.95) * r, c + Vector2(side * 0.22, -0.4) * r, Color.WHITE, w * 1.2, true)
			Doodles.fill(ci, PackedVector2Array([c + Vector2(-0.4, -0.5) * r, c + Vector2(-0.14, -0.5) * r,
				c + Vector2(0.0, -0.3) * r, c + Vector2(0.14, -0.5) * r, c + Vector2(0.4, -0.5) * r,
				c + Vector2(0.32, 0.12) * r, c + Vector2(0.92, 0.98) * r, c + Vector2(-0.92, 0.98) * r,
				c + Vector2(-0.32, 0.12) * r]), tint, w)
			ci.draw_line(c + Vector2(-0.32, 0.12) * r, c + Vector2(0.32, 0.12) * r, Color.WHITE, w * 1.5, true)
			Doodles.shine(ci, c + Vector2(-0.5, 0.52) * r, r * 1.3)
		"g_ojos":  # grupo Ojos: un ojo con el párpado del color de la sombra y pestañas
			var lens := PackedVector2Array()
			for i in 13:
				var t := i / 12.0
				lens.append(c + Vector2(lerpf(-0.98, 0.98, t), -0.62 * pow(sin(PI * t), 0.85)) * r)
			for i in range(11, 0, -1):
				var t := i / 12.0
				lens.append(c + Vector2(lerpf(-0.98, 0.98, t), 0.5 * pow(sin(PI * t), 0.85)) * r)
			Doodles.fill(ci, lens, Color.WHITE, w)
			Doodles.circle(ci, c + Vector2(0.04, -0.02) * r, 0.44 * r, Color("4fb3ff"), w * 0.8)
			ci.draw_circle(c + Vector2(0.04, -0.02) * r, 0.22 * r, UI.INK, true, -1.0, true)
			ci.draw_circle(c + Vector2(-0.1, -0.16) * r, 0.1 * r, Color.WHITE, true, -1.0, true)
			var lid := PackedVector2Array()
			for i in 13:
				var t := i / 12.0
				lid.append(c + Vector2(lerpf(-0.98, 0.98, t), -0.62 * pow(sin(PI * t), 0.85) - 0.16) * r)
			ci.draw_polyline(lid, tint, w * 3.2, true)
			for k in 3:  # pestañas
				var t := 0.1 + 0.1 * k
				var p := c + Vector2(lerpf(-0.98, 0.98, t), -0.62 * pow(sin(PI * t), 0.85)) * r
				ci.draw_line(p, p + Vector2(-0.22, -0.3) * r, UI.INK, w * 1.4, true)
		"g_adornos":  # grupo Adornos: una varita con una estrella
			_rotated_rect(ci, c + Vector2(-0.28, 0.42) * r, Vector2(0.13, 0.72) * r, 0.75, Color.WHITE, w)
			Doodles.star(ci, c + Vector2(0.36, -0.36) * r, r * 0.66, UI.YELLOW)
			Doodles.star(ci, c + Vector2(0.88, 0.22) * r, r * 0.24, Color.WHITE)
			Doodles.star(ci, c + Vector2(-0.12, -0.82) * r, r * 0.2, Color.WHITE)
		"borrar", "goma":
			var pts := Doodles.rounded_rect(Rect2(c - Vector2(0.8, 0.42) * r, Vector2(1.6, 0.84) * r), r * 0.2)
			Doodles.fill(ci, _rotated(pts, c, -0.5), Color("ffb3d1"), w)
			ci.draw_line(c + Vector2(0.05, -0.55) * r, c + Vector2(0.45, 0.2) * r, UI.INK, w, true)
		"lista":
			Doodles.fill(ci, Doodles.heart(c + Vector2(0, 0.05) * r, r * 0.95), Color("ff5c8a"), w)
			Doodles.shine(ci, c + Vector2(-0.4, -0.3) * r, r)
		"girar_izq", "girar_der":  # carita y una flecha curva por debajo, hacia donde gira
			var dir := 1.0 if id == "girar_der" else -1.0
			Doodles.circle(ci, c + Vector2(0, -0.3) * r, r * 0.4, Color.WHITE, w)
			var a0 := PI * (0.5 + dir * 0.42)
			var a1 := PI * (0.5 - dir * 0.36)
			var ac := c + Vector2(0, -0.05) * r
			ci.draw_arc(ac, r * 0.82, a0, a1, 24, UI.INK, w * 3.4, true)
			ci.draw_arc(ac, r * 0.82, a0, a1, 24, Color.WHITE, w * 1.8, true)
			var tip := ac + Vector2.from_angle(a1) * r * 0.82
			var fwd := Vector2.from_angle(a1 + dir * PI / 2.0 * -1.0)
			var side := fwd.orthogonal()
			Doodles.fill(ci, PackedVector2Array([tip + fwd * r * 0.42, tip + side * r * 0.3 - fwd * r * 0.05,
				tip - side * r * 0.3 - fwd * r * 0.05]), Color.WHITE, w)
		"acercar", "alejar":  # lupa con más o menos
			var g := c + Vector2(-0.14, -0.14) * r
			Doodles.draw_line_stroke(ci, g + Vector2(0.4, 0.4) * r, c + Vector2(0.82, 0.82) * r, Color.WHITE, w * 2.4)
			Doodles.circle(ci, g, r * 0.62, Color.WHITE, w)
			ci.draw_line(g - Vector2(0.32, 0) * r, g + Vector2(0.32, 0) * r, UI.INK, w * 1.8, true)
			if id == "acercar":
				ci.draw_line(g - Vector2(0, 0.32) * r, g + Vector2(0, 0.32) * r, UI.INK, w * 1.8, true)


static func _rotated(pts: PackedVector2Array, pivot: Vector2, angle: float) -> PackedVector2Array:
	var out := PackedVector2Array()
	for q in pts:
		out.append(pivot + (q - pivot).rotated(angle))
	return out


## Rectángulo (medio ancho y medio alto en `half`) girado alrededor de `pivot`.
static func _rotated_rect(ci: CanvasItem, pivot: Vector2, half: Vector2, angle: float, color: Color, w: float,
		offset := Vector2.ZERO) -> void:
	var pts := Doodles.rect(pivot + offset, half.x, half.y)
	Doodles.fill(ci, _rotated(pts, pivot, angle), color, w)
