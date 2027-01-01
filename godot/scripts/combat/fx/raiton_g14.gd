extends RefCounted
## Raiton grup 14. Görünen her şey Blender'dan: plan/blender/raiton/grup_o.py (2. tur canlı şimşek dili; Raikiri beyaz, Raikage altın).
## Hasar, menzil, süre, sersemletme eski kayıttaki (RaitonFXE/F, MsArts) değerlerle; yalnız görünüş ve ses yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const G1 = preload("res://scripts/combat/fx/raiton_g1.gd")
const G6 = preload("res://scripts/combat/fx/raiton_g6.gd")
const BEYAZ := Color(0.8, 0.9, 1.0)
const ALTIN := Color(1.0, 0.92, 0.6)


static func _el(pj, c: Node3D, id: String, sag: bool, sn: float) -> void:
	var ba = pj.bone_attach(c, "RightHand" if sag else "LeftHand")
	if ba:
		ba.add_child(KA.kur(id, "el", 1.0 / maxf(1.0, VFX.yog), {"omur": sn, "sonme": 0.1}))
		pj.free_after(sn + 0.1, ba)


# ================================================================ Raigyaku Suihei (yalnız Raiton Chakra Modu'nda)
static func raigyaku_suihei(pj, c: Node3D, t: Node3D) -> void:
	const ID := "raigyaku_suihei"
	pj.busy(c, 0.8)
	var d: Vector3 = pj.fwd(c, t)
	var ba = pj.bone_attach(c, "RightForeArm")
	if ba == null:
		ba = pj.bone_attach(c, "RightHand")
	if ba:
		ba.add_child(KA.kur(ID, "kol", 1.0 / maxf(1.0, VFX.yog), {"omur": 0.6, "sonme": 0.1}))
		pj.free_after(0.7, ba)
	pj.after(0.3, func():
		if not pj.live(c):
			return
		pj.anim(c, "slash_a", 1.6)
		var at: Vector3 = c.global_position + Vector3.UP * 1.3
		KA.koy(pj, KA.kur(ID, "bic"), at, d)
		KA.iz(pj, ID, pj.gp(c.global_position), Vector2(9.6, 9.6), 8.0, d)
		G1._isik(pj, at + d * 2.5, 6.0, 10.0, 0.2, ALTIN)
		pj.shake(0.4)
		for e in Combat.hit_zone(c, c.global_position, d, 5.0, 160.0, 2.0, pj.inf(c, ID, 1.8, {"knock": 14.0, "kind": "heavy", "element": "raiton", "stun": 1.0, "dir": d})):
			if e is Node3D:
				G1._isabet(e, ID, 1.0))
	Sfx.play("chidori", c.global_position, 1.0)


# ================================================================ Raijū Hashiri no Jutsu: Sō
static func raiju_hashiri_so(pj, c: Node3D, t: Node3D) -> void:
	const ID := "raiju_hashiri_so"
	var tgn = Jutsu._tg(c, t, 34.0)
	var aim = MsArts._aim_fn(c, tgn, 14.0)
	var d: Vector3 = MsArts._turn(c, aim.call())
	pj.busy(c, 0.8)
	MsArts._anim(c, "cast", 1.2)
	_el(pj, c, ID, true, 0.5)
	_el(pj, c, ID, false, 0.5)
	Sfx.play("chidori", c.global_position, 1.2)
	MsArts._later(0.3, func():
		if not MsArts._alive(c):
			return
		MsArts._anim(c, "cast_out", 1.4)
		for sgn in [-1.0, 1.0]:   # önce yana açılır, sonra hedefe kıvrılır
			var head := Node3D.new()
			var k = KA.kur(ID, "kos", 1.4)
			k.position.y = -0.8
			head.add_child(k)
			var dir: Vector3 = d.rotated(Vector3.UP, sgn * 0.75)
			var from: Vector3 = Jutsu._ground(c.global_position + dir * 1.2) + Vector3.UP * 0.9
			var pr = pj.shot(c, from, dir, 26.0, head, MsArts._inf(c, ID, 0.5, {"knock": 6.0, "kind": "heavy", "element": "raiton", "stun": 0.9}), tgn, false, 2.2, func(p, h):
				KA.koy(pj, KA.kur(ID, "isir"), p, G1._yassi(p - c.global_position) if is_instance_valid(c) else Vector3.FORWARD)
				G1._isik(pj, p, 5.0, 8.0, 0.2, BEYAZ)
				if h is Node3D and h.has_method("take_hit"):
					G1._isabet(h, ID, 0.9)
				RaitonLib.wet_shock(p, 1.3)
				pj.shake(0.57))
			pr.homing_turn = 5.5
			pr.radius = 0.7
			var prw: WeakRef = weakref(pr)
			k.tik = func(n, _dt):   # burnu gidiş yönüne
				var p2 = prw.get_ref()
				if p2 == null or not n.is_inside_tree() or G1._yassi(p2.vel).length() < 0.5:
					return
				n.global_basis = Basis.looking_at(G1._yassi(p2.vel), Vector3.UP).scaled(n.global_basis.get_scale()))


# ================================================================ Raikiri Issen
static func raikiri_issen(pj, c: Node3D, t: Node3D) -> void:
	const ID := "raikiri_issen"
	var tgn = Jutsu._tg(c, t, 26.0)
	if tgn == null:
		if c is Player:
			Hud.msg("Raikiri Issen: hedef yok.", Color(0.8, 0.8, 0.8))
		return
	var d: Vector3 = MsArts._turn(c, tgn.global_position)
	var H := float(tgn.get("height")) if tgn.get("height") != null else 1.8
	var big := H > 4.0
	pj.busy(c, 1.7)
	MsArts._flicker_guard(c, 0.5)
	MsArts._anim(c, "cast", 1.6)
	_el(pj, c, ID, true, 1.6)
	Sfx.play("chidori", c.global_position, 1.3)
	var wr: WeakRef = weakref(tgn)
	MsArts._later(0.3, func():
		var n = wr.get_ref()
		if n == null or n.is_dead() or not MsArts._alive(c):
			return
		d = MsArts._turn(c, n.global_position)
		var gap: float = c.global_position.distance_to(n.global_position)
		MsArts._anim(c, "dash", 2.0)
		MsArts._dash_to(c, Jutsu._ground(c.global_position + d * maxf(0.0, gap - 1.2 - H * 0.2)) + Vector3.UP * 0.05, 0.1))
	MsArts._later(0.42, func():
		var n = wr.get_ref()
		if n == null or n.is_dead() or not MsArts._alive(c):
			return
		n.take_hit(MsArts._inf(c, ID, 0.3, {"knock": 0.0, "launch": 0.0, "kind": "heavy", "element": "raiton", "hitstop": 0.08, "pierce_guard": true, "dir": d}))
		KA.koy(pj, KA.kur(ID, "kavra"), MsArts._chest(n), d)
		G1._isabet(n, ID, 1.2)
		if big or n.is_dead():
			return
		# sürükleme: önündeki açık mesafe kadar (en fazla 13 m)
		var dist: float = minf(13.0, MsArts._free_dist(c.global_position + Vector3.UP, d, 14.0))
		var p0: Vector3 = c.global_position
		n.apply_status("bind", 1.0)
		var stt := {"k": 0, "g": Jutsu._ground(p0 + d * 1.1)}
		var tw = MsArts._tw()
		tw.tween_method(func(x: float):
			var m = wr.get_ref()
			if not MsArts._alive(c) or m == null or m.is_dead():
				return
			var cp: Vector3 = Jutsu._ground(p0 + d * dist * x)
			MsArts._blink(c, cp + Vector3.UP * 0.05)
			m.global_position = Jutsu._ground(cp + d * 1.1)
			if m is CharacterBody3D:
				m.velocity = Vector3.ZERO
			var step := int(x * 12.0)
			if step != stt["k"]:
				stt["k"] = step
				var g: Vector3 = m.global_position
				var g0: Vector3 = stt["g"]
				if g.distance_to(g0) > 0.3:   # hedefin sürüklendiği oluk
					KA.iz(pj, ID, (g + g0) * 0.5, Vector2(1.2, g.distance_to(g0) + 0.3), 8.0, G1._yassi(g - g0), 1.0, "oluk_iz")
					stt["g"] = g
				KA.koy(pj, KA.kur(ID, "kesek", 0.8), g, d)
				if step % 3 == 0:
					m.take_hit(MsArts._inf(c, ID, 0.1, {"knock": 0.0, "launch": 0.0, "kind": "light", "element": "raiton", "pierce_guard": true}))
					m.apply_status("bind", 0.5), 0.0, 1.0, 0.85).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
		tw.tween_callback(func():
			var m = wr.get_ref()
			if not MsArts._alive(c) or m == null or m.is_dead():
				return
			MsArts._anim(c, "push", 1.8)
			m.take_hit(MsArts._inf(c, ID, 0.4, {"knock": 18.0, "launch": 4.0, "kind": "heavy", "element": "raiton", "stun": 0.8, "hitstop": 0.1, "dir": d}))
			KA.koy(pj, KA.kur(ID, "firlat"), MsArts._chest(m), d)
			KA.iz(pj, ID, Jutsu._ground(m.global_position), Vector2(3.6, 3.6) * VFX.yog, 8.0, d)
			G1._isik(pj, MsArts._chest(m), 7.0, 10.0, 0.2, BEYAZ)
			MsArts._shake(0.7)
			Sfx.play("zap", m.global_position, 0.8)))


# ================================================================ Raikiri: Sōsenkō
static func raikiri_sosenko(pj, c: Node3D, t: Node3D) -> void:
	const ID := "raikiri_sosenko"
	var tgn = Jutsu._tg(c, t, 22.0)
	var aim = MsArts._aim_fn(c, tgn, 8.0)
	var d: Vector3 = MsArts._turn(c, aim.call())
	pj.busy(c, 1.25)
	MsArts._anim(c, "cast", 1.4)
	_el(pj, c, ID, true, 1.0)
	_el(pj, c, ID, false, 1.3)
	Sfx.play("chidori", c.global_position, 1.1)
	MsArts._later(0.36, func():
		if not MsArts._alive(c):
			return
		var to: Vector3 = aim.call()
		to.y = c.global_position.y
		var dd: Vector3 = to - c.global_position
		var dist: float = minf(maxf(0.0, dd.length() - 1.4), MsArts._free_dist(c.global_position + Vector3.UP, d, 22.0))
		MsArts._anim(c, "dash", 1.6)
		var g0 := Jutsu._ground(c.global_position)
		var g1 := Jutsu._ground(c.global_position + d * dist)
		if dist > 0.5:   # iki elin yeri dağladığı ikiz oluk
			KA.iz(pj, ID, (g0 + g1) * 0.5, Vector2(1.0, dist), 7.0, d, 1.0, "oluk_iz")
		MsArts._dash_to(c, g1 + Vector3.UP * 0.05, 0.2))
	for k in 2:
		MsArts._later(0.6 + k * 0.3, func():
			if not MsArts._alive(c):
				return
			var dn: Vector3 = MsArts._turn(c, aim.call())
			MsArts._anim(c, "cross" if k == 0 else "jab", 1.8)
			var at: Vector3 = c.global_position + Vector3.UP * 1.1 + dn * 1.3
			var last := k == 1
			var hs = Combat.hit_sphere(c, at, 2.0, MsArts._inf(c, ID, 0.6 if last else 0.4, {"knock": 15.0 if last else 0.5, "launch": 3.0 if last else 0.0, "kind": "heavy",
				"element": "raiton", "stun": 0.4 if last else 0.6, "hitstop": 0.1 if last else 0.06, "pierce_guard": true, "dir": dn}))
			KA.koy(pj, KA.kur(ID, "sapla", 1.4 if last else 1.0), at, dn)
			G1._isik(pj, at, 6.0, 9.0, 0.2, BEYAZ)
			for e in hs:
				if e is Node3D:
					G1._isabet(e, ID, 0.6)
			if last:
				KA.iz(pj, ID, Jutsu._ground(at), Vector2(6.0, 6.0) * VFX.yog, 9.0, dn)
				MsArts._shake(0.6)
			Sfx.play("zap", at, 1.0 + k * 0.2))


# ================================================================ Raiton: Daburu Rariatto (iki kişilik)
static func daburu_rariatto(pj, c: Node3D, t: Node3D) -> void:
	const ID := "raiton_daburu_rariatto"
	var tt = pj.tg(c, t, 16.0)
	var partner: Node3D = null
	var best := 21.0
	for f in pj.get_tree().get_nodes_in_group("fighters"):
		if f == c or f.is_dead() or Combat.hostile(c, f) or f is TailedBeast:
			continue
		var dd: float = f.global_position.distance_to(c.global_position)
		if dd < best and (f.get("team") == c.get("team")):
			best = dd
			partner = f
	if partner == null:
		if c is Player:
			Hud.msg("Daburu Rariatto iki kişilik tekniktir: yakında bir ortak (takım arkadaşı, gölge klon ya da çağrı) olmalı.", Color(0.75, 0.88, 1.0))
		return
	if tt == null:
		return
	G6.zirh(c, 1.4)
	G6.zirh(partner, 1.4)
	pj.busy(c, 1.0)
	pj.after(0.3, func():
		if not (pj.live(c) and pj.live(tt)):
			return
		var d: Vector3 = tt.global_position - c.global_position
		d.y = 0
		d = d.normalized()
		var p1: Vector3 = pj.gp(tt.global_position - d * 1.2)   # önden (kullanıcı)
		var p2: Vector3 = pj.gp(tt.global_position + d * 1.2)   # arkadan (ortak)
		var tw = c.create_tween()
		tw.tween_property(c, "global_position", p1, 0.2)
		if is_instance_valid(partner):
			var back: Vector3 = partner.global_position
			var tw2 = partner.create_tween()
			tw2.tween_property(partner, "global_position", p2, 0.2)
			tw2.tween_interval(0.5)
			tw2.tween_property(partner, "global_position", back, 0.25)
		pj.after(0.22, func():
			if pj.live(tt):
				var neck: Vector3 = tt.global_position + Vector3.UP * 1.5
				KA.koy(pj, KA.kur(ID, "makas"), neck, d)
				KA.koy(pj, KA.kur(ID, "kesek"), pj.gp(tt.global_position), d)
				G1._isik(pj, neck, 8.0, 10.0, 0.15, ALTIN)
				tt.take_hit(pj.inf(c, ID, 3.6, {"knock": 6.0, "launch": 10.0, "kind": "heavy", "element": "raiton", "stun": 1.0, "hitstop": 0.18, "pierce_guard": true}))
				G1._isabet(tt, ID, 1.0)
				pj.shake(1.0)))
	Sfx.play("thunder", c.global_position, 1.0)
