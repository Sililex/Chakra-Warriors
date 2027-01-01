extends RefCounted
## Suiton grup 17: Gōsuikyaku, Mujin Meisai, Mizu Tatsumaki, Dekisui Suihō, Suika Bakusō. Görünen su Blender'dan
## (plan/blender/suiton/grup17.py; boya madde.py + shaders/suiton). Mekanik ve sayılar eski SuitonFXB / E / F ile aynı
## (kullanıcı 2026-12-22: "yalnız görüntü ve ses, ad ve mekanik aynı").

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


# ================================================================ Gōsuikyaku
## Su bacaklara pompalanır (uyluk kemikleri şişer, 10 sn hız + yakın dövüş), sonra düz hatta sıçrayıp tek tekme: önüne su konisi açılır
static func gosuikyaku(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_gosuikyaku_no_jutsu"
	var tt = pj.tg(c, t, 16.0)
	var m = c.get("model")
	var ov = m.overlay if m and m.get("overlay") else null
	if c is Player:
		Buffs.add("gosuikyaku", 10.0, {"speed": 1.25, "melee": 1.2, "_name": "Gōsuikyaku", "_desc": "su pompalanmış bacak kasları"})
	elif c.has_method("add_buff"):
		c.add_buff("gosuikyaku", 10.0, {"speed": 1.25, "melee": 1.2})
	if ov:
		var bones = ["RightUpperLeg", "LeftUpperLeg"]
		var mw = weakref(m)
		var setb = func(x: float):
			var mm = mw.get_ref()
			if mm != null and mm.get("overlay"):
				for bn in bones:
					mm.overlay.bulk[bn] = x
		var tw = c.create_tween()
		tw.tween_method(setb, 1.0, 2.1, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_interval(9.4)
		tw.tween_method(setb, 2.1, 1.0, 0.3)
		tw.tween_callback(func():
			var mm = mw.get_ref()
			if mm != null and mm.get("overlay"):
				for bn in bones:
					mm.overlay.bulk.erase(bn))
	var bon = KA.kur(ID, "boncuk")
	c.add_child(bon)
	var dam = KA.kur(ID, "damla", 1.0, {"omur": 9.6, "sonme": 0.3})   # şişkin bacaklardan damlayan su
	c.add_child(dam)
	pj.busy(c, 0.85)
	pj.anim(c, "crouch", 2.0)
	Sfx.play("water", c.global_position, 1.3)
	var cw = weakref(c)
	var tw2 = weakref(tt) if tt else null
	var go = func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw2.get_ref() if tw2 else null
		var g0 = pj.gp(cc.global_position)
		var d = pj._jump_at(cc, x if x != null and pj.live(x) else null, 1.5, 44.0)   # düz hatta sıçrama
		pj._kick_pose(cc, 0.45)
		Sfx.play("whoosh", cc.global_position, 0.8)
		KA.koy(pj, KA.kur(ID, "itki"), g0, _duz(d))
		var s = {"hit": false}
		var fly = func(_i, _k):
			var c2 = cw.get_ref()
			if c2 == null or not pj.live(c2) or s["hit"]:
				return
			var hs = pj.hit(c2, c2.global_position + Vector3.UP * 1.0 + d * 1.4, 1.9, pj.inf(c2, ID, 3.2, {"knock": 22.0, "launch": 4.0, "kind": "heavy", "hitstop": 0.14, "melee": true, "stun": 0.8}))
			if hs.size() > 0:
				s["hit"] = true
				if c2 is CharacterBody3D:
					c2.velocity = Vector3.ZERO
				var o: Vector3 = hs[0].global_position + Vector3.UP * 1.0
				KA.koy(pj, KA.kur(ID, "koni"), o - d * 0.6, d)
				pj.shake(0.6)
				Sfx.play("punch", o, 0.6)
				Sfx.play("water", o, 0.9)
		pj.every(0.4, 1.0 / 60.0, fly, Callable())
	pj.after(0.32, go)


# ================================================================ Mujin Meisai
## Beden ince su zarıyla kaplanır, ışığı kırıp görünmez olur (süre teknik rütbesinden); yakındaki düşmanlar izi kaybeder
static func _gorunus(m: Node) -> Array:
	var o := []
	var st := [m]
	while not st.is_empty():
		var n = st.pop_back()
		if n is GeometryInstance3D:
			o.append(n)
		st.append_array(n.get_children())
	return o


static func mujin_meisai(pj, c: Node3D, _t: Node3D) -> void:
	const ID := "mujin_meisai"
	var d: Dictionary = Data.jutsu.get("mujin_meisai", {})
	if d.is_empty():
		return
	var tier = int(d.get("tier", 2))
	var dur = 8.0 + tier * 2.0
	Buffs.add("stealth_" + String(d.get("id", "")), dur, {"stealth": 1.0})
	for f in pj.get_tree().get_nodes_in_group("fighters"):
		if Combat.hostile(c, f) and f.global_position.distance_to(c.global_position) < 30 and f.has_method("lose_target"):
			f.lose_target(dur * 0.5)
	var hide_t := minf(dur, 4.0)
	Sfx.play("water", c.global_position, 1.6)
	c.add_child(KA.kur(ID, "ort"))
	var m = c.get("model")
	if not m:
		return
	var geos = _gorunus(m)
	var orig = {}
	for gi in geos:
		orig[gi] = gi.transparency
	var cw = weakref(c)
	var mw = weakref(m)
	var tw = m.create_tween()
	tw.tween_interval(0.35)
	tw.tween_callback(func():
		var cc = cw.get_ref()
		if cc != null:
			KA.koy(pj, KA.kur(ID, "sil"), pj.gp(cc.global_position), Vector3.FORWARD))
	tw.tween_method(func(v: float):
		for gi in geos:
			if is_instance_valid(gi):
				gi.transparency = lerpf(float(orig[gi]), 1.0, v), 0.0, 1.0, 0.5).set_ease(Tween.EASE_IN)
	tw.tween_callback(func():
		var mm = mw.get_ref()
		if mm != null:
			mm.visible = false)
	pj.get_tree().create_timer(hide_t).timeout.connect(func():
		var cc = cw.get_ref()
		var mm = mw.get_ref()
		if cc != null and mm != null:
			mm.visible = true
			cc.add_child(KA.kur(ID, "cik"))
			var tb = mm.create_tween()
			tb.tween_method(func(v: float):
				for gi in geos:
					if is_instance_valid(gi):
						gi.transparency = lerpf(1.0, float(orig[gi]), v), 0.0, 1.0, 0.45).set_ease(Tween.EASE_OUT))


# ================================================================ Mizu Tatsumaki
## Yapanın çevresinde 2 sn dönen su hortumu: içindekini döndürüp savurur, dışarıdan atılanı sektirir; sonunda dışa yıkılır
static func mizu_tatsumaki(pj, c: Node3D, _t: Node3D) -> void:
	const ID := "mizu_tatsumaki"
	pj.busy(c, 2.2)
	pj._yama_seal(c)
	Sfx.play("water", c.global_position, 0.7)
	var cw = weakref(c)
	var R := 2.6
	var H := 5.0
	var root := Node3D.new()
	pj.get_tree().current_scene.add_child(root)
	root.global_position = pj.gp(c.global_position)
	root.add_child(KA.kur(ID, "kalk"))
	var gir = KA.kur(ID, "girdap")
	gir.dogus = 0.35
	root.add_child(gir)
	var root_kutu := [root]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var spin = func(i, _k):
		var root_can = VFX.canli(root_kutu)
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var g = pj.gp(cc.global_position)
		if "velocity" in cc:
			cc.velocity = Vector3.ZERO
		if is_instance_valid(root_can):
			root_can.global_position = g
		if i % 4 == 0:
			for e in pj.enemies_near(cc, g, R + 0.9):
				var v: Vector3 = e.global_position - g
				v.y = 0.0
				e.take_hit(pj.inf(cc, ID, 0.27, {"knock": 7.0, "launch": 3.0, "kind": "heavy", "element": "suiton", "hitstop": 0.02, "dir": v.normalized()}))
				pj.st(e, "wet", 6.0)
		for p in pj.get_tree().get_nodes_in_group("projectiles"):   # girdap bariyerdir: dışarıdan atılan içeri giremez
			if is_instance_valid(p) and p.get("shooter") != cc:
				var pv: Vector3 = p.global_position - g
				if Vector2(pv.x, pv.z).length() < R + 0.5 and pv.y < H:
					KA.koy(pj, KA.kur(ID, "sek"), p.global_position, _duz(pv))
					p.queue_free()
	var root_kutu2 := [root]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var burst = func():
		var root_can = VFX.canli(root_kutu2)
		if is_instance_valid(root_can):
			root_can.queue_free()
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var g = pj.gp(cc.global_position)
		KA.koy(pj, KA.kur(ID, "yikil"), g, cc.face_dir())
		KA.iz(pj, ID, g, Vector2(7.2, 7.2), 15.0)
		SavasSuyu.bas(g, 4.0)
		for e in pj.enemies_near(cc, g, R + 2.0):
			var v: Vector3 = e.global_position - g
			v.y = 0.0
			e.take_hit(pj.inf(cc, ID, 0.7, {"knock": 16.0, "launch": 5.0, "kind": "heavy", "element": "suiton", "hitstop": 0.08, "stun": 1.0, "dir": v.normalized()}))
		Sfx.play("water", g, 0.5)
		pj.shake(0.4)
	pj.every(2.0, 0.05, spin, burst)


# ================================================================ Dekisui Suihō
## Koldan kopan su üç boncuk dizisi olarak kavis çizip hedefin başına akar, başı keseye alır: 4 sn nefessiz (yavaş, teknik atamaz,
## azar azar can); yapan 15 m'den uzaklaşır ya da düşerse su dağılır, sonuna dek tutulursa hedef bayılır
static func dekisui_suiho(pj, c: Node3D, t: Node3D) -> void:
	const ID := "dekisui_suiho_no_jutsu"
	var tt = pj.tg(c, t, 12.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Dekisui Suihō: suyun saracağı hedef yok", Color(0.6, 0.85, 1.0))
		return
	pj.busy(c, 0.7)
	pj._face(c, tt)
	pj.anim(c, "push", 1.4)
	Sfx.play("water", c.global_position, 1.4)
	var cw = weakref(c)
	var tw = weakref(tt)
	var bas_y = func(x: Node3D) -> float:
		return float(x.height) * 0.9 if "height" in x else 1.6
	var head_of = func(x: Node3D) -> Vector3:
		return x.global_position + Vector3.UP * float(bas_y.call(x))
	var from = pj.hand_pos(c)
	for k in 3:   # koldan kopan su: boncuk dizisi kavis çizerek başa akar
		pj.after(k * 0.05, func():
			var x = tw.get_ref()
			if x != null and pj.live(x):
				var to: Vector3 = head_of.call(x)
				var mid = (from + to) * 0.5 + Vector3.UP * (0.6 + k * 0.25) + (to - from).cross(Vector3.UP).normalized() * (k - 1) * 0.5
				var bd = KA.kur(ID, "ucus", 0.8)
				KA.koy(pj, bd, from, (mid - from).normalized())
				var bt = bd.create_tween()
				var bd_kutu := [bd]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
				bt.tween_method(func(u: float):
					var bd_can = VFX.canli(bd_kutu)
					if is_instance_valid(bd_can):
						var a: Vector3 = from.lerp(mid, u).lerp(mid.lerp(to, u), u)
						var v: Vector3 = a - bd_can.global_position
						bd_can.global_position = a
						if v.length() > 0.01:
							bd_can.global_basis = Basis.looking_at(v.normalized(), Vector3.UP if absf(v.normalized().y) < 0.98 else Vector3.RIGHT).scaled(Vector3.ONE * 0.8), 0.0, 1.0, 0.26).set_ease(Tween.EASE_IN)
				bt.tween_callback(bd.queue_free))
	var wrap = func():
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		var blob := Node3D.new()
		blob.add_child(KA.kur(ID, "kese"))
		blob.add_child(KA.kur(ID, "kabarcik"))
		blob.scale = Vector3.ONE * 0.3
		pj.attach(x, blob, 4.2, Vector3.UP * float(bas_y.call(x)), 1)
		var gt = blob.create_tween()
		gt.tween_property(blob, "scale", Vector3.ONE, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		Combat.popup_text(x.global_position + Vector3.UP * 2.6, "Nefes alamıyor!", Color(0.6, 0.85, 1.0))
		pj.st(x, "slow", 4.2)
		pj.st(x, "sealed", 4.2)   # nefessiz teknik atılamaz
		var bw = weakref(blob)
		var dagit = func(p: Vector3):
			KA.koy(pj, KA.kur(ID, "patla"), p, Vector3.FORWARD)
			SavasSuyu.bas(pj.gp(p), 1.0)
			Sfx.play("water", p, 1.1)
		var choke = func(i, _k):
			var c2 = cw.get_ref()
			var x2 = tw.get_ref()
			var b2 = bw.get_ref()
			if b2 == null or not b2.visible:
				return
			# su, kullanıcıdan uzaklaşınca ya da kullanıcı düşünce dağılır
			if c2 == null or x2 == null or not pj.live(c2) or not pj.live(x2) or c2.global_position.distance_to(x2.global_position) > 15.0:
				if x2 != null and is_instance_valid(x2):
					dagit.call(head_of.call(x2))
				b2.visible = false
				return
			if i % 4 == 3:
				x2.take_hit(pj.inf(c2, ID, 0.2, {"knock": 0.0, "launch": 0.0, "kind": "crush", "element": "suiton", "hitstop": 0.0, "pierce": true}))
		var faint = func():
			var x2 = tw.get_ref()
			var b2 = bw.get_ref()
			if x2 != null and pj.live(x2) and b2 != null and b2.visible:
				pj.st(x2, "stun", 2.0)   # sonuna dek tutulursa bayılır
				dagit.call(head_of.call(x2))
				b2.visible = false
				Combat.popup_text(x2.global_position + Vector3.UP * 2.6, "Bayıldı!", Color(0.6, 0.85, 1.0))
		pj.every(4.0, 0.1, choke, faint)
	pj.after(0.3, wrap)


# ================================================================ Suika Bakusō
## Beden suya erir, yerde akan göl olup 0.8 sn'de hedefin altına kayar (darbeler içinden geçer); orada kubbe gibi kabarıp patlar
static func suika_bakuso(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_suika_bakuso_no_jutsu"
	var tt = pj.tg(c, t, 16.0)
	pj.busy(c, 1.7)
	var d = pj._face(c, tt)
	var from = pj.gp(c.global_position)
	var to: Vector3 = pj.gp(tt.global_position) if tt else pj.gp(c.global_position + d * 8.0)
	var cw = weakref(c)
	var m = c.get("model")
	var mw = weakref(m) if m else null
	var yon := _duz(to - from)
	KA.koy(pj, KA.kur(ID, "eri"), from, yon)
	Sfx.play("water", from, 1.0)
	if c is Player:
		Buffs.add("suika_bakuso", 1.6, {"armor": 0.25, "_name": "Suika Bakusō", "_desc": "beden su: darbeler içinden geçer"})
	elif c.has_method("add_buff"):
		c.add_buff("suika_bakuso", 1.6, {"armor": 0.25})
	pj.after(0.22, func():
		var cc = cw.get_ref()
		var mm = mw.get_ref() if mw else null
		if cc != null and pj.live(cc) and mm != null:
			mm.visible = false)
	var gol = KA.kur(ID, "gol", 0.75)
	gol.dogus = 0.22
	KA.koy(pj, gol, from, yon)
	var gol_kutu := [gol]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var flow = func(i, k):
		var gol_can = VFX.canli(gol_kutu)
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var p = from.lerp(to, k)
		p.y = Game.jutsu_floor_at(p).y
		cc.global_position = p
		if "velocity" in cc:
			cc.velocity = Vector3.ZERO
		if is_instance_valid(gol_can):
			gol_can.global_position = p + Vector3.UP * 0.03
			gol_can.scale = Vector3.ONE * lerpf(1.0, 2.1, k)
		if i % 6 == 0:
			KA.iz(pj, ID, p, Vector2(1.8, 2.6) * lerpf(0.9, 1.6, k), 4.0, yon)
	var gol_kutu2 := [gol]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var rise = func():
		var gol_can = VFX.canli(gol_kutu2)
		var cc = cw.get_ref()
		var mm = mw.get_ref() if mw else null
		if mm != null:
			mm.visible = true
		if is_instance_valid(gol_can):
			gol_can.queue_free()
		if cc == null or not pj.live(cc):
			return
		var g = pj.gp(cc.global_position)
		for e in pj.enemies_near(cc, g, 3.4):
			pj.st(e, "slow", 1.0)
		KA.koy(pj, KA.kur(ID, "kubbe"), g, yon)   # kabaran su kubbesi (patlamadan önce)
		var boom = func():
			var c2 = cw.get_ref()
			if c2 == null or not pj.live(c2):
				return
			KA.koy(pj, KA.kur(ID, "patla"), g, yon)
			KA.iz(pj, ID, g, Vector2(11.0, 11.0), 20.0)
			SavasSuyu.bas(g, 6.0)
			for e in pj.enemies_near(c2, g, 3.8):
				var v: Vector3 = e.global_position - g
				v.y = 0.0
				e.take_hit(pj.inf(c2, ID, 4.0, {"knock": 12.0, "launch": 13.0, "kind": "heavy", "element": "suiton", "hitstop": 0.14, "dir": v.normalized()}))
				pj.st(e, "wet", 8.0)
			pj.shake(0.9)
			Sfx.play("boom", g, 0.9)
			Sfx.play("water", g, 0.5)
		pj.after(0.3, boom)
	pj.every(0.8, 1.0 / 30.0, flow, rise)
