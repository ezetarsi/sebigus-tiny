// La luz de Tiny en la Carrera, común al cuerpo, al pelo y a los mechones. Las mismas rampas de color de la ficha
// que en el Maquillaje (tiny_brillo.gdshaderinc), pero acá la luz sale de la forma: no hay vista de frente que
// copiar (Tiny se ve de espaldas y se mueve).
#include "res://scripts/makeup/tiny_brillo.gdshaderinc"

uniform float destello = 0.0;  // de 0 a 1: se aclara un instante cuando se choca algo

const vec3 SOL = vec3(-0.42, 0.78, 0.46);  // hacia la luz, en el mundo (la misma del mundo: mundo.gdshader)

// Cuánta luz le llega al pelo (0 a 1) según hacia dónde mira: nunca queda del todo en sombra (es rubio y la luz lo
// atraviesa; a oscuras se veía marrón).
float luz_del_pelo(float ndl) {
	return mix(0.36, 0.86, pow(clamp((ndl + 0.35) / 1.35, 0.0, 1.0), 1.25));
}
