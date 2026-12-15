// La ropa de Tiny en la Carrera (vestidos, tutú, buzo, pantalón: las prendas modeladas de art_source/ropa3d). De dos
// lados: una falda se ve también por dentro, más oscura. Sin las luces del motor: la luz sale de la forma, con el
// relieve de la tela (el mapa de relieve de Meshy: los puntos del tejido, las costuras) y la sombra propia de la
// prenda, horneada en el color de los vértices (R: de 0, tapado, a 1, al aire: los pliegues, debajo del buzo abolsado,
// el revés de la pollera; tools/tiny3d/ropa_conjunto.py, shade_skin). Es lo mismo que en el Maquillaje
// (tiny_prenda.gdshader); antes llevaba solo el color con una luz pareja y se veía chata.
shader_type spatial;
render_mode unshaded, cull_disabled;

#include "res://scripts/carrera/tiny_carrera.gdshaderinc"

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D relieve_tex : hint_normal, filter_linear_mipmap, repeat_enable;
uniform float con_relieve = 0.0;      // 1 si la prenda trae su mapa de relieve
uniform float relieve_fuerza = 1.0;
uniform float sombra_propia = 1.0;    // cuánto pesa la sombra horneada (0 = como antes)
const vec3 ROPA_SOMBRA = vec3(0.56, 0.53, 0.68);   // la tela en sombra (hacia el violeta, como las sombras del paseo)
const vec3 ROPA_LUZ = vec3(1.04, 1.03, 1.02);

void fragment() {
	vec3 c = mas_color(entra(texture(albedo_tex, UV).rgb), 1.12);
	vec3 nv = normalize(NORMAL);
	if (con_relieve > 0.5) {
		// (Godot guarda los mapas de relieve con dos canales: el tercero se rehace)
		vec2 xy = (texture(relieve_tex, UV).rg * 2.0 - 1.0) * relieve_fuerza;
		float z = sqrt(max(1.0 - dot(xy, xy), 0.05));
		nv = normalize(TANGENT * xy.x + BINORMAL * xy.y + nv * z);
	}
	if (!FRONT_FACING) {
		nv = -nv;
	}
	vec3 ojo = normalize(VIEW);
	vec3 sol = normalize((VIEW_MATRIX * vec4(SOL, 0.0)).xyz);
	// (el revés que asoma: en las prendas de dos capas es la de adentro, que atraviesa la de afuera en algún punto. Su
	// sombra propia es casi negra, porque mira al cuerpo: ahí no se usa, y la motita queda del color de alrededor)
	float aire = FRONT_FACING ? mix(1.0, smoothstep(0.22, 0.85, COLOR.r), sombra_propia) : 1.0;
	float lp = smoothstep(-0.3, 0.92, dot(nv, sol)) * mix(0.3, 1.0, aire);
	vec3 col = c * mix(ROPA_SOMBRA, ROPA_LUZ, lp) * (FRONT_FACING ? 1.0 : 0.94);
	float nh = max(dot(nv, normalize(sol + ojo)), 0.0);
	col += vec3(1.0, 0.98, 0.96) * (pow(nh, 14.0) * 0.06 * aire);
	float borde = pow(1.0 - clamp(dot(nv, ojo), 0.0, 1.0), 3.0);
	col += borde * vec3(0.08, 0.07, 0.09) * aire;
	ALBEDO = sale(mix(col, vec3(1.0), destello * 0.65));
}
