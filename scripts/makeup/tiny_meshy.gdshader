// Tiny 3D de Meshy (Meshy 3 con mechones, ver tools/tiny3d/meshy_busto.py): su propia textura (UV), con luz, y encima
// el maquillaje guiado: las capas de pintura guardan el color de cada trazo (el que estaba elegido al pintarlo: si
// después se elige otro, lo ya pintado no cambia); el acabado (volumen del labial, brillitos, etc.) lo pone este
// shader, siempre dentro de la zona de cada producto. Todo en el espacio de la vista de frente de la ficha (px: x a la
// derecha, y hacia abajo): la malla está alineada con ella y en px, así que cada punto sabe su px de frente; lo que
// mira de costado casi no recibe maquillaje (sería un estirón).
// La malla dice qué es cada punto (color de los vértices: R = pelo, G = remera). El maquillaje de la cara no cae
// sobre el pelo (girada, la boca aparecía repetida en el pelo de la nuca, que de frente queda detrás de ella) y la
// tiza tiñe todo el pelo que está en la misma recta de frente, también el que de frente queda tapado.
// Además: el párpado que baja al parpadear (ojos.png, parpados.png) y la boca que se abre al hablar (boca.png, con
// boca_color.png: la boca de Meshy vista de frente, que se corre).
shader_type spatial;
render_mode cull_back, unshaded;  // la luz se calcula acá (ver tiny_brillo.gdshaderinc), sin las luces del motor

#include "res://scripts/makeup/tiny_brillo.gdshaderinc"

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D zonas : filter_linear, repeat_disable;        // R labios, G párpados, B mejillas, A cara
uniform sampler2D zonas2 : filter_linear, repeat_disable;       // R delineador, G pestañas, B el pelo que se ve de frente
// Capas de pintura (color por la opacidad, en sRGB): a = labios, párpados y mejillas, b = delineador y tiza (zonas
// que no se tocan), c = máscara.
uniform sampler2D trazos_a : filter_linear, repeat_disable;
uniform sampler2D trazos_b : filter_linear, repeat_disable;
uniform sampler2D trazos_c : filter_linear, repeat_disable;
uniform sampler2D adornos : source_color, filter_linear, repeat_disable;  // brillitos y stickers
uniform sampler2D ojos : filter_linear, repeat_disable;  // R altura en el ojo, G ojo, B a lo largo del ojo, A alto del ojo
uniform sampler2D parpados : source_color, filter_linear, repeat_disable;  // color del párpado cerrado
// parpados trae en A las pestañas largas de la punta de afuera del ojo (1 - 0,9 x cuánto) y en el color, ahí, la
// piel de abajo: se esfuman al cerrar el ojo, y el párpado termina en la punta del ojo, sin colita
uniform float ala_on = 0.0;
uniform sampler2D boca : filter_linear, repeat_disable;  // R distancia a la línea de los labios, G apertura, B/A grosores
uniform sampler2D boca_color : source_color, filter_linear, repeat_disable;  // la boca vista de frente
// Los ojos vistos de frente (recorte ojos_rect), si el modelo los trae (ojos_color_on): reemplazan a la textura dentro
// del ojo. En Meshy 4 corrigen una pupila que viene mal pintada en la textura (tools/build_assets.py, eyes_color).
uniform sampler2D ojos_color : source_color, filter_linear_mipmap, repeat_disable;  // (con mipmaps: de lejos titilaba)
uniform float ojos_color_on = 0.0;
uniform vec4 ojos_rect = vec4(326.0, 232.0, 350.0, 114.0);  // x, y, ancho, alto (px de la vista de frente)
uniform vec4 boca_rect = vec4(418.0, 384.0, 144.0, 90.0);
// Con el mapa nuevo de la boca (rostro.json trae "boca_base"), R de boca.png es la altura de la línea entre los
// labios en esa columna: px desde arriba del recorte = boca_base + R x 16 (1/16 de px). Sin él (-1), R es la distancia
// a la línea, de -40 a 40 px (1/3 de px: los bordes de la boca abierta salían en escaloncitos).
uniform float boca_base = -1.0;
uniform float alto = 1384.0;
uniform float eje = 490.0;
uniform float ancho = 1105.0;
uniform vec4 ojos_centro = vec4(415.0, 300.0, 565.0, 300.0);  // centro de cada ojo (px de la vista de frente)
// Mientras una zona se termina sola (completo_a/b, de 0 a 1), lo que falta va de su color (el elegido al terminarse);
// al final ese relleno queda pintado por debajo en la capa (rellenar.gdshader).
uniform vec3 color_labios : source_color = vec3(1.0, 0.18, 0.48);
uniform vec3 color_sombra : source_color = vec3(0.69, 0.42, 1.0);
uniform vec3 color_rubor : source_color = vec3(1.0, 0.44, 0.63);
uniform vec3 color_delineador : source_color = vec3(0.14, 0.09, 0.16);  // también la línea del ojo cerrado
uniform vec3 color_mascara : source_color = vec3(0.08, 0.05, 0.09);
uniform vec3 color_tiza : source_color = vec3(1.0, 0.37, 0.71);
uniform vec3 completo_a = vec3(0.0);  // labios, párpados, mejillas
uniform vec3 completo_b = vec3(0.0);  // delineador, máscara, pelo
// Ajustes del pelo que dependen de la textura de cada modelo (tiny_busto.json, "ajustes"): cuánto se marcan las
// hebras, cuánto relieve le dan al brillo y con cuánto desenfoque se mira la textura para sacarlo. Meshy 4 tiene las
// hebras pintadas más finas: con los valores de Meshy 3 el pelo salía granulado, con chispitas.
uniform float pelo_detalle = 0.7;
uniform float pelo_relieve = 0.006;
uniform float pelo_lod = 2.5;
uniform float parpadeo = 0.0;  // 0 abierto, 1 cerrado
uniform float delineado = 0.0; // cuánto delineador hay (la línea del ojo cerrado toma su color)
uniform float habla = 0.0;     // cuánto se abre la boca (sigue la voz)
// La ropa del look puesto (tools/ropa.py): la prenda (RGBA) proyectada de frente, en px de la vista de frente (llega
// hasta la fila 1660, más abajo que la ficha). Con una prenda puesta, la remera blanca de Tiny pasa a piel y la prenda
// va encima; el short queda blanco donde la prenda no lo tapa.
uniform sampler2D ropa : source_color, filter_linear, repeat_disable;
uniform vec4 ropa_rect = vec4(0.0, 0.0, 1.0, 1.0);  // x, y, ancho, alto (px de la vista de frente)
uniform float ropa_on = 0.0;
uniform vec3 piel_base : source_color = vec3(0.984, 0.725, 0.678);  // la piel de Tiny sin luz (251, 185, 173)
const float RELLENO_LUZ = 0.55;
// Fila de la vista de frente entre el borde de abajo de la remera y el short (la panza); cada look puede bajarla.
uniform float ropa_cintura = 1040.0;
// La ropa modelada (assets/ropa/<id>.glb, tiny_prenda.gdshader). Lo que queda dentro del calzado o debajo de una
// prenda que tapa NO se saca acá: makeup.gd le saca esos triángulos a la malla (ver _recortar). Con un `discard` en
// este shader, aunque no se ejecutara, el celular perdía el descarte temprano de lo tapado: 2 a 4 ms más por cuadro
// sin ropa y 4 a 7 con ropa (medido el 25/11/2026). `sin_remera`: debajo de un vestido, la remera blanca de siempre
// pasa a piel (como con la ropa proyectada de antes); el short queda.
uniform float sin_remera = 0.0;
uniform float sin_tela_luz = 1.08;   // (para ajustar: cuánta luz lleva la piel que reemplaza a la remera)

varying vec3 p;  // posición en px de la ficha, con los ejes de Blender: x derecha, y atrás, z arriba
varying vec3 n;
// La sombra que la ropa modelada le hace al cuerpo (0 = nada, 1 = toda): viene por vértice, en UV2.x, en la malla que
// makeup.gd arma al ponerse un conjunto (_recortar; la calcula tools/tiny3d/ropa_conjunto.py, cloth_shadow). La malla
// de siempre no trae UV2: queda en 0.
varying float sombra_ropa;
uniform float sombra_ropa_fuerza = 0.8;
// La luz de la piel donde estaba la remera, debajo de un vestido (viene por vértice, en CUSTOM0, de la misma malla: la
// calcula tools/tiny3d/maq_liso.py). Es la luz de la ficha continuada desde la piel de alrededor: la del mapa, en ese
// lugar, es la de la remera blanca, y con ella (o con la que sale de la forma) el pecho quedaba con un parche pálido
// con la forma de la musculosa. x: la luz, ya multiplicada por su peso; y: el peso (1 donde estaba la remera y un
// poco más allá; de ahí baja a 0 de a poco, sobre piel donde las dos luces son la misma: sin borde).
// `con_luz_bajo`: 1 si la malla puesta la trae.
varying vec2 luz_bajo;
uniform float con_luz_bajo = 0.0;

float lum(vec3 c) {
	return dot(c, vec3(0.299, 0.587, 0.114));
}

float hash(vec2 q) {
	return fract(sin(dot(q, vec2(127.1, 311.7))) * 43758.5453);
}

bool inside(vec2 q) {
	return q.x >= 0.0 && q.y >= 0.0 && q.x <= 1.0 && q.y <= 1.0;
}

vec3 srgb_a_lineal(vec3 c) {
	return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
}

// Color (lineal) y cuánto hay pintado en una capa.
vec4 capa(vec4 s) {
	return vec4(srgb_a_lineal(s.rgb / max(s.a, 0.001)), s.a);
}

// Lo pintado encima del relleno que se está terminando solo (f de 0 a 1, del color fill).
vec4 con_relleno(vec4 s, float f, vec3 fill) {
	float a = s.a + f * (1.0 - s.a);
	return vec4(mix(fill, s.rgb, s.a / max(a, 0.001)), a);
}

void vertex() {
	sombra_ropa = UV2.x;
	luz_bajo = CUSTOM0.xy;
	p = vec3(VERTEX.x, -VERTEX.z, VERTEX.y);
	n = vec3(NORMAL.x, -NORMAL.z, NORMAL.y);
}

void fragment() {
	vec3 nn = normalize(n);
	vec2 fp = vec2(eje + p.x, alto - p.z);  // px de la vista de frente
	float df = COLOR.a * 2.0 - 1.0;         // cuánto mira de frente la superficie de verdad (lo trae la malla: las
	                                        // normales de la cara van suavizadas, solo para la luz)
	float pelo = smoothstep(0.3, 0.7, COLOR.r);       // este punto es pelo
	float de_frente = smoothstep(0.12, 0.45, df);
	float frente = de_frente * (1.0 - pelo);          // el maquillaje de la cara se proyecta de frente, sobre la piel
	// (el párpado que baja, su línea y las pestañas largas que se esfuman llegan también a lo que mira de costado:
	// el relieve de las pestañas del modelo tiene caras casi de canto y, sin esto, al cerrar el ojo quedaba ahí un
	// hilito oscuro sin tapar)
	float frente_ojo = smoothstep(-0.3, 0.0, df) * (1.0 - pelo);
	vec3 base = entra(texture(albedo_tex, UV).rgb);
	// Los colores elegidos, en lineal en los dos renderers (ver entra() en tiny_brillo.gdshaderinc).
	vec3 c_labios = entra(color_labios);
	vec3 c_sombra = entra(color_sombra);
	vec3 c_rubor = entra(color_rubor);
	vec3 c_delineador = entra(color_delineador);
	vec3 c_mascara = entra(color_mascara);
	vec3 c_tiza = entra(color_tiza);

	// Boca que habla: la línea entre los labios se abre y el labio de abajo baja (se corre la boca vista de frente).
	vec2 fpm = fp;
	float boca_abierta = 0.0;
	vec3 boca_col = vec3(0.0);
	float d_boca = 100.0;  // px debajo de la línea entre los labios (100: afuera del recorte de la boca)
	float baja = 0.0;      // cuánto bajó el labio de abajo en esta columna (px)
	vec2 ob = (fp - boca_rect.xy) / boca_rect.zw;
	if (pelo < 0.5 && inside(ob)) {
		vec4 mo = texture(boca, ob);
		d_boca = boca_base < 0.0 ? mo.r * 80.0 - 40.0 : fp.y - boca_rect.y - 0.5 - boca_base - mo.r * 16.0;
		if (habla > 0.001) {
			float d = d_boca;
			float o = habla * 14.0 * mo.g;
			float o_dn = o * 0.68;
			float o_up = o - o_dn;
			baja = o_dn;
			if (d >= 0.0) {
				fpm.y -= o_dn * (1.0 - smoothstep(mo.b * 40.0 + 2.0, mo.b * 40.0 + 28.0, d - o_dn));
			} else {
				fpm.y += o_up * (1.0 - smoothstep(mo.a * 40.0 + 2.0, mo.a * 40.0 + 14.0, -d - o_up));
			}
			float aa = max(fwidth(d), 0.3);
			// (se asoma de a poco con la abertura: así termina en punta hacia las comisuras; cortada recién a 1 px de
			// abertura, cada punta terminaba en un escaloncito)
			boca_abierta = smoothstep(-o_up - aa, -o_up + aa, d) * smoothstep(o_dn + aa, o_dn - aa, d) * smoothstep(0.1, 0.8, o);
			float v = clamp((d + o_up) / max(o, 0.01), 0.0, 1.0);  // 0 arriba, 1 abajo
			float hondo = d + o_up;                                // px desde el borde de arriba de la abertura
			float medio = smoothstep(0.25, 0.75, mo.g);            // 0 junto a las comisuras, 1 en el medio
			// Colores en espacio lineal (como ALBEDO). El fondo, bordó, más oscuro arriba (a la sombra del labio); la
			// lengua, un montecito rosado abajo y en el medio; los dientes de arriba, una banda de borde parejo que se
			// afina hacia los costados y no llega a las comisuras.
			boca_col = mix(vec3(0.07, 0.006, 0.014), vec3(0.17, 0.018, 0.032), smoothstep(0.0, 0.85, v));
			float lengua = smoothstep(4.5, 8.0, o) * medio * smoothstep(0.6 - 0.12 * medio, 0.88 - 0.12 * medio, v);
			boca_col = mix(boca_col, vec3(0.6, 0.15, 0.19), lengua);
			float banda = min(0.44 * o, 4.4) * medio;              // alto de los dientes (px)
			float dientes = smoothstep(2.4, 4.4, o) * smoothstep(banda + aa, banda - aa, hondo) * step(0.3, banda);
			boca_col = mix(boca_col, vec3(0.93, 0.87, 0.85) * (0.84 + 0.16 * smoothstep(0.0, 1.5, hondo)), dientes);
			// Donde la boca se corrió, el color es el de la boca de frente corrida.
			// (también en lo que mira casi de canto, como con los ojos: en el pliegue de abajo del labio, que mira al
			// piso, con "frente" quedaba la textura sin correr y, sobre el labio que bajó, se veía un arco claro)
			float corre = smoothstep(0.05, 0.6, abs(fpm.y - fp.y)) * frente_ojo;
			base = mix(base, entra(texture(boca_color, (fpm - boca_rect.xy) / boca_rect.zw).rgb), corre);
		}
	}
	// La remera: la malla marca la zona (COLOR.g) y el borde lo da la textura, punto por punto (lo blanco): el
	// borde de la remera no sigue las aristas de la malla, y con la marca sola quedaban manchas en dientes de sierra.
	float gris = 1.0 - min(base.r, min(base.g, base.b)) / max(max(base.r, max(base.g, base.b)), 0.001);
	float tela = smoothstep(0.02, 0.2, COLOR.g) * (1.0 - smoothstep(0.2, 0.4, gris));
	float relleno = 0.0;  // cuánto es piel que antes era la remera de siempre
	float prenda = 0.0;   // cuánto es la prenda del look
	float sin_tela = 0.0;  // cuánto es piel donde estaba la remera, debajo de la ropa modelada
	if (sin_remera > 0.5 && ropa_on < 0.5) {
		// Toda la zona de la remera que marca la malla (no solo lo blanco de la textura: el borde de la remera,
		// que no es ni blanco ni piel, quedaba como una línea clara con la forma de los breteles).
		// (El color ya viene bien: con `sin_remera` el juego pone la textura con la remera repintada como piel,
		// assets/ropa/cuerpo_piel.png. Acá solo cambian el material, que pasa a piel, y la luz.)
		// Dónde estaba la remera lo dice la transparencia de esa textura, con el borde esfumado (A = 1 - 0,9 x cuánto).
		float zona = clamp((1.0 - texture(albedo_tex, UV).a) / 0.9, 0.0, 1.0) * (1.0 - pelo);
		sin_tela = zona;
		tela = tela * (1.0 - zona);
	}
	if (ropa_on > 0.5) {
		vec2 ur = (fp - ropa_rect.xy) / ropa_rect.zw;
		vec4 pr = inside(ur) ? texture(ropa, ur) : vec4(0.0);
		// En todo lo que llega a verse con Tiny girada (hasta unos 120 grados del frente). Lo que mira de costado
		// toma el color del borde de la prenda (un estirón parejo): cortada antes, girada quedaba una tira de piel
		// o de short blanco a lo largo del torso y la prenda parecía una calcomanía pegada de frente.
		float sobre = (1.0 - pelo) * smoothstep(-0.8, -0.55, df);
		// La remera de siempre pasa a piel (la prenda puede ser escotada o dejar la panza al aire). El short no: de la
		// cintura para abajo, lo que la prenda no tapa sigue con el short blanco (si pasara a piel, con una pollera
		// corta o un hueco de la prenda Tiny quedaría desvestida).
		float remera = tela * (1.0 - pelo) * (1.0 - smoothstep(ropa_cintura - 40.0, ropa_cintura + 40.0, fp.y));
		base = mix(base, entra(piel_base), remera);
		float cubre = pr.a * sobre;
		relleno = remera * (1.0 - cubre);
		base = mix(base, entra(pr.rgb), cubre);
		tela = max(cubre, tela - remera);
		prenda = cubre;
	}
	vec2 uvm = fpm / vec2(ancho, alto);
	vec3 c = base;
	vec3 brillo = vec3(0.0);

	// Párpado: baja desde arriba de las pestañas hasta la línea de abajo del ojo.
	float tapa = 0.0;
	float linea = 0.0;
	// Las pestañas largas de la punta de afuera del ojo (A de parpados.png: 1 - 0,9 x cuánto; sin transparencia, no
	// hay): se esfuman hacia la piel de abajo mientras el ojo se cierra (el párpado baja desde la franja de pestañas).
	float ala = 0.0;
	vec2 oe = (fp - ojos_rect.xy) / ojos_rect.zw;
	vec4 ojo_tex = vec4(0.0);  // los ojos vistos de frente (ojos_color): color y, en A, la abertura (blanco e iris)
	float ojo_m = 0.0;   // el ojo abierto (lo blanco y el iris)
	float ojo_alto = 1.0;  // 0 arriba, contra el párpado; 1 abajo
	if (inside(oe)) {
		vec4 e0 = texture(ojos, oe);
		ojo_m = e0.g * frente;
		if (ojos_color_on > 0.5) {
			ojo_tex = texture(ojos_color, oe);
			c = mix(c, entra(ojo_tex.rgb), ojo_m);
		}
		ojo_alto = clamp(e0.r * 1.6 - 0.3, 0.0, 1.0);
		// el iris (lo azul), más vivo y más claro hacia abajo, como en la ficha (si los ojos vienen de ojos_color, el
		// iris ya está dibujado así: no se retoca)
		float iris = ojo_m * smoothstep(0.02, 0.12, c.b - c.r) * (1.0 - step(0.5, ojos_color_on));
		c = mix(c, mas_color(c, OJOS_COLOR) * OJOS_TINTE * (0.8 + 0.3 * ojo_alto), iris);
	}
	float t_ojo = 0.0;
	float alto_ojo = 60.0;
	if (parpadeo > 0.001 && inside(oe)) {
		vec4 e = texture(ojos, oe);
		alto_ojo = max(e.a * 100.0, 10.0);
		t_ojo = e.r * 1.6 - 0.3;
		float s = e.b * 1.3 - 0.3;
		// (con tope: en las puntas del ojo la altura cambia de golpe de una columna a la otra y, sin él, la línea
		// de las pestañas se desparramaba en un tic vertical)
		float aa = clamp(fwidth(t_ojo), 0.004, 0.05);
		// (cubre desde el borde de arriba de la abertura: si arrancaba más abajo, con el ojo cerrado quedaba arriba
		// un arco blanco, el blanco del ojo sin tapar)
		tapa = e.g * smoothstep(parpadeo + aa, parpadeo - aa, t_ojo) * smoothstep(-0.14, -0.03, t_ojo);
		float con_ala = step(0.5, ala_on);
		ala = con_ala * clamp((1.0 - texture(parpados, oe).a) / 0.9, 0.0, 1.0) * smoothstep(0.3, 0.9, parpadeo) * frente_ojo;
		tapa *= mix(1.0, smoothstep(-0.05, 0.0, s), con_ala);
		float lw = 0.03 + 0.03 * parpadeo;  // la línea engorda al cerrarse
		linea = e.g * smoothstep(lw + aa, lw - aa, abs(t_ojo - parpadeo + lw * 0.5)) * smoothstep(0.0, 0.12, parpadeo);
		// la colita de afuera aparece recién cuando el ojo se va cerrando (a medio cerrar era un bigotito suelto)
		linea *= mix(smoothstep(0.5, 0.92, parpadeo), 1.0, smoothstep(-0.04, 0.02, s));
		// ...y del lado de la nariz termina en el lagrimal (el mapa sigue unos px más, para tapar bien el blanco)
		float sin_cola = mix(1.0, smoothstep(0.02, 0.07, s), con_ala);
		linea *= smoothstep(0.985, 0.945, s) * sin_cola;
		// Pestañitas hacia afuera y abajo, cuando está casi cerrado.
		float debajo = t_ojo - parpadeo;
		for (int k = 0; k < 4; k++) {
			float sk = 0.02 + 0.09 * float(k) - 0.08;
			float largo = 0.24 - 0.04 * float(k);
			float dd = abs(s - sk + debajo * 0.35);
			linea = max(linea, e.g * smoothstep(0.022, 0.008, dd) * step(0.0, debajo) * smoothstep(largo, largo - 0.04, debajo)
				* smoothstep(0.65, 0.95, parpadeo) * sin_cola);
		}
	}
	// Dónde se mira la sombra: en el párpado cerrado, la banda pintada arriba de las pestañas (~16 px).
	vec2 uvt = uvm;
	if (tapa > 0.0) {
		uvt = (fp - vec2(0.0, max(t_ojo, 0.0) * (alto_ojo + 16.0) + 3.0)) / vec2(ancho, alto);
	}

	float l = lum(base);
	vec4 z = texture(zonas, uvm);
	vec4 z2 = texture(zonas2, uvm);
	vec4 ta = capa(texture(trazos_a, uvm));
	vec4 tb = capa(texture(trazos_b, uvm));

	// Tiza de pelo: tiñe respetando las luces y sombras del pelo (todo el pelo: también el de los costados y el que
	// de frente queda tapado por el cuello o los hombros).
	vec4 pt = con_relleno(tb, completo_b.b, c_tiza);
	vec3 tiza = pt.rgb * (0.3 + 1.15 * l) + vec3(max(l - 0.78, 0.0) * 1.3);
	float tinte_pelo = (1.0 - smoothstep(0.05, 0.3, z2.r)) * pt.a * 0.85;  // en esa capa también va el delineador
	c = mix(c, tiza, pelo * tinte_pelo);
	// Rubor: rosado suave sobre la piel.
	vec4 pr = con_relleno(ta, completo_a.b, c_rubor);
	vec3 rubor = c * mix(vec3(1.0), pr.rgb * 1.2, 0.6) + pr.rgb * 0.07;
	c = mix(c, rubor, z.b * pr.a * frente * 0.8);
	if (ala > 0.0) {
		c = mix(c, entra(texture(parpados, oe).rgb), ala);
	}
	// Párpado cerrado (antes de la sombra, así la sombra también lo pinta).
	if (tapa > 0.0) {
		// La piel de justo arriba de las pestañas (parpados.png), con un poco de sombra hacia la línea.
		vec3 piel = entra(texture(parpados, oe).rgb);
		float k = clamp(t_ojo / max(parpadeo, 0.01), 0.0, 1.0);
		// (con la piel de alrededor en parpados.png, sin aclararla arriba: el borde del párpado no se nota)
		piel *= mix(1.04, 1.0, step(0.5, ala_on)) - 0.16 * k * k;
		c = mix(c, piel, tapa * frente_ojo);
	}
	// Sombra: color con destellos que titilan (en el párpado cerrado, la que se pintó arriba).
	vec4 ps = con_relleno(tapa > 0.0 ? capa(texture(trazos_a, uvt)) : ta, completo_a.g, c_sombra);
	float m = texture(zonas, uvt).g * ps.a * frente;
	vec3 sombra = mix(c * ps.rgb * 1.35, ps.rgb * (0.55 + 0.6 * l), 0.55);
	vec2 cell = floor(uvt * vec2(700.0, 880.0));
	float destello = step(0.92, hash(cell)) * (0.5 + 0.5 * sin(TIME * 5.0 + hash(cell + 3.1) * 30.0));
	c = mix(c, sombra, m * 0.88);
	brillo += vec3(destello * m * 0.6);
	// Delineador y máscara (sobre el ojo abierto; con el párpado cerrado quedan tapados).
	vec4 pd = con_relleno(tb, completo_b.r, c_delineador);
	c = mix(c, pd.rgb, z2.r * pd.a * frente * 0.95 * (1.0 - tapa) * (1.0 - ala));
	float pestanas = smoothstep(0.5, 0.18, l);
	vec4 pm = con_relleno(capa(texture(trazos_c, uvm)), completo_b.g, c_mascara);
	c = mix(c, pm.rgb * 0.85, z2.g * pm.a * frente * pestanas * 0.95 * (1.0 - tapa) * (1.0 - ala));
	// Línea del ojo cerrado (con el color del delineador si se pintó).
	c = mix(c, mix(vec3(0.03, 0.012, 0.016), c_delineador, delineado * 0.9), linea * frente_ojo);
	// Labial: el color con el volumen de los labios (luces y sombras), gloss en las luces y destellitos que titilan.
	// (llega también a lo que mira casi de canto, como el párpado: el pliegue de abajo del labio y el escalón del
	// labio de arriba sobre el surco. Con "frente" ahí no caía pintura y, con la boca abierta, el labio pintado que
	// baja pasa justo por encima: quedaba cruzado por un arco del color del labio sin pintar, "como si la pintura
	// no estuviera en la capa de arriba")
	vec4 pl = con_relleno(ta, completo_a.r, c_labios);
	m = z.r * pl.a * frente_ojo;
	vec3 labial = pl.rgb * (0.22 + 1.25 * l);
	vec2 lcell = floor(uvm * vec2(900.0, 1100.0));
	float chispa = step(0.94, hash(lcell + 7.7)) * (0.5 + 0.5 * sin(TIME * 6.0 + hash(lcell) * 25.0));
	float gloss = smoothstep(0.6, 0.86, l) * 0.6 + chispa * 0.35;
	c = mix(c, labial, m * 0.96);
	brillo += vec3(gloss) * m * 0.5;
	// (Lo de adentro de la boca abierta va más abajo, después de la luz.)

	// Brillitos y stickers (libres). Los colores claros titilan. Se pegan en lo que se ve de frente: no en el pelo
	// que de frente queda tapado (un sticker en el cuello aparecería repetido en el pelo de atrás).
	float pega = de_frente * (1.0 - pelo * (1.0 - smoothstep(0.2, 0.6, z2.b)));
	pega *= step(0.0, uvm.x) * step(uvm.x, 1.0) * step(uvm.y, 1.0);  // abajo de la ficha no hay pintura (se estiraría)
	vec4 dd = texture(adornos, uvm);
	dd.rgb = entra(dd.rgb / max(dd.a, 0.001));  // se acumulan sobre transparente: vienen multiplicados por la opacidad
	float titila = step(0.8, lum(dd.rgb)) * (0.5 + 0.5 * sin(TIME * 8.0 + hash(floor(uvm * 260.0)) * 20.0));
	brillo += dd.rgb * dd.a * pega * 0.25 + vec3(0.3 * titila * dd.a * pega);

	// --- Luz, como en la ficha (ver tiny_brillo.gdshaderinc): cada material con su rampa de la sombra a la luz. En
	// el espacio de la cámara.
	vec3 nv = normalize(NORMAL);
	vec3 ojo = normalize(VIEW);
	vec3 arriba = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	vec3 hacia_piel = normalize((VIEW_MATRIX * vec4(LUZ_PIEL, 0.0)).xyz);
	vec3 hacia_pelo = normalize((VIEW_MATRIX * vec4(LUZ_PELO, 0.0)).xyz);
	float aire = al_aire(COLOR.b);
	// Luz de base: la de la ficha, en lo que mira de frente (canal A de zonas.png para la piel y la remera, y de
	// zonas2.png para el pelo; cada mapa sigue por fuera de su material con la luz de al lado, así la piel que de
	// frente queda bajo un mechón no pega un salto); en lo que mira de costado, la que sale de la forma. El pelo
	// que de frente queda tapado (z2.b: el pelo que sí se ve) además se oscurece según cuánto lo tapa el cuerpo.
	// (La luz de la ficha es suave: se puede usar también en lo que mira bastante de costado sin que se note el
	// estirón; cortada antes, al girar a Tiny quedaba una franja más clara en el costado del cuello.)
	// (Más abajo de la ficha, y a sus costados, sigue con la luz de su borde: los mapas no se repiten. Cortada ahí, a la
	// altura de la cadera quedaba un escalón de luz de lado a lado, que con la bandeja plegada se ve en celulares altos.)
	float usa = smoothstep(-0.45, 0.05, df);
	// (La prenda de un look ya trae su sombreado pintado: la luz de la ficha le llega casi pareja. Entera, medida para
	// la remera y el short de siempre, le transparentaba sus formas: el pecho más claro, una banda oscura. La luz
	// de la forma, la de lo que mira de costado, sí le llega: girada, el costado de la prenda se oscurece como la piel.)
	float luz_ficha = clamp((z.a * 255.0 - 32.0) / 223.0, 0.0, 1.0);
	luz_ficha = mix(luz_ficha, mix(0.75, 1.0, luz_ficha), prenda);
	luz_ficha = mix(luz_ficha, luz_ficha * (1.0 - luz_bajo.y) + luz_bajo.x, con_luz_bajo);  // (debajo de un vestido: ver luz_bajo)
	float lp = mix(luz_piel(nv, hacia_piel, aire, 0.62), luz_ficha, usa);
	float lh = mix(luz_pelo(nv, hacia_pelo, aire), clamp((z2.a * 255.0 - 32.0) / 223.0, 0.0, 1.0), usa);
	lh = pow(lh, 1.2) * mix(mix(0.45, 1.0, aire), 1.0, z2.b);  // (un poco más de hondura entre los mechones)
	lp = mix(lp, max(lp, 0.88), z.r * frente_ojo * 0.75);      // los labios, bien iluminados (en la ficha resaltan)
	lp *= mix(1.0, RELLENO_LUZ, relleno);  // la luz de la ficha en la remera es más fuerte que la de la piel: sin esto, el relleno queda pálido
	// (debajo de la ropa modelada: la luz de la ficha ahí es la de la remera blanca; va la que sale de la forma, la
	// misma que lleva la piel de al lado cuando mira de costado)
	// (a medias con una luz pareja: el borde de la remera tiene un escaloncito en la malla, y con la luz de la forma
	// entera quedaba dibujado como una línea)
	// (solo si la malla no trae la luz de esa piel, luz_bajo: un conjunto sin el cuerpo limado, o --sin=liso)
	lp = mix(lp, mix(luz_piel(nv, hacia_piel, aire, 0.62), 0.84, 0.55) * sin_tela_luz, sin_tela * (1.0 - con_luz_bajo));
	lp *= 1.0 - sombra_ropa * sombra_ropa_fuerza;  // el ruedo sobre las piernas, la manga sobre la mano, el cuello
	vec3 col = mix(piel_con_luz(c, lp), tela_con_luz(c, lp), tela);
	if (pelo > 0.001) {
		// las bandas de brillo se mueven cuando Tiny gira; el relieve de las hebras las quiebra de a una
		float hebra = clamp(l / 0.42, 0.0, 1.3);
		// (el relieve sale de la textura un poco desenfocada: punto por punto daba un brillo con granitos)
		float alto_hebra = lum(entra(textureLod(albedo_tex, UV, pelo_lod).rgb));
		// Las hebras, más marcadas: cada punto comparado con su alrededor (la misma textura desenfocada). Con la luz
		// nueva el pelo se veía más liso que antes.
		c *= mix(1.0, clamp(l / max(alto_hebra, 0.03), 0.6, 1.5), pelo_detalle);
		float bandas = bandas_pelo(relieve(nv, VERTEX, alto_hebra, pelo_relieve), arriba, hacia_pelo, ojo,
			clamp((l - 0.3) * 3.0, -1.0, 1.0));
		col = mix(col, pelo_con_luz(c, lh, bandas, tinte_pelo, hebra), pelo);
	}
	// Un borde de luz suave en el contorno (también se mueve al girar).
	float borde = pow(1.0 - clamp(dot(nv, ojo), 0.0, 1.0), 3.0);
	col += borde * mix(vec3(0.1, 0.075, 0.07), col * 0.35, pelo) * (1.0 - tela);
	// Brillos suaves: la piel (frente, nariz, pómulos, hombros), los labios húmedos (el labial brilla más) y los ojos.
	float nh = max(dot(nv, normalize(hacia_piel + ojo)), 0.0);
	col += vec3(1.0, 0.95, 0.92) * (pow(nh, 12.0) * 0.035 * (1.0 - pelo) * (1.0 - tela));
	// (el brillo de los labios va en el de abajo, como en la ficha: sobre la línea entre los labios la lavaba y
	// la boca quedaba con una franja pálida en el medio)
	float labio_abajo = smoothstep(0.5, 5.0, d_boca - baja);
	// (con la boca abierta, solo donde el relieve es labio de verdad: los labios pintados se corren pero el relieve
	// no, y sobre el pliegue de abajo del labio el brillo salía como un arco fino y claro cruzando el labio)
	float relieve_labio = 1.0;
	if (habla > 0.001 && d_boca < 99.0) {
		relieve_labio = mix(1.0, texture(zonas, fp / vec2(ancho, alto)).r, smoothstep(0.0, 0.15, habla));
	}
	col += vec3(pow(nh, 36.0) * (0.2 * z.r * frente * labio_abajo + 0.45 * m) * relieve_labio);
	// Adentro de la boca abierta: sus colores tal cual, sin la luz de la piel ni el brillo de los labios (pasando por
	// ellos, el fondo quedaba gris con una mancha clara en el medio: el brillo del labio de abajo caía adentro).
	float dentro_boca = boca_abierta * frente_ojo;  // (en el surco entre los labios la malla mira casi de canto)
	col = mix(col, boca_col * mix(0.8, 1.0, lp), dentro_boca);
	brillo *= 1.0 - dentro_boca;
	float abierto = ojo_m * (1.0 - tapa);
	if (abierto > 0.001) {
		// la sombra del párpado sobre el ojo y dos reflejos, como los ojos de la ficha (con ojos_color la sombra va
		// más suave y los reflejos no: el iris ya viene con su sombra y sus reflejos dibujados)
		float propios = step(0.5, ojos_color_on);
		col *= 1.0 - mix(0.3, 0.14, propios) * abierto * (1.0 - smoothstep(0.03, 0.5, ojo_alto));
		vec2 ce = fp.x < eje ? ojos_centro.xy : ojos_centro.zw;
		float reflejo = smoothstep(7.0, 4.8, length(fp - ce - vec2(11.0, -13.0)))
			+ 0.45 * smoothstep(3.4, 2.0, length(fp - ce - vec2(-9.0, 10.0)));
		col = mix(col, vec3(1.0), clamp(reflejo, 0.0, 1.0) * abierto * (1.0 - propios));
	}
	if (ojos_color_on > 0.5) {
		// Adentro del ojo (el blanco y el iris), los colores de ojos_color tal cual, sin la luz de la piel: ahí la luz
		// de la ficha es la de la piel de alrededor a la sombra, y el iris quedaba apagado y el blanco, gris. Solo la
		// sombra del párpado de arriba. (El párpado que baja y su línea van por encima.)
		float dentro = ojo_tex.a * ojo_m * (1.0 - tapa) * (1.0 - linea);
		col = mix(col, entra(ojo_tex.rgb) * (1.0 - 0.16 * (1.0 - smoothstep(0.03, 0.5, ojo_alto))), dentro);
	}
	// Los stickers y los brillitos van encima de todo, con su color (apenas más oscuros en la sombra): si pasaran
	// por la luz de la piel o del pelo se teñirían, y el brillo del pelo los taparía.
	col = mix(col, dd.rgb * mix(0.78, 1.0, mix(lp, lh, pelo)), dd.a * pega);
	ALBEDO = sale(col + brillo);
}
