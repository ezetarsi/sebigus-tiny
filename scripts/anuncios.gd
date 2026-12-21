class_name Anuncios
## Los anuncios que el jugador elige mirar a cambio de algo ("recompensados"). Decisión de Ezequiel (21/12/2026): "La
## app gratis, pero podríamos poner anuncios en diferentes partes como en el de carreras cuando el jugador pierde, que
## pueda ver un anuncio para retomar la carrera".
##
## Lo que pide la política de Familias de Google Play para anuncios que pueden ver chicos (leída ese día):
##  - solo de una red autocertificada para Familias (la de Google, AdMob, lo está: `play-services-ads` 19.0.0 o más),
##    con cada pedido marcado como para chicos y con contenido apto para todos; sin anuncios por intereses;
##  - nada al abrir la app, nada a pantalla completa sin cierre claro, y los que interrumpen se cierran a los 5 s;
##  - nada de apurar ni de conmover para que se mire un anuncio: acá el anuncio es siempre un botón que se toca si se
##    quiere, sin reloj, sin cuenta regresiva y sin que Tiny lo pida.
## Todos los jugadores se tratan como chicos (no hace falta preguntar la edad para esto).
##
## **Hoy no hay red de anuncios en el APK:** falta el plugin de Android con el SDK de anuncios (bajarlo necesita el OK
## de Ezequiel, y la cuenta de AdMob la crea él). Mientras tanto `disponible()` da falso en el celular y en el juego no
## aparece nada. En la PC, el simulacro de prueba: --anuncios=simulado (el anuncio dura 2,5 s y da el premio),
## --anuncios=simulado,cierra (se cierra antes: sin premio) y --anuncios=simulado,nada (no hay anuncio para mostrar).

const PLUGIN := "TinyAnuncios"  ## el plugin de Android (todavía no existe)


static func _prueba() -> PackedStringArray:
	return String(Game.args.get("anuncios", "")).split(",", false)


static func _simulado() -> bool:
	return "simulado" in _prueba()


## Si en este celular se pueden mostrar anuncios (o está el simulacro de prueba).
static func disponible() -> bool:
	return _simulado()


## Si hay un anuncio listo para mostrar ahora mismo: solo entonces se ofrece el botón (nunca un botón que no anda).
static func hay() -> bool:
	return disponible() and not ("nada" in _prueba())


## Muestra el anuncio por encima de `sobre` y, cuando se cierra, llama a `al_volver` con si se lo miró entero (solo
## entonces corresponde el premio).
static func ver(sobre: Control, al_volver: Callable) -> void:
	if not hay():
		al_volver.call(false)
		return
	var a := Simulado.new()
	a.se_cierra_antes = "cierra" in _prueba()
	a.termino.connect(al_volver, CONNECT_ONE_SHOT)
	sobre.add_child(a)


## El anuncio de mentira de las pruebas: una pantalla oscura que dice que es de prueba, con una barrita que avanza y
## un botón para cerrarlo antes (sin premio).
class Simulado extends Control:
	signal termino(gano: bool)

	const DURA := 2.5
	var se_cierra_antes := false  ## prueba: se cierra solo al segundo, sin premio
	var _t := 0.0
	var _barra: ColorRect
	var _cerrado := false

	func _ready() -> void:
		set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		mouse_filter = MOUSE_FILTER_STOP
		var fondo := ColorRect.new()
		fondo.color = Color("1d1630")
		fondo.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		fondo.mouse_filter = MOUSE_FILTER_IGNORE
		add_child(fondo)
		var centro := CenterContainer.new()
		centro.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		centro.mouse_filter = MOUSE_FILTER_IGNORE
		add_child(centro)
		var caja := VBoxContainer.new()
		caja.alignment = BoxContainer.ALIGNMENT_CENTER
		caja.add_theme_constant_override("separation", 36)
		centro.add_child(caja)
		var titulo := UI.label("Anuncio de prueba", 84, Color.WHITE, 0)
		titulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		caja.add_child(titulo)
		var nota := UI.label("acá va el video de la red de anuncios", 40, Color("c9bfe6"), 0)
		nota.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		caja.add_child(nota)
		var riel := ColorRect.new()
		riel.color = Color("3a2f57")
		riel.custom_minimum_size = Vector2(720, 22)
		caja.add_child(riel)
		_barra = ColorRect.new()
		_barra.color = UI.PINK
		_barra.size = Vector2(0, 22)
		riel.add_child(_barra)
		var cerrar := IconButton.make("borrar", UI.VIOLET, 130)
		cerrar.set_anchors_and_offsets_preset(PRESET_TOP_RIGHT)
		cerrar.offset_left = -170
		cerrar.offset_right = -40
		cerrar.offset_top = 90
		cerrar.offset_bottom = 220
		cerrar.pressed.connect(_cerrar.bind(false))
		add_child(cerrar)

	func _process(delta: float) -> void:
		_t += delta
		_barra.size.x = 720.0 * clampf(_t / DURA, 0.0, 1.0)
		if se_cierra_antes and _t >= 1.0:
			_cerrar(false)
		elif _t >= DURA:
			_cerrar(true)

	func _cerrar(gano: bool) -> void:
		if _cerrado:
			return
		_cerrado = true
		termino.emit(gano)
		queue_free()
