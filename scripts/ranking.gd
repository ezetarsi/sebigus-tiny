class_name Ranking
## Competir con otros jugadores: las tablas de posiciones de Google Play Games. Pedido de Ezequiel (30/11/2026):
## "competencia con otros jugadores (playstore)"; y, a la pregunta de para qué público se declara el juego: "Chicos y
## grandes". Con ese público, la política de Familias de Google Play deja usar un servicio que no está aprobado para
## chicos (el inicio de sesión de Play Games) solo detrás de una pantalla de edad neutral y sin que haga falta para
## jugar. Por eso:
##  - nada de Play Games se inicia hasta que alguien pasó la pantalla de edad (Edad) como grande;
##  - de la edad se guarda solo el resultado (sí o no), nunca lo que se tecleó; y se pregunta una sola vez (si no,
##    bastaría con probar hasta acertar);
##  - todo el juego y los récords propios (Records) andan igual sin esto.
## El servicio es un plugin de Android propio, "TinyPlayGames" (tools/tiny_android: va en el APK al exportar con
## Gradle; lo suma addons/tiny_android). Tiene lo mínimo: iniciar, entrar, mandar, abrirTablas y la señal sesion.
## Es propio porque el plugin que se bajó primero (GodotPlayGameServices) necesita que Play Games se inicie al
## abrir la app, y acá eso solo puede pasar después de la pantalla de edad (con el SDK sin iniciar no cargaba: visto
## en el celular el 01/12/2026). Mientras `TABLAS` no tenga ningún id (falta crear las tablas en Play Console),
## `disponible()` da falso: el plugin está en el APK pero no se inicia nunca y en el juego no aparece nada. En la
## PC, el simulacro de prueba: --ranking=simulado.

const ARCHIVO := "user://ranking.cfg"
const PLUGIN := "TinyPlayGames"  ## el plugin de Android propio (tools/tiny_android)
## Desde qué edad no se es "chico" para esto (decisión mía: 13, la edad de una cuenta de Google en la Argentina; al
## publicar en otros países hay que revisarla: en algunos es 14 o 16).
const EDAD_MINIMA := 13
## El id de cada tabla en Play Console ("" = todavía no está creada: ese puntaje no se manda). Las de tiempo
## (Memotest y Rompecabezas) son de "menos es mejor" y van en milésimas de segundo; las de la Carrera, en puntos.
const TABLAS := {
	"memotest_0": "", "memotest_1": "", "memotest_2": "", "memotest_3": "",
	"puzzle_0": "", "puzzle_1": "", "puzzle_2": "", "puzzle_3": "",
	"carrera_0": "", "carrera_1": "", "carrera_2": "", "carrera_3": "", "carrera_libre": "",
}

static var _cfg: ConfigFile
static var _conectado := false  ## si ya se inició el servicio en esta sesión
static var _play: Object         ## el plugin de Android ya iniciado (null: todavía no, o no está en este APK)
static var _dentro := false      ## si Play Games avisó que hay sesión iniciada
static var _enviados := false    ## si ya se mandaron los récords que había (una vez por sesión)
static var _abrir_tablas := false  ## hay que abrir las tablas apenas haya sesión
static var _pidio_entrar := false  ## ya se le pidió entrar a mano (una vez por toque)


static func _abrir() -> ConfigFile:
	if _cfg == null:
		_cfg = ConfigFile.new()
		_cfg.load(ARCHIVO)  # (si todavía no existe, queda vacío)
		var prueba := String(Game.args.get("edad", ""))  # prueba: --edad=grande o --edad=chico (ya contestada)
		if prueba in ["grande", "chico"]:
			_cfg.set_value("edad", "grande", prueba == "grande")
	return _cfg


static func _simulado() -> bool:
	return Game.args.get("ranking", "") == "simulado"


## Si el plugin de Android está en este APK (en la PC, nunca).
static func _plugin() -> bool:
	return Engine.has_singleton(PLUGIN)


## Si hay con qué competir en este celular: el plugin de Android y alguna tabla con id (o el simulacro de prueba).
static func disponible() -> bool:
	if _simulado():
		return true
	if not _plugin():
		return false
	for clave in TABLAS:
		if String(TABLAS[clave]) != "":
			return true
	return false


## Si ya se contestó la pantalla de edad.
static func preguntada() -> bool:
	return _abrir().has_section_key("edad", "grande")


## Si quien contestó la pantalla de edad es grande (falso mientras no se contestó).
static func grande() -> bool:
	return bool(_abrir().get_value("edad", "grande", false))


## Si hay que ofrecer las tablas (el botón del mundo): hay servicio y nadie contestó que es chico.
static func ofrecer() -> bool:
	return disponible() and (not preguntada() or grande())


## Si ese mes y ese año de nacimiento existen y no son del futuro (ni de hace más de 120 años).
static func mes_valido(mes: int, anio: int) -> bool:
	var hoy := Time.get_date_dict_from_system()
	if mes < 1 or mes > 12 or anio < int(hoy.year) - 120:
		return false
	return [anio, mes] <= [int(hoy.year), int(hoy.month)]


## Anota la respuesta de la pantalla de edad cuando se preguntan los años, y devuelve si es grande.
static func responder_anios(anios: int) -> bool:
	return _anotar(anios >= EDAD_MINIMA)


## Lo mismo cuando se preguntan el mes y el año de nacimiento. Sin el día no se sabe si en el mes del cumpleaños ya
## los cumplió: ese mes cuenta como que todavía no.
static func responder_nacimiento(mes: int, anio: int) -> bool:
	var hoy := Time.get_date_dict_from_system()
	var anios := int(hoy.year) - anio - (1 if mes >= int(hoy.month) else 0)
	return _anotar(anios >= EDAD_MINIMA)


## Guarda solo el resultado (si es grande o no): lo que se tecleó no queda en ningún lado.
static func _anotar(es_grande: bool) -> bool:
	_abrir().set_value("edad", "grande", es_grande)
	if not Game.args.has("shot") and not Game.args.has("autoplay"):  # (las pruebas no dejan nada guardado)
		_cfg.save(ARCHIVO)
	return es_grande


## Al arrancar el juego (lo llama Game): si en este celular ya se pasó la pantalla de edad como grande, se inicia el
## servicio, así los puntajes se mandan sin tener que abrir las tablas en cada sesión. Si nadie la pasó, nada.
static func arrancar() -> void:
	if OS.is_debug_build() and OS.get_name() == "Android":  # (para ver en el registro del celular que cargó)
		var con_id := TABLAS.values().filter(func(id: String) -> bool: return id != "").size()
		print("ranking: plugin en el APK: ", _plugin(), " · tablas con id: ", con_id, " · hay servicio: ", disponible())
	if disponible() and grande():
		_conectar()


## Inicia el servicio, una vez por sesión: recién acá Play Games intenta entrar con la cuenta del celular (lo hace
## solo, sin cartel, al iniciarse su SDK). Cuando avisa que hay sesión se mandan los récords que ya había.
static func _conectar() -> void:
	if _conectado:
		return
	_conectado = true
	if _simulado():
		print("ranking: servicio iniciado (simulacro)")
		enviar_records()
		return
	if not _plugin():
		return
	_play = Engine.get_singleton(PLUGIN)
	_play.connect("sesion", _sesion)
	_play.call("iniciar")  # inicia el SDK y pregunta si hay sesión: contesta por la señal sesion


## Play Games avisa si hay sesión (después de iniciar o de entrar).
static func _sesion(dentro: bool) -> void:
	_dentro = dentro
	if dentro:
		if not _enviados:
			_enviados = true
			enviar_records()
		if _abrir_tablas:
			_abrir_tablas = false
			_play.call("abrirTablas")
	elif _abrir_tablas and not _pidio_entrar:  # no entró solo: se le pide entrar (o crear su perfil), una vez
		_pidio_entrar = true
		_play.call("entrar")
	else:
		_abrir_tablas = false


## Abre las tablas de posiciones (las pantallas son las de Google). Solo para quien pasó la pantalla de edad como
## grande. Si todavía no hay sesión, primero se pide entrar y las tablas se abren cuando entra.
static func abrir_tablas() -> void:
	if not (disponible() and grande()):
		return
	var recien := not _conectado
	_conectar()
	if _simulado():
		print("ranking: se abren las tablas (simulacro)")
		return
	if _play == null:
		return
	if _dentro:
		_play.call("abrirTablas")
		return
	_abrir_tablas = true
	_pidio_entrar = not recien  # (recién iniciado: primero se espera la respuesta del intento automático)
	if not recien:
		_play.call("entrar")


## Manda un puntaje a su tabla: `nivel` es el número de nivel o "libre"; `valor`, segundos (Memotest y
## Rompecabezas) o puntos (Carrera). No hace nada si no hay servicio, si no se pasó la pantalla de edad como grande,
## si no hay sesión o si esa tabla no tiene id.
static func enviar(juego: String, nivel: Variant, valor: float) -> void:
	if not (disponible() and grande() and _conectado) or valor <= 0.0:
		return
	if Game.args.has("autoplay") and not _simulado():  # (los puntajes del piloto de prueba no van a las tablas)
		return
	var clave := "%s_%s" % [juego, str(nivel)]
	var numero := int(round(valor * 1000.0)) if juego != "carrera" else int(valor)
	if _simulado():
		print("ranking: manda ", clave, " = ", numero, " (simulacro)")
		return
	var id := String(TABLAS.get(clave, ""))
	if id != "" and _play != null and _dentro:
		_play.call("mandar", id, numero)


## Manda todos los récords propios que ya hay en el celular (al haber sesión por primera vez en la sesión).
static func enviar_records() -> void:
	for juego in ["memotest", "puzzle"]:
		for nivel in 4:
			enviar(juego, nivel, Records.mejor(juego, nivel))
	var carrera := ConfigFile.new()
	carrera.load("user://carrera.cfg")
	for nivel in 4:
		enviar("carrera", nivel, float(carrera.get_value("records", "puntos_%d" % nivel, 0)))
	enviar("carrera", "libre", float(carrera.get_value("records", "puntos_libre", 0)))
