class_name KaratachiV2
## Karatachi mercanı (klan 148-149) ve Kaguya parmak kemikleri (klan 136). Oynanış sayıları eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const MER := [Color("7A3420"), Color("D8703E"), Color("F0A787")]
const SU := [Color("215673"), Color("5DBACE"), Color("E2FAFF")]
const KEM := [Color("927864"), Color("E2D2B4"), Color("FFF5D9")]
const CORAL := Color(0.94, 0.65, 0.53)

## mat mercan / kemik: kökten uca büyür (UV.x kökten uca toplam yol), hafif pütür
const DAL_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
uniform float putur = 1.0;
instance uniform float bas = 1.0;
instance uniform float fade = 1.0;
instance uniform float islak = 0.0;
varying vec3 lp;
varying vec3 wn;
""" + I.GUR + """
void vertex() {
	float k = smoothstep(bas, bas - 0.14, UV.x);
	VERTEX = mix(CUSTOM0.xyz, VERTEX, bas >= 1.2 ? 1.0 : k);
	lp = VERTEX;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	float n = ivn(lp * 6.0) * 0.5 + ivn(lp * 26.0) * 0.5;
	if (UV.x > bas || n > fade * 1.2) { discard; }
	float is = clamp(wn.y * 0.40 + 0.55 + dot(wn, normalize(vec3(0.6, 0.0, 0.5))) * 0.25, 0.0, 1.0);
	float t = is * 0.62 + UV.x * 0.42 + (n - 0.5) * 0.45 * putur - 0.05;
	vec3 col = mix(c0, c1, smoothstep(0.12, 0.45, t));
	col = mix(col, c2, smoothstep(0.62, 0.98, t));
	float nk = smoothstep(0.72, 0.80, ivn(lp * 34.0)) * putur;
	col = mix(col, c0, nk * 0.45);
	float fr = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 2.0);
	col = mix(col, vec3(0.45, 0.76, 0.86), fr * fr * islak * 0.55);
	ALBEDO = col;
}
"""


static func _dal(putur := 1.0, pal := MER) -> ShaderMaterial:
	return I.cached("krt_dal_%s_%s" % [putur, pal[1].to_html()], func():
		var m = Y._mal(DAL_SH, "krt_dal", pal)
		m.set_shader_parameter("putur", putur)
		return m)


static func _tup(st: SurfaceTool, P: Array, R: Array, n: int, u0: float, u1: float) -> void:
	var pn = Vector3.ZERO
	var K = P.size()
	var H = []
	var N = []
	for i in K:
		var tg: Vector3 = (P[mini(i + 1, K - 1)] - P[maxi(i - 1, 0)]).normalized()
		var nx: Vector3 = tg.cross(UP if absf(tg.y) < 0.9 else Vector3.RIGHT).normalized() if pn == Vector3.ZERO else (pn - tg * pn.dot(tg)).normalized()
		pn = nx
		var ny = tg.cross(nx).normalized()
		var a = []
		var b = []
		for k in n:
			var o = nx * cos(TAU * k / n) + ny * sin(TAU * k / n)
			a.append(P[i] + o * R[i])
			b.append(o)
		H.append(a)
		N.append(b)
	var v = func(i: int, k: int):
		st.set_normal(N[i][k])
		st.set_uv(Vector2(lerpf(u0, u1, float(i) / (K - 1)), 0.5))
		st.set_custom(0, Color(P[i].x, P[i].y, P[i].z))
		st.add_vertex(H[i][k])
	for i in K - 1:
		for k in n:
			var j = (k + 1) % n
			for q in [[i, k], [i + 1, j], [i, j], [i, k], [i + 1, k], [i + 1, j]]:
				v.call(q[0], q[1])


## Dallanan mercan: tek kalın kök, kısa çatallı uçlar. boy 1 birim. cesit: 0 sıra (öne yatık çatal), 1 ağaç, 2 diken
static func mercan(cesit: int, tohum: int) -> ArrayMesh:
	return I.cached("krt_mercan_%d_%d" % [cesit, tohum], func():
		var rn = RandomNumberGenerator.new()
		rn.seed = 31 + tohum * 7 + cesit * 101
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		st.set_custom_format(0, SurfaceTool.CUSTOM_RGB_FLOAT)
		var Q = []   # [kök, yön, boy, r, u0, derinlik]
		Q.append([Vector3(0, -0.08, 0), UP, [0.62, 0.34, 0.95][cesit], [0.095, 0.105, 0.10][cesit], 0.0, 0])
		while not Q.is_empty():
			var q = Q.pop_front()
			var d: Vector3 = q[1]
			var L: float = q[2]
			var bk = Vector3(rn.randf_range(-1, 1), rn.randf_range(0.0, 0.5), rn.randf_range(-1, 1)) * 0.22
			var u1 = minf(1.0, q[4] + [0.62, 0.45, 0.9][cesit] * pow(0.62, q[5]))
			var son = q[5] >= [2, 3, 1][cesit]
			var P = []
			var R = []
			for i in 6:
				var s = i / 5.0
				P.append(q[0] + d * L * s + bk * L * s * s)
				var bg = 1.0 + 0.10 * sin(s * 9.0 + q[5])
				R.append(maxf(0.004, q[3] * lerpf(1.0, 0.62, s) * bg * ((1.0 - pow(s, 3.0) * 0.55) if son else 1.0) * (1.45 - 0.45 * minf(1.0, s * 2.5) if q[5] == 0 else 1.0)))
			var ucd: Vector3 = (P[5] - P[4]).normalized()
			if son or cesit == 2 and q[5] == 0:   # uç: mercanda yuvarlak, dikende sivri
				P.append(P[5] + ucd * q[3] * (0.5 if cesit != 2 else 1.6))
				R.append(0.003)
			_tup(st, P, R, 10 if q[5] < 2 else 7, q[4], u1)
			if not son:
				var k = [2, 3, 3][cesit]
				var a0 = rn.randf() * TAU
				for i in k:
					var a = a0 + TAU * i / k + rn.randf_range(-0.3, 0.3)
					var yn = ucd.cross(Vector3(0.3, 0.1, 0.9)).normalized()
					var yy = ucd.cross(yn)
					var ay = rn.randf_range(0.55, 0.85)
					var nd = (ucd + (yn * cos(a) + yy * sin(a)) * ay).normalized()
					var kok = P[4].lerp(P[5], 0.6) if cesit != 2 else (P[1 + i] as Vector3)
					Q.append([kok, nd, L * rn.randf_range(0.55, 0.80) * (0.45 if cesit == 2 else 1.0), q[3] * 0.62 * (0.6 if cesit == 2 else 1.0), lerpf(q[4], u1, 0.85 if cesit != 2 else 0.35), q[5] + 1])
		return st.commit())


static func cik(pj, p: Vector3, boy: float, cesit: int, dur: float, bekle: float, egim := Vector3.ZERO, en := 1.0) -> void:
	var f = func():
		var n = I.mi(mercan(cesit, randi() % 4), _dal())
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		var g = pj.gp(p)
		I.koy(pj, n, g)
		var y = (UP + egim).normalized()
		n.global_basis = J._yon(y, Vector3(cos(boy * 9.0), 0, sin(boy * 9.0))) * Basis.from_scale(Vector3(boy * en, boy, boy * en))
		n.set_instance_shader_parameter("islak", 1.0)
		I.git(n, "islak", 1.0, 0.15, dur)
		n.set_instance_shader_parameter("bas", 0.0)
		var kn := [n]
		n.create_tween().tween_method(func(v: float):
			var x = VFX.canli(kn)
			if x != null:
				x.set_instance_shader_parameter("bas", v), 0.0, 1.2, 0.13).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		I.git(n, "fade", 1.0, 0.0, 0.35, dur)
		I.sil(n, dur + 0.37)
		pj.after(dur, func(): I.sac(pj, I.kiymik_mesh(), MER, g + UP * boy * 0.4, 5, 2.4, 0.6, 0.07 * boy, {"dus": 9.0, "r": 0.3 * boy}))
	if bekle > 0.0:
		pj.after(bekle, f)
	else:
		f.call()


static func su_yar(pj, p: Vector3, s: float) -> void:   # kökte yarılan su: yana açılan kısa dudaklar + damla
	for k in 3:
		var a = randf() * TAU
		LazyFx.g("IntonV2").yay(pj, 0.45, 0.16 * s, SU, func(): return p + UP * 0.12, Vector3(cos(a), 0, sin(a)), Vector3(-sin(a), 0, cos(a)), func(u: float):
			return [lerpf(0.3, 1.3 + 0.3 * k, 1.0 - pow(1.0 - u, 2.5)) * s, 0.0, 1.5 + 0.5 * k, 1.0 - smoothstep(0.4, 1.0, u)], {"yer": true})
	I.sac(pj, I.cached("krt_damla", func(): return I.boru([Vector3.ZERO, Vector3(0, 0.35, 0), Vector3(0, 0.75, 0), Vector3(0, 1.0, 0)], [0.02, 0.10, 0.20, 0.08], 7)), SU, p + UP * 0.2, int(9 * s), 5.0 * s, 0.6, 0.12, {"dus": 13.0, "yon": UP * 0.9})


static func _yere(pj, c: Node3D, L: float) -> void:   # el / sopa ucu yere vurur, sonra kökle birlikte yukarı çekilir
	var yk = {"RightUpperArm": Vector3(-0.35, 0.62, 0.35), "RightLowerArm": Vector3(0.05, 0.85, 0.50)}
	var al = {"RightUpperArm": Vector3(-0.12, -0.82, 0.55), "RightLowerArm": Vector3(0.05, -0.95, 0.30)}
	J.poz(pj, c, L, 0.14, [J.K(0.0, 0.2, -10, -5, J.G_R, J.G_L, LG.FIGHT), J.K(0.07, 0.35, -30, -14, yk, J.G_L, LG.SHIFT), J.K(0.15, 0.95, 24, 62, al, J.C_L, LG.LOW), J.K(L * 0.62, 0.95, 24, 58, al, J.C_L, LG.LOW), J.K(L, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT)])


# ================================================================== 148 Sango Renshō
static func sango_rensho(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.95)
	var id = "sango_rensho"
	var tt = pj.tg(c, t, 22.0)
	var d = pj._face(c, tt)
	_yere(pj, c, 0.95)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var start: Vector3 = c.global_position + d * 1.4
	var L = clampf(c.global_position.distance_to(tt.global_position) - 1.4, 4.0, 20.0) if tt else 12.0
	su_yar(pj, pj.gp(start), 0.9)
	Sfx.play("hit_staff", c.global_position, 0.8)
	Sfx.play("water", c.global_position, 0.9)
	var n = int(L / 1.0)
	var sd = d.cross(UP).normalized()
	for k in n:   # mercan sırası dalga tepeleri gibi kabarıp hedefe yürür
		var s = (k + 0.5) / n
		var tepe = 0.5 + 0.5 * sin(k * 1.35 - 0.6)
		var p = start + d * (k + 0.5) * (L / n) + sd * 0.35 * sin(k * 0.9)
		cik(pj, p, 0.85 + 0.95 * tepe + 0.35 * s, 0, 0.65, k * 0.035, d * (0.30 + 0.35 * tepe) + sd * 0.15 * sin(k * 2.0), 1.25)
		for q in 2:
			cik(pj, p + sd * (0.55 if q else -0.55) - d * 0.3, 0.45 + 0.45 * tepe, 0, 0.55, k * 0.035 + 0.02, d * 0.4 + sd * (0.35 if q else -0.35), 1.2)
		if k % 2 == 0:
			pj.after(k * 0.035, func(): su_yar(pj, pj.gp(p), 0.55))
		if k % 3 == 0:
			pj.after(k * 0.035, func():
				var cc = cw.get_ref()
				if cc != null and pj.live(cc):
					for e in pj.enemies_near(cc, pj.gp(p), 1.2):
						e.take_hit(pj.inf(cc, id, 0.15, {"knock": 1.0, "kind": "light", "hitstop": 0.0})))
	pj.after(n * 0.035 + 0.05, func():   # ulaşınca altından iri dikenler
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		var at: Vector3 = pj.gp(x.global_position) if x != null and pj.live(x) else pj.gp(start + d * L)
		for k in 6:
			var a = TAU * k / 6.0 + 0.3 * sin(k * 2.0)
			var o = Vector3(cos(a), 0, sin(a))
			cik(pj, at + o * 0.85, [2.6, 1.7, 2.3, 1.5, 2.8, 1.9][k], 2, 0.95, k * 0.018, -o * 0.38 + d * 0.15)
		cik(pj, at - d * 0.3, 3.3, 2, 0.95, 0.0, d * 0.22, 1.15)
		su_yar(pj, at, 1.4)
		J.catlak(pj, at, 1.9, 1.6, 0.0)
		Y._tas(pj, at, 9, 7.0, 0.13)
		pj.shake(0.6)
		Sfx.play("th_bone", at, 0.8)
		Sfx.play("water", at, 0.8)
		pj.hit(cc, at + UP, 2.4, pj.inf(cc, id, 2.6, {"knock": 3.0, "launch": 7.0, "kind": "heavy", "bleed": 3.0, "hitstop": 0.09})))


# ================================================================== 149 Sango Shōgeki
static func sango_shogeki(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 20.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Sango Shōgeki: mercanın çıkacağı hedef yok", CORAL)
		return
	pj.busy(c, 0.7)
	var id = "sango_shogeki"
	pj._face(c, tt)
	_yere(pj, c, 0.8)
	var cw = weakref(c)
	var tw = weakref(tt)
	var at: Vector3 = pj.gp(tt.global_position)
	J.catlak(pj, at, 1.4, 2.0, 0.0)
	for k in 3:
		pj.after(k * 0.09, func(): su_yar(pj, at, 0.35 + 0.15 * k))
	Sfx.play("hit_staff", c.global_position, 0.8)
	Sfx.play("earth", at, 1.0)
	pj.after(0.3, func():
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var p: Vector3 = pj.gp(x.global_position) if x != null and pj.live(x) else at
		cik(pj, p, 3.5, 1, 0.95, 0.0, Vector3.ZERO, 0.95)   # tek kalın kök, yukarı dallanır
		su_yar(pj, p, 1.5)
		Y._tas(pj, p, 12, 8.0, 0.14)
		for q in 5:
			var a = q * TAU / 5.0
			Y._toz(pj, p + UP * 0.2, 0.9, 0.6, Vector3(cos(a), 0.15, sin(a)) * 2.0, Y.YER, 0.5)
		pj.shake(0.5)
		Sfx.play("th_bone", p, 0.9)
		Sfx.play("water", p, 1.0)
		for e in pj.enemies_near(cc, p, 1.8):
			e.take_hit(pj.inf(cc, id, 2.4, {"knock": 0.0, "launch": 15.0, "kind": "heavy", "hitstop": 0.08})))


# ================================================================== 136 Teshi Sendan
static func _mermi() -> ArrayMesh:   # arkası tok, ucu kama; hafif eğri, köşeli. +Y uç
	return I.cached("kgy_mermi", func(): return I.boru([Vector3(0, -0.5, 0), Vector3(0.0, -0.40, 0), Vector3(0.012, -0.12, 0), Vector3(0.02, 0.16, 0), Vector3(0.0, 0.5, 0)], [0.05, 0.135, 0.115, 0.075, 0.004], 5, 0.72, true))


static func bone_bullets(jz, c: Node3D, t: Node3D) -> void:
	var m = jz._mult(c)
	var pj = PathJutsu.get_pinst()
	var uz = {"RightUpperArm": Vector3(-0.08, -0.02, 1.0), "RightLowerArm": Vector3(0.02, 0.05, 1.0)}
	var gr = {"RightUpperArm": Vector3(-0.40, -0.30, 0.30), "RightLowerArm": Vector3(-0.05, 0.25, 0.97)}
	J.poz(pj, c, 0.80, 0.08, [J.K(0.0, 0.25, -30, 4, gr, J.G_L, LG.SHIFT), J.K(0.07, 0.35, 32, 10, uz, {"LeftUpperArm": Vector3(0.10, -0.40, 0.80), "LeftLowerArm": Vector3(-0.80, 0.25, 0.50)}, LG.STEPIN), J.K(0.60, 0.35, 28, 6, uz, {"LeftUpperArm": Vector3(0.10, -0.40, 0.80), "LeftLowerArm": Vector3(-0.80, 0.25, 0.50)}, LG.STEPIN), J.K(0.80, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var o = Y._ov(c)
	if o != null:
		o.fist = {"Right": -1.0}
		var ko := [o]
		pj.after(0.78, func():
			var x = VFX.canli(ko)
			if x != null:
				x.fist = {})
	var uc = []   # beş parmak ucu
	for f in ["Thumb", "Index", "Middle", "Ring", "Little"]:
		uc.append(J.kon(pj, c, "Right%sDistal" % f, 0.85))
	Sfx.play("th_bone", c.global_position, 1.5, 0.7)
	# her parmakta deriden çıkan kemik ucu; atışta ileri fırlar, yenisi kökten büyür
	var ates := [-9.0, -9.0, -9.0, -9.0, -9.0]
	var t0 = Combat.saat_ms()
	for f in 5:
		var n = I.mi(_mermi(), _dal(0.25, KEM))
		J.bagla(pj, c, "Right%sDistal" % ["Thumb", "Index", "Middle", "Ring", "Little"][f], n, 0.72, func(b: Transform3D, el: float) -> Transform3D:
			var e = el - ates[f]
			var k = smoothstep(0.0, 0.10, e if e < 5.0 else el)
			var y: Vector3 = b.basis.y.normalized()
			return Transform3D(J._yon(y, UP) * Basis.from_scale(Vector3(0.09, 0.085 * maxf(0.05, k), 0.09)), b.origin + y * (0.015 + 0.045 * k)))
	jz._ticks(8, 0.07, func(i):
		if not is_instance_valid(c):
			return
		var f = [1, 3, 0, 4, 2, 1, 3, 2][int(i) % 8]
		ates[f] = (Combat.saat_ms() - t0) / 1000.0
		var pr = Projectile.new()
		pr.shooter = c
		pr.vel = jz._aim(c, t).rotated(UP, randf_range(-0.04, 0.04)) * 48.0
		pr.radius = 0.25
		pr.homing = t
		pr.homing_turn = 1.5
		pr.info = {"dmg": 6.0 * m, "knock": 2.0, "kind": "light", "hitstop": 0.02}
		var g = Node3D.new()
		var b = I.mi(_mermi(), _dal(0.25, KEM))
		b.basis = Basis(Vector3.RIGHT, -PI * 0.5) * Basis.from_scale(Vector3(0.34, 0.46, 0.34))
		g.add_child(b)
		pr.add_child(g)
		var dv: Vector3 = pr.vel.normalized()
		pr.on_hit = func(pos: Vector3, _tg: Node3D) -> void:
			_kir(jz, pos, dv)
		jz.get_tree().current_scene.add_child(pr)
		var from: Vector3 = jz._hand(c)
		pr.global_position = from
		pr.look_at(from + dv, UP if absf(dv.y) < 0.95 else Vector3.RIGHT)
		# beş ayrı hat: görünüş kendi parmak ucundan çıkar, araları açık kalır
		var pu: Vector3 = (uc[f].call() as Transform3D).origin
		var x = dv.cross(UP).normalized()
		var hat = x * (f - 2) * 0.17 + UP * [-0.12, 0.05, 0.10, 0.05, -0.04][f]
		g.position = pr.global_basis.inverse() * (pu - from)
		g.create_tween().tween_property(g, "position", pr.global_basis.inverse() * hat, 0.10)
		LazyFx.g("IntonV2").ciz(pj, pu, pu + dv * 3.2 + hat, 0.13, 0.030, KEM)   # uçtaki ince krem kesik
		I.sac(pj, I.kiymik_mesh(), KEM, pu, 3, 1.8, 0.25, 0.012, {"yon": dv, "dus": 5.0, "r": 0.02})
		Sfx.play("th_bone", c.global_position, 1.7, 0.45)
		Sfx.play("throw", c.global_position, 1.5, 0.4))


static func _kir(jz, p: Vector3, d: Vector3) -> void:   # köşeli fildişi parçalar + tek kısa kesik
	I.sac(jz, I.cached("kgy_kiymik", func(): return I.boru([Vector3(0, -0.5, 0), Vector3(0.05, 0.0, 0), Vector3(0, 0.5, 0)], [0.05, 0.20, 0.02], 4, 0.5, true)), KEM, p, 7, 4.2, 0.45, 0.10, {"dus": 11.0, "yon": -d * 0.8 + UP * 0.3})
	var x = d.cross(UP).normalized()
	LazyFx.g("IntonV2").ciz(PathJutsu.get_pinst(), p + x * 0.28 + UP * 0.10, p - x * 0.28 - UP * 0.10, 0.12, 0.05, KEM)
	Sfx.play("th_bone", p, 1.3, 0.5)
