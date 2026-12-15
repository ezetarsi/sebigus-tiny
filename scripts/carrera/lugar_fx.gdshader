// Las chispas de los lugares con luz: cuadraditos que siempre miran a la cámara y se suman a lo que hay detrás (luz,
// no pintura). Tres clases (Formas.chispa): estrellas de cuatro puntas que titilan (el azúcar, las bolas del árbol de
// Navidad, la bola de espejos); puntos de luz que suben y se pierden (las esporas de los hongos mágicos, las burbujas
// del fondo del mar, las chispas del show); y resplandores redondos que laten (alrededor de lo que da luz).
// En la malla: la posición es el centro, la normal trae la esquina y el color, R = su momento (para que no vayan
// todas juntas), G = el tamaño en metros dividido 4, B = la clase (0 estrella, 0,5 sube, 1 resplandor) y A = cuál de
// los cuatro colores del lugar (0, 1/3, 2/3, 1). Crecen con el tamaño de la cosa que las lleva.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, skip_vertex_transform;

#include "res://scripts/carrera/mundo.gdshaderinc"

uniform float corrido = 0.0;
uniform vec3 tono0 : source_color = vec3(1.0, 0.93, 0.62);
uniform vec3 tono1 : source_color = vec3(1.0, 0.6, 0.85);
uniform vec3 tono2 : source_color = vec3(0.55, 0.9, 1.0);
uniform vec3 tono3 : source_color = vec3(0.75, 0.6, 1.0);
uniform float sube = 2.0;     // cuántos metros suben las que suben
uniform float burbuja = 0.0;  // 1: las que suben son burbujas (un aro con su brillito), no puntos de luz
uniform float apuro = 1.0;    // qué tan rápido suben (las chispas del show, más que las esporas)
uniform float fuerza = 1.0;

const float HALO = 0.8;  // el cuadrado de un resplandor, respecto del tamaño pedido

varying vec2 esquina;
varying float vida;
varying float clase;
varying vec3 tinte;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float tam = length(MODEL_MATRIX[0].xyz);
	float f = COLOR.r;
	clase = COLOR.b;
	float cual = COLOR.a * 3.0;
	tinte = cual < 0.5 ? tono0 : (cual < 1.5 ? tono1 : (cual < 2.5 ? tono2 : tono3));
	float s = corrido - NODE_POSITION_WORLD.z;  // metros desde la largada: no cambia mientras el mundo corre
	float lado = COLOR.g * 4.0 * tam;
	float giro = 0.0;
	if (clase < 0.25) {  // la estrella: aparece, brilla y se va
		float t = fract(TIME * (0.55 + 0.35 * f) + f * 7.3 + s * 0.17);
		vida = pow(sin(t * 3.14159), 4.0);
		giro = TIME * 0.9 + f * 6.0;
		lado *= 0.35 + 0.65 * vida;
	} else if (clase < 0.75) {  // la que sube: sale, sube meciéndose y se pierde
		float t = fract(TIME * (0.16 + 0.14 * f) * apuro + f * 9.7 + s * 0.13);
		w.y += t * sube * tam * (0.55 + 0.9 * fract(f * 5.3));
		w.x += sin(TIME * 1.3 + f * 20.0 + t * 5.0) * 0.22 * t * tam;
		w.z += cos(TIME * 1.1 + f * 33.0 + t * 4.0) * 0.16 * t * tam;
		vida = smoothstep(0.0, 0.12, t) * (1.0 - smoothstep(0.6, 1.0, t));
		lado *= 0.6 + 0.6 * t;
	} else {  // el resplandor: late (su cuadrado va más chico: lo de afuera casi no daba luz y se pagaba igual)
		vida = 0.72 + 0.28 * sin(TIME * (1.6 + 2.0 * f) + f * 40.0 + s);
		lado *= HALO;
	}
	lejos = -w.z;
	esquina = sign(NORMAL.xy);  // (el motor guarda las normales de largo 1: la esquina es su signo)
	vec2 e = vec2(esquina.x * cos(giro) - esquina.y * sin(giro), esquina.x * sin(giro) + esquina.y * cos(giro));
	VERTEX = (VIEW_MATRIX * vec4(curvar(w), 1.0)).xyz + vec3(e * lado, 0.0);
	NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	// (solo la forma de su clase, y sin potencias: son muchos pixeles sumados, sobre todo los resplandores)
	float d = length(esquina);
	float forma;
	if (clase < 0.25) {  // la estrella de cuatro puntas
		vec2 p = abs(esquina);
		float rayos = max(1.0 - p.x * 8.0, 0.0) * max(1.0 - p.y, 0.0) + max(1.0 - p.y * 8.0, 0.0) * max(1.0 - p.x, 0.0);
		float medio = max(1.0 - d * 2.2, 0.0);
		forma = clamp(rayos * rayos * 1.2 + medio * medio * 1.6, 0.0, 1.0);
	} else if (clase < 0.75) {  // la que sube: un punto de luz o una burbuja
		float a = max(1.0 - d, 0.0);
		float b = max(1.0 - d * 2.6, 0.0);
		forma = a * a * 0.9 + b * b * 0.7;
		if (burbuja > 0.5) {
			float brillo = max(1.0 - length(esquina - vec2(-0.3, 0.35)) * 3.2, 0.0);
			forma = mix(forma, smoothstep(0.55, 0.8, d) * (1.0 - smoothstep(0.86, 1.0, d)) * 0.7 + brillo * brillo, burbuja);
		}
	} else {  // el resplandor (su cuadrado es más chico: la distancia se mide en el tamaño pedido)
		float a = max(1.0 - d * HALO, 0.0) * (1.0 - smoothstep(0.82, 1.0, d));
		forma = a * a * (0.82 + 0.18 * a) * 0.6;
	}
	ALBEDO = tinte;
	ALPHA = forma * vida * fuerza * (1.0 - smoothstep(niebla_desde, niebla_hasta, lejos));
}
