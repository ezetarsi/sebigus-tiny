class_name RecordsPanel
extends Overlay
## "Mis récords": todos los récords propios juntos, en un cartel que se abre desde el trofeo del home. Una fila por
## juego (su dibujo del home) y una fichita por dificultad, del color del nivel (turquesa, rosa, violeta, lila): el
## mejor tiempo del Memotest y del Rompecabezas, y los puntos y las estrellas de la Carrera, más su modo libre (los
## puntos y hasta qué puesto se llegó). Abajo, el botón del mundo abre las tablas con otros jugadores (Ranking): solo
## aparece si hay servicio y nadie contestó que es chico en la pantalla de edad, que se pregunta la primera vez.
## Tocar afuera o el Atrás lo cierran.

const JUEGOS := [["memotest", "memotest"], ["puzzle", "puzzle"], ["carrera", "runner"]]  ## juego, dibujo del home
const COLORES := [UI.TURQ, UI.PINK, UI.VIOLET, UI.LILAC]
const ANCHO := 158.0
const SEPARA := 14

var _fichas := {}  ## "memotest_0"... -> Ficha
var _mundo: IconButton
var _edad := Edad.new()


func _init() -> void:
	super()
	box.add_theme_constant_override("separation", 26)
	box.add_child(_dibujo(UI.pieza("corona"), 132.0))
	for j in JUEGOS:
		var juego: String = j[0]
		var fila := HBoxContainer.new()
		fila.add_theme_constant_override("separation", 24)
		fila.add_child(_dibujo(load("res://assets/home/mini_%s_icono.png" % j[1]), 150.0))
		var col := VBoxContainer.new()
		col.add_theme_constant_override("separation", SEPARA)
		col.alignment = BoxContainer.ALIGNMENT_CENTER
		var niveles := HBoxContainer.new()
		niveles.add_theme_constant_override("separation", SEPARA)
		for i in 4:
			var f := Ficha.new(COLORES[i], Vector2(ANCHO, 124.0 if juego == "carrera" else 100.0))
			_fichas["%s_%d" % [juego, i]] = f
			niveles.add_child(f)
		col.add_child(niveles)
		if juego == "carrera":
			var libre := Ficha.new(UI.YELLOW, Vector2(ANCHO * 4.0 + SEPARA * 3.0, 100.0))
			libre.dibujo = "infinito"
			_fichas["carrera_libre"] = libre
			col.add_child(libre)
		fila.add_child(col)
		box.add_child(fila)
	_mundo = IconButton.make("mundo", UI.TURQ, 160)
	_mundo.pressed.connect(_tocar_mundo)
	var centro := CenterContainer.new()
	centro.add_child(_mundo)
	box.add_child(centro)
	gui_input.connect(func(e: InputEvent) -> void:
		if (e is InputEventScreenTouch or e is InputEventMouseButton) and e.pressed:
			close())
	_edad.respondida.connect(_respondida)
	add_child(_edad)


func _dibujo(tex: Texture2D, lado: float) -> TextureRect:
	var t := TextureRect.new()
	t.texture = tex
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.custom_minimum_size = Vector2(lado, lado)
	t.mouse_filter = MOUSE_FILTER_IGNORE
	return t


func open() -> void:
	_cargar()
	_mundo.get_parent().visible = Ranking.ofrecer()
	super()
	if Game.args.get("records", "") == "mundo":  # prueba: toca solo el botón del mundo
		get_tree().create_timer(1.0).timeout.connect(_tocar_mundo)


func close() -> void:
	if _edad.visible:  # (el Atrás cierra primero la pantalla de edad)
		_edad.close()
		return
	super()


func _cargar() -> void:
	var prueba := Game.args.has("record")  # prueba: --record llena los niveles sin récord
	for juego in ["memotest", "puzzle"]:
		for i in 4:
			var t := Records.mejor(juego, i)
			(_fichas["%s_%d" % [juego, i]] as Ficha).poner(Records.texto(t) if t > 0.0 else "")
	var carrera := ConfigFile.new()
	carrera.load("user://carrera.cfg")
	for i in 4:
		var puntos := int(carrera.get_value("records", "puntos_%d" % i, (980 - 130 * i) if prueba else 0))
		var estrellas := int(carrera.get_value("records", "estrellas_%d" % i, (3 - (i >> 1)) if prueba else 0))
		(_fichas["carrera_%d" % i] as Ficha).poner(str(puntos) if puntos > 0 else "", estrellas)
	var libre := int(carrera.get_value("records", "puntos_libre", 1840 if prueba else 0))
	var vueltas := int(carrera.get_value("records", "vueltas_libre", 4 if prueba else 0))
	(_fichas["carrera_libre"] as Ficha).poner(str(libre) if libre > 0 else "", -1, vueltas)


func _tocar_mundo() -> void:
	if not Ranking.preguntada():
		_edad.open()
	elif Ranking.grande():
		Ranking.abrir_tablas()


func _respondida(grande: bool) -> void:
	_mundo.get_parent().visible = Ranking.ofrecer()  # (si contestó un chico, el botón se va sin decir nada)
	if grande:
		Ranking.abrir_tablas()


## La fichita de un récord: del color de su nivel, con el valor en blanco; sin récord, apagada y con una rayita. En la
## Carrera, abajo, las estrellas ganadas; en el modo libre, el infinito, los puntos y la bandera con los puestos.
class Ficha extends Control:
	var color: Color
	var dibujo := ""
	var _texto := ""
	var _estrellas := -1
	var _vueltas := 0

	func _init(c: Color, lado: Vector2) -> void:
		color = c
		custom_minimum_size = lado
		mouse_filter = MOUSE_FILTER_IGNORE

	func poner(texto: String, estrellas := -1, vueltas := 0) -> void:
		_texto = texto
		_estrellas = estrellas
		_vueltas = vueltas
		queue_redraw()

	func _draw() -> void:
		var hay := _texto != ""
		UI.ficha(color, Color(1, 1, 1, 1.0 if hay else 0.5), true).draw(get_canvas_item(), Rect2(Vector2.ZERO, size))
		var font := get_theme_default_font()
		var con_estrellas := _estrellas >= 0
		var y := size.y / 2.0 + (4.0 if con_estrellas else 17.0)
		if dibujo != "":  # el modo libre: el dibujo a la izquierda
			UI.draw_pieza(self, dibujo, Vector2(74.0, size.y / 2.0), 84.0, Color(1, 1, 1, 1.0 if hay else 0.6))
		if not hay:
			draw_line(Vector2(size.x / 2.0 - 16.0, size.y / 2.0), Vector2(size.x / 2.0 + 16.0, size.y / 2.0),
				Color(1, 1, 1, 0.85), 8.0, true)
			return
		var x0 := 0.0
		var ancho := size.x
		if dibujo != "":  # y, a la derecha, la bandera con los puestos pasados
			if _vueltas > 0:
				UI.draw_pieza(self, "bandera", Vector2(size.x - 150.0, size.y / 2.0), 66.0)
				_escribir(font, Vector2(size.x - 118.0, y), str(_vueltas), 80.0, 46)
			x0 = 110.0
			ancho = size.x - 110.0 - (170.0 if _vueltas > 0 else 0.0)
		_escribir(font, Vector2(x0, y), _texto, ancho, 48)
		if con_estrellas:
			for k in 3:
				UI.draw_pieza(self, "estrella" if k < _estrellas else "estrella_vacia",
					Vector2(size.x / 2.0 + (k - 1) * 34.0, size.y - 33.0), 34.0)

	func _escribir(font: Font, pos: Vector2, texto: String, ancho: float, cuerpo: int) -> void:
		draw_string_outline(font, pos, texto, HORIZONTAL_ALIGNMENT_CENTER, ancho, cuerpo, 12, UI.tono(color))
		draw_string(font, pos, texto, HORIZONTAL_ALIGNMENT_CENTER, ancho, cuerpo, Color.WHITE)
