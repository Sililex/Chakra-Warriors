extends RefCounted
## Suiton grup 6: Senshokukō, Mizuame Nabara, Suirō no Jutsu, Tate Eboshi, Gōsuiwan. Görünen su, şurup, köpük, damla ve ıslaklık
## Blender'dan (plan/blender/suiton/grup6.py; boya plan/blender/suiton/madde.py + shaders/suiton). Kare dizisi oynatıcısı katon_alev.gd;
## hasar, süre, menzil, bağlama, itme, mermi yutma satırları eski kayıtlarla birebir. Gōsuiwan'da kaynakta su görünmez: yalnız kol şişer.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


# ================================================================ Senshokukō
## Yapanın önünde koyu lacivert su kabarıp 0,45 sn'de 30 m'lik dev duvara açılır: önünde zikzak beyaz köpük, tepesi yüzgeç sırası,
## önünden köpekbalıkları sıçrayıp dalar. Duvar 2,4 sn'de 30 m ilerler; değdiğini sürükler, yavaşlatır, ısırır; sonunda sele çöker.
static func senshokuko(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_senshokuko"
	var d = pj.fwd(c, t)
	var f := _duz(d)
	var root := Node3D.new()
	var R := [root]
	KA.koy(pj, root, pj.gp(c.global_position + d * 4.0), f)
	root.add_child(KA.kur(ID, "dogus"))
	pj.after(0.45, func():
		if is_instance_valid(R[0]):
			R[0].add_child(KA.kur(ID, "duvar", 1.0, {"omur": 1.95, "sonme": 0.2}))
			R[0].add_child(KA.kur(ID, "sura", 1.0, {"omur": 1.95, "sonme": 0.25})))
	pj.busy(c, 0.8)
	LazyFx.g("SuitonFXE")._slowmo(pj, 0.55, 0.35)
	var bitten = {}
	pj.every(2.4, 1.0 / 30.0, func(i, k):
		var center = pj.gp(c.global_position + d * (4.0 + k * 30.0))
		if is_instance_valid(R[0]):
			R[0].global_position = center
		if i % 12 == 6:
			KA.iz(pj, ID, center - f * 2.0, Vector2(30.0, 9.0), 5.0, f)
		if i % 9 == 4:
			KA.kor_at(pj, ID, center + Vector3.UP * 7.2, 26, 0.9, {"yon": (f + Vector3.UP * 1.3).normalized(), "ac": 35.0, "v0": 3.0, "v1": 6.0, "ya": 6.0, "boy": 0.5, "gy": -12.0})
		for e in pj.enemies_near(c, center, 15.0):
			var v = e.global_position - center
			if absf(v.dot(d)) < 5.0:
				e.global_position = pj.gp(e.global_position + d * 0.5)   # sel sürükler
				pj.st(e, "slow", 0.4)
				var key = e.get_instance_id()
				if Time.get_ticks_msec() - int(bitten.get(key, 0)) > 400:
					bitten[key] = Time.get_ticks_msec()
					pj.hit(c, e.global_position + Vector3.UP, 1.0, pj.inf(c, "suiton_senshokuko", 0.18, {"knock": 3.0, "kind": "light", "element": "suiton"})), func():
		if is_instance_valid(R[0]):
			var g = R[0].global_position
			KA.koy(pj, KA.kur(ID, "cok"), g, f)
			KA.kor_at(pj, ID, g + Vector3.UP * 3.0, 40, 1.0, {"yon": (f + Vector3.UP).normalized(), "ac": 60.0, "v0": 4.0, "v1": 8.0, "ya": 8.0, "boy": 0.5, "gy": -12.0})
			KA.iz(pj, ID, g + f * 2.0, Vector2(34.0, 12.0), 6.0, f)
			R[0].queue_free())
	pj.shake(0.8)
	Sfx.play("water", c.global_position, 0.4)


# ================================================================ Mizuame Nabara
## Ağızdan 5 m ileri yay çizen kalın şurup dökülür (0,35 sn), yere çarpıp bal rengi parlak örtü olur, 0,5 sn'de 4,5 m'ye yayılır,
## 10 sn durur; içindekiler bağlanır, ayaklarında uzayıp kopan şurup telleri.
static func mizuame_nabara(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_mizuame_nabara"
	pj.busy(c, 0.8)
	var d = pj.fwd(c, t)
	var f := _duz(d)
	var at = pj.gp(c.global_position + d * 5.0)
	KA.koy(pj, KA.kur(ID, "dok"), pj.gp(c.global_position), f)
	pj.after(0.15, func(): KA.kor_at(pj, ID, at + Vector3.UP * 0.3, 14, 0.6, {"yon": Vector3.UP, "ac": 50.0, "v0": 2.0, "v1": 4.0, "ya": 0.6, "boy": 0.35, "gy": -16.0}))
	pj.after(0.3, func():
		KA.koy(pj, KA.kur(ID, "gol"), at, f)
		pj.after(0.48, func(): KA.koy(pj, KA.kur(ID, "gol_d", 1.0, {"omur": 9.2, "sonme": 0.5}), at, f))
		KA.iz(pj, ID, at, Vector2.ONE * 9.4, 10.0, f))
	pj.every(10.0, 0.5, func(i, _k):
		for e in pj.enemies_near(c, at, 4.5):
			pj.st(e, "bind", 0.6)
			if i % 3 == 0:
				KA.koy(pj, KA.kur(ID, "tel"), pj.gp(e.global_position), _duz(e.global_position - at)), Callable())
	Sfx.play("water", at, 0.6)


# ================================================================ Suirō no Jutsu
## Hedefin dibinde beyaz su patlar, iki sarmal tel yükselip 0,3 sn'de saydam küreye kapanır (kenarı koyu mavi, içinde dönen beyaz
## çizgiler); atanın elinden küreye su teli uzanır. 5 sn bağlar, 0,5 sn'de bir basınç vurur (ağızdan hava kaçar); sonra yere yığılır.
static func suiro(js, c: Node3D, t: Node3D) -> void:
	const ID := "suiro_no_jutsu"
	var tg = js._tg(c, t, 18.0)
	if tg == null:
		if c is Player: Hud.msg("Hapsedilecek hedef yakında değil.", Color(0.8, 0.8, 0.8))
		return
	Sfx.play("water", tg.global_position)
	var g = js.gp(tg.global_position) if js.has_method("gp") else tg.global_position
	var f := _duz(tg.global_position - c.global_position)
	var s = maxf(1.0, tg.height * 1.9 / 3.4)
	KA.koy(js, KA.kur(ID, "cik", s), g, f)
	var dur = 5.0
	var T := [tg]
	var sph := KA.kur(ID, "kure", s, {"omur": dur, "sonme": 0.15})
	tg.add_child(sph)
	sph.position = Vector3(0, 1.3 * s, 0)
	sph.visible = false
	# atanın kolu: elden küreye uzanan su teli (model +Z boyunca 1 m, boyu uzatılır)
	var arm := KA.kur(ID, "kol", 1.0, {"omur": dur, "sonme": 0.15})
	KA.koy(js, arm, c.global_position, f)
	arm.visible = false
	var S := [sph, arm]
	js.get_tree().create_timer(0.28).timeout.connect(func(): if is_instance_valid(S[0]): S[0].visible = true)
	var c_k := [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
	S[1].create_tween().tween_method(func(_k: float):
		var c_g: Node3D = VFX.canli(c_k)
		if not (is_instance_valid(c_g) and is_instance_valid(S[0]) and is_instance_valid(S[1])):
			if is_instance_valid(S[1]):
				S[1].visible = false
			return
		var a = js._hand(c_g)
		var b = S[0].global_position
		var ln = a.distance_to(b) - 1.5 * s
		S[1].visible = S[0].visible and ln > 0.4 and ln < 9.0
		if S[1].visible:
			var y = (b - a).normalized()
			S[1].global_transform = Transform3D(Basis.looking_at(y, Vector3.UP if absf(y.y) < 0.98 else Vector3.RIGHT) * Basis.from_scale(Vector3(1, 1, ln)), a), 0.0, 1.0, dur)
	tg.apply_status("bind", dur)
	var inf = js._inf(c, "suiro_no_jutsu", 0.12, {"knock": 0.0, "launch": 0.0, "kind": "light", "hitstop": 0.0, "element": "suiton"})
	js._ticks(int(dur / 0.5), 0.5, func(_i):
		if is_instance_valid(T[0]) and not T[0].is_dead():
			T[0].take_hit(inf.merged({"attacker": c, "dir": Vector3.ZERO}, true))
			KA.koy(js, KA.kur(ID, "nefes", s), T[0].global_position + Vector3.UP * T[0].height * 0.85, f), func():
		var p = S[0].global_position if is_instance_valid(S[0]) else (T[0].global_position if is_instance_valid(T[0]) else g)
		var gy = js.gp(p) if js.has_method("gp") else Vector3(p.x, g.y, p.z)
		KA.koy(js, KA.kur(ID, "cok", s), gy, f)
		KA.kor_at(js, ID, gy + Vector3.UP * 1.2, 30, 0.8, {"yon": Vector3.UP, "ac": 70.0, "v0": 2.5, "v1": 5.5, "ya": 1.4, "boy": 0.35, "gy": -12.0})
		KA.iz(js, ID, gy, Vector2.ONE * 7.0 * s, 6.0, f)
		if is_instance_valid(S[1]):
			S[1].queue_free()
		if is_instance_valid(S[0]):
			S[0].queue_free())


# ================================================================ Tate Eboshi
## Sudan beyaz kabarışla 0,45 sn'de dev soluk gri-mavi yarı saydam kubbe kalkar (en 8,5, boy 9, derinlik 6 m): kenarda dışa bakan
## dikenler, tepede uzun sırt, yüzeyde beyaz kıvrık girdaplar. 6 sn önüne gelen mermiyi yutar, dayananı iter; sonra yere boşalır.
## Su kaynağı yoksa yapılamaz (oyuncu: ClanMech; AI: burada).
static func tate_eboshi(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_tate_eboshi"
	if not (c is Player) and not ClanMech.water_near(c.global_position):
		return
	var d = pj.fwd(c, t)
	d.y = 0.0
	d = d.normalized()
	var W = 8.5
	var H = 9.0
	var D = 6.0
	var root := Node3D.new()
	var R := [root]
	KA.koy(pj, root, pj.gp(c.global_position + d * 2.0), d)
	root.add_child(KA.kur(ID, "yuksel"))
	pj.after(0.44, func():
		if is_instance_valid(R[0]):
			R[0].add_child(KA.kur(ID, "kubbe", 1.0, {"omur": 5.56, "sonme": 0.12})))
	KA.kor_at(pj, ID, R[0].global_position + Vector3.UP * 4.0, 40, 1.1, {"yon": Vector3.UP, "ac": 80.0, "v0": 5.0, "v1": 10.0, "ya": 6.0, "boy": 0.5, "gy": -12.0})
	KA.iz(pj, ID, R[0].global_position, Vector2(W * 2.2, D * 2.2), 7.0, d)
	pj.shake(0.5)
	pj.every(6.0, 0.1, func(_i, _k):
		if not is_instance_valid(R[0]):
			return
		# kütleye giren düşman mermisi yutulur
		for n in pj.get_tree().current_scene.get_children():
			if n is Projectile and not n.dead and Combat.hostile(c, n.shooter):
				var v2 = n.global_position - R[0].global_position
				var lx = v2.dot(R[0].global_basis.x) / W
				var ly = v2.dot(Vector3.UP) / H
				var lz = v2.dot(-R[0].global_basis.z) / (D + 1.5)
				if ly > -0.1 and lx * lx + ly * ly + lz * lz < 1.1:
					var o = _duz(v2)
					KA.koy(pj, KA.kur(ID, "yut"), n.global_position, o)
					n.queue_free()
		# kütleye dayanan düşman dışarı itilir
		for e in pj.enemies_near(c, R[0].global_position + d * 1.5, W + 0.5):
			var v = e.global_position - R[0].global_position
			v.y = 0
			if v.dot(d) > -0.5:
				e.global_position = pj.gp(e.global_position + (d * 0.6 + v.normalized() * 0.2)))
	# çöküş: kütle yere boşalır, ıslak zemin bırakır (raitonla elektriklenebilir)
	pj.after(6.0, func():
		if not is_instance_valid(R[0]):
			return
		var g = R[0].global_position
		KA.koy(pj, KA.kur(ID, "cok"), g, d)
		KA.kor_at(pj, ID, g + Vector3.UP * 3.6, 40, 0.9, {"yon": Vector3.UP, "ac": 100.0, "v0": 4.0, "v1": 8.0, "ya": 5.0, "boy": 0.5, "gy": -12.0})
		KA.iz(pj, ID, g + d * 1.0, Vector2.ONE * W * 2.4, 6.0, d)
		R[0].queue_free()
		GroundFX.add(g + d * 1.5, "wet", W + 1.0, 10.0, c))
	Sfx.play("water", c.global_position, 0.6)


# ================================================================ Gōsuiwan
## Kanon (Suigetsu): bedendeki su sağ kola pompalanır, kol kasları anında şişer (gerçek kemik büyür); şişen kolla yıkıcı yumruk.
## Kaynakta görünen su yok: efekt yalnız kol şişmesi ve yapanın hareketi. 10 sn kol iri kalır.
static func gosuiwan(pj, c: Node3D, t: Node3D) -> void:
	var m = c.get("model")
	var ov = m.overlay if m and m.get("overlay") else null
	if c is Player:
		Buffs.add("gosuiwan", 10.0, {"melee": 1.3, "reach": 1.3, "_name": "Gōsuiwan", "_desc": "su pompalanmış kaslı kol"})
	elif c.has_method("add_buff"):
		c.add_buff("gosuiwan", 10.0, {"melee": 1.3})
	if ov:
		var tw = c.create_tween()
		tw.tween_method(func(x: float): if is_instance_valid(m): m.overlay.bulk["RightUpperArm"] = x, 1.0, 2.6, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_interval(9.4)
		tw.tween_method(func(x: float): if is_instance_valid(m): m.overlay.bulk["RightUpperArm"] = x, 2.6, 1.0, 0.3)
		tw.tween_callback(func(): if is_instance_valid(m): m.overlay.bulk.erase("RightUpperArm"))
	pj.busy(c, 0.55)
	pj.after(0.3, func():
		if not pj.live(c):
			return
		var d = pj.fwd(c, t)
		var p = c.global_position + Vector3.UP * 1.1 + d * 1.6
		pj.hit(c, p, 1.8, pj.inf(c, "suiton_gosuiwan_no_jutsu", 1.8, {"knock": 18.0, "launch": 3.0, "kind": "heavy", "hitstop": 0.1}))
		pj.shake(0.25)
		Sfx.play("punch", p, 0.7))
