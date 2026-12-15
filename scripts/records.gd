class_name Records
## Los récords propios de cada juego (quedan en el celular, sin cuenta ni datos de nadie): el mejor tiempo del
## Memotest y del Rompecabezas en cada dificultad. Pedido de Ezequiel (30/11/2026): "En memotest y rompecabezas,
## tiempo de finalizado (por dificultad)". La Carrera guarda los suyos (puntos y estrellas por nivel, y el modo libre)
## en user://carrera.cfg. En las pruebas (piloto o modo captura) no se escribe el archivo.

const ARCHIVO := "user://records.cfg"
static var _cfg: ConfigFile


static func _abrir() -> ConfigFile:
	if _cfg == null:
		_cfg = ConfigFile.new()
		_cfg.load(ARCHIVO)  # (si todavía no existe, queda vacío)
	return _cfg


## El mejor tiempo (segundos) de ese juego en ese nivel; 0 si todavía no hay ninguno. (Prueba: --record=<segundos>
## hace de cuenta que ese es el récord de todos los niveles sin récord.)
static func mejor(juego: String, nivel: int) -> float:
	var v := float(_abrir().get_value(juego, "tiempo_%d" % nivel, 0.0))
	if v <= 0.0 and Game.args.has("record"):
		v = float(Game.args["record"])
	return v


## Anota un tiempo; devuelve si es el mejor hasta ahora (el primero también cuenta).
static func anotar(juego: String, nivel: int, segundos: float) -> bool:
	var antes := mejor(juego, nivel)
	if antes > 0.0 and segundos >= antes:
		return false
	_abrir().set_value(juego, "tiempo_%d" % nivel, snappedf(segundos, 0.01))
	if not Game.args.has("shot") and not Game.args.has("autoplay"):  # (las pruebas no dejan récords)
		_cfg.save(ARCHIVO)
	return true


## Un tiempo para mostrar: minutos y segundos ("0:42").
static func texto(segundos: float) -> String:
	var s := int(floor(segundos + 0.001))
	return "%d:%02d" % [s / 60, s % 60]
