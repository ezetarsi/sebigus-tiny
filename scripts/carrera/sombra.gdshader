// Sombra redonda y suave apoyada en el piso, debajo de Tiny y de cada cosa (sin sombras de verdad: son caras para
// el celular y estas alcanzan para que nada parezca flotar). Sigue la curva del camino.
shader_type spatial;
render_mode unshaded, cull_back, world_vertex_coords, blend_mix, depth_draw_never;

#include "res://scripts/carrera/mundo.gdshaderinc"

uniform float fuerza = 0.3;

void vertex() {
	lejos = -VERTEX.z;
	VERTEX = curvar(VERTEX);
}

void fragment() {
	float d = length(UV - vec2(0.5)) * 2.0;
	ALBEDO = de_lineal(a_lineal(vec3(0.34, 0.2, 0.5)), OUTPUT_IS_SRGB);
	ALPHA = fuerza * (1.0 - smoothstep(0.3, 1.0, d)) * (1.0 - smoothstep(niebla_desde, niebla_hasta, lejos));
}
