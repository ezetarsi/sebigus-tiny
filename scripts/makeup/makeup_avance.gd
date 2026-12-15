class_name MakeupAvance
extends Control
## El avance del objetivo que toca en el maquillaje guiado (pedido de Ezequiel, 09/12/2026: "pongamos algún % de
## completado en los objetivos de maquillaje"). Va arriba al medio, entre los botones de la barra: el producto que
## toca dentro de un aro que se va llenando a medida que se pinta, y abajo el número. Al llegar a 100 el aro pasa a
## verde y aparece un tilde; un momento después cambia al producto que sigue y vuelve a 0.
## Lo maneja makeup.gd: mostrar(pieza) al cambiar de objetivo y poner(parte) cada vez que cambia lo pintado.

const LADO := 150.0      ## el círculo del producto (como los botones de la barra)
const ARRIBA := 20.0     ## del borde de arriba del control al círculo

var dibujo := ""         ## la pieza del producto (assets/ui/maq_<id>.png)
var parte := 0.0         ## hacia dónde va el aro (0 a 1)
var _vista := 0.0        # lo que muestra (se acerca de a poco)
var _listo := 0.0        # de 0 a 1 al llegar a 100: el aro pasa a verde y aparece el tilde
var _numero: Label


func _init() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	_numero = UI.label("0%", 50, UI.TEXT, 0)
	_numero.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(_numero)
	set_process(false)


func _ready() -> void:
	_acomodar()
	resized.connect(_acomodar)


func _acomodar() -> void:
	_numero.size = Vector2(150, 62)
	_numero.position = Vector2(size.x / 2.0 - 75.0, ARRIBA + LADO - 12.0)
	pivot_offset = Vector2(size.x / 2.0, ARRIBA + LADO / 2.0)


## Cambia de objetivo: el producto nuevo, desde 0, con un saltito.
func mostrar(pieza: String) -> void:
	var cambia := pieza != dibujo
	dibujo = pieza
	parte = 0.0
	_vista = 0.0
	_listo = 0.0
	_numero.text = "0%"
	queue_redraw()
	if cambia and is_inside_tree() and visible:
		scale = Vector2(0.7, 0.7)
		var tw := create_tween()
		tw.tween_property(self, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## Cuánto va del objetivo (de 0 a 1; con 1, cumplido).
func poner(v: float) -> void:
	v = clampf(v, 0.0, 1.0)
	if is_equal_approx(v, parte) and not is_processing():
		return
	parte = v
	set_process(true)


func _process(delta: float) -> void:
	# (sube rápido y baja más rápido todavía: con la goma o al empezar de nuevo no queda un número viejo a la vista)
	_vista = move_toward(_vista, parte, delta * (1.4 if parte > _vista else 3.0))
	_listo = move_toward(_listo, 1.0 if parte >= 1.0 and _vista >= 0.999 else 0.0, delta * 4.0)
	# (el 100 recién cuando el objetivo está cumplido: mientras tanto, hasta 99)
	_numero.text = "%d%%" % (100 if parte >= 1.0 and _vista >= 0.999 else mini(int(_vista * 100.0), 99))
	queue_redraw()
	if is_equal_approx(_vista, parte) and (_listo <= 0.0 or _listo >= 1.0):
		set_process(false)


func _draw() -> void:
	var c := Vector2(size.x / 2.0, ARRIBA + LADO / 2.0)
	var r := LADO / 2.0
	# el aro: la pista y, encima, lo que va (arranca arriba y gira como un reloj)
	var radio := r + 13.0
	draw_arc(c, radio, 0.0, TAU, 72, Color(UI.VIOLET, 0.18), 32.0, true)
	draw_arc(c, radio, 0.0, TAU, 72, Color.WHITE, 26.0, true)
	draw_arc(c, radio, 0.0, TAU, 72, Color(UI.LILAC, 0.32), 18.0, true)
	var color := UI.PINK.lerp(UI.GREEN, _listo)
	if _vista > 0.004:
		var hasta := -PI / 2.0 + TAU * _vista
		draw_arc(c, radio, -PI / 2.0, hasta, 72, color, 18.0, true)
		draw_circle(c + Vector2(0.0, -radio), 9.0, color, true, -1.0, true)  # las puntas, redondas
		draw_circle(c + Vector2.from_angle(hasta) * radio, 9.0, color, true, -1.0, true)
	# el producto, en un botón blanco como los de la bandeja
	IconButton.draw_base(self, UI.pieza("redondo_blanco"), Rect2(c - Vector2(r, r), Vector2(LADO, LADO)))
	var tex := UI.pieza(dibujo) if dibujo != "" else null
	if tex != null:
		var lado := LADO * 0.74
		draw_texture_rect(tex, Rect2(c - Vector2(lado, lado) / 2.0, Vector2(lado, lado)), false)
	# el tilde, al cumplirse
	if _listo > 0.01:
		var lado_t := LADO * 0.42 * _listo
		var en := c + Vector2(r * 0.8, -r * 0.8)
		IconButton.draw_base(self, UI.pieza("redondo_verde"), Rect2(en - Vector2(lado_t, lado_t) / 2.0, Vector2(lado_t, lado_t)))
		IconButton.draw_blanco(self, "ok", en, lado_t)
	# la pastilla del número (el número es un Label hijo: se dibuja encima)
	var pastilla := StyleBoxFlat.new()
	pastilla.bg_color = Color.WHITE
	pastilla.set_corner_radius_all(31)
	pastilla.shadow_color = Color(UI.VIOLET, 0.3)
	pastilla.shadow_size = 8
	pastilla.shadow_offset = Vector2(0, 4)
	draw_style_box(pastilla, Rect2(_numero.position, _numero.size))
