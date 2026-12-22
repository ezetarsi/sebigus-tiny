class_name Recompensas
## Las recompensas por volver a jugar: el álbum de figuritas de Tiny. Pedido de Ezequiel (22/12/2026): "Diseñemos un
## sistema de recompensas por jugar una carrera diaria, por conectarse 1 día, 1 semana seguida, 1 mes seguido, etc.";
## a mi propuesta del álbum: "Sí, el álbum".
##
## Cómo funciona (lo que no es cita suya es decisión mía, y se puede cambiar):
##  - No hay moneda del juego. El premio es siempre un sobre de figuritas (`POR_SOBRE`: cuántas trae cada uno), que
##    nunca vienen repetidas: salen al azar de las que faltan.
##  - Cada día que se entra al juego: un sobre ("dia"). La carrera del día (el mismo recorrido para todos ese día: la
##    semilla sale de la fecha; el lugar cambia con el día, `LUGARES_DEL_DIA`) da otro ("carrera"), con solo
##    terminarla, se llegue o no.
##  - Rachas: a los `HITOS` días seguidos (y después cada `HITO_CADA`), un sobre dorado, más grande. Los días jugados
##    en total, se corte o no la racha, también tienen los suyos (`HITOS_TOTAL`).
##  - Sin castigo (la regla del juego): si se falta un solo día, la racha sigue (un "día de descanso" cada
##    `DESCANSO_CADA` días); si se corta, empieza otra de 1 sin perder nada de lo ganado, y sus hitos se pueden volver
##    a ganar. En ningún lado se dice que se perdió algo.
## Las figuritas las arma tools/build_assets.py --album (assets/album/: una imagen por figurita y album.json, con las
## páginas). Lo guardado va a user://recompensas.cfg (es del jugador: no se borra). La fecha es la del celular: quien
## la cambie se lleva sobres de más; no importa (no hay nada que comprar con ellos). Si la fecha va para atrás, no
## pasa nada hasta que alcance a la última guardada.
## Sin `static var` (ver CLAUDE.md, build 0.23.0): lo que hay que recordar va en Game.recuerdos.
##
## Pruebas: con --album=<cosas separadas por comas> (o en modo captura) no se lee ni se escribe lo guardado: se
## arranca de cero, o de lo que digan `racha<N>`, `tengo<N>` (las primeras N figuritas), `sobres<N>`, `dorado<N>`,
## `total<N>`, `hecha` (la carrera del día ya corrida) y `falta<N>` (la última vez fue hace N días: con 1 la racha
## sigue, con 2 usa el día de descanso, con 3 empieza otra). Además `abre` (el menú abre el álbum), `sobre` (abre
## solo un sobre) y `pagina<N>`. La cuenta de los días se prueba sola con el scratchpad album/probar.gd.

const ARCHIVO := "user://recompensas.cfg"
const DATOS := "res://assets/album/album.json"
const FIGUS := "res://assets/album/"
const POR_SOBRE := {"dia": 3, "carrera": 3, "dorado": 6}
const HITOS := [3, 7, 14, 30]                    ## días seguidos que dan un sobre dorado
const HITO_CADA := 30                            ## después del último de la lista, cada tantos días
const HITOS_TOTAL := [10, 25, 50, 100, 200, 365]  ## días jugados en total (se corte o no la racha)
const DESCANSO_CADA := 7                         ## un día faltado no corta la racha si el descanso anterior fue hace tanto
const LUGARES_DEL_DIA := ["parque", "playa", "dulces", "bosque", "mar", "nieve", "pop"]  ## la carrera del día
const CLAVES := {"ultimo": -1, "racha": 0, "mejor": 0, "total": 0, "descanso": -1000, "carrera": -1}


static func _prueba() -> PackedStringArray:
	return String(Game.args.get("album", "")).split(",", false)


## El número que sigue a una palabra en las opciones de prueba (--album=racha5 -> 5); -1 si no está.
static func _n(palabra: String) -> int:
	for p in _prueba():
		if p.begins_with(palabra) and p.substr(palabra.length()).is_valid_int():
			return int(p.substr(palabra.length()))
	return -1


static func _de_prueba() -> bool:
	return Game.args.has("album") or Game.args.has("shot")


## El día de hoy, como número (los días que pasaron desde 1970, con la hora del celular).
static func hoy() -> int:
	var zona: Dictionary = Time.get_time_zone_from_system()
	return int(floor((Time.get_unix_time_from_system() + float(zona.get("bias", 0)) * 60.0) / 86400.0))


## Lo guardado: {ultimo, racha, mejor, total, descanso, carrera, sobres, tengo, hitos_racha, hitos_total}.
static func _estado() -> Dictionary:
	if Game.recuerdos.has("recompensas"):
		return Game.recuerdos["recompensas"]
	var e := CLAVES.duplicate()
	e["sobres"] = []
	e["tengo"] = []
	e["hitos_racha"] = []
	e["hitos_total"] = []
	if _de_prueba():
		var dia := hoy()
		if _n("racha") >= 0:
			e.racha = _n("racha")
			e.mejor = e.racha
			e.total = maxi(e.racha, _n("total"))
			e.ultimo = dia
			e.hitos_racha = HITOS.filter(func(h: int) -> bool: return h <= e.racha)
		if _n("total") >= 0:
			e.total = _n("total")
		if _n("falta") >= 0:
			e.ultimo = dia - _n("falta")
		if _n("tengo") >= 0:
			e.tengo = todas().slice(0, _n("tengo"))
		for i in maxi(_n("sobres"), 0):
			e.sobres.append("dia")
		for i in maxi(_n("dorado"), 0):
			e.sobres.append("dorado")
		if "hecha" in _prueba():
			e.carrera = dia
	else:
		var cfg := ConfigFile.new()
		cfg.load(ARCHIVO)  # (si no existe queda vacío)
		for k: String in CLAVES:
			e[k] = int(cfg.get_value("dias", k, CLAVES[k]))
		for k: String in ["sobres", "tengo", "hitos_racha", "hitos_total"]:
			e[k] = Array(cfg.get_value("album", k, []))
	Game.recuerdos["recompensas"] = e
	return e


static func _guardar() -> void:
	if _de_prueba():  # (las pruebas no tocan lo guardado)
		return
	var e := _estado()
	var cfg := ConfigFile.new()
	for k: String in CLAVES:
		cfg.set_value("dias", k, int(e[k]))
	for k: String in ["sobres", "tengo", "hitos_racha", "hitos_total"]:
		cfg.set_value("album", k, e[k])
	cfg.save(ARCHIVO)


## La cuenta de los días, sin nada del juego alrededor (se prueba sola): anota en `e` que se entró el día `dia` y
## devuelve qué pasó: {nuevo: es otro día, sobres: los que se ganaron, descanso: se usó el día de descanso, otra: la
## racha empezó de nuevo}.
static func avanzar(e: Dictionary, dia: int) -> Dictionary:
	var ultimo := int(e.ultimo)
	if ultimo >= 0 and dia <= ultimo:
		return {"nuevo": false, "sobres": [], "descanso": false, "otra": false}
	var faltados := dia - ultimo - 1 if ultimo >= 0 else 0
	var descanso := false
	var otra := false
	if ultimo < 0 or faltados == 0:
		e.racha = int(e.racha) + 1
	elif faltados == 1 and dia - int(e.descanso) >= DESCANSO_CADA:
		e.racha = int(e.racha) + 1  # (faltó un día: el día de descanso; la racha sigue)
		e.descanso = dia
		descanso = true
	else:
		e.racha = 1
		e.hitos_racha = []
		otra = true
	e.mejor = maxi(int(e.mejor), int(e.racha))
	e.total = int(e.total) + 1
	e.ultimo = dia
	var sobres: Array = ["dia"]
	var racha := int(e.racha)
	var hito := racha in HITOS or (racha > int(HITOS[-1]) and racha % HITO_CADA == 0)
	if hito and racha not in e.hitos_racha:
		(e.hitos_racha as Array).append(racha)
		sobres.append("dorado")
	if int(e.total) in HITOS_TOTAL and int(e.total) not in e.hitos_total:
		(e.hitos_total as Array).append(int(e.total))
		sobres.append("dorado")
	(e.sobres as Array).append_array(sobres)
	return {"nuevo": true, "sobres": sobres, "descanso": descanso, "otra": otra}


## Se entró al juego (lo llama el menú al aparecer y al volver de segundo plano): si es otro día, anota el día y
## deja el sobre. Devuelve lo de avanzar().
static func entrar() -> Dictionary:
	if "cuenta" in _prueba():
		_probar_cuenta()
	var info := avanzar(_estado(), hoy())
	if info.nuevo:
		_guardar()
		if OS.is_debug_build():
			var e := _estado()
			print("recompensas: día nuevo · racha ", e.racha, " · en total ", e.total, " · sobres ", info.sobres,
				" · descanso" if info.descanso else "", " · racha nueva" if info.otra and int(e.total) > 1 else "")
	return info


## Prueba (--album=cuenta): la cuenta de los días con varias historias, escrita en el registro. De cada día que se
## entra: "día:racha", con D si salió un sobre dorado, z si se usó el día de descanso y = si no contó como día nuevo.
static func _probar_cuenta() -> void:
	var historias := {
		"diez seguidos": range(10), "falta uno": [0, 1, 3, 4], "falta uno dos veces en la semana": [0, 1, 3, 5, 6],
		"otro descanso a los 7 días": [0, 2, 3, 4, 5, 6, 7, 8, 10, 11], "faltan dos": [0, 1, 2, 5, 6, 7],
		"el mismo día y para atrás": [0, 0, 1, 0, 1, 2], "dos meses": range(61),
	}
	for nombre: String in historias:
		var e := CLAVES.duplicate()
		for k: String in ["sobres", "tengo", "hitos_racha", "hitos_total"]:
			e[k] = []
		var linea := ""
		for d: int in historias[nombre]:
			var info := avanzar(e, 20000 + d)
			linea += "%d:%d%s%s%s " % [d, e.racha, "D" if "dorado" in info.sobres else "", "z" if info.descanso else "",
				"" if info.nuevo else "="]
		print("recompensas: cuenta · ", nombre, " -> ", linea, "| total ", e.total, " mejor ", e.mejor, " sobres ", (e.sobres as Array).size())


static func racha() -> int:
	return int(_estado().racha)


static func mejor() -> int:
	return int(_estado().mejor)


static func total() -> int:
	return int(_estado().total)


## El próximo hito de la racha (a cuántos días seguidos llega el próximo sobre dorado).
static func proximo_hito() -> int:
	var r := racha()
	for h: int in HITOS:
		if h > r:
			return h
	return (r / HITO_CADA + 1) * HITO_CADA


## Los sobres sin abrir, en el orden en que se ganaron ("dia", "carrera" o "dorado").
static func sobres() -> Array:
	return _estado().sobres


# ------------------------------------------------------------------------------------------------------ el álbum

static func _album() -> Dictionary:
	if not Game.recuerdos.has("album_datos"):
		var datos := {"paginas": []}
		if ResourceLoader.exists(DATOS):
			datos = load(DATOS).data
		Game.recuerdos["album_datos"] = datos
	return Game.recuerdos["album_datos"]


## Las páginas del álbum: [{id, nombre, color, figus: [ids]}].
static func paginas() -> Array:
	return _album().get("paginas", [])


## Todas las figuritas, en el orden del álbum.
static func todas() -> Array:
	var out: Array = []
	for p: Dictionary in paginas():
		out.append_array(p.figus)
	return out


static func tengo(id: String) -> bool:
	return id in _estado().tengo


static func cuantas() -> int:
	return (_estado().tengo as Array).size()


## En qué página está esa figurita (-1 si no está).
static func pagina_de(id: String) -> int:
	var ps := paginas()
	for i in ps.size():
		if id in ps[i].figus:
			return i
	return -1


## Abre el primer sobre sin abrir: {tipo, figus: las figuritas que salieron}. Sin sobres, {}. Con el álbum completo
## el sobre sale vacío.
static func abrir_sobre() -> Dictionary:
	var e := _estado()
	var lista: Array = e.sobres
	if lista.is_empty():
		return {}
	var tipo: String = lista.pop_front()
	var faltan := todas().filter(func(id: String) -> bool: return id not in e.tengo)
	var azar := RandomNumberGenerator.new()
	if Game.args.has("shot"):  # (en las capturas salen siempre las mismas)
		azar.seed = 20261222 + (e.tengo as Array).size()
	else:
		azar.randomize()
	var salen: Array = []
	for i in mini(int(POR_SOBRE.get(tipo, 3)), faltan.size()):
		var k := azar.randi_range(0, faltan.size() - 1)
		salen.append(faltan[k])
		faltan.remove_at(k)
	(e.tengo as Array).append_array(salen)
	_guardar()
	if OS.is_debug_build():
		print("recompensas: sobre ", tipo, " · ", salen, " · tiene ", cuantas(), " de ", todas().size())
	return {"tipo": tipo, "figus": salen}


# ------------------------------------------------------------------------------------------- la carrera del día

static func carrera_hecha() -> bool:
	return int(_estado().carrera) == hoy()


## Se terminó la carrera del día: la primera vez de cada día deja un sobre. Devuelve si lo dejó.
static func anotar_carrera() -> bool:
	if carrera_hecha():
		return false
	var e := _estado()
	e.carrera = hoy()
	(e.sobres as Array).append("carrera")
	_guardar()
	if OS.is_debug_build():
		print("recompensas: carrera del día hecha · un sobre más")
	return true


## La semilla del recorrido de hoy (la misma para todos los que corran ese día).
static func semilla_del_dia() -> int:
	return 20261222 if Game.args.has("shot") else hash("tiny carrera del día %d" % hoy())


## El lugar de la carrera de hoy: uno por día, en ronda.
static func lugar_del_dia() -> String:
	return LUGARES_DEL_DIA[posmod(hoy(), LUGARES_DEL_DIA.size())]
