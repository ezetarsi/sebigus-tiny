// Los mechones de Tiny en la Carrera (tiras con hebras dibujadas: tools/tiny3d/meshy_mechones4.py): las hebras del
// atlas por el tono de cada tira (color de los vértices), con la misma luz que la peluca de abajo.
#include "res://scripts/carrera/tiny_carrera.gdshaderinc"

uniform sampler2D hebras : source_color, filter_linear_mipmap, repeat_enable;

vec3 color_mechon(vec4 h, vec3 tono, vec3 nv, vec3 ojo, mat4 a_vista) {
	vec3 c = entra(h.rgb) * tono;
	float l = luma(c);
	vec3 sol = normalize((a_vista * vec4(SOL, 0.0)).xyz);
	vec3 arriba = normalize((a_vista * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	float bandas = bandas_pelo(nv, arriba, sol, ojo, clamp((l - 0.3) * 3.0, -1.0, 1.0));
	vec3 col = pelo_con_luz(c, max(luz_del_pelo(dot(nv, sol)), 0.5), bandas, 0.0, clamp(l / 0.42, 0.0, 1.3));
	return sale(mix(col, vec3(1.0), destello * 0.65));
}
