// El camino por el que se corre en los lugares con luz, con las rayitas que separan los tres carriles. Según el
// lugar (`estilo`): 0, la rambla de madera de la playa (tablas atravesadas con su veta y sus junturas); 1, galletitas
// (el reino de dulces: baldosas de bizcocho con el borde redondeado); 2, nieve pisada (con las huellas de los trineos
// y brillitos); 3, el sendero del bosque (tierra lisa); 4, la pasarela del show (baldosas de luz que
// laten en ola); 5, la arena del fondo del mar (con las luces del agua); 6, el paseo del parque (baldosones rosas
// de borde redondeado, en franjas de dos tonos).
shader_type spatial;
render_mode cull_back, world_vertex_coords, ambient_light_disabled, specular_disabled;

#include "res://scripts/carrera/lugar.gdshaderinc"

uniform sampler2D grano : filter_linear_mipmap, repeat_enable;
uniform int estilo = 0;
uniform vec3 clara : source_color = vec3(0.96, 0.8, 0.6);
uniform vec3 oscura : source_color = vec3(0.86, 0.66, 0.47);
uniform vec3 raya_color : source_color = vec3(1.0, 0.985, 0.96);
uniform float tabla = 0.4;    // ancho de cada tabla o baldosa (m)
uniform float carril = 1.15;  // metros entre el medio de un carril y el del de al lado

varying vec2 en;  // x y metros desde la largada

float azar(float n) {
	return fract(sin(n * 127.1) * 43758.5453);
}

float azar2(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

void vertex() {
	en = vec2(VERTEX.x, corrido - VERTEX.z);
	lejos = -VERTEX.z;
	VERTEX = curvar(VERTEX);
}

void fragment() {
	vec3 c = clara;
	vec3 luz_propia = vec3(0.0);
	float veta = texture(grano, vec2(en.x * 0.35, en.y * 3.2)).r;
	float ruido = texture(grano, en * 0.21).r;
	float cerca = 1.0 - smoothstep(22.0, 42.0, lejos);
	if (estilo == 0) {  // tablas atravesadas
		float cual = floor(en.y / tabla);
		float t = fract(en.y / tabla);
		c = mix(oscura, clara, azar(cual));
		veta = texture(grano, vec2(en.x * 0.35 + azar(cual + 7.0), en.y * 3.2)).r;
		c *= 0.9 + 0.2 * veta;
		float ancho = clamp(fwidth(en.y) / tabla, 0.02, 0.5);
		c *= mix(0.62, 1.0, smoothstep(0.0, 0.035 + ancho, t) * smoothstep(0.0, 0.035 + ancho, 1.0 - t));
	} else if (estilo == 1) {  // galletitas: baldosas cuadradas de borde redondeado, con sus agujeritos
		vec2 g = en / 0.625 + vec2(3.0, 0.0);
		vec2 cual = floor(g);
		vec2 d = abs(fract(g) - 0.5);
		float borde = smoothstep(0.5, 0.4, max(d.x, d.y));
		c = mix(oscura, clara, 0.35 + 0.65 * azar2(cual)) * (0.93 + 0.14 * ruido);
		c = mix(oscura * 0.72, c, mix(1.0, borde, cerca));
		vec2 h = abs(fract(g * 3.0) - 0.5);
		c *= 1.0 - 0.16 * (1.0 - smoothstep(0.07, 0.12, length(h))) * step(max(d.x, d.y), 0.34) * cerca;
	} else if (estilo == 2) {  // nieve pisada: lisa, con huellas largas y brillitos
		float huella = texture(grano, vec2(en.x * 1.6, en.y * 0.05)).r;
		c = mix(oscura, clara, smoothstep(0.3, 0.7, huella) * 0.7 + 0.3 * ruido);
		vec2 celda = floor(en * 24.0);
		luz_propia += vec3(1.0) * step(0.97, azar2(celda)) * pow(max(sin(TIME * 2.3 + azar2(celda + 3.0) * 40.0), 0.0), 12.0) * 0.6 * cerca;
	} else if (estilo == 3) {  // sendero: tierra lisa (Ezequiel, 02/12/2026: sin las piedras redondas)
		c = mix(oscura, clara, smoothstep(0.3, 0.7, ruido)) * (0.92 + 0.16 * veta);
	} else if (estilo == 4) {  // pasarela: baldosas de luz que laten en ola hacia adelante
		vec2 g = en / 0.625 + vec2(3.0, 0.0);
		vec2 cual = floor(g);
		vec2 d = abs(fract(g) - 0.5);
		float m = max(d.x, d.y);
		float dentro = smoothstep(0.48, 0.42, m);
		float ola = 0.5 + 0.5 * sin(cual.y * 0.9 - TIME * 4.0 + cual.x * 0.7);
		float tono = fract(cual.y * 0.13 + cual.x * 0.31 + TIME * 0.05);
		vec3 neon = tono < 0.34 ? vec3(1.0, 0.3, 0.75) : (tono < 0.67 ? vec3(0.55, 0.4, 1.0) : vec3(0.25, 0.9, 0.95));
		c = oscura;
		// Neón (Ezequiel, 02/12/2026: "se le puede poner un poquito más de neon?"; probé con un tubo en el borde
		// de cada baldosa y lo corrigió: "toda la baldosa y no solo los bordes [...] el neon tiene que ser leve y
		// solo estar el neon cuando se enciende la baldosa"). Cuando la ola prende una baldosa, toda ella suma una
		// luz más blanca, suave, que alcanza a clarear un poco la juntura de alrededor; apagada, queda como antes.
		float encendida = smoothstep(0.5, 1.0, ola);
		luz_propia += entra_color(neon, OUTPUT_IS_SRGB) * dentro * (0.12 + 0.5 * ola * ola)
			+ entra_color(mix(neon, vec3(1.0), 0.35), OUTPUT_IS_SRGB) * encendida * mix(0.1, 0.22, dentro);
	} else if (estilo == 6) {  // el paseo del parque: cuatro baldosones a lo ancho, en franjas de dos tonos cada 2 m
		vec2 g = vec2(en.x / 0.9375 + 2.0, en.y);
		vec2 cual = floor(g);
		vec2 d = abs(fract(g) - 0.5);
		float dentro = smoothstep(0.5, 0.45, max(d.x, d.y));
		float franja = step(0.5, fract(cual.y * 0.25));
		c = mix(clara, oscura, franja) * (0.965 + 0.07 * ruido);
		c = mix(c * vec3(0.9, 0.84, 0.9), c, mix(1.0, dentro, cerca));  // la juntura, apenas más oscura
		c = mix(c, vec3(1.0), 0.1 * smoothstep(0.36, 0.2, length(fract(g) - vec2(0.38, 0.4))) * cerca);  // un brillo suave
	} else {  // arena del fondo del mar, con las luces del agua
		c = mix(oscura, clara, smoothstep(0.3, 0.75, ruido)) * (0.94 + 0.12 * veta);
		float a = texture(grano, en * 0.16 + vec2(TIME * 0.03, TIME * 0.017)).r;
		float b = texture(grano, en * 0.23 - vec2(TIME * 0.022, TIME * 0.031)).r;
		luz_propia += vec3(0.75, 1.0, 0.95) * (1.0 - smoothstep(0.0, 0.07, abs(a - b))) * 0.3 * c;
	}
	// las rayitas entre los carriles: un metro sí, un metro no
	float dx = abs(abs(en.x) - carril * 0.5);
	float raya = (1.0 - smoothstep(0.035, 0.05 + fwidth(en.x), dx)) * step(fract(en.y * 0.5 + 0.06), 0.44);
	c = mix(c, raya_color, raya * (0.78 + 0.16 * veta));
	if (estilo == 4) {
		luz_propia += raya_color * raya * 0.8;
	}
	float f = cuanta_niebla();
	ALBEDO = c * (1.0 - f);
	EMISSION = niebla * f + luz_propia * (1.0 - f);
}

void light() {
	DIFFUSE_LIGHT += luz_lugar(NORMAL, LIGHT, ATTENUATION);
}
