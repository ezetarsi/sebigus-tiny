// Lo común de los shaders del mundo de la Carrera (el piso y las cosas, las moneditas, las sombras): la curva del
// camino, la niebla y el paso de colores.
// El mundo no dobla de verdad: cada punto se corre según lo lejos que está por delante de Tiny (se hunde hacia el
// horizonte y se va un poco de costado). Así el camino parece doblar y lo lejano aparece de a poco, detrás de la loma.
// Tiny está quieta en z = 0 y corre hacia -z: lo que se mueve es el mundo.
uniform vec2 curva = vec2(0.0, 0.0011);  // de costado y hacia abajo (m por m de distancia al cuadrado)
uniform vec3 niebla : source_color = vec3(1.0, 0.87, 0.9);  // el color del cielo en el horizonte
uniform float niebla_desde = 36.0;
uniform float niebla_hasta = 80.0;

varying float lejos;  // m por delante de Tiny (lo anota cada shader en vertex(): lejos = -VERTEX.z)

vec3 curvar(vec3 w) {
	float d = max(-w.z - 3.0, 0.0);
	return w + vec3(curva.x * d * d, -curva.y * d * d, 0.0);
}

vec3 a_lineal(vec3 c) {
	return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
}

// Los colores de los vértices vienen en sRGB y las cuentas son en lineal. En el renderer de respaldo (OpenGL ES 3)
// el motor espera el resultado en sRGB y entrega en sRGB los colores "source_color"; en el de Vulkan, todo en lineal.
vec3 de_lineal(vec3 c, bool srgb) {
	c = max(c, vec3(0.0));
	return srgb ? mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c)) : c;
}

vec3 con_niebla(vec3 col, bool srgb) {
	vec3 n = srgb ? a_lineal(niebla) : niebla;
	return mix(col, n, smoothstep(niebla_desde, niebla_hasta, lejos));
}
