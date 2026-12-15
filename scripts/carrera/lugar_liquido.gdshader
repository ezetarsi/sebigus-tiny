// Lo líquido de los lugares con luz: el mar de la playa (turquesa clarito en la orilla y más azul hacia adentro, olas
// suaves, la espuma de la orilla que avanza y retrocede con la marea, líneas de espuma que viajan hacia la playa y
// destellos del sol), el río de frutilla del reino de dulces, el arroyo del bosque y, quieto (`olas` = 0), el lago
// helado de la nieve. Es opaco (sin transparencias: más liviano para el celular); la orilla es donde el líquido corta
// el terreno, que baja en pendiente, así que con la marea la línea de la orilla se mueve de verdad.
shader_type spatial;
render_mode cull_back, world_vertex_coords, ambient_light_disabled;

#include "res://scripts/carrera/lugar.gdshaderinc"

uniform sampler2D grano : filter_linear_mipmap, repeat_enable;
uniform sampler2D ondas : hint_normal, filter_linear_mipmap, repeat_enable;
uniform vec3 orilla : source_color = vec3(0.62, 0.95, 0.9);
uniform vec3 media : source_color = vec3(0.24, 0.82, 0.83);
uniform vec3 honda : source_color = vec3(0.13, 0.6, 0.86);
uniform vec3 espuma_color : source_color = vec3(1.0, 1.0, 1.0);
uniform float marea = 0.0;   // cuánto sube y baja (m): la pone el juego, igual para el líquido y el terreno
uniform float olas = 1.0;    // 1: se mueve y hace espuma; 0: quieto (hielo)
uniform float destella = 0.9;

varying vec2 en;      // dónde está el punto: x y metros desde la largada
varying float hondo;  // cuánto líquido hay hasta el fondo (m)
varying float lisa;   // cuánto destella (la espuma y la niebla, no): de fragment() a light()

void vertex() {
	float s = corrido - VERTEX.z;
	en = vec2(VERTEX.x, s);
	float ola = 0.03 * sin(VERTEX.x * 0.9 + TIME * 1.1 + s * 0.35) * smoothstep(5.0, 9.0, -VERTEX.x) * olas;
	float alto_agua = nivel + marea + ola;
	hondo = alto_agua - alto_terreno(VERTEX.x, s);
	NORMAL = vec3(0.0, 1.0, 0.0);
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, 1.0);
	VERTEX.y += alto_agua;
	lejos = -VERTEX.z;
	VERTEX = curvar(VERTEX);
}

void fragment() {
	float t = TIME * olas;
	float n1 = texture(grano, en * 0.11 + vec2(t * 0.02, 0.0)).r;
	float n2 = texture(grano, en * 0.37 - vec2(0.0, t * 0.03)).r;
	// el color, por la profundidad
	vec3 c = mix(orilla, media, smoothstep(0.0, 0.26, hondo));
	c = mix(c, honda, smoothstep(0.22, 0.36, hondo) * smoothstep(7.0, 26.0, -en.x));
	c *= 0.95 + 0.1 * n1;
	// la espuma de la orilla (donde hay un dedo de líquido) y un encaje más ancho y ralo detrás
	float borde = 1.0 - smoothstep(0.0, 0.022 + 0.03 * n2, hondo);
	float encaje = (1.0 - smoothstep(0.03, 0.2, hondo)) * smoothstep(0.52, 0.7, n2 + 0.25 * n1);
	// líneas de espuma que viajan hacia la orilla, cortadas por el ruido, solo cerca
	float fase = en.x * 1.25 + t * 0.85 + n1 * 5.0 + sin(en.y * 0.21) * 1.6;
	float cresta = smoothstep(0.86, 0.98, sin(fase)) * smoothstep(0.4, 0.62, n2) * (1.0 - smoothstep(7.0, 16.0, -en.x));
	float espuma = clamp(borde + (encaje * 0.75 + cresta * 0.7) * olas, 0.0, 1.0);
	// quieto (hielo): en vez de espuma, vetas claras y finas
	float vetas = (1.0 - smoothstep(0.0, 0.035, abs(n1 - n2))) * 0.35 * (1.0 - olas);
	c = mix(c, espuma_color, clamp(espuma + vetas, 0.0, 1.0));
	// el relieve: dos capas de onditas que se cruzan (para los destellos)
	vec3 r1 = texture(ondas, en * 0.16 + vec2(t * 0.035, t * 0.012)).rgb;
	vec3 r2 = texture(ondas, en * 0.31 - vec2(t * 0.02, t * 0.045)).rgb;
	NORMAL_MAP = normalize(r1 + r2 - 1.0) * 0.5 + 0.5;
	NORMAL_MAP_DEPTH = mix(0.35, 0.9, olas) * (1.0 - espuma);
	float f = cuanta_niebla();
	ALBEDO = c * (1.0 - f);
	EMISSION = niebla * f;
	lisa = (1.0 - espuma) * (1.0 - f);
}

void light() {
	// casi no cambia con la inclinación (es casi plano): la luz lo tiñe parejo y las sombras lo oscurecen
	DIFFUSE_LIGHT += mix(luz_sombra, luz_sol, 0.5 + 0.5 * ATTENUATION);
	// destellos del sol en las onditas
	vec3 medio = normalize(LIGHT + VIEW);
	float brillo = pow(max(dot(NORMAL, medio), 0.0), 90.0);
	SPECULAR_LIGHT += vec3(1.0, 0.98, 0.9) * brillo * destella * ATTENUATION * lisa;
}
