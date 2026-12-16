class_name MakeupDemo
extends Control
## La demostración del Maquillaje (Ezequiel, 16/12/2026: "Cada vez que se empieza con un maquillaje nuevo, tiene que
## señalarse de alguna manera como se tiene que maquillar esa zona / parte. La demostración puede mover el "cursor" con
## el icono del maquillaje y frotarse solo sobre la zona que corresponda. hasta que el jugador empiece a hacerlo por su
## cuenta, si pasan 3 segundos sin actividad, que otra vez muestre lo que tiene que hacer o donde").
##
## Es el mismo cursor que sigue al dedo cuando se pinta (la burbuja blanca con el producto dibujado a color, ver
## `burbuja`), acá con una punta: la punta se frota sola por la zona que toca, ida y vuelta, y deja un rastro suave del
## color elegido que se va enseguida. No pinta nada ni queda nada marcado sobre Tiny: es una seña que dura lo que dura
## el gesto. Cuándo aparece y por dónde pasa lo decide el Maquillaje (makeup.gd: `_demo_tick`, `_demo_partes`); acá
## solo se mueve y se dibuja. Los puntos del recorrido son puntos de la superficie de Tiny (en el espacio de su malla)
## y se llevan a la pantalla en cada cuadro (`a_pantalla`): la seña acompaña a Tiny cuando se mece o cambia el zoom.

const ENTRA := 0.28      ## s: aparece
const PASADA := 0.46     ## s: una pasada por la zona
const VUELTA := 0.13     ## s: de una pasada a la siguiente (sin levantar)
const SALTO := 0.45      ## s: de una parte a la otra, levantando (de un ojo al otro, de una mejilla a la otra)
const SALE := 0.3        ## s: se va
const PAUSA := 1.0       ## s: entre una demostración y la que sigue
const RADIO := 66.0      ## la burbuja del producto (px de diseño)
const ARRIBA := Vector2(82.0, -124.0)  ## dónde va el centro de la burbuja respecto de la punta
const RASTRO := 0.95     ## s que dura el rastro del color

var zona := ""           ## la zona que se está mostrando ("" = ninguna)
var activa := false      ## se está mostrando (o por repetirse)
var pieza := ""          ## el dibujo del producto ("maq_labial")
var color := Color.WHITE
var grosor := 60.0       ## diámetro del rastro (px de diseño): el del pincel de verdad
var a_pantalla := Callable()  ## punto de Tiny (Vector3, en el espacio de su malla) -> posición en este control
var fijo := -1.0         ## prueba (--demo=<segundos>): la demostración clavada en ese instante de su ciclo
var _tramos: Array = []  # [{pts: PackedVector3Array, pinta: bool, dura: float}]
var _dura := 0.0         # lo que duran todos los tramos
var _t := 0.0
var _alfa := 0.0
var _rastro: Array = []  # [punto de Tiny, edad]
var _punta := Vector2.ZERO
var _pinta := false
var _ultimo := Vector3.INF
var _suave: Texture2D   # la mancha de borde suave del rastro (del nodo, no `static`: ver la build 0.23.0)


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	visible = false
	set_process(false)


## Empieza a mostrar cómo se pinta `zona_id`. `partes`: las partes de la zona (una, o dos: los dos ojos); cada parte,
## sus pasadas; cada pasada, los puntos de Tiny por los que pasa (PackedVector3Array).
func mostrar(zona_id: String, dibujo: String, tinte: Color, ancho: float, partes: Array) -> void:
	_tramos.clear()
	_dura = 0.0
	for parte: Array in partes:
		var antes := PackedVector3Array()
		for pasada: PackedVector3Array in parte:
			if pasada.size() < 2:
				continue
			if not antes.is_empty():
				_tramo(PackedVector3Array([antes[antes.size() - 1], pasada[0]]), true, VUELTA)
			elif not _tramos.is_empty():  # de la parte anterior a esta: levanta y va
				var ultimo: PackedVector3Array = _tramos[_tramos.size() - 1].pts
				_tramo(PackedVector3Array([ultimo[ultimo.size() - 1], pasada[0]]), false, SALTO)
			_tramo(pasada, true, PASADA)
			antes = pasada
	if _tramos.is_empty():
		ocultar()
		return
	zona = zona_id
	pieza = dibujo
	color = tinte
	grosor = ancho
	activa = true
	visible = true
	_t = 0.0
	_alfa = 0.0
	_rastro.clear()
	_ultimo = Vector3.INF
	set_process(true)
	queue_redraw()


func _tramo(pts: PackedVector3Array, pinta: bool, dura: float) -> void:
	_tramos.append({"pts": pts, "pinta": pinta, "dura": dura})
	_dura += dura


## Deja de mostrarse (se va enseguida: alguien empezó a pintar, o ya no toca).
func ocultar() -> void:
	activa = false
	zona = ""


func _process(delta: float) -> void:
	if not a_pantalla.is_valid():
		return
	if not activa:  # se va
		_alfa = move_toward(_alfa, 0.0, delta / 0.15)
		if _alfa <= 0.0:
			visible = false
			_rastro.clear()
			set_process(false)
		queue_redraw()
		return
	_t += delta
	var ciclo := ENTRA + _dura + SALE + PAUSA
	if _t >= ciclo:
		_t = fmod(_t, ciclo)
		_rastro.clear()
		_ultimo = Vector3.INF
	var t := _t if fijo < 0.0 else fmod(fijo, ciclo)
	# dónde está la punta
	var en := clampf(t - ENTRA, 0.0, _dura)
	_pinta = false
	var local := Vector3.ZERO
	var salto := -1.0  # (de 0 a 1 mientras va de una parte a la otra: levanta la punta)
	for i in _tramos.size():
		var tr: Dictionary = _tramos[i]
		# (por el número, no comparando el tramo con el último: dos pasadas iguales son "el mismo" diccionario)
		if en <= float(tr.dura) or i == _tramos.size() - 1:
			var u := clampf(en / float(tr.dura), 0.0, 1.0)
			u = u * u * (3.0 - 2.0 * u)  # arranca y frena suave: se lee como una mano que frota
			local = _en_linea(tr.pts, u)
			_pinta = bool(tr.pinta) and t >= ENTRA and t <= ENTRA + _dura
			if not bool(tr.pinta):
				salto = u
			break
		en -= float(tr.dura)
	_punta = a_pantalla.call(local)
	if salto >= 0.0:
		_punta.y -= 46.0 * sin(salto * PI)
	# aparece, se queda y se va
	if t < ENTRA:
		_alfa = t / ENTRA
	elif t <= ENTRA + _dura:
		_alfa = 1.0
	else:
		_alfa = clampf(1.0 - (t - ENTRA - _dura) / SALE, 0.0, 1.0)
	# el rastro: donde va pasando la punta, y se va solo
	for r: Array in _rastro:
		r[1] += delta
	while not _rastro.is_empty() and float(_rastro[0][1]) > RASTRO:
		_rastro.pop_front()
	if _pinta and fijo < 0.0 and (_ultimo == Vector3.INF or _ultimo.distance_to(local) > 3.0):
		_rastro.append([local, 0.0])
		_ultimo = local
	elif fijo >= 0.0:  # (clavada: el rastro de lo que habría pasado hasta ese instante)
		_rastro.clear()
		var hasta := clampf(t - ENTRA, 0.0, _dura)
		var paso := 0.02
		var k := maxf(0.0, hasta - RASTRO)
		while k <= hasta and t >= ENTRA:
			var p: Variant = _punto_en(k)
			if p != null:
				_rastro.append([p, hasta - k])
			k += paso
	queue_redraw()


## El punto del recorrido en el segundo `en` (contado desde que empieza a frotar), o null si ahí va levantada.
func _punto_en(en: float) -> Variant:
	for tr: Dictionary in _tramos:
		if en <= float(tr.dura):
			if not bool(tr.pinta):
				return null
			var u := clampf(en / float(tr.dura), 0.0, 1.0)
			return _en_linea(tr.pts, u * u * (3.0 - 2.0 * u))
		en -= float(tr.dura)
	return null


## El punto que está a la parte `u` (0 a 1) del largo de una línea quebrada.
func _en_linea(pts: PackedVector3Array, u: float) -> Vector3:
	var largo := 0.0
	for i in range(1, pts.size()):
		largo += pts[i - 1].distance_to(pts[i])
	var falta := largo * u
	for i in range(1, pts.size()):
		var d := pts[i - 1].distance_to(pts[i])
		if falta <= d or i == pts.size() - 1:
			return pts[i - 1].lerp(pts[i], clampf(falta / maxf(d, 0.001), 0.0, 1.0))
		falta -= d
	return pts[0]


func _draw() -> void:
	if _alfa <= 0.0 or not a_pantalla.is_valid():
		return
	# el rastro del color, debajo de todo
	for r: Array in _rastro:
		var vida := 1.0 - float(r[1]) / RASTRO
		var lado := grosor * (0.7 + 0.3 * vida)
		var en: Vector2 = a_pantalla.call(r[0])
		draw_texture_rect(_mancha(), Rect2(en - Vector2(lado, lado) / 2.0, Vector2(lado, lado)), false,
			Color(color, 0.64 * vida * vida * _alfa))
	# la burbuja con el producto, arriba y a un costado de la punta (así no tapa lo que señala), con un saltito al
	# aparecer y un vaivén chico mientras frota
	var crece := 0.7 + 0.3 * _alfa
	# (cerca del borde derecho de la pantalla la burbuja pasa de a poco al otro lado de la punta: no se sale)
	var lado := clampf((size.x - 210.0 - _punta.x) / 70.0, -1.0, 1.0)
	var centro := _punta + Vector2(ARRIBA.x * lado, ARRIBA.y) * crece
	var radio := RADIO * crece
	var hacia := (_punta - centro).normalized()
	var lado_p := hacia.orthogonal() * radio * 0.36
	var base := centro + hacia * radio * 0.74
	var blanco := Color(1, 1, 1, _alfa)
	draw_colored_polygon(PackedVector2Array([base + lado_p + Vector2(0, 5), base - lado_p + Vector2(0, 5), _punta + Vector2(0, 5)]),
		Color(UI.INK, 0.13 * _alfa))  # (su sombra)
	draw_colored_polygon(PackedVector2Array([base + lado_p, base - lado_p, _punta]), blanco)
	burbuja(self, pieza, centro, radio, color, _alfa)
	# la punta: una gota del color, con borde blanco
	draw_circle(_punta, 15.0 * crece, blanco, true, -1.0, true)
	draw_circle(_punta, 10.5 * crece, Color(color, _alfa), true, -1.0, true)


## La burbuja del producto: el botón blanco de la bandeja en chico, con el producto dibujado a color (`dibujo`, una
## pieza de assets/ui como "maq_labial") y una gotita del color elegido. Es el cursor que sigue al dedo mientras se
## pinta (ToolCursor, en makeup.gd) y el de la demostración.
static func burbuja(ci: CanvasItem, dibujo: String, c: Vector2, radio: float, tinte: Color, alfa := 1.0) -> void:
	var lado := radio * 2.0
	var tex := UI.pieza("redondo_blanco")
	if tex != null:
		ci.draw_texture_rect(tex, Rect2(c - Vector2(lado, lado) / 2.0, Vector2(lado, lado)).grow(lado * 0.125), false,
			Color(1, 1, 1, alfa))
	else:
		ci.draw_circle(c, radio, Color(1, 1, 1, alfa), true, -1.0, true)
	UI.draw_pieza(ci, dibujo, c, lado * 0.74, Color(1, 1, 1, alfa))
	var en := c + Vector2(lado, lado) * 0.33
	ci.draw_circle(en, lado * 0.17, Color(1, 1, 1, alfa), true, -1.0, true)
	ci.draw_circle(en, lado * 0.125, Color(tinte, alfa), true, -1.0, true)
	ci.draw_arc(en, lado * 0.125, 0.0, TAU, 28, Color(UI.INK, 0.18 * alfa), 2.0, true)


## Una mancha redonda de borde suave (para el rastro).
func _mancha() -> Texture2D:
	if _suave == null:
		var g := Gradient.new()
		g.offsets = PackedFloat32Array([0.0, 0.55, 1.0])
		g.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0.8), Color(1, 1, 1, 0)])
		var tex := GradientTexture2D.new()
		tex.gradient = g
		tex.fill = GradientTexture2D.FILL_RADIAL
		tex.fill_from = Vector2(0.5, 0.5)
		tex.fill_to = Vector2(1.0, 0.5)
		tex.width = 64
		tex.height = 64
		_suave = tex
	return _suave
