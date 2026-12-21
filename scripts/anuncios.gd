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
## **La red de anuncios (desde el 21/12/2026, con el OK de Ezequiel: "Ok para el SDK"):** la biblioteca de anuncios
## de Google (AdMob), por el plugin de Android propio "TinyAnuncios" (tools/tiny_android). Se inicia recién al entrar a
## la Carrera (`arrancar()`), con todos los jugadores tratados como chicos, y deja un anuncio cargado; después de
## cada uno carga el siguiente. Mientras Ezequiel no tenga su cuenta de AdMob van los ids de prueba de Google
## (anuncios de prueba, que no pagan): el de la app, en la exportación (addons/tiny_android/export_plugin.gd), y el
## del anuncio, acá (`UNIDAD`).
## En la PC, el simulacro de prueba: --anuncios=simulado (el anuncio dura 2,5 s y da el premio),
## --anuncios=simulado,cierra (se cierra antes: sin premio) y --anuncios=simulado,nada (no hay anuncio para mostrar).
## En las capturas de prueba (--shot) la biblioteca no se inicia.

const PLUGIN := "TinyAnuncios"  ## el plugin de Android propio (tools/tiny_android)
## El id del anuncio recompensado en AdMob ("ca-app-pub-.../..."): lo da la cuenta de AdMob. Vacío = el de prueba.
const UNIDAD := ""
const UNIDAD_DE_PRUEBA := "ca-app-pub-3940256099942544/5224354917"  ## el de los anuncios de prueba de Google


static func _prueba() -> PackedStringArray:
	return String(Game.args.get("anuncios", "")).split(",", false)


static func _simulado() -> bool:
	return "simulado" in _prueba()


## El plugin de Android ya iniciado (null: todavía no, o no está en este APK). Va en Game.recuerdos y no en una
## `static var` de este script (ver CLAUDE.md, build 0.23.0).
static func _plugin() -> Object:
	return Game.recuerdos.get("anuncios")


## Inicia la red de anuncios, una vez (lo llama la Carrera al entrar): deja un anuncio cargándose.
static func arrancar() -> void:
	if _simulado() or _plugin() != null or Game.args.has("shot") or not Engine.has_singleton(PLUGIN):
		return
	var p := Engine.get_singleton(PLUGIN)
	Game.recuerdos["anuncios"] = p
	p.connect("cerrado", _cerrado)
	if OS.is_debug_build():
		p.connect("listo", func(hay_uno: bool) -> void:
			print("anuncios: ", "hay uno listo" if hay_uno else "no hay anuncio para mostrar"))
		print("anuncios: plugin iniciado · anuncio ", "de prueba" if UNIDAD == "" else "propio")
	p.call("iniciar", UNIDAD if UNIDAD != "" else UNIDAD_DE_PRUEBA)


## Si en este celular se pueden mostrar anuncios (o está el simulacro de prueba).
static func disponible() -> bool:
	return _simulado() or _plugin() != null


## Si hay un anuncio listo para mostrar ahora mismo: solo entonces se ofrece el botón (nunca un botón que no anda).
static func hay() -> bool:
	if _simulado():
		return not ("nada" in _prueba())
	var p := _plugin()
	return p != null and bool(p.call("hay"))


## Muestra el anuncio por encima de `sobre` y, cuando se cierra, llama a `al_volver` con si se lo miró entero (solo
## entonces corresponde el premio).
static func ver(sobre: Control, al_volver: Callable) -> void:
	if not hay():
		al_volver.call(false)
		return
	if not _simulado():  # el de verdad: se abre encima del juego y avisa al cerrarse (_cerrado)
		Game.recuerdos["anuncios_vuelve"] = al_volver
		_plugin().call("mostrar")
		return
	var a := Simulado.new()
	a.se_cierra_antes = "cierra" in _prueba()
	a.termino.connect(al_volver, CONNECT_ONE_SHOT)
	sobre.add_child(a)


## El anuncio de verdad se cerró: `gano` = se lo miró entero.
static func _cerrado(gano: bool) -> void:
	var vuelve: Callable = Game.recuerdos.get("anuncios_vuelve", Callable())
	Game.recuerdos.erase("anuncios_vuelve")
	if vuelve.is_valid():
		vuelve.call_deferred(gano)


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
