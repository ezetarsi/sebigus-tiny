// Lo común de los shaders de los lugares con luz de verdad de la Carrera (la playa, la nieve, el reino de dulces, el
// bosque, el fondo del mar, el show de noche): la curva del camino y la niebla (como el resto del mundo), la forma
// del terreno y la luz.
// A diferencia del parque, estos lugares llevan luz de verdad: un sol (DirectionalLight3D) con sus sombras. Lo que
// el sol no alcanza no queda negro: va hacia `luz_sombra` (un azul violáceo en la playa, como las sombras de los
// dibujos de Diseño). Cada lugar pone sus valores (CarreraLugar).
#include "res://scripts/carrera/mundo.gdshaderinc"

uniform float corrido = 0.0;                      // metros que avanzó el mundo: con eso cada punto sabe a cuántos metros de la largada está
uniform vec3 luz_sombra = vec3(0.6, 0.6, 0.84);   // lo que queda a la sombra
uniform vec3 luz_sol = vec3(1.1, 1.05, 0.97);     // lo que mira al sol
uniform vec3 sombra_piso = vec3(0.74, 0.7, 0.86); // cuánto más honda (y más violeta) es la sombra que cae sobre el piso
uniform vec2 lomas = vec2(1.0, 0.0);              // cuánto se levanta el terreno lejos del camino: a la derecha y a la izquierda
uniform float baja = 0.42;                        // cuánto baja el terreno a la izquierda (hacia el agua); 0 = no baja
uniform float nivel = -0.2;                       // altura del agua (m)

// La forma del terreno (la misma cuenta está en CarreraLugar.alto, para apoyar las cosas: si cambia una, cambia la
// otra): lomas suaves que crecen hacia lo lejos y, a la izquierda, una bajada hasta meterse en el agua.
float alto_terreno(float x, float s) {
	float lado = smoothstep(4.5, 16.0, x) * lomas.x + smoothstep(4.5, 16.0, -x) * lomas.y;
	float h = lado * (0.55 + 0.45 * sin(x * 0.23 + s * 0.05)) * (0.9 + 0.7 * sin(s * 0.11 + x * 0.31 + 1.7)) * 0.9;
	return h - smoothstep(2.6, 7.5, -x) * baja - 0.05;
}

// Los colores que se escriben a mano (en sRGB) pasados a lo que espera el motor en cada renderer.
vec3 entra_color(vec3 c, bool srgb) {
	return srgb ? c : a_lineal(c);
}

// La luz del sol sobre una superficie: de la sombra a la luz, suave (media luz envolvente). `sombra` = 1 al sol.
vec3 luz_lugar(vec3 n, vec3 hacia_luz, float sombra) {
	float media = dot(n, hacia_luz) * 0.5 + 0.5;
	return mix(luz_sombra, luz_sol, smoothstep(0.2, 0.92, media) * sombra);
}

// La luz de un modelo de Meshy: más suave que la de las piezas armadas a mano, para que en el juego se parezca a su
// imagen de diseño (Ezequiel, 21/12/2026: "Que los modelos sean lo MÁS parecido posible a tus diseños"). Medido ese
// día en el Parque: con la luz de siempre salían entre un 35 y un 70 % más saturados que el diseño, un 8 % más
// claros y chatos. Acá: un degradé ancho de la sombra a la luz (las formas redondas se leen), apenas menos luz y un
// brillo suave, como de juguete. (`hacia_ojo`: VIEW.)
vec3 luz_modelo(vec3 n, vec3 hacia_luz, vec3 hacia_ojo, float sombra) {
	float media = dot(n, hacia_luz) * 0.5 + 0.5;
	vec3 luz = mix(luz_sombra, luz_sol, smoothstep(0.06, 1.0, media) * sombra);
	float brillo = pow(max(dot(n, normalize(hacia_luz + hacia_ojo)), 0.0), 26.0) * 0.14 * sombra;
	return luz * 0.95 + vec3(brillo);
}

// La luz sobre el piso (el camino y el terreno): igual, pero la sombra que le cae encima (la de Tiny, la de las cosas)
// es más honda que el lado en sombra de las cosas: `sombra_piso` multiplica al color de sombra del lugar. Con la sombra
// tan clara como el lado oscuro de un objeto, sobre el piso casi no se leía (Ezequiel, 21/12/2026: "mejoremos las
// sombras que se ven feas o flojas, sobretodo la de tiny").
vec3 luz_piso(vec3 n, vec3 hacia_luz, float sombra) {
	float media = dot(n, hacia_luz) * 0.5 + 0.5;
	vec3 de_forma = mix(luz_sombra, luz_sol, smoothstep(0.2, 0.92, media));
	return mix(luz_sombra * sombra_piso, de_forma, sombra);
}

// Cuánto tapa la niebla a esa distancia (0 nada, 1 todo).
float cuanta_niebla() {
	return smoothstep(niebla_desde, niebla_hasta, lejos);
}
