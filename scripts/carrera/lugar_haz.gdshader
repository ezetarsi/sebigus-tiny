// Los haces de luz de los lugares: los reflectores del show barriendo el cielo, los rayos que bajan desde la
// superficie en el fondo del mar. Son conos abiertos (Formas.haz) que se suman a lo que hay detrás. El color va en
// los vértices y su transparencia dice cuánto brilla: todo en la base (pegada al foco), nada en la punta; la punta es
// lo que se mueve (`barre`), así el haz no se despega de su foco.
// Se dibuja una sola cara del cono, la de adentro (cull_front): con las dos, cada haz sumaba dos veces sobre los
// mismos pixeles y en el celular los haces del show costaban 3 ms por cuadro (02/12/2026). La de adentro se ve
// también con la cámara metida en el haz. La fuerza subió para que se vean como antes.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_front, world_vertex_coords;

#include "res://scripts/carrera/mundo.gdshaderinc"

uniform float corrido = 0.0;
uniform float barre = 2.2;    // cuántos metros se va la punta para cada lado
uniform float fuerza = 0.7;

varying float fase;

void vertex() {
	float s = corrido - NODE_POSITION_WORLD.z;  // metros desde la largada: no cambia mientras el mundo corre
	fase = s * 0.37 + NODE_POSITION_WORLD.x * 0.9;
	float punta = 1.0 - COLOR.a;
	VERTEX.x += sin(TIME * 0.9 + fase) * barre * punta;
	VERTEX.z += cos(TIME * 0.7 + fase * 1.7) * barre * 0.5 * punta;
	lejos = -VERTEX.z;
	VERTEX = curvar(VERTEX);
}

void fragment() {
	float late = 0.78 + 0.22 * sin(TIME * 2.4 + fase * 3.0);
	ALBEDO = OUTPUT_IS_SRGB ? COLOR.rgb : a_lineal(COLOR.rgb);
	ALPHA = COLOR.a * fuerza * late * (1.0 - smoothstep(niebla_desde, niebla_hasta, lejos));
}
