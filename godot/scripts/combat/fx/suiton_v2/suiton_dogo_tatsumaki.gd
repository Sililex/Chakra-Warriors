extends RefCounted
## Suiton: Dogō Tatsumaki v2 (Suiton rehberi kart 011): kullanıcıyı merkezinde taşıyan 13 m su hortumu.
## Oynanış eskisiyle birebir (suiton_g16.dogo_tatsumaki): meşguliyet 3.4, hedef 30 m, R 3.6 / H 13, 3.3 sn × 0.05 sn adım,
## hortum hedefe 6.5 m/sn yürür, kullanıcı 2.2 m yukarıda; 4 adımda bir: dışarıdakini çeker (9 m/sn), içeridekini 0.16 ile savurur
## (ıslak 6 sn); atılanı yutar; sonda 0.9 hasarlı savurma, savaş suyu 6, sarsıntı 0.6.
## Görsel: plan/blender/suiton/v2/suiton_dogo_tatsumaki.py → data/fx_suiton_dogo_tatsumaki.bin. Taban kanalları içe akar, dar boğaz
## hızlı, geniş sargılar yavaş döner (aralardan içerisi görünür); görünen hortum 0.05 sn adımlar arasında her kare yumuşak izler.
## Yakında su yoksa (rehber: yarı güç) köpük azalır, boyut aynı.

const ID := "suiton_dogo_tatsumaki"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 3.4)
	var tt = pj.tg(c, t, 30.0)
	pj._face(c, tt)
	pj._yama_seal(c)
	Sfx.play("water", c.global_position, 0.5)
	Sfx.play("wind", c.global_position, 0.55, 0.7)   # dönen bas
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var R := 3.6
	var H := 13.0
	var s = {"g": pj.gp(c.global_position), "dil_t": 0.0}
	var root := Node3D.new()
	O.sahne().add_child(root)
	root.global_position = s["g"]
	s["root"] = root   # gecikmeli çağrılar düğümü doğrudan yakalamaz (silinmiş yakalama hatası)
	s["gor"] = _hortum(v, root, s, R)
	var move = func(i, k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		var dirv: Vector3 = cc.face_dir()
		if x != null and pj.live(x):
			dirv = x.global_position - s["g"]
		dirv.y = 0
		if dirv.length() > 0.5 and k > 0.15:   # kullanıcı içeriden yönetir: hortum hedefe doğru yürür
			s["g"] = pj.gp(s["g"] + dirv.normalized() * 6.5 * 0.05)
		var g: Vector3 = s["g"]
		var grow = minf(1.0, k * 6.0) * (1.0 if k < 0.88 else (1.0 - k) / 0.12)
		cc.global_position = g + Vector3.UP * 2.2 * grow   # kullanıcı hortumun içinde, gövdesinin ortasında
		if "velocity" in cc:
			cc.velocity = Vector3.ZERO
		var rt = s["root"]
		if is_instance_valid(rt):
			rt.global_position = g
		if i % 10 == 0:
			_islak(v, g, R * 2.4, 6.0)
		if i % 4 == 0:
			for e in pj.enemies_near(cc, g, R * 2.2):   # dışarıdakini içine çeker, içeridekini döndürüp savurur
				var ev: Vector3 = e.global_position - g
				ev.y = 0
				var dh = ev.length()
				if dh > R + 0.6:
					if e is CharacterBody3D:
						e.velocity += -ev.normalized() * 9.0
					continue
				var tang = Vector3(-ev.z, 0, ev.x).normalized() if dh > 0.1 else cc.face_dir()
				var yon: Vector3 = (tang + ev.normalized() * 0.4).normalized()
				e.take_hit(pj.inf(cc, ID, 0.16, {"knock": 6.0, "launch": 4.5, "kind": "heavy", "element": "suiton", "hitstop": 0.02, "dir": yon}))
				pj.st(e, "wet", 6.0)
				if Game.now() - float(s["dil_t"]) > 0.5:   # savrulanla dış halkadan bir dil kopar (sık vuruşta tek)
					s["dil_t"] = Game.now()
					var gr = s["gor"]
					if is_instance_valid(gr):
						_dil(v, gr, e.global_position, yon)
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(p) and p.get("shooter") != cc:
				var pv: Vector3 = p.global_position - g
				if Vector2(pv.x, pv.z).length() < R + 0.4 and pv.y < H:
					_yut(v, p.global_position)
					p.queue_free()
	var end = func():
		var cc = cw.get_ref()
		var g: Vector3 = s["g"]
		var rt = s["root"]
		if is_instance_valid(rt):
			rt.queue_free()
		var gr = s["gor"]
		_dagil(v, gr if is_instance_valid(gr) else null, g, R)
		_islak(v, g, R * 3.6, 20.0)
		SavasSuyu.bas(g, 6.0)
		pj.shake(0.6)
		Sfx.play("water", g, 0.4)
		if cc == null or not pj.live(cc):
			return
		cc.global_position = g
		for e in pj.enemies_near(cc, g, R + 2.5):
			var ev: Vector3 = e.global_position - g
			ev.y = 0
			e.take_hit(pj.inf(cc, ID, 0.9, {"knock": 20.0, "launch": 6.0, "kind": "heavy", "element": "suiton", "hitstop": 0.08, "dir": ev.normalized() if ev.length() > 0.1 else cc.face_dir()}))
	pj.every(3.3, 0.05, move, end)


## Görünen hortum (ayrı kök): oyun kökünü her kare yumuşak izler; parçalar ayrı hızlarda döner; 0.45 sn'de alttan yükselir
static func _hortum(v: Dictionary, root: Node3D, s: Dictionary, R: float) -> Node3D:
	var gor := Node3D.new()
	O.sahne().add_child(gor)
	gor.global_position = s["g"]
	var g0: Vector3 = s["g"]
	var su := not is_nan(WaterWaves.surface_at(g0, 8.0))
	var kp := 1.0 if su else 0.45   # yarı güç: köpük seyrek
	var W := O.su("W")
	var uzak := O.kamera_uzak(g0)
	var parca := {}
	for ad in ["kanal", "bogaz", "sargi", "tepe", "ic"]:
		if ad == "kanal" and uzak > 70.0:
			continue
		var prm := {"akis": 2.5, "dalga": 0.08, "salinim": 0.0, "kopuk": kp, "sonum": 1.0}
		if ad == "tepe":
			prm["salinim"] = 0.25
		var m := O.mi(v, ad, W, prm)
		var d := Node3D.new()
		d.add_child(m)
		gor.add_child(d)
		parca[ad] = [d, m]
	var hiz := {"kanal": 0.9, "bogaz": 5.2, "sargi": 2.6, "tepe": 2.0, "ic": 7.0}
	var ses := AudioStreamPlayer3D.new()
	ses.stream = Sfx._pick("water")
	ses.unit_size = 9.0
	ses.pitch_scale = 0.45
	ses.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.8))
	ses.autoplay = true
	gor.add_child(ses)
	var rw: WeakRef = weakref(root)
	var dur := 3.3
	gor.set_meta("parca", parca)
	gor.set_meta("kp", kp)
	O.surec(gor, dur + 1.5, func(x: float):
		var r = rw.get_ref()
		if r != null:
			gor.global_position = gor.global_position.lerp((r as Node3D).global_position, 0.3)
		var dt := 1.0 / 60.0
		var cik := clampf(x / 0.45, 0.0, 1.0)
		for ad in parca:
			var d: Node3D = parca[ad][0]
			var m: MeshInstance3D = parca[ad][1]
			d.rotation.y += hiz[ad] * dt * (1.0 if ad != "kanal" else -1.0)
			if ad in ["bogaz", "sargi", "tepe", "ic"]:
				m.set_instance_shader_parameter("sonum", 1.0 - cik)
				d.scale = Vector3(1.0, 0.35 + 0.65 * cik, 1.0)
			else:
				m.set_instance_shader_parameter("sonum", 1.0 - clampf(x / 0.3, 0.0, 1.0))
				d.scale = Vector3.ONE * lerpf(1.25, 1.0, cik)
		if x > 0.45 and not gor.has_meta("islik"):
			gor.set_meta("islik", true)
			Sfx.play("wind", gor.global_position + Vector3.UP * 8.0, 1.6, 0.35))   # yukarı çıkan ıslık
	# tween süreci gor'u siler; çözülme _dagil'de ayrı düğümlerle sürer
	return gor


## Savrulan hedefle dış halkadan kopan dil: kökü sargıda, hedefe doğru kıvrılır, uçtan çözülür
static func _dil(v: Dictionary, gor: Node3D, hedef: Vector3, yon: Vector3) -> void:
	if not is_instance_valid(gor):
		return
	var c := gor.global_position
	var ev := hedef - c
	ev.y = 0
	if ev.length() < 0.1:
		return
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = c + ev.normalized() * 3.2 + Vector3.UP * clampf(hedef.y - c.y + 1.2, 0.6, 5.0)
	kok.look_at(kok.global_position + (ev.normalized() + yon * 0.6).normalized(), Vector3.UP)
	var m := O.mi(v, "dil", O.su("W"), {"akis": 3.5, "dalga": 0.05, "salinim": 0.15, "sonum": 0.0, "kopuk": float(gor.get_meta("kp", 1.0))})
	kok.add_child(m)
	O.surec(kok, 0.6, func(x: float):
		var u := clampf(x / 0.15, 0.0, 1.0)
		kok.scale = Vector3(1.0, 1.0, 0.2 + 0.8 * u)
		kok.global_position += Vector3.DOWN * x * 4.0 / 60.0
		m.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.4, 0.0, 1.0)))
	var dm := O.damla(8, 0.5, (ev.normalized() + Vector3.UP * 0.4).normalized(), 30.0, 3.0, 7.0, ["C3F4FA", "289BBF"])
	O.sahne().add_child(dm)
	dm.global_position = hedef + Vector3.UP
	dm.get_tree().create_timer(1.0).timeout.connect(dm.queue_free)


## Atılanı yutan çanak: sargıya çarpan mermi küçük bir çanakta kaybolur
static func _yut(v: Dictionary, at: Vector3) -> void:
	var m := O.mi(v, "yut", O.su("W"), {"akis": 2.0, "dalga": 0.03})
	O.sahne().add_child(m)
	m.global_position = at
	m.rotation.y = randf() * TAU
	O.surec(m, 0.35, func(x: float):
		m.scale = Vector3.ONE * (0.6 + 1.2 * x / 0.35)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.25, 0.0, 1.0)))
	Sfx.play("water", at, 1.4, 0.5)


## Çözülme: tepe önce yağmura döner (üstten çözülür, yağmur çizgileri düşer), boğaz yere iner, halka dalga dışa yayılır
static func _dagil(v: Dictionary, gor, g: Vector3, R: float) -> void:
	var W := O.su("W")
	var kp := 1.0
	if gor != null and is_instance_valid(gor):
		kp = float(gor.get_meta("kp", 1.0))
		var parca: Dictionary = gor.get_meta("parca", {})
		# görünen parçaları gor'dan ayırıp bağımsız çöz
		var kal := Node3D.new()
		O.sahne().add_child(kal)
		kal.global_transform = gor.global_transform
		for ad in parca:
			var d: Node3D = parca[ad][0]
			var tr := d.transform
			d.get_parent().remove_child(d)
			kal.add_child(d)
			d.transform = tr
		O.surec(kal, 0.8, func(x: float):
			for ad in parca:
				var d: Node3D = parca[ad][0]
				var m: MeshInstance3D = parca[ad][1]
				d.rotation.y += 1.5 / 60.0
				var ust: bool = ad in ["tepe", "sargi"]
				var u := clampf(x / (0.35 if ust else 0.7), 0.0, 1.0)
				m.set_instance_shader_parameter("sonum", u)
				if not ust:
					d.scale = Vector3(1.0 + 0.3 * u, 1.0 - 0.8 * u, 1.0 + 0.3 * u))
		gor.queue_free()
	var uzak := O.kamera_uzak(g)
	var n := 26 if uzak < 40.0 else 10
	for i in n:   # yağmur: tepeden düşen çizgiler
		var y := O.mi(v, "yagmur", W, {"dalga": 0.0, "kopuk": 0.0})
		O.sahne().add_child(y)
		var a := randf() * TAU
		var rr := randf_range(0.5, 1.3) * R
		var p0 := g + Vector3(cos(a) * rr, randf_range(7.0, 13.0), sin(a) * rr)
		y.global_position = p0
		var gec := randf_range(0.0, 0.3)
		var vy := [randf_range(-2.0, 0.0)]
		var yer := g.y
		O.surec(y, 1.6, func(x: float):
			if x < gec:
				y.visible = false
				return
			y.visible = true
			vy[0] -= 22.0 / 60.0
			y.global_position += Vector3(0, vy[0] / 60.0, 0)
			y.scale = Vector3(1.0, 1.0 + clampf(-vy[0] * 0.08, 0.0, 2.0), 1.0)
			if y.global_position.y < yer:
				y.visible = false)
	var hd := O.mi(v, "dagil", W, {"akis": 2.0, "dalga": 0.06, "salinim": 0.05, "kopuk": kp})
	O.sahne().add_child(hd)
	hd.global_position = g + Vector3.UP * 0.05
	O.surec(hd, 0.9, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.6, 0.0, 1.0), 2.0)
		hd.scale = Vector3(R * (0.5 + 1.3 * u), 1.0 + 0.8 * (1.0 - u), R * (0.5 + 1.3 * u))
		hd.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.45, 0.0, 1.0)))
	WaterWaves.react(g, R * 1.5, "water")
	O.YI.ekle(g, R * 2.0, O.YI.SU, 8.0)


## Islak zemin lekesi (tekniğin kendi dokusu): koyulaşır, yavaşça kurur
static func _islak(v: Dictionary, at: Vector3, boy: float, sure: float) -> void:
	var tx = (v.get("t", {}) as Dictionary).get("islak")
	if tx == null:
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tx
	dc.size = Vector3(boy, 2.0, boy)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.4
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(sure)
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)
	O.YI.ekle(at, boy * 0.45, O.YI.SU, sure)
