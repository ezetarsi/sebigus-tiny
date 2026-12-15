class_name MakeupDesafio
extends Control
## Los desafíos del Maquillaje: "Copiá el look". Pedido de Ezequiel (02/12/2026): "proponemos objetivos de juego para
## el juego de maquillaje. Que se pueda elegir "Libre" u "Objetivos con tiempo" como competencias o torneos de
## maquillaje donde hay objetivos de colores y cosas". Al entrar al Maquillaje se elige Libre (como siempre) o un
## desafío de cuatro dificultades. En un desafío, arriba aparece el pedido: una fila de fichitas, una por objetivo
## (los labios de tal color, la sombra, el rubor, el delineador o la máscara, el pelo, un accesorio, un sticker, un
## conjunto de ropa), y debajo una barrita de tiempo. Cada fichita se tilda sola cuando su objetivo está cumplido
## (y se destilda si se deshace). Termina al acabarse el tiempo o al tocar "lista": no se pierde nada, se puntúa lo
## que se llegó a hacer (100 por objetivo y, con todos cumplidos, 5 por cada segundo que sobró) y salen de una a
## tres estrellas. En Experta el pedido se muestra unos segundos y se esconde: hay que hacerlo de memoria.
## El reloj a la vista es una excepción a "sin reloj" que pidió Ezequiel ("Objetivos con tiempo"); va como una
## barrita, sin números. El mejor puntaje de cada dificultad queda en user://maquillaje.cfg.
## El Maquillaje (makeup.gd) lleva la cuenta de qué color tiene cada zona, los stickers pegados, los accesorios y la
## ropa; acá solo se le pregunta.

signal modo_elegido(nivel: int)  ## LIBRE o la dificultad (0 a 3)
signal terminado                 ## se acabó el tiempo o se tocó "lista": ya están el puntaje y las estrellas

const LIBRE := -1
## "pedido": un objetivo por renglón, sorteado entre los que dice (una zona, "accesorio", "sticker" o "ropa").
## "memoria": segundos que se muestra el pedido antes de esconderlo.
const NIVELES := [
	{"name": "Fácil", "color": UI.TURQ, "segundos": 75.0, "pedido": [["labios", "rubor"], ["accesorio", "sticker"]]},
	{"name": "Medio", "color": UI.PINK, "segundos": 95.0,
		"pedido": [["labios"], ["sombra"], ["rubor", "tiza"], ["accesorio", "sticker"]]},
	{"name": "Difícil", "color": UI.VIOLET, "segundos": 120.0,
		"pedido": [["labios"], ["sombra"], ["delineador", "mascara"], ["rubor"], ["tiza"], ["accesorio", "sticker"]]},
	{"name": "Experta", "color": UI.LILAC, "segundos": 120.0, "memoria": 8.0,
		"pedido": [["labios"], ["sombra"], ["delineador", "mascara"], ["rubor", "tiza"], ["sticker"], ["accesorio"]]},
]
## Qué parte de cada zona tiene que quedar del color pedido (el pelo es grande: alcanza con unas buenas mechas).
const PARTE := {"labios": 0.6, "sombra": 0.6, "rubor": 0.55, "delineador": 0.6, "mascara": 0.6, "tiza": 0.4}
const PARECIDO := 0.2          ## dos colores de una paleta más cerca que esto cuentan como el mismo (no es un examen de vista)
const PUNTOS_OBJETIVO := 100
const PUNTOS_SEGUNDO := 5      ## por cada segundo que sobra, si se cumplió todo
const TRES_ESTRELLAS := 0.3    ## parte del tiempo que tiene que sobrar para la tercera estrella
const RECORDS := "user://maquillaje.cfg"
const ALTO := 232.0            ## lo que ocupan el pedido y el tiempo debajo de la barra de arriba
const CHIP := 150.0

var maq                           ## el Maquillaje (makeup.gd; sin tipo: ese script no tiene nombre de clase)
var nivel := LIBRE
var pedido: Array[Dictionary] = []
var corriendo := false            ## el tiempo corre
var tiempo := 0.0                 ## segundos que quedan
var total := 1.0
var puntos := 0
var estrellas := 0
var cumplidos := 0
var modos: Overlay                ## el cartel de Libre o Desafíos

var _fila: HBoxContainer
var _chips: Array[Chip] = []
var _barra: Barra
var _fin: PanelContainer
var _tapon: Control               # no deja tocar la bandeja ni a Tiny mientras se ven los resultados
var _fin_estrellas: Estrellas
var _fin_puntos: Label
var _fin_record: Label
var _fin_sigue: IconButton
var _fichas: Array[Button] = []
var _records := ConfigFile.new()
var _revisa := 0.0
var _oculto := false              # (Experta) el pedido ya se escondió
var _vez := 0                     # para que un pedido viejo que se iba a esconder no esconda el nuevo


func _init(maquillaje) -> void:
	maq = maquillaje
	mouse_filter = MOUSE_FILTER_IGNORE
	_records.load(RECORDS)  # (si todavía no existe, queda vacío)


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_fila = HBoxContainer.new()
	_fila.alignment = BoxContainer.ALIGNMENT_CENTER
	_fila.add_theme_constant_override("separation", 14)
	_fila.mouse_filter = MOUSE_FILTER_IGNORE
	_fila.set_anchors_and_offsets_preset(PRESET_TOP_WIDE)
	_fila.offset_top = maq.TOP_BAR
	_fila.offset_bottom = maq.TOP_BAR + CHIP
	_fila.visible = false
	add_child(_fila)
	_barra = Barra.new()
	_barra.set_anchors_and_offsets_preset(PRESET_CENTER_TOP)
	_barra.offset_left = -390
	_barra.offset_right = 390
	_barra.offset_top = maq.TOP_BAR + CHIP + 10
	_barra.offset_bottom = maq.TOP_BAR + CHIP + 10 + 60
	_barra.visible = false
	add_child(_barra)
	_build_fin()
	_build_modos()


# ------------------------------------------------------------------------------------------------ elegir cómo jugar

func _build_modos() -> void:
	modos = Overlay.new()
	add_child(modos)
	modos.box.add_theme_constant_override("separation", 26)
	modos.box.add_child(UI.label("¿Cómo jugamos?", 76, UI.TEXT, 18, Color.WHITE))
	var libre := UI.level_tile("Libre", UI.PINK, UI.pieza("icono_brillos"), Vector2(878, 300))
	libre.pressed.connect(_elegir.bind(LIBRE))
	modos.box.add_child(libre)
	var titulo := HBoxContainer.new()
	titulo.alignment = BoxContainer.ALIGNMENT_CENTER
	titulo.add_theme_constant_override("separation", 16)
	var reloj := TextureRect.new()
	reloj.texture = UI.pieza("reloj")
	reloj.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	reloj.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	reloj.custom_minimum_size = Vector2(84, 84)
	titulo.add_child(reloj)
	titulo.add_child(UI.label("Desafíos", 64, UI.TEXT, 16, Color.WHITE))
	modos.box.add_child(titulo)
	var grid := UI.level_grid()
	for n in NIVELES.size():
		var lv: Dictionary = NIVELES[n]
		var dibujo := DibujoNivel.new()
		dibujo.cuantos = (lv.pedido as Array).size()
		dibujo.memoria = lv.has("memoria")
		var b := UI.level_tile(lv.name, lv.color, dibujo)
		b.pressed.connect(_elegir.bind(n))
		grid.add_child(b)
		_fichas.append(b)
	modos.box.add_child(grid)


## Abre el cartel de Libre o Desafíos (con el mejor puntaje de cada dificultad).
func abrir_modos() -> void:
	for n in _fichas.size():
		var mejor := int(_records.get_value("records", "puntos_%d" % n, 0))
		UI.insignia(_fichas[n], "corona", str(mejor) if mejor > 0 else "")
	_fin.visible = false
	_tapon.visible = false
	corriendo = false  # (con el cartel abierto el tiempo no corre: de acá se sale eligiendo cómo jugar)
	modos.open()


func _elegir(n: int) -> void:
	modos.close()
	modo_elegido.emit(n)


# ------------------------------------------------------------------------------------------------------- el desafío

## Empieza un desafío de esa dificultad, con un pedido nuevo (lo llama el Maquillaje, que antes deja a Tiny sin nada).
func empezar(n: int) -> void:
	nivel = clampi(n, 0, NIVELES.size() - 1)
	_vez += 1
	var lv: Dictionary = NIVELES[nivel]
	var rng := RandomNumberGenerator.new()
	if Game.args.has("shot"):  # (en las pruebas el pedido de cada dificultad es siempre el mismo)
		rng.seed = 20261202 + nivel
	else:
		rng.randomize()
	_armar_pedido(lv, rng)
	for c in _chips:
		c.queue_free()
	_chips.clear()
	for o in pedido:
		var c := Chip.new()
		c.objetivo = o
		_fila.add_child(c)
		_chips.append(c)
	_fila.visible = true
	_barra.visible = true
	_fin.visible = false
	_tapon.visible = false
	total = float(lv.segundos)
	tiempo = total
	_barra.parte = 1.0
	puntos = 0
	estrellas = 0
	cumplidos = 0
	_oculto = false
	var memoria := float(lv.get("memoria", 0.0))
	corriendo = memoria <= 0.0
	if memoria > 0.0:  # se mira el pedido unos segundos, se esconde y recién ahí corre el tiempo
		var vez := _vez
		get_tree().create_timer(memoria).timeout.connect(func() -> void:
			if vez == _vez and nivel >= 0 and not _fin.visible:
				_oculto = true
				for c in _chips:
					c.oculto = true
				corriendo = true
				Sfx.play("flip"))
	# las fichitas del pedido aparecen de a una
	for k in _chips.size():
		var c := _chips[k]
		c.pivot_offset = Vector2(CHIP, CHIP) / 2.0
		c.scale = Vector2.ZERO
		var tw := c.create_tween()
		tw.tween_interval(0.25 + 0.12 * k)
		tw.tween_property(c, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## Deja de haber desafío (se eligió Libre).
func detener() -> void:
	nivel = LIBRE
	_vez += 1
	corriendo = false
	_fila.visible = false
	_barra.visible = false
	_fin.visible = false
	_tapon.visible = false


func _armar_pedido(lv: Dictionary, rng: RandomNumberGenerator) -> void:
	pedido.clear()
	var looks: Array = (load(maq.ROPA + "looks.json").data as Dictionary).get("orden", [])
	var tools: Array = maq.TOOLS
	for opciones: Array in lv.pedido:
		var que: String = opciones[rng.randi() % opciones.size()]
		if que == "ropa" and looks.is_empty():
			que = "accesorio"
		match que:
			"accesorio":
				pedido.append({"tipo": "accesorio", "item": AccessoryArt.IDS[rng.randi() % AccessoryArt.IDS.size()]})
			"sticker":
				var items: Array = []
				for t: Dictionary in tools:
					if t.id == "stickers":
						items = t.items
				pedido.append({"tipo": "sticker", "item": items[rng.randi() % items.size()]})
			"ropa":
				pedido.append({"tipo": "ropa", "look": looks[rng.randi() % looks.size()]})
			_:
				for k in tools.size():
					var t: Dictionary = tools[k]
					if String(t.get("zona", "")) != que:
						continue
					var idx := rng.randi() % (t.colors as Array).size()
					var color := Color(String(t.colors[idx]))
					# (los colores casi iguales de la paleta también valen)
					var valen: Array[int] = []
					for j in (t.colors as Array).size():
						var otro := Color(String(t.colors[j]))
						if Vector3(otro.r - color.r, otro.g - color.g, otro.b - color.b).length() < PARECIDO:
							valen.append(j)
					pedido.append({"tipo": "zona", "zona": que, "tool": k, "id": t.id, "idx": idx, "color": color, "valen": valen})


## ¿Está cumplido ese objetivo ahora?
func cumple(o: Dictionary) -> bool:
	match String(o.tipo):
		"zona":
			var parte := 0.0
			for j: int in o.valen:
				parte += maq.parte_con_color(o.zona, j)
			return parte >= float(PARTE[o.zona])
		"accesorio":
			return maq.accessories.has(o.item) and (maq.accessories[o.item] as Node3D).visible
		"sticker":
			return int((maq.stickers_n as Dictionary).get(o.item, 0)) > 0
		"ropa":
			return String(maq.look) == String(o.look)
	return false


func _process(delta: float) -> void:
	if nivel < 0 or _fin.visible:
		return
	_revisa -= delta
	if _revisa <= 0.0:
		_revisa = 0.2
		_revisar()
	if corriendo:
		tiempo = maxf(tiempo - delta, 0.0)
		_barra.parte = tiempo / total
		if tiempo <= 0.0:
			terminar()


## Tilda (o destilda) cada fichita según cómo está Tiny ahora. Devuelve cuántos objetivos están cumplidos.
func _revisar() -> int:
	var n := 0
	for k in pedido.size():
		var ok := cumple(pedido[k])
		if ok:
			n += 1
		if ok != _chips[k].hecho:
			_chips[k].hecho = ok
			if ok:
				Sfx.play("match")
				Fx.burst(maq, _chips[k].global_position + Vector2(CHIP, CHIP) / 2.0)
				_chips[k].saltar()
	return n


## Termina el desafío: cuenta lo cumplido, da el puntaje y las estrellas, guarda el récord y muestra el resultado.
func terminar() -> void:
	if nivel < 0 or _fin.visible:
		return
	corriendo = false
	cumplidos = _revisar()
	var todo := cumplidos == pedido.size()
	puntos = cumplidos * PUNTOS_OBJETIVO + (int(ceilf(tiempo)) * PUNTOS_SEGUNDO if todo else 0)
	estrellas = 0
	if cumplidos > 0:
		estrellas = 1 + int(todo) + int(todo and tiempo >= total * TRES_ESTRELLAS)
	for c in _chips:  # (en Experta, al final se ve qué se pedía)
		c.oculto = false
	var antes := int(_records.get_value("records", "puntos_%d" % nivel, 0))
	var supera := puntos > antes
	if supera or estrellas > int(_records.get_value("records", "estrellas_%d" % nivel, 0)):
		_records.set_value("records", "puntos_%d" % nivel, maxi(puntos, antes))
		_records.set_value("records", "estrellas_%d" % nivel,
			maxi(estrellas, int(_records.get_value("records", "estrellas_%d" % nivel, 0))))
		if not Game.args.has("shot") and not Game.args.has("autoplay"):  # (las pruebas no dejan récords)
			_records.save(RECORDS)
	_fin_estrellas.mostrar(estrellas)
	_fin_puntos.text = str(puntos)
	_fin_record.text = str(maxi(puntos, antes))
	_fin_sigue.visible = nivel < NIVELES.size() - 1
	_tapon.visible = true
	_fin.visible = true
	_fin.pivot_offset = _fin.size / 2.0
	_fin.scale = Vector2(0.7, 0.7)
	_fin.modulate.a = 0.0
	var tw := _fin.create_tween().set_parallel()
	tw.tween_property(_fin, "modulate:a", 1.0, 0.15)
	tw.tween_property(_fin, "scale", Vector2.ONE, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	if OS.is_debug_build():
		print("desafío: nivel ", nivel, " · cumplidos ", cumplidos, " de ", pedido.size(), " · sobran ", snappedf(tiempo, 0.1),
			" s de ", total, " · puntos ", puntos, " · estrellas ", estrellas, " · récord ", _fin_record.text)
	terminado.emit()


## Para las pruebas: el pedido, en una línea.
func describir() -> String:
	var partes: Array[String] = []
	for o in pedido:
		match String(o.tipo):
			"zona":
				partes.append("%s %s" % [o.zona, (o.color as Color).to_html(false)])
			"ropa":
				partes.append("ropa " + String(o.look))
			_:
				partes.append("%s %s" % [o.tipo, o.item])
	return ", ".join(partes)


# ---------------------------------------------------------------------------------------------------- el resultado

## El resultado: una ficha blanca apoyada arriba de la bandeja (Tiny se sigue viendo, con su look): las estrellas,
## los puntos, el récord y los botones de siempre (repetir, el que sigue y elegir de nuevo).
func _build_fin() -> void:
	_tapon = Control.new()
	_tapon.mouse_filter = MOUSE_FILTER_STOP
	_tapon.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_tapon.offset_top = maq.TOP_BAR
	_tapon.visible = false
	add_child(_tapon)
	_fin = PanelContainer.new()
	_fin.add_theme_stylebox_override("panel", Overlay.cartel(44))
	_fin.set_anchors_and_offsets_preset(PRESET_CENTER_BOTTOM)
	_fin.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_fin.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_fin.offset_bottom = -(MakeupTray.FOLDED_H + 40.0)
	_fin.visible = false
	add_child(_fin)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 18)
	_fin.add_child(box)
	_fin_estrellas = Estrellas.new()
	_fin_estrellas.custom_minimum_size = Vector2(620, 190)
	box.add_child(_fin_estrellas)
	var fila := HBoxContainer.new()
	fila.alignment = BoxContainer.ALIGNMENT_CENTER
	fila.add_theme_constant_override("separation", 22)
	box.add_child(fila)
	_fin_puntos = UI.label("0", 110, UI.TEXT, 22, Color.WHITE)
	fila.add_child(_fin_puntos)
	var sep := Control.new()
	sep.custom_minimum_size = Vector2(30, 0)
	fila.add_child(sep)
	var corona := TextureRect.new()
	corona.texture = UI.pieza("corona")
	corona.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	corona.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	corona.custom_minimum_size = Vector2(96, 96)
	fila.add_child(corona)
	_fin_record = UI.label("0", 70, UI.TEXT, 16, Color.WHITE)
	fila.add_child(_fin_record)
	var botones := HBoxContainer.new()
	botones.alignment = BoxContainer.ALIGNMENT_CENTER
	botones.add_theme_constant_override("separation", 44)
	box.add_child(botones)
	var otra := IconButton.make("replay", UI.TURQ, 170)
	otra.pressed.connect(func() -> void: modo_elegido.emit(nivel))
	botones.add_child(otra)
	_fin_sigue = IconButton.make("next", UI.GREEN, 170)
	_fin_sigue.pressed.connect(func() -> void: modo_elegido.emit(nivel + 1))
	botones.add_child(_fin_sigue)
	var elegir := IconButton.make("grid", UI.PINK, 170)
	elegir.pressed.connect(abrir_modos)
	botones.add_child(elegir)


# ---------------------------------------------------------------------------------------------------------- piezas

## Una fichita del pedido: una pastilla del color pedido con el ícono del producto, o el accesorio, el sticker o el
## conjunto de ropa; tildada cuando está cumplida. `oculto` (Experta): un signo de pregunta hasta que se cumple.
class Chip extends Control:
	var objetivo := {}
	var hecho := false:
		set(v):
			hecho = v
			queue_redraw()
	var oculto := false:
		set(v):
			oculto = v
			queue_redraw()
	var _mini: Texture2D

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		custom_minimum_size = Vector2(MakeupDesafio.CHIP, MakeupDesafio.CHIP)

	func saltar() -> void:
		pivot_offset = size / 2.0
		var tw := create_tween()
		tw.tween_property(self, "scale", Vector2(1.22, 1.22), 0.1)
		tw.tween_property(self, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

	func _draw() -> void:
		var c := size / 2.0
		var lado := minf(size.x, size.y) * 0.9
		var r := lado / 2.0
		var cuadro := Rect2(c - Vector2(r, r), Vector2(lado, lado))
		if oculto and not hecho:
			IconButton.draw_base(self, UI.pieza("redondo_lila"), cuadro)
			var font := get_theme_default_font()
			draw_string_outline(font, Vector2(0, c.y + 34.0), "?", HORIZONTAL_ALIGNMENT_CENTER, size.x, 96, 14, UI.tono(UI.LILAC))
			draw_string(font, Vector2(0, c.y + 34.0), "?", HORIZONTAL_ALIGNMENT_CENTER, size.x, 96, Color.WHITE)
			return
		match String(objetivo.get("tipo", "")):
			"zona":
				IconButton.draw_base(self, UI.pieza("pastilla_base"), cuadro)
				draw_circle(c, r * 0.9, objetivo.color, true, -1.0, true)
				IconButton.draw_base(self, UI.pieza("pastilla_brillo"), cuadro)
				IconButton.draw_blanco(self, String(objetivo.id), c, lado * 0.92)
			"accesorio":
				IconButton.draw_base(self, UI.pieza("pastilla_base"), cuadro)
				var a: float = AccessoryArt.ASPECT[objetivo.item]
				var half := Vector2(r * 0.74, r * 0.74 * a)
				AccessoryArt.draw(self, objetivo.item, Rect2(c - half, half * 2.0))
			"sticker":
				IconButton.draw_base(self, UI.pieza("pastilla_base"), cuadro)
				Doodles.draw(self, objetivo.item, c, r * 0.56)
			"ropa":
				draw_style_box(UI.ficha("turquesa", Color.WHITE, true), Rect2(Vector2(14, 0), size - Vector2(28, 0)))
				if _mini == null:
					_mini = load("res://assets/ropa/mini_%s.png" % objetivo.look)
				var area := Rect2(Vector2(26, 10), size - Vector2(52, 22))
				var k := minf(area.size.x / _mini.get_width(), area.size.y / _mini.get_height())
				var sz := Vector2(_mini.get_width(), _mini.get_height()) * k
				draw_texture_rect(_mini, Rect2(area.get_center() - sz / 2.0, sz), false)
		if hecho:
			var en := Vector2(size.x - 34.0, size.y - 34.0)
			IconButton.draw_base(self, UI.pieza("redondo_verde"), Rect2(en - Vector2(31, 31), Vector2(62, 62)))
			IconButton.draw_blanco(self, "ok", en, 62.0)


## La barrita del tiempo: se vacía de derecha a izquierda y va pasando del turquesa al rosa. Sin números.
class Barra extends Control:
	var parte := 1.0:
		set(v):
			parte = v
			queue_redraw()

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var alto := 40.0
		var x0 := 70.0
		var pista := Rect2(x0, (size.y - alto) / 2.0, size.x - x0, alto)
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color("fffaff")
		sb.set_corner_radius_all(int(alto / 2.0))
		sb.border_color = Color.WHITE
		sb.set_border_width_all(5)
		sb.shadow_color = Color(UI.VIOLET, 0.3)
		sb.shadow_size = 8
		sb.shadow_offset = Vector2(0, 4)
		draw_style_box(sb, pista)
		var dentro := pista.grow(-8.0)
		if parte > 0.01:
			var lleno := StyleBoxFlat.new()
			lleno.bg_color = UI.PINK.lerp(UI.TURQ, smoothstep(0.15, 0.6, parte))
			lleno.set_corner_radius_all(int(dentro.size.y / 2.0))
			draw_style_box(lleno, Rect2(dentro.position, Vector2(maxf(dentro.size.x * parte, dentro.size.y), dentro.size.y)))
			# el brillo de arriba, como en las fichas
			var luz := StyleBoxFlat.new()
			luz.bg_color = Color(1, 1, 1, 0.4)
			luz.set_corner_radius_all(4)
			draw_style_box(luz, Rect2(dentro.position + Vector2(12, 4), Vector2(maxf(dentro.size.x * parte - 24.0, 2.0), 6)))
		# el reloj, latiendo cuando queda poco
		var late := 1.0 + (0.12 * absf(sin(Time.get_ticks_msec() / 160.0)) if parte < 0.2 and parte > 0.0 else 0.0)
		var lado := 78.0 * late
		var c := Vector2(36.0, size.y / 2.0)
		IconButton.draw_base(self, UI.pieza("redondo_violeta"), Rect2(c - Vector2(lado, lado) / 2.0, Vector2(lado, lado)))
		IconButton.draw_blanco(self, "reloj", c, lado)


## Las tres estrellas del resultado: aparecen de a una, con un saltito.
class Estrellas extends Control:
	var _llenas := 0
	var _escala := [0.0, 0.0, 0.0]

	func _init() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func mostrar(llenas: int) -> void:
		_llenas = llenas
		_escala = [0.0, 0.0, 0.0]
		for k in 3:
			var tw := create_tween()
			tw.tween_interval(0.3 + 0.28 * k)
			if k < llenas:
				tw.tween_callback(Sfx.play.bind("brillo"))
			tw.tween_method(func(v: float) -> void:
				_escala[k] = v
				queue_redraw(), 0.0, 1.0, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)

	func _draw() -> void:
		for k in 3:
			var lado := (190.0 if k == 1 else 160.0) * float(_escala[k])
			var c := Vector2(size.x / 2.0 + (k - 1) * 196.0, size.y / 2.0 + (0.0 if k == 1 else 18.0))
			UI.draw_pieza(self, "estrella_g" if k < _llenas else "estrella_vacia_g", c, lado)


## El dibujo de la ficha de cada dificultad: tantas pastillas como objetivos (en Experta, una con signo de pregunta).
class DibujoNivel extends Control:
	const TONOS := [Color("ff4f9a"), Color("b06cff"), Color("41c9ff"), Color("ffd23f"), Color("2fe0c0"), Color("ff7f50")]
	var cuantos := 2
	var memoria := false

	func _draw() -> void:
		var cols := 2 if cuantos == 4 else mini(cuantos, 3)
		var filas := int(ceilf(float(cuantos) / cols))
		var lado := minf(size.x / (cols + 0.2), size.y / (filas + 0.1)) * 0.96
		var x0 := size.x / 2.0 - lado * (cols - 1) / 2.0
		var y0 := size.y / 2.0 - lado * (filas - 1) / 2.0
		for k in cuantos:
			var c := Vector2(x0 + lado * (k % cols), y0 + lado * floorf(float(k) / cols))
			var cuadro := Rect2(c - Vector2(lado, lado) * 0.45, Vector2(lado, lado) * 0.9)
			IconButton.draw_base(self, UI.pieza("pastilla_base"), cuadro)
			if memoria and k == cuantos - 1:
				draw_circle(c, lado * 0.4, Color("d9c2f7"), true, -1.0, true)
				var font := get_theme_default_font()
				draw_string(font, Vector2(c.x - lado, c.y + lado * 0.2), "?", HORIZONTAL_ALIGNMENT_CENTER, lado * 2.0,
					int(lado * 0.56), Color.WHITE)
			else:
				draw_circle(c, lado * 0.4, TONOS[k % TONOS.size()], true, -1.0, true)
			IconButton.draw_base(self, UI.pieza("pastilla_brillo"), cuadro)
