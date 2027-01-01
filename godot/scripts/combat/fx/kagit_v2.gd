class_name KagitV2
## Efsane Yolu: Kâğıt (058-065). Oynanış sayıları eskisiyle aynı; bütün biçimler katlanan düz yapraktan kurulur.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const SU = preload("res://scripts/combat/fx/silah_ustasi.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const KAG := [Color("6E6A78"), Color("CFC8B8"), Color("FFFCF2")]
const KOYU := [Color("26242E"), Color("5C5866"), Color("B9B2A6")]
const KOR := [Color("8E2A0E"), Color("F0822A"), Color("FFF0B0")]
const PAPER_V := Color(0.86, 0.82, 0.95)

const KAGIT_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.4);
uniform vec3 c1 : source_color = vec3(0.8);
uniform vec3 c2 : source_color = vec3(1.0);
uniform float etiket = 0.0;          // 1: patlayıcı etiket mürekkebi
varying vec3 wn;
varying float ton;
varying float al;
""" + I.GUR + """
void vertex() { wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz); ton = COLOR.r; al = COLOR.a; }
void fragment() {
	float is = dot(normalize(wn) * (FRONT_FACING ? 1.0 : -1.0), normalize(vec3(0.42, 0.80, 0.38))) * 0.5 + 0.5;
	float n = ivn(vec3(UV * 6.0, ton * 13.0));
	float t = is * 0.8 + ton * 0.22 + (n - 0.5) * 0.10;
	vec3 c = mix(c0, c1, smoothstep(0.34, 0.42, t));
	c = mix(c, c2, smoothstep(0.62, 0.70, t));
	vec2 k = min(UV, 1.0 - UV);
	c = mix(c, c0 * 0.55, smoothstep(0.055, 0.030, min(k.x, k.y)) * 0.55);     // ince kesim kenarı
	if (etiket > 0.5) {
		vec2 q = UV - vec2(0.5, 0.52);
		float r = length(q * vec2(1.0, 1.5));
		float m = smoothstep(0.03, 0.01, abs(r - 0.20)) + smoothstep(0.045, 0.02, abs(q.x + 0.05 * sin(q.y * 26.0))) * step(abs(q.y), 0.40) + smoothstep(0.03, 0.012, abs(abs(q.y) - 0.36)) * step(abs(q.x), 0.26);
		c = mix(c, vec3(0.45, 0.06, 0.05), clamp(m, 0.0, 1.0) * 0.85);
	}
	// solma: yaprak önce köşeden kararıp incelir
	if (al < 0.995 && ivn(vec3(UV * 4.0, ton * 7.0)) * 0.7 + (UV.x + UV.y) * 0.15 > al) { discard; }
	ALBEDO = c;
}
"""


static func _m(pal := KAG, et := 0.0) -> ShaderMaterial:
	return I.cached("kgt_m%s%d" % [pal[1].to_html(), int(et)], func() -> ShaderMaterial:
		var m: ShaderMaterial = Y._mal(KAGIT_SH, "kgt", pal)
		m.set_shader_parameter("etiket", et)
		return m)


static func _uc(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, ua := Vector2(0, 0), ub := Vector2(1, 0), uc := Vector2(0.5, 1)) -> void:
	var n := (b - a).cross(c - a).normalized()
	for q in [[a, ua], [b, ub], [c, uc]]:
		st.set_normal(n)
		st.set_uv(q[1])
		st.add_vertex(q[0])


static func _ag(ad: String, fn: Callable) -> ArrayMesh:
	return I.cached("kgt_" + ad, func() -> ArrayMesh:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		fn.call(st)
		return st.commit())


## Tek yaprak: XY düzleminde 1 x 1.4, köşegen kat izinden hafif kırık
static func _yaprak() -> ArrayMesh:
	return _ag("yaprak", func(st):
		var a := Vector3(-0.5, -0.7, 0.05)
		var b := Vector3(0.5, -0.7, -0.09)
		var c := Vector3(0.5, 0.7, 0.05)
		var d := Vector3(-0.5, 0.7, -0.09)
		_uc(st, a, b, c, Vector2(0, 0), Vector2(1, 0), Vector2(1, 1))
		_uc(st, a, c, d, Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)))


## Yarım yaprak: menteşe X ekseninde, +Y'ye uzanır (iki yarım = ortadan bükülen yaprak)
static func _yarim() -> ArrayMesh:
	return _ag("yarim", func(st):
		var a := Vector3(-0.5, 0, 0)
		var b := Vector3(0.5, 0, 0)
		_uc(st, a, b, Vector3(0.42, 0.72, 0), Vector2(0, 0.5), Vector2(1, 0.5), Vector2(0.95, 1))
		_uc(st, a, Vector3(0.42, 0.72, 0), Vector3(-0.32, 0.66, 0), Vector2(0, 0.5), Vector2(0.95, 1), Vector2(0.1, 1)))


## Kelebek kanadı: köşegeninden katlanmış karenin bir yarısı; menteşe Z, +X'e açılır
static func _kanat3() -> ArrayMesh:
	return _ag("kanat3", func(st):
		_uc(st, Vector3(0, 0, -0.62), Vector3(0, 0, 0.62), Vector3(0.66, 0, -0.16), Vector2(0, 0.02), Vector2(1, 0.02), Vector2(0.4, 1))
		_uc(st, Vector3(0, 0, 0.62), Vector3(0, 0, 0.05), Vector3(0.44, 0.02, 0.50), Vector2(0, 0.02), Vector2(1, 0.02), Vector2(0.4, 1)))


## Katlı bıçak: kökü başlangıçta, +Y'ye uzanır; ortası V kat
static func _bicak() -> ArrayMesh:
	return _ag("bicak", func(st):
		for s in [-1.0, 1.0]:
			var a := Vector3(0, 0, 0.0)
			var b := Vector3(s * 0.085, 0.05, 0.035)
			var c := Vector3(s * 0.105, 0.72, 0.045)
			var d := Vector3(0, 1.0, 0)
			_uc(st, a, b, c, Vector2(0.3, 0.3), Vector2(0.02, 0.1), Vector2(0.02, 0.8))
			_uc(st, a, c, d, Vector2(0.3, 0.3), Vector2(0.02, 0.8), Vector2(0.3, 0.9)))


## Dört kollu katlanmış yıldız silahı (XZ düzlemi)
static func _yildiz() -> ArrayMesh:
	return _ag("yildiz", func(st):
		for i in 4:
			var a := i * PI * 0.5
			var u := Vector3(cos(a), 0, sin(a))
			var v := Vector3(-sin(a), 0, cos(a))
			var t := Vector3(0, 0.05, 0)
			_uc(st, t, u * 0.24 + v * 0.24, u * 0.86 + v * 0.10, Vector2(0.5, 0.5), Vector2(0.05, 0.3), Vector2(0.05, 0.95))
			_uc(st, t, u * 0.86 + v * 0.10, u * 0.24 - v * 0.24, Vector2(0.5, 0.5), Vector2(0.05, 0.95), Vector2(0.4, 0.05)))


static func _cik(u: float) -> float:
	u = clampf(u, 0.0, 1.0)
	return 1.0 + 2.2 * pow(u - 1.0, 3.0) + 1.2 * pow(u - 1.0, 2.0)


static func _yon(n: Vector3, y := UP) -> Basis:   # yüzü (+Z) n'ye bakan yaprak
	n = n.normalized() if n.length() > 0.001 else Vector3.BACK
	if absf(n.dot(y.normalized())) > 0.98:
		y = Vector3.RIGHT if absf(n.x) < 0.9 else Vector3.FORWARD
	var x := y.cross(n).normalized()
	return Basis(x, n.cross(x), n)


## Beden silüeti üstünde nokta: s 0 ayak .. 1 tepe
static func _govde(s: float, a: float, by: float) -> Vector3:
	var r := 0.0
	if s < 0.46:
		r = lerpf(0.13, 0.17, s / 0.46)
	elif s < 0.80:
		r = 0.17 + 0.09 * sin((s - 0.46) / 0.34 * PI * 0.75)
	elif s < 0.85:
		r = 0.09
	else:
		r = 0.13 * sqrt(maxf(0.05, 1.0 - pow((s - 0.925) / 0.085, 2.0)))
	var bk := (0.10 if s < 0.46 else 0.0) * signf(cos(a))
	return Vector3((cos(a) * r + bk) * by / 1.8, s * by, sin(a) * r * 0.72 * by / 1.8)


## Yaprak sürüsü: fn(i, el) -> Array [Transform3D, ton, al]
static func _suru(pj, ag: Mesh, n: int, dur: float, fn: Callable, pal := KAG, et := 0.0) -> MultiMeshInstance3D:
	var x: MultiMeshInstance3D = I.suru(pj, ag, KAG, n, dur, func(i: int, u: float) -> Array: return fn.call(i, u * dur))
	x.material_override = _m(pal, et)
	return x


## Serbest kalan yapraklar asimetrik sallanarak süzülür
static func _dokul(pj, P: Array, dur: float, s: float, v := Vector3.ZERO, pal := KAG, yer := true) -> void:
	var T := []
	for p in P:
		T.append([p, randf() * TAU, randf_range(0.7, 1.3), Vector3(randf_range(-1, 1), randf_range(0.0, 0.8), randf_range(-1, 1)), pj.gp(p).y + 0.04 if yer else -INF, randf_range(1.2, 2.2)])
	_suru(pj, _yaprak(), P.size(), dur, func(i: int, el: float) -> Array:
		var t: Array = T[i]
		var f: float = t[1]
		var q: Vector3 = (t[0] as Vector3) + ((t[3] as Vector3) * 1.2 + v) * (1.0 - exp(-el * 2.2)) / 2.2 + Vector3(sin(f + el * 2.6) - sin(f), 0, cos(f * 1.3 + el * 2.1) - cos(f * 1.3)) * 0.28
		q.y -= float(t[5]) * maxf(0.0, el - 0.15) * 0.62
		var yt := q.y <= float(t[4])
		if yt:
			q.y = t[4]
		var b := Basis.from_euler(Vector3(PI * 0.5, f, 0)) if yt else Basis.from_euler(Vector3(PI * 0.5 + 0.8 * sin(f + el * 2.6), f + el * 0.8, 0.6 * cos(f + el * 2.1)))
		return [Transform3D(b * Basis.from_scale(Vector3.ONE * s * float(t[2])), q), 0.25 + 0.6 * fposmod(f, 1.0), 1.0 - smoothstep(dur * 0.70, dur, el)], pal)


# ------------------------------------------------------------------ 058 Kami Bunshin
static func kami_bunshin(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.6)
	var fd: Vector3 = c.face_dir()
	var at: Vector3 = pj.gp(c.global_position + fd.cross(UP) * 3.0)
	var by := I.boy(c)
	var Y1 := {"LeftUpperArm": Vector3(0.92, -0.10, 0.30), "LeftLowerArm": Vector3(0.90, 0.10, 0.25)}
	J.poz(pj, c, 0.95, 0.2, [J.K(0.0, 0.12, 0, 4, J.G_R, J.G_L, LG.FIGHT), J.K(0.12, 0.28, 22, 14, J.G_R, J.C_L, LG.SHIFT), J.K(0.26, 0.18, -26, -4, J.G_R, Y1, LG.FIGHT), J.K(0.62, 0.16, -24, -4, J.G_R, Y1, LG.FIGHT), J.K(0.95, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("th_paper", at, 1.1, 0.8)
	var B := Basis(UP, atan2(fd.x, fd.z))
	const N := 84
	_suru(pj, _yaprak(), N, 0.98, func(i: int, el: float) -> Array:
		var f := i * 2.39996
		if i < 12:                                           # üst üste kayan taban
			var ge := _cik((el - 0.012 * i) / 0.20)
			var d := Vector3(cos(f), 0, sin(f))
			var ka := smoothstep(0.62, 0.92, el)
			return [Transform3D(Basis(UP, f) * Basis(Vector3.RIGHT, PI * 0.5) * Basis.from_scale(Vector3.ONE * 0.44 * ge), at + d * lerpf(1.5, 0.16 + 0.015 * i, ge) + UP * (0.03 + 0.012 * i)), 0.25 + 0.05 * i, 1.0 - ka]
		var s := (i - 12.0) / (N - 13.0)                       # ayaktan başa örülen kat
		var t0 := 0.12 + s * 0.30
		var g := smoothstep(t0 - 0.05, t0 + 0.13, el)
		if el < t0 - 0.05:
			return SU._gizli()
		var q := B * _govde(s, f, by)
		var ds := (q * Vector3(1, 0, 1)).normalized()
		var p0 := Vector3(ds.x, 0, ds.z) * 0.30 + UP * (s * by * 0.65)
		var bb := _yon(ds.rotated(UP, (1.0 - g) * 1.6) + UP * (1.0 - g) * 1.2)
		var cz := smoothstep(0.56 + s * 0.10, 0.72 + s * 0.14, el)     # klon görününce kabuk ince ince soyulur
		return [Transform3D(bb * Basis.from_scale(Vector3(0.17, 0.155, 0.17) * lerpf(0.5, 1.0, g)), at + p0.lerp(q, g) + ds * 0.35 * cz * cz - UP * 0.25 * cz * cz), 0.35 + 0.5 * fposmod(f, 1.0), 1.0 - cz])
	pj.after(0.5, func():
		if not pj.live(c):
			return
		var dk = pj.decoy(c, at, 8.0, func(pos):
			_kopar(pj, c, pos, by)
			pj.hit(c, pos + UP, 3.0, pj.inf(c, "kami_bunshin", 0.7, {"knock": 10.0, "kind": "heavy", "element": "katon"})))
		if is_instance_valid(dk):
			dk.set_meta("no_smoke", true)   # kâğıda dağılır (duman değil)
		if c is Player:
			Buffs.add("stealth_kami", 2.5, {"_name": "Kâğıt Klon", "_desc": "düşmanlar klona yöneldi"}))


## Vurulan taraftan başlayarak gevşek yapraklara ayrılan silüet; aradaki etiketler kısa parlar
static func _kopar(pj, c, pos: Vector3, by: float) -> void:
	var d := Vector3.FORWARD
	if is_instance_valid(c):
		var L = pj.enemies_near(c, pos, 6.0)
		if not L.is_empty():
			d = (L[0].global_position - pos) * Vector3(1, 0, 1)
			d = d.normalized() if d.length() > 0.05 else Vector3.FORWARD
	const N := 96
	_suru(pj, _yaprak(), N, 1.9, func(i: int, el: float) -> Array:
		var f := i * 2.39996
		var s := i / float(N - 1)
		var q := _govde(s, f, by)
		var ds := (q * Vector3(1, 0, 1)).normalized()
		var t0 := 0.02 + 0.20 * (0.5 - 0.5 * ds.dot(d)) + 0.05 * absf(s - 0.65)
		var t := maxf(0.0, el - t0)
		var v := ds * 2.6 - d * 1.2 + UP * (0.8 + sin(f) * 0.7)
		var p := pos + q + v * (1.0 - exp(-t * 3.0)) / 3.0 + Vector3(sin(f + t * 3.0) - sin(f), 0, cos(f + t * 2.4) - cos(f)) * 0.22 - UP * 0.75 * t * t
		p.y = maxf(p.y, pos.y + 0.04)
		var b := _yon(ds) * Basis.from_euler(Vector3(t * 3.0 * sin(f), t * 2.0, t * 2.4 * cos(f)))
		return [Transform3D(b * Basis.from_scale(Vector3.ONE * 0.165), p), 0.3 + 0.5 * fposmod(f, 1.0), 1.0 - smoothstep(1.35, 1.9, el)], KAG, 1.0)
	_alaz(pj, pos + UP * 1.0, 1.0)
	Sfx.play("th_paper", pos, 1.0, 0.9)


## Etiket patlaması: yanan yaprak dilimleri yıldız gibi açılır, kararıp dökülür (küre / hazır alev yok)
static func _alaz(pj, p: Vector3, s: float) -> void:
	I.nokta(pj, p, 1.1 * s, KOR, 0.02, 0.04, 0.14, {"yildiz": 1.0})
	const N := 30
	LazyFx.g("KurbagaV2").diller(pj, N, 0.70, func(i: int, el: float) -> Array:
		var f := i * 2.39996
		var y := 1.0 - 1.7 * (i + 0.5) / N
		var d := Vector3(cos(f) * sqrt(maxf(0.0, 1.0 - y * y)), y * 0.8 + 0.30, sin(f) * sqrt(maxf(0.0, 1.0 - y * y))).normalized()
		var u := el / (0.46 + 0.24 * fposmod(f, 1.0))
		if u > 1.0:
			return SU._gizli()
		var e := 1.0 - pow(1.0 - u, 3.0)
		var yn := d.lerp(UP, 0.45 * u).normalized()
		return [Transform3D(LazyFx.g("KurbagaV2")._yb(yn, d.cross(UP)) * Basis(UP, f) * Basis.from_scale(Vector3(1.5 * (1.0 - 0.35 * u), 1.35 * (0.35 + 0.65 * e), 1.5 * (1.0 - 0.35 * u)) * s * (0.65 + 0.6 * fposmod(f * 1.7, 1.0))), p + d * 0.75 * e * s + UP * 0.5 * u * u * s), 0.1 + 0.9 * fposmod(f * 0.77, 1.0), 1.0 - smoothstep(0.25, 1.0, u)])
	pj.after(0.10, func(): _dokul(pj, range(7).map(func(i): return p + Vector3(cos(i * 0.9), 0.3, sin(i * 0.9)) * 0.7 * s), 1.6, 0.13, UP * 2.0, KOYU))
	I.leke(pj, pj.gp(p), 1.0 * s, [Color("14100E"), Color("2C211B"), Color("4A382C")], 0.08, 3.0, 0.8)


# ------------------------------------------------------------------ 059 Kami Chōchō
static func kami_chocho(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var foes: Array = pj.enemies_near(c, c.global_position + pj.fwd(c, t) * 8.0, 9.0)
	var tt = pj.tg(c, t, 18.0)
	if tt and not tt in foes:
		foes.append(tt)
	var A := {"RightUpperArm": Vector3(-0.90, 0.10, 0.35), "RightLowerArm": Vector3(-0.60, 0.70, 0.38)}
	var B := {"LeftUpperArm": Vector3(0.90, 0.10, 0.35), "LeftLowerArm": Vector3(0.60, 0.70, 0.38)}
	var A2 := {"RightUpperArm": Vector3(-0.35, 0.05, 0.93), "RightLowerArm": Vector3(-0.05, 0.20, 0.98)}
	var B2 := {"LeftUpperArm": Vector3(0.35, 0.05, 0.93), "LeftLowerArm": Vector3(0.05, 0.20, 0.98)}
	J.poz(pj, c, 1.1, 0.25, [J.K(0.0, 0.12, 0, 2, J.G_R, J.G_L, LG.FIGHT), J.K(0.14, 0.10, 0, -10, A, B, LG.FIGHT), J.K(0.28, 0.22, 0, 12, A2, B2, LG.STEPIN), J.K(0.75, 0.20, 0, 8, A2, B2, LG.STEPIN), J.K(1.1, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("th_paper", c.global_position, 1.3, 0.8)
	Sfx.play("wind", c.global_position, 1.8, 0.4)
	var kc := [c]
	# omuzlardan kalkan kare yapraklar
	_suru(pj, _yaprak(), 16, 0.5, func(i: int, el: float) -> Array:
		var x = VFX.canli(kc)
		if x == null:
			return SU._gizli()
		var s := -1.0 if i % 2 == 0 else 1.0
		var sg: Vector3 = x.face_dir().cross(UP)
		var u := clampf((el - 0.02 * i * 0.5) / 0.32, 0.0, 1.0)
		var p: Vector3 = x.global_position + UP * I.boy(x) * 0.80 + sg * s * (0.14 + 0.02 * (i % 4) + u * 0.45) + UP * u * (0.25 + 0.05 * (i % 5)) + x.face_dir() * 0.5 * u * u
		return [Transform3D(_yon(UP.slerp(x.face_dir(), 0.2 + 0.6 * u)) * Basis(Vector3.BACK, u * 1.3 * s) * Basis.from_scale(Vector3(0.15, 0.107, 0.15) * smoothstep(0.0, 0.2, u)), p), 0.4 + 0.1 * (i % 5), 1.0 - smoothstep(0.38, 0.5, el)])
	for e in foes.slice(0, 5):
		var ke := [e]
		var son := [e.global_position]
		const N := 18
		var F := []
		for i in N:
			F.append([randf_range(0.0, 0.16), randf_range(-0.10, 0.16), randf_range(0.38, 0.60), randf_range(-2, 2), randf_range(1, 3), randf() * TAU])
		_suru(pj, _kanat3(), N * 2, 5.0, func(k: int, el: float) -> Array:
			var i := k / 2
			var s := 1.0 if k % 2 == 0 else -1.0
			var f: Array = F[i]
			var x = VFX.canli(kc)
			var h = VFX.canli(ke)
			if h != null:
				son[0] = h.global_position
			var by := I.boy(h) if h != null else 1.75
			var t_in: float = 0.55 + float(f[0])
			var yer := func(z: float) -> Vector3:
				var a := TAU * i / float(N) + z * 2.6 + 0.35 * sin(i * 1.7)          # aralıkları eşit olmayan, dönen kesik taç
				var hd: Vector3 = son[0] + UP * by * (0.90 + float(f[1]))
				var ta := hd + Vector3(cos(a), 0, sin(a)) * float(f[2]) + UP * 0.05 * sin(z * 7.0 + i)
				if z < t_in:
					var ba: Vector3 = (x.global_position + UP * 1.45 + x.face_dir().cross(UP) * 0.3 * (1.0 if i % 2 == 0 else -1.0)) if x != null else ta
					var mi: Vector3 = ba.lerp(ta, 0.5) + Vector3(f[3], f[4], -float(f[3]))
					var u := smoothstep(0.0, 1.0, clampf(z / t_in, 0.0, 1.0))
					return ba.lerp(mi, u).lerp(mi.lerp(ta, u), u)
				return ta
			var bit := t_in + 3.0
			var p: Vector3
			var yn: Vector3
			var ac: float                                       # kanat açısı
			var al := 1.0
			if el < bit:
				p = yer.call(el)
				yn = (yer.call(el + 0.03) as Vector3) - p
				ac = 0.30 + 0.85 * sin(el * 21.0 + float(f[5]))
				ac = lerpf(1.5, ac, smoothstep(0.05, 0.30, el))    # başta katlı kare
			else:                                                # kilit biter: kanatlar düzleşir, tek yana yatarak süzülür
				var z := el - bit
				var p0: Vector3 = yer.call(bit)
				yn = ((yer.call(bit + 0.03) as Vector3) - p0).rotated(UP, z * (0.6 + 0.5 * sin(i)))
				p = p0 + yn.normalized() * z * 0.55 + Vector3(sin(z * 2.4 + i), 0, cos(z * 2.0 + i)) * 0.16 - UP * (0.45 * z + 0.35 * z * z)
				p.y = maxf(p.y, (son[0] as Vector3).y + 0.04)
				ac = 0.10 * sin(z * 5.0 + i)
				al = 1.0 - smoothstep(0.9, 1.35, z)
			yn = yn.normalized() if yn.length() > 0.0005 else Vector3.FORWARD
			var ya: float = 0.45 * sin(float(f[5]) + el * 1.7) + (0.55 if el > bit else 0.0) * (1.0 if i % 3 else -1.0)
			var bz := Basis.looking_at(yn, UP if absf(yn.y) < 0.95 else Vector3.RIGHT) * Basis(Vector3.BACK, ya)
			var gr := smoothstep(0.02, 0.18, el) * (0.30 + 0.05 * (i % 3))
			return [Transform3D(bz * Basis(Vector3.BACK, s * ac) * Basis.from_scale(Vector3(s * gr, gr, gr)), p), 0.15 + 0.55 * float((i * 7) % 10) / 10.0, al], [Color("201E28"), Color("57525F"), Color("EDE6D8")])
		pj.after(0.65, func():
			if pj.live(e):
				pj.st(e, "stun", 3.0)
				e.take_hit(pj.inf(c, "kami_chocho", 0.4, {"knock": 0.0, "kind": "light"}))
				Combat.popup_text(e.global_position + UP * 2.4, "Görüşü kapandı!", PAPER_V))


# ------------------------------------------------------------------ 060 Kami Tsubasa
## Kanat: omuz kökü → orta dayanak → uç; üstte örtü sırası, arkada iç tüyler, uçta bağımsız katlanan uzun sıra
const KTUY := 27   # kanat başına: 2 kemik x 2 kat, 7 örtü, 7 iç tüy, 9 uzun uç tüyü

static func kami_tsubasa(pj, c: Node3D, _t: Node3D) -> void:
	var A := {"RightUpperArm": Vector3(-0.55, -0.40, 0.72), "RightLowerArm": Vector3(0.45, 0.55, 0.70)}
	var B := {"LeftUpperArm": Vector3(0.55, -0.40, 0.72), "LeftLowerArm": Vector3(-0.45, 0.55, 0.70)}
	var A2 := {"RightUpperArm": Vector3(-0.88, -0.42, 0.05), "RightLowerArm": Vector3(-0.75, -0.50, 0.40)}
	var B2 := {"LeftUpperArm": Vector3(0.88, -0.42, 0.05), "LeftLowerArm": Vector3(0.75, -0.50, 0.40)}
	J.poz(pj, c, 1.1, 0.3, [J.K(0.0, 0.15, 0, 8, A, B, LG.FIGHT), J.K(0.18, 0.42, 0, 26, A, B, LG.LOW), J.K(0.38, 0.05, 0, -16, A2, B2, LG.HOP), J.K(0.80, 0.05, 0, -10, A2, B2, LG.HOP), J.K(1.1, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("th_paper", c.global_position, 0.8)
	Sfx.play("wind", c.global_position, 1.4, 0.7)
	var m = c.get("model")
	var kok := []
	var kc := [c]
	if m and m.skel:
		var sk: Skeleton3D = m.skel
		var gb := "UpperChest" if sk.find_bone("UpperChest") >= 0 else "Chest"
		var pc: Vector3 = m._grest(sk.find_bone(gb)).origin
		var KB := []
		for sx in [-1.0, 1.0]:
			var ba = m._attach(gb, Transform3D(Basis.IDENTITY, pc + Vector3(sx * 0.10, 0.03, -0.13)))   # kürek kemiği
			kok.append(ba)
			KB.append([ba.get_child(0)])
		var km := [m]
		var st := {"kp": 0.0, "f": 0.0, "son": 0.0, "h": 0.0, "TT": {}, "kare": -1.0}
		_suru(pj, _bicak(), KTUY * 2, 20.45, func(k: int, el: float) -> Array:
			var x = VFX.canli(kc)
			var mm = VFX.canli(km)
			if x == null or mm == null:
				return SU._gizli()
			if el != st["kare"]:                              # her kare bir kez: durum ve iki kanadın bütün tüyleri
				var dt := clampf(el - float(st["son"]), 0.0, 0.05)
				st["son"] = el
				st["kare"] = el
				var yerde: bool = x.has_method("is_on_floor") and x.is_on_floor() and el > 1.2
				st["kp"] = move_toward(st["kp"], 0.72 if yerde else 0.0, dt * 2.6)       # inişte kitap gibi katlanır
				var hz: bool = "velocity" in x and Vector2(x.velocity.x, x.velocity.z).length() > 8.0
				st["h"] = move_toward(st["h"], 1.0 if hz else 0.0, dt * 2.0)
				st["f"] += dt * lerpf(4.2, 7.0, st["h"])
				for w in 2:
					var kk = VFX.canli(KB[w])
					if kk != null:
						st["TT"][w] = _kanat_tuy(kk.global_position, (mm as Node3D).global_basis.orthonormalized(), -1.0 if w == 0 else 1.0, st["f"], st["h"], maxf(maxf(float(st["kp"]), 1.0 - _cik((el - 0.12) / 0.55)), smoothstep(20.0, 20.4, el)), 1.0 - smoothstep(20.2, 20.42, el), I.boy(x) / 1.75)
			var w := k / KTUY
			if not st["TT"].has(w):
				return SU._gizli()
			var r: Array = st["TT"][w][k % KTUY]
			return [r[0], r[1], smoothstep(0.05, 0.12, el)])
	if c is Player and c.has_method("start_flight"):
		c.start_flight("kami", {"drain": 0.0, "speed": 20.0, "dur": 20.0})
		Buffs.add("kami_tsubasa", 20.0, {"speed": 1.15, "_name": "Kâğıt Kanatlar", "_desc": "uçuyorsun (Space/Ctrl); kanatlar kâğıt bıçak savurur"})
	pj.every(20.0, 1.2, func(i, _k):
		var x: Node3D = VFX.canli(kc)
		if not pj.live(x):
			return
		Sfx.play("wind", x.global_position, 1.8, 0.25)
		if i % 2 == 0:
			_dokul(pj, [x.global_position + Vector3(randf_range(-1.2, 1.2), 1.4, 0), x.global_position + Vector3(0, 1.8, randf_range(-0.8, 0.8))], 1.5, 0.11, Vector3.ZERO, KAG, false)
		var foes: Array = pj.enemies_near(x, x.global_position, 14.0)
		if not foes.is_empty():
			var e = foes.pick_random()
			var o: Vector3 = x.global_position + UP * 1.4
			var n := Node3D.new()                              # katlı bıçak uçarken düzleşir
			var b := I.mi(_bicak(), _tek(0.75))
			b.basis = Basis(Vector3.RIGHT, -PI * 0.5) * Basis.from_scale(Vector3(0.7, 0.62, 2.2))
			b.position.z = 0.3
			n.add_child(b)
			b.create_tween().tween_property(b, "scale", Vector3(1.3, 0.72, 0.15), 0.22)
			pj.shot(x, o, (e.global_position + UP - o).normalized(), 40.0, n, pj.inf(x, "kami_tsubasa", 0.2, {"knock": 1.0, "kind": "light"}), null, false, 0.8), func():
		for p in kok:
			if is_instance_valid(p):
				pj.free_after(0.5, p)
		var x: Node3D = VFX.canli(kc)
		if is_instance_valid(x) and x is Player and x.has_method("flight_source") and x.flight_source() == "kami":
			x.stop_flight())


## Tek nesne için aynı kâğıt boyası (sürü rengi yerine sabit ton)
static func _tek(ton: float, pal := KAG, et := 0.0) -> ShaderMaterial:
	return I.cached("kgt_tek%s%d%d" % [pal[1].to_html(), int(ton * 100), int(et)], func() -> ShaderMaterial:
		var m: ShaderMaterial = Y._mal(KAGIT_SH.replace("ton = COLOR.r; al = COLOR.a;", "ton = tt; al = 1.0;").replace("uniform float etiket = 0.0;", "uniform float tt = 0.5;\nuniform float etiket = 0.0;"), "kgt_tek", pal)
		m.set_shader_parameter("tt", ton)
		m.set_shader_parameter("etiket", et)
		return m)


static func _kanat_tuy(o: Vector3, B: Basis, sx: float, f: float, hz: float, kp: float, al: float, ol: float) -> Array:
	var R := []
	kp = clampf(kp, 0.0, 1.0)
	# çırpma dalgası kökten uca gecikerek gider
	var a1 := 0.42 + 0.46 * sin(f)
	var a2 := -0.30 + 0.40 * sin(f - 0.9)
	var a3 := -0.12 + 0.55 * sin(f - 1.9)
	var yuk := clampf(-cos(f - 1.2), 0.0, 1.0)                # yukarı dönüşte tüy araları açılır, aşağı vuruşta üst üste biner
	var sup := 0.35 + 0.35 * hz + 0.14 * cos(f)                 # geriye süpürme
	a1 = lerpf(a1, 1.30, kp)
	a2 = lerpf(a2, -2.55, kp)
	a3 = lerpf(a3, -0.25, kp)
	sup = lerpf(sup, 0.95, kp)
	var yn := func(a: float, s: float) -> Vector3: return (B * Vector3(sx * cos(a) * cos(s), sin(a), -cos(a) * sin(s))).normalized()
	var d1: Vector3 = yn.call(a1, sup)
	var d2: Vector3 = yn.call(a1 + a2, sup * 1.15)
	var d3: Vector3 = yn.call(a1 + a2 + a3, sup * 1.3)
	var E := o + d1 * 0.62 * ol
	var W := E + d2 * 0.72 * ol
	var ar := B * Vector3(0, 0, -1)
	var nr := d2.cross(ar).normalized() * sx
	var kem := func(p: Vector3, d: Vector3, uz: float, en: float, yz: Vector3): R.append([Transform3D(_yon(yz, d) * Basis.from_scale(Vector3(en, uz, en * 1.6) * maxf(al, 0.01)), p), 0.55])
	kem.call(o, d1, 0.68 * ol, 0.95, nr)                        # iki katlı iskelet
	kem.call(o + nr * 0.02, d1, 0.60 * ol, 1.25, -nr)
	kem.call(E, d2, 0.78 * ol, 0.80, nr)
	kem.call(E + nr * 0.02, d2, 0.70 * ol, 1.05, -nr)
	for i in 7:                                              # örtü: kısa üst sıra
		var s := i / 6.0
		var p: Vector3 = (o + d1 * 0.15).lerp(E, s * 2.0) if s < 0.5 else E.lerp(W, s * 2.0 - 1.0)
		var d := (ar * 0.9 - B.y * 0.75 + (d2 if s > 0.5 else d1) * 0.55).normalized()
		R.append([Transform3D(_yon(nr, d) * Basis.from_scale(Vector3(1.15, 0.34 + 0.06 * s, 1.2) * ol * maxf(al, 0.01)), p + nr * 0.030), 0.85])
	for i in 7:                                              # iç tüyler: ön kol boyunca
		var s := i / 6.0
		var p: Vector3 = (o + d1 * 0.30).lerp(E, s * 2.0) if s < 0.5 else E.lerp(W, s * 2.0 - 1.0)
		var d := (ar * 0.75 - B.y * lerpf(1.0, 0.8, s) + (d2 if s > 0.5 else d1) * lerpf(0.05, 0.75, s) * (1.0 - kp * 0.8)).normalized()
		R.append([Transform3D(_yon(nr, d) * Basis(UP, yuk * 0.55 * sx * (1.0 - kp)) * Basis.from_scale(Vector3(1.35, 0.62 + 0.20 * s, 1.3) * ol * maxf(al, 0.01)), p), 0.30 + 0.05 * (i % 2)])
	for i in 9:                                              # uç sıra: her tüy bir öncekinden geç kıvrılır
		var s := i / 8.0
		var gc := 0.16 * sin(f - 2.2 - s * 0.9) * (1.0 - kp)
		var ya := lerpf(1.35, 0.02, s) * lerpf(1.0, 0.25, kp) * (1.0 + 0.16 * yuk)
		var iv := (ar * 0.35 - B.y).normalized()
		var d := (d3 * cos(ya) + iv * sin(ya) + nr * gc).normalized()
		var p := W - d2 * 0.05 * (8 - i) * ol
		R.append([Transform3D(_yon(nr, d) * Basis(UP, yuk * 0.75 * sx * (1.0 - kp)) * Basis.from_scale(Vector3(1.25, 0.95 + 0.42 * sin(s * 2.4), 1.2) * ol * maxf(al, 0.01)), p + nr * 0.008 * i), 0.45 + 0.06 * (i % 3)])
	return R


# ------------------------------------------------------------------ 061 Shikigami no Mai
const SAYFA_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;
uniform float bas = 0.0;
uniform vec3 taban = vec3(0.0);
uniform vec3 sag = vec3(1.0, 0.0, 0.0);
varying vec3 wp;
""" + I.GUR + """
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 l = wp - taban;
	float x = dot(l, sag), z = dot(l, cross(sag, vec3(0.0, 1.0, 0.0)));
	vec2 q = vec2(x + z * 0.7, l.y) / vec2(0.105, 0.145);              // bedendeki düz çizgiler sayfa kenarına ayrılır
	q.x += step(1.0, mod(q.y, 2.0)) * 0.5;
	vec2 id = floor(q), f = fract(q);
	float r = ih(vec3(id, 3.0));
	float ac = smoothstep(r * 0.55, r * 0.55 + 0.45, bas * 1.1);
	float k = min(min(f.x, 1.0 - f.x), min(f.y, 1.0 - f.y));
	float ke = smoothstep(0.09, 0.03, k);
	vec3 c = mix(vec3(0.80, 0.77, 0.70), vec3(1.0, 0.985, 0.94), step(0.5, r));
	c = mix(c, vec3(0.33, 0.31, 0.38), ke * 0.8);
	float al = max(ke * smoothstep(0.0, 0.3, bas), step(0.55, ac));
	if (al < 0.05) { discard; }
	ALBEDO = c;
	ALPHA = al;
}
"""


static func shikigami_no_mai(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.4)
	var m = c.get("model")
	var fd: Vector3 = pj.fwd(c, t)
	var sg := fd.cross(UP).normalized()
	var by := I.boy(c)
	var A := {"RightUpperArm": Vector3(-0.95, 0.05, 0.05), "RightLowerArm": Vector3(-0.90, 0.35, 0.15)}
	var B := {"LeftUpperArm": Vector3(0.95, 0.05, 0.05), "LeftLowerArm": Vector3(0.90, 0.35, 0.15)}
	J.poz(pj, c, 1.75, 0.25, [J.K(0.0, 0.15, 0, 4, J.G_R, J.G_L, LG.FIGHT), J.K(0.16, 0.10, 0, -10, A, B, LG.FIGHT), J.K(1.35, 0.10, 0, -8, A, B, LG.FIGHT), J.K(1.75, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("th_paper", c.global_position, 0.75)
	var ms := ShaderMaterial.new()
	ms.shader = I.cached("kgt_sayfa", func():
		var s := Shader.new()
		s.code = Game.sh(SAYFA_SH)
		return s)
	ms.set_shader_parameter("sag", sg)
	var sil: Callable = Y._kat(c, ms)
	var kc := [c]
	var km := [m]
	var tw: Tween = pj.get_tree().create_tween()
	tw.tween_method(func(u: float):
		var x = VFX.canli(kc)
		if x != null:
			ms.set_shader_parameter("taban", x.global_position)
			ms.set_shader_parameter("bas", u), 0.0, 1.0, 0.30)
	var goster := func(v: bool):
		var q = VFX.canli(km)
		if q != null:
			(q as Node3D).visible = v
	tw.tween_callback(func(): goster.call(false))
	tw.tween_interval(1.06)
	tw.tween_callback(func():
		goster.call(true)
		sil.call())
	if c is Player:
		Buffs.add("shikigami", 1.2, {"armor": 0.3, "_name": "Kâğıt Kalkan"})
	const N := 132                                           # 36'sı silaha, kalanı kanatlara dizilir; sonunda beden yeniden kurulur
	var T := []
	for i in N:
		var s := fposmod(i * 0.61803, 1.0)
		T.append([_govde(s, i * 2.39996, by), s, randf() * TAU, randf_range(0.8, 1.6)])
	var fy := atan2(fd.x, fd.z)
	var son := [c.global_position]
	_suru(pj, _yaprak(), N, 1.72, func(i: int, el: float) -> Array:
		var x = VFX.canli(kc)
		if x != null:
			son[0] = x.global_position
		var o: Vector3 = son[0]
		var q: Vector3 = Basis(UP, fy) * (T[i][0] as Vector3)
		var s: float = T[i][1]
		var f: float = T[i][2]
		if el < 0.24 + 0.05 * s:
			return SU._gizli()
		var ds := (q * Vector3(1, 0, 1)).normalized()
		var bes := _yon(ds)
		var dg := smoothstep(0.24 + 0.08 * s, 0.52 + 0.05 * s, el)       # içinden parçalanır
		var pp := o + q + (ds * 0.9 + UP * (0.2 + s * 0.4)) * float(T[i][3]) * dg + Vector3(sin(f + el * 5.0), sin(f * 2.0 + el * 4.0) * 0.5, cos(f + el * 4.0)) * 0.20 * dg
		var bb := bes * Basis.from_euler(Vector3(sin(f + el * 6.0), el * 2.0, cos(f + el * 5.0)) * dg)
		var hd: Vector3
		var hb: Basis
		var ol := 0.17
		if i < 36:                                             # silah sırası: uçları hedefe dönük yay
			var a := lerpf(-1.25, 1.25, (i % 18) / 17.0)
			var rr := 1.55 + 0.42 * (i / 18)
			hd = o + UP * (0.95 + rr * cos(a) * 0.72) + sg * sin(a) * rr + fd * 0.25
			hb = _yon(sg, fd) * Basis(UP, el * 9.0)
		else:                                                  # iki kanat
			var w := -1.0 if i % 2 == 0 else 1.0
			var kn := ((i - 36) / 2) / 48.0
			var row := (i / 2) % 4
			var u := fposmod(kn * 4.0, 1.0)
			hd = o + UP * (1.35 + 0.75 * sin(u * 2.3) - row * 0.24 - u * 0.25 + 0.10 * sin(el * 9.0 - u * 2.0) * u) + sg * w * (0.22 + u * 1.75) - fd * (0.22 + 0.10 * row + 0.25 * u)
			hb = _yon((-fd + UP * 0.2).normalized(), (UP * (0.5 + 0.5 * (1.0 - u)) + sg * w * (0.4 + u)).normalized())
			ol = 0.24
		var dz := smoothstep(0.50 + 0.12 * fposmod(f, 1.0), 0.80 + 0.10 * fposmod(f, 1.0), el)   # yön değiştirip dizilir
		pp = pp.lerp(hd, dz)
		bb = Basis(bb.get_rotation_quaternion().slerp(hb.get_rotation_quaternion(), dz))
		if i < 36 and el > 1.10:
			return SU._gizli()                                   # silahlar fırladı
		var kr := smoothstep(1.10 + 0.24 * s, 1.24 + 0.26 * s, el)        # insan ayaktan kurulur
		pp = pp.lerp(o + q, kr)
		bb = Basis(bb.get_rotation_quaternion().slerp(bes.get_rotation_quaternion(), kr))
		var cz := smoothstep(1.40 + 0.18 * s, 1.52 + 0.18 * s, el)
		return [Transform3D(bb * Basis.from_scale(Vector3.ONE * lerpf(ol, 0.17, kr) * smoothstep(0.24, 0.32, el)), pp + ds * 0.02), 0.3 + 0.6 * fposmod(f, 1.0), 1.0 - cz])
	# son yaprak yakaya oturur
	pj.after(1.36, func():
		var x0 = VFX.canli(kc)
		if x0 == null:
			return
		_suru(pj, _yaprak(), 1, 0.80, func(_i: int, el: float) -> Array:
			var x = VFX.canli(kc)
			if x == null:
				return SU._gizli()
			var u := smoothstep(0.0, 0.42, el)
			var ye: Vector3 = I.kemik(x, "UpperChest", 0.76) + UP * 0.06 + x.face_dir() * 0.13
			return [Transform3D(_yon(x.face_dir().slerp(UP, 0.7 * (1.0 - u))) * Basis(Vector3.BACK, 2.5 * (1.0 - u)) * Basis.from_scale(Vector3.ONE * 0.11), ye + (UP * 0.7 + sg * 0.4 * sin(u * 5.0)) * (1.0 - u)), 0.9, 1.0 - smoothstep(0.6, 0.8, el)]))
	pj.after(1.1, func():
		var x: Node3D = VFX.canli(kc)
		if x == null:
			return
		var tt = pj.tg(x, t, 30.0)
		var o := x.global_position
		for n in 36:
			var a := lerpf(-1.25, 1.25, (n % 18) / 17.0)
			var rr := 1.55 + 0.42 * (n / 18)
			var from := o + UP * (0.95 + rr * cos(a) * 0.72) + sg * sin(a) * rr + fd * 0.25
			var g := I.mi(_yildiz(), _tek(0.75))
			g.scale = Vector3.ONE * 0.19
			var pr = pj.shot(x, from, pj.aim_at(x, tt, from).rotated(UP, randf_range(-0.1, 0.1)), 45.0, g, pj.inf(x, "shikigami_no_mai", 0.08, {"knock": 1.0, "kind": "light", "bleed": 1.0}), null, false, 1.2)
			pr.spin = Vector3(0, 40, 0)
		Sfx.play("whoosh", o, 1.3)
		Sfx.play("th_paper", o, 1.4, 0.8))


# ------------------------------------------------------------------ 062 Kami Yari no Mori
static func _panel() -> ArrayMesh:   # mızrağın bir yüzü: dibi menteşe (X), +Y'ye sivrilir, boyuna kat izli
	return _ag("panel", func(st):
		var a := Vector3(-0.5, 0, 0)
		var b := Vector3(0.5, 0, 0)
		var m := Vector3(0, 0.30, 0.10)
		_uc(st, a, b, m, Vector2(0.02, 0.1), Vector2(0.98, 0.1), Vector2(0.5, 0.4))
		_uc(st, a, m, Vector3(0, 1, 0), Vector2(0.02, 0.1), Vector2(0.45, 0.4), Vector2(0.3, 0.96))
		_uc(st, m, b, Vector3(0, 1, 0), Vector2(0.55, 0.4), Vector2(0.98, 0.1), Vector2(0.7, 0.96)))


static func kami_yari(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 24.0)
	var ct: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0)
	var A := {"RightUpperArm": Vector3(-0.30, -0.75, 0.60), "RightLowerArm": Vector3(0.20, -0.70, 0.68)}
	var B := {"LeftUpperArm": Vector3(0.30, -0.75, 0.60), "LeftLowerArm": Vector3(-0.20, -0.70, 0.68)}
	var A2 := {"RightUpperArm": Vector3(-0.35, 0.45, 0.82), "RightLowerArm": Vector3(-0.10, 0.95, 0.28)}
	var B2 := {"LeftUpperArm": Vector3(0.35, 0.45, 0.82), "LeftLowerArm": Vector3(0.10, 0.95, 0.28)}
	J.poz(pj, c, 1.1, 0.25, [J.K(0.0, 0.35, 0, 24, A, B, LG.LOW), J.K(0.12, 0.52, 0, 30, A, B, LG.LOW), J.K(0.26, 0.15, 0, -14, A2, B2, LG.FIGHT), J.K(0.75, 0.16, 0, -10, A2, B2, LG.FIGHT), J.K(1.1, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("th_paper", ct, 0.7)
	const N := 34
	var P := []
	for k in N:
		var a := k * 2.39996 + randf_range(-0.2, 0.2)
		var r := 0.45 + sqrt((k + 0.5) / N) * 4.1
		var h := randf_range(1.7, 3.3) * (1.15 - r / 8.0)
		var q: Vector3 = pj.gp(ct + Vector3(cos(a), 0, sin(a)) * r)
		P.append([q, a, r, h, randf_range(0.14, 0.40), randf() * TAU])
	_suru(pj, _panel(), N * 3, 2.55, func(i: int, el: float) -> Array:
		var p: Array = P[i / 3]
		var r: float = p[2]
		var h: float = p[3]
		var t0 := 0.012 * r
		var yl := _cik((el - t0) / 0.15)                          # yerde katlanan üç kollu yıldız
		if el < t0:
			return SU._gizli()
		var ts := 0.19 + 0.045 * r
		var dk := _cik((el - ts) / 0.13)                          # kat izlerinden dikilir
		var esn := exp(-maxf(0.0, el - ts - 0.12) * 5.0) * sin(maxf(0.0, el - ts - 0.08) * 34.0) * 0.16     # temasta uç yana esner
		var tb := 1.62 + 0.10 * (r / 4.0)
		var acl := smoothstep(tb, tb + 0.42, el)                    # çözülürken yüzler boyuna şeritlere ayrılıp yatar
		var yo: float = p[5]
		var ta := yo + (i % 3) * TAU / 3.0
		var en := 0.30 * h / 2.2
		var egm: float = float(p[4]) * dk * (1.0 - acl)
		var ic := Vector3(-cos(float(p[1])), 0, -sin(float(p[1])))
		var EG := Basis(UP.cross(ic).normalized(), egm) * Basis(ic, esn)
		var don := lerpf(-PI * 0.5, atan(en * 0.29 / (h * 0.98)), clampf(dk, 0.0, 1.06)) if acl <= 0.0 else lerpf(atan(en * 0.29 / h), -PI * 0.47, acl * acl)
		var bz := EG * Basis(UP, ta) * Basis(Vector3.RIGHT, don)
		var uz := h * lerpf(0.42, 1.0, clampf(dk, 0.0, 1.0)) * yl
		return [Transform3D(bz * Basis.from_scale(Vector3(en * lerpf(1.0, 0.45, acl), maxf(uz, 0.001), en)), (p[0] as Vector3) + UP * 0.03 + EG * Basis(UP, ta) * Vector3(0, 0, en * 0.29)), 0.35 + 0.18 * (i % 3), 1.0 - smoothstep(2.20, 2.55, el)])
	pj.after(0.22, func():
		Sfx.play("whoosh", ct, 1.6)
		Sfx.play("blade", ct, 0.8, 0.5)
		pj.shake(0.35)
		pj.hit(c, ct + UP, 4.8, pj.inf(c, "kami_yari", 1.3, {"launch": 10.0, "knock": 3.0, "kind": "heavy", "bleed": 2.0}))
		_dokul(pj, range(12).map(func(i): return ct + Vector3(cos(i * 0.52), 0, sin(i * 0.52)) * (1.0 + (i % 4) * 0.8) + UP * 0.4), 1.6, 0.14, UP * 3.2))


# ------------------------------------------------------------------ 063 Kami no Shisha no Jutsu
const DENIZ_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.4);
uniform vec3 c1 : source_color = vec3(0.8);
uniform vec3 c2 : source_color = vec3(1.0);
uniform vec4 pt[16];                    // patlama: yerel x, z, başlangıç
uniform float zaman = 0.0;
instance uniform float yan = 1.0;
varying vec2 q;
varying vec3 wn;
varying vec3 lp;
varying float kab;
""" + I.GUR + """
vec3 yer(float u, float s) {            // u yarık boyunca -1..1, s kesit 0 yarık dibi .. 1 dış kıyı
	float ac = smoothstep(0.35, 1.05, zaman - abs(u) * 0.25);           // iki duvar ayrılıp kalkar
	float cok = smoothstep(3.1, 4.0, zaman);
	float yk = (3.6 + 1.0 * sin(u * 5.0 + yan) + 0.7 * sin(u * 11.0 - zaman * 1.6 + yan * 2.0)) * ac * (1.0 - u * u * 0.72) * (1.0 - cok);
	float x, y;
	if (s < 0.45) {
		float k = s / 0.45;
		x = 1.35 * ac + k * k * 0.5 - 0.35 * sin(k * 3.14) ;              // dibi içe oyuk
		y = yk * sin(k * 1.5708);
		x += smoothstep(0.62, 1.0, k) * 1.3 * ac;                          // tepe geriye kıvrılır
		y -= smoothstep(0.86, 1.0, k) * 0.25 * yk;
	} else {
		float k = (s - 0.45) / 0.55;
		x = 1.35 * ac + 0.5 + 1.3 * ac + k * 8.4;
		y = yk * 0.75 * pow(1.0 - k, 2.2) + 0.32 * ac * (1.0 - cok) * (0.5 + 0.5 * sin(k * 9.0 - zaman * 3.0 + u * 4.0)) * (1.0 - k) + 0.10 * (1.0 - k);
	}
	return vec3(u * 11.0, y, yan * x);
}
void vertex() {
	float u = VERTEX.x, s = VERTEX.y;
	vec3 p = yer(u, s);
	vec3 a = yer(u + 0.02, s) - p, b = yer(u, min(s + 0.02, 1.0)) - yer(u, min(s + 0.02, 1.0) - 0.02);
	vec3 n = normalize(cross(b, a) * yan + vec3(0.0, 0.0001, 0.0));
	q = vec2(u * 11.0 / 0.52 + zaman * yan * 1.1, s * 17.0);
	// sıra sıra yapraklar: her hücre bir öncekinin üstünde
	kab = fract(q.y);
	p += n * 0.07 * (1.0 - kab);
	lp = p;
	VERTEX = p;
	wn = normalize((MODEL_MATRIX * vec4(n, 0.0)).xyz);
}
void fragment() {
	vec2 h = q; float sr = floor(h.y);
	h.x += mod(sr, 2.0) * 0.5 + sr * 0.13;
	vec2 id = vec2(floor(h.x), sr), f = fract(h);
	float r = ih(vec3(id, 5.0));
	float r2 = ih(vec3(id, 9.0));
	float ka = smoothstep(0.0, 0.9, zaman - length(lp.xz) * 0.055 - r * 0.25);   // sıralara bölünüp ortaya çıkar
	if (r > ka * 1.05) { discard; }
	if (f.y > 0.92 && r2 > 0.55) { discard; }                                      // sökük kenarlar
	vec3 nn = normalize(wn + vec3(r - 0.5, 0.0, r2 - 0.5) * 0.9);
	float is = dot(nn, normalize(vec3(0.42, 0.80, 0.38))) * 0.5 + 0.5;
	float t = is * 0.85 + (r2 - 0.5) * 0.18;
	vec3 c = mix(c0, c1, smoothstep(0.40, 0.48, t));
	c = mix(c, c2, smoothstep(0.70, 0.78, t));
	c = mix(c, c0 * 0.55, smoothstep(0.75, 1.0, f.y) * 0.65);                       // üst üste binme gölgesi
	c = mix(c, c0 * 0.6, smoothstep(0.05, 0.02, min(f.x, 1.0 - f.x)) * 0.7);
	vec2 e = f - vec2(0.5, 0.48);
	float mr = smoothstep(0.04, 0.015, abs(length(e * vec2(1.0, 1.35)) - 0.20)) + smoothstep(0.05, 0.02, abs(e.x + 0.04 * sin(e.y * 24.0))) * step(abs(e.y), 0.38);
	c = mix(c, vec3(0.42, 0.05, 0.05), clamp(mr, 0.0, 1.0) * 0.75);
	// yarığın içi derin ve karanlık
	c *= mix(0.32, 1.0, smoothstep(0.0, 4.2, q.y));
	float yan_ = 0.0, kor = 0.0;
	for (int i = 0; i < 16; i++) {
		float el = zaman - pt[i].z;
		if (el <= 0.0) { continue; }
		float d = length(lp.xz - pt[i].xy) + (r - 0.5) * 1.0;
		float w = 3.4 * (1.0 - exp(-el * 3.2));
		yan_ = max(yan_, smoothstep(w, w - 0.7, d));
		kor = max(kor, smoothstep(0.55, 0.0, abs(d - w)) * exp(-el * 2.2));
	}
	c = mix(c, vec3(0.075, 0.06, 0.065) + 0.10 * is, yan_);
	c = mix(c, mix(vec3(0.95, 0.40, 0.10), vec3(1.0, 0.93, 0.62), kor), smoothstep(0.15, 0.5, kor));
	float bt = smoothstep(2.9, 4.3, zaman) + yan_ * smoothstep(2.6, 3.6, zaman) * 0.5;
	if (r2 < bt) { discard; }
	ALBEDO = c;
}
"""


static func _deniz_ag() -> ArrayMesh:
	return I.cached("kgt_deniz", func() -> ArrayMesh:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in 72:
			for j in 51:
				for w in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
					st.add_vertex(Vector3((i + w[0]) / 36.0 - 1.0, (j + w[1]) / 51.0, 0))
		var m := st.commit()
		m.custom_aabb = AABB(Vector3(-13, -1, -13), Vector3(26, 9, 26))
		return m)


static func kami_no_shisha_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.8)
	var tt = pj.tg(c, t, 40.0)
	var ct: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 18.0)
	var A := {"RightUpperArm": Vector3(-0.30, -0.30, 0.90), "RightLowerArm": Vector3(0.45, 0.30, 0.84)}
	var B := {"LeftUpperArm": Vector3(0.30, -0.30, 0.90), "LeftLowerArm": Vector3(-0.45, 0.30, 0.84)}
	var A2 := {"RightUpperArm": Vector3(-0.96, 0.05, 0.25), "RightLowerArm": Vector3(-0.85, 0.45, 0.25)}
	var B2 := {"LeftUpperArm": Vector3(0.96, 0.05, 0.25), "LeftLowerArm": Vector3(0.85, 0.45, 0.25)}
	J.poz(pj, c, 2.2, 0.35, [J.K(0.0, 0.18, 0, 8, A, B, LG.FIGHT), J.K(0.30, 0.38, 0, 20, A, B, LG.LOW), J.K(0.75, 0.22, 0, -14, A2, B2, LG.LOW), J.K(1.85, 0.24, 0, -10, A2, B2, LG.LOW), J.K(2.2, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("th_paper", ct, 0.55)
	Sfx.play("wind", ct, 0.6)
	var d: Vector3 = (ct - c.global_position) * Vector3(1, 0, 1)
	d = d.normalized() if d.length() > 0.5 else c.face_dir()
	var k0 := Node3D.new()
	pj.scene_add(k0, ct + UP * 0.05)
	k0.global_basis = Basis(UP, atan2(-d.z, d.x))              # yarık atanın bakışı boyunca açılır
	var ms: ShaderMaterial = Y._mal(DENIZ_SH, "kgt_deniz", KAG)
	var Q := []
	var pt := PackedVector4Array()
	for k in 16:                                             # patlama yerleri tetik sırasıyla baştan belli
		var q: Vector3 = pj.gp(ct + Vector3(randf_range(-10, 10), 0, randf_range(-10, 10)))
		Q.append(q)
		var l: Vector3 = k0.global_transform.affine_inverse() * q
		pt.append(Vector4(l.x, l.z, 2.0 + k * 0.08, 0))
	ms.set_shader_parameter("pt", pt)
	for s in [-1.0, 1.0]:
		var n := I.mi(_deniz_ag(), ms)
		n.set_instance_shader_parameter("yan", s)
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		k0.add_child(n)
	var tw := k0.create_tween()
	tw.tween_method(func(z: float): ms.set_shader_parameter("zaman", z), 0.0, 4.4, 4.4)
	tw.tween_callback(k0.queue_free)
	I.leke(pj, ct, 2.2, [Color("0B0A10"), Color("1A1820"), Color("2C2A34")], 0.7, 3.2, 0.7, d * 3.0)     # yarığın dibi
	# ayak altından alana akan sıra ve duvarların önünde dönen akıntı
	var kc := [c]
	var a0 := c.global_position
	var sg := d.cross(UP).normalized()
	const N := 150
	_suru(pj, _yaprak(), N, 3.6, func(i: int, el: float) -> Array:
		var f := i * 2.39996
		var h := fposmod(i * 0.61803, 1.0)
		if i < 46:
			var u := clampf((el - h * 0.9) / 0.95, 0.0, 1.0)
			if u <= 0.0 or u >= 1.0:
				return SU._gizli()
			var p := a0.lerp(ct - d * 7.0, u) + sg * (sin(f) * 0.6 + sin(u * 6.0 + f) * 0.9 * u) + UP * (0.06 + 0.35 * absf(sin(u * 9.0 + f)))
			return [Transform3D(Basis.from_euler(Vector3(PI * 0.5 + 0.5 * sin(u * 14.0 + f), f + u * 3.0, 0)) * Basis.from_scale(Vector3.ONE * 0.30), p), h, 1.0]
		var g := smoothstep(0.5 + 0.5 * h, 1.1 + 0.5 * h, el)
		if g < 0.01:
			return SU._gizli()
		var s := 1.0 if i % 2 == 0 else -1.0
		var ak := fposmod(h + el * 0.16, 1.0) * 2.0 - 1.0                       # yarık boyunca akar, uçlarda döner
		var yy := (0.6 + 4.2 * fposmod(f, 1.0)) * g * (1.0 - ak * ak * 0.6)
		var xx := 1.5 + 0.9 * sin(yy * 1.3) + 0.7 * sin(f + el * 2.0)
		var p2 := ct + d * ak * s * 10.0 + sg * s * xx + UP * yy
		var cz := smoothstep(2.4 + 0.6 * h, 3.0 + 0.6 * h, el)
		return [Transform3D(Basis.from_euler(Vector3(sin(f + el * 4.0) * 1.2, f + el * 2.2, cos(f + el * 3.0) * 0.9)) * Basis.from_scale(Vector3.ONE * 0.34), p2 - UP * yy * 0.7 * cz), 0.3 + 0.6 * h, 1.0 - cz], KAG, 1.0)
	for k in 16:
		pj.after(2.0 + k * 0.08, func():
			var q: Vector3 = Q[k]
			var x = VFX.canli(kc)
			if x == null:
				return
			_alaz(pj, q + UP * 0.9, 1.7)
			if k % 4 == 0:
				pj.shake(1.0)
				Sfx.play("boom", q, 0.8 + 0.03 * k, 0.8)
			pj.hit(x, q + UP, 4.5, pj.inf(x, "kami_no_shisha_no_jutsu", 0.55, {"knock": 14.0, "launch": 6.0, "kind": "heavy", "element": "katon"})))
	pj.after(3.3, func():                                    # kararmış yapraklar yavaş dökülür
		_dokul(pj, range(44).map(func(i): return ct + Vector3(cos(i * 2.4) * sqrt(i / 44.0) * 9.0, 2.2 + (i % 5) * 0.8, sin(i * 2.4) * sqrt(i / 44.0) * 9.0)), 3.6, 0.24, UP * 0.6, KOYU))


# ------------------------------------------------------------------ 064 Kami Shigure
static func kami_shigure(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 24.0)
	pj.busy(c, 1.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0)
	var gok := at + UP * 7.0
	var A := {"RightUpperArm": Vector3(-0.35, -0.55, 0.75), "RightLowerArm": Vector3(0.10, -0.30, 0.95)}
	var A2 := {"RightUpperArm": Vector3(-0.35, 0.80, 0.48), "RightLowerArm": Vector3(-0.10, 0.96, 0.25)}
	var A3 := {"RightUpperArm": Vector3(-0.25, 0.05, 0.97), "RightLowerArm": Vector3(0.05, -0.45, 0.89)}
	J.poz(pj, c, 1.35, 0.25, [J.K(0.0, 0.32, -14, 16, A, J.C_L, LG.SHIFT), J.K(0.16, 0.05, 10, -16, A2, J.C_L, LG.STEPIN), J.K(0.42, 0.06, 10, -14, A2, J.C_L, LG.FIGHT), J.K(0.54, 0.30, 4, 18, A3, J.C_L, LG.FIGHT), J.K(1.0, 0.28, 4, 14, A3, J.C_L, LG.FIGHT), J.K(1.35, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("th_paper", c.global_position, 1.0)
	Sfx.play("whoosh", at, 1.4)
	var el0: Vector3 = pj.hand_pos(c, true)
	var fd: Vector3 = pj.fwd(c, t)
	var sg := fd.cross(UP).normalized()
	const SR := 10                                            # sıra
	const KL := 13
	var P := []
	for i in SR * KL:
		var r := i / KL
		var k := i % KL
		var x := (k - (KL - 1) * 0.5 + 0.5 * (r % 2)) * 0.52
		var z := (r - (SR - 1) * 0.5) * 0.66
		var ick := clampf(1.18 - sqrt(x * x + z * z) / 3.6, 0.0, 1.0)
		var sira: int = [4, 7, 1, 9, 3, 6, 0, 8, 2, 5][r]              # alt kattan başlayıp seyrelir
		var gz: Vector3 = pj.gp(at + sg * (x + randf_range(-0.2, 0.2)) + fd * (z + randf_range(-0.25, 0.25)))
		P.append([gok + sg * x + fd * z + UP * (0.12 * (sira % 3) + 0.25 * ick), ick, 0.50 + sira * 0.115 + randf_range(0.0, 0.07), gz, randf() * TAU])
	_suru(pj, _yarim(), SR * KL * 2, 2.75, func(n: int, el: float) -> Array:
		var p: Array = P[n / 2]
		var y := 1.0 if n % 2 == 0 else -1.0
		if float(p[1]) < 0.06:
			return SU._gizli()
		var i := n / 2
		var u := smoothstep(0.0, 1.0, clampf((el - 0.0016 * i) / 0.40, 0.0, 1.0))       # yukarı savrulur
		var tv: Vector3 = p[0]
		var td: float = p[2]
		var q := el0.lerp(el0.lerp(tv, 0.35) + UP * 3.0, u).lerp((el0.lerp(tv, 0.35) + UP * 3.0).lerp(tv, u), u)
		var bk := 0.10 + 0.05 * sin(el * 6.0 + i)                                        # yarımların kırıklığı
		var bz := Basis(sg, fd, sg.cross(fd)) * Basis.from_euler(Vector3((1.0 - u) * 5.0, 0.10 * sin(el * 3.0 + i), (1.0 - u) * 3.0))      # tavan: yatık, sıralı
		var al := 1.0
		if el > td - 0.10:                                                              # sıra kenarını aşağı çevirir
			var ce := smoothstep(td - 0.10, td + 0.02, el)
			var g: Vector3 = p[3]
			var dy := (g - tv).normalized()
			var hb := Basis(sg.rotated(UP, float(p[4]) * 0.15), -dy, sg.cross(-dy)).orthonormalized()
			bz = Basis(bz.get_rotation_quaternion().slerp(hb.get_rotation_quaternion(), ce))
			bk = lerpf(bk, 0.02, ce)
			var du := clampf((el - td) / 0.24, 0.0, 1.0)
			q = tv.lerp(g + UP * 0.10, du * du)
			var vz := el - td - 0.24
			if vz > 0.0:                                                                  # zemine çarpan ortadan bükülür
				bk = lerpf(0.02, 1.25, _cik(vz / 0.12))
				q = g + UP * (0.05 + 0.10 * (1.0 - smoothstep(0.0, 0.2, vz)))
				al = 1.0 - smoothstep(0.75, 1.15, vz)
				bz = Basis(sg.rotated(UP, float(p[4])), UP, sg.rotated(UP, float(p[4])).cross(UP)).orthonormalized() * Basis(Vector3.RIGHT, 1.35)
		return [Transform3D(bz * Basis(Vector3.RIGHT, -bk * y) * Basis.from_scale(Vector3(0.44, 0.50 * y, 0.44)), q), 0.12 + 0.35 * fposmod(float(p[4]), 1.0) + 0.45 * smoothstep(td - 0.05, td + 0.05, el), al], KAG)
	# her sıranın düşüş çizgisi: çok ince, kısa
	I.suru(pj, I.kiymik_mesh(), KAG, 40, 1.9, func(i: int, u: float) -> Array:
		var p: Array = P[(i * 3 + 1) % P.size()]
		var el := u * 1.9 - float(p[2])
		if el < 0.0 or el > 0.28 or float(p[1]) < 0.06:
			return SU._gizli()
		var du := clampf(el / 0.24, 0.0, 1.0)
		var q: Vector3 = (p[0] as Vector3).lerp(p[3], du * du)
		return [Transform3D(Basis.from_scale(Vector3(0.14, 1.5 * du, 0.14)), q + UP * 0.9), 0.9, 0.6 * (1.0 - du * 0.6)])
	pj.every(1.6, 0.05, func(i, _k):
		if i % 3 == 0:
			for e in pj.enemies_near(c, at, 3.5):
				if pj.live(e):
					e.take_hit(pj.inf(c, "kami_shigure", 0.15, {"knock": 0.0, "kind": "light", "bleed": 1.0}))
		if i % 6 == 5:
			Sfx.play("blade", at, 1.5, 0.3))


# ------------------------------------------------------------------ 065 Kami Chakuramu
const CAKRAM_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.4);
uniform vec3 c1 : source_color = vec3(0.8);
uniform vec3 c2 : source_color = vec3(1.0);
instance uniform float kur = 1.0;      // katlar sırayla çembere dizilir
instance uniform float kat = 0.0;      // akordeon
instance uniform float ters = 0.0;     // dönüşte ters kenar aydınlanır
varying vec2 q;
varying vec3 wn;
varying float ic;
void vertex() {
	float n = 22.0;
	float d = UV2.x;                      // dilim numarası
	float a0 = d / n * 6.2832;
	float ge = smoothstep(d / n, d / n + 0.10, kur * 1.10);
	vec3 p = VERTEX;                      // dilimin düz hali: x radyal, z çevre, y yükseklik
	p.y += (1.0 - ge) * (1.2 + 0.5 * sin(d * 2.0));
	p.x += (1.0 - ge) * 0.5;
	float a = a0 * (1.0 - kat);
	float dar = 1.0 - 0.93 * kat;
	vec3 w = vec3(p.x, p.y, p.z * dar);
	w.z += (d - n * 0.5) * 0.018 * kat;
	w.y += kat * (mod(d, 2.0) - 0.5) * 0.05;
	w.x -= kat * 0.85;
	mat2 r = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a)));
	w.xz = r * w.xz;
	VERTEX = w * step(0.001, ge) * mix(0.4, 1.0, ge);
	vec3 nn = NORMAL;
	nn.xz = r * nn.xz;
	wn = normalize((MODEL_MATRIX * vec4(nn, 0.0)).xyz);
	q = UV;
	ic = COLOR.r;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float is = dot(normalize(wn) * (FRONT_FACING ? 1.0 : -1.0), normalize(vec3(0.42, 0.80, 0.38))) * 0.5 + 0.5;
	vec3 c = mix(c0, c1, hd_sm(0.36, 0.46, is));
	c = mix(c, c2, hd_sm(0.66, 0.74, is));
	float kn = mix(smoothstep(0.80, 0.95, q.x), smoothstep(0.24, 0.08, q.x), ters);      // gidişte dış, dönüşte iç kenar
	c = mix(c, vec3(1.0, 0.99, 0.95), kn);
	c = mix(c, c0 * 0.6, smoothstep(0.24, 0.08, q.x) * (1.0 - ters) * 0.8 + smoothstep(0.80, 0.95, q.x) * ters * 0.7);
	c = mix(c, c0 * 0.5, hd_sm(0.05, 0.02, min(q.y, 1.0 - q.y)) * 0.7);
	ALBEDO = c;
}
"""


static func _cakram() -> MeshInstance3D:   # ortası boş, çentikli testere halkası; 22 katlı dilim
	var m := _ag("cakram", func(st):
		for d in 22:
			var z := TAU / 22.0 * 0.5
			var L := [[0.62, -z * 0.62, 0.0], [0.62, z * 0.62, 0.035], [0.98, z * 1.0, 0.035], [1.30, -z * 1.55, 0.0], [0.94, -z * 0.95, -0.02]]
			for w in [[0, 1, 2], [0, 2, 4], [4, 2, 3]]:
				var V := []
				for k in w:
					V.append(Vector3(L[k][0], L[k][2], L[k][1]))
				var n: Vector3 = ((V[1] - V[0]) as Vector3).cross(V[2] - V[0]).normalized()
				for k in 3:
					st.set_normal(n)
					st.set_uv(Vector2((V[k].x - 0.62) / 0.68, [0.1, 0.9, 0.9, 0.3, 0.1][w[k]]))
					st.set_uv2(Vector2(d, 0))
					st.set_color(Color(1, 1, 1, 1))
					st.add_vertex(V[k]))
	var n := I.mi(m, I.cached("kgt_cakram_m", func(): return Y._mal(CAKRAM_SH, "kgt_cakram", KAG)))
	n.extra_cull_margin = 3.0
	return n


static func form_kami_chakuramu(pj, c: Node3D, rt: float) -> void:
	var n := _cakram()
	n.set_instance_shader_parameter("kur", 0.0)
	pj.scene_add(n, c.global_position + UP * 2.5)
	n.scale = Vector3.ONE * 1.05
	c.set_meta("pj_ring", n)
	Sfx.play("th_paper", c.global_position, 1.2, 0.7)
	var kc := [c]
	var kn := [n]
	pj.every(rt + 0.05, 1.0 / 60.0, func(i, _k):
		var x = VFX.canli(kn)
		var y = VFX.canli(kc)
		if x != null and y != null and y.has_meta("pj_ring"):
			var f := clampf(i / 60.0 / maxf(0.1, rt), 0.0, 1.0)
			x.set_instance_shader_parameter("kur", f)
			x.global_position = y.global_position + UP * (2.35 + 0.15 * f)
			x.rotation.y += 0.05 + 0.22 * f * f, Callable())
	pj.after(rt + 1.0, func():
		if is_instance_valid(n) and is_instance_valid(c) and c.has_meta("pj_ring") and c.get_meta("pj_ring") == n:
			c.remove_meta("pj_ring")
			n.queue_free())


static func kami_chakuramu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 22.0)
	pj.busy(c, 0.8)
	var n: Node3D = null
	if c.has_meta("pj_ring") and is_instance_valid(c.get_meta("pj_ring")):
		n = c.get_meta("pj_ring")
		c.remove_meta("pj_ring")
	else:
		n = _cakram()
		pj.scene_add(n, c.global_position + UP * 2.5)
		n.scale = Vector3.ONE * 1.05
	n.set_instance_shader_parameter("kur", 1.0)
	var A := {"RightUpperArm": Vector3(-0.35, 0.85, -0.30), "RightLowerArm": Vector3(0.05, 0.95, 0.15)}
	var A2 := {"RightUpperArm": Vector3(-0.15, 0.10, 0.98), "RightLowerArm": Vector3(0.10, -0.10, 0.99)}
	var A3 := {"RightUpperArm": Vector3(-0.35, 0.55, 0.75), "RightLowerArm": Vector3(-0.05, 0.92, 0.38)}
	J.poz(pj, c, 1.25, 0.12, [J.K(0.0, 0.25, -24, -10, A, J.G_L, LG.SHIFT), J.K(0.10, 0.38, 24, 20, A2, J.C_L, LG.STEPIN), J.K(0.40, 0.30, 18, 12, A2, J.C_L, LG.STEPIN), J.K(0.70, 0.16, 0, -6, A3, J.G_L, LG.FIGHT), J.K(0.95, 0.30, -8, 8, A3, J.G_L, LG.FIGHT), J.K(1.25, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var o: Vector3 = c.global_position + UP * 2.5
	n.global_position = o
	var dest: Vector3 = tt.global_position + UP if is_instance_valid(tt) else o + pj.fwd(c, t) * 18.0
	var kc := [c]
	var kn := [n]
	var V := []
	var yz := (dest - o).cross(UP)
	yz = yz.normalized() if yz.length() > 0.05 else Vector3.RIGHT
	var ya := randf() * TAU
	pj.every(1.2, 1.0 / 60.0, func(i, _k):
		var x = VFX.canli(kn)
		var y = VFX.canli(kc)
		if x == null:
			return
		var el: float = i / 60.0
		var p: Vector3
		if el < 0.4:
			var u := el / 0.4
			p = o.lerp(dest, 1.0 - (1.0 - u) * (1.0 - u)) + yz * 0.9 * sin(u * PI)         # hafif kavisli gidiş
		elif el < 0.85:
			var u := (el - 0.4) / 0.45
			var ev: Vector3 = (y.global_position + UP * 1.75) if y != null else o
			p = dest.lerp(ev, u * u) - yz * 1.1 * sin(u * PI)
		else:                                                    # ele varınca akordeon gibi katlanır
			var u := clampf((el - 0.85) / 0.26, 0.0, 1.0)
			p = (y.global_position + UP * 1.75) if y != null else x.global_position
			x.set_instance_shader_parameter("kat", smoothstep(0.0, 0.8, u))
			x.scale = Vector3.ONE * 1.05 * lerpf(1.0, 0.32, u)
		x.set_instance_shader_parameter("ters", smoothstep(0.38, 0.46, el))
		ya += (0.55 if el < 0.4 else -0.55) * (1.0 - smoothstep(0.82, 0.95, el))
		x.global_basis = Basis(yz, 0.30 * (1.0 - smoothstep(0.75, 0.9, el))) * Basis(Vector3.BACK, 0.25) * Basis(UP, ya) * Basis.from_scale(x.scale)
		x.global_position = p
		if i % 4 == 0 and el < 0.9:
			for e in pj.enemies_near(y if y != null else x, p, 1.5):
				if not e in V and pj.live(e):
					V.append(e)
					_kesik(pj, e, (dest - o).normalized())
					e.take_hit(pj.inf(c, "kami_chakuramu", 1.1, {"knock": 6.0, "kind": "heavy", "bleed": 2.0})), func():
		var x = VFX.canli(kn)
		if x != null:
			x.queue_free())
	for q in 2:                                              # kenarın bıraktığı iki ince kesik çizgi
		I.serit(pj, 0.95, 0.10 - 0.04 * q, KAG, func(_u: float) -> Array:
			return _iz(VFX.canli(kn), q))
	Sfx.play("whoosh", c.global_position, 1.1)
	Sfx.play("blade", c.global_position, 1.3, 0.4)


## Halkanın son birkaç yeri (düğümün üstünde tutulur)
static func _iz(x, q: int) -> Array:
	if x == null:
		return []
	var ad := "iz%d" % q
	var L: Array = x.get_meta(ad, [])
	L.append(x.global_position + UP * (0.10 if q == 0 else -0.12))
	if L.size() > 12:
		L.pop_front()
	x.set_meta(ad, L)
	return L if L.size() > 3 and (L[0] as Vector3).distance_to(L[-1]) > 0.3 else []


static func _kesik(pj, e: Node3D, d: Vector3) -> void:   # tek yatık kâğıt kesiği + kopan birkaç yaprak
	var p := e.global_position + UP * I.boy(e) * 0.58
	var sg := d.cross(UP).normalized()
	I.suru(pj, I.kiymik_mesh(), KAG, 2, 0.26, func(i: int, u: float) -> Array:
		var y := (sg + UP * 0.28 * (1.0 if i == 0 else 0.6)).normalized()
		return [Transform3D(Basis(Quaternion(UP, y)) * Basis.from_scale(Vector3(0.55 - 0.2 * i, 1.9 * (1.0 - pow(1.0 - minf(u * 3.0, 1.0), 2.0)), 0.55) * (1.0 - 0.5 * u)), p - UP * 0.10 * i + sg * (u - 0.4) * 0.5), 0.95, 1.0 - smoothstep(0.4, 1.0, u)])
	_dokul(pj, [p, p + UP * 0.1, p + sg * 0.2, p - sg * 0.2], 1.3, 0.10, d * 1.5)
