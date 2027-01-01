extends RefCounted
## Raiton grup 13. Görünen her şey Blender'dan: plan/blender/raiton/grup_n.py (2. tur canlı şimşek dili; Kieru Rasengan kendi sarmal küresi).
## Hasar, menzil, süre, sersemletme eski kayıttaki (RaitonFXE) değerlerle; yalnız görünüş ve ses yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const G1 = preload("res://scripts/combat/fx/raiton_g1.gd")
const G6 = preload("res://scripts/combat/fx/raiton_g6.gd")
const MAVI := Color(0.45, 0.75, 1.0)
const RASEN := Color(0.4, 0.7, 1.0)


static func _elde(pj: PathJutsu, c: Node3D, id: String, adlar: Array, sn: float, sol := false) -> void:
	var ba = pj.bone_attach(c, "LeftHand" if sol else "RightHand")
	if ba == null:
		return
	var k := Node3D.new()
	k.rotation_degrees = Vector3(90, 0, 0)
	ba.add_child(k)
	for ad in adlar:
		k.add_child(KA.kur(id, ad, 1.0, {"omur": sn, "sonme": 0.08}))
	pj.free_after(sn + 0.1, ba)


# ================================================================ Chō Biburāto Raitontō
static func cho_biburato_raitonto(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "cho_biburato_raitonto"
	var tt = pj.tg(c, t, 7.0)
	var d: Vector3 = pj._jump_at(c, tt, 0.0, 10.0 if tt else 3.0)
	pj.busy(c, 1.0)
	_elde(pj, c, ID, ["titre"], 1.0)
	for k in 4:
		pj.after(0.15 + k * 0.17, func():
			if not pj.live(c):
				return
			pj.anim(c, ["slash_a", "slash_b", "slash_a", "slash_c"][k], 2.0)
			var at: Vector3 = c.global_position + Vector3.UP * 1.1 + d * 1.0
			var s = KA.koy(pj, KA.kur(ID, "kesik"), at, d)
			s.rotate_object_local(Vector3.FORWARD, [0.35, -0.35, 0.2, 0.0][k] * 2.0)
			var hs = pj.hit(c, at + d * 0.6, 1.8, pj.inf(c, ID, 0.5, {"knock": 4.0 + k * 2.0, "kind": "heavy", "element": "raiton"}))
			if not hs.is_empty() and is_instance_valid(hs[0]):
				KA.koy(pj, KA.kur(ID, "kivil", 1.0 + k * 0.15), hs[0].global_position + Vector3.UP, d)
				G1._isabet(hs[0], ID, 0.3)
				pj.shake(0.25)
			Sfx.play("clink", at, 1.2))


# ================================================================ Fang's Rush
static func fang_s_rush(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "fang_s_rush"
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 0.8)
	_elde(pj, c, ID, ["akim"], 0.8)   # elde gerçek Kiba var (silah şartı): yalnız akım
	_elde(pj, c, ID, ["akim"], 0.8, true)
	var d: Vector3 = pj._jump_at(c, tt, 0.0, 22.0 if tt else 8.0)
	pj.after(0.2, func():
		if not pj.live(c):
			return
		pj.anim(c, "slash_c", 1.8)
		var at: Vector3 = c.global_position + Vector3.UP * 1.1 + d * 1.0
		KA.koy(pj, KA.kur(ID, "isir"), at + d * 0.3, d)
		G1._isik(pj, at, 5.0, 9.0, 0.2, MAVI)
		var hs = pj.hit(c, at + d * 0.6, 2.2, pj.inf(c, ID, 1.6, {"knock": 10.0, "kind": "heavy", "element": "raiton", "stun": 0.5}))
		for e in hs:
			G1._isabet(e, ID, 0.5)
		RaitonLib.wet_shock(at + d * 0.6, 0.9)
		pj.shake(0.45 if not hs.is_empty() else 0.3)
		Sfx.play("thunder", at, 1.6, 0.5))


# ================================================================ Girochin Doroppu (yalnız Raiton Chakra Modu'nda)
static func girochin_doroppu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "girochin_doroppu"
	G6.zirh(c, 1.6)
	var tt = pj.tg(c, t, 14.0)
	var at := pj.gp(tt.global_position if tt else Jutsu._aim_ground(c, t, 6.0, 14.0))
	pj.busy(c, 1.3)
	# hedefin üstüne yay çizerek yüksek sıçrar, havada dizleri toplayıp takla atar, şimşekli topuğu giyotin gibi tepesine indirir
	var start: Vector3 = c.global_position
	var apex: Vector3 = at + Vector3.UP * 7.0 - (at - start).normalized() * 0.5
	var md = c.get("model")
	pj.anim(c, "jump", 1.6)
	for foot in ["RightFoot", "LeftFoot"]:
		var ba = pj.bone_attach(c, foot)
		if ba:
			ba.add_child(KA.kur(ID, "topuk", 1.0 / maxf(1.0, VFX.yog), {"omur": 0.75, "sonme": 0.08}))
			pj.free_after(0.8, ba)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var rise = func(_i, k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if not is_instance_valid(c_can):
			return
		c_can.velocity = Vector3.ZERO
		var u := clampf(k, 0.0, 1.0)
		var flat: Vector3 = start.lerp(apex, u)
		flat.y = lerpf(start.y, apex.y, sin(u * PI * 0.5))
		c_can.global_position = flat
		if md and md.get("overlay"):
			md.overlay.tuck = sin(u * PI)   # havada takla: dizler göğse
		if c_can is Player:
			var dd: Vector3 = at - c_can.global_position
			dd.y = 0
			if dd.length() > 0.1:
				c_can.facing = atan2(-dd.x, -dd.z)
	var c_kutu2 := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var drop = func():
		var c_can: Node3D = VFX.canli(c_kutu2)
		if not is_instance_valid(c_can):
			return
		if md and md.get("overlay"):
			md.overlay.tuck = 0.0
		pj.anim(c_can, "slash_c", 2.2)
		var hd: Vector3 = at - c_can.global_position
		hd.y = 0.0
		hd = hd.normalized() if hd.length() > 0.05 else c_can.face_dir()
		KA.koy(pj, KA.kur(ID, "giyotin"), at, hd)
		var tw = c_can.create_tween()
		tw.tween_property(c_can, "global_position", at + Vector3.UP * 0.05, 0.14).set_ease(Tween.EASE_IN)
		tw.tween_callback(func():
			KA.koy(pj, KA.kur(ID, "cak"), at, hd)
			KA.koy(pj, KA.kur(ID, "kaya"), at, hd)
			pj.after(0.5, func():
				KA.koy(pj, KA.kur(ID, "yarik", 1.0, {"omur": 8.0, "sonme": 0.6}), at, hd))
			KA.iz(pj, ID, at, Vector2(6.8, 6.8) * VFX.yog, 10.0, hd)
			G1._isik(pj, at + Vector3.UP, 7.0, 12.0, 0.25, MAVI)
			for h in pj.hit(c_can, at + Vector3.UP, 3.4, pj.inf(c_can, ID, 2.0, {"knock": 12.0, "launch": 6.0, "kind": "heavy", "element": "raiton", "hitstop": 0.12})):
				pj.st(h, "stun", 1.2)
				G1._isabet(h, ID, 1.2)
			pj.shake(1.0)
			Sfx.play("thunder", at, 1.0))
	pj.every(0.5, 1.0 / 60.0, rise, drop)


# ================================================================ Kage Bunshin: Raikirisō
static func kage_bunshin_raikiriso(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kage_bunshin_raikiriso"
	var tt = pj.tg(c, t, 24.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Kage Bunshin: Raikirisō: klonun saldıracağı hedef yok", Color(0.8, 0.9, 1.0))
		return
	pj.busy(c, 0.6)
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "seal", 1.6)
	var at: Vector3 = c.global_position + d.cross(Vector3.UP).normalized() * 1.3
	Sfx.play("poof", at, 0.9)
	var cl = pj.decoy(c, at, 3.2)   # gölge klon (klon sistemi; belirişi ve dağılışı kendi dumanıyla)
	if cl == null:
		return
	cl.tgt = tt
	for hand in ["RightHand", "LeftHand"]:   # klonun iki elinde Raikiri
		var ba = pj.bone_attach(cl, hand)
		if ba:
			ba.add_child(KA.kur(ID, "raikiri", 1.1 / maxf(1.0, VFX.yog), {"omur": 3.2, "sonme": 0.1}))
	Sfx.play("chidori", at, 1.0)
	var cw: WeakRef = weakref(c)
	var tw: WeakRef = weakref(tt)
	var lw: WeakRef = weakref(cl)
	var s := {"done": false, "p0": pj.gp(at)}
	var run = func(i, _k):
		if s["done"]:
			return
		var cc = cw.get_ref()
		var x = tw.get_ref()
		var k2 = lw.get_ref()
		if cc == null or x == null or k2 == null or not pj.live(cc) or not pj.live(x) or k2.is_dead():
			return
		var g := pj.gp(k2.global_position)
		if g.distance_to(s["p0"]) > 1.0:   # Raikiri yeri dağlar: klonun izinde oluk
			KA.iz(pj, ID, (g + s["p0"]) * 0.5, Vector2(0.6, g.distance_to(s["p0"])), 6.0, G1._yassi(g - s["p0"]), 1.0, "oluk_iz")
			s["p0"] = g
		if k2.global_position.distance_to(x.global_position) > 2.3:
			return
		s["done"] = true
		k2.cd = 9.0   # klon kendi yumruğunu atmaz: iki Raikiri'yi indirir
		if k2.get("model"):
			k2.model.play("cross", 0.05, 2.0, true)
		for j in 2:
			pj.after(0.08 + j * 0.16, func():
				var c3 = cw.get_ref()
				var x3 = tw.get_ref()
				if c3 == null or x3 == null or not pj.live(c3) or not pj.live(x3):
					return
				var o: Vector3 = x3.global_position + Vector3.UP * 1.1
				x3.take_hit(pj.inf(c3, ID, 1.4, {"knock": 9.0 if j == 1 else 0.0, "launch": 2.0, "kind": "heavy", "element": "raiton", "hitstop": 0.1, "stun": 0.8}))
				if j == 0:
					KA.koy(pj, KA.kur(ID, "sikis"), o, G1._yassi(o - c3.global_position))
					G1._isabet(x3, ID, 0.8)
				G1._isik(pj, o, 6.0, 10.0, 0.2, MAVI)
				Sfx.play("thunder", o, 1.4)
				if j == 1:
					pj.shake(0.5))
		pj.after(0.6, func():
			var k4 = lw.get_ref()
			if k4 != null and is_instance_valid(k4) and not k4.is_dead():
				k4.vanish())
	pj.every(3.0, 1.0 / 30.0, run, Callable())


# ================================================================ Kieru Rasengan
static func kieru_rasengan(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kieru_rasengan"
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 22.0)
	var from: Vector3 = pj.hand_pos(c, true)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		ba.add_child(KA.kur(ID, "top", 0.6, {"omur": 0.4, "sonme": 0.05, "dogus": 0.15}))
		pj.free_after(0.45, ba)
	pj.after(0.4, func():
		if not pj.live(c):
			return
		var hv := Node3D.new()
		var r = KA.kur(ID, "top", 1.0, {"omur": 1.6, "sonme": 0.05})
		hv.add_child(r)
		var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 24.0, hv, pj.inf(c, ID, 1.8, {"knock": 18.0, "launch": 4.0, "kind": "heavy"}), tt, false, 1.6, func(p, h):
			KA.koy(pj, KA.kur(ID, "ogut"), p, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
			if p.y - Game.jutsu_floor_at(p).y < 2.0:
				KA.iz(pj, ID, pj.gp(p), Vector2(3.6, 3.6) * VFX.yog, 7.0)
			G1._isik(pj, p, 6.0, 9.0, 0.3, RASEN))
		pr.homing_turn = 6.0
		var hw: WeakRef = weakref(hv)
		pj.after(0.15, func():   # fırlatılınca kaybolur
			var x = hw.get_ref()
			if x != null:
				KA.koy(pj, KA.kur(ID, "dalga", 0.8), x.global_position)
				x.visible = false)
		pj.after(0.4, func():   # hedefin yanında yeniden belirir
			var x = hw.get_ref()
			if x != null:
				x.visible = true
				KA.koy(pj, KA.kur(ID, "dalga", 1.4), x.global_position)
				G1._isik(pj, x.global_position, 4.0, 8.0, 0.1, RASEN)))
	Sfx.play("wind", c.global_position, 1.4)
