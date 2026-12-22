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
	## La biblioteca de anuncios de Google (AdMob; la baja Gradle). OK de Ezequiel del 21/12/2026: "Ok para el SDK".
	## Es la que figura en la lista de redes autocertificadas para Familias ("play-services-ads" 19.0.0 o más).
	const ANUNCIOS := "com.google.android.gms:play-services-ads:25.6.0"
	## La opción del preset con el id de la app en AdMob (lo da la cuenta de AdMob, que crea Ezequiel). Mientras no
	## haya cuenta va el id de muestra de Google, el de los anuncios de prueba: sin esa marca en el manifiesto la app
	## no arranca ("Missing application ID").
	const OPCION_ADMOB := "tiny_android/admob_app_id"
	const ADMOB_DE_MUESTRA := "ca-app-pub-3940256099942544~3347511713"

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
		}, {
			"option": {"name": OPCION_ADMOB, "type": TYPE_STRING, "hint": PROPERTY_HINT_NONE,
				"hint_string": "El id de la app en AdMob (ca-app-pub-...~...). Vacío: el de muestra de Google."},
			"default_value": "",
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
		_icono_de_avisos()

	## El ícono chico de los avisos (TinyAvisos): Android lo pide blanco sobre transparente (toma solo la forma). Un
	## corazón, dibujado acá mismo para no sumar una imagen al proyecto.
	func _icono_de_avisos() -> void:
		var carpeta := "res://android/build/res/drawable-xxhdpi"
		DirAccess.make_dir_recursive_absolute(carpeta)
		var lado := 72
		var img := Image.create(lado, lado, false, Image.FORMAT_RGBA8)
		for y in lado:
			for x in lado:
				var a := 0.0
				for k in 4:  # (cuatro muestras por punto: el borde sale suave)
					var px := (x + 0.25 + 0.5 * (k % 2)) / lado * 2.6 - 1.3
					var py := 1.35 - (y + 0.25 + 0.5 * (k / 2)) / lado * 2.5
					var q := px * px + py * py - 1.0
					if q * q * q - px * px * py * py * py <= 0.0:
						a += 0.25
				img.set_pixel(x, y, Color(1, 1, 1, a))
		img.save_png(carpeta + "/ic_stat_tiny.png")

	## El plugin propio (se compila con tools/tiny_android/build.py). La ruta es relativa a res://addons/.
	func _get_android_libraries(platform: EditorExportPlatform, _debug: bool) -> PackedStringArray:
		if not _supports_platform(platform):
			return PackedStringArray()
		return PackedStringArray(["tiny_android/bin/tiny_android.jar"])

	func _get_android_dependencies(platform: EditorExportPlatform, _debug: bool) -> PackedStringArray:
		if not _supports_platform(platform):
			return PackedStringArray()
		return PackedStringArray([PLAY_GAMES, ANUNCIOS])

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
			+ 'android:value="ar.com.sebigus.tiny.TinyPlayGames" />'
			# 4. El id de la app en AdMob, que la biblioteca de anuncios lee al arrancar.
			+ '<meta-data android:name="com.google.android.gms.ads.APPLICATION_ID" android:value="%s" />' % _admob()
			# 5. Que la biblioteca de anuncios no mande nada al abrir la app: recién cuando el juego la inicia
			#    (TinyAnuncios.iniciar, con el trato de chicos ya puesto).
			+ '<meta-data android:name="com.google.android.gms.ads.DELAY_APP_MEASUREMENT_INIT" android:value="true" />'
			# 6. Registrar el plugin de los anuncios.
			+ '<meta-data android:name="org.godotengine.plugin.v2.TinyAnuncios" '
			+ 'android:value="ar.com.sebigus.tiny.TinyAnuncios" />'
			# 7. El plugin del aviso de cada día (un aviso local: ver TinyAvisos) y el receptor de su alarma, que
			#    también vuelve a ponerla cuando el celular se reinicia. No se exporta: solo le habla el sistema.
			+ '<meta-data android:name="org.godotengine.plugin.v2.TinyAvisos" '
			+ 'android:value="ar.com.sebigus.tiny.TinyAvisos" />'
			+ '<receiver android:name="ar.com.sebigus.tiny.TinyAvisosReceiver" android:exported="false">'
			+ '<intent-filter><action android:name="android.intent.action.BOOT_COMPLETED" /></intent-filter>'
			+ '</receiver>')

	func _admob() -> String:
		var id := String(get_option(OPCION_ADMOB)).strip_edges()
		return id if id != "" else ADMOB_DE_MUESTRA

	## En la raíz del manifiesto: sacar el permiso del identificador de publicidad, que la biblioteca de anuncios
	## suma por su cuenta. En este juego todos los jugadores se tratan como chicos, y a un chico (o a quien no dijo
	## su edad) no se le puede transmitir ese identificador (política de Familias de Google Play).
	func _get_android_manifest_element_contents(platform: EditorExportPlatform, _debug: bool) -> String:
		if not _supports_platform(platform):
			return ""
		return ('<uses-permission android:name="com.google.android.gms.permission.AD_ID" tools:node="remove" />'
			+ '<uses-permission android:name="android.permission.ACCESS_ADSERVICES_AD_ID" tools:node="remove" />'
			+ '<uses-permission android:name="android.permission.ACCESS_ADSERVICES_ATTRIBUTION" tools:node="remove" />'
			+ '<uses-permission android:name="android.permission.ACCESS_ADSERVICES_TOPICS" tools:node="remove" />'
			# El aviso de cada día: el permiso para mostrar avisos (Android 13 en adelante lo pregunta: el juego lo
			# pide recién cuando una persona grande prende los avisos) y el de enterarse de que el celular se reinició.
			+ '<uses-permission android:name="android.permission.POST_NOTIFICATIONS" />'
			+ '<uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED" />')
