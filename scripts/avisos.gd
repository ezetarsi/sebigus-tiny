class_name Avisos
## El aviso de cada día: "tu sobre de figuritas te espera". Pedido de Ezequiel (22/12/2026): "Notificaciones para que
## el usuario entre todos los días a cumplir el objetivo". Lo muestra el plugin de Android propio "TinyAvisos"
## (tools/tiny_android): un aviso local, con una alarma del celular; no hay servidor ni sale ningún dato.
##
## Cómo se cuida a los chicos (decisiones mías, se pueden cambiar; la política de Familias de Google Play, leída ese
## día, no dice nada de avisos ni de rachas, pero la regla del juego es no apurar):
##  - apagado de entrada. Lo prende una persona grande desde los ajustes del inicio (la campana), después de la
##    pantalla para grandes (ParaGrandes); recién ahí Android pide su permiso (desde Android 13 los avisos vienen
##    apagados y hay que pedirlo, en contexto);
##  - a lo sumo uno por día, a las `HORA`:`MINUTO`, y solo si ese día no se abrió el juego: cada vez que se abre
##    (`al_entrar`), el próximo se corre a mañana y el de hoy, si estaba a la vista, se saca;
##  - si se ignoran tres días seguidos, no se avisa más hasta que se vuelva a abrir el juego;
##  - el texto invita, no apura: nada de "se te va la racha".
## En la PC, el simulacro de prueba: --avisos=simulado (con `si`, ya prendidos; con `niega`, Android no da el
## permiso). Sin `static var`.

const PLUGIN := "TinyAvisos"
const HORA := 17
const MINUTO := 30
const TITULO := "Tiny"
const TEXTO := "¡Tu sobre de figuritas de hoy te espera!"


static func _prueba() -> PackedStringArray:
	return String(Game.args.get("avisos", "")).split(",", false)


static func _simulado() -> bool:
	return "simulado" in _prueba()


static func _plugin() -> Object:
	return Engine.get_singleton(PLUGIN) if Engine.has_singleton(PLUGIN) else null


## Si en este celular se pueden prender los avisos (o está el simulacro de prueba).
static func disponible() -> bool:
	return _simulado() or Engine.has_singleton(PLUGIN)


## Si están prendidos y Android los deja mostrar.
static func prendidos() -> bool:
	if _simulado():
		return bool(Game.recuerdos.get("avisos_simulados", "si" in _prueba()))
	var p := _plugin()
	return p != null and bool(p.call("activos")) and bool(p.call("permitidos"))


## Prende los avisos (se llama después de la pantalla para grandes): pide el permiso de Android si hace falta y, si
## lo dan, deja el primero para mañana. Llama a `al_volver` con si quedaron prendidos.
static func prender(al_volver: Callable) -> void:
	if _simulado():
		var si := not ("niega" in _prueba())
		Game.recuerdos["avisos_simulados"] = si
		print("avisos: ", "prendidos · el primero, mañana a las %d:%02d" % [HORA, MINUTO] if si else "Android no dio el permiso")
		al_volver.call(si)
		return
	var p := _plugin()
	if p == null:
		al_volver.call(false)
		return
	Game.recuerdos["avisos_vuelve"] = al_volver
	if not p.is_connected("permiso", _permiso):
		p.connect("permiso", _permiso)
	p.call("pedirPermiso")


static func _permiso(si: bool) -> void:
	var vuelve: Callable = Game.recuerdos.get("avisos_vuelve", Callable())
	Game.recuerdos.erase("avisos_vuelve")
	if si:
		_plugin().call("programar", HORA, MINUTO, TITULO, TEXTO)
	if OS.is_debug_build():
		print("avisos: ", "prendidos · el primero, mañana a las %d:%02d" % [HORA, MINUTO] if si else "Android no dio el permiso")
	if vuelve.is_valid():
		vuelve.call_deferred(si)


static func apagar() -> void:
	if _simulado():
		Game.recuerdos["avisos_simulados"] = false
		print("avisos: apagados")
		return
	var p := _plugin()
	if p != null:
		p.call("cancelar")


## Se abrió el juego (lo llama el menú al aparecer y al volver de segundo plano): hoy ya no hace falta avisar.
static func al_entrar() -> void:
	if _simulado():
		return
	var p := _plugin()
	if p != null and bool(p.call("activos")):
		p.call("programar", HORA, MINUTO, TITULO, TEXTO)
