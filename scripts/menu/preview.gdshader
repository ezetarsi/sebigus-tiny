shader_type canvas_item;
// El video corto de un juego dentro de su tarjeta del home: puntas redondas, un borde claro y un brillo suave arriba,
// como si quedara debajo del vidrio de la tarjeta.

uniform float aspecto = 1.25;                    // ancho / alto del rectángulo
uniform float radio : hint_range(0.0, 0.5) = 0.2;  // de las puntas, en partes del alto

void fragment() {
	vec2 p = (UV - 0.5) * vec2(aspecto, 1.0);   // en unidades del alto, desde el centro
	vec2 q = abs(p) - (vec2(aspecto, 1.0) * 0.5 - radio);
	float d = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - radio;   // distancia al borde (negativa adentro)
	float px = max(fwidth(d), 0.0005);
	vec4 c = texture(TEXTURE, UV);
	float borde = smoothstep(-0.034, -0.012, d);
	c.rgb = mix(c.rgb, vec3(1.0), borde * 0.7);
	c.rgb += vec3(0.16) * smoothstep(-0.2, -0.5, p.y) * (1.0 - borde);   // el brillo de arriba
	COLOR = vec4(c.rgb, (1.0 - smoothstep(-px, px, d)) * COLOR.a);
}
