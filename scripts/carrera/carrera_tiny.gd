class_name CarreraTiny
extends Node3D
## Tiny en la Carrera: el modelo con esqueleto, pelo con física horneada y mechones (assets/models/tiny_carrera,
## ver tools/build_assets.py, carrera()). Se queda en z = 0 mirando hacia -z (lo que se mueve es el mundo): cambia
## de carril, salta y festeja. Sus materiales no usan las luces del motor (scripts/carrera/tiny_carrera.gdshader).
## Conjuntos ("skins", vestir()): cada uno es una escena aparte con las prendas y el calzado, su esqueleto (el de
## Tiny más los huesos de la falda, si tiene) y sus animaciones. Al ponérselo, el cuerpo y el pelo de Tiny pasan a
## colgar de ese esqueleto (se atan por el nombre de cada hueso) y manda su reproductor de animaciones: así la falda
## se mueve con su física horneada y los brazos se abren lo que ese conjunto necesita, sin repetir el cuerpo y el
## pelo en cada archivo. La textura del cuerpo cambia con el conjunto (debajo de un vestido el top pasa a piel) y lo
## que queda dentro del calzado no se dibuja (una máscara en el UV del cuerpo).

const MODELO := "res://assets/models/tiny_carrera/tiny_carrera.glb"
const SKINS := "res://assets/models/tiny_carrera/skins/"
const SKINS_DATOS := "res://assets/models/tiny_carrera/skins.json"  ## qué conjuntos hay (tools/build_assets.py, carrera())
const GUARDADO := "user://carrera.cfg"   ## ahí queda el conjunto elegido (lo escribe la Carrera; acá solo se lee)
## El conjunto base de Tiny (su ropa blanca de siempre, con las zapatillas de correr) no se ofrece nunca: ni en el
## selector de la Carrera ni en el festejo del Memotest (Ezequiel, 04/12/2026, a la pregunta de si en la Carrera
## también: "Sacala en la carrera también"; en el Maquillaje, MakeupElegir.NUNCA). El conjunto sigue en skins.json:
## solo las pruebas lo pueden pedir, con --skin=deportiva.
const NUNCA := ["deportiva"]
const CICLOS := ["correr", "caminar", "espera", "festejo", "patina"]
const SALTO := "valla"                   ## el salto en carrera (rodillas arriba, cae corriendo)
const SALTO_DURA := 0.867                ## lo que dura esa animación (s)
const SALTO_AIRE := Vector2(0.1, 0.74)   ## entre qué segundos del salto los pies están en el aire
const SALTO_PIES := 0.62                 ## hasta dónde suben los pies (m): lo de la animación más el empujón
const SALTO_EXTRA := 0.28                ## cuánto sube además el cuerpo entero (la animación sola sube poco para un juego)
const CAMBIO := 0.17                     ## segundos que tarda en pasar al carril de al lado
## La deslizada (Ezequiel, 01/12/2026: "el jugador tendrá que agacharse (se desliza corriendo)"; la animación es la
## "Slide Right" de Meshy: una barrida baja, con los pies adelante). De sus 1,77 s se usa el medio: se entra cuando ya
## va cayendo (lo de antes es el envión, con un brazo arriba), el tramo en que va por el piso se estira para que dure
## DESLIZA_DURA, y al levantarse se funde con la carrera.
const DESLIZA := "desliza"
const DESLIZA_ENTRA := 0.37              ## desde qué segundo de la animación se entra
const DESLIZA_PISO := Vector2(0.57, 0.93) ## entre qué segundos de la animación va por el piso
const DESLIZA_SALE := 1.2                ## hasta qué segundo se muestra
const DESLIZA_DURA := 0.8                ## cuánto dura por el piso en el juego (s)
const DESLIZA_BAJA := Vector2(0.06, 0.05) ## segundos desde que entra hasta que ya pasa por debajo, y desde que se levanta hasta que deja de pasar
const VEL_ANIM := 4.9                    ## m/s a los que la animación de correr no patina (medido: ver CLAUDE.md)
## Los rollers (desde el 21/12/2026; Ezequiel: "agreguemos rollers como un objeto que nos podemos encontrar en el
## juego de carrera", "hay que animarla andando en rollers"). Con ellos puestos patina (la animación "patina", un ciclo
## de un segundo: un empujón con cada pierna) en vez de correr, y lleva en cada pie un patín (el modelo de
## assets/carrera/comun/rollers.glb, atado al hueso del pie), que reemplaza al calzado del conjunto mientras dura
## (zapatillas o botas: se esconden; la máscara del cuerpo ya esconde el pie que iba adentro, y la caña del patín
## tapa hasta donde llegaba). Probado y descartado: dejarles las botas a los conjuntos que las llevan y sumarles
## debajo solo las ruedas (quedaban como botas subidas a una tablita). Todo el modelo sube lo que miden las ruedas.
## Medidas en cm del esqueleto.
const ROLLERS := "res://assets/carrera/comun/rollers.glb"
const PATINA := "patina"
## El compás de patinar (22/12/2026; Ezequiel: "Mueve los brazos muy rápido como si estuviera corriendo"). Iba a un
## empujón cada 0,37 a 0,44 s (136 a 162 por minuto: la cadencia de correr). Una patinadora de velocidad da uno cada
## 0,5 a 0,7 s, con zancadas largas: ahora va de 0,68 s (Fácil, 9 m/s) a 0,54 s (lo más rápido).
const PATINA_RITMO := 0.40               ## a cuánto va la animación de patinar respecto de la velocidad (la de correr, 1)
const PATINA_ENTRE := Vector2(0.72, 0.92) ## lo más lento y lo más rápido que va esa animación (1 = un ciclo por segundo)
const ROLLERS_PLANTA := 8.6              ## del piso a la planta del pie con el patín entero puesto
const ROLLERS_ESCALA := 1.0              ## el patín, respecto de como viene (25 cm de largo)
const ROLLERS_ADELANTE := 1.2            ## cuánto más adelante que el medio del pie va el medio del patín
const ROLLERS_DESCALZA := 1.16           ## sin calzado que esconda el pie (la bailarina), el patín va más grande: si no, asoman los dedos

var carril := 0       ## -1, 0 o 1: a cuál va
var x := 0.0          ## dónde está de verdad, de costado (m)
var pies := 0.0       ## altura de los pies (m); 0 = en el piso
var saltando := false
var deslizando := false  ## va en la deslizada (desde que se tira hasta que vuelve a correr)
var agachada := false    ## ...y en este momento va por el piso: pasa por debajo de lo que cruza a la altura de la cabeza
var anim: AnimationPlayer   ## el que manda: el del conjunto que lleva puesto o, sin ninguno, el del modelo
var skin := ""        ## el conjunto que lleva puesto ("" = ninguno: como vino, descalza)
var pedida := ""      ## el conjunto que se está cargando en otro hilo para ponérselo (ver pedir())
var alza := 0.0       ## lo que la suela del calzado baja del pie (m): el modelo va levantado eso
var con_rollers := false  ## lleva los rollers puestos (ver rollers())

var _giro: Node3D     ## gira a Tiny (de espaldas para correr, de frente para festejar) y la inclina al cambiar de carril
var _modelo: Node3D
var _base_esq: Skeleton3D
var _base_anim: AnimationPlayer
var _propias: Array[MeshInstance3D] = []  ## el cuerpo y el pelo: cuelgan del esqueleto del conjunto que lleve
var _mat_cuerpo: ShaderMaterial
var _tex_cuerpo: Texture2D                ## la textura del cuerpo como vino
var _skin_nodo: Node3D
var _mats: Array[ShaderMaterial] = []
var _mats_skin: Array[ShaderMaterial] = []
var _pedidas: Array[String] = []          ## lo pedido en otro hilo y todavía sin retirar
var _retenidas: Array[Resource] = []      ## lo retirado para armarla en otro hilo (así load() lo encuentra en memoria)
var _datos := {}
var _sombra: MeshInstance3D
var _esq: Skeleton3D                      ## el esqueleto que manda (el del conjunto puesto)
var _calzado: Array[MeshInstance3D] = []  ## el calzado del conjunto puesto
var _rollers: Array[Node3D] = []          ## los dos patines, atados a los pies
var _rollers_sube := 0.0                  ## cuánto sube todo con los patines puestos (m)
var _estela: CPUParticles3D               ## las estrellitas que deja atrás cuando patina
## La silueta de la sombra (desde el 21/12/2026). Con el sol prendido, la sombra de Tiny ya no la hacen sus mallas:
## eran unos 450 mil triángulos que había que dibujar otra vez en cada cuadro, y en el celular las sombras eran lo
## que frenaba (medido ese día en el Parque: 25 ms por cuadro con sombras, 17,8 sin). La hace una silueta liviana,
## que solo se dibuja en la sombra. **Desde el 22/12/2026 es una malla propia de cada conjunto** (skins/<id>_sombra.glb,
## de tools/tiny3d/sombra_silueta.py: el cuerpo, el pelo, las prendas y el calzado alivianados, de 7 a 25 mil
## triángulos, con sus pesos): se cuelga del esqueleto del conjunto y lo sigue, con la pollera y el pelo en
## movimiento. Antes era un muñeco de cápsulas y bolas atadas a los huesos (2 mil triángulos), y se notaba: sin
## pollera, sin el vuelo del vestido, sin las ondas del pelo (Ezequiel, 22/12/2026: "Mejorar silueta de sombra de
## Tiny"). Las cápsulas (SILUETA, medidas en cm del esqueleto) quedan para un conjunto que no traiga su malla.
## Pruebas: --sin=silueta (la sombra de sus mallas enteras, como hasta la 0.27.0) y --sin=liviana (las cápsulas, como
## hasta la 0.28.5).
const SILUETA := [  # [hueso, hasta qué hueso, radio]
	["LeftUpLeg", "LeftLeg", 7.2], ["LeftLeg", "LeftFoot", 5.2], ["LeftFoot", "LeftToeBase", 4.6],
	["RightUpLeg", "RightLeg", 7.2], ["RightLeg", "RightFoot", 5.2], ["RightFoot", "RightToeBase", 4.6],
	["LeftArm", "LeftForeArm", 4.4], ["LeftForeArm", "LeftHand", 3.8],
	["RightArm", "RightForeArm", 4.4], ["RightForeArm", "RightHand", 3.8],
	["Hips", "Spine01", 11.0], ["Spine01", "neck", 10.0],
]
const SILUETA_BOLAS := [  # [hueso, centro respecto del hueso, radios] (los dos, en los ejes del modelo en reposo)
	["Head", Vector3(0, 11, 0), Vector3(14.5, 14.0, 15.0)],   # la cabeza con su pelo
	["Spine", Vector3(0, -8, -8), Vector3(14.0, 22.0, 8.0)],  # la melena, que cae por la espalda
	["Hips", Vector3(0, -8, 0), Vector3(17.0, 12.0, 15.0)],   # la cadera: la pollera o el short
	["LeftHand", Vector3(0, -4, 0), Vector3(4.2, 5.5, 4.2)], ["RightHand", Vector3(0, -4, 0), Vector3(4.2, 5.5, 4.2)],
]
var _silueta: Array[Node3D] = []
const LOD := 1.0  ## px de error en pantalla que se le permiten a las mallas de Tiny (ver _preparar)
var _apoyo := 1.0  ## tamaño de la sombra redonda: entera sin sol; con sol, chica (el apoyo bajo los pies: ver sombra_real)
var _salto_t := 0.0
var _salto_apuro := 1.0  ## si se pide agacharse en el aire, el salto termina más rápido
var _desliza_t := 0.0    ## segundos desde que se tiró
var _desliza_arriba := -1.0  ## en qué segundo empezó a levantarse (-1: todavía no)
var _desde_x := 0.0
var _cambio := 1.0    ## de 0 a 1: cuánto avanzó el cambio de carril
var _lado := 0.0      ## hacia dónde fue el último cambio (-1 o 1)
var _ritmo := 1.0
var _destello := 0.0
var _festeja := false
var _sombra_real := false  ## hace sombra de verdad (hay un sol prendido) en vez de llevar la sombra redonda


## (Qué conjuntos hay se sabe desde que se la crea: el selector y la carga por adelantado lo preguntan antes de
## que esté armada.)
func _init() -> void:
	if ResourceLoader.exists(SKINS_DATOS):
		_datos = load(SKINS_DATOS).data


## Arma el modelo (pesado: conviene que el .glb ya esté cargado, ver Game.HEAVY). Se la puede armar y vestir fuera
## del árbol y en otro hilo (así lo hacen la Carrera y el festejo): ver precargar() y retirar().
func armar(sombra: Material) -> void:
	_giro = Node3D.new()
	_giro.rotation.y = PI  # el modelo mira hacia +z (a la cámara): corre de espaldas
	add_child(_giro)
	_modelo = (load(MODELO) as PackedScene).instantiate()
	_giro.add_child(_modelo)
	_base_anim = _modelo.find_child("AnimationPlayer", true, false) as AnimationPlayer
	_base_esq = _modelo.find_child("Skeleton3D", true, false) as Skeleton3D
	anim = _base_anim
	_ciclos(anim)
	for m: MeshInstance3D in _modelo.find_children("*", "MeshInstance3D", true, false):
		var original := m.mesh.surface_get_material(0) as BaseMaterial3D
		var mat := ShaderMaterial.new()
		var nombre := String(m.name)
		if nombre.begins_with("mechones"):
			mat.shader = load("res://scripts/carrera/tiny_carrera_finos.gdshader" if "finos" in nombre
				else "res://scripts/carrera/tiny_carrera_mechones.gdshader")
			mat.set_shader_parameter("hebras", original.albedo_texture)
		else:
			mat.shader = load("res://scripts/carrera/tiny_carrera.gdshader")
			mat.set_shader_parameter("albedo_tex", original.albedo_texture)
			mat.set_shader_parameter("es_pelo", 1.0 if nombre == "pelo" else 0.0)
			if nombre != "pelo":
				_mat_cuerpo = mat
				_tex_cuerpo = original.albedo_texture
		_preparar(m, mat)
		_mats.append(mat)
		_propias.append(m)
	if OS.is_debug_build():
		print("tiny: animaciones ", anim.get_animation_list(), " · conjuntos ", conjuntos())
	_sombra = MeshInstance3D.new()
	var plano := PlaneMesh.new()
	plano.size = Vector2(1.05, 0.8)
	_sombra.mesh = plano
	_sombra.material_override = sombra
	_sombra.position.y = 0.03
	add_child(_sombra)
	quieta()


func _ciclos(ap: AnimationPlayer) -> void:
	for nombre: String in CICLOS:
		if ap.has_animation(nombre):
			ap.get_animation(nombre).loop_mode = Animation.LOOP_LINEAR


func _preparar(m: MeshInstance3D, mat: ShaderMaterial) -> void:
	m.set_surface_override_material(0, mat)
	# Niveles de detalle (21/12/2026): Tiny son unos 450 mil triángulos para una figura que en la carrera mide 600 px
	# de alto. Con LOD, el motor usa una versión más liviana mientras el error en pantalla no pase de LOD px (la vista
	# de la Carrera pide menos detalle a todo lo demás: ver carrera.gd, LOD_PX; `lod_bias` lo compensa). Los mechones
	# finos (tiras transparentes) no se tocan nunca. Prueba: --tinylod=<px> (0 = siempre la malla entera).
	var px := float(Game.args.get("tinylod", LOD))
	var umbral := float(Game.args.get("lod", 4.0))  # (el de la vista de la Carrera: carrera.gd, LOD_PX)
	m.lod_bias = 100000.0 if String(m.name).begins_with("mechones") or px <= 0.0 else maxf(umbral, 0.01) / px
	m.cast_shadow = _sombreo()
	# (el esqueleto mueve la malla lejos de su caja de reposo en los saltos: que no deje de dibujarse)
	m.extra_cull_margin = 2.0


## En los lugares con un sol de verdad (la playa) Tiny hace su propia sombra, con su forma; en los demás lleva la
## sombra redonda. Los mechones finos no hacen sombra (son tiras transparentes: saldrían como tablitas).
func sombra_real(si: bool) -> void:
	_sombra_real = si
	if _modelo == null:
		return
	for m: MeshInstance3D in _giro.find_children("*", "MeshInstance3D", true, false):
		if m.has_meta("silueta"):
			continue
		m.cast_shadow = _sombreo() if not String(m.name).begins_with("mechones") else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for s in _silueta:
		s.visible = si and _con_silueta()
	# Con sol, la sombra redonda no se va: queda chica, debajo de los pies, como sombra de apoyo. La sombra de verdad
	# sola (que sale hacia el costado) dejaba a Tiny como flotando sobre el piso.
	_apoyo = 0.6 if si else 1.0
	if String(Game.args.get("sombras", "")).ends_with("antes"):  # prueba: sin la sombra de apoyo, como hasta la 0.26.3
		_sombra.visible = not si


func _sombreo() -> GeometryInstance3D.ShadowCastingSetting:
	# (con la silueta, las mallas de Tiny no hacen sombra: la hace ella)
	return GeometryInstance3D.SHADOW_CASTING_SETTING_ON if _sombra_real and not _con_silueta() else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _con_silueta() -> bool:
	return not ("silueta" in String(Game.args.get("sin", "")))


## Arma la silueta de la sombra sobre ese esqueleto (el que manda: el del conjunto puesto): la malla de sombra del
## conjunto si la trae y, si no, las cápsulas. Ver SILUETA.
func _armar_silueta(esq: Skeleton3D, id := "") -> void:
	for s in _silueta:
		if is_instance_valid(s):
			s.free()
	_silueta.clear()
	if esq == null:
		return
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var ruta := SKINS + id + "_sombra.glb"
	if id != "" and ResourceLoader.exists(ruta) and not ("liviana" in String(Game.args.get("sin", ""))):
		# la malla de sombra del conjunto: se cuelga de su esqueleto por el nombre de cada hueso, como el cuerpo y el pelo
		var escena := (_res(ruta) as PackedScene).instantiate()
		var m := escena.find_child("sombra*", true, false) as MeshInstance3D
		if m != null:
			m.owner = null
			m.get_parent().remove_child(m)
			esq.add_child(m)
			m.skeleton = NodePath("..")
			m.material_override = mat
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			m.set_meta("silueta", true)
			m.visible = _sombra_real and _con_silueta()
			_silueta.append(m)
		escena.free()
		if m != null:
			return
	var piezas: Array = []  # [hueso, malla, dónde (en el hueso)]
	for t: Array in SILUETA:
		var a := esq.find_bone(String(t[0]))
		var b := esq.find_bone(String(t[1]))
		if a < 0 or b < 0:
			continue
		var hasta: Vector3 = esq.get_bone_global_rest(a).affine_inverse() * esq.get_bone_global_rest(b).origin
		if hasta.length() < 0.5:
			continue
		var capsula := CapsuleMesh.new()
		capsula.radius = float(t[2])
		capsula.height = hasta.length() + 2.0 * float(t[2])
		capsula.radial_segments = 8
		capsula.rings = 3
		piezas.append([a, capsula, Transform3D(Basis(Quaternion(Vector3.UP, hasta.normalized())), hasta * 0.5)])
	for t: Array in SILUETA_BOLAS:
		var a := esq.find_bone(String(t[0]))
		if a < 0:
			continue
		var bola := SphereMesh.new()
		bola.radius = 1.0
		bola.height = 2.0
		bola.radial_segments = 10
		bola.rings = 6
		var al_hueso := esq.get_bone_global_rest(a).basis.orthonormalized().inverse()  # (de los ejes del modelo a los del hueso)
		piezas.append([a, bola, Transform3D(al_hueso * Basis.from_scale(t[2]), al_hueso * (t[1] as Vector3))])
	for p: Array in piezas:
		var atado := BoneAttachment3D.new()
		atado.bone_name = esq.get_bone_name(p[0])
		esq.add_child(atado)
		var m := MeshInstance3D.new()
		m.mesh = p[1]
		m.transform = p[2]
		m.material_override = mat
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		m.set_meta("silueta", true)
		atado.add_child(m)
		atado.visible = _sombra_real and _con_silueta()
		_silueta.append(atado)


## Los conjuntos que se ofrecen, en el orden en que se eligen (sin el de base: ver NUNCA).
func conjuntos() -> Array:
	return ofrecidos(_datos)


## Con cuál arranca (ver elegido()).
func conjunto_para(guardado: String, prueba := "") -> String:
	return elegido(_datos, guardado, prueba)


## Los conjuntos que se ofrecen, a partir del contenido de skins.json (lo usa también el festejo, antes de armarla).
static func ofrecidos(datos: Dictionary) -> Array:
	return (datos.get("orden", []) as Array).filter(func(id: String) -> bool:
		return id not in NUNCA and Premium.se_ofrece("conjunto", id))


## Con cuál se la viste: el que piden las pruebas (`prueba`, de --skin=<id>: cualquiera que exista, también el de
## base), el guardado si todavía se ofrece o, si no, el primero de los que se ofrecen (a quien tenía guardada la
## ropa blanca le toca ese; lo guardado no se toca hasta que elija otro).
static func elegido(datos: Dictionary, guardado: String, prueba := "") -> String:
	if prueba != "" and (datos.get("skins", {}) as Dictionary).has(prueba):
		return prueba
	# (de los que se ofrecen, los que se pueden usar: uno premium que no se tiene va con candado)
	var lista := ofrecidos(datos).filter(func(id: String) -> bool: return not Premium.bloqueado("conjunto", id))
	if guardado in lista:
		return guardado
	return String(lista[0]) if not lista.is_empty() else ""


## Lo que hay que cargar para ponerle un conjunto: su escena, la textura del cuerpo que lleva debajo y su máscara.
func _rutas(id: String) -> Array[String]:
	return rutas_conjunto(_datos, id)


## Lo mismo, a partir del contenido de skins.json.
static func rutas_conjunto(datos: Dictionary, id: String) -> Array[String]:
	var out: Array[String] = []
	var info: Dictionary = (datos.get("skins", {}) as Dictionary).get(id, {})
	if info.is_empty() or not ResourceLoader.exists(SKINS + id + ".glb"):
		return out
	out.append(SKINS + id + ".glb")
	if String(info.get("cuerpo", "")) != "":
		out.append(SKINS + "cuerpo_%s.jpg" % String(info.cuerpo))
	if bool(info.get("mascara", false)):
		out.append(SKINS + id + "_mascara.png")
	if ResourceLoader.exists(SKINS + id + "_sombra.glb"):  # (la silueta de su sombra: ver _armar_silueta)
		out.append(SKINS + id + "_sombra.glb")
	return out


## Lo del conjunto con el que se va a entrar a la Carrera (el guardado; `prueba`: el de --skin). Game lo pide en otro
## hilo mientras se cierra el telón del corazón: cargado al armarla, en el hilo del juego, era un tercio del segundo
## que el corazón se quedaba quieto.
static func rutas_de_entrada(prueba := "") -> Array[String]:
	if not ResourceLoader.exists(SKINS_DATOS):
		return []
	var datos: Dictionary = load(SKINS_DATOS).data
	var cfg := ConfigFile.new()
	cfg.load(GUARDADO)  # (si no existe queda vacío)
	var out := rutas_conjunto(datos, elegido(datos, String(cfg.get_value("carrera", "skin", "")), prueba))
	if ResourceLoader.exists(ROLLERS):  # (los rollers: los usan el mundo, para los que se juntan, y Tiny)
		out.append(ROLLERS)
	return out


## Pide en otro hilo lo que hace falta para ponerle un conjunto (y, con `modelo`, el modelo mismo); lo que ya está en
## memoria no se pide.
func precargar(id: String, modelo := false) -> void:
	var rutas := _rutas(id)
	if modelo:
		rutas.append(MODELO)
	for r in rutas:
		if not (r in _pedidas) and not ResourceLoader.has_cached(r):
			_pedidas.append(r)
			ResourceLoader.load_threaded_request(r)


## ¿Todavía se está cargando algo de lo pedido?
func cargando() -> bool:
	for r in _pedidas:
		if ResourceLoader.load_threaded_get_status(r) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			return true
	return false


## Retira lo pedido y lo deja en memoria (espera si algo no terminó): después de esto se la puede armar y vestir en
## otro hilo sin que ese hilo le pida nada al cargador. Al terminar, despejar().
func retirar() -> void:
	for r in _pedidas:
		_retenidas.append(ResourceLoader.load_threaded_get(r))
	_pedidas.clear()


func despejar() -> void:
	_retenidas.clear()


## Algo de un conjunto: si se pidió en otro hilo, lo retira (espera si todavía no terminó); si no, lo carga acá.
func _res(ruta: String) -> Resource:
	if ruta in _pedidas:
		_pedidas.erase(ruta)
		return ResourceLoader.load_threaded_get(ruta)
	return load(ruta)


## Como vestir(), pero sin trabar el juego: carga el conjunto en otro hilo y se lo pone cuando termina (lo mira
## avanzar()). Cargado en el hilo del juego, cada cambio en el selector era un cuadro de 0,3 a 0,45 s en el celular
## (la escena, con sus texturas de color y de relieve).
func pedir(id: String) -> void:
	pedida = ""
	if _rutas(id).is_empty():
		vestir(id)
		return
	precargar(id)
	pedida = id


## Si hay un conjunto pedido, se lo pone ya (esperando lo que falte cargar): antes de largar una carrera.
func terminar_pedido() -> void:
	if pedida != "":
		var id := pedida
		pedida = ""
		vestir(id)


func _exit_tree() -> void:
	soltar()


## Lo pedido que nadie usó se retira (si no, queda en memoria hasta cerrar el juego). Quien la libere sin haberla
## colgado del árbol tiene que llamarla antes.
func soltar() -> void:
	for r in _pedidas:
		if ResourceLoader.load_threaded_get_status(r) == ResourceLoader.THREAD_LOAD_LOADED:
			ResourceLoader.load_threaded_get(r)
	_pedidas.clear()
	_retenidas.clear()


## Le pone un conjunto (con "" o uno que no existe queda como vino). La deja quieta, esperando.
func vestir(id: String) -> void:
	var info: Dictionary = (_datos.get("skins", {}) as Dictionary).get(id, {})
	if info.is_empty() or not ResourceLoader.exists(SKINS + id + ".glb"):
		id = ""
	_sin_rollers()
	if _skin_nodo != null:  # el cuerpo y el pelo vuelven a su esqueleto
		for m in _propias:
			m.reparent(_base_esq, false)
		_skin_nodo.queue_free()
		_skin_nodo = null
		_mats_skin.clear()
	var esq := _base_esq
	var manda := _base_anim
	var tex := _tex_cuerpo
	var mascara: Texture2D = null
	alza = 0.0
	if id != "":
		_skin_nodo = (_res(SKINS + id + ".glb") as PackedScene).instantiate()
		_giro.add_child(_skin_nodo)
		esq = _skin_nodo.find_child("Skeleton3D", true, false) as Skeleton3D
		manda = _skin_nodo.find_child("AnimationPlayer", true, false) as AnimationPlayer
		_ciclos(manda)
		for m: MeshInstance3D in _skin_nodo.find_children("*", "MeshInstance3D", true, false):
			var original := m.mesh.surface_get_material(0) as BaseMaterial3D
			var mat := ShaderMaterial.new()
			var calzado := "botas" in String(m.name) or "zapat" in String(m.name)
			if calzado:
				_calzado.append(m)
			mat.shader = load("res://scripts/carrera/tiny_carrera_calzado.gdshader" if calzado
				else "res://scripts/carrera/tiny_carrera_prenda.gdshader")
			mat.set_shader_parameter("albedo_tex", original.albedo_texture)
			var sin: String = Game.args.get("sin", "")
			if not calzado:
				# el relieve de la tela (su mapa) y la sombra propia (en el color de los vértices): ver el shader
				if original.normal_enabled and original.normal_texture != null and not ("relieve" in sin):
					mat.set_shader_parameter("relieve_tex", original.normal_texture)
					mat.set_shader_parameter("con_relieve", 1.0)
				if "sombra" in sin:
					mat.set_shader_parameter("sombra_propia", 0.0)
			_preparar(m, mat)
			_mats_skin.append(mat)
		for m in _propias:
			m.owner = null  # (era el modelo: fuera del árbol nadie se lo saca, y al cambiarla de padre avisaría)
			m.reparent(esq, false)
		alza = float(info.get("alza", 0.0))
		if String(info.get("cuerpo", "")) != "":
			tex = _res(SKINS + "cuerpo_%s.jpg" % String(info.cuerpo))
		if bool(info.get("mascara", false)):
			mascara = _res(SKINS + id + "_mascara.png")
		_skin_nodo.position.y = alza  # (la suela queda apoyada en el piso)
	_mat_cuerpo.set_shader_parameter("albedo_tex", tex)
	_mat_cuerpo.set_shader_parameter("mascara", mascara)
	_mat_cuerpo.set_shader_parameter("con_mascara", 1.0 if mascara != null else 0.0)
	if "sombra" in String(Game.args.get("sin", "")):  # (prueba: sin la sombra de la ropa sobre el cuerpo)
		_mat_cuerpo.set_shader_parameter("sombra_ropa", 0.0)
	_base_anim.stop()
	anim = manda
	skin = id
	_esq = esq
	_armar_silueta(esq, id)  # (la silueta de la sombra va en el esqueleto que manda)
	quieta()


## El ciclo con el que avanza: corre o, con los rollers puestos, patina.
func _ciclo() -> String:
	return PATINA if con_rollers and anim.has_animation(PATINA) else "correr"


## Se pone o se saca los rollers. Con ellos puestos patina en vez de correr y deja una estela de estrellitas.
func rollers(si: bool) -> void:
	if si == con_rollers or _giro == null:
		return
	if si and _rollers.is_empty():
		_armar_rollers()
	con_rollers = si and not _rollers.is_empty()
	for r in _rollers:
		r.visible = con_rollers
	for c in _calzado:
		c.visible = not con_rollers
	var raiz: Node3D = _skin_nodo if _skin_nodo != null else _modelo
	if con_rollers:  # (todo sube lo que miden las ruedas)
		raiz.position.y = _rollers_sube
	else:
		raiz.position.y = alza if _skin_nodo != null else 0.0
	if _estela != null:
		_estela.emitting = con_rollers and not _festeja  # (posando, para las miniaturas, sin estela)
	if is_inside_tree():  # un saltito al ponérselos o sacárselos
		var tw := create_tween()
		tw.tween_property(_giro, "scale", Vector3(0.9, 1.12, 0.9), 0.07)
		tw.tween_property(_giro, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	if not saltando and not deslizando and not _festeja and anim != null:
		anim.play(_ciclo(), 0.22)


## Deja los patines armados y escondidos antes de que hagan falta (la Carrera la llama al largar): al juntarlos no
## hay nada que cargar ni que crear.
func alistar_rollers() -> void:
	if _rollers.is_empty():
		_armar_rollers()


## Fuera los patines (al cambiar de conjunto: iban atados al esqueleto del anterior).
func _sin_rollers() -> void:
	for r in _rollers:
		if is_instance_valid(r):
			r.free()
	_rollers.clear()
	_calzado.clear()
	con_rollers = false
	if _estela != null:
		_estela.emitting = false


## Arma los dos patines sobre el esqueleto que manda: cada uno atado al hueso de su pie, apoyado donde en reposo
## está el piso (más abajo: lo que miden las ruedas), centrado en el pie y mirando hacia donde mira el pie.
func _armar_rollers() -> void:
	if _esq == null or not ResourceLoader.exists(ROLLERS):
		return
	var malla := _malla_de(ROLLERS)
	if malla == null:
		return
	var mat := ShaderMaterial.new()
	mat.shader = load("res://scripts/carrera/tiny_carrera_calzado.gdshader")
	mat.set_shader_parameter("albedo_tex", (malla.surface_get_material(0) as BaseMaterial3D).albedo_texture)
	# (como su diseño, que es pastel. Medido: la textura que horneó Meshy vino con el rosa a 0,57 de saturación, el
	# turquesa a 0,78 y el lila a 0,44; el diseño, 0,39, 0,53 y 0,33. Con el 1,22 del calzado quedaban chillones.)
	mat.set_shader_parameter("viveza", 0.72)
	var escala := ROLLERS_ESCALA * (ROLLERS_DESCALZA if _calzado.is_empty() else 1.0)
	var base := -ROLLERS_PLANTA * escala
	_rollers_sube = -base / 100.0
	for lado: String in ["Left", "Right"]:
		var pie := _esq.find_bone(lado + "Foot")
		var dedos := _esq.find_bone(lado + "ToeBase")
		if pie < 0 or dedos < 0:
			continue
		var a := _esq.get_bone_global_rest(pie)
		var b := _esq.get_bone_global_rest(dedos).origin
		var rumbo := atan2(b.x - a.origin.x, b.z - a.origin.z)
		var adelante := Vector3(sin(rumbo), 0.0, cos(rumbo))
		var medio := (a.origin + b) * 0.5 + adelante * ROLLERS_ADELANTE
		var donde := Transform3D(Basis(Vector3.UP, rumbo).scaled(Vector3.ONE * 100.0 * escala), Vector3(medio.x, base, medio.z))
		var atado := BoneAttachment3D.new()
		atado.bone_name = _esq.get_bone_name(pie)
		_esq.add_child(atado)
		var m := MeshInstance3D.new()
		m.name = "rollers_" + lado
		m.mesh = malla
		m.transform = a.affine_inverse() * donde
		_preparar(m, mat)
		atado.add_child(m)
		atado.visible = false
		_rollers.append(atado)
	if _estela == null:
		_estela = _armar_estela()
		add_child(_estela)


static func _malla_de(ruta: String) -> Mesh:
	var nodo := (load(ruta) as PackedScene).instantiate()
	var piezas := nodo.find_children("*", "MeshInstance3D", true, false)
	var malla: Mesh = (piezas[0] as MeshInstance3D).mesh if not piezas.is_empty() else null
	nodo.free()
	return malla


## Los brillitos que salen de los patines y quedan atrás (el mundo es el que se mueve: van hacia la cámara, pero se
## apagan mucho antes de llegar: de cerca taparían la pantalla). Puntos de luz rosas, turquesas y amarillos.
func _armar_estela() -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.emitting = false
	p.amount = 30
	p.lifetime = 0.42
	p.local_coords = false
	p.position = Vector3(0, 0.1, 0.15)
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(0.2, 0.04, 0.06)
	p.direction = Vector3(0, 0.1, 1)
	p.spread = 12.0
	p.gravity = Vector3(0, 0.6, 0)
	p.initial_velocity_min = 2.2
	p.initial_velocity_max = 4.2
	p.angle_min = 0.0
	p.angle_max = 360.0
	p.scale_amount_min = 0.45
	p.scale_amount_max = 1.0
	var achica := Curve.new()
	achica.add_point(Vector2(0.0, 1.0))
	achica.add_point(Vector2(1.0, 0.0))
	p.scale_amount_curve = achica
	var colores := Gradient.new()
	# (primero los lugares y después los colores: al revés, el degradé se queda con sus dos puntos de fábrica, negro
	# y blanco, y salían brillitos negros)
	colores.offsets = PackedFloat32Array([0.0, 0.4, 0.75, 1.0])
	colores.colors = PackedColorArray([Color("ff6fc4"), Color("4fdde6"), Color("ffe36a"), Color.WHITE])
	p.color_initial_ramp = colores
	var cuadro := QuadMesh.new()
	cuadro.size = Vector2(0.15, 0.15)
	var mat := ShaderMaterial.new()  # (el punto de luz se dibuja en el shader; ver ahí lo del punto negro)
	mat.shader = load("res://scripts/carrera/estela.gdshader")
	cuadro.material = mat
	p.mesh = cuadro
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return p


## De frente a la cámara, esperando (para elegir el conjunto y para sacar las miniaturas); `grados`: girada eso
## (para mirarla de costado o de espaldas en las pruebas).
func posar(grados := 0.0) -> void:
	quieta()
	_festeja = true  # (así avanzar() no la vuelve a dar vuelta)
	_giro.rotation = Vector3(0, deg_to_rad(grados), 0)


func quieta() -> void:
	rollers(false)
	_festeja = false
	saltando = false
	_fin_desliza()
	pies = 0.0
	_giro.rotation = Vector3(0, PI, 0)
	_giro.position = Vector3.ZERO
	anim.speed_scale = 1.0
	anim.play("espera", 0.25)


func a_correr() -> void:
	_festeja = false
	anim.play(_ciclo(), 0.25)


## Cambia al carril de al lado (dir -1 o 1). Devuelve si pudo.
func mover(dir: int) -> bool:
	if _festeja or absi(carril + dir) > 1:
		return false
	carril += dir
	_desde_x = x
	_cambio = 0.0
	_lado = float(dir)
	return true


func saltar() -> bool:
	if saltando or _festeja:
		return false
	_fin_desliza()  # (desde la deslizada se puede saltar: se levanta de un salto)
	saltando = true
	_salto_t = 0.0
	_salto_apuro = 1.0
	anim.speed_scale = 1.0
	anim.play(SALTO, 0.07)
	return true


## Se tira al piso y se desliza (para pasar por debajo de lo que cruza a la altura de la cabeza). Devuelve si pudo:
## en el aire no puede, pero el salto se apura para que caiga enseguida (hay que volver a pedirlo al apoyar).
func deslizar() -> bool:
	if _festeja or deslizando:
		return false
	if saltando:
		_salto_apuro = 2.6
		anim.speed_scale = 2.6
		return false
	deslizando = true
	agachada = false
	_desliza_t = 0.0
	_desliza_arriba = -1.0
	anim.speed_scale = 1.6
	if anim.has_animation(DESLIZA):
		anim.play_section(DESLIZA, DESLIZA_ENTRA, DESLIZA_SALE, 0.08)
	return true


func _fin_desliza() -> void:
	deslizando = false
	agachada = false
	if _giro != null:
		_giro.scale = Vector3.ONE


## Se choca algo: se aclara un instante y se achica y vuelve (no se cae: sigue corriendo).
func chocar() -> void:
	_destello = 1.0
	var tw := create_tween()
	tw.tween_property(_giro, "scale", Vector3(1.12, 0.86, 1.12), 0.07)
	tw.tween_property(_giro, "scale", Vector3.ONE, 0.35).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)


## Se quedó sin vidas: frena, se da vuelta hacia la cámara y se queda esperando (sin drama: se vuelve a intentar).
func descansar() -> void:
	rollers(false)
	_festeja = true  # (ya no cambia de carril ni salta)
	saltando = false
	_fin_desliza()
	pies = 0.0
	anim.speed_scale = 1.0
	anim.play("espera", 0.4)
	var tw := create_tween().set_parallel()
	tw.tween_property(_giro, "rotation", Vector3.ZERO, 0.7).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.tween_property(_giro, "position:y", 0.0, 0.2)


## Vuelve a la carrera después de haberse quedado sin vidas (se miró un anuncio para seguir): gira otra vez de
## espaldas, en su carril, y espera la largada. Hasta que a_correr() la suelta no cambia de carril ni salta.
func retomar() -> void:
	_festeja = true  # (así avanzar() no la da vuelta de golpe: gira con el tween)
	saltando = false
	_fin_desliza()
	pies = 0.0
	anim.speed_scale = 1.0
	anim.play("espera", 0.25)
	var tw := create_tween()
	tw.tween_property(_giro, "rotation", Vector3(0, PI, 0), 0.55).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


## Llegó: se da vuelta hacia la cámara y festeja.
func festejar() -> void:
	rollers(false)
	_festeja = true
	saltando = false
	_fin_desliza()
	pies = 0.0
	anim.speed_scale = 1.0
	anim.play("festejo", 0.35)
	var tw := create_tween().set_parallel()
	tw.tween_property(_giro, "rotation", Vector3.ZERO, 0.6).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.tween_property(_giro, "position:y", 0.0, 0.2)


## La deslizada, cuadro a cuadro: rápido hasta el piso, despacio mientras va por el piso (ese tramo de la animación
## dura 0,36 s y acá DESLIZA_DURA) y rápido al levantarse; después, a correr.
func _deslizarse(delta: float) -> void:
	_desliza_t += delta
	if not anim.has_animation(DESLIZA):  # (un conjunto sin la animación: se achica y listo)
		var baja := _desliza_t > DESLIZA_BAJA.x and _desliza_t < DESLIZA_DURA + 0.1
		agachada = baja
		_giro.scale = Vector3(1.0, 0.45 if baja else 1.0, 1.0)
		if _desliza_t > DESLIZA_DURA + 0.25:
			_fin_desliza()
		return
	var en := anim.current_animation_position
	if anim.current_animation != DESLIZA or not anim.is_playing() or en >= DESLIZA_SALE - 0.02:
		_fin_desliza()
		anim.play(_ciclo(), 0.18)
		return
	if en < DESLIZA_PISO.x:
		anim.speed_scale = 1.6
	elif en < DESLIZA_PISO.y:
		anim.speed_scale = (DESLIZA_PISO.y - DESLIZA_PISO.x) / DESLIZA_DURA
	else:
		anim.speed_scale = 1.5
		if _desliza_arriba < 0.0:
			_desliza_arriba = _desliza_t
	agachada = _desliza_t >= DESLIZA_BAJA.x and (_desliza_arriba < 0.0 or _desliza_t - _desliza_arriba < DESLIZA_BAJA.y)


## `paso`: metros entre carriles. `ritmo`: a cuánto corre respecto de la animación (1 = 4,9 m/s).
func avanzar(delta: float, paso: float, ritmo: float) -> void:
	if pedida != "":  # el conjunto pedido: se lo pone cuando terminó de cargarse todo lo suyo
		var listo := true
		for r in _rutas(pedida):
			if r in _pedidas and ResourceLoader.load_threaded_get_status(r) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
				listo = false
		if listo:
			terminar_pedido()
	if _cambio < 1.0:
		_cambio = minf(_cambio + delta / CAMBIO, 1.0)
	var k := 1.0 - pow(1.0 - _cambio, 2.0)  # sale rápido y llega suave
	x = lerpf(_desde_x, carril * paso, k)
	position.x = x
	if _festeja:
		_sombra.scale = Vector3.ONE * _apoyo
		return
	# Se inclina hacia donde va y gira un poco el cuerpo mientras cambia de carril.
	var ladeo := _lado * sin(_cambio * PI)
	_giro.rotation = Vector3(0, PI - ladeo * 0.3, -ladeo * 0.16)
	if saltando:
		_salto_t += delta * _salto_apuro
		var u := clampf(inverse_lerp(SALTO_AIRE.x, SALTO_AIRE.y, _salto_t), 0.0, 1.0)
		var arco := sin(u * PI)
		pies = arco * SALTO_PIES
		_giro.position.y = arco * SALTO_EXTRA
		if _salto_t >= SALTO_DURA - 0.1:
			saltando = false
			pies = 0.0
			_giro.position.y = 0.0
			anim.play(_ciclo(), 0.12)
	elif deslizando:
		_deslizarse(delta)
	else:
		_ritmo = lerpf(_ritmo, ritmo, 1.0 - exp(-delta * 8.0))
		anim.speed_scale = clampf(_ritmo * PATINA_RITMO, PATINA_ENTRE.x, PATINA_ENTRE.y) if anim.current_animation == PATINA else clampf(_ritmo, 0.35, 1.6)
	_sombra.scale = Vector3.ONE * _apoyo * (1.0 - 0.35 * pies / SALTO_PIES)
	if deslizando:  # (acostada: la sombra redonda se alarga)
		_sombra.scale = Vector3(1.0, 1.0, 1.7 if agachada else 1.3) * _apoyo
	if _destello > 0.0:
		_destello = maxf(_destello - delta * 3.2, 0.0)
		for m in _mats + _mats_skin:
			m.set_shader_parameter("destello", _destello * (0.5 + 0.5 * sin(_destello * 26.0)))
