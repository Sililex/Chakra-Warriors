extends RefCounted
## Suiton grup 2: Suidanha, Mizurappa, Suigadan, Daikōdan, Bakusui Shōha. Görünen su, köpük, damla ve ıslaklık Blender'dan
## (plan/blender/suiton/grup2.py; su boyası plan/blender/suiton/madde.py + shaders/suiton). Kare dizisi oynatıcısı katon_alev.gd;
## hasar, süre, menzil, mermi satırları eski kayıtlarla birebir.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const G1 = preload("res://scripts/combat/fx/suiton_g1.gd")


static func _yon(n: Node3D, d: Vector3, uz := 1.0) -> void:
	var y := d.normalized()
	var b := Basis.looking_at(y, Vector3.UP if absf(y.y) < 0.98 else Vector3.RIGHT)
	b.z *= uz
	n.global_basis = b


# ================================================================ Suidanha
## Ağızdan iğne incesi basınçlı su jeti; 0,8 sn'de soldan sağa savrulur, önündekini biçer; yerde ince ıslak yarıklar kalır.
static func suidanha(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_suidanha"
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 22.0)
	var d = pj.fwd(c, tt)
	var cut: Array = []   # jet savrulurken her hedefi bir kez keser
	var mo0 := G1._agiz(pj, c)
	KA.koy(pj, KA.kur(ID, "agiz"), mo0, d)
	var beam := Node3D.new()
	KatonLib.put(pj, beam, mo0)
	var jet := KA.kur(ID, "jet", 1.0, {"dogus": 0.08})
	var uc := KA.kur(ID, "uc", 1.0, {"dogus": 0.12})
	beam.add_child(jet)
	beam.add_child(uc)
	_yon(beam, d.rotated(Vector3.UP, -0.5))
	var cw = weakref(c)
	var beam_kutu := [beam]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(0.8, 1.0 / 30.0, func(i, k):
		var beam_can = VFX.canli(beam_kutu)
		var cc: Node3D = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var dd = d.rotated(Vector3.UP, lerpf(-0.5, 0.5, k))
		var from := G1._agiz(pj, cc)
		var end = from + dd * 20.0
		if is_instance_valid(beam_can):
			beam_can.global_position = from
			_yon(beam_can, dd)
		if i % 3 == 0:
			KA.kor_at(pj, ID, end, 8, 0.6, {"yon": Vector3.UP - dd * 0.4, "ac": 60.0, "v0": 2.0, "v1": 5.0, "boy": 0.22, "gy": -12.0})
		if i % 4 == 0:
			KA.iz(pj, ID, pj.gp(from + dd * randf_range(13.0, 17.0)), Vector2(0.7, 2.8), 4.0, dd.cross(Vector3.UP))
			cut.append_array(Combat.hit_zone(cc, cc.global_position, dd, 20.0, 5.0, 3.0, pj.inf(cc, "suiton_suidanha", 0.68, {"knock": 3.0, "kind": "heavy", "element": "suiton", "bleed": 3.0}), cut)), func():
		var beam_can = VFX.canli(beam_kutu)
		if is_instance_valid(beam_can):
			jet.bitir(0.15)
			uc.bitir(0.2)
			beam_can.get_tree().create_timer(0.3).timeout.connect(beam_can.queue_free))
	Sfx.play("water", c.global_position, 1.2)


# ================================================================ Mizurappa
## Ağızdan çıkan turkuaz su borazanı yere vurur; vurduğu yerdeki sivri taç 1 sn'de 16 m ileri koşar, önündekini savurur.
static func mizurappa(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_mizurappa"
	pj.busy(c, 1.0)
	var d = pj.fwd(c, t)
	var from := G1._agiz(pj, c)
	KA.kor_at(pj, ID, from + d * 0.5, 20, 0.35, {"yon": d, "ac": 20.0, "v0": 8.0, "v1": 14.0, "boy": 0.24, "gy": -8.0})
	_trumpet(pj, c, pj.gp(c.global_position + d * 2.0), d, 7.0, 16.0, pj.inf(c, "suiton_mizurappa", 0.9, {"knock": 14.0, "kind": "heavy", "element": "suiton", "dir": d}))
	pj.shake(0.4)
	Sfx.play("water", c.global_position, 0.8)


## Eski su dalgası oynanışı aynen: 1 sn'de start → start + d*dist, her karede hit_sphere(p + UP, w*0.5) (vurulan bir kez)
static func _trumpet(pj, c: Node3D, start: Vector3, d: Vector3, w: float, dist: float, info: Dictionary) -> void:
	const ID := "suiton_mizurappa"
	Sfx.play("water", start)
	var hit_list = []
	var tepe := KA.kur(ID, "tepe", w / 7.0, {"omur": 1.0, "sonme": 0.3, "dogus": 0.15})
	KA.koy(pj, tepe, start, d)
	var boru := KA.kur(ID, "boru", 1.0, {"omur": 1.0, "sonme": 0.25, "dogus": 0.12})
	KatonLib.put(pj, boru, G1._agiz(pj, c))
	var cw = weakref(c)
	var stt = {"i": 0}
	var tw = tepe.create_tween()
	var boru_kutu := [boru]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var tepe_kutu := [tepe]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	tw.tween_method(func(k: float):
		var boru_can = VFX.canli(boru_kutu)
		var tepe_can = VFX.canli(tepe_kutu)
		stt["i"] += 1
		var p = start + d * k * dist
		var pg = KatonLib.floor_at(p)
		if is_instance_valid(tepe_can):
			tepe_can.global_position = pg
		var cc: Node3D = cw.get_ref()
		if is_instance_valid(boru_can) and cc != null:
			var mo := G1._agiz(pj, cc)
			var hd: Vector3 = pg + Vector3.UP * 0.6 - d * 0.8 - mo
			boru_can.global_position = mo
			_yon(boru_can, hd, hd.length() / 8.0)
		if stt["i"] % 6 == 0:
			KA.iz(pj, ID, pg - d * 1.2, Vector2(w * 0.7, w * 0.9), 2.5, d)
		if cc != null:
			hit_list.append_array(Combat.hit_sphere(cc, p + Vector3.UP, w * 0.5, info, hit_list)), 0.0, 1.0, 1.0)


# ================================================================ Suigadan
## Hedefin çevresinde altı yerde dönen kuyu açılır; her birinden burgulu su dişi fırlayıp ortada buluşur, su çiçeği açılır.
static func suigadan(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_suigadan"
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 0.8)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 8.0)
	for k in 6:
		var a = k * TAU / 6.0
		var q = at + Vector3(cos(a), 0, sin(a)) * 3.0
		KA.koy(pj, KA.kur(ID, "kuyu"), pj.gp(q), Vector3(cos(a), 0, sin(a)))
		pj.after(0.2 + k * 0.03, func(): _dis(pj, q, at + Vector3.UP))
	pj.after(0.45, func():
		KA.koy(pj, KA.kur(ID, "cicek"), at + Vector3.UP, Vector3.FORWARD)
		KA.kor_at(pj, ID, at + Vector3.UP, 40, 0.8, {"yon": Vector3.UP, "ac": 180.0, "v0": 4.0, "v1": 9.0, "ya": 0.4, "boy": 0.26, "gy": -12.0})
		KA.iz(pj, ID, at, Vector2.ONE * 6.0, 4.0)
		pj.hit(c, at + Vector3.UP, 2.4, pj.inf(c, "suiton_suigadan", 1.5, {"knock": 6.0, "launch": 6.0, "kind": "heavy", "element": "suiton", "bleed": 2.0})))
	Sfx.play("water", at, 0.8)


static func _dis(pj, q: Vector3, goal: Vector3) -> void:
	const ID := "suiton_suigadan"
	var g = pj.gp(q)
	var dir = (goal - g).normalized()
	var piv := KA.kur(ID, "dis", 1.0, {"dogus": 0.06})
	KA.koy(pj, piv, g - dir * 0.6, dir)
	var tw = piv.create_tween()
	tw.tween_property(piv, "global_position", goal - dir * 2.0, 0.25).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	tw.tween_callback(piv.queue_free)
	KA.kor_at(pj, ID, g, 14, 0.6, {"yon": Vector3.UP + dir * 0.4, "ac": 30.0, "v0": 3.0, "v1": 6.5, "ya": 0.3, "boy": 0.22, "gy": -12.0})


# ================================================================ Daikōdan
## Yumrukların önünde toplanan su, ağzı açık dev köpekbalığı olur; yoldaki düşman mermilerini yutup büyür ve güçlenir,
## hedefe kapanınca dişler birbirine çarpar, su dört yana patlar.
static func daikodan(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_daikodan_no_jutsu"
	var d0 = pj.fwd(c, t)
	KA.koy(pj, KA.kur(ID, "rahim"), c.global_position + Vector3.UP * 0.1 + d0 * 0.2, d0)
	var d = Jutsu._aim(c, t)
	var shark := Node3D.new()
	var govde := KA.kur(ID, "kopek", 1.0, {"dogus": 0.15})
	var dis := KA.kur(ID, "dis", 1.0, {"dogus": 0.15})
	shark.add_child(govde)
	shark.add_child(dis)
	shark.add_child(KA.kor(ID, 40, 0.6, {"bir": false, "yon": Vector3(0, 0.3, 1), "ac": 40.0, "v0": 2.0, "v1": 5.0, "ya": 1.0, "boy": 0.32, "gy": -9.0}))
	var pr = pj.shot(c, c.global_position + Vector3.UP * 1.6 + d * 2.0, d, 20.0, shark, pj.inf(c, "suiton_daikodan_no_jutsu", 1.8, {"knock": 18.0, "launch": 4.0, "kind": "heavy"}), pj.tg(c, t, 40.0), false, 3.0, func(pos, _tg):
		KA.koy(pj, KA.kur(ID, "isirma"), pos, d)
		KA.kor_at(pj, ID, pos, 90, 1.1, {"yon": Vector3.UP, "ac": 100.0, "v0": 5.0, "v1": 11.0, "ya": 1.6, "boy": 0.4, "gy": -12.0})
		if G1._yerde(pos, 4.0):
			KA.iz(pj, ID, pos, Vector2.ONE * 12.0, 6.0, d))
	pr.radius = 1.8
	var cw = weakref(c)
	pr.on_tick = func(p, _dt):
		var cc: Node3D = cw.get_ref()
		if cc == null:
			return
		for n in pj.get_tree().current_scene.get_children():
			if n is Projectile and n != p and not n.dead and Combat.hostile(cc, n.shooter) and n.global_position.distance_to(p.global_position) < 3.5:
				var np: Vector3 = n.global_position
				n.queue_free()
				shark.scale *= 1.15
				p.info["dmg"] = float(p.info["dmg"]) * 1.2
				KA.koy(pj, KA.kur(ID, "yut", shark.scale.x), np, (p.global_position - np).normalized())
				pj.chakra_gain(cc, 6.0)
	Sfx.play("water", c.global_position, 0.6)


# ================================================================ Bakusui Shōha
## Ağızdan öne-aşağı kalın sel boşalır, düştüğü yerde kubbe kabarır, çevreyi ışınsal çizgili deniz kaplar; 6 sn kabarıp iner,
## içindekileri yavaşlatır.
static func bakusui(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_bakusui_shoha"
	pj.busy(c, 1.6)
	var d = pj.fwd(c, t)
	pj.after(0.3, func():
		var lake_c = pj.gp(c.global_position + d * 10.0)
		var fall_at = pj.gp(c.global_position + d * 3.2)
		var mo := G1._agiz(pj, c)
		KA.koy(pj, KA.kur(ID, "selale", 1.0, {"boy": Vector3(1, clampf((mo.y - fall_at.y) / 1.6, 0.6, 2.5), 1)}), mo, d)
		var dag := KA.kur(ID, "dag")
		KA.koy(pj, dag, fall_at, d)
		pj.after(0.5, func():   # deniz sayaçla bitmez: savaş suyu kuruyana / buharlaşana dek durur (CLAUDE.md 26)
			var dz := KA.koy(pj, KA.kur(ID, "deniz", 1.1, {"dogus": 0.6}), pj.gp(c.global_position + d * 8.0) + Vector3.UP * 0.05, d)
			SavasSuyu.bas(pj.gp(c.global_position + d * 8.0), 420.0 * Combat.yogurma(c), dz))
		KA.kor_at(pj, ID, fall_at + Vector3.UP * 2.0, 120, 1.4, {"yon": Vector3.UP, "ac": 75.0, "v0": 5.0, "v1": 12.0, "ya": 2.5, "boy": 0.42, "gy": -12.0, "ani": 0.5})
		var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pj.every(1.2, 0.2, func(_i, _k):
			var c_can: Node3D = VFX.canli(c_kutu)
			if not is_instance_valid(c_can):   # atan bu arada öldü / silindi
				return
			Combat.hit_zone(c_can, c_can.global_position, d, 22.0, 35.0, 4.0, pj.inf(c_can, "suiton_bakusui_shoha", 0.35, {"knock": 14.0, "kind": "heavy", "element": "suiton", "dir": d})), Callable())
		var c_kutu2 := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pj.every(7.0, 0.5, func(i, _k):
			var c_can: Node3D = VFX.canli(c_kutu2)
			if not is_instance_valid(c_can):
				return
			for e in pj.enemies_near(c_can, pj.gp(c_can.global_position + d * 10.0), 14.0):
				pj.st(e, "slow", 0.8)
			if i < 12 and i % 2 == 1:   # denizde kabarıp köpürerek inen tümsek
				var q = lake_c + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).normalized() * randf_range(1.0, 10.0)
				KA.koy(pj, KA.kur(ID, "kabarma", randf_range(0.8, 1.2)), pj.gp(q), Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU)), Callable())
		KA.iz(pj, ID, lake_c, Vector2.ONE * 26.0, 8.0)
		pj.shake(1.0))
	Sfx.play("water", c.global_position, 0.3)
