extends RefCounted
## Adı Katon olmayan ateşler 1: Bashōsen, Goton Dairendan, Kimen no Bakuen, Uzusenpūhi, Gamayu Endan (Fūton), Goemon, Gokashin'ensen, Kaenjin,
## Higasa no Mai. Görünen her şey Blender'dan (plan/blender/katon/grup9.py): yağ yağ, rüzgâr rüzgâr, kil kil kalır. Hasar, süre, menzil ve durum
## satırları eski kayıtlarla birebir.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const KU = preload("res://scripts/combat/fx/kuchi_fx.gd")
const G6 = preload("res://scripts/combat/fx/katon_g6.gd")
const KURBAGA = preload("res://scripts/combat/fx/yasli_kurbaga.gd")


static func _yon() -> Vector3:
	return Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU)


## İki nokta arasına gerilen akım (model 10 m): kaynağında ince doğar, hedefe uzanır
static func _akim(pj: Node, id: String, ad: String, a: Vector3, b: Vector3, kal: float, sn: float, o := {}) -> Node3D:
	var L := a.distance_to(b)
	var ay := {"boy": Vector3(kal, kal, L / 10.0), "omur": sn, "sonme": 0.2}
	ay.merge(o, true)
	var d = KA.kur(id, ad, 1.0, ay)
	KA.koy(pj, d, a, b - a)
	var s0: Vector3 = d.mi.scale
	d.mi.scale = Vector3(s0.x * 0.4, s0.y * 0.4, s0.z * 0.05)
	d.create_tween().tween_property(d.mi, "scale", s0, 0.2).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	return d


## Bashōsen: yelpazenin savurduğu yay biçimli alev nehri, kendi üstüne kıvrılarak 36 m akar.
static func bashosen(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "bashosen_hi_no_maki"
	var d = pj.fwd(c, t)
	var side = d.cross(Vector3.UP).normalized()
	LazyFx.g("KatonFXC")._fan(pj, c)
	pj.after(0.1, func():
		if pj.live(c):
			KA.koy(pj, KA.kur(ID, "yel"), c.global_position, d)
			KA.isik(pj, c.global_position + d * 1.5 + Vector3.UP * 1.4, 4.0, 9.0, 0.5))
	pj.after(0.35, func():
		var start = pj.gp(c.global_position + d * 4.0)
		var wall = KA.kur(ID, "sel", 1.0, {"hale": 13.0, "hale_guc": 0.12, "hale_yer": Vector3(0, 2.5, 0)})
		KA.koy(pj, wall, start, d)
		wall.mi.scale = Vector3(1.0, 0.1, 1.0)
		wall.create_tween().tween_property(wall.mi, "scale", Vector3.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		wall.tik = func(w, _dt: float) -> void:
			w.global_position = pj.gp(start + d * (minf(w.t / 2.4, 1.0) * 36.0))
		var light = KatonGokakyu.isik_kur(5.0, 30.0)
		light.position = Vector3(0, 4.0, 0)
		wall.add_child(light)
		Sfx.play("fire", start, 0.6)
		pj.shake(0.7)
		# --- oynanış (eski kayıttan birebir)
		var hits = {}
		var wall_kutu := [wall]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pj.every(2.4, 1.0 / 30.0, func(i, k):
			var wall_can = VFX.canli(wall_kutu)
			if not is_instance_valid(wall_can):
				return
			var p = pj.gp(start + d * (k * 36.0))
			if i % 3 == 0:
				KA.kor_at(pj, ID, p + side * randf_range(-10, 10) + Vector3.UP * 1.5, 10, 1.0, {"yon": Vector3.UP + d * 0.6, "ac": 45.0, "v0": 2.0, "v1": 7.0, "ya": 1.5, "boy": 0.28, "gy": -5.0})
				if i % 9 == 0:
					KA.iz(pj, ID, p - d * 1.5, Vector2(20.0, 6.0), 6.0, d, 0.7)
			for e in pj.enemies_near(c, p + Vector3.UP, 11.5):
				var rel = e.global_position - p
				if absf(rel.dot(d)) < 2.5 and not hits.has(e):
					hits[e] = true
					pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.6, pj.inf(c, ID, 1.6, {"element": "katon", "burn": 6.0, "knock": 12.0, "launch": 5.0, "kind": "heavy"}))
		, func():
			if is_instance_valid(wall):
				light.create_tween().tween_property(light, "guc", 0.0, 0.4)
				wall.bitir(0.4)))


## Goton Dairendan: beş doğa beş ayrı madde (ateş kolu, rüzgâr telleri, su halatı, şimşek, taşlı toprak); hedefte iç içe patlar.
static func goton(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "goton_dairendan_no_jutsu"
	pj.busy(c, 1.8)
	var tt = pj.tg(c, t, 34.0)
	var d = pj.fwd(c, tt)
	var side = d.cross(Vector3.UP).normalized()
	var at = c.global_position
	var goal = pj.gp(tt.global_position if tt else at + d * 22.0) + Vector3.UP
	var els = ["ruzgar", "su", "simsek", "kum"]
	var offs = [-2.6, -1.3, 1.3, 2.6]
	var clones = []
	var mdl = c.get("model")
	for k in 4:   # dört gölge klon: dört öteki doğa
		var q = pj.gp(at + side * offs[k] - d * 0.4)
		KU.bulut(pj, "hayvan", q, randf() * TAU, 0.7)
		if mdl and "look" in mdl:
			var cm = CharacterModel.new()
			pj.get_tree().current_scene.add_child(cm)
			cm.setup(mdl.look)
			cm.global_position = q
			cm.rotation.y = mdl.global_rotation.y
			cm.scale = Vector3.ONE * float(cm.age_scale)
			cm.play("cast_in", 0.05, 1.2, true)
			clones.append(cm)
		else:
			clones.append(null)
	pj.anim(c, "cast_in", 1.2)
	pj.after(0.5, func():
		if not pj.live(c):
			return
		pj.anim(c, "push", 1.3)
		var from = KA.agiz(pj, c)
		_akim(pj, ID, "ates", from, goal, 1.0, 0.65)
		KA.isik(pj, from + d * 3.0, 5.0, 14.0, 0.8)
		for k in 4:
			var cm = clones[k]
			var src = (cm.global_position + Vector3.UP * 1.4 + d * 0.6) if cm and is_instance_valid(cm) else from + side * offs[k]
			if cm and is_instance_valid(cm):
				cm.play("cast_out", 0.05, 1.3, true)
			_akim(pj, ID, els[k], src, goal, 1.0, 0.65)
			if els[k] == "kum":
				for q in 7:   # toprağın içindeki taşlar
					pj.after(q * 0.07, func():
						var ts = G6._kati(ID, "tas", q % 4)
						pj.scene_add(ts, src)
						ts.scale = Vector3.ONE * randf_range(1.0, 1.6)
						var tw = ts.create_tween().set_parallel()
						tw.tween_property(ts, "global_position", goal + Vector3(randf_range(-1.2, 1.2), randf_range(-0.5, 0.8), randf_range(-1.2, 1.2)), 0.36)
						tw.tween_property(ts, "rotation", Vector3(randf_range(-6, 6), randf_range(-6, 6), randf_range(-6, 6)), 0.36)
						tw.chain().tween_callback(ts.queue_free))
		pj.after(0.45, func():
			var g = pj.gp(goal)
			KA.koy(pj, KA.kur(ID, "patla", 1.0, {"hale": 12.0, "hale_guc": 0.22, "hale_yer": Vector3(0, 3, 0)}), g, d)
			KA.koy(pj, KA.kur(ID, "tac"), g, d)
			KA.koy(pj, KA.kur(ID, "dal"), g + Vector3.UP, d)
			KA.isik(pj, g + Vector3.UP * 3.0, 11.0, 26.0, 1.0)
			KA.kor_at(pj, ID, goal, 70, 1.3, {"yon": Vector3.UP, "ac": 80.0, "v0": 5.0, "v1": 15.0, "ya": 1.5, "boy": 0.3, "gy": -10.0})
			KA.iz(pj, ID, g, Vector2.ONE * 12.0, 8.0)
			# --- oynanış (eski kayıttan birebir)
			for h in pj.hit(c, goal, 7.5, pj.inf(c, ID, 3.4, {"knock": 26.0, "launch": 7.0, "kind": "heavy", "burn": 3.0, "stun": 0.8, "hitstop": 0.14})):
				pj.st(h, "slow", 2.0)
			if Game.world:
				Game.world.env.screen_flash(0.2)
			pj.shake(1.5))
		Combat.hit_zone(c, at, d, at.distance_to(goal) + 4.0, 40.0, 4.0, pj.inf(c, ID, 1.0, {"knock": 8.0, "kind": "heavy"})))
	pj.after(1.6, func():
		for cm in clones:
			if cm and is_instance_valid(cm):
				KU.bulut(pj, "hayvan", cm.global_position, randf() * TAU, 0.7)
				cm.queue_free())
	Sfx.play("boom", c.global_position, 0.7)


## Kimen no Bakuen: sırttan kara ipliklerle uzanan iki ak kil maske; biri ateş topu, öteki rüzgâr küresi üfler.
static func kimen(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kimen_no_bakuen"
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 26.0)
	var at = (tt.global_position + Vector3.UP if tt else c.global_position + pj.fwd(c, t) * 12.0 + Vector3.UP)
	var from0 = KA.agiz(pj, c)
	var dd = (at - from0).normalized()
	var sd = dd.cross(Vector3.UP).normalized()
	var back = c.global_position + Vector3.UP * 1.25 - c.face_dir() * 0.25
	var agiz := []
	for s in 2:   # 0 ateş (sol), 1 rüzgâr (sağ)
		var son: Vector3 = from0 + sd * (0.95 if s == 1 else -0.95) + Vector3.UP * 0.4 + dd * 0.3
		agiz.append(son + dd * 0.2 + Vector3.DOWN * 0.16)
		var ms = G6._kati(ID, "maske", s)
		var ip = G6._kati(ID, "iplik", 0)
		pj.scene_add(ms, back)
		pj.scene_add(ip, back)
		var ip_kutu := [ip]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		var ms_kutu := [ms]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		var git = func(u: float) -> void:
			var ip_can = VFX.canli(ip_kutu)
			var ms_can = VFX.canli(ms_kutu)
			if not is_instance_valid(ms_can) or not is_instance_valid(ip_can):
				return
			var p: Vector3 = back.lerp(son, u)
			ms_can.global_transform = Transform3D(Basis.looking_at(dd, Vector3.UP).scaled(Vector3.ONE * maxf(0.08, u) * 1.05), p)
			var v: Vector3 = p - back
			ip_can.visible = v.length() > 0.05
			if ip_can.visible:
				ip_can.global_transform = Transform3D(Basis.looking_at(v.normalized(), Vector3.UP) * Basis.from_scale(Vector3(1, 1, v.length())), back)
		git.call(0.0)
		var tw = ms.create_tween()
		tw.tween_method(git, 0.0, 1.0, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_interval(0.7)
		tw.tween_method(git, 1.0, 0.0, 0.2).set_ease(Tween.EASE_IN)
		tw.tween_callback(func():
			ms.queue_free()
			if is_instance_valid(ip):
				ip.queue_free())
	var fb = KA.kur(ID, "top", 0.6, {"hale": 2.2, "hale_guc": 0.3})
	KA.koy(pj, fb, agiz[0], at - agiz[0])
	fb.add_child(KatonGokakyu.isik_kur(3.0, 9.0))
	var wb = KA.kur(ID, "ruzgar", 0.45)
	KA.koy(pj, wb, agiz[1], at - agiz[1])
	var tw2 = wb.create_tween()
	tw2.tween_property(wb, "global_position", at, 0.55)
	tw2.parallel().tween_property(wb, "scale", Vector3.ONE * 5.5, 0.55)
	tw2.tween_callback(wb.queue_free)
	var tw1 = fb.create_tween()
	tw1.tween_property(fb, "global_position", at, 0.6)
	tw1.parallel().tween_property(fb, "scale", Vector3.ONE * 4.6, 0.6)
	tw1.tween_callback(func():
		var g = KatonLib.floor_at(at)
		var yer = g if at.y - g.y < 3.0 else at - Vector3.UP
		KA.koy(pj, KA.kur(ID, "patla", 1.0, {"hale": 11.0, "hale_guc": 0.28, "hale_yer": Vector3(0, 2.5, 0)}), yer, dd * Vector3(1, 0, 1))
		KA.koy(pj, KA.kur(ID, "halka"), yer, dd * Vector3(1, 0, 1))
		KA.isik(pj, yer + Vector3.UP * 2.5, 10.0, 22.0, 0.9)
		KA.kor_at(pj, ID, yer + Vector3.UP, 60, 1.2, {"yon": Vector3.UP, "ac": 85.0, "v0": 5.0, "v1": 14.0, "ya": 1.2, "boy": 0.28, "gy": -8.0})
		if at.y - g.y < 3.0:
			KA.iz(pj, ID, g, Vector2.ONE * 11.0, 6.0)
		# --- oynanış (eski kayıttan birebir)
		if is_instance_valid(c):
			pj.hit(c, at, 6.0, pj.inf(c, ID, 2.2, {"knock": 18.0, "launch": 6.0, "kind": "heavy", "element": "katon", "burn": 3.0}))
		pj.shake(1.0)
		fb.queue_free())
	Sfx.play("wind", c.global_position, 0.9)
	Sfx.play("fire", c.global_position, 0.6)


## Uzusenpūhi: yerden kalkan dingin alev perdesi; yumruğun ittiği hava onu dümdüz bir fırtınaya çevirir.
static func uzusenpuhi(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "uzusenpuhi_no_jutsu"
	pj.busy(c, 1.5)
	var tt = pj.tg(c, t, 16.0)
	var d = pj._face(c, tt)
	d.y = 0.0
	d = d.normalized()
	var wc: Vector3 = pj.gp(c.global_position + d * 3.2)
	var cw = weakref(c)
	pj._yama_seal(c)
	Sfx.play("fire", c.global_position, 0.9)
	KA.isik(pj, wc + Vector3.UP * 1.5, 5.0, 12.0, 1.4)
	var pr = KA.kur(ID, "perde", 1.0, {"omur": 0.72, "sonme": 0.14})
	KA.koy(pj, pr, wc, d)
	pr.mi.scale = Vector3(1.0, 0.05, 1.0)
	pr.create_tween().tween_property(pr.mi, "scale", Vector3.ONE, 0.33).set_ease(Tween.EASE_OUT)
	# --- oynanış (eski kayıttan birebir)
	pj.every(0.75, 0.04, func(i, _k):
		var cc = cw.get_ref()
		if cc != null and pj.live(cc) and i % 5 == 0:
			for e in pj.enemies_near(cc, wc, 3.6):
				var v: Vector3 = e.global_position - wc
				if absf(v.dot(d)) < 1.1:
					e.take_hit(pj.inf(cc, ID, 0.2, {"knock": 2.0, "kind": "light", "element": "katon", "burn": 2.0})), Callable())
	pj.after(0.7, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		pj.anim(cc, "cross", 1.8)
		var from = cc.global_position + Vector3.UP * 1.1 + d * 0.8
		KA.koy(pj, KA.kur(ID, "basinc"), from, d)
		KA.koy(pj, KA.kur(ID, "firtina", 1.0, {"hale": 8.0, "hale_guc": 0.18, "hale_yer": Vector3(0, 1.5, -8)}), wc, d)
		KA.isik(pj, wc + d * 8.0 + Vector3.UP * 2.0, 8.0, 22.0, 1.0)
		KA.kor_at(pj, ID, wc + d * 4.0 + Vector3.UP, 70, 1.0, {"yon": d + Vector3.UP * 0.15, "ac": 14.0, "v0": 10.0, "v1": 24.0, "ya": 2.0, "boy": 0.26, "gy": -4.0, "ani": 0.5})
		Sfx.play("wind", from, 0.7)
		Sfx.play("fire", wc, 0.5)
		pj.shake(0.7)
		pj.every(0.8, 0.05, func(i, k):
			var front = 3.0 + k * 14.0
			var c2 = cw.get_ref()
			if c2 != null and pj.live(c2) and i % 4 == 1:
				Combat.hit_zone(c2, wc - d * 0.5, d, front + 2.0, 24.0, 4.0, pj.inf(c2, ID, 0.5, {"knock": 6.0, "kind": "heavy", "element": "katon", "burn": 3.0, "hitstop": 0.02})),
			func(): KA.iz(pj, ID, pj.gp(wc + d * 8.0), Vector2(8.0, 18.0), 6.0, d)))


## Fūton: Gamayu Endan: esmer yağ topağı önden gider, ak rüzgâr arkadan gelen alevi burgu gibi sıkar; yağın değdiği yer yanar.
static func futon_gamayu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "futon_gamayu_endan"
	pj.busy(c, 1.3)
	var d = pj.fwd(c, t)
	var pr = pj.shot(c, KA.agiz(pj, c), d, 30.0, KA.kur(ID, "yag", 1.1, {"dogus": 0.1}), pj.inf(c, ID, 0.1, {"element": "katon"}), null, false, 0.7, func(p, _h):
		KA.koy(pj, KA.kur(ID, "gol", 1.6, {"omur": 0.8, "sonme": 0.6, "dogus": 0.15, "isi": -0.35}), KatonLib.floor_at(p), _yon()))
	pr.radius = maxf(0.5, 1.0)
	pj.after(0.4, func():
		if not pj.live(c):
			return
		var mo = KA.agiz(pj, c)
		var yer = Vector3(mo.x, c.global_position.y, mo.z) + d * 0.2
		KA.koy(pj, KA.kur(ID, "sel", 1.0, {"boy": Vector3(1, KA.agiz_boy(pj, c, mo), 1), "hale": 10.0, "hale_guc": 0.12, "hale_yer": Vector3(0, 3, -20)}), yer, d)
		KA.koy(pj, KA.kur(ID, "ruzgar", 1.0, {"boy": Vector3(1, KA.agiz_boy(pj, c, mo), 1)}), yer, d)
		KA.isik(pj, mo + d * 6.0, 6.0, 16.0, 1.3)
		KA.isik(pj, mo + d * 20.0 + Vector3.UP * 2.0, 10.0, 30.0, 1.6)
		KA.kor_at(pj, ID, mo + d * 14.0, 90, 1.3, {"yon": d + Vector3.UP * 0.25, "ac": 24.0, "v0": 8.0, "v1": 22.0, "boy": 0.34, "gy": -7.0, "ani": 0.4, "kutu": Vector3(1.5, 1.5, 1.5) + d.abs() * 8.0})
		# --- oynanış (eski kayıttan birebir)
		pj.after(0.45, func():
			KA.isik(pj, mo + d * 31.0 + Vector3.UP, 9.0, 24.0, 0.8)
			Combat.hit_zone(c, c.global_position, d, 32.0, 20.0, 4.0 * 1.5, pj.inf(c, ID, 3.0, {"knock": 8.0, "kind": "heavy", "element": "katon", "burn": 3.0, "dir": d})))
		for k in 4:
			var gy: Vector3 = c.global_position + d * (8.0 + k * 6.0)
			GroundFX.add(gy, "burning", 5.0, 5.0, c)
			pj.after(0.15 + k * 0.1, func():
				KA.yer_atesi(pj, ID, "gol", gy + d.cross(Vector3.UP) * (1.5 if k % 2 else -1.5), 3.5, 5.0)
				KA.iz(pj, ID, gy, Vector2(8.0, 8.0), 7.0, d))
		pj.shake(1.4))
	Sfx.play("fire", c.global_position, 0.4)


## Senpō: Goemon: omuzlarda Fukasaku ile Shima. Yağ çağıranın, rüzgâr Fukasaku'nun, ateş Shima'nın ağzından; üçü kabaran kaynar yağ seli olur.
static func goemon(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "senpo_goemon"
	pj.busy(c, 1.6)
	var d = pj.fwd(c, t)
	var elders = [KURBAGA.tak(pj, c, "fukasaku", "ufle"), KURBAGA.tak(pj, c, "shima", "ufle")]
	for e in elders:
		if e != null:
			KU.bulut(pj, "hayvan", e.global_position, randf() * TAU, 0.22, Color(0.97, 0.96, 0.94), Color(0.68, 0.67, 0.76), false)
	pj.after(0.5, func():
		if not pj.live(c):
			return
		var o = KA.agiz(pj, c) + d * 0.12
		var side = d.cross(Vector3.UP).normalized()
		var fu: Vector3 = elders[0].agiz() if is_instance_valid(elders[0]) else o - side * 0.3
		var sh: Vector3 = elders[1].agiz() if is_instance_valid(elders[1]) else o + side * 0.3
		var hd: Vector3 = c.global_position + d * 15.0
		_akim(pj, ID, "yag", o, hd + Vector3.UP * 0.5, 1.0, 0.9)
		_akim(pj, ID, "ruzgar", fu, hd - side * 1.8 + Vector3.UP * 1.3, 1.35, 0.9)
		_akim(pj, ID, "mizrak", sh, hd + side * 1.3 + Vector3.UP * 2.3, 1.5, 0.9)
		KA.isik(pj, sh + d * 2.0, 4.0, 10.0, 1.0)
		for ad in ["dalga", "damar"]:
			var w = KA.kur(ID, ad, 1.0, {"omur": 0.9, "sonme": 0.35} if ad == "dalga" else {"omur": 0.9, "sonme": 0.35, "hale": 8.0, "hale_guc": 0.1, "hale_yer": Vector3(0, 3, 0)})
			KA.koy(pj, w, pj.gp(c.global_position + d * 6.0), d)
			w.mi.scale.y = 0.08
			w.create_tween().tween_property(w.mi, "scale:y", 1.0, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			var b0: Vector3 = c.global_position
			w.tik = func(q, _dt: float) -> void:
				q.global_position = pj.gp(b0 + d * (6.0 + 27.0 * minf(1.0, q.t / 0.85)))
			if ad == "damar":
				var l = KatonGokakyu.isik_kur(6.0, 20.0)
				l.position = Vector3(0, 4, 0)
				w.add_child(l)
				l.create_tween().tween_property(l, "guc", 0.0, 0.4).set_delay(0.9)
		for k in 4:
			pj.after(0.2 + k * 0.18, func(): KA.iz(pj, ID, c.global_position + d * (7.0 + k * 7.0), Vector2(11.0, 9.0), 8.0, d, 0.8))
		pj.after(0.35, func(): KA.yer_atesi(pj, ID, "gol", c.global_position + d * 16.0, 7.0, 5.0))
		# --- oynanış (eski kayıttan birebir; yağ gölü içindekini yavaşlatır)
		var gol: Vector3 = pj.gp(c.global_position + d * 16.0)
		pj.every(5.0, 0.15, func(i, _k):
			if i % 3 == 0:
				for e in pj.enemies_near(c, gol, 7.0):
					pj.st(e, "slow", 1.0), Callable())
		GroundFX.add(c.global_position + d * 16.0, "burning", 7.0, 5.0, c)
		Combat.hit_zone(c, c.global_position, d, 34.0, 24.0, 5.0, pj.inf(c, ID, 1.8, {"knock": 14.0, "kind": "heavy", "element": "katon", "burn": 5.0}))
		Sfx.play("fire", c.global_position, 0.5)
		Sfx.play("water", c.global_position, 0.7))
	pj.after(1.8, func():
		for e in elders:
			if is_instance_valid(e):
				KU.bulut(pj, "hayvan", e.global_position, randf() * TAU, 0.2, Color(0.97, 0.96, 0.94), Color(0.68, 0.67, 0.76), false)
				e.git())


## Senpō: Gokashin'ensen: öne açılıp ucu göğe kıvrılan beş dev ak-sarı taç yaprağı.
static func gokashin(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "senpo_gokashin_ensen"
	pj.busy(c, 1.2)
	var d = pj.fwd(c, t)
	KA.isik(pj, KA.agiz(pj, c), 3.0, 6.0, 0.45)
	KA.kor_at(pj, ID, KatonLib.floor_at(c.global_position), 24, 0.5, {"yon": Vector3.UP, "ac": 20.0, "v0": 2.5, "v1": 4.0, "ya": 1.4, "boy": 0.14, "gy": 2.0, "ani": 0.2})
	pj.after(0.35, func():
		if not pj.live(c):
			return
		var mo = KA.agiz(pj, c)
		for k in [0, -1, 1, -2, 2]:
			var dk = d.rotated(Vector3.UP, deg_to_rad(k * 16.0 * 1.15))
			pj.after(0.03 * absf(k) + 0.001, func():
				KA.koy(pj, KA.kur(ID, "yaprak", 1.0, {"boy": Vector3(1, 0.9, 1), "hale": 9.0, "hale_guc": 0.12, "hale_yer": Vector3(0, 5, -12)} if k == 0 else {"boy": Vector3(1, 0.9, 1)}), Vector3(mo.x, mo.y - 1.15, mo.z), dk)
				KA.iz(pj, ID, pj.gp(Vector3(mo.x, c.global_position.y, mo.z) + dk * 11.0), Vector2(4.5, 13.0), 5.0, dk))
		KA.isik(pj, c.global_position + d * 10.0 + Vector3.UP * 5.0, 9.0, 34.0, 1.4)
		KA.kor_at(pj, ID, c.global_position + d * 14.0 + Vector3.UP * 4.0, 80, 1.6, {"yon": Vector3.UP, "ac": 35.0, "v0": 3.0, "v1": 9.0, "boy": 0.34, "gy": -2.0, "kutu": Vector3(6, 2, 6), "ani": 0.4})
		# --- oynanış (eski kayıttan birebir)
		Combat.hit_zone(c, c.global_position, d, 18.0, 75.0, 4.0, pj.inf(c, ID, 2.4, {"knock": 14.0, "launch": 4.0, "kind": "heavy", "element": "katon", "burn": 5.0}))
		pj.shake(0.9))
	Sfx.play("fire", c.global_position, 0.5)


## Uchiha Kaenjin: kare çizip göğe dümdüz yükselen, arkası görünen kan kızılı perde. Mermi ve düşman dışarıda kalır.
static func kaenjin(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "uchiha_kaenjin"
	LazyFx.g("KatonFXC")._eyes(pj, c, 2.0)
	var r = 4.6
	var H = 13.0
	var DUR = 7.0
	pj.busy(c, 1.0)
	pj.anim(c, "cast", 1.4)
	var el = KA.kur(ID, "yan", 0.16)
	KA.koy(pj, el, Jutsu._hand(c))
	Sfx.play("fire", c.global_position, 1.4, 0.5)
	pj.after(0.45, func():
		if not is_instance_valid(c):
			return
		pj.anim(c, "crouch", 2.0)
		var center = pj.gp(c.global_position)
		GroundFX.add(center, "cracked", r * 0.8 * 0.6, 5.0)
		KA.iz(pj, ID, center, Vector2.ONE * r * 2.5, DUR + 2.0, Vector3.FORWARD, 0.6)
		pj.shake(0.45)
		Sfx.play("fire", center, 0.6)
		var parcalar := []
		for k in 4:
			var yon = Vector3.FORWARD.rotated(Vector3.UP, k * PI * 0.5)
			for ad in ["dip", "perde"]:
				var p = KA.kur(ID, ad, 1.0, {"omur": DUR, "sonme": 0.7, "hiz": randf_range(0.92, 1.08)})
				p.t = randf() * 1.5
				p.omur += p.t
				KA.koy(pj, p, center + yon * r, yon)
				parcalar.append(p)
				if ad == "perde":
					p.mi.scale.y = 0.02
					p.create_tween().tween_property(p.mi, "scale:y", 1.0, 0.4).set_delay(k * 0.04).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
					p.tik = func(q, _dt: float) -> void:   # kameranın hemen önüne düşen perde aralanır (içerisi görünür)
						var cam = pj.get_viewport().get_camera_3d()
						if cam and q.t < q.omur:
							var v: Vector3 = cam.global_position - center
							if v.dot(yon) > r - 1.0 and absf(v.dot(yon.cross(Vector3.UP))) < r + 4.0:
								q.ver("yirt", 0.5)
		var light = KatonGokakyu.isik_kur(4.0, r * 3.0, DUR + 0.6)
		light.light_color = Color(1.0, 0.18, 0.08)
		KatonLib.put(pj, light, center + Vector3.UP * 3.0)
		# --- oynanış (eski kayıttan birebir)
		pj.every(DUR, 0.1, func(i, _k):
			if i % 5 == 0:
				KA.kor_at(pj, ID, center + Vector3.UP * H * 0.45, 10, 1.6, {"yon": Vector3.UP, "ac": 15.0, "v0": 2.0, "v1": 5.0, "boy": 0.2, "gy": 1.0, "kutu": Vector3(r, H * 0.35, r), "ani": 0.2})
			for n in pj.get_tree().current_scene.get_children():
				if n is Projectile and not n.dead and n.shooter != c and Combat.hostile(c, n.shooter):
					var v = n.global_position - center
					var hd = maxf(absf(v.x), absf(v.z))   # kare perde
					if hd > r - 1.2 and hd < r + 1.2 and v.y < H + 1.0:
						KA.koy(pj, KA.kur(ID, "yan", 0.5), n.global_position, -n.vel)
						n.block()
			for e in pj.enemies_near(c, center, (r + 1.3) * 1.42):
				var v = e.global_position - center
				v.y = 0.0
				if maxf(absf(v.x), absf(v.z)) > r + 1.3:
					continue   # kare perdenin dışında
				if v.length() < 0.1:
					v = Vector3.FORWARD
				pj.hit(c, e.global_position + Vector3.UP, 0.8, pj.inf(c, ID, 0.25, {"knock": 14.0, "launch": 3.0, "kind": "heavy", "element": "katon", "burn": 3.0, "dir": v.normalized()}))
				var vn = v.normalized()
				var out_d = (r + 2.2) / maxf(absf(vn.x), absf(vn.z))
				e.global_position = pj.gp(center + vn * out_d)
				KA.koy(pj, KA.kur(ID, "yan", 1.0), center + vn * (r / maxf(absf(vn.x), absf(vn.z))) + Vector3.UP * 1.2, vn)
		, func():
			for p in parcalar:
				if is_instance_valid(p):
					p.bitir(0.6)))


## Uchiha Ryū: Higasa no Mai: kılıçtan kopan, ilerledikçe açılan keskin güneş yayı.
static func higasa(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "uchiha_ryu_higasa_no_mai"
	var tg = Jutsu._tg(c, t, 24.0)
	var d = MsArts._turn(c, MsArts._aim_fn(c, tg, 12.0).call())
	pj.busy(c, 0.85)
	MsArts._anim(c, "slash_a", 1.5)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		var kl = KA.kur(ID, "kilic", 1.0, {"omur": 0.5, "sonme": 0.2, "dogus": 0.12})
		ba.add_child(kl)
		kl.rotation.y = PI   # kılıç elde +Z boyunca uzanır
		pj.free_after(0.8, ba)
	KA.isik(pj, c.global_position + Vector3.UP * 1.2 + d * 0.5, 3.0, 6.0, 0.4)
	Sfx.play("fire", c.global_position, 1.3)
	MsArts._later(0.22, func():
		if not MsArts._alive(c):
			return
		var from = c.global_position + Vector3.UP * 1.1 + d * 1.0
		var yay = KA.kur(ID, "yay", 1.0, {"hale": 3.4, "hale_guc": 0.12})
		KA.koy(pj, yay, from, d)
		yay.rotate_object_local(Vector3.BACK, -0.18)
		var b0: Basis = yay.global_basis
		var isi = KatonGokakyu.isik_kur(5.0, 14.0)
		yay.add_child(isi)
		# --- oynanış (eski kayıttan birebir)
		var inf = MsArts._inf(c, ID, 1.0, {"knock": 7.0, "kind": "heavy", "element": "katon", "burn": 4.0, "dir": d})
		var hit: Array = []
		var tw = MsArts._tw()
		var yay_kutu := [yay]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		tw.tween_method(func(x: float):
			var yay_can = VFX.canli(yay_kutu)
			var R = 1.6 + x * 5.5   # hale ilerledikçe açılır
			var pos = from + d * x * 20.0
			if is_instance_valid(yay_can):
				yay_can.global_transform = Transform3D(b0.scaled(Vector3.ONE * R / 4.0), pos)
				if x > 0.7 and yay_can.omur < 0.0:
					yay_can.bitir(0.2)
			if MsArts._alive(c):
				for f in Combat.hit_sphere(c, pos + d * R * 0.5, R * 0.75, inf, hit):
					hit.append(f)
					var cp = MsArts._chest(f)
					KA.kor_at(pj, ID, cp, 24, 0.7, {"yon": d + Vector3.UP * 0.4, "ac": 40.0, "v0": 4.0, "v1": 10.0, "boy": 0.2, "gy": -6.0})
					KA.isik(pj, cp, 4.0, 6.0, 0.3), 0.0, 1.0, 0.55)
		tw.tween_callback(func():
			if is_instance_valid(yay):
				yay.queue_free())
		Sfx.play("whoosh", from, 0.8))
