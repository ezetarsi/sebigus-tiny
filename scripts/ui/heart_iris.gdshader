// Telón con un agujero en forma de corazón (transición al Maquillaje, ver Game.heart_to): "tam" es
// el tamaño del corazón (0 = cerrado, la pantalla queda toda rosa; 1,6 = más grande que la pantalla).
shader_type canvas_item;

uniform float tam = 1.6;
uniform float aspecto = 0.5625;  // ancho / alto de la pantalla
uniform vec4 color_a : source_color = vec4(0.98, 0.56, 0.78, 1.0);
uniform vec4 color_b : source_color = vec4(0.74, 0.56, 0.95, 1.0);

float dot2(vec2 v) {
	return dot(v, v);
}

// Distancia a un corazón de ~1,1 de alto con la punta en (0, 0) (fórmula de Inigo Quilez).
float heart(vec2 p) {
	p.x = abs(p.x);
	if (p.y + p.x > 1.0) {
		return sqrt(dot2(p - vec2(0.25, 0.75))) - sqrt(2.0) / 4.0;
	}
	return sqrt(min(dot2(p - vec2(0.0, 1.0)), dot2(p - 0.5 * max(p.x + p.y, 0.0)))) * sign(p.x - p.y);
}

void fragment() {
	vec2 q = vec2((UV.x - 0.5) * aspecto, 0.5 - UV.y);  // y hacia arriba; la pantalla mide 1 de alto
	float d = heart(q / max(tam, 0.0001) + vec2(0.0, 0.55)) * tam;
	// (con tam = 0 la distancia da 0 en todos lados y el borde suavizado quedaba en la mitad: el telón "cerrado" era
	// medio transparente y se veía lo de atrás)
	float a = tam < 0.001 ? 1.0 : smoothstep(-0.0015, 0.0015, d);
	vec3 c = mix(color_a.rgb, color_b.rgb, UV.y);
	// Lunares claros de fondo y un borde brillante alrededor del corazón.
	vec2 cell = fract(vec2(UV.x * aspecto, UV.y) * 9.0) - 0.5;
	c += vec3(0.1) * smoothstep(0.17, 0.14, length(cell));
	c = mix(c, vec3(1.0), smoothstep(0.03, 0.0, abs(d)) * 0.7 * step(0.001, tam));
	COLOR = vec4(c, a);
}
