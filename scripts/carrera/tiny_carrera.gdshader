// Tiny en la Carrera: el cuerpo (piel y ropa blanca) y la peluca. La textura de Meshy viene plana; la luz y el color
// salen de las rampas de la ficha (tiny_brillo.gdshaderinc), sin las luces del motor.
shader_type spatial;
render_mode unshaded, cull_back;

#include "res://scripts/carrera/tiny_carrera.gdshaderinc"

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform float es_pelo = 0.0;  // 1 en la peluca
// La máscara del conjunto, en el UV del cuerpo. Rojo: lo que queda escondido dentro del calzado o debajo de la ropa
// (negro) no se dibuja. Verde: la sombra que la ropa le hace al cuerpo (1 = sin sombra): el ruedo de la pollera sobre
// las piernas, la manga sobre la muñeca, el cuello (tools/tiny3d/ropa_conjunto.py, body_shade).
uniform sampler2D mascara : hint_default_white, filter_linear, repeat_enable;
uniform float con_mascara = 0.0;
uniform float sombra_ropa = 0.8;  // cuánto oscurece esa sombra
// (los mismos ajustes del pelo que lleva Meshy 4 en el Maquillaje: tiny_busto.json, "ajustes")
uniform float pelo_detalle = 0.25;
uniform float pelo_relieve = 0.002;
uniform float pelo_lod = 3.0;

void fragment() {
	float sin_sombra = 1.0;
	if (con_mascara > 0.5 && es_pelo < 0.5) {
		vec2 mk = texture(mascara, UV).rg;
		if (mk.r < 0.5) {
			discard;
		}
		sin_sombra = 1.0 - (1.0 - mk.g) * sombra_ropa;
	}
	vec3 c = entra(texture(albedo_tex, UV).rgb);
	vec3 nv = normalize(NORMAL);
	vec3 ojo = normalize(VIEW);
	vec3 sol = normalize((VIEW_MATRIX * vec4(SOL, 0.0)).xyz);
	float ndl = dot(nv, sol);
	vec3 col;
	if (es_pelo > 0.5) {
		float l = luma(c);
		float alto_hebra = luma(entra(textureLod(albedo_tex, UV, pelo_lod).rgb));
		c *= mix(1.0, clamp(l / max(alto_hebra, 0.03), 0.6, 1.5), pelo_detalle);
		vec3 arriba = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
		float bandas = bandas_pelo(relieve(nv, VERTEX, alto_hebra, pelo_relieve), arriba, sol, ojo,
			clamp((l - 0.3) * 3.0, -1.0, 1.0));
		col = pelo_con_luz(c, luz_del_pelo(ndl), bandas, 0.0, clamp(l / 0.42, 0.0, 1.3));
	} else {
		// la ropa es lo blanco de la textura (el top y el short); lo demás, piel
		float gris = 1.0 - min(c.r, min(c.g, c.b)) / max(max(c.r, max(c.g, c.b)), 0.001);
		float tela = 1.0 - smoothstep(0.2, 0.4, gris);
		float lp = smoothstep(-0.5, 0.85, ndl) * sin_sombra;
		col = mix(piel_con_luz(c, lp), tela_con_luz(c, lp), tela);
		float nh = max(dot(nv, normalize(sol + ojo)), 0.0);
		col += vec3(1.0, 0.95, 0.92) * (pow(nh, 12.0) * 0.035 * (1.0 - tela));
	}
	float borde = pow(1.0 - clamp(dot(nv, ojo), 0.0, 1.0), 3.0);
	col += borde * mix(vec3(0.1, 0.075, 0.07), col * 0.3, es_pelo);
	ALBEDO = sale(mix(col, vec3(1.0), destello * 0.65));
}
