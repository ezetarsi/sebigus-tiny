// Cuando una zona del Maquillaje se termina sola: lo que falta de la zona se pinta del color elegido POR DEBAJO de lo
// ya pintado (lo que se había pintado con otros colores queda igual). La capa se escribe entera de nuevo a partir de
// una foto de cómo estaba (TEXTURE, ver Filler en makeup.gd): leerla como "textura de pantalla" no sirve, porque esa
// copia pierde la transparencia (todo lo vacío se leía como pintado de negro).
shader_type canvas_item;
render_mode blend_disabled;

uniform sampler2D zona : filter_linear, repeat_disable;
uniform vec4 canal = vec4(1.0, 0.0, 0.0, 0.0);
uniform float base = 0.0;        // como en trazo.gdshader
uniform vec3 color = vec3(1.0);  // como los trazos: los valores del Color, sin pasar a lineal

void fragment() {
	vec4 dst = texture(TEXTURE, UV);  // color por la opacidad, como lo guarda la capa
	float add = clamp((dot(texture(zona, UV), canal) + base) * 1.6, 0.0, 1.0) * (1.0 - dst.a);
	COLOR = vec4(dst.rgb + color * add, dst.a + add);
}
