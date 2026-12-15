@tool
extends EditorPlugin
## Lo propio del APK de Android de Tiny que no se puede poner desde las opciones de exportación: el plugin de Android
## propio para las tablas de Google Play Games (TinyPlayGames) y lo que necesita en el manifiesto (ver Ajustes).

var _ajustes: Ajustes


func _enter_tree() -> void:
	_ajustes = Ajustes.new()
	add_export_plugin(_ajustes)


func _exit_tree() -> void:
	remove_export_plugin(_ajustes)
	_ajustes = null


class Ajustes extends EditorExportPlugin:
	## La opción del preset con el id del juego en Play Games Services (Play Console). "0" = todavía no hay.
	const OPCION_ID := "tiny_android/play_games_id"
	## La biblioteca de Google para Play Games (la baja Gradle).
	const PLAY_GAMES := "com.google.android.gms:play-services-games-v2:21.0.0"

	func _get_name() -> String:
		return "TinyAndroid"

	func _supports_platform(platform: EditorExportPlatform) -> bool:
		return platform is EditorExportPlatformAndroid

	func _get_export_options(platform: EditorExportPlatform) -> Array[Dictionary]:
		if not _supports_platform(platform):
			return []
		return [{
			"option": {"name": OPCION_ID, "type": TYPE_STRING, "hint": PROPERTY_HINT_NONE,
				"hint_string": "El id del juego en Play Games Services (Play Console)."},
			"default_value": "0",
		}]

	## El id del juego va en un recurso de texto de Android (así lo pide Play Games: la marca APP_ID del manifiesto
	## lo nombra). Se escribe en la plantilla de Gradle antes de compilar.
	func _export_begin(_features: PackedStringArray, _is_debug: bool, _path: String, _flags: int) -> void:
		if not DirAccess.dir_exists_absolute("res://android/build/res/values"):
			return  # (otra plataforma, o sin la plantilla de Gradle instalada)
		var id := String(get_option(OPCION_ID)).strip_edges()
		if id == "":
			id = "0"
		var file := FileAccess.open("res://android/build/res/values/strings.xml", FileAccess.WRITE)
		file.store_string('<?xml version="1.0" encoding="utf-8"?><resources><string translatable="false" '
			+ 'name="game_services_project_id">%s</string></resources>' % id)
		file.close()

	## El plugin propio (se compila con tools/tiny_android/build.py). La ruta es relativa a res://addons/.
	func _get_android_libraries(platform: EditorExportPlatform, _debug: bool) -> PackedStringArray:
		if not _supports_platform(platform):
			return PackedStringArray()
		return PackedStringArray(["tiny_android/bin/tiny_android.jar"])

	func _get_android_dependencies(platform: EditorExportPlatform, _debug: bool) -> PackedStringArray:
		if not _supports_platform(platform):
			return PackedStringArray()
		return PackedStringArray([PLAY_GAMES])

	## Tres cosas en el manifiesto:
	## 1. Sacar el componente de Play Games que arranca solo. La biblioteca de Google (play-services-games-v2) suma
	##    PlayGamesInitProvider, que al abrir la app llama a lo mismo que PlayGamesSdk.initialize() (se ve desarmando
	##    la biblioteca: los dos llaman a zzbw.zza): Play Games se iniciaría solo, y con eso intentaría entrar con la
	##    cuenta del celular, para cualquiera y antes de la pantalla de edad. En un juego de chicos y grandes eso no
	##    puede pasar: el SDK se inicia recién cuando el juego lo pide (Ranking._conectar -> TinyPlayGames.iniciar,
	##    después de pasar la pantalla de edad como grande).
	## 2. La marca con el id del juego que lee Play Games.
	## 3. Registrar el plugin propio (un .jar no trae manifiesto: Godot busca sus plugins por estas marcas).
	func _get_android_manifest_application_element_contents(platform: EditorExportPlatform, _debug: bool) -> String:
		if not _supports_platform(platform):
			return ""
		return ('<provider android:name="com.google.android.gms.games.provider.PlayGamesInitProvider" '
			+ 'android:authorities="${applicationId}.playgamesinitprovider" tools:node="remove" />'
			+ '<meta-data android:name="com.google.android.gms.games.APP_ID" '
			+ 'android:value="@string/game_services_project_id" />'
			+ '<meta-data android:name="org.godotengine.plugin.v2.TinyPlayGames" '
			+ 'android:value="ar.com.sebigus.tiny.TinyPlayGames" />')
