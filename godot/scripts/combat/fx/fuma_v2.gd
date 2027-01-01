class_name FumaV2
## Fūma (klan 029-037). Oynanış sayıları eskisiyle aynı; oyunun kendi Fūma shurikeni + dış kenarda gezen metal parıltı + geçtiği yolun hava izi.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const K = preload("res://scripts/combat/fx/lib/kum_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const UP := Vector3.UP
const FUM := [Color("273243"), Color("697F92"), Color("E5F0EE")]
const ATES := [Color("7A2A14"), Color("F0843A"), Color("FFF0B0")]

## Dönen çarkın kenarı: dört bıçak ucunun ardında incelen süpürme + çevrede yürüyen parıltı. Tam halka değil.
const KENAR_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
instance uniform float guc = 1.0;
instance uniform float faz = 0.0;
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float d = length(p);
	float a = atan(p.y, p.x) / 6.28318 + 0.5;
	float f = fract(a * 4.0 + faz);
	float iz = pow(f, 2.6);                                   // uçtan geriye incelen
	float ic = mix(0.90, 0.50, iz);
	float bant = smoothstep(ic - 0.10, ic + 0.08, d) * (1.0 - smoothstep(0.93, 0.99, d));
	float g = fract(a - TIME * 0.9 + faz * 0.25);
	float par = smoothstep(0.90, 0.97, g) * (1.0 - smoothstep(0.97, 1.0, g)) * smoothstep(0.80, 0.90, d);
	vec3 col = mix(c1, c2, smoothstep(0.75, 0.95, d) * iz);
	col = mix(col, c2 * 1.35, par);
	ALBEDO = col;
	ALPHA = clamp((bant * iz * 0.72 + par * (1.0 - smoothstep(0.94, 0.99, d))) * guc, 0.0, 1.0) * smoothstep(0.5, 1.4, -VERTEX.z);
}
"""


## XZ düzleminde dönen çark. kw: hiz (tur / sn), kagit, sabit
static func cark(size: float, kw := {}) -> Node3D:
	var r = Node3D.new()
	var don = Node3D.new()
	don.name = "don"
	r.add_child(don)
	var g: Node3D = (load("res://assets/weapons_bl/fuma_shuriken.glb") as PackedScene).instantiate()
	g.rotation.x = -PI * 0.5
	g.position = Vector3(0, -0.09, 0)
	don.add_child(g)
	if kw.get("kagit", false):
		for k in 4:
			var a = k * PI * 0.5 + 0.25
			var pv = Node3D.new()
			pv.name = "kagit%d" % k
			don.add_child(pv)
			pv.rotation.y = a
			pv.position = Vector3(cos(a), 0.0, -sin(a)) * 0.34
			for q in 2:   # kolu saran bant + savrulan uç
				var n = I.mi(I.cached("fuma_kagit%d" % q, func(): return I.boru([Vector3(0, 0.03, 0.10), Vector3(0, 0.035, 0.0), Vector3(0, 0.03, -0.11)] if q == 0 else [Vector3(0.0, 0.0, -0.08), Vector3(-0.10, 0.03, -0.18), Vector3(-0.24, -0.01, -0.22), Vector3(-0.34, 0.04, -0.20)], [0.055, 0.06, 0.055] if q == 0 else [0.045, 0.05, 0.045, 0.02], 6, 0.25)), I.mat("govde", [Color("B49A6A"), Color("E9DCB4"), Color("FFFBEA")]))
				n.set_instance_shader_parameter("yakin", 0.6)
				pv.add_child(n)
			var yz = I.mi(I.cached("fuma_yazi", func(): return I.boru([Vector3(0.0, 0.052, 0.06), Vector3(0.02, 0.054, 0.0), Vector3(-0.01, 0.052, -0.07)], [0.010, 0.014, 0.008], 4, 0.4)), I.mat("govde", [Color("7A1418"), Color("B0282A"), Color("E0605A")]))
			pv.add_child(yz)
	r.scale = Vector3.ONE * size * 2.4
	if not kw.get("sabit", false):
		var q = I.mi(I.cached("fuma_disk", func():
			var pm = PlaneMesh.new()
			pm.size = Vector2(1.34, 1.34)
			return pm), I.cached("fuma_kenar", func():
			var m = ShaderMaterial.new()
			m.shader = Shader.new()
			m.shader.code = Game.sh(KENAR_SH)
			for i in 3:
				m.set_shader_parameter("c%d" % i, FUM[i])
			return m))
		q.name = "kenar"
		don.add_child(q)
		var h = float(kw.get("hiz", 5.0))
		r.tree_entered.connect(func():
			var kd := [don]
			don.create_tween().tween_method(func(u: float):
				if is_instance_valid(kd[0]):
					kd[0].rotation.y = u, 0.0, h * TAU * 12.0, 12.0), CONNECT_ONE_SHOT)
	return r


static func dur(r: Node3D) -> void:   # saplanınca süpürme kesilir
	if not is_instance_valid(r):
		return
	var q = r.get_node_or_null("don/kenar")
	if q != null:
		q.queue_free()


## Çarkın geçtiği yol: geniş, uca doğru incelen soluk hava izi
static func iz(pj, n: Node3D, sure: float, en: float, uz := 0.16) -> void:
	var kn := [n]
	var G = []
	I.serit(pj, sure, en, FUM, func(_u: float) -> Array:
		var t = Time.get_ticks_msec() * 0.001
		if is_instance_valid(kn[0]) and kn[0].is_inside_tree():
			G.append([t, kn[0].global_position])
		while G.size() > 0 and t - G[0][0] > uz:
			G.pop_front()
		var o = []
		for q in G:
			o.append(q[1])
		return o if o.size() > 2 else [], {"incel": 0.0, "sa": func(_u: float, s: float): return s * s * 0.5})


## Çelik tel: iki uç + ara noktalar her kare yeniden
static func tel(pj, sure: float, fn: Callable, en := 0.035) -> MeshInstance3D:
	return I.serit(pj, sure, en, [Color("697F92"), Color("B8C8D0"), Color("FFFFFF")], fn, {"incel": 0.0})


static func kesik(pj, p: Vector3, d: Vector3, s := 1.0) -> void:   # çapraz iki ince kesik + çelik kıymık
	var sg = d.cross(UP)
	sg = sg.normalized() if sg.length() > 0.01 else Vector3.RIGHT
	var V = LazyFx.g("IntonV2")
	V.ciz(pj, p - sg * 0.85 * s - UP * 0.15, p + sg * 0.85 * s + UP * 0.20, 0.20, 0.12 * s, FUM)
	V.ciz(pj, p + sg * 0.5 * s - UP * 0.35, p - sg * 0.45 * s + UP * 0.35, 0.18, 0.07 * s, FUM, 0.0, 0.03)
	I.sac(pj, I.kiymik_mesh(), [Color("697F92"), Color("E5F0EE"), Color("FFF3C8")], p, int(9 * s), 5.0, 0.4, 0.05, {"dus": 9.0})


static func _yukari(d: Vector3) -> Vector3:
	return Vector3.RIGHT if absf(d.y) > 0.95 else UP


# ================================================================== 029 Senpū Fūsha
static func fuma_senpu_fusha(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var id = "fuma_senpu_fusha"
	var tt = pj.tg(c, t, 22.0)
	var d = pj._face(c, tt)
	pj.anim(c, "throw", 1.5)
	var cw = weakref(c)
	var sh = cark(1.2, {"hiz": 4.5})
	var start: Vector3 = c.global_position + UP * 1.2 + d * 0.8
	pj.scene_add(sh, start)
	var end: Vector3 = (tt.global_position + UP * 1.0) if tt else start + d * 16.0
	var sd = d.cross(UP).normalized()
	var hits = {}
	var gs = {"p": start}
	Sfx.play("whoosh", start, 0.9)
	iz(pj, sh, 1.45, 1.5, 0.20)
	Y._yay_dalga(pj, start + d * 0.3, sd, d, 0.4, 1.9, 1.2, 0.24, 0.20, FUM)
	var ks := [sh]
	pj.every(1.4, 1.0 / 30.0, func(_i, k):
		var s = VFX.canli(ks)
		var cc = cw.get_ref()
		if s == null:
			return
		var a = k * PI
		var mid: Vector3 = start.lerp(end, sin(a)) + sd * sin(a * 2.0) * 3.0
		if k > 0.85 and cc != null and is_instance_valid(cc):
			mid = mid.lerp(pj.hand_pos(cc), smoothstep(0.85, 1.0, k))
		s.global_position = mid
		var v: Vector3 = mid - gs["p"]
		gs["p"] = mid
		if v.length() > 0.02:   # disk kavisin içine yatar
			var y = v.normalized()
			var yat = 0.55 * signf(cos(a * 2.0)) * smoothstep(0.0, 0.2, absf(cos(a * 2.0)))
			s.basis = s.basis.slerp(Basis(y, -yat), 0.35).orthonormalized().scaled(Vector3.ONE * 1.2 * 2.4)
		if cc == null or not pj.live(cc):
			return
		var leg = 0 if k < 0.5 else 1
		for e in pj.enemies_near(cc, mid, 1.6):
			var key = "%d_%d" % [e.get_instance_id(), leg]
			if hits.has(key):
				continue
			hits[key] = true
			kesik(pj, e.global_position + UP * 1.1, d, 1.3)
			Sfx.play("throw_kunai", mid, 0.8)
			e.take_hit(pj.inf(cc, id, 1.0, {"knock": 6.0, "kind": "heavy", "bleed": 2.0, "hitstop": 0.06})), func():
		var s = VFX.canli(ks)
		if s == null:
			return
		var cc = cw.get_ref()
		if cc != null and is_instance_valid(cc):   # ele oturur
			pj.anim(cc, "push", 2.0)
			LazyFx.g("IntonV2").ciz(pj, pj.hand_pos(cc) - sd * 0.5, pj.hand_pos(cc) + sd * 0.5, 0.16, 0.07, FUM)
			Sfx.play("clink", pj.hand_pos(cc), 1.2)
		s.queue_free())


# ================================================================== 030 Shuriken Rōheki
static func fuma_shuriken_roheki(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var id = "fuma_shuriken_roheki"
	var tt = pj.tg(c, t, 18.0)
	var d = pj._face(c, tt)
	pj._yama_seal(c)
	var cw = weakref(c)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + d * 7.0) + UP * 1.0
	var S = []
	for k in 8:
		var s = cark(0.72, {"hiz": 4.0 if k % 2 else -4.0})
		pj.scene_add(s, at)
		s.scale = Vector3.ONE * 0.01
		var tw = s.create_tween()
		tw.tween_interval(k * 0.03)
		tw.tween_property(s, "scale", Vector3.ONE * 0.72 * 2.4, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		S.append(s)
	Sfx.play("whoosh", at, 1.1)
	pj.every(1.8, 1.0 / 30.0, func(i, k):
		var cc = cw.get_ref()
		var r = lerpf(3.0, 0.4, k * k)
		for q in 8:
			var s = VFX.canli([S[q]])
			if s == null:
				continue
			var a = q * TAU / 8.0 + k * 9.0
			# uçlar komşu boşluğa sırayla girer: tekler içe çekilirken çiftler dışa
			var gir = sin(k * 26.0 + (PI if q % 2 else 0.0)) * 0.28 * (1.0 - k * 0.6)
			var dy = Vector3(cos(a), 0, sin(a))
			s.global_position = at + dy * (r + gir) + UP * (0.15 + 0.10 * sin(a * 2.0))
			var ol = s.scale.x
			s.global_transform.basis = Basis(dy.cross(UP), dy, UP).orthonormalized() * Basis.from_scale(Vector3.ONE * maxf(0.01, ol))   # disk çevreye dik
		if i % 6 == 0:
			var a = randf() * TAU
			var g = pj.gp(at + Vector3(cos(a), 0, sin(a)) * r)
			Y._toz(pj, g + UP * 0.2, 0.6, 0.5, Vector3(cos(a), 0.5, sin(a)) * 0.7)
		if i % 9 == 0 and cc != null and pj.live(cc):
			for e in pj.enemies_near(cc, at, r + 0.5):
				kesik(pj, e.global_position + UP * randf_range(0.7, 1.4), Vector3(cos(i), 0, sin(i)), 0.7)
				e.take_hit(pj.inf(cc, id, 0.25, {"knock": 0.0, "kind": "light", "bleed": 1.0, "hitstop": 0.0}))
				pj.st(e, "slow", 0.4), func():
		var cc = cw.get_ref()
		for q in 8:   # aynı anda kapanır, sonra yere dağılır
			var s = VFX.canli([S[q]])
			if s == null:
				continue
			dur(s)
			var a = q * TAU / 8.0
			var dy = Vector3(cos(a), 0, sin(a))
			LazyFx.g("IntonV2").ciz(pj, at + dy * 1.7, at - dy * 0.9, 0.20, 0.13, FUM)
			var tw = s.create_tween()
			tw.tween_property(s, "global_position", pj.gp(at + dy * 1.5) + UP * 0.12, 0.35).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
			tw.parallel().tween_property(s, "rotation", Vector3(0.2, a, 0.1), 0.35)
			tw.tween_interval(0.5)
			tw.tween_property(s, "scale", Vector3.ONE * 0.01, 0.2)
			tw.tween_callback(s.queue_free)
		I.sac(pj, I.kiymik_mesh(), FUM, at, 18, 6.0, 0.6, 0.07, {"dus": 10.0})
		Sfx.play("clink", at, 0.8)
		if cc == null or not pj.live(cc):
			return
		for e in pj.enemies_near(cc, at, 1.6):
			e.take_hit(pj.inf(cc, id, 1.2, {"knock": 4.0, "launch": 3.0, "kind": "heavy", "bleed": 3.0, "hitstop": 0.1})))


# ================================================================== 031 Kazaguruma Rendan
static func fuma_kazaguruma_rendan(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var id = "fuma_kazaguruma_rendan"
	var tt = pj.tg(c, t, 24.0)
	var d = pj._face(c, tt)
	var cw = weakref(c)
	for k in 4:
		pj.after(k * 0.14, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			pj.anim(cc, "throw", 2.4)
			var from: Vector3 = cc.global_position + UP * 1.2 + d * 0.6
			var dir: Vector3 = pj.aim_at(cc, tt, from).rotated(UP, (k - 1.5) * 0.22)
			var kap = Node3D.new()
			var sh = cark(0.75, {"hiz": 6.0})
			kap.add_child(sh)
			sh.rotation.z = (k - 1.5) * 0.42   # aynı eksenden artan açıyla yatar
			var pr = pj.shot(cc, from, dir, 26.0, kap, pj.inf(cc, id, 0.55, {"knock": 3.0, "kind": "heavy", "bleed": 2.0, "hitstop": 0.04}), tt, false, 1.4, func(p, _hn):
				kesik(pj, p, dir, 0.9)
				Sfx.play("clink", p, 1.0))
			pr.homing_turn = 2.2
			pr.radius = 0.7
			iz(pj, kap, 1.4, 0.85, 0.30)   # izler yelpaze açar
			Y._yay_dalga(pj, from, dir, dir.cross(UP).rotated(dir, (k - 1.5) * 0.42), 0.3, 1.2, 0.8, 0.20, 0.12, FUM)
			Sfx.play("whoosh", from, 1.2 + k * 0.1))


# ================================================================== 032 Kaiten Yaiba
static func fuma_kaiten_yaiba(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 1.3)
	var id = "fuma_kaiten_yaiba"
	var d = pj._face(c, tt)
	var cw = weakref(c)
	var sh = cark(1.1, {"hiz": 3.0})
	pj.scene_add(sh, c.global_position + UP * 1.0)
	var f0 = c.facing if "facing" in c else 0.0
	var hitk = {}
	pj.anim(c, "two_palm", 0.6)   # iki el göbek deliğinde
	var son = {"p": pj.gp(c.global_position)}
	var ks := [sh]
	pj.every(1.2, 1.0 / 60.0, func(i, k):
		var s = VFX.canli(ks)
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		if cc is CharacterBody3D:
			cc.velocity = d * 7.0
		if "facing" in cc:
			cc.facing = f0 + k * TAU * 4.0
		var on = Vector3(-sin(f0 + k * TAU * 4.0), 0, -cos(f0 + k * TAU * 4.0))
		var m: Vector3 = (I.kemik(cc, "RightHand", 0.55) + I.kemik(cc, "LeftHand", 0.55)) * 0.5   # göbek ellerde
		m = cc.global_position + on * 0.42 + UP * clampf(m.y - cc.global_position.y, 0.85, 1.35)
		if s != null:
			s.global_position = m
			s.global_transform.basis = (Basis(on.cross(UP), 0.24 + 0.16 * sin(k * TAU * 4.0)) * Basis.IDENTITY).scaled(Vector3.ONE * 1.1 * 2.4)   # kalçayla birlikte yatar
		if i % 6 == 0:
			var a = f0 + k * TAU * 4.0
			LazyFx.g("IntonV2").yay(pj, 0.20, 0.24, FUM, func():
				var x = cw.get_ref()
				return (x.global_position if x != null and is_instance_valid(x) else m) + UP * 1.0, Vector3.RIGHT, Vector3.BACK, func(u: float):
				return [1.75 + 0.15 * u, -a - 0.2 + u * 1.2, -a + 1.5 + u * 1.2, 1.0 - u])
			Sfx.play("whoosh", cc.global_position, 1.3)
			var g = pj.gp(cc.global_position)
			var y = d.cross(UP) * (1.0 if (i / 6) % 2 else -1.0)
			LazyFx.g("IntonV2").ciz(pj, g + y * 1.3 - d * 0.5 + UP * 0.08, g + y * 1.1 + d * 0.6 + UP * 0.08, 0.5, 0.10, [Color("33231A"), Color("5A412C"), Color("CDA878")])
			Y._toz(pj, g + y * 1.2 + UP * 0.2, 0.55, 0.5, y * 1.2 + UP * 0.3)
			son["p"] = g
		for e in pj.enemies_near(cc, cc.global_position, 1.9):
			var key = "%d_%d" % [e.get_instance_id(), i / 15]
			if hitk.has(key):
				continue
			hitk[key] = true
			e.take_hit(pj.inf(cc, id, 0.38, {"knock": 4.0, "kind": "heavy", "bleed": 1.5, "hitstop": 0.03}))
			kesik(pj, e.global_position + UP * 1.1, I.yon2(e.global_position - cc.global_position), 0.8), func():
		var s = VFX.canli(ks)
		var cc = cw.get_ref()
		if s != null:
			dur(s)
			var tw = s.create_tween()
			tw.tween_property(s, "scale", Vector3.ONE * 0.01, 0.15)
			tw.tween_callback(s.queue_free)
		if cc != null and is_instance_valid(cc):
			if cc is CharacterBody3D:
				cc.velocity = Vector3.ZERO
			pj._face(cc, tt if is_instance_valid(tt) else null))


# ================================================================== 033 Tenrai Shuriken
static func fuma_tenrai_shuriken(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.7)
	var id = "fuma_tenrai_shuriken"
	var tt = pj.tg(c, t, 22.0)
	var d = pj._face(c, tt)
	pj.anim(c, "throw", 1.6)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var sh = cark(1.4, {"hiz": 5.0})
	var start: Vector3 = c.global_position + UP * 1.6
	pj.scene_add(sh, start)
	Sfx.play("whoosh", start, 0.9)
	iz(pj, sh, 1.0, 0.9, 0.12)
	var hold = {"at": pj.gp(tt.global_position if tt else c.global_position + d * 8.0), "p": false}
	var gl = I.leke(pj, hold["at"], 1.0, [Color("0D1016"), Color("1B2330"), Color("33404F")], 0.5, 0.45, 0.10, Vector3(0.01, 0, 0))   # iniş gölgesi
	gl.set_instance_shader_parameter("fade", 0.0)
	var ks := [sh, gl]
	pj.every(1.0, 1.0 / 60.0, func(_i, k):
		var s = VFX.canli([ks[0]])
		if s == null:
			return
		var x = tw.get_ref() if tw else null
		if x != null and is_instance_valid(x) and k < 0.6:
			hold["at"] = pj.gp(x.global_position)
		var at: Vector3 = hold["at"]
		var top = at + UP * 16.0
		var dik = Basis(Vector3.RIGHT, PI * 0.5)
		var cam = pj.get_viewport().get_camera_3d()
		if k < 0.45:
			s.global_position = start.lerp(top, 1.0 - pow(1.0 - k / 0.45, 1.8))
		elif k < 0.62:   # tepede bir an silüet: yüzünü kameraya verip asılı kalır
			s.global_position = top + UP * 0.4 * sin(PI * (k - 0.45) / 0.17)
			if not hold["p"]:
				hold["p"] = true
				I.nokta(pj, top, 3.2, FUM, 0.05, 0.08, 0.20, {"yildiz": 0.85, "a": 0.8})
		else:
			s.global_position = top.lerp(at + UP * 0.6, pow((k - 0.62) / 0.38, 1.5))
			dik = Basis(I.yon2(at - start) if at.distance_to(start) > 1.0 else Vector3.RIGHT, 1.35)
		if k >= 0.3 and k < 0.62 and cam != null:
			var y = (cam.global_position - s.global_position).normalized()
			dik = Basis(UP.cross(y).normalized(), y, UP.cross(y).normalized().cross(y).normalized()).orthonormalized()
		s.global_transform.basis = s.global_transform.basis.orthonormalized().slerp(dik.orthonormalized(), 0.25).scaled(Vector3.ONE * 1.4 * 2.4)
		var g = VFX.canli([ks[1]])
		if g != null:   # indikçe gölge hızla büyür
			g.global_position = at + UP * 0.06
			var b = pow(clampf((k - 0.55) / 0.45, 0.0, 1.0), 1.6)
			g.scale = Vector3.ONE * lerpf(0.4, 2.5, b)
			g.set_instance_shader_parameter("fade", 0.35 + 0.5 * b), func():
		var s = VFX.canli([ks[0]])
		var cc = cw.get_ref()
		var at: Vector3 = hold["at"]
		if s != null:   # yere saplanır
			dur(s)
			s.get_node("don").set_process(false)
			var w = s.create_tween()
			w.tween_property(s, "rotation:z", s.rotation.z + 0.10, 0.05)
			w.tween_property(s, "rotation:z", s.rotation.z - 0.05, 0.07)
			w.tween_property(s, "rotation:z", s.rotation.z, 0.08)
			w.tween_interval(1.0)
			w.tween_property(s, "scale", Vector3.ONE * 0.05, 0.3)
			w.tween_callback(s.queue_free)
		var yr = Vector3(cos(0.6), 0, sin(0.6))
		I.leke(pj, at, 0.8, [Color("2C1D15"), Color("4B3423"), Color("7D5E40")], 0.06, 3.0, 0.8, yr * 2.2)
		LazyFx.g("IntonV2").ciz(pj, at + UP * 5.0, at + UP * 0.2, 0.18, 0.35, FUM)
		for q in [-1.0, 1.0]:
			Y._yay_dalga(pj, at + UP * 0.2, yr * q, yr.cross(UP), 0.5, 3.2, 0.8, 0.30, 0.26, FUM)
		Y._tas(pj, at, 16, 8.0, 0.16)
		for k in 7:
			var a = TAU * k / 7.0
			Y._toz(pj, at + Vector3(cos(a), 0.3, sin(a)) * 0.8, 1.2, 0.9, Vector3(cos(a), 0.4, sin(a)) * 2.0)
		Sfx.play("clink", at, 0.6)
		pj.shake(0.35)
		if cc == null or not pj.live(cc):
			return
		for e in pj.enemies_near(cc, at, 2.0):
			e.take_hit(pj.inf(cc, id, 2.0, {"knock": 3.0, "launch": -3.0, "kind": "heavy", "bleed": 3.0, "stun": 0.6, "hitstop": 0.12, "pierce_guard": true})))


# ================================================================== 034 Ito Fūsha
static func fuma_ito_fusha(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var id = "fuma_ito_fusha"
	var tt = pj.tg(c, t, 18.0)
	var d = pj._face(c, tt)
	pj.anim(c, "throw", 1.6)
	if tt == null:
		return
	var cw = weakref(c)
	var tw = weakref(tt)
	var sh = cark(0.7, {"hiz": 5.0})
	var el0: Vector3 = pj.hand_pos(c)
	pj.scene_add(sh, el0)
	iz(pj, sh, 1.0, 0.7, 0.10)
	var sg = d.cross(UP)
	var S = []   # tele dolanan noktalar (hedefe göre)
	var gr = {"k": 0.0}
	tel(pj, 1.02, func(_u: float) -> Array:
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not is_instance_valid(cc) or not is_instance_valid(x) or not is_instance_valid(sh):
			return []
		var a: Vector3 = pj.hand_pos(cc)
		var b: Vector3 = x.global_position + S[0] if S.size() > 0 else sh.global_position
		var o = []
		var gev = 1.0 - smoothstep(0.26, 0.42, gr["k"])   # hedefi geçince gevşek yay gerilir
		for i in 14:
			var s = i / 13.0
			o.append(a.lerp(b, s) - UP * sin(PI * s) * 0.75 * gev + sg * sin(PI * s) * 0.5 * gev)
		for q in S:
			o.append(x.global_position + q)
		if S.size() > 0:
			o.append(sh.global_position)
		return o)
	pj.every(1.0, 1.0 / 60.0, func(i, k):
		var x = tw.get_ref()
		var cc = cw.get_ref()
		if not is_instance_valid(sh) or cc == null or x == null or not is_instance_valid(x):
			return
		gr["k"] = k
		var m: Vector3 = x.global_position
		if k < 0.28:   # hedefin yanından geçer
			sh.global_position = el0.lerp(m + d * 1.8 + sg * 1.5 + UP * 1.1, k / 0.28)
		else:   # tel gerilir, çark ters yöne döner ve dolanır
			var q = (k - 0.28) / 0.72
			var a0 = atan2((d * 1.8 + sg * 1.5).z, (d * 1.8 + sg * 1.5).x)
			var a = a0 + (TAU * 2.6) * (1.0 - pow(1.0 - q, 1.5)) * signf(sg.cross(d).y)
			var r = lerpf(2.34, 0.55, q)
			sh.global_position = m + Vector3(cos(a) * r, 1.1 + 0.35 * sin(q * 7.0), sin(a) * r)
			if i % 2 == 0:
				S.append(Vector3(cos(a) * minf(r, 0.42 + 0.10 * (1.0 - q)), 0.65 + q * 0.7, sin(a) * minf(r, 0.42 + 0.10 * (1.0 - q)))), func():
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if is_instance_valid(sh):
			sh.queue_free()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		var h = I.boy(x)
		var hel = {"g": 1.35}
		var kx := [x]
		var kc := [cc]
		tel(pj, 1.5, func(u: float) -> Array:   # rakibe dolanmış sarmal: çekişle sıkışır, uçları ele gergin
			var y = VFX.canli(kx)
			var z = VFX.canli(kc)
			if y == null or not y.is_inside_tree():
				return []
			var g = lerpf(1.45, 0.92, smoothstep(0.0, 0.08, u))
			var o = []
			if z != null and u < 0.35:
				o.append(pj.hand_pos(z))
			for i in 52:
				var s = i / 51.0
				var a = s * TAU * 3.0
				o.append(y.global_position + Vector3(cos(a) * 0.36 * g, h * (0.34 + s * 0.40), sin(a) * 0.36 * g) * Vector3(h / 1.8, 1, h / 1.8))
			return o, 0.045)
		pj.anim(cc, "push", 2.0)
		var cp: Vector3 = x.global_position + UP * 1.0
		for k in 3:
			kesik(pj, cp + UP * (k - 1) * 0.35, d.rotated(UP, k * 1.1), 0.7)
		I.sac(pj, I.kiymik_mesh(), [Color("4A0A0E"), Color("8C1A1C"), Color("C8403A")], cp, 10, 3.0, 0.5, 0.06, {"dus": 10.0})
		pj.st(x, "bind", 1.5)
		Sfx.play("clink", x.global_position, 1.3)
		x.take_hit(pj.inf(cc, id, 1.4, {"knock": 0.0, "kind": "heavy", "bleed": 4.0, "hitstop": 0.08, "pierce_guard": true})))


# ================================================================== 035 Bakufū Shuriken
static func fuma_bakufu_shuriken(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.7)
	var id = "fuma_bakufu_shuriken"
	var tt = pj.tg(c, t, 24.0)
	pj._face(c, tt)
	pj.anim(c, "throw", 1.6)
	var cw = weakref(c)
	var from: Vector3 = pj.hand_pos(c)
	var kap = Node3D.new()
	var sh = cark(0.9, {"hiz": 5.0, "kagit": true})
	kap.add_child(sh)
	var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 28.0, kap, pj.inf(c, id, 0.6, {"knock": 2.0, "kind": "heavy", "hitstop": 0.04}), tt, false, 1.4, func(p, _hn):
		var s = cark(0.9, {"kagit": true, "sabit": true})   # saplanır; kâğıt uçları tutuşur, ateş iç pime yürür
		pj.scene_add(s, p)
		s.rotation = Vector3(0.9, randf() * TAU, 0.3)
		kesik(pj, p, Vector3.FORWARD, 0.9)
		for k in 4:
			var pv = s.get_node("don/kagit%d" % k)
			var f = I.nokta(pj, Vector3(-0.32, 0.04, -0.20), 0.16, ATES, 0.04, 0.28 + k * 0.03, 0.08, {"yildiz": 0.3, "ana": pv})
			f.scale = Vector3.ONE * 0.15
			var w = f.create_tween()
			w.tween_property(f, "position", Vector3(0, 0.05, 0.0), 0.20)
			w.tween_property(f, "global_position", s.global_position, 0.18 - k * 0.02)
			w.parallel().tween_property(f, "scale", Vector3.ONE * 0.26, 0.16)
		pj.after(0.45, func():
			if is_instance_valid(s):
				s.queue_free()
			_kagit_patla(pj, p, 2.6)
			Sfx.play("boom", p, 0.9)
			pj.shake(0.35)
			var c2 = cw.get_ref()
			if c2 != null and pj.live(c2):
				for e in pj.enemies_near(c2, p, 3.2):
					var v: Vector3 = e.global_position - p
					v.y = 0
					e.take_hit(pj.inf(c2, id, 1.4, {"knock": 12.0, "launch": 4.0, "kind": "heavy", "burn": 2.0, "element": "katon", "hitstop": 0.08, "dir": v.normalized() if v.length() > 0.1 else UP}))))
	pr.radius = 0.7
	iz(pj, kap, 1.4, 1.0, 0.18)
	Sfx.play("whoosh", from, 1.0)


## Kâğıt patlaması: dört koldan açılan alev yaprakları, yanan kâğıt parçaları, koyu duman
static func _kagit_patla(pj, p: Vector3, r: float) -> void:
	I.nokta(pj, p, r * 1.3, [Color("F0843A"), Color("FFD884"), Color("FFFBE8")], 0.02, 0.05, 0.16, {"yildiz": 0.35})
	for k in 14:
		var a = TAU * k / 14.0 + randf_range(-0.12, 0.12)
		var d = Vector3(cos(a), randf_range(-0.25, 0.85), sin(a)).normalized()
		var L = r * (1.0 if k % 4 < 2 else 0.66) * randf_range(0.85, 1.1)
		var y = d.cross(UP).normalized() * L * 0.16 * (1.0 if k % 2 else -1.0)
		var n = I.mi(I.boru([d * 0.1, d * L * 0.40 + y, d * L * 0.75 + y * 1.4 + UP * 0.15, d * L + UP * 0.35], [r * 0.10, r * 0.17, r * 0.11, 0.01], 9), I.mat("govde", ATES if k % 3 else [Color("4A1710"), Color("C2502A"), Color("FFC070")]))
		I.koy(pj, n, p)
		n.set_instance_shader_parameter("parla", 0.15)
		I.git(n, "bas", 0.0, 1.0, 0.10)
		I.git(n, "kuy", 0.0, 1.0, 0.26, 0.10)
		I.sil(n, 0.42)
	I.sac(pj, I.kiymik_mesh(), [Color("7A2A14"), Color("E9DCB4"), Color("FFFBEA")], p, 20, 6.0, 1.1, 0.10, {"dus": 3.0})
	for k in 8:
		var a = TAU * k / 8.0
		Y._toz(pj, p + Vector3(cos(a), 0.3, sin(a)) * r * 0.35, 1.3, 1.1, Vector3(cos(a), 0.9, sin(a)) * 1.5, [Color("2A2422"), Color("5A4A42"), Color("A08A78")], 0.75)
	I.leke(pj, pj.gp(p), r * 0.8, [Color("1C1512"), Color("33261E"), Color("5A412C")], 0.08, 4.0, 1.0)


# ================================================================== 036 Kaeshi Fūsha
static func fuma_kaeshi_fusha(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.6)
	var id = "fuma_kaeshi_fusha"
	var tt = pj.tg(c, t, 16.0)
	var d = pj._face(c, tt)
	pj.anim(c, "throw", 1.4)
	var cw = weakref(c)
	var spots = []
	var gs = {"v": false, "t": 0.0}
	for k in 3:
		var p: Vector3 = pj.gp(c.global_position + d * (3.0 + k * 1.5) + d.cross(UP) * (k - 1) * 1.8)
		var sh = cark(0.6, {"sabit": true})
		var a: Vector3 = pj.hand_pos(c)
		pj.scene_add(sh, a)
		sh.rotation = Vector3(PI * 0.5, randf() * TAU, 0.2)
		var w = sh.create_tween()
		w.tween_interval(k * 0.05)
		w.tween_property(sh, "global_position", p + UP * 0.25, 0.14)
		w.tween_callback(func():
			I.leke(pj, p, 0.40, [Color("2C1D15"), Color("4B3423"), Color("7D5E40")], 0.05, 6.0, 0.5, d * 0.8)
			Y._tas(pj, p, 5, 3.5, 0.08))
		spots.append([sh, p])
	# üç saplama noktası arasında yere yatan teller; el çekince yerden kalkar
	for k in 4:
		tel(pj, 6.3, func(_u: float) -> Array:
			var cc = cw.get_ref()
			if cc == null or not is_instance_valid(cc) or gs["t"] > 1.0:
				return []
			var A = spots[k - 1][0] if k > 0 else null
			var Bn = spots[k % 3][0]
			if (k > 0 and not is_instance_valid(A)) or not is_instance_valid(Bn):
				return []
			var a: Vector3 = A.global_position if k > 0 else pj.hand_pos(cc)
			var b: Vector3 = Bn.global_position
			var kal = gs["t"]
			var o = []
			for i in 14:
				var s = i / 13.0
				var q = a.lerp(b, s)
				var yer = pj.gp(q).y + 0.04
				var yat = lerpf(q.y, yer, sin(PI * s) if k == 0 else minf(1.0, sin(PI * s) * 3.0))
				q.y = lerpf(yat, q.y + sin(PI * s) * 0.5 * kal * (1.0 - kal), smoothstep(0.0, 0.35, kal))
				o.append(q)
			return o, 0.03)
	Sfx.play("clink", c.global_position, 0.9)
	pj.every(6.0, 0.1, func(_i, _k):
		var cc = cw.get_ref()
		if gs["v"] or cc == null or not pj.live(cc):
			return
		var foe = null
		for s in spots:
			var near = pj.enemies_near(cc, s[1], 2.6)
			if not near.is_empty():
				foe = near[0]
				break
		if foe == null:
			return
		gs["v"] = true
		pj.anim(cc, "power", 2.2)   # telleri çeker
		Sfx.play("whoosh", foe.global_position, 1.3)
		var fw = weakref(foe)
		pj.create_tween().tween_method(func(u: float): gs["t"] = u, 0.0, 1.05, 0.26)
		for s in spots:
			var sh = VFX.canli([s[0]])
			if sh == null:
				continue
			Y._tas(pj, s[1], 9, 6.0, 0.10)
			Y._toz(pj, s[1] + UP * 0.3, 0.9, 0.6, UP * 0.9)
			iz(pj, sh, 0.27, 0.7, 0.12)
			var p0: Vector3 = sh.global_position
			var kb := [sh]
			var w = sh.create_tween()
			w.tween_method(func(u: float):
				var x = fw.get_ref()
				if is_instance_valid(kb[0]) and x != null and is_instance_valid(x):
					kb[0].global_position = p0.lerp(x.global_position + UP, u * u) + UP * sin(u * PI) * 1.2
					kb[0].get_node("don").rotation.y = u * 16.0, 0.0, 1.0, 0.25)
			w.tween_callback(sh.queue_free)
		pj.after(0.25, func():
			var c2 = cw.get_ref()
			var f2 = fw.get_ref()
			if c2 != null and pj.live(c2) and f2 != null and pj.live(f2):
				for k in 3:
					kesik(pj, f2.global_position + UP * (0.7 + k * 0.35), d.rotated(UP, k * 1.05), 1.0)
				f2.take_hit(pj.inf(c2, id, 1.8, {"knock": 6.0, "launch": 4.0, "kind": "heavy", "bleed": 3.0, "hitstop": 0.1, "pierce_guard": true})), ), func():
		if not gs["v"]:
			for s in spots:
				if is_instance_valid(s[0]):
					s[0].queue_free())


# ================================================================== 037 Chakura no Ito
static func chakura_no_ito(pj, c: Node3D, t: Node3D) -> void:
	var id = "chakura_no_ito"
	var tt = pj.tg(c, t, 12.0)
	if tt == null:
		return
	if tt.has_meta("ito_link_until") and float(tt.get_meta("ito_link_until")) > Game.now():
		return
	pj.busy(c, 0.8)
	pj._face(c, tt)
	pj.anim(c, "push", 1.3)
	var dur_ = 15.0
	tt.set_meta("ito_link_until", Game.now() + dur_)
	c.set_meta("ito_link_until", Game.now() + dur_)
	var cw = weakref(c)
	var tw = weakref(tt)
	var PAL = [Color("3A5C86"), Color("7DB4E0"), Color("F0FAFF")]
	Sfx.play("seal", c.global_position, 1.3)
	var gog = func(n) -> Vector3: return I.kemik(n, "UpperChest", 0.72) - UP * 0.04
	var nb = {"t0": -9.0, "dar": 0.0}
	# göğüsten göğüse çift lif: birbirine dolanır, nabız kabartısı bir uçtan ötekine geçer
	for k in 2:
		I.serit(pj, dur_, 0.085, PAL, func(u: float) -> Array:
			var x = cw.get_ref()
			var y = tw.get_ref()
			if x == null or y == null or not is_instance_valid(x) or not is_instance_valid(y) or not y.is_inside_tree() or float(y.get_meta("ito_link_until", 0.0)) < Game.now():
				return []
			var a: Vector3 = gog.call(x)
			var b: Vector3 = gog.call(y)
			var v = b - a
			var sg = v.cross(UP).normalized() if v.length() > 0.1 else Vector3.RIGHT
			var ts = Time.get_ticks_msec() * 0.001
			var nq = (ts - nb["t0"]) / 0.5
			var ac = smoothstep(0.0, 0.012, u)
			var o = []
			for i in 33:
				var s = i / 32.0 * ac
				var f = s * 7.0 + ts * 1.4 + PI * k
				var kb = 0.07 * sin(PI * s) + 0.16 * exp(-pow((s - nq) / 0.07, 2.0))
				o.append(a + v * s + (sg * cos(f) + UP * sin(f)) * kb - UP * sin(PI * s) * 0.10 * (1.0 - nb["dar"]))
			return o, {"incel": 0.25})
	Combat.popup_text(tt.global_position + UP * 2.6, "Kalpler bağlandı!", Color(0.55, 0.75, 1.0))
	for z in [c, tt]:
		I.nokta(pj, gog.call(z), 0.6, PAL, 0.04, 0.06, 0.25, {"yildiz": 0.7})
	var last := [float(c.hp), float(tt.hp)]
	var beat := [0.0, 0]
	pj.every(dur_, 0.1, func(_i, _k):
		var x = cw.get_ref()
		var y = tw.get_ref()
		if x == null or y == null or not is_instance_valid(x) or not is_instance_valid(y):
			return
		var xd = x.is_dead()
		var yd = y.is_dead()
		if xd != yd:
			# biri öldü: öteki de (kanon); güçlü hedef direnir
			var v = y if xd else x
			var killer = x if xd else y
			if not v.is_dead():
				v.take_hit({"dmg": float(v.max_hp) * 3.0, "attacker": killer, "execute": true, "sure": true, "knock": 0.0, "kind": "light", "hitstop": 0.0, "jutsu": id})
				I.nokta(pj, gog.call(v), 1.5, PAL, 0.02, 0.10, 0.40, {"yildiz": 0.8})
			x.set_meta("ito_link_until", 0.0)
			y.set_meta("ito_link_until", 0.0)
			return
		if xd or float(y.get_meta("ito_link_until", 0.0)) < Game.now():
			return
		var dx = last[0] - float(x.hp)
		var dy = last[1] - float(y.hp)
		if dx > 0.5:
			y.take_hit({"dmg": dx, "attacker": x, "sure": true, "knock": 0.0, "kind": "light", "hitstop": 0.0, "jutsu": id})
		if dy > 0.5:
			x.take_hit({"dmg": dy, "attacker": y, "sure": true, "knock": 0.0, "kind": "light", "hitstop": 0.0, "jutsu": id})
		last[0] = float(x.hp)
		last[1] = float(y.hp)
		nb["dar"] = maxf(0.0, nb["dar"] - 0.2)
		beat[0] -= 0.1
		if beat[0] <= 0.0 or dx > 0.5 or dy > 0.5:   # ortak kalp atışı: bir göğüste doğar, lif boyunca ötekine varır
			beat[0] = 0.85
			nb["t0"] = Time.get_ticks_msec() * 0.001
			if dx > 0.5 or dy > 0.5:
				nb["dar"] = 1.0
			I.nokta(pj, gog.call(x), 0.34, PAL, 0.04, 0.05, 0.25)
			pj.after(0.46, func():
				var y2 = tw.get_ref()
				if y2 != null and is_instance_valid(y2) and y2.is_inside_tree():
					I.nokta(pj, gog.call(y2), 0.34, PAL, 0.04, 0.05, 0.25)), Callable())
