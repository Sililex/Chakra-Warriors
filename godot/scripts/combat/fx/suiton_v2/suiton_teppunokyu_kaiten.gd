extends RefCounted
## Suiton: Teppunokyū: Kaiten v2 (Suiton rehberi kart 013): üzerinde silahlı kullanıcı taşıyan eğik girdap.
## Oynanış eskisiyle birebir (suiton_g16.teppunokyu_kaiten): meşguliyet 1.4, menzil 18, "slash_c" 1.4, 1.1 sn × 0.04 sn adım,
## hız 15 (+2 yukarı ilk 8 adım), 3 adımda bir 2.3 m: 0.36 hasar, kanama 2 (hedef başına en çok 5), sonda 3 m: 1.3 hasar, savurma 16 / 4,
## savaş suyu 2.5. Beden girdapla döner (eskiden 0.04 sn'de 0.75 rad sıçrama; şimdi aynı hız her kare).
## Görsel: plan/blender/suiton/v2/suiton_teppunokyu_kaiten.py → data/fx_suiton_teppunokyu_kaiten.bin. Ayak altında eğik girdap (en hızlı),
## beden (orta), silahın dairesel izi suyun üstünde ayrı kat (yavaş, geride kalan yay); kesik ancak gerçek vuruşta; inişte yassı taç.

const ID := "suiton_teppunokyu_kaiten"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const BEDEN_HIZ := 0.75 / 0.04   # rad/sn (eski adım hızı)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.4)
	var tt = pj.tg(c, t, 18.0)
	var d = pj._face(c, tt)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	pj.anim(c, "slash_c", 1.4)
	Sfx.play("water", c.global_position, 0.9)
	_topla(v, pj.gp(c.global_position))
	var gv := _girdap(v, c)
	var hitk = {}
	var ride = func(i, _k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		var fd: Vector3 = d
		if x != null and pj.live(x):
			fd = x.global_position - cc.global_position
			fd.y = 0
			fd = fd.normalized() if fd.length() > 0.3 else d
		if cc is CharacterBody3D:
			cc.velocity = fd * 15.0 + Vector3.UP * (2.0 if i < 8 else 0.0)
		gv["yon"] = fd
		var g: Vector3 = cc.global_position
		if i % 6 == 0:   # geçtiği yerde ıslak iz
			_islak(v, pj.gp(g), 2.0, 6.0)
		if i % 3 == 2:
			for e in pj.enemies_near(cc, g, 2.3):
				var key = e.get_instance_id()
				hitk[key] = int(hitk.get(key, 0)) + 1
				if int(hitk[key]) > 5:
					continue
				e.take_hit(pj.inf(cc, ID, 0.36, {"knock": 1.0, "kind": "light", "element": "suiton", "bleed": 2.0, "hitstop": 0.02}))
				Sfx.play("slash", g, 1.2)
				_kesik(v, cc, e)
	var fin = func():
		gv["bitti"] = true
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		if cc.get("model"):
			cc.model.rotation.y = 0.0
		if cc is CharacterBody3D:
			cc.velocity = Vector3.ZERO
		var g: Vector3 = pj.gp(cc.global_position)
		_tac(v, g)
		SavasSuyu.bas(g, 2.5)
		pj.hit(cc, g + Vector3.UP, 3.0, pj.inf(cc, ID, 1.3, {"knock": 16.0, "launch": 4.0, "kind": "heavy", "element": "suiton", "hitstop": 0.08}))
		Sfx.play("water", g, 0.6)
	pj.every(1.1, 0.04, ride, fin)


## Girdap (kullanıcıya bağlı, gidiş yönüne 20° eğik) + silah yayı; beden girdapla birlikte döner. Üç ayrı hız: girdap > beden > yay
static func _girdap(v: Dictionary, c: Node3D) -> Dictionary:
	var W := O.su("W")
	var kok := Node3D.new()
	c.add_child(kok)
	kok.position = Vector3(0, 0.12, 0)
	var egik := Node3D.new()
	kok.add_child(egik)
	var gm := O.mi(v, "girdap", W, {"akis": 4.0, "dalga": 0.05, "salinim": 0.03, "sonum": 1.0})
	egik.add_child(gm)
	var yay := Node3D.new()   # silahın dairesel izi: suyun üstünde ayrı kat (bel hizası)
	kok.add_child(yay)
	yay.position = Vector3(0, 1.0, 0)
	var ym := O.mi(v, "kilic", O.su("J", 0.45), {"akis": 6.0, "dalga": 0.0, "sonum": 1.0, "kopuk": 1.4})
	yay.add_child(ym)
	var gv := {"yon": -c.global_basis.z, "bitti": false}
	var ses := AudioStreamPlayer3D.new()   # dönüşe bağlı uğultu
	ses.stream = Sfx._pick("wind")
	ses.unit_size = 4.0
	ses.pitch_scale = 0.7
	ses.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.45))
	ses.autoplay = true
	kok.add_child(ses)
	var cw: WeakRef = weakref(c)
	var son := [0.0]
	var kok_kutu := [kok]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(kok, 1.6, func(x: float):
		var kok_can = VFX.canli(kok_kutu)
		var dt := 1.0 / 60.0
		var cc = cw.get_ref()
		if bool(gv["bitti"]):
			son[0] += dt
		elif cc != null and cc.get("model"):
			cc.model.rotation.y += BEDEN_HIZ * dt   # beden girdapla döner (orta hız)
		var cik := clampf(x / 0.15, 0.0, 1.0)
		gm.set_instance_shader_parameter("sonum", maxf(1.0 - cik, clampf(son[0] / 0.2, 0.0, 1.0)))
		gm.rotation.y += 30.0 * dt   # girdap en hızlı
		egik.scale = Vector3(1.0, 0.4 + 0.6 * cik, 1.0) * (1.0 - 0.4 * clampf(son[0] / 0.2, 0.0, 1.0))
		# gidiş yönüne eğim (yerel uzayda): ön alçak, arka yüksek
		var y: Vector3 = gv["yon"]
		if is_instance_valid(kok_can) and kok_can.is_inside_tree():
			var yl: Vector3 = kok_can.global_basis.inverse() * y
			yl.y = 0
			if yl.length() > 0.1:
				var ek := yl.normalized().cross(Vector3.UP)
				egik.basis = Basis(ek, -deg_to_rad(20.0)) * Basis.from_scale(egik.scale)
		# silah yayı: dönüşün gerisinde kalan, yavaş açılıp kapanan hilal
		ym.rotation.y += 11.0 * dt
		ym.set_instance_shader_parameter("sonum", maxf(1.0 - clampf((x - 0.08) / 0.12, 0.0, 1.0), clampf(son[0] / 0.15, 0.0, 1.0)))
		yay.scale = Vector3.ONE * (0.85 + 0.15 * sin(x * 9.0)))
	return gv


## Gerçek vuruş: kesik köpük yayını böler (hedefte iki ayrık dudak), çelik sesi zaten oyun satırında
static func _kesik(v: Dictionary, c: Node3D, e: Node3D) -> void:
	var at := e.global_position + Vector3.UP * 1.1
	var m := O.mi(v, "kesik", O.su("J", 0.45), {"akis": 4.0, "dalga": 0.02})
	O.sahne().add_child(m)
	m.global_position = at
	var ileri := at - (c.global_position + Vector3.UP * 1.0)
	ileri.y = 0
	ileri = ileri.normalized() if ileri.length() > 0.1 else -c.global_basis.z
	var teg := ileri.cross(Vector3.UP).normalized()
	m.look_at(at + teg, Vector3.UP)
	m.rotate_object_local(Vector3.FORWARD, randf_range(-0.6, 0.6))
	O.surec(m, 0.3, func(x: float):
		m.scale = Vector3(0.6 + 1.0 * x / 0.3, 1.0, 0.7 + 0.6 * x / 0.3)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.22, 0.0, 1.0)))


## Başlangıç: ayak çevresinden altı dil yükselip içe kapanır
static func _topla(v: Dictionary, g: Vector3) -> void:
	var m := O.mi(v, "topla", O.su("W"), {"akis": 3.0, "dalga": 0.04, "sonum": 0.0})
	O.sahne().add_child(m)
	m.global_position = g
	O.surec(m, 0.3, func(x: float):
		var u := clampf(x / 0.15, 0.0, 1.0)
		m.scale = Vector3(1.2 - 0.5 * u, 0.3 + 0.9 * u, 1.2 - 0.5 * u)
		m.rotation.y += 6.0 / 60.0
		m.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.15, 0.0, 1.0)))


## İniş: ayak altında yassı taç açılır, sonra çözülür
static func _tac(v: Dictionary, g: Vector3) -> void:
	var m := O.mi(v, "tac", O.su("W"), {"akis": 2.0, "dalga": 0.04, "salinim": 0.03})
	O.sahne().add_child(m)
	m.global_position = g + Vector3.UP * 0.03
	O.surec(m, 0.6, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.2, 0.0, 1.0), 2.0)
		m.scale = Vector3(0.6 + 1.6 * u, 0.5 + 0.8 * u * (1.0 - clampf((x - 0.2) / 0.4, 0.0, 1.0)), 0.6 + 1.6 * u)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.4, 0.0, 1.0)))
	if O.kamera_uzak(g) < 40.0:
		var dm := O.damla(12, 0.8, Vector3.UP, 60.0, 2.5, 5.0)
		O.sahne().add_child(dm)
		dm.global_position = g + Vector3.UP * 0.2
		dm.get_tree().create_timer(1.0).timeout.connect(dm.queue_free)
	var wl := WaterWaves.surface_at(g, 1.2)
	if not is_nan(wl):
		WaterWaves.react(Vector3(g.x, wl, g.z), 2.0, "water")


## Islak iz (tekniğin kendi dokusu)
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
	tw.tween_property(dc, "modulate:a", 0.0, 1.5)
	tw.tween_callback(dc.queue_free)
	O.YI.ekle(at, boy * 0.5, O.YI.SU, sure)
