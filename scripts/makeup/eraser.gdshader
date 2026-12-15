// Goma del Maquillaje: reemplaza lo pintado por transparente dentro del círculo del pincel.
shader_type canvas_item;
render_mode blend_disabled;

void fragment() {
	if (texture(TEXTURE, UV).a < 0.35) {
		discard;
	}
	COLOR = vec4(0.0);
}
