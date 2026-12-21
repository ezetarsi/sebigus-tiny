// Las moneditas y el corazón de la vida de la Carrera: brillan. El color sale de los vértices (o de la textura del
// modelo, `con_textura` = 1) con la misma luz de juguete del mundo, y encima: un reflejo de cielo falso (lo que mira
// hacia arriba se aclara, como un metal pulido), un brillo fuerte del sol, un borde de luz y una banda de luz que
// cruza la pieza cada tanto. La banda viaja de una monedita a la siguiente (va con los metros del recorrido).
// Pedido de Ezequiel (01/12/2026): "mejorar las moneditas y los corazones [...] Más brillo".
shader_type spatial;
render_mode unshaded, cull_back, world_vertex_coords;

#include "res://scripts/carrera/mundo.gdshaderinc"

uniform float corrido = 0.0;   // metros que avanzó el mundo
uniform float metal = 1.0;     // cuánto refleja: las moneditas, mucho; el corazón, menos
uniform float pulso = 0.0;     // cuánto late la luz propia (el corazón)
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform float con_textura = 0.0;
uniform float viveza = 1.0;     // cuánto color respecto de la textura (los rollers, menos: su textura vino más saturada que su diseño)

const vec3 SOL = vec3(-0.42, 0.78, 0.46);  // hacia la luz (la misma del mundo)

varying vec3 nw;
varying vec3 pw;
varying vec3 rel;    // el punto respecto del centro de la pieza
varying float fase;  // en qué momento de la vuelta le pasa la banda de luz

void vertex() {
	nw = NORMAL;
	lejos = -VERTEX.z;
	rel = VERTEX - NODE_POSITION_WORLD;
	fase = (corrido - NODE_POSITION_WORLD.z) * 0.09;
	VERTEX = curvar(VERTEX);
	pw = VERTEX;
}

void fragment() {
	vec3 c = a_lineal(COLOR.rgb);
	if (con_textura > 0.5) {
		vec3 t = texture(albedo_tex, UV).rgb;
		c = OUTPUT_IS_SRGB ? a_lineal(t) : t;
		c = max(mix(vec3(dot(c, vec3(0.2126, 0.7152, 0.0722))), c, viveza), vec3(0.0));
	}
	vec3 n = normalize(nw);
	vec3 v = normalize(CAMERA_POSITION_WORLD - pw);
	vec3 sol = normalize(SOL);
	float luz = dot(n, sol) * 0.5 + 0.5;
	vec3 col = c * mix(vec3(0.66, 0.52, 0.62), vec3(1.1, 1.06, 1.0), smoothstep(0.15, 0.9, luz));
	// el cielo reflejado: lo que rebota hacia arriba se aclara; hacia abajo, toma el tono cálido del piso
	vec3 r = reflect(-v, n);
	col += c * metal * (0.42 * smoothstep(-0.1, 0.9, r.y) + 0.1 * smoothstep(0.2, -0.8, r.y));
	// el brillo del sol: un punto fuerte y un halo ancho
	float nh = max(dot(n, normalize(sol + v)), 0.0);
	col += vec3(1.0, 0.97, 0.86) * (pow(nh, 46.0) * 1.3 + pow(nh, 9.0) * 0.2) * (0.5 + 0.5 * metal);
	// el borde de luz
	col += vec3(1.0, 0.95, 0.82) * pow(1.0 - max(dot(n, v), 0.0), 3.0) * 0.4;
	// la banda de luz que cruza: en diagonal, un rato de cada vuelta
	float vuelta = fract(TIME * 0.42 - fase);
	float donde = (rel.x + rel.y) * 1.6 + 1.0 - vuelta * 5.0;
	col += vec3(1.0, 0.98, 0.9) * (1.0 - smoothstep(0.0, 0.16, abs(donde))) * 0.75;
	// la luz propia que late (el corazón)
	col += c * pulso * (0.18 + 0.18 * sin(TIME * 6.8));
	ALBEDO = de_lineal(con_niebla(col, OUTPUT_IS_SRGB), OUTPUT_IS_SRGB);
}
