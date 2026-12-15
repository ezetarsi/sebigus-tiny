// Luz y color de Tiny, lo más parecido a la ficha (el dibujo 3D de Diseño): lo comparten tiny_meshy.gdshader (el
// cuerpo) y tiny_meshy_mechones.gdshader (las tiras de pelo), así el pelo de abajo y los mechones quedan iguales.
//
// La textura de Meshy viene "plana": casi el mismo color en toda la piel y en todo el pelo, sin las sombras suaves
// ni los brillos de la ficha. Con las luces comunes del motor quedaba lavada (pálida). Acá cada material tiene su
// rampa, medida en la ficha zona por zona contra la textura (scratchpad ficha_cmp.py): cuánto se multiplica el color
// de la textura en lo más oscuro, en lo medio y en lo más iluminado. La piel va de un durazno más oscuro y rojizo
// a un durazno claro; el pelo, de un caramelo anaranjado (la luz atraviesa el pelo rubio) a un crema casi blanco
// en las crestas de las ondas.
// Cuánta luz recibe cada punto ("luz", de 0 a 1): para lo que se ve de frente, la de la ficha misma, punto por
// punto (tools/build_assets.py, ficha_light: compara la ficha con la textura de Meshy y la guarda en el canal A de
// zonas.png); así la sombra y la luz quedan donde las dibujó Diseño, con el detalle de una imagen y no el de la
// malla, que es gruesa (calculada solo con la malla, la luz salía en manchas con forma de triángulo). Para lo que
// de frente no se ve (los costados, el pelo que queda detrás del cuerpo), sale de hacia dónde mira cada punto y de
// cuánto lo tapa lo de alrededor (canal B del color de los vértices, tools/tiny3d/meshy_busto.py).
// Encima va la luz que se mueve: las bandas de brillo del pelo, el brillo suave de la piel, los labios, los ojos y
// un borde de luz, que cambian cuando Tiny gira.
// Los materiales van sin las luces del motor (unshaded): todo se calcula acá, que además es más liviano para el
// celular. Colores en espacio lineal.

const vec3 LUZ_PIEL = vec3(-0.1, 0.42, 0.9);    // hacia la luz, en el mundo: de frente, algo de arriba
const vec3 LUZ_PELO = vec3(-0.1, 0.75, 0.65);   // para el pelo cuenta más lo que mira hacia arriba (las crestas)
const float AIRE_MIN = 0.3;                     // canal B: de acá para abajo está bien tapado...
const float AIRE_MAX = 0.92;                    // ...y de acá para arriba, al aire

const vec3 PIEL_SOMBRA = vec3(0.7, 0.48, 0.41);
const vec3 PIEL_LUZ = vec3(1.03, 1.34, 1.3);
const vec3 PIEL_LUZ_ROSA = vec3(1.03, 1.19, 1.17);  // lo rosado (rubor, labios) se aclara menos: no se lava
const vec3 PELO_HONDO = vec3(0.8, 0.46, 0.31);  // el fondo entre los mechones
const vec3 PELO_SOMBRA = vec3(1.09, 0.8, 0.7);
const vec3 PELO_MEDIO = vec3(1.28, 1.26, 1.32);
const vec3 PELO_CREMA = vec3(1.0, 0.95, 0.75);  // hacia este color van las crestas y los brillos
// (cuánto se marcan las hebras va por modelo: uniforme pelo_detalle de tiny_meshy.gdshader)
const vec3 TELA_SOMBRA = vec3(0.78, 0.76, 0.84);
const vec3 TELA_LUZ = vec3(1.03, 1.02, 1.02);
const float OJOS_COLOR = 1.4;                   // el iris, más vivo
const vec3 OJOS_TINTE = vec3(0.82, 0.98, 1.04);

// En el renderer de respaldo (OpenGL ES 3, celulares sin Vulkan) el motor entrega las texturas y los colores
// "source_color" en sRGB y espera el resultado en sRGB; en el de Vulkan, todo en lineal. Las cuentas de acá son en
// lineal: lo que entra se pasa a lineal y lo que sale vuelve a sRGB, solo en ese renderer.
vec3 entra(vec3 c) {
	return OUTPUT_IS_SRGB ? mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c)) : c;
}

vec3 sale(vec3 c) {
	c = max(c, vec3(0.0));
	return OUTPUT_IS_SRGB ? mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c)) : c;
}

float luma(vec3 c) {
	return dot(c, vec3(0.299, 0.587, 0.114));
}

vec3 mas_color(vec3 c, float cuanto) {
	return max(mix(vec3(luma(c)), c, cuanto), vec3(0.0));
}

// Cuánto le da el aire a este punto (0 = tapado, 1 = al aire), del canal B de los vértices.
float al_aire(float b) {
	return smoothstep(AIRE_MIN, AIRE_MAX, b);
}

// Luz de la piel y de la remera: 0 en sombra, 1 bien iluminado. "tapa" dice cuánto pesa lo que tapa alrededor
// (0,62 en la cara; menos, o sea más sombra, en el cuello, debajo del mentón).
float luz_piel(vec3 nrm, vec3 hacia_luz, float aire, float tapa) {
	return smoothstep(-0.05, 0.96, dot(nrm, hacia_luz)) * mix(tapa, 1.0, aire);
}

// Luz del pelo: las crestas de las ondas (lo que mira hacia arriba y adelante) arriba de 0,6; el fondo, cerca de 0.
float luz_pelo(vec3 nrm, vec3 hacia_luz, float aire) {
	return pow(clamp((dot(nrm, hacia_luz) + 0.15) / 1.15, 0.0, 1.0), 1.5) * mix(0.22, 1.0, aire * aire);
}

vec3 piel_con_luz(vec3 c, float luz) {
	float rosa = smoothstep(0.44, 0.34, c.g / max(c.r, 0.01));  // 0 la piel, 1 el rubor y los labios
	return c * mix(PIEL_SOMBRA, mix(PIEL_LUZ, PIEL_LUZ_ROSA, rosa), luz);
}

vec3 tela_con_luz(vec3 c, float luz) {
	return c * mix(TELA_SOMBRA, TELA_LUZ, luz);
}

// El pelo: "brillo" suma las bandas (0 a 1), "tinte" dice cuánto está teñido con tiza (0 a 1: el pelo de color
// no toma el anaranjado de la sombra del rubio ni el crema de sus brillos: se oscurece y se aclara parejo) y
// "hebra" es lo claro de la textura en ese punto (de 0 a 1 y pico): las hebras se siguen viendo adentro del brillo.
vec3 pelo_con_luz(vec3 c, float luz, float brillo, float tinte, float hebra) {
	vec3 g = mix(PELO_HONDO, PELO_SOMBRA, smoothstep(0.0, 0.22, luz));
	g = mix(g, PELO_MEDIO, smoothstep(0.22, 0.48, luz));
	g = mix(g, vec3(0.45 + 0.75 * smoothstep(0.0, 0.5, luz)), tinte);
	vec3 col = c * g;
	// Lo claro: el mismo color de la textura, más fuerte (las hebras se siguen viendo: si se mezclaba hacia un crema
	// parejo, el pelo quedaba liso, sin detalle) y apenas corrido hacia el crema.
	float claro = clamp(smoothstep(0.45, 0.92, luz) * 0.6 + brillo, 0.0, 0.85);
	col *= 1.0 + 0.9 * claro;
	vec3 crema = mix(PELO_CREMA, mix(c * 1.6, vec3(1.0), 0.45), tinte) * (0.6 + 0.5 * hebra);
	return mix(col, crema, 0.22 * claro);
}

// La normal con el relieve de las hebras: lo claro de la textura se toma como más alto. Así el brillo del pelo se
// quiebra hebra por hebra (con la normal de la malla sola, que es gruesa, salía en manchas). pos y nrm, en el
// espacio de la cámara; alto, lo claro de la textura; fuerza, en metros por unidad de claro.
vec3 relieve(vec3 nrm, vec3 pos, float alto, float fuerza) {
	vec3 dpx = dFdx(pos);
	vec3 dpy = dFdy(pos);
	vec3 r1 = cross(dpy, nrm);
	vec3 r2 = cross(nrm, dpx);
	float det = dot(dpx, r1);
	vec3 grad = sign(det) * (dFdx(alto) * r1 + dFdy(alto) * r2);
	return normalize(abs(det) * nrm - fuerza * grad);
}

// Bandas de brillo del pelo (Kajiya-Kay): el pelo cae, así que su dirección se toma como la vertical apoyada sobre
// la superficie; "hebra" (lo claro u oscuro de la textura en ese punto, de -1 a 1) corre un poco la banda, para que
// se quiebre de mechón en mechón y no sea una raya pareja. Se corren cuando Tiny gira, como en un pelo de verdad.
// Todo en el espacio de la cámara. Devuelve cuánto brilla (0 a 1).
float bandas_pelo(vec3 nrm, vec3 arriba, vec3 hacia_luz, vec3 ojo, float hebra) {
	vec3 medio = normalize(hacia_luz + ojo);
	vec3 base = arriba - nrm * dot(arriba, nrm);
	float a = dot(normalize(base + nrm * (hebra * 0.35 - 0.05)), medio);
	float b = dot(normalize(base + nrm * (hebra * 0.2 + 0.25)), medio);
	float de_cara = smoothstep(-0.1, 0.6, dot(nrm, hacia_luz));  // del lado de la sombra no brilla
	return (pow(sqrt(max(1.0 - a * a, 0.0)), 40.0) * 0.28 + pow(sqrt(max(1.0 - b * b, 0.0)), 9.0) * 0.2) * de_cara;
}
