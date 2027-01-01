extends RefCounted
## Suiton grup 3: Suishōha, Suihachi, Hahonryū, Suidan no Jutsu, Mizudeppō. Görünen su, köpük, damla ve ıslaklık Blender'dan
## (plan/blender/suiton/grup3.py; boya plan/blender/suiton/madde.py + shaders/suiton). Kare dizisi oynatıcısı katon_alev.gd;
## hasar, süre, menzil, mermi satırları eski kayıtlarla birebir.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const G1 = preload("res://scripts/combat/fx/suiton_g1.gd")


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


# ================================================================ Suishōha
## Ağızdan yere dökülen su yapanın çevresinde dik şeritler hâlinde döner; üç halka 4 / 8 / 12 m'ye açılıp yükselir, içindekileri savurur.
static func suishoha(pj, c: Node3D, _t: Node3D) -> void:
	const ID := "suiton_suishoha"
	pj.busy(c, 1.2)
	var at = pj.gp(c.global_position)
	var f := _duz(c.face_dir())
	KA.koy(pj, KA.kur(ID, "dokum"), G1._agiz(pj, c), f)
	KA.koy(pj, KA.kur(ID, "girdap"), at, f)
	KA.kor_at(pj, ID, at + Vector3.UP * 0.6, 70, 1.0, {"yon": Vector3.UP, "ac": 80.0, "v0": 3.0, "v1": 7.0, "ya": 6.0, "boy": 0.35, "gy": -10.0})
	Sfx.play("water", at, 0.6)
	for k in 3:
		pj.after(0.25 + k * 0.18, func():
			var r = 4.0 + k * 4.0
			for e in pj.enemies_near(c, at, r + 1.0):
				if pj.live(e):
					var v = e.global_position - at
					v.y = 0
					pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.4, pj.inf(c, "suiton_suishoha", 0.5, {"knock": 12.0, "launch": 4.0, "kind": "heavy", "element": "suiton", "dir": v.normalized()})))
	pj.after(0.9, func(): KA.iz(pj, ID, at, Vector2.ONE * 22.0, 5.0, f))
	var mo = pj._mouth_pos(c)
	LazyFx.g("SuitonFXD")._jet(pj, c, mo, Vector3.DOWN + c.face_dir() * 0.3, 18.0, 0.8, pj.inf(c, "suiton_suishoha", 0.2, {"element": "suiton"}), null, 0.3)
	pj.shake(0.8)


# ================================================================ Suihachi
## Hedefin dibinden koyu deniz suyu dalga eli kalkar, parmakları hedefin üstüne kapanır; 2 sn sıkar (bağlar, yarım sn'de bir vurur),
## sonra çöküp yere yayılır.
static func suihachi(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_suihachi"
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 20.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 9.0)
	var f := _duz(at - c.global_position)
	KA.koy(pj, KA.kur(ID, "kalk"), at, f)
	KA.kor_at(pj, ID, at + Vector3.UP * 0.5, 50, 0.9, {"yon": Vector3.UP, "ac": 60.0, "v0": 3.0, "v1": 7.0, "ya": 2.5, "boy": 0.4, "gy": -10.0})
	pj.after(0.6, func():
		for e in pj.enemies_near(c, at, 2.6):
			if pj.live(e) and e.has_method("apply_status"):
				e.apply_status("bind", 2.0)
		pj.every(2.0, 0.5, func(_i, _k):
			for e in pj.enemies_near(c, at, 2.6):
				if pj.live(e):
					pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c, "suiton_suihachi", 0.3, {"knock": 0.0, "kind": "light", "element": "suiton"})), func():
			KA.koy(pj, KA.kur(ID, "birak"), at, f)
			KA.kor_at(pj, ID, at + Vector3.UP * 2.0, 70, 1.0, {"yon": Vector3.UP, "ac": 110.0, "v0": 2.0, "v1": 6.0, "ya": 2.0, "boy": 0.4, "gy": -10.0})
			pj.after(0.3, func(): KA.iz(pj, ID, at, Vector2.ONE * 12.0, 6.0, f))))
	pj.after(0.7, func(): KA.koy(pj, KA.kur(ID, "sik", 1.0, {"omur": 1.9}), at, f))
	Sfx.play("water", at, 0.8)


# ================================================================ Hahonryū
## Avuçta dönen küçük girdap 0,25 sn'de burgulu akıntıya dönüşüp fırlar (deler geçer); çarptığı yerde sarmal savrulan su.
static func hahonryu(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_hahonryu"
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 24.0)
	var from = pj.hand_pos(c, true)
	KA.koy(pj, KA.kur(ID, "avuc"), from, pj.aim_at(c, tt, from))
	pj.after(0.25, func():
		if not pj.live(c):
			return
		var dir = pj.aim_at(c, tt, from)
		var bas := Node3D.new()
		bas.add_child(KA.kur(ID, "burgu", 1.0, {"dogus": 0.08}))
		bas.add_child(KA.kor(ID, 34, 0.45, {"bir": false, "yon": Vector3(0, 0.2, 1), "ac": 30.0, "v0": 1.5, "v1": 4.5, "ya": 0.6, "boy": 0.3, "gy": -6.0}))
		var pr = pj.shot(c, from, dir, 34.0, bas, pj.inf(c, "suiton_hahonryu", 1.3, {"knock": 14.0, "kind": "heavy", "element": "suiton"}), null, true, 1.0, func(p, _h):
			KA.koy(pj, KA.kur(ID, "patla"), p, dir)
			KA.kor_at(pj, ID, p, 60, 0.9, {"yon": dir + Vector3.UP * 0.4, "ac": 90.0, "v0": 5.0, "v1": 11.0, "ya": 1.0, "boy": 0.32, "gy": -12.0})
			if G1._yerde(p, 2.5):
				KA.iz(pj, ID, p, Vector2(4.0, 7.0), 5.0, _duz(dir)))
		pr.radius = 0.9)
	Sfx.play("water", from, 1.0)


# ================================================================ Suidan no Jutsu
## Ağızdan fışkıran, ucu kalın geriye incelen beyaz su sivrisi; vurduğu yerde sivri taçlı sıçrama.
static func suidan(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_suidan_no_jutsu"
	pj.busy(c, 0.5)
	var from := G1._agiz(pj, c)
	KA.koy(pj, KA.kur(ID, "agiz"), from, c.face_dir())
	var look = func(_s: float) -> Node3D:
		var core = Node3D.new()
		core.add_child(KA.kur(ID, "sivri", 1.0, {"dogus": 0.06}))
		return core
	var launched = func(pr: Projectile, _dir: Vector3) -> void:
		pr.add_child(KA.kor(ID, 24, 0.35, {"bir": false, "yon": Vector3(0, 0.2, 1), "ac": 20.0, "v0": 1.0, "v1": 2.5, "ya": 0.3, "boy": 0.22, "gy": -4.0}))
	var impact = func(p: Vector3, dir: Vector3) -> void:
		var g = pj.gp(p)
		var yer: bool = p.y - g.y < 2.0
		KA.koy(pj, KA.kur(ID, "tac"), g if yer else p, _duz(dir))
		KA.kor_at(pj, ID, p, 50, 0.8, {"yon": Vector3(dir.x, 0.25, dir.z), "ac": 50.0, "v0": 6.0, "v1": 12.0, "ya": 0.6, "boy": 0.3, "gy": -12.0})
		if yer:
			KA.iz(pj, ID, g + _duz(dir) * 0.8, Vector2(3.0, 6.0), 5.0, _duz(dir))
	LazyFx.g("SuitonFXA")._water_bolt(pj, c, "suiton_suidan_no_jutsu", pj.tg(c, t, 24.0), from, 0.9, 30.0, 0.8, {}, 1.0, 0.16, look, launched, impact)
	Sfx.play("water", c.global_position, 1.2)


# ================================================================ Mizudeppō no Jutsu
## Parmak ucunda biriken tek berrak su tanesi, ince kuyrukla güdümlü fırlar; çarpınca küçük berrak sıçrama.
static func mizudeppo(pj, c: Node3D, t: Node3D) -> void:
	const ID := "mizudeppo_no_jutsu"
	pj.busy(c, 0.4)
	var tt = pj.tg(c, t, 24.0)
	var from = pj.hand_pos(c, true)
	var dir = pj.aim_at(c, tt, from)
	KA.koy(pj, KA.kur(ID, "parmak"), from, dir)
	var head := Node3D.new()
	head.add_child(KA.kur(ID, "tane", 1.0, {"dogus": 0.05}))
	var info = pj.inf(c, "mizudeppo_no_jutsu", 1.0, {"knock": 4.0, "kind": "heavy", "element": "suiton"})
	var pr = pj.shot(c, from, dir, 40.0, head, info, tt, false, 1.0, func(p, _h):
		KA.koy(pj, KA.kur(ID, "sicra"), p, dir)
		KA.kor_at(pj, ID, p, 26, 0.6, {"yon": -dir + Vector3.UP * 0.8, "ac": 60.0, "v0": 3.0, "v1": 7.0, "ya": 0.3, "boy": 0.2, "gy": -10.0})
		if G1._yerde(p, 1.4):
			KA.iz(pj, ID, pj.gp(p), Vector2.ONE * 1.6, 4.0))
	pr.radius = maxf(0.5, 0.2)
	pr.homing_turn = 2.0
	Sfx.play("water", c.global_position, 1.8)
