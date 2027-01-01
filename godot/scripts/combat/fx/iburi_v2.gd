class_name IburiV2
## Iburi (klan 104-113). Oynanış sayıları eskisiyle aynı. Duman = kesik kenarlı kalın loblar + aralarında açık geçitler + ince açık ters kıvrım.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const UP := Vector3.UP
const DU := [Color("34343F"), Color("797E89"), Color("D2D5DA")]
const KOYU := [Color("1E1E27"), Color("4A4D58"), Color("9A9FA9")]
const PAS := [Color("4A2414"), Color("B5551F"), Color("F2B36A")]

const LOB_SH := """
shader_type spatial;
render_mode blend_mix, cull_back, depth_draw_never, specular_disabled, diffuse_lambert_wrap, shadows_disabled;
""" + I.RENK + """
uniform vec3 s0 : source_color = vec3(0.29, 0.14, 0.08);
uniform vec3 s1 : source_color = vec3(0.71, 0.33, 0.12);
uniform vec3 s2 : source_color = vec3(1.0, 0.80, 0.46);
uniform float yakin = 0.9;
varying vec3 lp;
varying vec4 oz;
""" + I.GUR + """
void vertex() {
	oz = INSTANCE_CUSTOM;
	vec3 q = VERTEX * 1.5 + vec3(oz.x * 37.0, oz.x * 11.0 - TIME * 0.35, oz.x * 23.0);
	float n = ivn(q) - 0.5;
	float m = ivn(q * 2.3 + 5.0) - 0.5;
	VERTEX *= 1.0 + n * 0.55 + m * 0.22;
	NORMAL = normalize(NORMAL - (vec3(ivn(q + vec3(0.25, 0.0, 0.0)), ivn(q + vec3(0.0, 0.25, 0.0)), ivn(q + vec3(0.0, 0.0, 0.25))) - ivn(q)) * 1.5);
	lp = VERTEX + vec3(oz.x * 19.0);
}
void fragment() {
	float uz = -VERTEX.z;
	vec3 nn = normalize(NORMAL);
	float kn = clamp(dot(nn, VIEW), 0.0, 1.0);
	vec3 q = lp * 1.7 + vec3(0.0, -TIME * 0.45, 0.0);
	float w0 = ivn(q);
	float n = ivn(q * 1.5 + vec3(w0 * 1.9, w0 * 1.3, 4.0)) * 0.58 + ivn(q * 3.7 + vec3(0.0, w0 * 2.6, w0 * 1.7)) * 0.30 + ivn(q * 8.5) * 0.12;
	float er = oz.z;
	float a = smoothstep(0.05, 0.66, kn - (n - 0.32) * 0.75);
	a *= smoothstep(er * 1.15 - 0.10, er * 1.15 + 0.22, 1.02 - n);
	vec3 w = normalize((INV_VIEW_MATRIX * vec4(nn, 0.0)).xyz);
	float is = clamp(dot(w, normalize(vec3(0.35, 0.85, 0.35))) * 0.5 + 0.5, 0.0, 1.0);
	float t = is * 0.98 + (0.52 - n) * 0.62 - 0.07 + (oz.y - 0.5) * 0.35;
	vec3 col = mix(c0, c1, smoothstep(0.12, 0.55, t));
	col = mix(col, c2, smoothstep(0.60, 1.10, t));
	float ko = clamp(oz.w, 0.0, 1.0);
	float sn = clamp((1.0 - kn) * 0.95 + (n - 0.35) * 0.9, 0.0, 1.0) * ko;
	vec3 si = mix(s0, s1, smoothstep(0.15, 0.6, sn));
	si = mix(si, s2, smoothstep(0.62, 0.95, sn));
	col = mix(col, si, smoothstep(0.10, 0.60, sn));
	ALBEDO = col * 0.62;
	EMISSION = col * (0.36 + 0.55 * sn);
	ALPHA = a * 0.94 * smoothstep(yakin * 0.4, yakin * 1.6, uz);
	ROUGHNESS = 1.0;
}
"""

const BEDEN_SH := """
shader_type spatial;
render_mode cull_back, depth_prepass_alpha, specular_disabled, diffuse_lambert_wrap, shadows_disabled;
""" + I.RENK + """
uniform vec4 oyuk = vec4(0.0, -999.0, 0.0, 0.0);
uniform vec3 yon = vec3(0.0, 0.0, 1.0);
uniform float coz = 0.0;
varying vec3 wp;
""" + I.GUR + """
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float n = ivn(mod(w, 200.0) * 5.0 + vec3(0.0, -TIME * 1.2, 0.0));
	VERTEX += NORMAL * (0.006 + 0.05 * n * n);
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec3 p = mod(wp, 200.0);
	float w0 = ivn(p * 4.0 + vec3(0.0, -TIME * 0.7, 0.0));
	float n = ivn(p * vec3(8.0, 4.0, 8.0) + vec3(w0 * 1.8, -TIME * 1.2, w0 * 1.4)) * 0.62 + ivn(p * vec3(19.0, 9.0, 19.0) + vec3(0.0, -TIME * 2.1, w0 * 2.0)) * 0.38;
	float fr = 1.0 - clamp(abs(dot(normalize(NORMAL), VIEW)), 0.0, 1.0);
	float al = smoothstep(0.98 - coz, 0.70 - coz, n + fr * 0.42 - 0.10);
	vec3 d = wp - oyuk.xyz;
	d -= yon * dot(d, yon) * 0.85;
	float od = length(d) + (n - 0.5) * 0.12;
	al *= oyuk.w > 0.001 ? smoothstep(oyuk.w - 0.03, oyuk.w + 0.05, od) : 1.0;
	vec3 w = normalize((INV_VIEW_MATRIX * vec4(normalize(NORMAL), 0.0)).xyz);
	float is = clamp(dot(w, normalize(vec3(0.35, 0.85, 0.35))) * 0.5 + 0.5, 0.0, 1.0);
	float t = is * 0.62 + (0.5 - n) * 0.95 + 0.16;
	vec3 col = mix(mix(c0, c1, smoothstep(0.12, 0.55, t)), c2, smoothstep(0.60, 0.95, t));
	col = mix(col, c2, smoothstep(0.07, 0.0, od - oyuk.w) * step(0.01, oyuk.w) * 0.8);
	ALBEDO = col * 0.62;
	EMISSION = col * 0.36;
	ALPHA = al;
	ROUGHNESS = 1.0;
}
"""


static func _mesh() -> Mesh:
	return I.cached("ibu_lob", func():
		var s = SphereMesh.new()
		s.radius = 1.0
		s.height = 2.0
		s.radial_segments = 32
		s.rings = 18
		return s)


static func _mat(pal: Array) -> ShaderMaterial:
	return I.cached("ibu_mat" + pal[1].to_html(), func(): return Y._mal(LOB_SH, "ibu_lob", pal))


## Lob sürüsü. fn(i, geçen sn) -> [konum, ölçek(Vector3), uzama yönü, ton, erime, ısı]
static func duman(pj, n: int, dur: float, fn: Callable, pal := DU) -> MultiMeshInstance3D:
	var mm = MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = _mesh()
	mm.instance_count = n
	var x = MultiMeshInstance3D.new()
	x.multimesh = mm
	x.material_override = _mat(pal)
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	x.extra_cull_margin = 40.0
	pj.get_tree().current_scene.add_child(x)
	x.global_transform = Transform3D.IDENTITY
	var g = func(el: float):
		for i in n:
			var r: Array = fn.call(i, el)
			var yn: Vector3 = r[2]
			var b = Basis.IDENTITY
			if yn.length() > 0.01:
				yn = yn.normalized()
				b = Basis(Quaternion(UP, yn)) if yn.y > -0.999 else Basis(Vector3.RIGHT, PI)
			var s: Vector3 = r[1] * 1.42   # kenarı yumuşak: komşu loblar iç içe geçsin
			if r[4] >= 1.0:
				s = Vector3.ONE * 0.0001
			mm.set_instance_transform(i, Transform3D(b * Basis.from_scale(Vector3(maxf(s.x, 0.0001), maxf(s.y, 0.0001), maxf(s.z, 0.0001))), r[0]))
			mm.set_instance_custom_data(i, Color(fmod(i * 0.618, 1.0), r[3], clampf(r[4], 0.0, 1.0), r[5]))
	g.call(0.0)
	var tw = x.create_tween()
	tw.tween_method(g, 0.0, dur, dur)
	tw.tween_callback(x.queue_free)
	return x


## Beden noktaları: önce eklemler (omuz, dirsek, kalça, diz), sonra aradaki boşluklar
const BD := [["LeftUpperArm", 0.78, 0.105], ["RightUpperArm", 0.78, 0.105], ["Hips", 0.50, 0.15], ["LeftLowerArm", 0.64, 0.075], ["RightLowerArm", 0.64, 0.075], ["LeftLowerLeg", 0.27, 0.095], ["RightLowerLeg", 0.27, 0.095],
	["Head", 0.92, 0.15], ["LeftHand", 0.52, 0.065], ["RightHand", 0.52, 0.065], ["LeftUpperLeg", 0.42, 0.12], ["RightUpperLeg", 0.42, 0.12], ["LeftFoot", 0.05, 0.085], ["RightFoot", 0.05, 0.085],
	["UpperChest", 0.74, 0.17], ["Chest", 0.66, 0.165], ["Spine", 0.58, 0.15]]


static func beden(c: Node3D) -> Array:
	var o = []
	for b in BD:
		var p = I.kemik(c, b[0], b[1])
		if b[0] == "Head":
			p += UP * 0.09
		o.append(p)
	return o


static func kivrim(pj, m: Vector3, r: float, yon: float, dur: float, en := 0.05, v := Vector3.ZERO) -> void:   # ince açık ters kıvrım
	var f = randf() * TAU
	var x = Vector3(cos(f), 0, sin(f))
	I.serit(pj, dur, en, DU, func(u: float) -> Array:
		var o = []
		for i in 19:
			var s = i / 18.0
			var a = yon * (s * 5.2 + u * 1.6)
			var rr = r * lerpf(1.0, 0.18, s) * (0.7 + 0.5 * u)
			o.append(m + v * u + x * cos(a) * rr + UP * (sin(a) * rr + s * r * 0.25))
		return o, {"sa": func(u: float, s: float): return minf(1.0, u * 7.0) * (1.0 - smoothstep(0.45, 1.0, u)) * (0.4 + 0.6 * s)})


## Beden dumana çözülür: omuz ve kol hissi ilk anda kalır, omuz-bel arası en son kapanır; yon'a gecikmeli kopar
static func dagil(pj, c: Node3D, yon: Vector3, dur := 0.7, guc := 1.0) -> void:
	var P = beden(c)
	var T = []
	for i in BD.size():
		T.append([Vector3(randf_range(-1, 1), randf_range(-0.2, 0.8), randf_range(-1, 1)), 0.03 + 0.22 * float(i) / BD.size() + (0.10 if i >= 14 else 0.0)])
	duman(pj, BD.size(), dur, func(i: int, el: float) -> Array:
		var g = T[i][1]
		var k = clampf((el - g) / maxf(0.05, dur - g), 0.0, 1.0)
		var e = 1.0 - pow(1.0 - k, 2.2)
		var v = yon * e * guc + T[i][0] * 0.42 * e
		var r = BD[i][2] * (1.15 + 1.7 * e)
		return [P[i] + v, Vector3(r, r * (1.0 + 0.5 * (1.0 - k)), r), UP.lerp(yon.normalized() if yon.length() > 0.05 else UP, k), 0.62 - 0.35 * fmod(i * 0.37, 1.0), pow(k, 1.7), 0.0])
	kivrim(pj, c.global_position + UP * 1.05, 0.34, -1.0, dur * 0.95, 0.055, yon * 0.7)


## Dumandan beden: eklemler önce yerine oturur, boşluklar sonra dolar; en son gerçek beden görünür
static func topla(pj, c: Node3D, dur := 0.42, kaynak := []) -> void:
	var kc := [c]
	var T = []
	for i in BD.size():
		var a = randf() * TAU
		T.append([Vector3(cos(a), randf_range(-0.2, 0.7), sin(a)) * randf_range(0.7, 1.3), 0.30 * float(i) / BD.size(), beden(c)[i]])
	var top = dur + 0.34
	duman(pj, BD.size(), top, func(i: int, el: float) -> Array:
		var cc = VFX.canli(kc)
		var h: Vector3 = T[i][2]
		if cc != null:
			h = I.kemik(cc, BD[i][0], BD[i][1]) + (UP * 0.09 if BD[i][0] == "Head" else Vector3.ZERO)
			T[i][2] = h
		var k = smoothstep(0.0, 1.0, clampf((el - T[i][1] * dur) / (dur * 0.7), 0.0, 1.0))
		var s: Vector3 = (kaynak[i % kaynak.size()] if kaynak.size() > 0 else h + T[i][0])
		var p = s.lerp(h, k) + UP * sin(k * PI) * 0.14
		var son = smoothstep(dur, top, el)
		var r = BD[i][2] * lerpf(1.9, 1.18, k) * (1.0 + son * 0.5)
		return [p + UP * son * 0.18, Vector3(r, r * 1.15, r), h - s if k < 0.9 else UP, 0.6, maxf(0.55 * (1.0 - k), son), 0.0])


static func goster(c: Node3D, ac: bool) -> void:
	if c != null and is_instance_valid(c) and c.get("model"):
		c.model.visible = ac


## Yol boyunca akan loblar. yol(s 0..1) canlı; bas(el) akışın ucu, kuy(el) kuyruğu
static func akis(pj, n: int, dur: float, yol: Callable, r0: float, r1: float, bas: Callable, kuy: Callable, kw := {}) -> void:
	var pal = kw.get("pal", DU)
	var hiz = float(kw.get("hiz", 1.2))
	var gz = float(kw.get("gez", 0.10))
	duman(pj, n, dur, func(i: int, el: float) -> Array:
		var s = fposmod((i + 0.5) / n + el * hiz, 1.0)
		var b = bas.call(el)
		var k = kuy.call(el)
		var ss = lerpf(k, b, s)
		var p: Vector3 = yol.call(ss)
		var q: Vector3 = yol.call(minf(1.0, ss + 0.03))
		var y = q - p
		if y.length() < 0.001:
			y = p - yol.call(maxf(0.0, ss - 0.03))
		var w = float(i) * 2.4 + el * 3.0
		var yy = y.normalized()
		var x = yy.cross(UP if absf(yy.y) < 0.95 else Vector3.RIGHT).normalized()
		var r = lerpf(r0, r1, ss) * (0.75 + 0.5 * fmod(i * 0.71, 1.0))
		p += (x * cos(w) + yy.cross(x) * sin(w)) * gz * r / maxf(r0, r1)
		var L = maxf(0.0, b - k) * float(kw.get("boy", 1.0))
		return [p, Vector3(r, maxf(r * 1.5, L / n * 1.7), r), y, 0.35 + 0.4 * fmod(i * 0.43, 1.0), (1.0 - smoothstep(0.0, 0.10, s)) * 0.6 + smoothstep(0.92, 1.0, s) * 0.45 + (1.0 if b - k < 0.02 else 0.0), float(kw.get("isi", 0.0))], pal)


static func nefes(p: Vector3, pit := 1.0) -> void:   # kısık nefes + ince üfleme
	Sfx.play("smoke", p, pit)
	Sfx.play("wind", p, 1.9 * pit, 0.22)


# ================================================================== 104 Kemuri Hyōi
## Bedenden iki ince akış: biri burna, biri dudağa; nefesle içeri çekilir
static func _nefesle(pj, c: Node3D, tt: Node3D) -> void:
	var a0: Vector3 = c.global_position + UP * 1.05
	var kt := [tt]
	var d0 = I.yon2(tt.global_position - a0)
	for q in 2:
		var of = UP * (0.045 if q == 0 else -0.045)
		var sag = d0.cross(UP) * (0.32 if q == 0 else -0.26)
		akis(pj, 13, 0.72, func(s: float) -> Vector3:
			var x = VFX.canli(kt)
			var f = (x.face_dir() if x != null and x.has_method("face_dir") else -d0)
			var h = (I.kemik(x, "Head", 0.88) if x != null else a0 + d0 * 2.0)
			var agz = h + UP * 0.05 + f * 0.13 + of
			var on = agz + f * 0.34 + sag * 0.35
			var m1 = a0.lerp(on, 0.5) + sag + UP * (0.35 if q == 0 else -0.10)
			var u = clampf(s, 0.0, 1.0)
			if u < 0.8:
				var v = u / 0.8
				return a0.lerp(m1, v).lerp(m1.lerp(on, v), v)
			return on.lerp(agz, (u - 0.8) / 0.2), 0.22, 0.035, func(el: float): return clampf(el / 0.34, 0.0, 1.0), func(el: float): return clampf((el - 0.26) / 0.40, 0.0, 1.0), {"hiz": 1.6, "gez": 0.14})


static func _sizinti(pj, x: Node3D) -> void:   # göz ve ağızdan sızan ince teller
	var h = I.kemik(x, "Head", 0.88) + UP * 0.06
	var f: Vector3 = x.face_dir() if x.has_method("face_dir") else Vector3.FORWARD
	var sd = f.cross(UP)
	for k in 3:
		var p = h + f * 0.13 + [sd * 0.035 + UP * 0.03, -sd * 0.035 + UP * 0.03, UP * -0.05][k]
		kivrim(pj, p, 0.07, -1.0 if k % 2 else 1.0, 0.9, 0.022, UP * 0.30 + f * 0.05)


static func kemuri_hyoi(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 10.0)
	pj.busy(c, 0.5)
	if tt == null:
		if c == Game.player:
			Hud.msg("Kemuri Hyōi: bedenine gireceğin hedef yakında olmalı (10 m).", Color(0.8, 0.75, 0.75))
		return
	var id = "kemuri_hyoi"
	var cw = weakref(c)
	var tw = weakref(tt)
	dagil(pj, c, I.yon2(tt.global_position - c.global_position) * 0.7, 0.55)
	goster(c, false)
	c.set_meta("ibushimi", true)   # duman hâli: rüzgâr dağıtır (enemy.gd / player kanon zayıflığı)
	_nefesle(pj, c, tt)
	pj.after(0.30, func():   # soluğu içine çeker: baş geriye, göğüs dolar
		var x = tw.get_ref()
		if x != null and pj.live(x) and x.get("model"):
			x.model.play("hit_head", 0.08, 0.7, true))
	var DUR = 6.0
	var st0 = {"id": 0, "on": false}
	var leave = func():
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if x != null and is_instance_valid(x):
			if st0["on"] and x is Enemy:
				Combat.unsway(x, int(st0["id"]))
			x.remove_meta("gaki_hold")
		st0["on"] = false
		if cc != null and is_instance_valid(cc):
			cc.remove_meta("ibushimi")
			var ks = []
			if x != null and pj.live(x):
				var h = I.kemik(x, "Head", 0.88)
				ks = [h, h + UP * 0.1]
				cc.global_position = pj.gp(x.global_position - (x.face_dir() if x.has_method("face_dir") else Vector3.FORWARD) * 1.5)
			topla(pj, cc, 0.40, ks)
			pj.after(0.36, func(): goster(cw.get_ref(), true))
	pj.after(0.4, func():
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			leave.call()
			return
		if cc is Player:
			cc.input_locked = DUR
		if x is Enemy:   # ele geçirir: yapanın tarafına geçer
			st0["id"] = Combat.sway(x, String(cc.team), DUR + 0.5)
			st0["on"] = true
			Combat.popup_text(x.global_position + UP * 2.6, "Bedeni ele geçirildi!", Color(0.85, 0.8, 0.8))
		else:
			x.set_meta("gaki_hold", true)
			pj.st(x, "bind", DUR * 0.5)
			Combat.popup_text(x.global_position + UP * 2.6, "Bedenine duman girdi!", Color(0.85, 0.8, 0.8))
		Sfx.play("smoke", x.global_position, 0.8)
		pj.every(DUR, 0.25, func(i, _k):
			var c2 = cw.get_ref()
			var x2 = tw.get_ref()
			if c2 == null or x2 == null or not pj.live(c2) or not pj.live(x2) or not c2.has_meta("ibushimi"):
				return
			c2.global_position = x2.global_position
			if i % 3 == 0:
				_sizinti(pj, x2)
			if st0["on"]:
				if x2.target == null or not is_instance_valid(x2.target) or x2.target == c2:
					var best = null
					var bd = 30.0
					for e in pj.enemies_near(c2, x2.global_position, 30.0):
						if e != x2 and e.global_position.distance_to(x2.global_position) < bd:
							bd = e.global_position.distance_to(x2.global_position)
							best = e
					x2.target = best
			elif i % 4 == 3:
				x2.take_hit(pj.inf(c2, id, 0.3, {"knock": 0.0, "kind": "light", "pierce_guard": true, "burn": 1.0, "hitstop": 0.0})), leave))
	nefes(c.global_position)


# ================================================================== 105 Kemuri Ude
static func iburi_kemuri_ude(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var id = "iburi_kemuri_ude"
	var tt = pj.tg(c, t, 10.0)
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "push", 1.6)
	var kc := [c]
	var kt := [tt]
	var ov = Y._ov(c)
	pj.after(0.06, func():
		if ov != null and is_instance_valid(c):   # dirsekten aşağısı çözülür
			ov.hide["RightLowerArm"] = true)
	pj.after(0.74, func():
		if ov != null and is_instance_valid(c):
			ov.hide.erase("RightLowerArm"))
	var dir = func() -> Vector3:
		var cc = VFX.canli(kc)
		return I.kemik(cc, "RightLowerArm", 0.68) if cc != null else c.global_position + UP * 1.2
	var uc = func() -> Vector3:
		var x = VFX.canli(kt)
		return x.global_position + UP * 1.2 - d * 0.28 if x != null else dir.call() + d * 8.0
	var U = func(el: float) -> float: return smoothstep(0.02, 0.26, el) if el < 0.44 else 1.0 - smoothstep(0.44, 0.74, el)
	var kv = Vector3(randf_range(-0.2, 0.2), 0.32, 0) + d.cross(UP) * 0.42
	var yol = func(s: float) -> Vector3:
		var a: Vector3 = dir.call()
		var b: Vector3 = uc.call()
		return a.lerp(b, s) + kv * sin(s * PI) * 0.55
	var boy: float = dir.call().distance_to(uc.call())
	akis(pj, 24, 0.80, yol, 0.10, 0.20, U, func(_e): return 0.0, {"hiz": 0.9, "boy": boy, "gez": 0.10})
	I.serit(pj, 0.76, 0.055, DU, func(u: float) -> Array:   # gövdenin içinden geçen ince ters kıvrım
		var k = U.call(u * 0.76)
		var o = []
		if k < 0.08:
			return o
		for i in 33:
			var s = i / 32.0 * k
			var a = s * 11.0 - u * 9.0
			var x = d.cross(UP)
			o.append(yol.call(s) + (x * cos(a) + UP * sin(a)) * lerpf(0.10, 0.22, s))
		return o, {"sa": func(_u, s): return 0.3 + 0.7 * s})
	# uçta yumruk parmak uçlarından bileğe katılaşır
	var H = LazyFx.g("HyugaV2")
	var f = I.mi(H.el_mesh(true), Y._mal(H.EL_SH, "hyu_el", DU))
	I.koy(pj, f, dir.call())
	f.set_instance_shader_parameter("ters", 1.0)
	f.set_instance_shader_parameter("bas", 0.0)
	I.git(f, "bas", 0.0, 1.0, 0.13, 0.13)
	I.git(f, "bas", 1.0, 0.0, 0.14, 0.42)
	var kf := [f]
	f.create_tween().tween_method(func(el: float):
		var n = VFX.canli(kf)
		if n == null:
			return
		var k = U.call(el)
		var p: Vector3 = yol.call(k)
		var y = (p - yol.call(maxf(0.0, k - 0.06)))
		y = y.normalized() if y.length() > 0.01 else d
		var x = y.cross(UP).normalized()
		n.global_transform = Transform3D(Basis(x, y, x.cross(y)).scaled(Vector3.ONE * 0.50), p - y * 0.16), 0.0, 0.74, 0.74)
	I.sil(f, 0.76)
	pj.after(0.25, func():
		var cc = VFX.canli(kc)
		var x = VFX.canli(kt)
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		var p = x.global_position + UP * 1.2 - d * 0.25
		_vurus(pj, p, d)
		Sfx.play("punch", x.global_position, 0.8)
		x.take_hit(pj.inf(cc, id, 1.4, {"knock": 10.0, "kind": "heavy", "hitstop": 0.08, "pierce_guard": true, "dir": d})))
	nefes(c.global_position, 1.2)


static func _vurus(pj, p: Vector3, d: Vector3, n := 7, r := 0.16) -> void:   # darbede ezilip yana kaçan loblar
	var T = []
	var x = d.cross(UP).normalized()
	for i in n:
		var a = TAU * i / n + randf_range(-0.3, 0.3)
		T.append([(x * cos(a) + UP * sin(a)) + d * randf_range(-0.4, 0.3), randf_range(0.7, 1.3)])
	duman(pj, n, 0.55, func(i: int, el: float) -> Array:
		var u = el / 0.55
		var e = 1.0 - pow(1.0 - u, 3.0)
		var s = r * T[i][1] * (0.7 + 0.9 * e)
		return [p + T[i][0] * e * 0.75 * T[i][1], Vector3(s * 0.8, s * 1.5, s * 0.8), T[i][0], 0.7, pow(u, 1.4), 0.0])


# ================================================================== 106 Enmaku Ten'i
static func iburi_enmaku_teni(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 16.0)
	pj.busy(c, 0.9)
	var id = "iburi_enmaku_teni"
	var p0: Vector3 = c.global_position
	var cw = weakref(c)
	dagil(pj, c, UP * -0.55, 0.42, 1.0)
	goster(c, false)
	if tt == null:
		topla(pj, c, 0.32)
		pj.after(0.3, func(): goster(cw.get_ref(), true))
		return
	var back: Vector3 = tt.global_position - p0
	back.y = 0
	back = back.normalized()
	var p1: Vector3 = pj.gp(tt.global_position + back * 1.3)
	var tw = weakref(tt)
	var sd = back.cross(UP)
	var L = p0.distance_to(p1)
	for q in 3:   # yere incecik yayılan üç kol; hedefin iki yanından dolanır
		var yan = [0.0, 0.85, -0.85][q]
		var yol = func(s: float) -> Vector3:
			var p = p0.lerp(p1, s) + sd * (yan * sin(s * PI) + sin(s * 9.0 + q * 2.0) * 0.12)
			p.y = Game.jutsu_floor_at(p).y + 0.09
			return p
		duman(pj, 13, 0.66, func(i: int, el: float) -> Array:
			var s = fposmod((i + 0.5) / 13.0 + el * 0.5, 1.0)
			var b = smoothstep(0.02, 0.36, el)
			var k = smoothstep(0.14, 0.56, el)
			var ss = lerpf(k, b, s)
			var p = yol.call(ss)
			var r = 0.30 * (0.7 + 0.6 * fmod(i * 0.71, 1.0)) * (1.0 if q == 0 else 0.75)
			return [p, Vector3(r, maxf(r, L * maxf(0.0, b - k) / 13.0 * 1.2), r * 0.28), yol.call(minf(1.0, ss + 0.03)) - p + back * 0.001, 0.45, 0.25 + (1.0 - smoothstep(0.0, 0.12, s)) * 0.5 + (1.0 if b - k < 0.02 else 0.0), 0.0])
	# varışta omuzlar iki ayrı kıvrımdan yükselir
	pj.after(0.20, func():
		for q in 2:
			var sg = 1.0 if q == 0 else -1.0
			var g = p1 + sd * sg * 0.5
			duman(pj, 9, 0.50, func(i: int, el: float) -> Array:
				var u = clampf(el / 0.24, 0.0, 1.0)
				var s = float(i) / 8.0 * u
				var a = sg * (s * 3.4)
				var rr = 0.5 * (1.0 - s) + 0.17 * s
				var p = p1 + (sd * cos(a) + back * sin(a)) * sg * rr + UP * (0.06 + 1.38 * pow(s, 1.25))
				var r = lerpf(0.10, 0.13, s)
				var son = smoothstep(0.26, 0.50, el)
				return [p, Vector3(r, r * 1.9, r), UP + (back * cos(a) - sd * sin(a)) * 0.6, 0.65, son, 0.0])
			kivrim(pj, g + UP * 0.7, 0.30, sg, 0.5, 0.045, UP * 0.5))
	pj.after(0.30, func(): topla_goster(pj, cw, p1))
	pj.after(0.38, func():
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or not is_instance_valid(cc):
			return
		cc.global_position = p1
		if cc is CharacterBody3D:
			cc.velocity = Vector3.ZERO
		goster(cc, true)
		if x == null or not pj.live(cc) or not pj.live(x):
			return
		pj._face(cc, x)
		pj.anim(cc, "hook", 2.4)
		Sfx.play("punch", x.global_position, 0.8)
		_vurus(pj, x.global_position + UP * 1.2 + back * 0.25, -back)
		x.take_hit(pj.inf(cc, id, 1.4, {"knock": 12.0, "kind": "heavy", "hitstop": 0.08, "pierce_guard": true, "dir": -back})))
	nefes(p0)


static func topla_goster(pj, cw: WeakRef, p: Vector3) -> void:
	var cc = cw.get_ref()
	if cc != null and is_instance_valid(cc):
		cc.global_position = p
		topla(pj, cc, 0.10)


# ================================================================== 107 Sanka Kemuri
static func iburi_sanka_kemuri(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var id = "iburi_sanka_kemuri"
	var tt = pj.tg(c, t, 12.0)
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "cast", 1.0)
	var kc := [c]
	var x = d.cross(UP).normalized()
	var T = []
	for i in 40:
		T.append([i * 0.9 / 40.0, randf_range(-1, 1), randf_range(-0.55, 0.8), randf_range(0.8, 1.2)])
	var S := [I.kemik(c, "Head", 0.88) + d * 0.16]
	duman(pj, 40, 1.75, func(i: int, el: float) -> Array:   # dar ağızdan koni: dış loblar pas rengi yanar, iç gri kalır
		var q = T[i]
		var cc = VFX.canli(kc)
		if cc != null and el < 0.95:
			S[0] = I.kemik(cc, "Head", 0.88) + d * 0.16
		var e = el - q[0]
		if e <= 0.0:
			return [S[0], Vector3.ONE, UP, 0.5, 1.0, 0.0]
		var u = e / 0.85
		var ile = 7.2 * q[3] * (1.0 - pow(1.0 - minf(u, 1.0), 1.7))
		var ac = 0.05 + ile * 0.20
		var p = S[0] + d * ile + x * q[1] * ac + UP * (q[2] * ac * 0.7 + u * u * 0.35)
		var r = (0.07 + ile * 0.085) * (0.8 + 0.5 * fmod(i * 0.37, 1.0))
		var dis = clampf(Vector2(q[1], q[2]).length(), 0.0, 1.0)
		return [p, Vector3(r, r * lerpf(1.9, 1.1, minf(1.0, u)), r), d + UP * 0.1, 0.55 - dis * 0.2, 1.0 if u >= 1.0 else 0.10 + 0.9 * pow(u, 2.4), 0.25 + dis * 0.95 * (1.0 - u * 0.5)])
	I.serit(pj, 0.95, 0.09, [Color("797E89"), Color("D2D5DA"), Color("FFF2DC")], func(u: float) -> Array:   # ağızdan çıkan ince açık çekirdek
		var o = []
		var L = 2.6 * minf(1.0, u * 6.0)
		for i in 17:
			var s = i / 16.0
			o.append(S[0] + d * s * L + (x * sin(s * 7.0 - u * 26.0) + UP * cos(s * 7.0 - u * 26.0)) * s * 0.16)
		return o, {"sa": func(u: float, s: float): return (1.0 - s) * (1.0 - smoothstep(0.8, 1.0, u))})
	var hitk = {}
	pj.every(0.9, 0.05, func(i, _k):
		var cc = VFX.canli(kc)
		if cc == null or not pj.live(cc):
			return
		if i % 2 == 0:   # kopan pas pulları
			I.sac(pj, I.kiymik_mesh(), PAS, S[0] + d * randf_range(1.0, 5.0) + x * randf_range(-0.6, 0.6), 2, 2.2, 0.6, 0.03, {"dus": 2.0, "yon": d})
		for e in pj.enemies_near(cc, cc.global_position + d * 4.0, 4.0):
			var v: Vector3 = e.global_position - cc.global_position
			v.y = 0
			if v.normalized().dot(d) < 0.7:
				continue
			pj.st(e, "slow", 1.0)
			var key = e.get_instance_id()
			if not hitk.has(key):
				_pas(pj, e)
			if not hitk.has(key) or i % 6 == 0:
				hitk[key] = true
				I.sac(pj, I.kiymik_mesh(), PAS, e.global_position + UP * randf_range(0.7, 1.5), 5, 1.4, 0.7, 0.035, {"dus": 5.0, "r": 0.28})
				e.take_hit(pj.inf(cc, id, 0.35, {"knock": 0.5, "kind": "light", "burn": 2.5, "element": "katon", "hitstop": 0.0})))
	nefes(c.global_position, 0.8)


const PAS_SH := """
shader_type spatial;
render_mode cull_back, depth_draw_never, specular_disabled, shadows_disabled;
""" + I.RENK + """
uniform float guc = 0.0;
varying vec3 wp;
""" + I.GUR + """
void vertex() { VERTEX += NORMAL * 0.004; wp = VERTEX; }
void fragment() {
	float n = ivn(wp * 9.0) * 0.55 + ivn(wp * 27.0) * 0.45;
	float k = smoothstep(1.0 - guc * 0.62, 1.06 - guc * 0.62, n + 0.12);
	float kn = smoothstep(0.0, 0.5, k) * (1.0 - smoothstep(0.5, 1.0, k));
	ALBEDO = mix(mix(c0, c1, ivn(wp * 40.0)), c2, kn);
	EMISSION = c1 * kn * 0.9;
	ALPHA = k * 0.88;
	ROUGHNESS = 1.0;
}
"""


static func _pas(pj, e: Node3D) -> void:   # değen yerde yayılan pas lekesi
	if e.has_meta("ibu_pas"):
		return
	e.set_meta("ibu_pas", true)
	var m = Y._mal(PAS_SH, "ibu_pas", PAS)
	var sil = Y._kat(e, m)
	var tw = e.create_tween()
	tw.tween_method(func(v: float): m.set_shader_parameter("guc", v), 0.0, 1.0, 0.6)
	tw.tween_interval(1.2)
	tw.tween_method(func(v: float): m.set_shader_parameter("guc", v), 1.0, 0.0, 0.8)
	tw.finished.connect(func():
		sil.call()
		if is_instance_valid(e):
			e.remove_meta("ibu_pas"))


# ================================================================== 108 Kemuri Kubishime
static func iburi_kemuri_kubishime(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.7)
	var id = "iburi_kemuri_kubishime"
	var tt = pj.tg(c, t, 14.0)
	pj._face(c, tt)
	pj.anim(c, "push", 1.4)
	if tt == null:
		return
	var kc := [c]
	var kt := [tt]
	var from: Vector3 = pj.hand_pos(c)
	var boyun = func() -> Vector3:
		var x = VFX.canli(kt)
		return I.kemik(x, "Neck", 0.83) - UP * 0.01 if x != null else from
	var son := [boyun.call()]
	var d0 = I.yon2(tt.global_position - from)
	var ba = atan2(-d0.z, -d0.x)
	var N = 26
	# yılan: baş önde, elden süzülür, boyna sarılır; halka 3 sn boyunca daralır, nefes aralarında gevşeyemez
	duman(pj, N, 3.75, func(i: int, el: float) -> Array:
		if VFX.canli(kt) != null:
			son[0] = boyun.call()
		var b: Vector3 = son[0]
		var sar = smoothstep(0.20, 0.62, el)
		var sik = 0.31 - 0.125 * smoothstep(0.45, 3.2, el) - 0.018 * sin(maxf(0.0, el - 0.6) * 5.2)
		var bas = el * 13.0   # başın yolda aldığı mesafe (açı birimi)
		var s = float(i) / (N - 1)   # 0 baş → 1 kuyruk
		var yer = func(q: float) -> Vector3:   # q<0: elden boyna gelen yol, q>=0: boyun çevresinde sarmal
			if q < 0.0:
				var u = clampf(1.0 + q / 4.5, 0.0, 1.0)
				var gr = b + Vector3(cos(ba), 0, sin(ba)) * sik
				return from.lerp(gr, u) + (d0.cross(UP) * sin(u * 9.0) * 0.22 + UP * sin(u * 6.0) * 0.12) * sin(u * PI)
			var a = ba + q
			return b + Vector3(cos(a) * sik, 0.045 * sin(q * 0.5) , sin(a) * sik)
		var q = bas - 4.5 - s * 9.5
		if el > 0.9:
			q = fposmod(-s * 9.5, TAU * 2.0) + el * 2.6
		var p: Vector3 = yer.call(q)
		var y: Vector3 = yer.call(q + 0.12) - p
		var ar = p.distance_to(yer.call(q + 9.5 / (N - 1)))
		var r = lerpf(0.062, 0.030, s) * (1.35 if i < 2 else 1.0)
		var bit = smoothstep(3.35 - s * 0.25, 3.72 - s * 0.15, el)
		return [p + UP * bit * 0.25, Vector3(r, maxf(r * 1.3, ar * 0.72), r) * (1.0 + bit), y + UP * 0.0001, 0.75 - s * 0.4, maxf(bit, 1.0 if q < -4.4 else 0.0) + 0.02 * sar, 0.0])
	pj.after(0.3, func():
		var cc = VFX.canli(kc)
		var x = VFX.canli(kt)
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		pj.st(x, "sealed", 3.0)
		pj.st(x, "slow", 3.0)
		Combat.popup_text(x.global_position + UP * 2.4, "Boğuluyor", Color(0.75, 0.75, 0.8))
		pj.every(3.0, 0.15, func(i, _k):
			var c2 = VFX.canli(kc)
			var x2 = VFX.canli(kt)
			if x2 == null or not pj.live(x2):
				return
			if i % 6 == 3:
				_sizinti(pj, x2)
			if i % 4 == 0 and c2 != null and pj.live(c2):
				x2.take_hit(pj.inf(c2, id, 0.2, {"knock": 0.0, "kind": "light", "hitstop": 0.0, "pierce_guard": true}))))
	nefes(from, 1.3)


# ================================================================== 109 Kemuri Senzan
static func iburi_kemuri_senzan(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 1.2)
	var id = "iburi_kemuri_senzan"
	if tt == null:
		return
	var cw = weakref(c)
	var tw = weakref(tt)
	dagil(pj, c, I.yon2(tt.global_position - c.global_position) * 0.9, 0.45)
	goster(c, false)
	c.set_meta("kemuri_tai_until", Time.get_ticks_msec() / 1000.0 + 1.2)   # geçerken duman beden: fiziksel darbe değmez
	var V = LazyFx.g("IntonV2")
	var SON = []   # son izin noktaları: beden buradan toplanır
	for k in 3:
		pj.after(0.05 + k * 0.32, func():
			var cc = cw.get_ref()
			var x = tw.get_ref()
			if cc == null or x == null or not is_instance_valid(cc) or not pj.live(x):
				return
			var a = k * 2.1 + 0.5
			var p0: Vector3 = cc.global_position
			var p1: Vector3 = pj.gp(x.global_position + Vector3(cos(a), 0, sin(a)) * 2.2)
			var ep: Vector3 = x.global_position + UP * 1.1
			# üç geçiş üç ayrı eğim: yukarıdan aşağı, aşağıdan yukarı, yatık
			var ya = [1.75, 0.35, 1.25][k]
			var yb = [0.45, 1.80, 1.00][k]
			var A = p0 + UP * ya
			var B = p1 + UP * yb
			var yol = func(s: float) -> Vector3: return A.lerp(ep, s * 2.0) if s < 0.5 else ep.lerp(B, s * 2.0 - 1.0)
			var L = A.distance_to(ep) + ep.distance_to(B)
			SON.clear()
			for i in 9:
				SON.append(yol.call(0.5 + i / 16.0))
			var yd = (B - A).normalized()
			var kes = yd.cross(Vector3(0, 1, 0)).normalized()
			duman(pj, 17, 0.62, func(i: int, el: float) -> Array:   # yassı, bıçak gibi uzayan loblar
				var b = smoothstep(0.0, 0.15, el)
				var s = (i + 0.5) / 17.0 * b
				var son = smoothstep(0.16 + 0.10 * s, 0.60, el)
				var p = yol.call(s)
				var kal = sin(clampf(s, 0.02, 0.98) * PI)
				var r = 0.10 + 0.13 * kal
				return [p + UP * son * 0.20, Vector3(r * 1.25, L / 17.0 * 1.15, r * lerpf(0.30, 0.9, son)), yol.call(minf(1.0, s + 0.04)) - p + yd * 0.001, 0.6, son, 0.0])
			V.ciz(pj, ep - yd * 1.15, ep + yd * 1.15, 0.24, 0.10, [DU[1], DU[2], Color("FFFFFF")], 0.0, 0.05)   # duman hedefte bıçağa katılaşır
			kivrim(pj, ep + kes * 0.15, 0.30, -1.0 if k % 2 else 1.0, 0.45, 0.045, yd * 0.5)
			cc.global_position = p1
			nefes(x.global_position, 1.2 + k * 0.15)
			if pj.live(cc):
				Sfx.play("blade", ep, 1.3, 0.4)
				x.take_hit(pj.inf(cc, id, 0.38, {"knock": 2.0, "kind": "heavy", "bleed": 2.0, "hitstop": 0.05})))
	pj.after(0.80, func():
		var cc = cw.get_ref()
		if cc != null and is_instance_valid(cc):
			topla(pj, cc, 0.27, SON.duplicate()))
	pj.after(1.05, func():
		var cc = cw.get_ref()
		if cc != null and is_instance_valid(cc):
			goster(cc, true)
			var x = tw.get_ref()
			if x != null and pj.live(x):
				pj._face(cc, x))


# ================================================================== 110 Kemuri Rōgoku
static func iburi_kemuri_rogoku(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var id = "iburi_kemuri_rogoku"
	var tt = pj.tg(c, t, 18.0)
	var d: Vector3 = pj._face(c, tt)
	pj._yama_seal(c)
	var kc := [c]
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + d * 7.0)
	var caught = []
	for e in pj.enemies_near(c, at, 2.0):
		caught.append(weakref(e))
	nefes(at, 0.7)
	var DUR = 3.3
	var ac = func(el: float) -> float: return smoothstep(0.0, 0.45, el)
	var er = func(el: float, g: float) -> float: return smoothstep(2.55 + g * 0.25, 3.25, el)
	# dış duvar: ağır, geniş, aralarında geçit kalan loblar
	duman(pj, 34, DUR, func(i: int, el: float) -> Array:
		var kat = i % 5
		var h = 0.30 + kat * 0.72
		var a = TAU * (i / 5) / 7.0 + kat * 0.55 + el * (1.5 + 0.12 * kat)
		var r = (1.45 - 0.25 * sin(kat * 0.9) - 0.45 * smoothstep(0.4, 2.6, el)) * (1.0 + 0.05 * sin(el * 2.0 + i))
		var rr = 0.46 * (0.75 + 0.5 * fmod(i * 0.61, 1.0))
		var e = er.call(el, fmod(i * 0.37, 1.0))
		var gor = ac.call(el * 1.3 - kat * 0.10)
		return [at + Vector3(cos(a) * r, h * gor + e * 0.5, sin(a) * r) * Vector3(1.0 + e * 0.5, 1, 1.0 + e * 0.5), Vector3(rr * 0.72, rr * 1.45, rr) * maxf(0.01, gor), Vector3(-sin(a), 0.35, cos(a)), 0.35 + 0.3 * fmod(i * 0.41, 1.0), maxf(0.12, e), 0.0], KOYU)
	# iç duvar: üç kat hızlı, ince uzun teller
	duman(pj, 20, DUR, func(i: int, el: float) -> Array:
		var s = fposmod(i / 20.0 + el * 0.55, 1.0)
		var a = i * 2.4 + el * 6.4 + s * 2.0
		var r = 0.95 - 0.36 * smoothstep(0.4, 2.6, el)
		var e = er.call(el, 0.0)
		return [at + Vector3(cos(a) * r, 0.15 + s * 3.1, sin(a) * r), Vector3(0.10, 0.52, 0.13) * maxf(0.01, ac.call(el)), Vector3(-sin(a), 0.45, cos(a)), 0.95, maxf(e, maxf(1.0 - s * 8.0, (s - 0.86) * 7.0)), 0.0], DU)
	# tepeden kaçan duman dışa taşıp geri katlanır (simit akışı)
	duman(pj, 16, DUR, func(i: int, el: float) -> Array:
		var a = TAU * i / 16.0 + el * 1.9
		var f = el * 2.6 + i * 1.7
		var R = 0.85 - 0.25 * smoothstep(0.4, 2.6, el)
		var k = R + cos(f) * 0.42
		var e = er.call(el, 0.5)
		var rr = 0.30 * (0.8 + 0.4 * fmod(i * 0.53, 1.0)) * maxf(0.01, ac.call(el - 0.35))
		return [at + Vector3(cos(a) * k, 3.25 + sin(f) * 0.36 + e * 0.5, sin(a) * k), Vector3(rr, rr * 1.5, rr), Vector3(-sin(f) * cos(a), cos(f), -sin(f) * sin(a)), 0.6, maxf(0.16, e), 0.0], KOYU)
	for q in 3:
		pj.after(0.35 + q * 0.75, func(): kivrim(pj, at + UP * (0.9 + q * 0.7) + Vector3(cos(q * 2.0), 0, sin(q * 2.0)) * 1.25, 0.42, -1.0, 0.9, 0.07, UP * 0.5))
	pj.every(2.6, 0.08, func(i, _k):
		var cc = VFX.canli(kc)
		if cc == null or not pj.live(cc):
			return
		if i % 9 == 4:
			nefes(at, 0.6)
		for w in caught:
			var e = w.get_ref()
			if e != null and pj.live(e):
				pj.st(e, "bind", 0.2)
				if e.has_method("lose_target"):
					e.lose_target(0.3)
				if i % 6 == 0:
					e.take_hit(pj.inf(cc, id, 0.12, {"knock": 0.0, "kind": "light", "hitstop": 0.0, "pierce_guard": true})))


# ================================================================== 111 Kemuri Bakusan
static func iburi_kemuri_bakusan(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.9)
	var id = "iburi_kemuri_bakusan"
	var p: Vector3 = c.global_position
	var P = beden(c)
	goster(c, false)
	c.set_meta("kemuri_tai_until", Time.get_ticks_msec() / 1000.0 + 0.8)
	if c is Player:
		Buffs.add("kemuri_tai", 0.8, {"armor": 0.05, "_name": "Duman Beden", "_desc": "fiziksel darbeler içinden geçer"})
	var m = p + UP * 1.0
	# beden iri loplara ayrılır: 9 farklı boy, sıcak yüz içe bakar ve hemen söner
	var T = []
	for i in 13:
		var a = i * 2.39996 + 0.3
		var y = [0.05, 0.75, -0.30, 0.35, 1.0, 0.0, 0.5, -0.2, 0.2, 0.8, 0.1, -0.1, 0.55][i]
		T.append([Vector3(cos(a), y, sin(a)).normalized(), [0.80, 0.50, 0.66, 0.42, 0.60, 0.88, 0.38, 0.56, 0.74, 0.34, 0.50, 0.62, 0.45][i], randf_range(2.0, 3.6), P[(i * 5) % P.size()]])
	duman(pj, 13, 1.0, func(i: int, el: float) -> Array:
		var q = T[i]
		var u = minf(1.0, el / 0.95)
		var e = 1.0 - pow(1.0 - minf(1.0, el / 0.62), 3.4)
		var s: float = q[1] * (0.22 + 0.72 * e)
		var pp = q[3].lerp(m, 0.3) + q[0] * q[2] * e * 0.95 + UP * u * 0.25
		pp.y = maxf(pp.y, Game.jutsu_floor_at(pp).y + s * 0.35)
		return [pp, Vector3(s, s * 1.12, s), q[0], 0.55, pow(smoothstep(0.22, 1.0, u), 1.3), 1.15 * (1.0 - smoothstep(0.0, 0.26, el))])
	duman(pj, 16, 0.6, func(i: int, el: float) -> Array:   # yere yayılan alçak ikinci dalga
		var a = TAU * i / 16.0 + 0.2 * sin(i * 3.0)
		var u = el / 0.6
		var r = 0.6 + (3.2 + 0.7 * sin(i * 2.1)) * (1.0 - pow(1.0 - u, 2.6))
		var q = p + Vector3(cos(a), 0, sin(a)) * r
		q.y = Game.jutsu_floor_at(q).y + 0.14
		var s = 0.26 + 0.22 * u
		return [q, Vector3(s, s * 1.5, s * 0.6), Vector3(cos(a), 0.02, sin(a)), 0.5, pow(u, 1.5), 0.5 * (1.0 - smoothstep(0.0, 0.3, u))])
	I.nokta(pj, m, 1.5, [Color("E0702A"), Color("FFC070"), Color("FFF6E0")], 0.01, 0.02, 0.09)   # iç ışık hemen söner
	I.sac(pj, I.kiymik_mesh(), PAS, m, 12, 8.0, 0.5, 0.045, {"dus": 6.0})
	Y._toz(pj, pj.gp(p) + UP * 0.2, 1.6, 0.8, UP * 0.2)
	Sfx.play("boom", p, 0.8)
	nefes(p, 0.8)
	pj.shake(0.35)
	for e in pj.enemies_near(c, p, 4.5):
		var v: Vector3 = e.global_position - p
		v.y = 0
		e.take_hit(pj.inf(c, id, 1.3, {"knock": 14.0, "launch": 4.0, "kind": "heavy", "burn": 2.0, "element": "katon", "hitstop": 0.08, "dir": v.normalized() if v.length() > 0.1 else c.face_dir()}))
	var cw = weakref(c)
	pj.after(0.50, func():
		var cc = cw.get_ref()
		if cc != null and is_instance_valid(cc):
			topla(pj, cc, 0.28))
	pj.after(0.75, func(): goster(cw.get_ref(), true))


# ================================================================== 112 Iburi Kekkei Genkai
static func _tai_acik(c: Node3D) -> bool:
	if c is Player:
		return Buffs.has("kemuri_tai")
	return c.has_meta("kemuri_tai_until") and float(c.get_meta("kemuri_tai_until")) > Time.get_ticks_msec() / 1000.0


static func iburi_kemuri_tai(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.4)
	if c is Player:
		Buffs.add("kemuri_tai", 6.0, {"armor": 0.8, "speed": 1.15, "_name": "Duman Beden", "_desc": "fiziksel darbeler içinden geçer"})
	else:   # düşman Iburi aynı kural (rüzgâr zayıflığı Enemy.take_hit)
		c.set_meta("kemuri_tai_until", Time.get_ticks_msec() / 1000.0 + 6.0)
	nefes(c.global_position)
	var L = []
	var m = Y._mal(BEDEN_SH, "ibu_beden", DU)
	m.set_shader_parameter("coz", 0.5)
	for x in Y._parcalar(c):
		if x.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY or x.material_override == m:
			continue
		L.append([x, x.material_override, x.material_overlay])
		x.material_override = m
		x.material_overlay = null
	c.set_meta("ibu_beden", m)
	c.create_tween().tween_method(func(v: float): m.set_shader_parameter("coz", v), 0.5, 0.0, 0.35)
	var kc := [c]
	var geri = func():
		for q in L:
			if is_instance_valid(q[0]) and q[0].material_override == m:
				q[0].material_override = q[1]
				q[0].material_overlay = q[2]
		var cc = VFX.canli(kc)
		if cc != null and cc.has_meta("ibu_beden") and cc.get_meta("ibu_beden") == m:
			cc.remove_meta("ibu_beden")
	# dış konturdan gecikmeli kopan loblar: bedene bağlı doğar, geride kalır
	var N = 20
	var T = []
	for i in N:
		T.append([-9.0, Vector3.ZERO, Vector3.ZERO])
	var bit := [false]
	duman(pj, N, 6.4, func(i: int, el: float) -> Array:
		var om = 0.85
		var f = fposmod(el + i * om / N, om) / om
		var tur = floor((el + i * om / N) / om)
		var cc = VFX.canli(kc)
		if tur != T[i][0] and cc != null:
			T[i][0] = tur
			var b = BD[(i * 5 + int(tur) * 3) % BD.size()]
			T[i][1] = I.kemik(cc, b[0], b[1]) + Vector3(randf_range(-0.06, 0.06), 0.03, randf_range(-0.06, 0.06))
			T[i][2] = Vector3(b[2], randf_range(-0.2, 0.2), randf_range(-0.2, 0.2))
			if not _tai_acik(cc):
				bit[0] = true
		var r = maxf(0.05, T[i][2].x) * (0.75 + 1.1 * f)
		return [T[i][1] + Vector3(T[i][2].y, 0.40, T[i][2].z) * f, Vector3(r, r * 1.35, r), UP, 0.65, 1.0 if bit[0] or T[i][0] < -5.0 else 0.18 + 0.82 * f, 0.0])
	var kapandi := [false]
	var son = func():
		if kapandi[0]:
			return
		kapandi[0] = true
		var cc = VFX.canli(kc)
		if cc != null:
			topla(pj, cc, 0.18)
		pj.after(0.14, geri)
	pj.every(6.0, 0.1, func(i, _k):
		var cc = VFX.canli(kc)
		if i > 3 and (cc == null or not _tai_acik(cc)):
			son.call(), son)


## Silah geçen yerde geçici oyuk: kıvrımlar arkasından birleşir (player_modes / enemy çağırır)
static func oyuk(c: Node3D) -> void:
	if c == null or not is_instance_valid(c) or not c.has_meta("ibu_beden"):
		return
	var m: ShaderMaterial = c.get_meta("ibu_beden")
	var pj = PathJutsu.get_pinst()
	var at = (c.get_meta("hit_by") as WeakRef).get_ref() if c.has_meta("hit_by") else null
	var d = I.yon2(at.global_position - c.global_position) if at is Node3D and at != c else c.face_dir()
	var ye = UP * I.boy(c) * randf_range(0.60, 0.74)
	m.set_shader_parameter("yon", d)
	var kc := [c]
	var kur = func(r: float):
		var x = VFX.canli(kc)
		if x != null:
			var p = x.global_position + ye
			m.set_shader_parameter("oyuk", Vector4(p.x, p.y, p.z, r))
	var tw = c.create_tween()
	tw.tween_method(kur, 0.0, 0.25, 0.06)
	tw.tween_interval(0.14)
	tw.tween_method(kur, 0.25, 0.0, 0.34).set_trans(Tween.TRANS_SINE)
	var p = c.global_position + ye
	var sd = d.cross(UP).normalized()
	for q in 2:   # iki dudak arkadan dolanıp birleşir
		var sg = 1.0 if q == 0 else -1.0
		duman(pj, 6, 0.62, func(i: int, el: float) -> Array:
			var u = el / 0.62
			var s = i / 5.0
			var a = lerpf(0.5, 2.9, clampf(u * 1.5 - s * 0.35, 0.0, 1.0))
			var x = VFX.canli(kc)
			var o = (x.global_position + ye) if x != null else p
			var r = lerpf(0.36, 0.10, smoothstep(0.3, 1.0, u))
			return [o + d * cos(a) * r + sd * sg * sin(a) * r + UP * (s - 0.5) * 0.16, Vector3(0.055, 0.12, 0.055) * (1.2 - s * 0.5), -d * sin(a) + sd * sg * cos(a), 0.8, smoothstep(0.75, 1.0, u), 0.0])
	nefes(p, 1.6)


# ================================================================== 113 Ibushimi
static func iburi_ibushimi(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 10.0)
	pj.busy(c, 0.5)
	if tt == null:
		if c is Player:
			Hud.msg("Ibushimi: bedenine gireceğin hedef yakında olmalı (10 m).", Color(0.8, 0.75, 0.75))
		return
	var id = "iburi_ibushimi"
	dagil(pj, c, I.yon2(tt.global_position - c.global_position) * 0.7, 0.5)
	goster(c, false)
	c.set_meta("ibushimi", true)
	var DUR = 3.0
	var kc := [c]
	var kt := [tt]
	var a0: Vector3 = c.global_position + UP * 1.0
	var P = beden(c)
	# loblar hedefin silüetine tek tek yapışır, onu örter; sonunda hepsi ince kuyruk olup göğse çekilir
	var son := [beden(tt)]
	var N = BD.size() + 9
	duman(pj, N, 0.98, func(i: int, el: float) -> Array:
		var x = VFX.canli(kt)
		if x != null and i == 0:
			son[0] = beden(x)
		var g = i / float(N) * 0.16
		var k = smoothstep(g, g + 0.26, el)
		var h: Vector3 = son[0][i % BD.size()] + (Vector3(sin(i * 3.1), cos(i * 1.7), cos(i * 2.3)) * 0.09 if i >= BD.size() else Vector3.ZERO)
		var gs: Vector3 = son[0][15]
		var p = P[i % P.size()].lerp(h, k) + UP * sin(k * PI) * 0.35 * sin(i * 1.3)
		var c2 = smoothstep(0.52 + g * 0.8, 0.80 + g * 0.8, el)   # göğse çekiliş
		p = p.lerp(gs, c2)
		var r = BD[i % BD.size()][2] * lerpf(1.0, 1.55, k) * (1.0 - 0.85 * c2)
		return [p, Vector3(r, r * lerpf(1.15, 2.4, sin(c2 * PI)), r), gs - h if c2 > 0.02 else (h - P[i % P.size()] if k < 0.95 else UP), 0.5, 0.15 * (1.0 - k) + (1.0 if c2 >= 0.99 else 0.0), 0.0])
	I.serit(pj, 1.15, 0.10, DU, func(u: float) -> Array:   # son ince kuyruk göğse kayar
		var el = u * 1.15
		var x = VFX.canli(kt)
		var gs: Vector3 = son[0][15] if x != null else son[0][15]
		var f: Vector3 = x.face_dir() if x != null and x.has_method("face_dir") else Vector3.FORWARD
		var k = smoothstep(0.62, 1.12, el)
		if el < 0.45 or k > 0.99:
			return []
		var o = []
		for i in 21:
			var s = lerpf(k, 1.0, i / 20.0)
			var a = s * 7.0
			o.append(gs + f * lerpf(0.95, 0.10, s) + (f.cross(UP) * cos(a) + UP * sin(a)) * 0.26 * (1.0 - s))
		return o, {"sa": func(u: float, _s: float): return smoothstep(0.38, 0.5, u)})
	pj.after(0.4, func():
		var c0 = VFX.canli(kc)
		var x0 = VFX.canli(kt)
		if x0 == null or c0 == null or not (pj.live(x0) and pj.live(c0)):
			if c0 != null:   # hedef düştü: duman geri toplanır
				c0.remove_meta("ibushimi")
				topla(pj, c0, 0.3)
				goster(c0, true)
			return
		x0.set_meta("gaki_hold", true)
		pj.st(x0, "bind", DUR)
		if c0 is Player:
			c0.input_locked = DUR
		Combat.popup_text(x0.global_position + UP * 2.6, "İçeriden oksitleniyor", Color(0.95, 0.6, 0.4))
		pj.after(0.55, func():
			if VFX.canli(kt) != null:
				_pas(pj, kt[0]))
		pj.every(DUR, 0.3, func(i, _k):
			var cc = VFX.canli(kc)
			var x = VFX.canli(kt)
			if cc == null or x == null or not (pj.live(x) and pj.live(cc)) or not cc.has_meta("ibushimi"):
				return
			cc.global_position = x.global_position
			if i % 3 == 2:
				_sizinti(pj, x)
			I.sac(pj, I.kiymik_mesh(), PAS, x.global_position + UP * randf_range(0.6, 1.5), 4, 1.2, 0.7, 0.03, {"dus": 5.0, "r": 0.26})
			x.take_hit(pj.inf(cc, id, 0.32, {"knock": 0.0, "launch": 0.0, "kind": "light", "pierce_guard": true, "burn": 1.0})), func():
			var cc = VFX.canli(kc)
			var x = VFX.canli(kt)
			if x != null:
				x.remove_meta("gaki_hold")
			if cc != null:
				cc.remove_meta("ibushimi")
				var ks = []
				if x != null and pj.live(x):
					ks = [I.kemik(x, "Chest", 0.66), I.kemik(x, "Chest", 0.66) + UP * 0.12]
					cc.global_position = pj.gp(x.global_position - (x.face_dir() if x.has_method("face_dir") else Vector3.FORWARD) * 1.5)
				topla(pj, cc, 0.38, ks)
				pj.after(0.34, func(): goster(VFX.canli(kc), true))))
	nefes(c.global_position)
