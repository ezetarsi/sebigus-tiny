// Las cosas de los lugares con luz (palmeras, sombrillas, pinos, hongos, corales, parlantes, la baranda del
// camino...): con la luz del sol y sus sombras, la curva del camino y la niebla. El color sale de la textura del
// modelo (`con_textura` = 1) o, en las piezas armadas con formas simples, del color de los vértices; en esas, lo que
// viene con la transparencia del color por debajo de 0,75 es luz propia (los tubos de neón, las luces, lo que brilla
// en el bosque): no lo oscurece la sombra.
// `mece`: cuánto se hamaca con la corriente lo que está alto (las algas del fondo del mar).
shader_type spatial;
render_mode cull_back, world_vertex_coords, ambient_light_disabled, specular_disabled;

#include "res://scripts/carrera/lugar.gdshaderinc"

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform float con_textura = 0.0;
uniform float viveza = 1.0;  // sube o baja la saturación del color del modelo
uniform float matiz = 0.0;   // corre el matiz del modelo (en vueltas: 0,33 lleva el rojo al verde): sus variantes de color
uniform float mece = 0.0;

varying float propia;
varying float aire;    // la oclusión horneada de los modelos (1 al aire, 0 en el fondo de un hueco)
varying float arriba;  // cuánto mira hacia arriba la superficie, en el mundo

// Gira el color alrededor del gris (corre el matiz sin cambiar cuán claro es).
vec3 girar_matiz(vec3 c, float vueltas) {
	float a = vueltas * 6.2831853;
	vec3 k = vec3(0.57735);
	return c * cos(a) + cross(k, c) * sin(a) + k * dot(k, c) * (1.0 - cos(a));
}

void vertex() {
	propia = 1.0 - step(0.75, COLOR.a);
	aire = COLOR.r;
	arriba = NORMAL.y;
	if (mece > 0.0) {
		float alto = max(VERTEX.y - NODE_POSITION_WORLD.y, 0.0);
		VERTEX.x += sin(TIME * 1.4 + NODE_POSITION_WORLD.x * 1.7 + alto * 1.3) * 0.1 * alto * mece;
	}
	lejos = -VERTEX.z;
	VERTEX = curvar(VERTEX);
}

void fragment() {
	vec3 c = entra_color(COLOR.rgb, OUTPUT_IS_SRGB);
	if (con_textura > 0.5) {
		c = texture(albedo_tex, UV).rgb;
		if (matiz != 0.0) {
			c = girar_matiz(c, matiz);
		}
		float gris = dot(c, vec3(0.299, 0.587, 0.114));
		c = max(mix(vec3(gris), c, viveza), vec3(0.0));
	}
	float f = cuanta_niebla();
	float late = 0.85 + 0.15 * sin(TIME * 3.0 + NODE_POSITION_WORLD.x * 2.0);
	ALBEDO = c * (1.0 - f) * (1.0 - propia);
	EMISSION = niebla * f + c * propia * 1.25 * late * (1.0 - f);
}

void light() {
	// (los modelos de Meshy, con su luz más suave: ver luz_modelo)
	DIFFUSE_LIGHT += con_textura > 0.5 ? luz_modelo(NORMAL, LIGHT, VIEW, ATTENUATION, arriba, aire, ALBEDO) : luz_lugar(NORMAL, LIGHT, ATTENUATION);
}
