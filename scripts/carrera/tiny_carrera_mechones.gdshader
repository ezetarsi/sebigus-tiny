// Los mechones anchos y las puntas del pelo de Tiny en la Carrera: recortados (macizos donde el atlas pasa de 0,4:
// no dependen del orden en que se dibujan).
shader_type spatial;
render_mode unshaded, cull_disabled;

#include "res://scripts/carrera/tiny_carrera_mechones.gdshaderinc"

void fragment() {
	vec4 h = texture(hebras, UV);
	vec3 nv = normalize(NORMAL);
	ALBEDO = color_mechon(h, COLOR.rgb, FRONT_FACING ? nv : -nv, normalize(VIEW), VIEW_MATRIX);
	ALPHA = h.a;
	ALPHA_SCISSOR_THRESHOLD = 0.4;
}
