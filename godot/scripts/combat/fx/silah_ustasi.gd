class_name SilahUstasi
## Efsane Yolu: Silah Ustası (029-034, 039-041). Silahlar oyunun gerçek Blender silahları; pençe, ejder, topuz, krater plan/blender/kuchiyose/silah_ek.py.
## Hasar, menzil, bekleme ve süreler eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const K = preload("res://scripts/combat/fx/kuchi_fx.gd")
const YS = preload("res://scripts/combat/fx/lib/yilan_suru.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const CELIK := [Color("3A4252"), Color("AEB9CC"), Color("FFFFFF")]
const TEL := [Color("5C6478"), Color("C9D2E2"), Color("FFFFFF")]
const KAGIT := [Color("8E7A56"), Color("E8DCBE"), Color("FFFBEE")]
const GOLGE := [Color("120D10"), Color("2E2422"), Color("5A463A")]
## uzun ve kısa siluetler sırayla
const SIL := ["kunai", "nodachi", "sai", "mizrak", "senbon", "katana", "fuma_shuriken", "wakizashi", "ono", "kama", "kusarigama", "tonfa"]
const AGIR := ["fuma_shuriken", "ono", "kusarigama"]
const DONER := ["fuma_shuriken", "el_shuriken"]
const TAKLA := ["kusarigama", "ono", "kama", "tonfa"]


# ------------------------------------------------------------------ parçalar
static func _sil(ad: String) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = CharacterModel.weapon_mesh(ad)
	return m


static func _gizli() -> Array:
	return [Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), Vector3.ZERO), 0.0, 0.0]


## Bıçak sırtından geçen tek ince ışık
static func _parla(pj, p: Vector3, y: Vector3, L: float, dur := 0.12) -> void:
	var b := Basis(Quaternion(UP, y.normalized())) if absf(y.normalized().y) < 0.999 else Basis.IDENTITY
	I.suru(pj, I.kiymik_mesh(), CELIK, 1, dur, func(_i: int, u: float) -> Array:
		return [Transform3D(b * Basis.from_scale(Vector3(0.28, L * (0.3 + 0.7 * u), 0.28)), p + y.normalized() * L * 0.3 * (u - 0.5)), 1.0, sin(u * PI)])


## Saplanma: bedende / metalde tek kıymık, toprakta küçük topraklar
static func _kirik(pj, p: Vector3, d: Vector3, hedefte: bool) -> void:
	if hedefte:
		I.sac(pj, I.kiymik_mesh(), CELIK, p, 1, 5.0, 0.35, 0.16, {"yon": -d + UP * 0.6, "dus": 9.0, "uzun": 1.8})
	else:
		Y._tas(pj, p, 3, 2.6, 0.06, -d)


## Gerçek silah modeliyle mermi (ucu +Z, mermi -Z'ye uçar)
static func _at(pj, c: Node3D, id: String, ad: String, from: Vector3, to: Vector3, hiz: float, mul: float, hedef, ek := {}, olcek := 1.0):
	var tut := MeshInstance3D.new()
	var m := _sil(ad)
	tut.add_child(m)
	m.rotation.y = PI
	m.scale = Vector3.ONE * olcek
	var info: Dictionary = pj.inf(c, id, mul, {"knock": 2.0, "kind": "light", "hitstop": 0.02}).merged(ek, true)
	var pr = pj.shot(c, from, (to - from).normalized(), hiz, tut, info, hedef, false, from.distance_to(to) / hiz + 0.6)
	pr.radius = 0.35
	pr.stick = true
	if ad in DONER:
		pr.spin = Vector3(0, 28.0, 0)
	elif ad in TAKLA:
		pr.spin = Vector3(-20.0, 0, 0)
	return pr


## Uçan silahların arkasında daralan ince izler: tek ağda, en çok n silah. L'ye [mermi, çıkış yeri] eklenir
static func _izler(pj, L: Array, n: int, dur: float, uz: float, kal: float, pal := CELIK) -> void:
	var W := []
	for i in n:
		W.append(null)
	I.suru(pj, I.kiymik_mesh(), pal, n, dur, func(i: int, _u: float) -> Array:
		if i >= L.size():
			return _gizli()
		if W[i] == null:
			W[i] = weakref(L[i][0])
		var x = W[i].get_ref()
		if x == null or not is_instance_valid(x) or x.dead:
			return _gizli()
		var v: Vector3 = x.vel
		if v.length() < 0.1:
			return _gizli()
		var y := v.normalized()
		var s: float = minf(uz, x.global_position.distance_to(L[i][1]))
		var b := Basis(Quaternion(UP, y)) if absf(y.y) < 0.999 else Basis(Vector3.RIGHT, PI if y.y < 0.0 else 0.0)
		return [Transform3D(b * Basis.from_scale(Vector3(kal, maxf(s, 0.01), kal)), x.global_position - y * s * 0.5), 0.75, 0.8])


static func _bakla() -> Array:   # [ağ, uzunluk, uzun ekseni Y'ye çeviren temel]
	return I.cached("su_bakla", func() -> Array:
		var g: MeshInstance3D = K.parca("zincir", "bakla")
		var a: Vector3 = g.mesh.get_aabb().size
		var b := Basis.IDENTITY
		if a.z >= a.x and a.z >= a.y:
			b = Basis(Vector3.RIGHT, -PI * 0.5)
		elif a.x >= a.y:
			b = Basis(Vector3(0, 0, 1), PI * 0.5)
		var o := [g.mesh, maxf(a.x, maxf(a.y, a.z)), b, g.material_override]
		g.free()
		return o)


## Gerçek baklalı zincir: yol(el) -> dünya noktaları (boş = gizli); baklalar eşit aralıkla dizilir
static func _zincir(pj, dur: float, n: int, s: float, yol: Callable) -> MultiMeshInstance3D:
	var B: Array = _bakla()
	var ar: float = B[1] * s * 0.74
	var tb: Basis = B[2]
	var st := {"P": [], "u": -1.0, "L": [0.0]}
	var x := I.suru(pj, B[0], CELIK, n, dur, func(i: int, u: float) -> Array:
		if u != st["u"]:
			st["u"] = u
			st["P"] = yol.call(u * dur)
			var l := [0.0]
			for q in range(1, st["P"].size()):
				l.append(l[q - 1] + (st["P"][q] as Vector3).distance_to(st["P"][q - 1]))
			st["L"] = l
		var P: Array = st["P"]
		var L: Array = st["L"]
		if P.size() < 2:
			return _gizli()
		var top: float = L[L.size() - 1]
		var gap := maxf(ar, top / n)
		var w := (i + 0.5) * gap
		if w > top:
			return _gizli()
		var k := 1
		while k < L.size() - 1 and L[k] < w:
			k += 1
		var a: Vector3 = P[k - 1]
		var b: Vector3 = P[k]
		var y := (b - a).normalized() if a.distance_to(b) > 0.0001 else UP
		var bz := Basis(Quaternion(UP, y)) if absf(y.y) < 0.999 else Basis(Vector3.RIGHT, PI if y.y < 0.0 else 0.0)
		return [Transform3D(bz * Basis(UP, PI * 0.5 * (i % 2)) * Basis.from_scale(Vector3(1, gap / ar, 1) * s) * tb, a.lerp(b, (w - L[k - 1]) / maxf(L[k] - L[k - 1], 0.0001))), 1.0, 1.0])
	x.material_override = B[3]
	return x


static func _sark(a: Vector3, b: Vector3, sag: float, n := 14) -> Array:   # iki uç arası sarkan eğri
	var o := []
	for i in n + 1:
		var s := i / float(n)
		o.append(a.lerp(b, s) + Vector3.DOWN * sag * 4.0 * s * (1.0 - s))
	return o


static func _pence() -> Array:   # [kök, tırnak menteşeleri]
	var kok := Node3D.new()
	kok.add_child(K.parca("silah_ek", "gobek"))
	var T := []
	for j in 3:
		var a := Node3D.new()
		kok.add_child(a)
		a.rotation.z = j * TAU / 3.0
		var t: MeshInstance3D = K.parca("silah_ek", "tirnak")
		t.position = Vector3(0, 0.09, 0)
		a.add_child(t)
		T.append(t)
	return [kok, T]


# ------------------------------------------------------------------ 029 Kuchiyose: Buki Rensō
static func buki_kuchiyose(pj, c: Node3D, t: Node3D) -> void:
	var d: Vector3 = Jutsu._aim(c, t)
	pj.busy(c, 1.2)
	var sc: Node3D = pj._held(c)
	if sc == null:
		sc = pj.hold_scroll(c, 1.3, 0.42, 0.7)
		pj.fade_free(sc, 1.3, 0.25)
	# parşömen kalça hizasında, iki elin arasında gergin
	var R := {"RightUpperArm": Vector3(-0.55, -0.80, 0.22), "RightLowerArm": Vector3(-0.30, -0.12, 0.95)}
	var L := {"LeftUpperArm": Vector3(0.55, -0.80, 0.22), "LeftLowerArm": Vector3(0.30, -0.12, 0.95)}
	J.poz(pj, c, 1.2, 0.18, [J.K(0.0, 0.16, 14, 4, R, L, LG.FIGHT), J.K(0.16, 0.30, -10, 8, R, L, LG.LOW), J.K(1.0, 0.30, 8, 8, R, L, LG.LOW), J.K(1.2, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("th_paper", sc.global_position, 1.1)
	var tt = pj.tg(c, t, 35.0)
	var sk := [sc]
	var tk := [tt]
	var iz := []
	_izler(pj, iz, SIL.size(), 1.9, 1.5, 0.16)
	for k in SIL.size():
		var ad: String = SIL[k]
		var bk := Vector3(randf_range(-0.15, 0.15), randf_range(-0.3, 0.3), -0.15)
		pj.after(0.08 + k * 0.07, func():   # önce biçimi kâğıttan çıkar, bir an okunur
			var s = VFX.canli(sk)
			if s == null or not pj.live(c):
				return
			var m := _sil(ad)
			pj.scene_add(m, s.global_position + s.global_basis * bk)
			pj.toward(m, -d)
			var tw := m.create_tween().set_parallel()
			m.scale = Vector3(0.6, 0.6, 0.05)
			tw.tween_property(m, "scale", Vector3.ONE, 0.09).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
			tw.tween_property(m, "global_position", m.global_position + d * 0.25, 0.10)
			tw.chain().tween_callback(m.queue_free))
		pj.after(0.18 + k * 0.07, func():
			var s = VFX.canli(sk)
			if s == null or not pj.live(c):
				return
			var h = VFX.canli(tk)
			if h != null and not pj.live(h):
				h = null
			var bas: Vector3 = s.global_position + s.global_basis * bk + d * 0.25
			var son: Vector3 = bas + d * 30.0 + Vector3(randf_range(-2, 2), randf_range(-1, 1), randf_range(-2, 2))
			if h != null:
				son = h.global_position + UP * h.height * 0.5 + Vector3(randf_range(-0.6, 0.6), randf_range(-0.3, 0.4), randf_range(-0.6, 0.6))
			var pr = _at(pj, c, "buki_kuchiyose", ad, bas, son, 48.0, 0.45 if ad in AGIR else 0.28, h)
			pr.on_hit = func(p: Vector3, tg: Node3D) -> void: _kirik(pj, p, d, tg != null)
			iz.append([pr, bas])
			_parla(pj, bas + d * 0.4, d, 0.9)
			Sfx.play("throw_kunai", bas, randf_range(0.9, 1.3), 0.6))


# ------------------------------------------------------------------ 030 Kuchiyose: Tessō Kusari
static func tesso_kusari(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 26.0)
	var from: Vector3 = pj.hand_pos(c, true)
	var to: Vector3 = tt.global_position + UP * tt.height * 0.5 if tt else pj.gp(Jutsu._aim_ground(c, t, 18.0, 26.0)) + UP * 0.2
	pj.busy(c, 0.9)
	J.poz(pj, c, 0.95, 0.08, [J.K(0.0, 0.24, -34, 4, J.C_R, J.V_L, LG.SHIFT), J.K(0.08, 0.30, 30, 16, J.V_R, J.C_L, LG.STEPIN), J.K(0.36, 0.30, 26, 12, J.V_R, J.C_L, LG.PIVOT), J.K(0.52, 0.42, -30, -8, J.C_R, J.C_L, LG.SHIFT), J.K(0.95, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var dv: Vector3 = (to - from).normalized() if (to - from).length() > 0.01 else c.face_dir()
	var sc: Node3D = pj.scroll_node(0.30, 0.42)
	pj.scene_add(sc, from + dv * 0.22)
	pj.toward(sc, dv)
	pj.scroll_len(sc, 0.05)
	var stw := sc.create_tween()
	stw.tween_method(func(v: float): pj.scroll_len(sc, v), 0.05, 0.40, 0.06)
	stw.tween_interval(0.36)
	stw.tween_method(func(v: float): pj.scroll_len(sc, v), 0.40, 0.03, 0.12)
	stw.tween_callback(sc.queue_free)
	var pn: Array = _pence()
	var claw: Node3D = pn[0]
	var T: Array = pn[1]
	pj.scene_add(claw, from)
	pj.toward(claw, to - from)
	claw.scale = Vector3.ONE * 1.5
	var ac := func(v: float):
		for x in T:
			if is_instance_valid(x):
				x.rotation.x = v
	ac.call(-0.30)
	var kc := [c]
	var kk := [claw]
	var an := {"vur": -1.0}
	var tz := {"el": 0.0}
	var ys: Vector3 = dv.cross(UP).normalized()
	_zincir(pj, 1.25, 96, 0.55, func(el: float) -> Array:
		tz["el"] = el
		var x = VFX.canli(kk)
		var y = VFX.canli(kc)
		if x == null or y == null:
			return []
		var a: Vector3 = pj.hand_pos(y, true)
		var b: Vector3 = x.global_position + x.global_basis.z.normalized() * 0.30
		var L := a.distance_to(b)
		var sag := L * 0.16 * (1.0 - smoothstep(0.05, 0.21, el))      # peşinden doğrulur
		var P := _sark(a, b, sag, 22)
		if an["vur"] >= 0.0:                                            # gerilim pençeden ele koşar
			var q: float = 1.0 - (el - an["vur"]) / 0.17
			for i in P.size():
				var s := i / 22.0
				P[i] += (UP + ys * 0.5) * 0.34 * exp(-pow((s - q) / 0.10, 2.0)) * sin(s * PI)
		return P)
	Sfx.play("chain", from, 1.2)
	var a1 := claw.create_tween()
	a1.tween_interval(0.05)
	a1.tween_method(ac, -0.30, 1.0, 0.10).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var tw := claw.create_tween()
	tw.tween_property(claw, "global_position", to, 0.22)
	tw.tween_callback(func():
		var a2: Tween = claw.create_tween()
		a2.tween_method(ac, 1.0, -0.22, 0.07).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
		an["vur"] = tz["el"]
		Sfx.play("clink", to, 0.7)
		if tt and pj.live(tt):
			pj.hit(c, to, tt.radius + 0.5, pj.inf(c, "tesso_kusari", 0.7, {"knock": 0.0, "kind": "heavy", "hitstop": 0.06}))
			pj.st(tt, "bind", 0.6)
			Combat.popup_text(to + UP, "Zincirlendi!", Color(0.85, 0.85, 0.9))
			_kirik(pj, to, dv, true)
			pj.after(0.15, func():
				if pj.live(tt) and is_instance_valid(c):
					pj.pull_to(c, tt, 0.35, 1.4)
					pj.st(tt, "stun", 2.0)
					var g0: Vector3 = pj.gp(tt.global_position)
					var back: Vector3 = c.global_position - tt.global_position
					back.y = 0.0
					if back.length() > 0.1:   # sürüklenen ayakların izi
						I.leke(pj, g0 + back * 0.35, 0.22, GOLGE, 0.35, 3.0, 0.8, back.normalized() * back.length() * 1.6)
						Y._toz(pj, g0 + UP * 0.15, 0.6, 0.7, back.normalized() * 1.4, Y.YER, 0.6))
			var kt := [tt]
			pj.every(0.6, 1.0 / 60.0, func(_i, _k):
				var x = VFX.canli(kk)
				var h = VFX.canli(kt)
				if x != null and h != null and pj.live(h):
					x.global_position = h.global_position + UP * h.height * 0.5, func():
				var x = VFX.canli(kk)
				if x != null:
					x.queue_free())
		else:
			var g: Vector3 = pj.gp(to)
			Y._tas(pj, g, 7, 3.5, 0.13, -dv + UP)
			Y._ezik(pj, g, 0.6, 3.0)
			if not is_instance_valid(c):
				claw.queue_free()
				return
			var start: Vector3 = c.global_position   # kanca: seni zincirin ucuna çeker
			if c is Player:
				c.combat.invuln = 0.4
			pj.every(0.35, 1.0 / 40.0, func(_i, k):
				var y = VFX.canli(kc)
				if y != null:
					y.global_position = start.lerp(pj.gp(to), k) + UP * sin(k * PI) * 2.0, func():
				var x = VFX.canli(kk)
				if x != null:
					x.queue_free()))


# ------------------------------------------------------------------ 031 Sōshōryū
const EJDER_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque;
uniform vec3 c0 : source_color = vec3(0.5);
uniform vec3 c1 : source_color = vec3(0.9);
uniform vec3 c2 : source_color = vec3(1.0);
instance uniform float ac = 0.0;
instance uniform float dus = 0.0;
varying vec3 wn;
""" + I.GUR + """
void vertex() {
	float s = UV.x;
	float pr = floor(s * 15.0);
	float h1 = ih(vec3(pr, 3.0, 7.0));
	vec2 dr = normalize(VERTEX.xz + vec2(0.0001, 0.0));
	float kv = sin(s * 34.0 - TIME * 7.0);
	VERTEX.xz += dr * kv * 0.22 * (1.0 - dus);
	VERTEX.y += cos(s * 27.0 - TIME * 6.0) * 0.16 * (1.0 - dus);
	float d = clamp(dus * 1.5 - (1.0 - s) * 0.4, 0.0, 1.2);        // baş tarafı önce çözülür
	VERTEX.y -= d * d * (9.0 + 7.0 * h1);
	VERTEX.xz += dr * d * (1.2 + 2.4 * h1) + vec2(sin(d * 9.0 + pr * 2.0), cos(d * 8.0 + pr)) * d * 0.7;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL + vec3(0.0, sin(d * 11.0 + pr) * d * 2.0, 0.0), 0.0)).xyz);
}
void fragment() {
	float s = UV.x, y = UV.y;
	if (s > ac) { discard; }
	float ky = min(y, 1.0 - y);
	float ds = abs(fract(s * 46.0) - 0.5) * 2.0;                      // yelenin kesik kâğıt dişleri
	if (ky < 0.16 * ds && s > 0.03) { discard; }
	if (s < 0.05 && abs(y - 0.5) > s * 10.0) { discard; }              // kuyruk ucu sivri
	if (dus > 0.001 && fract(s * 15.0) < 0.10 * step(0.02, dus)) { discard; }
	float fr = FRONT_FACING ? 1.0 : 0.0;
	float is = clamp(dot(wn * (fr * 2.0 - 1.0), normalize(vec3(0.45, 0.80, 0.40))) * 0.5 + 0.5, 0.0, 1.0);
	vec3 c = mix(c0, c1, smoothstep(0.28, 0.42, is));
	c = mix(c, c2, smoothstep(0.66, 0.76, is));
	float katla = smoothstep(0.06, 0.0, abs(fract(s * 23.0) - 0.5));   // katlama çizgisi
	c = mix(c, c0, katla * 0.55);
	vec3 kr = mix(vec3(0.42, 0.06, 0.05), vec3(0.80, 0.20, 0.13), smoothstep(0.3, 0.6, is));
	c = mix(c, kr, smoothstep(0.24, 0.21, ky));                        // kırmızı kenar
	c = mix(c, vec3(0.80, 0.58, 0.18), smoothstep(0.03, 0.02, abs(ky - 0.255)));
	vec2 g = vec2(s * 150.0, y * 9.0);                                  // sütun sütun yazı
	float n = ih(vec3(floor(g), 5.0));
	vec2 f = abs(fract(g) - 0.5);
	float yz = step(0.42, n) * step(0.30, ky) * step(f.x, 0.16 + 0.22 * fract(n * 7.0)) * step(f.y, 0.40 - 0.24 * fract(n * 13.0));
	c = mix(c, vec3(0.10, 0.07, 0.07), yz * 0.9);
	ALBEDO = c;
}
"""


static func _hx(s: float, ph: float) -> Vector3:
	var a := ph + s * TAU * 2.2
	var r := 2.4 + s * 0.6
	return Vector3(cos(a) * r, s * 16.5 - 0.3, sin(a) * r)


static func _ejder_ag(ph: float) -> ArrayMesh:
	return I.cached("su_ejder%d" % int(ph * 100.0), func() -> ArrayMesh:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for q in 15:                       # on beş ayrı kâğıt parçası: sonda birbirinden kopar
			for i in 12:
				for w in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
					var s: float = (q + (i + w[0]) / 12.0 * 0.9999) / 15.0
					var p := _hx(s, ph)
					var yn := (_hx(s + 0.002, ph) - _hx(s - 0.002, ph)).normalized()
					var ds := Vector3(p.x, 0, p.z).normalized()
					var en := yn.cross(ds).normalized()
					st.set_uv(Vector2(s, w[1]))
					st.set_normal((ds + en * (w[1] - 0.5) * 0.9).normalized())
					st.add_vertex(p + en * (w[1] - 0.5) * lerpf(0.45, 1.55, smoothstep(0.0, 0.35, s)) + ds * 0.16 * (1.0 - pow(absf(w[1] - 0.5) * 2.0, 2.0)))
		return st.commit())


static func soshoryu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 34.0)
	var aim0: Vector3 = pj.gp(Jutsu._aim_ground(c, t, 12.0, 30.0))
	var tpos := func() -> Vector3: return tt.global_position + UP * tt.height * 0.4 if tt and pj.live(tt) else aim0
	pj.busy(c, 3.2)
	if c is Player:
		c.combat.invuln = 3.2
	var base: Vector3 = c.global_position
	Sfx.play("th_paper", base, 0.7)
	# iki parşömen zıt yöne savrulur, sonra kollar açık döner
	var A := {"RightUpperArm": Vector3(-0.98, 0.10, 0.10), "RightLowerArm": Vector3(-0.96, 0.22, 0.10)}
	var B := {"LeftUpperArm": Vector3(0.98, 0.10, 0.10), "LeftLowerArm": Vector3(0.96, 0.22, 0.10)}
	var X := {"RightUpperArm": Vector3(0.45, -0.25, 0.85), "RightLowerArm": Vector3(0.90, 0.25, 0.30)}
	var Z := {"LeftUpperArm": Vector3(-0.45, -0.25, 0.85), "LeftLowerArm": Vector3(-0.90, 0.25, 0.30)}
	J.poz(pj, c, 3.0, 0.16, [J.K(0.0, 0.42, 0, 16, X, Z, LG.LOW), J.K(0.08, 0.46, 0, 18, X, Z, LG.LOW), J.K(0.18, 0.05, 0, -8, A, B, LG.HOP), J.K(0.85, 0.05, 0, -4, A, B, LG.HOP), J.K(2.5, 0.05, 0, 6, A, B, LG.HOP), J.K(3.0, 0.2, 0, 8, J.G_R, J.G_L, LG.FIGHT)])
	Y._toz(pj, base + UP * 0.2, 1.1, 0.7, UP * 0.4, Y.YER, 0.6)
	for k in 2:
		var ph := k * PI
		var band := I.mi(_ejder_ag(ph), Y._mal(EJDER_SH, "su_ejder", KAGIT))
		band.extra_cull_margin = 30.0
		pj.scene_add(band, base)
		var bas := Node3D.new()
		bas.add_child(K.parca("silah_ek", "ejder_ust"))
		var alt: MeshInstance3D = K.parca("silah_ek", "ejder_alt")
		bas.add_child(alt)
		pj.scene_add(bas, base)
		var git := func(u: float):       # açılış: hızlı fırlar, tepede yavaşlar
			var rv := 1.0 - pow(1.0 - u, 2.0)
			band.set_instance_shader_parameter("ac", rv)
			var p := _hx(rv, ph)
			var yn := (_hx(rv + 0.01, ph) - p).normalized().lerp((Vector3(p.x, 0, p.z).normalized() + Vector3.DOWN * 0.35).normalized(), smoothstep(0.80, 1.0, u)).normalized()
			bas.global_transform = Transform3D(Basis.looking_at(yn, UP).scaled(Vector3.ONE * lerpf(0.4, 1.75, smoothstep(0.0, 0.3, u))), base + p + UP * sin(u * 30.0) * 0.06)
			alt.rotation.x = -0.12 - 0.55 * smoothstep(0.55, 0.85, u)
		git.call(0.0)
		var tw := bas.create_tween()
		tw.tween_method(git, 0.0, 1.0, 1.0)
		tw.tween_method(func(u: float):      # tepede soluk alıp verir
			alt.rotation.x = -0.45 - 0.22 * sin(u * 26.0)
			bas.rotation.z = 0.12 * sin(u * 11.0 + ph), 0.0, 1.0, 1.55)
		var y0 := {}
		tw.tween_callback(func(): y0["p"] = bas.global_position)
		tw.tween_method(func(u: float):      # boşalan kâğıt baş da katlanıp düşer
			bas.global_position = y0["p"] + Vector3.DOWN * 13.0 * u * u + Vector3(cos(ph), 0, sin(ph)) * 2.0 * u
			bas.rotation.x = -1.1 * u
			bas.scale = Vector3.ONE * 1.75 * (1.0 - smoothstep(0.55, 1.0, u) * 0.97), 0.0, 1.0, 1.15)
		tw.tween_callback(bas.queue_free)
		var tb := band.create_tween()
		tb.tween_interval(2.50)
		tb.tween_method(func(u: float): band.set_instance_shader_parameter("dus", u), 0.0, 1.0, 1.35)
		tb.tween_callback(band.queue_free)
	var TOP := 15.0
	var spin := {"a": float(c.get("facing")) if c.get("facing") != null else 0.0}
	var kc := [c]
	pj.every(2.6, 1.0 / 60.0, func(_i, kk):
		var x: Node3D = VFX.canli(kc)
		if x == null or not pj.live(x):
			return
		var ts: float = kk * 2.6
		x.global_position = base + UP * (TOP * (1.0 - pow(1.0 - clampf(ts / 0.85, 0.0, 1.0), 3.0)) + sin(ts * 5.0) * 0.25 * clampf(ts - 0.85, 0.0, 1.0))
		if "velocity" in x:
			x.velocity = Vector3.ZERO
		spin["a"] += (6.0 + 8.0 * clampf(ts / 0.85, 0.0, 1.0)) / 60.0
		if "facing" in x:
			x.facing = spin["a"]
		elif x.get("model"):
			x.model.rotation.y = spin["a"], func():
		var x: Node3D = VFX.canli(kc)
		if x != null and pj.live(x) and "velocity" in x:
			x.velocity = Vector3(0, -4.0, 0))
	var iz := []
	_izler(pj, iz, 30, 3.6, 4.5, 0.26)
	for k in 30:
		pj.after(0.85 + k * 0.055, func():
			if not pj.live(c):
				return
			var ph := (k % 2) * PI                       # silah sırayla iki ejderin kıvrımından ayrılır
			var from: Vector3 = base + _hx(clampf(0.60 + 0.38 * fposmod(k * 0.618, 1.0), 0.0, 1.0), ph)
			var to: Vector3 = tpos.call() + Vector3(randf_range(-0.7, 0.7), randf_range(-0.3, 0.3), randf_range(-0.7, 0.7))
			var pr = _at(pj, c, "soshoryu", SIL[k % SIL.size()], from, to, 58.0, 0.1, tt if tt and pj.live(tt) else null, {}, 1.25)
			var yn := (to - from).normalized()
			iz.append([pr, from])
			_parla(pj, from, yn, 1.4)
			pr.on_hit = func(p: Vector3, tg: Node3D) -> void:
				pj.hit(c, p, 1.2, pj.inf(c, "soshoryu", 0.1, {"knock": 2.0, "kind": "light"}))
				_kirik(pj, p, yn, tg != null)
			if k % 4 == 0:
				Sfx.play("throw_kunai", from, randf_range(0.9, 1.3), 0.7))
	pj.after(2.55, func():
		var g: Vector3 = pj.gp(tpos.call())
		for q in 5:
			var a := q * 1.257 + randf_range(-0.4, 0.4)
			var y := Vector3(cos(a), 0, sin(a))
			Y._toz(pj, pj.gp(g + y * randf_range(0.8, 2.6)) + UP * 0.25, randf_range(0.7, 1.3), 0.9, y * 0.9 + UP * 0.4, Y.YER, 0.6)
		Sfx.play("th_paper", base + UP * 8.0, 0.6)
		pj.shake(0.4))


# ------------------------------------------------------------------ 032 Kuchiyose: Tekkōsen
static func tekkosen(pj, c: Node3D, t: Node3D) -> void:
	var fd: Vector3 = pj.fwd(c, t)
	pj.busy(c, 0.6)
	var S1 := {"RightUpperArm": Vector3(-0.30, -0.70, 0.64), "RightLowerArm": Vector3(0.10, 0.75, 0.65)}
	var S2 := {"RightUpperArm": Vector3(-0.75, 0.05, 0.66), "RightLowerArm": Vector3(-0.55, 0.30, 0.78)}
	J.poz(pj, c, 0.7, 0.12, [J.K(0.0, 0.34, 28, 8, S1, J.G_L, LG.LOW), J.K(0.08, 0.38, 34, 10, S1, J.G_L, LG.LOW), J.K(0.26, 0.30, -30, 2, S2, J.C_L, LG.PIVOT), J.K(0.7, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var fan := Node3D.new()
	var kn := []
	for k in 7:
		var w: MeshInstance3D = K.parca("yelpaze", "kanat")
		var m: StandardMaterial3D = w.material_override.duplicate()
		m.albedo_color = Color(0.62, 0.64, 0.72) if k % 2 == 0 else Color(0.86, 0.87, 0.92)   # geniş koyu dilimler
		w.material_override = m
		w.scale = Vector3(1.75, 1.0, 1.0)                  # dilimler kenar kenara biner, arada boşluk kalmaz
		fan.add_child(w)
		kn.append(w)
	fan.add_child(K.parca("yelpaze", "gobek"))
	var root := Node3D.new()
	pj.scene_add(root, pj.gp(c.global_position + fd * 2.4))
	pj.toward(root, -fd)
	root.add_child(fan)
	fan.position = Vector3(0, 0.4, 0)
	fan.scale = Vector3.ONE * 1.35
	var titre := [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
	var dur := {"x": 0.0}
	var ciz := func():
		for k in 7:
			if is_instance_valid(kn[k]):
				var e: float = titre[k]
				kn[k].rotation = Vector3(0.10 * e * sin(e * 60.0), 0.07 * e * cos(e * 47.0), deg_to_rad(lerpf(-78.0 + 1.5 * k, -75.0 + 25.0 * k, dur["x"])))
				kn[k].position.z = 0.012 * k
	ciz.call()
	fan.rotation.y = PI * 0.5
	var tw := fan.create_tween()
	tw.tween_interval(0.06)                                  # omurgalar bilek yanında üst üste
	tw.tween_method(func(u: float):                          # tek çeyrek dönüş: hem döner hem açılır
		dur["x"] = u
		fan.rotation.y = PI * 0.5 * (1.0 - u)
		ciz.call(), 0.0, 1.0, 0.20).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_callback(func():
		Sfx.play("clink", root.global_position, 0.5)
		for q in [-1.0, 1.0]:
			Y._toz(pj, root.global_position + root.global_basis.x * q * 1.2 + UP * 0.12, 0.7, 0.6, root.global_basis.x * q * 0.8, Y.YER, 0.6))
	var sb := StaticBody3D.new()
	sb.collision_layer = 1
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(8.0, 4.8, 0.8)
	cs.shape = bx
	cs.position = Vector3(0, 2.6, 0)
	sb.add_child(cs)
	root.add_child(sb)
	Sfx.play("chain", root.global_position, 0.6)
	var kc := [c]
	var kr := [root]
	pj.every(6.0, 0.05, func(_i, _k):
		var r = VFX.canli(kr)
		if r == null:
			return
		for pr in pj.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(pr) and pr is Projectile and pr.shooter != c and pr.global_position.distance_to(r.global_position + UP * 2.5) < 4.8:
				var yl: Vector3 = fan.to_local(pr.global_position)       # yalnız vurulan dilim titreşir
				var ka := rad_to_deg(atan2(-yl.x, maxf(yl.y, 0.05)))
				var ix := clampi(int(round((ka + 75.0) / 25.0)), 0, 6)
				var gt := fan.create_tween()
				gt.tween_method(func(v: float):
					titre[ix] = v
					ciz.call(), 1.0, 0.0, 0.45)
				Sfx.play("clink", pr.global_position, 1.3, 0.6)
				I.sac(pj, I.kiymik_mesh(), CELIK, pr.global_position, 2, 5.0, 0.35, 0.16, {"yon": fd, "dus": 8.0, "uzun": 1.8})
				pr.queue_free(), func():
		var r = VFX.canli(kr)
		var y: Node3D = VFX.canli(kc)
		if r == null:
			return
		var t2 := fan.create_tween()
		t2.tween_method(func(u: float):
			dur["x"] = 1.0 - u
			ciz.call(), 0.0, 1.0, 0.18).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
		t2.tween_property(fan, "scale", Vector3.ONE * 0.05, 0.10)
		t2.tween_callback(r.queue_free)
		var wd := fd
		if y != null:
			wd = y.face_dir()
		var o: Vector3 = r.global_position
		_yel_yayi(pj, o, wd)
		Sfx.play("wind", o, 0.9)
		if y == null:
			return
		for e in pj.enemies_near(y, o + wd * 6.0, 8.0):
			pj.hit(y, e.global_position + UP, e.radius + 0.5, pj.inf(y, "tekkosen", 0.9, {"knock": 24.0, "launch": 9.0, "kind": "heavy", "hitstop": 0.05})))


## Kapanan yelpazeden öne sıyrılan, kesik kesik boşluklu rüzgâr yayı
static func _yel_yayi(pj, o: Vector3, d: Vector3) -> void:
	var yn := d.cross(UP).normalized()
	const HAVA := [Color("6E8C96"), Color("CFE4E6"), Color("FFFFFF")]
	for k in 3:
		var h := 0.7 + 1.35 * k
		var tz := randf() * 6.0
		I.serit(pj, 0.55, 0.62 - 0.12 * k, HAVA, func(u: float) -> Array:
			var P := []
			var L := 1.5 + 10.0 * (1.0 - pow(1.0 - u, 2.2)) - 0.7 * k
			var g := 1.8 + 4.4 * u
			for i in 25:
				var q := i / 12.0 - 1.0
				P.append(o + d * (L - 2.3 * q * q) + yn * q * g + UP * (h + 0.35 * q * (1.0 if k % 2 == 0 else -1.0)))
			return P, {"mod": 1.0, "sa": func(u: float, s: float) -> float:
			var b := smoothstep(0.12, 0.26, absf(fposmod(s * (2.0 + 0.5 * k) + tz, 1.0) - 0.5))
			return b * (1.0 - smoothstep(0.45, 1.0, u))})
	for q in 4:
		var p: Vector3 = pj.gp(o + d * (1.5 + q * 1.8) + yn * (0.9 if q % 2 == 0 else -1.1))
		Y._toz(pj, p + UP * 0.15, 0.7 + 0.12 * q, 0.7, d * 2.6, Y.YER, 0.5)


# ------------------------------------------------------------------ 033 Sōshōryū: Ito Arashi
static func _tel_mesh() -> ArrayMesh:   # birim boyda ince üçgen kesit tel (Y ekseni)
	return I.cached("su_tel", func() -> ArrayMesh:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in 3:
			var a := Vector3(cos(i * TAU / 3.0), 0, sin(i * TAU / 3.0)) * 0.5
			var b := Vector3(cos((i + 1) * TAU / 3.0), 0, sin((i + 1) * TAU / 3.0)) * 0.5
			for v in [a - UP * 0.5, b - UP * 0.5, b + UP * 0.5, a - UP * 0.5, b + UP * 0.5, a + UP * 0.5]:
				st.set_uv(Vector2(0.9, 0))
				st.set_uv2(Vector2.ZERO)
				st.add_vertex(v)
		return st.commit())


static func ito_buki_arashi(pj, c: Node3D, _t: Node3D) -> void:
	var dur := 7.0
	pj.busy(c, 0.5)
	var R := {"RightUpperArm": Vector3(-0.85, -0.30, 0.42), "RightLowerArm": Vector3(-0.45, 0.55, 0.70)}
	var L := {"LeftUpperArm": Vector3(0.85, -0.30, 0.42), "LeftLowerArm": Vector3(0.45, 0.55, 0.70)}
	J.poz(pj, c, 0.9, 0.3, [J.K(0.0, 0.2, 0, 6, J.G_R, J.G_L, LG.FIGHT), J.K(0.16, 0.38, 0, 14, R, L, LG.LOW), J.K(0.40, 0.22, 0, -6, R, L, LG.LOW), J.K(0.9, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var ws := []
	for k in 10:
		var w := Node3D.new()
		w.add_child(_sil(SIL[k % SIL.size()]))
		(w.get_child(0) as Node3D).rotation.y = PI
		pj.scene_add(w, c.global_position + UP * 0.35 + Vector3(cos(k * 0.63), 0, sin(k * 0.63)) * 0.8)
		var eg := deg_to_rad([14.0, -26.0, 22.0, -12.0, 30.0][k % 5])      # her silahın kendi eğik yörüngesi
		ws.append({"n": w, "a": TAU * k / 10.0, "busy": 0.0, "eg": eg, "ey": k * 1.9, "hz": 3.2, "isik": 0.0, "sark": 1.0, "sag": k % 2 == 0})
	var kc := [c]
	const SEG := 9
	I.suru(pj, _tel_mesh(), TEL, 10 * SEG, dur, func(i: int, _u: float) -> Array:
		var w: Dictionary = ws[i / SEG]
		var y = VFX.canli(kc)
		if y == null or not is_instance_valid(w["n"]):
			return _gizli()
		if i % SEG == 0:
			var a: Vector3 = pj.hand_pos(y, w["sag"])
			w["P"] = _sark(a, w["n"].global_position, 0.62 * w["sark"], SEG)
		var P: Array = w["P"]
		var p: Vector3 = P[i % SEG]
		var q: Vector3 = P[i % SEG + 1]
		var d := q - p
		if d.length() < 0.002:
			return _gizli()
		var yn := d.normalized()
		var b := Basis(Quaternion(UP, yn)) if absf(yn.y) < 0.999 else Basis(Vector3.RIGHT, PI if yn.y < 0.0 else 0.0)
		var kl: float = 0.016 + 0.022 * w["isik"]
		return [Transform3D(b * Basis.from_scale(Vector3(kl, d.length() * 1.04, kl)), (p + q) * 0.5), clampf(0.35 + w["isik"], 0.0, 1.0), 1.0])
	Sfx.play("whoosh", c.global_position, 0.9)
	Sfx.play("throw_kunai", c.global_position, 0.7, 0.6)
	var acc := {"t": 0.0, "z": 0.0}
	pj.every(dur, 1.0 / 60.0, func(_i, _kk):
		var y: Node3D = VFX.canli(kc)
		if y == null:
			return
		acc["t"] += 1.0 / 60.0
		acc["z"] += 1.0 / 60.0
		var z: float = acc["z"]
		var ks := smoothstep(0.15, 0.55, z)                       # önce ağırlıkla yerde sarkar, sonra kalkar
		for w in ws:
			var n: Node3D = w["n"] if is_instance_valid(w["n"]) else null
			if n == null:
				continue
			w["isik"] = maxf(0.0, w["isik"] - 5.0 / 60.0)
			if w["busy"] > 0.0:
				w["busy"] -= 1.0 / 60.0
				continue
			w["sark"] = lerpf(w["sark"], lerpf(1.0, 0.55, ks), 0.12)
			var a: float = w["a"] + z * w["hz"]
			var hy: float = 1.25 + tan(w["eg"]) * 2.2 * cos(a - w["ey"])
			var rest: Vector3 = y.global_position + Vector3(cos(a) * lerpf(1.2, 3.2, ks), lerpf(0.3, clampf(hy, 0.35, 2.5), ks), sin(a) * lerpf(1.2, 3.2, ks))
			var e0 := n.global_position
			n.global_position = e0.lerp(rest, 0.20)
			pj.toward(n, Vector3(-sin(a), -tan(w["eg"]) * 0.6 * sin(a - w["ey"]), cos(a)))
			if _i % 2 == 0:
				for e in pj.enemies_near(y, n.global_position, 0.9):
					pj.hit(y, n.global_position, 1.0, pj.inf(y, "ito_buki_arashi", 0.08, {"knock": 1.5, "kind": "light", "hitstop": 0.0}))
		if acc["t"] < 0.45:
			return
		acc["t"] = 0.0
		var near: Array = pj.enemies_near(y, y.global_position, 16.0)
		if near.is_empty():
			return
		var sent := 0
		for w in ws:
			if sent >= 2 or w["busy"] > 0.0 or not is_instance_valid(w["n"]):
				continue
			var e = near[(sent + int(z * 10.0)) % near.size()]
			var n: Node3D = w["n"]
			w["busy"] = 0.5
			sent += 1
			var from := n.global_position
			var to: Vector3 = e.global_position + UP * e.height * 0.5
			pj.toward(n, to - from)
			w["sark"] = 0.0                                       # çekilen tel gerilir
			var ke := [e]
			var tw := n.create_tween()
			tw.tween_property(n, "global_position", to, 0.14).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
			tw.tween_callback(func():
				var h = VFX.canli(ke)
				var x: Node3D = VFX.canli(kc)
				if h != null and x != null and pj.live(h):
					pj.hit(x, to, h.radius + 0.5, pj.inf(x, "ito_buki_arashi", 0.32, {"knock": 2.0, "kind": "light", "hitstop": 0.03}))
					pj.st(h, "bind", 0.6)
					Sfx.play("throw_kunai", to, 1.2, 0.5)
					_kirik(pj, to, (to - from).normalized(), true)
					w["isik"] = 1.0)
			tw.tween_property(n, "global_position", from, 0.2).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
			tw.parallel().tween_method(func(v: float): w["sark"] = v, 0.0, 1.15, 0.2), func():
		for w in ws:
			var n = w["n"]
			if is_instance_valid(n):   # tel koptu: silah kendi ağırlığıyla düşer
				var g: Vector3 = pj.gp(n.global_position)
				var ft: Tween = n.create_tween()
				ft.tween_property(n, "global_position", g + UP * 0.06, 0.35).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
				ft.parallel().tween_property(n, "rotation:x", 0.0, 0.35)
				ft.tween_interval(0.4)
				ft.tween_property(n, "scale", Vector3.ONE * 0.02, 0.3)
				ft.tween_callback(n.queue_free))


# ------------------------------------------------------------------ 034 Kuchiyose: Tetsuzan
const TOPUZ_SH := """
shader_type spatial;
render_mode cull_disabled, diffuse_toon, specular_disabled;
instance uniform float ac = 1.0;
varying vec3 lp;
varying vec3 ln;
""" + I.GUR + """
void vertex() { lp = VERTEX; ln = NORMAL; }
void fragment() {
	float n = ivn(lp * 1.7);
	float k = lp.y / 11.5 + (n - 0.5) * 0.14;      // alt dişlerden yukarı doğru netleşir
	if (k > ac) { discard; }
	float dv = ivn(lp * 5.0);
	vec3 c = COLOR.rgb * (0.86 + 0.28 * smoothstep(0.42, 0.58, dv));
	float cz = smoothstep(0.03, 0.0, abs(ivn(lp * vec3(3.0, 1.1, 3.0) + 9.0) - 0.5)) * step(0.6, n);
	c = mix(c, vec3(0.05, 0.05, 0.07), cz * 0.6);
	ALBEDO = c;
	ROUGHNESS = 1.0;
	EMISSION = vec3(0.62, 0.70, 0.84) * smoothstep(0.06, 0.0, ac - k) * step(ac, 0.99) * 0.6;
}
"""


static func kuchiyose_tetsuzan(pj, c: Node3D, t: Node3D) -> void:
	var center: Vector3 = pj.gp(Jutsu._aim_ground(c, t, 14.0, 32.0))
	pj.busy(c, 0.8)
	var U1 := {"RightUpperArm": Vector3(-0.35, 0.85, 0.40), "RightLowerArm": Vector3(-0.10, 0.90, 0.42)}
	var U2 := {"RightUpperArm": Vector3(-0.12, -0.55, 0.82), "RightLowerArm": Vector3(0.02, -0.82, 0.57)}
	J.poz(pj, c, 1.25, 0.75, [J.K(0.0, 0.10, -16, -8, U1, J.C_L, LG.SHIFT), J.K(0.20, 0.08, -18, -10, U1, J.C_L, LG.SHIFT), J.K(0.75, 0.50, 14, 30, U2, J.C_L, LG.LOW), J.K(1.0, 0.52, 14, 32, U2, J.C_L, LG.LOW), J.K(1.25, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	K.muhur(pj, pj.gp(c.global_position + c.face_dir() * 1.2), c.facing, 3.0)
	var d: Vector3 = center - c.global_position
	d.y = 0.0
	d = d.normalized() if d.length() > 0.1 else c.face_dir()
	# avuç indikçe yerdeki geniş gölge topuzun ayağına daralır (kaçış uyarısı)
	var gl := I.leke(pj, center, 8.2, GOLGE, 0.16, 0.86, 0.25)
	gl.create_tween().tween_property(gl, "scale", Vector3(4.2, 1.0, 4.2), 0.78).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	Sfx.play("whoosh", center + UP * 6.0, 0.4)
	var S := 1.2
	var top: MeshInstance3D = K.parca("silah_ek", "topuz")
	top.material_override = I.cached("su_topuz", func() -> ShaderMaterial:
		var s := Shader.new()
		s.code = Game.sh(TOPUZ_SH)
		var m := ShaderMaterial.new()
		m.shader = s
		return m)
	pj.scene_add(top, center + UP * 40.0)
	top.scale = Vector3.ONE * S
	top.rotation = Vector3(0.10, randf() * TAU, -0.08)
	top.set_instance_shader_parameter("ac", 0.0)
	var tw := top.create_tween()
	tw.tween_interval(0.24)
	tw.tween_method(func(u: float):
		top.global_position = center + UP * lerpf(38.0, -1.45 * S, u * u)
		top.set_instance_shader_parameter("ac", smoothstep(0.0, 0.75, u) * 1.2), 0.0, 1.0, 0.63)
	tw.tween_callback(func():
		pj.shake(1.3)
		GroundFX.add(center, "cracked", 14.0 * 0.6, 5.0)
		Sfx.play("boom", center, 0.6)
		Sfx.play("clink", center, 0.35)
		if is_instance_valid(c):
			pj.hit(c, center + UP, 8.5, pj.inf(c, "kuchiyose_tetsuzan", 2.4, {"knock": 18.0, "launch": 12.0, "kind": "heavy", "hitstop": 0.14}))
		var kr: MeshInstance3D = K.parca("silah_ek", "krater")       # dişler gömülürken dudak kalkar
		var km: StandardMaterial3D = kr.material_override.duplicate()
		km.albedo_color = K._zk(center).lerp(Color(0.95, 0.72, 0.60), 0.45).darkened(0.18)
		kr.material_override = km
		pj.scene_add(kr, center - UP * 2.4)
		kr.rotation.y = randf() * TAU
		kr.scale = Vector3(0.80, 1.0, 0.80)
		var kt := kr.create_tween()
		kt.tween_property(kr, "global_position", center - UP * 0.12, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		kt.parallel().tween_property(kr, "scale", Vector3(1.10, 1.0, 1.10), 0.16).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		kt.tween_interval(7.0)
		kt.tween_property(kr, "global_position", center - UP * 2.6, 1.2)
		kt.tween_callback(kr.queue_free)
		I.leke(pj, center, 4.6, GOLGE, 0.08, 7.0, 1.0)
		K.yer_izi(pj, "kapi_yarik", center, Vector2(14.0, 12.0), 8.0, d)
		for q in 7:                                                   # önce ağır bloklar
			var a := q * TAU / 7.0 + randf_range(-0.3, 0.3)
			var y := Vector3(cos(a), 0, sin(a))
			Y._tas(pj, center + y * 4.6 + UP * 0.5, 3, 7.5, 0.42, y * 0.9 + UP)
		pj.after(0.20, func():                                        # toz onların ardından
			for q in 9:
				var a := q * TAU / 9.0 + randf_range(-0.25, 0.25)
				var y := Vector3(cos(a), 0, sin(a))
				Y._toz(pj, pj.gp(center + y * randf_range(4.8, 6.2)) + UP * 0.6, randf_range(1.6, 2.8), randf_range(1.0, 1.5), y * randf_range(1.6, 3.0) + UP * randf_range(0.4, 1.2), Y.YER, 0.7)))
	tw.tween_property(top, "rotation:z", 0.02, 0.10)
	tw.tween_interval(2.9)
	tw.tween_property(top, "global_position", center - UP * 13.5, 0.5).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(top.queue_free)


# ------------------------------------------------------------------ 039 Kaifūjutsu: Shuriken
static func _yay_mesh() -> ArrayMesh:   # shurikenin çevresinde iki kesik, ucu incelen yay
	return I.cached("su_yay", func() -> ArrayMesh:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for q in 2:
			for i in 10:
				for w in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
					var s: float = (i + w[0]) / 10.0
					var a := q * PI + s * 1.9
					st.set_uv(Vector2(0.3 + 0.7 * s, 0))
					st.set_uv2(Vector2.ZERO)
					st.add_vertex(Vector3(cos(a), 0, sin(a)) * (0.30 - w[1] * 0.075 * s))
		return st.commit())


static func kaifujutsu_shuriken(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 24.0)
	pj.busy(c, 1.2)
	var sc: Node3D = pj._held(c)
	var fd: Vector3 = c.face_dir()
	fd.y = 0.0
	fd = fd.normalized()
	var R := {"RightUpperArm": Vector3(-0.15, -0.10, 0.98), "RightLowerArm": Vector3(0.20, 0.75, 0.62)}
	var L := {"LeftUpperArm": Vector3(0.15, -0.55, 0.82), "LeftLowerArm": Vector3(-0.20, -0.20, 0.96)}
	J.poz(pj, c, 1.2, 0.06, [J.K(0.0, 0.18, -8, 4, R, L, LG.FIGHT), J.K(0.06, 0.28, 6, 8, R, L, LG.LOW), J.K(1.0, 0.28, -6, 8, R, L, LG.LOW), J.K(1.2, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	if sc == null:
		sc = pj.scroll_node(0.34, 0.6)
		pj.scene_add(sc, c.global_position + UP * 1.3 + fd * 0.45)
	sc.global_transform = Transform3D(Basis.looking_at(fd, UP).scaled(sc.global_basis.get_scale()), c.global_position + UP * 1.3 + fd * 0.45)   # dik
	pj.scroll_len(sc, 0.62)
	var o: Vector3 = sc.global_position + fd * 0.06
	var yn := fd.cross(UP).normalized()
	# mühür ortadan ikiye ayrılır: koyu dar yarık + iki parlak kenar
	I.suru(pj, I.kiymik_mesh(), [Color("0A0608"), Color("7A1E1A"), Color("FFD9A8")], 3, 1.05, func(i: int, u: float) -> Array:
		var el := u * 1.05
		var k := YS.cik(el / 0.08) * (1.0 - smoothstep(0.90, 1.04, el))
		var kf := [0.0, -1.0, 1.0][i] as float
		return [Transform3D(Basis.looking_at(fd, UP).scaled(Vector3((0.62 if i == 0 else 0.10) * k + 0.001, 0.50 * k + 0.001, 0.08)), o + fd * (0.01 if i == 0 else 0.02) + yn * kf * 0.062 * k), 0.0 if i == 0 else 1.0, 1.0])
	Sfx.play("th_paper", o, 1.4, 0.6)
	var ks := [sc]
	pj.after(0.98, func():                       # son çıkışta parşömen geri sarılır
		var x = VFX.canli(ks)
		if x != null:
			var sw: Tween = x.create_tween()
			sw.tween_method(func(v: float): pj.scroll_len(x, v), 0.62, 0.03, 0.20).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
			sw.tween_interval(0.12)
			sw.tween_property(x, "scale", x.scale * 0.05, 0.12)
			sw.tween_callback(x.queue_free))
	var iz := []
	var ya := []
	_izler(pj, iz, 12, 2.6, 2.4, 0.10)
	var W := []
	for i in 36:
		W.append(null)
	I.suru(pj, _yay_mesh(), CELIK, 36, 2.6, func(i: int, u: float) -> Array:
		if i >= ya.size():
			return _gizli()
		if W[i] == null:
			W[i] = weakref(ya[i])
		var x = W[i].get_ref()
		if x == null or not is_instance_valid(x) or x.dead:
			return _gizli()
		return [Transform3D(Basis(UP, u * 2.6 * 32.0 + i) * Basis.from_scale(Vector3.ONE * 1.25), x.global_position), 0.8, 0.85])
	for wave in 4:
		for k in 12:
			pj.after(0.06 + wave * 0.2 + k * 0.012, func():
				if not pj.live(c):
					return
				var f := (k / 11.0) - 0.5
				var aim: Vector3 = pj.aim_at(c, tt, o)
				var dir := (aim + yn * f * 0.7 + UP * randf_range(-0.05, 0.12)).normalized()
				var from := o + yn * f * 0.08 + UP * f * 0.25      # hepsi dar yarıktan çıkar
				var kn := k % 4 == 3
				var tut := MeshInstance3D.new()
				var b := _sil("kunai" if kn else "el_shuriken")
				b.rotation.y = PI
				tut.add_child(b)
				var pr = pj.shot(c, from, dir, 38.0, tut, pj.inf(c, "kaifujutsu_shuriken", 0.12, {"knock": 1.0, "kind": "light", "bleed": 1.0}), tt if wave % 2 == 0 else null, false, 0.9)
				if pr:
					pr.on_hit = func(p: Vector3, tg: Node3D) -> void: _kirik(pj, p, dir, tg != null)
					if kn:
						iz.append([pr, from])
					else:
						pr.spin = Vector3(0, 32.0, 0)
						ya.append(pr)
				if k == 0:
					Sfx.play("throw_kunai", from, 1.15 + 0.08 * wave, 0.8))


# ------------------------------------------------------------------ 040 Enbu: Ni no Dan
static func enbu_ni_no_dan(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 22.0)
	pj.busy(c, 1.4)
	if c.get("velocity") != null:
		c.velocity.y = 12.0
	var X := {"RightUpperArm": Vector3(0.35, -0.45, 0.82), "RightLowerArm": Vector3(0.75, 0.55, 0.36)}
	var Z := {"LeftUpperArm": Vector3(-0.35, -0.45, 0.82), "LeftLowerArm": Vector3(-0.75, 0.55, 0.36)}
	var A := {"RightUpperArm": Vector3(-0.96, 0.18, 0.05), "RightLowerArm": Vector3(-0.96, 0.05, -0.25)}
	var B := {"LeftUpperArm": Vector3(0.96, -0.25, 0.05), "LeftLowerArm": Vector3(0.96, -0.10, 0.25)}
	J.poz(pj, c, 1.3, 0.75, [J.K(0.0, 0.30, 0, 18, X, Z, LG.HOP), J.K(0.10, 0.24, 0, 20, X, Z, LG.HOP), J.K(0.26, 0.05, 0, -6, A, B, LG.HOP), J.K(0.75, 0.05, 0, -8, A, B, LG.HOP), J.K(1.0, 0.30, 0, 10, J.G_R, J.G_L, LG.LOW), J.K(1.3, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Y._toz(pj, pj.gp(c.global_position) + UP * 0.12, 0.8, 0.5, UP * 0.2, Y.YER, 0.6)
	var kc := [c]
	var kt := [tt]
	var N := 16
	var AD := ["el_shuriken", "kunai", "el_shuriken", "sai", "el_shuriken", "senbon", "fuma_shuriken", "kama"]
	var W := []
	for k in N:
		var m := _sil(AD[k % AD.size()])
		pj.scene_add(m, c.global_position + UP)
		m.visible = false
		W.append({"n": m, "h": 0.35 + fmod(k * 0.618, 1.0) * 1.75, "t": 0.12 + k * 0.032, "p": []})
	var f0: float = c.get("facing") if c.get("facing") != null else 0.0
	# koptuğu yerden dışa genişleyen sarmal izler
	for k in N:
		var w: Dictionary = W[k]
		I.serit(pj, 1.0, 0.05, CELIK, func(_u: float) -> Array: return w["p"], {"sa": func(u: float, s: float) -> float: return s * 0.85 * (1.0 - smoothstep(0.72, 1.0, u))})
	pj.every(0.75, 1.0 / 60.0, func(_i, kk):
		var x: Node3D = VFX.canli(kc)
		if x == null:
			return
		var el: float = kk * 0.75
		if "facing" in x:
			x.facing = f0 + TAU * 2.0 * smoothstep(0.08, 0.75, el)
		for k in N:
			var w: Dictionary = W[k]
			var n = w["n"]
			if not is_instance_valid(n) or el < w["t"]:
				continue
			n.visible = true
			var u: float = el - w["t"]
			var a := k * 2.4 + u * 10.0
			var r := 0.55 + 3.0 * u
			n.global_position = x.global_position + Vector3(cos(a) * r, w["h"], sin(a) * r)
			pj.toward(n, -Vector3(-sin(a), 0.0, cos(a)))
			if AD[k % AD.size()] in DONER:
				n.rotate_object_local(UP, el * 30.0)
			var vy: float = x.velocity.y if "velocity" in x else 0.0
			var P := []                                  # iz aynı sarmalın geçmişinden, düzgün eğri
			var gz := minf(u, 0.26)
			for i in 20:
				var g := gz * (1.0 - i / 19.0)
				var ag := a - g * 10.0
				var rg := r - 3.0 * g
				P.append(x.global_position + Vector3(cos(ag) * rg, w["h"] - vy * g, sin(ag) * rg))
			w["p"] = P, func():
		var x: Node3D = VFX.canli(kc)
		if x != null and "facing" in x:
			x.facing = f0
		var h = VFX.canli(kt)
		var iz := []
		_izler(pj, iz, N, 1.6, 2.6, 0.12)
		for k in N:   # her silah bulunduğu yerden kopar
			var n = W[k]["n"]
			if not is_instance_valid(n):
				continue
			var from: Vector3 = n.global_position
			n.queue_free()
			if x == null or not pj.live(x):
				continue
			var ad: String = AD[k % AD.size()]
			var tut := MeshInstance3D.new()
			var b := _sil(ad)
			b.rotation.y = PI
			tut.add_child(b)
			var yn: Vector3 = pj.aim_at(x, h, from).rotated(UP, randf_range(-0.12, 0.12))
			var pr = pj.shot(x, from, yn, 36.0, tut, pj.inf(x, "enbu_ni_no_dan", 0.2, {"knock": 1.0, "kind": "light", "bleed": 1.0}), h)
			if pr:
				if ad in DONER:
					pr.spin = Vector3(0, 30.0, 0)
				pr.on_hit = func(p: Vector3, tg: Node3D) -> void: _kirik(pj, p, yn, tg != null)
				iz.append([pr, from])
		Sfx.play("throw_kunai", c.global_position if is_instance_valid(c) else Vector3.ZERO, 0.9))
	Sfx.play("whoosh", c.global_position, 1.2)
	var indi := {"b": false}
	pj.every(1.6, 1.0 / 30.0, func(i, _k):       # inişte yalnız topuk altından kısa toz
		var x: Node3D = VFX.canli(kc)
		if x == null or indi["b"] or i < 9:
			return
		var g: Vector3 = pj.gp(x.global_position)
		if x.global_position.y - g.y < 0.12:
			indi["b"] = true
			Sfx.play("leap", g, 0.8, 0.5)
			var sd: Vector3 = x.face_dir().cross(UP)
			for q in [-1.0, 1.0]:
				Y._toz(pj, g + sd * q * 0.16 - x.face_dir() * 0.12 + UP * 0.07, 0.42, 0.42, sd * q * 0.5 - x.face_dir() * 0.4, Y.YER, 0.6))


# ------------------------------------------------------------------ 041 Sōgu: Tensasai
const BASLAR := ["kanabo", "topuz", "ono", "jidanda_top", "savas_cekici", "flail_bas", "kanabo"]


static func sogu_tensasai(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 26.0)
	pj.busy(c, 1.4)
	var fd: Vector3 = pj.fwd(c, t)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + fd * 10.0)
	var tpos := func() -> Vector3: return pj.gp(tt.global_position) if tt and pj.live(tt) else at
	var sky := at + Vector3(0, 15.0, 0) - fd * 1.5
	var sc: Node3D = pj._held(c)
	if sc != null:
		pj.fade_free(sc, 0.05, 0.15)
	var D1 := {"RightUpperArm": Vector3(-0.40, -0.85, 0.30), "RightLowerArm": Vector3(-0.15, -0.70, 0.70)}
	var D2 := {"LeftUpperArm": Vector3(0.40, -0.85, 0.30), "LeftLowerArm": Vector3(0.15, -0.70, 0.70)}
	var U1 := {"RightUpperArm": Vector3(-0.30, 0.88, 0.36), "RightLowerArm": Vector3(-0.12, 0.95, 0.28)}
	var U2 := {"LeftUpperArm": Vector3(0.30, 0.88, 0.36), "LeftLowerArm": Vector3(0.12, 0.95, 0.28)}
	var Q1 := {"RightUpperArm": Vector3(-0.30, -0.45, 0.84), "RightLowerArm": Vector3(-0.05, -0.55, 0.83)}
	var Q2 := {"LeftUpperArm": Vector3(0.30, -0.45, 0.84), "LeftLowerArm": Vector3(0.05, -0.55, 0.83)}
	J.poz(pj, c, 1.5, 0.45, [J.K(0.0, 0.42, 0, 22, D1, D2, LG.LOW), J.K(0.12, 0.02, 0, -12, U1, U2, LG.STEPIN), J.K(0.40, 0.04, 0, -14, U1, U2, LG.FIGHT), J.K(0.56, 0.50, 0, 32, Q1, Q2, LG.LOW), J.K(1.2, 0.46, 0, 28, Q1, Q2, LG.LOW), J.K(1.5, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("swing_chain", pj.hand_pos(c, true), 1.0)
	var kc := [c]
	for q in 2:                                  # yukarı atılan iki zincir ucu gerilir
		var yan := fd.cross(UP).normalized() * (1.2 if q == 0 else -1.2)
		_zincir(pj, 0.95, 90, 0.5, func(el: float) -> Array:
			var x = VFX.canli(kc)
			if x == null:
				return []
			var a: Vector3 = pj.hand_pos(x, q == 0)
			var u := YS.cik(el / 0.34)
			var b := a.lerp(sky + yan, u)
			var P := _sark(a, b, (1.0 - smoothstep(0.24, 0.42, el)) * a.distance_to(b) * 0.13, 18)
			if el > 0.42:
				for i in P.size():
					P[i] += yan.normalized() * 0.16 * sin(i / 18.0 * PI) * sin((el - 0.42) * 70.0) * exp(-(el - 0.42) * 9.0)
			var kes := int(smoothstep(0.70, 0.95, el) * 18.0)      # uç göğe çekilir
			return P.slice(kes) if P.size() - kes >= 2 else [])
	var iz := []
	_izler(pj, iz, 26, 1.9, 3.2, 0.18)
	for k in 26:
		pj.after(0.42 + k * 0.035, func():
			if not is_instance_valid(c):
				return
			var from := sky + Vector3(randf_range(-2.0, 2.0), randf_range(-0.5, 0.5), randf_range(-2.0, 2.0))
			var to: Vector3 = tpos.call() + Vector3(randf_range(-0.9, 0.9), 0.1, randf_range(-0.9, 0.9))
			var pr = _at(pj, c, "sogu_tensasai", SIL[k % SIL.size()], from, to, 60.0, 0.04, tt if tt and pj.live(tt) else null)
			iz.append([pr, from])
			pr.on_hit = func(p: Vector3, tg: Node3D) -> void:
				if is_instance_valid(c):
					pj.hit(c, p, 1.2, pj.inf(c, "sogu_tensasai", 0.04, {"knock": 1.5, "kind": "light"}))
				if k % 3 == 0:
					_kirik(pj, p, Vector3.DOWN, tg != null)
			if k % 5 == 0:
				Sfx.play("throw_kunai", from, randf_range(0.8, 1.2), 0.6))
	for k in 7:
		pj.after(0.5 + k * 0.1, func(): _gurz(pj, c, k, tpos.call() + Vector3(randf_range(-1.0, 1.0), 0, randf_range(-1.0, 1.0)), sky))


## Bir gürz: başı aşağıda iner, zincir yayı geriden izler, gömülünce gevşek halkalar en son üstüne düşer
static func _gurz(pj, c: Node3D, k: int, p: Vector3, sky: Vector3) -> void:
	var ad: String = BASLAR[k]
	var kok := Node3D.new()
	var m: MeshInstance3D
	var uz := 1.0                                 # başın ucundan arka uca
	if ad == "topuz":
		m = K.parca("silah_ek", "topuz")
		m.scale = Vector3.ONE * 0.26
		uz = 2.7
	else:
		m = _sil(ad)
		var ab := m.mesh.get_aabb()
		var s := clampf(2.7 / maxf(ab.size.z, 0.2), 1.6, 4.5)
		m.basis = Basis(Vector3.RIGHT, PI * 0.5).scaled(Vector3.ONE * s)      # uç (+Z) aşağı
		m.position.y = ab.end.z * s
		uz = ab.size.z * s
	kok.add_child(m)
	pj.scene_add(kok, p + UP * 14.0)
	var eg := Vector3(randf_range(-0.28, 0.28), randf() * TAU, randf_range(-0.28, 0.28))
	kok.rotation = eg
	var kk := [kok]
	var yy := Vector3(cos(k * 2.4), 0, sin(k * 2.4))
	const IN := 0.30
	_zincir(pj, 1.45, 60, 0.62, func(el: float) -> Array:
		var x = VFX.canli(kk)
		if x == null:
			return []
		var a: Vector3 = x.global_position + x.global_basis.y.normalized() * uz
		if el < IN:                               # ağır yay geride kalır
			var P := []
			for i in 15:
				var s := i / 14.0
				P.append(a.lerp(sky, s) + yy * 2.6 * sin(s * PI) * (0.35 + el / IN) + UP * 1.2 * s * s)
			return P
		var u := clampf((el - IN) / 0.42, 0.0, 1.0)
		var g: Vector3 = pj.gp(a)
		var o := []                               # gökten kopan parça üst üste yığılır
		for i in 15:
			var s := i / 14.0
			var ust := a + UP * 5.5 * s + yy * 2.6 * sin(s * PI)
			var alt := g + yy.rotated(UP, s * 5.2) * (0.35 + 0.85 * s) + UP * (0.10 + 0.14 * absf(sin(s * 9.0)))
			if i == 0:
				o.append(a)
				continue
			var q := clampf(u * 1.7 - s * 0.7, 0.0, 1.0)
			o.append(ust.lerp(alt, q * q))
		return o)
	var tw := kok.create_tween()
	tw.tween_property(kok, "global_position", p - UP * (0.35 + 0.12 * (k % 3)), IN).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(func():
		Y._ezik(pj, p, 1.0 + 0.2 * (k % 3), 2.4)
		Y._tas(pj, p + UP * 0.1, 7, 5.5, 0.15, UP)
		var a := k * 1.7
		Y._toz(pj, p + Vector3(cos(a), 0.2, sin(a)) * 0.6, 1.0, 0.7, Vector3(cos(a), 0.4, sin(a)) * 1.1, Y.YER, 0.6)
		Sfx.play("earth" if k % 2 == 0 else "hit_heavy", p, randf_range(0.8, 1.1), 0.8)
		if is_instance_valid(c):
			pj.hit(c, p + UP, 1.6, pj.inf(c, "sogu_tensasai", 0.25, {"knock": 8.0, "kind": "heavy"})))
	tw.tween_property(kok, "rotation", eg * 1.25, 0.05)
	tw.tween_property(kok, "rotation", eg, 0.09)
	tw.tween_callback(func(): Sfx.play("hit_chain", p, randf_range(0.9, 1.1), 0.6)).set_delay(0.22)
	tw.tween_interval(0.70)
	tw.tween_property(kok, "global_position", p - UP * 3.4, 0.28).set_ease(Tween.EASE_IN)
	tw.tween_callback(kok.queue_free)
