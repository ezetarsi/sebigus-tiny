// La ropa modelada de Tiny en el Maquillaje (assets/ropa/<id>.glb: prendas y calzado quietos, en el espacio del modelo;
// tools/tiny3d/ropa_conjunto.py con ROPA_MAQ=1). Sin las luces del motor, como el cuerpo: la luz sale de la forma, con
// el relieve de la tela (el mapa de relieve de Meshy: los puntos del tejido, las costuras) y la sombra propia de la
// prenda, que viene horneada en el color de los vértices (R: de 0, tapado, a 1, al aire: los pliegues, debajo de un
// buzo abolsado, entre la manga y el cuerpo). De dos lados: una pollera o una manga se ven también por dentro, más
// oscuras (el revés de la tela no viene en la malla).
shader_type spatial;
render_mode unshaded, cull_disabled;

#include "res://scripts/makeup/tiny_brillo.gdshaderinc"

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D relieve_tex : hint_normal, filter_linear_mipmap, repeat_enable;
uniform float con_relieve = 0.0;      // 1 si la prenda trae su mapa de relieve
uniform float relieve_fuerza = 1.0;
const vec3 ROPA_SOMBRA = vec3(0.56, 0.53, 0.66);   // la tela en sombra (hacia el violeta, como las sombras de la ficha)
const vec3 ROPA_LUZ = vec3(1.05, 1.04, 1.03);

void fragment() {
	vec3 c = entra(texture(albedo_tex, UV).rgb);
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
	vec3 hacia = normalize((VIEW_MATRIX * vec4(LUZ_PIEL, 0.0)).xyz);
	float aire = smoothstep(0.22, 0.85, COLOR.r);
	float lp = smoothstep(-0.3, 0.92, dot(nv, hacia)) * mix(0.35, 1.0, aire);
	vec3 col = c * mix(ROPA_SOMBRA, ROPA_LUZ, lp);
	if (!FRONT_FACING) {
		col *= 0.7;
	}
	// un brillo suave y un borde de luz en el contorno, que se mueven al girar
	float nh = max(dot(nv, normalize(hacia + ojo)), 0.0);
	col += vec3(1.0, 0.98, 0.96) * (pow(nh, 18.0) * 0.05 * aire);
	float borde = pow(1.0 - clamp(dot(nv, ojo), 0.0, 1.0), 3.0);
	col += borde * vec3(0.07, 0.06, 0.08) * aire;
	ALBEDO = sale(col);
}
