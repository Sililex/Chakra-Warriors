extends RefCounted
## Taijutsu grup 1. Görünen her şey Blender'dan: plan/blender/taijutsu/grup_1.py (kendi boyası shaders/taijutsu/taijutsu_ark.gdshader).
## Hasar, menzil, süre, itme, yol eski kayıttakiyle aynı (AkijugoFXA.nikudan, Clan4FXA.gatsuga, p_akurobatto, TaijutsuFXA.zanko, p_rakanken);
## yalnız görünüş yeni. Kare dizisi oynatıcısı katon_alev.gd.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const UP := Vector3.UP


## silahlı teknik: oyunda o silahın modeli var, onu ele verir (oyuncu kendi silahını tutuyorsa o kalır)
static func _silah(c: Node3D, id: String, sn: float, side := "Right") -> void:
	if c is Player and not Gear.held_ids(Game.profile).is_empty():
		return
	if c.get("model"):
		c.model.hold_temp(id, sn, side)


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func _isik(pj: Node, p: Vector3, guc: float, menzil: float, sn: float, renk: Color) -> void:
	KA.isik(pj, p, guc, menzil, sn).light_color = renk


## kemiğe bağlı parça (kılıç vb.)
static func _bag(pj: Node, c: Node3D, id: String, ad: String, kemik: String, sn: float, olc := 1.0) -> Node3D:
	var ba = pj.bone_attach(c, kemik)
	if ba == null:
		return null
	var n = KA.kur(id, ad, olc / maxf(1.0, VFX.yog), {"omur": sn, "sonme": 0.1})
	ba.add_child(n)
	pj.free_after(sn + 0.1, ba)
	return n


# ================================================================ Nikudan Sensha
static func nikudan(jt, c: Node3D, t: Node3D) -> void:
	const ID := "nikudan"
	var pj = LazyFx.g("PathJutsu").get_pinst()
	var m = jt._mult(c)
	var ball = KA.kur(ID, "top", 1.0 / maxf(1.0, VFX.yog), {"omur": 99.0})
	ball.top_level = true
	c.add_child(ball)
	ball.add_child(KA.kur(ID, "hiz", 1.0 / maxf(1.0, VFX.yog), {"omur": 99.0}))
	ball.global_position = c.global_position + UP * 1.6
	c.model.visible = false
	Sfx.play("earth", c.global_position, 0.8)
	var hits = []
	var n = {"i": 0}
	jt._dash(c, t, 1.3, 22.0, func(pt):
		var d := _duz(pt - c.global_position - UP)
		if is_instance_valid(ball):
			ball.global_position = c.global_position + UP * 1.6
			ball.look_at(ball.global_position + d, UP)
		n["i"] += 1
		if n["i"] % 5 == 0:   # yuvarlanırken ezilen toprak
			KA.iz(pj, ID, c.global_position, Vector2(3.6, 3.4), 4.0, d, 0.0, "oluk")
		for h in Combat.hit_sphere(c, pt, 2.2, {"dmg": 18.0 * m, "knock": 16.0, "launch": 5.0, "kind": "heavy", "hitstop": 0.06}, hits):
			hits.append(h)
			KA.koy(pj, KA.kur(ID, "darbe", 1.0), h.global_position + UP * 1.1, -d), func():
		if is_instance_valid(ball):
			ball.queue_free()
		if is_instance_valid(c):
			c.model.visible = true
			var p = pj.gp(c.global_position)
			var d = _duz(c.face_dir())
			KA.koy(pj, KA.kur(ID, "toz", 1.0), p + d * 0.6, d))


# ================================================================ Gatsūga
static func gatsuga(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 22.0)
	var aim = Jutsu._aim_flat(c, t)
	var p: Vector3 = tt.global_position if tt else c.global_position + aim * 12.0
	KA.koy(pj, KA.kur("gatsuga", "olusum", 1.35), pj.gp(c.global_position), aim)
	_gatsuga_run(pj, c, p, 1.0, 1.35, "gatsuga", 1.0)
	for n in pj.get_tree().get_nodes_in_group("ninken"):
		if n.get("owner_f") == c and not n.dead:
			KA.koy(pj, KA.kur("gatsuga", "olusum", 1.2), pj.gp(n.global_position), aim)
			_gatsuga_run(pj, n, p, -1.0, 1.2, "gatsuga", 0.6, c)
	Sfx.play("wind", c.global_position, 1.6)


static func _gatsuga_run(pj, node: Node3D, p: Vector3, side: float, size: float, jid: String, mul: float, owner_c: Node3D = null) -> void:
	const ID := "gatsuga"
	var c: Node3D = owner_c if owner_c else node
	var form = 0.22
	var drill = KA.kur(ID, "matkap_ak" if owner_c != null else "matkap", size, {"omur": 99.0, "dogus": form})   # köpeğinki beyaz
	drill.top_level = true
	node.add_child(drill)
	var vis: Node3D = node.get("model") if node.get("model") else node.get("vis")
	var start: Vector3 = node.global_position
	drill.global_position = start + UP * 1.0 * size
	drill.look_at(drill.global_position + Vector3(p.x - start.x, 0, p.z - start.z).normalized() if Vector2(p.x - start.x, p.z - start.z).length() > 0.1 else drill.global_position + Vector3.FORWARD, UP)
	# kanon: beden yerinde fırıl fırıl döner, etrafında matkap oluşur; matkap tamamlanınca beden onun içinde kaybolur
	var tw0 = node.create_tween()
	var vis_kutu := [vis]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	tw0.tween_method(func(_u: float):
		var vis_can = VFX.canli(vis_kutu)
		if is_instance_valid(vis_can):
			vis_can.rotation.y += 0.9, 0.0, 1.0, form)
	tw0.tween_callback(func():
		if is_instance_valid(vis):
			vis.visible = false)
	var d0: Vector3 = (p - start)
	d0.y = 0
	d0 = d0.normalized() if d0.length() > 0.1 else Vector3.FORWARD
	# yol: başlangıç -> hedefin 5 m ötesi -> çapraz geri dönüş -> yeniden geçiş
	var pts = [start, p + d0 * 5.0, p + d0.rotated(UP, side * 2.5) * 5.0, p + d0.rotated(UP, -side * 0.6) * 5.5]
	var lens = []
	var total = 0.0
	for i in pts.size() - 1:
		var Ln = (pts[i + 1] as Vector3).distance_to(pts[i])
		lens.append(Ln)
		total += Ln
	var hitd = {}
	var dur = 0.95
	var last = {"q": start, "n": 0}
	var tw = node.create_tween()
	tw.tween_interval(form)
	var drill_kutu := [drill]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var node_kutu := [node]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	tw.tween_method(func(u: float):
		var drill_can = VFX.canli(drill_kutu)
		var node_can = VFX.canli(node_kutu)
		if not is_instance_valid(node_can) or not is_instance_valid(drill_can):
			return
		var dist = u * total
		var i = 0
		while i < lens.size() - 1 and dist > lens[i]:
			dist -= lens[i]
			i += 1
		var a: Vector3 = pts[i]
		var b: Vector3 = pts[i + 1]
		var q = a.lerp(b, clampf(dist / maxf(0.01, lens[i]), 0.0, 1.0))
		q.y = pj.gp(q).y
		node_can.global_position = q
		var dv = (b - a)
		dv.y = 0
		drill_can.global_position = q + UP * 1.0 * size
		if dv.length() > 0.01:
			drill_can.look_at(drill_can.global_position + dv.normalized(), UP)   # matkabın sivri ucu gidiş yönünde
		last["n"] += 1
		if q.distance_to(last["q"]) > 0.9 * size:   # yerde burgu oyuğu
			var q0: Vector3 = last["q"]
			KA.iz(pj, ID, (q0 + q) * 0.5, Vector2(2.6 * size, maxf(1.0, q0.distance_to(q) * 1.15)), 3.0, _duz(q - q0), 0.0, "oyuk")
			last["q"] = q
		for f in pj.get_tree().get_nodes_in_group("fighters"):
			if Combat.hostile(c, f) and not f.is_dead() and f.global_position.distance_to(q) < 1.6 * size + f.radius:
				var key = "%d_%d" % [f.get_instance_id(), i]   # her geçişte bir kez çarpar
				if not hitd.has(key):
					hitd[key] = true
					f.take_hit(pj.inf(c, jid, 0.55 * mul, {"knock": 8.0, "launch": 3.0, "kind": "heavy", "hitstop": 0.04, "dir": dv.normalized() if dv.length() > 0.01 else Vector3.FORWARD, "attacker": c}))
					KA.koy(pj, KA.kur(ID, "yirtik", 1.0), f.global_position + UP * 0.2, -_duz(dv)), 0.0, 1.0, dur)
	tw.tween_callback(func():
		if is_instance_valid(drill):
			drill.queue_free()
		if is_instance_valid(vis):
			vis.visible = true
		if node is Player:
			node.combat.action = "")
	if node is Player:
		node.combat.action = "cast"
		node.combat.t = -10.0


# ================================================================ Akurobatto (Nanatō)
static func akurobatto(pj, c: Node3D, t: Node3D) -> void:
	const ID := "akurobatto"
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 6.0)
	var d = pj._face(c, tt)
	LazyFx.g("NanatoFX").draw_real(c)   # yedi kılıcın kendisi (silah modeli) + kombo adımı
	LazyFx.g("NanatoFX").play_step(c, 3, 1.15)
	var sd: Vector3 = d.cross(UP).normalized()
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(1.0, 0.1, func(_i, k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if not pj.live(c_can):
			return
		if c_can is CharacterBody3D:
			c_can.velocity = d * 5.0 + UP * (2.0 if k < 0.2 else 0.0)
		var at = c_can.global_position + UP * 1.1
		var a0 = k * TAU * 3.0
		var am = a0 + 1.1   # yayın ortası: yatay düzlemde dönen savuruş
		var y = KA.koy(pj, KA.kur(ID, "yay", 1.0), at + UP * (0.4 * sin(a0)), d * cos(am) + sd * sin(am))
		y.rotate_object_local(Vector3(0, 0, 1), 0.35 * sin(a0 * 1.7))
		pj.hit(c_can, at, 2.4, pj.inf(c_can, "akurobatto", 0.3, {"knock": 3.0, "kind": "light", "bleed": 2.0}), [])
	)
	Sfx.play("clink", c.global_position, 1.0)


# ================================================================ Zankō
static func zanko(pj, c: Node3D, t: Node3D) -> void:
	const ID := "zanko"
	var tt = pj.tg(c, t, 14.0)
	var d = pj._face(c, tt)
	pj.busy(c, 0.7)
	_silah(c, "katana", 0.7)
	pj.after(0.18, func():
		if not pj.live(c):
			return
		var start = c.global_position
		var dist = (start.distance_to(tt.global_position) + 3.0) if tt else 8.0
		c.global_position = pj.gp(start + d * dist)
		var g0: Vector3 = pj.gp(start)
		KA.koy(pj, KA.kur(ID, "cizgi", 1.0, {"boy": Vector3(1, 1, dist)}), g0, d)   # yol boyu hız çizgileri
		KA.koy(pj, KA.kur(ID, "kalkis", 1.0), g0, d)
		KA.iz(pj, ID, start + d * 0.9, Vector2(1.8, 3.2), 4.0, d, 0.0, "iz")
		KA.koy(pj, KA.kur(ID, "kalkis", 0.6), pj.gp(c.global_position), -d)   # varışta sürtünme tozu
		Combat.hit_zone(c, start, d, dist, 10.0, 2.5, pj.inf(c, "zanko", 1.8, {"knock": 5.0, "kind": "heavy", "bleed": 4.0, "hitstop": 0.1}))
		pj.after(0.3, func():
			if tt and pj.live(tt):
				KA.koy(pj, KA.kur(ID, "kesik", 1.0), tt.global_position + UP, d)
				pj.shake(0.35))
		Sfx.play("whoosh", start, 2.0, 0.6))


# ================================================================ Rakanken
static func rakanken(pj, c: Node3D, t: Node3D) -> void:
	const ID := "rakanken"
	var tt = pj.tg(c, t, 5.0)
	var d = pj._face(c, tt)
	pj.busy(c, 1.0)
	for k in 4:
		pj.after(k * 0.2, func():
			if not pj.live(c):
				return
			pj.anim(c, "jab" if k % 2 == 0 else "cross", 1.6)
			if c is CharacterBody3D:
				c.velocity = d * 5.0
			var at = c.global_position + UP * 1.1 + d * 1.2
			KA.koy(pj, KA.kur(ID, "darbe", 0.8 + k * 0.2), at, d)
			if k == 3:
				KA.koy(pj, KA.kur(ID, "son", 1.0), at, d)
			_isik(pj, at, 2.0 + k, 6.0, 0.2, Color(1.0, 0.8, 0.5))
			pj.shake(0.2 + 0.36 * (0.8 + k * 0.2))
			pj.mhit(c, at, 1.6, pj.inf(c, "rakanken", 0.5 + k * 0.15, {"knock": 3.0 + k * 4.0, "kind": "heavy"}))
			Sfx.play("punch", at, 1.0 - k * 0.08))
