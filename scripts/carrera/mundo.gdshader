// El mundo de la Carrera (piso, obstáculos, árboles, casitas, moneditas): el color de cada parte viene en los
// vértices (scripts/carrera/formas.gd), con una luz suave de juguete calculada acá (sin las luces del motor: es más
// liviano para el celular y todo queda con el mismo tono), la niebla hacia el color del cielo y la curva del camino.
shader_type spatial;
render_mode unshaded, cull_back, world_vertex_coords;

#include "res://scripts/carrera/mundo.gdshaderinc"

uniform float brillo = 0.0;  // las moneditas: un reflejo que se mueve cuando giran

const vec3 SOL = vec3(-0.42, 0.78, 0.46);  // hacia la luz: de arriba, desde atrás de la cámara y un poco de la izquierda

varying vec3 nw;
varying vec3 pw;

void vertex() {
	nw = NORMAL;
	lejos = -VERTEX.z;
	VERTEX = curvar(VERTEX);
	pw = VERTEX;
}

void fragment() {
	vec3 c = a_lineal(COLOR.rgb);
	vec3 n = normalize(nw);
	float luz = dot(n, normalize(SOL)) * 0.5 + 0.5;
	// de la sombra (tirando a violeta, como las sombras de los dibujos de Diseño) a la luz
	vec3 col = c * mix(vec3(0.6, 0.54, 0.76), vec3(1.07, 1.04, 1.0), smoothstep(0.18, 0.92, luz));
	col += c * 0.1 * max(n.y, 0.0);
	if (brillo > 0.0) {
		vec3 v = normalize(CAMERA_POSITION_WORLD - pw);
		col += vec3(1.0, 0.96, 0.82) * pow(max(dot(n, normalize(normalize(SOL) + v)), 0.0), 18.0) * brillo;
	}
	ALBEDO = de_lineal(con_niebla(col, OUTPUT_IS_SRGB), OUTPUT_IS_SRGB);
}
