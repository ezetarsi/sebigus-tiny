// Las hebras finas pegadas al pelo de Tiny en la Carrera: transparentes.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque;

#include "res://scripts/carrera/tiny_carrera_mechones.gdshaderinc"

void fragment() {
	vec4 h = texture(hebras, UV);
	vec3 nv = normalize(NORMAL);
	ALBEDO = color_mechon(h, COLOR.rgb, FRONT_FACING ? nv : -nv, normalize(VIEW), VIEW_MATRIX);
	ALPHA = h.a;
}
