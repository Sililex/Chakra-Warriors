extends RefCounted
## Fūton: Taifū Ikka v2 (Fūton rehberi kart 055): önünde doğan dev tayfun ileri yürür, içine gireni döndürüp göğe fırlatır.
## Oynanış eskisiyle birebir (futon_fx_c.futon_taifu_ikka): meşguliyet 1.1, başlangıç önde 4 m (zemin), 3.2 sn boyunca 1/20 sn'de bir
## göz 30 m ileri yürür; 5.5 m içindeki her düşman bir kez yakalanır: rüzgârla kaldırma (9 m, 1.4 sn) + isabet (gövde + 0.5 m,
## çarpan 1.3, savurma 4, fırlatma 10, ağır); sarsıntı 0.9, rüzgâr sesi.
## Görsel: plan/blender/futon/v2/futon_taifu_ikka.py → data/fx_futon_taifu_ikka.bin. Taban kolları dıştan içe sürükler, gövde helisleri
## yukarı taşır (aralıklı, içi görünür; içerideki hedef dolgu altında kalmaz), üst saçak yürüyüş yönüne yatık; göz oyun adımlarıyla
## (20/sn) ilerler, görsel her karede yumuşak izler. Yakalamada tepeden hedef yönünde uzun kol açılır. Toz zemin renginde, alçakta.

const ID := "futon_taifu_ikka"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.1)
	var d = pj.fwd(c, t)
	var start = pj.gp(c.global_position + d * 4.0)
	var caught = {}
	var hz := {"p": start, "k": 0.0}
	if not v.is_empty():
		hz["kok"] = _tayfun(v, start, d, hz)   # gecikmeli işlev düğümü doğrudan yakalamaz
	pj.every(3.2, 1.0 / 20.0, func(i, k):
		var p = pj.gp(start + d * k * 30.0)
		hz["p"] = p
		hz["k"] = k
		var kok = hz.get("kok")
		if not is_instance_valid(kok):
			kok = null
		if i % 5 == 0 and kok != null:
			O.YI.ekle(p, 6.0, O.YI.RUZGAR, 0.7, Vector3.ZERO, 1.4)
		for e in pj.enemies_near(c, p, 5.5):
			if pj.live(e) and not caught.has(e):
				caught[e] = true
				pj._wind_lift(c, e, 9.0, 1.4)
				if kok != null:
					_kol(v, kok, e)
				pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.5, pj.inf(c, ID, 1.3, {"knock": 4.0, "launch": 10.0, "kind": "heavy", "element": "fuuton"})), Callable())
	pj.shake(0.9)
	Sfx.play("wind", start, 0.5)


## Tayfun: gözü oyun adımlarını kare kare yumuşak izler; 0-0.35 sn doğar, 3.2-4.1 sn üstten çözülür
static func _tayfun(v: Dictionary, start: Vector3, d: Vector3, hz: Dictionary) -> Node3D:
	var yd := Vector3(d.x, 0.0, d.z)
	yd = yd.normalized() if yd.length() > 0.05 else Vector3.FORWARD
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = start
	kok.global_basis = Basis.looking_at(yd, Vector3.UP)
	var V := O.akim("V")
	var tb := O.mi(v, "taban", V, {"yuru": 0.0, "akis": 6.0, "bosluk": 0.35})
	var yat := Node3D.new()   # gövde + üst: yürüyüş yönüne hafif yatık
	kok.add_child(tb)
	kok.add_child(yat)
	var gv := O.mi(v, "govde", V, {"yuru": 0.0, "akis": -7.0, "bosluk": 0.28})
	yat.add_child(gv)
	var ust_k := Node3D.new()
	ust_k.position = Vector3(0, 7.2, 0)
	yat.add_child(ust_k)
	var us := O.mi(v, "ust", V, {"yuru": 0.0, "akis": 5.0, "bosluk": 0.3})
	us.position = Vector3(0, -7.2, 0)
	ust_k.add_child(us)
	var uzak := O.kamera_uzak(start)
	var zt := {"z": null}
	if uzak < 70.0:
		var g: Vector3 = FutonLib.floor_at(start)
		var gc: Color = FutonLib.ground_col(g)
		var cols := [gc, gc.darkened(0.3)]
		if FutonLib.has_leaves(g):
			cols = [Color("6E9A3C"), Color("4E7230")]   # ormanda yaprak; kayada / kumda zemin tanesi
		var z := O.zerre(40 if uzak < 30.0 else 16, 3.2, Vector3.UP, 25.0, 3.0, 7.0, cols, false)
		var pm := z.process_material as ParticleProcessMaterial
		pm.tangential_accel_min = 14.0
		pm.tangential_accel_max = 24.0
		pm.radial_accel_min = -6.0
		pm.radial_accel_max = -3.0
		pm.gravity = Vector3(0, 1.0, 0)
		O.sahne().add_child(z)
		z.global_position = start + Vector3.UP * 0.4
		zt["z"] = z
		z.get_tree().create_timer(5.5).timeout.connect(z.queue_free)
	var a := AudioStreamPlayer3D.new()
	a.stream = Sfx._pick("wind")
	a.unit_size = 10.0
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.8))
	a.pitch_scale = 0.55
	a.autoplay = true
	kok.add_child(a)
	O.surec(kok, 4.1, func(x: float):
		var hedef: Vector3 = hz["p"]
		kok.global_position = kok.global_position.lerp(hedef, 0.25)
		if is_instance_valid(zt["z"]):
			zt["z"].global_position = kok.global_position + Vector3.UP * 0.4
			if x > 3.2:
				zt["z"].emitting = false
		var k: float = hz["k"]
		var ac := 1.0 - pow(1.0 - clampf(x / 0.35, 0.0, 1.0), 2.0)
		var son := clampf((x - 3.2) / 0.9, 0.0, 1.0)
		kok.scale = Vector3(0.8, 0.8 * (1.0 + 0.25 * k), 0.8) * (0.3 + 0.7 * ac)
		yat.rotation.x = -0.12 * ac   # üst ileri yatık
		ust_k.rotation.x = -0.18 * ac
		tb.rotation.y = x * 1.6
		gv.rotation.y = x * 4.2
		us.rotation.y = x * 2.6
		tb.set_instance_shader_parameter("yuru", ac * 1.05)
		gv.set_instance_shader_parameter("yuru", clampf(x / 0.45, 0.0, 1.0) * 1.05)
		us.set_instance_shader_parameter("yuru", clampf((x - 0.2) / 0.3, 0.0, 1.0) * 1.05)
		for m in [tb, gv, us]:
			m.set_instance_shader_parameter("sonum", son)
		a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.8 * (1.0 - son))))
	return kok


## Yakalama: tepeden hedef yönünde açılan uzun kol (0.6 sn), tayfunla birlikte yürür
static func _kol(v: Dictionary, kok: Node3D, e: Node3D) -> void:
	var dd: Vector3 = e.global_position - kok.global_position
	dd.y = 0.0
	dd = dd.normalized() if dd.length() > 0.1 else -kok.global_basis.z
	var kp := Node3D.new()
	kok.add_child(kp)
	kp.basis = Basis.looking_at(kok.global_basis.orthonormalized().inverse() * dd, Vector3.UP)
	var m := O.mi(v, "kol", O.akim("V"), {"yuru": 0.0, "akis": 9.0, "bosluk": 0.2})
	kp.add_child(m)
	O.surec(kp, 0.6, func(x: float):
		var u := x / 0.6
		m.set_instance_shader_parameter("yuru", minf(1.05, u * 2.6))
		m.set_instance_shader_parameter("sonum", clampf((u - 0.5) / 0.5, 0.0, 1.0)))
