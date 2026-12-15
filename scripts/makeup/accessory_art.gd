class_name AccessoryArt
## Dibujos de los accesorios del Maquillaje (corona, vincha, orejitas, moño, lentes, hebilla), en
## estilo sticker. Se dibujan dentro de un rectángulo: en los botones y en la textura que se le pone
## a Tiny.

const IDS := ["corona", "vincha", "orejas", "mono", "lentes", "hebilla"]
const GOLD := Color("ffcf3f")


static func draw(ci: CanvasItem, id: String, rect: Rect2) -> void:
	var s := rect.size
	var at := func(u: float, v: float) -> Vector2: return rect.position + Vector2(u, v) * s
	var w := maxf(2.0, minf(s.x, s.y) * 0.045)
	match id:
		"corona":
			Doodles.fill(ci, PackedVector2Array([at.call(0.12, 0.7), at.call(0.12, 0.38), at.call(0.27, 0.56),
				at.call(0.38, 0.2), at.call(0.5, 0.5), at.call(0.62, 0.2), at.call(0.73, 0.56), at.call(0.88, 0.38),
				at.call(0.88, 0.7)]), GOLD, w)
			Doodles.fill(ci, Doodles.rounded_rect(Rect2(at.call(0.1, 0.62), s * Vector2(0.8, 0.3)), s.y * 0.08), GOLD, w)
			for q in [[0.12, 0.36, UI.TURQ], [0.38, 0.18, UI.PINK], [0.62, 0.18, UI.PINK], [0.88, 0.36, UI.TURQ]]:
				Doodles.circle(ci, at.call(q[0], q[1]), s.x * 0.05, q[2], w * 0.8)
			Doodles.fill(ci, Doodles.heart(at.call(0.5, 0.78), s.y * 0.13), Color("ff4f8b"), w * 0.8)
			Doodles.circle(ci, at.call(0.3, 0.77), s.x * 0.04, UI.TURQ, w * 0.7)
			Doodles.circle(ci, at.call(0.7, 0.77), s.x * 0.04, UI.TURQ, w * 0.7)
			Doodles.shine(ci, at.call(0.2, 0.68), s.y * 0.3)
		"vincha", "orejas":
			var arc := PackedVector2Array()
			for i in 25:
				var k := i / 24.0
				arc.append(at.call(0.04 + 0.92 * k, 0.88 - 0.5 * sin(PI * k)))
			if id == "orejas":
				for side: float in [-1.0, 1.0]:
					var bx := 0.5 + side * 0.3
					Doodles.fill(ci, PackedVector2Array([at.call(bx - side * 0.16, 0.5), at.call(bx + side * 0.04, 0.0),
						at.call(bx + side * 0.16, 0.52)]), UI.LILAC, w)
					Doodles.fill(ci, PackedVector2Array([at.call(bx - side * 0.08, 0.46), at.call(bx + side * 0.03, 0.14),
						at.call(bx + side * 0.1, 0.47)]), Color("ffb3e0"), w * 0.6)
			ci.draw_polyline(arc, UI.INK, w * 4.2, true)
			ci.draw_polyline(arc, UI.PINK if id == "vincha" else UI.LILAC, w * 2.4, true)
			if id == "vincha":
				var cols := [Color("ff7ac8"), UI.YELLOW, Color("b58cff"), UI.YELLOW, Color("ff7ac8")]
				for f in 5:
					var c: Vector2 = arc[2 + f * 5]
					var r := s.x * 0.065
					for pt in 5:
						Doodles.circle(ci, c + Vector2.from_angle(TAU * pt / 5.0 - PI / 2) * r * 0.8, r * 0.62, cols[f], w * 0.6)
					Doodles.circle(ci, c, r * 0.45, Color("fff3b0") if cols[f] != UI.YELLOW else Color("ff9ad5"), w * 0.6)
		"mono":
			var col := Color("ff5ca8")
			for side: float in [-1.0, 1.0]:
				Doodles.fill(ci, PackedVector2Array([at.call(0.5, 0.45), at.call(0.5 + side * 0.48, 0.08),
					at.call(0.5 + side * 0.5, 0.5), at.call(0.5 + side * 0.45, 0.82), at.call(0.5, 0.55)]), col, w)
				Doodles.fill(ci, PackedVector2Array([at.call(0.5 - side * 0.02, 0.55), at.call(0.5 + side * 0.22, 0.98),
					at.call(0.5 + side * 0.32, 0.9), at.call(0.5 + side * 0.08, 0.52)]), col, w)
				for dot in [Vector2(0.28, 0.32), Vector2(0.2, 0.6), Vector2(0.38, 0.62)]:
					ci.draw_circle(at.call(0.5 + side * (0.5 - dot.x), dot.y), s.x * 0.025, Color.WHITE, true, -1.0, true)
			Doodles.fill(ci, Doodles.ellipse(at.call(0.5, 0.5), s.x * 0.09, s.y * 0.14), col.darkened(0.1), w)
			Doodles.shine(ci, at.call(0.22, 0.25), s.y * 0.35)
		"lentes":
			var frame := Color("e0247a")
			ci.draw_arc(at.call(0.5, 0.48), s.x * 0.08, PI * 1.1, PI * 1.9, 12, UI.INK, w * 2.6, true)
			ci.draw_arc(at.call(0.5, 0.48), s.x * 0.08, PI * 1.1, PI * 1.9, 12, frame, w * 1.4, true)
			for side: float in [-1.0, 1.0]:
				var c: Vector2 = at.call(0.5 + side * 0.25, 0.5)
				var heart := Doodles.heart(c, s.x * 0.2)
				ci.draw_colored_polygon(heart, Color(1.0, 0.45, 0.72, 0.55))
				var outline := heart.duplicate()
				outline.append(heart[0])
				ci.draw_polyline(outline, UI.INK, w * 2.6, true)
				ci.draw_polyline(outline, frame, w * 1.4, true)
				Doodles.shine(ci, c + Vector2(-0.35, -0.3) * s.x * 0.2, s.x * 0.2)
		"hebilla":
			Doodles.star(ci, at.call(0.5, 0.52), minf(s.x, s.y) * 0.46, UI.YELLOW)
			Doodles.star(ci, at.call(0.84, 0.16), minf(s.x, s.y) * 0.14, Color.WHITE)


## Dónde va cada accesorio sobre Tiny: centro en la vista de frente de la ficha (px), ancho (px),
## cuánto queda delante de la superficie (px) y el punto de la superficie donde se apoya (la
## profundidad se mide ahí, sobre la malla). Los de la cabeza (corona, vincha, orejas) se excluyen entre sí.
const PLACE := {
	"corona": [Vector2(495, 30), 250.0, 6.0, Vector2(495, 52)],
	"vincha": [Vector2(490, 100), 390.0, 6.0, Vector2(490, 112)],
	"orejas": [Vector2(490, 62), 400.0, -10.0, Vector2(490, 74)],
	"mono": [Vector2(690, 165), 180.0, 8.0, Vector2(676, 172)],
	"lentes": [Vector2(490, 300), 360.0, 22.0, Vector2(490, 300)],
	"hebilla": [Vector2(318, 175), 95.0, 6.0, Vector2(326, 180)],
}
const HEAD := ["corona", "vincha", "orejas"]
## Proporción (alto / ancho) de cada dibujo.
const ASPECT := {"corona": 0.62, "vincha": 0.42, "orejas": 0.55, "mono": 0.62, "lentes": 0.42, "hebilla": 1.0}
