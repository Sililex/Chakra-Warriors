class_name KumV2
## Sabaku kum teknikleri (715-731). Oynanış sayıları eskisiyle aynı; görünüş kartların sahnesinden, KumLib yüzeyiyle kurulur.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const K = preload("res://scripts/combat/fx/lib/kum_lib.gd")
const UP := Vector3.UP


static func _s(t: Node3D) -> float:
	return LazyFx.g("ClanJutsu").body_scale(t)


static func _hlk(p: Vector3, r0: float, r1: float, v0: Vector3, v1: Vector3) -> Callable:   # halkadan doğan tane
	return func(_i):
		var a = randf() * TAU
		var d = Vector3(cos(a), 0, sin(a))
		var v = v0.lerp(v1, randf())
		return [p + d * randf_range(r0, r1), d * v.x + UP * v.y + d.cross(UP) * v.z]


# ================================================================== 715 Kūsa Bōheki
static func _perde() -> ArrayMesh:
	return I.cached("kum_perde", func():
		var nz = FastNoiseLite.new()
		nz.seed = 5
		nz.frequency = 0.8
		return K.izgara(30, 20, func(u, v):
			var x = (u * 2.0 - 1.0)
			var a = lerpf(1.95, 0.05, v)   # arkadan başın üstünden öne iner
			var r = 2.7 + nz.get_noise_2d(x * 3.0, v * 4.0) * 0.45
			return Vector3(x * 3.0, 0.55 + sin(a) * r, -cos(a) * r * 0.95 + x * x * 0.9)))


## Havadaki kum perdesi tehdidin geldiği yöne döner ve katlanır; kenarlarından 8 sn boyunca kum dökülür
static func kusa_boheki(pj, c: Node3D, _t: Node3D) -> void:
	var g = pj.gp(c.global_position)
	var bs = _s(c)
	K.zemin(pj, g, 3.6 * bs, 0.35, 8.0)
	for k in 5:   # yerden perdeye tırmanan kum dilleri
		var a = TAU * k / 5.0 + 0.3
		var P = []
		var R = []
		for i in 7:
			var u = i / 6.0
			var b = a + u * 1.9
			P.append(g + Vector3(cos(b), 0, sin(b)) * lerpf(2.9, 1.9, u) * bs + UP * (u * u * 3.0) * bs)
			R.append(lerpf(0.30, 0.05, u) * bs)
		var n = K.kol(pj, P, R, 0.36, k * 0.03, {"lob": 0.05})
		I.git(n, "kuy", 0.0, 1.0, 0.35, 0.34 + k * 0.03)
		I.sil(n, 0.80)
	var pr = K.yuz(_perde(), {"bas": 0.0, "lob": 0.05, "lobf": 1.6, "yakin": 2.0}, {"tabaka": 1.0, "akis": 1.8})
	c.add_child(pr)
	pr.scale = Vector3.ONE * bs
	I.git(pr, "bas", 0.0, 1.02, 0.45, 0.22).set_ease(Tween.EASE_OUT)
	I.git(pr, "kat", 0.0, 0.25, 0.5, 0.4)
	K.dagit(pr, 7.45, 0.55)
	var kp := [pr]
	var kc := [c]
	K.tane(pj, 110, 7.6, 0.75, func(i):   # dökülen kenarlar
		var x = VFX.canli(kp)
		if x == null or not x.is_inside_tree():
			return [g - UP * 50.0, Vector3.ZERO]
		var yan = i % 3
		var u = randf() if yan == 0 else (0.04 if yan == 1 else 0.96)
		var v = 0.96 if yan == 0 else randf_range(0.25, 1.0)
		var q = u * 2.0 - 1.0
		var a = lerpf(1.95, 0.05, v)
		return [x.global_transform * Vector3(q * 2.9, 0.55 + sin(a) * 2.7, -cos(a) * 2.55 + q * q * 0.9), Vector3(randf_range(-0.4, 0.4), -0.6, randf_range(-0.4, 0.4))], {"s": 0.055})
	var don = func(p: Vector3):   # perde darbe yönüne döner ve katlanır
		var x = VFX.canli(kp)
		var cc = VFX.canli(kc)
		if x == null or cc == null:
			return
		var d = I.yon2(p - cc.global_position)
		var hy = atan2(-d.x, -d.z)
		var y0 = x.global_rotation.y
		var tw = x.create_tween()
		tw.tween_method(func(v: float):
			x.global_rotation = Vector3(0, lerp_angle(y0, hy, v), 0)
			x.set_instance_shader_parameter("kat", 0.25 + 1.0 * sin(v * PI * 0.75)), 0.0, 1.0, 0.16).set_ease(Tween.EASE_OUT)
		tw.tween_method(func(v: float): x.set_instance_shader_parameter("kat", v), 0.95, 0.25, 0.5).set_trans(Tween.TRANS_SINE)
	var son := [0.0]
	pj.every(8.0, 0.1, func(_i, _k):
		var cc = VFX.canli(kc)
		if cc == null:
			return
		for n in pj.get_tree().current_scene.get_children():
			if n is Projectile and not n.dead and Combat.hostile(cc, n.shooter) and n.global_position.distance_to(cc.global_position + UP) < 3.6:
				don.call(n.global_position)
				K.puskur(pj, n.global_position, 26, 5.0, 0.3)
				K.toz(pj, n.global_position, 0.9, 0.7)
				n.queue_free()
		for e in pj.enemies_near(cc, cc.global_position, 3.6):
			if Game.now() - son[0] > 0.6:
				son[0] = Game.now()
				don.call(e.global_position)
			var v = e.global_position - cc.global_position
			v.y = 0
			e.global_position = pj.gp(e.global_position + v.normalized() * 0.5))
	Sfx.play("earth", c.global_position, 0.9)


# ================================================================== 716 Suna no Yoroi
## İnce kabuk yüzün ve giysinin çizgilerini izler; isabette yalnız vurulan bölgede çokgen çatlaklar açılır, alttaki ten görünür
static func suna_no_yoroi(pj, c: Node3D, _t: Node3D) -> void:
	var g = pj.gp(c.global_position)
	K.zemin(pj, g, 1.5, 0.2, 1.4)
	var kc := [c]
	K.tane(pj, 70, 0.75, 0.4, func(_i):
		var a = randf() * TAU
		var d = Vector3(cos(a), 0, sin(a))
		return [g + d * 0.85, -d * 1.3 + d.cross(UP) * 1.6 + UP * randf_range(2.2, 4.4)], {"g": 0.0, "s": 0.045})
	var old = c.get_meta("sand_coat") if c.has_meta("sand_coat") else {}
	if not old.is_empty():
		SandCoat.remove(old, 0.1)
	var coat = SandCoat.apply(c, 1.35, 0.35, 0.008, 0.25)
	c.set_meta("kum_zirh", Time.get_ticks_msec() + 20000)
	if c is Player:
		Buffs.add("suna_no_yoroi", 20.0, {"armor": 0.75})
	elif c.has_method("add_buff"):
		c.add_buff("suna_no_yoroi", 20.0, {"armor": 0.75})   # AI eşitliği
	pj.after(20.0, func():
		if is_instance_valid(c):
			SandCoat.remove(coat, 0.6)
			K.tane(pj, 60, 0.9, 0.5, func(_i): return [c.global_position + Vector3(randf_range(-0.3, 0.3), randf_range(0.3, 1.7), randf_range(-0.3, 0.3)) if is_instance_valid(c) else g, Vector3.ZERO]))
	pj.every(20.0, 0.6, func(_i, _k):
		var x = VFX.canli(kc)
		if x != null and pj.live(x):
			K.puskur(pj, x.global_position + UP * randf_range(0.8, 1.5) + Vector3(randf_range(-0.25, 0.25), 0, randf_range(-0.25, 0.25)), 5, 0.6, 0.05, Vector3.DOWN, {"s": 0.035}), Callable())
	Sfx.play("earth", c.global_position, 1.4)


## Zırhlı bedene isabet (Combat hasar anından çağrılır)
static func zirh_isabet(c: Node3D, info: Dictionary) -> void:
	if not c.has_meta("sand_coat") or not c.is_inside_tree():
		return
	var st: Dictionary = c.get_meta("sand_coat")
	if st.is_empty():
		return
	var pj = PathJutsu.get_pinst()
	var at = info.get("attacker")
	if at == null and c.has_meta("hit_by"):
		at = (c.get_meta("hit_by") as WeakRef).get_ref()
	var d = I.yon2(at.global_position - c.global_position) if at is Node3D and is_instance_valid(at) else c.face_dir()
	var p = c.global_position + UP * randf_range(0.95, 1.4) + d * 0.18
	SandCoat.isabet(st, p, 0.25)
	K.puskur(pj, p, 16, 3.0, 0.08, d, {"s": 0.05})


# ================================================================== 717 Sabaku Fuyū
static func sabaku_fuyu(pj, c: Node3D, _t: Node3D) -> void:
	var g = pj.gp(c.global_position)
	K.zemin(pj, g, 1.7, 0.25, 1.2)
	K.tane(pj, 60, 0.7, 0.4, func(_i):
		var a = randf() * TAU
		var d = Vector3(cos(a), 0, sin(a))
		return [g + d * 1.5, -d * 3.0 + UP * randf_range(0.6, 2.0)], {"g": 2.0})
	if not c is Player:
		return
	if c.flight_source() == "sand":
		c.stop_flight()
		return
	var vis = Node3D.new()
	var body = Node3D.new()
	vis.add_child(body)
	body.position = Vector3(0, -0.24, 0)
	var ust = K.yuz(K.topak(1), {"lob": 0.05, "yakin": 0.8, "ton": -0.10})
	ust.scale = Vector3(1.02, 0.20, 0.92)
	body.add_child(ust)
	var alt = K.yuz(K.topak(2), {"lob": 0.09, "yakin": 0.8, "ton": -0.34})   # koyu taşıyıcı yastık
	alt.scale = Vector3(0.80, 0.34, 0.72)
	alt.position = Vector3(0, -0.13, 0.02)
	body.add_child(alt)
	body.scale = Vector3.ONE * 0.1
	I.koy(pj, vis, c.global_position)
	body.create_tween().tween_property(body, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	# kenardan kopup tabanın altına kıvrılarak geri karışan taneler
	var mm = MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = K._tane_mesh()
	mm.instance_count = 64
	var ts = MultiMeshInstance3D.new()
	ts.multimesh = mm
	ts.material_override = K.mat("tane")
	ts.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ts.extra_cull_margin = 3.0
	body.add_child(ts)
	var yol = func(a: float, u: float) -> Vector3:
		var r = lerpf(0.95, 1.18, sin(minf(1.0, u * 2.0) * PI * 0.5)) if u < 0.5 else lerpf(1.18, 0.30, smoothstep(0.5, 1.0, u))
		return Vector3(cos(a) * r, 0.02 - 0.55 * sin(u * PI * 0.85), sin(a) * r * 0.9)
	var hal := {"yaw": c.rotation.y, "eg": 0.0, "t": 0.0}
	var kc := [c]
	var tm := Timer.new()
	tm.wait_time = 0.02
	tm.autostart = true
	vis.add_child(tm)
	tm.timeout.connect(func():
		var dt = maxf(0.016, vis.get_process_delta_time())
		hal["t"] += dt
		for i in 64:
			var u = fposmod(hal["t"] * 0.95 + i * 0.618, 1.0)
			var a = i * 2.399 + u * 0.5
			var p = yol.call(a, u)
			var v: Vector3 = (yol.call(a, minf(1.0, u + 0.03)) - p).normalized()
			mm.set_instance_transform(i, Transform3D(Basis(Quaternion(UP, v)) * Basis.from_scale(Vector3(0.05, 0.07, 0.05) * sin(u * PI)), p))
			mm.set_instance_color(i, Color(0.3 + 0.7 * fposmod(i * 0.37, 1.0), 1, 1, 1))
		var x = VFX.canli(kc)
		if x == null:
			return
		# yön değişince öndeki kenar yukarı kalkar
		var y = float(x.get("facing")) if x.get("facing") != null else x.rotation.y
		var dn = clampf(absf(angle_difference(hal["yaw"], y)) / dt * 0.10, 0.0, 0.5)
		hal["yaw"] = y
		var hz = Vector2(x.velocity.x, x.velocity.z).length()
		hal["eg"] = lerpf(hal["eg"], clampf(hz * 0.010 + dn, 0.0, 0.55), 1.0 - exp(-dt * 7.0))
		body.rotation.x = hal["eg"])
	c.start_flight("sand", {"speed": 15.0, "lift": 8.0, "drain": 2.0, "vis": vis, "name": "Kum bulutu", "stand": true})


# ================================================================== 718 Sabakuha
static func sabakuha(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var d = pj.fwd(c, t)
	var start = pj.gp(c.global_position + d * 2.0)
	var wave = Node3D.new()
	I.koy(pj, wave, start)
	wave.look_at(start + d, UP)
	var sirt = K.yuz(K.dalga(0), {"lob": 0.10, "lobf": 0.9, "yakin": 2.6}, {"tabaka": 3.0, "akis": 2.6})
	sirt.set_instance_shader_parameter("bas", 1.0)
	wave.add_child(sirt)
	sirt.scale = Vector3(5.2, 0.2, 2.2)
	var kw := [wave]
	var tw = wave.create_tween()
	tw.tween_property(sirt, "scale", Vector3(5.2, 4.6, 3.0), 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_method(func(u: float):
		var x = VFX.canli(kw)
		if x != null:
			x.global_position = pj.gp(start + d * 20.0 * u), 0.0, 1.0, 0.8)
	# sırt öne devrilir
	tw.tween_property(sirt, "scale", Vector3(5.8, 0.55, 4.8), 0.26).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(func(): K.dagit(sirt, 0.0, 0.35))
	tw.tween_interval(0.5)
	tw.tween_callback(wave.queue_free)
	var sg = d.cross(UP)
	K.tane(pj, 130, 1.15, 0.55, func(i):   # tepeden öne savrulan + arkadan dökülen
		var x = VFX.canli(kw)
		var o = x.global_position if x != null else start
		var q = randf_range(-1, 1)
		if i % 3 == 0:
			return [o + sg * q * 4.6 + UP * 0.4 + d * 1.6, d * randf_range(6, 12) + UP * randf_range(1, 4)]
		return [o + sg * q * 4.8 + UP * (4.3 * (1.0 - q * q * 0.8)) + d * 1.2, d * randf_range(5, 15) + UP * randf_range(-1, 2)], {"s": 0.10})
	pj.every(1.1, 0.1, func(i, _k):
		var x = VFX.canli(kw)
		if x == null:
			return
		var gpos = pj.gp(x.global_position)
		if i % 2 == 0:
			K.zemin(pj, gpos, 4.6, 0.2, 2.4, {"yon": d})
			K.toz(pj, gpos + sg * randf_range(-4, 4) + UP * 0.7 - d * 1.6, 1.7, 1.0, -d * 0.8 + UP * 0.5, 0.45)
		pj.hit(c, gpos + UP * 2.5, 4.5, pj.inf(c, "sabakuha", 0.3, {"knock": 16.0, "launch": 3.0, "kind": "heavy", "dir": d})), Callable())
	pj.after(1.15, func():
		var endp = pj.gp(start + d * 20.0)
		K.zemin(pj, endp, 6.0, 0.3, 2.4, {"yon": d})
		K.tane(pj, 90, 1.0, 0.9, func(_i): return [endp + sg * randf_range(-5, 5) + UP * 0.3, d * randf_range(2, 9) + UP * randf_range(2, 6)], {"tek": true, "s": 0.10})
		for k in 4:
			K.toz(pj, endp + sg * (k - 1.5) * 2.4 + d * 1.5 + UP * 0.6, 1.9, 1.1, d * 1.6 + UP * 0.4, 0.5))
	Sfx.play("earth", c.global_position, 0.6)


# ================================================================== 719 Sabaku: Hando
## Önce başparmak yerden çıkar, sonra karşıdan dört parmak üstünden kapanır
static func sabaku_hando(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 0.8)
	if tt == null:
		return
	var at = pj.gp(tt.global_position)
	var s = _s(tt)
	var root = Node3D.new()
	I.koy(pj, root, at)
	root.look_at(at + I.yon2(tt.global_position - c.global_position).rotated(UP, 0.5), UP)
	root.scale = Vector3.ONE * s
	var ps = []
	for k in 5:
		var bp = k == 0
		var L = 2.55 if bp else [3.0, 3.35, 3.2, 2.7][k - 1]
		var p = K.parmak(L, 0.37 if bp else 0.31, {"lob": 0.04, "lobf": 2.0, "yakin": 1.6})
		root.add_child(p)
		var x = 0.25 if bp else (k - 2.5) * 0.66
		p.position = Vector3(x, -L * 1.05, 1.35 if bp else -1.35 - absf(k - 2.5) * -0.10)
		p.rotation.y = PI if bp else 0.0   # başparmak karşı yönden kıvrılır
		p.rotation.z = 0.0 if bp else -(k - 2.5) * 0.10
		K.buk(p, -0.34, 0.12, 0.10)
		var gec = 0.0 if bp else 0.15 + (k - 1) * 0.035
		var tw = p.create_tween()
		tw.tween_interval(maxf(0.001, gec))
		tw.tween_property(p, "position:y", -0.12, 0.17).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_method(func(v: float): K.buk(p, lerpf(-0.34, 0.30, v), lerpf(0.12, 0.72, v), lerpf(0.10, 0.80, v)), 0.0, 1.0 if not bp else 0.88, 0.20).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		ps.append(p)
		pj.after(gec, func(): K.puskur(pj, p.global_position * Vector3(1, 0, 1) + UP * at.y, 18, 5.0, 0.35))
	K.zemin(pj, at, 2.9 * s, 0.25, 3.4)
	K.tane(pj, 60, 3.2, 0.6, func(_i):   # parmak aralarından sızan kum
		var a = randf() * TAU
		return [at + Vector3(cos(a) * 0.95, randf_range(0.9, 2.3), sin(a) * 0.95) * s, Vector3(cos(a), -0.4, sin(a)) * 0.5])
	pj.st(tt, "bind", 3.2)
	var kt := [tt]
	var kr := [root]
	pj.every(3.2, 0.5, func(_i, _k):
		var x = VFX.canli(kt)
		if x != null and pj.live(x):
			x.take_hit(pj.inf(c, "sabaku_hando", 0.25, {"knock": 0.0, "kind": "light"}))
			var r = VFX.canli(kr)
			if r != null:
				var sq = r.create_tween()
				sq.tween_method(func(v: float):
					for q in 5:
						K.buk(ps[q], 0.30 + 0.07 * v, 0.72 + 0.16 * v, 0.80 + 0.18 * v), 0.0, 1.0, 0.07)
				sq.tween_method(func(v: float):
					for q in 5:
						K.buk(ps[q], 0.30 + 0.07 * v, 0.72 + 0.16 * v, 0.80 + 0.18 * v), 1.0, 0.0, 0.20)
				K.puskur(pj, x.global_position + UP * 1.3 * s, 14, 2.6, 0.7), Callable())
	pj.after(3.25, func():
		if is_instance_valid(root):
			K.dagit(root, 0.0, 0.45)
			root.create_tween().tween_property(root, "global_position", at - UP * 1.6 * s, 0.45).set_ease(Tween.EASE_IN)
			K.tane(pj, 70, 0.9, 0.6, func(_i): return [at + Vector3(randf_range(-1.2, 1.2), randf_range(0.5, 2.5), randf_range(-1.2, 1.2)) * s, Vector3.ZERO], {"tek": true, "s": 0.08}))
	Sfx.play("earth", at, 0.9)


# ================================================================== 720 Suna no Kaiwan
## Yere bağlı kum sütunundan uzanan dev el; başparmak karşıya döner, aralardan sürekli ince kum sızar
static func suna_no_kaiwan(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 16.0)
	pj.busy(c, 1.0)
	if tt == null:
		return
	var s = _s(tt)
	var f = I.yon2(tt.global_position - c.global_position)
	var uz = c.global_position.distance_to(tt.global_position)
	var g = pj.gp(tt.global_position - f * clampf(uz * 0.62, 1.8, 5.5) + f.cross(UP) * 0.6)
	var sg = f.cross(UP)
	var hed = tt.global_position + UP * 1.12 * s
	var bilek = hed - f * 1.05 * s - sg * 0.42 * s
	K.zemin(pj, g, 2.4 * s, 0.25, 2.6)
	K.puskur(pj, g + UP * 0.2, 60, 8.0, 0.7)
	var kol_ = K.kol(pj, [g - UP * 0.3, g + UP * 1.1 * s - f * 0.25, g + UP * 2.3 * s + f * 0.10, g.lerp(bilek, 0.55) + UP * (1.75 * s), bilek], [1.15 * s, 0.86 * s, 0.72 * s, 0.60 * s, 0.44 * s], 0.30, 0.0, {"lob": 0.13, "lobf": 1.3, "yakin": 1.6}, 18)
	var h = K.el({"lob": 0.035, "yakin": 1.4})
	I.koy(pj, h, bilek)
	var by = f
	var bz = sg
	h.global_basis = Basis(by.cross(bz).normalized(), by, bz) * Basis.from_scale(Vector3.ONE * 0.01)
	K.el_kapa(h, -0.15)
	var B = Basis(by.cross(bz).normalized(), by, bz)
	var tw = h.create_tween()
	tw.tween_interval(0.17)
	tw.tween_method(func(v: float): h.global_basis = B * Basis.from_scale(Vector3.ONE * 0.80 * s * v), 0.05, 1.0, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_callback(func():
		if pj.live(tt):
			pj.st(tt, "bind", 2.2)
			K.toz(pj, tt.global_position + UP * 0.8, 1.2, 0.7))
	tw.tween_method(func(v: float): K.el_kapa(h, v), -0.15, 0.74, 0.17).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	for k in 4:
		pj.after(0.35 + 0.5 * (k + 1), func():
			if pj.live(tt) and is_instance_valid(c):
				tt.take_hit(pj.inf(c, "suna_no_kaiwan", 0.35, {"knock": 0.0, "kind": "heavy"}))
				if is_instance_valid(h):
					var sq = h.create_tween()
					sq.tween_method(func(v: float): K.el_kapa(h, v), 0.74, 0.88, 0.06)
					sq.tween_method(func(v: float): K.el_kapa(h, v), 0.88, 0.74, 0.18)
				K.puskur(pj, hed, 20, 3.0, 0.6))
	K.tane(pj, 70, 2.3, 0.55, func(_i): return [hed + Vector3(randf_range(-0.6, 0.6), randf_range(-0.6, 0.5), randf_range(-0.6, 0.6)) * s, Vector3(randf_range(-0.3, 0.3), -0.3, randf_range(-0.3, 0.3))])
	pj.after(2.6, func():
		for n in [kol_, h]:
			K.dagit(n, 0.0, 0.45)
		K.tane(pj, 90, 1.0, 0.7, func(_i):
			var u = randf()
			return [g.lerp(bilek, u) + UP * sin(u * PI) * 1.3 * s + Vector3(randf_range(-0.5, 0.5), 0.0, randf_range(-0.5, 0.5)), Vector3.ZERO], {"tek": true, "s": 0.09}))
	Sfx.play("earth", c.global_position, 0.9)


# ================================================================== 721 Gokusa Maisō
## Ayak çevresindeki kum içe bükülür; sıkışınca bütün yüzey bir kademe iner
static func gokusa_maiso(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 24.0)
	if tt == null:
		return
	var p = pj.gp(tt.global_position)
	var s = _s(tt)
	K.zemin(pj, p, 5.0 * s, 0.5, 3.6)
	var gir = K.zemin(pj, p + UP * 0.03, 3.4 * s, 0.4, 2.6, {"donme": 1.0, "kapan": 0.5})
	var root = Node3D.new()
	I.koy(pj, root, p)
	var dil = []
	for k in 8:   # içe bükülen kum sırtları
		var a = TAU * k / 8.0
		var P = []
		var R = []
		for i in 7:
			var u = i / 6.0
			var b = a + u * 1.25
			P.append(Vector3(cos(b), 0, sin(b)) * lerpf(3.0, 0.75, u) * s + UP * (0.10 + 0.42 * sin(u * PI)) * s)
			R.append(lerpf(0.10, 0.34, sin(u * PI * 0.8)) * s)
		var n = K.yuz(I.boru(P, R, 10), {"lob": 0.06, "bas": 0.0})
		root.add_child(n)
		I.git(n, "bas", 0.0, 1.0, 0.6, k * 0.03).set_ease(Tween.EASE_OUT)
		dil.append(n)
	root.create_tween().tween_property(root, "rotation:y", 1.5, 2.6).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	pj.st(tt, "bind", 3.4)
	if tt.get("model"):
		var tw = tt.model.create_tween()
		tw.tween_property(tt.model, "position:y", -1.2, 2.4)
		tw.tween_property(tt.model, "position:y", 0.0, 0.3).set_delay(0.6)
	var coat = SandCoat.apply(tt, 0.62, 2.3, 0.03, 0.2)
	K.tane(pj, 80, 2.5, 0.6, func(_i):
		var a = randf() * TAU
		var d = Vector3(cos(a), 0, sin(a))
		return [p + d * randf_range(1.6, 3.2) * s + UP * 0.15, (-d * 2.8 + d.cross(UP) * 1.6) * s + UP * 0.7], {"g": 2.0, "s": 0.06})
	var kt := [tt]
	pj.after(2.6, func():
		var x = VFX.canli(kt)
		# kapanış: sırtlar hedefin üstünde birleşir, yüzey bir kademe iner
		if is_instance_valid(root):
			var tw = root.create_tween()
			tw.tween_property(root, "scale", Vector3(0.62, 3.4, 0.62), 0.10).set_ease(Tween.EASE_OUT)
			tw.tween_interval(0.10)
			tw.tween_property(root, "scale", Vector3(1.12, 0.35, 1.12), 0.14).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)
			tw.parallel().tween_property(root, "global_position", p - UP * 0.30, 0.14)
			tw.tween_callback(func(): K.dagit(root, 0.5, 0.8))
		var cuk = K.ortu(pj, p, 3.0 * s)
		cuk.set_instance_shader_parameter("bas", 1.0)
		var ct = cuk.create_tween()
		ct.tween_method(func(v: float): cuk.set_instance_shader_parameter("kabar", v), 0.0, 1.25 * s, 0.12).set_ease(Tween.EASE_OUT)
		ct.tween_interval(0.10)
		ct.tween_method(func(v: float): cuk.set_instance_shader_parameter("kabar", v), 1.25 * s, 0.32 * s, 0.14).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)
		K.dagit(cuk, 2.4, 0.9)
		K.tane(pj, 110, 1.0, 0.85, _hlk(p + UP * 0.2, 0.3 * s, 1.6 * s, Vector3(1, 3, 0), Vector3(4, 9, 0)), {"tek": true, "s": 0.09})
		for k in 5:
			var a = TAU * k / 5.0
			K.toz(pj, p + Vector3(cos(a), 0.3, sin(a)) * 1.4 * s, 1.5 * s, 1.1, Vector3(cos(a), 0.25, sin(a)) * 1.4, 0.5)
		if x != null and pj.live(x) and is_instance_valid(c):
			pj.hit(c, x.global_position + UP, 1.6, pj.inf(c, "gokusa_maiso", 2.0, {"knock": 2.0, "kind": "heavy", "hitstop": 0.12}))
		pj.shake(0.7)
		pj.after(0.35, func(): SandCoat.remove(coat, 0.5)))
	Sfx.play("earth", p, 0.7)


# ================================================================== 722 Ryūsa Bakuryū
## Öncü küçük kulaklar araziyi sarar, kalın orta kütle arkadan yükselip içlerine çöker: üç ayrı yükseklikte sırt
static func ryusa_bakuryu(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.4)
	pj.anim(c, "crouch", 1.2)
	var tt = pj.tg(c, t, 26.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 12.0)
	var d = pj.fwd(c, t)
	var sg = d.cross(UP)
	var flat = c.global_position.distance_to(at)
	var bas = pj.gp(c.global_position + d * clampf(flat * 0.35, 2.5, 5.0))
	# [genişlik, yükseklik, derinlik, yana kayma, başlama, varış anı, varış ötesi]
	var S = [[3.4, 1.5, 1.5, -3.4, 0.0, 0.72, 0.8], [3.8, 1.9, 1.7, 3.0, 0.08, 0.78, 0.4], [6.4, 3.4, 2.8, 0.6, 0.16, 0.88, -0.6], [7.8, 7.4, 4.6, 0.0, 0.26, 0.95, 0.4]]
	for k in 4:
		var w = S[k]
		var n = K.yuz(K.dalga(k), {"lob": 0.07 + k * 0.05, "lobf": 1.2 - k * 0.15, "yakin": 2.6}, {"tabaka": 3.0, "akis": 2.4})
		var a0 = pj.gp(bas + sg * w[3])
		var a1 = pj.gp(at + sg * w[3] * 0.75 + d * w[6])
		I.koy(pj, n, a0)
		n.look_at(a0 + d, UP)
		n.scale = Vector3(w[0], 0.05, w[2])
		n.visible = false
		var tw = n.create_tween()
		tw.tween_interval(maxf(0.001, w[4]))
		tw.tween_callback(func(): n.visible = true)
		tw.tween_property(n, "scale", Vector3(w[0], w[1], w[2]), (w[5] - w[4]) * 0.62).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		var yr = n.create_tween()
		yr.tween_interval(maxf(0.001, w[4]))
		yr.tween_method(func(u: float): n.global_position = pj.gp(a0.lerp(a1, u)), 0.0, 1.0, w[5] - w[4]).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		yr.tween_property(n, "scale", Vector3(w[0] * 1.12, w[1] * 0.10, w[2] * 1.5), 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		yr.tween_callback(func(): K.dagit(n, 0.35 + k * 0.1, 0.8))
		var kn := [n]
		K.tane(pj, 40 + k * 22, w[5] - w[4] + 0.2, 0.5, func(_i):
			var x = VFX.canli(kn)
			if x == null or not x.is_inside_tree() or not x.visible:
				return [a0 - UP * 40.0, Vector3.ZERO]
			var q = randf_range(-1, 1)
			return [x.global_position + sg * q * w[0] * 0.9 + UP * x.scale.y * (1.0 - q * q * 0.7) + d * w[2] * 0.4, d * randf_range(4, 12) + UP * randf_range(-1, 3)], {"s": 0.07 + k * 0.015})
	for k in 5:
		pj.after(k * 0.14, func():
			K.zemin(pj, pj.gp(bas.lerp(at, k / 4.0)), 4.6, 0.25, 3.0, {"yon": d}))
	pj.after(0.95, func():
		K.zemin(pj, at + UP * 0.02, 8.5, 0.35, 4.0, {"yon": d})
		var o = K.ortu(pj, at, 7.5)
		o.set_instance_shader_parameter("bas", 1.0)
		I.git(o, "kabar", 1.6, 0.35, 0.55).set_ease(Tween.EASE_OUT)
		I.git(o, "halka", 0.0, 1.3, 0.8).set_ease(Tween.EASE_OUT)
		K.dagit(o, 1.4, 1.0)
		K.tane(pj, 170, 1.2, 1.0, _hlk(at + UP * 0.4, 1.0, 5.0, Vector3(2, 3, 0), Vector3(7, 9, 0)), {"tek": true, "s": 0.12})
		for k in 7:
			var a = TAU * k / 7.0
			var v = Vector3(cos(a), 0, sin(a))
			K.toz(pj, at + v * 4.4 + UP * 0.8, 2.3, 1.3, v * 2.4 + UP * 0.5, 0.5)
		if is_instance_valid(c):
			pj.hit(c, at + UP, 7.0, pj.inf(c, "ryusa_bakuryu", 2.0, {"knock": 10.0, "kind": "heavy"}))
			for e in pj.enemies_near(c, at, 7.0):
				pj.st(e, "bind", 2.0)
		pj.shake(1.2))
	Sfx.play("earth", c.global_position, 0.4)


# ================================================================== 723 Sabaku Kyū / 726 Sabaku Sōsō
static func _koza_mesh() -> ArrayMesh:   # boyuna dek kapanan, iri kıvrımlı, düzensiz kalın koza (boy 1.8 kişiye)
	return I.cached("kum_koza", func():
		var nz = FastNoiseLite.new()
		nz.seed = 21
		nz.frequency = 1.0
		var pr = I._sik([Vector3(0.60, -0.05, 0), Vector3(0.66, 0.18, 0), Vector3(0.50, 0.55, 0), Vector3(0.56, 0.90, 0), Vector3(0.58, 1.22, 0), Vector3(0.42, 1.46, 0), Vector3(0.24, 1.53, 0)], 5)
		var m = pr.size() - 1
		return K.izgara(40, m, func(u, v):
			var a = -u * TAU
			var q: Vector3 = pr[int(round(v * m))]
			var kv = pow(absf(sin(a * 1.5 + q.y * 4.2)), 0.55) * 0.13   # içe dönen iri kıvrımlar
			var r = q.x * (0.90 + kv * 1.6 + nz.get_noise_3d(cos(a) * 1.4, q.y * 1.6, sin(a) * 1.4) * 0.16)
			return Vector3(cos(a) * r, q.y, sin(a) * r)))


static func _sar(pj, tt: Node3D, rise: float) -> Dictionary:
	var g = pj.gp(tt.global_position)
	var s = _s(tt)
	pj.st(tt, "bind", 2.6)
	Sfx.play("earth", tt.global_position, 1.3)
	K.zemin(pj, g, 2.0 * s, 0.25, 2.8)
	var root = Node3D.new()
	tt.add_child(root)
	root.scale = Vector3.ONE * s
	for k in 3:   # topuklardan dize, sonra bele tırmanan kalın kum sargıları
		var a0 = TAU * k / 3.0
		var P = []
		var R = []
		for i in 13:
			var u = i / 12.0
			var a = a0 + u * 5.2
			P.append(Vector3(cos(a), 0, sin(a)) * (lerpf(1.25, 0.42, smoothstep(0.0, 0.22, u)) + 0.05 * sin(u * 9.0)) + UP * (0.04 + smoothstep(0.08, 1.0, u) * 1.28))
			R.append(lerpf(0.17, 0.07, u))
		var n = K.yuz(I.boru(P, R, 10), {"lob": 0.045, "bas": 0.0, "yakin": 0.9})
		root.add_child(n)
		I.git(n, "bas", 0.0, 1.0, rise, k * 0.04).set_trans(Tween.TRANS_SINE)
	var kz = K.yuz(_koza_mesh(), {"lob": 0.04, "yakin": 0.9, "fade": 0.0}, {"akis": 0.35})
	root.add_child(kz)
	kz.scale = Vector3(1.55, 0.9, 1.55)
	var tw = kz.create_tween()
	tw.tween_interval(rise * 0.75)
	tw.tween_method(func(v: float): kz.set_instance_shader_parameter("fade", v), 0.0, 1.0, 0.16)
	tw.parallel().tween_property(kz, "scale", Vector3.ONE, 0.24).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	K.tane(pj, 60, rise + 0.3, 0.4, func(_i):
		var a = randf() * TAU
		var d = Vector3(cos(a), 0, sin(a))
		return [g + d * 1.3 * s, (-d * 2.2 + d.cross(UP) * 2.0) * s + UP * randf_range(1.5, 3.5)], {"g": 1.0})
	var coat = SandCoat.apply(tt, 0.78, rise, 0.02, 0.2)
	tt.set_meta("kum_koza", root)
	var w = weakref(root)
	pj.after(12.0, func():   # çözülmezse takılı kalmasın
		if w.get_ref() != null:
			w.get_ref().queue_free())
	return coat


static func _koza_coz(pj, tt, root) -> void:
	if not is_instance_valid(root):
		return
	var o = root.global_position
	var s = root.scale.x
	K.dagit(root, 0.0, 0.5)
	K.tane(pj, 80, 1.0, 0.7, func(_i):
		var a = randf() * TAU
		return [o + Vector3(cos(a) * 0.5, randf_range(0.2, 1.5), sin(a) * 0.5) * s, Vector3(cos(a), 0, sin(a)) * randf_range(0.1, 0.8)], {"tek": true, "s": 0.07})
	if is_instance_valid(tt) and tt.has_meta("kum_koza"):
		tt.remove_meta("kum_koza")


static func sabaku_kyu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 24.0)
	pj.busy(c, 0.8)
	if tt == null:
		if c is Player:
			Hud.msg("Hedef yok.", Color(0.8, 0.8, 0.8))
		return
	var stc = _sar(pj, tt, 0.6)
	var kz = tt.get_meta("kum_koza")
	tt.take_hit(pj.inf(c, "sabaku_kyu", 0.4, {"knock": 0.0, "launch": 0.0, "kind": "crush"}))
	pj.after(3.2, func():
		if is_instance_valid(tt) and tt.has_meta("sand_coat") and tt.get_meta("sand_coat") == stc:
			SandCoat.remove(stc, 0.5)
			_koza_coz(pj, tt, kz))


static func sabaku_soso(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 30.0)
	pj.busy(c, 1.0)
	if tt == null:
		return
	var st = tt.get_meta("sand_coat") if tt.has_meta("sand_coat") else {}
	var wrap_t = 0.0
	if st.is_empty() or not tt.has_meta("kum_koza") or not is_instance_valid(tt.get_meta("kum_koza")):
		st = _sar(pj, tt, 0.35)
		wrap_t = 0.45
	var root = tt.get_meta("kum_koza")
	# kullanıcının parmakları kapanır
	var ov = c.model.overlay if c.get("model") != null and is_instance_valid(c.model) and c.model.get("overlay") != null else null
	if ov != null:
		var ft = c.create_tween()
		ft.tween_interval(wrap_t + 0.10)
		ft.tween_method(func(v: float):
			if is_instance_valid(ov):
				ov.fist["Right"] = v, 0.0, 1.0, 0.34)
		ft.tween_interval(0.5)
		ft.tween_callback(func():
			if is_instance_valid(ov):
				ov.fist.erase("Right"))
	pj.after(wrap_t + 0.15 + 0.32, func():
		if not pj.live(tt) or not is_instance_valid(c):
			_koza_coz(pj, tt, root)
			return
		var at = tt.global_position
		var s = _s(tt)
		if is_instance_valid(root):   # hacim bir anda içeri çöker
			var tw = root.create_tween()
			tw.tween_property(root, "scale", Vector3(0.62, 0.93, 0.62) * s, 0.05).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
			K.par(root, "catlak", 0.9)
		for k in 9:   # birleşimlerden yanlara kaçan ince tane çizgileri
			var a = TAU * k / 9.0 + 0.2
			var v = Vector3(cos(a), randf_range(-0.12, 0.25), sin(a)).normalized()
			var p = at + UP * (0.35 + 1.1 * fposmod(k * 0.618, 1.0)) * s + v * 0.3
			K.tane(pj, 16, 0.55, 0.42, func(_i): return [p, (v + Vector3(randf_range(-0.10, 0.10), randf_range(-0.10, 0.10), randf_range(-0.10, 0.10))) * randf_range(4, 13)], {"tek": true, "g": 3.0, "s": 0.055})
		tt.take_hit(pj.inf(c, "sabaku_soso", 2.6, {"knock": 0.0, "launch": 0.0, "kind": "crush", "hitstop": 0.15}))
		pj.shake(0.9)
		Sfx.play("earth", at, 0.5)
		pj.after(0.42, func():   # kısa hareketsizlikten sonra ağır kum dökülür
			SandCoat.remove(st, 0.4)
			_koza_coz(pj, tt, root)
			K.tane(pj, 120, 1.1, 0.75, func(_i):
				var a = randf() * TAU
				return [at + Vector3(cos(a) * randf() * 0.5, randf_range(0.4, 1.6), sin(a) * randf() * 0.5) * s, Vector3(cos(a), 0, sin(a)) * 0.6], {"tek": true, "g": 13.0, "s": 0.12})
			var yg = K.ortu(pj, pj.gp(at), 1.7 * s)
			yg.set_instance_shader_parameter("bas", 1.0)
			I.git(yg, "kabar", 0.0, 0.55 * s, 0.35, 0.10).set_ease(Tween.EASE_OUT)
			K.dagit(yg, 2.4, 0.9)
			K.toz(pj, at + UP * 0.4, 1.5 * s, 1.0, UP * 0.3, 0.55)))


# ================================================================== 724 Suna Bunshin
## Yüz hatları rüzgâr alan taraftan silinmiş; omuzdan sürekli ince kum dökülür
static func suna_bunshin(pj, c: Node3D, _t: Node3D) -> void:
	var at = c.global_position + c.global_transform.basis.x * 2.5
	var g = pj.gp(at)
	K.zemin(pj, g, 1.4, 0.2, 2.4)
	var P = []
	var R = []
	for i in 9:
		var u = i / 8.0
		P.append(g + Vector3(cos(u * 7.0) * 0.16, u * 1.85, sin(u * 7.0) * 0.16))
		R.append(lerpf(0.55, 0.16, u) * (1.0 + 0.15 * sin(u * 11.0)))
	var sut = K.kol(pj, P, R, 0.20, 0.0, {"lob": 0.07}, 16)
	K.dagit(sut, 0.26, 0.35)
	K.tane(pj, 60, 0.6, 0.35, _hlk(g + UP * 0.1, 0.5, 0.9, Vector3(-1.4, 2.5, 1.5), Vector3(-0.6, 5.0, 3.0)), {"g": 2.0})
	var dec = pj.decoy(c, at, 12.0, func(p: Vector3):
		_klon_coz(pj, p)
		for e in pj.enemies_near(c, p, 4.5):
			pj.st(e, "bind", 2.5)
			_ustune_at(pj, e, p))
	if dec == null:
		return
	dec.set_meta("no_smoke", true)
	var kd := [dec]
	var ruz = Vector3(0.75, 0.15, 0.65).normalized()
	pj.after(0.03, func():
		var x = VFX.canli(kd)
		if x != null and x.get("model") != null:
			var st = SandCoat.apply(x, 1.35, 0.5, 0.012, 0.35)
			SandCoat.ruzgar(st, ruz))
	K.tane(pj, 26, 11.8, 0.7, func(i):
		var x = VFX.canli(kd)
		if x == null or not x.is_inside_tree():
			return [g - UP * 50.0, Vector3.ZERO]
		return [I.kemik(x, "LeftUpperArm" if i % 3 else "Head", 0.78) + Vector3(randf_range(-0.06, 0.06), 0.02, randf_range(-0.06, 0.06)), -ruz * 0.5], {"s": 0.035, "g": 6.0})


static func _klon_coz(pj, p: Vector3) -> void:
	var g = pj.gp(p)
	var yg = K.ortu(pj, g, 1.5)
	yg.set_instance_shader_parameter("bas", 1.0)
	I.git(yg, "kabar", 1.5, 0.4, 0.28).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	K.dagit(yg, 1.6, 0.8)
	K.tane(pj, 110, 1.0, 0.7, func(_i):
		var a = randf() * TAU
		return [g + Vector3(cos(a) * 0.3, randf_range(0.2, 1.8), sin(a) * 0.3), Vector3(cos(a), 0.3, sin(a)) * randf_range(0.4, 2.5)], {"tek": true, "s": 0.08})
	K.toz(pj, g + UP * 0.6, 1.3, 0.9, UP * 0.3, 0.55)


static func _ustune_at(pj, e: Node3D, from: Vector3) -> void:
	var a = from + UP
	var b = e.global_position + UP
	var n = K.kol(pj, [a, a.lerp(b, 0.5) + UP * 0.9, b], [0.10, 0.22, 0.30], 0.16, 0.0, {"lob": 0.05})
	I.git(n, "kuy", 0.0, 1.0, 0.16, 0.12)
	I.sil(n, 0.34)
	var ke := [e]
	pj.after(0.18, func():
		var x = VFX.canli(ke)
		if x == null or not x.is_inside_tree():
			return
		var coat = SandCoat.apply(x, 0.8, 0.22, 0.03, 0.2)
		pj.after(2.5, func(): SandCoat.remove(coat, 0.4))
		var yg = K.ortu(pj, pj.gp(x.global_position), 1.1 * _s(x))
		yg.set_instance_shader_parameter("bas", 1.0)
		I.git(yg, "kabar", 0.0, 0.5, 0.2)
		K.dagit(yg, 2.2, 0.5)
		K.puskur(pj, x.global_position + UP, 30, 3.0, 0.4))


# ================================================================== 725 Suna Shuriken
static func _yildiz() -> ArrayMesh:   # kum diskinden çekilmiş dört eğik uç
	return I.cached("kum_yildiz", func():
		var st = SurfaceTool.new()
		var ilk = true
		for k in 4:
			var a = TAU * k / 4.0
			var P = []
			for i in 5:
				var u = i / 4.0
				var b = a + u * 0.95
				P.append(Vector3(cos(b), sin(b), 0) * lerpf(0.08, 0.46, u))
			var m = I.boru(P, [0.11, 0.105, 0.085, 0.05, 0.002], 8, 0.35)
			if ilk:
				st.create_from(m, 0)
				ilk = false
			else:
				st.append_from(m, 0, Transform3D.IDENTITY)
		return st.commit())


static func suna_shuriken(pj, c: Node3D, t: Node3D) -> void:
	var base = c.global_position
	Sfx.play("earth", base, 1.6, 0.7)
	K.tane(pj, 60, 0.55, 0.32, _hlk(base + UP * 0.1, 0.5, 1.1, Vector3(-1.4, 3.0, 1.2), Vector3(-0.8, 5.0, 2.2)), {"g": 2.0})
	var kc := [c]
	var yer = func(q: float) -> Vector3:
		var x = VFX.canli(kc)
		if x == null:
			return base
		return x.global_position + UP * 1.25 + x.face_dir().cross(UP) * q * 0.85 + x.face_dir() * 0.25
	var disk = []
	for q in [1.0, -1.0]:   # iki yanda dönen kum diski; uçları çekilir
		var h = Node3D.new()
		I.koy(pj, h, yer.call(q))
		var ds = K.yuz(K.topak(3), {"lob": 0.06, "yakin": 0.7})
		ds.scale = Vector3(0.05, 0.05, 0.03)
		h.add_child(ds)
		var yl = K.yuz(_yildiz(), {"lob": 0.01, "yakin": 0.7, "bas": 0.0})
		yl.scale = Vector3.ONE * 1.4
		h.add_child(yl)
		var tw = ds.create_tween()
		tw.tween_property(ds, "scale", Vector3(0.52, 0.52, 0.10), 0.26).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_property(ds, "scale", Vector3(0.24, 0.24, 0.09), 0.24)
		I.git(yl, "bas", 0.0, 1.0, 0.26, 0.26)
		var dn = h.create_tween()
		dn.tween_method(func(v: float):
			h.global_position = yer.call(q)
			var x = VFX.canli(kc)
			if x != null:
				h.look_at(h.global_position + x.face_dir(), UP)
				h.rotate_object_local(Vector3.BACK, v * v * 26.0 * q), 0.0, 1.0, 0.72)
		dn.tween_callback(func(): K.dagit(h, 0.0, 0.2))
		disk.append(h)
	pj.after(0.42, func():
		if is_instance_valid(c):
			CastAnim.play(c, "suna_shuriken_swing")
			Sfx.play("whoosh", c.global_position, 1.1, 0.9))
	pj.after(0.56, func():
		if not is_instance_valid(c):
			return
		var aim = pj.fwd(c, t)
		var hd = pj.tg(c, t, 40.0)
		var info = pj.inf(c, "suna_shuriken", 0.13, {"knock": 3.0, "kind": "light"})
		var vur = func(p, x):
			pj.st(x, "slow", 2.5)
			K.puskur(pj, p, 12, 3.6, 0.1)
			K.toz(pj, p, 0.5, 0.5)
		for k in 22:   # eski kol kenarlarının 22 çıkış noktası
			var q = 1.0 if k % 2 == 0 else -1.0
			var from: Vector3 = yer.call(q * (0.6 + 0.10 * int(k / 2))) + UP * randf_range(-0.35, 0.45)
			var d = aim
			if hd:
				d = (hd.global_position + UP * 1.0 - from).normalized()
			d = d.rotated(UP, randf_range(-0.22, 0.22))
			d.y += randf_range(-0.05, 0.09)
			var y = K.yuz(_yildiz(), {"lob": 0.008, "yakin": 0.6})
			y.scale = Vector3.ONE * randf_range(0.60, 0.80)
			var pr = pj.shot(c, from, d.normalized(), 40.0 + randf_range(-4, 6), y, info, null, false, 1.3, vur)
			pr.spin = Vector3(0, 0, 30.0 * q)
			if k % 2 == 0:   # uçların arasından serpilen toz
				var kp := [pr]
				K.tane(pj, 8, 0.7, 0.25, func(_i):
					var x = VFX.canli(kp)
					return [x.global_position if x != null and x.is_inside_tree() else base - UP * 50.0, Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * 1.2], {"s": 0.04, "g": 3.0})
		K.puskur(pj, c.global_position + UP * 1.3, 40, 14.0, 0.5, aim, {"g": 2.0, "omur": 0.35, "ac": 0.35}))


# ================================================================== 727 Sabaku Taisō
## Geniş kum örtüsü kabarır; ağır çökme halkaları merkezden çevreye yürür
static func sabaku_taiso(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.4)
	var tt = pj.tg(c, t, 30.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 12.0)
	K.zemin(pj, at, 13.0, 0.5, 5.0)
	var o = K.ortu(pj, at, 11.0)
	o.set_instance_shader_parameter("yakin", 3.0)
	I.git(o, "bas", 0.0, 1.0, 0.45).set_ease(Tween.EASE_OUT)
	var tw = o.create_tween()
	tw.tween_method(func(v: float): o.set_instance_shader_parameter("kabar", v), 0.0, 3.6, 0.78).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_method(func(v: float): o.set_instance_shader_parameter("kabar", v), 3.6, 1.0, 0.09).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)
	tw.tween_method(func(v: float): o.set_instance_shader_parameter("halka", v), 0.0, 1.65, 1.15).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_method(func(v: float): o.set_instance_shader_parameter("kabar", v), 1.0, 0.45, 1.15)
	K.dagit(o, 3.0, 1.2)
	K.tane(pj, 120, 0.85, 0.6, _hlk(at + UP * 0.2, 1.0, 9.5, Vector3(-2, 3, 0), Vector3(0, 7, 1)), {"s": 0.10})
	for k in 3:   # her halkanın önünde kalkan kum
		pj.after(0.90 + k * 0.22, func():
			var r = 2.0 + k * 3.2
			K.tane(pj, 80, 0.9, 0.8, _hlk(at + UP * 0.6, r, r + 1.2, Vector3(3, 3, 0), Vector3(8, 9, 0)), {"tek": true, "s": 0.12})
			for q in 5:
				var a = TAU * q / 5.0 + k
				var v = Vector3(cos(a), 0, sin(a))
				K.toz(pj, at + v * (r + 1.0) + UP * 0.8, 2.0, 1.3, v * 2.4 + UP * 0.6, 0.5)
			pj.shake(1.0 - k * 0.25)
			Sfx.play("earth", at, 0.55 - k * 0.06, 0.8))
	pj.after(0.85, func():
		if not is_instance_valid(c):
			return
		pj.hit(c, at + UP, 9.0, pj.inf(c, "sabaku_taiso", 3.2, {"knock": 6.0, "kind": "heavy", "hitstop": 0.15}))
		for e in pj.enemies_near(c, at, 9.0):
			pj.st(e, "bind", 2.0)
		pj.shake(1.8))
	Sfx.play("earth", at, 0.4)


# ================================================================== 728 Sabaku Rō
const DILIM := 7


static func _kure_dilim() -> ArrayMesh:   # kürenin tek dilimi: tabandan tepeye, kalın, kenarları hafif taşkın
	return I.cached("kum_dilim", func():
		return K.izgara(10, 22, func(u, v):
			var e = lerpf(-PI * 0.5, PI * 0.5, v)
			var x = u * 2.0 - 1.0
			var a = x * PI / DILIM * 1.16
			var r = 1.0 + 0.055 * (1.0 - x * x) - 0.05 * pow(absf(x), 6.0)
			return Vector3(sin(a) * cos(e) * r, sin(e) * r, -cos(a) * cos(e) * r)))


static func sabaku_ro(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 26.0)
	pj.busy(c, 0.7)
	if tt == null:
		if c is Player:
			Hud.msg("Hedef yok.", Color(0.8, 0.8, 0.8))
		return
	pj.anim(c, "push", 1.2)
	var fit = pj._tgt_fit(tt)
	var cen = tt.global_position + UP * 0.9 * fit
	var g = pj.gp(tt.global_position)
	Sfx.play("th_sand", g, 0.9)
	K.zemin(pj, g, 4.2 * fit, 0.3, 3.8)
	K.tane(pj, 80, 0.6, 0.45, _hlk(g + UP * 0.1, 1.6 * fit, 3.4 * fit, Vector3(-5, 2, 0), Vector3(-2, 5, 1)), {"g": 5.0, "s": 0.07})
	var root = Node3D.new()
	I.koy(pj, root, cen)
	var R = 1.5 * fit
	for k in DILIM:
		var pv = Node3D.new()   # dibinden menteşeli: dışa yatık doğar, tepede kilitlenir
		root.add_child(pv)
		pv.rotation.y = TAU * k / DILIM
		var mn = Node3D.new()
		pv.add_child(mn)
		mn.position = Vector3(0, -R, 0)
		var n = K.yuz(_kure_dilim(), {"lob": 0.05 * fit, "lobf": 1.8, "yakin": 1.6, "bas": 0.0}, {"akis": 0.4})
		n.material_override = _dilim_mat()
		n.scale = Vector3.ONE * R
		n.position = Vector3(0, R, 0)
		mn.add_child(n)
		mn.rotation.x = 0.95
		I.git(n, "bas", 0.0, 1.0, 0.24, k * 0.018).set_ease(Tween.EASE_OUT)
		var tw = mn.create_tween()
		tw.tween_interval(0.12 + k * 0.022)
		tw.tween_property(mn, "rotation:x", 0.0, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	pj.after(0.4, func():
		if not pj.live(tt) or not is_instance_valid(c):
			K.dagit(root, 0.0, 0.4)
			return
		pj.st(tt, "bind", 3.2)
		if tt is CharacterBody3D:
			tt.velocity = Vector3.ZERO
		# son dikişten üflenen toz
		K.toz(pj, cen + UP * R * 1.05, 0.9 * fit, 0.8, UP * 0.9, 0.7)
		K.tane(pj, 40, 0.7, 0.5, func(_i): return [cen + UP * R, Vector3(randf_range(-1.5, 1.5), randf_range(3, 6), randf_range(-1.5, 1.5))], {"tek": true})
		pj.shake(0.4)
		Sfx.play("earth", cen, 0.8)
		var kr := [root]
		var kt := [tt]
		pj.every(3.0, 0.6, func(_i, _k):
			var x = VFX.canli(kt)
			var b = VFX.canli(kr)
			if x != null and pj.live(x):
				x.global_position = cen - UP * 0.9 * fit
				if x is CharacterBody3D:
					x.velocity = Vector3.ZERO
				x.take_hit(pj.inf(c, "sabaku_ro", 0.18, {"knock": 0.0, "launch": 0.0, "kind": "crush", "pierce_guard": true}))
				if b != null:
					var sq = b.create_tween()
					sq.tween_property(b, "scale", Vector3.ONE * 0.92, 0.08)
					sq.tween_property(b, "scale", Vector3.ONE, 0.2)
					K.tane(pj, 22, 0.6, 0.5, _hlk(cen, 0.9 * R, R, Vector3(0.2, -0.5, 0), Vector3(1, 0.5, 0)), {"tek": true}), func():
			K.dagit(VFX.canli(kr), 0.0, 0.5) if VFX.canli(kr) != null else null
			K.tane(pj, 150, 1.0, 0.75, func(_i):
				var v = Vector3(randf_range(-1, 1), randf_range(-0.8, 1), randf_range(-1, 1)).normalized()
				return [cen + v * R, v * 0.4], {"tek": true, "s": 0.10, "g": 11.0})
			K.toz(pj, g + UP * 0.5, 2.0 * fit, 1.1, UP * 0.3, 0.5)))


static func _dilim_mat() -> ShaderMaterial:   # dilim: örtü gibi alttan açılır ama kenarı yırtılmaz
	return I.cached("km_dilim", func():
		var m: ShaderMaterial = K.mat("yuz").duplicate()
		var s = Shader.new()
		s.code = Game.sh(K.YUZ_SH.replace("es = min(es, min(e.x * 5.0, e.y * 6.0) + 0.12);", "es = min(es, e.x * 40.0 + 0.7);").replace("if (dk > 0.78 - UV.y * 0.36)", "if (dk > 9.0)"))
		m.shader = s
		m.set_shader_parameter("tabaka", 1.0)
		m.set_shader_parameter("akis", 0.3)
		return m)


# ================================================================== 729 Suna Arare
static func suna_arare(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	pj.anim(c, "cast", 1.2)
	var tt = pj.tg(c, t, 34.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + c.face_dir() * 14.0)
	Sfx.play("th_sand", c.global_position, 0.8)
	K.tane(pj, 60, 0.7, 0.5, _hlk(pj.gp(c.global_position) + UP * 0.2, 0.4, 1.3, Vector3(-1, 7, 1), Vector3(0, 13, 2)), {"g": 2.0, "s": 0.07})
	var blt = []
	for k in 7:   # gökte toplanan basık kum kümesi, altı koyu
		var a = TAU * k / 6.0
		var n = K.yuz(K.topak(k % 4), {"lob": 0.35, "lobf": 0.6, "ton": -0.12}, {"akis": 0.8})
		var r = 0.0 if k == 6 else 3.4
		I.koy(pj, n, at + UP * (17.0 + 0.5 * (k % 3)) + Vector3(cos(a), 0, sin(a)) * r)
		n.scale = Vector3.ONE * 0.1
		var o = Vector3(3.2, 1.35, 3.2) if k < 6 else Vector3(4.2, 1.9, 4.2)
		n.create_tween().tween_property(n, "scale", o, 0.35 + k * 0.02).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		K.dagit(n, 1.9, 0.8)
		blt.append(n)
	K.tane(pj, 90, 2.1, 0.8, func(_i): return [at + UP * 15.6 + Vector3(randf_range(-5, 5), 0, randf_range(-5, 5)), Vector3.DOWN * 6.0], {"s": 0.09, "g": 14.0})
	var hits = []
	for k in 16:
		pj.after(0.35 + k * 0.08, func():
			var off = Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).normalized() * randf_range(0.0, 7.0)
			if k < 3 and tt and is_instance_valid(tt) and pj.live(tt):
				off = Vector3(randf_range(-0.8, 0.8), 0, randf_range(-0.8, 0.8))   # ilk birkaçı hedefin tepesine
			var land = pj.gp(at + off)
			var r = randf_range(0.55, 1.25)
			var b = K.yuz(K.topak(k % 4), {"lob": 0.10 * r, "lobf": 1.6, "ton": -0.05, "yakin": 2.4})
			I.koy(pj, b, land + UP * 15.0 + Vector3(randf_range(-2, 2), 0, randf_range(-2, 2)))
			b.scale = Vector3(0.92, 1.15, 0.92) * r
			b.rotation.y = randf() * TAU
			var kb := [b]
			K.tane(pj, 14, 0.62, 0.22, func(_i):
				var x = VFX.canli(kb)
				return [(x.global_position if x != null and x.is_inside_tree() else land) + Vector3(randf_range(-0.6, 0.6), 0.8, randf_range(-0.6, 0.6)) * r, UP * 1.5], {"s": 0.08, "g": 0.0})
			var tw = b.create_tween()
			tw.tween_property(b, "global_position", land + UP * r * 0.7, 0.55).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
			tw.tween_callback(func():
				if not is_instance_valid(c):
					return
				if k % 4 == 0:
					hits.clear()   # her dört topakta bir aynı hedef yeniden vurulabilir
				for h in pj.hit(c, land + UP * 0.8, 1.6 + r, pj.inf(c, "suna_arare", 0.22, {"knock": 7.0, "launch": 2.0, "kind": "heavy", "hitstop": 0.04}), hits):
					hits.append(h)
					pj.st(h, "slow", 1.5)
				var yg = K.ortu(pj, land, 1.9 * r)   # yassı yığın
				yg.set_instance_shader_parameter("bas", 1.0)
				I.git(yg, "kabar", 0.95 * r, 0.34 * r, 0.28).set_ease(Tween.EASE_OUT)
				K.dagit(yg, 1.6, 0.8)
				K.tane(pj, 34, 0.8, 0.65, _hlk(land + UP * 0.2, 0.2 * r, 0.8 * r, Vector3(2, 1.5, 0), Vector3(7, 5, 0)), {"tek": true, "s": 0.09})
				K.toz(pj, land + UP * 0.4, 1.1 * r, 0.8, UP * 0.3, 0.5)
				Sfx.play("earth", land, randf_range(0.9, 1.15), 0.6))
			tw.tween_property(b, "scale", Vector3(1.7, 0.18, 1.7) * r, 0.12).set_ease(Tween.EASE_OUT)
			tw.parallel().tween_property(b, "global_position", land, 0.12)
			tw.tween_callback(b.queue_free))
	pj.shake(0.4)


# ================================================================== 730 Rendan Suna Shigure
static func _damla() -> ArrayMesh:   # sivri kum tanesi: -Z ileri
	return I.cached("kum_damla", func(): return I.boru([Vector3(0, 0, 0.75), Vector3(0, 0, 0.35), Vector3(0, 0, 0.0), Vector3(0, 0, -0.22), Vector3(0, 0, -0.46)], [0.004, 0.05, 0.11, 0.10, 0.004], 9))


## Kavisli kum kolunun ucundan ardışık sivri taneler kopar; her atışta kol kısalır
static func rendan_suna_shigure(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 34.0)
	Sfx.play("th_sand", c.global_position, 1.1)
	var f = I.yon2(c.face_dir())
	var sg = f.cross(UP)
	var P = []
	var R = []
	for i in 13:
		var u = i / 12.0
		var a = lerpf(3.9, 0.42, u)   # sırttan başlar, yandan dolanıp öne gelir
		P.append((f * -cos(a) * -1.0 * lerpf(1.2, 1.7, u) + sg * sin(a) * 1.55) + UP * (0.05 + 1.75 * smoothstep(0.0, 0.7, u) - 0.25 * u))
		R.append(lerpf(0.40, 0.11, u) * (1.0 + 0.12 * sin(u * 17.0)))
	var ince = I._sik(P, 4)
	var arm = K.yuz(I.boru(P, R, 14), {"lob": 0.06, "lobf": 1.8, "bas": 0.0, "yakin": 1.2}, {"akis": 2.0})
	c.add_child(arm)
	arm.global_basis = Basis.IDENTITY
	I.git(arm, "bas", 0.0, 1.0, 0.13)
	var ka := [arm]
	K.zemin(pj, pj.gp(c.global_position), 1.8, 0.15, 1.0)
	var info = pj.inf(c, "rendan_suna_shigure", 0.1, {"knock": 2.5, "kind": "light", "hitstop": 0.02})
	var vur = func(p, _h): K.puskur(pj, p, 10, 2.8, 0.1)
	for k in 14:
		pj.after(0.12 + k * 0.05, func():
			if not pj.live(c):
				return
			var kis = lerpf(1.0, 0.22, k / 13.0)
			var x = VFX.canli(ka)
			if x != null:
				x.set_instance_shader_parameter("bas", kis)
			var from = c.global_position + ince[clampi(int(kis * (ince.size() - 1)) - 1, 0, ince.size() - 1)]
			var aim = c.face_dir()
			if tt and is_instance_valid(tt) and pj.live(tt):
				aim = (tt.global_position + UP * 1.0 - from).normalized()
			aim = (aim + Vector3(randf_range(-0.05, 0.05), randf_range(-0.03, 0.05), randf_range(-0.05, 0.05))).normalized()
			K.puskur(pj, from, 7, 4.0, 0.12, aim)
			var pr = pj.shot(c, from, aim, 46.0, K.yuz(_damla(), {"lob": 0.012, "yakin": 0.6}), info, null, false, 1.2, vur)
			var kp := [pr]
			K.tane(pj, 6, 0.6, 0.18, func(_i):
				var y = VFX.canli(kp)
				return [y.global_position if y != null and y.is_inside_tree() else from - UP * 50.0, Vector3(randf_range(-0.5, 0.5), 0.3, randf_range(-0.5, 0.5))], {"s": 0.035, "g": 3.0})
			Sfx.play("whoosh", from, 1.5, 0.3))
	pj.after(0.95, func():
		var x = VFX.canli(ka)
		if x != null:
			K.dagit(x, 0.0, 0.3)
			var o = x.global_position
			K.tane(pj, 40, 0.7, 0.5, func(_i): return [o + ince[randi_range(0, ince.size() / 3)], Vector3.ZERO], {"tek": true}))


# ================================================================== 731 Sabaku Sōtaisō Fūin
## Geniş örtü daralarak basamaklı piramide sıkışır; son yüz kapanınca mühür çizgileri birleşir
static func sabaku_sotaiso_fuin(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 30.0)
	pj.busy(c, 1.4)
	if tt == null:
		if c is Player:
			Hud.msg("Hedef yok.", Color(0.8, 0.8, 0.8))
		return
	pj.anim(c, "seal", 1.0)
	var fit = pj._tgt_fit(tt, 1.8, 8.0)
	var g = pj.gp(tt.global_position)
	pj.st(tt, "bind", 1.6)
	Sfx.play("th_sand", g, 0.7)
	pj.st(tt, "bind", 2.6)
	Sfx.play("earth", tt.global_position, 1.3)
	var coat = SandCoat.apply(tt, 0.78, 0.4, 0.02, 0.2)
	var tiers = 4 if fit > 2.0 else 3
	var w0 = 8.0 * fit
	var hgt = 7.5 * fit
	var hs = hgt / tiers
	var rise = 0.35 + tiers * 0.25
	var lock_t = 6.0
	K.zemin(pj, g, w0 * 0.95, 0.4, 0.3 + rise + lock_t + 0.5)
	var o = K.ortu(pj, g, w0 * 0.80)
	o.set_instance_shader_parameter("yakin", 2.5)
	I.git(o, "bas", 0.0, 1.0, 0.3).set_ease(Tween.EASE_OUT)
	I.git(o, "kabar", 0.0, 2.8 * fit, 0.42).set_ease(Tween.EASE_OUT)
	var od = o.create_tween()
	od.tween_interval(0.42)
	od.tween_property(o, "scale", Vector3(0.62, 1.0, 0.62), rise * 0.55).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	K.dagit(o, 0.42 + rise * 0.55, 0.3)
	var root = Node3D.new()
	I.koy(pj, root, g)
	root.rotation.y = PI * 0.25
	I.sil(root, 0.3 + rise + lock_t + 3.0)
	var slabs = []
	for i in tiers:
		var a = w0 * 0.5 * (1.0 - float(i) / (tiers + 0.35)) * 1.414
		var b = a - w0 * 0.055
		var y0 = hs * i
		var n = K.yuz(I.boru([Vector3(0, -0.15, 0), Vector3(0, hs * 0.5, 0), Vector3(0, hs * 0.93, 0), Vector3(0, hs, 0), Vector3(0, hs * 1.002, 0)], [a, (a + b) * 0.5, b, b * 0.965, 0.01], 4, 1.0, true), {"lob": 0.0, "yakin": 3.0, "ton": 0.06}, {"akis": 0.5})
		root.add_child(n)
		n.position = Vector3(0, y0, 0)
		n.scale = Vector3(1.75, 0.02, 1.75)
		n.visible = false
		var t0 = 0.3 + rise * float(i) / tiers
		var t1 = 0.3 + rise * float(i + 1) / tiers
		var tw = n.create_tween()
		tw.tween_interval(t0)
		tw.tween_callback(func(): n.visible = true)
		tw.tween_property(n, "scale", Vector3.ONE, t1 - t0).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)   # genişten dara sıkışır
		slabs.append([n, a, b])
		pj.after(t1 - 0.05, func():
			Sfx.play("earth", g + UP * y0, 0.85, 0.7)
			K.tane(pj, 60, 0.9, 0.75, _hlk(g + UP * (y0 + 0.2), a * 0.75, a * 0.95, Vector3(1, 0.5, 0), Vector3(4, 3, 0)), {"tek": true, "s": 0.10})
			K.toz(pj, g + UP * (y0 + 0.4) + Vector3(a, 0, 0).rotated(UP, randf() * TAU) * 0.8, 1.7 * fit, 1.0, UP * 0.3, 0.5)
			pj.shake(0.25))
	pj.after(0.3 + rise, func():
		if is_instance_valid(root):   # mühür çizgileri: her yüzde alttan tepeye yürür, birleşince parlar
			for f in 4:
				var ya = TAU * f / 4.0 + PI * 0.25
				var dn = Vector3(cos(ya), 0, sin(ya))
				var L = []
				for i in tiers:
					var a: float = slabs[i][1]
					var b: float = slabs[i][2]
					L.append(dn * (a * 0.7071 + 0.10) + UP * (hs * i + 0.05))
					L.append(dn * (b * 0.7071 + 0.10) + UP * (hs * (i + 1) + 0.06))
				var RR = []
				for q in L:
					RR.append(0.065 * fit)
				var m = I.mi(I.boru(L, RR, 6), I.mat("govde", K.MUHUR))
				root.add_child(m)
				I.git(m, "bas", 0.0, 1.0, 0.45).set_trans(Tween.TRANS_SINE)
				m.create_tween().tween_method(func(v: float): m.set_instance_shader_parameter("parla", v), 1.0, 0.0, 1.2)
				var hc = dn * (slabs[0][1] * 0.7071 * 0.96 + 0.16) + UP * hs * 0.52
				var sd = dn.cross(UP)
				var C = []
				var CR = []
				for i in 21:
					var q = TAU * i / 20.0
					C.append(hc + (sd * cos(q) + UP * sin(q)) * hs * 0.30)
					CR.append(0.055 * fit)
				var mc = I.mi(I.boru(C, CR, 6), I.mat("govde", K.MUHUR))
				root.add_child(mc)
				I.git(mc, "bas", 0.0, 1.0, 0.35, 0.12)
				mc.create_tween().tween_method(func(v: float): mc.set_instance_shader_parameter("parla", v), 1.0, 0.0, 1.4)
			pj.after(0.45, func(): I.nokta(pj, g + UP * hgt * 1.02, 1.8 * fit, K.MUHUR, 0.03, 0.08, 0.4, {"yildiz": 0.8}))
		if not pj.live(tt) or not is_instance_valid(c):
			K.dagit(root, 1.0, 0.6)
			SandCoat.remove(coat, 0.4)
			return
		pj.st(tt, "bind", lock_t)
		Combat.popup_text(g + UP * hgt, "Mühürlendi!", K.KUM[2])
		var kt := [tt]
		pj.every(lock_t, 1.0, func(_i, _k):
			var x = VFX.canli(kt)
			if x != null and pj.live(x):
				x.global_position = g
				if x is CharacterBody3D:
					x.velocity = Vector3.ZERO
				x.take_hit(pj.inf(c, "sabaku_sotaiso_fuin", 0.3, {"knock": 0.0, "kind": "crush", "pierce_guard": true}))
				if "chakra" in x:
					x.chakra = maxf(0.0, float(x.chakra) - 12.0)   # mühür chakrayı söndürür
				if is_instance_valid(root):
					for m in root.get_children():
						if m is MeshInstance3D and m.material_override == I.mat("govde", K.MUHUR):
							m.create_tween().tween_method(func(v: float): m.set_instance_shader_parameter("parla", v), 0.9, 0.0, 0.7), func():
			SandCoat.remove(coat, 0.6)
			K.tane(pj, 170, 1.3, 1.0, func(_i):
				var h = randf()
				return [g + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * w0 * 0.5 * (1.0 - h) + UP * h * hgt, Vector3(randf_range(-2, 2), 0, randf_range(-2, 2))], {"tek": true, "s": 0.16})
			for k in 5:
				var a = TAU * k / 5.0
				K.toz(pj, g + Vector3(cos(a), 0, sin(a)) * w0 * 0.42 + UP, 2.6 * fit, 1.4, Vector3(cos(a), 0.3, sin(a)) * 2.0, 0.5)
			if is_instance_valid(root):
				for m in root.get_children():
					if m is MeshInstance3D and m.material_override == I.mat("govde", K.MUHUR):
						m.queue_free()
				var cl = root.create_tween()
				cl.tween_property(root, "scale", Vector3(1.12, 0.05, 1.12), 0.7).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
				K.dagit(root, 0.15, 0.6)))
	pj.shake(0.6)
