extends Node
## Autoload "Sfx": efectos, voz y música.
## - play(id): efecto de assets/audio/sfx/<id>.wav
## - say(id): frase de assets/audio/voz/<id>.mp3; corta la anterior, o espera con queue = true
## - La música suena en loop y baja sola mientras habla la voz: la canción en el inicio y el menú, la
##   instrumental mientras se juega (music_for, la llama Game al cambiar de pantalla; se funden una en otra).
## - voice_level(): volumen de la voz ahora (0 a 1), para mover la boca de Tiny.
## - ambiente(lugar): el sonido de fondo de ese lugar de la Carrera (scripts/ambiente.gd).
## - Volumen: set_level("musica" o "sonidos", 0 a 5); queda guardado. "Sonidos" son los efectos y la voz.

const MUSIC_DB := -9.0
const MUSIC_DUCK_DB := -20.0
const SETTINGS := "user://ajustes.cfg"
const SOUND_BUS := "Sonidos"
const VOICE_BUS := "Voz"
const MUSIC_BUS := "Musica"
const TRACKS := {"menu": "res://assets/audio/musica/menu.mp3", "juego": "res://assets/audio/musica/juego.mp3"}
const MENU_SCENES := ["splash", "menu"]
const LEVELS := 5
## Volumen de cada nivel (dB del bus; el 0 es apagado). La música viene en el 4, que es como sonaba hasta ahora (el
## 5 es un poco más fuerte); los sonidos, en el 5 (más fuerte se saturarían).
const LEVEL_DB := {
	"musica": [-80.0, -17.0, -10.5, -5.0, 0.0, 3.5],
	"sonidos": [-80.0, -21.0, -14.0, -8.5, -4.0, 0.0],
}
const LEVEL_BUS := {"musica": MUSIC_BUS, "sonidos": SOUND_BUS}

## La música viene apagada (Ezequiel, 02/12/2026, después de una reunión con Santi: "Música off por defecto,
## activable desde el menú si se quiere"); los sonidos, al máximo.
var levels := {"musica": 0, "sonidos": 5}
const AJUSTES_VERSION := 2  ## 2: la música pasó a venir apagada (lo guardado antes de eso se apaga una sola vez)
var _sounds := {}
var _players: Array[AudioStreamPlayer] = []
var _voice := AudioStreamPlayer.new()
var _music := AudioStreamPlayer.new()
var _ambiente := Ambiente.new()  ## los sonidos de fondo de cada lugar de la Carrera
var _track := ""
var _queue: Array[String] = []
var _vol: Tween       ## el que mueve el volumen de la música
var _fading := false  ## se está fundiendo de una canción a la otra


func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	for path in _list("res://assets/audio/sfx", "wav"):
		_sounds[path.get_file().get_basename()] = load(path)
	# Buses: "Sonidos" (efectos y voz: su volumen es el de los ajustes), "Voz" (va a Sonidos; tiene su propio bus
	# para medir cuánto suena antes de ese volumen: la boca de Tiny la sigue igual aunque esté bajita) y "Musica".
	_add_bus(SOUND_BUS, "Master")
	_add_bus(VOICE_BUS, SOUND_BUS)
	_add_bus(MUSIC_BUS, "Master")
	# El fondo de cada lugar de la Carrera (ver Ambiente): por su bus, que manda a Sonidos y va más bajo.
	_add_bus(Ambiente.BUS, SOUND_BUS)
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index(Ambiente.BUS), Ambiente.DB)
	add_child(_ambiente)
	for i in 6:
		var p := AudioStreamPlayer.new()
		p.bus = SOUND_BUS
		add_child(p)
		_players.append(p)
	_voice.bus = VOICE_BUS
	add_child(_voice)
	_voice.finished.connect(_on_voice_finished)

	_music.volume_db = MUSIC_DB
	_music.bus = MUSIC_BUS
	add_child(_music)

	var cfg := ConfigFile.new()
	if cfg.load(SETTINGS) == OK:
		levels.musica = int(cfg.get_value("audio", "nivel_musica", 0))
		levels.sonidos = int(cfg.get_value("audio", "nivel_sonidos", 5))
		# Quien ya tenía el juego (con la música prendida, que era lo de fábrica) también arranca con la música
		# apagada: una sola vez; si después la prende desde el menú, queda prendida.
		if int(cfg.get_value("audio", "version", 1)) < AJUSTES_VERSION:
			levels.musica = 0
			cfg.set_value("audio", "nivel_musica", 0)
			cfg.set_value("audio", "version", AJUSTES_VERSION)
			if not Game.args.has("shot"):
				cfg.save(SETTINGS)
	for kind in levels:
		levels[kind] = clampi(levels[kind], 0, LEVELS)
		_apply_level(kind)
	music_for("splash")


func _add_bus(bus: String, send: String) -> void:
	if AudioServer.get_bus_index(bus) >= 0:
		return
	AudioServer.add_bus()
	AudioServer.set_bus_name(AudioServer.bus_count - 1, bus)
	AudioServer.set_bus_send(AudioServer.bus_count - 1, send)


func _apply_level(kind: String) -> void:
	var bus := AudioServer.get_bus_index(LEVEL_BUS[kind])
	AudioServer.set_bus_volume_db(bus, LEVEL_DB[kind][levels[kind]])
	AudioServer.set_bus_mute(bus, levels[kind] == 0)


## Volumen de la música ("musica") o de los efectos y la voz ("sonidos"): de 0 (apagado) a 5. Queda guardado.
func set_level(kind: String, level: int) -> void:
	level = clampi(level, 0, LEVELS)
	if level == levels[kind]:
		return
	levels[kind] = level
	_apply_level(kind)
	if kind == "musica":
		if level == 0:
			_music.stop()
		elif not _music.playing and _music.stream != null:
			_music.play()
	elif _voice.playing:
		_duck(level > 0)  # si se apagan los sonidos a mitad de una frase, la música vuelve a subir
	var cfg := ConfigFile.new()
	cfg.load(SETTINGS)
	cfg.set_value("audio", "nivel_" + kind, level)
	cfg.set_value("audio", "version", AJUSTES_VERSION)
	cfg.save(SETTINGS)


## La música de cada pantalla: la canción en el inicio y el menú, la instrumental en los juegos. Si cambia, la
## que sonaba baja y entra la otra desde el principio.
func music_for(scene_id: String) -> void:
	var track := "menu" if scene_id in MENU_SCENES else "juego"
	if track == _track:
		return
	_track = track
	var stream := load(TRACKS[track]) as AudioStreamMP3
	if stream == null:
		return
	stream.loop = true
	if not _music.playing:
		_music.stream = stream
		if levels.musica > 0 and not Game.args.has("shot"):
			_music.play()
		return
	if _vol:
		_vol.kill()
	_fading = true
	_vol = create_tween()
	_vol.tween_property(_music, "volume_db", -40.0, 0.35)
	_vol.tween_callback(func() -> void:
		_music.stream = stream
		if levels.musica > 0:
			_music.play()
		_fading = false
		_duck(_voice.playing, 0.5))  # recién acá se decide adónde sube: según si en ese momento hay voz


## El sonido de fondo de ese lugar de la Carrera ("" = ninguno): ver Ambiente.
func ambiente(lugar: String) -> void:
	_ambiente.poner(lugar)


func play(sound: String) -> void:
	if not _sounds.has(sound):
		return
	for p in _players:
		if not p.playing:
			p.stream = _sounds[sound]
			p.play()
			return


func say(id: String, queue := false) -> void:
	if queue and _voice.playing:
		_queue.append(id)
		return
	_queue.clear()
	var path := "res://assets/audio/voz/%s.mp3" % id
	if not ResourceLoader.exists(path):
		return
	_voice.stream = load(path)
	_voice.play()
	_duck(true)


## Dice una de las frases, al azar (para que no suene siempre igual).
func say_one(ids: Array, queue := false) -> void:
	say(ids.pick_random(), queue)


## Si está hablando, la frase espera (pero no se juntan más de una).
func say_soon(id: String) -> void:
	if not _voice.playing:
		say(id)
	elif _queue.is_empty():
		_queue.append(id)


func speaking() -> bool:
	return _voice.playing


## Volumen de la voz ahora mismo (0 a 1).
func voice_level() -> float:
	if not _voice.playing:
		return 0.0
	var bus := AudioServer.get_bus_index(VOICE_BUS)
	var db := maxf(AudioServer.get_bus_peak_volume_left_db(bus, 0), AudioServer.get_bus_peak_volume_right_db(bus, 0))
	return clampf(db_to_linear(db), 0.0, 1.0)


func _exit_tree() -> void:
	# Cortar lo que esté sonando para que el motor libere todo al cerrar.
	for p in _players + [_voice, _music]:
		p.stop()
		p.stream = null


func _on_voice_finished() -> void:
	if _queue.is_empty():
		_duck(false)
	else:
		say(_queue.pop_front())


## La música baja mientras habla la voz. Un solo tween mueve el volumen de la música (si no, el fundido entre
## canciones y esta bajada se pisaban y la música quedaba baja, o no bajaba); durante el fundido no se toca: al
## terminar de bajar, él decide.
func _duck(down: bool, secs := 0.25) -> void:
	if _fading:
		return
	if levels.sonidos == 0:
		down = false  # la voz está apagada: no hay por qué bajar la música
	if _vol:
		_vol.kill()
	_vol = create_tween()
	_vol.tween_property(_music, "volume_db", MUSIC_DUCK_DB if down else MUSIC_DB, secs)


func _list(dir: String, ext: String) -> PackedStringArray:
	var out := PackedStringArray()
	for f in ResourceLoader.list_directory(dir):
		if f.get_extension() == ext:
			out.append(dir.path_join(f))
	return out
