extends Control
## Home: el diseño de Diseño (RECURSOS WEB/PAGINA INICIO.jpg) separado en capas que se mueven todo el
## tiempo, suave. Las capas las arma tools/home_layers.py en assets/home/ (home.json dice dónde va cada
## una, en px del diseño). Brillitos chiquitos que titilan (sin reflejos); el logo flota; el lema ondula;
## Tiny respira y se balancea; el corazón late y los rayitos laten; las miniaturas flotan y su ícono se
## mueve aparte; la casita saluda y el engranaje gira (abre los ajustes: el volumen de la música y de los sonidos).

const DIR := "res://assets/home/"
## miniatura -> pantalla del juego ("" = todavía no está)
const GAMES := {"memotest": "memotest", "puzzle": "puzzle", "makeup": "makeup", "runner": "carrera"}
const VOICES := {"memotest": "memotest", "puzzle": "rompecabezas"}

var lay: Dictionary
var s := 1.0                ## px de pantalla por px del diseño
var origin := Vector2.ZERO  ## dónde queda el (0, 0) del diseño en la pantalla
var _t := 0.0
var _anim: Array[Dictionary] = []  ## capas que se mueven: nodo, lugar en el diseño y movimiento
var _fondo: TextureRect
var _plataforma: TextureRect
var _twinkles: Array[Twinkle] = []
var _settings: Overlay
var _records: RecordsPanel
## El trofeo (abre "mis récords"): no está en el diseño de Diseño; va al lado del engranaje, del mismo tamaño, con las
## piezas de la interfaz (px del diseño).
const TROFEO := {"x": 1255, "y": 108, "w": 250, "h": 250}
## La corona (abre el cartel del pase premium: ver Premium): al lado de la casita, como el trofeo del engranaje. Solo
## aparece si hay tienda (o si ya se compró).
const CORONA := {"x": 405, "y": 108, "w": 250, "h": 250}
## El álbum de figuritas (ver Recompensas y AlbumPanel): flota a la izquierda de Tiny, debajo del corazón. Con un
## sobre para abrir es el sobre, que se hamaca; sin sobres, el libro.
const REGALO := {"x": 20, "y": 1948, "w": 430, "h": 430}
var _album: AlbumPanel
var _regalo: Regalo
var _shake := {}  ## botón -> segundos que le quedan de "temblor" (la Carrera todavía no está)
## Las previews de los juegos (desde el 22/12/2026; Ezequiel: "Mejorar menus (sobre todo el principal) que tengan
## previews de los juegos" y, a mi pregunta de cómo: "Videos cortos"). Cada tarjeta muestra adentro un video corto del
## juego andando, que se repite (assets/home/previews/<juego>.ogv, Ogg Theora de 380 x 304 sin sonido: ver
## tools/video/preview_cuadros.py), debajo del vidrio de la tarjeta (preview.gdshader); el ícono de Diseño pasa a ser
## una insignia en la esquina. Sin el archivo, la tarjeta queda como siempre. Prueba: --sin=previews.
const PREVIEWS := "res://assets/home/previews/"
const VIDEO := Rect2(0.068, 0.07, 0.862, 0.84)       ## dónde va el video dentro de la tarjeta (partes de su ancho y alto)
const INSIGNIA := {"tam": 0.42, "x": 0.15, "y": 0.16}  ## el ícono como insignia: tamaño y dónde queda su centro en la tarjeta (arriba a la izquierda: es donde menos tapa)
var _videos: Array[Dictionary] = []                  ## video y tarjeta


func _ready() -> void:
	lay = load(DIR + "home.json").data
	_fondo = _texture("fondo.jpg")
	add_child(_fondo)
	add_child(Glitter.new())
	for d in lay.destellos:  # los destellos grandes del dibujo titilan, despacio
		var t := _twinkle(Vector2(d[0], d[1]), float(d[2]) * 0.7)
		t.speed = randf_range(0.5, 0.8)

	var c: Dictionary = lay.capas
	_layer("logo", c.logo, "logo")
	_layer("lema", c.lema, "lema").material = _shader("ola", {"amp": 0.025, "freq": 6.0, "vel": 1.6})
	_layer("rayitos_izq", c.rayitos_izq, "rayitos", {"fase": 0.0})
	_layer("rayitos_der", c.rayitos_der, "rayitos", {"fase": PI})
	_layer("corazon", c.corazon, "corazon")
	_layer("tiny", c.tiny, "tiny")
	_plataforma = _texture("plataforma.png")
	add_child(_plataforma)
	var k := 0
	for id in ["memotest", "puzzle", "makeup", "runner"]:
		_tile(id, lay.miniaturas[id], k)
		k += 1
	_round_button("boton_casa", "casa")
	_round_button("boton_ajustes", "engranaje")
	_trofeo_button()
	_corona_button()
	_regalo_button()
	_settings = _settings_panel()
	_settings.add_to_group("cierra_con_atras")  # el Atrás de Android cierra los ajustes (ver Game)
	add_child(_settings)
	_records = RecordsPanel.new()
	_records.add_to_group("cierra_con_atras")
	add_child(_records)
	if _regalo != null:
		_album = AlbumPanel.new()
		_album.add_to_group("cierra_con_atras")
		_album.visibility_changed.connect(func() -> void:
			if is_instance_valid(_regalo):
				_regalo.poner(Recompensas.sobres()))
		_album.ir_a_carrera.connect(func() -> void:
			Game.recuerdos["carrera_del_dia"] = true  # (la Carrera resalta la ficha de hoy)
			Game.heart_to("carrera"))
		add_child(_album)
		if "abre" in String(Game.args.get("album", "")):  # prueba: abre el álbum
			get_tree().create_timer(1.0).timeout.connect(_album.open)
		elif "toca" in String(Game.args.get("album", "")):  # prueba: toca de verdad el sobre del inicio
			get_tree().create_timer(1.2).timeout.connect(_tocar.bind(_regalo, "sobre"))

	resized.connect(_layout)
	_layout.call_deferred()
	if not Game.greeted:
		Game.greeted = true
		get_tree().create_timer(0.8).timeout.connect(Sfx.say.bind("hola"))
	if Game.args.has("ajustes"):  # prueba: abre los ajustes (--ajustes)
		_settings.open.call_deferred()
	if Game.args.get("records", "") == "trofeo":  # prueba: toca el trofeo de verdad (con eventos del ratón)
		get_tree().create_timer(1.2).timeout.connect(_tocar_trofeo)
	elif Game.args.has("records"):  # prueba: abre "mis récords" (--records; con --records=mundo toca el botón del mundo)
		_records.open.call_deferred()
	# Con el menú ya quieto, lo pesado del Maquillaje se va cargando en otro hilo: al entrar casi no hay espera.
	# (El aviso llega a este menú: si mientras tanto se entró a otro juego, no se carga nada. En el chequeo sin
	# pantalla tampoco: quedaría cargando al salir.)
	if DisplayServer.get_name() != "headless":
		get_tree().create_timer(1.5).timeout.connect(_warm_up)


func _warm_up() -> void:
	Game.warm_up("makeup")


# --- Armado -------------------------------------------------------------------------

func _texture(file: String) -> TextureRect:
	var t := TextureRect.new()
	t.texture = load(DIR + file)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_SCALE
	t.mouse_filter = MOUSE_FILTER_IGNORE
	return t


func _shader(file: String, params := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://scripts/menu/%s.gdshader" % file)
	for p in params:
		m.set_shader_parameter(p, params[p])
	return m


## Una capa que se mueve sola. `motion` dice cómo (ver _process).
func _layer(file: String, r: Dictionary, motion: String, extra := {}, parent: Node = self) -> TextureRect:
	var n := _texture(file + ".png")
	parent.add_child(n)
	var d := {"node": n, "r": r, "motion": motion, "phase": randf() * TAU}
	d.merge(extra, true)
	_anim.append(d)
	return n


## Miniatura de un juego: la base (flota y brilla) y el ícono (se mueve aparte); se toca para jugar.
## Abajo, una sombra suave que se achica cuando la miniatura sube.
func _tile(id: String, t: Dictionary, k: int) -> void:
	var shadow := Panel.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.45, 0.3, 0.7, 0.16)
	sb.set_corner_radius_all(60)
	sb.shadow_color = Color(0.45, 0.3, 0.7, 0.18)
	sb.shadow_size = 22
	shadow.add_theme_stylebox_override("panel", sb)
	shadow.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(shadow)
	_anim.append({"node": shadow, "r": t.base, "motion": "sombra", "phase": k * 1.7})
	var b := Button.new()
	b.flat = true
	b.focus_mode = FOCUS_NONE
	add_child(b)
	_anim.append({"node": b, "r": t.base, "motion": "miniatura", "phase": k * 1.7})
	var base := _texture("mini_%s.png" % id)
	base.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	b.add_child(base)
	var donde: Dictionary = t.icono
	if _preview(id, b):  # con el video adentro, el ícono va de insignia en la esquina
		var w := float(t.icono.w) * float(INSIGNIA.tam)
		var h := float(t.icono.h) * float(INSIGNIA.tam)
		donde = {"x": float(t.base.x) + float(t.base.w) * float(INSIGNIA.x) - w * 0.5,
			"y": float(t.base.y) + float(t.base.h) * float(INSIGNIA.y) - h * 0.5, "w": w, "h": h}
	var icon := _layer("mini_%s_icono" % id, donde, "icono_" + id, {"tile": t.base}, b)
	if id == "runner":
		icon.material = _shader("ola", {"amp": 0.025, "freq": 7.0, "vel": 2.4, "bandera": true})
	b.button_down.connect(func() -> void:
		b.create_tween().tween_property(b, "scale", Vector2.ONE * 0.92, 0.08))
	b.button_up.connect(func() -> void:
		b.create_tween().tween_property(b, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT))
	b.pressed.connect(_on_tile.bind(id, b))


## El video corto de un juego, dentro de su tarjeta. Dice si lo hay.
func _preview(id: String, b: Button) -> bool:
	var ruta := PREVIEWS + id + ".ogv"
	if "previews" in String(Game.args.get("sin", "")) or not ResourceLoader.exists(ruta):
		return false
	var v := VideoStreamPlayer.new()
	v.stream = load(ruta)
	v.expand = true
	v.loop = true
	v.autoplay = true
	v.volume_db = -80.0
	v.mouse_filter = MOUSE_FILTER_IGNORE
	v.material = _shader("preview", {"aspecto": 1.25})
	b.add_child(v)
	_videos.append({"node": v, "tile": b})
	return true


func _round_button(file: String, motion: String) -> void:
	var c: Dictionary = lay.capas
	var b := Button.new()
	b.flat = true
	b.focus_mode = FOCUS_NONE
	add_child(b)
	_anim.append({"node": b, "r": c[file], "motion": "boton", "phase": randf() * TAU})
	var base := _texture(file + ".png")
	base.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	b.add_child(base)
	_layer(file + "_icono", c[file + "_icono"], motion, {"tile": c[file]}, b)
	if motion == "casa":
		b.pressed.connect(func() -> void:
			Sfx.play("tap")
			Sfx.say("hola"))
	else:
		b.pressed.connect(func() -> void:
			Sfx.play("tap")
			_settings.open())


## El trofeo: abre "mis récords" (los récords propios de los tres juegos y, si se ofrecen, las tablas con otros
## jugadores: ver RecordsPanel).
func _trofeo_button() -> void:
	var b := IconButton.make("trofeo", UI.VIOLET, 0.0)
	add_child(b)
	_anim.append({"node": b, "r": TROFEO, "motion": "boton", "phase": randf() * TAU})
	b.pressed.connect(func() -> void: _records.open())


func _corona_button() -> void:
	if not (Premium.hay_tienda() or Premium.tiene()):
		return
	var b := IconButton.make("corona", UI.YELLOW, 0.0)
	add_child(b)
	_anim.append({"node": b, "r": CORONA, "motion": "boton", "phase": randf() * TAU})
	b.pressed.connect(func() -> void: Premium.ofrecer(self))
	if "abre" in String(Game.args.get("premium", "")):  # prueba: abre el cartel del pase
		get_tree().create_timer(1.0).timeout.connect(func() -> void: Premium.ofrecer(self))


## El sobre del día (o el libro del álbum): solo si están las figuritas (assets/album).
func _regalo_button() -> void:
	if Recompensas.todas().is_empty():
		return
	Recompensas.entrar()  # (si es otro día, acá se anota y aparece el sobre)
	Avisos.al_entrar()    # (hoy ya se abrió el juego: el aviso de hoy no hace falta)
	_regalo = Regalo.new()
	add_child(_regalo)
	_regalo.poner(Recompensas.sobres())
	_anim.append({"node": _regalo, "r": REGALO, "motion": "regalo", "phase": randf() * TAU})
	_regalo.pressed.connect(func() -> void:
		Sfx.play("tap")
		_album.open())


## Al volver al juego después de tenerlo en segundo plano puede ser otro día: se anota y aparece el sobre.
func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_RESUMED and _regalo != null:
		Recompensas.entrar()
		Avisos.al_entrar()
		_regalo.poner(Recompensas.sobres())


func _tocar_trofeo() -> void:
	for d in _anim:
		if d.r == TROFEO:
			await _tocar(d.node, "")
			print("menu: trofeo tocado, récords a la vista: ", _records.visible)


## Solo para pruebas: un toque de verdad (con eventos del ratón) en el medio de ese control.
func _tocar(n: Control, que: String) -> void:
	var at := get_viewport().get_final_transform() * (n.global_position + n.size / 2.0)
	for pressed in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = pressed
		e.position = at
		e.global_position = at
		Input.parse_input_event(e)
		await get_tree().create_timer(0.12).timeout
	if que == "sobre":
		print("menu: sobre tocado, álbum a la vista: ", _album.visible)


## Ajustes: el volumen de la música y el de los sonidos (efectos y voz), cada uno con su botón (lo apaga o lo
## prende) y sus barritas (más o menos fuerte). Queda guardado. Se cierra tocando afuera.
func _settings_panel() -> Overlay:
	var o := Overlay.new()
	o.box.add_theme_constant_override("separation", 44)
	for spec in [["musica", "music", UI.VIOLET], ["sonidos", "sound", UI.PINK]]:
		var kind: String = spec[0]
		var icon: String = spec[1]
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 36)
		var mute := IconButton.make(icon if Sfx.levels[kind] > 0 else icon + "_off", spec[2], 160)
		var bars := VolumeBars.new()
		bars.color = spec[2]
		bars.level = Sfx.levels[kind]
		var before := [Sfx.levels[kind] if Sfx.levels[kind] > 0 else 4]  # a qué volumen vuelve al prenderlo (la música viene apagada: al prenderla, como sonaba)
		var apply := func(level: int) -> void:
			Sfx.set_level(kind, level)
			bars.level = level
			bars.queue_redraw()
			mute.icon_id = icon if level > 0 else icon + "_off"
			mute.queue_redraw()
			if kind == "sonidos":
				Sfx.play("pop")  # para escuchar cómo queda
		mute.pressed.connect(func() -> void:
			if Sfx.levels[kind] > 0:
				before[0] = Sfx.levels[kind]
				apply.call(0)
			else:
				apply.call(before[0]))
		bars.picked.connect(apply)
		bars.settled.connect(func(level: int) -> void:  # al soltar (no en cada paso del arrastre)
			if level > 0:
				before[0] = level)
		row.add_child(mute)
		row.add_child(bars)
		o.box.add_child(row)
	if Avisos.disponible():
		o.box.add_child(_fila_avisos(o))
	o.gui_input.connect(func(e: InputEvent) -> void:
		if (e is InputEventScreenTouch or e is InputEventMouseButton) and e.pressed:
			o.close())
	return o


## El aviso de cada día (ver Avisos): la campana lo prende o lo apaga. Prenderlo pasa antes por la pantalla para
## grandes y después Android pide su permiso; apagarlo es directo. El texto es para la persona grande.
func _fila_avisos(panel: Overlay) -> HBoxContainer:
	var fila := HBoxContainer.new()
	fila.add_theme_constant_override("separation", 30)
	var campana := IconButton.make("campana" if Avisos.prendidos() else "campana_off", UI.TURQ, 160)
	fila.add_child(campana)
	var sobre := TextureRect.new()
	sobre.texture = UI.pieza("sobre")
	sobre.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	sobre.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	sobre.custom_minimum_size = Vector2(110, 110)
	sobre.mouse_filter = MOUSE_FILTER_IGNORE
	fila.add_child(sobre)
	var texto := UI.label("Aviso de cada día", 44, UI.TEXT, 0)
	texto.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	fila.add_child(texto)
	var grandes := ParaGrandes.new()
	grandes.add_to_group("cierra_con_atras")
	panel.add_child(grandes)
	var poner := func(si: bool) -> void:
		campana.icon_id = "campana" if si else "campana_off"
		campana.queue_redraw()
	grandes.paso.connect(func(bien: bool) -> void:
		if bien:
			Avisos.prender(poner))
	campana.pressed.connect(func() -> void:
		Sfx.play("tap")
		if Avisos.prendidos():
			Avisos.apagar()
			poner.call(false)
		else:
			grandes.open())
	if "prende" in String(Game.args.get("avisos", "")):  # prueba: toca la campana (con --grandes=ok, la prende)
		get_tree().create_timer(1.6).timeout.connect(func() -> void: campana.pressed.emit())
	return fila


func _twinkle(at: Vector2, px: float, keep := true) -> Twinkle:
	var t := Twinkle.new()
	t.design_pos = at
	t.size_px = px
	t.phase = randf()
	add_child(t)
	if keep:  # los de una sola vez se borran solos
		_twinkles.append(t)
	return t


# --- Lugar en la pantalla --------------------------------------------------------------

func _layout() -> void:
	if size.x < 2.0:
		return
	var W: float = lay.ancho
	var H: float = lay.alto
	s = minf(size.x / W, size.y / H)
	origin = Vector2((size.x - W * s) / 2.0, (size.y - H * s) / 2.0)
	# El fondo cubre toda la pantalla (aunque sobre de un lado).
	var sb := maxf(size.x / W, size.y / H)
	var bo := Vector2((size.x - W * sb) / 2.0, (size.y - H * sb) / 2.0)
	_fondo.position = bo
	_fondo.size = Vector2(W, H) * sb
	for t in _twinkles:
		t.scale_px = sb
		t.origin = bo
		t.area = Rect2(bo, Vector2(W, H) * sb)
		t.place()
	# La plataforma va de lado a lado y hasta abajo.
	var pr: Dictionary = lay.plataforma
	var top := origin.y + float(pr.y) * s
	_plataforma.position = Vector2(0, top)
	_plataforma.size = Vector2(size.x, maxf(size.y - top, float(pr.h) * s))
	for d in _anim:
		var r: Dictionary = d.r
		var n: Control = d.node
		var pos := origin + Vector2(r.x, r.y) * s
		if d.has("tile"):  # dentro de su botón
			pos -= origin + Vector2(d.tile.x, d.tile.y) * s
		d["pos"] = pos
		n.size = Vector2(r.w, r.h) * s
		n.position = pos
		match d.motion:
			"tiny", "icono_makeup":
				n.pivot_offset = Vector2(n.size.x / 2.0, n.size.y)  # desde abajo
			_:
				n.pivot_offset = n.size / 2.0
	for d in _videos:  # cada video, dentro de su tarjeta
		var v: VideoStreamPlayer = d.node
		var b: Control = d.tile
		v.position = b.size * VIDEO.position
		v.size = b.size * VIDEO.size
		(v.material as ShaderMaterial).set_shader_parameter("aspecto", v.size.x / maxf(v.size.y, 1.0))


# --- Movimiento ---------------------------------------------------------------------

func _process(delta: float) -> void:
	_t += delta
	for d in _anim:
		var n: Control = d.node
		var ph: float = d.phase
		var off := Vector2.ZERO
		var rot := 0.0
		var sc := Vector2.ONE
		match d.motion:
			"logo":
				off.y = sin(_t * 0.8 + ph) * 7.0
				rot = sin(_t * 0.5 + ph) * 0.5
				sc *= 1.0 + 0.01 * sin(_t * 1.1 + ph)
			"lema":
				off.y = sin(_t * 0.9 + ph) * 3.0
			"tiny":  # respira y se balancea (desde abajo, así no se despega de la plataforma)
				sc = Vector2(1.0 - 0.004 * sin(_t * 1.8), 1.0 + 0.014 * sin(_t * 1.8))
				rot = sin(_t * 0.7) * 0.7
			"corazon":  # late: dos golpecitos cada 1,3 s
				var b := fmod(_t + ph, 1.3)
				var beat := exp(-pow((b - 0.1) * 14.0, 2.0)) + 0.7 * exp(-pow((b - 0.35) * 14.0, 2.0))
				sc *= 1.0 + 0.1 * beat
				off.y = sin(_t * 0.8 + ph) * 5.0
				rot = sin(_t * 0.6 + ph) * 3.0
			"rayitos":
				var pulse := maxf(0.0, sin(_t * 1.6 + float(d.fase)))
				sc *= 0.92 + 0.12 * pulse
				n.modulate.a = 0.7 + 0.3 * pulse
			"miniatura":
				off.y = sin(_t * 0.8 + ph) * 4.0 - 3.0
				rot = sin(_t * 0.55 + ph) * 0.5
			"sombra":  # debajo de su miniatura: más chica y clara cuando la miniatura sube
				var up := 0.5 - 0.5 * sin(_t * 0.8 + ph)
				off = Vector2(10.0, 34.0)
				sc = Vector2(0.86 - 0.03 * up, 0.8 - 0.03 * up)
				n.modulate.a = 1.0 - 0.2 * up
			"icono_memotest":
				rot = sin(_t * 1.1) * 2.5
				sc *= 1.0 + 0.025 * sin(_t * 1.7)
			"icono_puzzle":
				off.y = sin(_t * 1.3) * 5.0
				rot = sin(_t * 0.7) * 2.0
			"icono_makeup":
				rot = sin(_t * 1.0) * 3.0
				sc *= 1.0 + 0.02 * sin(_t * 1.5)
			"icono_runner":
				off.y = sin(_t * 1.1) * 3.0
			"boton":
				off.y = sin(_t * 0.9 + ph) * 4.0
			"regalo":  # flota; con un sobre para abrir, además se hamaca
				off.y = sin(_t * 1.0 + ph) * 6.0
				if (n as Regalo).hay:
					rot = sin(_t * 5.0) * 5.0 * maxf(0.0, sin(_t * 1.1))
			"casa":
				sc *= 1.0 + 0.04 * maxf(0.0, sin(_t * 1.5))
			"engranaje":
				rot = fmod(_t * 18.0, 360.0)
		if _shake.has(n):
			_shake[n] -= delta
			rot += sin(_t * 45.0) * 7.0 * clampf(_shake[n] / 0.5, 0.0, 1.0)
			if _shake[n] <= 0.0:
				_shake.erase(n)
		n.position = d.get("pos", n.position) + off * s
		n.rotation_degrees = rot
		if n is Button:  # el botón achicado al tocarlo lleva su propia escala
			continue
		n.scale = sc


func _on_tile(id: String, b: Button) -> void:
	var scene: String = GAMES[id]
	if scene == "":
		Sfx.say("pronto")
		_shake[b] = 0.5
		return
	Sfx.play("tap")
	if VOICES.has(id):
		Sfx.say(VOICES[id])
	Fx.burst(self, b.position + b.size / 2.0)
	if scene in ["makeup", "carrera"]:
		Game.heart_to(scene)  # entra con un corazón que se abre (mientras carga a Tiny)
	else:
		Game.go(scene)


## El sobre de figuritas que espera (o, sin sobres, el libro del álbum), con cuántos hay si son más de uno.
class Regalo extends Button:
	var hay := false
	var _lista: Array = []

	func _init() -> void:
		flat = true
		focus_mode = FOCUS_NONE

	func poner(lista: Array) -> void:
		_lista = lista.duplicate()
		hay = not _lista.is_empty()
		queue_redraw()

	func _draw() -> void:
		var abajo := get_draw_mode() in [DRAW_PRESSED, DRAW_HOVER_PRESSED]
		var lado := minf(size.x, size.y) * (0.92 if abajo else 1.0)
		var pieza := "album"
		if hay:
			pieza = "sobre_dorado" if String(_lista[0]) == "dorado" else "sobre"
		UI.draw_pieza(self, pieza, size / 2.0, lado)
		if _lista.size() > 1:
			var c := Vector2(size.x * 0.78, size.y * 0.22)
			var r := size.x * 0.13
			draw_circle(c, r, Color.WHITE)
			draw_circle(c, r * 0.84, UI.PINK)
			draw_string(get_theme_default_font(), Vector2(c.x - r, c.y + r * 0.42), str(_lista.size()),
				HORIZONTAL_ALIGNMENT_CENTER, r * 2.0, int(r * 1.2), Color.WHITE)


## Brillitos chiquitos por toda la pantalla: aparecen, titilan y se apagan, de a pocos (sutiles).
## Barritas de volumen (como las de la señal del celular): se tocan o se arrastra el dedo; bien a la izquierda, 0.
class VolumeBars extends Control:
	signal picked(level: int)
	signal settled(level: int)  ## se soltó el dedo
	var level := 5
	var color := UI.VIOLET
	var _shine := StyleBoxFlat.new()

	func _init() -> void:
		custom_minimum_size = Vector2(540, 160)
		mouse_filter = MOUSE_FILTER_STOP
		_shine.bg_color = Color(1, 1, 1, 0.45)
		_shine.set_corner_radius_all(9)

	func _gui_input(e: InputEvent) -> void:
		if (e is InputEventScreenTouch or e is InputEventMouseButton) and not e.pressed:
			settled.emit(level)
			return
		var down: bool = (e is InputEventScreenTouch or e is InputEventMouseButton) and e.pressed
		var drag: bool = e is InputEventScreenDrag \
				or (e is InputEventMouseMotion and (e.button_mask & MOUSE_BUTTON_MASK_LEFT) != 0)
		if not (down or drag):
			return
		var x: float = e.position.x / size.x
		var to := 0 if x < 0.03 else clampi(int(x * Sfx.LEVELS) + 1, 1, Sfx.LEVELS)
		if to != level:
			picked.emit(to)
		accept_event()

	func _draw() -> void:
		var n := Sfx.LEVELS
		var step := size.x / n
		for i in n:
			var h := size.y * (0.38 + 0.62 * i / (n - 1.0))
			var r := Rect2(i * step + 8.0, size.y - h, step - 16.0, h)
			var sb := StyleBoxFlat.new()
			sb.bg_color = color if i < level else Color("e6daf8")
			sb.set_corner_radius_all(26)
			sb.border_color = Color.WHITE
			sb.set_border_width_all(6)
			sb.shadow_color = Color(UI.INK, 0.16)
			sb.shadow_size = 6
			sb.shadow_offset = Vector2(0, 4)
			draw_style_box(sb, r)
			if i < level:  # brillito arriba, como los botones
				draw_style_box(_shine, Rect2(r.position + Vector2(16, 14), Vector2(r.size.x - 32, minf(18.0, h * 0.2))))


class Glitter extends Node2D:
	const COUNT := 14
	var _dots := []  # [posición (0 a 1), fase, velocidad, tamaño]

	func _init() -> void:
		var m := CanvasItemMaterial.new()
		m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		material = m
		for i in COUNT:
			_dots.append([Vector2(randf(), randf()), randf(), randf_range(0.25, 0.45), randf_range(4.0, 9.0)])

	func _process(delta: float) -> void:
		for d in _dots:
			d[1] += delta * d[2]
			if d[1] >= 1.0:
				d[1] -= 1.0
				d[0] = Vector2(randf(), randf())
		queue_redraw()

	func _draw() -> void:
		var area: Vector2 = get_parent().size if get_parent() is Control else Vector2(1080, 1920)
		for d in _dots:
			var a := pow(sin(float(d[1]) * PI), 3.0) * 0.6
			var c: Vector2 = d[0] * area
			var r: float = d[3] * (0.6 + 0.4 * a)
			draw_circle(c, r * 0.35, Color(1, 1, 1, 0.5 * a))
			draw_colored_polygon(PackedVector2Array([c + Vector2(0, -r), c + Vector2(r * 0.18, 0), c + Vector2(0, r),
				c + Vector2(-r * 0.18, 0)]), Color(1, 1, 1, a))
			draw_colored_polygon(PackedVector2Array([c + Vector2(-r, 0), c + Vector2(0, r * 0.18), c + Vector2(r, 0),
				c + Vector2(0, -r * 0.18)]), Color(1, 1, 1, a))


## Destello de cuatro puntas que aparece, crece, gira un poco y se apaga.
class Twinkle extends Node2D:
	var design_pos := Vector2.ZERO  ## px del diseño (en el fondo)
	var size_px := 40.0             ## px del diseño
	var phase := 0.0
	var speed := 1.0
	var roaming := false            ## cada vez aparece en otro lugar
	var one_shot := false           ## titila una vez y se va
	var scale_px := 1.0
	var origin := Vector2.ZERO
	var area := Rect2()

	func _init() -> void:
		var m := CanvasItemMaterial.new()
		m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		material = m

	func place() -> void:
		if one_shot:
			return
		if roaming:
			position = area.position + Vector2(randf(), randf()) * area.size
		else:
			position = origin + design_pos * scale_px

	func _process(delta: float) -> void:
		phase += delta * speed * 0.4
		if phase >= 1.0:
			if one_shot:
				queue_free()
				return
			phase -= 1.0
			if roaming:
				place()
		queue_redraw()

	func _draw() -> void:
		var a := pow(sin(phase * PI), 2.0) * 0.75
		var r := size_px * scale_px * (0.5 + 0.5 * a)
		draw_circle(Vector2.ZERO, r * 0.4, Color(1, 1, 1, 0.15 * a))
		for i in 2:
			var ang := phase * 1.2 + i * PI / 2.0
			var u := Vector2.from_angle(ang)
			var v := u.orthogonal()
			var w := 0.13 if i == 0 else 0.1
			draw_colored_polygon(PackedVector2Array([u * r, v * r * w, -u * r, -v * r * w]), Color(1, 1, 1, a))
