// Tiny 3D "calco": la malla tallada desde la ficha técnica se pinta con las mismas imágenes de la
// ficha, como en tools/tiny3d/tiny_calco.py (los números salen de assets/models/tiny/tiny_busto.json).
// Encima va el maquillaje guiado: para cada producto, una textura de cobertura dice cuánto de su
// zona se pintó; el color y el acabado (gloss, brillo, tinte) los pone este shader, siempre dentro
// de la zona. Todo en el espacio de la vista de frente de la ficha (px: x a la derecha, y hacia abajo).
// Además: el párpado que baja al parpadear (mapa ojos.png) y la boca que se abre al hablar (boca.png).
shader_type spatial;
render_mode unshaded, cull_back;

uniform sampler2D tex_frente : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D tex_perfil_der : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D tex_perfil_izq : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D zonas : filter_linear, repeat_disable;        // R labios, G párpados, B mejillas, A cara
uniform sampler2D zonas2 : filter_linear, repeat_disable;       // R delineador, G pestañas, B pelo, A silueta
uniform sampler2D cobertura_a : filter_linear, repeat_disable;  // cuánto se pintó: labios, párpados, mejillas
uniform sampler2D cobertura_b : filter_linear, repeat_disable;  // delineador, pestañas, pelo
uniform sampler2D adornos : source_color, filter_linear, repeat_disable;  // brillitos y stickers
uniform sampler2D ojos : filter_linear, repeat_disable;  // R altura en el ojo, G ojo, B a lo largo del ojo, A alto del ojo
uniform sampler2D parpados : source_color, filter_linear, repeat_disable;  // color del párpado cerrado
uniform sampler2D boca : filter_linear, repeat_disable;  // R distancia a la línea de los labios, G apertura, B/A grosores
uniform vec4 ojos_rect = vec4(326.0, 232.0, 350.0, 114.0);  // x, y, ancho, alto (px de la vista de frente)
uniform vec4 boca_rect = vec4(418.0, 384.0, 144.0, 90.0);
uniform float alto = 1384.0;
uniform vec3 eje = vec3(489.0, 592.0, 485.0);      // frente, perfil derecho, perfil izquierdo (px)
uniform vec3 ancho = vec3(1105.0, 1098.0, 1091.0);
uniform vec2 perfil_desde_y = vec2(-70.0, -30.0);
uniform vec2 perfil_bajo_menton = vec2(494.0, 544.0);  // filas: debajo del mentón el perfil vale en todos lados
uniform float prioridad_frente = 6.0;
uniform vec2 piso_frente = vec2(0.2, 0.06);
uniform float relleno = 0.001;
uniform bool visibilidad = false;  // la malla trae qué vista ve cada punto (COLOR.a, UV) y un color de relleno (COLOR.rgb)
uniform vec3 pelo : source_color = vec3(0.98, 0.8, 0.65);
uniform vec3 color_labios : source_color = vec3(1.0, 0.18, 0.48);
uniform vec3 color_sombra : source_color = vec3(0.69, 0.42, 1.0);
uniform vec3 color_rubor : source_color = vec3(1.0, 0.44, 0.63);
uniform vec3 color_delineador : source_color = vec3(0.14, 0.09, 0.16);
uniform vec3 color_mascara : source_color = vec3(0.08, 0.05, 0.09);
uniform vec3 color_tiza : source_color = vec3(1.0, 0.37, 0.71);
uniform vec3 completo_a = vec3(0.0);  // zonas que se están completando solas (0 a 1)
uniform vec3 completo_b = vec3(0.0);
uniform float parpadeo = 0.0;  // 0 abierto, 1 cerrado
uniform float delineado = 0.0; // cuánto delineador hay (la línea del ojo cerrado toma su color)
uniform float habla = 0.0;     // cuánto se abre la boca (sigue la voz)

varying vec3 p;  // posición en px de la ficha, con los ejes de Blender: x derecha, y atrás, z arriba
varying vec3 n;
varying vec3 vis;          // qué tanto ve cada vista este punto: frente, perfil derecho, perfil izquierdo
varying vec3 relleno_col;  // color para lo que no ve ninguna vista

float lum(vec3 c) {
	return dot(c, vec3(0.299, 0.587, 0.114));
}

float hash(vec2 q) {
	return fract(sin(dot(q, vec2(127.1, 311.7))) * 43758.5453);
}

bool inside(vec2 q) {
	return q.x >= 0.0 && q.y >= 0.0 && q.x <= 1.0 && q.y <= 1.0;
}

void vertex() {
	p = vec3(VERTEX.x, -VERTEX.z, VERTEX.y);
	n = vec3(NORMAL.x, -NORMAL.z, NORMAL.y);
	if (visibilidad) {
		vis = vec3(COLOR.a, UV.x, UV.y);
		relleno_col = COLOR.rgb;
	} else {
		vis = vec3(1.0);
		relleno_col = pelo;
	}
}

void fragment() {
	vec3 nn = normalize(n);
	vec2 fp = vec2(eje.x + p.x, alto - p.z);  // px de la vista de frente
	vec2 uv = fp / vec2(ancho.x, alto);
	float df = -nn.y;
	// Lo que mira de frente fuera de la silueta de la ficha no se dibuja (el volumen es un poco más
	// grande que el dibujo entre rulo y rulo; de costado sí se ve, como pelo).
	if (texture(zonas2, uv).a < 0.5 && df > 0.3) {
		discard;
	}

	// Boca que habla: la línea entre los labios se abre y el labio de abajo baja (se corre la imagen).
	vec2 fpm = fp;
	float boca_abierta = 0.0;
	vec3 boca_col = vec3(0.0);
	vec2 ob = (fp - boca_rect.xy) / boca_rect.zw;
	if (habla > 0.001 && inside(ob)) {
		vec4 mo = texture(boca, ob);
		float d = mo.r * 80.0 - 40.0;
		float o = habla * 14.0 * mo.g;
		float o_dn = o * 0.68;
		float o_up = o - o_dn;
		if (d >= 0.0) {
			fpm.y -= o_dn * (1.0 - smoothstep(mo.b * 40.0 + 2.0, mo.b * 40.0 + 28.0, d - o_dn));
		} else {
			fpm.y += o_up * (1.0 - smoothstep(mo.a * 40.0 + 2.0, mo.a * 40.0 + 14.0, -d - o_up));
		}
		float aa = max(fwidth(d), 0.4);
		boca_abierta = smoothstep(-o_up - aa, -o_up + aa, d) * smoothstep(o_dn + aa, o_dn - aa, d) * smoothstep(0.3, 1.2, o);
		float v = clamp((d + o_up) / max(o, 0.01), 0.0, 1.0);  // 0 arriba, 1 abajo
		// Colores en espacio lineal (como ALBEDO): fondo bordó, lengua rosada y los dientes arriba.
		boca_col = mix(vec3(0.09, 0.006, 0.014), vec3(0.55, 0.11, 0.15), smoothstep(0.55, 1.0, v));
		boca_col = mix(boca_col, vec3(0.93, 0.86, 0.84), smoothstep(0.34, 0.2, v) * smoothstep(3.5, 6.0, o));
	}
	vec2 uvm = fpm / vec2(ancho.x, alto);

	float v = (alto - p.z) / alto;
	// El piso del frente pinta lo que mira arriba o abajo (bajo el mentón), no los costados: ahí el
	// frente se vería estirado; mejor el perfil o el color de relleno.
	float piso = clamp(df * piso_frente.x + piso_frente.y, 0.0, 1.0) * (1.0 - nn.x * nn.x);
	float wf = (pow(max(df, 0.0), 8.0) * prioridad_frente + piso) * vis.x;
	float detras = clamp((p.y - perfil_desde_y.x) / (perfil_desde_y.y - perfil_desde_y.x), 0.0, 1.0);
	// Debajo del mentón el perfil vale también adelante, pero solo en el cuello (no en los mechones
	// de al lado: ahí el perfil muestra la mandíbula y quedaría un parche de piel en el pelo).
	float cuello = 1.0 - smoothstep(90.0, 130.0, abs(p.x));
	detras = max(detras, clamp((alto - p.z - perfil_bajo_menton.x) / (perfil_bajo_menton.y - perfil_bajo_menton.x), 0.0, 1.0) * cuello);
	float wd = pow(max(-nn.x, 0.0), 8.0) * detras * vis.y;
	float wi = pow(max(nn.x, 0.0), 8.0) * detras * vis.z;
	float wr = relleno + (1.0 - max(vis.x, max(vis.y, vis.z))) * 0.5;  // nadie lo ve: color de relleno
	// Las primeras filas de la ficha cortan el pelo (quedan casi blancas): arriba de la fila 40 se usa
	// el pelo de abajo, como en un espejo; así la coronilla (y el domo de arriba) sigue siendo pelo.
	float top = 40.0 / alto;
	float vm = v < top ? 2.0 * top - v : v;
	vec3 base = texture(tex_frente, vec2(uvm.x, uvm.y < top ? 2.0 * top - uvm.y : uvm.y)).rgb;
	vec3 c = base * wf
		+ texture(tex_perfil_der, vec2((eje.y - p.y) / ancho.y, vm)).rgb * wd
		+ texture(tex_perfil_izq, vec2((eje.z + p.y) / ancho.z, vm)).rgb * wi
		+ relleno_col * wr;
	float total = wf + wd + wi + wr;
	c /= total;
	float frente = wf / total;  // cuánto manda acá la vista de frente (el maquillaje vive en ella)

	// Párpado: baja desde arriba de las pestañas hasta la línea de abajo del ojo.
	float tapa = 0.0;
	float linea = 0.0;
	vec2 oe = (fp - ojos_rect.xy) / ojos_rect.zw;
	float t_ojo = 0.0;
	float alto_ojo = 60.0;
	if (parpadeo > 0.001 && inside(oe)) {
		vec4 e = texture(ojos, oe);
		alto_ojo = max(e.a * 100.0, 10.0);
		t_ojo = e.r * 1.6 - 0.3;
		float s = e.b * 1.3 - 0.3;
		float aa = max(fwidth(t_ojo), 0.004);
		tapa = e.g * smoothstep(parpadeo + aa, parpadeo - aa, t_ojo) * smoothstep(-0.04, 0.12, t_ojo);
		float lw = 0.03 + 0.03 * parpadeo;  // la línea engorda al cerrarse
		linea = e.g * smoothstep(lw + aa, lw - aa, abs(t_ojo - parpadeo + lw * 0.5)) * smoothstep(0.0, 0.12, parpadeo);
		// Pestañitas hacia afuera y abajo, cuando está casi cerrado.
		float debajo = t_ojo - parpadeo;
		for (int k = 0; k < 4; k++) {
			float sk = 0.02 + 0.09 * float(k) - 0.08;
			float largo = 0.24 - 0.04 * float(k);
			float dd = abs(s - sk + debajo * 0.35);
			linea = max(linea, e.g * smoothstep(0.022, 0.008, dd) * step(0.0, debajo) * smoothstep(largo, largo - 0.04, debajo)
				* smoothstep(0.65, 0.95, parpadeo));
		}
	}
	// Dónde se mira la sombra: en el párpado cerrado, la banda pintada arriba de las pestañas (~16 px).
	vec2 uvt = uvm;
	if (tapa > 0.0) {
		uvt = (fp - vec2(0.0, max(t_ojo, 0.0) * (alto_ojo + 16.0) + 3.0)) / vec2(ancho.x, alto);
	}

	float l = lum(base);
	vec4 z = texture(zonas, uvm);
	vec4 z2 = texture(zonas2, uvm);
	vec3 ca = max(texture(cobertura_a, uvm).rgb, completo_a) * frente;
	vec3 cb = max(texture(cobertura_b, uvm).rgb, completo_b) * frente;

	// Tiza de pelo: tiñe respetando las luces y sombras del pelo.
	vec3 tiza = color_tiza * (0.3 + 1.15 * l) + vec3(max(l - 0.78, 0.0) * 1.3);
	c = mix(c, tiza, z2.b * cb.b * 0.85);
	// Rubor: rosado suave sobre la piel.
	vec3 rubor = c * mix(vec3(1.0), color_rubor * 1.2, 0.6) + color_rubor * 0.07;
	c = mix(c, rubor, z.b * ca.b * 0.8);
	// Párpado cerrado (antes de la sombra, así la sombra también lo pinta).
	if (tapa > 0.0) {
		// La piel de justo arriba de las pestañas (parpados.png), con un poco de sombra hacia la línea.
		vec3 piel = texture(parpados, oe).rgb;
		float k = clamp(t_ojo / max(parpadeo, 0.01), 0.0, 1.0);
		piel *= 1.04 - 0.16 * k * k;
		c = mix(c, piel, tapa * frente);
	}
	// Sombra: color con destellos que titilan (en el párpado cerrado, la que se pintó arriba).
	float m = texture(zonas, uvt).g * max(texture(cobertura_a, uvt).g, completo_a.g) * frente;
	vec3 sombra = mix(c * color_sombra * 1.35, color_sombra * (0.55 + 0.6 * l), 0.55);
	vec2 cell = floor(uvt * vec2(700.0, 880.0));
	float destello = step(0.92, hash(cell)) * (0.5 + 0.5 * sin(TIME * 5.0 + hash(cell + 3.1) * 30.0));
	c = mix(c, sombra, m * 0.88) + vec3(destello * m * 0.6);
	// Delineador y máscara (sobre el ojo abierto; con el párpado cerrado quedan tapados).
	c = mix(c, color_delineador, z2.r * cb.r * 0.95 * (1.0 - tapa));
	float pestanas = smoothstep(0.5, 0.18, l);
	c = mix(c, color_mascara * 0.85, z2.g * cb.g * pestanas * 0.95 * (1.0 - tapa));
	// Línea del ojo cerrado (con el color del delineador si se pintó).
	c = mix(c, mix(vec3(0.03, 0.012, 0.016), color_delineador, delineado * 0.9), linea * frente);
	// Labial: el color con el volumen de los labios (luces y sombras), gloss en las luces y
	// destellitos que titilan.
	m = z.r * ca.r;
	vec3 labial = color_labios * (0.22 + 1.25 * l);
	vec2 lcell = floor(uvm * vec2(900.0, 1100.0));
	float chispa = step(0.94, hash(lcell + 7.7)) * (0.5 + 0.5 * sin(TIME * 6.0 + hash(lcell) * 25.0));
	float gloss = smoothstep(0.6, 0.86, l) * 0.6 + chispa * 0.35;
	c = mix(c, labial + vec3(gloss), m * 0.96);
	// Adentro de la boca abierta.
	c = mix(c, boca_col, boca_abierta * frente);

	// Brillitos y stickers (libres). Los colores claros titilan.
	vec4 d = texture(adornos, uvm);
	d.rgb /= max(d.a, 0.001);  // se acumulan sobre transparente: vienen multiplicados por la opacidad
	float titila = step(0.8, lum(d.rgb)) * (0.5 + 0.5 * sin(TIME * 8.0 + hash(floor(uvm * 260.0)) * 20.0));
	c = mix(c, d.rgb, d.a * frente) + vec3(0.3 * titila * d.a * frente);
	ALBEDO = c;
}
