extends Control
## Pantalla de inicio: el logo con brillitos y una barrita de carga mientras se
## precarga el menú. Arranca idéntica a la imagen de arranque de Godot
## (assets/brand/boot_splash.png, ver tools/build_assets.py) para que no se note el
## cambio: todo se ubica en el lienzo de diseño de 1080×1920 escalado en modo
## "cubrir", igual que esa imagen.

const DESIGN := Vector2(1080, 1920)
const LOGO_CENTER := Vector2(540, 820)  ## igual que SPLASH_LOGO en build_assets.py
const LOGO_WIDTH := 720.0
const BAR := Rect2(190, 1430, 700, 96)
const MIN_TIME := 2.6  ## segundos mínimos, para que se luzca la animación

const SHINE := """
shader_type canvas_item;
uniform float pos = -1.0;
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float band = smoothstep(0.09, 0.0, abs(UV.x + UV.y * 0.45 - pos));
	COLOR = vec4(mix(c.rgb, vec3(1.0), band * 0.65), c.a);
}
"""

var _bg: Texture2D = load("res://assets/brand/splash_bg.jpg")
var _canvas := Control.new()
var _logo := TextureRect.new()
var _sparkles := Sparkles.new()
var _bar := LoadBar.new()
var _paths: Array[String] = []
var _t := 0.0
var _shown := 0.0
var _pop := 1.0
var _done := false


func _ready() -> void:
	_canvas.size = DESIGN
	_canvas.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_canvas)

	var tex: Texture2D = load("res://assets/brand/tiny_logo.png")
	_logo.texture = tex
	_logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_logo.size = Vector2(LOGO_WIDTH, LOGO_WIDTH * tex.get_height() / tex.get_width())
	_logo.position = LOGO_CENTER - _logo.size / 2.0
	_logo.pivot_offset = _logo.size / 2.0
	var mat := ShaderMaterial.new()
	mat.shader = Shader.new()
	mat.shader.code = SHINE
	_logo.material = mat
	_canvas.add_child(_logo)
	_canvas.add_child(_sparkles)

	_bar.position = BAR.position
	_bar.size = BAR.size
	_bar.pivot_offset = BAR.size / 2.0
	_bar.scale = Vector2.ZERO
	_canvas.add_child(_bar)
	_bar.create_tween().tween_property(_bar, "scale", Vector2.ONE, 0.45) \
		.set_delay(0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

	# Lo que usa el menú (el home, con sus capas) se carga en segundo plano mientras corre la barrita.
	# (Con --scene de prueba esta pantalla se reemplaza en el primer cuadro: no se pide nada. Lo pedido quedaba sin
	# retirar y, cargándose en otro hilo a la vez que la pantalla de la prueba, a veces dejaba scripts y texturas sin
	# liberar al cerrar: "resources still in use at exit".)
	if not Game.args.has("scene"):
		_paths.append(Game.SCENES["menu"])
		for p in UI.list_images("res://assets/home"):  # las cartas del memotest (cientos) se cargan al jugar
			_paths.append(p)
	for p in _paths:
		ResourceLoader.load_threaded_request(p)

	resized.connect(_layout)
	_layout()


func _layout() -> void:
	var s := maxf(size.x / DESIGN.x, size.y / DESIGN.y)
	_canvas.scale = Vector2(s, s)
	_canvas.position = (size - DESIGN * s) / 2.0
	queue_redraw()


func _draw() -> void:
	# El fondo, cubriendo la pantalla como la imagen de arranque.
	var s := maxf(size.x / DESIGN.x, size.y / DESIGN.y)
	draw_texture_rect(_bg, Rect2((size - DESIGN * s) / 2.0, DESIGN * s), false)


func _process(delta: float) -> void:
	_t += delta
	_logo.scale = Vector2.ONE * _pop * (1.0 + 0.022 * sin(_t * 2.6))
	_logo.material.set_shader_parameter("pos", fmod(_t * 0.9, 2.8) - 0.9)
	_sparkles.t = _t
	_sparkles.queue_redraw()
	var target := minf(_progress(), _t / MIN_TIME)
	_shown = move_toward(_shown, target, delta * 1.2)
	_bar.value = _shown
	if _shown >= 1.0 and not _done:
		_finish()


## Promedio de lo que ya se cargó (lo que falla no frena el arranque).
func _progress() -> float:
	var total := 0.0
	var p := []
	for path in _paths:
		match ResourceLoader.load_threaded_get_status(path, p):
			ResourceLoader.THREAD_LOAD_IN_PROGRESS:
				total += p[0]
			_:
				total += 1.0
	return total / maxf(1.0, _paths.size())


func _finish() -> void:
	_done = true
	for path in _paths:
		if ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_LOADED:
			Game.preloaded.append(ResourceLoader.load_threaded_get(path))
	Sfx.play("match")
	Fx.burst(_canvas, LOGO_CENTER)
	var tw := create_tween()
	tw.tween_property(self, "_pop", 1.12, 0.12).set_ease(Tween.EASE_OUT)
	tw.tween_property(self, "_pop", 1.0, 0.4).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
	await get_tree().create_timer(0.75).timeout
	Game.fade_to("menu")


## Destellos de 4 puntas alrededor del logo: aparecen de a uno y titilan.
class Sparkles extends Control:
	const SPOTS := [
		[Vector2(200, 575), 70, UI.YELLOW], [Vector2(885, 540), 54, Color.WHITE],
		[Vector2(130, 905), 50, UI.LILAC], [Vector2(955, 985), 72, UI.TURQ],
		[Vector2(320, 1185), 56, Color.WHITE], [Vector2(800, 1200), 50, UI.YELLOW],
		[Vector2(560, 455), 44, Color.WHITE], [Vector2(110, 690), 38, UI.TURQ],
		[Vector2(990, 750), 42, UI.PINK], [Vector2(470, 1260), 36, UI.TURQ],
		[Vector2(990, 1320), 52, Color.WHITE], [Vector2(90, 1330), 46, UI.YELLOW],
	]
	var t := 0.0

	func _init() -> void:
		size = DESIGN
		mouse_filter = MOUSE_FILTER_IGNORE

	func _draw() -> void:
		for i in SPOTS.size():
			var spot: Array = SPOTS[i]
			var appear := clampf((t - 0.15 - i * 0.09) / 0.35, 0.0, 1.0)
			if appear <= 0.0:
				continue
			var grow := ease(appear, -2.5) * (1.0 + 0.35 * sin(appear * PI))  # aparece con rebote
			var k: float = (0.6 + 0.4 * sin(t * 3.1 + i * 1.7)) * grow
			draw_star(self, spot[0], spot[1] * k, spot[2], t * 0.6 + i)

	static func draw_star(ci: CanvasItem, c: Vector2, r: float, color: Color, rot := 0.0) -> void:
		if r < 2.0:
			return  # muy chiquito: el polígono no se puede triangular
		var pts := PackedVector2Array()
		for i in 8:
			var rr := r if i % 2 == 0 else r * 0.24
			pts.append(c + Vector2.from_angle(TAU * i / 8.0 - PI / 2.0 + rot * 0.3) * rr)
		ci.draw_circle(c, r * 0.55, Color(color, 0.25), true, -1.0, true)
		ci.draw_colored_polygon(pts, color)


## Barrita de carga: caramelo rosa con rayitas que corren y un corazón en la punta
## que va dejando brillitos.
class LoadBar extends Control:
	var value := 0.0
	var _t := 0.0
	var _trail := []

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func _process(delta: float) -> void:
		_t += delta
		for s in _trail:
			s.life -= delta
			s.p += s.v * delta
		_trail = _trail.filter(func(s: Dictionary) -> bool: return s.life > 0.0)
		if value > 0.02 and value < 1.0 and randf() < delta * 14.0:
			_trail.append({"p": _knob(), "v": Vector2(randf_range(-90, -30), randf_range(-70, 70)),
				"life": 0.7, "c": [Color.WHITE, UI.YELLOW, UI.TURQ].pick_random()})
		queue_redraw()

	func _knob() -> Vector2:
		var inner := Rect2(Vector2.ZERO, size).grow(-12)
		return Vector2(inner.position.x + inner.size.x * value, size.y / 2.0)

	func _draw() -> void:
		var track := StyleBoxFlat.new()
		track.bg_color = Color(1, 1, 1, 0.9)
		track.set_corner_radius_all(int(size.y / 2.0))
		track.border_color = Color(UI.VIOLET, 0.45)
		track.set_border_width_all(5)
		track.shadow_color = Color(UI.INK, 0.15)
		track.shadow_size = 12
		track.shadow_offset = Vector2(0, 6)
		draw_style_box(track, Rect2(Vector2.ZERO, size))

		var inner := Rect2(Vector2.ZERO, size).grow(-12)
		var w := inner.size.x * value
		if w > 2.0:
			var fill := Doodles.rounded_rect(Rect2(inner.position, Vector2(maxf(w, inner.size.y), inner.size.y)),
				inner.size.y / 2.0)
			draw_colored_polygon(fill, UI.PINK)
			# Rayitas de caramelo que corren hacia la derecha.
			var step := 46.0
			var shift := fmod(_t * 70.0, step)
			var x := inner.position.x - step * 2.0 + shift
			while x < inner.position.x + w:
				var stripe := PackedVector2Array([
					Vector2(x, inner.end.y), Vector2(x + 20, inner.end.y),
					Vector2(x + 20 + inner.size.y * 0.6, inner.position.y), Vector2(x + inner.size.y * 0.6, inner.position.y)])
				for part in Geometry2D.intersect_polygons(stripe, fill):
					if not Geometry2D.triangulate_polygon(part).is_empty():  # en la punta quedan astillas
						draw_colored_polygon(part, Color(1, 1, 1, 0.28))
				x += step
			# Brillo de arriba.
			var gloss := Rect2(inner.position + Vector2(inner.size.y * 0.35, 8), Vector2(maxf(0.0, w - inner.size.y * 0.7), 9))
			if gloss.size.x > 0.0:
				draw_rect(gloss, Color(1, 1, 1, 0.45))

		for s in _trail:
			Sparkles.draw_star(self, s.p, 24.0 * s.life / 0.7, Color(s.c, s.life / 0.7))

		var c := _knob() + Vector2(0, -2.0 + 4.0 * sin(_t * 9.0))
		var r := 52.0 * (1.0 + 0.08 * sin(_t * 9.0))
		Doodles.fill(self, Doodles.heart(c, r), Color("ff5c8a"), 5.0)
		Doodles.shine(self, c + Vector2(-0.42, -0.32) * r, r)
