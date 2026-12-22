class_name MakeupElegir
extends Overlay
## Al entrar al Maquillaje se elige a cuál Tiny maquillar: hasta tres, ya vestidas, que van rotando (pedido de
## Ezequiel, 02/12/2026, después de una reunión con Santi: "desactivamos la parte de vestir, pero cuando se ingresa al
## minijuego te hace elegir una de las tiny ya vestidas como variantes (hasta 3, que roten)"). Los conjuntos son los
## de assets/ropa/looks.json (los modelados en 3D) y las tarjetas, sus miniaturas (mini_<id>.png). Salen de una bolsa
## mezclada que dura mientras el juego esté abierto: no se repite ninguno hasta que salieron todos. La bolsa vive en
## Game.recuerdos y no en una `static var` de acá: este script lo carga el menú por adelantado en otro hilo (con el
## Maquillaje) y, con esa variable estática, al cerrar el juego quedaban scripts y texturas sin liberar.

signal elegida(look: String)

const CUANTAS := 3
## El conjunto base de Tiny (su ropa blanca de siempre, con las zapatillas) no se ofrece nunca (Ezequiel, 02/12/2026:
## "Nunca ofrecer el skin base de tiny (ropa blanca)").
const NUNCA := ["deportiva"]

var ofrecidas: Array = []  ## los conjuntos que se ofrecen ahora (ver sortear)
var _info := {}
var _fila: HBoxContainer


func _init() -> void:
	super()
	box.add_theme_constant_override("separation", 30)
	box.add_child(UI.label("¿Con cuál jugamos?", 76, UI.TEXT, 18, Color.WHITE))
	_fila = HBoxContainer.new()
	_fila.alignment = BoxContainer.ALIGNMENT_CENTER
	_fila.add_theme_constant_override("separation", 20)
	box.add_child(_fila)


## Sortea otras tres (o las que haya) y dice cuáles son. `info`: el contenido de looks.json. Se sortea aparte de
## abrir el cartel porque Tiny entra al Maquillaje ya vestida con la primera (nunca con su ropa blanca de siempre).
func sortear(info: Dictionary) -> Array:
	_info = info
	var todas: Array = (info.get("orden", []) as Array).filter(func(id: String) -> bool:
		return id not in NUNCA and Premium.se_ofrece("conjunto", id))
	# Lo premium que todavía no se tiene (ver Premium) va con candado: de las tres, a lo sumo una, y nunca la primera
	# (Tiny entra vestida con la primera).
	var orden: Array = todas.filter(func(id: String) -> bool: return not Premium.bloqueado("conjunto", id))
	var con_candado: Array = todas.filter(func(id: String) -> bool: return Premium.bloqueado("conjunto", id))
	var cuantas := mini(CUANTAS - (1 if not con_candado.is_empty() and orden.size() > 1 else 0), orden.size())
	var salen: Array = []
	if Game.args.has("shot"):  # (en las pruebas, siempre las primeras)
		salen = orden.slice(0, cuantas)
	else:
		var bolsa: Array = Game.recuerdos.get_or_add("maquillaje_tinys", [])
		var vueltas := 0
		while salen.size() < cuantas and vueltas < 40:
			vueltas += 1
			if bolsa.is_empty():
				bolsa.assign(orden)
				bolsa.shuffle()
			var id: String = bolsa.pop_back()
			if id in salen:  # (la bolsa se volvió a llenar a mitad de camino: esa ya salió recién)
				bolsa.push_front(id)
			elif id in orden:
				salen.append(id)
	if not con_candado.is_empty() and salen.size() < CUANTAS:
		salen.append(con_candado[0] if Game.args.has("shot") else con_candado.pick_random())
	ofrecidas = salen
	return ofrecidas


## Abre el cartel con las sorteadas.
func abrir() -> void:
	for c in _fila.get_children():
		_fila.remove_child(c)
		c.queue_free()
	for k in ofrecidas.size():
		var id: String = ofrecidas[k]
		var carta := Carta.new()
		carta.tex = load("res://assets/ropa/mini_%s.png" % id)
		carta.fondo = Color(String((_info.get("looks", {}) as Dictionary).get(id, {}).get("color", "e9dcff")))
		carta.candado = Premium.bloqueado("conjunto", id)
		carta.pressed.connect(func() -> void:
			if Premium.bloqueado("conjunto", id):  # con candado: el cartel del pase (si se compra, se le va el candado)
				Premium.ofrecer(get_parent() as Control, func(_compro: bool) -> void:
					carta.candado = Premium.bloqueado("conjunto", id))
				return
			close()
			elegida.emit(id))
		_fila.add_child(carta)
		carta.aparecer(0.2 + 0.1 * k)
	open()


## Una Tiny para elegir: una ficha blanca con el color de su conjunto adentro y ella de cuerpo entero.
class Carta extends Button:
	var tex: Texture2D
	var fondo := Color("e9dcff")
	var candado := false:  ## premium que todavía no se tiene
		set(v):
			candado = v
			queue_redraw()

	func _init() -> void:
		flat = true
		focus_mode = FOCUS_NONE
		custom_minimum_size = Vector2(268, 500)
		pressed.connect(func() -> void: Sfx.play("pop"))

	func aparecer(espera: float) -> void:
		pivot_offset = custom_minimum_size / 2.0
		scale = Vector2.ZERO
		var tw := create_tween()
		tw.tween_interval(espera)
		tw.tween_property(self, "scale", Vector2.ONE, 0.32).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

	func _draw() -> void:
		var abajo := get_draw_mode() in [DRAW_PRESSED, DRAW_HOVER_PRESSED]
		var tinte := Color(0.9, 0.9, 0.93) if abajo else Color.WHITE
		draw_style_box(UI.ficha("blanco", tinte, true), Rect2(Vector2.ZERO, size))
		var dentro := StyleBoxFlat.new()
		dentro.bg_color = fondo.lerp(Color.WHITE, 0.45) * tinte
		dentro.set_corner_radius_all(34)
		var area := Rect2(Vector2(16, 16), size - Vector2(32, 34))
		draw_style_box(dentro, area)
		if tex != null:
			var lugar := area.grow(-12.0)
			var k := minf(lugar.size.x / tex.get_width(), lugar.size.y / tex.get_height())
			var sz := Vector2(tex.get_width(), tex.get_height()) * k
			draw_texture_rect(tex, Rect2(lugar.get_center() - sz / 2.0, sz), false, tinte)
		if candado:
			UI.draw_pieza(self, "candado", Vector2(size.x - 56.0, 60.0), 104.0)
