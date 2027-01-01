extends RefCounted
## Efekt betiklerinin ortak tesisatı (şekil yükleme, düğüm kurma). Görünüş içermez: her tekniğin şekli ve boyası kendi dosyasındadır.
static var _m := {}


static func mesh(tek: String, ad: String) -> Mesh:
	if not _m.has(tek):
		var yol := "res://assets/fx_bl/%s/%s.glb" % [tek, tek]
		var n: Node
		if ResourceLoader.exists(yol):
			n = (load(yol) as PackedScene).instantiate()
		else:
			var g := GLTFDocument.new()
			var s := GLTFState.new()
			g.append_from_file(ProjectSettings.globalize_path(yol), s)
			n = g.generate_scene(s)
		var d := {}
		for q in n.find_children("*", "MeshInstance3D", true, false):
			d[String(q.name)] = q.mesh
		n.free()
		_m[tek] = d
	return _m[tek][ad]


static func boya(yol: String, p := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/%s.gdshader" % yol)
	for k in p:
		m.set_shader_parameter(k, p[k])
	return m


static func parca(ust: Node3D, me: Mesh, mat: Material, golge := false) -> MeshInstance3D:
	var i := MeshInstance3D.new()
	i.mesh = me
	i.material_override = mat
	if not golge:
		i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	i.extra_cull_margin = 3.0
	i.set_instance_shader_parameter("tohum", randf())
	ust.add_child(i)
	return i


static func isik(ust: Node3D, renk: Color, guc: float, menzil: float) -> OmniLight3D:
	var l := OmniLight3D.new()
	l.light_color = renk
	l.light_energy = guc
	l.omni_range = menzil
	ust.add_child(l)
	return l


## o: n, omur, bir, yon, ac, v0, v1, boy0, boy1, gy, alan, hizala, donme, egri (Vector2 noktalar)
static func sacil(ust: Node3D, me: Mesh, mat: Material, o: Dictionary) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = o.n
	p.lifetime = o.omur
	p.one_shot = o.get("bir", true)
	p.explosiveness = 0.94 if p.one_shot else 0.0
	p.local_coords = false
	p.draw_pass_1 = me
	p.material_override = mat
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.visibility_aabb = AABB(Vector3.ONE * -14, Vector3.ONE * 28)
	if o.get("hizala", false):
		p.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Y_TO_VELOCITY
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pm.emission_sphere_radius = o.get("alan", 0.5)
	pm.direction = o.get("yon", Vector3.UP)
	pm.spread = o.get("ac", 60.0)
	pm.initial_velocity_min = o.v0
	pm.initial_velocity_max = o.v1
	pm.gravity = Vector3(0, o.get("gy", -10.0), 0)
	pm.damping_min = o.get("fren", 0.0)
	pm.damping_max = o.get("fren", 0.0) * 1.5
	pm.scale_min = o.boy0
	pm.scale_max = o.boy1
	if not o.get("hizala", false):
		pm.particle_flag_rotate_y = true
		pm.angle_max = 360.0
	var c := Curve.new()
	for q in o.get("egri", [Vector2(0, 1), Vector2(0.6, 0.8), Vector2(1, 0)]):
		c.add_point(q)
	var ct := CurveTexture.new()
	ct.curve = c
	pm.scale_curve = ct
	p.process_material = pm
	ust.add_child(p)
	p.emitting = true
	return p
