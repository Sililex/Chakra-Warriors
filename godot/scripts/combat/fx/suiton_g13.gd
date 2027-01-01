extends RefCounted
## Suiton grup 13: Suirō Sameodori, Suikō Sandan, Hoshigaki Same, Mizu Shuriken, Suisandan. Görünen su Blender'dan
## (plan/blender/suiton/grup13.py; boya madde.py + shaders/suiton). Kare dizisi oynatıcısı katon_alev.gd.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _govde(id: String, ad: String, olcek := 1.0) -> Node3D:
	var h := Node3D.new()
	h.add_child(KA.kur(id, ad, olcek))
	return h


# ================================================================ Suirō Sameodori
## Kanon (Kisame + Samehada): yapanın çevresinde yerden yükselen su, rakibi de içine alan 25 m'lik dev su küresine döner; yapan içinde
## köpekbalığı gibi hızlı yüzer, içerideki rakipler ağırlaşır, boğulur, sürüdeki köpekbalıkları ısırır. Sayaç yok (CLAUDE.md 26):
## küre yapan chakra verdikçe (sn'de 4) ve içinde kaldıkça durur; çözülünce su sahaya taşar ve kalır (SavasSuyu).
static func sameodori(pj, c: Node3D, _t: Node3D) -> void:
	const ID := "suiro_sameodori_no_jutsu"
	var center: Vector3 = pj.gp(c.global_position)
	var R := 25.0
	var o := R / 9.0
	pj.busy(c, 0.9)
	KA.koy(pj, KA.kur(ID, "yuksel", o), center, Vector3.FORWARD)
	Sfx.play("water", center, 0.35)
	pj.shake(1.2)
	pj.after(1.15, func():
		if not pj.live(c):
			return
		var kure := KA.kur(ID, "kure", o)
		KA.koy(pj, kure, center, Vector3.FORWARD)
		var sharks: Array = []
		for k in 10:
			var s := KA.kur(ID, "balik", 1.0)
			pj.get_tree().current_scene.add_child(s)
			s.global_position = center + Vector3(randf_range(-6, 6), randf_range(3, 12), randf_range(-6, 6))
			sharks.append({"n": s, "ph": randf() * TAU, "r": randf_range(5.0, R - 4.0), "h": randf_range(2.0, R * 0.8), "sp": randf_range(0.5, 0.9) * (1.0 if k % 2 == 0 else -1.0), "atk": -1.0, "tg": null})
		var st := {"i": 0, "bite": 0.0}
		var bitir := func():
			for s in sharks:
				if is_instance_valid(s.n):
					s.n.queue_free()
			if is_instance_valid(kure):
				kure.bitir(0.2)
			if Game.world and Game.player:
				Game.world.env.set_tint(Color(0, 0, 0, 0))
			KA.koy(pj, KA.kur(ID, "dagil", o), center, Vector3.FORWARD)
			SavasSuyu.bas(center, 900.0)
			Sfx.play("water", center, 0.5)
		var tik := func(self_fn):
			var dt := 1.0 / 30.0
			st.i += 1
			if not pj.live(c) or c.global_position.distance_to(center) > R or float(c.get("chakra")) < 2.0:
				bitir.call()
				return
			c.set("chakra", float(c.get("chakra")) - 4.0 * dt)
			if c is Player:
				Buffs.add("sameodori", 0.2, {"speed": 1.4})
			var pl = Game.player
			if pl and is_instance_valid(pl) and Game.world:
				Game.world.env.set_tint(Color(0.0, 0.28, 0.55, 0.62) if pl.global_position.distance_to(center + Vector3.UP * R * 0.5) < R else Color(0, 0, 0, 0))
			var inside: Array = pj.enemies_near(c, center, R)
			st.bite = float(st.bite) - dt
			for s in sharks:
				var n: Node3D = s.n
				if not is_instance_valid(n):
					continue
				var goal: Vector3
				if float(s.atk) >= 0.0 and pj.live(s.tg):
					s.atk = float(s.atk) + dt
					goal = s.tg.global_position + Vector3.UP
					if n.global_position.distance_to(goal) < 1.2 or float(s.atk) > 0.8:
						pj.hit(c, goal, 1.2, pj.inf(c, ID, 0.3, {"knock": 4.0, "kind": "heavy", "element": "suiton"}))
						s.atk = -1.0
						s.tg = null
					goal = n.global_position.lerp(goal, 0.22)
				else:
					s.ph = float(s.ph) + 0.035 * float(s.sp)
					var hub: Vector3 = inside[0].global_position if not inside.is_empty() else c.global_position
					var rr := 3.0 + fmod(float(s.r), 4.0)
					goal = n.global_position.lerp(hub + Vector3(cos(s.ph) * rr, 1.2 + fmod(float(s.h), 3.0) + sin(float(s.ph) * 2.0) * 0.8, sin(s.ph) * rr), 0.08)
				var mv: Vector3 = goal - n.global_position
				if mv.length() > 0.01:
					n.global_basis = Basis.looking_at(mv.normalized(), Vector3.UP if absf(mv.normalized().y) < 0.95 else Vector3.RIGHT)
				n.global_position = goal
			if float(st.bite) <= 0.0 and not inside.is_empty():
				st.bite = 0.3
				var free = sharks.filter(func(x): return float(x.atk) < 0.0)
				if not free.is_empty():
					var s = free[randi() % free.size()]
					s.atk = 0.0
					s.tg = inside[randi() % inside.size()]
			if int(st.i) % 15 == 0:
				for e in inside:
					pj.st(e, "slow", 0.6)
					pj.st(e, "wet", 2.0)
					pj.hit(c, e.global_position + Vector3.UP, 0.8, pj.inf(c, ID, 0.08, {"knock": 0.0, "kind": "light", "element": "suiton"}))   # boğulma
			pj.after(dt, func(): self_fn.call(self_fn))
		tik.call(tik))


# ================================================================ Suikō Sandan
## Beş köpekbalığı yerin içinden yüzer (yalnız sırt yüzgeci toprağı yarar), hedefe varınca fırlayıp tepesine dalar.
static func suikosandan(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_suikosandan_no_jutsu"
	var tt = pj.tg(c, t, 26.0)
	pj.busy(c, 1.0)
	var d: Vector3 = pj._face(c, tt)
	var side := d.cross(Vector3.UP).normalized()
	pj.anim(c, "push", 1.4)
	Sfx.play("water", c.global_position, 1.0)
	var aim0: Vector3 = pj.gp(tt.global_position) if tt else pj.gp(c.global_position + d * 12.0)
	for k in 5:
		pj.after(0.2 + k * 0.17, func():
			if not pj.live(c):
				return
			var from: Vector3 = pj.gp(c.global_position + d * 1.2 + side * (k - 2) * 0.55)
			var to: Vector3 = pj.gp(tt.global_position) if tt and pj.live(tt) else aim0
			var yz := to - from
			yz.y = 0.0
			var dn := yz.normalized() if yz.length() > 0.1 else d
			var a: Vector3 = to - dn * 2.0
			var fin := KA.kur(ID, "yuzgec")
			KA.koy(pj, fin, from, dn)
			var sure := clampf(yz.length() / 22.0, 0.3, 1.2)
			var tw := fin.create_tween()
			tw.tween_method(func(q: float):
				var p := from.lerp(a, q) + dn.cross(Vector3.UP) * sin(q * 7.0 + k) * 0.6 * (1.0 - q)
				p.y = Game.jutsu_floor_at(p).y
				fin.global_position = p, 0.0, 1.0, sure)
			tw.tween_callback(func():
				fin.bitir(0.1)
				KA.koy(pj, KA.kur(ID, "atla"), pj.gp(a), dn)
				pj.after(0.55, func():
					if pj.live(c):
						pj.hit(c, to, 1.7, pj.inf(c, ID, 0.9, {"knock": 3.0, "launch": -8.0, "kind": "heavy", "element": "suiton", "bleed": 1.5, "hitstop": 0.04}))
					KA.iz(pj, ID, to, Vector2(2.4, 2.4), 6.0)
					Sfx.play("water", to, 1.5, 0.5))))


# ================================================================ Hoshigaki Same
## Avını kovalayan üç köpekbalığı sürüsü (her biri altı balık); değdiği hedefi çevreden dalıp ısırır, suya çözülür.
static func hoshigaki_same(pj, c: Node3D, t: Node3D) -> void:
	const ID := "hoshigaki_same"
	var list: Array = pj.enemies_near(c, c.global_position, 30.0)
	var tt = pj.tg(c, t, 30.0)
	if tt and not tt in list:
		list.push_front(tt)
	for k in 3:
		var target = list[k % list.size()] if not list.is_empty() else null
		var d: Vector3 = Jutsu._aim(c, t).rotated(Vector3.UP, (k - 1) * 0.35)
		pj.after(k * 0.12, func():
			if not pj.live(c):
				return
			pj.shot(c, c.global_position + Vector3.UP * 1.0 + d, d, 22.0, _govde(ID, "suru"), pj.inf(c, ID, 1.15, {"knock": 8.0, "kind": "heavy", "element": "suiton"}), target, false, 3.0, func(p, _h):
				KA.koy(pj, KA.kur(ID, "isir"), pj.gp(p), d)))
	Sfx.play("water", c.global_position, 0.8)


# ================================================================ Mizu Shuriken
static func mizu_shuriken(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_mizu_shuriken"
	var tt = pj.tg(c, t, 24.0)
	pj.busy(c, 0.5)
	for k in 4:
		pj.after(0.12 + k * 0.08, func():
			if not pj.live(c):
				return
			var from: Vector3 = pj.hand_pos(c, true)
			var dir: Vector3 = pj.aim_at(c, tt, from).rotated(Vector3.UP, (k - 1.5) * 0.06)
			var h := _govde(ID, "shuriken")
			h.get_child(0).rotation.x = -PI / 2.0   # yassı yüz yere paralel
			pj.shot(c, from, dir, 34.0, h, pj.inf(c, ID, 0.3, {"knock": 2.0, "kind": "light", "element": "suiton", "bleed": 1.0}), tt, false, 1.3, func(p, _h):
				KA.koy(pj, KA.kur(ID, "carp"), p, dir)))
	Sfx.play("water", c.global_position, 1.6)


# ================================================================ Suisandan
static func suisandan(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_suisandan"
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 22.0)
	for k in 5:
		pj.after(k * 0.1, func():
			if not pj.live(c):
				return
			var from: Vector3 = pj._mouth_pos(c) + c.face_dir().cross(Vector3.UP) * ((k - 2) * 0.27)
			var dir: Vector3 = pj.aim_at(c, tt, from).rotated(Vector3.UP, (k - 2) * 0.08)
			pj.shot(c, from, dir, 32.0, _govde(ID, "mermi"), pj.inf(c, ID, 0.25, {"knock": 2.0, "kind": "light", "element": "suiton"}), tt, false, 1.2, func(p, _h):
				KA.koy(pj, KA.kur(ID, "carp"), p, dir)))
	Sfx.play("water", c.global_position, 1.3)
