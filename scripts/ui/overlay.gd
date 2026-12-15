class_name Overlay
extends ColorRect
## Capa oscura con un cartel centrado que aparece con rebote: una ficha blanca de vidrio, como las del home
## (assets/ui/ficha_blanco.png). El contenido se agrega a `box`.

var box := VBoxContainer.new()
var _panel := PanelContainer.new()


func _init() -> void:
	color = Color("5b3f8c", 0.35)
	mouse_filter = MOUSE_FILTER_STOP
	visible = false
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	add_child(center)
	_panel.add_theme_stylebox_override("panel", cartel())
	center.add_child(_panel)
	box.add_theme_constant_override("separation", 34)
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	_panel.add_child(box)


## El fondo de un cartel: la ficha blanca, con aire adentro.
static func cartel(aire := 56) -> StyleBoxTexture:
	var sb := UI.ficha("blanco")
	for side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
		sb.set_content_margin(side, aire)
	return sb


func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)


func open() -> void:
	visible = true
	_panel.pivot_offset = _panel.size / 2.0
	_panel.scale = Vector2(0.6, 0.6)
	modulate.a = 0.0
	var tw := create_tween().set_parallel()
	tw.tween_property(self, "modulate:a", 1.0, 0.15)
	tw.tween_property(_panel, "scale", Vector2.ONE, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func close() -> void:
	visible = false
