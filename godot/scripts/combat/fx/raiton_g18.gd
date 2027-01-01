extends RefCounted
## Raiton grup 18. Görünen her şey Blender'dan: plan/blender/raiton/grup_s.py (2. tur canlı şimşek dili).
## Hasar, menzil, süre, sersemletme eski kayıttaki (RaitonFXF / LightningFX) değerlerle; yalnız görünüş ve ses yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const G1 = preload("res://scripts/combat/fx/raiton_g1.gd")
const KAKA := Color(0.7, 0.88, 1.0)
const KAMUI := Color(0.55, 0.5, 0.75)
const NUKITE := Color(1.0, 0.9, 0.55)


static func _bag(pj: Node, c: Node3D, id: String, ad: String, kemik: String, sn: float, olc := 1.0) -> Node3D:
	var ba = pj.bone_attach(c, kemik)
	if ba == null:
		return null
	var n = KA.kur(id, ad, olc / maxf(1.0, VFX.yog), {"omur": sn, "sonme": 0.1})
	ba.add_child(n)
	pj.free_after(sn + 0.1, ba)
	return n


# ================================================================ Kamui Raikiri
static func kamui_raikiri(pj, c: Node3D, t: Node3D) -> void:
	const ID := "kamui_raikiri"
	var tt = pj.tg(c, t, 14.0)
	pj.busy(c, 1.1)
	_bag(pj, c, ID, "el", "RightHand", 0.9)
	_bag(pj, c, ID, "girdap", "RightHand", 0.9, 0.6)
	pj.after(0.45, func():
		if not pj.live(c):
			return
		if c is Player:
			c.combat.invuln = maxf(c.combat.invuln, 0.35)   # geçirgen yaklaşma
		var m = c.get("model")
		MsArts.ghost(m, 0.5)
		pj.after(0.3, func(): MsArts.ghost(m, 0.0))
		var d: Vector3 = pj.fwd(c, tt)
		var dest: Vector3 = pj.gp(tt.global_position - d * 1.1) if pj.live(tt) else pj.gp(c.global_position + d * 8.0)
		pj._face(c, tt)
		pj.anim(c, "dash", 1.6)
		var from: Vector3 = c.global_position
		var dash = c.create_tween()
		var c_k := [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
		dash.tween_method(func(x: float):
			var c_g: Node3D = VFX.canli(c_k)
			if pj.live(c_g):
				var q: Vector3 = from.lerp(dest, x)
				q.y = maxf(q.y, Game.jutsu_floor_at(q).y)
				c_g.global_position = q
				if "velocity" in c_g:
					c_g.velocity = Vector3.ZERO, 0.0, 1.0, 0.16)
		pj.after(0.18, func():
			if not pj.live(c):
				return
			pj.anim(c, "jab", 2.0)
			var at: Vector3 = c.global_position + Vector3.UP * 1.1 + d * 1.2
			RaitonLib.wet_shock(at, 1.6)
			KA.koy(pj, KA.kur(ID, "delis"), at, d)   # delip geçen kara diken + kara dallar
			G1._isik(pj, at, 6.0, 12.0, 0.25, KAMUI)
			var kinf = pj.inf(c, ID, 3.0, {"knock": 8.0, "kind": "heavy", "element": "raiton", "stun": 0.8, "hitstop": 0.12})
			var hs = pj.enemies_near(c, at, 2.4)
			for h in hs:
				MsArts.kamui_warp(c, h, kinf, at)
				G1._isabet(h, ID, 0.8)
			if hs.is_empty():   # boşa: Kamui girdabı havada döner
				var g = KA.kur(ID, "girdap", 2.6, {"omur": 0.5, "sonme": 0.15})
				KA.koy(pj, g, at, d)
			pj.shake(0.6)))
	Sfx.play("chidori", c.global_position, 1.0)


# ================================================================ Raikiri
static func raikiri(pj, c: Node3D, t: Node3D) -> void:
	const ID := "raikiri"
	var m = Jutsu._mult(c) * Jutsu._elem_bonus(c, "raiton")
	# kanon: Sharingan olmadan güvenle kullanılamaz (tünel görüşü). Sharingan yoksa: hasar düşük ve karşı darbeye açık
	var has_sh := false
	if c is Player and c.combat and c.combat.modes and c.combat.modes.get("eyes"):
		var ey = c.combat.modes.eyes
		has_sh = ey.active and (ey._kind("sag") in [1, 4, 5] or ey._kind("sol") in [1, 4, 5])
	elif c.has_meta("eyes"):
		has_sh = int(c.get_meta("eyes").get("kind", 0)) in [1, 4, 5]
	if not has_sh:
		m *= 0.75
		if c is Player:
			Hud.msg("Sharingan olmadan Raikiri: tünel görüşü — karşı saldırıya açıksın!", Color(1, 0.7, 0.4), 2.0)
			Buffs.add("tunel_gorus", 2.5, {"armor": 1.4, "_name": "Tünel Görüşü"})
	var info := {"dmg": 40.0 * m, "element": "raiton", "knock": 16.0, "launch": 3.0, "kind": "heavy", "hitstop": 0.14, "stun": 1.2}
	var hand := Node3D.new()
	Jutsu._palm(c, hand)
	hand.add_child(KA.kur(ID, "el", 1.0 / maxf(1.0, VFX.yog), {"omur": 2.0, "sonme": 0.15}))
	var isik := OmniLight3D.new()
	isik.light_color = KAKA
	isik.light_energy = 2.6
	isik.omni_range = 7.0
	hand.add_child(isik)
	Sfx.play("chidori", c.global_position)
	Jutsu._pose_chidori_charge(c)
	KA.koy(pj, KA.kur(ID, "yer", 1.0, {"omur": 0.5, "sonme": 0.05}), pj.gp(c.global_position), c.face_dir())
	var cw: WeakRef = weakref(c)
	var hw: WeakRef = weakref(hand)
	var tid: int = t.get_instance_id() if is_instance_valid(t) else 0
	var st := {"t": 0.0, "done": false, "ran": false, "p0": Vector3.ZERO}
	pj.after(0.5, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		st["p0"] = pj.gp(cc.global_position)
		var timer := Timer.new()
		timer.wait_time = 1.0 / 60.0
		cc.add_child(timer)
		timer.timeout.connect(func():
			var cx = cw.get_ref()
			var tt = instance_from_id(tid) if tid != 0 and is_instance_id_valid(tid) else null
			st["t"] += 1.0 / 60.0
			if bool(st["done"]) or cx == null:
				timer.queue_free()
				return
			var d: Vector3
			if cx is Player:
				d = Jutsu._aim_flat(cx, tt)
				cx.facing = atan2(-d.x, -d.z)
			elif tt and is_instance_valid(tt) and not tt.is_dead():
				d = G1._yassi(tt.global_position - cx.global_position)
			else:
				d = cx.face_dir()
			cx.velocity = d * 36.0
			if cx is Player:
				cx.combat.action = "cast"
				cx.combat.t = -10.0
			if cx.get("model"):
				if not bool(st["ran"]):
					st["ran"] = true
					Jutsu._pose_chidori_run(cx)
				cx.model.play("run", 0.08, 1.9)
			var g: Vector3 = pj.gp(cx.global_position)
			if (g - Vector3(st["p0"])).length() > 1.2:   # hücumda dağlanmış oluk
				var p0: Vector3 = st["p0"]
				KA.iz(pj, ID, (p0 + g) * 0.5, Vector2(0.6, p0.distance_to(g)), 6.0, G1._yassi(g - p0), 1.0, "oluk_iz")
				st["p0"] = g
			var pt: Vector3 = cx.global_position + Vector3.UP * 1.1 + d * 1.0
			var hits = Combat.hit_sphere(cx, pt, 1.0, info)
			if not hits.is_empty() or float(st["t"]) > 0.6:
				st["done"] = true
				Jutsu._palm_release(cx)
				if cx.get("model") and cx.model.get("overlay"):
					cx.model.overlay.set_pose("cast", 0.0)
				if cx is Player:
					cx.combat.action = ""
				cx.velocity = Vector3.ZERO
				if not hits.is_empty():
					KA.koy(pj, KA.kur(ID, "yar"), pt, d)
					KA.iz(pj, ID, pj.gp(pt), Vector2(4.8, 4.8) * VFX.yog, 9.0, d)
					G1._isik(pj, pt, 12.0, 20.0, 0.5, KAKA)
					for e in hits:
						if e is Node3D:
							G1._isabet(e, ID, 1.0)
					pj.shake(1.0)
					Sfx.play("boom", pt, 1.2)
				var h = hw.get_ref()
				if h != null:
					var tw2 = h.create_tween()
					tw2.tween_property(h, "scale", Vector3.ONE * 0.01, 0.2)
					tw2.tween_callback(h.queue_free)
				timer.queue_free())
		timer.start())


# ================================================================ Raikiri: Sōraishin
static func raikiri_soraishin(pj, c: Node3D, t: Node3D) -> void:
	const ID := "raikiri_soraishin"
	var tt = pj.tg(c, t, 14.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Raikiri: Sōraishin: hedef yok", Color(0.8, 0.9, 1.0))
		return
	pj.busy(c, 2.5)
	var cw: WeakRef = weakref(c)
	var tw: WeakRef = weakref(tt)
	var d: Vector3 = pj._face(c, tt)
	var side: Vector3 = d.cross(Vector3.UP).normalized()
	var chain := {"pts": []}
	# 1) toprağa dalar, hedefin dibinden çıkar: çeneye yumruk
	KA.koy(pj, KA.kur(ID, "toprak", 0.7), pj.gp(c.global_position), d)
	c.global_position = pj.gp(tt.global_position - d * 1.1)
	KA.koy(pj, KA.kur(ID, "toprak"), pj.gp(c.global_position), d)
	Sfx.play("earth", c.global_position, 1.2)
	pj.anim(c, "hook", 2.0)
	tt.take_hit(pj.inf(c, ID, 0.3, {"knock": 0.0, "launch": 4.0, "kind": "heavy", "hitstop": 0.06, "stun": 2.4, "melee": true}))
	# 2) geri sıçrar: Raikiri iki ele bölünür
	pj.after(0.22, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		if cc is CharacterBody3D:
			cc.velocity = -d * 15.0 + Vector3.UP * 4.0
		pj.anim(cc, "seal", 1.6)
		_bag(pj, cc, ID, "el", "RightHand", 2.1)
		_bag(pj, cc, ID, "el", "LeftHand", 2.1)
		Sfx.play("chidori", cc.global_position, 1.1))
	# 3) dalış: ilk Raikiri havaya atar
	pj.after(0.72, func():
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		var dd: Vector3 = pj._face(cc, x)
		var gap: float = cc.global_position.distance_to(x.global_position)
		MsArts._dash_to(cc, Jutsu._ground(cc.global_position + dd * maxf(0.0, gap - 1.4)) + Vector3.UP * 0.05, 0.12)
		pj.anim(cc, "cross", 2.0)
		pj.after(0.14, func():
			var c2 = cw.get_ref()
			var x2 = tw.get_ref()
			if c2 == null or x2 == null or not pj.live(c2) or not pj.live(x2):
				return
			var o: Vector3 = x2.global_position + Vector3.UP * 1.1
			x2.take_hit(pj.inf(c2, ID, 0.7, {"knock": 0.0, "launch": 13.0, "kind": "heavy", "element": "raiton", "hitstop": 0.1, "stun": 2.0, "melee": true}))
			KA.koy(pj, KA.kur(ID, "vur", 1.4), o, dd)
			G1._isabet(x2, ID, 0.6)
			(chain["pts"] as Array).append(o)
			Sfx.play("thunder", o, 1.4)))
	# 4) havada zikzak: bir sağdan bir soldan, her geçiş düz sert ışık çizgisi
	var prev := {"p": Vector3.ZERO}
	for k in 4:
		pj.after(1.12 + k * 0.17, func():
			var cc = cw.get_ref()
			var x = tw.get_ref()
			if cc == null or x == null or not pj.live(cc) or not pj.live(x):
				return
			if "velocity" in x:
				x.velocity = Vector3.UP * 5.0
			var sgn := 1.0 if k % 2 == 0 else -1.0
			var np: Vector3 = x.global_position + side * sgn * 1.3 + Vector3.UP * 0.3
			var from: Vector3 = prev["p"] if k > 0 else cc.global_position + Vector3.UP * 1.1
			cc.global_position = np
			if cc is CharacterBody3D:
				cc.velocity = Vector3.UP * 2.0
			pj._face(cc, x)
			var to: Vector3 = np + Vector3.UP * 1.1
			prev["p"] = to
			if from.distance_to(to) > 0.2:   # düz çizgi: yalnız boyuna gerilir
				var cz = KA.kur(ID, "cizgi", 1.0, {"omur": 0.4, "sonme": 0.15})
				KA.koy(pj, cz, from, to - from)
				cz.scale = Vector3(1.0, 1.0, from.distance_to(to))
			(chain["pts"] as Array).append(to)
			pj.anim(cc, "cross" if k % 2 == 0 else "hook", 2.4)
			x.take_hit(pj.inf(cc, ID, 0.2, {"knock": 0.0, "launch": 3.0, "kind": "light", "element": "raiton", "hitstop": 0.04, "melee": true}))
			KA.koy(pj, KA.kur(ID, "vur"), x.global_position + Vector3.UP * 1.1, side * sgn)
			Sfx.play("chidori", np, 1.6, 0.4))
	# 5) tepeden ikinci Raikiri: yere çakar
	pj.after(1.12 + 4 * 0.17 + 0.14, func():
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		cc.global_position = x.global_position + Vector3.UP * 1.7 - d * 0.3
		if cc is CharacterBody3D:
			cc.velocity = Vector3.DOWN * 18.0
		pj.anim(cc, "cross", 1.8)
		var g: Vector3 = pj.gp(x.global_position)
		x.take_hit(pj.inf(cc, ID, 1.0, {"knock": 0.0, "launch": -24.0, "kind": "heavy", "element": "raiton", "hitstop": 0.16, "stun": 1.0, "melee": true, "attacker": cc}))
		KA.koy(pj, KA.kur(ID, "cak"), g, d)
		KA.iz(pj, ID, g, Vector2(4.8, 4.8) * VFX.yog, 9.0, d)
		G1._isik(pj, g + Vector3.UP, 10.0, 14.0, 0.3, KAKA)
		G1._isabet(x, ID, 1.0)
		pj.shake(0.9)
		Sfx.play("thunder", g, 1.0))


# ================================================================ Jigokuzuki: Ippon Nukite
static func jigokuzuki_ippon_nukite(pj, c: Node3D, t: Node3D) -> void:
	const ID := "jigokuzuki_ippon_nukite"
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 1.2)
	pj._face(c, tt)
	Sfx.play("chidori", c.global_position, 1.2)
	_bag(pj, c, ID, "topla", "RightHand", 0.6)
	pj.after(0.6, func():
		if not pj.live(c):
			return
		var dd: Vector3 = pj._face(c, tt)   # tek hamlede hedefe atılır (en çok 12 m)
		var gap: float = c.global_position.distance_to(tt.global_position) if tt and is_instance_valid(tt) else 6.0
		var dist: float = minf(maxf(0.0, gap - 1.2), MsArts._free_dist(c.global_position + Vector3.UP, dd, 12.0))
		pj.anim(c, "cross", 2.2)
		_bag(pj, c, ID, "igne", "RightHand", 0.35)
		MsArts._dash_to(c, Jutsu._ground(c.global_position + dd * dist) + Vector3.UP * 0.05, 0.2)
		var state := {"hit": false}
		var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pj.every(0.35, 1.0 / 60.0, func(_i, _k):
			var c_can: Node3D = VFX.canli(c_kutu)
			if state["hit"] or not pj.live(c_can):
				return
			var hs = pj.hit(c_can, c_can.global_position + Vector3.UP * 1.2 + dd * 1.0, 1.3, pj.inf(c_can, ID, 4.2, {"knock": 14.0, "kind": "heavy", "element": "raiton", "melee": true, "armor_break": 0.5, "unblockable": true, "hitstop": 0.16, "attacker": c_can}))
			if hs.size() > 0:
				state["hit"] = true
				var o: Vector3 = hs[0].global_position + Vector3.UP * 1.1
				KA.koy(pj, KA.kur(ID, "delis"), o, dd)
				G1._isik(pj, o, 8.0, 10.0, 0.25, NUKITE)
				for e in hs:
					if e is Node3D:
						G1._isabet(e, ID, 1.0)
				if "velocity" in c_can:
					c_can.velocity = Vector3.ZERO
				pj.shake(0.8)
				Sfx.play("thunder", o, 1.3), Callable()))


# ================================================================ Kirin (Jutsu otomatik yüklemesi: js türsüz)
static func kirin(js, c: Node3D, t: Node3D) -> void:
	const ID := "kirin"
	var tg = js._tg(c, t, 45.0)
	var pos: Vector3 = tg.global_position if tg else js._ground(js._aim_ground(c, t, 20.0, 40.0))
	var fw: Vector3 = js._aim_flat(c, t)
	# ref refs/kirin/Kirin.png: hedefin üstünde gökyüzünü kaplayan dönen fırtına tavanı, altında beyaz damar şimşekler
	var cloud_at: Vector3 = js._ground(pos) + Vector3.UP * 30.0 + fw * 10.0
	Sfx.play("thunder", cloud_at, 0.6)
	if Game.world and Game.world.get("env"):   # gök gerçekten kararır; hava sistemi bulutu kendi hızıyla dağıtır
		Game.world.env.overcast = maxf(float(Game.world.env.overcast), 1.0)
	KA.koy(js, KA.kur(ID, "bulut", 1.0, {"omur": 3.4, "sonme": 0.6, "dogus": 0.6}), cloud_at)
	KA.koy(js, KA.kur(ID, "damar", 1.0, {"omur": 3.0, "sonme": 0.2, "dogus": 0.5}), cloud_at)
	var hold := {}
	# Kirin bulutun altından belirir: cepheden atana bakan dev baş, kükrer (dalıştan önce ~1 sn görünür)
	js.get_tree().create_timer(0.35).timeout.connect(func():
		var hd = KA.kur(ID, "ejder", 1.2, {"omur": 2.0, "sonme": 0.1, "dogus": 0.25})
		js.add_child(hd)
		var bas: Vector3 = js._ground(pos) + Vector3.UP * 11.0 + fw * 4.0
		hd.global_position = bas + Vector3.UP * 6.0
		var bak: Vector3 = c.global_position + Vector3.UP * 9.0 if is_instance_valid(c) else bas - fw
		hd.look_at(bak, Vector3.UP)
		hold["h"] = hd
		var ctw = hd.create_tween()
		ctw.tween_property(hd, "global_position", bas, 0.6).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		Sfx.play("thunder", bas, 0.9))
	# Kirin hedefe dalar, ışık sütunu olur (ref Kirin2.png)
	js.get_tree().create_timer(1.4).timeout.connect(func():
		if tg and is_instance_valid(tg):
			pos = tg.global_position
		var head = hold.get("h")
		if head == null or not is_instance_valid(head):
			return
		var start: Vector3 = head.global_position
		var tw = head.create_tween()
		var head_kutu := [head]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		tw.tween_method(func(k: float):
			var head_can = VFX.canli(head_kutu)
			if not is_instance_valid(head_can):
				return
			var p: Vector3 = start.lerp(pos, k * k)
			head_can.global_position = p
			if pos.distance_to(p) > 0.5:
				head_can.look_at(pos, Vector3.UP if absf((pos - p).normalized().y) < 0.98 else Vector3.RIGHT), 0.0, 1.0, 0.8)
		tw.tween_callback(func():
			var g: Vector3 = js._ground(pos)
			KA.koy(js, KA.kur(ID, "carp"), g)
			KA.koy(js, KA.kur(ID, "kesek"), g)
			KA.iz(js, ID, g, Vector2(22.0, 22.0) * VFX.yog, 14.0)
			G1._isik(js, g + Vector3.UP * 4.0, 16.0, 45.0, 0.9, Color(0.55, 0.95, 1.0))
			for e in Combat.hit_sphere(c, pos + Vector3.UP, 7.0, js._inf(c, ID, 3.0, {"stun": 2.0, "knock": 18.0, "launch": 8.0})):
				if e is Node3D:
					G1._isabet(e, ID, 1.2)
			Sfx.play("thunder", pos, 1.0)
			Sfx.play("boom", pos, 0.6)
			if Game.world:
				Game.world.env.add_shake(2.0)
			if is_instance_valid(head):
				head.queue_free()))
