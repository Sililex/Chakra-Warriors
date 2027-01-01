extends RefCounted
## Bashōsen: Mizu no Maki v2 (Suiton rehberi kart 066): yelpaze elde açılır, kanatları dıştan içe dört su şeridi toplar; savuruşta
## paralel akıntılar önde tek dalgaya birleşir; 24 m genişliğinde kıvrılan dalga duvarı 2.6 sn'de 38 m koşar (dudakta kesik köpük,
## sırtında sıçrama taçları, ardında ıslak şerit); sürüklenenlerin çevresinde V izi açılıp arkadan kapanır; sonunda dalga yere kırılıp yayılır.
## Oynanış eskisiyle birebir (suiton_g20.bashosen + _yelpaze): yelpaze elde 0.05→1.25 (0.25 sn), 1.4 sn durur, kapanır; eldeki silah
## 1.9 sn gizlenir; oyuncunun chakrasının %15'i emilir + uyarı; meşguliyet 1.1, "slash_a"; 0.35 sn'de dalga 3 m önde, 1/30 sn adımla
## 2.6 sn'de 38 m ilerler; 12 m içinde ve dalga derinliği ±3.5 olan düşman 0.9 m sürüklenir, her 5 adımda bir hasar 0.4 (itme 3, ağır)
## + ıslak 8 sn; sarsıntı 0.6; sonda SavasSuyu.bas(8). Yapay zekâ da aynı (chakra emme eskisi gibi yalnız oyuncuda).
## Görsel: plan/blender/suiton/v2/bashosen_mizu_no_maki.py → data/fx_bashosen_mizu_no_maki.bin

const ID := "bashosen_mizu_no_maki"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const SO := preload("res://scripts/combat/fx/suiton_v2/s6170_ortak.gd")


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


## Eldeki yelpaze (eski _yelpaze oynanışı birebir); 0.0-0.35 kanatlar dıştan içe su şeritleri toplar
static func _yelpaze(pj, c: Node3D, v: Dictionary) -> void:
	var root = Node3D.new()
	var mi = MeshInstance3D.new()
	mi.mesh = CharacterModel.weapon_mesh("bashosen")
	mi.rotation_degrees = Vector3(-90, 0, 0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(mi)
	var md = c.get("model")
	var hidden = []
	if md and "weapons" in md:
		for w in md.weapons:
			if String(w.get("id", "")) == "bashosen" and is_instance_valid(w["node"]) and w["node"].visible:
				w["node"].visible = false
				hidden.append(w["node"])
	pj.after(1.9, func():
		for n in hidden:
			if is_instance_valid(n):
				n.visible = true)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		ba.add_child(root)
		root.rotation_degrees = Vector3(-90, 0, 0)
	else:
		pj.scene_add(root, pj.hand_pos(c, true))
	root.scale = Vector3.ONE * 0.05
	var h := {"ba": ba, "root": root}
	var tw = root.create_tween()
	tw.tween_property(root, "scale", Vector3.ONE * 1.25, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(1.4)
	tw.tween_property(root, "scale", Vector3.ONE * 0.05, 0.25)
	tw.tween_callback(func():
		var b = SO.al(h, "ba")
		var r = SO.al(h, "root")
		if b:
			b.queue_free()
		elif r:
			r.queue_free())
	if c is Player:
		c.chakra = maxf(0.0, c.chakra - c.max_chakra * 0.15)
		Combat.popup_text(c.global_position + Vector3.UP * 2.4, "Bashōsen chakranı emiyor!", Color(0.95, 0.85, 0.5))
	pj.busy(c, 1.1)
	pj.anim(c, "slash_a", 1.0)
	if v.is_empty():
		return
	# kanatların çevresinde dıştan içe dolanan şeritler (yelpazeyle birlikte gider)
	var sr := O.mi(v, "serit", O.su("W"), {"dalga": 0.01, "akis": 4.0, "salinim": 0.03})
	O.sahne().add_child(sr)
	O.surec(sr, 0.4, func(x: float):
		var r = SO.al(h, "root")
		if r == null or not r.is_inside_tree():
			sr.visible = false
			return
		sr.global_position = r.global_position + Vector3.UP * 0.35
		sr.rotation = Vector3(0, r.global_rotation.y, x * 9.0)
		var u := clampf(x / 0.35, 0.0, 1.0)
		sr.scale = Vector3.ONE * (1.1 - 0.75 * u)
		sr.set_instance_shader_parameter("sonum", clampf((x - 0.28) / 0.12, 0.0, 1.0)))
	Sfx.play("water", c.global_position + Vector3.UP, 1.5, 0.4)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var d = _duz(pj.fwd(c, t))
	var side = d.cross(Vector3.UP).normalized()
	_yelpaze(pj, c, v)
	var h := {"c": c}
	pj.after(0.35, func():
		var cc = SO.al(h, "c")
		if cc == null:
			return
		var start = pj.gp(cc.global_position + d * 3.0)
		var wave := Node3D.new()
		O.sahne().add_child(wave)
		wave.global_position = start
		wave.look_at(start + d, Vector3.UP)
		wave.scale = Vector3(1.0, 0.1, 1.0)
		if not v.is_empty():
			var dm := O.mi(v, "dalga", O.su("W", 0.6), {"dalga": 0.12, "akis": 2.2, "salinim": 0.25})
			dm.name = "m"
			dm.position = Vector3(0, -0.3, 0)
			wave.add_child(dm)
			_akinti(v, cc.global_position, d)
		h["w"] = wave
		Sfx.play("water", start, 0.6)
		Sfx.play("wind", start, 0.5, 0.6)   # kalın hava vuruşu
		pj.shake(0.6)
		var izler := {}   # sürüklenenlerin V izleri: örnek kimliği -> {"e": weakref, "n": düğüm}
		pj.every(2.6, 1.0 / 30.0, func(i, k):
			var wv = SO.al(h, "w")
			if wv == null:
				return
			var p = pj.gp(start + d * (k * 38.0))
			wv.global_position = p + Vector3.UP * (sin(k * PI) * 0.3)
			wv.scale = Vector3(1.0, minf(1.0, 0.1 + k * 6.0) * (0.85 + sin(k * PI) * 0.3), 1.0)
			if i % 9 == 0 and not v.is_empty():
				_tac(v, p + d * 1.2 + side * randf_range(-9, 9) + Vector3.UP * 2.6, d)
			if i % 12 == 0 and not v.is_empty():
				SO.islak(v, "islak", p - d * 2.0 + side * randf_range(-6.0, 6.0), 4.5, 6.0)
				O.YI.ekle(p, 11.0, O.YI.SU, 6.0, d)
			var cc2 = SO.al(h, "c")
			if cc2 == null:
				return
			for e in pj.enemies_near(cc2, p, 12.0):
				var rel = e.global_position - p
				if absf(rel.dot(d)) < 3.5 and pj.live(e):
					e.global_position = pj.gp(e.global_position + d * 0.9)
					if not v.is_empty():
						_viz(v, izler, e, d)
					if i % 5 == 0:
						pj.hit(cc2, e.global_position + Vector3.UP, e.radius + 0.6, pj.inf(cc2, ID, 0.4, {"element": "suiton", "knock": 3.0, "kind": "heavy"}))
						pj.st(e, "wet", 8.0)
			_viz_guncel(izler, d), func():
			var wv = SO.al(h, "w")
			for key in izler.keys():
				var n = SO.al(izler[key], "n")
				if n:
					_viz_kapa(n)
			izler.clear()
			if wv:
				var g = wv.global_position
				wv.queue_free()
				if not v.is_empty():
					_kir(v, pj.gp(g), d)
					SO.islak(v, "islak", pj.gp(g), 9.0, 20.0)
					O.YI.ekle(pj.gp(g), 11.0, O.YI.SU, 20.0, d)
				SavasSuyu.bas(pj.gp(g), 8.0)
				Sfx.play("water", g, 0.5)))


## Savuruş anı: yapanın önünden beş paralel akıntı uzanır, önde birleşip dalgaya karışır (0.45 sn)
static func _akinti(v: Dictionary, from: Vector3, d: Vector3) -> void:
	var ak := O.mi(v, "akinti", O.su("W"), {"dalga": 0.05, "akis": 5.0, "salinim": 0.1})
	O.sahne().add_child(ak)
	var g := Game.terrain_height(from.x, from.z)
	ak.global_position = Vector3(from.x, g, from.z) - d * 3.0
	ak.look_at(ak.global_position + d, Vector3.UP)
	O.surec(ak, 0.45, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.2, 0.0, 1.0), 2.0)
		ak.scale = Vector3(1.0, 1.0, maxf(0.05, u) * 1.0)
		ak.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.25, 0.0, 1.0)))


## Dalga sırtından kalkan sıçrama tacı (dalgayla ileri savrulur)
static func _tac(v: Dictionary, p: Vector3, d: Vector3) -> void:
	if O.kamera_uzak(p) > 70.0:
		return
	var tc := O.mi(v, "tac", O.su("W"), {"dalga": 0.04, "salinim": 0.15, "akis": 3.0})
	O.sahne().add_child(tc)
	tc.global_position = p
	tc.look_at(p + d, Vector3.UP)
	var s := randf_range(0.8, 1.2)
	O.surec(tc, 0.7, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.2, 0.0, 1.0), 2.0)
		tc.scale = Vector3(s, s * (0.2 + 0.8 * u), s)
		tc.global_position = p + d * x * 14.0 - Vector3.UP * maxf(0.0, x - 0.3) * 3.0
		tc.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.4, 0.0, 1.0)))


## V izi: sürüklenenin önünde birleşip geriye açılan iki köpüklü sırt; düşmana değil dünyaya konur, her adımda konumu güncellenir
static func _viz(v: Dictionary, izler: Dictionary, e: Node3D, d: Vector3) -> void:
	var key := e.get_instance_id()
	if izler.has(key) and SO.al(izler[key], "n") != null:
		izler[key]["son"] = Time.get_ticks_msec()
		return
	var n := O.mi(v, "viz", O.su("W"), {"dalga": 0.03, "akis": 4.0, "kopuk": 1.0})
	O.sahne().add_child(n)
	n.scale = Vector3(0.2, 1.0, 0.2)
	izler[key] = {"e": e, "n": n, "son": Time.get_ticks_msec(), "ac": 0.0}


static func _viz_guncel(izler: Dictionary, d: Vector3) -> void:
	for key in izler.keys():
		var it: Dictionary = izler[key]
		var n = SO.al(it, "n")
		var e = SO.al(it, "e")
		if n == null:
			izler.erase(key)
			continue
		if e == null or Time.get_ticks_msec() - int(it["son"]) > 150:   # sürüklenme bitti: iz arkadan kapanır
			_viz_kapa(n)
			izler.erase(key)
			continue
		it["ac"] = minf(1.0, float(it["ac"]) + 0.2)
		var g: Vector3 = e.global_position
		n.global_position = Vector3(g.x, Game.terrain_height(g.x, g.z) + 0.05, g.z)
		n.look_at(n.global_position + d, Vector3.UP)
		n.scale = Vector3(0.2 + 0.8 * float(it["ac"]), 1.0, 0.3 + 0.7 * float(it["ac"]))


static func _viz_kapa(n: Node3D) -> void:
	O.surec(n, 0.4, func(x: float):
		var u := clampf(x / 0.4, 0.0, 1.0)
		n.scale = Vector3(1.0 - 0.8 * u, 1.0, 1.0)
		n.set_instance_shader_parameter("sonum", u))


## Sonda dalga yere kırılır: geniş alçak örtü ileri yayılıp çözülür, damlalar
static func _kir(v: Dictionary, g: Vector3, d: Vector3) -> void:
	var kr := O.mi(v, "kir", O.su("W"), {"dalga": 0.08, "akis": 3.0, "salinim": 0.05})
	O.sahne().add_child(kr)
	kr.global_position = g
	kr.look_at(g + d, Vector3.UP)
	O.surec(kr, 1.6, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.5, 0.0, 1.0), 2.0)
		kr.scale = Vector3(1.0 + 0.1 * u, 2.2 - 1.7 * u, 0.5 + 0.9 * u)
		kr.global_position = g + d * u * 3.0
		kr.set_instance_shader_parameter("sonum", clampf((x - 0.7) / 0.9, 0.0, 1.0)))
	if O.kamera_uzak(g) < 60.0:
		var dr := O.damla(20, 6.0, Vector3.UP + d * 0.5, 50.0, 3.0, 7.0, ["C3F4FA", "289BBF"])
		O.sahne().add_child(dr)
		dr.global_position = g + Vector3.UP * 1.5
		dr.get_tree().create_timer(1.6).timeout.connect(dr.queue_free)
