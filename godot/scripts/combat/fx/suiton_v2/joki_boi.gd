extends RefCounted
## Jōki Bōi v2 (Suiton rehberi kart 026, palet K): iç basınçla genişleyen buhar klonu.
## Oynanış eskisiyle birebir (suiton_g14.joki_boi): meşguliyet 0.6, atanın 2.5 m önünde doğar; yapan chakra verdikçe (sn'de 2) yürür (3.2 m/sn),
## 25 m içindeki ilk rakibe yönelir; 1.6*yoğurma m'ye girince ve chakra >= 6 ise 6 chakra ödeyip patlar (yarıçap 4.5*√yoğurma, hasar 1.8,
## itme 16, fırlatma 5, yanma 2), 0.8 sn sonra büzülür, 0.7 sn'de yeniden yürür. Yapan düşer / 40 m uzaklaşır / chakra < 1 ise birikintiye
## çözülür (savaş suyu 3*yoğurma). Sayaç yok. Tik 1/60 sn (eski 1/30; oranlar dt ile aynı).
## Görsel: plan/blender/suiton/v2/joki_boi.py → data/fx_joki_boi.bin. Kendi eklemli gövdesi (gövde + iki kol + iki bacak, eklemden döner):
## ayaklardan yükselip kurulur (kollar en son), her karede yürür, omuz ve karın altında opak buhar topakları birikip yükselir;
## patlamadan önce gövde gerilip titrer (uzaktan okunur), kabuk parçaları açılır, büyük buhar yükselir, ağır damlalar düşer.

const ID := "joki_boi"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func _ch(c: Node3D) -> float:
	return float(c.get("chakra")) if c.get("chakra") != null else 0.0


static func _ode(c: Node3D, m: float) -> void:
	c.set("chakra", maxf(0.0, _ch(c) - m))


static func _mat() -> ShaderMaterial:
	return O.su("K", 0.62)


## Eklemli su gövdesi: {"rig", "parca": [MeshInstance3D], "kolR", "kolL", "bacR", "bacL"}
static func _govde(v: Dictionary) -> Dictionary:
	var rig := Node3D.new()
	var parca: Array = []
	var g := O.mi(v, "govde", _mat(), {"akis": -0.8, "dalga": 0.04, "kopuk": 1.0})
	rig.add_child(g)
	parca.append(g)
	var d := {"rig": rig, "parca": parca}
	for e in [["kolR", "kol", Vector3(0.95, 2.6, 0.0), 1.0], ["kolL", "kol", Vector3(-0.95, 2.6, 0.0), -1.0],
			["bacR", "bacak", Vector3(0.38, 1.3, 0.0), 1.0], ["bacL", "bacak", Vector3(-0.38, 1.3, 0.0), -1.0]]:
		var ek := Node3D.new()
		ek.position = e[2]
		rig.add_child(ek)
		var m := O.mi(v, e[1], _mat(), {"akis": -1.0, "dalga": 0.035, "kopuk": 1.0})
		m.scale = Vector3(e[3], 1.0, 1.0)
		ek.add_child(m)
		parca.append(m)
		d[e[0]] = ek
	return d


static func _sonum(d: Dictionary, s: float, kol_gec := 0.0) -> void:
	var p: Array = d.parca
	for i in p.size():
		var m = p[i]
		if is_instance_valid(m):
			(m as MeshInstance3D).set_instance_shader_parameter("sonum", clampf(s + (kol_gec if i in [1, 2] else 0.0), 0.0, 1.0))


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.6)
	var at: Vector3 = pj.gp(c.global_position + c.face_dir() * 2.5)
	var yog: float = VFX.yog
	var boy := Node3D.new()
	pj.get_tree().current_scene.add_child(boy)
	boy.global_position = at
	boy.global_basis = Basis.looking_at(c.face_dir(), Vector3.UP)
	var gd := _govde(v)
	boy.add_child(gd.rig)
	(gd.rig as Node3D).scale = Vector3(yog, yog * 0.1, yog)
	_sonum(gd, 0.6, 0.4)
	Sfx.play("water", at, 0.8)
	# geç çalışan işlevler düğümleri yalnız bu sözlükten okur (serbest kalmış yakalama yok)
	var H := {"boy": boy, "gd": gd}
	var st := {"hal": "olus", "t": 0.0, "faz": 0.0, "buhar": 0.0}
	var degis := func(ad: String):
		st.hal = ad
		st.t = 0.0
	var tik := func(self_fn):
		var dt := 1.0 / 60.0
		var b = H.boy
		if not is_instance_valid(b):
			return
		st.t = float(st.t) + dt
		if not pj.live(c) or c.global_position.distance_to(b.global_position) > 40.0 or _ch(c) < 1.0:
			_coz(v, b.global_position, yog)   # suya çözülür
			SavasSuyu.bas(b.global_position, 3.0 * yog)
			b.queue_free()
			return
		_ode(c, 2.0 * dt)
		var yurudu := 0.0
		match st.hal:
			"olus":
				if st.t > 0.9:
					degis.call("yuru")
			"buzul":
				if st.t > 0.7:
					degis.call("yuru")
			"yuru":
				var el: Array = pj.enemies_near(c, b.global_position, 25.0)
				if not el.is_empty():
					var hd: Node3D = el[0]
					var vv: Vector3 = hd.global_position - b.global_position
					vv.y = 0.0
					if vv.length() < 1.6 * yog and _ch(c) >= 6.0:
						_ode(c, 6.0)
						degis.call("patla")
						pj.hit(c, b.global_position + Vector3.UP, 4.5 * sqrt(yog), pj.inf(c, ID, 1.8, {"knock": 16.0, "launch": 5.0, "kind": "heavy", "element": "suiton", "burn": 2.0}))
						pj.shake(0.8)
						Sfx.play("explode", b.global_position, 0.9)
					elif vv.length() > 0.1:
						var p: Vector3 = b.global_position + vv.normalized() * 3.2 * dt
						p.y = pj.gp(p).y
						b.global_position = p
						b.global_basis = Basis.looking_at(vv.normalized(), Vector3.UP)   # Blender +Y = Godot -Z: yüz rakibe
						yurudu = 3.2 * dt
			"patla":
				if st.t > 0.8:
					degis.call("buzul")
		_gorsel(v, b, H.gd, st, yog, yurudu, dt)
		pj.after(dt, func(): self_fn.call(self_fn))
	tik.call(tik)


## Her kare: kuruluş / yürüyüş / gerilme / büzülme pozları + buhar topakları
static func _gorsel(v: Dictionary, b: Node3D, gd: Dictionary, st: Dictionary, yog: float, yurudu: float, dt: float) -> void:
	var rig: Node3D = gd.rig
	if not is_instance_valid(rig):
		return
	var t: float = st.t
	var olc := 1.0
	var boyy := 1.0
	var tit := 0.0
	match st.hal:
		"olus":
			# su ayaklardan yükselir: boy önce, eklemler (kollar) en son belirir
			var u := clampf(t / 0.9, 0.0, 1.0)
			boyy = 0.1 + 0.9 * (1.0 - pow(1.0 - clampf(u / 0.7, 0.0, 1.0), 2.0))
			_sonum(gd, 0.6 * (1.0 - u / 0.6), 0.4 * (1.0 - clampf((u - 0.5) / 0.5, 0.0, 1.0)))
		"patla":
			if t < 0.12:
				# yüzey gerilimi: gövde şişer, titrer (patlama karesi uzaktan okunur)
				olc = 1.0 + 0.25 * (t / 0.12)
				tit = 0.06
			else:
				if not rig.has_meta("patladi"):
					rig.set_meta("patladi", true)
					_patla(v, b.global_position, yog)
				var u := clampf((t - 0.12) / 0.2, 0.0, 1.0)
				olc = lerpf(1.25, 0.55, u * u * (3.0 - 2.0 * u))
		"buzul":
			rig.remove_meta("patladi")
			var u := clampf(t / 0.7, 0.0, 1.0)
			olc = lerpf(0.55, 1.0, 1.0 - pow(1.0 - u, 2.0))
		_:
			_sonum(gd, 0.0)
	# yürüyüş: adım fazı yürünen yola bağlı (ayak kaymaz), dururken nefes
	st.faz = float(st.faz) + yurudu / (1.3 * yog) * PI
	var f: float = st.faz
	var adim := 0.45 if yurudu > 0.0 else 0.0
	var bR: Node3D = gd.bacR
	var bL: Node3D = gd.bacL
	var kR: Node3D = gd.kolR
	var kL: Node3D = gd.kolL
	bR.rotation.x = lerpf(bR.rotation.x, sin(f) * adim, 0.25)
	bL.rotation.x = lerpf(bL.rotation.x, -sin(f) * adim, 0.25)
	kR.rotation.x = lerpf(kR.rotation.x, -sin(f) * adim * 0.7, 0.25)
	kL.rotation.x = lerpf(kL.rotation.x, sin(f) * adim * 0.7, 0.25)
	kR.rotation.z = 0.12 + 0.04 * sin(t * 2.0)
	kL.rotation.z = -0.12 - 0.04 * sin(t * 2.0)
	var nefes := 1.0 + 0.025 * sin(t * 3.1)
	rig.scale = Vector3(olc * nefes, olc * boyy, olc * nefes) * yog
	rig.position = Vector3(randf_range(-tit, tit), absf(sin(f)) * 0.08 * yog * (1.0 if adim > 0.0 else 0.0), randf_range(-tit, tit))
	# buhar: omuz ve karın altında birikir, yükselir (uzakta seyrek)
	st.buhar = float(st.buhar) + dt
	var uzak := O.kamera_uzak(b.global_position)
	var ara := 0.22 if uzak < 25.0 else (0.45 if uzak < 60.0 else 99.0)
	if st.buhar > ara and st.hal != "olus":
		st.buhar = 0.0
		var yer: Vector3 = [Vector3(0.95, 2.95, 0.0), Vector3(-0.95, 2.95, 0.0), Vector3(0.0, 1.55, -0.6)][randi() % 3]
		_puf(v, rig.to_global(yer), 0.45 * yog * olc, 1.1)


## Opak buhar topağı: büyüyerek yükselir, kenarından çözülür
static func _puf(v: Dictionary, p: Vector3, s: float, sure: float) -> void:
	var m := O.mi(v, "buhar", O.su("K", 0.55), {"akis": 0.6, "dalga": 0.06, "kopuk": 1.2})
	O.sahne().add_child(m)
	m.global_position = p
	m.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
	var hiz := Vector3(randf_range(-0.3, 0.3), 1.3, randf_range(-0.3, 0.3))
	O.surec(m, sure, func(x: float):
		var u := x / sure
		m.global_position = p + hiz * x * (1.0 - 0.3 * u)
		m.scale = Vector3.ONE * s * (0.4 + 0.8 * (1.0 - pow(1.0 - u, 2.0)))
		m.rotate_y(0.01)
		m.set_instance_shader_parameter("sonum", clampf((u - 0.35) / 0.65, 0.0, 1.0)))


## Patlama: kabuk parçaları dışa açılır, büyük buhar yükselir, ağır damlalar düşer
static func _patla(v: Dictionary, p: Vector3, yog: float) -> void:
	var uzak := O.kamera_uzak(p)
	var mrk := p + Vector3.UP * 2.0 * yog
	for i in 6:
		var k := O.mi(v, "kabuk", _mat(), {"akis": 1.0, "dalga": 0.02, "kopuk": 1.0})
		O.sahne().add_child(k)
		var a := i * TAU / 6.0 + randf_range(-0.3, 0.3)
		var yon := Vector3(cos(a), randf_range(0.2, 0.9), sin(a)).normalized()
		k.global_position = mrk + yon * 0.8 * yog
		k.look_at(k.global_position + yon, Vector3.UP if absf(yon.y) < 0.95 else Vector3.RIGHT)
		var hz := yon * randf_range(7.0, 11.0) * sqrt(yog)
		var p0 := k.global_position
		var don := Vector3(randf_range(-6, 6), randf_range(-6, 6), randf_range(-6, 6))
		var k0 := k.global_basis
		O.surec(k, 0.7, func(x: float):
			k.global_position = p0 + hz * x + Vector3.DOWN * 6.0 * x * x
			k.global_basis = k0 * Basis.from_euler(don * x)
			k.scale = Vector3.ONE * yog * 0.8
			k.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.45, 0.0, 1.0)))
	for i in (4 if uzak < 40.0 else 2):
		_puf(v, mrk + Vector3(randf_range(-1, 1), randf_range(0, 1), randf_range(-1, 1)) * yog, randf_range(1.4, 2.0) * yog, 1.6)
	if uzak < 60.0:
		var d := O.damla(30 if uzak < 25.0 else 14, 1.0 * yog, Vector3.UP, 70.0, 4.0, 8.0, ["D9ECEE", "425F73"], true)
		(d.process_material as ParticleProcessMaterial).scale_min = 1.8
		(d.process_material as ParticleProcessMaterial).scale_max = 3.0
		O.sahne().add_child(d)
		d.global_position = mrk
		d.get_tree().create_timer(1.8).timeout.connect(d.queue_free)
	Sfx.play("wind", p, 1.6, 0.6)   # buhar fışkırması (ıslık gibi)


## Çözülme: gövde birikintiye yığılır, birikinti yayılıp söner
static func _coz(v: Dictionary, p: Vector3, yog: float) -> void:
	var g := O.mi(v, "gol", _mat(), {"akis": 0.3, "dalga": 0.03, "kopuk": 0.8})
	O.sahne().add_child(g)
	g.global_position = p + Vector3.UP * 0.02
	g.rotation.y = randf() * TAU
	O.surec(g, 2.4, func(x: float):
		var e := 1.0 - pow(1.0 - clampf(x / 0.4, 0.0, 1.0), 3.0)
		g.scale = Vector3(0.3 + 0.9 * e, 1.0, 0.3 + 0.9 * e) * yog
		g.set_instance_shader_parameter("sonum", clampf((x - 1.4) / 1.0, 0.0, 1.0)))
	_puf(v, p + Vector3.UP * 1.5 * yog, 1.2 * yog, 1.2)
	Sfx.play("water", p, 0.8)
