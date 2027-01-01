extends "res://scripts/combat/kuyruk_mod.gd"
## Isobu'nun Baryon'u: su camından üç kabuklu kuyruk. Basılı tut: kuyruklar önde kapanıp su basıncı biriktirir; bırakınca yelpazeler açılır,
## dalga ileri boşalır: önündekileri sürükler ve ıslatır, geçtiği yerde mercan biter. Zayıflığı şimşek.

func ger() -> bool:
	T_VUR = 0.16
	T_TUT = 0.6
	ZAYIF = ["shock", "Kabuk çatladı!"]
	return _gerdir([C.t(0.0, 0.40, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT), C.t(0.30, 0.75, 0, 10, C.R_SEAL, C.L_SEAL, F.LOW), C.t(60.0, 0.85, 0, 14, C.R_SEAL, C.L_SEAL, F.LOW)], "water", 0.7)


func vur(dmg: float) -> void:
	_savur(dmg, [C.t(0.0, 0.85, 0, 14, C.R_SEAL, C.L_SEAL, F.LOW), C.t(0.08, 0.70, 0, -6, C.R_COCK, C.L_COCK, F.SHIFT), C.t(0.16, 0.80, 0, 22, C.R_PUNCH, C.L_PUNCH, F.STEPIN),
		C.t(0.60, 0.78, 0, 20, C.R_PUNCH, C.L_PUNCH, F.STEPIN), C.t(1.05, 0.35, 0, 4, C.R_GUARD, C.L_GUARD, F.FIGHT)], 1.05)


func _kare(_dt: float) -> void:
	if evre == 1:   # üç yelpaze önde kapanır
		oran4 = 8.0
		for k in NT:
			var a := k * TAU / 3.0 + t * 1.2
			hedef4.append(kol(k, Vector3(cos(a) * 0.16, -0.25 + sin(a) * 0.16, 0.75) + Vector3(sin(t * 40.0), cos(t * 37.0), 0) * 0.012 * guc, 0.35, 0.95))
	elif evre in [2, 3]:
		oran4 = 30.0
		for k in NT:
			var a := k * TAU / 3.0 + PI / 6.0
			hedef4.append(kol(k, Vector3(cos(a) * 0.75, -0.25 + sin(a) * 0.55, 1.15), 0.45, 1.0))


func _duz_iz(at: Vector3, fin: bool) -> void:
	var ps: CPUParticles3D = LazyFx.g("Sangoko")._kabarcik(95 if fin else 30, 0.7, true)
	ps.spread = 65.0
	ps.initial_velocity_min = 1.0
	ps.initial_velocity_max = 6.0 if fin else 3.5
	ps.scale_amount_max = 2.2
	who.get_parent().add_child(ps)
	ps.global_position = at
	ps.emitting = true
	who.get_tree().create_timer(1.4).timeout.connect(ps.queue_free)


func _carp() -> void:
	var yon := ileri()
	var o := who.global_position
	var vurulan := {}
	Sfx.play("water", o, 0.55)
	sars(0.35 + 0.3 * guc)
	var n := 3 + int(guc * 2.01)
	Dalga.koy(who, o + yon * 0.8, yon, 1.6 + n * 1.3)
	for i in n:   # dalga ilerledikçe sırayla yetişir
		sonra(0.04 + 0.10 * i, func():
			var at := yere(o + yon * (1.5 + i * 1.3))
			for f in who.get_tree().get_nodes_in_group("fighters"):
				if f == who or not is_instance_valid(f) or f.is_dead() or vurulan.has(f) or not Combat.hostile(who, f) or f.global_position.distance_to(at) > 1.5 + 0.18 * i:
					continue
				vurulan[f] = true
				vurus(f.global_position + Vector3.UP * 0.9, 0.6, {"dmg": hasar, "knock": 12.0 + 6.0 * guc, "launch": 3.0 + 2.0 * guc, "element": "suiton"})
				durum([f], "wet", 5.0)
			_duz_iz(at + Vector3.UP * 0.5, i % 2 == 0)
			if i % 2 == 1 and catlak < 0.5:
				LazyFx.g("Sangoko").Mercan.koy(who, at, 0.55 + 0.2 * guc, hasar * 0.10))


## İleri boşalan dalga: arazinin üstünde koşan kıvrık su sırtı, sonunda köpürüp dağılır
class Dalga extends MeshInstance3D:
	static var ag: ArrayMesh
	var t := 0.0
	var yol_ := 5.0
	var d := Vector3.FORWARD
	var a := Vector3.ZERO
	var mat: ShaderMaterial
	static func koy(kim: Node3D, at: Vector3, yon: Vector3, uz: float) -> void:
		var q := Dalga.new()
		if ag == null:
			var s := SurfaceTool.new()
			s.begin(Mesh.PRIMITIVE_TRIANGLES)
			for j in 15:
				for i in 41:
					s.set_uv(Vector2(i / 40.0, j / 14.0))
					s.set_normal(Vector3.UP)
					s.add_vertex(Vector3(i / 20.0 - 1.0, j / 14.0, 0))
			for j in 14:
				for i in 40:
					var k := j * 41 + i
					for x in [k, k + 41, k + 1, k + 1, k + 41, k + 42]:
						s.add_index(x)
			ag = s.commit()
		q.mesh = ag
		q.mat = ShaderMaterial.new()
		q.mat.shader = load("res://shaders/bary_dalga.gdshader")
		q.material_override = q.mat
		q.custom_aabb = AABB(Vector3(-4, -1, -4), Vector3(8, 5, 8))
		q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		q.yol_ = uz
		q.d = yon
		q.a = at
		kim.get_parent().add_child(q)
		q._yerles()
	func _yerles() -> void:
		var u := 1.0 - pow(1.0 - minf(1.0, t / 0.80), 1.35)
		var p := a + d * yol_ * u
		var g := Game.ground_height(p.x, p.z)
		if absf(g - a.y) < 4.0:
			p.y = g
		global_transform = Transform3D(Basis(Vector3.UP.cross(d), Vector3.UP, d), p)
	func _process(dt: float) -> void:
		t += dt
		_yerles()
		mat.set_shader_parameter("u", t / 1.15)
		if t > 1.15:
			queue_free()
