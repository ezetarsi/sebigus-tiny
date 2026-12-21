class_name CarreraPlaya
extends CarreraLugar
## La playa de la Carrera (el segundo lugar, después del parque). Pedido de Ezequiel (01/12/2026): "Hagamos más
## escenarios" y, al elegir la playa: "Usemos modelos bien lindos para las cosas, linda agua, linda arena, lindos
## objetos, sombrillas, pelotas de playa, palmeras, verano playa! [...] Iluminación dinámica".
## Se corre por una rambla de madera; a la izquierda la arena baja hasta el mar y a la derecha hay médanos. El piso,
## los materiales y la luz son los de todos los lugares con luz (CarreraLugar); lo propio de la playa son sus cosas.
## Las cosas (palmeras, sombrillas, el castillo de arena, el flotador de flamenco...) son modelos de Meshy
## (tools/tiny3d/meshy_escena.py; los deja listos tools/build_assets.py --lugares, en assets/carrera/playa/): cada
## uno, una malla con su textura de color, dibujada con lugar_cosa.gdshader. Se piden en otro hilo apenas se abre la
## Carrera (pedir()), así entrar a la playa no traba.
## Dos cosas se arman acá por cuenta, porque Meshy pinta bien solo lo que se ve en la imagen de frente y por detrás
## salieron borroneadas (Ezequiel: "Corregí la pelota y sombrilla"): la pelota (_pelota: gajos y costuras limpios todo
## alrededor) y la copa de la sombrilla (_copa: paños de un color y blanco; de Meshy quedan la reposera, el balde y
## el caño). De paso hay sombrillas de cuatro colores y pelotas de dos.

const MAR := -0.2             ## altura del mar (m): la misma que `nivel` en lugar.gdshaderinc
const MODELOS := "res://assets/carrera/playa/"
const COSAS := ["palmera_0", "palmera_1", "sombrilla", "castillo", "flotador", "tabla", "caseta", "velero", "faro",
	"heladeria", "guardavidas", "pasa"]

const ROSA := Color("f26fb5")
const TURQ := Color("57d0c6")
const BLANCO := Color("fffaf5")
const AMARILLO := Color("ffd35c")
const LILA := Color("c5a8f3")
const SOMBRILLAS := [ROSA, TURQ, AMARILLO, LILA]  ## el color de la copa de cada sombrilla (el otro paño es blanco)
const PELOTAS := [[ROSA, BLANCO, TURQ, BLANCO, AMARILLO, BLANCO], [LILA, BLANCO, ROSA, BLANCO, TURQ, BLANCO]]

var _faro_s := -1000.0  ## dónde se puso el último faro (hay uno cada tanto)

static var _pedidas: Array[String] = []  ## los modelos pedidos en otro hilo y todavía sin retirar
static var _pedido := false               ## ya se pidieron (ver pedir())


## Empieza a cargar los modelos en otro hilo (lo llama la Carrera cuando ya está en pantalla).
static func pedir() -> void:
	_pedido = true
	for cosa: String in COSAS:
		var ruta := MODELOS + cosa + ".glb"
		if ResourceLoader.exists(ruta) and not ResourceLoader.has_cached(ruta) and not (ruta in _pedidas):
			ResourceLoader.load_threaded_request(ruta)
			_pedidas.append(ruta)


## Si los modelos que se pidieron ya terminaron de cargarse (entonces armar la playa es rápido).
static func lista() -> bool:
	if not _pedido:
		return false
	for ruta in _pedidas:
		if ResourceLoader.load_threaded_get_status(ruta) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			return false
	return true


func _init() -> void:
	super("playa")


# ---------------------------------------------------------------------------------------------------- las cosas

## Los modelos: de cada .glb se toma la malla y se le pone el material de la playa con su textura.
func _armar_cosas() -> void:
	for cosa: String in COSAS:
		var ruta := MODELOS + cosa + ".glb"
		if not ResourceLoader.exists(ruta):
			push_warning("playa: falta el modelo " + ruta)
			continue
		var escena: PackedScene
		if ruta in _pedidas:  # (pedido en otro hilo: se retira, esperando si todavía no terminó)
			_pedidas.erase(ruta)
			escena = ResourceLoader.load_threaded_get(ruta)
		else:
			escena = load(ruta)
		var nodo := escena.instantiate()
		var piezas := nodo.find_children("*", "MeshInstance3D", true, false)
		if not piezas.is_empty():
			var malla: Mesh = (piezas[0] as MeshInstance3D).mesh
			var original := malla.surface_get_material(0) as BaseMaterial3D
			var m := _mat("res://scripts/carrera/lugar_cosa.gdshader", {"con_textura": 1.0, "viveza": viveza_modelo()})
			if original != null:
				m.set_shader_parameter("albedo_tex", original.albedo_texture)
			malla.surface_set_material(0, m)
			cosas["playa/" + cosa] = malla
		nodo.free()
	for k in PELOTAS.size():
		var m := ArrayMesh.new()
		_pelota(0.65, PELOTAS[k]).en_malla(m, mat_color)
		cosas["playa/pelota_%d" % k] = m
	# Lo que cruza de costado (hay que agacharse): dos gaviotas con una tira de banderines y un cartel de sol. Si
	# faltara el modelo, las armadas a mano.
	if not cosas.has("playa/pasa"):
		var pasa := ArrayMesh.new()
		CarreraPiezas.pasa_playa().en_malla(pasa, mat_color)
		cosas["playa/pasa"] = pasa
	# Las sombrillas: lo de Meshy (reposera, balde, caño) más la copa armada, una por color.
	var medidas: Dictionary = {}
	if ResourceLoader.exists(MODELOS + "cosas.json"):
		medidas = (load(MODELOS + "cosas.json") as JSON).data
	var base: Mesh = cosas.get("playa/sombrilla")
	var copa: Dictionary = (medidas.get("sombrilla", {}) as Dictionary).get("copa", {})
	if base != null and not copa.is_empty():
		for k in SOMBRILLAS.size():
			var m := ArrayMesh.new()
			m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, base.surface_get_arrays(0))
			m.surface_set_material(0, base.surface_get_material(0))
			_copa(copa, SOMBRILLAS[k]).en_malla(m, mat_color)
			cosas["playa/sombrilla_%d" % k] = m
		cosas.erase("playa/sombrilla")


## Para comparar (prueba --piezas): lo que cruza de costado, armado a mano y como modelo.
func pares() -> Dictionary:
	var a_mano := ArrayMesh.new()
	CarreraPiezas.pasa_playa().en_malla(a_mano, mat_color)
	return {"pasa": [a_mano, cosas["playa/pasa"]]}


## Una pelota de playa: gajos de colores con sus costuras apenas hundidas y más oscuras, y una tapita blanca arriba
## y otra abajo. Apoyada en el piso y un poco ladeada.
func _pelota(radio: float, colores: Array) -> Formas:
	var gajos := colores.size()
	var ladeo := Basis(Vector3(1.0, 0.0, 0.35).normalized(), 0.45)
	var centro := Vector3(0, radio, 0)
	return Formas.new().superficie(gajos * 16, 24, func(u: float, v: float) -> Array:
		var g := u * gajos
		var costura := smoothstep(0.78, 1.0, absf(fposmod(g, 1.0) * 2.0 - 1.0))  # 0 en el gajo, 1 en la costura
		var lat := (v - 0.5) * PI
		var dir := ladeo * Vector3(cos(lat) * sin(u * TAU), sin(lat), cos(lat) * cos(u * TAU))
		var color: Color = colores[int(floor(g + 0.5 / 16.0)) % gajos]
		color = color.darkened(0.2 * costura)
		if absf(lat) > 1.36:
			color = BLANCO
		elif absf(lat) > 1.3:
			color = BLANCO.darkened(0.07)
		var p := centro + dir * radio * (1.0 - 0.02 * costura * cos(lat))
		return [p, color, dir] if (v <= 0.0 or v >= 1.0) else [p, color], true)


## La copa de una sombrilla: una cúpula de ocho paños inflados (uno de color, uno blanco), con las varillas apenas
## marcadas y el borde en festones que cuelgan, la cara de adentro más oscura y el remate arriba. `datos`: dónde iba
## la de Meshy (el centro y el eje del borde, su radio y el alto hasta la punta: cosas.json, "copa").
func _copa(datos: Dictionary, color: Color) -> Formas:
	var c := Vector3(datos.centro[0], datos.centro[1], datos.centro[2])
	var eje := Vector3(datos.eje[0], datos.eje[1], datos.eje[2]).normalized()
	var radio := float(datos.radio)
	var alto := float(datos.alto)
	var lado := eje.cross(Vector3.FORWARD).normalized()
	var base := Basis(lado, eje, lado.cross(eje))
	var curva := (radio * radio + alto * alto) / (2.0 * alto)   # el radio de la cúpula (un casquete de esfera)
	var hasta := asin(clampf(radio / curva, -1.0, 1.0))         # el ángulo desde la punta hasta el borde
	if alto > radio:
		hasta = PI - hasta
	var panos := 8
	var f := Formas.new()
	for cara in 2:  # 0: la de afuera; 1: la de adentro
		f.superficie(panos * 10, 12, func(u: float, v: float) -> Array:
			var g := u * panos
			var p := fposmod(g, 1.0) * 2.0 - 1.0
			var medio := sqrt(maxf(1.0 - p * p, 0.0))  # 0 sobre la varilla, 1 en el medio del paño
			var cual := int(floor(g + 0.5 / 10.0)) % panos
			var a := v * hasta * (1.0 + 0.11 * medio * v * v)  # (hacia el borde, cada paño cuelga en un festón)
			var r := curva * sin(a) * (1.0 + 0.05 * medio * sin(a)) * (0.985 if cara == 1 else 1.0)
			var y := curva * (cos(a) - cos(hasta)) - (0.012 if cara == 1 else 0.0)
			var tono: Color = color if cual % 2 == 0 else BLANCO
			if medio < 0.05:  # la varilla: entre un paño y el otro
				tono = color.lerp(BLANCO, 0.5).darkened(0.22)
			else:
				tono = tono.darkened(0.1 * (1.0 - medio))
			if cara == 1:
				tono = tono.darkened(0.2)
			var punto := c + base * Vector3(r * sin(u * TAU), y, r * cos(u * TAU))
			return [punto, tono, eje] if v <= 0.0 else [punto, tono], cara == 1)
	f.esfera(0.07 * radio, c + eje * (alto + 0.045 * radio), LILA, Vector3.ONE, 10)
	return f


## El decorado de la playa a esa altura del recorrido: a la derecha (tierra adentro) palmeras, sombrillas y, más
## lejos sobre los médanos, casetas y el puesto de helados; a la izquierda, entre la rambla y el mar, sombrillas,
## castillitos, pelotas y la silla del guardavidas; en la orilla algún flotador; y en el mar, veleros y un faro cada
## tanto.
func decorar(mundo: CarreraMundo, s: float, rng: RandomNumberGenerator) -> void:
	var ancho := CarreraMundo.ANCHO
	# a la derecha, cerca
	var x := ancho + 1.5 + rng.randf() * 1.6
	var r := rng.randf()
	if r < 0.4:
		_poner(mundo, "playa/palmera_%d" % (rng.randi() % 2), x + 0.4, s, rng.randf() * 360.0, rng.randf_range(0.8, 1.1))
	elif r < 0.6:
		_poner(mundo, "playa/sombrilla_%d" % (rng.randi() % SOMBRILLAS.size()), x + 0.5, s, rng.randf() * 360.0, rng.randf_range(0.9, 1.05))
	elif r < 0.68:
		_poner(mundo, "playa/pelota_%d" % (rng.randi() % PELOTAS.size()), x, s, rng.randf() * 360.0, rng.randf_range(0.3, 0.45))
	# a la derecha, más lejos: sobre los médanos
	x = ancho + 6.0 + rng.randf() * 8.0
	var sl := s + rng.randf() * 3.0
	r = rng.randf()
	if r < 0.28:
		_poner(mundo, "playa/caseta", x, sl, -rng.randf_range(35.0, 65.0), rng.randf_range(0.95, 1.15))
	elif r < 0.37:
		_poner(mundo, "playa/heladeria", x, sl, -rng.randf_range(35.0, 60.0), rng.randf_range(0.95, 1.1))
	else:
		_poner(mundo, "playa/palmera_%d" % (rng.randi() % 2), x, sl, rng.randf() * 360.0, rng.randf_range(0.95, 1.35))
	# a la izquierda, en la arena seca entre la rambla y el mar
	x = -(ancho + 1.2 + rng.randf() * 0.7)
	r = rng.randf()
	if r < 0.2:
		_poner(mundo, "playa/sombrilla_%d" % (rng.randi() % SOMBRILLAS.size()), x - 0.2, s, rng.randf() * 360.0, rng.randf_range(0.8, 0.95))
	elif r < 0.32:
		_poner(mundo, "playa/castillo", x, s, rng.randf_range(-40.0, 40.0), rng.randf_range(0.38, 0.5))
	elif r < 0.42:
		_poner(mundo, "playa/pelota_%d" % (rng.randi() % PELOTAS.size()), x, s, rng.randf() * 360.0, rng.randf_range(0.3, 0.45))
	elif r < 0.52:
		_poner(mundo, "playa/palmera_1", x, s, rng.randf() * 360.0, rng.randf_range(0.7, 0.9))
	elif r < 0.58:
		_poner(mundo, "playa/guardavidas", x - 0.2, s, rng.randf_range(-70.0, -40.0), rng.randf_range(0.8, 0.9))
	# en la orilla, un flotador que quedó en la arena mojada
	if rng.randf() < 0.07:
		_poner(mundo, "playa/flotador", -(ancho + 2.55), sl, rng.randf() * 360.0, rng.randf_range(0.5, 0.65))
	# en el mar: veleros y, cada tanto, el faro a lo lejos
	if rng.randf() < 0.15 and cosas.has("playa/velero"):
		mundo.decorar("playa/velero", Vector3(-rng.randf_range(10.0, 30.0), MAR - 0.12, -sl), rng.randf_range(-30.0, 30.0),
			rng.randf_range(0.8, 1.3), Vector2.ZERO)
	if absf(s - _faro_s) > 130.0 and rng.randf() < 0.08 and cosas.has("playa/faro"):
		_faro_s = s
		mundo.decorar("playa/faro", Vector3(-rng.randf_range(24.0, 34.0), MAR - 0.5, -sl), rng.randf() * 360.0, 1.0, Vector2.ZERO)


func _poner(mundo: CarreraMundo, nombre: String, x: float, s: float, giro: float, escala: float) -> void:
	if cosas.has(nombre):
		mundo.decorar(nombre, Vector3(x, alto(x, s), -s), giro, escala, Vector2.ZERO)
