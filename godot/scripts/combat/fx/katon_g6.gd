extends RefCounted
## Patlama ve bulut Katonları: Enshin Bakuha, Suyaki, Hiuchi Yagura, Haisekishō, Haijingakure. Görünen her şey Blender'dan
## (plan/blender/katon/grup6.py); hasar, süre, menzil ve durum satırları eski kayıtlarla birebir.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")

static var _katim: StandardMaterial3D


static func _yon() -> Vector3:
	return Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU)


## alev olmayan katı parça (kil dilim, çakmak): köşe renkli, iki tonlu mat boya
static func _kati(id: String, ad: String, i: int) -> MeshInstance3D:
	if _katim == null:
		_katim = StandardMaterial3D.new()
		_katim.vertex_color_use_as_albedo = true
		_katim.roughness = 1.0
		_katim.metallic_specular = 0.0
		_katim.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
		_katim.cull_mode = BaseMaterial3D.CULL_DISABLED
	var m := MeshInstance3D.new()
	m.mesh = KA.kareler(id, ad)[i]
	m.material_override = _katim
	return m


## Enshin Bakuha: yer ışınsal çatlar, yarıklardan ince alev sızar; 0,7 sn sonra kaya levhalı alev sütunu fışkırır.
static func enshin_bakuha(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_enshin_bakuha"
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 24.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0)
	var yon = _yon()
	KA.iz(pj, ID, at, Vector2.ONE * 13.0, 18.0, yon)
	var fs = KA.kur(ID, "fiskiye", 1.0, {"omur": 0.7, "sonme": 0.15, "hale": 6.0, "hale_guc": 0.22})
	KA.koy(pj, fs, at, yon)
	fs.tik = func(q, _dt: float) -> void: q.mi.scale = Vector3(1, smoothstep(0.0, 0.55, q.t), 1)
	KA.isik(pj, at + Vector3.UP * 0.8, 5.0, 12.0, 0.75)
	fs.add_child(KA.kor(ID, 40, 0.6, {"bir": false, "yon": Vector3.UP, "ac": 25.0, "v0": 1.0, "v1": 4.0, "boy": 0.2, "gy": 0.0, "kutu": Vector3(3.2, 0.05, 3.2)}))
	# --- oynanış (p_katon_enshin_bakuha'dan birebir: 0,7 sn sonra patlar)
	pj.every(0.7, 0.07, func(_i, _k): pass, func():
		KA.koy(pj, KA.kur(ID, "sutun", 1.0, {"hale": 13.0, "hale_guc": 0.3, "hale_yer": Vector3(0, 6, 0)}), at, yon)
		for k in 18:   # köşeli kızıl kayalar sütunla birlikte fırlar, yere düşünce söner
			var ky = _kati(ID, "kaya", k % 8)
			pj.scene_add(ky, at)
			ky.scale = Vector3.ONE * randf_range(0.8, 1.7)
			var ka := randf() * TAU
			var kv := Vector3(cos(ka) * randf_range(1.5, 5.0), randf_range(9.0, 17.0), sin(ka) * randf_range(1.5, 5.0))
			var kd := Vector3(randf_range(-4, 4), randf_range(-4, 4), randf_range(-4, 4))
			var bt := kv.y / 6.5
			var kt = ky.create_tween()
			kt.tween_method(func(s: float) -> void:
				ky.global_position = at + Vector3(kv.x * s, kv.y * s - 6.5 * s * s, kv.z * s)
				ky.rotation = kd * s, 0.0, bt, bt)
			kt.tween_property(ky, "scale", Vector3.ONE * 0.02, 0.5).set_delay(0.7)
			kt.tween_callback(ky.queue_free)
		KA.isik(pj, at + Vector3.UP * 4.0, 13.0, 30.0, 1.3)
		KA.kor_at(pj, ID, at + Vector3.UP, 150, 1.9, {"yon": Vector3.UP, "ac": 32.0, "v0": 8.0, "v1": 22.0, "ya": 1.8, "boy": 0.38, "gy": -7.0})
		LazyFx.g("KatonFXB")._blast_marks(at + Vector3.UP * 0.5, 2.2)
		LazyFx.g("KatonFXB")._crack_zone(at, 6.0)
		GroundFX.add(at, "burning", 5.0, 5.0, c)
		pj.hit(c, at + Vector3.UP, 5.0, pj.inf(c, ID, 2.0, {"knock": 8.0, "launch": 10.0, "kind": "heavy", "element": "katon", "burn": 3.0}))
		pj.shake(1.2))
	Sfx.play("fire", at, 0.6)


## Suyaki: yerden içe kıvrılan on altı alev kaburgası fırın gibi kapanır; Raiton kafesi açıksa gerçek kil fırın kurulur.
static func suyaki(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_suyaki"
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 22.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 9.0)
	# kanon (Zō): Raiton Jūroku Chūshibari'nin on altı sütunlu kafesi dev bir fırına döner, içindeki pişer; çamur kaplı beden sertleşip kilitlenir
	var now = Time.get_ticks_msec() / 1000.0
	for cg in Engine.get_meta("jurokuchu_cages", []):
		if float(cg["until"]) > now and Vector2(at.x - cg["at"].x, at.z - cg["at"].z).length() < float(cg["r"]) + 1.0:
			_firin(pj, c, cg["at"], float(cg["r"]))
			return
	if c is Player:   # kanon: fırını Raiton'un on altı sütunlu kafesi kurar; kafes yoksa yalnız yer kavrulur
		Hud.msg("Suyaki fırını için hedef önce Raiton: Jūroku Chūshibari kafesine alınmalı.", Color(1.0, 0.7, 0.4))
	var n = KA.kur(ID, "ocak", 1.0, {"omur": 3.0, "sonme": 0.5, "hale": 5.5, "hale_guc": 0.2, "hale_yer": Vector3(0, 1.2, 0)})
	KA.koy(pj, n, at, _yon())
	n.tik = func(q, _dt: float) -> void:
		var g = smoothstep(0.0, 0.3, q.t)
		q.mi.scale = Vector3(1.0, g + 0.15 * sin(g * PI), 1.0)
	var top := Node3D.new()   # pişmiş toprak dilimler yerden kabarır (yarım fırın), süre bitince çöker
	pj.scene_add(top, at)
	for k in 18:
		top.add_child(_kati(ID, "toprak", k))
	top.scale = Vector3(3.0, 0.05, 3.0)
	var ttw = top.create_tween()
	ttw.tween_property(top, "scale", Vector3(3.0, 2.5, 3.0), 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	ttw.tween_interval(2.7)
	ttw.tween_property(top, "scale", Vector3(3.1, 0.02, 3.1), 0.5).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	ttw.tween_callback(top.queue_free)
	n.add_child(KA.kor(ID, 60, 1.1, {"bir": false, "yon": Vector3.UP, "ac": 15.0, "v0": 2.0, "v1": 5.0, "boy": 0.2, "gy": 0.6, "kutu": Vector3(1.8, 0.2, 1.8)}))
	KA.iz(pj, ID, at, Vector2.ONE * 7.2, 7.0)
	KA.isik(pj, at + Vector3.UP, 6.0, 10.0, 3.2)
	# --- oynanış
	GroundFX.add(at, "burning", 3.0, 4.0, c)
	pj.every(3.0, 0.5, func(_i, _k):
		for e in pj.enemies_near(c, at, 3.0):
			if pj.live(e):
				if e.has_method("apply_status"):
					e.apply_status("slow", 0.8)
					if e.has_method("has_status") and e.has_status("mud"):
						e.apply_status("bind", 1.2)   # kanon: üstündeki çamur pişip sertleşir
				pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c, ID, 0.3, {"knock": 0.0, "kind": "light", "element": "katon", "burn": 2.0})), Callable())
	Sfx.play("fire", at, 0.7)


static func _firin(pj: PathJutsu, c: Node3D, at: Vector3, r: float) -> void:
	const ID := "katon_suyaki"
	var dur = 2.6
	var H = 3.6
	var ol = Vector3(r * 1.07, H, r * 1.07)
	var kiln = Node3D.new()
	pj.scene_add(kiln, at)
	var dil: Array = []
	for k in 16:
		var m = _kati(ID, "dilim", k)
		m.scale = ol
		kiln.add_child(m)
		dil.append(m)
	for ad in ["ic", "yarik"]:
		var n = KA.kur(ID, ad, 1.0, {"boy": ol * (0.93 if ad == "ic" else 1.0), "omur": dur + 0.35, "sonme": 0.3, "hale": 3.0 if ad == "ic" else 0.0, "hale_yer": Vector3(0, H, 0), "hale_guc": 0.2})
		kiln.add_child(n)
	kiln.scale = Vector3(1.0, 0.02, 1.0)
	var tw = kiln.create_tween()
	tw.tween_property(kiln, "scale", Vector3.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(dur)
	tw.tween_callback(func():
		# fırın çatlayıp dilim dilim dışa savrulur
		var top = at + Vector3.UP * H * 0.5
		KA.kor_at(pj, ID, top, 90, 1.4, {"yon": Vector3.UP, "ac": 95.0, "v0": 5.0, "v1": 13.0, "ya": r * 0.5, "boy": 0.3})
		KA.koy(pj, KA.kur(ID, "ocak", 1.0, {"boy": Vector3(r / 3.0, 1.5, r / 3.0), "omur": 0.25, "sonme": 0.5, "hale": r * 2.0, "hale_guc": 0.3, "hale_yer": Vector3(0, 1.5, 0)}), at, _yon())
		KA.isik(pj, top, 10.0, r * 4.0, 0.7)
		for k in 16:
			var m: MeshInstance3D = dil[k]
			var a = (k + 0.0) * TAU / 16.0
			var dv = Vector3(cos(a), 0, -sin(a))
			var tp = m.create_tween().set_parallel()
			tp.tween_property(m, "position", dv * r * randf_range(0.5, 1.1), 0.75).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
			tp.tween_property(m, "rotation", Vector3(dv.z, 0, -dv.x) * randf_range(0.9, 1.4), 0.75).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
			tp.tween_property(m, "scale", ol * 0.03, 0.35).set_delay(0.9)
		pj.shake(0.6))
	tw.tween_interval(1.3)
	tw.tween_callback(kiln.queue_free)
	KA.iz(pj, ID, at, Vector2.ONE * r * 2.6, 8.0)
	KA.isik(pj, at + Vector3.UP * H * 0.6, 7.0, r * 4.0, dur + 0.4)
	var kiln_kutu := [kiln]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(dur, 0.1, func(i, _k):
		var kiln_can = VFX.canli(kiln_kutu)
		if not is_instance_valid(kiln_can) or kiln_can.scale.y < 0.5:
			return
		if i % 3 == 0:
			for e in pj.enemies_near(c, at, r + 0.3):
				if pj.live(e):
					if e.has_method("apply_status"):
						e.apply_status("bind", 0.6 if not (e.has_method("has_status") and e.has_status("mud")) else 2.0)
					pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c, ID, 0.3, {"knock": 0.0, "kind": "light", "element": "katon", "burn": 3.0})), Callable())
	Sfx.play("fire", at, 0.6)


## Hiuchi Yagura: atılan çakmak hedefin dibinde huniye döner, çevresinde ak-sarı yaylar; 2,75 sn sonra çöküp halka gibi yayılır.
static func hiuchi_yagura(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_hiuchi_yagura"
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 22.0)
	if not tt:
		return
	var at = pj.gp(tt.global_position)
	var e0: Vector3 = pj.hand_pos(c, true)
	var cak = _kati(ID, "cakmak", 0)
	pj.scene_add(cak, e0)
	var alv = KA.kor(ID, 16, 0.25, {"bir": false, "yon": Vector3.UP, "ac": 12.0, "v0": 0.4, "v1": 1.2, "ya": 0.02, "boy": 0.1, "gy": 0.0, "savur": 0.0})
	cak.add_child(alv)
	var twc = cak.create_tween()
	twc.tween_method(func(q: float):
		cak.global_position = e0.lerp(at + Vector3.UP * 0.1, q) + Vector3.UP * sin(q * PI) * 1.0
		cak.rotation = Vector3(q * 9.0, 0.4, 0.2), 0.0, 1.0, 0.35)
	twc.tween_interval(0.1)
	twc.tween_callback(cak.queue_free)
	var st = {"ac": false}
	pj.after(0.3, func():
		st["ac"] = true
		var yon = _yon()
		for ad in ["huni", "halka"]:
			var n = KA.kur(ID, ad, 1.0, {"omur": 2.45, "sonme": 0.12, "hale": 11.0 if ad == "huni" else 0.0, "hale_guc": 0.22, "hale_yer": Vector3(0, 6, 0)})
			KA.koy(pj, n, at, yon)
			n.tik = func(q, _dt: float) -> void:
				var g = smoothstep(0.0, 0.35, q.t)
				q.mi.scale = Vector3(0.45 + 0.55 * g, maxf(0.02, g + 0.12 * sin(g * PI)), 0.45 + 0.55 * g) if ad == "huni" else Vector3(1, maxf(0.05, g), 1)
			if ad == "huni":
				n.add_child(KA.kor(ID, 100, 1.3, {"bir": false, "yon": Vector3.UP, "ac": 22.0, "v0": 5.0, "v1": 11.0, "boy": 0.3, "gy": 0.5, "kutu": Vector3(1.4, 0.3, 1.4), "savur": 8.0}))
		KA.isik(pj, at + Vector3.UP * 4.0, 8.0, 20.0, 2.5)
		KA.iz(pj, ID, at, Vector2.ONE * 11.0, 8.0))
	pj.after(2.75, func():
		KA.koy(pj, KA.kur(ID, "cokus", 1.0, {"hale": 8.5, "hale_guc": 0.28, "hale_yer": Vector3(0, 1.5, 0)}), at, _yon())
		KA.kor_at(pj, ID, at + Vector3.UP * 1.5, 90, 1.3, {"yon": Vector3.UP, "ac": 88.0, "v0": 4.0, "v1": 13.0, "ya": 1.2, "boy": 0.32})
		KA.isik(pj, at + Vector3.UP * 2.0, 10.0, 20.0, 0.8)
		LazyFx.g("KatonFXB")._blast_marks(at + Vector3.UP * 2.0, 2.4)
		pj.hit(c, at + Vector3.UP, 3.5, pj.inf(c, ID, 1.2, {"knock": 10.0, "launch": 6.0, "kind": "heavy", "element": "katon", "burn": 3.0}))
		pj.shake(0.7))
	# --- oynanış (p_katon_hiuchi_yagura'dan birebir)
	if tt.has_method("apply_status"):
		tt.apply_status("stun", 2.6)
	var tt_kutu := [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(2.7, 0.08, func(i, _k):
		var tt_can = VFX.canli(tt_kutu)
		if i % 6 == 0 and pj.live(tt_can):
			pj.hit(c, tt_can.global_position + Vector3.UP, tt_can.radius + 0.3, pj.inf(c, ID, 0.3, {"knock": 0.0, "kind": "light", "element": "katon", "burn": 1.5})), Callable())
	Sfx.play("fire", at, 0.8)


## Haisekishō: ağızdan kül kabarır, görüşü keser; 1,5 sn sonra dişler çakar, aynı bulut önden arkaya tutuşup alev kubbesine döner.
static func haisekisho(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "sarutobi_haisekisho"
	var d = pj.fwd(c, t)
	var origin = Jutsu._mouth(c)
	var pts = []
	for k in 6:
		pts.append(origin + d * (2.5 + k * 1.8) + Vector3(randf_range(-1, 1), randf_range(-0.3, 0.6), randf_range(-1, 1)))
	var kul = KA.kur(ID, "kul")
	KA.koy(pj, kul, KA.agiz(pj, c), d)
	var yer = kul.global_position
	# --- oynanış (eski kayıttan birebir)
	for e in pj.enemies_near(c, origin + d * 6.0, 7.0):
		if e.has_method("lose_target"):
			e.lose_target(1.6)
	Sfx.play("wind", origin, 0.6)
	pj.after(1.5, func():
		Sfx.play("clink", c.global_position, 1.6)   # dişler çakar: kıvılcım
		var mo = KA.agiz(pj, c) if pj.live(c) else origin
		KA.kor_at(pj, ID, mo + d * 0.3, 16, 0.35, {"yon": d, "ac": 30.0, "v0": 4.0, "v1": 10.0, "ya": 0.04, "boy": 0.1})
		KA.koy(pj, KA.kur(ID, "patla", 1.0, {"hale": 12.0, "hale_guc": 0.32, "hale_yer": Vector3(0, 2, -8)}), yer, d)
		if is_instance_valid(kul):
			kul.bitir(0.3)
		KA.iz(pj, ID, c.global_position + d * 8.5, Vector2(11.0, 16.0), 9.0, d)
		for i in pts.size():
			var p = pts[i]
			pj.after(i * 0.06, func():
				KA.kor_at(pj, ID, p, 22, 1.3, {"yon": Vector3.UP, "ac": 90.0, "v0": 3.0, "v1": 10.0, "ya": 1.0, "boy": 0.28})
				if i % 2 == 0:
					KA.isik(pj, p + Vector3.UP, 8.0, 16.0, 0.9)
				LazyFx.g("KatonFXB")._blast_marks(p, 1.1)
				pj.hit(c, p, 2.6, pj.inf(c, ID, 0.45, {"knock": 9.0, "launch": 3.0, "kind": "heavy"})))
		pj.shake(0.8))


## Haijingakure: içi kor damarlı kül bulutu merkezden açılıp kullanıcıyı örter; 4 sn görünmezlik, hedefler izi kaybeder.
static func haijingakure(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "katon_haijingakure_no_jutsu"
	var g = pj.gp(c.global_position)
	var yon = _yon()
	KA.koy(pj, KA.kur(ID, "kul", 1.0, {"hale": 5.0, "hale_guc": 0.08, "hale_yer": Vector3(0, 0.6, 0)}), g, yon)
	KA.iz(pj, ID, g, Vector2.ONE * 11.0, 6.0, yon)
	KA.isik(pj, g + Vector3.UP * 0.7, 2.2, 8.0, 3.2)
	KA.kor_at(pj, ID, g + Vector3.UP, 70, 2.8, {"yon": Vector3.UP, "ac": 85.0, "v0": 0.6, "v1": 3.0, "ya": 2.6, "boy": 0.14, "gy": 0.3, "ani": 0.1})
	# --- oynanış (c_katon_haijingakure_no_jutsu)
	for e in pj.enemies_near(c, c.global_position, 22.0):
		if e.has_method("lose_target"):
			e.lose_target(4.0)
	if c.get("model"):
		c.model.visible = false
		pj.after(4.0, func():
			if is_instance_valid(c):
				c.model.visible = true)
	if c is Player:
		Buffs.add("henge_ash", 4.0, {"speed": 1.2})
	Sfx.play("poof", c.global_position, 0.6)
