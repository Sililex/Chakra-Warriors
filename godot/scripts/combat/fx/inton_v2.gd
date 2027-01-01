class_name IntonV2
## Inton (668-707): yanılsama ve gölge teknikleri. Oynanış sayıları eskisiyle aynı; görünen her şey kartın sahnesinden,
## IntonLib parçalarıyla (gölge kol / el, yatık gölge, ince ışık yayı, donmuş beden kopyası, kayan manzara dilimi) kurulur.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const UP := Vector3.UP
const IC_SES := [Color("140E1B"), Color("43203A"), Color("FF9CC0")]
const KANAT := [Color("0C080E"), Color("1E1520"), Color("8A2430")]


# ================================================================== küçük yardımcılar
static func _don(pj, b) -> bool:
	return pj.live(b)


## Kişinin yerini izler; silinirse son yeri kalır
static func yeri(n: Node3D, h := 0.0, yan := Vector3.ZERO) -> Callable:
	var w = weakref(n)
	var son := [n.global_position]
	return func() -> Vector3:
		var x = w.get_ref()
		if x != null and is_instance_valid(x) and x.is_inside_tree():
			son[0] = x.global_position
		return son[0] + UP * h + yan


static func goz(n: Node3D) -> Vector3:
	if n.get("model") != null and is_instance_valid(n.get("model")):
		return LazyFx.g("DojutsuLib").eye_world(n)
	return n.global_position + UP * I.boy(n) * 0.90


static func on(n: Node3D) -> Vector3:
	return I.yon2(n.face_dir()) if n.has_method("face_dir") else Vector3.FORWARD


static func bs(n: Node3D) -> float:
	return clampf(I.boy(n) / 1.8, 0.7, 8.0)


static func bas_cevir(n: Node3D, yan: float) -> void:
	var m = n.get("model")
	if m != null and is_instance_valid(m) and m.get("overlay") != null:
		m.overlay.hit_react(Vector3(yan, 0, -0.4), 1.25, 0, yan)


static func renk(i: Color, a: float) -> Color:
	return Color(i.r, i.g, i.b, a)


static func perde(pj, col: Color, dur: float, guc: float) -> void:
	LazyFx.g("GenjutsuFXA")._vignette(pj, col, dur, guc)


## Kişinin eklemi: 0 sağ dirsek, 1 sol dirsek, 2 sağ diz, 3 sol diz, 4 boyun, 5 sağ bilek, 6 sol bilek
static func eklem(n: Node3D, k: int) -> Vector3:
	var h = I.boy(n)
	var f = on(n)
	var sg = f.cross(UP)
	var y = [["RightLowerArm", 0.60, 0.17], ["LeftLowerArm", 0.60, -0.17], ["RightLowerLeg", 0.28, 0.07], ["LeftLowerLeg", 0.28, -0.07], ["Neck", 0.84, 0.0], ["RightHand", 0.47, 0.20], ["LeftHand", 0.47, -0.20]][k]
	var m = n.get("model")
	if m != null and is_instance_valid(m) and m.get("skel") != null:
		return I.kemik(n, y[0], y[1])
	return n.global_position + UP * h * y[1] + sg * h * float(y[2])


## Düzlemde yay şeridi: fn(u) -> [yarıçap, başlangıç açısı, bitiş açısı, saydamlık]
static func yay(pj, dur: float, en: float, pal: Array, mrk: Callable, u: Vector3, v: Vector3, fn: Callable, kw := {}) -> MeshInstance3D:
	var son := [1.0]
	kw["sa"] = func(_uu, _s): return son[0]
	return I.serit(pj, dur, en, pal, func(t: float) -> Array:
		var r = fn.call(t)
		son[0] = r[3]
		if absf(r[2] - r[1]) < 0.02 or r[3] < 0.01:
			return []
		var m: Vector3 = mrk.call()
		var o = []
		var n = clampi(int(absf(r[2] - r[1]) * 9.0), 6, 40)
		for i in n + 1:
			var a = lerpf(r[1], r[2], float(i) / n)
			o.append(m + (u * cos(a) + v * sin(a)) * r[0])
		return o, kw)


static func ciz(pj, a: Vector3, b: Vector3, dur: float, en: float, pal: Array, kavis := 0.0, bekle := 0.0) -> void:
	var f = func():
		I.serit(pj, dur, en, pal, func(u: float) -> Array:
			var k1 = clampf(u * 2.2, 0.0, 1.0)
			var k0 = clampf(u * 2.2 - 1.1, 0.0, 1.0)
			var o = []
			for i in 15:
				var s = lerpf(k0, k1, i / 14.0)
				o.append(a.lerp(b, s) + UP * sin(s * PI) * kavis)
			return o if k1 - k0 > 0.02 else [])
	if bekle > 0.0:
		pj.after(bekle, f)
	else:
		f.call()


# ================================================================== 668 Iatsu Sharingan
## İristeki kızıl nokta parlar, tek ince bakış çizgisi hedefin gözüne kilitlenir; hedefin boynu bir anda döner
static func iatsu_sharingan(pj, c: Node3D, t: Node3D) -> void:
	I.nokta(pj, goz(c) + on(c) * 0.10, 0.20, I.KIZIL, 0.05, 0.35, 0.25, {"yildiz": 0.7})
	var tt = pj.tg(c, t, 18.0)
	if tt == null:
		return
	pj.busy(c, 0.6)
	var gm = pj._gen_power(c) * Eyes.genjutsu_land(c, tt, true)
	if gm <= 0.0:
		return
	var dur = 2.6 * gm
	pj.st(tt, "stun", dur)
	pj.st(tt, "fear", dur + 1.5)
	var a = goz(c) + on(c) * 0.1
	var b = goz(tt) + on(tt) * 0.12 * bs(tt)
	ciz(pj, a, b, 0.34, 0.035, I.KIZIL)
	pj.after(0.16, func():
		if not pj.live(tt):
			return
		var s = bs(tt)
		var f = on(tt)
		var sg = f.cross(UP)
		var e = goz(tt) + f * 0.13 * s
		for q in [-1.0, 1.0]:   # iki gözde kilitlenen kızıl nokta: sersemleme boyunca kalır
			I.nokta(pj, tt.to_local(e + sg * q * 0.035 * s) , 0.075 * s, I.KIZIL, 0.05, maxf(0.1, dur - 0.5), 0.3, {"ana": tt, "yildiz": 0.35})
		I.nokta(pj, e, 0.42 * s, I.KIZIL, 0.03, 0.05, 0.22, {"yildiz": 1.0})
		bas_cevir(tt, 1.0 if randf() < 0.5 else -1.0)
		# boynu çeviren kısa bakış yayı: başın çevresinde çeyrek dönüş
		var h = e - f * 0.13 * s
		yay(pj, 0.30, 0.05 * s, I.KIZIL, func(): return h, sg, f, func(u): return [0.30 * s, lerpf(0.2, 2.2, u), lerpf(0.2, 2.2, minf(1.0, u * 2.4)), 1.0 - u * u])
		I.leke(pj, pj.gp(tt.global_position), 1.15 * s, I.KIZIL, 0.18, dur, 0.4)
		if tt.get("model"):
			tt.model.play("crouch", 0.05, 1.0)
		pj.shake(0.35))
	pj.hit(c, tt.global_position + UP, 0.8, pj.inf(c, "iatsu_sharingan", 0.5, {"knock": 0.0}))
	if Game.world and c is Player:
		Game.world.env.flash_tint(Color(0.6, 0.0, 0.0, 0.14), 0.6)
	Sfx.play("genjutsu", tt.global_position, 0.7)


# ================================================================== 669 Mateki: Mugen Onsa
static func _dugum_mesh() -> ArrayMesh:
	return I.cached("dugum", func():
		var p = []
		for i in 26:
			var t = TAU * i / 25.0
			p.append(Vector3(sin(t) + 2.0 * sin(2.0 * t), cos(t) - 2.0 * cos(2.0 * t), -sin(3.0 * t) * 1.2) / 3.0)
		var r = []
		for i in 26:
			r.append(0.13)
		return I.boru(p, r, 6))


## Flütün beş deliğinden sırayla ince mor çizgi çıkar; aynı ritimde kurbanın beş ekleminde gölge düğümü bağlanır; ses bitince
## düğümler ters sırada çözülür
static func mateki_mugen_onsa(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.9)
	var m = c.get("model")
	if m and m.has_method("hold_temp"):
		m.hold_temp("mateki", 1.2, "Right", 1.0)
	var kur = pj.enemies_near(c, c.global_position, 16.0)
	for k in 5:
		pj.after(k * 0.12, func():
			if not pj.live(c):
				return
			var f = on(c)
			var sg = f.cross(UP)
			var ag = goz(c) - UP * 0.08 + f * 0.14 + sg * (0.10 + k * 0.075)
			I.nokta(pj, ag, 0.09, I.MOR, 0.03, 0.05, 0.2)
			var e = kur[k % kur.size()] if not kur.is_empty() else null
			var son: Vector3 = eklem(e, k) if e != null and is_instance_valid(e) else ag + (f * 3.0 + sg * (k - 2) * 0.8 + UP * 0.6)
			var faz = k * 1.3
			var yn = (son - ag)
			var yd = yn.cross(UP).normalized()
			I.serit(pj, 1.05 - k * 0.05, 0.045, I.MOR, func(u: float) -> Array:   # titreyen nota çizgisi
				var k1 = clampf(u * 2.6, 0.0, 1.0)
				var k0 = clampf(u * 2.6 - 1.5, 0.0, 1.0)
				if k1 - k0 < 0.02:
					return []
				var o = []
				for i in 34:
					var s = lerpf(k0, k1, i / 33.0)
					var gen = sin(s * PI) * 0.22
					o.append(ag + yn * s + yd * sin(s * 13.0 + faz - u * 16.0) * gen + UP * (cos(s * 9.0 + faz - u * 12.0) * gen * 0.6 + sin(s * PI) * 0.35))
				return o))
	pj.after(0.5, func():
		if not is_instance_valid(c):
			return
		for e in pj.enemies_near(c, c.global_position, 16.0):
			pj.st(e, "stun", 3.0)
			var s = bs(e)
			I.leke(pj, pj.gp(e.global_position), 0.9 * s, I.BAG, 0.3, 3.0)
			for k in 5:
				var d = I.mi(_dugum_mesh(), I.mat("govde", I.MOR))
				e.add_child(d)
				d.global_position = eklem(e, k)
				d.rotation = Vector3(k * 1.1, k * 0.7, k * 0.5)
				var r = (0.20 if k != 4 else 0.17) * s
				d.scale = Vector3.ONE * 0.001
				d.set_instance_shader_parameter("parla", 0.0)
				var tw = d.create_tween()
				tw.tween_interval(0.01 + k * 0.12)   # aynı ritim
				tw.tween_property(d, "scale", Vector3.ONE * r * 1.9, 0.07)
				tw.tween_property(d, "scale", Vector3.ONE * r, 0.09).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
				tw.tween_interval(3.0 - 0.17 - k * 0.12 - (k + 1) * 0.12)   # ters sırada çözülür
				tw.tween_property(d, "scale", Vector3.ONE * r * 2.1, 0.12).set_ease(Tween.EASE_OUT)
				tw.parallel().tween_method(func(v: float): d.set_instance_shader_parameter("fade", v), 1.0, 0.0, 0.12)
				tw.tween_callback(d.queue_free)
			Combat.popup_text(e.global_position + UP * 2.4, "Ses zinciri!", Color(0.78, 0.62, 0.98)))
	Sfx.play("genjutsu", c.global_position, 1.6)


# ================================================================== 670 Magen: Kokoni Arazu
static func _agac(pj, p: Vector3, yaw: float, s: float) -> Node3D:
	return _agac_kur(pj, "res://assets/world_bl/common/tree_broadleaf_a.glb", p, yaw, s, I.SIS, I.SIS)


static func _agac_kur(pj, yol: String, p: Vector3, yaw: float, s: float, govde: Array, yaprak: Array) -> Node3D:
	var r = Node3D.new()
	I.koy(pj, r, p)
	r.rotation.y = yaw
	r.scale = Vector3.ONE * s
	var sc = load(yol).instantiate()
	r.add_child(sc)
	var mt = I.mat("sisagac", govde)
	var yt = I.mat("sisagac", yaprak)
	for x in sc.find_children("*", "MeshInstance3D", true, false):
		var g := x as MeshInstance3D
		if g.mesh == null:
			continue
		for q in g.mesh.get_surface_count():
			var ob = g.get_active_material(q)
			var dk = ob.albedo_texture if ob is BaseMaterial3D else (ob.get_shader_parameter("albedo_tex") if ob is ShaderMaterial else null)
			if dk != null and (ob is ShaderMaterial or ob.transparency != 0):
				var ym = (yt if "leaf" in String(g.mesh.surface_get_name(q) if g.mesh is ArrayMesh else "") else mt).duplicate()
				ym.set_shader_parameter("dok", dk)
				ym.set_shader_parameter("dokulu", 1.0)
				g.set_surface_override_material(q, ym)
			else:
				g.set_surface_override_material(q, mt)
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		g.set_instance_shader_parameter("fade", 0.0)
	return r


static func _agac_goster(r: Node3D, ac: float, kal: float, kapan: float, bekle: float, a := 0.8) -> void:
	var L = r.find_children("*", "MeshInstance3D", true, false)
	var f = func(v: float):
		for x in L:
			if is_instance_valid(x):
				x.set_instance_shader_parameter("fade", v)
	var tw = r.create_tween()
	tw.tween_interval(maxf(0.01, bekle))
	tw.tween_method(f, 0.0, a, ac)
	tw.tween_interval(maxf(0.01, kal))
	tw.tween_method(f, a, 0.0, kapan)
	tw.tween_callback(r.queue_free)


## Aynı yol kenarı ağacı biraz ileride yeniden belirir, sonra bir kez daha; ufuk sessizce yana kayar; beden dilimlenip silinir
static func magen_kokoni_arazu_no_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	var f = on(c)
	var sg = f.cross(UP)
	var p0 = c.global_position
	if I.kam(pj, p0).dot(sg) > 0.15:   # ağaçlar bakışı kapatmasın: yolun öbür kenarı
		sg = -sg
	for k in 3:   # aynı ağaç, aynı duruş, aynı boy: üç kez
		var r = _agac(pj, pj.gp(p0 + f * (3.0 + k * 5.0) + sg * 3.4), 0.7, 0.5)
		_agac_goster(r, 0.30, 1.1, 0.5, k * 0.55)
	var d = I.dilim(pj, p0 + f * 9.0 + UP * 2.6, 9.0, 1.7, I.SIS)
	d.set_instance_shader_parameter("ton", 0.10)
	var tw = I.git(d, "kay", Vector2.ZERO, Vector2(0.055, 0.0), 1.6)
	tw.set_trans(Tween.TRANS_SINE)
	tw.tween_method(func(v: float): d.set_instance_shader_parameter("fade", v), 1.0, 0.0, 0.6)
	tw.tween_callback(d.queue_free)
	var ky = I.kopya(pj, c, I.SIS, {"govde": 0.75, "kenar": 0.5})
	I.kop_git(ky, "dilim", 0.0, 0.55, 0.7)
	I.kop_git(ky, "sil", 0.0, 1.0, 0.7)
	I.sil(ky, 0.75)
	# --- oynanış
	pj.decoy(c, c.global_position + c.face_dir() * 2.0, 8.0)
	if c.get("model"):
		c.model.visible = false
		pj.after(5.0, func():
			if is_instance_valid(c):
				c.model.visible = true
				var kz = I.kopya(pj, c, I.SIS, {"govde": 0.75, "kenar": 0.6})
				I.kop_git(kz, "dilim", 0.45, 0.0, 0.35)
				I.son(kz, 0.3, 0.3))
	Sfx.play("genjutsu", c.global_position, 1.3)


# ================================================================== 671 Magen: Shinkarasu
static func _karga(pj, s: float) -> Node3D:
	var cr = LazyFx.g("DojutsuLib").crow()
	var mt = I.mat("karga", I.KIZIL)
	for x in cr.find_children("*", "MeshInstance3D", true, false):
		x.material_override = mt
		x.material_overlay = null
	pj.get_tree().current_scene.add_child(cr)
	cr.scale = Vector3.ONE * s
	for q in [-1.0, 1.0]:
		I.nokta(pj, Vector3(q * 0.055, 0.075, -0.25), 0.035, I.KIZIL, 0.01, 6.0, 0.1, {"ana": cr, "yildiz": 0.3})
	return cr


## Önden uçan karganın gözündeki kızıl yansıma hedefin gözünde büyür; dev bir kanat önünden geçip görüntüyü siler, sürü sarar
static func magen_shinkarasu(pj, c: Node3D, t: Node3D) -> void:
	var L = LazyFx.g("DojutsuLib")
	I.nokta(pj, goz(c) + on(c) * 0.1, 0.16, I.KIZIL, 0.05, 0.3, 0.25, {"yildiz": 0.6})
	var tt = pj.tg(c, t, 26.0)
	if tt == null:
		return
	pj.busy(c, 0.5)
	pj.anim(c, "cast_out", 1.2)
	var gm = pj._gen_power(c) * Eyes.genjutsu_land(c, tt, false)
	var crows = []
	var N = 26
	var s = bs(tt)
	# öncü karga: hedefin yüzüne dalar
	var on_k = _karga(pj, 2.4)
	var a0 = c.global_position + UP * 1.5
	var b0 = goz(tt) + (a0 - goz(tt)).normalized() * 0.55 * s
	var tw0 = on_k.create_tween()
	tw0.tween_method(func(u: float):
		var p = a0.lerp(b0, u) + UP * sin(u * PI) * 0.8
		on_k.look_at_from_position(p, p + (b0 - a0).normalized() + UP * cos(u * PI) * 0.25, UP)
		L.flap(on_k, u * 1.1), 0.0, 1.0, 0.40)
	tw0.tween_callback(on_k.queue_free)
	pj.after(0.38, func():
		if not pj.live(tt):
			return
		var e = goz(tt) + on(tt) * 0.15 * s
		var n = I.nokta(pj, e, 0.05 * s, I.KIZIL, 0.02, 0.25, 0.3, {"yildiz": 0.5})
		n.create_tween().tween_property(n, "scale", Vector3.ONE * 0.6 * s, 0.25).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
		# kanat kadrajı siler: üst üste binen uzun tüylerden tek kanat, kameranın önünden bir kez süpürür
		var kd = I.yon2(I.kam(pj, tt.global_position))
		var yn = kd.cross(UP)
		var mk = tt.global_position + UP * 1.0 * s + kd * 1.2 * s
		I.suru(pj, I.tuy_mesh(), KANAT, 34, 0.62, func(i: int, u: float) -> Array:
			var u2 = u * u * (3.0 - 2.0 * u)
			var kok = mk + yn * lerpf(-3.4, 3.4, u2) * s - UP * 1.2 * s
			var sira = i / 17
			var f = (i % 17) / 16.0
			var aci = lerpf(-0.25, 1.45, f * f * 0.45 + f * 0.55) + lerpf(0.55, -0.85, u2)   # omuzdan yelpaze
			var bo = lerpf(3.3, 1.2, f) * (0.90 + 0.10 * (i % 2)) * (1.0 if sira == 0 else 0.55) * s
			var y = (UP * cos(aci) + yn * sin(aci)).normalized()
			var z = (kd + yn * 0.35).normalized()
			var x = y.cross(z).normalized()
			var B = Basis(x, y, x.cross(y)) * Basis.from_scale(Vector3(bo * 0.72, bo, bo))
			return [Transform3D(B, kok + y * bo * 0.62 + kd * (0.02 * i + sira * 0.08)), -0.35 + 0.35 * sira + f * 0.2, smoothstep(0.0, 0.10, u) * (1.0 - smoothstep(0.86, 1.0, u))])
		pj.after(0.36, func(): I.sac(pj, I.tuy_mesh(), I.KIZIL, mk, 16, 5.0, 1.3, 0.5, {"dus": 1.2, "r": 0.8 * s, "yon": yn})))
	for k in N:
		pj.after(k * 0.03, func():
			if not (is_instance_valid(c) and pj.live(tt)):
				return
			var cr = _karga(pj, randf_range(1.1, 1.7))
			var from = c.global_position + UP * 1.3 + Vector3(randf_range(-0.4, 0.4), randf_range(-0.3, 0.4), randf_range(-0.4, 0.4))
			cr.global_position = from
			crows.append({"n": cr, "a": randf() * TAU, "r": randf_range(0.8, 1.7) * s, "y": randf_range(0.3, 2.3) * s, "w": randf_range(3.0, 6.0), "t": 0.0, "from": from}))
	var dur = 3.2
	var tt_kutu := [tt]
	pj.every(dur, 1.0 / 30.0, func(i, _k):
		var tt_can = VFX.canli(tt_kutu)
		var cen = tt_can.global_position if pj.live(tt_can) else (c.global_position if is_instance_valid(c) else Vector3.ZERO)
		for cr in crows:
			var b = cr["n"]
			if not is_instance_valid(b):
				continue
			cr["t"] += 1.0 / 30.0
			cr["a"] += cr["w"] / 30.0
			var orbit = cen + Vector3(cos(cr["a"]) * cr["r"], cr["y"], sin(cr["a"]) * cr["r"])
			var prev = b.global_position
			var k = clampf(cr["t"] / 0.35, 0.0, 1.0)
			b.global_position = (cr["from"] as Vector3).lerp(orbit, k * k * (3.0 - 2.0 * k)) if k < 1.0 else prev.lerp(orbit, 0.35)
			var dv = b.global_position - prev
			if dv.length() > 0.01 and absf(dv.normalized().y) < 0.97:
				b.look_at(b.global_position + dv.normalized() * 3.0, UP)
			L.flap(b, cr["t"] * 2.2)
		if i == 12 and gm > 0.0 and pj.live(tt_can):
			pj.st(tt_can, "stun", 2.4 * gm)
			pj.st(tt_can, "fear", 3.0 * gm)
			if tt_can.has_method("lose_target"):
				tt_can.lose_target(3.0 * gm)
			I.leke(pj, pj.gp(tt_can.global_position), 1.5 * s, I.KIZIL, 0.35, 2.4 * gm)
		if i % 10 == 5 and gm > 0.0 and pj.live(tt_can) and is_instance_valid(c):
			pj.hit(c, tt_can.global_position + UP, 0.8, pj.inf(c, "magen_shinkarasu", 0.1, {"knock": 0.0}))
	, func():
		var sum = Vector3.ZERO
		var cnt = 0
		for cr in crows:
			var b = cr["n"]
			if is_instance_valid(b):
				sum += b.global_position
				cnt += 1
				var bt = b.create_tween()
				bt.tween_property(b, "scale", Vector3.ONE * 0.01, 0.2)
				bt.tween_callback(b.queue_free)
		if cnt > 0:
			I.sac(pj, I.tuy_mesh(), I.KIZIL, sum / cnt, 40, 3.5, 1.6, 0.36, {"dus": 1.0, "r": 1.0 * s}))
	Sfx.play("genjutsu", tt.global_position, 1.2)


# ================================================================== 672 Magen: Kasegui
static func _halka_mesh() -> ArrayMesh:
	return I.cached("halka", func():
		var p = []
		for i in 17:
			var t = TAU * i / 16.0
			p.append(Vector3(cos(t) * 0.34, sin(t) * 0.5, 0.0))
		var r = []
		for i in 17:
			r.append(0.11)
		return I.boru(p, r, 6))


## Üç çift hayalî kazık bedenin içinden çaprazlama geçip sabitlenir; başları arasındaki zincirler önce sarkık, sonra hepsi
## aynı anda gerilir
static func magen_kasegui_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	I.nokta(pj, goz(c) + on(c) * 0.1, 0.18, I.KIZIL, 0.05, 0.35, 0.25, {"yildiz": 0.7})
	var tt = pj.tg(c, t, 22.0)
	if tt == null:
		return
	pj.busy(c, 0.5)
	var gm = pj._gen_power(c) * Eyes.genjutsu_land(c, tt, true)
	if gm <= 0.0:
		return
	var dur = 3.5 * gm
	pj.st(tt, "bind", dur)
	var s = bs(tt)
	var cen = tt.global_position
	var kd = I.yon2(I.kam(pj, cen))
	var sg = kd.cross(UP)
	I.leke(pj, pj.gp(cen), 1.4 * s, I.KIZIL, 0.4, dur)
	var bas = []   # kazık başları
	var kaz = []
	for k in 6:
		var cf = k / 2
		var q = -1.0 if k % 2 == 0 else 1.0
		# çapraz: her çiftin iki kazığı X çizer
		var yt = (sg * q + kd * [0.35, -0.55, 0.0][cf]).normalized()
		var dir = (-yt * 0.72 - UP * [0.75, 0.95, 0.60][cf]).normalized()
		var gec = cen + UP * [1.25, 0.95, 0.60][cf] * s + kd * [0.10, -0.10, 0.0][cf] * s
		var uc = gec + dir * 0.95 * s
		var ba = gec - dir * 1.55 * s
		bas.append(ba)
		pj.after(0.10 + k * 0.10, func():
			if not pj.live(tt):
				return
			var n = I.mi(I.cached("kazik", func(): return I.boru([Vector3(0, 0, 0), Vector3(0, 0.12, 0), Vector3(0, 0.55, 0), Vector3(0, 0.62, 0), Vector3(0, 1, 0)], [0.050, 0.040, 0.032, 0.030, 0.001], 4, 1.0, true)), I.mat("govde", I.KIZIL))
			I.koy(pj, n, ba - dir * 4.0)
			var L = 2.5 * s
			n.global_basis = Basis(Quaternion(UP, dir)) * Basis.from_scale(Vector3(L, L, L))
			n.set_instance_shader_parameter("parla", 0.7)
			kaz.append(n)
			var tw = n.create_tween()
			tw.tween_property(n, "global_position", ba, 0.09).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)
			tw.tween_callback(func():
				I.nokta(pj, gec, 0.55 * s, I.KIZIL, 0.02, 0.03, 0.16, {"yildiz": 1.0})
				I.sac(pj, I.kiymik_mesh(), I.KIZIL, uc, 7, 5.0, 0.4, 0.12 * s, {"uzun": 3.0, "dus": 5.0, "yon": dir})
				pj.shake(0.12)
				Sfx.play("throw_kunai", gec, 0.6))
			tw.tween_method(func(v: float): n.set_instance_shader_parameter("parla", v), 0.7, 0.0, 0.3))
	# zincirler: 0.78'de sarkık belirir, 1.05'te birden gerilir
	var gerg := [1.0]
	var NK = 15
	pj.after(0.74, func():
		if not pj.live(tt):
			return
		var gd = maxf(0.4, dur - 0.74)
		I.suru(pj, _halka_mesh(), I.KIZIL, NK * 3, gd, func(i: int, u: float) -> Array:
			var z = i / NK
			var a: Vector3 = bas[[0, 2, 4][z]]
			var b: Vector3 = bas[[3, 5, 1][z]]
			var el = u * gd
			var sark = 0.75 * s if el < 0.30 else 0.75 * s * maxf(0.0, 1.0 - (el - 0.30) / 0.05) + sin((el - 0.35) * 60.0) * 0.05 * exp(-(el - 0.35) * 9.0) * s
			var f = (i % NK + 0.5) / NK
			var p = a.lerp(b, f) - UP * sin(f * PI) * sark
			var p2 = a.lerp(b, f + 0.02) - UP * sin((f + 0.02) * PI) * sark
			var y = (p2 - p).normalized()
			var L = a.distance_to(b) / NK
			var ba = Basis(Quaternion(UP, y)) * Basis(UP, (i % 2) * PI * 0.5) * Basis.from_scale(Vector3(0.75, 1.25, 0.75) * L * (1.0 + sark * 0.12))
			return [Transform3D(ba, p), 0.35 + 0.5 * exp(-absf(el - 0.36) * 9.0), minf(1.0, el * 12.0) * (1.0 - smoothstep(0.94, 1.0, u))])
		pj.after(0.33, func():
			for b in bas:
				I.nokta(pj, b, 0.30 * s, I.KIZIL, 0.02, 0.04, 0.2, {"yildiz": 1.0})
			pj.shake(0.3)
			Sfx.play("chain", cen, 1.0)))
	var tt_kutu := [tt]
	pj.every(dur, 0.5, func(i, _k):
		var tt_can = VFX.canli(tt_kutu)
		if pj.live(tt_can) and is_instance_valid(c):
			pj.hit(c, tt_can.global_position + UP, 0.8, pj.inf(c, "magen_kasegui_no_jutsu", 0.12, {"knock": 0.0, "kind": "light"}))
			if i % 2 == 0 and tt_can.get("model"):
				tt_can.model.play("hit", 0.05, 0.8, true), func():
		for n in kaz:
			if is_instance_valid(n):
				I.son(n, 0.0, 0.35))
	if Game.world and tt == Game.player:
		Game.world.env.flash_tint(Color(0.35, 0.0, 0.05, 0.3), 1.2)
	Sfx.play("genjutsu", cen, 0.8)


# ================================================================== 681 Utakata
## Soluk bir leke hedefin bakışının yanından geçer; arkadaki görüntünün tek kenarı kayar; bozulunca kenarlar sessizce birleşir
static func utakata(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 16.0)
	pj.busy(c, 0.4)
	if tt == null:
		return
	var s = bs(tt)
	var f = on(tt)
	var sg = f.cross(UP)
	var e = goz(tt)
	var n = I.nokta(pj, e + f * 0.9 * s - sg * 0.9 * s, 0.34 * s, I.SIS, 0.12, 0.25, 0.25, {"a": 0.8})
	n.create_tween().tween_method(func(u: float): n.global_position = e + f * lerpf(0.9, -0.3, u) * s + sg * lerpf(-0.9, 0.55, u) * s + UP * sin(u * PI) * 0.1, 0.0, 1.0, 0.55)
	var d = I.dilim(pj, tt.global_position + UP * 1.35 * s - I.yon2(I.kam(pj, tt.global_position)) * 0.7 * s + I.yon2(I.kam(pj, tt.global_position)).cross(UP) * 0.75 * s, 0.72 * s, 1.7 * s, I.SIS, 1.0)
	d.set_instance_shader_parameter("cizgi", 0.0)
	var tw = d.create_tween()
	tw.tween_interval(0.28)
	tw.tween_method(func(v: float):
		d.set_instance_shader_parameter("kay", Vector2(0.05, -0.02) * v)
		d.set_instance_shader_parameter("cizgi", v), 0.0, 1.0, 0.10)
	tw.tween_interval(1.0)
	tw.tween_method(func(v: float):   # kenarlar sessizce birleşir
		d.set_instance_shader_parameter("kay", Vector2(0.05, -0.02) * v)
		d.set_instance_shader_parameter("cizgi", v), 1.0, 0.0, 0.7).set_trans(Tween.TRANS_SINE)
	tw.tween_callback(d.queue_free)
	pj.st(tt, "stun", 1.5)
	pj.st(tt, "slow", 3.0)
	Sfx.play("genjutsu", tt.global_position, 1.4)


# ================================================================== 682 Genjutsu Tsūshin
static func _sakak_yaylari(pj, w: Callable, sag: Vector3, kuc: float, dur: float) -> void:
	for q in [-1.0, 1.0]:
		yay(pj, dur, 0.06 * kuc, I.SES, w, sag, UP, func(u: float):
			var g = smoothstep(0.0, 0.35, u)
			var b = smoothstep(0.72, 1.0, u)   # sonda iki sivri uç ortaya çekilir
			var or_ = 0.0 if q > 0.0 else PI
			var ac = lerpf(0.75, 0.02, b)
			return [lerpf(0.62, 0.20, g) * kuc, or_ - ac, or_ + ac, smoothstep(0.0, 0.12, u) * (1.0 - smoothstep(0.93, 1.0, u))])


## Şakakta iki ince yay yaklaşır; aynı işaret alıcının yanında küçük yankı olur; sonda sivri uçlar ortaya çekilir
static func genjutsu_tsushin(pj, c: Node3D, t: Node3D) -> void:
	var d: Dictionary = Data.jutsu.get("genjutsu_tsushin", {})
	if d.is_empty():
		return
	var tier = int(d.get("tier", 2))
	var dur = 8.0 + tier * 2.0
	var al: Node3D = null
	var yk = 40.0
	for f in pj.get_tree().get_nodes_in_group("fighters"):
		if f != c and f is Node3D and f.get("team") == c.get("team") and pj.live(f):
			var u = f.global_position.distance_to(c.global_position)
			if u < yk:
				yk = u
				al = f
	if al == null:
		al = t
	var tur = int(dur / 3.0)
	for k in tur:
		pj.after(k * 3.0, func():
			if not pj.live(c):
				return
			var kd = I.yon2(I.kam(pj, c.global_position)).cross(UP)
			_sakak_yaylari(pj, yeri(c, goz(c).y - c.global_position.y), kd, 1.0, 1.1)
			pj.after(0.45, func():
				if al != null and is_instance_valid(al) and al.is_inside_tree():
					_sakak_yaylari(pj, yeri(al, goz(al).y - al.global_position.y), kd, 0.62, 0.9)))
	Buffs.add(String(d.get("id", "buff")), dur, {"speed": 1.1})
	if c is Player:
		Hud.msg("%s: %d sn" % [String(d.get("name", "")).split(" (")[0], int(dur)], Color(0.55, 0.75, 1.0))
	Sfx.play("seal", c.global_position, 0.8)


# ================================================================== 683 Genjutsu: Sharingan
## Hedefin gözünde büyücünün sureti küçülerek kaybolur; çevresindeki görüntü içe doğru bükülür
static func genjutsu_sharingan(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 22.0)
	if tt == null:
		return
	pj.busy(c, 0.5)
	I.nokta(pj, goz(c) + on(c) * 0.1, 0.20, I.KIZIL, 0.04, 0.3, 0.25, {"yildiz": 0.8})
	if Game.now() < float(tt.get_meta("sharingan_kacin", 0.0)):
		Combat.popup_text(tt.global_position + UP * 2.3, "Gözlerine bakmıyor", Color(0.8, 0.8, 0.8))
		return
	var gm = pj._gen_power(c) * Eyes.genjutsu_land(c, tt, true)
	if gm <= 0.0:
		return
	var dur = 3.0 * gm
	tt.set_meta("sharingan_kacin", Game.now() + dur + 9.0)
	pj.st(tt, "stun", dur)
	pj.st(tt, "fear", dur)
	var s = bs(tt)
	var e = goz(tt)
	var kd = I.kam(pj, e)
	# bükülen çevre: süre boyunca durur, yavaşça soluk alır
	var d = I.dilim(pj, tt.global_position + UP * 1.0 * s - kd * 0.4 * s, 2.5 * s, 2.0 * s, I.KIZIL)
	d.set_instance_shader_parameter("ton", 0.0)
	var tw = d.create_tween()
	tw.tween_method(func(v: float):
		d.set_instance_shader_parameter("buk", v * 0.55)
		d.set_instance_shader_parameter("ton", v * 0.35), 0.0, 1.0, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_method(func(v: float): d.set_instance_shader_parameter("buk", 0.55 + sin(v * 3.0) * 0.06), 0.0, dur, maxf(0.1, dur - 0.9))
	tw.tween_method(func(v: float):
		d.set_instance_shader_parameter("buk", v * 0.55)
		d.set_instance_shader_parameter("ton", v * 0.35), 1.0, 0.0, 0.45)
	tw.tween_callback(d.queue_free)
	# göz bebeği: koyu daire + daralan iris halkası; içinde büyücünün sureti küçülür
	var on_p = e + on(tt) * 0.35 * s
	var sgk = kd.cross(UP).normalized()
	var ust = sgk.cross(kd).normalized()
	I.nokta(pj, on_p, 0.55 * s, I.KIZIL, 0.10, 0.45, 0.25, {"koyu": 1.0})
	yay(pj, 0.95, 0.07 * s, I.KIZIL, func(): return on_p + kd * 0.05, sgk, ust, func(u: float): return [lerpf(0.62, 0.05, smoothstep(0.15, 0.95, u)) * s, u * 2.0, u * 2.0 + TAU, smoothstep(0.0, 0.1, u)], {"incel": 0.0})
	var ky = I.kopya(pj, c, I.KIZIL, {"govde": 0.9, "kenar": 1.0})
	ky.look_at_from_position(on_p, on_p + Vector3(kd.x, 0, kd.z), UP)
	var ort = I.boy(c) * 0.5
	var fx = ky.global_basis
	ky.create_tween().tween_method(func(u: float):
		var o = lerpf(0.42, 0.015, u * u * (3.0 - 2.0 * u)) * s
		ky.global_transform = Transform3D(fx * Basis.from_scale(Vector3.ONE * o), on_p + kd * 0.12 - UP * ort * o)
		I.kop(ky, "taban", ky.global_position)
		I.kop(ky, "boy", 1.8 * o), 0.0, 1.0, 0.85)
	I.sil(ky, 0.88)
	pj.hit(c, tt.global_position + UP, 0.8, pj.inf(c, "genjutsu_sharingan", 0.35, {"knock": 0.0, "dir": Vector3.ZERO}))
	if tt is Player:
		perde(pj, renk(I.KIZIL[1], 0.6), minf(dur, 2.0), 0.7)
	Sfx.play("genjutsu", tt.global_position)


# ================================================================== 684 Uchi Naru Sakura
## Koyu ikinci duruş omuzun arkasından yükselir, bedeni saran yanılsama çizgilerini dışa kırar, iki duruş aynı bedende birleşir
static func uchi_naru_sakura(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.4)
	if c.has_method("clear_status"):
		c.clear_status()
	elif c.get("status") is Dictionary:
		for k in ["stun", "bind", "slow"]:
			c.status.erase(k)
	if c is Player:
		Buffs.add("uchi_naru", 6.0, {"_name": "İç Ses", "_desc": "genjutsu kırıldı; kısa süre etkilenmezsin"})
	var f = on(c)
	var sg = f.cross(UP)
	var ky = I.kopya(pj, c, IC_SES, {"govde": 0.94, "kenar": 0.9, "alt": 0.35})
	var p0 = c.global_position
	var tw = ky.create_tween()
	tw.tween_method(func(u: float):
		if is_instance_valid(c):
			p0 = c.global_position
		ky.global_position = p0 - f * 0.42 * u + sg * 0.34 * u + UP * 0.42 * u
		I.kop(ky, "taban", ky.global_position), 0.0, 1.0, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(0.16)
	tw.tween_method(func(u: float):
		if is_instance_valid(c):
			p0 = c.global_position
		ky.global_position = p0 + (-f * 0.42 + sg * 0.34 + UP * 0.42) * (1.0 - u)
		I.kop(ky, "alt", 0.35 * (1.0 - u))
		I.kop(ky, "taban", ky.global_position), 0.0, 1.0, 0.24).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	tw.tween_method(func(v: float): I.kop(ky, "fade", v), 1.0, 0.0, 0.18)
	tw.tween_callback(ky.queue_free)
	var orta = p0 + UP * 1.0
	for k in 6:   # bedeni saran yanılsama çizgileri: eğik halkalar, 0.3 sn'de kırılır
		var ek = Basis(Vector3(sin(k * 1.9), 0.25, cos(k * 1.9)).normalized(), 0.5 + k * 0.23)
		yay(pj, 0.32, 0.055, I.KIRAZ, func(): return orta + UP * (k - 2.5) * 0.24, ek * Vector3.RIGHT, ek * Vector3.BACK, func(u: float): return [0.62 + 0.03 * sin(u * 40.0 + k) + maxf(0.0, u - 0.8) * 0.8, k * 1.0, k * 1.0 + 4.6, minf(1.0, u * 6.0)], {"incel": 0.6})
	pj.after(0.30, func():
		I.sac(pj, I.kiymik_mesh(), I.KIRAZ, orta, 34, 9.0, 0.55, 0.13, {"uzun": 3.4, "dus": 1.5, "r": 0.6})
		I.nokta(pj, orta, 1.5, I.KIRAZ, 0.03, 0.04, 0.25, {"a": 0.8}))
	pj.after(0.62, func(): I.nokta(pj, orta + UP * 0.6, 0.5, I.KIRAZ, 0.03, 0.03, 0.2, {"yildiz": 1.0}))
	if c is Player:
		perde(pj, Color(1.0, 0.5, 0.72, 0.45), 0.6, 0.6)
	Combat.popup_text(c.global_position + UP * 2.6, "KAI!!", Color(1, 0.55, 0.75))
	Sfx.play("seal", c.global_position, 1.4)


# ================================================================== 701 Magen: Nijū Kokoni Arazu
static func _catlak(pj, p: Vector3, r: float, sn: float, bekle: float) -> void:
	var kd = I.kam(pj, p)
	var sg = kd.cross(UP).normalized()
	var ust = sg.cross(kd).normalized()
	for k in 7:
		var a = TAU * k / 7.0 + randf_range(-0.25, 0.25)
		var P = [p + kd * 0.05]
		var yn = (sg * cos(a) + ust * sin(a))
		var dk = kd.cross(yn)
		for i in 4:
			P.append(p + kd * 0.05 + yn * r * (i + 1) / 4.0 * randf_range(0.85, 1.1) + dk * randf_range(-0.14, 0.14) * r)
		pj.after(bekle, func():
			I.serit(pj, sn, 0.045 * r, I.SIS, func(u: float) -> Array:
				var g = clampf(u * sn / 0.18, 0.0, 1.0) * 4.0
				var o = []
				for i in 5:
					if i <= g:
						o.append(P[i])
					elif i - 1 < g:
						o.append(P[i - 1].lerp(P[i], g - (i - 1)))
				return o, {"incel": 0.5, "sa": func(u, s): return (1.0 - s * 0.5) * (1.0 - smoothstep(0.8, 1.0, u))}))


## Önce ilk görüntü belirir ve çatlar; dökülünce altından biraz kaymış ikinci çevre görünür
static func magen_niju_kokoni_arazu_no_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	var fd: Vector3 = c.face_dir()
	for side in [-1.0, 1.0]:
		var p = c.global_position + c.global_transform.basis.x * side * 3.0
		var m = pj.gp(p) + UP * 1.4
		var alt = I.dilim(pj, m - I.kam(pj, m) * 0.25, 1.9, 1.7, I.SIS)   # alttaki ikinci çevre: kaymış
		alt.set_instance_shader_parameter("kay", Vector2(-0.06 * side, 0.025))
		alt.set_instance_shader_parameter("ton", 0.22)
		alt.set_instance_shader_parameter("cizgi", 0.35)
		alt.set_instance_shader_parameter("fade", 0.0)
		var ust = I.dilim(pj, m, 1.8, 1.6, I.SIS)   # üstteki ilk görüntü: hafif kaymış
		ust.set_instance_shader_parameter("kay", Vector2(0.03 * side, 0.0))
		ust.set_instance_shader_parameter("ton", 0.45)
		ust.set_instance_shader_parameter("cizgi", 0.6)
		var tu = ust.create_tween()
		tu.tween_method(func(v: float): ust.set_instance_shader_parameter("fade", v), 0.0, 1.0, 0.25)
		tu.tween_interval(0.42)
		tu.tween_callback(func():
			alt.set_instance_shader_parameter("fade", 1.0)
			I.sac(pj, I.kiymik_mesh(), I.SIS, m, 22, 4.5, 0.8, 0.34, {"dus": 7.0, "r": 1.1}))
		tu.tween_method(func(v: float): ust.set_instance_shader_parameter("fade", v), 1.0, 0.0, 0.10)
		tu.tween_callback(ust.queue_free)
		I.son(alt, 3.7, 0.5)
		_catlak(pj, m, 1.45, 0.45, 0.28)
		pj.decoy(c, p, 4.0, func(q: Vector3):
			I.sac(pj, I.kiymik_mesh(), I.SIS, q + UP, 20, 5.0, 0.7, 0.24, {"dus": 6.0, "r": 0.4})
			I.nokta(pj, q + UP, 1.1, I.SIS, 0.03, 0.04, 0.3, {"a": 0.7})
			if not is_instance_valid(c):
				return
			for e in pj.enemies_near(c, q, 5.0):
				pj.st(e, "stun", 2.0))
	for e in pj.enemies_near(c, c.global_position, 20.0):
		if e.has_method("lose_target"):
			e.lose_target(1.0)
	Sfx.play("genjutsu", c.global_position, 1.0)


# ================================================================== 702 Magen: Jigoku Kōka
## Uzak gölgeler uzar; hedefin iki yanındaki direkler içe eğilir ama aradan geçilecek yer açık kalır; sonda yakından uzağa çözülür
static func magen_jigoku_koka_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 0.6)
	pj.anim(c, "cast", 1.2)
	if tt == null:
		return
	var s = bs(tt)
	var at = pj.gp(tt.global_position)
	var yol = I.yon2(tt.global_position - c.global_position)
	var sg = yol.cross(UP)
	var D = 3.5
	for i in 4:   # geçit: dört çift direk, büyücüden uzağa
		for q in [-1.0, 1.0]:
			var p = pj.gp(at + yol * (i * 2.1 - 1.6) * s + sg * q * 1.9 * s)
			var h = (3.4 + 0.5 * i) * s
			var n = I.mi(I.cached("direk", func(): return I.boru([Vector3(0, -0.05, 0), Vector3(0, 0.05, 0), Vector3(0, 0.5, 0), Vector3(0, 0.93, 0), Vector3(0, 1.0, 0)], [0.070, 0.050, 0.040, 0.036, 0.004], 4, 1.0, true)), I.mat("govde", I.KABUS))
			I.koy(pj, n, p)
			n.scale = Vector3.ONE * h
			n.set_instance_shader_parameter("boy", 1.0)
			I.git(n, "bas", 0.0, 1.0, 0.35, i * 0.05).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
			var eg = -sg * q * 0.50
			var bir = D - 0.9 + i * 0.22   # yakından uzağa bırakılır
			var tw = n.create_tween()
			tw.tween_interval(0.35 + i * 0.05)
			tw.tween_method(func(v: float): n.set_instance_shader_parameter("egil", eg * v), 0.0, 1.0, 0.75).set_trans(Tween.TRANS_SINE)
			tw.tween_interval(maxf(0.01, bir - 1.1 - i * 0.05))
			tw.tween_method(func(v: float): n.set_instance_shader_parameter("egil", eg * v), 1.0, 0.0, 0.18)
			tw.tween_method(func(v: float): n.set_instance_shader_parameter("bas", v), 1.0, 0.0, 0.22)
			tw.tween_callback(n.queue_free)
			# uzayan gölge: direğin dibinden hedefe
			var uc = at + yol * (i - 1.0) * 0.25 * s
			I.yer_golge(pj, func(): return p, func(): return uc, bir + 0.35, 0.34 * s, I.KABUS, 1.3, 0.3)
	I.leke(pj, at, 1.3 * s, I.KABUS, 1.0, D)
	I.nokta(pj, at + UP * 0.25, 1.6 * s, I.KABUS, 0.8, 1.8, 0.7, {"a": 0.55})
	pj.st(tt, "stun", 3.5)
	if tt is Player:
		perde(pj, renk(I.KABUS[1], 0.7), 3.0, 0.8)
	Combat.popup_text(tt.global_position + UP * 2.4, "Kâbus!", Color(1, 0.5, 0.2))
	Sfx.play("genjutsu", tt.global_position, 0.6)


# ================================================================== 703 Genjutsu Shibari
## Ayak gölgesinden iki koyu bant yükselir, bilek ve dirsekte kilitlenir; bitince gevşeyip gölgeye döner
static func genjutsu_shibari(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 0.6)
	pj.anim(c, "cast", 1.2)
	if tt == null:
		return
	var s = bs(tt)
	var at = pj.gp(tt.global_position)
	var D = 3.0
	I.leke(pj, at, 1.15 * s, I.BAG, 0.25, D + 0.25)
	for q in 2:
		var isr = 1.0 if q == 0 else -1.0
		var sg = on(tt).cross(UP) * isr
		var bil = eklem(tt, 5 + q)
		var dir = eklem(tt, q)
		var P = [at - UP * 0.1 + sg * 0.55 * s]
		for i in 5:   # bacak boyunca sarmal
			var a = i * 1.15
			P.append(at + UP * (0.12 + i * 0.14) * s + (sg * cos(a) + on(tt) * sin(a)) * lerpf(0.52, 0.40, i / 4.0) * s)
		var R = [0.05]
		for hal in [[bil, 0.115], [dir, 0.125]]:
			for i in 8:   # eklemde tam halka
				var a = i * TAU / 7.0
				P.append(hal[0] + (sg * cos(a) + on(tt) * sin(a)) * hal[1] * s + UP * (i - 3.5) * 0.012 * s)
		P.append(dir + UP * 0.16 * s + sg * 0.16 * s)
		R = []
		for i in P.size():
			R.append((0.062 if i < P.size() - 2 else 0.012) * s)
		var n = I.kol(pj, P, R, I.BAG, 0.55, 0.05 + q * 0.08, {"yas": 0.32})
		I.cek(n, D - 0.35, 0.5)
		for w in [[bil, 0.42], [dir, 0.56]]:   # kilit anı
			pj.after(float(w[1]) + q * 0.08, func(): I.nokta(pj, w[0], 0.26 * s, I.BAG, 0.02, 0.04, 0.2, {"yildiz": 0.8}))
	pj.st(tt, "stun", 3.0)
	Combat.popup_text(tt.global_position + UP * 2.4, "Genjutsu!", Color(0.72, 0.64, 0.92))
	Sfx.play("genjutsu", tt.global_position, 0.8)


# ================================================================== 704 Genjutsu: Suzune Bunshin
## Zilin her salınım sonunda kırık küçük yay; her yankıda kopyaların kaymış dış çizgileri biraz daha hizalanır; kopya bitince
## dış çizgi bir vuruş geriden söner
static func genjutsu_suzune_bunshin(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 0.6)
	pj.anim(c, "cast", 1.2)
	Sfx.play("seal", c.global_position, 2.0)
	LazyFx.g("GenjutsuFXA")._bell(pj, c)
	for k in 4:
		pj.after(k * 0.12, func():
			if not pj.live(c):
				return
			var q = 1.0 if k % 2 == 0 else -1.0
			var kd = I.kam(pj, c.global_position + UP)
			var sg = kd.cross(UP).normalized()
			for j in 2:   # kırık yay: iki parça
				yay(pj, 0.28, 0.03, I.ANI, func(): return pj.hand_pos(c, true) - UP * 0.12 if is_instance_valid(c) else Vector3.ZERO, sg * q, UP, func(u: float): return [0.20 + j * 0.02 + u * 0.16, -0.65 + j * 0.62, -0.15 + j * 0.62, 1.0 - u * u]))
	if tt == null:
		return
	var ana = I.kopya(pj, c, I.ANI, {"govde": 0.0, "kenar": 0.0})
	for k in 6:
		var a = TAU * k / 6.0
		var at = tt.global_position + Vector3(cos(a), 0, sin(a)) * 2.6
		pj.decoy(c, at, 3.0)
		var yn = Vector3(-sin(a), 0, cos(a))
		var g = pj.gp(at)
		var dc = I.cogalt(pj, ana, g + yn * 0.55, I.ANI, {"govde": 0.10, "kenar": 1.0})
		var tw = dc.create_tween()
		for j in 4:   # her yankıda bir adım hizalanır
			tw.tween_interval(0.07)
			tw.tween_method(func(v: float):
				dc.global_position = g + yn * v
				I.kop(dc, "taban", dc.global_position), 0.55 - j * 0.14, 0.55 - (j + 1) * 0.1375, 0.05)
		tw.tween_method(func(v: float): I.kop(dc, "fade", v), 1.0, 0.0, 0.25)
		tw.tween_interval(3.0 - 0.73)
		tw.tween_callback(func():
			dc.global_position = g
			I.kop(dc, "govde", 0.0)
			I.kop(dc, "fade", 1.0))
		tw.tween_interval(0.14)   # bir vuruş geride kalan dış çizgi
		tw.tween_method(func(v: float): I.kop(dc, "fade", v), 1.0, 0.0, 0.2)
		tw.tween_callback(dc.queue_free)
	ana.queue_free()
	pj.st(tt, "stun", 2.2)
	Combat.popup_text(tt.global_position + UP * 2.4, "Çın çın...", Color(1, 0.88, 0.45))


# ================================================================== 705 Sōsai no Ne
## Karşı yönlerden gelen ince ses yayları aynı eğride buluşur; kesiştikleri yerde boş bir dilim kalır; iki uç hızla kısalır
static func sosai_no_ne(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.5)
	pj.anim(c, "cast", 1.4)
	var o = c.global_position + UP * 1.3
	var f = on(c)
	var sg = f.cross(UP)
	for k in 5:
		pj.after(k * 0.08, func():
			var R = 1.6 + k * 1.1
			for q in [-1.0, 1.0]:
				yay(pj, 0.62, 0.13, I.SES, func(): return o, f, sg * q, func(u: float):
					var bas = lerpf(2.7, 0.20, smoothstep(0.0, 0.42, u))   # iki yandan öne, dilime kadar
					var kuy = lerpf(2.7, 0.20, smoothstep(0.34, 0.95, u))
					return [R, kuy, bas, 1.0 - smoothstep(0.9, 1.0, u)], {"incel": 0.75}))
	for p in pj.get_tree().get_nodes_in_group("projectiles"):
		if p.get("shooter") != c and p.global_position.distance_to(c.global_position) < 10.0:
			var pk = p.global_position
			var kd = I.kam(pj, pk)
			for q in [0.0, PI]:
				yay(pj, 0.3, 0.05, I.SES, func(): return pk, kd.cross(UP).normalized(), UP, func(u: float): return [0.5, q - 1.2 * (1.0 - u), q + 1.2 * (1.0 - u), 1.0])
			I.nokta(pj, pk, 0.5, I.SES, 0.02, 0.05, 0.15, {"koyu": 1.0})
			p.queue_free()
	for e in pj.enemies_near(c, c.global_position, 6.0):
		pj.st(e, "stun", 0.8)
	Sfx.play("genjutsu", c.global_position, 2.0)


# ================================================================== 706 Jigyaku no Jutsu
static func _cerceve(pj, mrk: Vector3, ax: Vector3, ay: Vector3, dur: float, fn: Callable) -> void:
	I.serit(pj, dur, 0.05, I.ANI, func(u: float) -> Array:
		var w = fn.call(u)   # [yarı en, yarı boy, saydamlık, öteleme]
		if w[2] < 0.01:
			return []
		var o = []
		var k = [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1), Vector2(-1, -1)]
		for i in 4:
			for j in 6:
				var q = k[i].lerp(k[i + 1], j / 6.0)
				o.append(mrk + w[3] + ax * q.x * w[0] + ay * q.y * w[1])
		o.append(mrk + w[3] - ax * w[0] - ay * w[1])
		return o, {"incel": 0.0, "sa": func(u, _s): return fn.call(u)[2]})


## Kurbanın çevresinde üst üste ince çerçeveler; eski duruşları soluk katmanlar hâlinde geriye akar; son çerçeve göz hizasında kapanır
static func jigyaku_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 16.0)
	pj.busy(c, 0.6)
	pj.anim(c, "cast", 1.2)
	if tt == null:
		return
	var s = bs(tt)
	var at = tt.global_position
	var mrk = at + UP * 0.98 * s
	var kd = I.yon2(I.kam(pj, at))
	var ax = kd.cross(UP)
	var D = 4.0
	for k in 6:   # üst üste, her biri biraz daha geride ve yana kaymış
		var ot = ax * (k * 0.34) * s - kd * (k * 0.42) * s + UP * k * 0.03 * s
		var gec = k * 0.10
		var son = k == 0
		_cerceve(pj, mrk, ax, UP, D + (0.35 if son else 0.0), func(u: float) -> Array:
			var el = u * (D + (0.35 if son else 0.0))
			var a = smoothstep(gec, gec + 0.2, el)
			var bit = D - 0.55 - (k - 1) * 0.42
			if son:   # son çerçeve göz çizgisine kapanır
				var kp = smoothstep(D - 0.35, D + 0.1, el)
				return [0.62 * s, lerpf(1.08, 0.004, kp) * s, a * (1.0 - smoothstep(D + 0.15, D + 0.35, el)), UP * (goz(tt).y - mrk.y if is_instance_valid(tt) and tt.is_inside_tree() else 0.6) * kp]
			return [0.62 * s, 1.08 * s, a * 0.8 * (1.0 - smoothstep(bit, bit + 0.35, el)), ot * (1.0 - smoothstep(bit - 0.2, bit + 0.35, el))])
	var ana = I.kopya(pj, tt, I.ANI, {"govde": 0.0, "kenar": 0.0})
	for k in range(1, 6):
		var ot = ax * (k * 0.34) * s - kd * (k * 0.42) * s
		var ky = I.cogalt(pj, ana, at, I.ANI, {"govde": 0.55 - k * 0.07, "kenar": 0.45 - k * 0.05, "fade": 0.0})
		ky.rotate_y([0.0, 0.5, -0.6, 0.9, -1.0, 1.4][k])   # eski duruş: başka yöne bakan beden
		var bit = D - 0.55 - (k - 1) * 0.42
		var tw = ky.create_tween()
		tw.tween_interval(k * 0.10)
		tw.tween_method(func(u: float):   # bedenden kopup geriye akar
			ky.global_position = at + ot * u
			I.kop(ky, "taban", ky.global_position)
			I.kop(ky, "fade", minf(1.0, u * 2.0)), 0.0, 1.0, 0.7).set_trans(Tween.TRANS_SINE)
		tw.tween_interval(maxf(0.01, bit - 0.7 - k * 0.10))
		tw.tween_method(func(u: float):   # sonra yeniden bedene döner
			ky.global_position = at + ot * u
			I.kop(ky, "taban", ky.global_position)
			I.kop(ky, "fade", u), 1.0, 0.0, 0.35)
		tw.tween_callback(ky.queue_free)
	ana.queue_free()
	pj.st(tt, "stun", 4.0)
	if tt is Player:
		perde(pj, renk(I.ANI[1], 0.6), 3.4, 0.7)
	Combat.popup_text(tt.global_position + UP * 2.6, "Anılarda kayboldu...", Color(0.94, 0.88, 0.72))
	Sfx.play("genjutsu", tt.global_position, 0.9)


# ================================================================== GÖLGE TEKNİKLERİ (689-694, 699)
static func gidis(pj, c: Node3D, e: Node3D, dur: float, en := 0.55, kiv := 0.05) -> MeshInstance3D:
	return I.yer_golge(pj, yeri(c), yeri(e), dur, en, I.GOLGE, 0.38, 0.45, kiv * (1.0 if randf() < 0.5 else -1.0), 0.05)


## Yerden kalkıp a noktasına uzanan kol + ucunda el. y: parmak yönü, z: avuç yönü. Dönen: [kol, el]
static func _kol_el(pj, P: Array, r: float, y: Vector3, z: Vector3, olcek: float, sn: float, bekle: float) -> Array:
	var R = []
	for i in P.size():
		R.append(lerpf(r * 1.7, r, pow(float(i) / (P.size() - 1), 0.6)))
	var n = I.kol(pj, P, R, I.GOLGE, sn, bekle)
	var h = I.el(I.GOLGE, olcek)
	I.koy(pj, h, P[P.size() - 1])
	var yy = y.normalized()
	var zz = (z - yy * z.dot(yy)).normalized()
	h.global_basis = Basis(yy.cross(zz), yy, zz) * Basis.from_scale(Vector3.ONE * olcek)
	var son = h.global_basis
	h.visible = false
	var tw = h.create_tween()
	tw.tween_interval(bekle + sn * 0.62)
	tw.tween_callback(func(): h.visible = true)
	tw.tween_method(func(v: float): h.global_basis = son * Basis.from_scale(Vector3.ONE * v), 0.2, 1.0, 0.14)
	return [n, h]


## 689 Kagezukami: yerdeki lekeyi bileğinden kaldır; uzun parmaklar omuzun üstünden kapanır
static func kagezukami_no_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	var list = pj.enemies_near(c, c.global_position, minf(20.0, Jutsu.shadow_reach()))
	list.sort_custom(func(a, b): return a.global_position.distance_to(c.global_position) < b.global_position.distance_to(c.global_position))
	for e in list.slice(0, 3):
		var s = bs(e)
		var D = 4.0
		gidis(pj, c, e, D)
		I.leke(pj, pj.gp(e.global_position), 1.25 * s, I.GOLGE, 0.45, D)
		pj.st(e, "bind", D)
		pj.after(0.40, func():
			if not pj.live(e):
				return
			var f = on(e)
			var sg = f.cross(UP)
			var g = pj.gp(e.global_position)
			var H = I.boy(e)
			var eller = []
			for q in [1.0, -1.0]:
				var om = g + UP * H * 0.80 + sg * q * 0.17 * H * 0.55
				var tb = g + sg * q * 0.85 * s - f * 0.45 * s
				# leke bileğinden kalkar: önce dik yükselir, sonra omuzun üstünden aşağı bükülür
				var P = [tb - UP * 0.08, tb + UP * 0.45 * s, tb + UP * 1.15 * s - f * 0.05, om + sg * q * 0.34 * s + UP * 0.42 * s - f * 0.22 * s, om + UP * 0.16 * s - f * 0.14 * s + sg * q * 0.05]
				var z = _kol_el(pj, P, 0.045 * s, f * 0.80 - UP * 0.50 - sg * q * 0.10, -UP * 0.75 - f * 0.4, 1.45 * s, 0.38, 0.0 if q > 0 else 0.10)
				eller.append(z)
				I.cek(z[0], D - 0.95, 0.45)
				var tw = z[1].create_tween()
				tw.tween_interval(0.36 + (0.0 if q > 0 else 0.10))
				tw.tween_method(func(v: float): I.el_kapa(z[1], v), -0.15, 0.62, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
				for i in 5:   # her sıkışta parmaklar bir daha kapanır
					tw.tween_interval(0.18)
					tw.tween_method(func(v: float): I.el_kapa(z[1], v), 0.62, 0.80, 0.08)
					tw.tween_method(func(v: float): I.el_kapa(z[1], v), 0.80, 0.62, 0.20)
				tw.tween_callback(func(): I.son(z[1], 0.0, 0.18))
			Sfx.play("seal", g, 0.5, 0.5))
		var e_kutu := [e]
		pj.every(D, 0.5, func(_i, _k):
			var ec = VFX.canli(e_kutu)
			if pj.live(ec) and is_instance_valid(c):
				pj.hit(c, ec.global_position + UP * ec.height * 0.8, 0.8, pj.inf(c, "kagezukami_no_jutsu", 0.22, {"knock": 0.0, "launch": 0.0, "kind": "light"})))
	Sfx.play("genjutsu", c.global_position, 0.45)


## 690 Kageyose: ince eller nesnelerin altından kıvrılıp ağırlık merkezinden tutar; önce nesne gelir, gölge kuyruğu arkadan katlanır
static func kageyose_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var center = pj.gp(Jutsu._aim_ground(c, t, 10.0, 22.0))
	var DL = LazyFx.g("DojutsuLib")
	I.leke(pj, center, 3.0, I.GOLGE, 1.5, 2.6, 0.5)
	for k in 8:
		var a = k * TAU / 8.0 + randf_range(-0.2, 0.2)
		var yn = Vector3(cos(a), 0, sin(a))
		var r0 = randf_range(8.0, 10.0)
		var gec = randf_range(0.0, 0.18)
		# sürüklenen taş + altındaki iki ince el
		var ks = Node3D.new()
		I.koy(pj, ks, pj.gp(center + yn * r0))
		var tas = DL.rock(randf_range(0.30, 0.55), Color(0.42, 0.38, 0.36), k)
		ks.add_child(tas)
		tas.position = UP * 0.34
		for q in [-1.0, 1.0]:
			var h = I.el(I.GOLGE, 1.5)
			ks.add_child(h)
			h.position = UP * 0.06 + yn.cross(UP) * q * 0.16 + yn * 0.18
			var yy = (-yn * 0.8 - yn.cross(UP) * q * 0.2 + UP * 0.12).normalized()
			var zz = (UP - yy * UP.dot(yy)).normalized()
			h.basis = Basis(yy.cross(zz), yy, zz) * Basis.from_scale(Vector3.ONE * 1.5)
			var ht = h.create_tween()
			ht.tween_method(func(v: float): I.el_kapa(h, v), -0.2, 0.55, 0.32)
		var don = randf_range(-2.0, 2.0)
		var kon := [r0]
		var tw = ks.create_tween()
		tw.tween_interval(0.30 + gec)
		tw.tween_method(func(u: float):
			kon[0] = lerpf(r0, 0.8 + (k % 3) * 0.5, u)
			ks.global_position = pj.gp(center + yn * kon[0]) + UP * sin(u * PI) * 0.35
			tas.rotation.y = don * u, 0.0, 1.0, 1.25 - gec).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
		tw.tween_interval(0.55)
		tw.tween_property(ks, "scale", Vector3.ONE * 0.02, 0.3)
		tw.tween_callback(ks.queue_free)
		# kuyruk: nesnenin arkasında, geç gelir ve katlanır
		var kuy := [r0 + 2.2]
		var son_ := [0.0]
		I.serit(pj, 2.1, 0.50, I.GOLGE, func(u: float) -> Array:
			var ge = clampf((u * 2.1 - 0.62 - gec) / 1.25, 0.0, 1.0)
			kuy[0] = lerpf(r0 + 2.2, 0.9, ge * ge)
			var L = kuy[0] - kon[0]
			if L < 0.15:
				return []
			var kat = smoothstep(0.35, 1.0, ge)
			var o = []
			for i in 25:
				var q = i / 24.0
				var p = center + yn * (kon[0] + L * q) + yn.cross(UP) * sin(q * TAU * 2.0) * kat * 0.55
				p.y = Game.jutsu_floor_at(p).y + 0.07
				o.append(p)
			return o, {"mod": 1.0, "yer": true, "sa": func(u, _s): return minf(1.0, u * 9.0)})
	var tut := {}
	pj.every(1.6, 1.0 / 30.0, func(_i, _k):
		if not is_instance_valid(c):
			return
		for e in pj.enemies_near(c, center, 11.0):
			var v = center - e.global_position
			v.y = 0
			if not tut.has(e.get_instance_id()):   # kişinin altından kıvrılan iki el
				tut[e.get_instance_id()] = true
				var s = bs(e)
				var yn = I.yon2(-v)
				for q in [-1.0, 1.0]:
					var P = [Vector3(0, -0.05, 0) + yn * 0.7 * s, yn * 0.55 * s + UP * 0.12 * s + yn.cross(UP) * q * 0.2 * s, yn * 0.42 * s + UP * 0.55 * s + yn.cross(UP) * q * 0.30 * s, yn * 0.10 * s + UP * 0.86 * s + yn.cross(UP) * q * 0.34 * s]
					var kk = I.mi(I.boru(P, [0.09 * s, 0.06 * s, 0.05 * s, 0.045 * s]), I.mat("govde", I.GOLGE))
					e.add_child(kk)
					kk.global_transform = Transform3D(Basis.IDENTITY, e.global_position)
					I.git(kk, "bas", 0.0, 1.0, 0.3)
					var h = I.el(I.GOLGE, 1.5 * s)
					e.add_child(h)
					var yy = (-yn * 0.9 - yn.cross(UP) * q * 0.35).normalized()
					var zz = (-yn.cross(UP) * q - yy * (-yn.cross(UP) * q).dot(yy)).normalized()
					h.global_transform = Transform3D(Basis(yy.cross(zz), yy, zz) * Basis.from_scale(Vector3.ONE * 1.5 * s), e.global_position + P[3])
					h.create_tween().tween_method(func(x: float): I.el_kapa(h, x), -0.2, 0.7, 0.4)
					I.son(kk, 3.6, 0.35)
					I.son(h, 3.6, 0.35)
			if v.length() > 0.8:
				e.global_position = pj.gp(e.global_position + v.normalized() * minf(v.length(), 0.28)), func():
		if not is_instance_valid(c):
			return
		for e in pj.enemies_near(c, center, 3.0):
			pj.st(e, "bind", 3.0)
			pj.hit(c, e.global_position + UP, 1.0, pj.inf(c, "kageyose_no_jutsu", 1.2, {"knock": 0.0, "launch": 0.0, "kind": "light"})))
	Sfx.play("genjutsu", center, 0.4)


static func _yildiz_mesh() -> ArrayMesh:
	return I.cached("shuriken", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		st.set_custom_format(0, SurfaceTool.CUSTOM_RGB_FLOAT)
		for k in 4:
			var B = Basis(UP, k * PI * 0.5)
			var uc = B * Vector3(0.50, 0, 0.06)
			var a = B * Vector3(0.13, 0, -0.13)
			var b = B * Vector3(0.13, 0, 0.13)
			for y in [1.0, -1.0]:
				var or_ = Vector3(0, 0.035 * y, 0)
				var sr = B * Vector3(0.20, 0.030 * y, 0.01)
				for u in [[or_, a, sr], [a, uc, sr], [sr, uc, b], [or_, sr, b]]:
					var v = u if y < 0.0 else [u[0], u[2], u[1]]
					var n = (v[2] - v[0]).cross(v[1] - v[0]).normalized()
					for w in v:
						st.set_normal(n)
						st.set_uv(Vector2(0.5, 0.5))
						st.set_custom(0, Color(w.x, w.y, w.z))
						st.add_vertex(w)
		return st.commit())


## 691 Kagemane Shuriken: dönen madenin yerdeki gölgesi bıçaktan uzun; saplanınca gölge yere kilitlenir
static func kagemane_shuriken_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 30.0)
	var el = Jutsu._hand(c)
	var d = (tt.global_position + UP - el).normalized() if tt else Jutsu._aim(c, t)
	var yil = Node3D.new()
	yil.add_child(I.mi(_yildiz_mesh(), I.mat("govde", [Color("262538"), Color("6C7086"), Color("D9DCE8")])))
	var yn = I.yon2(d)
	var iz = I.leke(pj, pj.gp(el), 0.34, I.GOLGE, 0.08, 2.4, 0.3)
	iz.rotation.y = atan2(yn.x, yn.z)
	iz.scale = Vector3(0.34, 1, 1.35)   # bıçaktan uzun
	var ik := [iz]
	var pr = pj.shot(c, el, d, 38.0, yil, pj.inf(c, "kagemane_shuriken_no_jutsu", 0.6), tt, false, 1.6, func(pos, target):
		var z = VFX.canli(ik)
		var var_ = target != null and is_instance_valid(target)
		var g = pj.gp(target.global_position if var_ else pos)
		if z != null:   # gölge yere kilitlenir: kısalıp genişler
			z.global_position = g + UP * 0.06
			z.create_tween().tween_property(z, "scale", Vector3(0.95, 1, 0.95), 0.08).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		var ks = I.kol(pj, [g - yn * 0.55 - UP * 0.05, g - yn * 0.45 + UP * 0.5, g - yn * 0.05 + UP * 0.32, g + yn * 0.12 - UP * 0.05], [0.05, 0.045, 0.03, 0.004], I.GOLGE, 0.12, 0.0, {"yas": 0.4, "koseli": true, "yan": 4})
		I.cek(ks, 2.6 if var_ else 0.5, 0.35)
		I.nokta(pj, g + UP * 0.12, 0.5, I.GOLGE, 0.02, 0.03, 0.2, {"yildiz": 1.0})
		if pj.live(target):
			gidis(pj, c, target, 3.0, 0.5)
			pj.st(target, "bind", 3.0)
			Sfx.play("seal", g, 1.6, 0.5)
			Combat.popup_text(target.global_position + UP * 2.4, "Gölge bağlandı!", Color(0.65, 0.6, 0.85)))
	pr.spin = Vector3(0, 25.0, 0)
	pr.on_tick = func(p: Node3D, _dt: float) -> void:
		var z = VFX.canli(ik)
		if z != null and is_instance_valid(p):
			z.global_position = pj.gp(p.global_position) + UP * 0.06
	Sfx.play("throw_kunai", c.global_position)


static func _igne_mesh() -> ArrayMesh:   # yassı taban -> elmas kesitli uç
	return I.cached("golge_igne", func(): return I.boru([Vector3.ZERO, Vector3(0, 0.12, 0), Vector3(0, 0.45, 0), Vector3(0, 0.80, 0), Vector3(0, 1, 0)], [0.050, 0.034, 0.024, 0.020, 0.0005], 4, 0.55, true))


## 692 Kage Nui: yatık gölge dikiş iğnesi gibi birden dikilir; yakın ve uzak iplikler yandan bakınca kesişir
static func kage_nui_no_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	var list = pj.enemies_near(c, c.global_position, minf(18.0, Jutsu.shadow_reach())).slice(0, 4)
	if list.is_empty():
		if c is Player:
			Hud.msg("Kage Nui: yakında hedef yok", Color(0.8, 0.8, 0.9))
		return
	for e in list:
		gidis(pj, c, e, 3.0, 0.5)
		var s = bs(e)
		I.leke(pj, pj.gp(e.global_position), 1.5 * s, I.GOLGE, 0.45, 2.9)
		pj.after(0.33, func():
			if not pj.live(e):
				return
			var gv = e.global_position + UP * 1.05 * s
			var tb = []
			for k in 7:
				var a = k * TAU / 7.0 + randf_range(-0.12, 0.12)
				var dis = Vector3(cos(a), 0, sin(a))
				var g = pj.gp(e.global_position + dis * randf_range(1.25, 1.9) * s) + UP * 0.06
				var hd = gv + Vector3(randf_range(-0.12, 0.12), randf_range(-0.30, 0.35), randf_range(-0.12, 0.12)) * s
				var dir = (hd - g).normalized()
				var L = g.distance_to(hd) + 0.55 * s
				var n = I.mi(_igne_mesh(), I.mat("govde", I.GOLGE))
				I.koy(pj, n, g)
				var B1 = Basis(Quaternion(UP, dir))
				var B0 = Basis(Quaternion(UP, (dis + UP * 0.02).normalized()))   # önce yerde yatık, dışa uzanır
				var tw = n.create_tween()
				tw.tween_method(func(u: float): n.global_basis = B0 * Basis.from_scale(Vector3(L * 1.1, L * 0.75 * u, L * 0.10)), 0.02, 1.0, 0.08)
				tw.tween_interval(0.02 + k * 0.012)
				tw.tween_method(func(u: float):   # birden dikilir
					n.global_basis = B0.slerp(B1, u) * Basis.from_scale(Vector3(lerpf(L * 1.1, 0.85 * s, u), L * lerpf(0.75, 1.0, u), lerpf(L * 0.10, 0.85 * s, u))), 0.0, 1.0, 0.09).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
				I.cek(n, 2.25 + k * 0.03, 0.3)
				tb.append([g, hd, hd + dir * 0.5 * s])
			for k in 7:   # iplik: iğnenin ucundan karşı tabana, bedenin önünden ve arkasından
				var a0: Vector3 = tb[k][2]
				var b0: Vector3 = tb[(k + 3) % 7][0]
				pj.after(0.22 + k * 0.03, func():
					I.serit(pj, 2.0, 0.030 * s, I.GOLGE, func(u: float) -> Array:
						var g = clampf(u * 2.0 / 0.12, 0.0, 1.0)
						if u > 0.9:
							g = 1.0 - (u - 0.9) * 10.0
						var o = []
						for i in 9:
							var q = i / 8.0 * g
							o.append(a0.lerp(b0, q) - UP * sin(q * PI) * 0.10 * s)
						return o if g > 0.03 else [], {"mod": 1.0, "incel": 0.3}))
			Sfx.play("throw_kunai", gv, 0.6, 0.6))
		pj.after(0.45, func():
			if not pj.live(e) or not is_instance_valid(c):
				return
			I.nokta(pj, e.global_position + UP * 1.05 * s, 0.7 * s, I.GOLGE, 0.02, 0.03, 0.18, {"yildiz": 1.0})
			pj.hit(c, e.global_position + UP, 1.2, pj.inf(c, "kage_nui_no_jutsu", 1.0, {"knock": 0.0, "launch": 0.0, "kind": "light"}))
			pj.st(e, "bind", 2.5))
	Sfx.play("genjutsu", c.global_position, 0.7)


## 693 Kage Zashi: gölge uçları önce dik kalkar, sonra aynı hedefe bükülür ve fırlar
static func kage_zashi_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, minf(24.0, Jutsu.shadow_reach()))
	var d = pj._face(c, tt)
	var side = d.cross(UP)
	I.leke(pj, pj.gp(c.global_position + d * 0.8), 1.9, I.GOLGE, 0.22, 0.75, 0.3)
	Sfx.play("genjutsu", c.global_position, 0.7)
	var N := 8
	var stems = []
	for k in N:
		var off = side * ((k - (N - 1) * 0.5) * 0.38) + d * (0.8 + absf(k - 3.5) * -0.12)
		var base = pj.gp(c.global_position + off)
		var hh = 1.9 - absf(k - 3.5) * 0.12
		var n = I.mi(I.cached("golge_uc", func(): return I.boru([Vector3(0, -0.02, 0), Vector3(0, 0.10, 0), Vector3(0, 0.4, 0), Vector3(0, 0.75, 0), Vector3(0, 1, 0)], [0.10, 0.052, 0.040, 0.030, 0.001], 6, 0.6)), I.mat("govde", I.GOLGE))
		I.koy(pj, n, base)
		n.scale = Vector3.ONE * hh
		n.set_instance_shader_parameter("boy", 1.0)
		n.set_instance_shader_parameter("yakin", 0.7)
		var hdf = (tt.global_position if tt else c.global_position + d * 10.0) - base
		var yn = I.yon2(hdf)
		var tw = n.create_tween()
		n.set_instance_shader_parameter("bas", 0.0)
		tw.tween_interval(0.05 + k * 0.012)
		tw.tween_method(func(v: float): n.set_instance_shader_parameter("bas", v), 0.0, 1.0, 0.17).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		tw.tween_method(func(v: float): n.set_instance_shader_parameter("egil", (yn * 0.85 - UP * 0.42) * v), 0.0, 1.0, 0.15).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
		stems.append([n, base, hh, yn])
	pj.after(0.5, func():
		for k in stems.size():
			var s0 = stems[k][0]
			var from: Vector3 = stems[k][1] + (UP * 0.58 + stems[k][3] * 0.85) * float(stems[k][2])
			if is_instance_valid(s0):
				I.cek(s0, 0.0, 0.18)
			if not pj.live(c):
				continue
			var dir = (pj.aim_at(c, tt if pj.live(tt) else null, from) + UP * 0.05).normalized()
			var last = k == stems.size() - 1
			var ig = Node3D.new()
			var im = I.mi(_igne_mesh(), I.mat("govde", I.GOLGE))
			im.rotation.x = -PI * 0.5
			im.scale = Vector3(1.5, 1.6, 1.5)
			im.position.z = 0.8
			ig.add_child(im)
			var pr = pj.shot(c, from, dir, 40.0, ig, pj.inf(c, "kage_zashi_no_jutsu", 0.42, {"knock": 0.5, "kind": "light", "bleed": 1.5, "hitstop": 0.02}), tt if pj.live(tt) else null, false, 0.8,
				func(p, h):
					var pp = p if p is Vector3 else (h.global_position + UP if h != null and is_instance_valid(h) else from)
					I.sac(pj, I.kiymik_mesh(), I.GOLGE, pp, 4, 3.0, 0.35, 0.10, {"uzun": 2.4, "dus": 3.0})
					if last and pj.live(h):
						pj.st(h, "stun", 1.2)
						I.leke(pj, pj.gp(h.global_position), 1.2, I.GOLGE, 0.12, 1.2)
						Combat.popup_text(h.global_position + UP * 2.4, "Gölge sapladı!", Color(0.65, 0.6, 0.85)))
			if pr:
				pr.homing_turn = 6.0
		Sfx.play("throw_kunai", c.global_position, 0.8))


## 694 Kage Onishibari: en geniş şeridin altından iki ince kol çıkar, dönüşlerde üst üste biner; küçük eller bedeni sarar, sonra ezer
static func kage_onishibari_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, minf(24.0, Jutsu.shadow_reach()))
	if tt == null:
		if c == Game.player:
			Hud.msg("Kage Onishibari: gölgenin uzanacağı hedef yok", Color(0.8, 0.8, 0.9))
		return
	pj.busy(c, 2.1)
	var d = pj._face(c, tt)
	var sd = d.cross(UP)
	var s = bs(tt)
	I.yer_golge(pj, yeri(c), yeri(tt), 2.3, 1.05, I.GOLGE, 0.30, 0.4, 0.03, 0.06)   # en geniş şerit
	for q in [-1.0, 1.0]:   # altından çıkan iki ince kol: sinüsle dolanır, dönüşte öbürünün üstünden geçer
		var a_fn = yeri(c)
		var b_fn = yeri(tt)
		I.serit(pj, 2.3, 0.26, I.GOLGE, func(u: float) -> Array:
			var el = u * 2.3
			var k = 1.0 - pow(1.0 - clampf((el - 0.05) / 0.34, 0.0, 1.0), 2.5)
			if el > 1.9:
				k = 1.0 - pow((el - 1.9) / 0.4, 2.0)
			var a: Vector3 = a_fn.call()
			var b: Vector3 = b_fn.call()
			if k < 0.02:
				return []
			var o = []
			for i in 41:
				var w = i / 40.0 * k
				var p = a.lerp(b, w) + sd * sin(w * TAU * 1.5) * q * 0.85 * sin(w * PI)
				p.y = Game.jutsu_floor_at(p).y + 0.10 + 0.05 * cos(w * TAU * 1.5) * q
				o.append(p)
			return o, {"mod": 1.0, "yer": true})
	I.leke(pj, pj.gp(tt.global_position), 1.6 * s, I.GOLGE, 0.35, 2.0)
	Sfx.play("genjutsu", c.global_position, 0.5)
	var par = []
	pj.after(0.3, func():
		if not pj.live(tt):
			return
		pj.st(tt, "bind", 2.2)
		var g = pj.gp(tt.global_position)
		var kok = Node3D.new()
		I.koy(pj, kok, g)
		par.append(kok)
		for q in [1.0, -1.0]:   # iki kalın kol bedeni ters yönlerde sarar
			var P = []
			var R = []
			for i in 14:
				var u = i / 13.0
				var a = u * TAU * 1.55 * q + (0.0 if q > 0 else PI)
				var r = lerpf(0.95, 0.40, smoothstep(0.0, 0.3, u)) * s
				P.append(sd * cos(a) * r + d * sin(a) * r + UP * lerpf(-0.06, 1.42, u) * s)
				R.append(lerpf(0.13, 0.055, u) * s)
			var n = I.mi(I.boru(P, R, 9), I.mat("govde", I.GOLGE))
			kok.add_child(n)
			I.git(n, "bas", 0.0, 1.0, 0.42, 0.0 if q > 0 else 0.08).set_ease(Tween.EASE_OUT)
			var yy = (P[13] - P[12]).normalized()
			var ic = (-Vector3(P[13].x, 0, P[13].z)).normalized()
			var h = I.el(I.GOLGE, 1.45 * s)
			kok.add_child(h)
			h.position = P[13]
			h.basis = Basis(yy.cross(ic), yy, ic).orthonormalized() * Basis.from_scale(Vector3.ONE * 1.45 * s)
			h.visible = false
			var tw = h.create_tween()
			tw.tween_interval(0.36 + (0.0 if q > 0 else 0.08))
			tw.tween_callback(func(): h.visible = true)
			tw.tween_method(func(v: float): I.el_kapa(h, v), -0.2, 0.55, 0.2)
			tw.tween_interval(1.45 - 0.64)
			tw.tween_method(func(v: float): I.el_kapa(h, v), 0.55, 1.0, 0.08)
		for k in 6:   # baştan aşağı tutunan küçük eller
			var a = k * 2.4
			var ov = Vector3(cos(a), 0, sin(a))
			var h = I.el(I.GOLGE, 0.85 * s)
			kok.add_child(h)
			h.position = ov * 0.34 * s + UP * lerpf(0.35, 1.45, k / 5.0) * s
			var yy = (UP * 0.8 + ov.cross(UP) * (0.6 if k % 2 == 0 else -0.6)).normalized()
			var zz = (-ov - yy * (-ov).dot(yy)).normalized()
			var son = Basis(yy.cross(zz), yy, zz) * Basis.from_scale(Vector3.ONE * 0.85 * s)
			h.basis = son * Basis.from_scale(Vector3.ONE * 0.01)
			var tw = h.create_tween()
			tw.tween_interval(0.25 + k * 0.07)
			tw.tween_method(func(v: float):
				h.basis = son * Basis.from_scale(Vector3.ONE * maxf(0.01, v))
				I.el_kapa(h, v * 0.6), 0.0, 1.0, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		Combat.popup_text(tt.global_position + UP * 2.6, "Gölge elleri sardı!", Color(0.65, 0.6, 0.85)))
	pj.after(1.75, func():
		if not pj.live(c) or not pj.live(tt):
			for p in par:
				if is_instance_valid(p):
					p.queue_free()
			return
		pj._yama_seal(c)
		var o = tt.global_position + UP * 1.0
		for p in par:   # parmak penceresi kapanır: her şey içe sıkılır, sonra yere çekilir
			if is_instance_valid(p):
				var tw = p.create_tween()
				tw.tween_property(p, "scale", Vector3(0.70, 0.97, 0.70), 0.07).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN)
				tw.tween_interval(0.22)
				tw.tween_property(p, "scale", Vector3(1.15, 0.03, 1.15), 0.25).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
				tw.tween_callback(p.queue_free)
		I.nokta(pj, o, 1.0 * s, I.GOLGE, 0.02, 0.04, 0.2, {"yildiz": 1.0})
		I.sac(pj, I.kiymik_mesh(), I.GOLGE, o, 18, 6.0, 0.5, 0.14 * s, {"uzun": 3.0, "dus": 4.0, "r": 0.35 * s})
		tt.take_hit(pj.inf(c, "kage_onishibari_no_jutsu", 2.6, {"knock": 0.0, "kind": "heavy", "hitstop": 0.16, "stun": 0.8}))
		pj.shake(0.6)
		Sfx.play("hit_heavy", o, 0.6))


## 699 Kagemane Kage Shibari: ana gölge ayrılır, her ayağa ayrı yassı çatal uzanır
static func kagemane_kage_shibari_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var d = pj.fwd(c, t)
	var L = []
	for e in pj.enemies_near(c, c.global_position, minf(16.0, Jutsu.shadow_reach())):
		var v = e.global_position - c.global_position
		v.y = 0
		if v.length() > 0.1 and v.normalized().dot(d) > 0.5 and L.size() < 6:
			L.append(e)
	if L.is_empty():
		if c is Player:
			Hud.msg("Kage Shibari: önünde gölgenin uzanacağı hedef yok", Color(0.8, 0.8, 0.9))
	else:
		var yk = 99.0
		for e in L:
			yk = minf(yk, e.global_position.distance_to(c.global_position))
		var ay = c.global_position + I.yon2(d) * minf(3.2, yk * 0.45)   # ayrılma yeri
		I.yer_golge(pj, yeri(c), func(): return ay + I.yon2(d) * 0.4, 3.0, 0.95, I.GOLGE, 0.18, 0.25)
		for e in L:
			var s = bs(e)
			for q in 2:
				var ys = 1.0 if q == 0 else -1.0
				var ayak = eklem(e, 2 + q)
				var of = ayak - e.global_position
				of.y = 0.0
				if of.length() < 0.06:
					of = on(e).cross(UP) * ys * 0.13 * s
				pj.after(0.12, func():
					if not is_instance_valid(e):
						return
					I.yer_golge(pj, func(): return ay, yeri(e, 0.0, of), 2.88, 0.30, I.GOLGE, 0.28, 0.4, 0.10 * ys, 0.03)
					pj.after(0.27, func():
						if is_instance_valid(e) and e.is_inside_tree():
							I.leke(pj, pj.gp(e.global_position + of), 0.34 * s, I.GOLGE, 0.08, 2.4)))
			pj.st(e, "bind", 3.0)
	Sfx.play("genjutsu", c.global_position, 0.6)
