extends RefCounted
## Katon: Akanebi — özgün ateş topu görünüşü (yalnız bu tekniğin). DENEME: henüz jutsu listesine bağlı değil.
## Şekiller plan/blender/katon/akanebi/akanebi.py'den, boya shaders/akanebi/. Birim = topun yarıçapı, ileri = -Z.
## Sıra: toplanma (küçülüp parlar) → şişerek çıkış → kurdeleli uçuş → yere vuran ışık, alev dilleri, dalga → yanık.

const GLB := "res://assets/fx_bl/akanebi/akanebi.glb"
static var _m := {}


static func mesh(ad: String) -> Mesh:
	if _m.is_empty():
		var n: Node
		if ResourceLoader.exists(GLB):
			n = (load(GLB) as PackedScene).instantiate()
		else:   # içe aktarılmadan önceki deneme
			var g := GLTFDocument.new()
			var s := GLTFState.new()
			g.append_from_file(ProjectSettings.globalize_path(GLB), s)
			n = g.generate_scene(s)
		for q in n.find_children("*", "MeshInstance3D", true, false):
			_m[String(q.name)] = q.mesh
		n.free()
	return _m[ad]


static func boya(yol: String, p := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/akanebi/%s.gdshader" % yol)
	for k in p:
		m.set_shader_parameter(k, p[k])
	return m


static func parca(ust: Node3D, me: Mesh, mat: Material) -> MeshInstance3D:
	var i := MeshInstance3D.new()
	i.mesh = me
	i.material_override = mat
	i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	i.extra_cull_margin = 4.0
	i.set_instance_shader_parameter("tohum", randf())
	ust.add_child(i)
	return i


static func isik(ust: Node3D, guc: float, menzil: float) -> OmniLight3D:
	var l := OmniLight3D.new()
	l.light_color = Color(1.0, 0.52, 0.22)
	l.light_energy = guc
	l.omni_range = menzil
	ust.add_child(l)
	return l


static func korlar(n: int, omur: float, bir: bool, yon: Vector3, ac: float, v0: float, v1: float, boy: float, gy: float) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = n
	p.lifetime = omur
	p.one_shot = bir
	p.explosiveness = 0.95 if bir else 0.0
	p.local_coords = false
	p.draw_pass_1 = mesh("kor")
	var sm := StandardMaterial3D.new()
	sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.cull_mode = BaseMaterial3D.CULL_DISABLED
	sm.albedo_color = Color(2.6, 1.0, 0.10)
	p.material_override = sm
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.visibility_aabb = AABB(Vector3.ONE * -14, Vector3.ONE * 28)
	p.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Y_TO_VELOCITY
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pm.emission_sphere_radius = 0.7
	pm.direction = yon
	pm.spread = ac
	pm.initial_velocity_min = v0
	pm.initial_velocity_max = v1
	pm.gravity = Vector3(0, gy, 0)
	pm.damping_min = 1.5
	pm.damping_max = 5.0
	pm.scale_min = boy * 0.4
	pm.scale_max = boy * 1.4
	var c := Curve.new()
	c.add_point(Vector2(0, 1)); c.add_point(Vector2(1, 0))
	var ct := CurveTexture.new()
	ct.curve = c
	pm.scale_curve = ct
	p.process_material = pm
	return p


class Top extends Node3D:
	var t := 0.0
	var R := 1.0
	var topla := 0.14        # toplanma süresi
	var govde := Node3D.new()
	var kur: Array = []
	var hale: MeshInstance3D
	var isi: OmniLight3D

	func _process(dt: float) -> void:
		t += dt
		var s: float
		if t < topla:
			var a := t / topla
			s = 0.10 + 0.20 * a * a
			hale.set_instance_shader_parameter("guc", 0.25 + 0.55 * a)
		else:
			var b := minf(1.0, (t - topla) / 0.22)
			s = lerpf(0.30, 1.0, 1.0 - pow(1.0 - b, 3.0)) + 0.16 * sin(b * PI)
			hale.set_instance_shader_parameter("guc", 0.34 + 0.05 * sin(t * 23.0))
		govde.scale = Vector3(1, 1, lerpf(0.55, 1.0, smoothstep(topla, topla + 0.25, t))) * R * s
		for i in 3:
			kur[i].rotation.z += dt * [4.5, 6.0, 8.0][i]
			kur[i].set_instance_shader_parameter("erime", 1.0 - smoothstep(topla, topla + 0.15 + i * 0.06, t))
		hale.scale = Vector3.ONE * R * 5.2 * maxf(s, 0.35)
		isi.light_energy = (4.0 + 0.7 * sin(t * 31.0)) * s


static func top_kur(R: float) -> Top:
	var d := Top.new()
	d.R = R
	d.add_child(d.govde)
	parca(d.govde, mesh("oz"), boya("alev", {"tur": 0, "hiz": 2.6, "sik": 7.0}))
	parca(d.govde, mesh("yele"), boya("alev", {"tur": 1, "hiz": 3.8, "sik": 4.0}))
	for i in 3:
		d.kur.append(parca(d.govde, mesh("kurdele_%d" % i), boya("alev", {"tur": 1, "hiz": 3.2 + i * 0.6, "sik": 3.0})))
	var q := QuadMesh.new()
	d.hale = parca(d, q, boya("isilti"))
	d.isi = isik(d, 0.0, 12.0 * R)
	d.add_child(korlar(60, 0.7, false, Vector3.UP, 180.0, 0.5, 3.0, 0.11 * R, 1.5))
	d._process(0.0)
	return d


class Carpma extends Node3D:
	var t := 0.0
	var R := 1.0
	var dil: Array = []
	var dalga: MeshInstance3D
	var hale: MeshInstance3D
	var yanik: MeshInstance3D
	var isi: OmniLight3D

	func _process(dt: float) -> void:
		t += dt
		for i in dil.size():
			var b := clampf((t - i * 0.06) / (0.95 - i * 0.12), 0.0, 1.0)
			var g := 1.0 - pow(1.0 - minf(1.0, b * 3.2), 3.0)   # çok hızlı açılır, yavaş dağılır
			dil[i].visible = b > 0.0 and b < 1.0
			dil[i].scale = Vector3(g, g * (1.0 + 0.35 * b), g) * R * (1.0 - i * 0.28)
			dil[i].rotation.y += dt * (0.5 - i * 1.3)
			dil[i].set_instance_shader_parameter("acil", 0.25 + 1.0 * g)
			dil[i].set_instance_shader_parameter("isi", 0.55 * (1.0 - smoothstep(0.0, 0.22, b)) - 0.25 * b)
			dil[i].set_instance_shader_parameter("erime", smoothstep(0.28, 1.0, b))
		var w := clampf(t / 0.50, 0.0, 1.0)
		dalga.visible = w < 1.0
		var ws := R * lerpf(0.4, 2.5, 1.0 - pow(1.0 - w, 3.0))
		dalga.scale = Vector3(ws, R, ws)
		dalga.set_instance_shader_parameter("acil", 1.3)
		dalga.set_instance_shader_parameter("erime", w * w)
		var f := 1.0 - clampf(t / 0.32, 0.0, 1.0)
		hale.visible = f > 0.0
		hale.scale = Vector3.ONE * R * (9.0 - 3.0 * f)
		hale.set_instance_shader_parameter("guc", 1.5 * f * f)
		isi.light_energy = 11.0 * pow(1.0 - clampf(t / 1.1, 0.0, 1.0), 2.0)
		yanik.set_instance_shader_parameter("kor", pow(1.0 - clampf(t / 3.5, 0.0, 1.0), 1.4))
		yanik.set_instance_shader_parameter("sol", smoothstep(0.0, 0.12, t) * (1.0 - smoothstep(7.0, 9.0, t)))
		if t > 9.0:
			queue_free()


## Yer noktasında çarpma (R = topun yarıçapı)
static func carpma_kur(R: float) -> Carpma:
	var d := Carpma.new()
	d.R = R
	for i in 2:
		d.dil.append(parca(d, mesh("yaprak"), boya("alev", {"tur": 2, "hiz": 2.0 + i, "sik": 3.0})))
		d.dil[i].rotation.y = randf() * TAU
	d.dalga = parca(d, mesh("dalga"), boya("alev", {"tur": 3, "hiz": 1.5, "sik": 22.0}))
	d.dalga.position.y = 0.06
	d.hale = parca(d, QuadMesh.new(), boya("isilti"))
	d.hale.position.y = R
	var pm := PlaneMesh.new()
	pm.size = Vector2.ONE * R * 5.4
	d.yanik = parca(d, pm, boya("yanik"))
	d.yanik.position.y = 0.04
	d.isi = isik(d, 11.0, 17.0 * R)
	d.isi.position.y = R * 1.2
	var k := korlar(110, 1.2, true, Vector3.UP, 75.0, 5.0, 16.0, 0.13 * R, -11.0)
	k.position.y = 0.6
	d.add_child(k)
	k.emitting = true
	d._process(0.0)
	return d
