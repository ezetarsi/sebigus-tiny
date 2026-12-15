class_name Edad
extends Overlay
## La pantalla de edad "neutral" que pide Google Play para un juego de chicos y grandes: antes de ofrecer algo que no
## está aprobado para chicos (las tablas de Play Games, ver Ranking) se pregunta la edad. Reglas de Google (página
## "Manage target audience and app content settings", leída el 30/11/2026): la edad se entra libremente, sin un valor
## ya puesto y sin decir qué edad hace falta (por eso no sirve preguntar "¿tenés más de 13?"). Las casillas arrancan
## vacías, se teclea con los números de abajo y, si la respuesta es de un chico, la pantalla se cierra sin decir nada
## (quien la abrió deja de ofrecer las tablas). No se guarda lo tecleado: solo el resultado (Ranking.responder_*).
## Tocar afuera o el Atrás la cierran sin contestar.
##
## Qué se pregunta (Ezequiel, 30/11/2026: "poner la fecha completa de nacimiento suena invasivo"): nunca el día.
##  - "anios": cuántos años tenés, un número. Lo menos invasivo. Cumple la definición de Google (entrada libre, sin
##    valor puesto, sin pista), aunque ni Google ni la FTC lo dan como ejemplo.
##  - "mes_anio": mes y año de nacimiento, que es el ejemplo de la FTC ("freely to enter the month and year of birth").
## Prueba: --pregunta=mes_anio muestra la otra.

signal respondida(grande: bool)

const PREGUNTA := "anios"
const MODOS := {
	"anios": {"titulo": "¿Cuántos años tenés?", "grupos": [[2, "años"]]},
	"mes_anio": {"titulo": "¿Cuándo naciste?", "grupos": [[2, "mes"], [4, "año"]]},
}

var _modo := PREGUNTA
var _largo := 0     ## cuántas cifras lleva la respuesta entera
var _digitos := ""  ## lo tecleado
var _casillas: Casillas
var _ok: IconButton


func _init() -> void:
	super()
	_modo = String(Game.args.get("pregunta", PREGUNTA))
	if not MODOS.has(_modo):
		_modo = PREGUNTA
	var grupos: Array = MODOS[_modo].grupos
	for g in grupos:
		_largo += int(g[0])
	box.add_theme_constant_override("separation", 30)
	box.add_child(UI.label(String(MODOS[_modo].titulo), 64, UI.TEXT, 14, Color.WHITE))
	_casillas = Casillas.new(grupos)
	box.add_child(_casillas)
	var teclas := GridContainer.new()
	teclas.columns = 3
	teclas.add_theme_constant_override("h_separation", 22)
	teclas.add_theme_constant_override("v_separation", 22)
	for n in range(1, 10):
		teclas.add_child(_tecla(str(n)))
	var borrar := IconButton.make("borrar", UI.PINK, 150)
	borrar.pressed.connect(_borrar)
	teclas.add_child(_celda(borrar))
	teclas.add_child(_tecla("0"))
	_ok = IconButton.make("ok", UI.GREEN, 150)
	_ok.add_theme_stylebox_override("disabled", StyleBoxEmpty.new())
	_ok.pressed.connect(_aceptar)
	teclas.add_child(_celda(_ok))
	var centro := CenterContainer.new()
	centro.add_child(teclas)
	box.add_child(centro)
	gui_input.connect(func(e: InputEvent) -> void:  # tocar afuera: se cierra sin contestar
		if (e is InputEventScreenTouch or e is InputEventMouseButton) and e.pressed:
			close())


func _tecla(cifra: String) -> Button:
	var b := Button.new()
	b.text = cifra
	b.custom_minimum_size = Vector2(196, 150)
	UI.style_button(b, UI.LILAC, 0.0, 78, true)
	b.pressed.connect(_teclear.bind(cifra))
	return b


func _celda(boton: Control) -> CenterContainer:
	var c := CenterContainer.new()
	c.custom_minimum_size = Vector2(196, 150)
	c.add_child(boton)
	return c


func open() -> void:
	_digitos = ""
	_refrescar()
	super()
	var prueba := String(Game.args.get("edad", ""))  # prueba: --edad=35 teclea sola; con "ok" al final, acepta
	if prueba.left(1).is_valid_int():
		var tw := create_tween()
		tw.tween_interval(0.5)
		for i in prueba.length():
			if prueba[i].is_valid_int():
				tw.tween_interval(0.1)
				tw.tween_callback(_teclear.bind(prueba[i]))
		if prueba.ends_with("ok"):
			tw.tween_interval(0.6)
			tw.tween_callback(_aceptar)


func _teclear(cifra: String) -> void:
	if _digitos.length() < _largo:
		_digitos += cifra
		_refrescar()


func _borrar() -> void:
	_digitos = _digitos.left(-1) if _digitos != "" else ""
	_refrescar()


## Si lo tecleado ya es una respuesta: una edad de 1 a 99, o un mes y un año que existen y no son del futuro.
func _vale() -> bool:
	if _modo == "anios":
		return _digitos != "" and int(_digitos) >= 1
	return _digitos.length() == _largo and Ranking.mes_valido(int(_digitos.substr(0, 2)), int(_digitos.substr(2, 4)))


func _refrescar() -> void:
	var vale := _vale()
	_ok.disabled = not vale
	_ok.modulate.a = 1.0 if vale else 0.35
	_casillas.poner(_digitos, _digitos.length() == _largo and not vale)


func _aceptar() -> void:
	if not _vale():
		return
	var grande: bool
	if _modo == "anios":
		grande = Ranking.responder_anios(int(_digitos))
	else:
		grande = Ranking.responder_nacimiento(int(_digitos.substr(0, 2)), int(_digitos.substr(2, 4)))
	close()
	respondida.emit(grande)


## Las casillas con lo tecleado, una por grupo de cifras (los años; o el mes y el año), con su nombre abajo; vacías
## muestran puntitos. Si la respuesta entera no puede ser, las cifras van en rosa fuerte (hay que borrar y corregir).
class Casillas extends Control:
	const CIFRA := 62.0
	const AIRE := 22.0
	const ALTO := 132.0
	var _grupos: Array
	var _texto := ""
	var _mal := false

	func _init(grupos: Array) -> void:
		_grupos = grupos
		mouse_filter = MOUSE_FILTER_IGNORE
		custom_minimum_size = Vector2(_ancho(), ALTO + 54.0)

	func _ancho() -> float:
		var ancho := AIRE * float(_grupos.size() - 1)
		for g in _grupos:
			ancho += float(g[0]) * CIFRA + 40.0
		return ancho

	func poner(texto: String, mal: bool) -> void:
		_texto = texto
		_mal = mal
		queue_redraw()

	func _draw() -> void:
		var font := get_theme_default_font()
		var x := (size.x - _ancho()) / 2.0
		var k := 0
		for g in _grupos:
			var n := int(g[0])
			var w := float(n) * CIFRA + 40.0
			var aca := _texto.length() >= k and _texto.length() < k + n  # el grupo que se está tecleando
			var sb := StyleBoxFlat.new()
			sb.bg_color = Color("fbf4ff")
			sb.set_corner_radius_all(40)
			sb.border_color = UI.VIOLET if aca else Color("e3d2fb")
			sb.set_border_width_all(7 if aca else 5)
			draw_style_box(sb, Rect2(x, 0.0, w, ALTO))
			for i in n:
				var c := Vector2(x + 20.0 + (float(i) + 0.5) * CIFRA, ALTO / 2.0)
				if k + i < _texto.length():
					draw_string(font, Vector2(c.x - CIFRA / 2.0, c.y + 30.0), _texto[k + i], HORIZONTAL_ALIGNMENT_CENTER,
						CIFRA, 84, Color("e0408f") if _mal else UI.TEXT)
				else:
					draw_circle(c, 9.0, Color("d9c6f5"))
			draw_string(font, Vector2(x, ALTO + 44.0), String(g[1]), HORIZONTAL_ALIGNMENT_CENTER, w, 40, Color(UI.TEXT, 0.8))
			x += w + AIRE
			k += n
