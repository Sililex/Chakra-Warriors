extends RefCounted
## Fūton rehberi kart 073 · Fūton: Shinkūgyoku v2 (Danzō): tek nefeste dokuz küçük vakum çekirdeği farklı yönlere saçılır.
## Oynanış eskisiyle birebir (futon_fx_d.futon_shinkugyoku): meşguliyet 0.7, menzil 26; k = 0..8 için 0.05 + k * 0.03 sn'de ağızdan,
## nişan yönü ±0.22 rad yana, ±0.05 dikey sapmayla; hız 50, ömür 0.8, delip geçer, yarıçap 0.55, hasar 0.28 (knock 2, light, fuuton, bleed 2).
## Görsel: plan/blender/futon/v2/futon_shinkugyoku.py → data/fx_futon_shinkugyoku.bin. Dudak önünde kısa basınç merceği (kesik kenar
## halkası + kırılma); her çekirdek önü yuvarlak, arkası iğneye incelen sıkı sarmal damla, kendi ekseninde döner; ardında ayrı kökte uzun
## ince iğne izi (çekirdek ölünce son geçerli noktada kalır ve söner). Delinen noktada küçük hava düğümü kapanır, iz devam eder.
## 001'in dört atış ritmi yok: dokuz parça 0.24 sn içinde yelpaze gibi saçılır.

const ID := "futon_shinkugyoku"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 26.0)
	if pj.live(c):
		_mercek(pj, v, c)
	# gecikmeli işlerde düğümler doğrudan yakalanmaz (silinmiş yakalama hatası): tutucu sözlük + is_instance_valid
	var h := {"c": c, "t": tt}
	for k in 9:
		pj.after(0.05 + k * 0.03, func():
			var cc = h["c"]
			if not is_instance_valid(cc) or not pj.live(cc):
				return
			var hedef = h["t"] if is_instance_valid(h["t"]) else null
			var from: Vector3 = pj._mouth_pos(cc)
			var dk: Vector3 = pj.aim_at(cc, hedef, from).rotated(Vector3.UP, randf_range(-0.22, 0.22))
			dk = (dk + Vector3.UP * randf_range(-0.05, 0.05)).normalized()
			var core := _govde(v)
			var iz := O.mi(v, "igne", O.akim("H"), {"akis": 14.0, "bosluk": 0.15})
			O.sahne().add_child(iz)
			iz.visible = false
			var ih := {"iz": iz, "core": core}
			var pr = pj.shot(cc, from, dk, 50.0, core, pj.inf(cc, ID, 0.28, {"knock": 2.0, "kind": "light", "element": "fuuton", "bleed": 2.0}), null, true, 0.8, func(pp, _h):
				_dugum(v, pp, dk))
			pr.radius = 0.55
			var yas := [0.0]
			pr.on_tick = func(p, dt: float) -> void:
				yas[0] += dt
				var cr = ih["core"]
				if is_instance_valid(cr):
					var b = cr.get_node_or_null("b")
					if b:
						b.rotation.z = 26.0 * yas[0]
				var z = ih["iz"]
				if not is_instance_valid(z):
					return
				var pos: Vector3 = p.global_position
				var L := minf(pos.distance_to(from), 2.6)
				if L > 0.15:
					z.visible = true
					_ger(z, pos, -p.global_basis.z, L)
			pr.tree_exiting.connect(func():
				var z = ih["iz"]
				if is_instance_valid(z):
					O.surec(z, 0.18, func(x: float):
						z.set_instance_shader_parameter("sonum", x / 0.18)))
			if k % 3 == 0:
				Sfx.play("whoosh", from, 1.7 + randf() * 0.3, 0.35))
	Sfx.play("wind", c.global_position, 1.4)


static func _govde(v: Dictionary) -> Node3D:
	var k := Node3D.new()
	var b := O.mi(v, "boncuk", O.akim("H"), {"akis": 9.0, "bosluk": 0.1})
	b.name = "b"
	b.scale = Vector3.ONE * 1.15
	k.add_child(b)
	return k


## İğne izi: kökü çekirdekte, ucu L m geride (yön = uçuş yönü)
static func _ger(m: MeshInstance3D, p: Vector3, ileri: Vector3, L: float) -> void:
	var f := ileri.normalized()
	var up := Vector3.UP if absf(f.y) < 0.95 else Vector3.RIGHT
	var x := up.cross(-f).normalized()
	var y := (-f).cross(x).normalized()
	# model: kök (0,0,0), uç Godot +Z'de 1 m (Blender -Y) → +Z = geri
	m.global_transform = Transform3D(Basis(x, y, -f * L), p)


## Dudak önünde kısa basınç merceği: kalın ön yay + ince kesik halkalar, ortası kırılma
static func _mercek(pj, v: Dictionary, c: Node3D) -> void:
	var fd: Vector3 = c.face_dir()
	var at: Vector3 = pj._mouth_pos(c) + fd * 0.4
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.look_at(at + fd, Vector3.UP)
	var m := O.mi(v, "mercek", O.akim("H"), {"akis": 5.0, "bosluk": 0.2})
	kok.add_child(m)
	var q := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = Vector2(0.7, 0.7)
	q.mesh = qm
	q.material_override = O.kirilma_mat()
	q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if O.kamera_uzak(at) < 25.0:
		kok.add_child(q)
	O.surec(kok, 0.35, func(x: float):
		var k := x / 0.35
		m.scale = Vector3.ONE * lerpf(0.12, 0.42, 1.0 - pow(1.0 - k, 2.0))
		m.rotation.z = 5.0 * x
		m.set_instance_shader_parameter("sonum", clampf((k - 0.45) / 0.55, 0.0, 1.0))
		q.set_instance_shader_parameter("guc", 1.3 * (1.0 - k)))


## Delinen nokta: küçük hava düğümü içe kapanır (iz devam eder: mermi delip geçer)
static func _dugum(v: Dictionary, p: Vector3, dk: Vector3) -> void:
	if O.kamera_uzak(p) > 60.0:
		return
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	kok.look_at(p + dk, Vector3.UP if absf(dk.y) < 0.95 else Vector3.RIGHT)
	var m := O.mi(v, "dugum", O.akim("H"), {"akis": 8.0, "bosluk": 0.1})
	kok.add_child(m)
	O.surec(kok, 0.2, func(x: float):
		var k := x / 0.2
		m.scale = Vector3.ONE * lerpf(0.4, 0.06, k * k)
		m.rotation.z = -14.0 * x
		m.set_instance_shader_parameter("sonum", clampf((k - 0.5) / 0.5, 0.0, 1.0)))
	Sfx.play("pop", p, 1.9, 0.3)
