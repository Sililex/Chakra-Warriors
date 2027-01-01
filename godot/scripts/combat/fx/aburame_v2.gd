class_name AburameV2
## Aburame (klan 001-014). Oynanış sayıları eskisiyle aynı; sürü BocekLib malzemesiyle kart sahnelerine göre kurulur.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const K = preload("res://scripts/combat/fx/lib/kum_lib.gd")
const B = preload("res://scripts/combat/fx/lib/bocek_lib.gd")
const UP := Vector3.UP


static func _el(c: Node3D, sag: bool) -> Vector3:
	return I.kemik(c, "RightHand" if sag else "LeftHand", 0.55)


static func _yaka(c: Node3D) -> Vector3:
	return I.kemik(c, "Neck", 0.84) + UP * 0.02


## Hedefin omuzlarını iki koldan dolanıp arkada birleşen kısa akıntı
static func _omuz_sar(pj, e: Node3D, d: Vector3, sn := 0.28, pal := B.ABU) -> void:
	var h = I.boy(e)
	var s = maxf(1.0, h / 1.8)
	var m = e.global_position + UP * h * 0.76
	var sg = d.cross(UP)
	for q in [-1.0, 1.0]:
		B.akinti(pj, [m - d * 0.75 * s, m - d * 0.32 * s + sg * q * 0.34 * s, m + sg * q * 0.48 * s - UP * 0.05, m + d * 0.36 * s + sg * q * 0.28 * s - UP * 0.10 * s, m + d * 0.44 * s - UP * 0.14 * s], 0.13 * s, sn, 0.0, 0.10, pal, 10)


# ================================================================== yapışma (ortak: sürü tekniği değen herkese)
static func yapis(pj, c: Node3D, e: Node3D, dur: float, id: String) -> void:
	pj.swarm_body(e, dur, 0.45, 0.02)
	B.bedende(pj, e, dur)
	pj.st(e, "slow", dur)
	var ke := [e]
	pj.every(dur, 0.6, func(i, _k):
		var x = VFX.canli(ke)
		if pj.live(x):
			pj.hit(c, x.global_position + UP, 0.8, pj.inf(c, id, 0.1, {"knock": 0.0, "kind": "light", "chakra_drain": 5.0}))
			B.emis(pj, x)
			if i % 3 == 0:
				pj.chakra_gain(c, 2.0), Callable())


# ================================================================== 001 Kikaichū no Jutsu
static func mushi_swarm(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 18.0)
	var goal = (tt.global_position + UP * I.boy(tt) * 0.70) if tt else c.global_position + pj.fwd(c, t) * 10.0 + UP
	var center = pj.tt_pos(tt, Jutsu._aim_ground(c, t, 10.0))
	var d = I.yon2(goal - c.global_position)
	var sg = d.cross(UP)
	Sfx.play("th_bugs", c.global_position, 1.0)
	# yakadan yükselen ilk koyu nokta, sonra iki kol altından sıyrılan kesik şeritler
	var y = _yaka(c)
	B.akinti(pj, [y, y + UP * 0.45 - d * 0.1, y + UP * 0.65 + d * 1.6, y.lerp(goal, 0.6) + UP * 0.8, goal], 0.13, 0.58, 0.0, 0.05, B.ABU, 22)
	for s in [1.0, -1.0]:
		var e = _el(c, s > 0)
		var gec = 0.08 if s > 0 else 0.13
		B.akinti(pj, [e, e + sg * s * 0.75 + d * 0.7 - UP * 0.15, e.lerp(goal, 0.42) + sg * s * 1.5 + UP * 0.35, e.lerp(goal, 0.75) + sg * s * 0.8 + UP * 0.2, goal], 0.27, 0.52, gec, 0.10, B.ABU, 34)
	pj.after(0.62, func():
		if tt and pj.live(tt):
			_omuz_sar(pj, tt, d))
	pj.after(0.7, func():
		if not is_instance_valid(c):
			return
		var hit_any = false
		for e in pj.enemies_near(c, center, 3.5):
			yapis(pj, c, e, 6.0, "mushi_swarm")
			hit_any = true
		if not hit_any and pj.live(tt) and tt.global_position.distance_to(center) < 6.0:
			yapis(pj, c, tt, 6.0, "mushi_swarm")
		elif not hit_any:
			B.kacis(pj, goal, 40, 0.3, 4.0, 1.0))


# ================================================================== 002 Mushi Bunshin
static func mushi_bunshin_no_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	var at = c.global_position + c.global_transform.basis.x * 2.5
	var g = pj.gp(at)
	Sfx.play("th_bugs", c.global_position, 1.1)
	for s in [1.0, -1.0]:
		var e = _el(c, s > 0)
		B.akinti(pj, [e, e + UP * 0.35 * s + (g - e) * 0.3, g + Vector3(0, 0.25, 0), g + UP * 1.5], 0.16, 0.34, 0.0, 0.08, B.ABU, 18)
	var kt := [c]
	var d = pj.decoy(c, at, 12.0, func(p: Vector3):
		_klon_dagil(pj, VFX.canli(kt), p)
		if not is_instance_valid(c):
			return
		for e in pj.enemies_near(c, p, 5.0):
			var a = p + UP * 1.1
			B.akinti(pj, [a, a.lerp(e.global_position + UP * 1.2, 0.5) + UP * 0.7, e.global_position + UP * 1.2], 0.18, 0.25, 0.05, 0.05, B.ABU, 14)
			B.bedende(pj, e, 5.0)
			pj.swarm_body(e, 5.0, 0.45, 0.02)
			pj.st(e, "slow", 5.0))
	if d != null and is_instance_valid(d):   # beden böceklerden örülür: kara kılıf çekilince insan görünür
		d.set_meta("no_smoke", true)
		pj.swarm_body(d, 0.9, 1.0, 0.05)
		var kd := [d]
		pj.after(0.9, func():
			var x = VFX.canli(kd)
			if x != null and x.is_inside_tree():
				B.bedende(pj, x, 10.8, 12, B.ABU, 0.05))


## Dış hat önce insan kalır; ilk boşluk yüzün / omzun yanında açılır, en son ayaklar çözülür
static func _klon_dagil(pj, c, p: Vector3) -> void:
	if c != null:
		var k = I.kopya(pj, c, B.ABU)
		k.global_position = p
		for e in k.get_children():
			if e is MeshInstance3D:
				e.material_override = B.mat("akis", B.ABU, {"tip": 2.0, "sik": 7.0, "hiz": 1.4})
				e.set_instance_shader_parameter("taban", p)
				e.set_instance_shader_parameter("boy", I.boy(c))
				e.set_instance_shader_parameter("dol", 0.80)
				e.set_instance_shader_parameter("yakin", 0.8)
		k.create_tween().tween_method(func(v: float): B.par(k, "bas", v), 1.0, 0.0, 0.85).set_trans(Tween.TRANS_SINE)
		I.sil(k, 0.95)
	for q in 3:
		pj.after(q * 0.22, func(): B.kacis(pj, p + UP * (1.5 - q * 0.6), 26, 0.2, 5.0, 1.0))


# ================================================================== 003 Mushi Jamingu
static func mushi_jamingu_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var center = pj.gp(c.global_position)
	var ni = pj.gp(Jutsu._aim_ground(c, t, 8.0, 18.0))
	c.set_meta("jamming_until", Time.get_ticks_msec() / 1000.0 + 8.0)
	Sfx.play("th_bugs", center, 1.4)
	Sfx.play("wind", center, 2.4, 0.6)
	for k in 9:   # seyrek adacıklar: her birinde kendi aralığıyla sahte chakra
		var a = TAU * k / 9.0 + randf_range(-0.2, 0.2)
		var p = pj.gp((ni if k % 2 else center) + Vector3(cos(a), 0, sin(a)) * randf_range(4.0, 11.0)) + UP * randf_range(1.1, 2.2)
		var e = _el(c, k % 2 == 0)
		B.akinti(pj, [e, e.lerp(p, 0.4) + UP * 1.3, p], 0.10, 0.5, k * 0.03, 0.0, B.ABU, 8)
		pj.after(0.4 + k * 0.03, func():
			var n = B.kume(pj, p, Vector3(0.95, 0.42, 0.80) * randf_range(0.8, 1.2), B.ABU, 0.50)
			n.scale = Vector3.ONE * 0.1
			var tw = n.create_tween()
			tw.tween_property(n, "scale", Vector3.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			tw.tween_property(n, "global_position", p + Vector3(randf_range(-1.6, 1.6), 0.2, randf_range(-1.6, 1.6)), 6.4).set_trans(Tween.TRANS_SINE)
			B.coz(n, 7.0, 0.7, 0.5)
			var kn := [n]
			pj.every(7.0, 0.55 + 0.17 * k, func(_i, _k2):
				var x = VFX.canli(kn)
				if x != null:
					I.nokta(pj, x.global_position + Vector3(randf_range(-0.4, 0.4), randf_range(-0.1, 0.2), randf_range(-0.3, 0.3)), 0.42, B.CAKRA, 0.05, 0.05, 0.30), Callable()))
	pj.every(8.0, 0.5, func(_i, _k):
		if not is_instance_valid(c):
			return
		for e in pj.enemies_near(c, center, 22.0):
			if e.has_method("lose_target"):
				e.lose_target(1.0)
			if e is Player and e.combat:
				e.combat.lock_target = null, Callable())


# ================================================================== 004 Mushidama
static func hijutsu_mushidama(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 22.0)
	if tt == null:
		return
	var h = I.boy(tt)
	var s = maxf(1.0, h / 1.8)
	var m = tt.global_position
	var d = I.yon2(m - c.global_position)
	var sg = d.cross(UP)
	Sfx.play("th_bugs", m, 0.9)
	Sfx.play("wind", m, 2.0, 0.5)
	var e0 = _el(c, true)
	B.akinti(pj, [e0, e0.lerp(m, 0.5) - UP * 0.5, pj.gp(m - d * 1.2 * s) + UP * 0.15], 0.15, 0.24, 0.0, 0.05, B.ABU, 14)
	# bacak arası, ense, iki kol altı, sırt: ayrı sürüler ortadaki açıklığı küçültür
	var Y = [[m - d * 1.6 * s + UP * 0.1, m + UP * h * 0.18, m + d * 0.45 * s + UP * h * 0.42],
		[m + d * 1.7 * s + UP * h * 1.3, m + d * 0.6 * s + UP * h * 1.05, m - d * 0.25 * s + UP * h * 0.88],
		[m + sg * 1.9 * s + UP * h * 0.3, m + sg * 0.8 * s + UP * h * 0.55, m - d * 0.4 * s + UP * h * 0.68],
		[m - sg * 1.9 * s + UP * h * 0.4, m - sg * 0.8 * s + UP * h * 0.6, m - d * 0.4 * s + UP * h * 0.60],
		[m + d * 1.8 * s + UP * 0.2, m + d * 0.8 * s + UP * h * 0.35, m + sg * 0.3 * s + UP * h * 0.55]]
	for k in 5:
		B.akinti(pj, Y[k], 0.20 * s, 0.34, 0.18 + k * 0.035, 0.16, B.ABU, 12)
	pj.after(0.6, func():
		if not pj.live(tt) or not is_instance_valid(c):
			return
		pj.swarm_body(tt, 4.5, 1.0, 0.05)
		var kr = B.kume(null, Vector3.ZERO, Vector3(0.86, h * 0.60 / s, 0.86) * s, B.ABU, 0.20)
		tt.add_child(kr)
		kr.position = UP * h * 0.52
		var tw = kr.create_tween()
		tw.tween_method(func(v: float): B.par(kr, "dol", v), 0.20, 0.58, 0.45).set_ease(Tween.EASE_OUT)   # açıklık küçülür
		tw.parallel().tween_property(kr, "scale", Vector3.ONE, 0.45).from(Vector3.ONE * 1.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		B.coz(kr, 4.0, 0.5, 0.58)
		B.bedende(pj, tt, 4.5, 30)
		pj.st(tt, "bind", 3.5)
		var ke := [tt]
		pj.every(4.5, 0.5, func(i, _k):
			var x = VFX.canli(ke)
			if pj.live(x) and is_instance_valid(c):
				pj.hit(c, x.global_position + UP, 1.0, pj.inf(c, "hijutsu_mushidama", 0.18, {"knock": 0.0, "chakra_drain": 8.0}))
				B.emis(pj, x)
				if i % 2 == 0:
					pj.chakra_gain(c, 3.0), func():
			var x = VFX.canli(ke)
			if x != null:
				B.kacis(pj, x.global_position + UP * h * 0.5, 40, 0.5 * s, 4.0, 0.9)))


# ================================================================== 005 Kidaichū — Mushikui
static func kidaichu_mushikui(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 3.2)
	if tt == null or tt.global_position.distance_to(c.global_position) > 3.2 + tt.radius:
		if c is Player:
			Hud.msg("Kidaichū için düşmana dokunmalısın (yakın mesafe).", Color(0.85, 0.85, 0.7))
		return
	var h = I.boy(tt)
	var el = _el(c, true)
	var deg = tt.global_position + UP * h * 0.62 - I.yon2(tt.global_position - c.global_position) * 0.2
	# parmak izi: temasta beş küçük kara leke
	for k in 5:
		var a = -0.9 + k * 0.45
		I.nokta(pj, deg + UP * cos(a) * 0.07 + I.yon2(deg - el).cross(UP) * sin(a) * 0.08, 0.07, B.ABU, 0.02, 0.25, 0.25, {"koyu": 1.0})
	pj.swarm_body(tt, 8.0, 0.2, 0.0)
	var bugs = []
	var bones = ["Hips", "Spine", "Chest", "UpperChest", "RightUpperArm", "LeftUpperArm", "RightUpperLeg", "LeftUpperLeg"]
	var m = B.yeni("bocek", [Color("14171C"), Color("3A3F48"), Color("9DB8AE")])
	for k in 5:
		var mi = I.mi(B.kidai(), m)
		I.koy(pj, mi, deg)
		mi.scale = Vector3.ONE * 0.01
		bugs.append({"mi": mi, "bone": bones[(k * 3) % bones.size()], "a": randf() * TAU, "sp": randf_range(0.6, 1.2) * (1.0 if k % 2 == 0 else -1.0), "ph": randf() * TAU})
	var tm = tt.get("model")
	var sk = tm.skel if tm and is_instance_valid(tm) and tm.get("skel") != null else null
	var ke := [tt]
	var ks := [sk]
	pj.every(8.0, 1.0 / 30.0, func(i, k):
		var x = VFX.canli(ke)
		var skl = VFX.canli(ks)
		if not pj.live(x) or not is_instance_valid(c):
			return
		m.set_shader_parameter("ara", 0.15 + 0.85 * k + 0.12 * sin(i * 0.25))   # büyüdükçe kabuk plakaları aralanır
		for bn in bugs.size():
			var bg = bugs[bn]
			var mi = bg["mi"]
			if not is_instance_valid(mi):
				continue
			var bi = skl.find_bone(bg["bone"]) if skl != null else -1
			var bxf: Transform3D = skl.global_transform * skl.get_bone_global_pose(bi) if bi >= 0 else Transform3D(Basis.IDENTITY, x.global_position + UP * h * 0.6)
			bg["a"] = float(bg["a"]) + float(bg["sp"]) * 0.045
			var r = 0.10 if String(bg["bone"]).contains("Arm") or String(bg["bone"]).contains("Leg") else 0.17
			var ax: Vector3 = bxf.basis.y.normalized()
			var px: Vector3 = bxf.basis.x.normalized()
			var pz: Vector3 = bxf.basis.z.normalized()
			var off = (px * cos(bg["a"]) + pz * sin(bg["a"]))
			var tang = (px * -sin(bg["a"]) + pz * cos(bg["a"])) * signf(float(bg["sp"])) + ax * 0.5 * cos(i * 0.05 + float(bg["ph"]))
			tang = (tang - off * tang.dot(off)).normalized()
			var by = (0.07 + 0.31 * smoothstep(0.0, 0.42, k - bn * 0.03)) * maxf(1.0, h / 1.8)   # kara taneden iri kabukluya
			mi.global_transform = Transform3D(Basis(tang.cross(off), tang, off) * Basis.from_scale(Vector3.ONE * by), bxf.origin + off * (r + by * 0.10) + ax * (0.10 + sin(i * 0.05 + float(bg["ph"])) * 0.12))
		if i % 15 == 0:
			pj.hit(c, x.global_position + UP, 1.0, pj.inf(c, "kidaichu_mushikui", 0.08 + k * 0.3, {"knock": 0.0, "kind": "light", "chakra_drain": 4.0 + k * 8.0, "bleed": 0.5}))
			B.emis(pj, x)
			if i % 60 == 0:
				I.sac(pj, I.kiymik_mesh(), [Color("4A0A0E"), Color("8C1A1C"), Color("C8403A")], x.global_position + UP * h * 0.6, 8, 2.2, 0.45, 0.06, {"dus": 8.0}), func():
		for bg in bugs:
			if is_instance_valid(bg["mi"]):
				var mi = bg["mi"]
				var tw = mi.create_tween()
				tw.tween_property(mi, "scale", Vector3.ONE * 0.01, 0.3)
				tw.tween_callback(mi.queue_free))
	Sfx.play("th_bugs", c.global_position, 1.6, 0.7)


# ================================================================== 006 Mushi Kame / Kabe
static func _kubbe() -> ArrayMesh:
	return I.cached("bocek_kubbe", func():
		return K.izgara(44, 22, func(u, v):
			var a = u * TAU
			var e = lerpf(-0.42, PI * 0.5, v)
			return Vector3(cos(e) * cos(a), sin(e), cos(e) * sin(a))))


static func mushi_kabe(pj, c: Node3D, _t: Node3D) -> void:
	var bs = pj.body_scale(c)
	var kok = Node3D.new()
	c.add_child(kok)
	kok.position = UP * 1.0 * bs
	for k in 2:   # etek hızlı döner; tepedeki açıklık en son örülür
		var n = B.yuzey(_kubbe(), B.ABU, {"bas": 0.0, "dol": 0.52 - k * 0.05, "etek": 1.0, "lob": 0.10, "yakin": 3.2}, {"tip": 1.0, "hiz": 3.2 if k == 0 else -2.2, "sik": 1.5 + k * 0.5})
		n.scale = Vector3.ONE * (3.05 - k * 0.22) * bs
		kok.add_child(n)
		I.git(n, "bas", 0.0, 0.93, 0.38, k * 0.05).set_ease(Tween.EASE_OUT)
		I.git(n, "bas", 0.93, 1.5, 0.45, 0.45 + k * 0.05)
	for s in [1.0, -1.0]:
		var e = _el(c, s > 0)
		var q = c.global_position + c.global_transform.basis.x * s * 2.6 * bs
		B.akinti(pj, [e, e.lerp(q, 0.6) - UP * 0.3, q, q + c.global_transform.basis.z * s * 1.6 + UP * 0.6], 0.2, 0.3, 0.0, 0.05, B.ABU, 16)
	var kc := [c]
	var kk := [kok]
	var T = []
	for i in 70:
		T.append([randf() * TAU, pow(randf(), 1.7) * 1.7 - 0.35, randf_range(3.0, 5.0), randf_range(0.97, 1.08)])
	var sw = B.suru(pj, 70, 8.0, func(i: int, u: float, tm: float) -> Array:
		var x = VFX.canli(kc)
		if x == null or VFX.canli(kk) == null or not x.is_inside_tree():
			return [Vector3.ZERO, UP, 0.0]
		var q = T[i]
		var a = q[0] + tm * q[2] * (1.25 - q[1] * 0.4)
		var d = Vector3(cos(a) * cos(q[1]), sin(q[1]), sin(a) * cos(q[1]))
		return [x.global_position + UP * 1.0 * bs + d * 3.1 * bs * q[3], Vector3(-sin(a), 0, cos(a)), 0.10 * smoothstep(0.0, 0.05, u) * (1.0 - smoothstep(0.96, 1.0, u)), d])
	B.coz(kok, 7.55, 0.45, 0.52)
	var taken = [0.0]
	var cap = 140.0 * Jutsu._mult(c)
	pj.every(8.0, 0.1, func(i, _k):
		var x: Node3D = VFX.canli(kc)
		var kb = VFX.canli(kk)
		if x == null or kb == null:
			return
		for n in pj.get_tree().current_scene.get_children():
			if n is Projectile and not n.dead and n.shooter != x and Combat.hostile(x, n.shooter) and n.global_position.distance_to(x.global_position + UP) < 3.4:
				taken[0] += float(n.info.get("dmg", 10.0))
				_yut(kb, n.global_position, 0.9)
				B.kacis(pj, n.global_position, 14, 0.1, 2.0, 0.5)
				n.queue_free()
		if taken[0] > cap:   # yeterince güçlü saldırı: kubbe dağılır
			B.kacis(pj, x.global_position + UP, 80, 2.8 * bs, 8.0, 1.2)
			if is_instance_valid(sw):
				sw.queue_free()
			kb.queue_free()
			kk[0] = null
			return
		if i % 5 == 0:
			for e in pj.enemies_near(x, x.global_position, 3.6):
				pj.hit(x, e.global_position + UP, 0.8, pj.inf(x, "mushi_kabe", 0.12, {"knock": 5.0, "chakra_drain": 4.0}))
				B.emis(pj, e)
				pj.chakra_gain(x, 2.0), Callable())
	Sfx.play("th_bugs", c.global_position, 1.0)
	Sfx.play("wind", c.global_position, 2.2, 0.6)


## Darbe yerinde sürü boşluğa akar, sonra kapanır
static func _yut(n: Node3D, p: Vector3, r: float) -> void:
	if not is_instance_valid(n):
		return
	n.create_tween().tween_method(func(u: float): B.par(n, "yut", Vector4(p.x, p.y, p.z, r * sin(u * PI))), 0.0, 1.0, 0.65)


# ================================================================== 007 Mushitatsumaki
static func aburame_mushi_hashira(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 24.0)
	var o = pj.gp(c.global_position)
	var d = I.yon2(tt.global_position - o) if tt else pj.fwd(c, t)
	var uz = clampf(o.distance_to(tt.global_position), 4.0, 24.0) if tt else 12.0
	Sfx.play("th_bugs", o, 0.9)
	Sfx.play("wind", o, 2.0, 0.6)
	var bul = 4
	for k in 9:   # geniş tarak: yere yakın dokuz diş
		var v = d.rotated(UP, (k - 4) * 0.21)
		var a = o + v * 0.6 + UP * 0.9
		var L = uz if k == bul else uz * randf_range(0.75, 0.95)
		var P = [a, pj.gp(o + v * L * 0.35) + UP * 0.4, pj.gp(o + v * L * 0.7) + UP * 0.3, pj.gp(o + v * L) + UP * (0.6 if k == bul else 0.25)]
		if k != bul and tt:   # ötekiler bulanın peşine toplanır
			P.append(pj.gp(tt.global_position) + UP * 0.8)
		B.akinti(pj, P, 0.24 if k == bul else 0.17, 0.72 if k == bul else 0.88, 0.0, 0.08, B.ABU, 13)
	if tt == null:
		return
	pj.after(0.9, func():
		if not pj.live(tt) or not is_instance_valid(c):
			return
		# hedefin gerçek boyutu (kuyruklu canavar/dev çağrı): hortum bedeni sarar, içinde kaybolmaz
		var tr = float(tt.get("radius")) if tt.get("radius") != null else 0.38
		var th = float(tt.get("height")) if tt.get("height") != null else 1.8
		var r1 = maxf(1.9, tr * 1.5)
		var r0 = maxf(1.2, tr * 1.2)
		var H = maxf(7.0, th * 1.15)
		var kok = Node3D.new()
		tt.add_child(kok)
		for k in 2:
			var n = B.yuzey(I.cached("bocek_hortum%d" % k, func(): return K.izgara(36, 26, func(u, v):
				var a = u * TAU
				var r = lerpf(0.55, 1.0, pow(v, 0.8)) * (1.0 + 0.10 * sin(v * 11.0 + a * 2.0))
				return Vector3(cos(a) * r + sin(v * 5.0) * 0.12 * v, v, sin(a) * r + cos(v * 4.0) * 0.10 * v))), B.ABU, {"bas": 0.0, "dol": 0.55 - k * 0.04, "etek": 1.0, "lob": 0.14, "yakin": 2.6}, {"tip": 1.0, "hiz": 4.2 if k == 0 else 3.0, "sik": 1.5 + k * 0.6})
			n.scale = Vector3(r1, H, r1) * (1.0 - k * 0.24)
			kok.add_child(n)
			I.git(n, "bas", 0.0, 1.5, 0.40, k * 0.05).set_ease(Tween.EASE_OUT)
		for k in 2:   # hortumun dışına sarılan kalın koyu kollar
			var P = []
			var R = []
			for i in 26:
				var u = i / 25.0
				var a = u * 9.0 + PI * k
				var r = lerpf(r0, r1 * 1.15, u)
				P.append(Vector3(cos(a) * r, u * H * 0.96, sin(a) * r))
				R.append(0.26 * sin(PI * clampf(u, 0.04, 0.98)) * r1 / 1.9 + 0.03)
			var n = B.yuzey(I.boru(P, R, 9), B.ABU, {"bas": 0.0, "dol": 0.66, "lob": 0.09, "yakin": 2.0}, {"hiz": 5.0, "sik": 3.4})
			kok.add_child(n)
			I.git(n, "bas", 0.0, 1.0, 0.5, 0.08 + k * 0.08)
		var kd := [kok]
		kok.create_tween().tween_method(func(u: float):
			if is_instance_valid(kd[0]):
				kd[0].rotation.y = -u * 24.0, 0.0, 1.0, 3.0)
		B.coz(kok, 2.5, 0.45, 0.55)
		pj.st(tt, "bind", 2.6)
		var ke := [tt]
		var T = []
		for i in 60:
			T.append([randf() * TAU, randf(), randf_range(6.0, 9.0)])
		B.suru(pj, 60, 2.9, func(i: int, u: float, tm: float) -> Array:
			var x = VFX.canli(ke)
			if x == null or not x.is_inside_tree():
				return [Vector3.ZERO, UP, 0.0]
			var q = T[i]
			var v = fposmod(q[1] + tm * 0.28, 1.0)
			var a = q[0] + tm * q[2]
			return [x.global_position + Vector3(cos(a), 0, sin(a)) * lerpf(r0, r1 * 1.25, v) + UP * v * H, Vector3(-sin(a), 0.25, cos(a)), 0.11 * sin(PI * v) * (1.0 - smoothstep(0.9, 1.0, u)), Vector3(cos(a), 0, sin(a))])
		pj.every(2.8, 0.35, func(_i, _k):
			var x = VFX.canli(ke)
			if pj.live(x) and is_instance_valid(c):
				x.take_hit(pj.inf(c, "aburame_mushi_hashira", 0.28, {"knock": 0.0, "kind": "light", "chakra_drain": 9.0}))
				pj.chakra_gain(c, 2.0)
				B.emis(pj, x), Callable()))


# ================================================================== 008 Mushiheki
static func hijutsu_mushiheki(pj, c: Node3D, _t: Node3D) -> void:
	var d = I.yon2(c.face_dir() if c.has_method("face_dir") else Vector3.FORWARD)
	var at = pj.gp(c.global_position + d * 3.0)
	var sg = d.cross(UP)
	var wall = Node3D.new()
	I.koy(pj, wall, at)
	wall.look_at(at + d, UP)
	for k in 3:
		var n = B.yuzey(I.cached("bocek_duvar%d" % k, func():
			var nz = FastNoiseLite.new()
			nz.seed = 60 + k
			nz.frequency = 1.1
			return K.izgara(40, 26, func(u, v):
				var x = u * 2.0 - 1.0
				var tepe = 1.0 - 0.20 * x * x + nz.get_noise_1d(x * 2.6) * 0.10
				var y = (v * 9.6 - 0.4) * tepe
				var gen = 5.9 + 0.5 * nz.get_noise_1d(y * 0.35 + 7.0) * 2.0
				return Vector3(x * gen, y, 0.55 - k * 0.5 - x * x * 0.7 + nz.get_noise_2d(x * 2.0, y * 0.3) * 0.5))), B.ABU, {"bas": 0.0, "dol": [0.60, 0.72, 0.56][k], "dalga": 0.55, "lob": 0.16, "yakin": 2.6}, {"tip": 1.0, "hiz": [1.6, 2.4, 1.2][k], "sik": [1.1, 0.9, 1.5][k], "yon": [Vector3(0.6, 1, 0), Vector3(-0.8, 1, 0), Vector3(0.2, 1.2, 0)][k]})
		wall.add_child(n)
		I.git(n, "bas", 0.0, 1.5, 0.42, k * 0.05).set_ease(Tween.EASE_OUT)
	B.coz(wall, 6.45, 0.6, 0.66)
	for s in [1.0, -1.0]:
		var e = _el(c, s > 0)
		B.akinti(pj, [e, e + d * 1.2 - UP * 0.4, at + sg * s * 2.4 + UP * 0.4, at + sg * s * 4.0 + UP * 2.6], 0.30, 0.34, 0.0, 0.12, B.ABU, 18)
	var T = []
	for i in 70:
		T.append([randf_range(-5.6, 5.6), randf(), randf_range(0.10, 0.22), randf() * TAU, 1.0 if randf() < 0.5 else -1.0])
	B.suru(pj, 70, 6.6, func(i: int, u: float, tm: float) -> Array:
		var q = T[i]
		var v = fposmod(q[1] + tm * q[2], 1.0)
		var x = q[0] + sin(tm * 2.0 + q[3]) * 0.5
		return [at + sg * x + UP * v * (9.4 - x * x * 0.06) + d * q[4] * (0.75 + 0.2 * sin(tm * 3.0 + q[3])), UP + sg * cos(tm * 2.0 + q[3]) * 0.9, 0.13 * minf(1.0, v * 6.0) * smoothstep(0.03, 0.1, u) * (1.0 - smoothstep(0.93, 1.0, u)), d * q[4]])
	var kw := [wall]
	pj.every(6.5, 0.05, func(_i, _k):
		var x = VFX.canli(kw)
		if x == null or not is_instance_valid(c):
			return
		for n in pj.get_tree().current_scene.get_children():
			if n is Projectile and not n.dead and n.shooter != c and Combat.hostile(c, n.shooter):
				var rel: Vector3 = n.global_position - at
				if absf(rel.dot(d)) < 1.2 and absf(rel.dot(sg)) < 6.0 and rel.y < 8.5:
					_yut(x, n.global_position, 1.5)
					B.kacis(pj, n.global_position, 16, 0.2, 2.5, 0.6)
					n.queue_free(), Callable())
	Sfx.play("th_bugs", at, 0.8)
	Sfx.play("wind", at, 1.8, 0.7)


# ================================================================== 009 Mushimayu
static func hijutsu_mushimayu(pj, c: Node3D, _t: Node3D) -> void:
	var DUR = 5.0
	var bs = pj.body_scale(c)
	var kok = Node3D.new()
	c.add_child(kok)
	kok.scale = Vector3.ONE * bs
	var rr = func(v: float) -> float: return 0.92 * pow(sin(PI * clampf(0.06 + v * 0.90, 0.0, 1.0)), 0.55)
	for k in 14:   # topuktan başlayan çapraz ipek örgü
		var yn = 1.0 if k % 2 else -1.0
		var a0 = TAU * k / 14.0
		var P = []
		var R = []
		for i in 30:
			var v = i / 29.0
			var a = a0 + yn * v * 4.4
			var r = rr.call(v) * (1.0 + 0.03 * sin(k * 2.1 + v * 9.0))
			P.append(Vector3(cos(a) * r, v * 1.95 - 0.02, sin(a) * r))
			R.append(0.030 + 0.014 * sin(k * 1.7 + v * 5.0))
		var n = I.mi(I.boru(P, R, 6), I.mat("govde", B.IPEK, {"lif": 0.7}))
		n.set_instance_shader_parameter("yakin", 1.0)
		n.set_instance_shader_parameter("bas", 0.0)
		kok.add_child(n)
		I.git(n, "bas", 0.0, 1.0, 1.05, (k % 7) * 0.03)
		I.git(n, "kuy", 0.0, 1.0, 0.45, DUR - 0.05 + (k % 5) * 0.03)
	var zar = B.yuzey(I.cached("bocek_koza", func(): return K.izgara(36, 22, func(u, v):
		var a = u * TAU
		var r = 0.90 * pow(sin(PI * clampf(0.06 + v * 0.90, 0.0, 1.0)), 0.55)
		return Vector3(cos(a) * r, v * 1.95 - 0.02, sin(a) * r))), [Color("3B4742"), Color("7D958B"), Color("D3E1D8")], {"bas": 0.0, "dol": 0.60, "lob": 0.03, "yakin": 1.0}, {"tip": 1.0, "hiz": 0.35, "sik": 3.6})
	kok.add_child(zar)
	I.git(zar, "bas", 0.0, 1.5, 1.7, 0.1)
	var km = []
	for k in 6:   # içeriden aralıklı kabarmalar
		var v = 0.25 + 0.1 * k
		var a = k * 2.4
		var n = I.mi(K.topak(k % 4), I.mat("govde", B.IPEK))
		n.set_instance_shader_parameter("yakin", 1.0)
		kok.add_child(n)
		n.position = Vector3(cos(a), 0, sin(a)) * rr.call(v) * 0.86 + UP * v * 1.95
		n.scale = Vector3.ONE * 0.01
		km.append(n)
	var ck = [c]
	pj.every(DUR, 0.1, func(i, _k):
		var x: Node3D = VFX.canli(ck)
		if pj.live(x) and x.get("model"):   # koza boyunca diz çökük + eller mühürde (anime)
			x.set_meta("kneel", true)
			x.model.overlay.charge_k = 1.0
			x.model.overlay.set_pose("seal", 1.0)
		if i > 12 and i % 5 == 0:
			var n = km[(i / 5) % 6]
			if is_instance_valid(n):
				var tw = n.create_tween()
				tw.tween_property(n, "scale", Vector3(0.24, 0.20, 0.24), 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
				tw.tween_property(n, "scale", Vector3.ONE * 0.01, 0.34), Callable())
	var T = []
	for i in 40:
		T.append([randf() * TAU, randf(), 1.0 if i % 2 else -1.0])
	B.suru(pj, 40, DUR, func(i: int, u: float, tm: float) -> Array:
		var x = VFX.canli(ck)
		if x == null or not x.is_inside_tree():
			return [Vector3.ZERO, UP, 0.0]
		var q = T[i]
		var v = fposmod(q[1] * 0.5 + tm * 0.22, 1.0)
		var a = q[0] + q[2] * v * 4.4
		var dd = Vector3(cos(a), 0, sin(a))
		return [x.global_position + (dd * (rr.call(v) + 0.05) + UP * v * 1.95) * bs, dd.cross(UP) * -q[2] + UP * 0.6, 0.065 * bs * sin(PI * v), dd], B.ABU, 0.0)
	pj.busy(c, DUR)
	if c is Player:
		c.input_locked = DUR
		Buffs.add("mushimayu", DUR, {"speed": 0.0, "armor": 1.3})   # savunmasız: aldığı hasar artar
	I.sil(kok, DUR + 0.7)
	Sfx.play("th_bugs", c.global_position, 1.2, 0.7)
	pj.after(DUR, func():
		if is_instance_valid(zar):
			B.coz(zar, 0.0, 0.5, 0.6)
		if not pj.live(c):
			return
		if c.get("model"):
			c.model.overlay.charge_k = 0.0
			c.model.overlay.set_pose("seal", 0.0)
		if c.has_meta("kneel"):
			c.remove_meta("kneel")
		B.kacis(pj, c.global_position + UP, 60, 0.7, 5.0, 1.1)
		if c is Player:
			Game.profile["kikaichu"] = LazyFx.g("ClanMech").KOLONI_MAX
			Buffs.add("mushi_buyume", 40.0, {"jutsu": 1.25, "_name": "Büyümüş Kikaichū", "_desc": "böcek teknikleri güçlü"})
			Hud.msg("Koza açıldı: kikaichū kolonin doldu ve böceklerin güçlendi.", Color(0.75, 0.85, 0.6))
		elif c.has_method("add_buff"):
			c.add_buff("mushi_buyume", 40.0, {"jutsu": 1.25}))


# ================================================================== 010 Mushi Nawa
static func _halat() -> ArrayMesh:   # üç akıntının burulduğu ip: 0 → -Z yönünde 1 birim
	return I.cached("bocek_halat", func():
		var st = SurfaceTool.new()
		for k in 3:
			var P = []
			var R = []
			for i in 34:
				var u = i / 33.0
				var a = u * 13.0 + TAU * k / 3.0
				var r = 0.060 * smoothstep(0.0, 0.12, u) + 0.10 * (1.0 - smoothstep(0.0, 0.12, u))   # yen ağzında üç ayrı kol
				P.append(Vector3(cos(a) * r, sin(a) * r, -u))
				R.append(0.062 + 0.014 * sin(i * 2.1 + k))
			var m = I.boru(P, R, 8)
			if k == 0:
				st.create_from(m, 0)
			else:
				st.append_from(m, 0, Transform3D.IDENTITY)
		return st.commit())


static func mushi_nawa_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 16.0)
	pj.busy(c, 0.8)
	pj.anim(c, "push", 1.2)
	Sfx.play("th_bugs", c.global_position, 1.0)
	if tt == null:
		return
	var kc := [c]
	var ke := [tt]
	var h = I.boy(tt)
	var s = maxf(1.0, h / 1.8)
	var ip = B.yuzey(_halat(), B.ABU, {"bas": 0.0, "dol": 0.72, "lob": 0.02, "yakin": 0.8}, {"hiz": 4.0, "sik": 5.5, "yon": Vector3(0, 0, -1)})
	I.koy(pj, ip, _el(c, true))
	I.git(ip, "bas", 0.0, 1.0, 0.22)
	var yer = func():
		var x = VFX.canli(kc)
		var y = VFX.canli(ke)
		if x == null or y == null or not is_instance_valid(ip) or not y.is_inside_tree():
			return
		var a = _el(x, true)
		var b = y.global_position + UP * h * 0.58
		var v = b - a
		if v.length() > 0.1:
			ip.global_transform = Transform3D(Basis.looking_at(v.normalized(), UP) * Basis.from_scale(Vector3(1.2, 1.2, v.length())), a)
	yer.call()
	ip.create_tween().tween_method(func(_v: float): yer.call(), 0.0, 1.0, 2.6)
	pj.after(0.22, func():
		if not pj.live(tt) or not pj.live(c):
			ip.queue_free()
			return
		var kok = Node3D.new()   # hedefte yeniden üçe açılıp dolanır
		tt.add_child(kok)
		for k in 3:
			var P = []
			var R = []
			for i in 26:
				var u = i / 25.0
				var a = u * TAU * 1.7 * (1.0 if k != 1 else -1.0) + k * 0.4
				P.append(Vector3(cos(a) * (0.33 + 0.03 * sin(u * 9.0)), 0.58 * h / s + (u - 0.15) * [0.55, -0.60, 0.12][k], sin(a) * 0.29))
				R.append(0.055 * (1.0 - 0.6 * u))
			var n = B.yuzey(I.boru(P, R, 8), B.ABU, {"bas": 0.0, "dol": 0.70, "lob": 0.015, "yakin": 0.8}, {"hiz": 3.0, "sik": 6.0})
			kok.add_child(n)
			I.git(n, "bas", 0.0, 1.0, 0.24, k * 0.04)
		kok.scale = Vector3.ONE * s
		B.coz(kok, 1.9, 0.35, 0.70)
		B.coz(ip, 1.9, 0.30, 0.72)
		pj.swarm_body(tt, 2.2, 0.5, 0.02)
		B.emis(pj, tt)
		pj.st(tt, "bind", 2.2)
		pj._kc()._kikai_drain(c, tt, 0.06)
		var a1 = tt.global_position
		var dest = pj.gp(c.global_position + c.face_dir() * 2.0)
		tt.create_tween().tween_property(tt, "global_position", Vector3(dest.x, a1.y, dest.z), 0.5).set_trans(Tween.TRANS_QUAD)
		Combat.popup_text(tt.global_position + UP * 2.3, "Böcek ipi!", Color(0.6, 0.6, 0.55)))


# ================================================================== 011 Mushiyose
static func hijutsu_mushiyose(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.8)
	pj.anim(c, "crouch", 1.0)
	var g = pj.gp(c.global_position + c.face_dir() * 0.8)
	Combat.start_sensing(c, 45.0, 12.0)
	Sfx.play("th_bugs", g, 1.2)
	var kol_ = []   # avuçtan yayılan mavi ağ: kırık ışınlar + düğümler
	for k in 9:
		var P = [g + UP * 0.05]
		for i in range(1, 5):
			var a = TAU * k / 9.0 + sin(k * 3.7 + i * 1.9) * 0.16
			P.append(pj.gp(g + Vector3(cos(a), 0, sin(a)) * i * 1.55) + UP * 0.05)
		kol_.append(P)
		_ag_teli(pj, P, 0.032, 0.40, 0.0)
	for i in range(1, 5):
		for k in 9:
			if (k * 5 + i * 3) % 7 == 0:
				continue   # ağ yer yer kopuk
			_ag_teli(pj, [kol_[k][i], (kol_[k][i] + kol_[(k + 1) % 9][i]) * 0.5 + (g - kol_[k][i]) * 0.05, kol_[(k + 1) % 9][i]], 0.020, 0.18, 0.10 * i + 0.04)
	for k in 9:
		for i in range(1, 5):
			if (k + i) % 2 == 0:
				I.nokta(pj, kol_[k][i] + UP * 0.08, 0.16, B.CAKRA, 0.10 * i, 1.9, 0.4)
	B.suru(pj, 27, 2.6, func(i: int, u: float, tm: float) -> Array:   # düğümlere konan böcekler ışın boyunca avuca yürür
		var P = kol_[i % 9]
		var b = 0.35 + 0.05 * (i % 5)
		var v0 = 1.0 - 0.25 * (i / 9)
		if tm < b:   # konuş
			return [P[4 - i / 9] + UP * (1.0 - tm / b) * 1.4, Vector3(1, -1, 0), 0.12, UP]
		var f = maxf(0.02, v0 * (1.0 - (tm - b) / (2.1 - b)))
		var p = B.egri(P, f)
		return [p + UP * 0.03, B.egri(P, maxf(0.0, f - 0.03)) - p, 0.13 * smoothstep(0.02, 0.10, f) * (1.0 - smoothstep(0.92, 1.0, u)), UP], B.ABU, 0.0)
	pj.after(0.8, func():
		if not is_instance_valid(c):
			return
		var n = 0
		for e in pj.enemies_near(c, c.global_position, 45.0):
			pj.st(e, "marked", 12.0)
			n += 1
			if c is Player:   # işaret: başının üstünde dönen tek haberci
				_haberci(pj, e, 12.0)
		if c is Player:
			Hud.msg("Böcekler %d düşmanın yerini fısıldadı (işaretlendi)." % n, Color(0.6, 0.85, 1.0)))


static func _ag_teli(pj, P: Array, r: float, sn: float, bekle: float) -> void:
	var o: Vector3 = P[0]
	var Q = []
	var R = []
	for q in P:
		Q.append(q - o)
		R.append(r)
	R[R.size() - 1] = r * 0.4
	var n = I.mi(I.boru(Q, R, 5), I.mat("govde", B.CAKRA))
	n.set_instance_shader_parameter("yakin", 0.6)
	n.set_instance_shader_parameter("parla", 0.35)
	I.koy(pj, n, o)
	n.set_instance_shader_parameter("bas", 0.0)
	I.git(n, "bas", 0.0, 1.0, sn, bekle)
	I.git(n, "bas", 1.0, 0.0, 0.5, 2.0)   # ağ avuca çekilir
	I.sil(n, 2.6)


static func _haberci(pj, e: Node3D, dur: float) -> void:
	var ke := [e]
	var h = I.boy(e)
	B.suru(pj, 3, dur, func(i: int, u: float, tm: float) -> Array:
		var x = VFX.canli(ke)
		if x == null or not x.is_inside_tree():
			return [Vector3.ZERO, UP, 0.0]
		var a = tm * 3.2 + TAU * i / 3.0
		return [x.global_position + UP * (h + 0.38 + 0.05 * sin(tm * 4.0 + i)) + Vector3(cos(a), 0, sin(a)) * 0.22, Vector3(-sin(a), 0, cos(a)), 0.15 * (1.0 - smoothstep(0.96, 1.0, u))], [Color("1F4F88"), Color("2C6CA8"), Color("BFE9FF")])


# ================================================================== 012 Bōsui no Jin
static func bosui_no_jin(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 22.0)
	pj.busy(c, 0.8)
	pj.anim(c, "push", 1.0)
	if tt == null:
		return
	Sfx.play("th_bugs", tt.global_position, 0.9)
	pj.st(tt, "sealed", 3.0)
	var h = I.boy(tt)
	var s = maxf(1.0, h / 1.8)
	var ke := [tt]
	var ig = func(v: float) -> float: return 0.06 + 1.45 * pow(sin(PI * v), 1.4)   # iki ucu dar, ortası şişkin
	for q in [1.0, -1.0]:
		var e = _el(c, q > 0)
		B.akinti(pj, [e, e.lerp(tt.global_position, 0.6) + UP * 1.6 * q + UP * 0.6, tt.global_position + UP * (3.0 * s if q > 0 else 0.1)], 0.16, 0.24, 0.0, 0.05, B.ABU, 12)
	var kok = Node3D.new()
	tt.add_child(kok)
	for k in 3:
		var P = []
		var R = []
		for i in 44:
			var v = i / 43.0
			var a = v * TAU * 2.6 + TAU * k / 3.0
			P.append(Vector3(cos(a), 0, sin(a)) * ig.call(v) + UP * (v * 3.1 - 0.05))
			R.append(0.02 + 0.17 * pow(sin(PI * v), 0.8))
		var n = B.yuzey(I.boru(P, R, 9), B.ABU, {"bas": 0.0, "dol": 0.66, "lob": 0.05, "yakin": 1.6}, {"hiz": 5.0, "sik": 4.2})
		kok.add_child(n)
		I.git(n, "bas", 0.0, 1.0, 0.35, 0.10 + k * 0.05)
	var kk := [kok]
	kok.create_tween().tween_method(func(u: float):
		if is_instance_valid(kk[0]):
			kk[0].rotation.y = -u * 19.0
			var g = lerpf(1.35, 0.62, smoothstep(0.08, 0.92, u)) * (1.0 + 0.05 * sin(u * 60.0))   # helezon sıkışır
			kk[0].scale = Vector3(g, 1.0 + (1.35 - g) * 0.10, g) * s, 0.0, 1.0, 3.0)
	B.coz(kok, 2.75, 0.35, 0.66)
	B.suru(pj, 50, 3.1, func(i: int, u: float, tm: float) -> Array:
		var x = VFX.canli(ke)
		if x == null or not x.is_inside_tree():
			return [Vector3.ZERO, UP, 0.0]
		var v = fposmod(i * 0.618 + tm * 0.35, 1.0)
		var a = v * TAU * 2.6 + TAU * (i % 3) / 3.0 + tm * 6.3 + 0.3
		var d = Vector3(cos(a), 0, sin(a))
		return [x.global_position + (d * ig.call(v) * lerpf(1.45, 0.72, u) + UP * v * 3.1) * s, Vector3(-sin(a), 0.3, cos(a)), 0.09 * s * smoothstep(0.02, 0.12, u) * (1.0 - smoothstep(0.92, 1.0, u)), d])
	pj.every(3.0, 1.0 / 30.0, func(i, _k):
		var x = VFX.canli(ke)
		if not pj.live(x) or not is_instance_valid(c):
			return
		if i % 10 == 0:
			x.take_hit(pj.inf(c, "bosui_no_jin", 0.12, {"knock": 0.0, "kind": "light", "kikai": true}))
			pj._kc()._kikai_drain(c, x, 0.03)
			if i % 20 == 0:
				B.emis(pj, x), Callable())


# ================================================================== 013 Kodoku
static func kodoku_no_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	# kanon: ceset gerekir (çok sayıda) — yakında en az iki ölü beden
	var corpses = []
	var now_t = Time.get_ticks_msec() / 1000.0
	for fe in Enemy.fallen:
		var fp: Vector3 = fe["pos"]
		if now_t - float(fe["t"]) < 180.0 and fp.distance_to(c.global_position) < 22.0:
			corpses.append(fp)
	if corpses.size() < 2:
		if c is Player:
			Hud.msg("Kodoku için yakında en az iki ceset olmalı (kanon: kavanoz cesetle beslenir).", Color(0.9, 0.55, 1.0))
		return
	pj.busy(c, 1.0)
	pj.anim(c, "seal", 1.0)
	var cen = Vector3.ZERO
	for fp in corpses:
		cen += fp
	cen = pj.gp(cen / corpses.size())
	Sfx.play("th_bugs", cen, 0.6)
	kavanoz(pj, cen, 5.0)
	for fp in corpses:
		B.akinti(pj, [pj.gp(fp) + UP * 0.2, pj.gp(fp.lerp(cen, 0.5)) + UP * 0.5, cen + UP * 0.3], 0.18, 0.6, 0.2, 0.2, B.ZEHIR, 14)
	pj.after(2.6, func():
		if not is_instance_valid(c):
			return
		pj.shake(0.7)
		Sfx.play("boom", cen, 0.6)
		zehir_alani(pj, cen, 10.5, 6.0)
		pj.every(6.0, 0.5, func(_i2, _k2):
			if not is_instance_valid(c):
				return
			for e in pj.enemies_near(c, cen, 13.0):
				e.take_hit(pj.inf(c, "kodoku_no_jutsu", 0.16, {"knock": 0.0, "kind": "light", "pierce_guard": true, "kikai": true}))
				pj.st(e, "slow", 0.8), Callable()))


## Mühürlü kavanoz: tabanda koyu tortu yükselir, üst ağız mühürle kapanır, yarılınca sürü önce çatlaklardan ince demet kaçar
static func kavanoz(pj, cen: Vector3, R: float) -> void:
	var CAM = [Color("4A2148"), Color("A0487E"), Color("F2B8D6")]
	var root = Node3D.new()
	I.koy(pj, root, cen)
	var pr = func(v: float) -> float: return R * (0.80 + 0.22 * sin(PI * minf(1.0, v * 1.25)) - 0.62 * smoothstep(0.62, 0.92, v))   # karınlı gövde, dar boyun
	var H = R * 1.05
	for k in 10:   # kavanozun dikey kontur telleri
		var a = TAU * k / 10.0
		var P = []
		var RR = []
		for i in 16:
			var v = i / 15.0
			P.append(Vector3(cos(a), 0, sin(a)) * pr.call(v) + UP * v * H)
			RR.append(0.050 * (1.0 - 0.35 * v))
		var n = I.mi(I.boru(P, RR, 6), I.mat("govde", CAM))
		root.add_child(n)
		n.set_instance_shader_parameter("bas", 0.0)
		I.git(n, "bas", 0.0, 1.0, 0.55, k * 0.015)
		I.git(n, "kuy", 0.0, 1.0, 0.22, 2.55 + (k % 3) * 0.04)
	for v in [0.02, 0.45, 0.93]:   # taban, karın, ağız kuşağı
		var P = []
		var RR = []
		for i in 41:
			var a = TAU * i / 40.0
			P.append(Vector3(cos(a), 0, sin(a)) * pr.call(v) + UP * v * H)
			RR.append(0.075 if v > 0.9 else 0.045)
		var n = I.mi(I.boru(P, RR, 6), I.mat("govde", CAM))
		root.add_child(n)
		n.set_instance_shader_parameter("bas", 0.0)
		I.git(n, "bas", 0.0, 1.0, 0.5, v * 0.6)
		I.sil(n, 2.72)
	var tor = B.yuzey(I.cached("kodoku_tortu", func(): return K.izgara(40, 14, func(u, w):   # koyu tortu: karın boyunca yükselen yüzey + üst kabuk
		var a = u * TAU
		var y = minf(1.0, w * 1.6)
		var r = (0.80 + 0.22 * sin(PI * y * 0.8)) * (1.0 if w < 0.625 else 1.0 - (w - 0.625) / 0.375)
		return Vector3(cos(a) * r, y, sin(a) * r))), B.ZEHIR, {"dol": 0.74, "lob": 0.16, "yakin": 2.4}, {"tip": 1.0, "hiz": 1.6, "sik": 1.2})
	root.add_child(tor)
	tor.scale = Vector3(R * 0.94, 0.05, R * 0.94)
	var tw = tor.create_tween()
	tw.tween_interval(0.35)
	tw.tween_property(tor, "scale:y", H * 0.60, 2.0).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	B.coz(tor, 2.5, 0.25, 0.74)
	# ağzı kapatan mühür kâğıdı
	var kp = I.mi(I.boru([Vector3(0, 0, 0), Vector3(0, 0.06, 0), Vector3(0, 0.10, 0)], [R * 0.46, R * 0.46, R * 0.40], 24), I.mat("govde", [Color("5A2A3E"), Color("B8708A"), Color("FBE6EC")]))
	root.add_child(kp)
	kp.position = UP * (H + 2.4)
	kp.scale = Vector3(1, 1, 1) * 0.6
	var kt = kp.create_tween()
	kt.tween_interval(0.75)
	kt.tween_property(kp, "position:y", H * 0.94, 0.28).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	kt.parallel().tween_property(kp, "scale", Vector3.ONE, 0.25)
	pj.after(1.03, func(): I.nokta(pj, cen + UP * H * 0.96, 1.6, CAM, 0.03, 0.06, 0.35, {"yildiz": 0.7}))
	I.sil(kp, 2.68)
	pj.after(2.25, func():   # yarıklar: önce ince demetler
		for k in 6:
			var a = TAU * k / 6.0 + 0.3
			var d = Vector3(cos(a), 0, sin(a))
			var p = cen + d * R * 0.98 + UP * H * randf_range(0.25, 0.6)
			LazyFx.g("IntonV2").ciz(pj, p - UP * 0.9, p + UP * 0.9, 0.5, 0.12, CAM)
			B.akinti(pj, [p, p + d * 1.8 + UP * 0.5, p + d * 4.2 + UP * randf_range(-0.6, 1.4)], 0.10, 0.34, 0.06 + k * 0.02, 0.05, B.ZEHIR, 8))
	I.sil(root, 3.0)


static func zehir_alani(pj, cen: Vector3, r: float, dur: float) -> void:
	for k in 11:
		var a = TAU * k / 11.0 + randf_range(-0.2, 0.2)
		var ds = r * (0.25 + 0.62 * fposmod(k * 0.618, 1.0))
		var p = pj.gp(cen + Vector3(cos(a), 0, sin(a)) * ds) + UP * randf_range(0.7, 1.5)
		var n = B.kume(pj, cen + UP * 1.2, Vector3(2.3, 0.95, 2.0) * randf_range(0.8, 1.15), B.ZEHIR, 0.50)
		var tw = n.create_tween()
		tw.tween_property(n, "global_position", p, 0.55 + k * 0.03).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		tw.parallel().tween_property(n, "scale", Vector3.ONE, 0.5).from(Vector3.ONE * 0.2)
		tw.tween_property(n, "global_position", p + Vector3(-sin(a), 0, cos(a)) * 2.6, dur - 1.3).set_trans(Tween.TRANS_SINE)
		B.coz(n, dur - 0.5, 0.8, 0.50)
		var y = I.nokta(pj, p + UP * 0.3, 2.6, B.ZEHIR, 0.5, dur - 1.5, 0.9, {"sis": 1.0, "a": 0.45})   # kenarları duman
		y.scale = Vector3(3.0, 1.5, 3.0)
	B.kacis(pj, cen + UP * 1.4, 90, 1.0, 14.0, 1.4, B.ZEHIR, 0.11)
	var T = []
	for i in 70:
		T.append([randf() * TAU, sqrt(randf()) * r, randf_range(0.3, 2.4), randf_range(0.4, 1.1)])
	B.suru(pj, 70, dur, func(i: int, u: float, tm: float) -> Array:
		var q = T[i]
		var a = q[0] + tm * q[3]
		return [cen + Vector3(cos(a), 0, sin(a)) * q[1] + UP * (q[2] + 0.3 * sin(tm * 3.0 + i)), Vector3(-sin(a), 0, cos(a)), 0.11 * smoothstep(0.04, 0.12, u) * (1.0 - smoothstep(0.92, 1.0, u))], B.ZEHIR)


# ================================================================== 014 Dokujin
static func dokujin_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	pj.anim(c, "seal", 1.0)
	var d = pj.fwd(c, t)
	var kc := [c]
	var orta = func() -> Vector3:
		var x = VFX.canli(kc)
		return (_el(x, true) + _el(x, false)) * 0.5 + d * 0.22 if x != null else Vector3.ZERO
	var ball = B.kume(pj, orta.call(), Vector3.ONE * 0.24, B.ZEHIR, 0.45)
	ball.create_tween().tween_property(ball, "scale", Vector3.ONE, 0.42).from(Vector3.ONE * 0.15).set_ease(Tween.EASE_OUT)
	B.suru(pj, 26, 0.46, func(i: int, u: float, tm: float) -> Array:   # iki avuç arasında dönen mor taneler
		var a = tm * 14.0 + TAU * i / 26.0
		var r = lerpf(0.55, 0.26, u)
		var ek = 0.6 * sin(i * 2.4)
		return [orta.call() + Vector3(cos(a), ek * 0.6, sin(a)) * r, Vector3(-sin(a), 0, cos(a)), 0.05], B.ZEHIR)
	Sfx.play("th_bugs", c.global_position, 0.8)
	pj.after(0.45, func():
		if is_instance_valid(ball):
			ball.queue_free()
		if not pj.live(c):
			return
		Sfx.play("wind", c.global_position, 0.8)
		var a0 = c.global_position + UP * 1.2
		B.akinti(pj, [a0 + d * 0.5, a0 + d * 6.0 + UP * 0.3, a0 + d * 12.0, a0 + d * 17.0], 0.5, 1.2, 0.0, 0.0, B.ZEHIR, 40)
		var hits = {}
		pj.every(1.4, 0.07, func(i, k):
			if not is_instance_valid(c):
				return
			var p = c.global_position + UP * 1.2 + d * (1.5 + k * 13.0)
			var r = 0.8 + k * 3.2
			if i % 3 == 0:   # çekirdek delikli sürü, kenarları dumana ayrılır
				var sg = d.cross(UP)
				var n = B.kume(pj, p + sg * randf_range(-0.3, 0.3) * r, Vector3(0.62, 0.46, 0.62) * minf(r, 2.8), B.ZEHIR, 0.52)
				n.create_tween().tween_property(n, "global_position", n.global_position + d * 2.2 + UP * 0.3, 1.3).set_ease(Tween.EASE_OUT)
				B.coz(n, 0.45, 0.85, 0.52)
				for s in [-1.0, 1.0]:
					var y = I.nokta(pj, p + sg * s * r * 0.62 + UP * randf_range(-0.2, 0.4) * r, r * 0.8, B.ZEHIR, 0.12, 0.35, 0.9, {"sis": 1.0, "a": 0.6})
					y.create_tween().tween_property(y, "global_position", y.global_position + d * 1.6 + sg * s * 0.9 + UP * 0.5, 1.3).set_ease(Tween.EASE_OUT)
			for e in pj.enemies_near(c, p, r + 0.5):
				if not hits.has(e):
					hits[e] = true
					Combat.popup_text(e.global_position + UP * 2.3, "Zehirlendi!", Color(0.75, 0.45, 0.85))
					B.bedende(pj, e, 6.0, 24, B.ZEHIR)
					var ke := [e]
					pj.every(6.0, 0.5, func(_i2, _k2):
						var x = VFX.canli(ke)
						if pj.live(x) and is_instance_valid(c):
							x.take_hit(pj.inf(c, "dokujin_no_jutsu", 0.14, {"knock": 0.0, "kind": "light", "pierce_guard": true}))
							pj.st(x, "slow", 0.6), Callable()), Callable()))
