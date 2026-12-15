// El terreno de los costados del camino en los lugares con luz: la arena de la playa, la nieve, el glaseado del
// reino de dulces, el musgo del bosque, el fondo del mar. Lomas suaves, manchas y granito fino, ondas que se ven con
// el sol y una franja mojada (más oscura) donde llega el agua. Según el lugar, además: brillitos que titilan (nieve,
// azúcar), motas de colores (granas de repostería) y las luces del agua moviéndose en el fondo (el mar).
shader_type spatial;
render_mode cull_back, world_vertex_coords, ambient_light_disabled, specular_disabled;

#include "res://scripts/carrera/lugar.gdshaderinc"

uniform sampler2D grano : filter_linear_mipmap, repeat_enable;                  // ruido: manchas y granito
uniform sampler2D ondas : hint_normal, filter_linear_mipmap, repeat_enable;     // las ondas (mapa de relieve)
uniform vec3 clara : source_color = vec3(1.0, 0.9, 0.7);
uniform vec3 oscura : source_color = vec3(0.96, 0.79, 0.56);
uniform vec3 mojada : source_color = vec3(0.8, 0.62, 0.43);
uniform float marea = 0.0;       // cuánto sube y baja el agua (m), lo mismo que en el líquido
uniform float relieve = 1.1;     // cuánto se marcan las ondas
uniform float brillitos = 0.0;   // puntitos de luz que titilan
uniform float motas = 0.0;       // granas de colores
uniform float causticas = 0.0;   // las luces del agua en el fondo

varying vec2 en;     // dónde está el punto: x y metros desde la largada
varying float alto;  // su altura

float azar(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

void vertex() {
	float s = corrido - VERTEX.z;
	en = vec2(VERTEX.x, s);
	alto = alto_terreno(VERTEX.x, s);
	float e = 0.4;
	float dx = alto_terreno(VERTEX.x + e, s) - alto_terreno(VERTEX.x - e, s);
	float ds = alto_terreno(VERTEX.x, s + e) - alto_terreno(VERTEX.x, s - e);
	NORMAL = normalize(vec3(-dx, 2.0 * e, ds));
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, 1.0);
	VERTEX.y += alto;
	lejos = -VERTEX.z;
	VERTEX = curvar(VERTEX);
}

void fragment() {
	float manchas = texture(grano, en * 0.045).r;
	float fino = texture(grano, en * 0.9).r;
	vec3 c = mix(oscura, clara, smoothstep(0.3, 0.75, manchas));
	c *= 0.94 + 0.12 * fino;
	// mojada: una franja por encima del agua, que sigue a la marea un poco atrasada
	float orilla = nivel + marea * 0.6;
	float agua_cerca = (1.0 - smoothstep(orilla + 0.015, orilla + 0.11, alto)) * step(0.001, baja);
	c = mix(c, mojada, agua_cerca * 0.85);
	vec3 luz_de_mas = vec3(0.0);
	if (motas > 0.0) {  // granas: una por celda, corrida al azar, de cuatro colores
		vec2 celda = floor(en * 9.0);
		vec2 dentro = fract(en * 9.0) - 0.5 - (vec2(azar(celda), azar(celda + 7.3)) - 0.5) * 0.5;
		float giro = azar(celda + 3.1) * 6.283;
		vec2 g = vec2(dentro.x * cos(giro) - dentro.y * sin(giro), dentro.x * sin(giro) + dentro.y * cos(giro));
		float grana = (1.0 - smoothstep(0.1, 0.16, abs(g.x))) * (1.0 - smoothstep(0.03, 0.06, abs(g.y)));
		float cual = azar(celda + 11.7);
		vec3 tono = cual < 0.25 ? vec3(0.95, 0.44, 0.71) : (cual < 0.5 ? vec3(0.34, 0.82, 0.78) : (cual < 0.75 ? vec3(1.0, 0.84, 0.36) : vec3(0.77, 0.66, 0.95)));
		c = mix(c, entra_color(tono, OUTPUT_IS_SRGB), grana * step(0.45, azar(celda + 1.9)) * motas * (1.0 - smoothstep(22.0, 40.0, lejos)));
	}
	if (brillitos > 0.0) {  // puntitos que se prenden y se apagan (cada uno a su tiempo)
		vec2 celda = floor(en * 26.0);
		float titila = pow(max(sin(TIME * 2.3 + azar(celda) * 40.0), 0.0), 12.0);
		luz_de_mas += vec3(1.0) * step(0.965, azar(celda + 5.5)) * titila * brillitos * (1.0 - smoothstep(14.0, 30.0, lejos));
	}
	if (causticas > 0.0) {  // la red de luz que hace el agua en el fondo
		float a = texture(grano, en * 0.16 + vec2(TIME * 0.03, TIME * 0.017)).r;
		float b = texture(grano, en * 0.23 - vec2(TIME * 0.022, TIME * 0.031)).r;
		float red = 1.0 - smoothstep(0.0, 0.07, abs(a - b));
		luz_de_mas += vec3(0.75, 1.0, 0.95) * red * 0.3 * causticas;
	}
	NORMAL_MAP = texture(ondas, en * vec2(0.42, 0.13)).rgb;
	NORMAL_MAP_DEPTH = mix(relieve, 0.15, agua_cerca);
	float f = cuanta_niebla();
	ALBEDO = c * (1.0 - f);
	EMISSION = niebla * f + luz_de_mas * c * (1.0 - f);
	ROUGHNESS = 1.0;
}

void light() {
	DIFFUSE_LIGHT += luz_lugar(NORMAL, LIGHT, ATTENUATION);
}
