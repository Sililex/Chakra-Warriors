extends RefCounted
## Fūton: Kiryū Ranbu v2 (Fūton rehberi kart 060): atanın çevresinde dans eden üç küçük hortum doğar ve düşmanların peşine düşer.
## Oynanış eskisiyle birebir (futon_fx_d.futon_kiryu_ranbu): meşguliyet 0.8; üç hortum atanın 3 m çevresinde (zemin) doğar; her biri
## 4 sn boyunca 1/15 sn'de bir 20 m içindeki en yakın düşmana en çok 0.6 m kayar (zemine oturur); 5 adımda bir 1 m yukarıda 1.8 m isabet
## (çarpan 0.18, savurma 3, fırlatma 5, hafif); rüzgâr sesi. Hedef seçimi eskisi gibi oyun adımında; görsel yalnız konumu kare kare yumuşatır.
## Görsel: plan/blender/futon/v2/futon_kiryu_ranbu.py → data/fx_futon_kiryu_ranbu.bin. Her hortum ayrı düğüm, ayrı evre / hızda yalpalar;
## taban rotayı izler, tepe gecikir (birinin dönüşü diğerini döndürmez). Gerçek temasta kendi hunisinden hedefe küçük bir kol çıkar.
## Her hortum kendi konumsal ıslığını taşır.

const ID := "futon_kiryu_ranbu"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	for k in 3:
		var pos = {"p": pj.gp(c.global_position + Vector3(cos(k * TAU / 3.0), 0, sin(k * TAU / 3.0)) * 3.0), "son": false, "kol": []}
		if not v.is_empty():
			_hortum(v, pos, k)
		pj.every(4.0, 1.0 / 15.0, func(i, _kk):
			var target = null
			var best = 20.0
			for e in pj.enemies_near(c, pos["p"], 20.0):
				if pj.live(e) and e.global_position.distance_to(pos["p"]) < best:
					best = e.global_position.distance_to(pos["p"])
					target = e
			if target:
				var vv = target.global_position - pos["p"]
				vv.y = 0
				pos["p"] = pj.gp(pos["p"] + vv.normalized() * minf(vv.length(), 0.6))
			if i % 5 == 0:
				var hs = pj.hit(c, pos["p"] + Vector3.UP, 1.8, pj.inf(c, ID, 0.18, {"knock": 3.0, "launch": 5.0, "kind": "light", "element": "fuuton"}))
				for h in hs:
					if is_instance_valid(h):
						(pos["kol"] as Array).append(h.global_position)
			if i % 6 == k * 2:
				O.YI.ekle(pos["p"], 1.8, O.YI.RUZGAR, 0.5, Vector3.ZERO, 1.0)
		, func():
			pos["son"] = true)
	Sfx.play("wind", c.global_position, 1.0)


## Hortum: taban oyun konumunu kare kare yumuşak izler, tepe daha yavaş (gecikme); kendi evresinde yalpa; bitince incelip söner
static func _hortum(v: Dictionary, pos: Dictionary, k: int) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = pos["p"]
	var V := O.akim("V")
	var al := O.mi(v, "alt", V, {"yuru": 0.0, "akis": -7.0 - k, "bosluk": 0.3})
	kok.add_child(al)
	var ust := Node3D.new()   # tepe: ayrı düğüm, dünya konumu gecikmeli
	O.sahne().add_child(ust)
	ust.global_position = kok.global_position
	var us := O.mi(v, "ust", V, {"yuru": 0.0, "akis": -8.0 - k, "bosluk": 0.35})
	ust.add_child(us)
	var uzak := O.kamera_uzak(kok.global_position)
	var z: GPUParticles3D = null
	if uzak < 40.0:
		var g: Vector3 = FutonLib.floor_at(kok.global_position)
		var gc: Color = FutonLib.ground_col(g)
		var cols := [gc, gc.darkened(0.3)]
		if FutonLib.has_leaves(g):
			cols = [Color("6E9A3C"), Color("4E7230")]
		z = O.zerre(10, 0.7, Vector3.UP, 25.0, 1.5, 3.5, cols, false)
		var pm := z.process_material as ParticleProcessMaterial
		pm.tangential_accel_min = 8.0
		pm.tangential_accel_max = 14.0
		pm.gravity = Vector3(0, -1.5, 0)
		z.local_coords = false
		kok.add_child(z)
		z.position = Vector3(0, 0.15, 0)
	var a := AudioStreamPlayer3D.new()
	a.stream = Sfx._pick("wind")
	a.unit_size = 4.0
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.4))
	a.pitch_scale = 1.6 + 0.15 * k
	a.autoplay = true
	kok.add_child(a)
	var ev := k * 2.1
	var hiz := 7.0 + k * 1.3
	var durum := {"bit": -1.0, "ust": ust}   # tepe düğümü sözlükte (gecikmeli işlev düğümü doğrudan yakalamaz)
	O.surec(kok, 5.2, func(x: float):
		var hedef: Vector3 = pos["p"]
		kok.global_position = kok.global_position.lerp(hedef, 0.2)
		var ac := 1.0 - pow(1.0 - clampf(x / 0.3, 0.0, 1.0), 2.0)
		# yalpa: her hortum kendi evresinde (birinin dönüşü diğerini etkilemez)
		var yal := Vector3(sin(x * 4.1 + ev) * 0.35, 0.0, cos(x * 3.3 + ev * 1.7) * 0.35)
		var ust_hedef: Vector3 = kok.global_position + Vector3.UP * 0.0 + yal
		var ut = durum["ust"]
		var ust_var: bool = is_instance_valid(ut)
		if ust_var:
			ut.global_position = ut.global_position.lerp(ust_hedef, 0.08)
			ut.get_child(0).rotation.y = x * hiz
		al.rotation.y = x * hiz
		al.rotation.x = sin(x * 3.0 + ev) * 0.08
		var olc := 0.3 + 0.7 * ac
		if pos["son"] and durum["bit"] < 0.0:
			durum["bit"] = x
			if z:
				z.emitting = false
		var son := 0.0
		if durum["bit"] >= 0.0:
			son = clampf((x - float(durum["bit"])) / 0.4, 0.0, 1.0)
		var s3 := Vector3(olc * (1.0 - 0.9 * son), olc * (1.0 + 0.4 * son), olc * (1.0 - 0.9 * son))
		kok.scale = s3
		if ust_var:
			ut.scale = s3
		for m in ([al, ut.get_child(0)] if ust_var else [al]):
			m.set_instance_shader_parameter("yuru", ac * 1.05)
			m.set_instance_shader_parameter("sonum", son)
		# gerçek temas: kendi hunisinden hedefe küçük kol
		var kl: Array = pos["kol"]
		while not kl.is_empty():
			_kol(v, kok.global_position, kl.pop_back())
		if son >= 1.0:
			if ust_var:
				ut.queue_free()
			kok.queue_free())


static func _kol(v: Dictionary, p: Vector3, hp: Vector3) -> void:
	if O.kamera_uzak(p) > 40.0:
		return
	var dd := hp - p
	dd.y = 0.0
	if dd.length() < 0.05:
		dd = Vector3.FORWARD
	var kp := Node3D.new()
	O.sahne().add_child(kp)
	kp.global_position = p
	kp.global_basis = Basis.looking_at(dd.normalized(), Vector3.UP)
	var m := O.mi(v, "kol", O.akim("V"), {"yuru": 0.0, "akis": 10.0, "bosluk": 0.15})
	kp.add_child(m)
	O.surec(kp, 0.35, func(x: float):
		var u := x / 0.35
		m.set_instance_shader_parameter("yuru", minf(1.05, u * 3.0))
		m.set_instance_shader_parameter("sonum", clampf((u - 0.45) / 0.55, 0.0, 1.0)))
