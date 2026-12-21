// El calzado de Tiny en la Carrera: las zapatillas de correr modeladas (art_source/ropa3d/zapatillas, del look
// ADVENTURE de Diseño). Su textura trae los colores del diseño tal cual; la luz es la de la ropa (la rampa de la tela
// de tiny_brillo.gdshaderinc, sin las luces del motor), con un brillo suave y un borde de luz.
shader_type spatial;
render_mode unshaded, cull_back;

#include "res://scripts/carrera/tiny_carrera.gdshaderinc"

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform float viveza = 1.22;    // cuánto más vivos que la textura (los rollers van con 1: su diseño es pastel)

void fragment() {
	// (los pasteles del diseño, un poco más vivos: de lejos, con la luz clara del paseo, se lavaban)
	vec3 c = mas_color(entra(texture(albedo_tex, UV).rgb), viveza);
	vec3 nv = normalize(NORMAL);
	vec3 ojo = normalize(VIEW);
	vec3 sol = normalize((VIEW_MATRIX * vec4(SOL, 0.0)).xyz);
	// (la sombra propia, horneada en el color de los vértices: entre el cuello y la lengüeta, debajo de los cordones)
	float aire = smoothstep(0.22, 0.85, COLOR.r);
	float lp = smoothstep(-0.5, 0.85, dot(nv, sol)) * mix(0.45, 1.0, aire);
	vec3 col = tela_con_luz(c, lp);
	float nh = max(dot(nv, normalize(sol + ojo)), 0.0);
	col += vec3(1.0, 0.98, 0.96) * (pow(nh, 16.0) * 0.05);
	float borde = pow(1.0 - clamp(dot(nv, ojo), 0.0, 1.0), 3.0);
	col += borde * vec3(0.08, 0.07, 0.09);
	ALBEDO = sale(mix(col, vec3(1.0), destello * 0.65));
}
