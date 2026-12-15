// Ola: el dibujo se ondula a lo largo (el lema del home, la bandera de la Carrera).
shader_type canvas_item;

uniform float amp = 0.05;      // fracción del alto
uniform float freq = 12.0;
uniform float vel = 3.0;
uniform bool bandera = false;  // la ola crece desde el palo hacia la punta, y no mueve la estrella de abajo

void fragment() {
	vec2 uv = UV;
	float k = 1.0;
	if (bandera) {
		k = smoothstep(0.2, 0.9, UV.x) * smoothstep(0.85, 0.55, UV.y);
	}
	uv.y += sin(UV.x * freq - TIME * vel) * amp * k;
	vec4 c = texture(TEXTURE, uv);
	c.a *= step(0.0, uv.y) * step(uv.y, 1.0);
	COLOR = c;
}
