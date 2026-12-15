class_name Formas
extends RefCounted
## Mallas de la Carrera armadas con formas simples pegadas en una sola (cajas redondeadas, esferas, cilindros,
## siluetas con espesor), cada parte con su color en los vértices. Así cada cosa del mundo es una sola malla y todo
## se dibuja con un solo material (scripts/carrera/mundo.gdshader), sin texturas.
## Uso: Formas.new().caja(...).esfera(...).malla()

var _v := PackedVector3Array()
var _n := PackedVector3Array()
var _c := PackedColorArray()
var _i := PackedInt32Array()

## Las formas del motor que usan esfera(), cilindro(), caja() y rosca() se le piden al motor una sola vez por tipo y
## se guardan acá: cada pedido (get_mesh_arrays) sube la malla a la placa de video y la vuelve a leer, que es lento en
## el hilo del juego y, desde otro hilo, además se queda esperando al cuadro siguiente (los lugares armados a mano
## tienen cientos). Lo que cambia de una a otra (radio, alto, medidas) va en la escala con la que se la ubica: la
## forma guardada es la de medida 1.
static var _bases := {}
static var _candado := Mutex.new()


## Los datos de una forma base: [vértices, normales, índices]. Se comparten: no se modifican (quien los cambie, antes
## los copia). `crear` devuelve la forma del motor; solo se llama la primera vez.
static func _base(clave: String, crear: Callable) -> Array:
	_candado.lock()
	var a: Array = _bases.get(clave, [])
	_candado.unlock()
	if a.is_empty():
		var m: Array = (crear.call() as PrimitiveMesh).get_mesh_arrays()
		a = [m[Mesh.ARRAY_VERTEX], m[Mesh.ARRAY_NORMAL], m[Mesh.ARRAY_INDEX]]
		_candado.lock()
		_bases[clave] = a
		_candado.unlock()
	return a


## Suma una forma del motor (BoxMesh, SphereMesh, CylinderMesh, TorusMesh...) ya ubicada.
func forma(mesh: PrimitiveMesh, xf: Transform3D, color: Color) -> Formas:
	var a := mesh.get_mesh_arrays()
	_sumar(a[Mesh.ARRAY_VERTEX], a[Mesh.ARRAY_NORMAL], a[Mesh.ARRAY_INDEX], xf, color)
	return self


## Como forma(), pero cada triángulo lleva su propio color, sin mezclarse con el de al lado: lo decide `pintor`, que
## recibe el centro del triángulo en las coordenadas de la forma (antes de ubicarla) y devuelve el color. Para
## pelotas en gajos, sombrillas a rayas...
func pintada(mesh: PrimitiveMesh, xf: Transform3D, pintor: Callable) -> Formas:
	var a := mesh.get_mesh_arrays()
	var verts: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
	var indices: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var nb := xf.basis.inverse().transposed()
	for t in range(0, indices.size(), 3):
		var centro := (verts[indices[t]] + verts[indices[t + 1]] + verts[indices[t + 2]]) / 3.0
		var color: Color = pintor.call(centro)
		var start := _v.size()
		for k in 3:
			var i := indices[t + k]
			_v.append(xf * verts[i])
			_n.append((nb * normals[i]).normalized())
			_c.append(color)
		_i.append_array([start, start + 1, start + 2])
	return self


## Una superficie armada con una cuenta, para formas que no salen pegando piezas (una pelota con sus gajos y surcos,
## la copa de una sombrilla con sus paños): `punto.call(u, v)`, con u y v de 0 a 1, devuelve [posición, color] (y, si
## quiere, la normal). `nu` y `nv`: en cuántas partes se corta. Da la vuelta en u (u = 1 cae sobre u = 0). Las
## normales salen de la forma misma (suaves). Mira hacia donde apunta (cambio en v) x (cambio en u); con `al_reves`,
## para el otro lado (la cara de adentro).
func superficie(nu: int, nv: int, punto: Callable, al_reves := false) -> Formas:
	var start := _v.size()
	var pts: Array[Vector3] = []
	var dadas: Array = []
	for j in nv + 1:
		for i in nu + 1:
			var r: Array = punto.call(float(i % nu) / nu, float(j) / nv)
			pts.append(r[0])
			_v.append(r[0])
			_c.append(r[1])
			dadas.append(r[2] if r.size() > 2 else null)
	var ancho := nu + 1
	for j in nv + 1:
		for i in nu + 1:
			var n: Vector3
			if dadas[j * ancho + i] != null:
				n = dadas[j * ancho + i]
			else:
				var du := pts[j * ancho + (i + 1) % nu] - pts[j * ancho + (i - 1 + nu) % nu]
				var dv := pts[mini(j + 1, nv) * ancho + i] - pts[maxi(j - 1, 0) * ancho + i]
				n = dv.cross(du).normalized()
			_n.append(-n if al_reves else n)
	for j in nv:
		for i in nu:
			var a := start + j * ancho + i
			var b := a + 1
			var c := a + ancho + 1
			var d := a + ancho
			if al_reves:
				_i.append_array([a, c, b, a, d, c])
			else:
				_i.append_array([a, b, c, a, c, d])
	return self


## Caja con los bordes redondeados (radio 0: caja común). `giro`, en grados.
func caja(medidas: Vector3, radio: float, en: Vector3, color: Color, giro := Vector3.ZERO) -> Formas:
	var seg := 4 if radio > 0.0 else 0
	var base := _base("caja/%d" % seg, func() -> PrimitiveMesh:
		var m := BoxMesh.new()
		m.size = Vector3.ONE
		m.subdivide_width = seg
		m.subdivide_height = seg
		m.subdivide_depth = seg
		return m)
	# (copias: la forma guardada es de lado 1 y no se toca)
	var verts: PackedVector3Array = (base[0] as PackedVector3Array).duplicate()
	var normals: PackedVector3Array = (base[1] as PackedVector3Array).duplicate()
	for k in verts.size():
		verts[k] *= medidas
	if radio > 0.0:
		var h := medidas / 2.0
		var r := minf(radio, minf(h.x, minf(h.y, h.z)))
		var adentro := h - Vector3.ONE * r
		for k in verts.size():
			# Las divisiones de cada cara se corren para que dos caigan en la zona del borde (así el canto sale
			# redondo y no en chanfle) y después cada punto se lleva a distancia `r` de la caja de adentro.
			var p := Vector3(_borde(verts[k].x, h.x, r), _borde(verts[k].y, h.y, r), _borde(verts[k].z, h.z, r))
			var q := p.clamp(-adentro, adentro)
			var d := p - q
			if d.length() > 0.00001:
				normals[k] = d.normalized()
				p = q + normals[k] * r
			verts[k] = p
	_sumar(verts, normals, base[2], _xf(en, giro), color)
	return self


static func _borde(t: float, h: float, r: float) -> float:
	var k := roundi((t + h) / (2.0 * h) * 5.0)
	return [-h, -h + 0.45 * r, -h + r, h - r, h - 0.45 * r, h][clampi(k, 0, 5)]


func esfera(radio: float, en: Vector3, color: Color, escala := Vector3.ONE, seg := 14) -> Formas:
	var base := _base("esfera/%d" % seg, func() -> PrimitiveMesh:
		var m := SphereMesh.new()
		m.radius = 1.0
		m.height = 2.0
		m.radial_segments = seg
		m.rings = maxi(seg / 2, 4)
		return m)
	_sumar(base[0], base[1], base[2], Transform3D(Basis.from_scale(escala * maxf(radio, 0.00001)), en), color)
	return self


## Cilindro parado (o cono, con un radio en 0) con el centro en `en`.
func cilindro(radio_arriba: float, radio_abajo: float, alto: float, en: Vector3, color: Color, giro := Vector3.ZERO,
		seg := 14) -> Formas:
	# (la forma guardada: la de alto 1 con el radio más grande en 1; lo demás va en la escala)
	var mayor := maxf(maxf(radio_arriba, radio_abajo), 0.00001)
	var arriba := radio_arriba / mayor
	var abajo := radio_abajo / mayor
	var base := _base("cilindro/%d/%.5f/%.5f" % [seg, arriba, abajo], func() -> PrimitiveMesh:
		var m := CylinderMesh.new()
		m.top_radius = arriba
		m.bottom_radius = abajo
		m.height = 1.0
		m.radial_segments = seg
		m.rings = 1
		return m)
	var xf := Transform3D(Basis.from_euler(giro * (PI / 180.0)) * Basis.from_scale(Vector3(mayor, maxf(alto, 0.00001), mayor)), en)
	_sumar(base[0], base[1], base[2], xf, color)
	return self


## Rosca acostada (el agujero mira hacia arriba) con el centro en `en`.
func rosca(radio: float, grosor: float, en: Vector3, color: Color, giro := Vector3.ZERO) -> Formas:
	var r := maxf(radio, 0.00001)
	var g := grosor / r
	var base := _base("rosca/%.5f" % g, func() -> PrimitiveMesh:
		var m := TorusMesh.new()
		m.inner_radius = 1.0 - g
		m.outer_radius = 1.0 + g
		m.rings = 18
		m.ring_segments = 8
		return m)
	var xf := Transform3D(Basis.from_euler(giro * (PI / 180.0)) * Basis.from_scale(Vector3.ONE * r), en)
	_sumar(base[0], base[1], base[2], xf, color)
	return self


## Silueta con espesor: `puntos` en el plano XY (x a la derecha, y hacia arriba), de frente mirando a +Z.
func silueta(puntos: PackedVector2Array, espesor: float, en: Vector3, color: Color, giro := Vector3.ZERO,
		color_canto := Color(0, 0, 0, 0)) -> Formas:
	var pts := puntos
	var area := 0.0
	for k in pts.size():
		area += pts[k].cross(pts[(k + 1) % pts.size()])
	if area > 0.0:  # antihorario: se da vuelta (de acá en más el contorno va en sentido horario, con y hacia arriba)
		pts = pts.duplicate()
		pts.reverse()
	var tri := Geometry2D.triangulate_polygon(pts)
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	var idx := PackedInt32Array()
	var z := espesor / 2.0
	var canto := color if color_canto.a == 0.0 else color_canto
	for p in pts:  # el frente
		verts.append(Vector3(p.x, p.y, z))
		normals.append(Vector3(0, 0, 1))
		colors.append(color)
	for p in pts:  # la espalda
		verts.append(Vector3(p.x, p.y, -z))
		normals.append(Vector3(0, 0, -1))
		colors.append(color)
	var n := pts.size()
	for k in range(0, tri.size(), 3):
		var ta := tri[k]
		var tb := tri[k + 1]
		var tc := tri[k + 2]
		if (pts[tb] - pts[ta]).cross(pts[tc] - pts[ta]) > 0.0:  # (el motor dibuja las caras que se ven en sentido horario)
			tb = tri[k + 2]
			tc = tri[k + 1]
		idx.append_array([ta, tb, tc])
		idx.append_array([n + ta, n + tc, n + tb])
	for k in n:  # el canto, con normales suaves hacia afuera
		var a := pts[k]
		var b := pts[(k + 1) % n]
		var prev := pts[(k + n - 1) % n]
		var next2 := pts[(k + 2) % n]
		var na := _hacia_afuera(prev, a, b)
		var nb := _hacia_afuera(a, b, next2)
		var base := verts.size()
		verts.append_array([Vector3(a.x, a.y, z), Vector3(b.x, b.y, z), Vector3(b.x, b.y, -z), Vector3(a.x, a.y, -z)])
		normals.append_array([Vector3(na.x, na.y, 0), Vector3(nb.x, nb.y, 0), Vector3(nb.x, nb.y, 0), Vector3(na.x, na.y, 0)])
		colors.append_array([canto, canto, canto, canto])
		idx.append_array([base, base + 2, base + 1, base, base + 3, base + 2])
	var basis := Basis.from_euler(giro * (PI / 180.0))
	var start := _v.size()
	for k in verts.size():
		_v.append(basis * verts[k] + en)
		_n.append(basis * normals[k])
		_c.append(colors[k])
	for k in idx:
		_i.append(start + k)
	return self


## La normal del canto en el punto b (promedio de sus dos lados), hacia afuera de la silueta (el contorno va en
## sentido horario: afuera queda a la izquierda de la marcha).
static func _hacia_afuera(a: Vector2, b: Vector2, c: Vector2) -> Vector2:
	var n1 := Vector2(a.y - b.y, b.x - a.x).normalized()
	var n2 := Vector2(b.y - c.y, c.x - b.x).normalized()
	var n := (n1 + n2).normalized()
	return n if n != Vector2.ZERO else n1


## Un destello: un cuadradito que el shader (destello.gdshader) pone siempre de cara a la cámara. Los cuatro vértices
## van en el mismo punto (`centro`); la normal lleva la esquina y el color, el momento en que titila (`fase`, de 0 a
## 1), el lado en metros y si es un resplandor redondo en vez de una estrella.
func destello(centro: Vector3, lado: float, fase: float, redondo := false) -> Formas:
	var start := _v.size()
	for esquina: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		_v.append(centro)
		_n.append(Vector3(esquina.x, esquina.y, 0.0))
		_c.append(Color(fase, lado, 1.0 if redondo else 0.0, 1.0))
	_i.append_array([start, start + 1, start + 2, start, start + 2, start + 3])
	return self


## Una chispa para lugar_fx.gdshader (como destello(), con más cosas): `clase` 0 = estrella que titila, 1 = punto de
## luz que sube y se pierde (esporas, burbujas, chispas), 2 = resplandor redondo que late; `tono`: cuál de los cuatro
## colores del lugar (0 a 3); `lado` en metros, hasta 4. Ojo: una Formas con chispas no se puede sumar() a otra (la
## normal lleva la esquina, no una dirección).
func chispa(centro: Vector3, lado: float, fase: float, clase := 0, tono := 0) -> Formas:
	var start := _v.size()
	for esquina: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		_v.append(centro)
		_n.append(Vector3(esquina.x, esquina.y, 0.0).normalized())
		_c.append(Color(fposmod(fase, 1.0), lado / 4.0, clase * 0.5, tono / 3.0))
	_i.append_array([start, start + 1, start + 2, start, start + 2, start + 3])
	return self


## Un haz de luz para lugar_haz.gdshader: un cono abierto de `desde` (radio `r0`) a `hasta` (radio `r1`). La
## transparencia del color dice cuánto brilla: todo en la base, nada en la punta (que es la que el shader mueve).
func haz(desde: Vector3, hasta: Vector3, r0: float, r1: float, color: Color, seg := 10) -> Formas:
	var eje := (hasta - desde).normalized()
	var u := eje.cross(Vector3.FORWARD if absf(eje.z) < 0.9 else Vector3.RIGHT).normalized()
	var v := eje.cross(u)
	var start := _v.size()
	for k in seg + 1:
		var a := TAU * k / seg
		var dir := u * cos(a) + v * sin(a)
		_v.append(desde + dir * r0)
		_n.append(dir)
		_c.append(Color(color.r, color.g, color.b, 1.0))
		_v.append(hasta + dir * r1)
		_n.append(dir)
		_c.append(Color(color.r, color.g, color.b, 0.0))
	for k in seg:
		var i := start + k * 2
		_i.append_array([i, i + 1, i + 2, i + 2, i + 1, i + 3])
	return self


## Rectángulo acostado (mirando hacia arriba) a la altura `y`.
func plano(x0: float, x1: float, z0: float, z1: float, y: float, color: Color) -> Formas:
	var a := minf(x0, x1)
	var b := maxf(x0, x1)
	var c := minf(z0, z1)
	var d := maxf(z0, z1)
	var start := _v.size()
	_v.append_array([Vector3(a, y, c), Vector3(b, y, c), Vector3(b, y, d), Vector3(a, y, d)])
	for k in 4:
		_n.append(Vector3.UP)
		_c.append(color)
	_i.append_array([start, start + 1, start + 2, start, start + 2, start + 3])
	return self


## Suma otra figura entera, movida.
func sumar(otra: Formas, en := Vector3.ZERO, giro := Vector3.ZERO, escala := Vector3.ONE) -> Formas:
	var xf := Transform3D(Basis.from_euler(giro * (PI / 180.0)) * Basis.from_scale(escala), en)
	var start := _v.size()
	var nb := xf.basis.inverse().transposed()
	for k in otra._v.size():
		_v.append(xf * otra._v[k])
		_n.append((nb * otra._n[k]).normalized())
		_c.append(otra._c[k])
	for k in otra._i:
		_i.append(start + k)
	return self


func malla() -> ArrayMesh:
	var m := ArrayMesh.new()
	en_malla(m)
	return m


## Suma lo armado como una superficie más de `m` (para mallas con varios materiales: uno por superficie).
func en_malla(m: ArrayMesh, material: Material = null) -> void:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = _v
	arrays[Mesh.ARRAY_NORMAL] = _n
	arrays[Mesh.ARRAY_COLOR] = _c
	arrays[Mesh.ARRAY_INDEX] = _i
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	if material != null:
		m.surface_set_material(m.get_surface_count() - 1, material)


func triangulos() -> int:
	return _i.size() / 3


## Corazón (como el de Doodles) y estrella de cinco puntas, centrados, con y hacia arriba.
static func corazon(r: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for k in 40:
		var t := TAU * k / 40.0
		var x := 16.0 * pow(sin(t), 3)
		var y := 13.0 * cos(t) - 5.0 * cos(2 * t) - 2.0 * cos(3 * t) - cos(4 * t)
		pts.append(Vector2(x, y + 2.5) * (r / 17.0))
	return pts


static func estrella(r: float, hondo := 0.5) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for k in 10:
		var rr := r if k % 2 == 0 else r * hondo
		pts.append(Vector2.from_angle(PI / 2.0 + TAU * k / 10.0) * rr)
	return pts


static func _xf(en: Vector3, giro: Vector3) -> Transform3D:
	return Transform3D(Basis.from_euler(giro * (PI / 180.0)), en)


func _sumar(verts: PackedVector3Array, normals: PackedVector3Array, indices: PackedInt32Array, xf: Transform3D,
		color: Color) -> void:
	var start := _v.size()
	var nb := xf.basis.inverse().transposed()
	for k in verts.size():
		_v.append(xf * verts[k])
		_n.append((nb * normals[k]).normalized())
		_c.append(color)
	for k in indices:
		_i.append(start + k)
