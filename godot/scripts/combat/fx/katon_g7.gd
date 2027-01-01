extends RefCounted
## Mühür ve hayalet Katonları: Tenrō, Gōka Tenrō, Onidōrō, Karura, Hikakure. Görünen her şey Blender'dan
## (plan/blender/katon/grup7.py); hasar, mühür, emme, menzil ve durum satırları eski kayıtlarla birebir.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")

const KZ := Color(1.0, 0.16, 0.05)
static var _bant: StandardMaterial3D
static var _bant_yan: StandardMaterial3D


# ---------------------------------------------------------------- Tenrō

## avuç teması: sivri kızıl alev çiçeği (yon = avuçtan hedefe)
static func tenro_temas(host: Node, yer: Vector3, yon: Vector3, b := 1.0) -> void:
	const ID := "katon_tenro"
	var n = KA.kur(ID, "cicek", b, {"hale": 1.8 * b, "hale_guc": 0.5})
	host.add_child(n)
	n.global_position = yer
	n.global_basis = Basis.looking_at(yon, Vector3.UP)
	var k = KA.kor(ID, 34, 0.7, {"yon": -yon + Vector3.UP * 0.5, "ac": 75.0, "v0": 3.0, "v1": 10.0, "ya": 0.08 * b, "boy": 0.12 * b})
	host.add_child(k)
	k.global_position = yer
	k.emitting = true
	_isik(host, yer - yon * 0.5, 4.0, 7.0, 0.4)
	host.get_tree().create_timer(1.6).timeout.connect(func():
		if is_instance_valid(k):
			k.queue_free())


static func _isik(host: Node, yer: Vector3, guc: float, menzil: float, sn: float) -> void:
	var l = KatonGokakyu.isik_kur(guc, menzil)
	host.add_child(l)
	l.global_position = yer
	var tw = l.create_tween()
	tw.tween_interval(sn * 0.6)
	tw.tween_property(l, "guc", 0.0, sn * 0.4)
	tw.tween_callback(l.queue_free)


## gövde elipsine oturan çapraz damga bandı: sekiz adımda göğüsten omuz ve kalçaya yayılır
static func tenro_bant(holder: Node3D, sc: float) -> Node3D:
	if _bant == null:
		_bant = StandardMaterial3D.new()
		_bant.vertex_color_use_as_albedo = true
		_bant.roughness = 1.0
		_bant.metallic_specular = 0.0
		_bant.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
		_bant.cull_mode = BaseMaterial3D.CULL_DISABLED
		_bant_yan = StandardMaterial3D.new()
		_bant_yan.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_bant_yan.albedo_color = Color(2.6, 0.55, 0.06)
		_bant_yan.cull_mode = BaseMaterial3D.CULL_DISABLED
	var k := Node3D.new()
	k.name = "TenroBant"
	holder.add_child(k)
	k.scale = Vector3.ONE * sc
	for m in KA.kareler("katon_tenro", "bant"):
		var mi := MeshInstance3D.new()
		mi.mesh = m
		mi.material_override = _bant
		mi.visible = false
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		k.add_child(mi)
	return k


static func tenro_yay(k: Node3D, u: float) -> void:
	if is_instance_valid(k):
		for i in k.get_child_count():
			(k.get_child(i) as MeshInstance3D).visible = u * 8.0 >= i


## içten yanma: bantlar akkor olur, göğüsten fışkıran alev bedeni sarar, yerde damga izi kalır
static func tenro_yan(pj: PathJutsu, tt: Node3D, holder) -> void:
	const ID := "katon_tenro"
	if is_instance_valid(holder) and holder is Node3D:
		var b = (holder as Node3D).get_node_or_null("TenroBant")
		if b:
			for m in b.get_children():
				m.visible = true
				m.material_override = _bant_yan
	var bo = maxf(1.0, float(tt.get("height") if tt.get("height") != null else 1.8) / 1.8)
	var at: Vector3 = KatonLib.floor_at(tt.global_position)
	var n = KA.kur(ID, "icyan", bo, {"omur": 1.5, "sonme": 0.5, "hale": 2.8 * bo, "hale_guc": 0.35, "hale_yer": Vector3(0, 1.2 * bo, 0)})
	KA.koy(pj, n, tt.global_position, Vector3.FORWARD)
	var tt_kutu := [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	n.tik = func(q, dt: float) -> void:
		var tt_can: Node3D = VFX.canli(tt_kutu)
		var g = smoothstep(0.0, 0.16, q.t)
		q.mi.scale = Vector3(g, g * (1.0 + 0.25 * sin(g * PI)), g) * bo
		q.mi.rotation.y += dt * 1.5
		if is_instance_valid(tt_can):
			q.global_position = tt_can.global_position
	n.add_child(KA.kor(ID, 70, 1.0, {"bir": false, "yon": Vector3.UP, "ac": 40.0, "v0": 2.0, "v1": 7.0, "boy": 0.17, "gy": 0.5, "kutu": Vector3(0.4, 0.9, 0.4) * bo}))
	KA.isik(pj, at + Vector3.UP * 1.3, 7.0, 12.0, 1.7)
	KA.iz(pj, ID, at, Vector2.ONE * 3.4 * bo, 5.0)


# ---------------------------------------------------------------- Gōka Tenrō (görsel parçaları; oynanış tenro_clan_fx.gd'de)

static func goka_avuc(hand: Node3D) -> void:
	const ID := "katon_goka_tenro"
	if hand == null or not is_instance_valid(hand):
		return
	var n = KA.kur(ID, "avuc", 1.3, {"omur": 0.46, "sonme": 0.12, "hale": 1.3, "hale_guc": 0.45})
	hand.add_child(n)
	n.tik = func(q, _dt: float) -> void: q.mi.scale = Vector3.ONE * 1.3 * smoothstep(0.0, 0.3, q.t)
	var l = KatonGokakyu.isik_kur(3.0, 6.0)
	n.add_child(l)


static func goka_damga(pj: PathJutsu, tt: Node3D, chest: Vector3, fw: Vector3, tr: float, hgt: float) -> void:
	const ID := "katon_goka_tenro"
	var b = clampf(0.55 + tr * 0.35, 0.7, 4.0)
	KA.koy(pj, KA.kur(ID, "damga", b, {"hale": 4.0 * b, "hale_guc": 0.35}), chest - fw * (tr + 0.15), fw)
	KA.kor_at(pj, ID, chest - fw * tr, 110, 1.2, {"yon": -fw + Vector3.UP * 0.4, "ac": 80.0, "v0": 6.0, "v1": 18.0, "ya": 0.3 * b, "boy": 0.26})
	KA.isik(pj, chest - fw * (tr + 1.0), 12.0, 14.0 + 4.0 * b, 1.0)
	var ol = Vector3(maxf(0.62, tr * 1.15), hgt * 1.02, maxf(0.62, tr * 1.15))
	var n = KA.kur(ID, "kefen", 1.0, {"boy": ol, "omur": 1.6, "sonme": 0.5, "hale": maxf(ol.x * 2.2, hgt), "hale_guc": 0.2, "hale_yer": Vector3(0, hgt * 0.5, 0)})
	KA.koy(pj, n, tt.global_position, fw)
	var tt_kutu := [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	n.tik = func(q, dt: float) -> void:
		var tt_can: Node3D = VFX.canli(tt_kutu)
		var g = smoothstep(0.0, 0.3, q.t)
		q.mi.scale = Vector3(ol.x, ol.y * maxf(0.05, g), ol.z)
		q.mi.rotation.y += dt * 1.2
		if is_instance_valid(tt_can):
			q.global_position = tt_can.global_position
	KA.iz(pj, ID, KatonLib.floor_at(tt.global_position), Vector2.ONE * (3.0 + tr * 3.2), 8.0)


# ---------------------------------------------------------------- Onidōrō (görsel parçaları; sürü, güdüm, hasar katon_fx_oni.gd'de)

## bir fener: önce ruh alevi, "yuz" 0..1 ile oni yüzüne dönüşür
static func fener(tohum: float) -> Node3D:
	var root := Node3D.new()
	var yuz = KA.kur("katon_onidoro", "yuz", 1.0, {"hale": 1.3, "hale_guc": 0.10})
	yuz.name = "Yuz"
	yuz.t = tohum
	root.add_child(yuz)
	fener_yuz(root, 0.0)
	return root


## k: 0 yalnız saydam alev, 1 yüz tam belirmiş
static func fener_yuz(ln: Node3D, k: float) -> void:
	var y = ln.get_node_or_null("Yuz")
	if y:
		y.isi = k - 1.0
		y.scale = Vector3.ONE * (0.55 + 0.5 * k)


static func fener_iz(pr: Node3D) -> void:
	pr.add_child(KA.kor("katon_onidoro", 18, 0.7, {"bir": false, "yon": Vector3.UP, "ac": 180.0, "v0": 0.3, "v1": 1.6, "ya": 0.3, "boy": 0.15, "gy": 0.8}))


static func fener_carp(pj: PathJutsu, g: Vector3, base: Vector3, yakin: bool) -> void:
	const ID := "katon_onidoro"
	KA.koy(pj, KA.kur(ID, "sutun", randf_range(0.9, 1.1), {"hale": 4.0, "hale_guc": 0.22, "hale_yer": Vector3(0, 1.6, 0)}), base, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
	KA.kor_at(pj, ID, base + Vector3.UP * 0.8, 26, 1.0, {"yon": Vector3.UP, "ac": 70.0, "v0": 3.0, "v1": 10.0, "boy": 0.2})
	KA.isik(pj, base + Vector3.UP * 1.5, 6.0, 12.0, 0.7)
	if yakin:
		KA.iz(pj, ID, g, Vector2.ONE * 4.6, 8.0)


# ---------------------------------------------------------------- Karura

## Karura: ağızdan üç kızıl ışın burularak birleşir, dişli gagalı alev kuşu olup hedefe süzülür; çarpınca iki dev kanat gibi patlar.
static func karura(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_karura"
	pj.busy(c, 1.1)
	var tt = pj.tg(c, t, 34.0)
	var jet = KA.kur(ID, "jet", 1.0, {"omur": 0.62, "sonme": 0.15, "hale": 1.8, "hale_guc": 0.3})
	KA.koy(pj, jet, KA.agiz(pj, c), c.face_dir())
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	jet.tik = func(q, _dt: float) -> void:
		var c_can: Node3D = VFX.canli(c_kutu)
		q.mi.scale = Vector3(1, 1, 0.15 + 0.95 * smoothstep(0.0, 0.4, q.t))
		if pj.live(c_can):
			q.global_position = KA.agiz(pj, c_can)
			q.global_basis = Basis.looking_at(c_can.face_dir(), Vector3.UP)
	pj.after(0.4, func():
		if not pj.live(c):
			return
		pj.anim(c, "push", 1.3)
		var mo = KA.agiz(pj, c)
		var fd = c.face_dir()
		var bird = Node3D.new()
		var kus = KA.kur(ID, "kus", 1.0, {"hale": 6.5, "hale_guc": 0.16})
		bird.add_child(kus)
		kus.tik = func(q, _dt: float) -> void:
			var g = smoothstep(0.0, 0.3, q.t)
			q.mi.scale = Vector3.ONE * (0.25 + 0.75 * g + 0.12 * sin(g * PI))
		bird.add_child(KatonGokakyu.isik_kur(8.0, 20.0))
		bird.add_child(KA.kor(ID, 90, 1.1, {"bir": false, "yon": Vector3(0, 0.2, 1), "ac": 35.0, "v0": 1.0, "v1": 5.0, "boy": 0.28, "gy": -1.0, "kutu": Vector3(3.6, 0.3, 0.8)}))
		var pr = pj.shot(c, mo + fd * 2.5, pj.aim_at(c, tt, mo), 14.0, bird, pj.inf(c, ID, 2.2, {"knock": 16.0, "launch": 6.0, "kind": "heavy", "element": "katon", "burn": 5.0}), tt, false, 2.6, func(p, _h):
			_karura_carp(pj, p, fd)
			# --- oynanış (p_katon_karura'dan birebir: patlama + yarık + ikinci alan vuruşu)
			var FB = LazyFx.g("KatonFXB")
			FB._blast_marks(p, 3.6)
			if Game.world:
				Game.world.env.add_shake(0.6 * 3.0)
			Sfx.play("boom", p)
			FB._crack_zone(pj.gp(p), 9.0)
			pj.hit(c, p, 7.0, pj.inf(c, ID, 0.9, {"knock": 14.0, "launch": 6.0, "kind": "heavy", "element": "katon", "burn": 3.0}))
			pj.shake(1.4))
		pr.homing_turn = 2.0
		pr.radius = 2.2)
	Sfx.play("fire", c.global_position, 0.5)


static func _karura_carp(pj: PathJutsu, p: Vector3, d: Vector3) -> void:
	const ID := "katon_karura"
	var g = KatonLib.floor_at(p)
	var yakin: bool = p.y - g.y < 3.0
	var base = g if yakin else p
	KA.koy(pj, KA.kur(ID, "patla", 1.0, {"hale": 11.0, "hale_guc": 0.26, "hale_yer": Vector3(0, 3.5, 0)}), base, d)
	KA.kor_at(pj, ID, base + Vector3.UP * 1.5, 170, 1.9, {"yon": Vector3.UP, "ac": 85.0, "v0": 6.0, "v1": 20.0, "ya": 1.6, "boy": 0.4})
	KA.isik(pj, base + Vector3.UP * 3.0, 14.0, 32.0, 1.3)
	if yakin:
		KA.iz(pj, ID, g, Vector2.ONE * 15.0, 10.0)


# ---------------------------------------------------------------- Hikakure

## Hikakure: iki hilal alev kullanıcıyı sarar, tepede kapanır; dağıldığında kullanıcı görünmezdir. Yanan zeminde süre uzar.
static func hikakure(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "katon_hikakure"
	pj.busy(c, 0.4)
	var on_fire = GroundFX.kind_at(c.global_position) == "burning"
	var dur = 9.0 if on_fire else 4.0
	var base = pj.gp(c.global_position)
	KA.koy(pj, KA.kur(ID, "kapan", 1.0, {"hale": 3.0, "hale_guc": 0.28, "hale_yer": Vector3(0, 1.2, 0)}), base, c.face_dir())
	KA.kor_at(pj, ID, base + Vector3.UP * 0.4, 46, 1.0, {"yon": Vector3.UP, "ac": 35.0, "v0": 1.5, "v1": 5.0, "ya": 0.9, "boy": 0.16, "gy": 0.5, "ani": 0.4, "savur": 6.0})
	KA.isik(pj, base + Vector3.UP, 5.0, 9.0, 0.8)
	KA.iz(pj, ID, base, Vector2.ONE * 3.6, 3.5, c.face_dir())
	Buffs.add("katon_hikakure", dur, {"stealth": 1.0})   # düşman atınca ona gider (Buffs.caster)
	var m = c.get("model")
	if m:
		pj.after(0.3, func():
			if is_instance_valid(m):
				m.visible = false)
		pj.after(dur, func():
			if is_instance_valid(m):
				m.visible = true
				if pj.live(c):
					var p = pj.gp(c.global_position)
					KA.koy(pj, KA.kur(ID, "acil", 1.0, {"hale": 3.0, "hale_guc": 0.28, "hale_yer": Vector3(0, 1, 0)}), p, c.face_dir())
					KA.kor_at(pj, ID, p + Vector3.UP, 26, 0.8, {"yon": Vector3.UP, "ac": 110.0, "v0": 2.0, "v1": 6.0, "boy": 0.16})
					KA.isik(pj, p + Vector3.UP, 5.0, 9.0, 0.5))
	Sfx.play("fire", c.global_position, 1.2)
