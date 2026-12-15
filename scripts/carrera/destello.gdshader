// Destellitos: estrellas de cuatro puntas que titilan alrededor de las moneditas y del corazón de la vida (y el
// resplandor que late detrás del corazón). Cada una es un cuadradito que siempre mira a la cámara; se suman a lo
// que hay detrás (luz, no pintura). En la malla (Formas.destello): la posición es el centro, la normal trae la
// esquina (x e y de -1 a 1) y el color, R = su momento (para que no titilen todas juntas), G = el tamaño en metros,
// B = 1 si es un resplandor redondo en vez de una estrella.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, skip_vertex_transform;

#include "res://scripts/carrera/mundo.gdshaderinc"

uniform float corrido = 0.0;
uniform vec3 color : source_color = vec3(1.0, 0.93, 0.62);

varying vec2 esquina;
varying float vida;
varying float redondo;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	lejos = -w.z;
	redondo = COLOR.b;
	float s = corrido - NODE_POSITION_WORLD.z;
	float t = fract(TIME * (0.55 + 0.35 * COLOR.r) + COLOR.r * 7.3 + s * 0.17);
	float chispa = pow(sin(t * 3.14159), 4.0);              // la estrella: aparece, brilla y se va
	float late = 0.72 + 0.28 * sin(TIME * 6.8);             // el resplandor: late
	vida = mix(chispa, late, redondo);
	float giro = (TIME * 0.9 + COLOR.r * 6.0) * (1.0 - redondo);
	esquina = NORMAL.xy;
	vec2 e = vec2(esquina.x * cos(giro) - esquina.y * sin(giro), esquina.x * sin(giro) + esquina.y * cos(giro));
	float lado = COLOR.g * mix(0.35 + 0.65 * chispa, 0.9 + 0.1 * late, redondo);
	VERTEX = (VIEW_MATRIX * vec4(curvar(w), 1.0)).xyz + vec3(e * lado, 0.0);
	NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec2 p = abs(esquina);
	float rayos = max(1.0 - p.x * 8.0, 0.0) * max(1.0 - p.y, 0.0) + max(1.0 - p.y * 8.0, 0.0) * max(1.0 - p.x, 0.0);
	float medio = max(1.0 - length(esquina) * 2.2, 0.0);
	float estrella = clamp(rayos * rayos * 1.2 + medio * medio * 1.6, 0.0, 1.0);
	float halo = pow(max(1.0 - length(esquina), 0.0), 2.2) * 0.55;
	float a = mix(estrella, halo, redondo) * vida * (1.0 - smoothstep(niebla_desde, niebla_hasta, lejos));
	ALBEDO = color;
	ALPHA = a;
}
