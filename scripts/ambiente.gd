class_name Ambiente
extends Node
## Los sonidos de fondo de cada lugar de la Carrera. Pedido de Ezequiel (21/12/2026): "Tiene que haber sonidos
## característicos de fondo todo el tiempo, en el de la playa por ejemplo, gaviotas, sonido de olas y agua, leve
## viento". Lo crea y lo maneja Sfx: `Sfx.ambiente(lugar)` ("" lo apaga).
##
## De cada lugar, en assets/audio/ambiente/<lugar>/:
##  - `fondo.<wav|mp3|ogg>`: lo que suena todo el tiempo (las olas y el viento). Se repite solo, fundiendo su final
##    con su principio: el archivo no tiene que empalmar.
##  - `suelto_<algo>.<wav|mp3|ogg>`: sonidos sueltos (una gaviota, un trino) que suenan cada tanto, al azar, cada vez
##    con un volumen y un tono apenas distintos: así el fondo no se oye como una grabación que da vueltas.
## Un lugar sin archivos queda en silencio. Al pasar de un lugar a otro (el modo libre) se funden.
## Va por su propio bus, "Ambiente", que manda a "Sonidos": lo apaga y lo regula el volumen de los sonidos de los
## ajustes, y suena por debajo de los efectos y de la voz. En las capturas de prueba (--shot) no suena.

const BUS := "Ambiente"
const DB := -9.0             ## volumen del bus: por debajo de los efectos y de la voz
const CARPETA := "res://assets/audio/ambiente/"
const CRUCE := 1.6           ## segundos de fundido: entre un lugar y otro, y entre el final y el principio del fondo
const CADA := Vector2(5.0, 13.0)  ## cada cuántos segundos suena un sonido suelto (al azar entre los dos)
const CALLADO := -60.0

var lugar := ""
var _fondos: Array[AudioStreamPlayer] = []  ## dos: uno suena y el otro entra fundido
var _tw: Array[Tween] = [null, null]
var _cual := 0
var _largo := 0.0
var _suelto := AudioStreamPlayer.new()
var _sueltos: Array[AudioStream] = []
var _falta := 0.0
var _leidos := {}  ## lugar -> {"fondo": AudioStream o null, "sueltos": [...]}
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	for k in 2:
		var p := AudioStreamPlayer.new()
		p.bus = BUS
		p.volume_db = CALLADO
		add_child(p)
		_fondos.append(p)
	_suelto.bus = BUS
	add_child(_suelto)
	_rng.randomize()
	set_process(false)


## Pone el fondo de ese lugar ("" = ninguno), fundiéndolo con el que sonaba.
func poner(nuevo: String) -> void:
	if nuevo == lugar or Game.args.has("shot"):
		return
	lugar = nuevo
	var datos := _de(nuevo)
	_sueltos = datos.sueltos
	_falta = _rng.randf_range(2.0, 5.0)
	_entrar(datos.fondo)
	set_process(datos.fondo != null or not _sueltos.is_empty())
	if OS.is_debug_build():
		print("ambiente: ", nuevo if nuevo != "" else "(ninguno)", " · fondo ", "sí (%.1f s)" % _largo if datos.fondo != null else "no",
			" · sueltos ", _sueltos.size())


## Lo que hay de ese lugar (se lee una vez).
func _de(cual: String) -> Dictionary:
	if not _leidos.has(cual):
		var fondo: AudioStream = null
		var sueltos: Array[AudioStream] = []
		if cual != "":
			for f in ResourceLoader.list_directory(CARPETA + cual):
				if not (f.get_extension() in ["wav", "mp3", "ogg"]):
					continue
				var s := load(CARPETA + cual + "/" + f) as AudioStream
				if s == null:
					continue
				if f.get_basename() == "fondo":
					fondo = s
				elif f.begins_with("suelto"):
					sueltos.append(s)
		_leidos[cual] = {"fondo": fondo, "sueltos": sueltos}
	return _leidos[cual]


## Entra ese fondo desde el principio, fundido con lo que sonaba (otro lugar, o su propio final); null = silencio.
func _entrar(stream: AudioStream) -> void:
	_fundir(_cual, CALLADO, true)
	_cual = 1 - _cual
	_largo = 0.0
	if stream == null:
		return
	var p := _fondos[_cual]
	p.stream = stream
	p.volume_db = CALLADO
	p.play()
	_largo = stream.get_length()
	_fundir(_cual, 0.0, false)


func _fundir(k: int, db: float, parar: bool) -> void:
	if _tw[k] != null:
		_tw[k].kill()
	var p := _fondos[k]
	if not p.playing:
		return
	_tw[k] = create_tween()
	_tw[k].tween_property(p, "volume_db", db, CRUCE)
	if parar:
		_tw[k].tween_callback(p.stop)


func _process(delta: float) -> void:
	var p := _fondos[_cual]
	# (el fondo se repite solo: poco antes de terminar entra otra vez desde el principio, fundido con su final)
	if _largo > CRUCE * 2.5 and p.playing and p.get_playback_position() >= _largo - CRUCE:
		_entrar(p.stream)
	if not _sueltos.is_empty():
		_falta -= delta
		if _falta <= 0.0 and not _suelto.playing:
			_falta = _rng.randf_range(CADA.x, CADA.y)
			_suelto.stream = _sueltos[_rng.randi() % _sueltos.size()]
			_suelto.volume_db = _rng.randf_range(-7.0, -1.0)
			_suelto.pitch_scale = _rng.randf_range(0.94, 1.07)
			_suelto.play()
