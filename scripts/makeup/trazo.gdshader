// Un trazo del Maquillaje sobre su capa de pintura: el pincel con el color del producto (el de la pastilla elegida
// cuando se pintó: si después se elige otro, lo ya pintado no cambia), solo adentro de la zona del producto. Así
// varias zonas que no se tocan (labios, párpados, mejillas, pelo) comparten capa sin pisarse. Se mezcla "encima"
// como siempre: la capa guarda el color multiplicado por la opacidad.
shader_type canvas_item;

uniform sampler2D zona : filter_linear, repeat_disable;  // zonas.png o zonas2.png (mismo tamaño que la capa)
uniform vec4 canal = vec4(1.0, 0.0, 0.0, 0.0);          // qué canal de la imagen es la zona
// La tiza cae en cualquier lado menos en el delineador (comparten capa): base 1 y el canal del delineador en negativo.
uniform float base = 0.0;
// ...y tampoco pegada a él: a `margen` texels, salvo sobre el pelo que se ve de frente (canal B de zonas2.png: ahí
// tiene que teñir hasta el borde). Sin el margen la tiza llegaba hasta el texel de al lado del delineador y, como al
// dibujar cada punto se mezcla con el texel vecino, sobre la línea de pestañas quedaba una rayita punteada del color
// de la tiza (se vio en el celular el 19/11/2026, pasando el dedo con la tiza por encima del ojo).
uniform float margen = 0.0;

float entra(vec2 uv, float peso) {
	return dot(texture(zona, uv), canal) * peso + base;
}

void fragment() {
	vec4 z = texture(zona, SCREEN_UV);
	float m = dot(z, canal) + base;
	if (margen > 0.0) {
		vec2 d = margen / vec2(textureSize(zona, 0));
		float lejos = m;
		lejos = min(lejos, min(entra(SCREEN_UV + vec2(d.x, 0.0), 2.0), entra(SCREEN_UV - vec2(d.x, 0.0), 2.0)));
		lejos = min(lejos, min(entra(SCREEN_UV + vec2(0.0, d.y), 2.0), entra(SCREEN_UV - vec2(0.0, d.y), 2.0)));
		lejos = min(lejos, min(entra(SCREEN_UV + d, 2.0), entra(SCREEN_UV - d, 2.0)));
		lejos = min(lejos, min(entra(SCREEN_UV + vec2(d.x, -d.y), 2.0), entra(SCREEN_UV + vec2(-d.x, d.y), 2.0)));
		m = mix(lejos, m, smoothstep(0.3, 0.6, z.b));
	}
	COLOR.a *= clamp(m * 1.6, 0.0, 1.0);
}
