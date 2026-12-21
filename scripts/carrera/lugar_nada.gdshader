// Lo que nada o flota en los lugares con luz: los cardúmenes, los peces grandes, la mantarraya y la tortuga del
// fondo del mar (van de un lado al otro por arriba del camino y se dan vuelta al llegar a la punta), las medusas
// (`flota`: suben y bajan latiendo) y el trineo que cruza el cielo de la nieve. Con la misma luz que las demás cosas
// (lugar_cosa): el color en los vértices y, con la transparencia por debajo de 0,75, luz propia.
// Las piezas se arman mirando hacia +x y se ponen sin girar (el shader las mueve a lo largo de x).
shader_type spatial;
render_mode cull_disabled, world_vertex_coords, ambient_light_disabled, specular_disabled;

#include "res://scripts/carrera/lugar.gdshaderinc"

uniform float rango = 7.0;   // hasta cuántos metros se va para cada lado
uniform float paso = 0.22;   // qué tan rápido va y viene
uniform float flota = 0.0;   // 1: no nada de lado a lado; sube y baja y late (las medusas); 2: va a la deriva, sin latir (los globos)
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform float con_textura = 0.0;  // 1: el color sale de la textura del modelo (los de Meshy)
uniform float viveza = 1.0;
uniform float matiz = 0.0;   // corre el matiz del modelo (en vueltas), como en lugar_cosa: sus variantes de color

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
	vec3 o = NODE_POSITION_WORLD;
	float s = corrido - o.z;  // metros desde la largada: no cambia mientras el mundo corre
	float fase = s * 0.61 + o.y * 2.3;
	vec3 l = VERTEX - o;
	if (flota > 1.5) {  // a la deriva: sube y baja despacio y se va de costado, sin deformarse
		l.y += sin(TIME * 0.5 + fase) * 0.4;
		l.x += sin(TIME * 0.17 + fase * 1.3) * 2.2;
	} else if (flota > 0.5) {
		float late = sin(TIME * 2.2 + fase);
		l.xz *= 1.0 + 0.13 * late;
		l.y *= 1.0 - 0.08 * late;
		l.x += sin(TIME * 2.0 + l.y * 4.0 + fase) * 0.07 * max(-l.y, 0.0);  // los tentáculos, que cuelgan
		l.y += sin(TIME * 0.7 + fase) * 0.45;
		l.x += sin(TIME * 0.45 + fase * 1.3) * 0.6;
	} else {
		float t = TIME * paso + fase;
		float hacia = cos(t) >= 0.0 ? 1.0 : -1.0;
		l.z += sin(TIME * 7.0 + l.x * 3.0 + fase) * 0.08 * clamp(-l.x, 0.0, 1.2);  // la cola
		l.x *= hacia;  // mira hacia donde va
		NORMAL.x *= hacia;
		l.x += sin(t) * rango;
		l.y += sin(t * 2.7 + fase) * 0.25;
	}
	VERTEX = o + l;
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
	ALBEDO = c * (1.0 - f) * (1.0 - propia);
	EMISSION = niebla * f + c * propia * 1.25 * (1.0 - f);
}

void light() {
	DIFFUSE_LIGHT += con_textura > 0.5 ? luz_modelo(NORMAL, LIGHT, VIEW, ATTENUATION, arriba, aire, ALBEDO) : luz_lugar(NORMAL, LIGHT, ATTENUATION);
}
