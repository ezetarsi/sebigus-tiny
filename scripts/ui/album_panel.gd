class_name AlbumPanel
extends Overlay
## El álbum de figuritas de Tiny (ver Recompensas): se abre desde el sobre (o el libro) que flota al lado de Tiny en
## el inicio. Arriba, la racha (los días seguidos: un sol por día de la semana en curso y, al lado, a cuántos días
## llega el próximo sobre dorado) y cuántas figuritas se tienen. En el medio, el sobre para abrir (con cuántos hay)
## y la carrera del día, que da otro. Abajo, el álbum: una página por tema, con flechas para pasar; la figurita que
## falta se ve como su silueta. Abrir un sobre (`Abre`) muestra las figuritas que salieron, de a una, y después se va
## a la página de la primera, con las nuevas latiendo. Casi sin texto: el nombre de la página y números.
## Tocar afuera o el Atrás lo cierran. Pruebas: ver Recompensas (--album=abre,sobre,pagina3...).

signal ir_a_carrera

const AREA := Vector2(822, 968)  ## el lugar de las figuritas de una página
const SEP := 8.0
const MAX := 30                  ## cuántas figuritas entran como mucho en una página

var _pagina := 0
var _racha: Racha
var _total: Label
var _sobre: Sobre
var _carrera: Carrera
var _titulo: Label
var _cuenta: Label
var _hoja: Control
var _slots: Array[Slot] = []
var _nuevas: Array = []  ## las figuritas recién ganadas (laten hasta que se cambia de página)
var _abre: Abre
var _silueta: ShaderMaterial


func _init() -> void:
	super()
	_silueta = ShaderMaterial.new()
	_silueta.shader = load("res://scripts/ui/silueta.gdshader")
	box.add_theme_constant_override("separation", 16)
	# --- la racha y el total
	var arriba := HBoxContainer.new()
	arriba.add_theme_constant_override("separation", 18)
	_racha = Racha.new()
	_racha.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	arriba.add_child(_racha)
	var libro := _dibujo(UI.pieza("album"), 96.0)
	arriba.add_child(libro)
	_total = UI.label("0/0", 50, UI.TEXT, 12, Color.WHITE)
	arriba.add_child(_total)
	box.add_child(arriba)
	# --- el sobre y la carrera del día
	var medio := HBoxContainer.new()
	medio.alignment = BoxContainer.ALIGNMENT_CENTER
	medio.add_theme_constant_override("separation", 26)
	_sobre = Sobre.new()
	_sobre.pressed.connect(_abrir_sobre)
	medio.add_child(_sobre)
	_carrera = Carrera.new()
	_carrera.pressed.connect(func() -> void:
		close()
		ir_a_carrera.emit())
	medio.add_child(_carrera)
	box.add_child(medio)
	# --- la página
	var titulo := HBoxContainer.new()
	titulo.add_theme_constant_override("separation", 12)
	var antes := IconButton.make("volver", UI.LILAC, 104)
	antes.pressed.connect(_pasar.bind(-1))
	titulo.add_child(antes)
	_titulo = UI.label("", 48, UI.TEXT, 14, Color.WHITE)
	_titulo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_titulo.clip_text = true
	titulo.add_child(_titulo)
	_cuenta = UI.label("", 44, UI.PINK, 10, Color.WHITE)
	titulo.add_child(_cuenta)
	var sigue := IconButton.make("next", UI.LILAC, 104)
	sigue.pressed.connect(_pasar.bind(1))
	titulo.add_child(sigue)
	box.add_child(titulo)
	_hoja = Control.new()
	_hoja.custom_minimum_size = AREA
	_hoja.mouse_filter = MOUSE_FILTER_IGNORE
	box.add_child(_hoja)
	for i in MAX:
		var s := Slot.new()
		s.silueta = _silueta
		_hoja.add_child(s)
		_slots.append(s)
	_abre = Abre.new()
	_abre.cerrada.connect(_sobre_visto)
	add_child(_abre)
	gui_input.connect(func(e: InputEvent) -> void:  # tocar afuera: se cierra
		if (e is InputEventScreenTouch or e is InputEventMouseButton) and e.pressed:
			close())


func _dibujo(tex: Texture2D, lado: float) -> TextureRect:
	var t := TextureRect.new()
	t.texture = tex
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.custom_minimum_size = Vector2(lado, lado)
	t.mouse_filter = MOUSE_FILTER_IGNORE
	return t


func open() -> void:
	_nuevas = []
	var pedida := Recompensas._n("pagina")
	if pedida >= 0:
		_pagina = clampi(pedida, 0, maxi(Recompensas.paginas().size() - 1, 0))
	_refrescar()
	super()
	# Con un sobre esperando, se abre solo (el que tocó el sobre del inicio viene a eso). En las pruebas, con "sobre".
	if not Recompensas.sobres().is_empty() and (not Game.args.has("album") or "sobre" in Recompensas._prueba()):
		get_tree().create_timer(0.55).timeout.connect(_abrir_sobre)


func _refrescar() -> void:
	_racha.poner(Recompensas.racha(), Recompensas.proximo_hito())
	_total.text = "%d/%d" % [Recompensas.cuantas(), Recompensas.todas().size()]
	_sobre.poner(Recompensas.sobres())
	_carrera.hecha = Recompensas.carrera_hecha()
	_mostrar_pagina()


func _pasar(cuanto: int) -> void:
	var n := Recompensas.paginas().size()
	if n == 0:
		return
	_pagina = posmod(_pagina + cuanto, n)
	_nuevas = []
	Sfx.play("pop")
	_mostrar_pagina()


## Acomoda las figuritas de la página en el lugar: en cuatro o cinco columnas, lo más grandes que entren.
func _mostrar_pagina() -> void:
	var ps := Recompensas.paginas()
	if ps.is_empty():
		return
	var p: Dictionary = ps[_pagina]
	var figus: Array = p.figus
	_titulo.text = String(p.nombre)
	var tengo := figus.filter(func(id: String) -> bool: return Recompensas.tengo(id)).size()
	_cuenta.text = "%d/%d" % [tengo, figus.size()]
	var n := mini(figus.size(), MAX)
	var mejor := {"lado": 0.0, "cols": 5}
	for cols in [4, 5]:
		var filas := ceili(float(n) / cols)
		var lado := minf((AREA.x - SEP * (cols - 1)) / cols, (AREA.y - SEP * (filas - 1)) / maxi(filas, 1))
		if lado > float(mejor.lado) + 0.5:
			mejor = {"lado": lado, "cols": cols}
	var lado: float = mejor.lado
	var cols: int = mejor.cols
	var filas := ceili(float(n) / cols)
	var origen := (AREA - Vector2(cols * lado + (cols - 1) * SEP, filas * lado + (filas - 1) * SEP)) / 2.0
	var numero := 1  # el número de la figurita en el álbum entero
	for i in _pagina:
		numero += (ps[i].figus as Array).size()
	var color := Color(UI.GLOSS.get(String(p.color), UI.LILAC))
	for i in MAX:
		var s := _slots[i]
		s.visible = i < n
		if i >= n:
			continue
		s.size = Vector2(lado, lado)
		s.position = origen + Vector2((i % cols) * (lado + SEP), (i / cols) * (lado + SEP))
		var id: String = figus[i]
		s.poner(id, Recompensas.tengo(id), numero + i, color, id in _nuevas)


func _abrir_sobre() -> void:
	if _abre.visible or not visible:
		return
	var sale := Recompensas.abrir_sobre()
	if sale.is_empty():
		return
	_abre.mostrar(String(sale.tipo), sale.figus)


## Se terminó de mirar el sobre: a la página de la primera figurita que salió, con las nuevas latiendo.
func _sobre_visto(figus: Array) -> void:
	_nuevas = figus
	if not figus.is_empty():
		_pagina = maxi(Recompensas.pagina_de(String(figus[0])), 0)
	_refrescar()


## La racha: el número de días seguidos, un sol por cada día de la semana en curso (siete) y, a la derecha, el sobre
## dorado con el día en que llega.
class Racha extends Control:
	var _dias := 0
	var _hito := 3

	func _init() -> void:
		custom_minimum_size = Vector2(520, 132)
		mouse_filter = MOUSE_FILTER_IGNORE

	func poner(dias: int, hito: int) -> void:
		_dias = dias
		_hito = hito
		queue_redraw()

	func _draw() -> void:
		var font := get_theme_default_font()
		var medio := size.y / 2.0
		draw_string_outline(font, Vector2(0, medio + 34.0), str(_dias), HORIZONTAL_ALIGNMENT_CENTER, 104.0, 92, 14, Color.WHITE)
		draw_string(font, Vector2(0, medio + 34.0), str(_dias), HORIZONTAL_ALIGNMENT_CENTER, 104.0, 92, UI.PINK)
		var llenos := 0 if _dias <= 0 else (_dias - 1) % 7 + 1
		var x := 116.0
		for i in 7:
			UI.draw_pieza(self, "sol" if i < llenos else "sol_vacio", Vector2(x + 24.0, medio), 54.0)
			x += 47.0
		# el próximo sobre dorado y a los cuántos días llega
		UI.draw_pieza(self, "sobre_dorado", Vector2(x + 44.0, medio - 4.0), 96.0)
		var c := Vector2(x + 78.0, medio + 34.0)
		draw_circle(c, 27.0, Color.WHITE)
		draw_circle(c, 23.0, UI.PINK)
		draw_string(font, Vector2(c.x - 27.0, c.y + 11.0), str(_hito), HORIZONTAL_ALIGNMENT_CENTER, 54.0, 30, Color.WHITE)


## El botón del sobre: el que toca abrir (común o dorado) y, si hay más de uno, cuántos. Sin sobres queda apagado,
## con un relojito (mañana hay otro).
class Sobre extends Button:
	var _lista: Array = []

	func _init() -> void:
		flat = true
		focus_mode = FOCUS_NONE
		custom_minimum_size = Vector2(300, 196)
		pivot_offset = custom_minimum_size / 2.0

	func poner(lista: Array) -> void:
		_lista = lista.duplicate()
		disabled = _lista.is_empty()
		queue_redraw()

	func _process(_delta: float) -> void:
		if not _lista.is_empty() and is_visible_in_tree():
			queue_redraw()  # (el sobre que espera se hamaca)

	func _draw() -> void:
		var abajo := get_draw_mode() in [DRAW_PRESSED, DRAW_HOVER_PRESSED]
		var hay := not _lista.is_empty()
		draw_style_box(UI.ficha("rosa" if hay else "blanco", Color(0.9, 0.9, 0.93) if abajo else Color.WHITE, true),
			Rect2(Vector2.ZERO, size))
		var c := size / 2.0
		var pieza := "sobre_dorado" if hay and String(_lista[0]) == "dorado" else "sobre"
		if hay:
			var t := Time.get_ticks_msec() / 1000.0
			draw_set_transform(c, sin(t * 4.0) * 0.09, Vector2.ONE * (1.0 + 0.04 * sin(t * 6.0)))
			UI.draw_pieza(self, pieza, Vector2.ZERO, 168.0)
			draw_set_transform(Vector2.ZERO)
			if _lista.size() > 1:
				var b := Vector2(size.x - 62.0, 54.0)
				draw_circle(b, 34.0, Color.WHITE)
				draw_circle(b, 29.0, UI.VIOLET)
				draw_string(get_theme_default_font(), Vector2(b.x - 34.0, b.y + 14.0), str(_lista.size()),
					HORIZONTAL_ALIGNMENT_CENTER, 68.0, 40, Color.WHITE)
		else:
			UI.draw_pieza(self, pieza, c, 150.0, Color(1, 1, 1, 0.32))
			UI.draw_pieza(self, "reloj", Vector2(size.x - 70.0, size.y - 64.0), 76.0)


## El botón de la carrera del día: la bandera con el sobre que da. Ya corrida hoy, lleva un tilde verde.
class Carrera extends Button:
	var hecha := false:
		set(v):
			hecha = v
			queue_redraw()

	func _init() -> void:
		flat = true
		focus_mode = FOCUS_NONE
		custom_minimum_size = Vector2(300, 196)
		pressed.connect(func() -> void: Sfx.play("tap"))

	func _draw() -> void:
		var abajo := get_draw_mode() in [DRAW_PRESSED, DRAW_HOVER_PRESSED]
		draw_style_box(UI.ficha("blanco" if hecha else "turquesa", Color(0.9, 0.9, 0.93) if abajo else Color.WHITE, true),
			Rect2(Vector2.ZERO, size))
		UI.draw_pieza(self, "bandera", Vector2(size.x / 2.0 - 34.0, size.y / 2.0 - 2.0), 150.0)
		var c := Vector2(size.x - 78.0, size.y - 70.0)
		if hecha:
			draw_circle(c, 38.0, Color.WHITE)
			draw_circle(c, 33.0, UI.GREEN)
			IconButton.draw_blanco(self, "ok", c, 44.0)
		else:
			UI.draw_pieza(self, "sobre", c, 92.0)


## Un lugar del álbum: la figurita pegada o, si falta, su silueta con su número.
class Slot extends Control:
	var silueta: ShaderMaterial
	var _img := TextureRect.new()
	var _num := Label.new()  ## el número de la que falta, encima de su silueta
	var _tengo := false
	var _numero := 0
	var _color := UI.LILAC
	var _late: Tween

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		_img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		_img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		_img.mouse_filter = MOUSE_FILTER_IGNORE
		add_child(_img)
		_num.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_num.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		_num.mouse_filter = MOUSE_FILTER_IGNORE
		_num.add_theme_color_override("font_color", Color.WHITE)
		_num.add_theme_color_override("font_outline_color", Color("a98be0"))
		_num.add_theme_constant_override("outline_size", 8)
		add_child(_num)

	func poner(id: String, tengo: bool, numero: int, color: Color, nueva: bool) -> void:
		_tengo = tengo
		_numero = numero
		_color = color
		var ruta := Recompensas.FIGUS + id + ".png"
		_img.texture = load(ruta) if ResourceLoader.exists(ruta) else null
		_img.material = null if tengo else silueta
		_img.position = Vector2(size.x, size.y) * 0.06
		_img.size = size * 0.88
		_img.pivot_offset = _img.size / 2.0
		_img.scale = Vector2.ONE
		_num.visible = not tengo
		_num.text = str(numero)
		_num.position = Vector2.ZERO
		_num.size = size
		_num.add_theme_font_size_override("font_size", int(size.x * 0.24))
		if _late != null:
			_late.kill()
			_late = null
		if nueva:
			_late = create_tween().set_loops()
			_late.tween_property(_img, "scale", Vector2(1.12, 1.12), 0.4).set_trans(Tween.TRANS_SINE)
			_late.tween_property(_img, "scale", Vector2.ONE, 0.4).set_trans(Tween.TRANS_SINE)
		queue_redraw()

	func _draw() -> void:
		var sb := StyleBoxFlat.new()
		sb.bg_color = _color.lerp(Color.WHITE, 0.72 if _tengo else 0.9)
		sb.set_corner_radius_all(int(size.x * 0.16))
		sb.border_color = Color.WHITE
		sb.set_border_width_all(4)
		draw_style_box(sb, Rect2(Vector2.ZERO, size))


## El sobre que se abre: se sacude, se rompe y las figuritas que traía van apareciendo de a una. Se cierra con un
## toque (cuando ya están todas a la vista) o solo, a los segundos.
class Abre extends Control:
	signal cerrada(figus: Array)

	const LADO := 290.0
	var _figus: Array = []
	var _listo := false
	var _cartas: Array[Control] = []
	var _pasos: Array[Tween] = []  ## las animaciones en curso (se cortan al cerrar: si no, cerrarían el sobre siguiente)

	func _init() -> void:
		visible = false
		mouse_filter = MOUSE_FILTER_STOP

	func _cortar() -> void:
		for t in _pasos:
			t.kill()
		_pasos.clear()

	func _ready() -> void:
		set_anchors_and_offsets_preset(PRESET_FULL_RECT)

	func mostrar(tipo: String, figus: Array) -> void:
		_cortar()
		for c in get_children():
			c.queue_free()
		_cartas.clear()
		_figus = figus
		_listo = false
		visible = true
		var velo := ColorRect.new()
		velo.color = Color("3a2466", 0.72)
		velo.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		velo.mouse_filter = MOUSE_FILTER_IGNORE
		velo.modulate.a = 0.0
		add_child(velo)
		var centro := size / 2.0
		var sobre := TextureRect.new()
		sobre.texture = UI.pieza("sobre_dorado" if tipo == "dorado" else "sobre")
		sobre.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		sobre.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		sobre.size = Vector2(460, 460)
		sobre.position = centro - sobre.size / 2.0
		sobre.pivot_offset = sobre.size / 2.0
		sobre.scale = Vector2(0.2, 0.2)
		sobre.mouse_filter = MOUSE_FILTER_IGNORE
		add_child(sobre)
		var tw := create_tween()
		_pasos.append(tw)
		tw.tween_property(velo, "modulate:a", 1.0, 0.2)
		tw.parallel().tween_property(sobre, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		for i in 3:  # se sacude
			tw.tween_property(sobre, "rotation", 0.14, 0.09)
			tw.tween_property(sobre, "rotation", -0.14, 0.09)
		tw.tween_property(sobre, "rotation", 0.0, 0.05)
		tw.tween_callback(func() -> void:
			Sfx.play("win" if tipo == "dorado" else "pop")
			Fx.burst(self, centro))
		tw.tween_property(sobre, "scale", Vector2(1.5, 1.5), 0.18)
		tw.parallel().tween_property(sobre, "modulate:a", 0.0, 0.18)
		tw.tween_callback(_repartir.bind(centro))

	## Las figuritas, de a tres por fila, centradas; van apareciendo de a una.
	func _repartir(centro: Vector2) -> void:
		var n := _figus.size()
		if n == 0:  # el álbum ya está completo: una estrella
			var est := TextureRect.new()
			est.texture = UI.pieza("estrella_g")
			est.size = Vector2(360, 360)
			est.position = centro - est.size / 2.0
			est.mouse_filter = MOUSE_FILTER_IGNORE
			add_child(est)
			_listo = true
			return
		var cols := mini(n, 3)
		var filas := ceili(float(n) / cols)
		var sep := 18.0
		var alto := filas * LADO + (filas - 1) * sep
		var tw := create_tween()
		_pasos.append(tw)
		for i in n:
			var en_fila := mini(cols, n - (i / cols) * cols)
			var ancho := en_fila * LADO + (en_fila - 1) * sep
			var pos := Vector2(centro.x - ancho / 2.0 + (i % cols) * (LADO + sep), centro.y - alto / 2.0 + (i / cols) * (LADO + sep))
			var carta := Carta.new()
			carta.tex = load(Recompensas.FIGUS + String(_figus[i]) + ".png")
			carta.size = Vector2(LADO, LADO)
			carta.position = pos
			carta.pivot_offset = carta.size / 2.0
			carta.scale = Vector2.ZERO
			add_child(carta)
			_cartas.append(carta)
			tw.tween_callback(Sfx.play.bind("moneda"))
			tw.tween_property(carta, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			tw.tween_interval(0.12)
		tw.tween_callback(func() -> void: _listo = true)
		tw.tween_interval(6.0 if not Game.args.has("album") else 1.6)  # (si nadie toca, se cierra sola)
		tw.tween_callback(_cerrar)

	func _gui_input(e: InputEvent) -> void:
		if _listo and (e is InputEventScreenTouch or e is InputEventMouseButton) and e.pressed:
			_cerrar()

	func _cerrar() -> void:
		if not visible:
			return
		_cortar()
		visible = false
		for c in get_children():
			c.queue_free()
		_cartas.clear()
		cerrada.emit(_figus)


	## Una figurita recién salida: sobre una fichita blanca, con brillito.
	class Carta extends Control:
		var tex: Texture2D

		func _init() -> void:
			mouse_filter = MOUSE_FILTER_IGNORE

		func _draw() -> void:
			draw_style_box(UI.ficha("blanco", Color.WHITE, true), Rect2(Vector2.ZERO, size))
			if tex != null:
				draw_texture_rect(tex, Rect2(size * 0.08, size * 0.84), false)
