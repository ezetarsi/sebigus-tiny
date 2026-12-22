class_name ParaGrandes
extends Overlay
## La pantalla "para grandes": antes de una compra se pide una cuenta que un chico de menos de 9 años no sabe hacer
## (una multiplicación de un número de dos cifras por uno de una) y se teclea el resultado. No es una seguridad: es
## para que un chico no llegue a la tienda sin querer; la compra misma la confirma después la tienda, con la cuenta
## de la persona grande. Google Play no la exige (política de Familias, leída el 22/12/2026); Apple sí, en la
## categoría Niños ("purchasing opportunities ... reserved for a designated area behind a parental gate"). No guarda
## nada. Si la respuesta está mal se cierra sin decir nada (la próxima vez la cuenta es otra); tocar afuera o el
## Atrás también la cierran.
## Prueba: --grandes=ok la contesta bien sola; --grandes=mal, mal.

signal paso(bien: bool)

var _a := 0
var _b := 0
var _digitos := ""
var _pregunta: Label
var _casillas: Edad.Casillas
var _ok: IconButton


func _init() -> void:
	super()
	box.add_theme_constant_override("separation", 26)
	box.add_child(UI.label("Para grandes", 64, UI.TEXT, 14, Color.WHITE))
	_pregunta = UI.label("", 84, UI.PINK, 16, Color.WHITE)
	box.add_child(_pregunta)
	_casillas = Edad.Casillas.new([[2, ""]])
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
	# Una cuenta nueva cada vez, con resultado de dos cifras (de 12 x 3 = 36 a 19 x 5 = 95).
	_a = 12 + randi() % 8
	_b = 3 + randi() % 3
	if Game.args.has("shot"):  # (en las capturas, siempre la misma)
		_a = 14
		_b = 4
	_pregunta.text = "%d × %d" % [_a, _b]
	_digitos = ""
	_refrescar()
	super()
	var prueba := String(Game.args.get("grandes", ""))
	if prueba in ["ok", "mal"]:
		var respuesta := str(_a * _b if prueba == "ok" else _a * _b + 1)
		var tw := create_tween()
		tw.tween_interval(0.5)
		for i in respuesta.length():
			tw.tween_interval(0.12)
			tw.tween_callback(_teclear.bind(respuesta[i]))
		tw.tween_interval(0.5)
		tw.tween_callback(_aceptar)


func _teclear(cifra: String) -> void:
	if _digitos.length() < 2:
		_digitos += cifra
		_refrescar()


func _borrar() -> void:
	_digitos = _digitos.left(-1) if _digitos != "" else ""
	_refrescar()


func _refrescar() -> void:
	var vale := _digitos.length() == 2
	_ok.disabled = not vale
	_ok.modulate.a = 1.0 if vale else 0.35
	_casillas.poner(_digitos, false)


func _aceptar() -> void:
	if _digitos.length() != 2:
		return
	var bien := int(_digitos) == _a * _b
	close()
	paso.emit(bien)
