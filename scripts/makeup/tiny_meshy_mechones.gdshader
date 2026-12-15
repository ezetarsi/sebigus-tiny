// Los mechones finos sobre el pelo de Meshy 3 (tiras con hebras dibujadas, ver tools/tiny3d/meshy_mechones.py): la
// textura de hebras por el color del pelo de abajo (color de los vértices) y su transparencia, con luz. La tiza del
// Maquillaje los tiñe igual que al pelo de abajo (si no, quedarían rubios encima del pelo de color): el color de cada
// trazo sale de la capa de pintura b (como en tiny_meshy.gdshader), en el px de frente de cada punto.
shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, unshaded;  // la luz se calcula acá, como en tiny_meshy.gdshader

#include "res://scripts/makeup/tiny_brillo.gdshaderinc"

uniform sampler2D hebras : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D zonas2 : filter_linear, repeat_disable;     // R delineador (comparte la capa con la tiza)
uniform sampler2D trazos_b : filter_linear, repeat_disable;   // capa de pintura del delineador y la tiza
uniform vec3 color_tiza : source_color = vec3(1.0, 0.37, 0.71);  // relleno mientras el pelo se termina solo
uniform vec3 completo_b = vec3(0.0);
uniform float alto = 1384.0;
uniform float eje = 490.0;
uniform float ancho = 1105.0;

varying vec3 p;
varying vec3 n;

vec3 srgb_a_lineal(vec3 c) {
	return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
}

void vertex() {
	p = vec3(VERTEX.x, -VERTEX.z, VERTEX.y);
	n = vec3(NORMAL.x, -NORMAL.z, NORMAL.y);
}

void fragment() {
	vec4 h = texture(hebras, UV);
	vec3 c = entra(h.rgb) * COLOR.rgb;
	vec2 uvm = vec2(eje + p.x, alto - p.z) / vec2(ancho, alto);
	float l = dot(c, vec3(0.299, 0.587, 0.114));
	vec4 s = texture(trazos_b, uvm);
	vec3 sc = srgb_a_lineal(s.rgb / max(s.a, 0.001));
	float a = s.a + completo_b.b * (1.0 - s.a);
	vec3 col = mix(entra(color_tiza), sc, s.a / max(a, 0.001));
	vec3 tiza = col * (0.3 + 1.15 * l) + vec3(max(l - 0.78, 0.0) * 1.3);
	vec4 z2 = texture(zonas2, uvm);
	float m = (1.0 - smoothstep(0.05, 0.3, z2.r)) * a;
	ALPHA = h.a;
	// La misma luz y las mismas bandas de brillo que el pelo de abajo. Los mechones están al aire y son finitos:
	// nunca quedan del todo en sombra (de costado se veían como rayas oscuras sobre la piel).
	vec3 nv = normalize(NORMAL);
	if (!FRONT_FACING) {
		nv = -nv;
	}
	vec3 arriba = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	vec3 hacia_pelo = normalize((VIEW_MATRIX * vec4(LUZ_PELO, 0.0)).xyz);
	float bandas = bandas_pelo(nv, arriba, hacia_pelo, normalize(VIEW), clamp((l - 0.3) * 3.0, -1.0, 1.0));
	// (la luz de base, la de la ficha para el pelo: canal A de zonas2.png)
	float lh = max(clamp((z2.a * 255.0 - 32.0) / 223.0, 0.0, 1.0), 0.35);
	ALBEDO = sale(pelo_con_luz(mix(c, tiza, m * 0.85), lh, bandas, m * 0.85, clamp(l / 0.42, 0.0, 1.3)));
}
