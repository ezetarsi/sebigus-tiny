class_name Premium
## Lo premium. Decisión de Ezequiel (22/12/2026): "La app gratis pero una unica compra de $5000 destraba todo el
## contenido premium actual y el futuro" y, ese mismo día: "el premium habilita 1 revive gratis (sin video) para cada
## carrera nueva". Una sola compra (no se gasta ni se repite), sin monedas ni compras de a una.
##
## Qué da:
##  - todo lo que figure como premium (`CONTENIDO`: conjuntos y rompecabezas; lo que se sume después entra solo);
##  - en la Carrera, seguir una vez por carrera sin mirar el anuncio (carrera.gd, `_pedir_seguir`).
## Lo premium que todavía no se tiene se ve con un candado (la pieza "candado"); tocarlo abre el cartel del pase
## (PremiumPanel), y el botón de comprar pasa antes por una pantalla para grandes (ParaGrandes).
##
## Lo que pide la política de Familias de Google Play para las compras en un juego que pueden usar chicos (leída ese
## día): nada de tácticas que apuren o conmuevan para comprar, nada de confundir monedas del juego con plata de
## verdad, nada pensado para toques sin querer, y precio y condiciones claros antes de comprar. No exige la pantalla
## para grandes (Apple sí, en la categoría Niños): va igual, por decisión mía. Por eso el pase nunca se abre solo:
## aparece cuando se toca un candado o la corona del inicio, sin reloj, sin cuenta regresiva y sin que Tiny lo pida.
##
## **La tienda de verdad todavía no está:** hace falta la biblioteca de facturación de Google Play (un plugin de
## Android como los de los anuncios, `PLUGIN`; bajarla necesita el OK de Ezequiel) y el producto `PRODUCTO` creado
## en Play Console con su perfil de pagos. Lo comprado lo dice Play cada vez que abre el juego (así se recupera en
## otro celular y se va si se devuelve la compra); acá queda una copia para cuando no hay conexión.
## Mientras tanto, la tienda es simulada: en la PC con --premium=simulado, y sola en las versiones de prueba del
## celular (no cobra nada y lo dice). En una versión de publicación sin plugin no hay tienda: lo premium que no se
## tiene directamente no se ofrece (`se_ofrece`), para que nunca quede un candado que no se puede abrir.
##
## Pruebas (--premium=<cosas separadas por comas>): `simulado` (hay tienda de mentira), `si` (ya comprado),
## `muestra` (hace de cuenta que `DE_MUESTRA` es premium: para ver los candados), `abre` (el menú abre el cartel),
## `compra` (toca solo el botón y confirma la compra simulada), `cancela` (la compra simulada se cancela) y `no`
## (sin tienda). Con --premium las pruebas no leen ni escriben lo guardado. Sin `static var` (ver CLAUDE.md, build
## 0.23.0): lo que hay que recordar va en Game.recuerdos.

const ARCHIVO := "user://premium.cfg"
const PLUGIN := "TinyCompras"     ## el plugin de Android de las compras (todavía no existe)
const PRODUCTO := "tiny_premium"  ## el id del producto en Play Console (una compra única, que no se gasta)
const PRECIO_DE_MUESTRA := "$ 5.000"  ## el precio de verdad lo da Play, en la moneda de cada país
## Qué es premium, por tipo: los ids de los conjuntos (skins.json y looks.json) y de los rompecabezas (el nombre del
## archivo de assets/puzzle, sin extensión). Vacío hasta que Ezequiel diga qué va.
const CONTENIDO := {"conjunto": [], "puzzle": []}
## Para las pruebas (--premium=muestra): hace de cuenta que esto es premium.
const DE_MUESTRA := {
	"conjunto": ["galaxia", "color", "bailarina"],
	"puzzle": ["tiny_sirena", "tiny_estrella_pop", "tiny_vaquera", "tiny_pastelera", "tiny_fashion"],
}


static func _prueba() -> PackedStringArray:
	return String(Game.args.get("premium", "")).split(",", false)


## El plugin de Android ya iniciado (null: todavía no, o no está en este APK).
static func _plugin() -> Object:
	return Game.recuerdos.get("compras")


## Si la tienda es la de mentira: la piden las pruebas o, en una versión de prueba del celular, no hay plugin.
static func _simulada() -> bool:
	var p := _prueba()
	if "simulado" in p:
		return true
	if "no" in p or Game.args.has("shot"):
		return false
	return OS.is_debug_build() and OS.get_name() == "Android" and not Engine.has_singleton(PLUGIN)


## Lo llama Game al abrir. Con el plugin de verdad, acá se inicia la tienda y se le pregunta a Play qué está comprado.
static func arrancar() -> void:
	var comprado := tiene()  # (se lee acá, en el hilo del juego: después lo consultan también otros hilos)
	if OS.is_debug_build() and (hay_tienda() or comprado):
		print("premium: tienda ", "simulada" if _simulada() else ("de Play" if hay_tienda() else "no hay"),
			" · comprado: ", tiene(), " · premium: ", lista("conjunto").size(), " conjuntos y ", lista("puzzle").size(),
			" rompecabezas")


## Si ya se compró.
static func tiene() -> bool:
	if not Game.recuerdos.has("premium"):
		var si := false
		if Game.args.has("premium"):
			si = "si" in _prueba()
		else:
			var cfg := ConfigFile.new()
			cfg.load(ARCHIVO)  # (si no existe queda vacío)
			si = bool(cfg.get_value("premium", "comprado", false))
			# (una compra de la tienda de mentira solo vale en las versiones de prueba)
			if si and bool(cfg.get_value("premium", "simulada", false)) and not OS.is_debug_build():
				si = false
		Game.recuerdos["premium"] = si
	return bool(Game.recuerdos["premium"])


static func _anotar(simulada: bool) -> void:
	Game.recuerdos["premium"] = true
	if Game.args.has("premium") or Game.args.has("shot"):  # (las pruebas no tocan lo guardado)
		return
	var cfg := ConfigFile.new()
	cfg.load(ARCHIVO)
	cfg.set_value("premium", "comprado", true)
	cfg.set_value("premium", "simulada", simulada)
	cfg.save(ARCHIVO)


## Si en este celular se puede comprar ahora (o está la tienda de mentira).
static func hay_tienda() -> bool:
	if _simulada():
		return true
	var p := _plugin()
	return p != null and bool(p.call("listo"))


## El precio, como lo muestra la tienda.
static func precio() -> String:
	var p := _plugin()
	if p != null:
		var s := String(p.call("precio"))
		if s != "":
			return s
	return PRECIO_DE_MUESTRA


## Los ids premium de ese tipo ("conjunto" o "puzzle").
static func lista(tipo: String) -> Array:
	var out: Array = (CONTENIDO.get(tipo, []) as Array).duplicate()
	if "muestra" in _prueba():
		for id: String in DE_MUESTRA.get(tipo, []):
			if id not in out:
				out.append(id)
	return out


static func es(tipo: String, id: String) -> bool:
	return id in lista(tipo)


## Si es premium y todavía no se tiene: va con candado y no se puede usar.
static func bloqueado(tipo: String, id: String) -> bool:
	return es(tipo, id) and not tiene()


## Si hay que mostrarlo en su selector: lo que no es premium, lo que ya se tiene y lo que se puede comprar. Un premium
## que no se tiene y no se puede comprar acá (no hay tienda) no se muestra.
static func se_ofrece(tipo: String, id: String) -> bool:
	return not es(tipo, id) or tiene() or hay_tienda()


## Abre el cartel del pase por encima de `sobre`. Al cerrarse llama a `al_cerrar` con si se compró ahí.
static func ofrecer(sobre: Control, al_cerrar := Callable()) -> void:
	var p := PremiumPanel.new()
	p.add_to_group("cierra_con_atras")
	sobre.add_child(p)
	p.cerrado.connect(func(compro: bool) -> void:
		p.queue_free()
		if al_cerrar.is_valid():
			al_cerrar.call(compro))
	p.open()


## Hace la compra (el cartel la pide después de la pantalla para grandes) y llama a `al_volver` con si se compró.
static func comprar(sobre: Control, al_volver: Callable) -> void:
	if tiene():
		al_volver.call(true)
		return
	if _simulada():
		var c := Simulada.new()
		c.sola = "compra" in _prueba()
		c.se_cancela = "cancela" in _prueba()
		c.termino.connect(func(compro: bool) -> void:
			if compro:
				_anotar(true)
			if OS.is_debug_build():
				print("premium: compra simulada · ", "hecha" if compro else "cancelada")
			al_volver.call(compro), CONNECT_ONE_SHOT)
		sobre.add_child(c)
		return
	al_volver.call(false)  # (acá va la compra de verdad, con el plugin)


## La compra de mentira de las pruebas: una hoja que sube desde abajo, como la de la tienda, que dice que es de prueba
## y que no se cobra nada.
class Simulada extends Control:
	signal termino(compro: bool)

	var sola := false        ## prueba: se confirma sola
	var se_cancela := false  ## prueba: se cancela sola
	var _listo := false

	func _ready() -> void:
		set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		mouse_filter = MOUSE_FILTER_STOP
		var velo := ColorRect.new()
		velo.color = Color("1d1630", 0.62)
		velo.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
		velo.mouse_filter = MOUSE_FILTER_IGNORE
		add_child(velo)
		var hoja := PanelContainer.new()
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color.WHITE
		sb.corner_radius_top_left = 56
		sb.corner_radius_top_right = 56
		for lado in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
			sb.set_content_margin(lado, 56)
		hoja.add_theme_stylebox_override("panel", sb)
		hoja.set_anchors_and_offsets_preset(PRESET_BOTTOM_WIDE)
		hoja.grow_vertical = GROW_DIRECTION_BEGIN
		add_child(hoja)
		var caja := VBoxContainer.new()
		caja.add_theme_constant_override("separation", 26)
		hoja.add_child(caja)
		caja.add_child(UI.label("Compra de prueba", 60, Color("3c2a5c"), 0))
		var fila := HBoxContainer.new()
		fila.alignment = BoxContainer.ALIGNMENT_CENTER
		fila.add_theme_constant_override("separation", 26)
		var corona := TextureRect.new()
		corona.texture = UI.pieza("corona")
		corona.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		corona.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		corona.custom_minimum_size = Vector2(110, 110)
		fila.add_child(corona)
		fila.add_child(UI.label("Tiny Premium   " + Premium.precio(), 56, Color("3c2a5c"), 0))
		caja.add_child(fila)
		caja.add_child(UI.label("Tienda de prueba: no se cobra nada", 40, Color("8d7fa8"), 0))
		var botones := HBoxContainer.new()
		botones.alignment = BoxContainer.ALIGNMENT_CENTER
		botones.add_theme_constant_override("separation", 30)
		var no := Button.new()
		no.text = "Cancelar"
		no.custom_minimum_size = Vector2(380, 150)
		UI.style_button(no, UI.LILAC, 0.0, 52, true)
		no.pressed.connect(_cerrar.bind(false))
		botones.add_child(no)
		var si := Button.new()
		si.text = "Comprar"
		si.custom_minimum_size = Vector2(380, 150)
		UI.style_button(si, UI.GREEN, 0.0, 52, true)
		si.pressed.connect(_cerrar.bind(true))
		botones.add_child(si)
		caja.add_child(botones)
		if sola or se_cancela:
			get_tree().create_timer(1.3).timeout.connect(_cerrar.bind(sola and not se_cancela))

	func _cerrar(compro: bool) -> void:
		if _listo:
			return
		_listo = true
		termino.emit(compro)
		queue_free()
