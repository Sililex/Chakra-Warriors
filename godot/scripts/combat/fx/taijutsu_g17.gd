extends RefCounted
## Taijutsu grup 17 (Inuzuka matkapları). Görünen her şey Blender'dan: plan/blender/taijutsu/grup_17.py (kendi boyası shaders/taijutsu).
## Hasar, menzil, süre, koku işareti / ninken şartı eski kayıttakiyle aynı (p_garoga, p_cho_garoga, p_gatenga, WeaponFX.ooiga_gatenga;
## matkap mermisi ve bedenin matkapla taşınması PathJutsu._inu_drill / _ride_drills ile aynı işleyiş); yalnız görünüş yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const UP := Vector3.UP


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


## matkap mermisi (eski _inu_drill: aynı hız, ömür, yarıçap, hasar bilgisi); görünüş Blender parçası
static func _matkap(pj: PathJutsu, c: Node3D, id: String, ad: String, from: Vector3, dir: Vector3, homing: Node3D, scale: float, mul: float) -> Projectile:
	var g := Node3D.new()
	g.add_child(KA.kur(id, ad, 1.0 / maxf(1.0, VFX.yog), {"omur": 1.6}))   # boy Blender'da (Chō daha büyük)
	g.add_child(KA.kur(id, "kivilcim", 1.0 / maxf(1.0, VFX.yog), {"omur": 1.6}))
	if id == "cho_garoga":
		g.add_child(KA.kur(id, "basinc", 1.0 / maxf(1.0, VFX.yog), {"omur": 1.6}))
	var pr = pj.shot(c, from, dir, 30.0, g, pj.inf(c, id, mul, {"knock": 18.0, "launch": 7.0, "kind": "heavy", "pierce_guard": true, "bleed": 2.0}), homing, true, 1.4,
		func(pos: Vector3, _e):
			KA.koy(pj, KA.kur(id, "vurus", 1.0), pos, _duz(dir)))
	if pr:
		pr.radius = 1.6 * scale
	return pr


## beden matkabın içinde (eski _ride_drills birebir); bitişte duman yerine kendi beliriş parçası
static func _bin(pj: PathJutsu, c: Node3D, id: String, prs: Array, dur: float) -> void:
	var wolf = c.get_meta("inu_wolf") if c.has_meta("inu_wolf") else null
	if is_instance_valid(wolf):
		wolf.visible = false
	c.set_meta("inu_drilling", true)
	if c.get("model"):
		c.model.visible = false
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var wolf_kutu := [wolf]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(dur, 1.0 / 60.0, func(_k, _kk):
		var c_can: Node3D = VFX.canli(c_kutu)
		var sum = Vector3.ZERO
		var n = 0
		for pr in prs:
			if is_instance_valid(pr):
				sum += pr.global_position
				n += 1
		if n > 0 and pj.live(c_can):
			c_can.global_position = pj.gp(sum / n)
			if c_can is Player:
				c_can.velocity = Vector3.ZERO, func():
		var wolf_can = VFX.canli(wolf_kutu)
		var c_can: Node3D = VFX.canli(c_kutu)
		for pr in prs:
			if is_instance_valid(pr):
				pr.life = 0.0
		if is_instance_valid(c_can):
			c_can.remove_meta("inu_drilling")
			KA.koy(pj, KA.kur(id, "cikis", 1.0), pj.gp(c_can.global_position), _duz(c_can.face_dir()))
			if is_instance_valid(wolf_can):
				wolf_can.visible = true
			elif c_can.get("model"):
				c_can.model.visible = true)


# ================================================================ Garōga
static func garoga(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 28.0)
	pj.busy(c, 0.8)
	var d = pj.fwd(c, t)
	var scented = tt != null and tt.has_meta("inu_scent") and float(tt.get_meta("inu_scent")) > Time.get_ticks_msec() / 1000.0
	if c is Player and tt and not scented:
		Hud.msg("Hedef kokuyla işaretli değil — dönerken göremezsiniz, düz gidiyor.", Color(1, 0.85, 0.4))
	var side = d.cross(UP).normalized()
	var prs = []
	for k in 2:
		var start = c.global_position + UP * 1.5 + side * (1.6 if k == 0 else -1.6)
		var aim = ((tt.global_position + UP - start).normalized()) if tt else d
		prs.append(_matkap(pj, c, "garoga", "matkap" if k == 0 else "matkap_ninken", start, aim, tt if scented else null, 1.0, 1.3))
	_bin(pj, c, "garoga", prs, 1.3)
	Sfx.play("roar", c.global_position, 0.9)


# ================================================================ Chō Garōga
static func cho_garoga(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 32.0)
	pj.busy(c, 1.0)
	var d = pj.fwd(c, t)
	var side = d.cross(UP).normalized()
	var prs = []
	for k in 2:
		var start = c.global_position + UP * 1.8 + side * (1.4 if k == 0 else -1.4)
		var aim = ((tt.global_position + UP - start).normalized()) if tt else d
		prs.append(_matkap(pj, c, "cho_garoga", "matkap" if k == 0 else "matkap_ninken", start, aim, tt, 1.35, 2.0))
	_bin(pj, c, "cho_garoga", prs, 1.3)
	pj.shake(0.8)
	Sfx.play("roar", c.global_position, 0.7)


# ================================================================ Gatenga
static func gatenga(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "gatenga"
	var partner: Node3D = ClanMech.dog() if c is Player else null
	if c is Player and (partner == null or partner.global_position.distance_to(c.global_position) > 20.0):
		Hud.msg("Gatenga ninkenle birlikte yapılır — ninkenin yakında olmalı.", Color(0.9, 0.9, 0.95))
		return
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 1.2)
	var users = [c] if partner == null else [c, partner]
	for u in users:
		var saw = Node3D.new()
		var olc = 1.2 if u == c else 1.0
		saw.add_child(KA.kur(ID, "testere", olc, {"omur": 1.1}))
		saw.add_child(KA.kur(ID, "hale", olc, {"omur": 1.1}))
		pj.get_tree().current_scene.add_child(saw)
		var start = u.global_position + UP * 0.9
		var goal = (tt.global_position + UP * 0.9) if tt else start + pj.fwd(c, t) * 10.0
		saw.global_position = start
		if u.get("model"):
			u.model.visible = false
		elif u != c:
			u.visible = false
		var hitd = {}
		var saw_kutu := [saw]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		var u_kutu := [u]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pj.every(1.0, 1.0 / 30.0, func(_k, kk):
			var saw_can = VFX.canli(saw_kutu)
			var u_can = VFX.canli(u_kutu)
			if not is_instance_valid(saw_can):
				return
			var np = start.lerp(goal, minf(1.0, kk * 1.4)) + Vector3(sin(kk * 30.0), 0, cos(kk * 30.0)) * 0.4
			var mv = np - saw_can.global_position
			saw_can.global_position = np
			if mv.length() > 0.01:
				saw_can.look_at(np + mv.normalized(), UP)
			if is_instance_valid(u_can):
				u_can.global_position = pj.gp(saw_can.global_position)
			for e in pj.enemies_near(c, saw_can.global_position, 1.6):
				if pj.live(e) and Time.get_ticks_msec() - int(hitd.get(e.get_instance_id(), 0)) > 150:
					hitd[e.get_instance_id()] = Time.get_ticks_msec()
					KA.koy(pj, KA.kur(ID, "isirik", 0.8), e.global_position + UP, _duz(mv))
					pj.hit(c, e.global_position + UP, e.radius + 0.4, pj.inf(c, ID, 0.18, {"knock": 2.0, "launch": 0.0, "kind": "light", "bleed": 1.0})), func():
			var saw_can = VFX.canli(saw_kutu)
			var u_can = VFX.canli(u_kutu)
			if is_instance_valid(saw_can):
				saw_can.queue_free()
			if is_instance_valid(u_can):
				if u_can.get("model"):
					u_can.model.visible = true
				else:
					u_can.visible = true)
	Sfx.play("whoosh", c.global_position, 0.8)


# ================================================================ Ooiga Gatenga
static func ooiga_gatenga(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "ooiga_gatenga"
	pj.busy(c, 1.6)
	var tt = pj.tg(c, t, 26.0)
	var d = pj.fwd(c, t)
	var start = c.global_position + UP * 2.6
	var goal = (tt.global_position + UP * 2.6 + d * 6.0) if tt else start + d * 22.0
	var dh = _duz(d)
	var ball = Node3D.new()
	ball.add_child(KA.kur(ID, "tambur", 1.0, {"omur": 1.4}))
	ball.add_child(KA.kur(ID, "kivilcim", 1.0, {"omur": 1.4}))
	pj.get_tree().current_scene.add_child(ball)
	ball.global_position = start
	ball.look_at(start + dh, UP)
	var wolf = c.get_meta("inu_wolf") if c.has_meta("inu_wolf") else null
	if is_instance_valid(wolf):
		wolf.visible = false
	var hitd = {}
	var gs = {"last": pj.gp(start)}
	var ball_kutu := [ball]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var drill = func(k, kk):
		var ball_can = VFX.canli(ball_kutu)
		var c_can: Node3D = VFX.canli(c_kutu)
		if not is_instance_valid(ball_can):
			return
		ball_can.global_position = start.lerp(goal, kk)
		if pj.live(c_can):
			c_can.global_position = pj.gp(ball_can.global_position)
		var bp: Vector3 = ball_can.global_position
		if k % 6 == 0:
			var g = pj.gp(bp)
			var L = g.distance_to(gs["last"])
			if L > 0.3:
				KA.iz(pj, ID, gs["last"].lerp(g, 0.5), Vector2(4.4, L + 1.5), 3.5, dh, 0.0, "hendek")
			KA.koy(pj, KA.kur(ID, "dalga", 1.0), g, dh)
			gs["last"] = g
		for e in pj.enemies_near(c_can, ball_can.global_position, 3.4):
			if pj.live(e) and Time.get_ticks_msec() - int(hitd.get(e.get_instance_id(), 0)) > 250:
				hitd[e.get_instance_id()] = Time.get_ticks_msec()
				pj.hit(c_can, e.global_position + UP, e.radius + 0.5, pj.inf(c_can, ID, 0.5, {"knock": 12.0, "launch": 5.0, "kind": "heavy", "bleed": 3.0, "pierce_guard": true}))
				KA.koy(pj, KA.kur(ID, "yirt", 1.0), e.global_position + UP, dh)
	var ball_kutu2 := [ball]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var wolf_kutu := [wolf]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var fin = func():
		var ball_can = VFX.canli(ball_kutu2)
		var wolf_can = VFX.canli(wolf_kutu)
		if is_instance_valid(ball_can):
			KA.koy(pj, KA.kur(ID, "dalga", 1.2), pj.gp(ball_can.global_position), dh)
			ball_can.queue_free()
		if is_instance_valid(wolf_can):
			wolf_can.visible = true
	pj.every(1.3, 1.0 / 30.0, drill, fin)
	pj.shake(0.8)
	Sfx.play("roar", c.global_position, 0.8)
