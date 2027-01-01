class_name HagoromoV2
## Hagoromo (klan 056-065). Oynanış sayıları eskisiyle aynı. Tüy: sert omurga + iki asimetrik ince yüz, tek tek kesik dış uçlar.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const UP := Vector3.UP
const HAG := [Color("514751"), Color("B3A3A1"), Color("F3EBD9")]
const ISIK := [Color("B3A3A1"), Color("F3EBD9"), Color("FFFFFF")]
const TOP := [Color("6B4E38"), Color("B79A76"), Color("E6D2AE")]

const HANE_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
instance uniform float fade = 1.0;
void fragment() {
	float yan = UV2.y;                                   // 0 dar yüz, 1 geniş yüz
	vec3 yz = mix(mix(c0, c1, 1.0), c2, yan);
	vec3 col = mix(yz * vec3(0.80, 0.76, 0.74), yz, smoothstep(0.0, 0.35, UV.x));
	col = mix(col, c2, smoothstep(0.75, 1.0, UV.x) * (0.25 + 0.55 * yan));
	col = mix(col, c0, smoothstep(0.72, 1.0, UV.y) * 0.55 * (1.0 - yan * 0.4));   // koyu uç
	col = mix(col, mix(c0, c2, smoothstep(0.35, 0.65, UV.x)), step(0.5, UV2.x));
	col *= mix(0.82, 1.08, COLOR.r);
	ALBEDO = col;
	ALPHA = COLOR.a * fade * smoothstep(0.35, 1.0, -VERTEX.z);
	ALPHA_SCISSOR_THRESHOLD = 0.02;
}
"""


static func _duz(d: Vector3) -> Vector3:
	var q = Vector3(d.x, 0, d.z)
	return q.normalized() if q.length() > 0.01 else Vector3.FORWARD


static func tuy() -> ArrayMesh:   # +Y'ye uzar, kök y=0, uç y=1
	return I.cached("hane_tuy", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var eg = func(y: float) -> Vector3: return Vector3(0.09 * y * y, y, 0.07 * sin(y * PI))
		var N = 11
		for s in [-1.0, 1.0]:
			var gn = 0.115 if s < 0 else 0.205
			for i in N:
				var y0 = 0.17 + 0.80 * i / N
				var y1 = 0.17 + 0.80 * (i + 1) / N
				var b0 = gn * pow(sin(clampf((y0 - 0.12) / 0.90, 0.0, 1.0) * PI), 0.55)
				var ken = b0 * (1.0 - [0.0, 0.02, 0.0, 0.16, 0.0, 0.03, 0.0, 0.0, 0.20, 0.0, 0.05][i])   # her dal başka boyda biter
				var a = eg.call(y0)
				var b = eg.call(y1)
				var ka = a + Vector3(s * ken * 0.99, ken * 0.66, -0.045 * (1.0 + 0.6 * s))
				var kb = b + Vector3(s * ken, ken * 0.62 - 0.004, -0.045 * (1.0 + 0.6 * s))
				for w in [[a, 0.0, y0], [b, 0.0, y1], [kb, 1.0, y1], [a, 0.0, y0], [kb, 1.0, y1], [ka, 1.0, y0]]:
					st.set_uv(Vector2(w[1], w[2]))
					st.set_uv2(Vector2(0, 0.0 if s < 0 else 1.0))
					st.set_color(Color(1, 1, 1, 1))
					st.add_vertex(w[0])
		for i in 9:   # omurga: iki yüzden görünen üçgen kesit
			var y0 = i / 9.0
			var y1 = (i + 1) / 9.0
			for q in [[Vector3(-1, 0, 0.3), Vector3(0, 0, 1.0), 0.2, 0.9], [Vector3(0, 0, 1.0), Vector3(1, 0, 0.3), 0.9, 0.3], [Vector3(-1, 0, 0.3), Vector3(1, 0, 0.3), 0.1, 0.1]]:
				var r0 = 0.016 * (1.0 - y0 * 0.8)
				var r1 = 0.016 * (1.0 - y1 * 0.8)
				var a = eg.call(y0)
				var b = eg.call(y1)
				for w in [[a + q[0] * r0, q[2], y0], [b + q[0] * r1, q[2], y1], [b + q[1] * r1, q[3], y1], [a + q[0] * r0, q[2], y0], [b + q[1] * r1, q[3], y1], [a + q[1] * r0, q[3], y0]]:
					st.set_uv(Vector2(w[1], w[2]))
					st.set_uv2(Vector2(1, 0))
					st.set_color(Color(1, 1, 1, 1))
					st.add_vertex(w[0])
		return st.commit())


static func hmat() -> ShaderMaterial:
	return I.cached("hane_mat", func():
		var m = ShaderMaterial.new()
		m.shader = Shader.new()
		m.shader.code = Game.sh(HANE_SH)
		for i in 3:
			m.set_shader_parameter("c%d" % i, HAG[i])
		return m)


static func suru(pj, n: int, dur: float, fn: Callable) -> MultiMeshInstance3D:
	var x = I.suru(pj, tuy(), HAG, n, dur, fn)
	x.material_override = hmat()
	return x


## +Y'yi yöne çevirir; don kendi omurgası çevresinde yuvarlanma
static func ydon(yon: Vector3, don := 0.0) -> Basis:
	var y = yon.normalized() if yon.length() > 0.001 else UP
	var x = y.cross(Vector3.FORWARD if absf(y.z) < 0.9 else Vector3.RIGHT).normalized()
	return Basis(x, y, x.cross(y)).rotated(y, don)


## Kopan tüyler: ekseninde yalpalayarak süzülür
static func sac(pj, p: Vector3, n: int, hiz: float, dur: float, boy: float, yon := Vector3.ZERO, dus := 1.3) -> void:
	var T = []
	for i in n:
		var d = (Vector3(randf_range(-1, 1), randf_range(-0.2, 0.8), randf_range(-1, 1)).normalized() + yon).normalized()
		T.append([d, hiz * randf_range(0.4, 1.0), randf() * TAU, boy * randf_range(0.6, 1.15), randf(), randf_range(0.8, 1.5)])
	suru(pj, n, dur, func(i: int, u: float) -> Array:
		var t = T[i]
		var e = u * dur
		var s = sin(e * 5.0 * t[5] + t[2])
		var q = p + t[0] * t[1] * (1.0 - exp(-e * 3.5)) / 3.5 + Vector3(cos(t[2]) * s, 0, sin(t[2]) * s) * 0.22 * minf(1.0, e) + Vector3.DOWN * dus * maxf(0.0, e - 0.12) * 0.75
		var yn = t[0].lerp(Vector3(cos(t[2]) * s, 0.45, sin(t[2]) * s), minf(1.0, e * 2.0))
		return [Transform3D(ydon(yn, t[2] + s * 1.2).scaled(Vector3.ONE * t[3]), q), t[4], minf(1.0, u * 12.0) * (1.0 - smoothstep(0.72, 1.0, u))])


static func kes(pj, p: Vector3, ek: Vector3, s := 1.0) -> void:   # tüy ağzının ince açık renkli yarığı
	LazyFx.g("IntonV2").ciz(pj, p - ek * 0.75 * s, p + ek * 0.75 * s, 0.20, 0.08 * s, ISIK)


# ================================================================== 056 Ushō Kōu
static func hagoromo_usho_kou(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.7)
	var id = "hagoromo_usho_kou"
	var tt = pj.tg(c, t, 22.0)
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "cast", 1.3)
	var cw = weakref(c)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + d * 9.0)
	var R = 3.2
	var el: Vector3 = c.global_position + UP * 1.5 + d * 0.4
	var A = []
	for i in 16:
		A.append([randf() * TAU, randf() * 0.22, randf_range(0.5, 1.0), randf_range(-1, 1)])
	suru(pj, 16, 0.75, func(i: int, u: float) -> Array:   # yükseliş: iki yana yalpalayan tüyler
		var q = A[i]
		var k = clampf((u - q[1]) / 0.70, 0.0, 1.0)
		var s = sin(k * 9.0 + q[0])
		var sg = d.cross(UP)
		var p = el + (UP * 8.0 + (at - el) * 0.55 * Vector3(1, 0, 1)) * k * q[2] + sg * (s * 0.55 + q[3] * 1.5 * k)
		return [Transform3D(ydon(UP + sg * s * 0.9 + d * 0.2, s * 1.4 + q[0]).scaled(Vector3.ONE * 0.62), p), 0.9, minf(1.0, k * 9.0) * (1.0 - smoothstep(0.75, 1.0, k))])
	var N = 46
	var B = []
	for i in N:
		var a = randf() * TAU
		var r = R * sqrt(randf())
		var p: Vector3 = pj.gp(at + Vector3(cos(a), 0, sin(a)) * r)
		B.append([p, float(i) / N * 0.95, Vector3(randf_range(-0.22, 0.22), -1, randf_range(-0.22, 0.22)).normalized(), randf() * TAU, randf_range(0.7, 1.15), randf()])
	var DUR = 2.1
	suru(pj, N, DUR, func(i: int, u: float) -> Array:   # iniş: omurga önde, uç aşağı; saplanır, sonra devrilir
		var q = B[i]
		var e = u * DUR - q[1]
		if e < 0.0:
			return [Transform3D(Basis.from_scale(Vector3.ONE * 0.001), q[0]), 0.0, 0.0]
		var yn: Vector3 = q[2]
		var k = minf(1.0, e / 0.26)
		var L = q[4] * 0.95
		var uc = q[0] - yn * 9.0 * (1.0 - k * k)   # uç noktası
		var dv = clampf((e - 0.75) / 0.35, 0.0, 1.0)
		yn = yn.lerp(Vector3(cos(q[3]), -0.15, sin(q[3])), dv * dv).normalized()
		return [Transform3D(ydon(yn, q[3] + e * 10.0 * (1.0 - k)).scaled(Vector3(0.75 if k < 1.0 else 1.0, 1, 0.75) * L), uc - yn * L * (0.86 if k >= 1.0 else 1.0)), q[5], minf(1.0, e * 14.0) * (1.0 - smoothstep(0.85, 1.12, e))])
	pj.every(1.0, 0.04, func(i, _k):
		var cc = cw.get_ref()
		if i % 4 == 0 and cc != null and pj.live(cc):
			for e in pj.enemies_near(cc, at, R):
				kes(pj, e.global_position + UP * randf_range(0.8, 1.6), (UP + Vector3(randf_range(-0.3, 0.3), 0, randf_range(-0.3, 0.3))).normalized(), 0.7)
				e.take_hit(pj.inf(cc, id, 0.3, {"knock": 0.0, "kind": "light", "bleed": 1.5, "hitstop": 0.0})))
	Sfx.play("whoosh", at, 1.3)


# ================================================================== 057 Hane Shuriken
static func hagoromo_hane_shuriken(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.5)
	var id = "hagoromo_hane_shuriken"
	var tt = pj.tg(c, t, 24.0)
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "throw", 2.0)
	var cw = weakref(c)
	var sg = d.cross(UP)
	for k in 5:
		pj.after(k * 0.04, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var from: Vector3 = pj.hand_pos(cc)
			var dir: Vector3 = d.rotated(UP, (k - 2) * 0.18) + UP * 0.1
			var h = Node3D.new()
			var n = I.mi(tuy(), hmat())
			var ic = Node3D.new()
			h.add_child(ic)
			ic.add_child(n)
			n.rotation.x = -PI * 0.5
			n.position = Vector3(0, 0, 0.4)
			n.scale = Vector3.ONE * 0.85
			var pr = pj.shot(cc, from, dir.normalized(), 34.0, h, pj.inf(cc, id, 0.4, {"knock": 0.5, "kind": "light", "bleed": 1.5, "hitstop": 0.02}), tt, false, 1.2, func(p, x):
				if x != null:
					kes(pj, p, (UP * cos(k * 1.2) + sg * sin(k * 1.2)).normalized(), 0.6)
				sac(pj, p, 2, 1.5, 0.7, 0.30))
			pr.homing_turn = 4.0
			pr.radius = 0.3
			# her tüy başka kavisle açılır; hedefe yaklaştıkça uçlar tek noktaya toplanır
			var kv = [Vector3(-1.1, 0.25, 0), Vector3(-0.35, 0.85, 0), Vector3(0.1, -0.30, 0), Vector3(0.45, 0.80, 0), Vector3(1.05, 0.15, 0)][k]
			var hedef: Vector3 = (tt.global_position + UP) if tt else from + d * 18.0
			var L = maxf(1.0, from.distance_to(hedef))
			var ki := [ic]
			var kh := [h]
			var G = []
			pj.every(1.2, 1.0 / 60.0, func(i, _u):
				var x = VFX.canli(ki)
				if x == null or not x.is_inside_tree():
					return
				var hh = VFX.canli(kh)
				if hh == null:
					return
				var g = clampf(1.0 - hh.global_position.distance_to(hedef) / L, 0.0, 1.0)
				x.position = kv * sin(g * PI) * minf(1.3, L * 0.14)
				x.rotation = Vector3(-kv.y * cos(g * PI) * 0.35, -kv.x * cos(g * PI) * 0.35, i * 0.30))
			I.serit(pj, 1.2, 0.07, HAG, func(_u: float) -> Array:
				var x = VFX.canli(ki)
				var s = Time.get_ticks_msec() * 0.001
				if x != null and x.is_inside_tree():
					G.append([s, x.global_position])
				while G.size() > 0 and s - G[0][0] > 0.14:
					G.pop_front()
				var o = []
				for q in G:
					o.append(q[1])
				return o if o.size() > 2 else [], {"incel": 0.0, "sa": func(_u: float, s2: float): return s2 * 0.7}))
	Sfx.play("whoosh", c.global_position, 1.8)


# ================================================================== pelerin (058, 065)
## Enseden aşağı kat kat örülen tüy pelerin. bic(t) → [örülme 0-1, açılma 0-1, kılıf 0-1, görünürlük]; vur: [zaman, açı]
static func pelerin(pj, c: Node3D, dur: float, bic: Callable, vur := []) -> void:
	var cw = weakref(c)
	var KAT = 5
	var AD = 9
	var hz := [Vector3.ZERO, c.global_position]
	var son := [Transform3D(Basis.IDENTITY, c.global_position + UP * 1.4), Vector3.FORWARD]
	suru(pj, KAT * AD, dur, func(i: int, u: float) -> Array:
		var cc = cw.get_ref()
		var t = u * dur
		var b: Array = bic.call(t)
		if cc != null and is_instance_valid(cc) and i == 0:
			var v = (cc.global_position - hz[1]) * 60.0
			hz[1] = cc.global_position
			hz[0] = hz[0].lerp(v.limit_length(14.0), 0.10)
			son[0].origin = I.kemik(cc, "Neck", 0.80)
			son[1] = _duz(cc.face_dir())
		var kt = i / AD
		var k = i % AD
		var f: Vector3 = son[1]
		var sg = f.cross(UP)
		var a = lerpf(-1.95, 1.95, (k + (0.5 if kt % 2 == 1 else 0.0)) / (AD - 0.5))   # önü açık: ense çevresinde 220 derece
		var ds = (-f * cos(a) + sg * sin(a)).normalized()
		var or_ = clampf(b[0] * (KAT + 1.0) - kt - absf(a) * 0.25, 0.0, 1.0)   # ense ortasından omuzlara, sonra alt kata
		var p = son[0].origin + ds * (0.13 + kt * 0.055) + Vector3.DOWN * (0.08 + kt * 0.24)
		var yn = Vector3.DOWN + ds * (0.30 + kt * 0.05)
		yn -= hz[0] * 0.055 * (0.4 + kt * 0.25)   # uçlar hareketin gerisinden kıvrılır
		yn += sg * sin(t * 2.6 + k * 0.8 + kt) * 0.07
		for q in vur:   # yalnız değen sıra kabarır
			var e = t - q[0]
			if e >= 0.0 and e < 0.5 and kt == q[2]:
				var y = absf(wrapf(a - q[1], -PI, PI))
				yn += ds * 1.9 * maxf(0.0, 1.0 - y * 0.8) * sin(e / 0.5 * PI)
		if b[1] > 0.0:   # yatay açılmış: gövdenin arkasında geniş düz yelpaze
			yn = yn.lerp((ds * 1.0 - f * 0.25 + UP * (0.10 - kt * 0.02)), b[1])
			p = p.lerp(son[0].origin + ds * (0.15 + kt * 0.30) + Vector3.DOWN * 0.12, b[1])
		if b[2] > 0.0:   # sivri kılıf: tüyler gövdeyi sarar, uçlar ayak altında tek noktada buluşur
			var tb = son[0].origin + Vector3.DOWN * 2.25
			p = p.lerp(son[0].origin + ds * (0.30 - kt * 0.02) + Vector3.DOWN * (0.05 + kt * 0.28), b[2])
			yn = yn.lerp((tb - p).normalized() * 1.0, b[2])
		var L = (0.62 + kt * 0.06) * (1.0 + 0.45 * b[1] + 0.20 * b[2])
		return [Transform3D(ydon(yn, 0.0).rotated(yn.normalized(), a + PI * 0.5).scaled(Vector3(1.25, 1, 1.25) * L * maxf(0.001, or_)), p), 0.35 + 0.5 * (kt % 2), or_ * b[3]])


static func hagoromo_hane_goromo(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.5)
	var id = "hagoromo_hane_goromo"
	pj._yama_seal(c)
	var DUR = 4.0
	var mods = {"armor": 0.6, "_name": "Hane Goromo", "_desc": "tüy pelerin: atışlar takılıp düşer, darbeler yumuşar"}
	if c is Player:
		Buffs.add(id, DUR, mods)
	elif c.has_method("add_buff"):
		c.add_buff(id, DUR, mods)
	var vur = []
	var t0 = Combat.saat_ms()
	pelerin(pj, c, DUR, func(t: float): return [t / 0.55, 0.0, 0.0, 1.0 - smoothstep(DUR - 0.25, DUR, t)], vur)
	var cw = weakref(c)
	Sfx.play("whoosh", c.global_position, 0.9)
	pj.every(DUR, 0.02, func(_i, _k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if not is_instance_valid(p) or p.get("shooter") == cc:
				continue
			if p.global_position.distance_to(cc.global_position + UP) < 2.3:   # hızlı atış bir karede bedene değmeden yakalansın
				var pp: Vector3 = p.global_position
				var f = _duz(cc.face_dir())
				var v = pp - cc.global_position
				var a = atan2(v.dot(f.cross(UP)), v.dot(-f))
				vur.append([(Combat.saat_ms() - t0) * 0.001, a, clampi(int((1.45 - v.y) / 0.26), 0, 4)])
				sac(pj, pp, 3, 1.0, 0.9, 0.34)
				p.queue_free())
	pj.after(DUR - 0.2, func():   # pelerin dağılır
		var cc = cw.get_ref()
		if cc != null and is_instance_valid(cc):
			sac(pj, cc.global_position + UP * 1.0, 18, 1.4, 1.5, 0.42))


# ================================================================== 059 Tennyo no Mai
static func hagoromo_tennyo_no_mai(pj, c: Node3D, t: Node3D) -> void:
	const ID := "hagoromo_tennyo_no_mai"
	var tt = pj.tg(c, t, 10.0)
	pj.busy(c, 1.2)
	var d: Vector3 = pj._face(c, tt)
	var cw = weakref(c)
	var f0 = c.facing if "facing" in c else 0.0
	var hitk = {}
	var N = 45
	var DOG = {}
	var DUR = 1.75
	suru(pj, N, DUR, func(i: int, u: float) -> Array:   # her tur bir öncekinden yukarıda, bilekten savrulan bıçak tüyler
		var e = u * DUR - i * 1.05 / N
		if e < 0.0:
			return [Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3.ZERO), 0.0, 0.0]
		if not DOG.has(i):
			var cc = cw.get_ref()
			if cc == null or not is_instance_valid(cc):
				DOG[i] = null
			else:
				var b: Vector3 = I.kemik(cc, "RightHand" if i % 2 == 0 else "LeftHand", 0.6)
				var ds = _duz(b - cc.global_position)
				b.y = cc.global_position.y + 0.55 + (i / 15) * 0.55 + (i % 15) * 0.025
				DOG[i] = [b, (ds + ds.cross(UP) * 0.7).normalized(), randf() * TAU]
		var q = DOG[i]
		if q == null:
			return [Transform3D(Basis.from_scale(Vector3.ONE * 0.001), Vector3.ZERO), 0.0, 0.0]
		var yl = 2.6 * (1.0 - exp(-e * 6.0))
		var kv = q[1].rotated(UP, -e * 1.6)
		var p = q[0] + kv * yl + Vector3.DOWN * 0.9 * maxf(0.0, e - 0.25)
		var yn = (kv + kv.cross(UP) * -0.5).normalized().lerp(Vector3(sin(e * 7.0 + q[2]) * 0.8, 0.5, cos(e * 6.0 + q[2]) * 0.8), smoothstep(0.25, 0.7, e))
		return [Transform3D(ydon(yn, q[2] + e * 9.0).scaled(Vector3.ONE * 0.55), p), fmod(i * 0.37, 1.0), minf(1.0, e * 20.0) * (1.0 - smoothstep(0.45, 0.68, e))])
	for q in 3:
		pj.after(0.02 + q * 0.366, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var kc := [cc]
			var h = 0.70 + q * 0.50
			LazyFx.g("IntonV2").yay(pj, 0.40, 0.17 - q * 0.02, HAG, func():
				var x = VFX.canli(kc)
				return (x.global_position + UP * h) if x != null else Vector3.ZERO, d, d.cross(UP), func(s: float):
					return [1.05 + q * 0.20, -TAU * s * 0.95, -TAU * s * 0.95 + 1.9 * sin(s * PI), sin(s * PI) * 0.9]))
	pj.every(1.1, 1.0 / 60.0, func(i, k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		if "facing" in cc:
			cc.facing = f0 + k * TAU * 3.0
		if cc is CharacterBody3D:
			cc.velocity = d * 6.0
		for e in pj.enemies_near(cc, cc.global_position, 2.4):
			var key = "%d_%d" % [e.get_instance_id(), i / 20]
			if hitk.has(key):
				continue
			hitk[key] = true
			e.take_hit(pj.inf(cc, ID, 0.5, {"knock": 3.0, "kind": "heavy", "bleed": 1.0, "hitstop": 0.03}))
			var ep: Vector3 = e.global_position + UP * (0.7 + 0.45 * (i / 20))
			kes(pj, ep, (d.cross(UP) + UP * 0.25).normalized(), 0.9)
			sac(pj, ep, 3, 1.8, 0.7, 0.32), func():
		var cc = cw.get_ref()
		if cc != null and is_instance_valid(cc) and cc is CharacterBody3D:
			cc.velocity = Vector3.ZERO)
	Sfx.play("whoosh", c.global_position, 1.1)


# ================================================================== 060 Tobi Hane Otoshi
## Kollara dizilen tüy kanatlar. ac(t) → [açıklık 0-1, görünürlük]
static func kol_kanat(pj, c: Node3D, dur: float, ac: Callable) -> void:
	var cw = weakref(c)
	var S := [Vector3.ZERO, Vector3.FORWARD]
	suru(pj, 20, dur, func(i: int, u: float) -> Array:
		var cc = cw.get_ref()
		if cc != null and is_instance_valid(cc) and i == 0:
			S[0] = I.kemik(cc, "UpperChest", 0.74)
			S[1] = _duz(cc.face_dir())
		var b: Array = ac.call(u * dur)
		var s = -1.0 if i < 10 else 1.0
		var k = (i % 10) / 9.0
		var f: Vector3 = S[1]
		var sg = f.cross(UP) * s
		var o = b[0]
		var kol = (sg * lerpf(0.25, 1.0, o) + UP * lerpf(1.0, 0.22, o) - f * lerpf(0.35, 0.12, o)).normalized()   # kapalıyken yukarı toplanır
		var p = S[0] - f * 0.10 + sg * 0.16 + kol * k * 0.85
		var yn = kol * lerpf(0.9, 0.35 + k * 1.1, o) + Vector3.DOWN * lerpf(-0.5, 0.95 - k * 0.8, o) - f * 0.25
		var L = lerpf(0.65, 1.15, sin((0.25 + k * 0.7) * PI)) * lerpf(0.75, 1.0, o)
		return [Transform3D(ydon(yn, 0.0).rotated(yn.normalized(), s * 1.2).scaled(Vector3(1.3, 1, 1.3) * L), p), 0.3 + 0.6 * k, b[1]])


static func hagoromo_tobi_hane_otoshi(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 16.0)
	pj.busy(c, 1.2)
	var id = "hagoromo_tobi_hane_otoshi"
	var d: Vector3 = pj._face(c, tt)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + d * 8.0)
	var p0: Vector3 = c.global_position
	var cw = weakref(c)
	pj.anim(c, "jump", 1.3)
	sac(pj, p0 + UP * 0.8, 16, 5.0, 0.9, 0.45, Vector3.DOWN * 1.6)   # sıçrayışta tüyler aşağı itilir
	Y._toz(pj, p0 + UP * 0.2, 1.2, 0.8, UP * 0.3, TOP)
	# yükselişte yarı açık, askıda tam açık, dalışta kapanır
	kol_kanat(pj, c, 1.0, func(s: float): return [smoothstep(0.05, 0.42, s) * (1.0 - smoothstep(0.62, 0.72, s)), smoothstep(0.0, 0.12, s) * (1.0 - smoothstep(0.92, 1.0, s))])
	pj.every(0.9, 1.0 / 60.0, func(i, k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var top = p0.lerp(at, 0.5) + UP * 6.0
		var p: Vector3
		if k < 0.45:
			p = p0.lerp(top, k / 0.45)
		elif k < 0.7:
			p = top + UP * sin((k - 0.45) / 0.25 * PI) * 0.3   # süzülür
		else:
			p = top.lerp(at, pow((k - 0.7) / 0.3, 2.0))
		cc.global_position = p
		if cc is CharacterBody3D:
			cc.velocity = Vector3.ZERO
		if i == 39:
			var dv = (at - p).normalized()
			for q in [-1.0, 1.0]:
				LazyFx.g("IntonV2").ciz(pj, p + d.cross(UP) * q * 0.35, at + d.cross(UP) * q * 0.15 - dv * 0.6, 0.34, 0.07, HAG), func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		pj._kick_pose(cc, 0.3)
		for s in [-1.0, 1.0]:   # iki ayağın bastığı iki ayrı çukur
			I.leke(pj, at + d.cross(UP) * s * 0.28, 0.75, [Color("2A1D14"), Color("4B3423"), Color("7D5E40")], 0.06, 2.4, 0.6, d * 0.5)
		_tac(pj, at, 16, 1.2, 0.75)
		sac(pj, at + UP * 0.4, 14, 5.0, 1.2, 0.40, UP * 0.5)
		Y._tas(pj, at, 12, 6.0, 0.13)
		for s in 4:
			var a = s * PI * 0.5 + 0.4
			Y._toz(pj, at + UP * 0.2, 1.0, 0.8, Vector3(cos(a), 0.15, sin(a)) * 1.9, TOP)
		Sfx.play("boom", at, 1.0)
		pj.shake(0.4)
		for e in pj.enemies_near(cc, at, 2.6):
			e.take_hit(pj.inf(cc, id, 1.6, {"knock": 6.0, "launch": -3.0, "kind": "heavy", "stun": 0.6, "hitstop": 0.1})))


## Darbenin çevresine dışa yatık saplanan tüy tacı: eşitsiz boy ve aralık
static func _tac(pj, at: Vector3, n: int, r: float, boy: float) -> void:
	var T = []
	for i in n:
		var a = TAU * i / n + randf_range(-0.16, 0.16)
		var o = Vector3(cos(a), 0, sin(a))
		T.append([pj.gp(at + o * r * randf_range(0.8, 1.35)), (o + UP * randf_range(0.5, 1.2)).normalized(), boy * randf_range(0.6, 1.25), randf() * TAU, randf() * 0.10, randf_range(0.0, 0.4)])
	suru(pj, n, 1.9, func(i: int, u: float) -> Array:
		var q = T[i]
		var e = u * 1.9 - q[4]
		var k = clampf(e / 0.10, 0.0, 1.0)
		var dv = smoothstep(1.0 + q[5], 1.4 + q[5], e)
		var yn = q[1].lerp(Vector3(q[1].x, 0.03, q[1].z).normalized(), dv) + Vector3(sin(e * 40.0 + q[3]) * 0.12 * exp(-e * 7.0), 0, 0)
		# uç toprakta: kök dışarıda kalır
		return [Transform3D(ydon(-yn, q[3]).scaled(Vector3.ONE * q[2] * maxf(0.001, k)), q[0] + yn * q[2] * 0.82), 0.6, k * (1.0 - smoothstep(1.35, 1.75, e))])


# ================================================================== 061 Ha Shibari
static func hagoromo_ha_shibari(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.6)
	var id = "hagoromo_ha_shibari"
	var tt = pj.tg(c, t, 20.0)
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "throw", 1.8)
	var cw = weakref(c)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + d * 7.0)
	var from: Vector3 = pj.hand_pos(c)
	var S = []
	for k in 4:
		var a = k * TAU / 4.0 + PI * 0.25
		var o = Vector3(cos(a), 0, sin(a))
		S.append([pj.gp(at + o * 1.3), (UP + o * 0.22).normalized(), [2.5, 2.2, 2.75, 2.35][k], o])
	var DUR = 2.3
	suru(pj, 4, DUR, func(i: int, u: float) -> Array:   # dört uzun tüy uçları önde saplanır; çözülünce dışa devrilir
		var q = S[i]
		var e = u * DUR
		var k = clampf(e / 0.09, 0.0, 1.0)
		var dv = smoothstep(1.95, 2.25, e)
		var yn: Vector3 = q[1].lerp(q[3], dv * 0.9).normalized()
		yn = (yn + q[3].cross(UP) * sin(e * 60.0 + i) * 0.05 * exp(-e * 8.0)).normalized()
		var kok = from.lerp(q[0] + yn * q[2] * 0.88, k)
		var yy = (q[0] - from).normalized().lerp(-yn, k)
		return [Transform3D(ydon(yy, i * 1.3).scaled(Vector3(0.62, 1, 0.62) * q[2]), kok), 0.7, 1.0 - smoothstep(2.08, 2.3, e)])
	for q in S:
		pj.after(0.09, func(): Y._tas(pj, q[0], 4, 3.0, 0.07))
	# teller önce sarkık, sonra gerilip dümdüz olur; bitişte yeniden gevşer
	var tel = func(i: int, j: int, h0: float, h1: float, en: float, sark: float):
		I.serit(pj, 1.98, en, ISIK, func(u: float) -> Array:
			var e = u * 1.98
			var g = smoothstep(0.08, 0.13, e)
			if g < 0.05:
				return []
			var a: Vector3 = S[i][0] + S[i][1] * h0
			var b: Vector3 = S[j][0] + S[j][1] * h1
			var sk = sark * (1.0 - smoothstep(0.12, 0.24, e)) + 0.045 * sin(e * 85.0) * exp(-maxf(0.0, e - 0.22) * 9.0) * (1.0 if e > 0.22 else 0.0) + 0.5 * smoothstep(1.72, 1.98, e)
			var o = []
			for m in 15:
				var s = m / 14.0
				o.append(a.lerp(b, s * g) + Vector3.DOWN * sin(s * PI) * sk)
			return o, {"incel": 0.0, "sa": func(u: float, s: float):
				return (0.75 + 0.25 * sin(s * 9.0 - u * 30.0)) * (1.0 - smoothstep(0.90, 1.0, u))})
	for k in 4:
		tel.call(k, (k + 1) % 4, 0.75, 0.75 + 0.35 * (k % 2), 0.045, 0.45)
		tel.call(k, (k + 1) % 4, 1.45 - 0.2 * (k % 2), 1.35, 0.026, 0.65)
	tel.call(0, 2, 1.15, 1.15, 0.055, 0.35)
	tel.call(1, 3, 1.25, 1.05, 0.055, 0.35)
	pj.after(2.0, func(): sac(pj, at + UP * 1.2, 9, 1.2, 1.2, 0.36))
	Sfx.play("whoosh", at, 1.4)
	pj.after(0.1, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		for e in pj.enemies_near(cc, at, 1.4):
			pj.st(e, "bind", 2.0)
			e.take_hit(pj.inf(cc, id, 0.6, {"knock": 0.0, "kind": "light", "hitstop": 0.04})))


# ================================================================== 062 Senjō Hōkō
static func hagoromo_senjo_hoko(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.8)
	var id = "hagoromo_senjo_hoko"
	pj.anim(c, "power", 1.2)
	var mods = {"melee": 1.3, "_name": "Senjō Hōkō", "_desc": "savaş narası: yakın dövüş darbelerin daha sert"}
	if c is Player:
		Buffs.add(id, 8.0, mods)
	elif c.has_method("add_buff"):
		c.add_buff(id, 8.0, mods)
	var p: Vector3 = c.global_position
	var f = _duz(c.face_dir())
	var sg = f.cross(UP)
	var ov = Y._ov(c)
	if ov != null:   # göğüs kafesi nefesle açılır, narayla iner
		var tw = pj.create_tween()
		var ko := [ov]
		tw.tween_method(func(v: float):
			if ko[0] != null and is_instance_valid(ko[0]):
				ko[0].bulk["UpperChest"] = v
				ko[0].bulk["Chest"] = lerpf(1.0, v, 0.6), 1.0, 1.22, 0.12)
		tw.tween_interval(0.35)
		tw.tween_method(func(v: float):
			if ko[0] != null and is_instance_valid(ko[0]):
				ko[0].bulk["UpperChest"] = v
				ko[0].bulk["Chest"] = lerpf(1.0, v, 0.6), 1.22, 1.0, 0.25)
		tw.tween_callback(func():
			if ko[0] != null and is_instance_valid(ko[0]):
				ko[0].bulk.erase("UpperChest")
				ko[0].bulk.erase("Chest"))
	var ag: Vector3 = I.kemik(c, "Head", 0.88) + f * 0.18
	var V = LazyFx.g("IntonV2")
	for w in 4:   # ağızdan çıkan titreşim: önde geniş, yanlarda kopuk yaylar
		pj.after(0.04 + w * 0.09, func():
			for q in [[0.0, 0.85, 0.24, 0.0], [1.75, 0.42, 0.15, 0.10], [-1.65, 0.50, 0.15, -0.06], [3.0, 0.32, 0.10, 0.04]]:
				var y = ag + UP * (q[3] - w * 0.10)
				V.yay(pj, 0.46, q[2] * (1.0 - w * 0.12), HAG if w % 2 == 0 else ISIK, func(): return y, f, sg, func(s: float):
					var r = lerpf(0.25, 6.0, 1.0 - pow(1.0 - s, 1.6))
					return [r, q[0] - q[1] * (0.6 + 0.4 * s), q[0] + q[1] * (0.6 + 0.4 * s), (1.0 - smoothstep(0.35, 1.0, s)) * 0.85]))
	for k in 7:
		var a = lerpf(-1.3, 1.3, k / 6.0)
		var o = f * cos(a) + sg * sin(a)
		Y._toz(pj, pj.gp(p + o * 0.9) + UP * 0.2, 1.0 + 0.4 * cos(a), 0.9, o * (2.2 + 2.0 * cos(a)), TOP)
	Y._tas(pj, pj.gp(p), 8, 4.0, 0.08, f * 0.6)
	Sfx.play("roar", p, 1.2)
	pj.shake(0.3)
	for e in pj.enemies_near(c, p, 6.0):
		pj.st(e, "stun", 0.9)
		e.take_hit(pj.inf(c, id, 0.3, {"knock": 4.0, "kind": "light", "hitstop": 0.05, "dir": (e.global_position - p).normalized()}))


# ================================================================== 063 Hane Tatsumaki
static func hagoromo_hane_tatsumaki(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var id = "hagoromo_hane_tatsumaki"
	var tt = pj.tg(c, t, 20.0)
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "cast", 1.2)
	var cw = weakref(c)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + d * 7.0)
	var N = 40
	var DUR = 2.05
	suru(pj, N, DUR, func(i: int, u: float) -> Array:   # iki kollu burgu; uçlar yukarı, taban yükseldikçe daralır
		var e = u * DUR
		var kl = i % 2
		var h = (i / 2) / float(N / 2 - 1)
		var gir = smoothstep(h * 0.30, h * 0.30 + 0.16, e)
		var dag = smoothstep(1.80, 2.05, e)
		var tb = lerpf(1.45, 0.28, smoothstep(0.15, 1.1, e))
		var r = lerpf(tb, 1.55, pow(h, 0.8)) + dag * (0.8 + h)
		var a = kl * PI + h * 5.2 - e * 9.5
		var o = Vector3(cos(a), 0, sin(a))
		var tn = Vector3(sin(a), 0, -cos(a))
		var p = at + o * r + UP * (0.10 + h * 3.0 + dag * 0.5 * sin(i * 2.1))
		var yn = tn * 0.85 + UP * (0.75 + 0.35 * h) + o * 0.18
		return [Transform3D(ydon(yn, 0.0).rotated(yn.normalized(), -a + 0.6).scaled(Vector3(1.15, 1, 1.15) * lerpf(0.55, 0.95, h) * maxf(0.001, gir)), p), 0.25 + 0.7 * kl, gir * (1.0 - dag)])
	for q in 2:   # burgunun iki hava dişi
		I.serit(pj, 1.9, 0.15 - q * 0.05, HAG, func(u: float) -> Array:
			var e = u * 1.9
			var tb = lerpf(1.45, 0.28, smoothstep(0.15, 1.1, e))
			var o = []
			for m in 34:
				var h = m / 33.0 * smoothstep(0.0, 0.35, e)
				var a = q * PI + h * 5.2 - e * 9.5 - 0.5
				var r = lerpf(tb, 1.55, pow(h, 0.8)) + 0.12
				o.append(at + Vector3(cos(a) * r, 0.12 + h * 3.0, sin(a) * r))
			return o, {"sa": func(u: float, s: float): return 0.6 * (1.0 - smoothstep(0.85, 1.0, u)) * (0.5 + 0.5 * sin(s * 14.0 - u * 40.0))})
	for q in 4:
		pj.after(q * 0.35, func():
			var a = q * 1.7
			Y._toz(pj, at + Vector3(cos(a), 0.15, sin(a)) * 0.7, 0.9, 0.8, Vector3(cos(a + 1.2), 0.5, sin(a + 1.2)) * 1.4, TOP))
	pj.every(1.8, 1.0 / 30.0, func(i, _k):
		var cc = cw.get_ref()
		if i % 9 == 0 and cc != null and pj.live(cc):
			for e in pj.enemies_near(cc, at, 1.8):
				if e is CharacterBody3D:
					e.velocity = UP * 4.0
				var a = i * 0.7
				kes(pj, e.global_position + UP * randf_range(0.7, 1.5), (Vector3(cos(a), 0.5, sin(a))).normalized(), 0.8)
				e.take_hit(pj.inf(cc, id, 0.35, {"knock": 0.0, "launch": 2.0, "kind": "light", "bleed": 1.5, "hitstop": 0.0})))
	Sfx.play("wind", at, 1.2)


# ================================================================== 064 Sōki Giri
static func _tuy_kilic(pj, c: Node3D, sure: float) -> void:
	var ba = pj.bone_attach(c, "RightHand")
	if ba == null:
		return
	var n = I.mi(tuy(), hmat())
	ba.add_child(n)
	n.rotation = Vector3(PI * 0.5, 0, PI * 0.5)
	n.scale = Vector3(0.05, 0.05, 0.05)
	n.create_tween().tween_property(n, "scale", Vector3(0.62, 1.35, 0.62), 0.09).set_ease(Tween.EASE_OUT)
	pj.free_after(sure, ba)


static func hagoromo_soki_giri(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 0.9)
	var id = "hagoromo_soki_giri"
	if tt == null:
		return
	var d: Vector3 = pj._face(c, tt)
	var sd = d.cross(UP).normalized()
	var p1: Vector3 = pj.gp(tt.global_position - d * 1.3 + sd * 1.2)
	var p2: Vector3 = pj.gp(tt.global_position - d * 1.3 - sd * 1.2)
	var p0: Vector3 = c.global_position
	LazyFx.g("IntonV2").ciz(pj, p0 + UP * 1.0, p1 + UP * 1.0, 0.26, 0.10, HAG)
	c.global_position = p1
	var cl = pj.decoy(c, p2, 0.8)
	if cl != null:
		cl.set_meta("no_smoke", true)
	var T = []
	for i in 14:
		T.append([randf() * TAU, randf_range(0.2, 1.7), randf()])
	suru(pj, 14, 0.30, func(i: int, u: float) -> Array:   # kopya, içe toplanan tüylerden ete bürünür
		var q = T[i]
		var a = q[0] + u * 4.0
		var o = Vector3(cos(a), 0, sin(a))
		return [Transform3D(ydon(o.cross(UP) + UP * 0.4, q[0]).scaled(Vector3.ONE * lerpf(0.55, 0.2, u)), p2 + o * lerpf(1.2, 0.2, u) + UP * q[1]), q[2], sin(u * PI)])
	var cw = weakref(c)
	var tw = weakref(tt)
	var lw = weakref(cl) if cl != null else null
	pj.after(0.10, func():
		for w in [cw, lw]:
			var x = w.get_ref() if w != null else null
			if x != null and is_instance_valid(x):
				_tuy_kilic(pj, x, 0.5))
	pj.after(0.2, func():
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		pj._face(cc, x)
		pj.anim(cc, "slash_c", 2.4)
		var kl = lw.get_ref() if lw != null else null
		if kl != null and is_instance_valid(kl):
			pj.anim(kl, "slash_c", 2.4)
		var cen: Vector3 = x.global_position + UP * 1.1 - d * 0.35
		var V = LazyFx.g("IntonV2")
		for s in [-1.0, 1.0]:   # iki bıçak ters köşegenlerden inip ortada buluşur
			var bg = cen + sd * s * 1.35 + UP * 1.05
			var sn = cen - sd * s * 1.05 - UP * 0.85
			I.serit(pj, 0.30, 0.26, HAG, func(u: float) -> Array:
				var k1 = clampf(u * 3.2, 0.0, 1.0)
				var k0 = clampf(u * 2.4 - 0.9, 0.0, 1.0)
				var o = []
				for m in 17:
					var q = lerpf(k0, k1, m / 16.0)
					o.append(bg.lerp(sn, q) - d * sin(q * PI) * 0.35)
				return o if k1 - k0 > 0.03 else [])
			V.ciz(pj, bg, sn, 0.22, 0.05, ISIK)
		pj.after(0.05, func():
			I.nokta(pj, cen, 0.75, ISIK, 0.015, 0.02, 0.09, {"yildiz": 0.9})
			I.sac(pj, I.kiymik_mesh(), [Color("B3A3A1"), Color("F3EBD9"), Color("FFF6D8")], cen, 9, 6.0, 0.28, 0.05, {"dus": 9.0}))
		pj.after(0.1, func(): sac(pj, cen, 7, 3.0, 0.8, 0.34))
		Sfx.play("swing_sword", cen, 1.2)
		x.take_hit(pj.inf(cc, id, 1.4, {"knock": 8.0, "kind": "heavy", "bleed": 3.0, "hitstop": 0.1, "pierce_guard": true})))


# ================================================================== 065 Ukyū Rakuha
static func hagoromo_ukyu_rakuha(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 1.6)
	var id = "hagoromo_ukyu_rakuha"
	var d: Vector3 = pj._face(c, tt)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var p0: Vector3 = c.global_position
	pj.anim(c, "jump", 1.2)
	var hold = {"at": pj.gp(tt.global_position if tt else c.global_position + d * 6.0)}
	sac(pj, p0 + UP * 0.8, 10, 4.0, 0.9, 0.42, Vector3.DOWN)
	Y._toz(pj, p0 + UP * 0.2, 1.4, 0.8, UP * 0.3, TOP)
	# pelerin: çıkışta örülür, askıda yatay açılır, inişte sivri kılıf olur
	pelerin(pj, c, 1.44, func(s: float): return [s / 0.30, smoothstep(0.28, 0.46, s) * (1.0 - smoothstep(0.98, 1.10, s)), smoothstep(0.98, 1.12, s), 1.0 - smoothstep(1.39, 1.44, s)])
	pj.every(1.4, 1.0 / 60.0, func(i, k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		if x != null and is_instance_valid(x) and k < 0.75:
			hold["at"] = pj.gp(x.global_position)
		var at: Vector3 = hold["at"]
		var hover: Vector3 = p0 + UP * 7.0
		var p: Vector3
		if k < 0.3:
			p = p0.lerp(hover, k / 0.3)
		elif k < 0.75:
			p = hover + UP * sin(k * 20.0) * 0.15   # havada asılı
		else:
			p = hover.lerp(at, pow((k - 0.75) / 0.25, 2.0))
		cc.global_position = p
		if cc is CharacterBody3D:
			cc.velocity = Vector3.ZERO
		if i == 66:
			var dv = (at - p).normalized()
			for q in 4:
				var a = q * PI * 0.5 + 0.5
				var o = Vector3(cos(a), 0, sin(a)) * 0.55
				LazyFx.g("IntonV2").ciz(pj, p + o, at + o * 0.4 - dv, 0.32, 0.08 + 0.04 * (q % 2), HAG), func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var at: Vector3 = hold["at"]
		pj._kick_pose(cc, 0.3)
		I.leke(pj, at, 2.0, [Color("241811"), Color("49321F"), Color("7D5E40")], 0.06, 3.6, 0.8, d * 0.25)
		for k in 7:   # sivri uçtan dışa koşan yarıklar
			var a = TAU * k / 7.0 + randf_range(-0.2, 0.2)
			var o = Vector3(cos(a), 0, sin(a))
			var P = []
			var R = []
			for m in 6:
				var u = m / 5.0
				P.append(pj.gp(at + o * (0.5 + u * [2.6, 1.7, 3.1][k % 3]) + o.cross(UP) * sin(u * 7.0 + k) * 0.2) - at + UP * 0.02)
				R.append(0.17 * pow(1.0 - u, 0.8) + 0.012)
			var n = I.mi(I.boru(P, R, 5, 0.3, true), I.mat("govde", [Color("17100B"), Color("33241A"), Color("6B4E36")]))
			I.koy(pj, n, at)
			I.git(n, "bas", 0.0, 1.0, 0.12)
			I.git(n, "kuy", 0.0, 1.0, 0.8, 3.0)
			I.sil(n, 3.9)
		_tac(pj, at, 24, 1.9, 1.15)
		_tac(pj, at, 9, 0.8, 0.8)
		sac(pj, at + UP * 0.5, 22, 9.0, 1.4, 0.45, UP * 0.5)
		Y._tas(pj, at, 22, 10.0, 0.22)
		for k in 7:
			var a = TAU * k / 7.0
			Y._toz(pj, at + Vector3(cos(a), 0.2, sin(a)) * 0.9, 1.4 + 0.4 * (k % 2), 1.0, Vector3(cos(a), 0.25, sin(a)) * 3.4, TOP)
		Sfx.play("boom", at, 0.7)
		pj.shake(0.6)
		for e in pj.enemies_near(cc, at, 3.5):
			var v: Vector3 = e.global_position - at
			v.y = 0
			e.take_hit(pj.inf(cc, id, 1.8 if v.length() < 1.6 else 0.9, {"knock": 10.0, "launch": 4.0, "kind": "heavy", "stun": 0.5, "hitstop": 0.12, "dir": v.normalized() if v.length() > 0.1 else d})))
