// La estela de los rollers: puntitos de luz de colores que quedan atrás de los patines (CarreraTiny._armar_estela).
// Cada partícula es un cuadradito que mira a la cámara, con el color que le da la fuente y un punto redondo
// dibujado acá (sin textura). Una partícula todavía sin color (negra) no se dibuja: al prender la fuente, las que
// todavía no largó se veían un instante todas juntas, como un punto negro a los pies de Tiny.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled;

void vertex() {
	// (siempre de frente a la cámara, con el tamaño de la partícula)
	mat4 mira = mat4(normalize(INV_VIEW_MATRIX[0]), normalize(INV_VIEW_MATRIX[1]), normalize(INV_VIEW_MATRIX[2]), MODEL_MATRIX[3]);
	mira = mira * mat4(vec4(length(MODEL_MATRIX[0].xyz), 0.0, 0.0, 0.0), vec4(0.0, length(MODEL_MATRIX[1].xyz), 0.0, 0.0),
		vec4(0.0, 0.0, length(MODEL_MATRIX[2].xyz), 0.0), vec4(0.0, 0.0, 0.0, 1.0));
	MODELVIEW_MATRIX = VIEW_MATRIX * mira;
	MODELVIEW_NORMAL_MATRIX = mat3(MODELVIEW_MATRIX);
}

void fragment() {
	float d = clamp(1.0 - length(UV - vec2(0.5)) * 2.0, 0.0, 1.0);
	ALBEDO = COLOR.rgb;
	ALPHA = min(d * d * 2.2, 1.0) * COLOR.a * step(0.05, max(COLOR.r, max(COLOR.g, COLOR.b)));
}
