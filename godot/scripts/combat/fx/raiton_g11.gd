extends RefCounted
## Raiton grup 11. Görünen her şey Blender'dan: plan/blender/raiton/grup_l.py (2. tur canlı şimşek dili; Gian derin mavi, Jibashi/Shiden mor).
## Hasar, menzil, süre, sersemletme eski kayıttaki (RaitonFXB/C) değerlerle; yalnız görünüş ve ses yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const G1 = preload("res://scripts/combat/fx/raiton_g1.gd")
const MAVI := Color(0.45, 0.75, 1.0)
const GIAN := Color(0.35, 0.5, 1.0)
const MOR := Color(0.7, 0.45, 1.0)


static func _ele(pj: PathJutsu, c: Node3D, id: String, ad: String, sn: float) -> void:
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		ba.add_child(KA.kur(id, ad, 1.0 / maxf(1.0, VFX.yog), {"omur": sn, "sonme": 0.08}))
		pj.free_after(sn + 0.1, ba)


# ================================================================ Raiton: Gian
static func gian(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiton_gian"
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 34.0)
	var ag = KA.kur(ID, "agiz", 1.0, {"omur": 0.4, "sonme": 0.05})
	KatonLib.put(pj, ag, pj._mouth_pos(c))
	pj.after(0.35, func():
		if not pj.live(c):
			return
		var mo: Vector3 = pj._mouth_pos(c)
		var d: Vector3 = pj.aim_at(c, tt if tt != null and is_instance_valid(tt) else null, mo)
		var end: Vector3 = mo + d * 32.0
		KA.koy(pj, KA.kur(ID, "mizrak", 1.0 / maxf(1.0, VFX.yog)), mo, d)   # gerçek boyda (32 m)
		KA.koy(pj, KA.kur(ID, "uc"), end, d)
		if end.y - Game.jutsu_floor_at(end).y < 2.5:
			KA.iz(pj, ID, pj.gp(end), Vector2(4.0, 4.0) * VFX.yog, 8.0, d)
		G1._isik(pj, mo + d * 3.0, 6.0, 12.0, 0.4, GIAN)
		for e in Combat.hit_zone(c, c.global_position, d, 32.0, 10.0, 3.0, pj.inf(c, ID, 2.0, {"knock": 14.0, "kind": "heavy", "element": "raiton", "stun": 1.0, "dir": d})):
			if e is Node3D:
				G1._isabet(e, ID, 1.0)
		pj.shake(0.9))
	Sfx.play("thunder", c.global_position, 1.2)


# ================================================================ Raiton: Jibashi (sürekli mor kütle)
static func jibashi(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiton_jibashi"
	pj.busy(c, 1.3)
	var tt = pj.tg(c, t, 22.0)
	_ele(pj, c, ID, "topla", 0.3)
	var cw: WeakRef = weakref(c)
	var tw = weakref(tt) if tt else null
	var stt := {"k": null}
	pj.every(1.0, 0.06, func(i, _k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc) or i < 4:
			return
		var from: Vector3 = pj.hand_pos(cc, true)
		var x = tw.get_ref() if tw else null
		var d: Vector3 = pj.aim_at(cc, x if x != null and is_instance_valid(x) else null, from)
		if stt["k"] == null:   # elden 20 m açılan kütle: el ve nişanla döner
			var k = KA.kur(ID, "kutle", 1.0 / maxf(1.0, VFX.yog), {"omur": 0.74, "sonme": 0.12})
			KatonLib.put(pj, k, from)
			stt["k"] = weakref(k)
			G1._isik(pj, from, 6.0, 12.0, 0.8, MOR)
		var kk = (stt["k"] as WeakRef).get_ref()
		if kk != null:
			kk.global_position = from
			kk.look_at(from + d, Vector3.UP if absf(d.y) < 0.98 else Vector3.RIGHT)
		if i == 14:
			for q in 3:
				var p: Vector3 = from + d * (5.0 + q * 6.0)
				if p.y - Game.jutsu_floor_at(p).y < 3.0:
					KA.iz(pj, ID, pj.gp(p), Vector2(2.0, 2.0) * (1.0 + q * 0.4) * VFX.yog, 7.0, d)
		if i % 3 == 0:
			for e in Combat.hit_zone(cc, cc.global_position, d, 20.0, 6.0, 3.0, pj.inf(cc, ID, 0.3, {"knock": 4.0, "kind": "light", "element": "raiton", "stun": 0.3})):
				if e is Node3D and i % 6 == 0:
					G1._isabet(e, ID, 0.4), Callable())
	Sfx.play("thunder", c.global_position, 0.9)


# ================================================================ Raiton: Shiden
static func raiton_shiden(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiton_shiden"
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 30.0)
	_ele(pj, c, ID, "topla", 0.6)
	var yr = KA.kur(ID, "yer", 1.0, {"omur": 0.4, "sonme": 0.08})
	KA.koy(pj, yr, pj.gp(c.global_position), c.face_dir())
	pj.after(0.3, func():
		if not pj.live(c):
			return
		var from: Vector3 = pj.hand_pos(c, true)
		var end: Vector3 = (tt.global_position + Vector3.UP if tt and is_instance_valid(tt) else from + c.face_dir() * 28.0)
		var L := from.distance_to(end)
		KA.koy(pj, KA.kur(ID, "akim", L / 28.0 / maxf(1.0, VFX.yog)), from, end - from)   # 28 m üretildi, eşit ölçekle hedefe
		KA.koy(pj, KA.kur(ID, "uc"), end, end - from)
		G1._isik(pj, end, 7.0, 12.0, 0.35, MOR)
		if end.y - Game.jutsu_floor_at(end).y < 2.2:
			KA.iz(pj, ID, pj.gp(end), Vector2(2.8, 2.8) * VFX.yog, 8.0)
		if tt and is_instance_valid(tt):
			for e in pj.hit(c, end, 1.6, pj.inf(c, ID, 1.8, {"knock": 8.0, "kind": "heavy", "element": "raiton", "stun": 0.8})):
				G1._isabet(e, ID, 0.8)
		Sfx.play("chidori", from, 1.0))


# ================================================================ Raiton: Jūrokuchū Shibari
static func jurokuchu_shibari(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiton_jurokuchu_shibari"
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 24.0)
	var at := pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0)
	KA.koy(pj, KA.kur(ID, "cik"), at)
	pj.after(0.25, func():
		KA.koy(pj, KA.kur(ID, "kafes", 1.0, {"omur": 2.75, "sonme": 0.2}), at)
		KA.iz(pj, ID, at, Vector2(9.8, 9.8), 10.0))
	# kanon: Katon: Suyaki bu kafesi fırına çevirir — açık kafesler dünyada kayıtlı
	var cages: Array = Engine.get_meta("jurokuchu_cages", [])
	cages = cages.filter(func(x): return float(x["until"]) > Time.get_ticks_msec() / 1000.0)
	cages.append({"at": at, "r": 4.5, "until": Time.get_ticks_msec() / 1000.0 + 3.0})
	Engine.set_meta("jurokuchu_cages", cages)
	G1._isik(pj, at + Vector3.UP * 2.0, 5.0, 10.0, 0.6, MAVI)
	var cw: WeakRef = weakref(c)
	pj.every(3.0, 0.12, func(i, _k):
		var cc = cw.get_ref()
		if cc == null or i % 4 != 0:
			return
		for e in pj.enemies_near(cc, at, 4.6):
			if pj.live(e) and e.has_method("apply_status"):
				e.apply_status("bind", 0.6)
				G1._isabet(e, ID, 0.5)
				pj.hit(cc, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(cc, ID, 0.2, {"knock": 0.0, "kind": "light", "element": "raiton", "stun": 0.5})), Callable())
	Sfx.play("chidori", at, 0.8)


# ================================================================ Chidori Nagashi
static func chidori_nagashi(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "chidori_nagashi"
	pj.busy(c, 0.7)
	var at: Vector3 = c.global_position + Vector3.UP * 1.0
	var b = KA.kur(ID, "bosal", 1.0, {"omur": 0.6, "sonme": 0.1})
	c.add_child(b)
	var g := pj.gp(at)
	KA.koy(pj, KA.kur(ID, "yildiz"), g, c.face_dir())
	KA.iz(pj, ID, g, Vector2(4.4, 4.4) * VFX.yog, 8.0, c.face_dir())
	G1._isik(pj, at, 6.0, 10.0, 0.6, MAVI)
	for e in pj.hit(c, at, 4.5, pj.inf(c, ID, 1.1, {"knock": 8.0, "kind": "heavy", "element": "raiton"})):
		pj.st(e, "stun", 1.6)
		G1._isabet(e, ID, 1.6)
	Sfx.play("chidori", at, 1.0)
