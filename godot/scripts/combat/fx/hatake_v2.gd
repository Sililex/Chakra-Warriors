class_name HatakeV2
## Hatake (klan 066, 071, 075). Oynanış sayıları eskisiyle aynı. Ak chakra bıçak çizgisine yapışık; uçta dar çatallar, geride mavi kılcallar.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const UP := Vector3.UP
const HAT := [Color("455C80"), Color("91CEE9"), Color("F1FCFF")]
const AK := [Color("91CEE9"), Color("F1FCFF"), Color("FFFFFF")]
const TUY := [Color("455C80"), Color("B8C8D4"), Color("F1FCFF")]


## Beyaz Işık Kılıcı: oyundaki tantō modeli; sırtındaki ışık kabzadan uca sürülür
static func tanto(pj, c: Node3D, sure: float, sur := 0.16) -> Node3D:
	var ba = pj.bone_attach(c, "RightHand")
	if ba == null:
		return null
	var m = MeshInstance3D.new()
	m.mesh = CharacterModel.weapon_mesh("tanto")
	ba.add_child(m)
	var s = I.mi(I.cached("hat_sirt", func(): return I.boru([Vector3(0, 0.022, 0.06), Vector3(0, 0.024, 0.18), Vector3(0, 0.022, 0.32), Vector3(0, 0.014, 0.47)], [0.005, 0.011, 0.010, 0.002], 7, 1.6)), I.mat("govde", AK))
	ba.add_child(s)
	s.set_instance_shader_parameter("yakin", 0.6)
	I.git(s, "bas", 0.0, 1.0, sur)
	I.git(s, "kuy", 0.0, 1.0, 0.2, maxf(0.05, sure - 0.25))
	for k in 2:   # uçta iki dar çatal
		var y = I.mi(I.cached("hat_catal%d" % k, func(): return I.boru([Vector3(0, 0.016, 0.42), Vector3(0.0, 0.020 + 0.035 * (k * 2 - 1), 0.53), Vector3(0, 0.014 + 0.028 * (k * 2 - 1), 0.62 - k * 0.04)], [0.006, 0.005, 0.0008], 5)), I.mat("govde", AK))
		ba.add_child(y)
		I.git(y, "bas", 0.0, 1.0, 0.06, sur)
		I.git(y, "kuy", 0.0, 1.0, 0.15, maxf(0.05, sure - 0.3))
	pj.free_after(sure, ba)
	return ba


## Saç teli inceliğinde ak iz + geriye yatan kısa mavi kılcallar
static func tel_iz(pj, a: Vector3, b: Vector3, sure: float, kil := 7) -> void:
	var V = LazyFx.g("IntonV2")
	V.ciz(pj, a, b, sure, 0.045, AK)
	var d = (b - a).normalized()
	var L = a.distance_to(b)
	for k in kil:
		var s = (k + 0.6) / kil
		var p = a.lerp(b, s)
		var y = Vector3(randf_range(-1, 1), randf_range(-0.7, 1), randf_range(-1, 1))
		y = (y - d * y.dot(d)).normalized()
		pj.after(0.02 + s * 0.05, func():
			I.serit(pj, 0.26, 0.028, HAT, func(u: float) -> Array:
				var o = []
				var g = minf(1.0, u * 3.0) * minf(0.9, L * 0.12)
				for m in 7:
					var q = m / 6.0
					o.append(p - d * q * g * 1.3 + y * (q * g * 0.45 + 0.05 * sin(m * 2.6 + k) * q))
				return o, {"incel": 0.0, "sa": func(u: float, q: float): return (1.0 - q) * (1.0 - smoothstep(0.4, 1.0, u))}))


static func _yara(pj, p: Vector3, ek: Vector3, s := 1.0) -> void:
	var V = LazyFx.g("IntonV2")
	V.ciz(pj, p - ek * 0.7 * s, p + ek * 0.7 * s, 0.18, 0.055 * s, AK)
	I.sac(pj, I.kiymik_mesh(), HAT, p, 6, 5.0, 0.3, 0.04, {"dus": 6.0})


# ================================================================== 066 Hakkō Chakura Tō
static func hatake_hakko(pj, c: Node3D, t: Node3D) -> void:
	tanto(pj, c, 0.9, 0.12)
	var start: Vector3 = c.global_position + UP * 1.1
	var d: Vector3 = pj.fwd(c, t)
	var tt = pj.tg(c, t, 16.0)
	var s0: Vector3 = c.global_position
	var dist = (tt.global_position.distance_to(c.global_position) + 3.0) if tt else 10.0
	var end: Vector3 = pj.gp(s0 + d * dist)
	var hs_all = []
	for k in 8:
		var p = s0.lerp(end, k / 7.0) + UP * 1.1
		for h in pj.hit(c, p, 1.4, pj.inf(c, "hatake_hakko", 0.4, {"knock": 6.0, "kind": "heavy", "hitstop": 0.03})):
			hs_all.append(h)
	c.global_position = end
	if c is Player:
		c.facing = atan2(-d.x, -d.z)
	var b = end + UP * 1.1
	tel_iz(pj, start, b, 0.55, 9)
	var kg = pj.gp(s0)
	Y._toz(pj, kg + UP * 0.2 - d * 0.2, 0.9, 0.7, -d * 1.6 + UP * 0.4)
	Y._tas(pj, kg, 5, 3.5, 0.06, -d)
	var sd = d.cross(UP).normalized()
	var V = LazyFx.g("IntonV2")
	# varışta omuz alçalıp önkol eksene girer: dar açılı, incecik dönüş kesiği
	V.yay(pj, 0.30, 0.10, AK, func(): return b, sd, (d + UP * -0.22).normalized(), func(u: float): return [1.35, -0.4, lerpf(-0.4, 3.0, minf(1.0, u * 4.0)), 1.0 - smoothstep(0.4, 1.0, u)])
	V.yay(pj, 0.24, 0.24, HAT, func(): return b, sd, (d + UP * -0.22).normalized(), func(u: float): return [1.22, 0.2, lerpf(0.2, 2.7, minf(1.0, u * 3.4)), 0.55 * (1.0 - smoothstep(0.3, 1.0, u))])
	for h in hs_all:
		if is_instance_valid(h):
			_yara(pj, h.global_position + UP * 1.1, (sd + UP * 0.2).normalized())
	Sfx.play("whoosh", end, 1.6)
	pj.anim(c, "slash_a", 2.0)


# ================================================================== 071 Hakkōjin
static func hakkojin(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 9.0)
	pj.busy(c, 1.3)
	var id = "hakkojin"
	var S := [pj._jump_at(c, tt, 0.0, 32.0)]
	tanto(pj, c, 1.4, 0.18)
	Sfx.play("blade", c.global_position, 1.2)
	var kc := [c]
	var kt := [tt]
	var V = LazyFx.g("IntonV2")
	var IZ = []   # iki çapraz çift: dört ince iz havada asılı kalır, beşinci hepsini keser
	for k in 4:
		pj.after(0.2 + k * 0.15, func():
			var cc = VFX.canli(kc)
			if not pj.live(cc):
				return
			var x = VFX.canli(kt)
			if x != null and pj.live(x):
				S[0] = pj._face(cc, x)
			var d: Vector3 = S[0]
			var sd = d.cross(UP).normalized()
			if cc is CharacterBody3D:   # hedefe yapışık kalır: uzaksa kapatır, dibindeyse hafifçe iter
				cc.velocity = d * (22.0 if x != null and pj.live(x) and cc.global_position.distance_to(x.global_position) > 2.2 else 4.0)
			pj.anim(cc, ["slash_a", "slash_b", "slash_a", "slash_c"][k], 2.6)
			var o: Vector3 = cc.global_position + UP * 1.15
			var hs = pj.hit(cc, o + d * 1.2, 1.6, pj.inf(cc, id, 0.5, {"knock": 1.0, "kind": "light", "bleed": 1.0, "hitstop": 0.03, "melee": true}))
			var yn = 1.0 if k % 2 == 0 else -1.0
			var cf = k / 2   # birinci çift dik, ikinci çift yatık
			var ek = (sd * yn * (0.62 if cf == 0 else 1.0) + UP * (0.95 if cf == 0 else 0.42)).normalized()
			var m = o + d * 1.25 + UP * (0.05 if cf == 0 else -0.12)
			var L = 1.05 if cf == 0 else 1.25
			I.serit(pj, 1.10 - k * 0.15, 0.055, AK, func(u: float) -> Array:
				var e = u * (1.10 - k * 0.15)
				var q1 = clampf(e / 0.06, 0.0, 1.0)
				var kap = smoothstep(0.0, 1.0, clampf((e - (0.95 - k * 0.15)) / 0.14, 0.0, 1.0))   # beşinci kesikle ortadan kopar
				var out = []
				for i in 13:
					var s = lerpf(-1.0, lerpf(-1.0, 1.0, q1), i / 12.0)
					out.append(m + ek * s * L - d * (1.0 - s * s) * 0.14 + sd * 0.0 + ek * signf(s) * kap * 0.35)
				return out if q1 > 0.05 else [], {"sa": func(u: float, _s: float): return 1.0 - smoothstep(0.88, 1.0, u)})
			V.ciz(pj, m - ek * L, m + ek * L, 0.16, 0.20, HAT)
			if hs.size() > 0:
				_yara(pj, hs[0].global_position + UP * 1.1, ek, 0.8)
			Sfx.play("blade", o, 1.4, 0.5))
	pj.after(0.80, func():   # sıçrayış: kılıç baş üstünde, sırt ışığı yeniden kabzadan uca koşar
		var cc = VFX.canli(kc)
		if pj.live(cc) and cc is CharacterBody3D:
			cc.velocity = S[0] * 3.0 + UP * 6.5
			Y._toz(pj, pj.gp(cc.global_position) + UP * 0.15, 0.8, 0.6, UP * 0.2)
			var bx = pj.hand_pos(cc) + UP * 0.8
			I.nokta(pj, bx, 0.55, AK, 0.10, 0.04, 0.10, {"yildiz": 0.9}))
	pj.after(1.10, func():
		var cc = VFX.canli(kc)
		if not pj.live(cc):
			return
		var d: Vector3 = S[0]
		var sd = d.cross(UP).normalized()
		pj.anim(cc, "slash_c", 2.0)
		if cc is CharacterBody3D:
			cc.velocity = Vector3.DOWN * 12.0
		var o: Vector3 = cc.global_position + UP * 1.2
		var g: Vector3 = pj.gp(cc.global_position + d * 1.5)
		var hs = pj.hit(cc, o + d * 1.3 - UP * 0.3, 1.9, pj.inf(cc, id, 1.8, {"knock": 9.0, "launch": -8.0, "kind": "heavy", "bleed": 2.5, "hitstop": 0.12, "melee": true}))
		# beşinci iz: tam dikey, öbürlerinden uzun
		V.ciz(pj, g + UP * 3.1 - d * 0.25, g + UP * 0.03 - d * 0.25, 0.34, 0.085, AK)
		V.ciz(pj, g + UP * 2.9 - d * 0.30, g + UP * 0.05 - d * 0.30, 0.22, 0.34, HAT)
		var P = []
		var R = []
		for i in 9:   # zeminde ince yarık
			var u = i / 8.0
			P.append(pj.gp(g + d * lerpf(-0.6, 2.4, u) + sd * sin(u * 9.0) * 0.05) - g + UP * 0.02)
			R.append(0.075 * sin(clampf(u * 0.9 + 0.08, 0.0, 1.0) * PI) + 0.006)
		var n = I.mi(I.boru(P, R, 5, 0.35, true), I.mat("govde", [Color("17120E"), Color("3A2C20"), Color("7A6248")]))
		I.koy(pj, n, g)
		I.git(n, "bas", 0.0, 1.0, 0.07)
		I.git(n, "kuy", 0.0, 1.0, 0.8, 3.0)
		I.sil(n, 3.9)
		V.ciz(pj, g - d * 0.6 + UP * 0.06, g + d * 2.4 + UP * 0.06, 0.40, 0.09, AK)
		Y._tas(pj, g, 9, 5.0, 0.09)
		I.nokta(pj, g + UP * 0.9, 0.9 if hs.size() > 0 else 0.5, AK, 0.015, 0.03, 0.12, {"yildiz": 0.9})
		if hs.size() > 0:
			pj.shake(0.5)
		Sfx.play("blade", o, 0.8))


# ================================================================== 075 Ryōken Bunshin
## Tazı silüeti: her tüy bir kemiğe oturur (Z ileri = burun ekseni)
const TAZI := [
	[Vector3(0, 0.46, -0.32), Vector3(0, 0.50, 0.02), 0.075], [Vector3(0, 0.50, 0.0), Vector3(0, 0.47, 0.30), 0.10],
	[Vector3(0, 0.40, 0.05), Vector3(0, 0.36, 0.30), 0.085], [Vector3(0, 0.50, 0.28), Vector3(0, 0.66, 0.42), 0.055],
	[Vector3(0, 0.66, 0.38), Vector3(0, 0.63, 0.60), 0.045], [Vector3(0, 0.64, 0.58), Vector3(0, 0.60, 0.74), 0.024],
	[Vector3(0.04, 0.70, 0.40), Vector3(0.06, 0.80, 0.36), 0.022], [Vector3(-0.04, 0.70, 0.40), Vector3(-0.06, 0.80, 0.36), 0.022],
	[Vector3(0.07, 0.42, 0.26), Vector3(0.07, 0.20, 0.30), 0.030], [Vector3(0.07, 0.20, 0.30), Vector3(0.07, 0.02, 0.28), 0.020],
	[Vector3(-0.07, 0.42, 0.26), Vector3(-0.07, 0.20, 0.34), 0.030], [Vector3(-0.07, 0.20, 0.34), Vector3(-0.07, 0.02, 0.34), 0.020],
	[Vector3(0.07, 0.44, -0.28), Vector3(0.08, 0.22, -0.24), 0.045], [Vector3(0.08, 0.22, -0.24), Vector3(0.07, 0.02, -0.36), 0.022],
	[Vector3(-0.07, 0.44, -0.28), Vector3(-0.08, 0.22, -0.30), 0.045], [Vector3(-0.08, 0.22, -0.30), Vector3(-0.07, 0.02, -0.40), 0.022],
	[Vector3(0, 0.48, -0.32), Vector3(0, 0.62, -0.58), 0.022]]


static func tel_mesh() -> ArrayMesh:   # +Y boyunca birim uzunlukta, ortası dolgun kıl demeti
	return I.cached("hat_tel", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for q in 5:
			var a = TAU * q / 5.0
			var b = TAU * (q + 1) / 5.0
			for i in 6:
				var y0 = i / 6.0
				var y1 = (i + 1) / 6.0
				var r0 = pow(sin(clampf(y0 * 0.94 + 0.03, 0.0, 1.0) * PI), 0.6)
				var r1 = pow(sin(clampf(y1 * 0.94 + 0.03, 0.0, 1.0) * PI), 0.6)
				for w in [[a, r0, y0], [a, r1, y1], [b, r1, y1], [a, r0, y0], [b, r1, y1], [b, r0, y0]]:
					st.set_uv(Vector2(0.5 + 0.5 * sin(w[0]), 0))
					st.set_uv2(Vector2.ZERO)
					st.add_vertex(Vector3(cos(w[0]) * w[1], w[2], sin(w[0]) * w[1]))
		return st.commit())


static func ryoken_bunshin(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 16.0)
	var dog = ClanMech.dog() if c is Player else null
	var src: Vector3 = dog.global_position if dog else c.global_position
	var kc := [c]
	var kt := [tt]
	var f = c.face_dir()
	for k in 4:
		var a = k * TAU / 4.0
		var p: Vector3 = pj.gp(src + Vector3(cos(a), 0, sin(a)) * 1.2)
		_tazi_ol(pj, src, p, atan2(f.x, f.z), 0.2 + k * 0.1)
		pj.after(0.2 + k * 0.1, func():
			var cc = VFX.canli(kc)
			if not pj.live(cc):
				return
			var d = Ninken.new()
			d.owner_f = cc
			pj.get_tree().current_scene.add_child(d)
			d.global_position = p
			if d.vis:
				d.vis.scale = Vector3(0.05, 0.05, 0.62)   # burun ekseninde ince, sonra enine açılır
				d.vis.visible = false
				var kv := [d.vis]
				pj.after(0.18, func():
					if is_instance_valid(kv[0]):
						kv[0].visible = true)
				var tw = d.vis.create_tween()
				tw.tween_interval(0.18)
				tw.tween_property(d.vis, "scale", Vector3.ONE * 0.7, 0.20).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
			var x = VFX.canli(kt)
			if x:
				d.tgt = x
			var kd := [d]
			pj.after(10.0, func():
				var dd = VFX.canli(kd)
				if dd != null:
					_tuy_dagil(pj, dd.global_position + UP * 0.4)
					dd.queue_free()))
	Sfx.play("growl", c.global_position, 1.0)


static func _tazi_ol(pj, src: Vector3, p: Vector3, yaw: float, dogum: float) -> void:
	var n = TAZI.size()
	var B0 = Basis(UP, yaw)
	var T = []
	for i in n:
		T.append([src + Vector3(randf_range(-0.25, 0.25), randf_range(0.35, 0.7), randf_range(-0.25, 0.25)), randf() * TAU, Vector3(randf_range(-1, 1), randf_range(0.4, 1.2), randf_range(-1, 1))])
	var DUR = dogum + 0.42
	I.suru(pj, tel_mesh(), TUY, n, DUR, func(i: int, u: float) -> Array:
		var e = u * DUR
		var q = T[i]
		var hv = minf(1.0, e / dogum)
		var sz: Vector3 = q[0].lerp(p + UP * 0.45, hv * hv) + q[2] * sin(hv * PI) * 0.55 + UP * sin(e * 6.0 + q[1]) * 0.06
		# burun ekseninde dönen ince demet → yerine oturan silüet
		var k = smoothstep(0.0, 0.18, e - dogum)
		var don = Basis(Vector3(0, 0, 1), (1.0 - k) * 9.0)
		var gn = Vector3(k, k, 1.0)
		var m = Vector3(0, 0.45, 0)
		var a: Vector3 = p + B0 * (m + don * ((TAZI[i][0] - m) * gn))
		var b: Vector3 = p + B0 * (m + don * ((TAZI[i][1] - m) * gn))
		var r: float = TAZI[i][2] * 1.05
		var y1 = b - a
		var y0 = Vector3(cos(e * 5.0 + q[1]), 0.35, sin(e * 4.0 + q[1])) * 0.16
		var g = smoothstep(dogum - 0.12, dogum + 0.02, e)
		var yv = y0.lerp(y1, g)
		var pp = sz.lerp(a, g)
		var bb = Basis(Quaternion(UP, yv.normalized())) if yv.normalized().dot(UP) > -0.999 else Basis(Vector3.RIGHT, PI)
		var rr = lerpf(0.007, r, g * k)
		return [Transform3D(bb * Basis.from_scale(Vector3(maxf(rr, 0.006), yv.length(), maxf(rr, 0.006))), pp), 0.3 + 0.5 * fmod(i * 0.41, 1.0), minf(1.0, e * 8.0) * (1.0 - smoothstep(dogum + 0.24, DUR, e))])


static func _tuy_dagil(pj, p: Vector3) -> void:
	var T = []
	for i in 14:
		T.append([p + Vector3(randf_range(-0.3, 0.3), randf_range(-0.2, 0.25), randf_range(-0.4, 0.4)), randf() * TAU, randf_range(0.10, 0.18)])
	I.suru(pj, tel_mesh(), TUY, 14, 1.1, func(i: int, u: float) -> Array:
		var q = T[i]
		var s = sin(u * 7.0 + q[1])
		var yn = Vector3(cos(q[1]) * s, 0.4, sin(q[1]) * s).normalized()
		return [Transform3D(Basis(Quaternion(UP, yn)) * Basis.from_scale(Vector3(0.008, q[2], 0.008)), q[0] + Vector3(cos(q[1]) * 0.5 * u, 0.25 * sin(u * PI) - u * 0.35, sin(q[1]) * 0.5 * u)), 0.7, minf(1.0, u * 12.0) * (1.0 - smoothstep(0.6, 1.0, u))])
