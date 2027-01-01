extends RefCounted
## Taijutsu grup 16. Görünen her şey Blender'dan: plan/blender/taijutsu/grup_16.py (kendi boyası shaders/taijutsu).
## Hasar, menzil, süre eski kayıttakiyle aynı (TaijutsuFXB.tetsuzanko / kassokuken_isshiki, WeaponFX.daburu_nikudan_sensha);
## yalnız görünüş yeni. Jūgo'nun jet kolu önkol kemiğine bağlı (beden değiştiren teknik).

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const UP := Vector3.UP


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


# ================================================================ Tetsuzankō
static func tetsuzanko(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "tetsuzanko"
	var tt = pj.tg(c, t, 5.0)
	pj._jump_at(c, tt, 0.0, 10.0 if tt else 2.0)
	pj.busy(c, 0.6)
	pj.after(0.2, func():
		if not pj.live(c):
			return
		var f = c.face_dir()
		var at = c.global_position + UP * 1.1 + f * 0.9
		var g = pj.gp(c.global_position)
		KA.koy(pj, KA.kur(ID, "basis", 1.0), g, _duz(f))
		KA.iz(pj, ID, g, Vector2(4.4, 4.4), 3.0, _duz(f), 0.0, "iz")
		KA.koy(pj, KA.kur(ID, "omuz", 1.0), at, _duz(f))
		pj.shake(0.4)
		pj.hit(c, at, 1.8, pj.inf(c, ID, 1.8, {"knock": 22.0, "launch": 3.0, "kind": "heavy", "stun": 0.6}))
		Sfx.play("boom", at, 1.2))


# ================================================================ Kassokuken: Isshiki
static func kassokuken_isshiki(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kassokuken_isshiki"
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 1.0)
	var arm: Node3D = null
	var ba = pj.bone_attach(c, "RightLowerArm")
	if ba:
		arm = KA.kur(ID, "kol", 1.0 / maxf(1.0, VFX.yog), {"omur": 0.95, "sonme": 0.12})
		ba.add_child(arm)
		arm.scale = Vector3.ONE * 0.2
		arm.create_tween().tween_property(arm, "scale", Vector3.ONE * 1.4, 0.2).set_trans(Tween.TRANS_BACK)
		pj.free_after(1.0, ba)
	for k in 2:
		pj.after(0.3 + k * 0.3, func():
			if not pj.live(c):
				return
			var d = pj._face(c, tt)
			pj._jump_at(c, tt, 0.0, 6.0)
			var nz = c.global_position + UP * 1.2 - d * 0.5
			if is_instance_valid(arm) and arm.is_inside_tree():
				nz = arm.global_position - d * 0.3
			KA.koy(pj, KA.kur(ID, "jet", 1.0 + k * 0.3), nz, _duz(d))
			var at = c.global_position + UP * 1.2 + d * 2.0
			KA.koy(pj, KA.kur(ID, "yumruk", 1.2 + k * 0.5), at, _duz(d))
			var g = pj.gp(at)
			if k == 1 and at.y - g.y < 2.5:
				KA.koy(pj, KA.kur(ID, "toz", 1.0), g, _duz(d))
				KA.iz(pj, ID, g, Vector2(5.2, 5.2), 3.0, _duz(d), 0.0, "iz")
			pj.shake(0.25 * 1.2)
			pj.hit(c, at, 2.4, pj.inf(c, ID, 1.4, {"knock": 14.0 + k * 14.0, "launch": 3.0 * k, "kind": "heavy", "hitstop": 0.1}))
			Sfx.play("boom", at, 1.1))


# ================================================================ Daburu Nikudan Sensha
static func daburu_nikudan_sensha(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "daburu_nikudan_sensha"
	var partner: Node3D = null
	var best = 21.0
	for f in pj.get_tree().get_nodes_in_group("fighters"):
		if f == c or f.is_dead() or Combat.hostile(c, f) or f is TailedBeast or f.get("team") != c.get("team"):
			continue
		var dd = f.global_position.distance_to(c.global_position)
		if dd < best:
			best = dd
			partner = f
	if partner == null:
		if c is Player:
			Hud.msg("Daburu Nikudan Sensha iki kişilik tekniktir: yakında bir ortak (takım arkadaşı, gölge klon, çağrı) olmalı.", Color(1.0, 0.7, 0.4))
		return
	pj.busy(c, 1.6)
	var tt = pj.tg(c, t, 24.0)
	var goal = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 14.0)
	var users = [c, partner]
	for i in 2:
		var u: Node3D = users[i]
		var ball = KA.kur(ID, "top_kara" if i == 0 else "top_kizil", 1.0, {"omur": 1.6})
		ball.add_child(KA.kur(ID, "hiz", 1.0, {"omur": 1.6}))
		pj.get_tree().current_scene.add_child(ball)
		var side = (goal - c.global_position).cross(UP).normalized() * (1.0 if i == 0 else -1.0)
		var start = pj.gp(u.global_position) + UP * 1.6
		var mid = goal + side * 1.7 + UP * 1.6
		ball.global_position = start
		if u.get("model"):
			u.model.visible = false
		var hitd = {}
		var gs = {"last": pj.gp(start)}
		var ball_kutu := [ball]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		var u_kutu := [u]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		var roll = func(k, kk):
			var ball_can = VFX.canli(ball_kutu)
			var u_can = VFX.canli(u_kutu)
			if not is_instance_valid(ball_can):
				return
			var p = start.lerp(mid, minf(1.0, kk * 1.6)) if kk < 0.62 else mid + (goal - c.global_position).normalized() * (kk - 0.62) * 14.0
			var eski: Vector3 = ball_can.global_position
			ball_can.global_position = pj.gp(p) + UP * 1.6
			var yon = _duz(ball_can.global_position - eski)
			if (ball_can.global_position - eski).length() > 0.01:
				ball_can.look_at(ball_can.global_position + yon, UP)
			if is_instance_valid(u_can):
				u_can.global_position = pj.gp(ball_can.global_position)
			var bp: Vector3 = ball_can.global_position
			if k % 6 == 0:   # top altında hendek
				var g = pj.gp(bp)
				var L = g.distance_to(gs["last"])
				if L > 0.3:
					KA.iz(pj, ID, gs["last"].lerp(g, 0.5), Vector2(2.6, L + 1.0), 3.0, _duz(g - gs["last"]), 0.0, "hendek")
				gs["last"] = g
			for e in pj.enemies_near(c, ball_can.global_position, 2.2):
				if pj.live(e) and Time.get_ticks_msec() - int(hitd.get(e.get_instance_id(), 0)) > 400:
					hitd[e.get_instance_id()] = Time.get_ticks_msec()
					pj.hit(c, e.global_position + UP, e.radius + 0.4, pj.inf(c, ID, 0.6, {"knock": 6.0, "launch": 2.0, "kind": "heavy", "pierce_guard": true}))
					KA.koy(pj, KA.kur(ID, "patla", 0.7), pj.gp(e.global_position), yon)
		var ball_kutu2 := [ball]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		var u_kutu2 := [u]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		var unroll = func():
			var ball_can = VFX.canli(ball_kutu2)
			var u_can = VFX.canli(u_kutu2)
			if is_instance_valid(ball_can):
				KA.koy(pj, KA.kur(ID, "patla", 1.0), pj.gp(ball_can.global_position), _duz(goal - start))
				ball_can.queue_free()
			if is_instance_valid(u_can) and u_can.get("model"):
				u_can.model.visible = true
		pj.every(1.4, 1.0 / 30.0, roll, unroll)
	Sfx.play("whoosh", c.global_position, 0.6)
