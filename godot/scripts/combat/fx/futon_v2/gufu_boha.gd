extends RefCounted
## Gufū Bōha v2 (Fūton rehberi kart 053): atanın çevresinde dönen kasırga perdesi; yaklaşanı iter, mermiyi savurur.
## Oynanış eskisiyle birebir (futon_g5.gufu_boha): meşguliyet 0.5; 4 sn boyunca 0.3 sn'de bir: 3.6 m içindeki düşmanlara itiş isabeti
## (gövde + 0.3 m, çarpan 0.3, savurma 9 dışa, hafif), 4 m içindeki yabancı mermilerin yönü merkezden dışa çevrilir (hız korunur); rüzgâr sesi.
## Görsel: plan/blender/futon/v2/gufu_boha.py → data/fx_gufu_boha.bin. Çerçeve (üç eğik sarmal şerit, göz hizası önde açık) ve iç akış
## ters yönlerde döner; yakın itişte dış kenar o yönde dışa kabarır (dikey hilal), mermi saptırmada mermiyle birlikte dışa kıvrılan iki ince
## çizgi (ikisi bilerek farklı); süre sonunda perde üstten çözülür.

const ID := "gufu_boha"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.5)
	var kok: Node3D = _perde(v, c) if not v.is_empty() else null
	var kw = weakref(kok) if kok else null
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(4.0, 0.3, func(i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if not pj.live(c_can):
			return
		var at = pj.gp(c_can.global_position)
		for e in pj.enemies_near(c_can, at, 3.6):
			if pj.live(e):
				var vv = (e.global_position - at)
				vv.y = 0
				pj.hit(c_can, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c_can, ID, 0.3, {"knock": 9.0, "kind": "light", "element": "fuuton", "dir": vv.normalized()}))
				if not v.is_empty():
					_itis(v, at, vv, kw)
		var say := 0
		for pr in c_can.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(pr) and pr.get("shooter") != c_can and pr.global_position.distance_to(at + Vector3.UP) < 4.0:
				pr.vel = (pr.global_position - at).normalized() * pr.vel.length()
				if not v.is_empty() and say < 4:
					say += 1
					_sapma(v, pr.global_position, pr.vel)
		if i % 2 == 0 and at.y - FutonLib.floor_at(at).y < 1.5:
			O.YI.ekle(at, 3.4, O.YI.RUZGAR, 0.6, Vector3.ZERO, 0.9), Callable())
	Sfx.play("wind", c.global_position, 0.8)


## Perde: karakteri izler (dünya yönünde), 0.25 sn'de açılır, 4 sn döner, son 0.45 sn'de üstten çözülür
static func _perde(v: Dictionary, c: Node3D) -> Node3D:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = c.global_position
	var V := O.akim("V")
	var pd := O.mi(v, "perde", V, {"yuru": 0.0, "akis": 5.0, "bosluk": 0.22})
	var ic := O.mi(v, "ic", V, {"yuru": 0.0, "akis": -8.0, "bosluk": 0.45})
	kok.add_child(pd)
	kok.add_child(ic)
	var g: Vector3 = FutonLib.floor_at(c.global_position)
	if c.global_position.y - g.y < 1.5 and O.kamera_uzak(g) < 35.0:
		var gc: Color = FutonLib.ground_col(g)
		var z := O.zerre(16, 2.4, Vector3.UP, 30.0, 1.5, 3.5, [gc, gc.darkened(0.3)], false)
		kok.add_child(z)
		z.position = Vector3(0, 0.15, 0)
		(z.process_material as ParticleProcessMaterial).tangential_accel_min = 6.0
		(z.process_material as ParticleProcessMaterial).tangential_accel_max = 10.0
		var zt := {"z": z}
		kok.get_tree().create_timer(3.6).timeout.connect(func():
			if is_instance_valid(zt["z"]):
				zt["z"].emitting = false)
	var a := AudioStreamPlayer3D.new()
	a.stream = Sfx._pick("wind")
	a.unit_size = 5.0
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.55))
	a.pitch_scale = 0.75
	a.autoplay = true
	kok.add_child(a)
	var cw: WeakRef = weakref(c)
	O.surec(kok, 4.45, func(x: float):
		var cc = cw.get_ref()
		if cc != null and is_instance_valid(cc):
			kok.global_position = cc.global_position
		var ac := clampf(x / 0.25, 0.0, 1.0)
		var son := clampf((x - 4.0) / 0.45, 0.0, 1.0)
		pd.set_instance_shader_parameter("yuru", ac * 1.05)
		ic.set_instance_shader_parameter("yuru", clampf(ac * 1.3 - 0.2, 0.0, 1.05))
		pd.set_instance_shader_parameter("sonum", son)
		ic.set_instance_shader_parameter("sonum", minf(1.0, son * 1.4))
		pd.rotation.y = x * 3.1
		ic.rotation.y = -x * 5.2
		var kab: float = kok.get_meta("kab", 0.0)
		if kab > 0.0:
			kok.set_meta("kab", maxf(0.0, kab - 1.0 / 60.0 * 4.0))
		pd.scale = Vector3.ONE * (0.85 + 0.15 * ac + 0.07 * kab)
		a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.55 * (1.0 - son))))
	return kok


## Yakın itiş: dış kenar o yönde dışa kabarır (dikey hilal, 0.3 sn) + perde anlık şişer
static func _itis(v: Dictionary, at: Vector3, yon: Vector3, kw) -> void:
	if yon.length() < 0.05:
		return
	var d := yon.normalized()
	if kw != null:
		var kok = kw.get_ref()
		if kok != null and is_instance_valid(kok):
			kok.set_meta("kab", 1.0)
	var kp := Node3D.new()
	O.sahne().add_child(kp)
	kp.global_position = at + d * 2.5
	kp.global_basis = Basis.looking_at(d, Vector3.UP)
	var m := O.mi(v, "itis", O.akim("V"), {"yuru": 0.0, "akis": 6.0, "bosluk": 0.15})
	kp.add_child(m)
	O.surec(kp, 0.32, func(x: float):
		var u := x / 0.32
		m.position = Vector3(0, 0, -1.1 * (1.0 - pow(1.0 - u, 2.0)))
		m.scale = Vector3(1.0, 1.0, 1.0 + 0.6 * u)
		m.set_instance_shader_parameter("yuru", minf(1.05, u * 3.0))
		m.set_instance_shader_parameter("sonum", clampf((u - 0.4) / 0.6, 0.0, 1.0)))


## Mermi saptırma: mermiyle birlikte dışa kıvrılan iki ince çizgi (0.35 sn)
static func _sapma(v: Dictionary, p: Vector3, vel: Vector3) -> void:
	if O.kamera_uzak(p) > 45.0 or vel.length() < 0.1:
		return
	var kp := Node3D.new()
	O.sahne().add_child(kp)
	kp.global_position = p
	var d := vel.normalized()
	kp.global_basis = Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT)
	var m := O.mi(v, "sapma", O.akim("V"), {"yuru": 0.0, "akis": 12.0, "bosluk": 0.1})
	kp.add_child(m)
	var hiz := vel * 0.35
	O.surec(kp, 0.35, func(x: float):
		var u := x / 0.35
		kp.global_position += hiz / 60.0
		m.rotation.z = u * 2.4
		m.set_instance_shader_parameter("yuru", minf(1.05, u * 3.5))
		m.set_instance_shader_parameter("sonum", clampf((u - 0.45) / 0.55, 0.0, 1.0)))
