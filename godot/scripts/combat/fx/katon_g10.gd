extends RefCounted
## Adı Katon olmayan ateşler 2: Kaengiri, Tenrō Kaken, Sanmai no Shinka, Rinka, Byōen Hōka, Nezumi Kedama, Sōtō Kaenken. Görünen her şey
## Blender'dan (plan/blender/katon/grup10.py); hasar, süre, menzil ve durum satırları eski kayıtlarla birebir.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const KU = preload("res://scripts/combat/fx/kuchi_fx.gd")
const MAVI := Color(0.35, 0.6, 1.0)


static func _yon() -> Vector3:
	return Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU)


static func _mavi_isik(pj: Node, yer: Vector3, guc: float, menzil: float, sn: float) -> void:
	KA.isik(pj, yer, guc, menzil, sn).light_color = MAVI


## Kaengiri: kılıçla çizilen tam çember; ince ak kesik, ardından içi boş kalan, dışa yatıp açılan sapsarı alev halkası.
static func kaengiri(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kumo_ryu_kaengiri"
	var tt = pj.tg(c, t, 8.0)
	var d = pj._jump_at(c, tt, 0.0, 14.0 if tt else 4.0)
	pj.busy(c, 0.8)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		var kl = KA.kur(ID, "kilic", 1.0, {"omur": 0.6, "sonme": 0.2, "dogus": 0.15})
		ba.add_child(kl)
		kl.rotation.y = PI   # kılıç elde +Z boyunca uzanır
		pj.free_after(0.85, ba)
	pj.after(0.25, func():
		if not pj.live(c):
			return
		pj.anim(c, "slash_b", 1.6)
		var at = c.global_position + Vector3.UP * 1.0
		var g = KatonLib.floor_at(c.global_position)
		KA.koy(pj, KA.kur(ID, "kesik"), at, d)
		KA.koy(pj, KA.kur(ID, "halka", 1.0, {"hale": 8.0, "hale_guc": 0.1, "hale_yer": Vector3(0, 1, 0)}), g, d)
		KA.isik(pj, at, 6.0, 12.0, 0.8)
		KA.kor_at(pj, ID, g + Vector3.UP * 0.6, 40, 0.9, {"yon": Vector3.UP, "ac": 70.0, "v0": 2.0, "v1": 6.0, "boy": 0.2, "gy": -4.0, "kutu": Vector3(3.5, 0.3, 3.5)})
		KA.iz(pj, ID, g, Vector2.ONE * 11.0, 5.0, d)
		# --- oynanış (eski kayıttan birebir)
		for e in pj.hit(c, at + d * 1.0, 3.0, pj.inf(c, ID, 1.4, {"knock": 10.0, "kind": "heavy", "element": "katon", "burn": 3.0})):
			if is_instance_valid(e):
				KA.kor_at(pj, ID, e.global_position + Vector3.UP, 16, 0.6, {"yon": e.global_position - at, "ac": 45.0, "v0": 3.0, "v1": 8.0, "boy": 0.18, "gy": -5.0})
		Sfx.play("fire", at, 1.0))


## Tenrō Kaken: avuçta mavi girdap, kökü mavi kalan kurt dişli alev kılıcına uzar; saplanınca sırttan üç pençe alev fışkırır.
static func tenro_kaken(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "tenro_kaken"
	var tt = pj.tg(c, t, 14.0)
	pj.busy(c, 1.6)
	if tt != null and c.has_method("face_to"):
		c.face_to(tt.global_position)
	pj.anim(c, "cast_in", 1.0)
	var hand: Node3D = pj.bone_attach(c, "RightHand")
	var fw: Vector3 = pj.fwd(c, tt)
	var el := func() -> Vector3:
		return (hand.global_position if hand != null and is_instance_valid(hand) else (c.global_position if is_instance_valid(c) else Vector3.ZERO) + Vector3.UP * 1.3) + fw * 0.35
	var izle := func(q, _dt: float) -> void:
		if is_instance_valid(c):
			q.global_position = el.call()
	var gr = KA.kur(ID, "girdap", 0.35, {"omur": 0.55, "sonme": 0.12, "dogus": 0.2, "hale": 1.6, "hale_guc": 0.12})
	KA.koy(pj, gr, el.call(), fw)
	gr.tik = izle
	gr.create_tween().tween_property(gr, "scale", Vector3.ONE * 2.4, 0.55)
	_mavi_isik(pj, el.call(), 3.0, 6.0, 0.6)
	Sfx.play("chakra", c.global_position, 1.1, 0.6)
	pj.after(0.55, func():
		if not pj.live(c):
			return
		for ad in ["kilic", "kok"]:
			var k = KA.kur(ID, ad, 1.0, {"omur": 1.0, "sonme": 0.2, "dogus": 0.18})
			KA.koy(pj, k, el.call(), fw)
			k.tik = izle
			if ad == "kilic":
				k.add_child(KatonGokakyu.isik_kur(4.0, 9.0, 1.2))
		Sfx.play("fire", c.global_position, 0.9, 0.9))
	# atılış + saplama (0.8 sn): hedefin dibine, göğse
	pj.after(0.8, func():
		if not pj.live(c):
			return
		pj.anim(c, "cross", 1.8)
		var dest: Vector3 = (tt.global_position - fw * 1.2) if pj.live(tt) else c.global_position + fw * 4.0
		var tw := c.create_tween()
		tw.tween_property(c, "global_position", Vector3(dest.x, c.global_position.y, dest.z), 0.12).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		pj.after(0.13, func():
			if not pj.live(c):
				return
			# --- oynanış (eski kayıttan birebir)
			var chest: Vector3 = c.global_position + fw * 1.3 + Vector3.UP * 1.25
			var m: float = Jutsu._mult(c) * Jutsu._elem_bonus(c, "katon")
			var hits: Array = pj.hit(c, chest, 1.4, pj.inf(c, ID, 1.4 * m, {"knock": 0.0, "launch": 0.0, "kind": "heavy", "pierce_guard": true, "burn": 6.0, "hitstop": 0.12, "element": "katon", "dir": fw}))
			pj.shake(0.4)
			Sfx.play("hit_blade", chest, 0.8, 0.9)
			for e in hits:
				var back: Vector3 = e.global_position + Vector3.UP * 1.2 + fw * 0.4
				KA.koy(pj, KA.kur(ID, "sirt", 1.0, {"hale": 4.0, "hale_guc": 0.16, "hale_yer": Vector3(0, 0, -1.6)}), back, fw)
				KA.isik(pj, back + fw, 6.0, 12.0, 0.6)
				KA.kor_at(pj, ID, back, 40, 0.9, {"yon": fw + Vector3.UP * 0.3, "ac": 35.0, "v0": 5.0, "v1": 14.0, "boy": 0.22, "gy": -6.0})
				# yanan hedef bıçakla uzağa savrulur (0.45 sn sonra)
				pj.after(0.45, func():
					if pj.live(e):
						e.take_hit(pj.inf(c, ID, 0.25 * m, {"knock": 18.0, "launch": 7.0, "kind": "heavy", "element": "katon", "burn": 3.0, "dir": fw}))
						KA.kor_at(pj, ID, e.global_position + Vector3.UP, 30, 0.9, {"yon": fw + Vector3.UP * 0.4, "ac": 25.0, "v0": 6.0, "v1": 13.0, "boy": 0.2, "gy": -8.0})
						KA.iz(pj, ID, e.global_position, Vector2.ONE * 2.6, 5.0))))
	pj.free_after(2.0, hand)


## Sanmai no Shinka: ak-sarı akkor içli, kızıl kıvrımlı ateşten önü açık manto; sırtta üç tepe. 12 sn bedende kalır.
static func sanmai(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "sanmai_no_shinka"
	pj.busy(c, 0.6)
	KA.koy(pj, KA.kur(ID, "tutus"), c.global_position, c.face_dir())
	var m = KA.kur(ID, "manto", 1.0, {"omur": 11.9, "sonme": 0.5, "dogus": 0.5, "hale": 3.2, "hale_guc": 0.12, "hale_yer": Vector3(0, 1.3, 0.4)})
	KA.koy(pj, m, c.global_position, c.face_dir())
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	m.tik = func(q, dt: float) -> void:
		var c_can: Node3D = VFX.canli(c_kutu)
		if not pj.live(c_can):
			q.bitir(0.3)
			return
		var f: Vector3 = c_can.face_dir()
		q.global_position = c_can.global_position
		q.rotation.y = lerp_angle(q.rotation.y, atan2(-f.x, -f.z), minf(1.0, dt * 14.0))
	var l = KatonGokakyu.isik_kur(2.5, 6.0)
	l.position = Vector3.UP
	m.add_child(l)
	var kr = KA.kor(ID, 14, 1.0, {"bir": false, "yon": Vector3.UP, "ac": 25.0, "v0": 1.5, "v1": 3.5, "ya": 0.5, "boy": 0.13, "gy": 1.0})
	kr.position = Vector3.UP
	m.add_child(kr)
	# --- oynanış (eski kayıttan birebir)
	Buffs.add(ID, 12.0, {"melee": 1.2, "katon": 1.3})   # düşman atınca da (Buffs.caster) ona gider
	KA.isik(pj, c.global_position + Vector3.UP, 6.0, 8.0, 0.5)
	KA.iz(pj, ID, c.global_position, Vector2.ONE * 2.4, 5.0)
	Sfx.play("fire", c.global_position, 0.8)


## Genjutsu: Rinka: hedefin ardında alevden kurt başlı, dev kaslı iblis yükselir; kurban korkudan donar, iblis parça parça dağılır.
static func rinka(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "genjutsu_rinka"
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 0.6)
	pj.anim(c, "cast", 1.2)
	if tt == null:
		return
	var at = tt.global_position + (c.global_position - tt.global_position).normalized() * -2.0
	var yer = pj.gp(at)
	var bak: Vector3 = (c.global_position - yer) * Vector3(1, 0, 1)
	if bak.length() < 0.2:
		bak = -pj.fwd(c, tt)
	var b = KA.kur(ID, "canavar", 1.0, {"hale": 7.0, "hale_guc": 0.22, "hale_yer": Vector3(0, 3.4, 0)})
	KA.koy(pj, b, yer - Vector3.UP * 2.4, bak)
	b.mi.scale = Vector3.ONE * 0.15
	var tw = b.create_tween()
	tw.tween_property(b.mi, "scale", Vector3.ONE, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(b, "global_position", yer, 0.4).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_interval(2.4)
	tw.tween_callback(func():
		KA.koy(pj, KA.kur(ID, "dagil", 1.0, {"hale": 6.0, "hale_guc": 0.12, "hale_yer": Vector3(0, 3, 0)}), yer, bak)
		KA.kor_at(pj, ID, yer + Vector3.UP * 3.0, 80, 1.6, {"yon": Vector3.UP, "ac": 60.0, "v0": 1.0, "v1": 5.0, "ya": 2.2, "boy": 0.26, "gy": 1.0})
		b.queue_free())
	KA.koy(pj, KA.kur(ID, "gol", 1.0, {"omur": 2.8, "sonme": 0.6, "dogus": 0.25}), yer, bak)
	KA.isik(pj, yer + Vector3.UP * 3.0, 6.0, 14.0, 3.0)
	KA.iz(pj, ID, yer, Vector2.ONE * 6.0, 6.0)
	# --- oynanış (eski kayıttan birebir)
	pj.st(tt, "stun", 3.0)
	Combat.popup_text(tt.global_position + Vector3.UP * 2.4, "Korku!", Color(1, 0.6, 0.2))
	Sfx.play("fire", at, 0.6)
	Sfx.play("roar", at, 1.2)


## Byōen Hōka: canavarın ağzından dolu, benekli turuncu top; ardında canavarın mavi alevi. R = topun yarıçapı (m).
static func byoen_top(R: float) -> Node3D:
	const ID := "byoen_hoka"
	var kok := Node3D.new()
	var top = KA.kur(ID, "top", R, {"dogus": 0.2, "hale": R * 2.0, "hale_guc": 0.16})
	top.add_child(KatonGokakyu.isik_kur(6.0, R * 5.0))
	kok.add_child(top)
	kok.add_child(KA.kur(ID, "kuyruk", R, {"dogus": 0.3}))
	return kok


static func byoen_patla(host: Node, pos: Vector3, dir: Vector3, R: float) -> void:
	const ID := "byoen_hoka"
	var g := KatonLib.floor_at(pos)
	var f := dir * Vector3(1, 0, 1)
	f = f if f.length() > 0.1 else Vector3.FORWARD
	KA.koy(host, KA.kur(ID, "patla", R / 1.6, {"hale": R * 2.2, "hale_guc": 0.16, "hale_yer": Vector3(0, R * 0.8, 0)}), g, f)
	KA.koy(host, KA.kur(ID, "halka", R / 1.6), g, f)
	KA.isik(host, g + Vector3.UP * R, 12.0, R * 5.0, 1.1)
	KA.kor_at(host, ID, g + Vector3.UP * R * 0.4, 90, 1.6, {"yon": Vector3.UP, "ac": 75.0, "v0": R * 1.5, "v1": R * 4.0, "ya": R * 0.4, "boy": 0.16 * R, "gy": -10.0})
	KA.iz(host, ID, g, Vector2.ONE * R * 2.8, 9.0)


## Nezumi Kedama: kara kıl yumağı fare, çevresinde arkaya akan mavi-mor alev kılıfı; yolda ikiye, sonra dörde bölünür.
static func nezumi(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 24.0)
	for k in 3:
		pj.after(k * 0.14, func():
			if pj.live(c):
				var from = KA.agiz(pj, c)
				_mavi_isik(pj, from + c.face_dir() * 0.3, 3.0, 5.0, 0.25)
				_fare(pj, c, tt, from, 0))
	Sfx.play("fire", c.global_position, 1.3)


static func _fare(pj: PathJutsu, c: Node3D, tt: Node3D, from: Vector3, gen: int) -> void:
	const ID := "nezumi_kedama"
	var sc = [1.0, 0.75, 0.55][gen]
	var cnt = {"n": 0, "split": false}
	var body_fn = func() -> Node3D:
		var r := Node3D.new()
		r.add_child(KA.kur(ID, "fare", 1.6 * sc, {"dogus": 0.08}))
		r.add_child(KA.kur(ID, "kilif", 1.6 * sc, {"dogus": 0.12, "hale": 1.3 * sc, "hale_guc": 0.1}))
		var l := KatonGokakyu.isik_kur(1.6 * sc, 5.0)
		l.light_color = MAVI
		r.add_child(l)
		return r
	var tick_fn = func(p: Projectile, _dt: float) -> void:
		cnt["n"] += 1
		var r: Node3D = p.get_child(0) if p.get_child_count() > 0 else null
		if r and is_instance_valid(r):
			r.position.y = absf(sin(cnt["n"] * 0.55)) * 0.15 * sc   # zıplayarak koşar
		if gen < 2 and not cnt["split"] and cnt["n"] >= 9 + gen * 3:
			cnt["split"] = true
			KA.koy(pj, KA.kur(ID, "kil", 0.5 * sc), p.global_position, p.vel)
			for s2 in 2:
				_fare(pj, c, tt, p.global_position + p.vel.normalized().cross(Vector3.UP) * (s2 * 2 - 1) * 0.5, gen + 1)
	var boom_fn = func(p: Vector3, ep: float) -> void:
		var s = ep * sc
		KA.koy(pj, KA.kur(ID, "patla", 0.9 * s, {"hale": 2.0 * s, "hale_guc": 0.12}), p, _yon())
		KA.koy(pj, KA.kur(ID, "kil", s), p, _yon())
		_mavi_isik(pj, p, 4.0, 7.0, 0.4)
		if p.y - KatonLib.floor_at(p).y < 1.5:
			KA.iz(pj, ID, p, Vector2.ONE * 2.0 * s, 3.0)
	LazyFx.g("KatonFXA")._bolt(pj, c, ID, tt, from, 0.5 * sc + 0.1, 30.0, [0.25, 0.14, 0.08][gen], {"burn": 1.5}, 0.6 * sc, 0.0, body_fn, tick_fn, boom_fn)


## Sōtō Kaenken: eski mührün çevresinden kızıl-kara alev dişleri yükselip çene gibi kapanır; Hōzuki'nin iki başlı bekçi köpeği içinden çıkar.
static func sototo(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kuchiyose_sototo_kaenken"
	pj.busy(c, 0.8)
	for s in c.get_tree().get_nodes_in_group("summons"):   # tek bekçi: eskisi döner
		if s.get("owner_f") == c and String(s.def.get("model", "")) == "hozuki_hound":
			s.dismiss()
	var fw: Vector3 = pj.fwd(c, t)
	var pos: Vector3 = pj.gp(c.global_position + fw * 4.5)
	pj.anim(c, "push", 1.4)
	var DEF: Dictionary = LazyFx.g("TenroClanFX").HOUND_DEF
	KU.muhur(pj, pos, atan2(-fw.x, -fw.z), 3.6, 0.2, 1.4, Color(1.0, 0.22, 0.08))
	pj.after(0.08, func():
		KA.koy(pj, KA.kur(ID, "cene", 1.25, {"hale": 5.0, "hale_guc": 0.12, "hale_yer": Vector3(0, 1, 0)}), pos, fw)
		var l = KA.isik(pj, pos + Vector3.UP * 1.5, 7.0, 14.0, 1.4)
		l.light_color = Color(1.0, 0.28, 0.1))
	pj.after(0.3, func():
		KA.koy(pj, KA.kur(ID, "direk", 1.3), pos, fw)
		KA.kor_at(pj, ID, pos + Vector3.UP, 70, 1.3, {"yon": Vector3.UP, "ac": 40.0, "v0": 5.0, "v1": 13.0, "ya": 1.6, "boy": 0.28, "gy": -7.0}))
	pj.after(0.6, func(): KA.iz(pj, ID, pos, Vector2.ONE * 8.0, 6.0, fw))
	Sfx.play("fire", pos, 0.7, 0.9)
	# --- oynanış (eski kayıttan birebir)
	pj.after(0.35, func():
		if not pj.live(c):
			return
		var sm = Summon.new()
		sm.contract = "köpek"
		sm.tier = 1
		sm.def = DEF.duplicate(true)
		sm.owner_f = c
		sm.team = c.team
		c.get_tree().current_scene.add_child(sm)
		sm.global_position = pos
		sm.facing = c.facing if c.get("facing") != null else 0.0
		pj.shake(0.5)
		Sfx.play("boom", pos, 0.7)
		sm.say(DEF["lines"].pick_random(), 3.0)
		# iz sürme: çağıranın damgaladığı (kaçan) hedef önce
		var prey: Node3D = null
		for f in c.get_tree().get_nodes_in_group("fighters"):
			var rc = (f.get_meta("tenro") if f.has_meta("tenro") else null)
			if rc is Dictionary and rc.get("by") == c and pj.live(f):
				prey = f
		if prey == null and pj.live(t):
			prey = t
		if prey != null:
			sm.tgt = prey)
