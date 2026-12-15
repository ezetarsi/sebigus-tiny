class_name CarreraPiezas
extends RefCounted
## Las piezas provisorias de los lugares de la Carrera (la nieve, el reino de dulces, el bosque de hadas, el fondo del
## mar, el show de noche): obstáculos, decorado y el borde del camino, armados con formas simples (Formas) y el color
## en los vértices. Están para poder jugar y ver la luz de cada lugar; los modelos de verdad (Meshy) las reemplazan
## con el mismo nombre cuando haya créditos (Ezequiel: "usá modelos lindos"). Lo que lleva luz propia (faroles, neón)
## va con la transparencia del color en 0,5: ver lugar_cosa.gdshader.

const SE_MECEN := ["alga"]  ## las que se hamacan con la corriente

const ROSA := Color("f26fb5")
const ROSA_CLARO := Color("ffb7d9")
const TURQ := Color("57d0c6")
const AMARILLO := Color("ffd35c")
const LILA := Color("c5a8f3")
const VIOLETA := Color("8a5fd6")
const BLANCO := Color("fffaf5")
const MADERA := Color("c99668")
const MADERA_OSCURA := Color("9c6e48")
const NIEVE := Color("f7fbff")
const VERDE := Color("58b98a")
const VERDE_OSCURO := Color("3f9a78")
const ROJO := Color("f0577a")
const CHOCOLATE := Color("8a5a3c")
const BIZCOCHO := Color("f1c98b")
const GRIS := Color("b9bfc6")
const NOCHE := Color("2a1d5e")
const LUCES := [Color("fff0a0"), Color("ffb0e0"), Color("a0f0ff"), Color("d0b8ff")]  ## las luces del bosque: dorada, rosa, celeste, violeta
const TRONCO_M := Color("7d5fb0")   ## la madera del bosque de hadas, violácea
const NEON := [Color("fff3c9"), Color("ff6fb5"), Color("57e0e0"), Color("b99aff")]  ## las luces del show: blanca, rosa, celeste, violeta
const ROJO_N := Color("f0465f")     ## los colores de la Navidad
const VERDE_N := Color("2f9e6e")
const ORO := Color("ffd35c")
const CELESTE_N := Color("59b8ff")


## Un color que da luz propia.
static func luz(c: Color) -> Color:
	return Color(c.r, c.g, c.b, 0.5)


## Las piezas de un lugar: nombre -> Formas.
static func de(id: String) -> Dictionary:
	match id:
		"parque":
			return {"regalo_0": _regalo_parque(ROSA, BLANCO), "regalo_1": _regalo_parque(TURQ, AMARILLO),
				"regalo_2": _regalo_parque(LILA, ROSA), "torre": _torre_cubos(), "valla": _valla_parque(),
				"rodante": _pelota_parque(), "pasa": pasacalle(CarreraMundo.COLORES, BLANCO),
				"arbol_0": _arbol_parque(Color("f9a9d1")), "arbol_1": _arbol_parque(TURQ), "arbol_2": _arbol_parque(LILA),
				"pino": _pino_parque(), "arbusto": _arbusto_parque(), "globos": _globos(),
				"casita_0": _casita(BLANCO, ROSA), "casita_1": _casita(Color("ffe9f3"), TURQ),
				"casita_2": _casita(Color("eef7ff"), VIOLETA),
				"banco": _banco(), "farol": _farol_parque(), "fuente": _fuente_parque(), "flores": _cantero(),
				"molinete": _molinete(), "calesita": _calesita(), "glorieta": _glorieta(),
				"globo_0": _globo_aire(ROSA, BLANCO), "globo_1": _globo_aire(TURQ, AMARILLO), "mariposas": _mariposas()}
		"nieve":
			return {"muneco": _muneco(), "regalo": _regalo_nevado(), "trineo": _trineo(), "bastones": _bastones(),
				"valla": _valla_navidad(), "arbol": _arbol_navidad(), "baston": _baston_gigante(), "reno": _reno(),
				"santa": _santa(), "regalos": _regalos(), "pino": _pino_nevado(), "farol": _farol_navidad(),
				"casita": _casita_navidad(), "iglu": _iglu(), "isla": _tempano(), "trineo_volador": _trineo_volador(),
				"rodante": _bola_navidad(), "pasa": _pasa_nieve()}
		"dulces":
			return {"cupcake": _cupcake(), "donas": _donas(), "gomita": _gomita(), "barra": _barra(),
				"macarons": _macarons(), "osito": _osito(ROJO),
				"chupetin": _con_brillos(_chupetin(), [Vector3(0.3, 2.35, 0.12), Vector3(-0.35, 1.9, 0.12), Vector3(0.1, 1.75, -0.12)]),
				"paleta": _con_brillos(_paleta(), [Vector3(-0.3, 2.3, 0.2), Vector3(0.35, 2.05, 0.2)], 0.3, 1),
				"algodon": _algodon(), "caramelo": _caramelo(LILA), "caramelo_b": _caramelo(TURQ),
				"helado": _con_brillos(_helado(), [Vector3(0.3, 1.7, 0.4), Vector3(-0.25, 2.3, 0.35), Vector3(0.1, 2.8, 0.3)], 0.34, 2),
				"casita": _casita(BIZCOCHO, ROSA, false, true), "malvavisco": _malvavisco(),
				"baston": _baston_dulce(), "osito_b": _osito(Color("7fd7a0")), "osito_c": _osito(AMARILLO),
				"torta": _torta(), "galleta": _galleta(), "cerezas": _cerezas(), "frutilla": _frutilla(),
				"dona": _con_brillos(_dona(ROSA), [Vector3(0.4, 1.4, 0.36), Vector3(-0.45, 0.7, 0.36)], 0.3, 0),
				"dona_b": _dona(CHOCOLATE), "dona_flota": _dona_flota(), "arco": _arco_regaliz(),
				"fuente": _fuente(), "gomitas": _gomitas(), "rodante": _bola_chicle(), "pasa": _pasa_dulces()}
		"bosque":
			return {"hongo_alto": _hongo_magico(0.82, Color("5a8cf0"), 2), "tocon": _tocon_magico(), "piedra": _piedra_runas(),
				"cristal_alto": _cristales(3, 1.45), "tronco": _tronco_magico(),
				"hongo_rosa": _hongo_magico(1.0, Color("ff6fc0"), 1), "hongo_azul": _hongo_magico(1.0, Color("4f9cf5"), 2),
				"hongo_violeta": _hongo_magico(1.0, Color("9a6cf0"), 3), "hongo_menta": _hongo_magico(1.0, Color("4fd8b0"), 0),
				"arbol_rosa": _arbol_magico(Color("ff9fd6"), Color("ffc8ec"), 1),
				"arbol_azul": _arbol_magico(Color("6fc0f5"), Color("a0a8ff"), 2),
				"arbol_violeta": _arbol_magico(Color("b48cf5"), Color("e6b0ff"), 3),
				"cristales_a": _cristales(2, 1.0), "cristales_b": _cristales(1, 1.0), "cristales_c": _cristales(3, 1.0),
				"flor_a": _flor_magica(Color("ffb0e0"), 1), "flor_b": _flor_magica(Color("a0f0ff"), 2),
				"aro": _aro_hadas(), "farol": _farol_hada(), "casita": _casa_hongo(), "rodante": _bola_magica(),
				"pasa": _pasa_bosque()}
		"mar":
			return {"cofre": _cofre(), "coral_alto": _coral(1.25, ROSA), "ancla": _ancla(), "anfora": _anfora(),
				"almeja": _almeja(), "alga": _alga(), "coral": _coral(0.8, Color("ff9a6b")), "coral_b": _coral(0.8, LILA),
				"roca": _roca(), "estrella": _estrella_mar(), "barco": _barco_hundido(),
				"anemona": _anemona(ROSA, Color("fff0a0")), "anemona_b": _anemona(Color("8a7cf0"), Color("a0f0ff")),
				"cerebro": _coral_cerebro(Color("ff9ab8")), "tubos": _coral_tubos(Color("ffc24f")),
				"tubos_b": _coral_tubos(Color("b48cf5")), "abanico": _abanico(Color("ff7fb0")),
				"abanico_b": _abanico(Color("c08cf5")), "caracola": _caracola(), "perla": _perla(),
				"columna": _columna(false), "columna_rota": _columna(true), "burbujero": _burbujero(),
				"pulpo": _pulpo(Color("c89af5")), "cofre_abierto": _cofre_abierto(), "rayo": _rayo(),
				"cardumen": _cardumen(AMARILLO, Color("ff9a6b")), "cardumen_b": _cardumen(Color("7fd8ff"), ROSA),
				"pez_a": _pez_grande(Color("ff8a3c"), BLANCO, Color("ff8a3c")),
				"pez_b": _pez_grande(Color("4f8cf5"), Color("2a3f9a"), AMARILLO),
				"mantarraya": _mantarraya(), "tortuga": _tortuga(), "ballena": _ballena(),
				"medusa": _medusa(Color("ff9ad6")), "medusa_b": _medusa(Color("a0c8ff")), "rodante": _pez_globo(),
				"pasa": _pasa_mar()}
		"pop":
			return {"parlante_alto": _con_halo(_parlantes(2), Vector3(0, 0.9, 0.5), 1.6, 1),
				"cubo": _con_halo(_cubo_luz(), Vector3(0, 0.53, 0), 2.2, 3), "foco_alto": _foco(1.7, 0),
				"microfono": _microfono(), "cordon": _cordon(),
				"foco": _foco(2.3, 1), "foco_b": _foco(2.3, 2), "foco_c": _foco(2.0, 3),
				"parlante": _con_halo(_parlantes(1), Vector3(0, 0.4, 0.5), 1.2, 2), "torre": _torre_luces(),
				"pantalla": _pantalla(), "publico": _publico(), "escenario": _escenario(),
				"neon_corazon": _neon("corazon", 1), "neon_estrella": _neon("estrella", 0), "neon_nota": _neon("nota", 2),
				"neon_rayo": _neon("rayo", 3), "bola": _bola_espejos(), "chispero": _chispero(), "globos": _globos(),
				"arco": _arco_luces(), "rodante": _bola_rodante(), "pasa": _pasa_pop()}
	return {}


## El borde del camino de un lugar: lo que va con cada tramo del piso (de z = 0 a z = -TRAMO), de los dos lados.
static func borde(id: String, fx: Formas = null) -> Formas:
	var f := Formas.new()
	if fx == null:
		fx = Formas.new()
	var ancho := CarreraMundo.ANCHO
	for k in int(CarreraMundo.TRAMO):
		var zc := -float(k) - 0.5
		for lado: float in [-1.0, 1.0]:
			var x := lado * (ancho + 0.09)
			var poste := k % 2 == 0
			var par := (k / 2) % 2 == 0
			match id:
				"parque":  # el cordón a rayas turquesa y blanco y, metro por medio, una florcita en el pasto
					f.cilindro(0.15, 0.15, 1.0, Vector3(lado * (ancho + 0.13), 0.02, zc), TURQ if k % 2 == 0 else BLANCO, Vector3(90, 0, 0), 10)
					if k % 2 == 1:
						var tono: Color = [ROSA, AMARILLO, BLANCO, LILA][((k >> 1) + (0 if lado > 0.0 else 2)) % 4]
						var donde := Vector3(x + lado * 0.44, 0.07, zc)
						for p in 5:
							var b := TAU * p / 5.0
							f.esfera(0.05, donde + Vector3(cos(b) * 0.06, 0.0, sin(b) * 0.06), tono, Vector3(1.0, 0.5, 1.0), 5)
						f.esfera(0.04, donde + Vector3(0, 0.02, 0), AMARILLO if tono != AMARILLO else BLANCO, Vector3.ONE, 5)
				"playa":  # tirante de madera, postes blancos con bolita y la soga que cuelga
					f.caja(Vector3(0.2, 0.2, 1.0), 0.0, Vector3(x, 0.0, zc), Color("a9774e"))
					if poste:
						f.cilindro(0.055, 0.07, 0.46, Vector3(x, 0.31, zc + 0.5), BLANCO, Vector3.ZERO, 8)
						f.esfera(0.085, Vector3(x, 0.57, zc + 0.5), TURQ if par else ROSA, Vector3.ONE, 8)
					_soga(f, x, zc, poste, Color("fff1d6"))
				"nieve":  # un cordón de nieve y postes a rayas con su gorrito de nieve
					f.esfera(0.5, Vector3(x + lado * 0.1, 0.0, zc), NIEVE, Vector3(0.42, 0.34, 1.05), 8)
					if poste:
						for j in 4:
							f.cilindro(0.06, 0.06, 0.13, Vector3(x, 0.14 + 0.13 * j, zc + 0.5), ROJO_N if j % 2 == 0 else BLANCO, Vector3.ZERO, 8)
						f.esfera(0.1, Vector3(x, 0.66, zc + 0.5), NIEVE, Vector3(1.0, 0.7, 1.0), 8)
					for j in 2:  # las lucecitas cuelgan de poste a poste (los postes van cada 2 m)
						var z := zc - 0.25 + 0.5 * j
						var u := fposmod(z - 0.0, 2.0) / 2.0
						_lucecita(f, fx, Vector3(x, 0.56 - 0.2 * sin(u * PI), z), k * 2 + j, 0.05)
				"dulces":  # un cordón de crema y bastones de caramelo con una gomita arriba
					f.esfera(0.5, Vector3(x, 0.0, zc), Color("fff3e3"), Vector3(0.3, 0.26, 1.05), 8)
					if poste:
						for j in 4:
							f.cilindro(0.055, 0.055, 0.12, Vector3(x, 0.12 + 0.12 * j, zc + 0.5), ROSA if j % 2 == 0 else BLANCO, Vector3.ZERO, 8)
						f.esfera(0.1, Vector3(x, 0.63, zc + 0.5), [TURQ, AMARILLO, LILA][(k / 2) % 3], Vector3(1.0, 0.85, 1.0), 8)
					else:
						var gomita: Color = [ROJO, Color("8fe0a0"), AMARILLO, LILA][(k / 2) % 4]
						f.esfera(0.11, Vector3(x, 0.2, zc + 0.5), gomita, Vector3(1.0, 0.8, 1.0), 7)
						f.esfera(0.06, Vector3(x, 0.3, zc + 0.5), gomita.lightened(0.2), Vector3.ONE, 6)
					f.esfera(0.07, Vector3(x, 0.17, zc), [ROSA, TURQ][k % 2], Vector3(1.0, 0.7, 1.0), 6)
					if k % 3 == 0:
						fx.chispa(Vector3(x, 0.5, zc), 0.26, k * 0.31 + lado * 0.2, 0, k % 4)
				"bosque":  # piedritas y, cada tanto, un honguito que brilla
					f.esfera(0.13, Vector3(x, 0.03, zc - 0.2), Color("b9b0e6"), Vector3(1.0, 0.6, 1.2), 6)
					f.esfera(0.09, Vector3(x + lado * 0.12, 0.02, zc + 0.25), Color("a79ad8"), Vector3(1.0, 0.6, 1.0), 6)
					var cual := 1 + (k + (0 if lado > 0.0 else 1)) % 3
					if poste:
						f.cilindro(0.04, 0.05, 0.26, Vector3(x, 0.13, zc + 0.5), Color("f3e8ff"), Vector3.ZERO, 6)
						f.esfera(0.14, Vector3(x, 0.3, zc + 0.5), luz(LUCES[cual]), Vector3(1.0, 0.62, 1.0), 8)
						fx.chispa(Vector3(x, 0.32, zc + 0.5), 0.62, k * 0.17 + lado * 0.3, 2, cual)
						fx.chispa(Vector3(x, 0.4, zc + 0.5), 0.09, k * 0.23 + lado * 0.1, 1, cual)
					else:
						f.cilindro(0.02, 0.03, 0.12, Vector3(x + lado * 0.1, 0.06, zc + 0.5), Color("f3e8ff"), Vector3.ZERO, 5)
						f.esfera(0.07, Vector3(x + lado * 0.1, 0.14, zc + 0.5), luz(LUCES[(cual + 1) % 4]), Vector3(1.0, 0.62, 1.0), 6)
				"mar":  # caracoles y piedritas
					f.esfera(0.1, Vector3(x, 0.03, zc - 0.2), Color("ffd6e6"), Vector3(1.0, 0.7, 1.3), 6)
					f.esfera(0.08, Vector3(x + lado * 0.1, 0.02, zc + 0.2), Color("fff3d6"), Vector3(1.2, 0.6, 1.0), 6)
					if poste:
						f.cilindro(0.0, 0.1, 0.2, Vector3(x, 0.1, zc + 0.5), Color("ffb8a0") if par else LILA, Vector3(0, 0, lado * 18.0), 7)
						fx.chispa(Vector3(x, 0.15, zc + 0.5), 0.07, k * 0.19 + lado * 0.3, 1, 0)
						fx.chispa(Vector3(x + lado * 0.1, 0.1, zc + 0.3), 0.1, k * 0.31 + lado * 0.1, 1, 0)
					elif k % 4 == 1:
						f.esfera(0.07, Vector3(x, 0.09, zc + 0.5), luz(BLANCO), Vector3.ONE, 7)
						fx.chispa(Vector3(x, 0.09, zc + 0.5), 0.4, k * 0.13, 2, 2)
					else:
						f.silueta(Formas.estrella(0.13, 0.45), 0.04, Vector3(x + lado * 0.12, 0.03, zc + 0.5), Color("ff9a6b"), Vector3(-90, 0, k * 40.0))
				"pop":  # un tubo de neón a lo largo y lucecitas
					f.cilindro(0.045, 0.045, 1.0, Vector3(x, 0.08, zc), luz(ROSA if par else TURQ), Vector3(90, 0, 0), 6)
					if poste:
						f.cilindro(0.05, 0.07, 0.3, Vector3(x, 0.15, zc + 0.5), NOCHE.lightened(0.2), Vector3.ZERO, 6)
						f.esfera(0.09, Vector3(x, 0.36, zc + 0.5), luz(BLANCO), Vector3.ONE, 8)
						fx.chispa(Vector3(x, 0.36, zc + 0.5), 0.55, k * 0.19 + lado * 0.2, 2, 1 if par else 2)
					elif k % 4 == 1:
						fx.chispa(Vector3(x, 0.3, zc + 0.5), 0.3, k * 0.27 + lado * 0.1, 0, 0)
					if k == 3:
						f.cilindro(0.06, 0.08, 0.12, Vector3(x + lado * 0.16, 0.06, zc), NOCHE.lightened(0.3), Vector3.ZERO, 6)
						for j in 5:
							fx.chispa(Vector3(x + lado * 0.16, 0.14, zc), 0.07, j * 0.2 + lado * 0.3, 1, j % 2)
	return f


static func _soga(f: Formas, x: float, zc: float, baja: bool, color: Color) -> void:
	var y0 := 0.47 if baja else 0.36
	var y1 := 0.36 if baja else 0.47
	var inclina := rad_to_deg(atan2(y1 - y0, 1.0))
	f.cilindro(0.018, 0.018, 1.01, Vector3(x, (y0 + y1) / 2.0, zc), color, Vector3(90.0 + (inclina if baja else -inclina), 0, 0), 5)


# -------------------------------------------------------------------------------------------- lo que sirve a varios

## Casita con techo en punta (el frente, con la puerta, mira hacia +z); `nevada`: con nieve en el techo;
## `glaseada`: con crema en el borde del techo y gomitas (la de jengibre).
static func _casita(pared: Color, techo: Color, nevada := false, glaseada := false) -> Formas:
	var f := Formas.new()
	f.caja(Vector3(2.1, 1.7, 1.9), 0.14, Vector3(0, 0.85, 0), pared)
	f.cilindro(0.0, 1.85, 1.2, Vector3(0, 2.25, 0), techo, Vector3(0, 45, 0), 4)
	f.caja(Vector3(0.52, 0.95, 0.1), 0.04, Vector3(0, 0.48, 0.95), techo.darkened(0.25))
	f.caja(Vector3(0.46, 0.46, 0.08), 0.04, Vector3(0.66, 1.05, 0.95), luz(Color("ffe9a8")))
	f.caja(Vector3(0.46, 0.46, 0.08), 0.04, Vector3(-0.66, 1.05, 0.95), luz(Color("ffe9a8")))
	if nevada:
		f.cilindro(0.0, 1.3, 0.75, Vector3(0, 2.55, 0), NIEVE, Vector3(0, 45, 0), 4)
		f.caja(Vector3(0.26, 0.6, 0.26), 0.04, Vector3(0.6, 2.3, -0.2), pared.darkened(0.2))
	if glaseada:
		f.rosca(1.2, 0.12, Vector3(0, 1.72, 0), BLANCO)
		for k in 6:
			var a := TAU * k / 6.0
			f.esfera(0.12, Vector3(cos(a) * 1.2, 1.86, sin(a) * 1.2), [ROSA, TURQ, AMARILLO][k % 3], Vector3.ONE, 7)
	return f


## Tronco acostado atravesando el carril (bajo: se salta); `encima`: de qué color lo que tiene arriba (nieve, musgo).
static func _tronco(encima: Color) -> Formas:
	var f := Formas.new()
	f.cilindro(0.21, 0.23, 1.1, Vector3(0, 0.23, 0), MADERA, Vector3(0, 0, 90), 10)
	f.cilindro(0.17, 0.17, 0.02, Vector3(0.56, 0.23, 0), Color("ecd2a8"), Vector3(0, 0, 90), 10)
	f.cilindro(0.17, 0.17, 0.02, Vector3(-0.56, 0.23, 0), Color("ecd2a8"), Vector3(0, 0, 90), 10)
	f.esfera(0.5, Vector3(0, 0.4, 0), encima, Vector3(1.0, 0.16, 0.38), 8)
	f.cilindro(0.05, 0.06, 0.2, Vector3(0.25, 0.47, 0.05), MADERA_OSCURA, Vector3(0, 0, -25), 6)
	return f


## Farol de pie con la luz prendida.
static func _farol(palo: Color, color_luz: Color) -> Formas:
	var f := Formas.new()
	f.cilindro(0.04, 0.06, 1.7, Vector3(0, 0.85, 0), palo, Vector3.ZERO, 7)
	f.caja(Vector3(0.26, 0.3, 0.26), 0.05, Vector3(0, 1.85, 0), luz(color_luz))
	f.cilindro(0.0, 0.24, 0.16, Vector3(0, 2.08, 0), palo, Vector3(0, 45, 0), 4)
	return f


# --------------------------------------------------------------------------------------------------------- el parque
# (Las piezas de siempre del parque, que estaban en CarreraMundo, más detalladas, y las nuevas. Hasta que haya
# créditos para sus modelos de Meshy.)

## Regalo grande con cinta, moño y lunares (alto: se esquiva).
static func _regalo_parque(color: Color, cinta: Color) -> Formas:
	var f := Formas.new()
	f.caja(Vector3(1.0, 1.02, 1.0), 0.12, Vector3(0, 0.51, 0), color)
	f.caja(Vector3(1.07, 0.22, 1.07), 0.08, Vector3(0, 1.0, 0), color.lightened(0.18))
	f.caja(Vector3(0.2, 1.14, 1.09), 0.05, Vector3(0, 0.56, 0), cinta)
	f.caja(Vector3(1.09, 1.14, 0.2), 0.05, Vector3(0, 0.56, 0), cinta)
	f.esfera(0.24, Vector3(-0.23, 1.26, 0), cinta, Vector3(1.0, 0.72, 0.6))
	f.esfera(0.24, Vector3(0.23, 1.26, 0), cinta, Vector3(1.0, 0.72, 0.6))
	f.esfera(0.12, Vector3(0, 1.2, 0), cinta)
	for k in 4:  # lunares, adelante y atrás
		var en := Vector3(-0.3 + 0.6 * (k % 2), 0.28 + 0.4 * (k >> 1), 0.5)
		f.esfera(0.075, en, color.lightened(0.4), Vector3(1.0, 1.0, 0.3), 6)
		f.esfera(0.075, Vector3(en.x, en.y, -en.z), color.lightened(0.4), Vector3(1.0, 1.0, 0.3), 6)
	return f


## Torre de dos cubos de juguete con una estrella y un corazón (alta: se esquiva).
static func _torre_cubos() -> Formas:
	var f := Formas.new()
	f.caja(Vector3(1.0, 0.86, 1.0), 0.11, Vector3(0, 0.43, 0), AMARILLO)
	f.silueta(Formas.estrella(0.25), 0.05, Vector3(0, 0.43, 0.5), ROSA)
	f.caja(Vector3(0.8, 0.74, 0.8), 0.1, Vector3(0, 1.23, 0), TURQ, Vector3(0, 20, 0))
	f.silueta(Formas.corazon(0.2), 0.05, Vector3(0.14, 1.23, 0.38), BLANCO, Vector3(0, 20, 0))
	f.esfera(0.24, Vector3(0, 1.8, 0), ROSA)
	return f


## Valla baja a rayas (se salta).
static func _valla_parque() -> Formas:
	var f := Formas.new()
	for lado: float in [-1.0, 1.0]:
		f.cilindro(0.075, 0.09, 0.5, Vector3(lado * 0.45, 0.25, 0), BLANCO)
		f.esfera(0.12, Vector3(lado * 0.45, 0.56, 0), TURQ)
	for k in 6:
		f.cilindro(0.08, 0.08, 0.15, Vector3(-0.375 + 0.15 * k, 0.4, 0), ROSA if k % 2 == 0 else BLANCO, Vector3(0, 0, 90), 10)
	return f


## La pelota de juguete que viene rodando: en gajos de colores, para que se vea girar.
static func _pelota_parque() -> Formas:
	var f := Formas.new()
	var bola := SphereMesh.new()
	bola.radius = 0.5
	bola.height = 1.0
	bola.radial_segments = 16
	bola.rings = 8
	var gajos := [ROSA, BLANCO, TURQ, BLANCO, AMARILLO, BLANCO, LILA, BLANCO]
	f.pintada(bola, Transform3D(Basis(Vector3.FORWARD, PI / 2.0), Vector3(0, 0.5, 0)), func(c: Vector3) -> Color:
		return gajos[int(floor((atan2(c.x, c.z) + PI) / TAU * 8.0)) % 8])
	return f


## Árbol de copa redonda, con florcitas blancas.
static func _arbol_parque(copa: Color) -> Formas:
	var f := Formas.new()
	f.cilindro(0.11, 0.16, 1.3, Vector3(0, 0.65, 0), Color("dcae90"))
	f.esfera(0.82, Vector3(0, 1.95, 0), copa)
	f.esfera(0.56, Vector3(0.55, 1.6, 0.12), copa.lightened(0.08))
	f.esfera(0.52, Vector3(-0.5, 1.68, -0.12), copa.darkened(0.05))
	f.esfera(0.46, Vector3(0.08, 2.6, 0), copa.lightened(0.12))
	for k in 9:
		var a := k * 2.4
		var arriba := 0.15 + 0.55 * fposmod(k * 0.37, 1.0)
		var r := 0.84 * sqrt(1.0 - arriba * arriba * 0.8)
		f.esfera(0.07, Vector3(cos(a) * r, 1.95 + arriba * 0.8, sin(a) * r), BLANCO, Vector3.ONE, 5)
	return f


static func _pino_parque() -> Formas:
	var f := Formas.new()
	var verde := Color("7fd6a2")
	f.cilindro(0.1, 0.13, 0.6, Vector3(0, 0.3, 0), Color("dcae90"))
	f.cilindro(0.0, 0.8, 1.05, Vector3(0, 1.0, 0), verde)
	f.cilindro(0.0, 0.63, 0.95, Vector3(0, 1.62, 0), verde.lightened(0.1))
	f.cilindro(0.0, 0.45, 0.85, Vector3(0, 2.2, 0), verde.lightened(0.2))
	return f


static func _arbusto_parque() -> Formas:
	var f := Formas.new()
	var verde := Color("7fd6a2")
	f.esfera(0.5, Vector3(0, 0.3, 0), verde, Vector3(1.2, 0.75, 1.0), 12)
	f.esfera(0.4, Vector3(0.48, 0.24, 0.1), verde.lightened(0.1), Vector3(1.0, 0.75, 1.0), 10)
	f.esfera(0.34, Vector3(-0.45, 0.2, -0.05), verde.darkened(0.04), Vector3(1.0, 0.75, 1.0), 10)
	for k in 7:
		var a := TAU * k / 7.0
		f.esfera(0.09, Vector3(cos(a) * 0.4, 0.5 + 0.1 * sin(a * 2.0), sin(a) * 0.32), [ROSA, AMARILLO, BLANCO][k % 3], Vector3.ONE, 6)
	return f


## Banco de plaza de listones rosas y blancos, con el respaldo hacia -z.
static func _banco() -> Formas:
	var f := Formas.new()
	for k in 3:
		f.caja(Vector3(1.3, 0.06, 0.13), 0.02, Vector3(0, 0.46, -0.15 + 0.15 * k), [ROSA_CLARO, BLANCO, ROSA_CLARO][k])
	for k in 2:
		f.caja(Vector3(1.3, 0.12, 0.05), 0.02, Vector3(0, 0.68 + 0.17 * k, -0.25), [BLANCO, ROSA_CLARO][k], Vector3(-10, 0, 0))
	for lado: float in [-1.0, 1.0]:
		f.caja(Vector3(0.08, 0.46, 0.42), 0.03, Vector3(lado * 0.55, 0.23, -0.02), TURQ)
		f.caja(Vector3(0.07, 0.52, 0.07), 0.02, Vector3(lado * 0.55, 0.69, -0.25), TURQ, Vector3(-10, 0, 0))
	return f


## Farol de plaza de dos brazos, prendido.
static func _farol_parque() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	f.cilindro(0.09, 0.13, 0.16, Vector3(0, 0.08, 0), BLANCO, Vector3.ZERO, 8)
	f.cilindro(0.045, 0.06, 2.2, Vector3(0, 1.2, 0), BLANCO, Vector3.ZERO, 8)
	f.esfera(0.08, Vector3(0, 2.34, 0), ROSA, Vector3.ONE, 6)
	for lado: float in [-1.0, 1.0]:
		f.cilindro(0.025, 0.025, 0.42, Vector3(lado * 0.2, 2.2, 0), BLANCO, Vector3(0, 0, 90), 6)
		f.esfera(0.16, Vector3(lado * 0.42, 2.06, 0), luz(Color("fff0b8")), Vector3(1.0, 1.1, 1.0), 9)
		f.cilindro(0.0, 0.14, 0.1, Vector3(lado * 0.42, 2.27, 0), ROSA, Vector3.ZERO, 8)
		fx.chispa(Vector3(lado * 0.42, 2.06, 0), 0.8, 0.2 + lado * 0.1, 2, 0)
	return {"base": f, "fx": fx}


## Fuente de dos platos con el agua que cae y sus brillitos.
static func _fuente_parque() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	var agua := Color("8fe6f0")
	f.cilindro(1.05, 1.15, 0.36, Vector3(0, 0.18, 0), BLANCO, Vector3.ZERO, 16)
	f.cilindro(0.93, 0.93, 0.05, Vector3(0, 0.37, 0), agua, Vector3.ZERO, 16)
	f.cilindro(0.14, 0.2, 0.8, Vector3(0, 0.75, 0), BLANCO, Vector3.ZERO, 10)
	f.cilindro(0.55, 0.2, 0.16, Vector3(0, 1.2, 0), ROSA_CLARO, Vector3.ZERO, 14)
	f.cilindro(0.48, 0.48, 0.04, Vector3(0, 1.29, 0), agua, Vector3.ZERO, 14)
	f.cilindro(0.08, 0.12, 0.45, Vector3(0, 1.5, 0), BLANCO, Vector3.ZERO, 8)
	f.esfera(0.16, Vector3(0, 1.82, 0), agua.lightened(0.3), Vector3(1.0, 1.4, 1.0), 8)
	for k in 6:
		var a := TAU * k / 6.0
		f.esfera(0.06, Vector3(cos(a) * 0.6, 0.85, sin(a) * 0.6), agua.lightened(0.3), Vector3(0.7, 2.6, 0.7), 5)
		fx.chispa(Vector3(cos(a) * 0.75, 0.5 + 0.1 * (k % 2), sin(a) * 0.75), 0.22, k * 0.17, 0, 2)
	fx.chispa(Vector3(0, 1.98, 0), 0.4, 0.5, 0, 2)
	return {"base": f, "fx": fx}


## Un cantero: siete flores de colores sobre un montoncito de hojas.
static func _cantero() -> Formas:
	var f := Formas.new()
	var colores := [ROSA, AMARILLO, BLANCO, LILA, ROSA_CLARO]
	f.esfera(0.3, Vector3(0, 0.02, 0), Color("7fd6a2"), Vector3(1.3, 0.22, 1.3), 8)
	for k in 7:
		var a := k * 2.4
		var r := 0.06 + 0.1 * (k % 4)
		var en := Vector3(cos(a) * r, 0, sin(a) * r)
		var tallo := 0.2 + 0.07 * (k % 3)
		f.cilindro(0.012, 0.014, tallo, en + Vector3(0, tallo / 2.0, 0), VERDE, Vector3.ZERO, 4)
		for p in 5:
			var b := TAU * p / 5.0
			f.esfera(0.045, en + Vector3(cos(b) * 0.055, tallo, sin(b) * 0.055), colores[k % 5], Vector3(1.0, 0.5, 1.0), 5)
		f.esfera(0.035, en + Vector3(0, tallo + 0.015, 0), AMARILLO if k % 5 != 1 else BLANCO, Vector3.ONE, 5)
	return f


## Molinete de viento de cuatro aspas de colores.
static func _molinete() -> Formas:
	var f := Formas.new()
	f.cilindro(0.025, 0.03, 1.5, Vector3(0, 0.75, 0), BLANCO, Vector3.ZERO, 6)
	var colores := [ROSA, TURQ, AMARILLO, LILA]
	var aspa := PackedVector2Array([Vector2(0, 0), Vector2(0.42, 0.0), Vector2(0.0, 0.3)])
	for k in 4:
		f.silueta(aspa, 0.03, Vector3(0, 1.5, 0.05), colores[k], Vector3(0, 0, 90.0 * k))
	f.esfera(0.06, Vector3(0, 1.5, 0.09), BLANCO, Vector3.ONE, 6)
	return f


## Calesita: techo a rayas, seis caballitos de colores en sus barras y lucecitas en el alero.
static func _calesita() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	f.cilindro(1.5, 1.6, 0.22, Vector3(0, 0.11, 0), ROSA_CLARO, Vector3.ZERO, 18)
	f.cilindro(0.16, 0.16, 2.3, Vector3(0, 1.35, 0), BLANCO, Vector3.ZERO, 8)
	var cono := CylinderMesh.new()
	cono.top_radius = 0.0
	cono.bottom_radius = 1.75
	cono.height = 0.9
	cono.radial_segments = 16
	cono.rings = 1
	f.pintada(cono, Transform3D(Basis.IDENTITY, Vector3(0, 2.95, 0)), func(c: Vector3) -> Color:
		return [ROSA, BLANCO][int(floor((atan2(c.x, c.z) + PI) / TAU * 8.0)) % 2])
	f.cilindro(1.75, 1.75, 0.14, Vector3(0, 2.46, 0), TURQ, Vector3.ZERO, 16)
	f.esfera(0.14, Vector3(0, 3.48, 0), AMARILLO, Vector3.ONE, 7)
	var monturas := [ROSA, TURQ, AMARILLO, LILA, BLANCO, ROSA_CLARO]
	for k in 6:
		var a := TAU * k / 6.0
		var p := Vector3(cos(a) * 1.15, 0, sin(a) * 1.15)
		var t := Vector3(-sin(a), 0, cos(a))
		var y := 0.85 + 0.2 * (k % 2)
		f.cilindro(0.03, 0.03, 2.2, p + Vector3(0, 1.3, 0), AMARILLO, Vector3.ZERO, 5)
		f.esfera(0.24, p + Vector3(0, y, 0), monturas[k], Vector3(0.85, 0.8, 0.85), 8)
		f.esfera(0.15, p + t * 0.3 + Vector3(0, y + 0.22, 0), (monturas[k] as Color).lightened(0.15), Vector3.ONE, 7)
		_lucecita(f, fx, Vector3(cos(a + 0.5) * 1.72, 2.36, sin(a + 0.5) * 1.72), k, 0.07)
	return {"base": f, "fx": fx}


## Glorieta blanca de ocho postes con el techo rosa.
static func _glorieta() -> Formas:
	var f := Formas.new()
	f.cilindro(1.5, 1.6, 0.2, Vector3(0, 0.1, 0), BLANCO, Vector3.ZERO, 8)
	for k in 8:
		var a := TAU * k / 8.0
		f.cilindro(0.06, 0.07, 2.0, Vector3(cos(a) * 1.35, 1.2, sin(a) * 1.35), BLANCO, Vector3.ZERO, 6)
	f.rosca(1.35, 0.05, Vector3(0, 0.78, 0), BLANCO)
	f.cilindro(1.65, 1.65, 0.12, Vector3(0, 2.25, 0), ROSA_CLARO, Vector3.ZERO, 8)
	f.cilindro(0.0, 1.7, 0.95, Vector3(0, 2.78, 0), ROSA, Vector3.ZERO, 8)
	f.esfera(0.13, Vector3(0, 3.3, 0), AMARILLO, Vector3.ONE, 7)
	return f


## Globo aerostático a gajos, con su canasta: va a la deriva por el cielo.
static func _globo_aire(color: Color, otro: Color) -> Dictionary:
	var f := Formas.new()
	var bola := SphereMesh.new()
	bola.radius = 1.0
	bola.height = 2.0
	bola.radial_segments = 16
	bola.rings = 8
	f.pintada(bola, Transform3D(Basis.from_scale(Vector3(1.0, 1.12, 1.0)), Vector3(0, 1.3, 0)), func(c: Vector3) -> Color:
		return [color, otro][int(floor((atan2(c.x, c.z) + PI) / TAU * 8.0)) % 2])
	f.cilindro(0.62, 0.22, 0.7, Vector3(0, 0.2, 0), color.darkened(0.08), Vector3.ZERO, 12)
	f.caja(Vector3(0.34, 0.26, 0.34), 0.05, Vector3(0, -0.5, 0), Color("d9a066"))
	for k in 4:
		var a := TAU * k / 4.0 + 0.78
		f.cilindro(0.012, 0.012, 0.42, Vector3(cos(a) * 0.19, -0.2, sin(a) * 0.19), BLANCO, Vector3.ZERO, 4)
	return {"deriva": f}


## Tres mariposas que cruzan por arriba del camino.
static func _mariposas() -> Dictionary:
	var f := Formas.new()
	var colores := [ROSA, AMARILLO, LILA]
	var ala := PackedVector2Array([Vector2(0, 0), Vector2(0.16, 0.14), Vector2(0.18, -0.02), Vector2(0.08, -0.12)])
	for k in 3:
		var en := Vector3(-0.5 + 0.5 * k, 0.25 * sin(k * 2.1), 0.3 * cos(k * 1.7))
		f.silueta(ala, 0.012, en, colores[k], Vector3(0, 35, 0))
		f.silueta(ala, 0.012, en, colores[k], Vector3(0, 145, 0))
		f.esfera(0.03, en, Color("6b4aa6"), Vector3(2.2, 0.6, 0.6), 4)
	return {"nada": f}


# ---------------------------------------------------------------------------------------------------------- la nieve

static func _muneco() -> Formas:
	var f := Formas.new()
	f.esfera(0.52, Vector3(0, 0.46, 0), NIEVE, Vector3.ONE, 12)
	f.esfera(0.38, Vector3(0, 1.1, 0), NIEVE, Vector3.ONE, 12)
	f.esfera(0.27, Vector3(0, 1.58, 0), NIEVE, Vector3.ONE, 12)
	f.cilindro(0.0, 0.05, 0.22, Vector3(0, 1.57, 0.32), Color("ff9a4d"), Vector3(90, 0, 0), 7)
	for sx: float in [-1.0, 1.0]:
		f.esfera(0.035, Vector3(sx * 0.1, 1.66, 0.24), Color("3b3252"), Vector3.ONE, 6)
		f.cilindro(0.02, 0.025, 0.5, Vector3(sx * 0.52, 1.2, 0), MADERA_OSCURA, Vector3(0, 0, sx * -55.0), 5)
	f.rosca(0.25, 0.07, Vector3(0, 1.38, 0), ROJO_N)
	f.caja(Vector3(0.12, 0.34, 0.07), 0.03, Vector3(0.16, 1.22, 0.24), ROJO_N, Vector3(0, 0, 8))
	f.rosca(0.22, 0.07, Vector3(0, 1.79, 0), BLANCO)
	f.cilindro(0.04, 0.2, 0.42, Vector3(0.05, 2.02, 0), ROJO_N, Vector3(0, 0, -14), 10)
	f.esfera(0.085, Vector3(0.14, 2.25, 0), BLANCO, Vector3.ONE, 7)
	for j in 3:
		f.esfera(0.04, Vector3(0, 0.92 + 0.17 * j, 0.37 - 0.03 * j), Color("3b3252"), Vector3.ONE, 6)
	return f


static func _regalo_nevado() -> Formas:
	var f := Formas.new()
	f.caja(Vector3(1.0, 1.0, 1.0), 0.12, Vector3(0, 0.5, 0), ROJO_N)
	f.caja(Vector3(0.2, 1.06, 1.06), 0.05, Vector3(0, 0.52, 0), ORO)
	f.caja(Vector3(1.06, 1.06, 0.2), 0.05, Vector3(0, 0.52, 0), ORO)
	for sx: float in [-1.0, 1.0]:
		f.esfera(0.2, Vector3(sx * 0.2, 1.15, 0), ORO, Vector3(1.0, 0.6, 0.6), 8)
	f.esfera(0.1, Vector3(0, 1.13, 0), ORO.lightened(0.25), Vector3.ONE, 7)
	f.esfera(0.42, Vector3(-0.28, 1.0, -0.28), NIEVE, Vector3(1.0, 0.24, 1.0), 8)
	return f


## Un trineo cargado de regalos (alto).
static func _trineo() -> Formas:
	var f := Formas.new()
	for sx: float in [-1.0, 1.0]:
		f.caja(Vector3(0.07, 0.08, 1.2), 0.02, Vector3(sx * 0.4, 0.05, 0), AMARILLO)
		f.cilindro(0.03, 0.03, 0.25, Vector3(sx * 0.4, 0.2, 0.3), AMARILLO, Vector3.ZERO, 5)
		f.cilindro(0.03, 0.03, 0.25, Vector3(sx * 0.4, 0.2, -0.3), AMARILLO, Vector3.ZERO, 5)
	f.caja(Vector3(0.95, 0.12, 1.1), 0.04, Vector3(0, 0.36, 0), ROJO_N)
	f.caja(Vector3(0.95, 0.5, 0.12), 0.04, Vector3(0, 0.62, -0.5), ROJO_N)
	f.caja(Vector3(0.99, 0.08, 0.14), 0.03, Vector3(0, 0.88, -0.5), ORO)
	f.esfera(0.42, Vector3(-0.08, 0.86, 0.02), Color("b8744f"), Vector3(1.0, 1.15, 1.0), 10)  # la bolsa
	f.rosca(0.2, 0.05, Vector3(-0.08, 1.3, 0.02), ORO)
	f.caja(Vector3(0.36, 0.36, 0.36), 0.05, Vector3(0.12, 1.42, 0.0), VERDE_N, Vector3(0, 20, 12))
	f.caja(Vector3(0.38, 0.1, 0.1), 0.02, Vector3(0.12, 1.42, 0.0), ORO, Vector3(0, 20, 12))
	f.caja(Vector3(0.28, 0.28, 0.28), 0.05, Vector3(-0.2, 1.5, 0.1), CELESTE_N, Vector3(0, -15, -10))
	f.esfera(0.5, Vector3(0, 0.02, 0.5), NIEVE, Vector3(1.0, 0.26, 0.5), 8)
	return f


static func _pino_nevado() -> Formas:
	var f := Formas.new()
	f.cilindro(0.11, 0.14, 0.6, Vector3(0, 0.3, 0), MADERA_OSCURA, Vector3.ZERO, 8)
	for k in 3:
		var y := 1.0 + 0.62 * k
		var r := 0.85 - 0.2 * k
		f.cilindro(0.0, r, 1.0, Vector3(0, y, 0), VERDE_OSCURO.lightened(0.08 * k), Vector3.ZERO, 10)
		f.cilindro(0.0, r * 0.72, 0.5, Vector3(0, y + 0.27, 0), NIEVE, Vector3.ZERO, 10)
	return f


static func _iglu() -> Formas:
	var f := Formas.new()
	f.esfera(1.3, Vector3(0, 0.0, 0), NIEVE, Vector3(1.0, 0.85, 1.0), 14)
	f.cilindro(0.5, 0.55, 0.8, Vector3(0, 0.38, 1.25), Color("e3eefb"), Vector3(90, 0, 0), 10)
	f.cilindro(0.36, 0.36, 0.05, Vector3(0, 0.34, 1.66), Color("3d4a7a"), Vector3(90, 0, 0), 10)
	return f


## Un témpano en el lago helado.
static func _tempano() -> Formas:
	var f := Formas.new()
	f.cilindro(0.0, 1.4, 1.9, Vector3(0, 0.95, 0), Color("dff1ff"), Vector3(0, 20, 0), 5)
	f.cilindro(0.0, 0.8, 1.1, Vector3(0.9, 0.55, 0.3), Color("c9e6fb"), Vector3(0, 50, 0), 5)
	return f


## Una lucecita de color prendida, con su resplandor. `tono`: 0 dorado, 1 rojo, 2 verde, 3 celeste (los cuatro
## colores de las chispas de la nieve; cada lugar tiene los suyos).
static func _lucecita(f: Formas, fx: Formas, en: Vector3, tono: int, radio := 0.06) -> void:
	var colores := [Color("ffe08a"), Color("ff6a7c"), Color("7dffa6"), Color("8fd0ff")]
	f.esfera(radio, en, luz(colores[tono % 4]), Vector3.ONE, 6)
	fx.chispa(en, radio * 5.5, en.x * 3.1 + en.y * 1.7 + en.z * 2.3, 2, tono % 4)


## Un regalo con su cinta.
static func _regalo(f: Formas, en: Vector3, lado: float, color: Color, cinta: Color, giro := 0.0) -> void:
	f.caja(Vector3(lado, lado, lado), lado * 0.1, en + Vector3(0, lado * 0.5, 0), color, Vector3(0, giro, 0))
	f.caja(Vector3(lado * 0.18, lado * 1.04, lado * 1.04), 0.01, en + Vector3(0, lado * 0.5, 0), cinta, Vector3(0, giro, 0))
	f.caja(Vector3(lado * 1.04, lado * 1.04, lado * 0.18), 0.01, en + Vector3(0, lado * 0.5, 0), cinta, Vector3(0, giro, 0))
	f.esfera(lado * 0.16, en + Vector3(0, lado * 1.08, 0), cinta, Vector3(1.6, 0.8, 0.8), 6)


## Un bastón de caramelo a rayas, de pie en el origen, con el gancho hacia +x.
static func _baston(alto: float, radio: float, color: Color) -> Formas:
	var f := Formas.new()
	var n := maxi(int(alto / (radio * 2.4)), 3)
	var tramo := alto / n
	for j in n:
		f.cilindro(radio, radio, tramo * 1.02, Vector3(0, tramo * (j + 0.5), 0), color if j % 2 == 0 else BLANCO, Vector3.ZERO, 8)
	var r := radio * 3.2
	for j in 10:
		var a := PI - PI * 1.12 * j / 9.0
		f.esfera(radio * 1.06, Vector3(r + cos(a) * r, alto + sin(a) * r, 0), color if j % 2 == 0 else BLANCO, Vector3.ONE, 7)
	return f


## Dos bastones de caramelo cruzados con su moño (alto: se esquiva).
static func _bastones() -> Formas:
	var f := Formas.new()
	f.sumar(_baston(1.65, 0.08, ROJO_N), Vector3(-0.34, 0, 0.05), Vector3(0, 0, -14))
	f.sumar(_baston(1.65, 0.08, ROJO_N), Vector3(0.34, 0, -0.05), Vector3(0, 180, -14))
	for sx: float in [-1.0, 1.0]:
		f.esfera(0.2, Vector3(sx * 0.2, 1.02, 0.12), VERDE_N, Vector3(1.0, 0.7, 0.5), 8)
	f.esfera(0.1, Vector3(0, 1.02, 0.16), ORO, Vector3.ONE, 7)
	_regalo(f, Vector3(-0.2, 0, 0.3), 0.34, CELESTE_N, BLANCO, 15)
	_regalo(f, Vector3(0.24, 0, 0.26), 0.26, ORO, ROJO_N, -20)
	f.esfera(0.6, Vector3(0, 0.0, 0), NIEVE, Vector3(1.0, 0.22, 0.8), 8)
	return f


## La valla: una guirnalda verde con lucecitas y moño entre dos postes de caramelo (baja: se salta).
static func _valla_navidad() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	for sx: float in [-1.0, 1.0]:
		for j in 4:
			f.cilindro(0.055, 0.055, 0.13, Vector3(sx * 0.52, 0.065 + 0.13 * j, 0), ROJO_N if j % 2 == 0 else BLANCO, Vector3.ZERO, 8)
		f.esfera(0.085, Vector3(sx * 0.52, 0.57, 0), ORO, Vector3.ONE, 8)
	for k in 9:
		var t := k / 8.0
		var en := Vector3(-0.52 + 1.04 * t, 0.47 - 0.12 * sin(t * PI), 0)
		f.esfera(0.085, en, VERDE_N.darkened(0.12 * (k % 2)), Vector3(1.5, 1.0, 1.0), 7)
		if k % 2 == 1:
			_lucecita(f, fx, en + Vector3(0, -0.02, 0.09), k / 2, 0.05)
	for sx: float in [-1.0, 1.0]:
		f.esfera(0.09, Vector3(sx * 0.09, 0.34, 0.1), ROJO_N, Vector3(1.0, 0.7, 0.5), 7)
	return {"base": f, "fx": fx}


## El árbol de Navidad: con su guirnalda dorada, las bolas de colores prendidas, la estrella y los regalos al pie.
static func _arbol_navidad() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	f.cilindro(0.12, 0.15, 0.5, Vector3(0, 0.25, 0), MADERA_OSCURA, Vector3.ZERO, 8)
	for k in 4:
		var y := 0.85 + 0.58 * k
		var r := 1.0 - 0.21 * k
		f.cilindro(0.0, r, 1.0, Vector3(0, y, 0), VERDE_N.lightened(0.07 * k), Vector3.ZERO, 12)
		f.rosca(r * 0.62, 0.04, Vector3(0, y - 0.1, 0), ORO)
		f.esfera(r * 0.5, Vector3(0, y + 0.22, 0), NIEVE, Vector3(1.0, 0.16, 1.0), 8)
		for j in 5:
			var a := TAU * j / 5.0 + k * 0.9
			_lucecita(f, fx, Vector3(cos(a) * r * 0.82, y - 0.3, sin(a) * r * 0.82), j + k, 0.075)
	f.silueta(Formas.estrella(0.27), 0.08, Vector3(0, 3.22, 0), luz(Color("ffe08a")))
	f.silueta(Formas.estrella(0.27), 0.08, Vector3(0, 3.22, 0), luz(Color("ffe08a")), Vector3(0, 90, 0))
	fx.chispa(Vector3(0, 3.22, 0), 1.0, 0.3, 2, 0)
	fx.chispa(Vector3(0, 3.22, 0), 0.7, 0.7, 0, 0)
	for j in 5:
		fx.chispa(Vector3(cos(j * 1.9) * 0.55, 1.0 + 0.45 * j, sin(j * 1.9) * 0.55), 0.3, j * 0.23, 0, 0)
	_regalo(f, Vector3(0.62, 0, 0.5), 0.34, ROJO_N, ORO, 20)
	_regalo(f, Vector3(-0.55, 0, 0.6), 0.28, CELESTE_N, BLANCO, -15)
	_regalo(f, Vector3(0.1, 0, 0.85), 0.24, ORO, ROJO_N, 40)
	return {"base": f, "fx": fx}


## Un bastón de caramelo gigante clavado en la nieve, con su moño.
static func _baston_gigante() -> Formas:
	var f := _baston(2.3, 0.11, ROJO_N)
	for sx: float in [-1.0, 1.0]:
		f.esfera(0.22, Vector3(sx * 0.2, 1.5, 0.1), VERDE_N, Vector3(1.0, 0.7, 0.5), 8)
	f.esfera(0.11, Vector3(0, 1.5, 0.14), ORO, Vector3.ONE, 7)
	f.esfera(0.5, Vector3(0, 0.0, 0), NIEVE, Vector3(1.0, 0.26, 1.0), 8)
	return f


## Un reno con la nariz roja prendida (mira hacia +z).
static func _reno() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	var pelo := Color("b9825a")
	f.esfera(0.36, Vector3(0, 0.82, 0), pelo, Vector3(0.82, 0.82, 1.35), 10)
	f.esfera(0.2, Vector3(0, 0.74, 0.32), Color("f3e2cf"), Vector3(0.9, 0.9, 0.7), 8)
	for sx: float in [-1.0, 1.0]:
		for sz: float in [-1.0, 1.0]:
			f.cilindro(0.055, 0.045, 0.62, Vector3(sx * 0.17, 0.31, sz * 0.3), pelo.darkened(0.12), Vector3.ZERO, 6)
			f.esfera(0.06, Vector3(sx * 0.17, 0.04, sz * 0.3), Color("4a3a36"), Vector3(1.0, 0.7, 1.1), 6)
	f.cilindro(0.12, 0.15, 0.5, Vector3(0, 1.16, 0.4), pelo, Vector3(28, 0, 0), 8)
	f.esfera(0.22, Vector3(0, 1.46, 0.52), pelo, Vector3(0.9, 0.9, 1.1), 10)
	f.esfera(0.13, Vector3(0, 1.4, 0.72), Color("d9a77c"), Vector3(0.9, 0.8, 1.1), 8)
	f.esfera(0.065, Vector3(0, 1.43, 0.86), luz(Color("ff5a6e")), Vector3.ONE, 7)
	fx.chispa(Vector3(0, 1.43, 0.88), 0.45, 0.4, 2, 1)
	for sx: float in [-1.0, 1.0]:
		f.esfera(0.035, Vector3(sx * 0.11, 1.52, 0.68), Color("3b3252"), Vector3.ONE, 6)
		f.esfera(0.08, Vector3(sx * 0.21, 1.56, 0.44), pelo.darkened(0.1), Vector3(1.3, 0.6, 0.5), 6)
		f.cilindro(0.025, 0.035, 0.46, Vector3(sx * 0.16, 1.84, 0.44), Color("f3e2cf"), Vector3(0, 0, sx * -22.0), 5)
		f.cilindro(0.02, 0.025, 0.22, Vector3(sx * 0.3, 1.94, 0.44), Color("f3e2cf"), Vector3(0, 0, sx * -65.0), 5)
		f.cilindro(0.02, 0.025, 0.18, Vector3(sx * 0.14, 2.0, 0.44), Color("f3e2cf"), Vector3(0, 0, sx * 30.0), 5)
	f.rosca(0.15, 0.035, Vector3(0, 1.2, 0.42), ROJO_N, Vector3(28, 0, 0))
	f.esfera(0.05, Vector3(0, 1.1, 0.56), luz(Color("ffe08a")), Vector3.ONE, 6)
	f.esfera(0.08, Vector3(0, 0.95, -0.48), Color("f3e2cf"), Vector3.ONE, 6)
	return {"base": f, "fx": fx}


## Papá Noel saludando, con su bolsa (mira hacia +z).
static func _santa() -> Formas:
	var f := Formas.new()
	var piel := Color("ffd9c4")
	for sx: float in [-1.0, 1.0]:
		f.cilindro(0.11, 0.12, 0.3, Vector3(sx * 0.15, 0.15, 0), Color("3b3252"), Vector3.ZERO, 7)
	f.esfera(0.46, Vector3(0, 0.72, 0), ROJO_N, Vector3(1.0, 1.05, 0.95), 12)
	f.rosca(0.43, 0.055, Vector3(0, 0.62, 0), Color("3b3252"))
	f.caja(Vector3(0.16, 0.14, 0.06), 0.02, Vector3(0, 0.62, 0.44), ORO)
	f.rosca(0.4, 0.07, Vector3(0, 0.36, 0), BLANCO)
	f.esfera(0.25, Vector3(0, 1.3, 0), piel, Vector3.ONE, 10)
	f.esfera(0.25, Vector3(0, 1.17, 0.1), BLANCO, Vector3(1.0, 0.95, 0.75), 9)
	f.esfera(0.06, Vector3(0, 1.3, 0.25), Color("ff9a9a"), Vector3.ONE, 6)
	for sx: float in [-1.0, 1.0]:
		f.esfera(0.03, Vector3(sx * 0.09, 1.37, 0.22), Color("3b3252"), Vector3.ONE, 6)
	f.rosca(0.23, 0.06, Vector3(0, 1.45, 0), BLANCO)
	f.cilindro(0.04, 0.22, 0.44, Vector3(0.06, 1.68, 0), ROJO_N, Vector3(0, 0, -16), 10)
	f.esfera(0.085, Vector3(0.17, 1.9, 0), BLANCO, Vector3.ONE, 7)
	f.cilindro(0.09, 0.1, 0.5, Vector3(0.5, 1.2, 0), ROJO_N, Vector3(0, 0, -40), 7)  # el brazo que saluda
	f.esfera(0.1, Vector3(0.68, 1.42, 0), BLANCO, Vector3.ONE, 7)
	f.cilindro(0.09, 0.1, 0.45, Vector3(-0.45, 0.82, 0.08), ROJO_N, Vector3(0, 0, 30), 7)
	f.esfera(0.1, Vector3(-0.56, 0.62, 0.1), BLANCO, Vector3.ONE, 7)
	f.esfera(0.38, Vector3(-0.72, 0.36, -0.1), Color("b8744f"), Vector3(1.0, 1.1, 1.0), 9)  # la bolsa
	_regalo(f, Vector3(-0.7, 0.62, -0.1), 0.24, VERDE_N, ORO, 25)
	return f


## Una pila de regalos en la nieve.
static func _regalos() -> Formas:
	var f := Formas.new()
	_regalo(f, Vector3(0, 0, 0), 0.6, ROJO_N, ORO, 10)
	_regalo(f, Vector3(0.55, 0, 0.2), 0.42, VERDE_N, BLANCO, -20)
	_regalo(f, Vector3(-0.5, 0, 0.25), 0.36, CELESTE_N, ORO, 30)
	_regalo(f, Vector3(0.05, 0.6, 0.0), 0.34, ORO, ROJO_N, 35)
	f.esfera(0.7, Vector3(0, 0.0, 0), NIEVE, Vector3(1.2, 0.16, 1.0), 8)
	return f


## El farol con su moño rojo y su resplandor.
static func _farol_navidad() -> Dictionary:
	var f := _farol(MADERA_OSCURA, AMARILLO)
	var fx := Formas.new()
	f.rosca(0.14, 0.05, Vector3(0, 1.45, 0.07), VERDE_N, Vector3(90, 0, 0))
	for sx: float in [-1.0, 1.0]:
		f.esfera(0.08, Vector3(sx * 0.08, 1.32, 0.1), ROJO_N, Vector3(1.0, 0.7, 0.5), 6)
	f.esfera(0.2, Vector3(0, 2.14, 0), NIEVE, Vector3(1.0, 0.4, 1.0), 7)
	fx.chispa(Vector3(0, 1.85, 0), 1.1, 0.2, 2, 0)
	return {"base": f, "fx": fx}


## La casita nevada con lucecitas en el alero y corona en la puerta.
static func _casita_navidad() -> Dictionary:
	var f := _casita(Color("f4d7c2"), ROJO_N, true)
	var fx := Formas.new()
	for k in 9:
		var t := -1.2 + 0.3 * k
		_lucecita(f, fx, Vector3(t, 1.66, 1.02), k, 0.07)
		_lucecita(f, fx, Vector3(1.12, 1.66, t * 0.8), k + 1, 0.07)
		_lucecita(f, fx, Vector3(-1.12, 1.66, t * 0.8), k + 2, 0.07)
	f.rosca(0.2, 0.06, Vector3(0, 1.22, 1.02), VERDE_N, Vector3(90, 0, 0))
	f.esfera(0.07, Vector3(0, 1.05, 1.08), ROJO_N, Vector3(1.6, 0.9, 0.6), 6)
	fx.chispa(Vector3(0.66, 1.05, 1.05), 0.9, 0.6, 2, 0)
	fx.chispa(Vector3(-0.66, 1.05, 1.05), 0.9, 0.1, 2, 0)
	return {"base": f, "fx": fx}


## El trineo de Papá Noel con dos renos cruzando el cielo (va con el material de lo que nada: mira hacia +x).
static func _trineo_volador() -> Dictionary:
	var f := Formas.new()
	f.caja(Vector3(0.9, 0.36, 0.5), 0.1, Vector3(-1.1, 0.0, 0), ROJO_N)
	f.caja(Vector3(0.14, 0.5, 0.5), 0.05, Vector3(-1.5, 0.2, 0), ROJO_N)
	f.caja(Vector3(1.2, 0.05, 0.08), 0.02, Vector3(-1.05, -0.26, 0.22), ORO)
	f.caja(Vector3(1.2, 0.05, 0.08), 0.02, Vector3(-1.05, -0.26, -0.22), ORO)
	f.esfera(0.24, Vector3(-1.15, 0.36, 0), ROJO_N, Vector3.ONE, 8)
	f.esfera(0.15, Vector3(-1.1, 0.66, 0), Color("ffd9c4"), Vector3.ONE, 7)
	f.cilindro(0.0, 0.14, 0.26, Vector3(-1.13, 0.86, 0), ROJO_N, Vector3(0, 0, 14), 7)
	f.esfera(0.3, Vector3(-1.42, 0.42, 0), Color("b8744f"), Vector3.ONE, 8)
	for k in 2:
		var x := 0.1 + 0.95 * k
		var pelo := Color("b9825a")
		f.esfera(0.2, Vector3(x, 0.0, 0), pelo, Vector3(1.5, 0.85, 0.8), 8)
		f.esfera(0.12, Vector3(x + 0.34, 0.2, 0), pelo, Vector3(1.1, 0.9, 0.9), 7)
		f.esfera(0.05, Vector3(x + 0.47, 0.2, 0), luz(Color("ff5a6e")), Vector3.ONE, 6)
		for sx: float in [-1.0, 1.0]:
			f.cilindro(0.03, 0.025, 0.3, Vector3(x + sx * 0.2, -0.22, 0.06), pelo.darkened(0.12), Vector3(0, 0, sx * -35.0), 5)
			f.cilindro(0.015, 0.02, 0.2, Vector3(x + 0.3, 0.38, sx * 0.07), Color("f3e2cf"), Vector3(sx * 20.0, 0, 15), 4)
	f.cilindro(0.012, 0.012, 1.7, Vector3(-0.1, 0.1, 0), ORO, Vector3(0, 0, 90), 4)
	return {"nada": f}


# ----------------------------------------------------------------------------------------------- el reino de dulces

static func _cupcake() -> Formas:
	var f := Formas.new()
	f.cilindro(0.56, 0.42, 0.62, Vector3(0, 0.31, 0), TURQ, Vector3.ZERO, 14)
	f.esfera(0.62, Vector3(0, 0.74, 0), ROSA_CLARO, Vector3(1.0, 0.62, 1.0), 12)
	f.esfera(0.46, Vector3(0, 1.02, 0), ROSA_CLARO.lightened(0.15), Vector3(1.0, 0.62, 1.0), 12)
	f.esfera(0.28, Vector3(0, 1.26, 0), BLANCO, Vector3(1.0, 0.7, 1.0), 10)
	f.esfera(0.13, Vector3(0, 1.48, 0), ROJO, Vector3.ONE, 8)
	for k in 6:
		var a := TAU * k / 6.0
		f.esfera(0.05, Vector3(cos(a) * 0.45, 0.9, sin(a) * 0.45), [AMARILLO, TURQ, LILA][k % 3], Vector3.ONE, 5)
	return f


static func _donas() -> Formas:
	var f := Formas.new()
	var glaseados := [ROSA, CHOCOLATE, LILA, BLANCO]
	for k in 4:
		f.rosca(0.36, 0.17, Vector3(0, 0.17 + 0.3 * k, 0), BIZCOCHO, Vector3(0, 0, 4.0 * (k % 2) - 2.0))
		f.rosca(0.36, 0.13, Vector3(0, 0.23 + 0.3 * k, 0), glaseados[k], Vector3(0, 0, 4.0 * (k % 2) - 2.0))
	return f


## Una gomita gigante con forma de gota (deja lugar arriba).
static func _gomita() -> Formas:
	var f := Formas.new()
	f.esfera(0.6, Vector3(0, 0.45, 0), TURQ, Vector3(1.0, 0.78, 1.0), 12)
	f.cilindro(0.2, 0.52, 0.6, Vector3(0, 0.82, 0), TURQ.lightened(0.08), Vector3.ZERO, 12)
	f.esfera(0.21, Vector3(0, 1.12, 0), TURQ.lightened(0.16), Vector3.ONE, 10)
	return f


## Una barra de chocolate atravesada sobre dos caramelos (baja: se salta).
static func _barra() -> Formas:
	var f := Formas.new()
	for sx: float in [-1.0, 1.0]:
		f.esfera(0.17, Vector3(sx * 0.38, 0.17, 0), ROSA if sx < 0.0 else AMARILLO, Vector3.ONE, 8)
	f.caja(Vector3(1.12, 0.16, 0.42), 0.04, Vector3(0, 0.42, 0), CHOCOLATE)
	for k in 4:
		f.caja(Vector3(0.22, 0.06, 0.3), 0.02, Vector3(-0.39 + 0.26 * k, 0.52, 0), CHOCOLATE.lightened(0.1))
	return f


static func _chupetin() -> Formas:
	var f := Formas.new()
	f.cilindro(0.045, 0.05, 1.7, Vector3(0, 0.85, 0), BLANCO, Vector3.ZERO, 7)
	var colores := [ROSA, BLANCO, TURQ, BLANCO, AMARILLO, BLANCO, LILA, BLANCO]
	var disco := CylinderMesh.new()
	disco.top_radius = 0.62
	disco.bottom_radius = 0.62
	disco.height = 0.16
	disco.radial_segments = 24
	disco.rings = 1
	f.pintada(disco, Transform3D(Basis(Vector3.RIGHT, PI / 2.0), Vector3(0, 2.1, 0)), func(c: Vector3) -> Color:
		return colores[int(floor((atan2(c.x, c.z) + PI) / TAU * 8.0 + c.length() * 2.0)) % 8])
	return f


static func _algodon() -> Formas:
	var f := Formas.new()
	f.cilindro(0.05, 0.07, 1.1, Vector3(0, 0.55, 0), BLANCO, Vector3.ZERO, 7)
	f.esfera(0.7, Vector3(0, 1.75, 0), ROSA_CLARO, Vector3.ONE, 12)
	f.esfera(0.5, Vector3(0.45, 1.5, 0.1), Color("d8c4ff"), Vector3.ONE, 10)
	f.esfera(0.48, Vector3(-0.42, 1.55, -0.1), Color("bdeff0"), Vector3.ONE, 10)
	f.esfera(0.42, Vector3(0.05, 2.3, 0), ROSA_CLARO.lightened(0.2), Vector3.ONE, 10)
	return f


## Un caramelo envuelto, apoyado.
static func _caramelo(color: Color) -> Formas:
	var f := Formas.new()
	f.esfera(0.3, Vector3(0, 0.3, 0), color, Vector3(1.25, 1.0, 1.0), 10)
	for sx: float in [-1.0, 1.0]:
		f.cilindro(0.22, 0.03, 0.26, Vector3(sx * 0.5, 0.3, 0), color.lightened(0.25), Vector3(0, 0, sx * 90.0), 8)
	f.esfera(0.31, Vector3(0, 0.3, 0), BLANCO, Vector3(0.2, 1.0, 1.0), 10)
	return f


static func _helado() -> Formas:
	var f := Formas.new()
	f.cilindro(0.5, 0.0, 1.3, Vector3(0, 0.65, 0), BIZCOCHO, Vector3.ZERO, 12)
	f.esfera(0.55, Vector3(0, 1.5, 0), ROSA_CLARO, Vector3.ONE, 12)
	f.esfera(0.47, Vector3(0, 2.1, 0), Color("bdeff0"), Vector3.ONE, 12)
	f.esfera(0.38, Vector3(0, 2.6, 0), Color("fff0c2"), Vector3.ONE, 10)
	f.esfera(0.12, Vector3(0, 3.0, 0), ROJO, Vector3.ONE, 8)
	return f


## Un malvavisco flotando en el río.
static func _malvavisco() -> Formas:
	var f := Formas.new()
	f.caja(Vector3(1.2, 0.7, 1.2), 0.25, Vector3(0, 0.2, 0), BLANCO)
	f.caja(Vector3(0.8, 0.55, 0.8), 0.2, Vector3(0.9, 0.12, 0.5), ROSA_CLARO, Vector3(0, 30, 0))
	return f


## Una pieza con brillitos que titilan en esos puntos (el azúcar). `tono`: cuál de los cuatro colores del lugar.
static func _con_brillos(f: Formas, puntos: Array, lado := 0.3, tono := 0) -> Dictionary:
	var fx := Formas.new()
	for k in puntos.size():
		fx.chispa(puntos[k], lado, 0.13 + 0.29 * k, 0, tono)
	return {"base": f, "fx": fx}


## Una paleta con forma de corazón, con su moño.
static func _paleta() -> Formas:
	var f := Formas.new()
	f.cilindro(0.045, 0.05, 1.5, Vector3(0, 0.75, 0), BLANCO, Vector3.ZERO, 7)
	f.silueta(Formas.corazon(0.62), 0.18, Vector3(0, 1.95, 0), ROJO)
	f.silueta(Formas.corazon(0.4), 0.24, Vector3(0, 1.97, 0), ROSA_CLARO)
	f.silueta(Formas.corazon(0.18), 0.3, Vector3(0, 1.99, 0), BLANCO)
	for sx: float in [-1.0, 1.0]:
		f.esfera(0.13, Vector3(sx * 0.13, 1.3, 0.05), TURQ, Vector3(1.0, 0.7, 0.5), 7)
	return f


## Un bastón de caramelo rosa con su moño.
static func _baston_dulce() -> Formas:
	var f := _baston(2.0, 0.1, ROSA)
	for sx: float in [-1.0, 1.0]:
		f.esfera(0.2, Vector3(sx * 0.18, 1.3, 0.1), TURQ, Vector3(1.0, 0.7, 0.5), 8)
	f.esfera(0.1, Vector3(0, 1.3, 0.14), AMARILLO, Vector3.ONE, 7)
	return f


## Un osito de gomita (el rojo es un obstáculo alto: se esquiva).
static func _osito(color: Color) -> Formas:
	var f := Formas.new()
	var claro := color.lightened(0.24)
	f.esfera(0.42, Vector3(0, 0.5, 0), color, Vector3(1.0, 1.1, 0.85), 12)
	f.esfera(0.25, Vector3(0, 0.5, 0.2), claro, Vector3(1.0, 1.1, 0.6), 9)
	f.esfera(0.32, Vector3(0, 1.1, 0), color, Vector3.ONE, 12)
	f.esfera(0.14, Vector3(0, 1.04, 0.26), claro, Vector3(1.0, 0.8, 0.8), 8)
	f.esfera(0.045, Vector3(0, 1.08, 0.38), color.darkened(0.35), Vector3.ONE, 6)
	for sx: float in [-1.0, 1.0]:
		f.esfera(0.12, Vector3(sx * 0.24, 1.36, 0), color, Vector3(1.0, 1.0, 0.6), 8)
		f.esfera(0.035, Vector3(sx * 0.12, 1.17, 0.28), color.darkened(0.4), Vector3.ONE, 6)
		f.esfera(0.15, Vector3(sx * 0.44, 0.68, 0.1), color, Vector3(0.9, 1.3, 0.9), 8)
		f.esfera(0.17, Vector3(sx * 0.22, 0.14, 0.12), color, Vector3(1.0, 0.9, 1.3), 8)
	return f


## Una torre de macarons (alto: se esquiva).
static func _macarons() -> Formas:
	var f := Formas.new()
	var colores := [ROSA_CLARO, Color("bdeff0"), Color("fff0c2"), Color("d8c4ff"), Color("c6f0c2")]
	for k in 5:
		var y := 0.16 + 0.31 * k
		var x := 0.05 * sin(k * 2.0)
		f.esfera(0.5, Vector3(x, y + 0.07, 0), colores[k], Vector3(1.0, 0.2, 1.0), 12)
		f.esfera(0.5, Vector3(x, y - 0.07, 0), colores[k], Vector3(1.0, 0.2, 1.0), 12)
		f.cilindro(0.46, 0.46, 0.07, Vector3(x, y, 0), BLANCO, Vector3.ZERO, 12)
	f.esfera(0.12, Vector3(0, 1.66, 0), ROJO, Vector3.ONE, 8)
	return f


## Una torta de tres pisos con crema que chorrea, granas, velitas prendidas y una cereza.
static func _torta() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	var pisos := [[1.3, ROSA_CLARO], [0.95, Color("fff0c2")], [0.6, Color("bdeff0")]]
	for k in 3:
		var r: float = pisos[k][0]
		var y := 0.4 + 0.8 * k
		f.cilindro(r, r, 0.8, Vector3(0, y, 0), pisos[k][1], Vector3.ZERO, 16)
		f.rosca(r, 0.1, Vector3(0, y + 0.4, 0), BLANCO)
		for j in 8:
			var a := TAU * j / 8.0 + k
			f.esfera(0.12, Vector3(cos(a) * r, y + 0.24, sin(a) * r), BLANCO, Vector3(1.0, 1.6, 1.0), 6)
			f.esfera(0.07, Vector3(cos(a + 0.4) * r, y - 0.12, sin(a + 0.4) * r), [ROSA, TURQ, AMARILLO, LILA][j % 4], Vector3.ONE, 5)
	for j in 5:
		var a := TAU * j / 5.0
		var en := Vector3(cos(a) * 0.36, 2.55, sin(a) * 0.36)
		f.cilindro(0.035, 0.035, 0.3, en, [ROSA, TURQ, AMARILLO, LILA, BLANCO][j], Vector3.ZERO, 5)
		f.esfera(0.05, en + Vector3(0, 0.2, 0), luz(Color("ffe08a")), Vector3(1.0, 1.5, 1.0), 5)
		fx.chispa(en + Vector3(0, 0.2, 0), 0.4, j * 0.21, 2, 0)
	f.esfera(0.16, Vector3(0, 2.52, 0), ROJO, Vector3(1.0, 1.1, 1.0), 8)
	return {"base": f, "fx": fx}


## Una galleta con chispas de chocolate, parada.
static func _galleta() -> Formas:
	var f := Formas.new()
	f.cilindro(0.5, 0.5, 0.14, Vector3(0, 0.48, 0), BIZCOCHO.darkened(0.06), Vector3(90, 0, 8), 14)
	for j in 7:
		var a := j * 2.4
		var r := 0.12 + 0.045 * j
		f.esfera(0.06, Vector3(cos(a) * r, 0.48 + sin(a) * r, 0.07), CHOCOLATE, Vector3(1.0, 1.0, 0.6), 6)
		f.esfera(0.06, Vector3(cos(a + 1.0) * r, 0.48 + sin(a + 1.0) * r, -0.07), CHOCOLATE, Vector3(1.0, 1.0, 0.6), 6)
	return f


## Dos cerezas con su cabito y su hoja.
static func _cerezas() -> Formas:
	var f := Formas.new()
	for sx: float in [-1.0, 1.0]:
		f.esfera(0.3, Vector3(sx * 0.3, 0.3, 0), ROJO if sx < 0.0 else ROJO.darkened(0.1), Vector3.ONE, 10)
		f.esfera(0.06, Vector3(sx * 0.3 - 0.1, 0.46, 0.2), BLANCO, Vector3.ONE, 5)
		f.cilindro(0.02, 0.02, 0.62, Vector3(sx * 0.15, 0.85, 0), VERDE_OSCURO, Vector3(0, 0, sx * 28.0), 5)
	f.esfera(0.17, Vector3(0.14, 1.14, 0), VERDE, Vector3(1.5, 0.3, 0.8), 6)
	return f


## Una frutilla gigante sobre un copo de crema.
static func _frutilla() -> Formas:
	var f := Formas.new()
	f.esfera(0.6, Vector3(0, 0.0, 0), BLANCO, Vector3(1.1, 0.35, 1.1), 10)
	f.esfera(0.48, Vector3(0, 0.78, 0), ROJO, Vector3(1.0, 0.9, 1.0), 12)
	f.cilindro(0.4, 0.1, 0.6, Vector3(0, 0.42, 0), ROJO, Vector3.ZERO, 12)
	for j in 10:
		var a := j * 2.4
		var y := 0.3 + 0.065 * j
		var r := minf(0.1 + 0.5 * (y - 0.12), 0.47) + 0.01
		f.esfera(0.03, Vector3(cos(a) * r, y, sin(a) * r), Color("fff0a0"), Vector3.ONE, 4)
	for j in 5:
		var a := TAU * j / 5.0
		f.esfera(0.2, Vector3(cos(a) * 0.2, 1.2, sin(a) * 0.2), VERDE, Vector3(1.0, 0.3, 1.0), 6)
	f.cilindro(0.03, 0.04, 0.18, Vector3(0, 1.32, 0), VERDE_OSCURO, Vector3.ZERO, 5)
	return f


## Una dona gigante parada, con glaseado y granas.
static func _dona(glaseado: Color) -> Formas:
	var f := Formas.new()
	f.rosca(0.62, 0.3, Vector3(0, 0.9, 0), BIZCOCHO, Vector3(90, 0, 0))
	f.rosca(0.62, 0.24, Vector3(0, 0.9, 0.1), glaseado, Vector3(90, 0, 0))
	var granas := [AMARILLO, TURQ, BLANCO, LILA, ROJO]
	for j in 12:
		var a := TAU * j / 12.0 + 0.2
		var r := 0.62 + 0.12 * sin(j * 2.3)
		f.esfera(0.045, Vector3(cos(a) * r, 0.9 + sin(a) * r, 0.33), granas[j % 5], Vector3(1.8, 0.8, 0.8), 4)
	return f


## Una dona flotando en el río de leche de frutilla.
static func _dona_flota() -> Formas:
	var f := Formas.new()
	f.rosca(0.75, 0.32, Vector3(0, 0.1, 0), BIZCOCHO)
	f.rosca(0.75, 0.26, Vector3(0, 0.2, 0), LILA)
	var granas := [AMARILLO, TURQ, BLANCO, ROSA, ROJO]
	for j in 12:
		var a := TAU * j / 12.0 + 0.2
		var r := 0.75 + 0.13 * sin(j * 2.3)
		f.esfera(0.05, Vector3(cos(a) * r, 0.45, sin(a) * r), granas[j % 5], Vector3(1.8, 0.8, 0.8), 4)
	return f


## El arco de regaliz: un arcoíris de caramelo con copos de crema en los pies.
static func _arco_regaliz() -> Formas:
	var f := Formas.new()
	var colores := [ROJO, Color("ffb46b"), AMARILLO, Color("8fe0a0"), TURQ, LILA]
	for k in 6:
		f.rosca(2.3 - 0.26 * k, 0.14, Vector3.ZERO, colores[k], Vector3(90, 0, 0))
	for sx: float in [-1.0, 1.0]:
		f.esfera(0.7, Vector3(sx * 1.7, 0.2, 0.2), BLANCO, Vector3.ONE, 9)
		f.esfera(0.5, Vector3(sx * 2.3, 0.15, 0.1), BLANCO, Vector3.ONE, 8)
		f.esfera(0.5, Vector3(sx * 1.2, 0.1, 0.3), BLANCO, Vector3.ONE, 8)
	return f


## La fuente de chocolate: tres pisos que chorrean, con frutillas alrededor.
static func _fuente() -> Formas:
	var f := Formas.new()
	var claro := CHOCOLATE.lightened(0.12)
	for k in 3:
		var r := 0.95 - 0.3 * k
		var y := 0.25 + 0.62 * k
		f.cilindro(r, r * 0.55, 0.3, Vector3(0, y, 0), BLANCO, Vector3.ZERO, 14)
		f.cilindro(r * 0.96, r * 0.96, 0.06, Vector3(0, y + 0.15, 0), CHOCOLATE, Vector3.ZERO, 14)
		f.cilindro(r * 0.42, r * 0.5, 0.62, Vector3(0, y + 0.3, 0), claro, Vector3.ZERO, 10)
	f.esfera(0.2, Vector3(0, 2.2, 0), CHOCOLATE, Vector3(1.0, 0.7, 1.0), 8)
	for j in 5:
		var a := TAU * j / 5.0
		f.esfera(0.13, Vector3(cos(a) * 0.75, 0.48, sin(a) * 0.75), ROJO, Vector3(1.0, 1.2, 1.0), 6)
	return f


## Un puñado de gomitas de colores en el piso.
static func _gomitas() -> Formas:
	var f := Formas.new()
	var colores := [ROJO, AMARILLO, TURQ, LILA, Color("8fe0a0"), Color("ffb46b")]
	for j in 6:
		var a := j * 2.4
		var r := 0.12 + 0.07 * j
		var en := Vector3(cos(a) * r, 0.0, sin(a) * r)
		f.esfera(0.14, en + Vector3(0, 0.08, 0), colores[j], Vector3(1.0, 0.8, 1.0), 7)
		f.cilindro(0.07, 0.13, 0.16, en + Vector3(0, 0.2, 0), colores[j].lightened(0.1), Vector3.ZERO, 7)
		f.esfera(0.07, en + Vector3(0, 0.28, 0), colores[j].lightened(0.2), Vector3.ONE, 6)
	return f


# ---------------------------------------------------------------------------------------------- el bosque de hadas

static func _hongo(escala: float, sombrero: Color) -> Formas:
	var f := Formas.new()
	f.cilindro(0.2 * escala, 0.3 * escala, 1.1 * escala, Vector3(0, 0.55 * escala, 0), Color("fff3e0"), Vector3.ZERO, 10)
	f.esfera(0.75 * escala, Vector3(0, 1.1 * escala, 0), sombrero, Vector3(1.0, 0.62, 1.0), 12)
	for k in 6:
		var a := TAU * k / 6.0 + 0.3
		f.esfera(0.1 * escala, Vector3(cos(a) * 0.45 * escala, (1.38 + 0.06 * (k % 2)) * escala, sin(a) * 0.45 * escala), BLANCO, Vector3(1.0, 0.5, 1.0), 6)
	f.esfera(0.12 * escala, Vector3(0, 1.56 * escala, 0), BLANCO, Vector3(1.0, 0.5, 1.0), 6)
	return f


## Un tocón con flores encima (alto, deja lugar arriba).
static func _tocon() -> Formas:
	var f := Formas.new()
	f.cilindro(0.5, 0.62, 1.15, Vector3(0, 0.57, 0), MADERA, Vector3.ZERO, 12)
	f.cilindro(0.46, 0.46, 0.04, Vector3(0, 1.16, 0), Color("ecd2a8"), Vector3.ZERO, 12)
	f.rosca(0.56, 0.07, Vector3(0, 0.3, 0), VERDE)
	for k in 3:
		var a := TAU * k / 3.0
		f.esfera(0.1, Vector3(cos(a) * 0.25, 1.24, sin(a) * 0.25), luz([ROSA_CLARO, Color("9af0ff"), AMARILLO][k]), Vector3.ONE, 6)
	return f


static func _piedra() -> Formas:
	var f := Formas.new()
	f.esfera(0.62, Vector3(0, 0.5, 0), GRIS, Vector3(1.0, 1.0, 0.9), 9)
	f.esfera(0.42, Vector3(0.3, 0.3, 0.2), GRIS.darkened(0.08), Vector3.ONE, 8)
	f.esfera(0.5, Vector3(0, 0.95, 0), VERDE, Vector3(1.0, 0.3, 0.9), 8)
	return f


## Una flor grande que brilla.
static func _flor() -> Formas:
	var f := Formas.new()
	f.cilindro(0.03, 0.04, 0.7, Vector3(0, 0.35, 0), VERDE_OSCURO, Vector3.ZERO, 6)
	for k in 5:
		var a := TAU * k / 5.0
		f.esfera(0.16, Vector3(cos(a) * 0.17, 0.76, sin(a) * 0.17), luz(ROSA_CLARO), Vector3(1.0, 0.5, 1.0), 7)
	f.esfera(0.1, Vector3(0, 0.8, 0), luz(AMARILLO), Vector3.ONE, 7)
	f.esfera(0.2, Vector3(0.14, 0.1, 0), VERDE, Vector3(1.3, 0.3, 0.7), 6)
	return f


static func _arbol_grande() -> Formas:
	var f := Formas.new()
	f.cilindro(0.3, 0.5, 2.6, Vector3(0, 1.3, 0), MADERA_OSCURA, Vector3.ZERO, 10)
	f.esfera(1.5, Vector3(0, 3.6, 0), VERDE_OSCURO, Vector3(1.0, 0.85, 1.0), 12)
	f.esfera(1.0, Vector3(1.0, 3.0, 0.2), VERDE, Vector3.ONE, 10)
	f.esfera(0.95, Vector3(-0.95, 3.1, -0.2), VERDE.darkened(0.06), Vector3.ONE, 10)
	f.esfera(0.8, Vector3(0.1, 4.6, 0), VERDE.lightened(0.1), Vector3.ONE, 10)
	for k in 4:
		var a := TAU * k / 4.0 + 0.5
		f.esfera(0.09, Vector3(cos(a) * 1.3, 3.0 + 0.4 * (k % 2), sin(a) * 1.3), luz(Color("fff0a0")), Vector3.ONE, 6)
	return f


## La casita de las hadas: un hongo grande con puerta y ventana con luz.
static func _casa_hongo() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	f.cilindro(0.75, 0.9, 1.5, Vector3(0, 0.75, 0), Color("f3e8ff"), Vector3.ZERO, 12)
	f.cilindro(1.45, 0.4, 0.5, Vector3(0, 1.45, 0), luz(LUCES[3]), Vector3.ZERO, 14)
	_sombrero(f, 1.6, 1.15, 1.85, Color("8a5cf0"))
	for k in 9:
		var a := k * 2.4
		var t := (0.16 + 0.1 * (k % 4)) * PI
		f.esfera(0.2 - 0.02 * (k % 3), Vector3(cos(a) * 1.6 * sin(t), 1.85 + 1.15 * cos(t), sin(a) * 1.6 * sin(t)), luz(LUCES[1 + k % 3]), Vector3(1.0, 0.55, 1.0), 6)
	f.caja(Vector3(0.42, 0.75, 0.1), 0.05, Vector3(0, 0.38, 0.88), TRONCO_M)
	f.esfera(0.17, Vector3(0.45, 0.95, 0.72), luz(Color("ffe9a8")), Vector3(1.0, 1.0, 0.4), 8)
	f.esfera(0.17, Vector3(-0.45, 0.95, 0.72), luz(Color("ffe9a8")), Vector3(1.0, 1.0, 0.4), 8)
	f.cilindro(0.12, 0.14, 0.6, Vector3(0.6, 2.75, -0.2), Color("f3e8ff"), Vector3(0, 0, -8), 7)
	fx.chispa(Vector3(0, 1.9, 0), 3.6, 0.2, 2, 3)
	fx.chispa(Vector3(0.45, 0.95, 0.8), 0.9, 0.5, 2, 0)
	fx.chispa(Vector3(-0.45, 0.95, 0.8), 0.9, 0.8, 2, 0)
	for k in 6:
		fx.chispa(Vector3(0.62, 3.05, -0.2), 0.14, k * 0.17, 1, k % 4)
	return {"base": f, "fx": fx}


## El sombrero de un hongo: una cúpula con el borde que baja un poco, más clara hacia arriba.
static func _sombrero(f: Formas, radio: float, alto: float, y: float, color: Color) -> void:
	f.superficie(18, 7, func(u: float, v: float) -> Array:
		var a := u * TAU
		var t := (0.03 + 0.97 * v) * PI * 0.58
		return [Vector3(cos(a) * radio * sin(t), y + alto * cos(t), sin(a) * radio * sin(t)), color.lightened(0.3 * (1.0 - v))], true)


## Un hongo mágico: el sombrero de color con lunares de luz, las laminillas que brillan por debajo, su resplandor
## y las esporas que le salen. `tono`: cuál de las cuatro luces del bosque (0 dorada, 1 rosa, 2 celeste, 3 violeta).
static func _hongo_magico(e: float, color: Color, tono: int, esporas := 8) -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	var brillo: Color = LUCES[tono]
	f.cilindro(0.15 * e, 0.27 * e, 1.2 * e, Vector3(0, 0.6 * e, 0), Color("f3e8ff"), Vector3(0, 0, 4), 10)
	f.rosca(0.2 * e, 0.05 * e, Vector3(0.02 * e, 0.78 * e, 0), BLANCO)
	f.cilindro(0.74 * e, 0.16 * e, 0.3 * e, Vector3(0, 1.02 * e, 0), luz(brillo), Vector3.ZERO, 14)
	_sombrero(f, 0.8 * e, 0.62 * e, 1.3 * e, color)
	f.esfera(0.11 * e, Vector3(0, 1.9 * e, 0), luz(brillo), Vector3(1.0, 0.55, 1.0), 7)
	for k in 8:
		var a := k * 2.4
		var t := (0.17 + 0.095 * (k % 4)) * PI
		f.esfera((0.1 - 0.012 * (k % 3)) * e, Vector3(cos(a) * 0.8 * e * sin(t), (1.3 + 0.62 * cos(t)) * e, sin(a) * 0.8 * e * sin(t)),
			luz(brillo), Vector3(1.0, 0.55, 1.0), 6)
	fx.chispa(Vector3(0, 1.3 * e, 0), 2.3 * e, 0.4 + tono * 0.2, 2, tono)
	for k in esporas:
		var a := k * 2.4
		fx.chispa(Vector3(cos(a) * 0.55 * e, (1.45 + 0.12 * (k % 3)) * e, sin(a) * 0.55 * e), 0.15 * e, k * 0.137 + tono * 0.3, 1,
			tono if k % 3 != 0 else 0)
	return {"base": f, "fx": fx}


## Un árbol del bosque de hadas: tronco violáceo retorcido, la copa en flor (de dos colores), farolitos de luz
## colgando, brillitos y motas de luz que suben.
static func _arbol_magico(copa: Color, copa2: Color, tono: int) -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	f.cilindro(0.3, 0.52, 1.5, Vector3(0, 0.75, 0), TRONCO_M, Vector3(0, 0, 6), 10)
	f.cilindro(0.22, 0.3, 1.4, Vector3(-0.2, 2.1, 0), TRONCO_M.lightened(0.06), Vector3(0, 0, 12), 9)
	f.cilindro(0.1, 0.2, 1.3, Vector3(0.55, 2.5, 0.1), TRONCO_M.lightened(0.1), Vector3(0, 0, -42), 7)
	f.cilindro(0.1, 0.18, 1.2, Vector3(-0.85, 2.9, -0.1), TRONCO_M.lightened(0.1), Vector3(0, 0, 48), 7)
	for k in 4:
		var a := TAU * k / 4.0 + 0.5
		f.esfera(0.3, Vector3(cos(a) * 0.5, 0.08, sin(a) * 0.5), TRONCO_M.darkened(0.1), Vector3(1.3, 0.5, 1.3), 6)
	var copas := [Vector4(0, 4.1, 0, 1.45), Vector4(1.15, 3.5, 0.2, 1.0), Vector4(-1.3, 3.7, -0.2, 1.05),
		Vector4(0.3, 4.9, 0.1, 0.9), Vector4(-0.5, 4.6, 0.5, 0.8), Vector4(0.6, 3.9, -0.7, 0.85)]
	for k in copas.size():
		var c: Vector4 = copas[k]
		f.esfera(c.w, Vector3(c.x, c.y, c.z), copa if k % 2 == 0 else copa2, Vector3(1.0, 0.82, 1.0), 10)
	for k in 6:
		var a := k * 1.05 + 0.4
		var en := Vector3(cos(a) * 1.4, 2.7 + 0.22 * (k % 3), sin(a) * 1.15)
		f.cilindro(0.012, 0.012, 0.5, en + Vector3(0, 0.3, 0), BLANCO, Vector3.ZERO, 4)
		f.esfera(0.09, en, luz(LUCES[(tono + k) % 4]), Vector3(1.0, 1.25, 1.0), 6)
		fx.chispa(en, 0.6, k * 0.19, 2, (tono + k) % 4)
	for k in 6:
		fx.chispa(Vector3(cos(k * 2.4) * 1.35, 3.5 + 0.32 * (k % 4), sin(k * 2.4) * 1.25), 0.32, k * 0.17, 0, tono)
	for k in 5:
		fx.chispa(Vector3(cos(k * 1.9) * 1.1, 3.0, sin(k * 1.9) * 1.1), 0.13, k * 0.21, 1, (tono + k) % 4)
	return {"base": f, "fx": fx}


## Un manojo de cristales de luz saliendo de una piedra (`alto`: el más largo, en m; el alto es un obstáculo).
static func _cristales(tono: int, alto: float) -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	var c: Color = LUCES[tono]
	# por cristal: x, z, largo, radio, inclinación hacia adelante y de costado (grados)
	var datos := [[0.0, 0.0, 1.0, 0.2, 0.0, 0.0], [0.3, 0.08, 0.68, 0.15, 0.0, -24.0], [-0.3, 0.04, 0.6, 0.14, 0.0, 26.0],
		[0.05, 0.28, 0.46, 0.12, 26.0, 0.0], [-0.08, -0.26, 0.54, 0.13, -24.0, 8.0]]
	for d: Array in datos:
		var largo: float = d[2] * alto
		var r: float = d[3] * (0.75 + 0.25 * alto)
		var giro := Vector3(d[4], 0, d[5])
		var base := Vector3(d[0], 0.1, d[1])
		var eje := Basis.from_euler(giro * (PI / 180.0)) * Vector3.UP
		f.cilindro(r, r * 1.15, largo, base + eje * (largo * 0.5), luz(c.darkened(0.14)), giro, 6)
		f.cilindro(0.0, r, r * 1.9, base + eje * (largo + r * 0.95), luz(c.lightened(0.3)), giro, 6)
	f.esfera(0.5, Vector3(0, 0.0, 0), Color("8a7fc0"), Vector3(1.2, 0.34, 1.0), 8)
	fx.chispa(Vector3(0, 0.7 * alto, 0), 2.0 * alto, 0.3, 2, tono)
	for k in 4:
		fx.chispa(Vector3(cos(k * 2.4) * 0.3, (0.5 + 0.22 * k) * alto, sin(k * 2.4) * 0.3), 0.32, k * 0.23, 0, 0)
	return {"base": f, "fx": fx}


## Una flor de luz, alta, con su resplandor y sus motas.
static func _flor_magica(color: Color, tono: int) -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	f.cilindro(0.03, 0.045, 0.9, Vector3(0, 0.45, 0), Color("3fae9a"), Vector3(0, 0, 5), 6)
	for k in 6:
		var a := TAU * k / 6.0
		f.esfera(0.17, Vector3(cos(a) * 0.19, 0.98, sin(a) * 0.19), luz(color), Vector3(1.0, 0.55, 1.0), 7)
	f.esfera(0.11, Vector3(0, 1.04, 0), luz(Color("fff0a0")), Vector3.ONE, 7)
	for sx: float in [-1.0, 1.0]:
		f.esfera(0.22, Vector3(sx * 0.16, 0.22, 0), Color("4fc8b0"), Vector3(1.3, 0.3, 0.7), 6)
	fx.chispa(Vector3(0, 1.0, 0), 1.2, 0.2 + tono * 0.3, 2, tono)
	for k in 3:
		fx.chispa(Vector3(cos(k * 2.1) * 0.15, 1.1, sin(k * 2.1) * 0.15), 0.1, k * 0.31, 1, tono)
	return {"base": f, "fx": fx}


## Un aro de hadas: una ronda de honguitos de luz en el pasto, con motas que suben del medio.
static func _aro_hadas() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	for k in 9:
		var a := TAU * k / 9.0
		var en := Vector3(cos(a) * 0.55, 0.0, sin(a) * 0.55)
		f.cilindro(0.025, 0.035, 0.16, en + Vector3(0, 0.08, 0), Color("f3e8ff"), Vector3.ZERO, 5)
		f.esfera(0.09, en + Vector3(0, 0.19, 0), luz(LUCES[1 + k % 3]), Vector3(1.0, 0.6, 1.0), 6)
	fx.chispa(Vector3(0, 0.2, 0), 1.5, 0.5, 2, 1)
	for k in 6:
		fx.chispa(Vector3(cos(k * 2.4) * 0.3, 0.15, sin(k * 2.4) * 0.3), 0.1, k * 0.17, 1, 1 + k % 3)
	return {"base": f, "fx": fx}


## El farol de las hadas: un palo que se enrosca con un frasco de luz colgando.
static func _farol_hada() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	f.cilindro(0.04, 0.07, 1.9, Vector3(0, 0.95, 0), TRONCO_M, Vector3(0, 0, 4), 7)
	for k in 6:
		var a := PI * 0.5 - PI * 0.95 * k / 5.0
		f.esfera(0.05, Vector3(-0.07 + 0.3 - cos(a) * 0.3, 1.9 + sin(a) * 0.3, 0), TRONCO_M, Vector3.ONE, 6)
	f.cilindro(0.01, 0.01, 0.2, Vector3(0.5, 1.72, 0), BLANCO, Vector3.ZERO, 4)
	f.esfera(0.15, Vector3(0.5, 1.5, 0), luz(Color("d8ff9a")), Vector3(1.0, 1.2, 1.0), 8)
	f.cilindro(0.08, 0.1, 0.05, Vector3(0.5, 1.68, 0), TRONCO_M.lightened(0.2), Vector3.ZERO, 6)
	fx.chispa(Vector3(0.5, 1.5, 0), 1.3, 0.6, 2, 0)
	for k in 3:
		fx.chispa(Vector3(0.5, 1.55, 0), 0.09, k * 0.33, 1, 0)
	return {"base": f, "fx": fx}


## El tocón: con musgo, un dibujo de luz arriba y honguitos al pie (alto: deja lugar arriba).
static func _tocon_magico() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	f.cilindro(0.5, 0.62, 1.15, Vector3(0, 0.57, 0), TRONCO_M, Vector3.ZERO, 12)
	f.cilindro(0.46, 0.46, 0.04, Vector3(0, 1.16, 0), Color("e8d8ff"), Vector3.ZERO, 12)
	f.rosca(0.26, 0.035, Vector3(0, 1.18, 0), luz(LUCES[2]))
	f.esfera(0.08, Vector3(0, 1.2, 0), luz(LUCES[2]), Vector3(1.0, 0.4, 1.0), 6)
	f.rosca(0.56, 0.07, Vector3(0, 0.3, 0), Color("4fd8b0"))
	for k in 5:
		var a := TAU * k / 5.0 + 0.4
		f.cilindro(0.025, 0.03, 0.14, Vector3(cos(a) * 0.72, 0.07, sin(a) * 0.72), Color("f3e8ff"), Vector3.ZERO, 5)
		f.esfera(0.085, Vector3(cos(a) * 0.72, 0.17, sin(a) * 0.72), luz(LUCES[1 + k % 3]), Vector3(1.0, 0.6, 1.0), 6)
	fx.chispa(Vector3(0, 1.2, 0), 1.1, 0.3, 2, 2)
	for k in 4:
		fx.chispa(Vector3(cos(k * 2.4) * 0.2, 1.25, sin(k * 2.4) * 0.2), 0.1, k * 0.23, 1, 2)
	return {"base": f, "fx": fx}


## La piedra de las runas: lila, con musgo y marcas de luz (alta: deja lugar arriba).
static func _piedra_runas() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	f.esfera(0.62, Vector3(0, 0.5, 0), Color("9a90d0"), Vector3(1.0, 1.0, 0.9), 9)
	f.esfera(0.42, Vector3(0.3, 0.3, 0.2), Color("8a80c4"), Vector3.ONE, 8)
	f.esfera(0.5, Vector3(0, 0.95, 0), Color("4fd8b0"), Vector3(1.0, 0.3, 0.9), 8)
	for k in 5:
		var a := -0.9 + 0.45 * k
		f.esfera(0.07, Vector3(sin(a) * 0.5, 0.45 + 0.12 * cos(k * 2.0), cos(a) * 0.52), luz(LUCES[3]), Vector3(1.0, 1.6, 0.5), 6)
	fx.chispa(Vector3(0, 0.6, 0.5), 1.2, 0.7, 2, 3)
	return {"base": f, "fx": fx}


## El tronco caído, violáceo, con musgo y honguitos de luz encima (bajo: se salta).
static func _tronco_magico() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	f.cilindro(0.21, 0.23, 1.1, Vector3(0, 0.23, 0), TRONCO_M, Vector3(0, 0, 90), 10)
	f.cilindro(0.17, 0.17, 0.02, Vector3(0.56, 0.23, 0), Color("e8d8ff"), Vector3(0, 0, 90), 10)
	f.cilindro(0.17, 0.17, 0.02, Vector3(-0.56, 0.23, 0), Color("e8d8ff"), Vector3(0, 0, 90), 10)
	f.esfera(0.5, Vector3(0, 0.4, 0), Color("4fd8b0"), Vector3(1.0, 0.14, 0.36), 8)
	for k in 3:
		var x := -0.3 + 0.3 * k
		f.cilindro(0.02, 0.025, 0.08, Vector3(x, 0.5, 0.03), Color("f3e8ff"), Vector3.ZERO, 5)
		f.esfera(0.065, Vector3(x, 0.56, 0.03), luz(LUCES[1 + k]), Vector3(1.0, 0.6, 1.0), 6)
		fx.chispa(Vector3(x, 0.56, 0.03), 0.4, k * 0.3, 2, 1 + k)
	return {"base": f, "fx": fx}


# ---------------------------------------------------------------------------------------------- el fondo del mar

static func _cofre() -> Formas:
	var f := Formas.new()
	f.caja(Vector3(1.1, 0.7, 0.8), 0.06, Vector3(0, 0.35, 0), MADERA)
	f.cilindro(0.4, 0.4, 1.1, Vector3(0, 0.72, 0), MADERA_OSCURA, Vector3(0, 0, 90), 10)
	for sx: float in [-0.4, 0.0, 0.4]:
		f.caja(Vector3(0.1, 0.74, 0.84), 0.02, Vector3(sx, 0.36, 0), AMARILLO)
	f.caja(Vector3(0.2, 0.22, 0.08), 0.03, Vector3(0, 0.62, 0.42), luz(AMARILLO))
	for k in 5:
		f.esfera(0.09, Vector3(-0.3 + 0.15 * k, 1.12 + 0.04 * (k % 2), 0.1), luz(AMARILLO), Vector3(1.0, 0.5, 1.0), 6)
	return f


static func _coral(alto: float, color: Color) -> Formas:
	var f := Formas.new()
	f.cilindro(0.16, 0.26, alto * 0.5, Vector3(0, alto * 0.25, 0), color, Vector3.ZERO, 8)
	for k in 5:
		var a := TAU * k / 5.0
		var inclina := Vector3(sin(a) * 28.0, 0, -cos(a) * 28.0)
		var base := Vector3(cos(a) * 0.2, alto * 0.62, sin(a) * 0.2)
		f.cilindro(0.07, 0.12, alto * 0.62, base, color.lightened(0.06 * (k % 3)), inclina, 7)
		f.esfera(0.11, base + Vector3(cos(a) * 0.17, alto * 0.33, sin(a) * 0.17), color.lightened(0.2), Vector3.ONE, 6)
	return f


static func _ancla() -> Formas:
	var f := Formas.new()
	f.cilindro(0.08, 0.08, 1.3, Vector3(0, 0.85, 0), GRIS, Vector3(0, 0, 10), 8)
	f.rosca(0.17, 0.05, Vector3(-0.12, 1.6, 0), GRIS, Vector3(90, 0, 0))
	f.cilindro(0.06, 0.06, 0.7, Vector3(-0.07, 1.25, 0), GRIS, Vector3(0, 0, 100), 7)
	for sx: float in [-1.0, 1.0]:
		f.cilindro(0.06, 0.07, 0.6, Vector3(0.1 + sx * 0.32, 0.36, 0), GRIS.darkened(0.08), Vector3(0, 0, sx * 55.0 + 10.0), 7)
		f.cilindro(0.0, 0.12, 0.24, Vector3(0.1 + sx * 0.56, 0.6, 0), GRIS, Vector3(0, 0, sx * -20.0), 6)
	f.esfera(0.5, Vector3(0, 0.05, 0), Color("f3e3b4"), Vector3(1.2, 0.3, 1.0), 8)
	return f


## Una almeja gigante entreabierta con su perla (baja: se salta).
static func _almeja() -> Formas:
	var f := Formas.new()
	f.esfera(0.56, Vector3(0, 0.12, 0), LILA, Vector3(1.0, 0.36, 0.8), 12)
	f.esfera(0.56, Vector3(0, 0.36, -0.12), LILA.lightened(0.12), Vector3(1.0, 0.3, 0.8), 12)
	f.esfera(0.13, Vector3(0, 0.3, 0.2), luz(BLANCO), Vector3.ONE, 8)
	return f


## Un manojo de algas altas (se hamacan con la corriente).
static func _alga() -> Formas:
	var f := Formas.new()
	for k in 5:
		var a := TAU * k / 5.0
		var alto := 1.4 + 0.5 * (k % 3)
		f.esfera(0.5, Vector3(cos(a) * 0.16, alto * 0.5, sin(a) * 0.16), VERDE if k % 2 == 0 else VERDE_OSCURO, Vector3(0.22, alto, 0.1), 7)
	return f


static func _roca() -> Formas:
	var f := Formas.new()
	f.esfera(0.7, Vector3(0, 0.3, 0), Color("8fa3b8"), Vector3(1.2, 0.8, 1.0), 9)
	f.esfera(0.45, Vector3(0.55, 0.2, 0.2), Color("7f93a8"), Vector3.ONE, 8)
	f.esfera(0.16, Vector3(-0.2, 0.82, 0.2), ROSA_CLARO, Vector3(1.0, 0.5, 1.0), 6)
	return f


static func _estrella_mar() -> Formas:
	var f := Formas.new()
	f.silueta(Formas.estrella(0.36, 0.45), 0.1, Vector3(0, 0.06, 0), Color("ff9a6b"), Vector3(-90, 0, 0))
	f.esfera(0.1, Vector3(0, 0.12, 0), Color("ffc09a"), Vector3(1.0, 0.5, 1.0), 6)
	return f


static func _barco_hundido() -> Formas:
	var f := Formas.new()
	f.esfera(1.0, Vector3(0, 0.5, 0), MADERA_OSCURA, Vector3(2.4, 0.9, 0.9), 12)
	f.caja(Vector3(3.6, 0.2, 1.4), 0.05, Vector3(0, 1.1, 0), MADERA)
	f.cilindro(0.09, 0.11, 3.2, Vector3(0.2, 2.5, 0), MADERA_OSCURA, Vector3(0, 0, 14), 7)
	f.silueta(PackedVector2Array([Vector2(0.0, 1.9), Vector2(1.3, 2.1), Vector2(0.2, 3.7)]), 0.03, Vector3.ZERO, Color("e8dcc0"), Vector3(0, 0, 14))
	return f


## Un cardumen de pececitos (van flotando arriba).
static func _peces() -> Formas:
	var f := Formas.new()
	var colores := [AMARILLO, ROSA, TURQ, Color("ff9a6b")]
	for k in 5:
		var en := Vector3(-0.8 + 0.4 * k, 0.25 * sin(k * 2.1), 0.3 * cos(k * 1.7))
		f.esfera(0.16, en, colores[k % 4], Vector3(1.5, 1.0, 0.5), 8)
		f.cilindro(0.0, 0.11, 0.16, en + Vector3(-0.3, 0, 0), colores[k % 4].darkened(0.1), Vector3(0, 0, -90), 5)
	return f


## Un pez mirando hacia +x: el cuerpo, la cola, la aleta de arriba y los ojos.
static func _pez(f: Formas, en: Vector3, largo: float, color: Color, cola: Color) -> void:
	var r := largo * 0.33
	f.esfera(r, en, color, Vector3(1.5, 1.0, 0.5), 8)
	f.cilindro(0.0, r * 0.8, r * 0.9, en + Vector3(-r * 1.75, 0, 0), cola, Vector3(0, 0, -90), 5)
	f.esfera(r * 0.34, en + Vector3(0.1 * r, r * 0.85, 0), cola, Vector3(1.6, 1.0, 0.25), 5)
	for sz: float in [-1.0, 1.0]:
		f.esfera(r * 0.16, en + Vector3(r * 0.9, r * 0.2, sz * r * 0.4), BLANCO, Vector3.ONE, 5)
		f.esfera(r * 0.08, en + Vector3(r * 1.0, r * 0.2, sz * r * 0.47), Color("2a2550"), Vector3.ONE, 4)


## Un cardumen de pececitos de dos colores (nada de un lado al otro por arriba del camino).
static func _cardumen(a: Color, b: Color) -> Dictionary:
	var f := Formas.new()
	for k in 9:
		var en := Vector3(-1.2 + 0.3 * k + 0.2 * sin(k * 1.3), 0.35 * sin(k * 2.1), 0.5 * cos(k * 1.7))
		_pez(f, en, 0.42, a if k % 2 == 0 else b, (b if k % 2 == 0 else a).darkened(0.05))
	return {"nada": f}


## Un pez grande con sus rayas.
static func _pez_grande(color: Color, raya: Color, cola: Color) -> Dictionary:
	var f := Formas.new()
	_pez(f, Vector3.ZERO, 1.1, color, cola)
	for k in 3:
		var alto := 0.375 if k == 1 else 0.315
		f.esfera(alto, Vector3(-0.3 + 0.3 * k, 0, 0), raya, Vector3(0.14, 1.0, 0.53), 8)
	for sz: float in [-1.0, 1.0]:
		f.esfera(0.16, Vector3(0.05, -0.12, sz * 0.2), cola, Vector3(1.3, 0.8, 0.3), 5)
	return {"nada": f}


static func _mantarraya() -> Dictionary:
	var f := Formas.new()
	var lomo := Color("6f8fd8")
	f.esfera(0.9, Vector3.ZERO, lomo, Vector3(1.0, 0.13, 1.5), 10)
	f.esfera(0.85, Vector3(0, -0.04, 0), Color("e6f0ff"), Vector3(0.9, 0.1, 1.35), 8)
	f.cilindro(0.01, 0.04, 1.6, Vector3(-1.6, 0, 0), lomo.darkened(0.08), Vector3(0, 0, 90), 5)
	for sz: float in [-1.0, 1.0]:
		f.esfera(0.06, Vector3(0.7, 0.08, sz * 0.25), Color("2a2550"), Vector3.ONE, 5)
		f.esfera(0.16, Vector3(0.88, 0, sz * 0.3), lomo, Vector3(1.6, 0.4, 0.5), 6)
		f.esfera(0.12, Vector3(-0.2, 0.1, sz * 0.7), lomo.lightened(0.18), Vector3(1.0, 0.2, 1.0), 5)
	return {"nada": f}


static func _tortuga() -> Dictionary:
	var f := Formas.new()
	var piel := Color("8fd8a8")
	f.esfera(0.55, Vector3.ZERO, Color("4fb890"), Vector3(1.25, 0.55, 1.0), 10)
	f.esfera(0.5, Vector3(0, -0.08, 0), Color("f3e3b4"), Vector3(1.2, 0.4, 0.95), 8)
	for k in 5:
		f.esfera(0.15, Vector3(-0.36 + 0.36 * (k % 3), 0.24 - 0.02 * (k % 2), 0.22 * (1 if k < 3 else -1) * (k % 2 + 0.3)), Color("3f9a78"), Vector3(1.0, 0.3, 1.0), 6)
	f.esfera(0.2, Vector3(0.85, 0.05, 0), piel, Vector3(1.2, 0.9, 0.9), 8)
	for sz: float in [-1.0, 1.0]:
		f.esfera(0.04, Vector3(0.98, 0.1, sz * 0.13), Color("2a2550"), Vector3.ONE, 5)
		f.esfera(0.3, Vector3(0.35, -0.05, sz * 0.68), piel, Vector3(0.7, 0.14, 1.4), 7)
		f.esfera(0.2, Vector3(-0.6, -0.05, sz * 0.42), piel, Vector3(0.9, 0.14, 0.8), 6)
	return {"nada": f}


## La ballena que pasa a lo lejos.
static func _ballena() -> Dictionary:
	var f := Formas.new()
	var azul := Color("5f8fe0")
	f.esfera(1.0, Vector3.ZERO, azul, Vector3(3.0, 1.15, 1.1), 12)
	f.esfera(0.95, Vector3(0.3, -0.25, 0), Color("dfeaff"), Vector3(2.6, 0.9, 1.0), 10)
	f.cilindro(0.2, 0.75, 2.0, Vector3(-3.4, 0.1, 0), azul, Vector3(0, 0, 90), 9)
	for sz: float in [-1.0, 1.0]:
		f.esfera(0.6, Vector3(-4.5, 0.15, sz * 0.55), azul.darkened(0.06), Vector3(1.0, 0.16, 1.2), 7)
		f.esfera(0.5, Vector3(0.8, -0.6, sz * 1.0), azul.darkened(0.06), Vector3(1.3, 0.15, 0.6), 7)
		f.esfera(0.09, Vector3(2.2, 0.1, sz * 0.75), Color("2a2550"), Vector3.ONE, 6)
	return {"nada": f}


## Una medusa de luz (sube y baja latiendo; los tentáculos cuelgan por debajo de su centro).
static func _medusa(color: Color) -> Dictionary:
	var f := Formas.new()
	_sombrero(f, 0.45, 0.42, 0.0, luz(color))
	f.esfera(0.24, Vector3(0, 0.1, 0), luz(BLANCO), Vector3(1.0, 0.7, 1.0), 7)
	f.rosca(0.42, 0.045, Vector3(0, -0.09, 0), luz(color.lightened(0.3)))
	for k in 7:
		var a := TAU * k / 7.0
		var largo := 0.7 + 0.25 * (k % 3)
		f.cilindro(0.03, 0.012, largo, Vector3(cos(a) * 0.3, -0.09 - largo / 2.0, sin(a) * 0.3), luz(color.lightened(0.2)), Vector3.ZERO, 4)
	for k in 3:
		f.esfera(0.1 - 0.02 * k, Vector3(0.05 * sin(k * 2.0), -0.2 - 0.2 * k, 0.05 * cos(k * 2.0)), luz(BLANCO), Vector3(1.0, 1.4, 1.0), 6)
	return {"flota": f}


## Una anémona: el pie quieto y los tentáculos, con la punta de luz, hamacándose.
static func _anemona(color: Color, punta: Color) -> Dictionary:
	var pie := Formas.new()
	var brazos := Formas.new()
	pie.esfera(0.32, Vector3(0, 0.2, 0), color.darkened(0.15), Vector3(1.0, 0.8, 1.0), 9)
	for k in 11:
		var a := k * 2.4
		var r := 0.07 + 0.016 * k
		var inclina := Vector3(sin(a) * 16.0, 0, -cos(a) * 16.0)
		brazos.cilindro(0.035, 0.055, 0.5, Vector3(cos(a) * (r + 0.07), 0.62, sin(a) * (r + 0.07)), color, inclina, 6)
		brazos.esfera(0.06, Vector3(cos(a) * (r + 0.14), 0.9, sin(a) * (r + 0.14)), luz(punta), Vector3.ONE, 6)
	return {"base": pie, "mece": brazos}


static func _coral_cerebro(color: Color) -> Formas:
	var f := Formas.new()
	f.esfera(0.55, Vector3(0, 0.3, 0), color, Vector3(1.0, 0.8, 1.0), 10)
	for k in 10:
		var a := k * 2.4
		var t := 0.25 + 0.13 * (k % 4)
		f.esfera(0.2, Vector3(cos(a) * 0.5 * sin(t * PI * 0.5 + 0.4), 0.3 + 0.4 * cos(t * PI * 0.5 + 0.4), sin(a) * 0.5 * sin(t * PI * 0.5 + 0.4)),
			color.lightened(0.07 * (k % 3)), Vector3.ONE, 7)
	return f


## Un manojo de corales de tubo.
static func _coral_tubos(color: Color) -> Formas:
	var f := Formas.new()
	for k in 7:
		var a := k * 2.4
		var r := 0.08 + 0.06 * k
		var alto := 0.95 - 0.08 * k
		var giro := Vector3(sin(a) * 9.0, 0, -cos(a) * 9.0)
		var eje := Basis.from_euler(giro * (PI / 180.0)) * Vector3.UP
		var pie := Vector3(cos(a) * r, 0, sin(a) * r)
		f.cilindro(0.12, 0.09, alto, pie + eje * (alto * 0.5), color.lightened(0.06 * (k % 3)), giro, 8)
		f.cilindro(0.09, 0.09, 0.02, pie + eje * (alto + 0.005), color.darkened(0.4), giro, 8)
	return f


## Un abanico de mar (se hamaca con la corriente).
static func _abanico(color: Color) -> Dictionary:
	var f := Formas.new()
	var pts := PackedVector2Array([Vector2(0.05, 0.0), Vector2(0.05, 0.3)])
	for j in 13:
		var a := deg_to_rad(15.0 + 150.0 * j / 12.0)
		var r := 0.85 + 0.08 * (j % 2)
		pts.append(Vector2(cos(a) * r, 0.38 + sin(a) * r))
	pts.append(Vector2(-0.05, 0.3))
	pts.append(Vector2(-0.05, 0.0))
	f.silueta(pts, 0.05, Vector3.ZERO, color)
	for j in 5:
		var a := deg_to_rad(30.0 + 30.0 * j)
		f.cilindro(0.016, 0.022, 0.75, Vector3(cos(a) * 0.4, 0.38 + sin(a) * 0.4, 0), color.lightened(0.3), Vector3(0, 0, rad_to_deg(a) - 90.0), 4)
	return {"mece": f}


static func _caracola() -> Formas:
	var f := Formas.new()
	for k in 6:
		var t := k / 5.0
		var r := 0.3 * (1.0 - 0.72 * t)
		f.esfera(r, Vector3(-0.25 + 0.62 * t, r * 0.95 + 0.02, 0.0), Color("ffe6d0") if k % 2 == 0 else Color("ffb8c8"), Vector3.ONE, 8)
	f.cilindro(0.0, 0.06, 0.2, Vector3(0.47, 0.1, 0), Color("ffb8c8"), Vector3(0, 0, -90), 6)
	f.esfera(0.2, Vector3(-0.3, 0.2, 0.18), Color("ff9ab8"), Vector3(0.9, 0.8, 0.5), 7)
	return f


## Una almeja abierta de par en par con su perla, que da luz.
static func _perla() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	f.esfera(0.5, Vector3(0, 0.1, 0), LILA, Vector3(1.0, 0.34, 0.85), 10)
	f.esfera(0.5, Vector3(0, 0.5, -0.32), LILA.lightened(0.12), Vector3(1.0, 0.85, 0.3), 10)
	f.esfera(0.45, Vector3(0, 0.16, 0), ROSA_CLARO, Vector3(0.9, 0.25, 0.75), 8)
	f.esfera(0.16, Vector3(0, 0.36, 0.05), luz(BLANCO), Vector3.ONE, 9)
	fx.chispa(Vector3(0, 0.36, 0.05), 1.2, 0.4, 2, 2)
	fx.chispa(Vector3(0.12, 0.5, 0.12), 0.32, 0.2, 0, 0)
	return {"base": f, "fx": fx}


## Una columna de las ruinas (entera o rota, con un pedazo caído).
static func _columna(rota: bool) -> Formas:
	var f := Formas.new()
	var marmol := Color("ece4fa")
	var alto := 1.5 if rota else 2.8
	f.caja(Vector3(0.8, 0.22, 0.8), 0.04, Vector3(0, 0.11, 0), marmol.darkened(0.06))
	f.cilindro(0.26, 0.3, alto, Vector3(0, 0.22 + alto / 2.0, 0), marmol, Vector3.ZERO, 12)
	for k in 6:
		var a := TAU * k / 6.0
		f.cilindro(0.035, 0.04, alto * 0.92, Vector3(cos(a) * 0.265, 0.22 + alto / 2.0, sin(a) * 0.265), marmol.darkened(0.12), Vector3.ZERO, 5)
	if rota:
		f.cilindro(0.26, 0.26, 1.1, Vector3(0.95, 0.26, 0.3), marmol.darkened(0.04), Vector3(90, 30, 0), 12)
		f.esfera(0.3, Vector3(0, 0.22 + alto, 0), VERDE, Vector3(1.0, 0.3, 1.0), 7)
	else:
		f.caja(Vector3(0.8, 0.2, 0.8), 0.04, Vector3(0, 0.32 + alto, 0), marmol.darkened(0.06))
	f.rosca(0.31, 0.045, Vector3(0, 0.9, 0), TURQ)
	return f


## Un ánfora medio enterrada en la arena (alta: se esquiva).
static func _anfora() -> Formas:
	var f := Formas.new()
	var barro := Color("e58f62")
	f.esfera(0.5, Vector3(0, 0.0, 0), Color("f3e3b4"), Vector3(1.2, 0.25, 1.0), 8)
	f.cilindro(0.2, 0.3, 0.14, Vector3(0, 0.07, 0), barro.darkened(0.1), Vector3.ZERO, 10)
	f.esfera(0.42, Vector3(0, 0.62, 0), barro, Vector3(1.0, 1.3, 1.0), 12)
	f.rosca(0.42, 0.035, Vector3(0, 0.75, 0), Color("fff0c6"))
	f.rosca(0.38, 0.03, Vector3(0, 0.95, 0), TURQ)
	f.cilindro(0.16, 0.2, 0.4, Vector3(0, 1.25, 0), barro.lightened(0.06), Vector3.ZERO, 10)
	f.rosca(0.2, 0.05, Vector3(0, 1.46, 0), barro.lightened(0.12))
	for sx: float in [-1.0, 1.0]:
		f.rosca(0.14, 0.035, Vector3(sx * 0.3, 1.12, 0), barro.darkened(0.08), Vector3(90, 0, 0))
	f.esfera(0.3, Vector3(0.3, 0.3, 0.3), VERDE, Vector3(0.25, 1.6, 0.12), 6)
	return f


## Una chimenea de burbujas en la arena.
static func _burbujero() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	f.cilindro(0.14, 0.42, 0.4, Vector3(0, 0.2, 0), Color("8fa3b8"), Vector3.ZERO, 8)
	f.cilindro(0.1, 0.1, 0.02, Vector3(0, 0.405, 0), Color("4a5a78"), Vector3.ZERO, 8)
	for k in 10:
		fx.chispa(Vector3(cos(k * 2.4) * 0.06, 0.45, sin(k * 2.4) * 0.06), 0.11 + 0.04 * (k % 3), k * 0.097, 1, 0)
	return {"base": f, "fx": fx}


static func _pulpo(color: Color) -> Formas:
	var f := Formas.new()
	f.esfera(0.42, Vector3(0, 0.62, 0), color, Vector3(1.0, 1.15, 1.0), 12)
	for sx: float in [-1.0, 1.0]:
		f.esfera(0.1, Vector3(sx * 0.17, 0.62, 0.36), BLANCO, Vector3.ONE, 7)
		f.esfera(0.05, Vector3(sx * 0.17, 0.62, 0.44), Color("2a2550"), Vector3.ONE, 6)
		f.esfera(0.07, Vector3(sx * 0.3, 0.48, 0.32), ROSA_CLARO, Vector3(1.0, 0.6, 0.5), 5)
	f.esfera(0.05, Vector3(0, 0.46, 0.41), color.darkened(0.3), Vector3(1.6, 0.6, 1.0), 5)
	for k in 7:
		var a := TAU * k / 7.0 + 0.2
		for j in 5:
			var t := j / 4.0
			var r := 0.3 + 0.55 * t
			var y := 0.26 * (1.0 - t) * (1.0 - t) + 0.07 + (0.12 if j == 4 else 0.0)
			f.esfera(0.13 - 0.018 * j, Vector3(cos(a + 0.25 * t) * r, y, sin(a + 0.25 * t) * r), color.lightened(0.04 * j), Vector3.ONE, 6)
	return f


## El cofre del tesoro abierto: el oro da luz y brilla.
static func _cofre_abierto() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	f.caja(Vector3(1.1, 0.7, 0.8), 0.06, Vector3(0, 0.35, 0), MADERA)
	for sx: float in [-0.4, 0.0, 0.4]:
		f.caja(Vector3(0.1, 0.74, 0.84), 0.02, Vector3(sx, 0.36, 0), AMARILLO)
	f.cilindro(0.4, 0.4, 1.1, Vector3(0, 0.95, -0.55), MADERA_OSCURA, Vector3(0, 0, 90), 10)
	f.esfera(0.5, Vector3(0, 0.66, 0), luz(Color("ffe08a")), Vector3(1.0, 0.35, 0.7), 8)
	for k in 5:
		f.esfera(0.08, Vector3(-0.32 + 0.16 * k, 0.84 + 0.03 * (k % 2), 0.1), luz([BLANCO, ROSA_CLARO, Color("a0f0ff")][k % 3]), Vector3.ONE, 6)
		fx.chispa(Vector3(-0.36 + 0.18 * k, 0.95 + 0.1 * (k % 2), 0.15), 0.34, k * 0.21, 0, 3)
	fx.chispa(Vector3(0, 0.8, 0), 2.0, 0.1, 2, 3)
	return {"base": f, "fx": fx}


## Un rayo de luz que baja desde la superficie.
static func _rayo() -> Dictionary:
	return {"haz": Formas.new().haz(Vector3(-1.4, 9.5, 0), Vector3(0.9, 0.0, 0), 0.45, 1.5, Color(0.7, 1.0, 0.95), 8)}


# ------------------------------------------------------------------------------------------------ el show de noche

static func _parlantes(cuantos: int) -> Formas:
	var f := Formas.new()
	for k in cuantos:
		var y := 0.45 + 0.9 * k
		f.caja(Vector3(1.0, 0.88, 0.8), 0.06, Vector3(0, y, 0), NOCHE.lightened(0.12))
		f.cilindro(0.3, 0.3, 0.05, Vector3(0, y - 0.05, 0.41), Color("3d2f7a"), Vector3(90, 0, 0), 14)
		f.cilindro(0.17, 0.17, 0.06, Vector3(0, y - 0.05, 0.42), luz(ROSA if k % 2 == 0 else TURQ), Vector3(90, 0, 0), 12)
		f.cilindro(0.09, 0.09, 0.05, Vector3(0.3, y + 0.28, 0.41), luz(BLANCO), Vector3(90, 0, 0), 8)
	return f


## Un cubo de luz (deja lugar arriba).
static func _cubo_luz() -> Formas:
	var f := Formas.new()
	f.caja(Vector3(1.05, 1.05, 1.05), 0.1, Vector3(0, 0.53, 0), NOCHE.lightened(0.1))
	f.caja(Vector3(0.8, 0.8, 1.09), 0.05, Vector3(0, 0.53, 0), luz(LILA))
	f.caja(Vector3(1.09, 0.8, 0.8), 0.05, Vector3(0, 0.53, 0), luz(ROSA))
	f.silueta(Formas.estrella(0.26), 0.05, Vector3(0, 0.53, 0.56), luz(BLANCO))
	return f


## Un foco de pie apuntando al cielo, con su haz de luz.
static func _foco(alto: float, tono: int) -> Dictionary:
	var f := Formas.new()
	var haces := Formas.new()
	var fx := Formas.new()
	var boca := Vector3(0.05, alto + 0.36, 0.1)
	haces.haz(boca, boca + Vector3(1.2, 7.0, 2.4), 0.22, 1.3, NEON[tono], 10)
	fx.chispa(boca, 1.1, 0.3 + tono * 0.2, 2, tono)
	f.cilindro(0.05, 0.3, 0.14, Vector3(0, 0.07, 0), NOCHE.lightened(0.2), Vector3.ZERO, 8)
	f.cilindro(0.04, 0.04, alto, Vector3(0, alto / 2.0, 0), NOCHE.lightened(0.25), Vector3.ZERO, 6)
	f.cilindro(0.28, 0.2, 0.42, Vector3(0, alto + 0.15, 0), NOCHE.lightened(0.3), Vector3(25, 0, 12), 10)
	f.cilindro(0.26, 0.26, 0.04, boca, luz(NEON[tono]), Vector3(25, 0, 12), 10)
	f.cilindro(0.5, 0.36, 0.5, Vector3(0, 0.25, 0), NOCHE.lightened(0.15), Vector3.ZERO, 8)
	return {"base": f, "haz": haces, "fx": fx}


## La valla de cordón de terciopelo entre dos postes dorados (baja: se salta).
static func _cordon() -> Formas:
	var f := Formas.new()
	for sx: float in [-1.0, 1.0]:
		f.cilindro(0.045, 0.05, 0.6, Vector3(sx * 0.5, 0.3, 0), AMARILLO, Vector3.ZERO, 8)
		f.esfera(0.085, Vector3(sx * 0.5, 0.64, 0), luz(AMARILLO), Vector3.ONE, 8)
		f.cilindro(0.16, 0.2, 0.06, Vector3(sx * 0.5, 0.03, 0), AMARILLO.darkened(0.15), Vector3.ZERO, 8)
	for k in 5:
		var t := k / 4.0
		f.esfera(0.075, Vector3(-0.5 + t, 0.52 - 0.14 * sin(t * PI), 0), ROSA, Vector3(2.0, 1.0, 1.0), 7)
	return f


static func _estrella_neon() -> Formas:
	var f := Formas.new()
	f.cilindro(0.03, 0.04, 1.1, Vector3(0, 0.55, 0), NOCHE.lightened(0.25), Vector3.ZERO, 6)
	f.silueta(Formas.estrella(0.55), 0.1, Vector3(0, 1.6, 0), luz(ROSA))
	f.silueta(Formas.estrella(0.36), 0.14, Vector3(0, 1.6, 0), luz(Color("fff3c9")))
	return f


## Una torre de andamios con luces de colores.
static func _torre_luces() -> Dictionary:
	var f := Formas.new()
	var haces := Formas.new()
	var fx := Formas.new()
	f.caja(Vector3(0.6, 0.35, 0.6), 0.05, Vector3(0, 4.6, 0), NOCHE.lightened(0.35))
	haces.haz(Vector3(-0.2, 4.7, 0), Vector3(-3.0, 12.5, 1.5), 0.2, 1.7, NEON[1], 10)
	haces.haz(Vector3(0.2, 4.7, 0), Vector3(3.2, 12.5, -1.0), 0.2, 1.7, NEON[2], 10)
	for sx: float in [-1.0, 1.0]:
		for sz: float in [-1.0, 1.0]:
			f.cilindro(0.05, 0.05, 4.4, Vector3(sx * 0.5, 2.2, sz * 0.5), NOCHE.lightened(0.3), Vector3.ZERO, 5)
	var colores := [ROSA, TURQ, AMARILLO, LILA]
	for k in 4:
		f.caja(Vector3(1.1, 0.07, 1.1), 0.0, Vector3(0, 1.1 * (k + 1), 0), NOCHE.lightened(0.3))
		f.esfera(0.2, Vector3(0, 1.1 * (k + 1) - 0.22, 0.5), luz(colores[k]), Vector3.ONE, 8)
		fx.chispa(Vector3(0, 1.1 * (k + 1) - 0.22, 0.55), 1.0, k * 0.21, 2, k % 4)
	return {"base": f, "haz": haces, "fx": fx}


static func _pantalla() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	f.caja(Vector3(3.4, 2.2, 0.2), 0.05, Vector3(0, 2.4, 0), NOCHE.lightened(0.15))
	f.caja(Vector3(3.1, 1.9, 0.22), 0.03, Vector3(0, 2.4, 0.02), luz(Color("4a34a8")))
	f.silueta(Formas.corazon(0.5), 0.05, Vector3(0, 2.7, 0.14), luz(NEON[1]))
	f.silueta(Formas.corazon(0.28), 0.07, Vector3(0, 2.73, 0.14), luz(NEON[0]))
	for k in 9:
		var h := 0.18 + 0.42 * absf(sin(k * 1.7))
		f.caja(Vector3(0.22, h, 0.05), 0.02, Vector3(-1.2 + 0.3 * k, 1.58 + h / 2.0, 0.14), luz(NEON[1 + k % 3]))
	for sx: float in [-1.0, 1.0]:
		f.silueta(Formas.estrella(0.2), 0.05, Vector3(sx * 1.12, 2.95, 0.14), luz(NEON[0]))
		f.cilindro(0.07, 0.09, 1.3, Vector3(sx * 1.3, 0.65, 0), NOCHE.lightened(0.25), Vector3.ZERO, 6)
		fx.chispa(Vector3(sx * 1.12, 2.95, 0.2), 0.4, 0.3 + sx * 0.2, 0, 0)
	fx.chispa(Vector3(0, 2.4, 0.3), 3.6, 0.2, 2, 3)
	fx.chispa(Vector3(0, 2.7, 0.3), 1.6, 0.6, 2, 1)
	return {"base": f, "fx": fx}


## Una tribuna con el público: siluetas con lucecitas en alto.
static func _publico() -> Dictionary:
	var f := Formas.new()
	var brazos := Formas.new()
	f.caja(Vector3(4.2, 0.5, 1.8), 0.05, Vector3(0, 0.25, 0), NOCHE.lightened(0.1))
	f.caja(Vector3(4.2, 0.5, 0.9), 0.05, Vector3(0, 0.75, -0.45), NOCHE.lightened(0.14))
	f.caja(Vector3(4.2, 0.06, 0.08), 0.02, Vector3(0, 0.5, 0.9), luz(NEON[3]))
	var gente := [Color("3a2d70"), Color("4a3590"), Color("5a3a8a")]
	for fila in 2:
		for k in 9:
			var x := -1.8 + 0.45 * k + 0.2 * fila
			var y0 := 0.5 + 0.5 * fila
			var z := 0.4 - 0.85 * fila
			var alto := 0.85 + 0.12 * ((k * 7 + fila * 3) % 3)
			var tono: Color = gente[(k + fila) % 3]
			f.esfera(0.2, Vector3(x, y0 + alto * 0.5, z), tono, Vector3(1.0, alto * 2.4, 0.8), 7)
			f.esfera(0.15, Vector3(x, y0 + alto + 0.1, z), tono.lightened(0.08), Vector3.ONE, 7)
			if (k + fila) % 2 == 0:
				brazos.cilindro(0.035, 0.04, 0.4, Vector3(x + 0.17, y0 + alto + 0.12, z), tono, Vector3(0, 0, -18), 5)
				brazos.cilindro(0.03, 0.03, 0.34, Vector3(x + 0.26, y0 + alto + 0.47, z), luz(NEON[(k + fila) % 4]), Vector3(0, 0, -18), 5)
	return {"base": f, "mece": brazos}


## Una pieza con un resplandor en ese punto.
static func _con_halo(f: Formas, en: Vector3, lado: float, tono: int) -> Dictionary:
	var fx := Formas.new()
	fx.chispa(en, lado, 0.3 + tono * 0.2, 2, tono)
	return {"base": f, "fx": fx}


## Una bola de espejos de radio `r` en `en`, con sus brillitos.
static func _espejos(f: Formas, fx: Formas, en: Vector3, r: float) -> void:
	var bola := SphereMesh.new()
	bola.radius = r
	bola.height = r * 2.0
	bola.radial_segments = 12
	bola.rings = 6
	var caras := [Color("e8e6ff"), Color("b9b0f0"), luz(Color("ffffff")), Color("d0c8ff")]
	f.pintada(bola, Transform3D(Basis.IDENTITY, en), func(c: Vector3) -> Color:
		return caras[(int(floor(atan2(c.x, c.z) / TAU * 12.0 + 12.0)) + int(floor((c.y + r) / (r * 2.0) * 6.0))) % 4])
	fx.chispa(en, r * 4.4, 0.4, 2, 0)
	for k in 8:
		var a := k * 2.4
		fx.chispa(en + Vector3(cos(a) * r * 1.5, r * 1.2 * sin(k * 1.3), sin(a) * r * 1.5), r * 0.9, k * 0.13, 0, k % 4)


## La bola de espejos sobre su pie.
static func _bola_espejos() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	f.cilindro(0.24, 0.3, 0.08, Vector3(0, 0.04, 0), NOCHE.lightened(0.25), Vector3.ZERO, 10)
	f.cilindro(0.03, 0.04, 1.5, Vector3(0, 0.75, 0), Color("c8c0e8"), Vector3.ZERO, 6)
	_espejos(f, fx, Vector3(0, 1.95, 0), 0.45)
	return {"base": f, "fx": fx}


## Un cartel de neón sobre su pie: "corazon", "estrella", "nota" o "rayo".
static func _neon(forma: String, tono: int) -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	var c: Color = NEON[tono]
	var centro := Vector3(0, 1.75, 0)
	f.cilindro(0.2, 0.26, 0.08, Vector3(0, 0.04, 0), NOCHE.lightened(0.2), Vector3.ZERO, 8)
	f.cilindro(0.035, 0.045, 1.2, Vector3(0, 0.6, 0), NOCHE.lightened(0.25), Vector3.ZERO, 6)
	match forma:
		"corazon":
			f.silueta(Formas.corazon(0.55), 0.1, centro, luz(c))
			f.silueta(Formas.corazon(0.34), 0.14, centro + Vector3(0, 0.02, 0), luz(NEON[0]))
		"estrella":
			f.silueta(Formas.estrella(0.6), 0.1, centro, luz(NEON[1]))
			f.silueta(Formas.estrella(0.38), 0.14, centro, luz(c))
		"nota":
			f.esfera(0.22, centro + Vector3(-0.15, -0.35, 0), luz(c), Vector3(1.2, 0.85, 0.6), 8)
			f.caja(Vector3(0.08, 0.9, 0.08), 0.02, centro + Vector3(0.07, 0.1, 0), luz(c))
			f.caja(Vector3(0.4, 0.16, 0.08), 0.03, centro + Vector3(0.25, 0.48, 0), luz(c), Vector3(0, 0, -20))
			f.caja(Vector3(0.4, 0.12, 0.08), 0.03, centro + Vector3(0.25, 0.24, 0), luz(NEON[0]), Vector3(0, 0, -20))
		"rayo":
			f.silueta(PackedVector2Array([Vector2(0.15, 0.65), Vector2(-0.3, 0.02), Vector2(-0.02, 0.02), Vector2(-0.15, -0.65),
				Vector2(0.32, 0.0), Vector2(0.04, 0.0)]), 0.1, centro, luz(c))
	fx.chispa(centro, 2.0, 0.2 + tono * 0.23, 2, tono)
	fx.chispa(centro + Vector3(0.4, 0.4, 0.1), 0.32, 0.6, 0, 0)
	return {"base": f, "fx": fx}


## Un chispero: una fuente de chispas al costado de la pasarela.
static func _chispero() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	f.cilindro(0.1, 0.14, 0.22, Vector3(0, 0.11, 0), NOCHE.lightened(0.3), Vector3.ZERO, 8)
	f.cilindro(0.08, 0.08, 0.02, Vector3(0, 0.225, 0), luz(NEON[0]), Vector3.ZERO, 8)
	for k in 16:
		fx.chispa(Vector3(cos(k * 2.4) * 0.04, 0.25, sin(k * 2.4) * 0.04), 0.09 + 0.03 * (k % 3), k * 0.071, 1, 0 if k % 3 != 0 else 1)
	fx.chispa(Vector3(0, 0.4, 0), 1.0, 0.5, 2, 0)
	return {"base": f, "fx": fx}


## Un ramo de globos atado a su pesita.
static func _globos() -> Formas:
	var f := Formas.new()
	var colores := [ROSA, AMARILLO, LILA, TURQ, BLANCO]
	f.caja(Vector3(0.25, 0.2, 0.25), 0.04, Vector3(0, 0.1, 0), ROSA)
	for k in 5:
		var a := k * 2.4
		var en := Vector3(cos(a) * 0.3, 1.5 + 0.22 * (k % 3), sin(a) * 0.3)
		f.esfera(0.24, en, colores[k], Vector3(1.0, 1.2, 1.0), 9)
		f.esfera(0.05, en + Vector3(-0.08, 0.14, 0.17), BLANCO, Vector3.ONE, 4)
		f.cilindro(0.008, 0.008, en.y - 0.4, Vector3(en.x * 0.6, (en.y - 0.4) / 2.0 + 0.15, en.z * 0.6), BLANCO, Vector3.ZERO, 4)
	f.silueta(Formas.estrella(0.3), 0.14, Vector3(0, 2.25, 0), AMARILLO)
	return f


## El micrófono gigante de la estrella pop (alto: se esquiva).
static func _microfono() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	f.cilindro(0.34, 0.4, 0.1, Vector3(0, 0.05, 0), NOCHE.lightened(0.25), Vector3.ZERO, 12)
	f.cilindro(0.045, 0.05, 1.0, Vector3(0, 0.6, 0), Color("c8c0e8"), Vector3.ZERO, 7)
	f.cilindro(0.17, 0.1, 0.44, Vector3(0, 1.24, 0), ROSA, Vector3.ZERO, 10)
	f.rosca(0.2, 0.045, Vector3(0, 1.48, 0), AMARILLO)
	var cabeza := SphereMesh.new()
	cabeza.radius = 0.32
	cabeza.height = 0.64
	cabeza.radial_segments = 12
	cabeza.rings = 6
	var caras := [ROSA_CLARO, ROSA, luz(Color("ffd0ea")), Color("ffc0e0")]
	f.pintada(cabeza, Transform3D(Basis.IDENTITY, Vector3(0, 1.76, 0)), func(c: Vector3) -> Color:
		return caras[(int(floor(atan2(c.x, c.z) / TAU * 12.0 + 12.0)) + int(floor((c.y + 0.32) / 0.64 * 6.0))) % 4])
	fx.chispa(Vector3(0, 1.76, 0), 1.5, 0.3, 2, 1)
	for k in 4:
		fx.chispa(Vector3(cos(k * 2.4) * 0.4, 1.7 + 0.15 * k, sin(k * 2.4) * 0.4), 0.3, k * 0.23, 0, 0)
	return {"base": f, "fx": fx}


## Un arco de luces de lado a lado de la pasarela, con reflectores y una bola de espejos colgando en el medio.
static func _arco_luces() -> Dictionary:
	var f := Formas.new()
	var haces := Formas.new()
	var fx := Formas.new()
	var fierro := NOCHE.lightened(0.3)
	for sx: float in [-1.0, 1.0]:
		f.caja(Vector3(0.7, 0.2, 0.7), 0.04, Vector3(sx * 2.8, 0.1, 0), fierro)
		f.caja(Vector3(0.3, 4.4, 0.3), 0.03, Vector3(sx * 2.8, 2.2, 0), fierro)
		f.cilindro(0.045, 0.045, 4.2, Vector3(sx * 2.8, 2.2, 0.17), luz(NEON[1] if sx < 0.0 else NEON[2]), Vector3.ZERO, 6)
		haces.haz(Vector3(sx * 2.8, 4.6, 0), Vector3(sx * 5.4, 11.5, -2.0), 0.2, 1.6, NEON[1] if sx < 0.0 else NEON[2], 10)
	f.caja(Vector3(5.9, 0.3, 0.3), 0.03, Vector3(0, 4.45, 0), fierro)
	for k in 7:
		var x := -2.1 + 0.7 * k
		f.esfera(0.13, Vector3(x, 4.2, 0), luz(NEON[k % 4]), Vector3.ONE, 7)
		fx.chispa(Vector3(x, 4.2, 0), 0.85, k * 0.17, 2, k % 4)
	f.cilindro(0.015, 0.015, 0.5, Vector3(0, 4.05, 0), BLANCO, Vector3.ZERO, 4)
	_espejos(f, fx, Vector3(0, 3.5, 0), 0.32)
	return {"base": f, "haz": haces, "fx": fx}


## El escenario, a lo lejos: la tarima con su borde de neón, el fondo con la estrella, las luces y los reflectores.
static func _escenario() -> Dictionary:
	var f := Formas.new()
	var haces := Formas.new()
	var fx := Formas.new()
	var fierro := NOCHE.lightened(0.3)
	f.caja(Vector3(7.0, 1.0, 4.0), 0.1, Vector3(0, 0.5, 0), NOCHE.lightened(0.12))
	f.caja(Vector3(7.0, 0.12, 0.14), 0.02, Vector3(0, 1.0, 2.0), luz(NEON[1]))
	f.caja(Vector3(7.0, 0.12, 0.14), 0.02, Vector3(0, 0.5, 2.02), luz(NEON[2]))
	f.caja(Vector3(6.0, 4.2, 0.2), 0.05, Vector3(0, 3.3, -1.6), luz(Color("3a2a8a")))
	f.silueta(Formas.estrella(1.35), 0.1, Vector3(0, 3.5, -1.45), luz(NEON[1]))
	f.silueta(Formas.estrella(0.85), 0.14, Vector3(0, 3.5, -1.45), luz(NEON[0]))
	fx.chispa(Vector3(0, 3.5, -1.2), 4.0, 0.3, 2, 1)
	for sx: float in [-1.0, 1.0]:
		f.caja(Vector3(0.4, 5.2, 0.4), 0.03, Vector3(sx * 3.3, 3.6, 1.2), fierro)
		f.caja(Vector3(0.9, 1.6, 0.8), 0.06, Vector3(sx * 2.6, 1.8, 1.3), NOCHE.lightened(0.14))
		f.cilindro(0.26, 0.26, 0.05, Vector3(sx * 2.6, 2.1, 1.71), luz(NEON[1] if sx < 0.0 else NEON[2]), Vector3(90, 0, 0), 12)
		f.cilindro(0.26, 0.26, 0.05, Vector3(sx * 2.6, 1.45, 1.71), luz(NEON[3]), Vector3(90, 0, 0), 12)
		haces.haz(Vector3(sx * 3.3, 6.3, 1.2), Vector3(sx * 6.5, 15.0, 0.0), 0.25, 2.0, NEON[3], 10)
	f.caja(Vector3(7.0, 0.4, 0.4), 0.03, Vector3(0, 6.2, 1.2), fierro)
	for k in 5:
		var lampara := Vector3(-2.4 + 1.2 * k, 5.9, 1.2)
		f.esfera(0.2, lampara, luz(NEON[k % 4]), Vector3.ONE, 7)
		fx.chispa(lampara, 1.1, k * 0.19, 2, k % 4)
		haces.haz(lampara, lampara + Vector3((k - 2) * 0.9, -4.9, 1.6), 0.15, 1.1, NEON[k % 4], 8)
	for k in 6:
		fx.chispa(Vector3(-2.5 + k, 4.0 + 0.5 * sin(k * 2.0), -1.3), 0.45, k * 0.17, 0, k % 4)
	return {"base": f, "haz": haces, "fx": fx}


# ------------------------------------------------------------------------------------ lo que viene rodando de frente
# (los obstáculos que se mueven: CarreraMundo._poner_movil; van apoyados en el piso, con el centro a la altura del radio)

## La nieve: una bola de Navidad gigante, roja con cintas doradas y copos.
static func _bola_navidad() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	var c := Vector3(0, 0.55, 0)
	f.esfera(0.55, c, ROJO_N, Vector3.ONE, 14)
	f.rosca(0.55, 0.045, c, ORO)
	f.rosca(0.55, 0.045, c, ORO, Vector3(0, 0, 90))
	for k in 10:
		var a := k * 2.4
		var t := (0.22 + 0.19 * (k % 4)) * PI
		f.esfera(0.085, c + Vector3(sin(t) * cos(a), cos(t), sin(t) * sin(a)) * 0.55, BLANCO, Vector3.ONE, 6)
	for k in 4:
		fx.chispa(c + Vector3(cos(k * 1.6) * 0.5, 0.3 * sin(k * 2.0), sin(k * 1.6) * 0.5), 0.34, k * 0.23, 0, 0)
	return {"base": f, "fx": fx}


## Los dulces: un chicle bola gigante en espiral.
static func _bola_chicle() -> Formas:
	var f := Formas.new()
	var bola := SphereMesh.new()
	bola.radius = 0.55
	bola.height = 1.1
	bola.radial_segments = 18
	bola.rings = 9
	var colores := [ROSA, BLANCO, TURQ, BLANCO, AMARILLO, BLANCO]
	f.pintada(bola, Transform3D(Basis(Vector3.FORWARD, PI / 2.0), Vector3(0, 0.55, 0)), func(c: Vector3) -> Color:
		return colores[int(floor((atan2(c.x, c.z) + PI) / TAU * 6.0 + c.y * 2.4 + 6.0)) % 6])
	return f


## El bosque: una esfera mágica con lunares de luz, su resplandor y motas que le salen.
static func _bola_magica() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	var c := Vector3(0, 0.5, 0)
	f.esfera(0.5, c, Color("7a5cf0"), Vector3.ONE, 14)
	for k in 11:
		var a := k * 2.4
		var t := (0.15 + 0.2 * (k % 5)) * PI
		f.esfera(0.1 - 0.01 * (k % 3), c + Vector3(sin(t) * cos(a), cos(t), sin(t) * sin(a)) * 0.48, luz(LUCES[1 + k % 3]), Vector3.ONE, 6)
	fx.chispa(c, 2.1, 0.3, 2, 3)
	for k in 5:
		fx.chispa(c + Vector3(cos(k * 2.4) * 0.3, 0.3, sin(k * 2.4) * 0.3), 0.12, k * 0.2, 1, 1 + k % 3)
	return {"base": f, "fx": fx}


## El mar: un pez globo que viene nadando (mira hacia +z, hacia Tiny; no rueda).
static func _pez_globo() -> Formas:
	var f := Formas.new()
	var c := Vector3(0, 0.5, 0)
	var naranja := Color("ff9a4d")
	f.esfera(0.5, c, Color("ffd76a"), Vector3.ONE, 14)
	f.esfera(0.46, c + Vector3(0, -0.1, 0.03), Color("fff3d0"), Vector3(0.95, 0.85, 0.98), 10)
	for k in 26:  # las púas, repartidas parejo (menos en la cara)
		var y := 1.0 - 2.0 * (k + 0.5) / 26.0
		var r := sqrt(1.0 - y * y)
		var a := k * 2.39996
		var dir := Vector3(cos(a) * r, y, sin(a) * r)
		if dir.z > 0.62 and absf(dir.y) < 0.6:
			continue
		f.cilindro(0.0, 0.05, 0.17, c + dir * 0.56, naranja, Vector3(rad_to_deg(acos(dir.y)), rad_to_deg(atan2(dir.x, dir.z)), 0), 5)
	for sx: float in [-1.0, 1.0]:
		f.esfera(0.11, c + Vector3(sx * 0.2, 0.16, 0.41), BLANCO, Vector3.ONE, 7)
		f.esfera(0.055, c + Vector3(sx * 0.2, 0.16, 0.5), Color("2a2550"), Vector3.ONE, 6)
		f.esfera(0.16, c + Vector3(sx * 0.52, 0.0, -0.05), naranja, Vector3(0.4, 1.0, 1.2), 6)
	f.esfera(0.07, c + Vector3(0, -0.04, 0.49), Color("ff7a9a"), Vector3(1.2, 0.8, 0.6), 6)
	f.esfera(0.16, c + Vector3(0, 0.05, -0.56), naranja, Vector3(0.3, 1.2, 1.0), 6)
	return f


## El show: una bola de espejos que viene rodando.
static func _bola_rodante() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	_espejos(f, fx, Vector3(0, 0.5, 0), 0.5)
	return {"base": f, "fx": fx}


# ------------------------------------------------------------------------- lo que cruza de costado (hay que agacharse)
# Todas miden unos 4,2 m de punta a punta a lo largo de x (cubren los tres carriles), con el origen en el medio y a
# la altura a la que cruzan (CarreraMundo.PASA_Y): lo sólido va más o menos de -0,45 a +0,4 m (de 1 a 1,8 m del
# piso). Miran hacia +x (el mundo las da vuelta si vienen del otro lado).

## El hilo que cuelga entre las dos puntas (de x = -2 a x = 2, con panza); devuelve de dónde cuelga cada cosa.
static func _tira(f: Formas, cuantas: int, color: Color, cae := 0.2) -> Array[Vector3]:
	var puntos: Array[Vector3] = []
	var antes := Vector3(-2.0, 0.3, 0)
	for k in range(1, cuantas + 2):
		var t := float(k) / float(cuantas + 1)
		var en := Vector3(lerpf(-2.0, 2.0, t), 0.3 - cae * sin(t * PI), 0.0)
		var d := en - antes
		f.cilindro(0.014, 0.014, d.length(), (en + antes) / 2.0, color, Vector3(0, 0, rad_to_deg(atan2(-d.x, d.y))), 4)
		if k <= cuantas:
			puntos.append(en)
		antes = en
	return puntos


## Un racimo de tres globos que sostiene una punta de la tira.
static func _racimo(f: Formas, lado: float, colores: Array, hilo: Color) -> void:
	var nudo := Vector3(lado * 2.0, 0.3, 0)
	for k in 3:
		var en := nudo + Vector3(lado * 0.1 + (k - 1) * 0.3, 0.62 + 0.2 * (k % 2), (k - 1) * 0.12)
		f.esfera(0.27, en, colores[(k + (2 if lado > 0.0 else 0)) % colores.size()], Vector3(1.0, 1.18, 1.0), 9)
		f.esfera(0.05, en + Vector3(-0.09, 0.14, 0.2), Color("fffaf5"), Vector3.ONE, 4)
		var d := en - nudo
		f.cilindro(0.008, 0.008, d.length() - 0.2, nudo + d * 0.42, hilo, Vector3(0, 0, rad_to_deg(atan2(-d.x, d.y))), 4)


## El parque: un pasacalle de banderines grandes que llevan dos racimos de globos.
static func pasacalle(colores: Array, blanco: Color) -> Formas:
	var f := Formas.new()
	var bandera := PackedVector2Array([Vector2(-0.2, 0.0), Vector2(0.2, 0.0), Vector2(0.0, -0.64)])
	var n := 0
	for en: Vector3 in _tira(f, 9, blanco):
		f.silueta(bandera, 0.04, en, colores[n % colores.size()])
		n += 1
	for lado: float in [-1.0, 1.0]:
		_racimo(f, lado, colores, blanco)
	return f


static func _gaviota(f: Formas, en: Vector3) -> void:
	var gris := Color("c9d3de")
	f.esfera(0.2, en, BLANCO, Vector3(1.5, 0.9, 0.9), 8)
	f.esfera(0.13, en + Vector3(0.3, 0.1, 0), BLANCO, Vector3.ONE, 7)
	f.cilindro(0.0, 0.05, 0.17, en + Vector3(0.48, 0.08, 0), Color("ffb03c"), Vector3(0, 0, -90), 5)
	f.cilindro(0.0, 0.12, 0.22, en + Vector3(-0.38, 0.02, 0), gris, Vector3(0, 0, 90), 5)
	for sz: float in [-1.0, 1.0]:
		f.esfera(0.026, en + Vector3(0.37, 0.15, sz * 0.09), Color("2a2550"), Vector3.ONE, 4)
		f.caja(Vector3(0.34, 0.05, 0.62), 0.02, en + Vector3(-0.02, 0.22, sz * 0.4), BLANCO, Vector3(-sz * 26.0, 0, 0))
		f.caja(Vector3(0.24, 0.04, 0.36), 0.02, en + Vector3(-0.06, 0.4, sz * 0.84), gris, Vector3(-sz * 8.0, 0, 0))


## La playa: dos gaviotas que llevan una tira de banderines de playa, con un cartel de sol en el medio.
static func pasa_playa() -> Formas:
	var f := Formas.new()
	var colores := [TURQ, AMARILLO, ROSA, BLANCO, Color("ff9a5c")]
	var bandera := PackedVector2Array([Vector2(-0.2, 0.0), Vector2(0.2, 0.0), Vector2(0.2, -0.42), Vector2(0.0, -0.6), Vector2(-0.2, -0.42)])
	var n := 0
	for en: Vector3 in _tira(f, 9, BLANCO):
		if n == 4:  # el cartel del medio: un sol
			f.caja(Vector3(0.62, 0.66, 0.05), 0.06, en + Vector3(0, -0.36, 0), TURQ)
			f.cilindro(0.2, 0.2, 0.09, en + Vector3(0, -0.36, 0), AMARILLO, Vector3(90, 0, 0), 12)
		else:
			f.silueta(bandera, 0.04, en, colores[n % colores.size()])
		n += 1
	for lado: float in [-1.0, 1.0]:
		var nudo := Vector3(lado * 2.0, 0.3, 0)
		_gaviota(f, nudo + Vector3(0.05, 0.42, 0))
		f.cilindro(0.008, 0.008, 0.3, nudo + Vector3(0.02, 0.16, 0), BLANCO, Vector3.ZERO, 4)
	return f


## La nieve: el trineo de Papá Noel con tres renos, volando bajito (deja una estela de brillitos).
static func _pasa_nieve() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	f.caja(Vector3(1.0, 0.4, 0.56), 0.1, Vector3(-1.5, -0.05, 0), ROJO_N)
	f.caja(Vector3(0.14, 0.56, 0.56), 0.05, Vector3(-1.95, 0.18, 0), ROJO_N)
	f.caja(Vector3(1.0, 0.07, 0.6), 0.03, Vector3(-1.5, 0.16, 0), ORO)
	for sz: float in [-1.0, 1.0]:
		f.caja(Vector3(1.4, 0.05, 0.08), 0.02, Vector3(-1.45, -0.36, sz * 0.24), ORO)
		f.cilindro(0.02, 0.02, 0.14, Vector3(-1.85, -0.28, sz * 0.24), ORO, Vector3.ZERO, 4)
		f.cilindro(0.02, 0.02, 0.14, Vector3(-1.1, -0.28, sz * 0.24), ORO, Vector3.ZERO, 4)
	f.esfera(0.26, Vector3(-1.5, 0.36, 0), ROJO_N, Vector3.ONE, 8)             # Papá Noel
	f.esfera(0.16, Vector3(-1.44, 0.68, 0), Color("ffd9c4"), Vector3.ONE, 7)
	f.esfera(0.15, Vector3(-1.36, 0.6, 0), BLANCO, Vector3(1.0, 0.9, 1.1), 6)  # la barba
	f.cilindro(0.0, 0.15, 0.28, Vector3(-1.48, 0.9, 0), ROJO_N, Vector3(0, 0, 14), 7)
	f.esfera(0.06, Vector3(-1.52, 1.05, 0), BLANCO, Vector3.ONE, 5)
	f.esfera(0.3, Vector3(-1.86, 0.44, 0), Color("b8744f"), Vector3.ONE, 8)    # la bolsa
	var pelo := Color("b9825a")
	for k in 3:
		var x := -0.45 + 0.92 * k
		f.esfera(0.21, Vector3(x, 0.0, 0), pelo, Vector3(1.5, 0.85, 0.8), 8)
		f.esfera(0.13, Vector3(x + 0.36, 0.22, 0), pelo, Vector3(1.1, 0.9, 0.9), 7)
		f.esfera(0.055, Vector3(x + 0.5, 0.22, 0), luz(Color("ff5a6e")), Vector3.ONE, 6)
		f.esfera(0.05, Vector3(x - 0.3, 0.06, 0), BLANCO, Vector3.ONE, 5)
		f.caja(Vector3(0.1, 0.07, 0.5), 0.03, Vector3(x + 0.1, 0.02, 0), ROJO_N)   # el arnés
		f.esfera(0.035, Vector3(x + 0.1, -0.16, 0), luz(ORO), Vector3.ONE, 5)      # el cascabel
		for sx: float in [-1.0, 1.0]:
			f.cilindro(0.03, 0.025, 0.34, Vector3(x + sx * 0.2, -0.26, 0.07), pelo.darkened(0.12), Vector3(0, 0, sx * -32.0), 5)
			f.cilindro(0.03, 0.025, 0.34, Vector3(x + sx * 0.16, -0.26, -0.07), pelo.darkened(0.12), Vector3(0, 0, sx * -22.0), 5)
			f.cilindro(0.015, 0.02, 0.24, Vector3(x + 0.32, 0.42, sx * 0.08), Color("f3e2cf"), Vector3(sx * 22.0, 0, 15), 4)
			f.cilindro(0.012, 0.015, 0.14, Vector3(x + 0.38, 0.5, sx * 0.14), Color("f3e2cf"), Vector3(sx * 50.0, 0, -30), 4)
	f.cilindro(0.012, 0.012, 3.0, Vector3(0.2, 0.12, 0), ORO, Vector3(0, 0, 90), 4)  # las riendas
	fx.chispa(Vector3(1.9, 0.22, 0), 0.7, 0.1, 2, 1)  # la nariz del de adelante
	for k in 9:
		fx.chispa(Vector3(-2.2 - 0.16 * k, 0.1 + 0.3 * sin(k * 1.9), 0.25 * cos(k * 2.3)), 0.3 - 0.015 * k, k * 0.17, 0, k % 4)
	return {"base": f, "fx": fx}


## Los dulces: dos nubes de algodón de azúcar que llevan una tira de golosinas.
static func _pasa_dulces() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	var n := 0
	for en: Vector3 in _tira(f, 9, CHOCOLATE, 0.16):
		var c := en + Vector3(0, -0.32, 0)
		f.cilindro(0.008, 0.008, 0.14, en + Vector3(0, -0.07, 0), BLANCO, Vector3.ZERO, 4)
		match n % 4:
			0:  # un caramelo envuelto
				var color: Color = [ROSA, TURQ, LILA][(n / 4) % 3]
				f.esfera(0.19, c, color, Vector3(1.15, 1.0, 1.0), 9)
				f.esfera(0.195, c, BLANCO, Vector3(0.22, 1.0, 1.0), 8)
				for sx: float in [-1.0, 1.0]:
					f.cilindro(0.15, 0.02, 0.17, c + Vector3(sx * 0.3, 0, 0), color.lightened(0.25), Vector3(0, 0, sx * 90.0), 7)
			1:  # una paleta redonda
				f.cilindro(0.21, 0.21, 0.08, c, ROSA_CLARO, Vector3(90, 0, 0), 14)
				f.cilindro(0.14, 0.14, 0.1, c, ROJO, Vector3(90, 0, 0), 12)
				f.cilindro(0.07, 0.07, 0.12, c, BLANCO, Vector3(90, 0, 0), 10)
				f.cilindro(0.02, 0.02, 0.26, c + Vector3(0, -0.32, 0), BLANCO, Vector3.ZERO, 5)
			2:  # un corazón de gomita
				f.silueta(Formas.corazon(0.23), 0.12, c + Vector3(0, 0.04, 0), ROJO)
			3:  # una dona
				f.rosca(0.15, 0.085, c, BIZCOCHO, Vector3(90, 0, 0))
				f.rosca(0.15, 0.07, c + Vector3(0, 0, 0.03), ROSA if n % 8 == 3 else CHOCOLATE, Vector3(90, 0, 0))
		if n % 2 == 0:
			fx.chispa(c + Vector3(0.14, 0.14, 0.2), 0.26, n * 0.13, 0, n % 4)
		n += 1
	for lado: float in [-1.0, 1.0]:
		var nudo := Vector3(lado * 2.0, 0.3, 0)
		var color := ROSA_CLARO if lado < 0.0 else Color("bfe8ff")
		f.esfera(0.3, nudo + Vector3(0, 0.36, 0), color, Vector3(1.0, 0.85, 0.9), 9)
		f.esfera(0.22, nudo + Vector3(-0.26, 0.3, 0.02), color.lightened(0.12), Vector3.ONE, 8)
		f.esfera(0.22, nudo + Vector3(0.26, 0.3, -0.02), color.lightened(0.12), Vector3.ONE, 8)
		f.esfera(0.2, nudo + Vector3(0.05, 0.56, 0), color.lightened(0.2), Vector3.ONE, 8)
		f.cilindro(0.03, 0.02, 0.5, nudo + Vector3(0, -0.02, 0), BLANCO, Vector3.ZERO, 5)  # el palito
	return {"base": f, "fx": fx}


## El bosque de hadas: dos hadas de luz que llevan una guirnalda de flores que brillan y sueltan esporas.
static func _pasa_bosque() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	var n := 0
	for en: Vector3 in _tira(f, 9, Color("58c9a0"), 0.18):
		var tono := 1 + n % 3
		var c := en + Vector3(0, -0.3, 0)
		f.cilindro(0.012, 0.012, 0.12, en + Vector3(0, -0.06, 0), Color("58c9a0"), Vector3.ZERO, 4)
		for k in 5:
			var a := TAU * k / 5.0 + 0.3
			f.esfera(0.13, c + Vector3(cos(a) * 0.17, sin(a) * 0.17, 0), LUCES[tono].darkened(0.05), Vector3(1.0, 1.0, 0.45), 7)
		f.esfera(0.09, c, luz(LUCES[0]), Vector3(1.0, 1.0, 0.8), 6)
		f.esfera(0.08, en + Vector3(0.22, -0.02, 0), Color("7fe0b0"), Vector3(1.5, 0.5, 0.6), 5)  # una hoja
		fx.chispa(c, 0.62, n * 0.11, 2, tono)
		fx.chispa(c + Vector3(0.05, -0.1, 0.1), 0.2, n * 0.19, 1, tono)
		if n % 2 == 1:
			fx.chispa(c + Vector3(-0.12, 0.2, 0.15), 0.24, n * 0.23, 0, 0)
		n += 1
	for lado: float in [-1.0, 1.0]:
		var en := Vector3(lado * 2.0, 0.52, 0)
		f.esfera(0.15, en, luz(LUCES[0]), Vector3.ONE, 8)
		f.cilindro(0.008, 0.008, 0.2, en + Vector3(0, -0.12, 0), Color("58c9a0"), Vector3.ZERO, 4)
		for sz: float in [-1.0, 1.0]:
			f.caja(Vector3(0.3, 0.03, 0.44), 0.015, en + Vector3(-0.05, 0.2, sz * 0.3), luz(Color("d8f6ff")), Vector3(-sz * 30.0, 0, 0))
			f.caja(Vector3(0.22, 0.03, 0.3), 0.015, en + Vector3(-0.08, 0.02, sz * 0.26), luz(Color("ffd8f4")), Vector3(-sz * 8.0, 0, 0))
		fx.chispa(en, 1.1, 0.4 + lado * 0.2, 2, 0)
		for k in 4:
			fx.chispa(en + Vector3(-0.2 - 0.18 * k, -0.05 + 0.12 * sin(k * 2.2), 0.1 * cos(k * 1.7)), 0.24 - 0.03 * k, k * 0.21 + lado, 0, k % 4)
	return {"base": f, "fx": fx}


## El fondo del mar: un cardumen largo que cruza apretado (con sus burbujitas).
static func _pasa_mar() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	var colores := [AMARILLO, Color("ff9a6b"), Color("7fd8ff"), ROSA]
	for k in 22:
		var fila := k % 3
		var en := Vector3(-1.95 + 0.185 * k + 0.07 * sin(k * 2.3), -0.32 + 0.3 * fila + 0.07 * sin(k * 1.7), 0.22 * cos(k * 1.3))
		var color: Color = colores[(k + fila) % 4]
		_pez(f, en, 0.5, color, colores[(k + fila + 2) % 4].darkened(0.06))
		if k % 4 == 0:
			fx.chispa(en + Vector3(-0.3, 0.2, 0.05), 0.2, k * 0.17, 1, 2)
	return {"base": f, "fx": fx}


## El show: dos drones de luces que llevan un cartel de neón.
static func _pasa_pop() -> Dictionary:
	var f := Formas.new()
	var fx := Formas.new()
	f.caja(Vector3(3.7, 0.74, 0.06), 0.06, Vector3(0, -0.1, 0), NOCHE)
	for sy: float in [-1.0, 1.0]:  # los tubos de arriba y de abajo
		f.caja(Vector3(3.5, 0.05, 0.12), 0.02, Vector3(0, -0.1 + sy * 0.32, 0), luz(NEON[1]))
	for sx: float in [-1.0, 1.0]:
		f.caja(Vector3(0.05, 0.6, 0.12), 0.02, Vector3(sx * 1.76, -0.1, 0), luz(NEON[2]))
	for k in 5:
		var c := Vector3(-1.3 + 0.65 * k, -0.1, 0)
		if k % 2 == 0:
			f.silueta(Formas.estrella(0.24), 0.14, c, luz(NEON[0] if k == 2 else NEON[3]))
		else:
			f.silueta(Formas.corazon(0.2), 0.14, c + Vector3(0, 0.03, 0), luz(NEON[1]))
		fx.chispa(c + Vector3(0, 0, 0.12), 0.8, k * 0.19, 2, [3, 1, 0, 1, 3][k])
		fx.chispa(c + Vector3(0, 0, -0.12), 0.8, k * 0.19 + 0.4, 2, [3, 1, 0, 1, 3][k])
	for lado: float in [-1.0, 1.0]:
		var en := Vector3(lado * 1.7, 0.66, 0)
		f.caja(Vector3(0.4, 0.12, 0.4), 0.05, en, Color("3a2a7a"))
		f.esfera(0.07, en + Vector3(0, -0.08, 0), luz(NEON[2]), Vector3.ONE, 6)
		f.cilindro(0.012, 0.012, 0.42, en + Vector3(0, -0.26, 0), GRIS, Vector3.ZERO, 4)
		for k in 4:
			var a := PI / 4.0 + PI / 2.0 * k
			var r := en + Vector3(cos(a) * 0.3, 0.08, sin(a) * 0.3)
			f.cilindro(0.17, 0.17, 0.02, r, luz(NEON[(k + (0 if lado < 0.0 else 2)) % 4]), Vector3.ZERO, 10)
			f.cilindro(0.02, 0.02, 0.1, r + Vector3(0, -0.04, 0), GRIS, Vector3.ZERO, 4)
		fx.chispa(en + Vector3(0, -0.1, 0), 0.7, 0.3 + lado * 0.2, 2, 2)
	return {"base": f, "fx": fx}
