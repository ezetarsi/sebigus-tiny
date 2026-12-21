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

// La luz de un modelo de Meshy. Tiene que acercarlo a su imagen de diseño (Ezequiel, 21/12/2026: "Que los modelos
// sean lo MÁS parecido posible a tus diseños" y, ese mismo día, comparándolos en el juego: "Siento que todo tiene una
// iluminación básica"). El diseño es un render de juguete: luz principal suave, sombras del color de cada material
// (no grises ni azules), huecos más oscuros y más saturados, un brillo ancho de vinilo y un borde de luz. Acá:
// - `directa`: del lado en sombra al lado de sol;
// - `ambiente`: lo que no recibe sol no va a un color fijo: luz de cielo por arriba y rebote del piso, más tibio y
//   más bajo, por abajo (`arriba` = cuánto mira hacia arriba la superficie, en el mundo). Sale del color de sombra
//   del lugar llevado a medio camino del gris (`modelo_tinte`): con el color entero, lo crema se veía violeta;
// - `aire`: la oclusión horneada en los vértices (1 al aire, 0 en el fondo de un hueco: tools/tiny3d/lugares_ao.py).
//   En los huecos entra menos luz, y la que entra viene rebotada del propio material: más oscuro y más saturado;
// - la franja donde termina la luz, más cálida y del color del material (como en un vinilo o una arcilla);
// - un brillo ancho y otro fino, casi blancos (se dividen por el color, que después los multiplica), y un borde de
//   luz del lado del cielo.
// `color` = ALBEDO; `hacia_ojo` = VIEW. Medido contra los diseños: ver CLAUDE.md, "La luz de los modelos".
uniform float modelo_tinte = 0.3;    // cuánto del color de sombra del lugar tiñe la sombra de un modelo
uniform float modelo_hueco = 1.0;    // cuánto oscurece la oclusión horneada (0 = como antes de hornearla)
uniform float modelo_sombra = 1.0;   // cuánta luz llega a lo que no recibe sol (más = sombras menos hondas)
uniform float modelo_sol = 1.0;      // cuánta luz da el sol sobre un modelo
uniform float modelo_brillo = 1.0;   // cuánto brilla el material
uniform float modelo_borde = 1.0;    // cuánto borde de luz

vec3 luz_modelo(vec3 n, vec3 hacia_luz, vec3 hacia_ojo, float sombra, float arriba, float aire, vec3 color) {
	float media = dot(n, hacia_luz) * 0.5 + 0.5;
	float directa = smoothstep(0.26, 0.9, media) * sombra;
	vec3 base = mix(vec3(dot(luz_sombra, vec3(0.3, 0.59, 0.11))), luz_sombra, modelo_tinte);
	vec3 sol = mix(vec3(dot(luz_sol, vec3(0.3, 0.59, 0.11))), luz_sol, modelo_tinte) * (0.91 * modelo_sol);
	float cielo = clamp(arriba * 0.5 + 0.5, 0.0, 1.0);
	// (la sombra toma el color del propio material: los canales fuertes quedan, los débiles bajan)
	vec3 ambiente = base * mix(vec3(0.58, 0.51, 0.48), vec3(0.88, 0.88, 0.92), cielo) * (vec3(0.7) + 0.45 * color) * modelo_sombra;
	float hueco = (1.0 - smoothstep(0.25, 1.0, aire)) * modelo_hueco;  // 0 al aire, 1 en el fondo de un hueco
	vec3 propio = mix(vec3(1.0), vec3(0.12) + 0.6 * color, hueco);     // la luz rebotada del propio material
	vec3 luz = mix(ambiente * propio, sol * mix(vec3(1.0), propio, 0.5), directa);
	luz += (color * 0.5 + vec3(0.06, 0.02, 0.0)) * (directa * (1.0 - directa)) * 0.5;
	float nh = max(dot(n, normalize(hacia_luz + hacia_ojo)), 0.0);
	float ancho = nh * nh;
	ancho *= ancho;
	ancho *= ancho;
	ancho *= ancho;  // a la 16
	float fino = ancho * ancho;
	fino *= fino;    // a la 64
	float brillo = (ancho * 0.08 + fino * 0.17) * sombra * (1.0 - hueco) * modelo_brillo;
	float canto = 1.0 - max(dot(n, hacia_ojo), 0.0);
	canto *= canto * canto;
	luz += base * canto * 0.45 * (0.35 + 0.65 * cielo) * (1.0 - 0.6 * hueco) * modelo_borde;
	return luz + vec3(brillo) / max(color, vec3(0.3));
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
