extends RefCounted
## Suiton grup 15: Araumi Shibuki, Sentō, Suichū Hōgeki (Yagura'nın sopası), Kaisui Hōdan, Suijun. Görünen su Blender'dan
## (plan/blender/suiton/grup15.py; boya madde.py + shaders/suiton). Mekanik ve sayılar eski SuitonFXE / SuitonFXF ile aynı
## (kullanıcı 2026-12-22: "yalnız görüntü ve ses, ad ve mekanik aynı").

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _yer(pj, p: Vector3) -> Vector3:
	return pj.gp(p)


# ================================================================ Araumi Shibuki
## Sopa yere iner, önünden kabaran dalga 11 m ileri koşar (kabarıp kırılır), yolundakini savurur, yavaşlatır, ıslatır
static func araumi_shibuki(pj, c: Node3D, t: Node3D) -> void:
	const ID := "araumi_shibuki"
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 18.0)
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "slash_c", 1.4)
	var cw = weakref(c)
	var start: Vector3 = pj.gp(c.global_position + d * 1.5)
	var Lw := 11.0
	pj.after(0.25, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		KA.koy(pj, KA.kur(ID, "kabar"), start, d)
		Sfx.play("water", start, 0.5)
		pj.shake(0.3)
		var wave = KA.kur(ID, "dalga", 0.3)
		KA.koy(pj, wave, start, d)
		var hitk = {}
		var wave_kutu := [wave]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pj.every(0.7, 0.05, func(_i, k):
			var wave_can = VFX.canli(wave_kutu)
			var c2 = cw.get_ref()
			if c2 == null or not pj.live(c2) or not is_instance_valid(wave_can):
				return
			var front: Vector3 = start + d * Lw * k
			wave_can.global_position = pj.gp(front)
			wave_can.scale = Vector3.ONE * (0.3 + 0.7 * sin(minf(1.0, k * 1.6) * PI * 0.5))   # kabarır
			for e in pj.enemies_near(c2, front, 2.6):
				var key = e.get_instance_id()
				if hitk.has(key):
					continue
				hitk[key] = true
				e.take_hit(pj.inf(c2, ID, 1.6, {"knock": 14.0, "launch": 5.0, "kind": "heavy", "element": "suiton", "hitstop": 0.08, "dir": d}))
				pj.st(e, "slow", 2.0), func():
			var wave_can = VFX.canli(wave_kutu)
			if is_instance_valid(wave_can):
				wave_can.queue_free()
			var end: Vector3 = pj.gp(start + d * Lw)
			KA.koy(pj, KA.kur(ID, "kir"), end, d)
			KA.iz(pj, ID, end, Vector2(7.0, 9.0), 20.0, d)
			SavasSuyu.bas(end, 5.0)
			Sfx.play("water", end, 0.6)
			pj.shake(0.4)))


# ================================================================ Sentō
## Su sarılı üç sopa darbesi, sonunda kanca rakibi başının üstünden arkaya savurur
static func _sarili(pj, cc: Node3D) -> void:
	var hand: Vector3 = pj.hand_pos(cc)
	var tip: Vector3 = pj._club_tip(cc)
	var n = KA.kur("sento", "sarili", maxf(0.6, hand.distance_to(tip) / 1.6))
	n.omur = 0.25
	KA.koy(pj, n, hand, (tip - hand).normalized())


static func sento(pj, c: Node3D, t: Node3D) -> void:
	const ID := "sento"
	var tt = pj.tg(c, t, 9.0)
	pj.busy(c, 1.35)
	pj._jump_at(c, tt, 0.0, 11.0 if tt and tt.global_position.distance_to(c.global_position) > 2.3 else 1.0)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var keys = ["slash_a", "slash_b", "slash_a"]
	for k in 3:
		pj.after(0.1 + k * 0.22, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var x = tw.get_ref() if tw else null
			if x != null and pj.live(x):
				pj._face(cc, x)
			pj.anim(cc, keys[k], 2.4)
			_sarili(pj, cc)
			var p = pj._club_tip(cc) + Vector3.UP * 0.2
			Sfx.play("water", p, 1.4)
			var hs = pj.hit(cc, p, 2.0, pj.inf(cc, ID, 0.45, {"knock": 1.5, "kind": "light", "element": "suiton", "hitstop": 0.04}))
			if not hs.is_empty():
				KA.koy(pj, KA.kur(ID, "sap", 0.8), hs[0].global_position + Vector3.UP * 1.0, cc.face_dir()))
	pj.after(0.82, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		pj.anim(cc, "hook", 1.6)
		KA.koy(pj, KA.kur(ID, "kanca"), cc.global_position, cc.face_dir())
		if x != null and pj.live(x) and x.global_position.distance_to(cc.global_position) < 3.4:
			var back: Vector3 = -cc.face_dir()
			var xt = x.create_tween()
			xt.tween_property(x, "global_position", cc.global_position + Vector3.UP * 2.4, 0.16)
			pj.after(0.17, func():
				var c2 = cw.get_ref()
				var x2 = tw.get_ref() if tw else null
				if c2 == null or x2 == null or not pj.live(c2) or not pj.live(x2):
					return
				var xt2 = x2.create_tween()
				xt2.tween_property(x2, "global_position", x2.global_position + back * 6.0 + Vector3.UP * 0.5, 0.35).set_ease(Tween.EASE_OUT)
				KA.koy(pj, KA.kur(ID, "sap", 1.2), x2.global_position, back)
				Sfx.play("swing_staff", x2.global_position, 0.8)
				x2.take_hit(pj.inf(c2, ID, 1.5, {"knock": 26.0, "launch": 5.0, "kind": "heavy", "element": "suiton", "hitstop": 0.1, "dir": back})))
		else:
			var hs = pj.hit(cc, pj._club_tip(cc), 2.2, pj.inf(cc, ID, 1.0, {"knock": 18.0, "kind": "heavy", "element": "suiton"}))
			if not hs.is_empty():
				KA.koy(pj, KA.kur(ID, "sap", 1.2), hs[0].global_position + Vector3.UP * 1.0, cc.face_dir()))


# ================================================================ Suichū Hōgeki
static func suichu_hogeki(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_suichu_hogeki"
	var tt = pj.tg(c, t, 9.0)
	pj.busy(c, 1.4)
	pj._jump_at(c, tt, 0.0, 11.0 if tt and tt.global_position.distance_to(c.global_position) > 2.3 else 1.0)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	pj.anim(c, "hook", 1.5)
	pj.after(0.2, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		Sfx.play("swing_staff", cc.global_position, 1.0)
		var tip = pj._club_tip(cc)
		pj.hit(cc, tip, 2.3, pj.inf(cc, ID, 0.6, {"knock": 0.0, "launch": 13.0, "kind": "heavy", "element": "suiton", "hitstop": 0.06}))
		KA.koy(pj, KA.kur(ID, "kanca"), tip, cc.face_dir()))
	pj._yama_seal(c)
	for k in 4:
		pj.after(0.5 + k * 0.13, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var x = tw.get_ref() if tw else null
			var p: Vector3 = (x.global_position + Vector3.UP * 0.8) if x != null and pj.live(x) else cc.global_position + cc.face_dir() * 2.0 + Vector3.UP * 3.0
			var a = TAU * k / 4.0 + 0.5
			var g: Vector3 = pj.gp(p + Vector3(cos(a), 0, sin(a)) * 3.2)
			var v: Vector3 = p - g
			var fl := Vector3(v.x, 0, v.z)
			var s := clampf((fl.length() / 3.2 + maxf(0.5, v.y) / 3.0) * 0.5, 0.6, 2.0)
			KA.koy(pj, KA.kur(ID, "serit", s), g, fl.normalized() if fl.length() > 0.1 else Vector3.FORWARD)
			Sfx.play("water", g, 0.9 + k * 0.05)
			if x != null and pj.live(x):
				var last = k == 3
				KA.koy(pj, KA.kur(ID, "patla", 0.7 if not last else 1.0), p, -v.normalized())
				x.take_hit(pj.inf(cc, ID, 1.0 if last else 0.45, {"knock": 8.0 if last else 1.0, "launch": 4.0 if last else 2.5, "kind": "heavy", "element": "suiton", "hitstop": 0.05, "dir": v.normalized()}))
				pj.st(x, "wet", 8.0))


# ================================================================ Kaisui Hōdan
## Rakibin 9 m üstünde dört yandan akan sularla kütle toplanır, 0.55 sn sonra iner; yayvan çöküş çevreyi ezer ve ıslatır
static func kaisui_hodan(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_kaisui_hodan"
	var tt = pj.tg(c, t, 24.0)
	pj.busy(c, 0.9)
	var d: Vector3 = pj._face(c, tt)
	pj._yama_seal(c)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var at: Vector3 = pj.gp(tt.global_position) if tt else pj.gp(c.global_position + d * 10.0)
	var top = at + Vector3.UP * 9.0
	KA.koy(pj, KA.kur(ID, "topla"), top, d)
	var ball = KA.kur(ID, "kutle")
	ball.dogus = 0.45
	KA.koy(pj, ball, top, d)
	Sfx.play("water", c.global_position, 0.7)
	pj.after(0.55, func():
		if not is_instance_valid(ball):
			return
		var x = tw.get_ref() if tw else null
		var p: Vector3 = pj.gp(x.global_position) if x != null and pj.live(x) else at
		var t2 = ball.create_tween()
		t2.tween_property(ball, "global_position", p + Vector3.UP * 2.0, 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		t2.tween_callback(ball.queue_free))
	pj.after(0.78, func():
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		var p: Vector3 = pj.gp(x.global_position) if x != null and pj.live(x) else at
		KA.koy(pj, KA.kur(ID, "cok"), p, d)
		KA.iz(pj, ID, p, Vector2(9.0, 9.0), 25.0)
		SavasSuyu.bas(p, 8.0)
		pj.shake(0.8)
		Sfx.play("water", p, 0.4)
		if cc == null or not pj.live(cc):
			return
		for e in pj.enemies_near(cc, p, 4.2):
			e.take_hit(pj.inf(cc, ID, 2.3 if e == x else 1.2, {"knock": 4.0, "launch": -4.0, "kind": "heavy", "element": "suiton", "stun": 1.0, "hitstop": 0.1}))
			pj.st(e, "wet", 8.0))


# ================================================================ Suijun
## Su topu önde açılıp dönen dikey kalkan olur (3.5 sn): açılırken yakındakini iter, önden gelen mermileri yutar, darbeleri keser
static func suijun(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_suijun"
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 18.0)
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "push", 1.6)
	var cw = weakref(c)
	var from: Vector3 = pj.hand_pos(c)
	var at: Vector3 = c.global_position + d * 2.2
	var ball = KA.kur(ID, "top")
	KA.koy(pj, ball, from, d)
	var bt = ball.create_tween()
	bt.tween_property(ball, "global_position", at + Vector3.UP * 1.1, 0.15).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	bt.tween_callback(ball.queue_free)
	Sfx.play("water", from, 1.2)
	var DUR = 3.5
	var disc = KA.kur(ID, "kalkan")
	disc.dogus = 0.2
	disc.visible = false
	KA.koy(pj, disc, c.global_position + d * 2.0 + Vector3.UP * 1.1, d)
	pj.after(0.15, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		if is_instance_valid(disc):
			disc.visible = true
		for e in pj.enemies_near(cc, at, 3.4):
			var v: Vector3 = e.global_position - cc.global_position
			v.y = 0
			e.take_hit(pj.inf(cc, ID, 0.8, {"knock": 18.0, "launch": 2.0, "kind": "heavy", "element": "suiton", "dir": v.normalized() if v.length() > 0.1 else d}))
			pj.st(e, "wet", 6.0))
	var disc_kutu := [disc]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var wall = func(_i, _k):
		var disc_can = VFX.canli(disc_kutu)
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		if is_instance_valid(disc_can):
			disc_can.global_position = cc.global_position + d * 2.0 + Vector3.UP * 1.1
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(p) and p.get("shooter") != cc:
				var v: Vector3 = p.global_position - cc.global_position
				if v.length() < 3.0 and Vector3(v.x, 0, v.z).normalized().dot(d) > 0.3:
					if is_instance_valid(disc_can):
						KA.koy(pj, KA.kur(ID, "yut"), p.global_position, d)
					p.queue_free()
	var disc_kutu2 := [disc]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(DUR, 0.05, wall, func():
		var disc_can = VFX.canli(disc_kutu2)
		if is_instance_valid(disc_can):
			var q: Vector3 = disc_can.global_position
			disc_can.queue_free()
			var g: Vector3 = pj.gp(q)
			KA.koy(pj, KA.kur(ID, "cokus"), g, d)
			SavasSuyu.bas(g, 2.0)
			Sfx.play("water", g, 0.8))
	var mods = {"armor": 0.55, "_name": "Suijun", "_desc": "su kalkanı önünde: gelen darbeler kesilir"}
	if c is Player:
		Buffs.add(ID, DUR, mods)
	elif c.has_method("add_buff"):
		c.add_buff(ID, DUR, mods)
