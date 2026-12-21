class_name CarreraMundo
extends Node3D
## El mundo de la Carrera: un paseo de tres carriles. Tiny corre en el lugar (z = 0) y este nodo entero se mueve
## hacia la cámara: cada cosa está a "s" metros de la largada (posición local z = -s).
## Arma el piso (tramos que se reciclan), el decorado de los costados, los obstáculos, las moneditas, el corazón de
## la vida y la llegada, y dice qué choca Tiny y qué junta.
## Hay varios lugares (LUGARES): el parque de juguete (el primero: todas sus mallas se arman acá con formas simples,
## Formas, con el color en los vértices y un solo material, mundo.gdshader) y los que llevan luz de verdad
## (CarreraLugar: la playa, la nieve, el reino de dulces, el bosque de hadas, el fondo del mar y el show de noche).
## Cada carrera transcurre en uno; en el modo libre cambia en cada puesto de control (`_tramos`).

const CARRIL := 1.15        ## metros entre el medio de un carril y el del de al lado
const ANCHO := 1.875        ## medio ancho del camino
const TRAMO := 8.0          ## largo de cada pieza del piso
const VER := 92.0           ## hasta dónde se arma por delante de Tiny
const ATRAS := 10.0         ## lo que quedó tan atrás se saca
const MONEDA_Y := 0.85      ## altura de las moneditas que van por el piso
const MONEDA_PASO := 1.5    ## metros entre las moneditas de un mismo grupito
const VIDA_Y := 1.0         ## altura del corazón de la vida
const ROLLERS_Y := 0.95     ## altura de los rollers que se juntan (el medio del par)
const ROLLERS_TAM := 2.3    ## cuánto más grandes que los que se pone Tiny (de lejos tienen que leerse)
const COMUN := "res://assets/carrera/comun/"  ## los modelos de lo que se junta en todos los lugares (la monedita, el corazón)

const ROSA := Color("f9a9d1")
const ROSA_FUERTE := Color("f26fb5")
const TURQ := Color("57d0c6")
const LILA := Color("c5a8f3")
const VIOLETA := Color("9566d6")
const AMARILLO := Color("ffd76a")
const BLANCO := Color("fffaf5")
const CAMINO := Color("ffdcea")
const CAMINO2 := Color("ffcfe2")
const MENTA := Color("b9eecb")
const MENTA2 := Color("a9e6be")
const VERDE := Color("7fd6a2")
const MADERA := Color("dcae90")
const ORO := Color("ffcf45")
const ORO2 := Color("f7a32c")
const COLORES := [ROSA_FUERTE, TURQ, LILA, AMARILLO]

## Los lugares donde se corre. `niebla`: el color del cielo en el horizonte (hacia ahí se pierde lo lejano);
## `cielo`: de arriba hacia el horizonte (lo dibuja carrera.gd, Cielo); `luz`: si lleva el sol con sombras de verdad;
## `cielo_extra`: lo que se dibuja en el cielo de ese lugar (aurora, luna, rayos, fuegos, arcoiris: ver Cielo).
## `moviles`: lo que viene de frente por un carril (ver _poner_movil): [nombre, radio en m, si rueda].
## `altos` y `bajos`: los obstáculos (los altos se esquivan, los bajos se saltan); `arriba`: sobre cuáles de los
## altos puede flotar una monedita tramposa (los que dejan lugar encima).
const LUGARES := {
	"parque": {"niebla": Color("ffdfe4"), "cielo": [Color("9d86ea"), Color("c9a2f2"), Color("f7b9e2"), Color("ffdfe4")],
		"luz": true, "aire": "petalos",
		"altos": ["parque/regalo_0", "parque/regalo_1", "parque/regalo_2", "parque/torre"], "bajos": ["parque/valla"],
		"arriba": ["parque/regalo_0", "parque/regalo_1", "parque/regalo_2"], "moviles": [["parque/rodante", 0.5, true]],
		"pasan": ["parque/pasa"]},
	"playa": {"niebla": Color("d9f2fb"), "cielo": [Color("3f9fe8"), Color("74c1f5"), Color("b3e3fb"), Color("d9f2fb")],
		"luz": true, "altos": ["playa/castillo", "playa/flotador", "playa/pelota_0", "playa/pelota_1"],
		"bajos": ["playa/tabla"], "arriba": ["playa/flotador", "playa/pelota_0", "playa/pelota_1"],
		"moviles": [["playa/pelota_0", 0.65, true], ["playa/pelota_1", 0.65, true]], "pasan": ["playa/pasa"]},
	# Los que siguen llevan también: `aire`, lo que flota en el aire (copos, luciérnagas, burbujas...: lo pone
	# carrera.gd); `nubes`, cuánto se ven las nubes (1 si no dice); `estrellas`, si el cielo lleva estrellas; y
	# `niebla_cerca`, desde y hasta qué distancia se pierde lo lejano (bajo el agua se ve menos).
	"dulces": {"niebla": Color("ffe3ee"), "cielo": [Color("ff9fcf"), Color("ffc0de"), Color("ffe0ec"), Color("ffe3ee")],
		"luz": true, "aire": "azucar", "cielo_extra": "arcoiris",
		"altos": ["dulces/cupcake", "dulces/donas", "dulces/gomita", "dulces/macarons", "dulces/osito"],
		"bajos": ["dulces/barra"], "arriba": ["dulces/gomita"], "moviles": [["dulces/rodante", 0.55, true]], "pasan": ["dulces/pasa"]},
	"bosque": {"niebla": Color("f2b8e6"), "cielo": [Color("2a2078"), Color("6344c0"), Color("bb74dc"), Color("ffbfe6")],
		"luz": true, "aire": "hadas", "nubes": 0.2, "estrellas": true, "cielo_extra": "luna",
		"altos": ["bosque/hongo_alto", "bosque/tocon", "bosque/piedra", "bosque/cristal_alto"],
		"bajos": ["bosque/tronco"], "arriba": ["bosque/tocon", "bosque/piedra"], "moviles": [["bosque/rodante", 0.5, true]], "pasan": ["bosque/pasa"]},
	"mar": {"niebla": Color("3fb7cf"), "cielo": [Color("0f6fae"), Color("1f93c4"), Color("36afcd"), Color("3fb7cf")],
		"luz": true, "aire": "burbujas", "nubes": 0.0, "niebla_cerca": [14.0, 52.0], "cielo_extra": "rayos",
		"altos": ["mar/cofre", "mar/coral_alto", "mar/ancla", "mar/anfora"],
		"bajos": ["mar/almeja"], "arriba": ["mar/cofre"], "moviles": [["mar/rodante", 0.5, false]], "pasan": ["mar/pasa"]},
	"nieve": {"niebla": Color("f3e4f7"), "cielo": [Color("31409f"), Color("6c7fdc"), Color("c3b6f2"), Color("ffdcec")],
		"luz": true, "aire": "nieve", "nubes": 0.3, "estrellas": true, "cielo_extra": "aurora",
		"altos": ["nieve/muneco", "nieve/regalo", "nieve/trineo", "nieve/bastones"],
		"bajos": ["nieve/valla"], "arriba": ["nieve/regalo"], "moviles": [["nieve/rodante", 0.55, true]], "pasan": ["nieve/pasa"]},
	"pop": {"niebla": Color("2a1a63"), "cielo": [Color("120a36"), Color("1e1250"), Color("2a1a63"), Color("2a1a63")],
		"luz": true, "aire": "confeti", "nubes": 0.0, "estrellas": true, "cielo_extra": "fuegos",
		"altos": ["pop/parlante_alto", "pop/cubo", "pop/foco_alto", "pop/microfono"],
		"bajos": ["pop/cordon"], "arriba": ["pop/cubo"], "moviles": [["pop/rodante", 0.5, true]], "pasan": ["pop/pasa"]},
}

var mat: ShaderMaterial
var mat_moneda: ShaderMaterial        ## las moneditas: brillan (moneda.gdshader)
var mat_vida: ShaderMaterial          ## el corazón de la vida: brilla menos y late
var mat_destello: ShaderMaterial      ## las estrellitas doradas que titilan alrededor de las moneditas
var mat_destello_vida: ShaderMaterial ## las del corazón (rosadas) y su resplandor
var mat_rollers: ShaderMaterial        ## los rollers que se juntan
var mat_destello_rollers: ShaderMaterial
var mat_sombra: ShaderMaterial
var filas: Array[Dictionary] = []   ## las filas de obstáculos: {s, celdas: ["", "alto" o "bajo"] x 3, guia: carril libre}
var total_monedas := 0
var total_dificiles := 0            ## de esas, las que están al filo de un obstáculo (se pueden juntar, con reflejos)
var total_trampas := 0              ## ...y las tramposas (si se agarran, se choca casi seguro)
var total_ok := 0                   ## las que se pueden juntar sin chocar (todas menos las tramposas)
var largo := 240.0                  ## dónde está la llegada (en el modo libre, el próximo puesto de control)
var desde := 0.0                    ## dónde empieza el tramo que se está armando (0 salvo en el modo libre: ver extender)
var lugar := "parque"               ## el lugar del tramo que se está armando (ver LUGARES)
var lugares := {}                   ## los lugares con luz ya armados: nombre -> CarreraLugar (ver _asegurar)

var _tramos: Array[Dictionary] = [] ## desde qué metro vale cada lugar: [{desde, lugar}], en orden
var _niebla := Color("ffdfe4")
var _niebla_cerca := Vector2(36.0, 80.0)  ## desde y hasta dónde se pierde lo lejano (m)
var _tarea := -1                    ## la tarea que arma los lugares en otro hilo (-1 = ninguna)
var _hechos := {}                   ## los que ya armó y todavía no se levantaron
var _candado := Mutex.new()
## En qué orden arma los lugares el otro hilo: primero los de los niveles (Difícil y Experta), después los que solo
## aparecen en el modo libre (que llegan más tarde).
const ORDEN_HILO: Array[String] = ["dulces", "nieve", "bosque", "mar", "pop"]
const MOVIL_K := 0.7  ## lo que viene de frente avanza esto por cada metro que avanza Tiny (un nivel puede poner el suyo: movil_k)
const PASA_Y := 1.42      ## a qué altura cruza el camino lo que pasa de costado (el medio de la pieza, m)
const PASA_SUBE := 2.1    ## cuánto más alto vuela mientras está lejos (baja al acercarse al camino)
const PASA_LEJOS := 11.0  ## desde qué distancia al costado llega (m)
const PASA_SEG := 2.6     ## cuántos segundos antes de que Tiny llegue empieza a venir (a la velocidad del nivel)

var _corte := [false]               ## para avisarle a ese hilo que no siga (se sale de la Carrera)
var _saltar := {}                   ## lugares que ya armó el hilo del juego: el otro no los repite
var _con_modelos: Array[String] = []  ## los lugares para los que se pidieron los modelos de Meshy (ver pedir_modelos)

var _mallas := {}
var _pisos: Array[MeshInstance3D] = []
var _plan: Array[Dictionary] = []   ## las moneditas de toda la carrera, ordenadas por s: {x, y, s, t (0 común, 1 difícil, 2 tramposa)}
var _vida := {}                     ## el corazón de la vida que viene (uno por carrera o por tramo): {s, x, junta, nodo}
var _vidas_cola: Array[Dictionary] = []  ## los de los tramos que siguen (modo libre): pasan a _vida de a uno
var _rollers := {}                  ## los rollers que vienen: {s, x, junta, nodo}
var _rollers_cola: Array[Dictionary] = []  ## los de los tramos que siguen (modo libre)
var _rollers_escena: PackedScene    ## el modelo, retenido: así Tiny lo encuentra ya cargado cuando se los pone
var _meta_vieja: Node3D
var _i_fila := 0
var _i_moneda := 0
var _obstaculos: Array[Dictionary] = []
var _moviles: Array[Dictionary] = []  ## los obstáculos que vienen de frente: como los de _obstaculos, más {cruce, viaje, desde, radio, rueda, eje, aviso}
var _pasan: Array[Dictionary] = []    ## lo que cruza de costado a la altura de la cabeza (hay que agacharse): {s, lado, desde, nodo, vuela, aviso, sombra, tocado}
var _monedas: Array[Dictionary] = []
var _decorado: Array[Dictionary] = []
var _deco_s := 0.0
var _bandera_s := 0.0
var _rng := RandomNumberGenerator.new()
var _t := 0.0
var _plano := PlaneMesh.new()
var _meta_nodo: Node3D
var _chispas: Array[CPUParticles3D] = []       ## las estrellitas de cuando se junta una monedita
var _chispas_vida: Array[CPUParticles3D] = []  ## los corazoncitos de cuando se junta el corazón


func _ready() -> void:
	mat = _material("res://scripts/carrera/mundo.gdshader")
	mat_moneda = _material("res://scripts/carrera/moneda.gdshader")
	mat_vida = _material("res://scripts/carrera/moneda.gdshader")
	mat_vida.set_shader_parameter("metal", 0.5)
	mat_vida.set_shader_parameter("pulso", 1.0)
	mat_destello = _material("res://scripts/carrera/destello.gdshader")
	mat_destello_vida = _material("res://scripts/carrera/destello.gdshader")
	mat_destello_vida.set_shader_parameter("color", Color("ffc4e2"))
	mat_rollers = _material("res://scripts/carrera/moneda.gdshader")
	mat_rollers.set_shader_parameter("metal", 0.28)
	mat_rollers.set_shader_parameter("pulso", 0.45)
	mat_rollers.set_shader_parameter("viveza", 0.78)  # (medido contra su diseño: la textura vino más saturada)
	mat_destello_rollers = _material("res://scripts/carrera/destello.gdshader")
	mat_destello_rollers.set_shader_parameter("color", Color("c6fbff"))
	# Las chispas de cuando se junta algo: unas pocas fuentes que se van turnando.
	for k in 6:
		_chispas.append(_chispero("res://assets/ui/estrella.png", 12, 0.2, 3.2))
	for k in 2:
		_chispas_vida.append(_chispero("res://assets/ui/corazon.png", 16, 0.26, 3.8))
	mat_sombra = _material("res://scripts/carrera/sombra.gdshader")
	_plano.size = Vector2.ONE
	_armar_mallas()
	for k in int(ceil((VER + ATRAS) / TRAMO)) + 1:
		var p := MeshInstance3D.new()
		p.custom_aabb = AABB(Vector3(-60, -12, -TRAMO - 1.0), Vector3(120, 16, TRAMO + 2.0))  # (la curva lo corre)
		p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF  # (el piso recibe sombras, no las hace)
		add_child(p)
		_pisos.append(p)
		var borde := MeshInstance3D.new()  # lo que va con el tramo y sí hace sombra (en la playa: la baranda)
		borde.custom_aabb = p.custom_aabb
		borde.visible = false
		p.add_child(borde)


func _material(shader: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load(shader)
	return m


## Color del cielo en el horizonte: hacia ahí se pierde lo lejano.
func set_niebla(c: Color, cerca := Vector2(36.0, 80.0)) -> void:
	_niebla = c
	_niebla_cerca = cerca
	for m in _materiales():
		m.set_shader_parameter("niebla", c)
		m.set_shader_parameter("niebla_desde", cerca.x)
		m.set_shader_parameter("niebla_hasta", cerca.y)


## Todos los materiales del mundo (a todos les llegan la curva del camino y la niebla).
func _materiales() -> Array[ShaderMaterial]:
	var out: Array[ShaderMaterial] = [mat, mat_moneda, mat_sombra, mat_vida, mat_destello, mat_destello_vida, mat_rollers, mat_destello_rollers]
	for l: CarreraLugar in lugares.values():
		out.append_array(l.mats)
	return out


## Arma lo de un lugar por adelantado (con el cartel de niveles en pantalla, para que no trabe al correr).
func preparar_lugar(cual: String) -> void:
	_asegurar(cual)


## Arma lo de un lugar si todavía no estaba (la playa se arma la primera vez que hace falta).
func _asegurar(cual: String) -> void:
	recoger()
	if lugares.has(cual) or not CarreraLugar.DEFS.has(cual):
		return
	# (si el otro hilo todavía no llegó a este, se arma acá, que es más rápido que esperar a que le toque; se le
	# avisa para que no lo repita)
	_candado.lock()
	_saltar[cual] = true
	_candado.unlock()
	var t0 := Time.get_ticks_msec()
	_adoptar(cual, CarreraPlaya.new() if cual == "playa" else CarreraLugar.new(cual))
	if OS.is_debug_build():
		print("[tiempos] carrera: ", cual, ", armado en ", Time.get_ticks_msec() - t0, " ms")


func _adoptar(cual: String, l: CarreraLugar) -> void:
	lugares[cual] = l
	for m in l.mats:
		m.set_shader_parameter("niebla", _niebla)
		m.set_shader_parameter("niebla_desde", _niebla_cerca.x)
		m.set_shader_parameter("niebla_hasta", _niebla_cerca.y)


## Los modelos de Meshy se cargan solo para los lugares en los que se va a correr: `cuales` son los que hacen falta
## ahora (el del nivel; en el modo libre, el de esta vuelta y el de la que sigue); a los demás se les sacan. Se
## cargan en otro hilo: modelos_listos() dice cuándo están y los pone.
func pedir_modelos(cuales: Array) -> void:
	for nombre: String in lugares.keys():
		if nombre in cuales:
			continue
		if nombre == "playa":
			# (la playa no tiene piezas armadas a mano: fuera de uso se suelta entera, con sus 12 texturas; lo que
			# ya está colocado sigue con sus mallas hasta que queda atrás)
			lugares.erase(nombre)
		else:
			(lugares[nombre] as CarreraLugar).sacar_modelos()
	_con_modelos.clear()
	for cual: String in cuales:
		if cual == "playa":  # (sus modelos se piden en otro hilo; se arma cuando están: ver modelos_listos)
			if not lugares.has("playa"):
				CarreraPlaya.pedir()
				_con_modelos.append(cual)
			continue
		_asegurar(cual)
		if lugares.has(cual) and (lugares[cual] as CarreraLugar).tiene_modelos():
			_con_modelos.append(cual)
			(lugares[cual] as CarreraLugar).pedir_modelos()


## Pone los modelos de los lugares pedidos que ya terminaron de cargarse. Devuelve si ya están todos puestos.
func modelos_listos() -> bool:
	var todos := true
	for cual in _con_modelos:
		if cual == "playa":
			if not lugares.has("playa"):
				if CarreraPlaya.lista():
					_asegurar("playa")  # (con los modelos ya cargados: 0,1 a 0,2 s en el celular)
				else:
					todos = false
			continue
		var l: CarreraLugar = lugares[cual]
		if l.con_modelos:
			continue
		if l.modelos_cargados():
			l.poner_modelos()
			_adoptar(cual, l)  # (los materiales nuevos, con la niebla de ahora)
		else:
			todos = false
	return todos


## Arma en otro hilo los lugares que son todo piezas provisorias (armarlos lleva un rato: son cientos de formas
## hechas a mano en el script); la playa no, que carga sus modelos por su lado. Se llama una vez, con la Carrera ya
## en pantalla; lo que va terminando lo levanta recoger().
## Ojo con ese hilo: cada malla que crea le pide algo a la placa de video y se queda esperando a que el hilo del
## juego lo atienda (una vez por cuadro). Si el hilo del juego se pone a esperarlo a él, se traban los dos: al salir
## de una prueba con los lugares a medio armar, la ventana no cerraba nunca. Por eso nunca se lo espera trabado
## (ver _exit_tree) y el hilo no toca nada de este nodo (_armar_en_hilo es una función suelta).
func preparar_todos() -> void:
	if _tarea != -1:
		return
	CarreraLugar.texturas()
	var faltan: Array[String] = []
	for cual: String in ORDEN_HILO:
		if not lugares.has(cual) and CarreraLugar.DEFS.has(cual):
			faltan.append(cual)
	if faltan.is_empty():
		return
	_corte = [false]
	_tarea = WorkerThreadPool.add_task(_armar_en_hilo.bind(faltan, _hechos, _candado, _corte, _saltar), false, "Lugares de la Carrera")


static func _armar_en_hilo(faltan: Array[String], salida: Dictionary, candado: Mutex, corte: Array, saltar: Dictionary) -> void:
	for cual in faltan:
		if corte[0]:
			return
		candado.lock()
		var ya := saltar.has(cual)
		candado.unlock()
		if ya:
			continue
		var l := CarreraLugar.new(cual)
		candado.lock()
		salida[cual] = l
		candado.unlock()


## Levanta los lugares que el otro hilo ya terminó de armar.
func recoger() -> void:
	if _tarea == -1 and _hechos.is_empty():
		return
	if _tarea != -1 and WorkerThreadPool.is_task_completed(_tarea):
		WorkerThreadPool.wait_for_task_completion(_tarea)
		_tarea = -1
	_candado.lock()
	for cual: String in _hechos:
		if not lugares.has(cual):
			_adoptar(cual, _hechos[cual])
	_hechos.clear()
	_candado.unlock()


## Le avisa al otro hilo que no siga (termina el lugar en el que está y corta). Se llama al elegir un nivel: el
## lugar de esa carrera, si todavía no está, se arma acá de un saque, que es más rápido (el otro hilo tarda el triple,
## porque cada malla que crea espera al cuadro siguiente; y armando los dos a la vez, peor). Al volver al cartel,
## preparar_todos() retoma con lo que falte. En el modo libre no se lo corta: sigue armando mientras se corre (los
## lugares van haciendo falta de a uno, cada 168 m).
func cortar() -> void:
	_corte[0] = true


## Espera a que el otro hilo termine, atendiéndole mientras tanto lo que le pide a la placa de video (si no, quedan
## trabados los dos). Con tope. Solo para salir: en el juego es una espera larga (probado: 3,2 s).
func esperar_todos() -> void:
	if _tarea == -1:
		return
	var tope := Time.get_ticks_msec() + 4000
	while not WorkerThreadPool.is_task_completed(_tarea) and Time.get_ticks_msec() < tope:
		RenderingServer.force_sync()
		OS.delay_msec(2)
	recoger()


func _exit_tree() -> void:
	# (se sale con los lugares a medio armar: se le avisa al otro hilo que corte y se espera a que termine el lugar
	# en el que está)
	cortar()
	esperar_todos()
	_tarea = -1


## El lugar que toca a `s` metros de la largada.
func lugar_en(s: float) -> String:
	for k in range(_tramos.size() - 1, -1, -1):
		if s >= float(_tramos[k].desde):
			return _tramos[k].lugar
	return lugar


## ¿Hace falta el sol con sombras? (Si algo de lo que se ve es de un lugar con luz de verdad.)
func con_luz(dist: float) -> bool:
	return bool(LUGARES[lugar_en(dist - ATRAS)].luz) or bool(LUGARES[lugar_en(dist + VER * 0.6)].luz)


## Le pone a un tramo del piso lo del lugar que le toca.
func _vestir_piso(p: MeshInstance3D) -> void:
	var l: CarreraLugar = lugares.get(lugar_en(float(p.get_meta("s")) + TRAMO * 0.5))
	var borde: MeshInstance3D = p.get_child(0)
	if l != null:
		p.mesh = l.piso
		p.material_override = null
		borde.mesh = l.borde
		borde.visible = true
	else:  # (un lugar que todavía no está armado: sin piso hasta que esté)
		p.mesh = null
		borde.visible = false


## Arma una carrera nueva: `nivel` = {vel, largo, pausa, tipos}; con la misma semilla sale la misma.
func preparar(nivel: Dictionary, semilla: int) -> void:
	for lista: Array in [_obstaculos, _moviles, _pasan, _monedas, _decorado]:
		for o: Dictionary in lista:
			(o.nodo as Node).queue_free()
		lista.clear()
	if _vida.has("nodo"):
		(_vida.nodo as Node).queue_free()
	_vida = {}
	_vidas_cola.clear()
	if _rollers.has("nodo"):
		(_rollers.nodo as Node).queue_free()
	_rollers = {}
	_rollers_cola.clear()
	desde = 0.0
	lugar = String(nivel.get("lugar", "parque"))
	_asegurar(lugar)
	_tramos.clear()
	_tramos.append({"desde": -1000.0, "lugar": lugar})
	if _meta_vieja != null:
		_meta_vieja.queue_free()
		_meta_vieja = null
	filas.clear()
	_plan.clear()
	_i_fila = 0
	_i_moneda = 0
	_deco_s = -ATRAS
	_bandera_s = 30.0
	_rng.seed = semilla
	largo = float(nivel.largo)
	_generar(nivel)
	total_monedas = _plan.size()
	total_dificiles = _plan.filter(func(q: Dictionary) -> bool: return int(q.t) == 1).size()
	total_trampas = _plan.filter(func(q: Dictionary) -> bool: return int(q.t) == 2).size()
	total_ok = total_monedas - total_trampas
	if OS.is_debug_build() and Game.args.has("shot"):
		print("carrera: moneditas ", total_monedas, " (", total_dificiles, " difíciles, ", total_trampas, " tramposas) · vida a los ",
			int(_vida.get("s", -1.0)), " m · por carril ", [-1, 0, 1].map(func(k: int) -> int:
				return _plan.filter(func(q: Dictionary) -> bool: return roundi(float(q.x) / CARRIL) == k).size()),
			" · tramposas ", _plan.filter(func(q: Dictionary) -> bool: return int(q.t) == 2).map(func(q: Dictionary) -> String:
				return "%d%s" % [int(q.s), "↑" if float(q.y) > 1.2 else ""]),
			" · difíciles ", _plan.filter(func(q: Dictionary) -> bool: return int(q.t) == 1).map(func(q: Dictionary) -> int: return int(q.s)))
		print("carrera: filas ", filas.map(func(f: Dictionary) -> String: return "%d:%s" % [int(f.s), "".join((f.celdas as Array).map(func(c: String) -> String: return "A" if c == "alto" else ("v" if c == "bajo" else ("p" if c == "pasa" else "."))))]))
	for k in _pisos.size():
		_pisos[k].set_meta("s", -TRAMO * 2.0 + TRAMO * k)
		_pisos[k].position.z = -float(_pisos[k].get_meta("s"))
		_vestir_piso(_pisos[k])
	if _meta_nodo != null:
		_meta_nodo.queue_free()
	_meta_nodo = _poner("meta", Vector3(0, 0, -largo), 0.0, 1.0, Vector2.ZERO)
	avanzar(0.0, 0.0)


## Modo libre: agrega otro tramo después de la llegada, con la dificultad de `nivel` (la llegada de ahora pasa a ser
## un puesto de control y se arma otra al final del tramo nuevo). Hay que llamarla antes de que el tramo nuevo entre
## en vista (unos 100 m antes del puesto). `dist`: por dónde va Tiny (lo que quedó bien atrás se olvida).
func extender(nivel: Dictionary, dist: float) -> void:
	var atras := dist - 30.0
	var k := 0
	while k < filas.size() and k < _i_fila and float(filas[k].s) < atras:
		k += 1
	for j in k:
		filas.pop_front()
	_i_fila -= k
	k = 0
	while k < _plan.size() and k < _i_moneda and float(_plan[k].s) < atras:
		k += 1
	for j in k:
		_plan.pop_front()
	_i_moneda -= k
	desde = largo
	largo = desde + float(nivel.largo)
	lugar = String(nivel.get("lugar", lugar))
	_asegurar(lugar)
	_tramos.append({"desde": desde, "lugar": lugar})
	while _tramos.size() > 3:  # (lo que quedó dos puestos atrás ya no se ve)
		_tramos.pop_front()
	_generar(nivel)
	if _meta_vieja != null:
		_meta_vieja.queue_free()
	_meta_vieja = _meta_nodo
	_meta_nodo = _poner("meta", Vector3(0, 0, -largo), 0.0, 1.0, Vector2.ZERO)


## Lleva el mundo a `dist` metros de la largada: recicla el piso, arma lo que entra en vista y saca lo que quedó atrás.
func avanzar(dist: float, delta: float) -> void:
	_t += delta
	position.z = dist
	# (modo libre) el corazón que ya quedó atrás, o que se juntó, le deja el lugar al del tramo que sigue
	if not _vidas_cola.is_empty() and (_vida.is_empty() or bool(_vida.junta) or float(_vida.s) < dist - 6.0):
		if _vida.has("nodo"):
			(_vida.nodo as Node).queue_free()
		_vida = _vidas_cola.pop_front()
	if not _rollers_cola.is_empty() and (_rollers.is_empty() or bool(_rollers.junta) or float(_rollers.s) < dist - 6.0):
		if _rollers.has("nodo"):
			(_rollers.nodo as Node).queue_free()
		_rollers = _rollers_cola.pop_front()
	var curva := Vector2(0.00085 * sin(dist / 47.0) + 0.0004 * sin(dist / 19.0 + 1.3), 0.0011)
	for m in [mat, mat_moneda, mat_sombra, mat_vida, mat_destello, mat_destello_vida, mat_rollers, mat_destello_rollers]:
		m.set_shader_parameter("curva", curva)
	for m in [mat_moneda, mat_vida, mat_destello, mat_destello_vida, mat_rollers, mat_destello_rollers]:
		m.set_shader_parameter("corrido", dist)
	for tramo in _tramos:  # (solo los lugares que se están viendo)
		var l: CarreraLugar = lugares.get(tramo.lugar)
		if l != null:
			l.avanzar(delta)
			for m in l.mats:
				m.set_shader_parameter("curva", curva)
				m.set_shader_parameter("corrido", dist)
	var n := _pisos.size()
	for p in _pisos:
		var s: float = p.get_meta("s")
		if s + TRAMO < dist - ATRAS:
			s += TRAMO * n
			p.set_meta("s", s)
			p.position.z = -s
			_vestir_piso(p)
	var hasta := dist + VER
	_poner_decorado(hasta)
	while _i_fila < filas.size() and float(filas[_i_fila].s) < hasta:
		_poner_fila(filas[_i_fila])
		_i_fila += 1
	while _i_moneda < _plan.size() and float(_plan[_i_moneda].s) < hasta:
		var q: Dictionary = _plan[_i_moneda]
		var nodo := MeshInstance3D.new()
		nodo.mesh = _mallas["moneda"]
		nodo.position = Vector3(q.x, q.y, -float(q.s))
		add_child(nodo)
		_monedas.append({"s": q.s, "x": q.x, "y": q.y, "t": q.t, "nodo": nodo, "junta": false})
		_i_moneda += 1
	if not _vida.is_empty() and not _vida.has("nodo") and float(_vida.s) < hasta:
		var v := MeshInstance3D.new()
		v.mesh = _mallas["vida"]
		v.position = Vector3(_vida.x, VIDA_Y, -float(_vida.s))
		add_child(v)
		_vida["nodo"] = v
	if not _rollers.is_empty() and not _rollers.has("nodo") and float(_rollers.s) < hasta and _mallas.has("rollers"):
		var r := MeshInstance3D.new()
		r.mesh = _mallas["rollers"]
		r.position = Vector3(_rollers.x, ROLLERS_Y, -float(_rollers.s))
		r.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(r)
		_rollers["nodo"] = r
	if _rollers.has("nodo") and not _rollers.junta:  # giran despacio y suben y bajan
		var r: Node3D = _rollers.nodo
		r.rotation.y = _t * 2.4
		r.rotation.z = 0.12 * sin(_t * 2.1)
		r.position.y = ROLLERS_Y + 0.09 * sin(_t * 3.0)
	if _vida.has("nodo") and not _vida.junta:  # el corazón late y se hamaca
		var v: Node3D = _vida.nodo
		v.rotation.y = sin(_t * 2.2) * 0.7
		v.position.y = VIDA_Y + 0.1 * sin(_t * 3.4)
		v.scale = Vector3.ONE * (1.0 + 0.08 * sin(_t * 6.8))
	for m in _monedas:
		if not m.junta:  # giran y suben y bajan, en ola a lo largo de la fila
			var nodo: Node3D = m.nodo
			nodo.rotation.y = _t * 3.6 + float(m.s) * 0.35
			nodo.position.y = float(m.y) + 0.06 * sin(_t * 3.2 - float(m.s) * 0.9)
	# Lo que viene de frente: se cruza con Tiny justo en `cruce`, corra ella a la velocidad que corra (avanza según
	# lo que avanza ella, no según el reloj: así siempre hay tiempo de esquivarlo y el piloto de las pruebas lo ve
	# como un obstáculo más). Antes de activarse espera quieto a lo lejos; después de cruzarla, sigue de largo.
	for m in _moviles:
		if m.tocado:
			continue
		var f := (dist - (float(m.cruce) - float(m.desde))) / float(m.desde)
		var s := float(m.cruce) + float(m.viaje) * (1.0 - maxf(f, 0.0))
		var eje: Node3D = m.eje
		if m.rueda:
			eje.rotation.x += (float(m.s) - s) / float(m.radio)
		else:  # (el pez globo: nada, no rueda)
			eje.position.y = float(m.radio) + 0.2 + 0.12 * sin(_t * 3.0)
			eje.rotation.z = 0.14 * sin(_t * 2.2)
		m.s = s
		(m.nodo as Node3D).position.z = -s
		var aviso: Node3D = m.aviso
		aviso.visible = f > 0.0 and f < 1.0
		aviso.scale = Vector3.ONE * (1.0 + 0.14 * sin(_t * 9.0))
	while not _moviles.is_empty() and float(_moviles[0].s) < dist - ATRAS:
		((_moviles.pop_front() as Dictionary).nodo as Node).queue_free()
	# Lo que cruza de costado: espera lejos y alto; cuando a Tiny le faltan `desde` metros, viene bajando hacia el
	# camino, frena sobre los tres carriles justo cuando ella llega y sigue de largo hacia el otro lado. Como lo que
	# viene de frente, se mueve según lo que avanza ella: siempre hay el mismo tiempo para agacharse.
	for p in _pasan:
		if p.tocado:
			continue
		var f := (dist - (float(p.s) - float(p.desde))) / float(p.desde)
		var falta := 1.0 - clampf(f, 0.0, 1.7)  # 1 lejos, 0 sobre el camino, negativo cuando ya pasó
		var lado := float(p.lado)
		var vuela: Node3D = p.vuela
		# (cuando Tiny ya pasó, sube enseguida: si no, quedaba entre ella y la cámara, que viene 4 m atrás, y la tapaba)
		var pasado := maxf(dist - float(p.s) - 0.6, 0.0)
		vuela.position = Vector3(lado * PASA_LEJOS * signf(falta) * pow(absf(falta), 2.2),
			PASA_Y + PASA_SUBE * smoothstep(0.3, 1.0, absf(falta)) + 0.05 * sin(_t * 3.1 + float(p.s)) + pasado * 1.15, 0.0)
		vuela.rotation.z = -lado * 0.16 * smoothstep(0.05, 0.7, absf(falta)) * signf(falta)
		var aviso: Node3D = p.aviso
		aviso.visible = f > 0.0 and f < 1.0
		aviso.scale = Vector3(1.0, 1.0, 1.0 + 0.2 * sin(_t * 9.0))
		if p.sombra != null:
			var sombra: Node3D = p.sombra
			sombra.position.x = vuela.position.x
			sombra.visible = absf(falta) < 0.45
	while not _pasan.is_empty() and float(_pasan[0].s) < dist - ATRAS:
		((_pasan.pop_front() as Dictionary).nodo as Node).queue_free()
	var atras := dist - ATRAS
	for lista: Array in [_obstaculos, _monedas, _decorado]:
		while not lista.is_empty() and float(lista[0].s) < atras:
			((lista.pop_front() as Dictionary).nodo as Node).queue_free()


## ¿Viene algo de costado y ya es hora de agacharse? (faltan menos de `metros` para cruzarse: para mostrar la flecha
## de agacharse las primeras veces, justo cuando hay que hacerlo)
func pasa_cerca(dist: float, metros: float) -> bool:
	for p in _pasan:
		var falta := float(p.s) - dist
		if not p.tocado and falta > 0.0 and falta < metros:
			return true
	return false


## ¿Tiny choca algo? `x`: dónde está de costado; `pies`: a qué altura tiene los pies; `agachada`: va deslizándose
## por el piso (pasa por debajo de lo que cruza de costado). Devuelve el obstáculo (que sale volando) o un
## diccionario vacío.
func chocar(dist: float, x: float, pies: float, agachada := false) -> Dictionary:
	for p in _pasan:  # lo que cruza a la altura de la cabeza: en cualquier carril, salvo agachada
		if p.tocado or agachada or absf(float(p.s) - dist) > 0.45:
			continue
		p.tocado = true
		(p.aviso as Node3D).visible = false
		if p.sombra != null:
			(p.sombra as Node3D).visible = false
		var vuela: Node3D = p.vuela
		var tw := vuela.create_tween().set_parallel()
		tw.tween_property(vuela, "position", vuela.position + Vector3(-float(p.lado) * 2.6, 2.4, -4.0), 0.5) \
			.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_property(vuela, "rotation", Vector3(-0.9, vuela.rotation.y, float(p.lado) * 1.1), 0.5)
		tw.tween_property(vuela, "scale", Vector3.ONE * 0.01, 0.2).set_delay(0.35)
		return p
	for lista: Array in [_obstaculos, _moviles]:
		for o: Dictionary in lista:
			if o.tocado or absf(float(o.s) - dist) > 0.6 or absf(float(o.x) - x) > 0.72:
				continue
			if o.alto or pies < 0.3:
				o.tocado = true
				var nodo: Node3D = o.nodo
				var lado := signf(float(o.x) - x) if absf(float(o.x) - x) > 0.05 else (1.0 if _rng.randf() < 0.5 else -1.0)
				var tw := nodo.create_tween().set_parallel()
				tw.tween_property(nodo, "position", nodo.position + Vector3(lado * 2.2, 1.6, -3.5), 0.45) \
					.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
				tw.tween_property(nodo, "rotation", Vector3(-1.2, lado * 1.5, lado * 0.8), 0.45)
				tw.tween_property(nodo, "scale", Vector3.ONE * 0.01, 0.2).set_delay(0.3)
				return o
	return {}


## Junta las moneditas que Tiny toca en este cuadro; devuelve cuántas.
func juntar(dist: float, x: float, pies: float) -> int:
	var cuantas := 0
	for m in _monedas:
		if m.junta or absf(float(m.s) - dist) > 0.75 or absf(float(m.x) - x) > 0.7:
			continue
		if float(m.y) - MONEDA_Y > pies + 0.4:  # las del arco de un salto: hay que saltar
			continue
		m.junta = true
		cuantas += 1
		var nodo: Node3D = m.nodo
		# se agranda de golpe, sube girando rápido y se achica; y suelta un puñado de estrellitas
		var tw := nodo.create_tween().set_parallel()
		tw.tween_property(nodo, "scale", Vector3.ONE * 1.45, 0.07).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_property(nodo, "position:y", nodo.position.y + 0.95, 0.3).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_property(nodo, "rotation:y", nodo.rotation.y + 12.0, 0.3)
		tw.tween_property(nodo, "scale", Vector3.ONE * 0.05, 0.16).set_delay(0.14)
		tw.chain().tween_callback(nodo.hide)
		_chispear(_chispas, nodo.position + Vector3(0, 0.1, 0))
	return cuantas


## Una fuente de chispas (estrellitas o corazoncitos) que se dispara de un saque cuando se junta algo.
func _chispero(textura: String, cuantas: int, lado: float, fuerza: float) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.emitting = false
	p.one_shot = true
	p.amount = cuantas
	p.lifetime = 0.6
	p.explosiveness = 1.0
	p.direction = Vector3.UP
	p.spread = 180.0
	p.initial_velocity_min = fuerza * 0.45
	p.initial_velocity_max = fuerza
	p.gravity = Vector3(0, -5.0, 0)
	p.angle_min = 0.0
	p.angle_max = 360.0
	p.angular_velocity_min = -220.0
	p.angular_velocity_max = 220.0
	p.scale_amount_min = 0.5
	p.scale_amount_max = 1.0
	var achica := Curve.new()
	achica.add_point(Vector2(0.0, 1.0))
	achica.add_point(Vector2(0.55, 0.9))
	achica.add_point(Vector2(1.0, 0.0))
	p.scale_amount_curve = achica
	var cuadro := QuadMesh.new()
	cuadro.size = Vector2(lado, lado)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.billboard_keep_scale = true
	m.albedo_texture = load(textura)
	cuadro.material = m
	p.mesh = cuadro
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(p)
	return p


## Dispara la fuente de chispas que sigue en la ronda, en ese punto.
func _chispear(fuentes: Array[CPUParticles3D], en: Vector3) -> void:
	if fuentes.is_empty():
		return
	var p: CPUParticles3D = fuentes.pop_front()
	fuentes.append(p)
	p.position = en
	p.restart()
	p.emitting = true


## ¿Tiny agarra los rollers?
func juntar_rollers(dist: float, x: float) -> bool:
	if _rollers.is_empty() or _rollers.junta or not _rollers.has("nodo"):
		return false
	if absf(float(_rollers.s) - dist) > 0.9 or absf(float(_rollers.x) - x) > 0.75:
		return false
	_rollers.junta = true
	var nodo: Node3D = _rollers.nodo
	_chispear(_chispas, nodo.position)
	_chispear(_chispas, nodo.position + Vector3(0, 0.4, 0))
	var tw := nodo.create_tween().set_parallel()
	tw.tween_property(nodo, "position:y", nodo.position.y + 0.9, 0.3).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(nodo, "scale", Vector3.ONE * 1.5, 0.16)
	tw.tween_property(nodo, "scale", Vector3.ONE * 0.05, 0.14).set_delay(0.18)
	tw.chain().tween_callback(nodo.hide)
	return true


## Dónde están los rollers que vienen (para el piloto de las pruebas), o {}.
func rollers_proximos(dist: float, hasta: float) -> Dictionary:
	if _rollers.has("nodo") and not _rollers.junta and float(_rollers.s) > dist + 0.3 and float(_rollers.s) < dist + hasta:
		return {"s": _rollers.s, "x": _rollers.x}
	return {}


## ¿Tiny agarra el corazón de la vida? (Hay uno por carrera.)
func juntar_vida(dist: float, x: float) -> bool:
	if _vida.is_empty() or _vida.junta or not _vida.has("nodo"):
		return false
	if absf(float(_vida.s) - dist) > 0.8 or absf(float(_vida.x) - x) > 0.75:
		return false
	_vida.junta = true
	var nodo: Node3D = _vida.nodo
	_chispear(_chispas_vida, nodo.position)
	var tw := nodo.create_tween().set_parallel()
	tw.tween_property(nodo, "position:y", nodo.position.y + 1.4, 0.36).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(nodo, "scale", Vector3.ONE * 1.7, 0.2)
	tw.tween_property(nodo, "scale", Vector3.ONE * 0.05, 0.14).set_delay(0.22)
	tw.chain().tween_callback(nodo.hide)
	return true


## La monedita sin juntar más cercana por delante (para el piloto "codicioso" de las pruebas), o {}. Si el corazón de
## la vida está más cerca, va él (con "y" = MONEDA_Y: se agarra desde el piso).
func moneda_proxima(dist: float, hasta: float) -> Dictionary:
	if _vida.has("nodo") and not _vida.junta and float(_vida.s) > dist + 0.3 and float(_vida.s) < dist + hasta + 3.0:
		return {"s": _vida.s, "x": _vida.x, "y": MONEDA_Y}
	for m in _monedas:
		if not m.junta and float(m.s) > dist + 0.3 and float(m.s) < dist + hasta:
			return m
	return {}


## La próxima fila de obstáculos por delante (para el piloto automático de las pruebas), o {}.
func fila_proxima(dist: float) -> Dictionary:
	for f in filas:
		if float(f.s) > dist - 0.4:
			return f
	return {}


# ---------------------------------------------------------------------------------------------- el recorrido

## Las filas de obstáculos de toda la carrera (y después, las moneditas: _sembrar). Siempre queda un camino: el
## carril "guía" pasa a lo sumo al carril de al lado entre una fila y la otra.
func _generar(nivel: Dictionary) -> void:
	var vel := float(nivel.vel)
	var paso := vel * float(nivel.pausa)
	var bolsa: Array[String] = []
	var tipos: Dictionary = nivel.tipos
	for t: String in tipos:
		for k in int(tipos[t]):
			bolsa.append(t)
	var s := desde + (30.0 if desde <= 0.0 else 20.0)
	var guia := 1
	while s < largo - 22.0:
		var tipo: String = bolsa[_rng.randi() % bolsa.size()]
		var celdas := ["", "", ""]
		var nueva := guia
		var viene := -1  # por qué carril viene algo de frente (-1: nada)
		match tipo:
			"movil":  # algo que viene de frente por el carril por el que se venía: hay que correrse a tiempo
				celdas[guia] = "alto"
				nueva = _vecino(guia)
				viene = guia
			"uno":  # algo alto justo en el carril por el que se venía: hay que cambiar
				celdas[guia] = "alto"
				nueva = _vecino(guia)
			"dos":  # dos altos: queda un carril
				nueva = _vecino(guia) if _rng.randf() < 0.75 else guia
				for c in 3:
					if c != nueva:
						celdas[c] = "alto"
			"pasa":  # algo que cruza de costado a la altura de la cabeza, sobre los tres carriles: hay que agacharse
				celdas = ["pasa", "pasa", "pasa"]
			"valla":  # una valla en el carril por el que se venía: se salta (o se esquiva)
				celdas[guia] = "bajo"
			"valla3":  # vallas en los tres: hay que saltar
				celdas = ["bajo", "bajo", "bajo"]
			"mixto":  # dos altos y una valla: hay que ir a ese carril y saltar
				nueva = _vecino(guia) if _rng.randf() < 0.6 else guia
				for c in 3:
					celdas[c] = "bajo" if c == nueva else "alto"
		# (qué es cada obstáculo se decide acá: las moneditas tramposas necesitan saberlo)
		var modelos := ["", "", ""]
		var altos: Array = LUGARES[lugar].altos
		var bajos: Array = LUGARES[lugar].bajos
		for c in 3:
			if celdas[c] == "alto":
				modelos[c] = altos[_rng.randi() % altos.size()]
			elif celdas[c] == "bajo":
				modelos[c] = bajos[0] if bajos.size() == 1 else bajos[_rng.randi() % bajos.size()]
		var fila := {"s": s, "celdas": celdas, "guia": nueva, "modelos": modelos}
		var paso_fila := paso * _rng.randf_range(0.92, 1.2)
		var moviles: Array = LUGARES[lugar].get("moviles", [])
		if viene >= 0 and not moviles.is_empty():
			# Se cruza con Tiny en `s`: arranca `viaje` metros más allá y hace ese camino mientras ella corre los
			# `desde` metros de antes. La fila que sigue va más lejos: en ese tramo de su carril no puede haber nada.
			var cual: Array = moviles[_rng.randi() % moviles.size()]
			var viaje := clampf(paso * 1.5 - 4.0, 8.0, 20.0)
			modelos[viene] = cual[0]
			fila["movil"] = {"carril": viene, "viaje": viaje, "desde": viaje / float(nivel.get("movil_k", MOVIL_K)),
				"radio": cual[1], "rueda": cual[2]}
			paso_fila += paso * 0.5
		var pasan: Array = LUGARES[lugar].get("pasan", [])
		if tipo == "pasa" and not pasan.is_empty():
			fila["pasa"] = {"cual": pasan[_rng.randi() % pasan.size()], "lado": -1.0 if _rng.randf() < 0.5 else 1.0,
				"desde": clampf(vel * PASA_SEG, 14.0, 30.0)}
			paso_fila += paso * 0.3  # (la que sigue, un poco más lejos: hay que levantarse)
		elif tipo == "pasa":
			fila["celdas"] = ["", "", ""]
		filas.append(fila)
		guia = nueva
		s += paso_fila
	_sembrar(nivel)


func _vecino(carril: int) -> int:
	if carril != 1:
		return 1
	return 0 if _rng.randf() < 0.5 else 2


## Las moneditas de toda la carrera y el corazón de la vida. Pedido de Ezequiel (24/11/2026): "Hay demasiadas
## moneditas y casi que indicando el camino correcto, lo ideal es que estén casi aleatorias. En las dificultades
## más altas, que haya monedas en posiciones tramposas o difíciles, que si las agarrás haya mucha chance de que
## choques o que choques sí o sí". `nivel.monedas` = {cada, arcos, dificiles, trampas} (ver LEVELS en carrera.gd):
##  - comunes: grupitos sueltos de 1 a 4, cada "cada" metros en promedio, en cualquier carril (a veces en diagonal),
##    siempre donde se pueden juntar sin apuro (_libre); y, en parte de las vallas, un arco para juntar saltando;
##  - difíciles (por cada obstáculo alto, con chance "dificiles"): una fila que termina al filo del obstáculo (hay
##    que salir del carril apenas se agarra la última) o un par apenas se lo pasa (hay que meterse enseguida);
##  - tramposas (chance "trampas"): una flotando arriba de un regalo (para agarrarla hay que saltar contra él: se
##    choca sí o sí) o pegada adelante del obstáculo (casi no da tiempo de salir).
func _sembrar(nivel: Dictionary) -> void:
	var vel := float(nivel.vel)
	var cfg: Dictionary = nivel.monedas
	var tramo_largo := largo - desde
	for f in filas:
		if float(f.s) < desde:  # (modo libre: las filas de los tramos de antes ya tienen sus moneditas)
			continue
		var celdas: Array = f.celdas
		var fs := float(f.s)
		var arco := false
		for c in 3:
			var x := float(c - 1) * CARRIL
			if celdas[c] == "alto":
				var r := _rng.randf()
				var sale: bool = (c > 0 and celdas[c - 1] != "alto") or (c < 2 and celdas[c + 1] != "alto")  # hay un carril de al lado sin nada alto
				if r < float(cfg.trampas):
					if (f.modelos as Array)[c] in (LUGARES[lugar].arriba as Array) and _rng.randf() < 0.5:
						_moneda_en(x, 1.74, fs, 2)
					else:
						_moneda_en(x, MONEDA_Y, fs - 0.66, 2)
				elif r < float(cfg.trampas) + float(cfg.dificiles):
					if sale and _rng.randf() < 0.6:
						for k in 2 + _rng.randi() % 2:
							_moneda_en(x, MONEDA_Y, fs - vel * 0.2 - MONEDA_PASO * k, 1)
					else:
						_moneda_en(x, MONEDA_Y, fs + 1.35, 1)
						_moneda_en(x, MONEDA_Y, fs + 1.35 + MONEDA_PASO, 1)
			elif celdas[c] == "bajo" and not arco and _rng.randf() < float(cfg.arcos):
				arco = true  # (un arco por fila: en la de tres vallas, en una sola)
				var aire := vel * (CarreraTiny.SALTO_AIRE.y - CarreraTiny.SALTO_AIRE.x)
				for k in 3:
					var u := 0.2 + 0.3 * k
					_moneda_en(x, MONEDA_Y + 0.78 * sin(u * PI), fs + aire * (u - 0.5) * 0.9, 0)
	var grupos := int((tramo_largo - 40.0) / float(cfg.cada))
	var tramo := (tramo_largo - 30.0) / float(maxi(grupos, 1))
	var margen := vel * float(cfg.margen)
	for i in grupos:
		# (el carril se sortea una sola vez y después se le busca lugar: sorteando todo de nuevo en cada intento, los
		# grupos terminaban casi siempre en el carril libre de la fila siguiente, o sea marcando el camino)
		var c := _rng.randi() % 3
		var cuantas: int = [1, 2, 2, 3, 3, 3, 4][_rng.randi() % 7]
		var c2 := _vecino(c) if cuantas >= 3 and _rng.randf() < 0.18 else c  # (a veces en diagonal, al carril de al lado)
		for intento in 8:
			var s0 := desde + 14.0 + (float(i) + _rng.randf()) * tramo
			var bien := true
			for k in cuantas:
				var sk := s0 + MONEDA_PASO * k
				if not _libre(c, sk, margen, vel) or (c2 != c and not _libre(c2, sk, margen, vel)):
					bien = false
					break
			if not bien:
				continue
			for k in cuantas:
				var u := float(k) / float(maxi(cuantas - 1, 1))
				_moneda_en(lerpf(float(c - 1), float(c2 - 1), u) * CARRIL, MONEDA_Y, s0 + MONEDA_PASO * k, 0)
			break
	# El corazón de la vida: uno por carrera, entre un tercio y dos tercios del camino, en un lugar despejado.
	for intento in 30:
		var sv := desde + tramo_largo * _rng.randf_range(0.35, 0.7)
		var cv := _rng.randi() % 3
		var bien := true
		for f in filas:
			if absf(float(f.s) - sv) < 4.5 and (f.celdas as Array)[cv] != "":
				bien = false
		if bien:
			var xv := float(cv - 1) * CARRIL
			_plan.assign(_plan.filter(func(q: Dictionary) -> bool: return absf(float(q.s) - sv) > 2.0 or absf(float(q.x) - xv) > 0.6))
			if _vida.is_empty():
				_vida = {"s": sv, "x": xv, "junta": false}
			else:  # (modo libre: el de este tramo espera a que pase el anterior)
				_vidas_cola.append({"s": sv, "x": xv, "junta": false})
			break
	# Los rollers: uno por carrera (en el modo libre, en la mitad de los tramos), en el primer tercio y en un lugar
	# despejado, lejos del corazón. (Prueba, --rollers: a los 14 m, en el carril del medio.)
	if _mallas.has("rollers") and (desde < 1.0 or _rng.randf() < 0.5):
		for intento in 30:
			var sr := desde + tramo_largo * _rng.randf_range(0.12, 0.3)
			var cr := _rng.randi() % 3
			if Game.args.has("rollers") and desde < 1.0:
				sr = 14.0
				cr = 1
			var libre_r := true
			for f in filas:
				if absf(float(f.s) - sr) < 5.0 and (f.celdas as Array)[cr] != "":
					libre_r = false
			if libre_r:
				var xr := float(cr - 1) * CARRIL
				_plan.assign(_plan.filter(func(q: Dictionary) -> bool: return absf(float(q.s) - sr) > 2.2 or absf(float(q.x) - xr) > 0.6))
				if _rollers.is_empty():
					_rollers = {"s": sr, "x": xr, "junta": false}
				else:
					_rollers_cola.append({"s": sr, "x": xr, "junta": false})
				break
	_plan.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a.s) < float(b.s))


func _moneda_en(x: float, y: float, s: float, t: int) -> void:
	if s > desde + 10.0 and s < largo - 3.0:
		_plan.append({"x": x, "y": y, "s": s, "t": t})


## ¿Va una monedita común en ese carril, a `s` metros? No delante de algo alto (tienen que quedar `margen` metros
## para salir del carril después de agarrarla) ni pegada atrás, ni donde se salta una valla, ni encima de otra.
func _libre(c: int, s: float, margen: float, vel: float) -> bool:
	for f in filas:
		var d := s - float(f.s)
		var cel: String = (f.celdas as Array)[c]
		if cel == "alto" and d > -margen and d < 2.4:
			return false
		if cel == "bajo" and absf(d) < vel * 0.5:
			return false
		if cel == "pasa" and absf(d) < vel * 0.45:
			return false
	var x := float(c - 1) * CARRIL
	for q in _plan:
		if absf(float(q.s) - s) < 1.3 and absf(float(q.x) - x) < 0.6:
			return false
	return true


func _poner_fila(f: Dictionary) -> void:
	if f.has("pasa"):
		_poner_pasa(f)
		return
	var celdas: Array = f.celdas
	for c in 3:
		if celdas[c] == "":
			continue
		var alto: bool = celdas[c] == "alto"
		var nombre: String = (f.modelos as Array)[c]
		var x := float(c - 1) * CARRIL
		if f.has("movil") and int(f.movil.carril) == c:
			_poner_movil(nombre, x, f)
			continue
		var nodo := _poner(nombre, Vector3(x, 0, -float(f.s)), _rng.randf_range(-6.0, 6.0) if alto else 0.0, 1.0,
			Vector2(1.5, 1.4) if alto else Vector2(1.3, 0.7))
		_obstaculos.append({"s": float(f.s), "x": x, "alto": alto, "nodo": nodo, "tocado": false})


## Un obstáculo que viene de frente (pedido de Ezequiel, 01/12/2026: "introduzcamos obstáculos móviles, en principio
## de frente"): algo que rueda por su carril hacia Tiny (una pelota, una bola de Navidad, un chicle gigante...) o, en
## el fondo del mar, un pez globo que nada. Hay que cambiar de carril: no se salta. Delante lleva tres flechitas en el
## piso que avisan por dónde viene. Cómo se mueve: ver avanzar().
func _poner_movil(nombre: String, x: float, f: Dictionary) -> void:
	var datos: Dictionary = f.movil
	var radio := float(datos.radio)
	var movil := Node3D.new()
	movil.position = Vector3(x, 0, -(float(f.s) + float(datos.viaje)))
	add_child(movil)
	var eje := Node3D.new()  # el centro de la pelota: lo que gira
	eje.position.y = radio
	movil.add_child(eje)
	var malla := MeshInstance3D.new()
	var barra := nombre.find("/")
	if barra > 0:  # (las de los lugares con luz traen sus materiales y hacen sombra de verdad)
		malla.mesh = (lugares[nombre.substr(0, barra)] as CarreraLugar).cosas[nombre]
	else:
		malla.mesh = _mallas[nombre]
		malla.material_override = mat
		malla.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var sombra := MeshInstance3D.new()
		sombra.mesh = _plano
		sombra.material_override = mat_sombra
		sombra.scale = Vector3(radio * 2.7, 1.0, radio * 2.5)
		sombra.position.y = 0.025
		sombra.extra_cull_margin = 12.0
		sombra.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		movil.add_child(sombra)
	malla.position.y = -radio  # (las mallas vienen apoyadas en el piso: así gira sobre su centro)
	malla.extra_cull_margin = 12.0
	eje.add_child(malla)
	var aviso := MeshInstance3D.new()
	aviso.mesh = _mallas["aviso"]
	aviso.material_override = mat
	aviso.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	aviso.position = Vector3(0, 0.03, radio + 0.6)
	aviso.extra_cull_margin = 12.0
	aviso.visible = false
	movil.add_child(aviso)
	_moviles.append({"s": float(f.s) + float(datos.viaje), "x": x, "alto": true, "nodo": movil, "tocado": false,
		"cruce": float(f.s), "viaje": float(datos.viaje), "desde": float(datos.desde), "radio": radio,
		"rueda": bool(datos.rueda), "eje": eje, "aviso": aviso})


## Algo que cruza de costado a la altura de la cabeza (pedido de Ezequiel, 01/12/2026: "obstáculos móviles [...] de
## los costados (pero con altura) y el jugador tendrá que agacharse (se desliza corriendo)"): un pasacalle con globos
## en el parque, el trineo con los renos en la nieve, un cardumen en el mar... Mide más de 4 m de punta a punta:
## cubre los tres carriles, así que no se esquiva cambiando de carril ni saltando: hay que agacharse. En el piso,
## donde va a cruzar, una franja de flechitas avisa. Cómo se mueve: ver avanzar().
func _poner_pasa(f: Dictionary) -> void:
	var datos: Dictionary = f.pasa
	var nombre: String = datos.cual
	var lado := float(datos.lado)
	var nodo := Node3D.new()  # se queda donde va a cruzar; lo que viene de costado es `vuela`
	nodo.position = Vector3(0, 0, -float(f.s))
	add_child(nodo)
	var vuela := MeshInstance3D.new()
	var sombra: MeshInstance3D = null
	var barra := nombre.find("/")
	if barra > 0:  # (las de los lugares con luz traen sus materiales y hacen sombra de verdad)
		vuela.mesh = (lugares[nombre.substr(0, barra)] as CarreraLugar).cosas[nombre]
	else:
		vuela.mesh = _mallas[nombre]
		vuela.material_override = mat
		vuela.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		sombra = MeshInstance3D.new()
		sombra.mesh = _plano
		sombra.material_override = mat_sombra
		sombra.scale = Vector3(4.6, 1.0, 0.9)
		sombra.position.y = 0.025
		sombra.extra_cull_margin = 14.0
		sombra.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		sombra.visible = false
		nodo.add_child(sombra)
	vuela.extra_cull_margin = 16.0
	vuela.position = Vector3(lado * PASA_LEJOS, PASA_Y + PASA_SUBE, 0)
	if lado > 0.0:  # (las piezas miran hacia +x: que miren hacia donde van)
		vuela.rotation.y = PI
	nodo.add_child(vuela)
	var aviso := MeshInstance3D.new()
	aviso.mesh = _mallas["aviso_pasa"]
	aviso.material_override = mat
	aviso.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	aviso.position = Vector3(0, 0.03, 0.5)
	aviso.extra_cull_margin = 14.0
	aviso.visible = false
	nodo.add_child(aviso)
	_pasan.append({"s": float(f.s), "nodo": nodo, "vuela": vuela, "tocado": false, "lado": lado,
		"desde": float(datos.desde), "aviso": aviso, "sombra": sombra})


# ------------------------------------------------------------------------------------------------ el decorado

func _poner_decorado(hasta: float) -> void:
	while _deco_s < hasta:
		var con_luz_ahi: CarreraLugar = lugares.get(lugar_en(_deco_s))
		if con_luz_ahi != null:
			con_luz_ahi.decorar(self, _deco_s, _rng)
		if _deco_s >= _bandera_s:
			_bandera_s += 58.0
			if absf(_deco_s - largo) > 20.0:
				_decorar("banderines", Vector3(0, 0, -_deco_s), 0.0, 1.0, Vector2.ZERO)
		_deco_s += _rng.randf_range(4.2, 6.6)


func _decorar(nombre: String, en: Vector3, giro: float, escala: float, sombra: Vector2, deforma := Vector3.ONE) -> MeshInstance3D:
	var nodo := _poner(nombre, en, giro, escala, sombra)
	nodo.scale *= deforma
	_decorado.append({"s": -en.z, "nodo": nodo})
	return nodo


## Para los lugares que arman su decorado aparte (CarreraPlaya.decorar): pone una cosa al costado del camino.
func decorar(nombre: String, en: Vector3, giro: float, escala: float, sombra: Vector2) -> MeshInstance3D:
	return _decorar(nombre, en, giro, escala, sombra)


## Pone una malla en el mundo con su sombra redonda debajo (`sombra`: ancho y fondo en m; cero = sin sombra).
func _poner(nombre: String, en: Vector3, giro: float, escala: float, sombra: Vector2) -> MeshInstance3D:
	var nodo := MeshInstance3D.new()
	var barra := nombre.find("/")
	if barra > 0:  # (las cosas de los lugares con luz traen sus materiales y hacen sombra de verdad: sin la redonda)
		nodo.mesh = (lugares[nombre.substr(0, barra)] as CarreraLugar).cosas[nombre]
		sombra = Vector2.ZERO
	else:
		nodo.mesh = _mallas[nombre]
		nodo.material_override = mat
		if not (nombre in ["meta", "banderines"]):  # (lo demás del parque lleva su sombra redonda)
			nodo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	nodo.position = en
	nodo.rotation_degrees.y = giro
	nodo.scale = Vector3.ONE * escala
	nodo.extra_cull_margin = 12.0  # (la curva del camino corre las cosas de donde el motor cree que están)
	add_child(nodo)
	if sombra != Vector2.ZERO:
		var s := MeshInstance3D.new()
		s.mesh = _plano
		s.material_override = mat_sombra
		s.scale = Vector3(sombra.x, 1.0, sombra.y)
		s.position.y = 0.025 / maxf(escala, 0.01)
		s.rotation_degrees.y = -giro
		s.extra_cull_margin = 12.0
		s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		nodo.add_child(s)
	return nodo


# -------------------------------------------------------------------------------------------------- las mallas

func _armar_mallas() -> void:
	# (las cosas del parque, que estaban acá, son desde el 15/12/2026 las de un lugar con luz: CarreraPiezas)
	_mallas["aviso"] = _aviso()
	_mallas["aviso_pasa"] = _aviso_pasa()
	# Las moneditas y el corazón: la pieza (que brilla) y, en otra superficie, sus destellos. La pieza es el modelo
	# de Meshy (assets/carrera/comun/); si faltara, la de antes, armada con formas.
	var moneda := ArrayMesh.new()
	if not _modelo_en(moneda, COMUN + "moneda.glb", mat_moneda):
		_moneda().en_malla(moneda, mat_moneda)
	Formas.new().destello(Vector3(0.24, 0.22, 0.05), 0.15, 0.1).destello(Vector3(-0.27, -0.12, 0.05), 0.12, 0.55) \
		.destello(Vector3(0.05, -0.3, -0.05), 0.1, 0.8).en_malla(moneda, mat_destello)
	_mallas["moneda"] = moneda
	var vida := ArrayMesh.new()
	if not _modelo_en(vida, COMUN + "corazon.glb", mat_vida):
		_corazon_vida().en_malla(vida, mat_vida)
	var luces := Formas.new().destello(Vector3(0, 0.02, -0.12), 0.95, 0.0, true)
	for k in 6:
		var a := TAU * k / 6.0 + 0.4
		luces.destello(Vector3(cos(a) * 0.52, sin(a) * 0.46 + 0.03, 0.1), 0.16 if k % 2 == 0 else 0.12, float(k) / 6.0)
	luces.en_malla(vida, mat_destello_vida)
	_mallas["vida"] = vida
	var rollers := _rollers_malla()
	if rollers != null:
		var luces_r := Formas.new().destello(Vector3(0, 0.0, -0.1), 1.25, 0.0, true)
		for k in 6:
			var a := TAU * k / 6.0 + 0.2
			luces_r.destello(Vector3(cos(a) * 0.62, sin(a) * 0.5, 0.1), 0.17 if k % 2 == 0 else 0.12, float(k) / 6.0)
		luces_r.en_malla(rollers, mat_destello_rollers)
		_mallas["rollers"] = rollers
	_mallas["banderines"] = _banderines()
	_mallas["meta"] = _meta()


## Suma a `m` la malla de un modelo de Meshy (un .glb con una malla y su textura de color), dibujada con ese
## material, que pasa a tomar el color de la textura. Devuelve si pudo.
## Los rollers que se juntan: el par, uno al lado del otro y un poco abiertos, más grandes que los que se pone Tiny
## (el mismo modelo: assets/carrera/comun/rollers.glb). null si el modelo no está.
func _rollers_malla() -> ArrayMesh:
	var ruta := COMUN + "rollers.glb"
	if not ResourceLoader.exists(ruta):
		return null
	_rollers_escena = load(ruta) as PackedScene
	var nodo := _rollers_escena.instantiate()
	var piezas := nodo.find_children("*", "MeshInstance3D", true, false)
	if piezas.is_empty():
		nodo.free()
		return null
	var malla: Mesh = (piezas[0] as MeshInstance3D).mesh
	var original := malla.surface_get_material(0) as BaseMaterial3D
	var datos := malla.surface_get_arrays(0)
	nodo.free()
	var vs: PackedVector3Array = datos[Mesh.ARRAY_VERTEX]
	var ns: PackedVector3Array = datos[Mesh.ARRAY_NORMAL]
	var uvs: PackedVector2Array = datos[Mesh.ARRAY_TEX_UV]
	var idx: PackedInt32Array = datos[Mesh.ARRAY_INDEX]
	var alto := 0.0
	for v in vs:
		alto = maxf(alto, v.y)
	var v2 := PackedVector3Array()
	var n2 := PackedVector3Array()
	var uv2 := PackedVector2Array()
	var i2 := PackedInt32Array()
	for k in 2:
		var lado := -1.0 if k == 0 else 1.0
		var t := Transform3D(Basis(Vector3.UP, -0.5 * lado).scaled(Vector3.ONE * ROLLERS_TAM),
			Vector3(0.19 * lado, -alto * ROLLERS_TAM * 0.5, 0.05 * lado))
		var base := v2.size()
		for v in vs:
			v2.append(t * v)
		for n in ns:
			n2.append((t.basis * n).normalized())
		uv2.append_array(uvs)
		for i in idx:
			i2.append(base + i)
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v2
	arr[Mesh.ARRAY_NORMAL] = n2
	arr[Mesh.ARRAY_TEX_UV] = uv2
	arr[Mesh.ARRAY_INDEX] = i2
	var out := ArrayMesh.new()
	out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	out.surface_set_material(0, mat_rollers)
	if original != null and original.albedo_texture != null:
		mat_rollers.set_shader_parameter("albedo_tex", original.albedo_texture)
		mat_rollers.set_shader_parameter("con_textura", 1.0)
	return out


func _modelo_en(m: ArrayMesh, ruta: String, material: ShaderMaterial) -> bool:
	if not ResourceLoader.exists(ruta):
		return false
	var nodo := (load(ruta) as PackedScene).instantiate()
	var piezas := nodo.find_children("*", "MeshInstance3D", true, false)
	var bien := false
	if not piezas.is_empty():
		var malla: Mesh = (piezas[0] as MeshInstance3D).mesh
		var original := malla.surface_get_material(0) as BaseMaterial3D
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, malla.surface_get_arrays(0))
		m.surface_set_material(m.get_surface_count() - 1, material)
		if original != null and original.albedo_texture != null:
			material.set_shader_parameter("albedo_tex", original.albedo_texture)
			material.set_shader_parameter("con_textura", 1.0)
		bien = true
	nodo.free()
	return bien


## El aviso que va en el piso delante de lo que viene de frente: tres flechitas que apuntan hacia Tiny (coral con el
## borde blanco, para que se lean sobre cualquier piso).
func _aviso() -> ArrayMesh:
	var f := Formas.new()
	for k in 3:
		for capa in 2:
			var g := 0.06 * (1 - capa)  # (la de abajo, blanca, un poco más grande: hace de borde)
			var pts := PackedVector2Array([Vector2(-0.34 - g, 0.02 + g), Vector2(0.0, -0.3 - g * 1.4), Vector2(0.34 + g, 0.02 + g),
				Vector2(0.34 + g, 0.2 + g), Vector2(0.0, -0.12 + g * 0.6), Vector2(-0.34 - g, 0.2 + g)])
			f.silueta(pts, 0.012, Vector3(0, 0.008 * capa, 0.55 * k), BLANCO if capa == 0 else Color("ff4f7a"), Vector3(-90, 0, 0))
	return f.malla()


## El aviso de lo que cruza de costado: una franja de flechitas a lo ancho de los tres carriles, donde va a cruzar
## (turquesa con el borde blanco: las de lo que viene de frente son coral).
func _aviso_pasa() -> ArrayMesh:
	var f := Formas.new()
	for k in 7:
		var x := (k - 3) * 0.52
		for capa in 2:
			var g := 0.05 * (1 - capa)
			var pts := PackedVector2Array([Vector2(-0.2 - g, 0.02 + g), Vector2(0.0, -0.2 - g * 1.4), Vector2(0.2 + g, 0.02 + g),
				Vector2(0.2 + g, 0.15 + g), Vector2(0.0, -0.07 + g * 0.6), Vector2(-0.2 - g, 0.15 + g)])
			f.silueta(pts, 0.012, Vector3(x, 0.008 * capa, 0.0), BLANCO if capa == 0 else Color("22c3c9"), Vector3(-90, 0, 0))
	return f.malla()


func _moneda() -> Formas:
	var f := Formas.new()
	f.cilindro(0.215, 0.215, 0.045, Vector3.ZERO, ORO2, Vector3(90, 0, 0), 22)
	f.cilindro(0.18, 0.18, 0.07, Vector3.ZERO, ORO, Vector3(90, 0, 0), 22)
	f.silueta(Formas.corazon(0.105), 0.095, Vector3(0, -0.008, 0), ROSA_FUERTE)
	return f


## El corazón de la vida: grande, rosa con borde blanco (la cara mira a la cámara; el juego lo hace latir).
func _corazon_vida() -> Formas:
	var f := Formas.new()
	f.silueta(Formas.corazon(0.4), 0.1, Vector3.ZERO, BLANCO)
	f.silueta(Formas.corazon(0.32), 0.2, Vector3(0, -0.012, 0), ROSA_FUERTE)
	f.esfera(0.07, Vector3(-0.13, 0.12, 0.11), BLANCO, Vector3(1.0, 1.0, 0.4), 8)
	return f


## Dos postes a los costados del camino y una guirnalda de banderines que cuelga entre ellos.
func _banderines() -> ArrayMesh:
	var f := Formas.new()
	var medio := ANCHO + 0.75
	for lado: float in [-1.0, 1.0]:
		f.cilindro(0.06, 0.08, 4.9, Vector3(lado * medio, 2.45, 0), BLANCO)
		f.esfera(0.15, Vector3(lado * medio, 5.0, 0), ROSA_FUERTE)
	var flag := PackedVector2Array([Vector2(-0.17, 0.0), Vector2(0.17, 0.0), Vector2(0.0, -0.36)])
	for k in 13:
		var t := k / 12.0
		var en := Vector3(lerpf(-medio, medio, t), 4.85 - 0.6 * sin(t * PI), 0.0)
		f.silueta(flag, 0.03, en, COLORES[k % 4])
	return f.malla()


## La llegada: dos columnas y un arco de globos, y una franja a cuadros en el piso.
func _meta() -> ArrayMesh:
	var f := Formas.new()
	var medio := ANCHO + 0.55
	var n := 0
	for lado: float in [-1.0, 1.0]:
		for j in 6:
			f.esfera(0.38, Vector3(lado * medio, 0.4 + j * 0.56, 0), COLORES[n % 4], Vector3(1.0, 1.1, 1.0))
			n += 1
	for k in 13:
		var a := PI * k / 12.0
		f.esfera(0.4, Vector3(-cos(a) * medio, 3.3 + sin(a) * 1.25, 0), COLORES[(k + 2) % 4], Vector3(1.0, 1.1, 1.0))
	var lado_cuadro := ANCHO * 2.0 / 12.0
	for fila in 2:
		for k in 12:
			f.plano(-ANCHO + k * lado_cuadro, -ANCHO + (k + 1) * lado_cuadro, -lado_cuadro + fila * lado_cuadro,
				fila * lado_cuadro, 0.01, ROSA_FUERTE if (k + fila) % 2 == 0 else BLANCO)
	return f.malla()
