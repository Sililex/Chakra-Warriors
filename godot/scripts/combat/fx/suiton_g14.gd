extends RefCounted
## Suiton grup 14: Jōki Bōi, Mizukurage, Kakuremino, Mizu Arare, Taihōdan. Görünen su Blender'dan (plan/blender/suiton/grup14.py;
## boya madde.py + shaders/suiton). Sayaç yok (CLAUDE.md 26): kalıcı olanlar yapanın chakrasıyla ve kendi doğasıyla biter.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const Kit = preload("res://scripts/combat/fx/alet_kit.gd")


static func _govde(id: String, ad: String, olcek := 1.0) -> Node3D:
	var h := Node3D.new()
	h.add_child(KA.kur(id, ad, olcek))
	return h


static func _ch(c: Node3D) -> float:
	return float(c.get("chakra")) if c.get("chakra") != null else 0.0


static func _ode(c: Node3D, m: float) -> void:
	c.set("chakra", maxf(0.0, _ch(c) - m))


# ================================================================ Jōki Bōi
## Kanon (Gengetsu): su + yağdan buhar adamı rakibe yürür, değince içindeki su buharlaşıp patlar; sonra eski boyuna büzülür
## ve yeniden patlamaya hazırdır. Sayaç yok: yapan chakra verdikçe (sn'de 2, patlama başı 6) yürür; yapan düşer / uzaklaşır /
## chakrası biterse birikintiye çözülür.
static func joki_boi(pj, c: Node3D, _t: Node3D) -> void:
	const ID := "joki_boi"
	pj.busy(c, 0.6)
	var at: Vector3 = pj.gp(c.global_position + c.face_dir() * 2.5)
	var yog: float = VFX.yog
	var boy := Node3D.new()
	pj.get_tree().current_scene.add_child(boy)
	boy.global_position = at
	var parca := {"n": KA.kur(ID, "olus", yog)}
	boy.add_child(parca.n)
	Sfx.play("water", at, 0.8)
	var st := {"hal": "olus", "t": 0.0}
	var degis := func(ad: String):
		if is_instance_valid(parca.n):
			parca.n.queue_free()
		parca.n = KA.kur(ID, ad, yog)
		boy.add_child(parca.n)
		st.hal = ad
		st.t = 0.0
	var tik := func(self_fn):
		var dt := 1.0 / 30.0
		if not is_instance_valid(boy):
			return
		st.t = float(st.t) + dt
		if not pj.live(c) or c.global_position.distance_to(boy.global_position) > 40.0 or _ch(c) < 1.0:
			KA.koy(pj, KA.kur("suiton_kakuremino", "erime", yog), boy.global_position, Vector3.FORWARD)   # suya çözülür
			SavasSuyu.bas(boy.global_position, 3.0 * yog)
			boy.queue_free()
			return
		_ode(c, 2.0 * dt)
		match st.hal:
			"olus":
				if st.t > 0.9:
					degis.call("yuru")
			"buzul":
				if st.t > 0.7:
					degis.call("yuru")
			"yuru":
				var el: Array = pj.enemies_near(c, boy.global_position, 25.0)
				if not el.is_empty():
					var hd: Node3D = el[0]
					var v: Vector3 = hd.global_position - boy.global_position
					v.y = 0.0
					if v.length() < 1.6 * yog and _ch(c) >= 6.0:
						_ode(c, 6.0)
						degis.call("patla")
						pj.hit(c, boy.global_position + Vector3.UP, 4.5 * sqrt(yog), pj.inf(c, ID, 1.8, {"knock": 16.0, "launch": 5.0, "kind": "heavy", "element": "suiton", "burn": 2.0}))
						pj.shake(0.8)
						Sfx.play("explode", boy.global_position, 0.9)
					elif v.length() > 0.1:
						var p: Vector3 = boy.global_position + v.normalized() * 3.2 * dt
						p.y = pj.gp(p).y
						boy.global_position = p
						boy.global_basis = Basis.looking_at(v.normalized(), Vector3.UP)   # Blender +Y = Godot -Z (KA.koy ile aynı): yüz rakibe
			"patla":
				if st.t > 0.8:
					degis.call("buzul")
		pj.after(dt, func(): self_fn.call(self_fn))
	tik.call(tik)


# ================================================================ Mizukurage
## Kanon: su denizanası yapanın ve yakındaki dostların göğsüne yapışır, dokunaçlarıyla yarayı sarar. Sayaç yok: yapan chakra
## verdikçe (denizanası başı sn'de 1) ve 20 m içinde kaldıkça iyileştirir; can dolunca ya da chakra bitince suya çözülür.
static func mizukurage(pj, c: Node3D, _t: Node3D) -> void:
	const ID := "iryo_suiton_mizukurage"
	pj.busy(c, 0.6)
	var hedefler: Array = [c]
	for f in Kit.fighters():
		if hedefler.size() >= 4:
			break
		if f != c and not f.is_dead() and not Combat.hostile(c, f) and f.global_position.distance_to(c.global_position) < 6.0:
			hedefler.append(f)
	Sfx.play("water", c.global_position, 0.9)
	for h in hedefler:
		var kok := Node3D.new()
		h.add_child(kok)
		kok.position = Vector3(0, 1.25 * float(h.get("height") if h.get("height") != null else 1.8) / 1.8, 0.22)
		kok.add_child(KA.kur(ID, "olus"))
		var st := {"i": 0}
		var bitir := func():
			if is_instance_valid(kok):
				var p := kok.global_position
				kok.queue_free()
				KA.koy(pj, KA.kur(ID, "dagil"), p, Vector3.FORWARD)
		pj.after(0.5, func():
			if is_instance_valid(kok):
				for ch in kok.get_children():
					ch.queue_free()
				kok.add_child(KA.kur(ID, "kurage")))
		var tik := func(self_fn):
			if not is_instance_valid(kok):
				return
			st.i = int(st.i) + 1
			if not pj.live(c) or not pj.live(h) or h.global_position.distance_to(c.global_position) > 20.0 or _ch(c) < 0.5 or float(h.hp) >= float(h.max_hp):
				bitir.call()
				return
			_ode(c, 0.5)
			pj.heal(h, 3.0 * VFX.yog)
			pj.after(0.5, func(): self_fn.call(self_fn))
		pj.after(0.5, func(): tik.call(tik))


# ================================================================ Kakuremino
## Kanon: yapan suya çözülüp birikintiye karışır; birikinti olarak yerinde ya da yürüyerek gizlenir. Sayaç yok: chakra verdikçe
## (sn'de 1) sürer; düşman 2.5 m'ye girince ya da teknik yeniden yapılınca birikintiden fışkırıp sıçrayışla vurur.
static func kakuremino(pj, c: Node3D, _t: Node3D) -> void:
	const ID := "suiton_kakuremino"
	if c.has_meta("kakuremino"):   # ikinci kez: çık ve vur
		c.set_meta("kakuremino_cik", true)
		return
	pj.busy(c, 0.4)
	var g: Vector3 = pj.gp(c.global_position)
	KA.koy(pj, KA.kur(ID, "erime"), g, Vector3.FORWARD)
	Sfx.play("water", g, 1.0)
	var m = c.get("model")
	c.set_meta("kakuremino", true)
	var bir := Node3D.new()
	pj.after(0.55, func():
		if not pj.live(c):
			return
		if m:
			m.visible = false
		pj.get_tree().current_scene.add_child(bir)
		bir.add_child(KA.kur(ID, "birikinti"))
		bir.global_position = pj.gp(c.global_position)
		var tik := func(self_fn):
			if not is_instance_valid(bir):
				return
			var cik: bool = not pj.live(c) or _ch(c) < 0.5 or c.has_meta("kakuremino_cik") or not pj.enemies_near(c, c.global_position, 2.5).is_empty()
			if cik:
				var p: Vector3 = bir.global_position
				bir.queue_free()
				c.remove_meta("kakuremino")
				if c.has_meta("kakuremino_cik"):
					c.remove_meta("kakuremino_cik")
				if is_instance_valid(c):
					var mm = c.get("model")
					if mm:
						mm.visible = true
				KA.koy(pj, KA.kur(ID, "cik"), p, Vector3.FORWARD)
				SavasSuyu.bas(p, 2.0)
				if pj.live(c):
					pj.hit(c, p + Vector3.UP, 2.6, pj.inf(c, ID, 0.6, {"knock": 8.0, "launch": 4.0, "kind": "heavy", "element": "suiton"}))
				Sfx.play("water", p, 1.3)
				return
			_ode(c, 0.1)
			if c is Player:
				Buffs.add("suiton_kakuremino", 0.3, {"stealth": 1.0})
			bir.global_position = pj.gp(c.global_position)   # birikinti yapanla birlikte kayar
			pj.after(0.1, func(): self_fn.call(self_fn))
		tik.call(tik))


# ================================================================ Mizu Arare
static func mizu_arare(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_mizu_arare"
	var tt = pj.tg(c, t, 26.0)
	pj.busy(c, 1.2)
	pj.anim(c, "push", 1.0)
	pj.after(0.2, func():
		if not pj.live(c):
			return
		Sfx.play("water", c.global_position, 1.5)
		var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		var tt_kutu := [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pj.every(0.9, 0.06, func(_i, _k):
			var c_can: Node3D = VFX.canli(c_kutu)
			var tt_can = VFX.canli(tt_kutu)
			if not pj.live(c_can):
				return
			var from: Vector3 = (pj.hand_pos(c_can, true) + pj.hand_pos(c_can, false)) * 0.5 + c_can.face_dir() * 0.35
			var dn: Vector3 = (pj.aim_at(c_can, tt_can, from).rotated(Vector3.UP, randf_range(-0.14, 0.14)) + Vector3.UP * randf_range(-0.05, 0.07)).normalized()
			pj.shot(c_can, from, dn, 36.0, _govde(ID, "mermi"), pj.inf(c_can, ID, 0.085, {"knock": 1.5, "kind": "light", "element": "suiton"}), null, false, 1.0, func(p, _h):
				KA.koy(pj, KA.kur(ID, "carp"), p, dn)), Callable()))


# ================================================================ Taihōdan
static func taihodan(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_taihodan"
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 1.0)
	pj.anim(c, "cast", 1.0)
	pj.after(0.3, func():
		if not pj.live(c):
			return
		var from: Vector3 = pj._mouth_pos(c) + c.face_dir() * 0.6
		var d: Vector3 = pj.aim_at(c, tt, from)
		pj.shot(c, from, d, 26.0, _govde(ID, "top"), pj.inf(c, ID, 1.3, {"knock": 12.0, "kind": "heavy", "element": "suiton", "wet": 4.0}), tt, false, 1.0, func(p, _h):
			var g: Vector3 = pj.gp(p)
			KA.koy(pj, KA.kur(ID, "carp"), g if p.y - g.y < 1.5 else p, d)
			KA.iz(pj, ID, g, Vector2(4.4, 4.4) * VFX.yog, 20.0)
			SavasSuyu.bas(g, 4.0 * VFX.yog)
			Sfx.play("water", p, 1.2, 0.6))
		Sfx.play("water", from, 0.9))
