class_name Fx
## Festejos: chispas al acertar y lluvia de confeti al terminar.


static func burst(parent: Node, pos: Vector2) -> void:
	var p := _particles(parent, 26, 0.9)
	p.position = pos
	p.spread = 180.0
	p.initial_velocity_min = 300.0
	p.initial_velocity_max = 650.0


static func confetti(parent: Control) -> void:
	var p := _particles(parent, 160, 3.2)
	p.position = Vector2(parent.size.x / 2.0, -40.0)
	p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	p.emission_rect_extents = Vector2(parent.size.x / 2.0, 10.0)
	p.direction = Vector2.DOWN
	p.spread = 25.0
	p.initial_velocity_min = 200.0
	p.initial_velocity_max = 520.0
	p.gravity = Vector2(0, 380)


static func _particles(parent: Node, amount: int, life: float) -> CPUParticles2D:
	var p := CPUParticles2D.new()
	p.amount = amount
	p.lifetime = life
	p.one_shot = true
	p.explosiveness = 0.95
	p.gravity = Vector2(0, 900)
	p.scale_amount_min = 10.0
	p.scale_amount_max = 20.0
	p.angle_min = 0.0
	p.angle_max = 360.0
	p.angular_velocity_min = -360.0
	p.angular_velocity_max = 360.0
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.2, 0.4, 0.6, 0.8])
	g.colors = PackedColorArray([UI.PINK, UI.TURQ, UI.VIOLET, UI.YELLOW, Color.WHITE])
	g.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	p.color_initial_ramp = g
	p.emitting = true
	parent.add_child(p)
	parent.get_tree().create_timer(life + 0.5).timeout.connect(p.queue_free)
	return p
