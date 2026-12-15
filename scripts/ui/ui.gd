class_name UI
## Estilos compartidos con la identidad de Tiny: lila/violeta, rosa chicle y turquesa, con el estilo de los botones
## del home de Diseño. Las piezas las dibuja tools/ui_kit.py en assets/ui/ (no son recortes del diseño): fichas "de
## gelatina" como las miniaturas del home (ficha_<color>.png, se estiran como 9 partes: ver ficha()), botones
## redondos con el ícono blanco (redondo_<color>.png e icono_<id>.png, ver IconButton) y dibujitos de caramelo
## (estrella, corazón, monedita: pieza()). Los textos van con borde.

const INK := Color("4a2a6e")
const PINK := Color("f26fb5")
const TURQ := Color("3fc4ba")
const VIOLET := Color("9566d6")
const LILAC := Color("b995f0")
const YELLOW := Color("ffc94a")
const GREEN := Color("5fcf7f")
const CORAL := Color("ff8a78")  ## (02/12/2026: el séptimo color, para el grupo de las mejillas del Maquillaje)

## Frase de voz (assets/audio/voz) que dice cada nivel al tocarlo.
const LEVEL_VOICES := {"Fácil": "facil", "Medio": "medio", "Difícil": "dificil", "Experta": "experta"}
const CHEERS := ["bien_1", "bien_2", "bien_3", "bien_4"]
## Color de la marca -> nombre de las bases brillosas de assets/home (tools/home_layers.py, styles()).
const GLOSS := {"rosa": PINK, "turquesa": TURQ, "violeta": VIOLET, "lila": LILAC, "amarillo": YELLOW, "verde": GREEN, "coral": CORAL}
const TEXT := Color("8a62c9")  ## violeta de los textos del home (con borde blanco)
const KIT := "res://assets/ui/"
## Las fichas (tools/ui_kit.py, FICHA y FICHITA): px de aire alrededor (ahí va la sombra) y de esquina que no se estira.
const FICHA_AIRE := 34
const FICHA_ESQUINA := 98
const FICHITA_AIRE := 20
const FICHITA_ESQUINA := 52
static var _piezas := {}


static func make_theme() -> Theme:
	var t := Theme.new()
	t.default_font_size = 56
	return t


static func box(color: Color, radius: float, bottom := 14) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = color
	sb.set_corner_radius_all(int(radius))
	sb.border_color = color.darkened(0.22)
	sb.border_width_bottom = bottom
	sb.shadow_color = Color(INK, 0.18)
	sb.shadow_size = 10
	sb.shadow_offset = Vector2(0, 6)
	sb.set_content_margin_all(24)
	sb.content_margin_top = 24 + 14 - bottom  # al apretar, el contenido "se hunde"
	return sb


## Nombre de la base brillosa más parecida a un color (rosa, turquesa, violeta, lila, amarillo, verde).
static func gloss_name(color: Color) -> String:
	var best := "violeta"
	var best_d := INF
	for name in GLOSS:
		var c: Color = GLOSS[name]
		var d := absf(c.h - color.h)
		d = minf(d, 1.0 - d) + absf(c.s - color.s) * 0.3 + absf(c.v - color.v) * 0.3
		if d < best_d:
			best_d = d
			best = name
	return best


## Una pieza de assets/ui (estrella, corazon, moneda, icono_home, nivel_puzzle_2...); null si no está.
static func pieza(nombre: String) -> Texture2D:
	if not _piezas.has(nombre):
		var ruta := KIT + nombre + ".png"
		_piezas[nombre] = load(ruta) if ResourceLoader.exists(ruta) else null
	return _piezas[nombre]


## Ficha de gelatina como las miniaturas del home, de un color de la marca o "blanco" (los carteles): se estira sin
## deformar las esquinas y su sombra sale por fuera del control. `chica`: con las esquinas más cerradas, para
## botones de menos de 200 px.
static func ficha(color: Variant, modulate := Color.WHITE, chica := false) -> StyleBoxTexture:
	var nombre: String = color if color is String else gloss_name(color)
	var sb := StyleBoxTexture.new()
	sb.texture = pieza(("fichita_" if chica else "ficha_") + nombre)
	var aire := FICHITA_AIRE if chica else FICHA_AIRE
	var esquina := FICHITA_ESQUINA if chica else FICHA_ESQUINA
	for side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
		sb.set_texture_margin(side, aire + esquina)
		sb.set_expand_margin(side, aire)
		sb.set_content_margin(side, 26 if chica else 40)
	sb.modulate_color = modulate
	return sb


## El tono más hondo de un color: para el borde de las letras blancas sobre una ficha de ese color.
static func tono(color: Color) -> Color:
	return Color.from_hsv(color.h, minf(color.s * 1.1 + 0.18, 1.0), color.v * 0.74)


## Aplica el estilo de botón grande (una ficha como las miniaturas del home) con sonido y rebote al tocar.
static func style_button(b: Button, color: Color, _radius := 48.0, font_size := 60, chica := false) -> void:
	b.add_theme_stylebox_override("normal", ficha(color, Color.WHITE, chica))
	b.add_theme_stylebox_override("hover", ficha(color, Color(1.04, 1.04, 1.04), chica))
	b.add_theme_stylebox_override("pressed", ficha(color, Color(0.9, 0.9, 0.93), chica))
	b.add_theme_stylebox_override("hover_pressed", ficha(color, Color(0.9, 0.9, 0.93), chica))
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	b.add_theme_font_size_override("font_size", font_size)
	for k in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color", "font_focus_color"]:
		b.add_theme_color_override(k, Color.WHITE)
	b.add_theme_color_override("font_outline_color", tono(color))
	b.add_theme_constant_override("outline_size", 14)
	b.focus_mode = Control.FOCUS_NONE
	b.resized.connect(func() -> void: b.pivot_offset = b.size / 2.0)
	b.button_down.connect(func() -> void:
		Sfx.play("tap")
		b.create_tween().tween_property(b, "scale", Vector2(0.94, 0.94), 0.06))
	b.button_up.connect(func() -> void:
		b.create_tween().tween_property(b, "scale", Vector2.ONE, 0.25) \
			.set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT))


static func label(text: String, size := 56, color := Color.WHITE, outline := 16, outline_color := INK) -> Label:
	var l := Label.new()
	l.text = text
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_outline_color", outline_color)
	l.add_theme_constant_override("outline_size", outline)
	return l


## Ficha de un nivel, como las miniaturas del home: el dibujo arriba (cuántas cartas o piezas, o lo que le pase el
## juego en `dibujo`: una textura o un Control) y el nombre abajo. Al tocarla, la voz dice el nombre.
static func level_tile(text: String, color: Color, dibujo: Variant, lado := Vector2(424, 352)) -> Button:
	var b := Button.new()
	b.custom_minimum_size = lado
	style_button(b, color, 0.0, 58)
	b.pressed.connect(Sfx.say.bind(LEVEL_VOICES.get(text, "")))
	var arriba: Control
	if dibujo is Texture2D:
		var img := TextureRect.new()
		img.texture = dibujo
		img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		arriba = img
	else:
		arriba = dibujo
	arriba.mouse_filter = Control.MOUSE_FILTER_IGNORE
	arriba.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	arriba.offset_left = 34
	arriba.offset_right = -34
	arriba.offset_top = 38
	arriba.offset_bottom = -116
	b.add_child(arriba)
	var nombre := label(text, 56, Color.WHITE, 14, tono(color))
	nombre.mouse_filter = Control.MOUSE_FILTER_IGNORE
	nombre.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	nombre.offset_top = -108
	nombre.offset_bottom = -24
	b.add_child(nombre)
	return b


## La insignia de una ficha de nivel: un dibujito y un texto corto en una pastilla blanca, montada sobre el borde de
## arriba (el mejor tiempo de ese nivel, por ejemplo). Con `texto` vacío se esconde.
static func insignia(ficha_nivel: Button, dibujo: String, texto: String) -> void:
	var ins := ficha_nivel.get_node_or_null("Insignia") as Insignia
	if ins == null:
		ins = Insignia.new()
		ins.name = "Insignia"
		ficha_nivel.add_child(ins)
	ins.poner(dibujo, texto)


## Las fichas de los niveles de a dos por fila, como las miniaturas del home.
static func level_grid() -> GridContainer:
	var g := GridContainer.new()
	g.columns = 2
	g.add_theme_constant_override("h_separation", 30)
	g.add_theme_constant_override("v_separation", 30)
	return g


## El botón de volver al menú: redondo, arriba a la izquierda, en todos los juegos. Se agrega al final, así queda por
## encima de los carteles (al entrar a un juego, con el cartel de niveles abierto, también se puede volver).
static func volver(pantalla: Control) -> IconButton:
	var b := IconButton.make("volver", VIOLET)
	b.position = Vector2(40, 70)
	b.pressed.connect(Game.go.bind("menu"))
	pantalla.add_child(b)
	return b


## El lugar que ocupa el botón de volver en una barra de arriba (el botón va aparte: ver volver()).
static func hueco_volver() -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(150, 150)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c


## Dibuja una pieza de assets/ui centrada en `c`, de `lado` px (cuadrada).
static func draw_pieza(ci: CanvasItem, nombre: String, c: Vector2, lado: float, modulate := Color.WHITE) -> void:
	var tex := pieza(nombre)
	if tex != null:
		ci.draw_texture_rect(tex, Rect2(c - Vector2(lado, lado) / 2.0, Vector2(lado, lado)), false, modulate)


## Lista las imágenes de una carpeta de res:// (funciona también en el juego exportado).
static func list_images(dir: String) -> PackedStringArray:
	var out := PackedStringArray()
	for f in ResourceLoader.list_directory(dir):
		if f.get_extension() in ["png", "jpg"]:
			out.append(dir.path_join(f))
	return out


class Insignia extends Control:
	var _dibujo := ""
	var _texto := ""

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func poner(dibujo: String, texto: String) -> void:
		_dibujo = dibujo
		_texto = texto
		visible = texto != ""
		var padre := get_parent() as Control
		size = Vector2(226, 74)
		position = Vector2((padre.custom_minimum_size.x - size.x) / 2.0, -32)
		queue_redraw()

	func _draw() -> void:
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color("fffaff")
		sb.set_corner_radius_all(37)
		sb.border_color = Color.WHITE
		sb.set_border_width_all(4)
		sb.shadow_color = Color(UI.VIOLET, 0.3)
		sb.shadow_size = 8
		sb.shadow_offset = Vector2(0, 4)
		draw_style_box(sb, Rect2(Vector2.ZERO, size))
		UI.draw_pieza(self, _dibujo, Vector2(42, size.y / 2.0), 62.0)
		var font := get_theme_default_font()
		draw_string(font, Vector2(78, size.y / 2.0 + 16.0), _texto, HORIZONTAL_ALIGNMENT_CENTER, size.x - 96.0, 46, UI.TEXT)

