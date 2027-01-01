class_name KaguyaV2
## Shikotsumyaku kemik dansları (klan 537-546). Kemik kökte kalın ve gölgeli, uçta keskin; kök sabit kalır, uç ileri büyür.
## Oynanış sayıları eskisiyle aynı. Duruşlarda gövde dönüşü ve eğim derece cinsindendir.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const Z = preload("res://scripts/combat/fx/lib/zincir_lib.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const KEM := [Color("927864"), Color("E2D2B4"), Color("FFF5D9")]
const IZ := [Color("B9A588"), Color("F0E4C8"), Color("FFFDF4")]

const SAPLA_R := {"RightUpperArm": Vector3(-0.02, 0.02, 1.0), "RightLowerArm": Vector3(0.02, 0.0, 1.0)}     # dirsek ileri, bilek düz
const KUR_R := {"RightUpperArm": Vector3(-0.42, -0.30, -0.62), "RightLowerArm": Vector3(-0.06, 0.10, 0.99)}
const SAPLA_L := {"LeftUpperArm": Vector3(0.02, 0.02, 1.0), "LeftLowerArm": Vector3(-0.02, 0.0, 1.0)}
const KUR_L := {"LeftUpperArm": Vector3(0.42, -0.30, -0.62), "LeftLowerArm": Vector3(0.06, 0.10, 0.99)}
const DENGE_L := {"LeftUpperArm": Vector3(0.62, -0.35, -0.25), "LeftLowerArm": Vector3(0.75, 0.20, -0.10)}
const SAG_YUK := {"RightUpperArm": Vector3(-0.45, 0.62, -0.10), "RightLowerArm": Vector3(-0.10, 0.90, -0.42)}
const SAG_CAP := {"RightUpperArm": Vector3(0.55, -0.30, 0.70), "RightLowerArm": Vector3(0.72, -0.45, 0.50)}
const SOL_YUK := {"LeftUpperArm": Vector3(0.45, 0.62, -0.10), "LeftLowerArm": Vector3(0.10, 0.90, -0.42)}
const SOL_CAP := {"LeftUpperArm": Vector3(-0.55, -0.30, 0.70), "LeftLowerArm": Vector3(-0.72, -0.45, 0.50)}

const KEMIK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque;
""" + I.RENK + """
instance uniform float cop = 0.0;    // ufalanma
instance uniform float islak = 0.0;  // yeni çıkmış kök: tenden gelen koyuluk
varying vec3 lp;
varying vec3 wn;
varying vec4 vc;
""" + I.GUR + """
void vertex() { lp = (MODEL_MATRIX * vec4(VERTEX, 0.0)).xyz; wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz; vc = COLOR; }
void fragment() {
	vec3 w = normalize(wn) * (FRONT_FACING ? 1.0 : -1.0);
	float is = clamp(w.y * 0.42 + 0.52 + 0.30 * dot(w, normalize(vec3(0.6, 0.0, 0.5))), 0.0, 1.0);
	float n = ivn(lp * 9.0) * 0.6 + ivn(lp * 27.0) * 0.4;
	float t = vc.r * 0.66 + is * 0.42 + (n - 0.5) * 0.12;
	vec3 c = mix(c0 * 0.62, c0, smoothstep(0.10, 0.34, t));
	c = mix(c, c1, smoothstep(0.36, 0.66, t));
	c = mix(c, c2, smoothstep(0.76, 1.02, t));
	c = mix(c, mix(c1, c2 * 1.04, smoothstep(0.25, 0.7, is)), step(0.5, vc.a));   // uzun tek pah
	c = mix(c, vec3(0.42, 0.16, 0.13), islak * smoothstep(0.22, 0.02, vc.r));
	if (cop > 0.001) {
		float k = n * 0.75 + (1.0 - vc.r) * 0.25;
		if (k < cop * 1.1) { discard; }
		c = mix(c, c0 * 0.6, smoothstep(cop * 1.1 + 0.08, cop * 1.1, k));
	}
	ALBEDO = c;
}
"""

## Kemik ormanı: INSTANCE_CUSTOM x çıkış anı, y çökme anı; kök yerde, uç yukarı uzar
const ORMAN_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque;
""" + I.RENK + """
uniform float saat = 0.0;
varying vec3 lp;
varying vec3 wn;
varying vec4 vc;
varying float yh;
varying float kap;
""" + I.GUR + """
void vertex() {
	float e = saat - INSTANCE_CUSTOM.x;
	float g = clamp(e / 0.13, 0.0, 1.0);
	g = 1.0 - pow(1.0 - g, 2.5) + 0.07 * sin(clamp((e - 0.10) / 0.16, 0.0, 1.0) * PI);
	kap = smoothstep(0.0, 0.5, saat - INSTANCE_CUSTOM.y);
	g *= 1.0 - 0.75 * kap * kap;
	yh = VERTEX.y;
	VERTEX.y *= g;
	VERTEX.xz *= mix(0.55, 1.0, smoothstep(0.0, 0.8, g)) * step(0.0001, g);
	lp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
	vc = COLOR;
}
void fragment() {
	vec3 w = normalize(wn) * (FRONT_FACING ? 1.0 : -1.0);
	float is = clamp(w.y * 0.42 + 0.52 + 0.30 * dot(w, normalize(vec3(0.6, 0.0, 0.5))), 0.0, 1.0);
	float n = ivn(lp * 2.2) * 0.55 + ivn(lp * 7.0) * 0.45;
	float t = vc.r * 0.62 + is * 0.44 + (n - 0.5) * 0.20;
	vec3 c = mix(c0 * 0.55, c0, smoothstep(0.10, 0.34, t));
	c = mix(c, c1, smoothstep(0.36, 0.68, t));
	c = mix(c, c2, smoothstep(0.80, 1.05, t));
	c = mix(c, mix(c1, c2 * 1.04, smoothstep(0.25, 0.7, is)), step(0.5, vc.a) * 0.9);
	c = mix(c, c0 * 0.42, smoothstep(0.16, 0.0, yh) * 0.75);   // toprağa giren kök gölgede
	if (n < kap * 1.15) { discard; }
	ALBEDO = c;
}
"""


static func _model(ad: String) -> Mesh:
	return I.cached("kag_" + ad, func():
		var n: Node = (load("res://assets/fx_bl/kaguya/kemik.glb") as PackedScene).instantiate()
		var g: MeshInstance3D = n.find_child(ad, true, false)
		var q: Mesh = g.mesh
		n.free()
		return q)


static func _m() -> ShaderMaterial:
	return I.cached("kagm_kemik", func(): return Y._mal(KEMIK_SH, "kag_kemik", KEM))


static func _k(ad: String) -> MeshInstance3D:
	var n := I.mi(_model(ad), _m())
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	return n


static func _catlak(p: Vector3, pi_ := 1.0, v := 0.9) -> void:   # kısa kuru çatlak + sıyırma
	Sfx.play("th_bone", p, pi_, v)


static func _siyir(p: Vector3, pi_ := 1.3, v := 0.7) -> void:
	Sfx.play("throw_kunai", p, pi_, v)


## Aynı parçadan n tane; fn(i, el) -> Transform3D
static func _dizi(pj, ad: String, n: int, dur: float, fn: Callable) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = _model(ad)
	mm.instance_count = n
	var x := MultiMeshInstance3D.new()
	x.multimesh = mm
	x.material_override = _m()
	x.extra_cull_margin = 40.0
	I.koy(pj, x, Vector3.ZERO)
	var g := func(u: float):
		for i in n:
			mm.set_instance_transform(i, fn.call(i, u * dur))
	g.call(0.0)
	var tw := x.create_tween()
	tw.tween_method(g, 0.0, 1.0, dur)
	tw.tween_callback(x.queue_free)
	return x


static func _yonga(pj, p: Vector3, d: Vector3, n: int, hiz: float, s := 0.16) -> void:   # kopan kemik parçaları: keskin kıymık, birkaç boğum
	var R := []
	for i in n:
		R.append([(d * randf_range(0.3, 1.1) + Vector3(randf_range(-1, 1), randf_range(-0.1, 1.0), randf_range(-1, 1)) * 0.8) * hiz * randf_range(0.5, 1.0), randf() * TAU, randf_range(0.6, 1.3) * s])
	var yer: float = pj.gp(p).y
	_dizi(pj, "diken2", n, 0.9, func(i: int, el: float) -> Transform3D:
		var v: Vector3 = R[i][0]
		var q := p + v * el * 0.6 - UP * 7.0 * el * el
		var yd := q.y < yer + 0.03
		q.y = maxf(q.y, yer + 0.03)
		var ek := Vector3(cos(R[i][1]), 0.4, sin(R[i][1])).normalized()
		var b := Basis(ek, R[i][1] + (el * 11.0 if not yd else 6.0))
		return Transform3D(b * Basis.from_scale(Vector3(0.7, 1.0, 0.7) * maxf(0.001, float(R[i][2]) * (1.0 - smoothstep(0.65, 0.9, el)))), q))


## Bedenden çıkan kemik: ofs/yon karakter eksenlerinde (x sağ, y yukarı, z ileri); kemikle birlikte döner.
## b: [mesh, kemik, ofs, yon, boy, en, gecikme]; ek(el) -> uzama çarpanı
static func _cik(pj, c: Node3D, q: Array, dur: float, ek := Callable(), kap := 0.25) -> MeshInstance3D:
	var n := _k(q[0])
	n.set_instance_shader_parameter("islak", 1.0)
	var f: Vector3 = c.face_dir() if c.has_method("face_dir") else Vector3.FORWARD
	var Bk := Basis(f.cross(UP).normalized(), UP, f)   # sütunlar: sağ, yukarı, ileri
	var yer := [Transform3D.IDENTITY, false]
	var bs: float = pj.body_scale(c)
	var ge: float = q[6]
	J.bagla(pj, c, q[1], n, dur, func(b: Transform3D, el: float) -> Transform3D:
		var g := Transform3D(b.basis.orthonormalized(), b.origin)
		if not yer[1]:   # ilk karede kemiğe göre yer sabitlenir
			var dy: Vector3 = (Bk * (q[3] as Vector3)).normalized()
			var dz := (UP if absf(dy.y) < 0.8 else f)
			yer[0] = g.affine_inverse() * Transform3D(J._yon(dy, dz), g.origin + Bk * (q[2] as Vector3) * bs)
			yer[1] = true
		var u := clampf((el - ge) / 0.10, 0.0, 1.0)
		var ac := 1.0 - pow(1.0 - u, 3.0) + 0.10 * sin(clampf((el - ge - 0.07) / 0.12, 0.0, 1.0) * PI)
		ac *= 1.0 - smoothstep(dur - kap, dur - 0.03, el)
		if ek.is_valid():
			ac *= float(ek.call(el))
		var T: Transform3D = g * (yer[0] as Transform3D)
		return Transform3D(T.basis * Basis.from_scale(Vector3(q[5] * lerpf(0.5, 1.0, minf(1.0, ac)), maxf(0.001, q[4] * ac), q[5] * lerpf(0.5, 1.0, minf(1.0, ac))) * bs), T.origin))
	return n


## Önkol bıçağı: kökü önkolda, uç elden ileri. +Y önkol boyunca, ağız dışa
static func _onkol(pj, c: Node3D, sag: bool, boy_: float, dur: float, ge := 0.0) -> MeshInstance3D:
	var n := _k("bicak")
	n.set_instance_shader_parameter("islak", 1.0)
	var kc := [c]
	var bs: float = pj.body_scale(c)
	J.bagla(pj, c, "RightLowerArm" if sag else "LeftLowerArm", n, dur, func(b: Transform3D, el: float) -> Transform3D:
		var x = VFX.canli(kc)
		var y: Vector3 = b.basis.y.normalized()
		var f: Vector3 = x.face_dir() if x != null else Vector3.FORWARD
		var dis := f.cross(UP) * (1.0 if sag else -1.0)
		var ag := (dis * 0.5 - UP * 0.85)
		ag = (ag - y * ag.dot(y))
		ag = ag.normalized() if ag.length() > 0.05 else dis
		var u := clampf((el - ge) / 0.12, 0.0, 1.0)
		var ac := (1.0 - pow(1.0 - u, 3.0)) * (1.0 - smoothstep(dur - 0.22, dur - 0.03, el))
		return Transform3D(J._yon(y, ag) * Basis.from_scale(Vector3(0.95, maxf(0.001, boy_ * ac), 0.95) * bs), b.origin + y * 0.10 * bs + ag * 0.035 * bs))
	return n


static func _bicak_iz(pj, kc: Array, d: Vector3, r: float, a0: float, a1: float, yat: float, sn: float, h := 1.15) -> void:   # hilal: kalın yay + ince iç çizgi
	var V = LazyFx.g("IntonV2")
	var u := d
	var v := (UP * cos(yat) + d.cross(UP) * sin(yat)).normalized()
	for k in 2:
		V.yay(pj, sn, [0.34, 0.09][k], [KEM, IZ][k], func():
			var q = VFX.canli(kc)
			return (q.global_position if q != null else Vector3.ZERO) + UP * h, u, v, func(t: float):
				var b := lerpf(a0, a1, 1.0 - pow(1.0 - minf(1.0, t * 2.4), 2.0))
				var yn := signf(a1 - a0)
				var ku := b - yn * lerpf(1.7, 0.4, t)
				ku = maxf(a0, ku) if yn > 0.0 else minf(a0, ku)
				return [r - 0.16 * k, minf(ku, b), maxf(ku, b), 1.0 - smoothstep(0.40, 1.0, t)])


static func _on(c: Node3D) -> Vector3:
	return c.face_dir() if c.has_method("face_dir") else Vector3.FORWARD


# ------------------------------------------------------------------ 537 Tsubaki
static func tsubaki_no_mai(pj, c: Node3D, t: Node3D) -> void:
	LazyFx.g("KekkeiFXA")._mark(pj, c, 2.0)
	pj.busy(c, 1.2)
	# kılıç sol omuzdan çekilir, sonra avuçta kalır
	var kc := [c]
	var n := _k("kilic")
	var bs: float = pj.body_scale(c)
	J.bagla(pj, c, "RightHand", n, 1.62, func(b: Transform3D, el: float) -> Transform3D:
		var x = VFX.canli(kc)
		var f: Vector3 = _on(x) if x != null else Vector3.FORWARD
		var ko: Vector3 = b.basis.y.normalized()   # önkol doğrultusu: bilek düz
		var y := ko.lerp(f, 0.55).normalized()
		var ac := 1.0 - smoothstep(1.35, 1.58, el)
		return Transform3D(J._yon(y, UP - y * UP.dot(y)) * Basis.from_scale(Vector3(1.25, 1.15 * maxf(0.001, ac), 1.25) * bs), b.origin + ko * 0.075 * bs))
	_cik(pj, c, ["diken0", "LeftShoulder", Vector3(-0.05, 0.05, 0.02), Vector3(-0.2, 1.0, 0.35), 0.34, 0.30, 0.0], 0.24)
	var K := [J.K(0.0, 0.35, 34, 6, {"RightUpperArm": Vector3(0.62, 0.35, 0.45), "RightLowerArm": Vector3(0.75, 0.62, -0.10)}, DENGE_L, LG.FIGHT)]
	for i in 6:
		var s := 0.2 * (i + 1)
		var h := [0.10, -0.16, 0.22, 0.0, -0.22, 0.12][i] as float
		var sr := {"RightUpperArm": Vector3(-0.02, h, 1.0), "RightLowerArm": Vector3(0.02, h * 0.6, 1.0)}
		if i < 5:
			K.append(J.K(s - 0.07, 0.52, -42, 6, KUR_R, DENGE_L, LG.SHIFT))
		K.append(J.K(s if i < 5 else s, 0.46, 44, 18, sr, DENGE_L, LG.STEPIN if i % 2 == 0 else LG.PIVOT))
		if i < 5:
			K.append(J.K(s + 0.05, 0.46, 46, 18, sr, DENGE_L, LG.STEPIN if i % 2 == 0 else LG.PIVOT))
	K.append(J.K(1.52, 0.2, 0, 0, J.G_R, J.G_L, LG.FIGHT))
	J.poz(pj, c, 1.52, 0.2, K)
	_catlak(c.global_position, 1.2)
	pj.every(1.2, 0.2, func(i, _k_):
		var x: Node3D = VFX.canli(kc)
		if x == null:
			return
		var d: Vector3 = pj.fwd(x, t)
		x.velocity = d * 9.0 + Vector3(0, x.velocity.y, 0)
		var p: Vector3 = x.global_position + UP * 1.1
		var vur := false
		for k in 3:
			var hs = pj.hit(x, p + d * (1.0 + k * 0.9), 0.7, pj.inf(x, "tsubaki_no_mai", 0.3, {"knock": 2.0, "kind": "light", "burn": 1.0}))
			if not hs.is_empty():
				vur = true
		var h := [0.10, -0.16, 0.22, 0.0, -0.22, 0.12][i % 6] as float
		var q := p + UP * (0.12 + h) + d.cross(UP) * (0.12 if i % 2 == 0 else -0.06)
		var V = LazyFx.g("IntonV2")
		V.ciz(pj, q + d * 0.5, q + d * 2.7, 0.13, 0.12, IZ)   # tek düz saplama izi + altındaki ince sıyırma
		V.ciz(pj, q + d * 0.9 - UP * 0.06, q + d * 2.1 - UP * 0.05, 0.18, 0.045, KEM)
		if vur:
			_yonga(pj, q + d * 1.9, d, 3, 4.0, 0.12)
		_siyir(p, 1.3 + 0.06 * (i % 3), 0.9)
		if i % 2 == 0:
			_catlak(p, 1.6, 0.35))


# ------------------------------------------------------------------ 538 Yaemugura
static func yaemugura_no_mai(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 10.0)
	pj.busy(c, 2.0)
	LazyFx.g("KekkeiFXA")._mark(pj, c, 2.2)
	_onkol(pj, c, true, 0.98, 1.95)
	_onkol(pj, c, false, 0.98, 1.95, 0.05)
	pj._jump_at(c, tt, 3.5, 12.0)
	var kc := [c]
	var kt := [tt]
	var acik := {"RightUpperArm": Vector3(-0.85, 0.25, 0.10), "RightLowerArm": Vector3(-0.60, 0.70, 0.35)}
	var acik_l := {"LeftUpperArm": Vector3(0.80, -0.30, 0.10), "LeftLowerArm": Vector3(0.75, -0.50, 0.40)}
	var K := [J.K(0.0, 0.3, 0, 8, KUR_R, KUR_L, LG.HOP), J.K(0.20, 0.35, -38, -6, acik, acik_l, LG.HOP),
		J.K(0.28, 0.55, 30, 22, SAG_CAP, SOL_YUK, LG.STEPIN), J.K(0.36, 0.55, 38, 22, SAG_CAP, SOL_YUK, LG.STEPIN),   # ilk çapraz: bıçaklar ayrı düzlemde (biri alçak, biri yüksek)
		J.K(0.45, 0.62, -44, 26, KUR_R, SOL_CAP, LG.PIVOT_L), J.K(0.56, 0.62, -50, 24, KUR_R, SOL_CAP, LG.PIVOT_L)]     # ikinci kesik: omuz yönü değişir
	for k in 6:
		var s := 0.7 + k * 0.09
		var sag := k % 2 == 0
		K.append(J.K(s - 0.035, 0.52, 10 if sag else -10, 14, KUR_R if sag else SAPLA_R, SAPLA_L if sag else KUR_L, LG.STEPIN))
		K.append(J.K(s, 0.50, 40 if sag else -40, 18, SAPLA_R if sag else KUR_R, KUR_L if sag else SAPLA_L, LG.STEPIN))
	var top_r := {"RightUpperArm": Vector3(0.45, -0.45, 0.70), "RightLowerArm": Vector3(0.60, 0.45, 0.55)}
	var top_l := {"LeftUpperArm": Vector3(-0.45, -0.45, 0.70), "LeftLowerArm": Vector3(-0.60, 0.45, 0.55)}
	var pat_r := {"RightUpperArm": Vector3(-0.92, 0.10, -0.25), "RightLowerArm": Vector3(-0.85, 0.35, -0.20)}
	var pat_l := {"LeftUpperArm": Vector3(0.92, 0.10, -0.25), "LeftLowerArm": Vector3(0.85, 0.35, -0.20)}
	K.append_array([J.K(1.30, 0.80, 0, 44, top_r, top_l, LG.LOW), J.K(1.40, 0.30, 0, -20, pat_r, pat_l, LG.FIGHT), J.K(1.75, 0.34, 0, -16, pat_r, pat_l, LG.FIGHT), J.K(2.05, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	J.poz(pj, c, 2.05, 0.28, K)
	_catlak(c.global_position, 1.1)
	for k in 2:
		pj.after(0.28 + k * 0.17, func():
			if not pj.live(c):
				return
			var d: Vector3 = pj.fwd(c, VFX.canli(kt))
			var at: Vector3 = c.global_position + UP * 1.1 + d * 1.2
			if k == 0:
				_bicak_iz(pj, kc, d, 1.85, 1.5, -1.1, 0.62, 0.26, 1.25)
				_bicak_iz(pj, kc, d, 1.65, -1.3, 1.2, -0.85, 0.26, 0.95)
			else:
				_bicak_iz(pj, kc, d, 2.0, -1.5, 1.4, 1.25, 0.30, 1.05)
			for h in pj.hit(c, at, 2.0, pj.inf(c, "yaemugura_no_mai", 0.5, {"knock": 1.0, "kind": "heavy", "bleed": 2.0, "hitstop": 0.05})):
				if is_instance_valid(h):
					_yonga(pj, h.global_position + UP * 1.1, d, 4, 5.0, 0.13)
			Sfx.play("blade", at, 1.1 + 0.15 * k)
			_catlak(at, 1.5, 0.4))
	for k in 6:
		pj.after(0.7 + k * 0.09, func():
			if not pj.live(c):
				return
			var d: Vector3 = pj.fwd(c, VFX.canli(kt))
			c.velocity = d * 4.0 + Vector3(0, c.velocity.y, 0)
			var at: Vector3 = c.global_position + UP * randf_range(0.8, 1.4) + d * 1.3
			var hs = pj.hit(c, at, 1.4, pj.inf(c, "yaemugura_no_mai", 0.2, {"knock": 8.0 if k == 5 else 0.5, "kind": "light", "bleed": 1.0}))
			var V = LazyFx.g("IntonV2")
			var sd := d.cross(UP) * (0.22 if k % 2 == 0 else -0.22) * (1.0 - k * 0.12)   # izler giderek sıklaşır
			V.ciz(pj, at + sd - d * 0.4, at + sd * 0.6 + d * (1.5 - 0.10 * k), 0.12, 0.085, IZ)
			if not hs.is_empty():
				_yonga(pj, at + d * 0.7, d, 2, 3.0, 0.11)
			_siyir(at, 1.4 + 0.05 * k, 0.8))
	pj.after(1.4, func():
		if not pj.live(c):
			return
		var x = VFX.canli(kt)
		if x != null and pj.live(x):
			var d: Vector3 = pj.fwd(c, x)
			c.global_position = pj.gp(x.global_position + d * 1.5)
			if "facing" in c:
				c.facing = atan2(-d.x, -d.z)   # arkasından hedefe döner
		var o: Vector3 = c.global_position + UP * 1.1
		# bütün beden: her çıkış ayrı boyda; kökler bedende kalır
		var L := [["Chest", Vector3(0.11, 0.05, 0.06), Vector3(0.7, 0.25, 0.75), 1.9], ["Chest", Vector3(-0.11, 0.02, 0.06), Vector3(-0.6, 0.0, 0.9), 2.2], ["Spine", Vector3(0.09, 0.0, 0.08), Vector3(0.45, -0.25, 0.95), 1.7],
			["Spine", Vector3(-0.09, 0.03, 0.08), Vector3(-0.8, -0.2, 0.6), 1.5], ["UpperChest", Vector3(0.0, 0.08, -0.09), Vector3(0.25, 0.9, -0.6), 1.6], ["UpperChest", Vector3(-0.07, 0.05, -0.09), Vector3(-0.6, 0.6, -0.7), 1.9],
			["RightUpperArm", Vector3(0.05, 0.0, 0.0), Vector3(0.75, 0.65, 0.3), 1.5], ["LeftUpperArm", Vector3(-0.05, 0.0, 0.0), Vector3(-0.8, 0.55, 0.2), 1.35], ["RightLowerArm", Vector3(0.03, 0.03, 0.0), Vector3(0.6, 0.35, 0.8), 1.3],
			["LeftLowerArm", Vector3(-0.03, 0.03, 0.0), Vector3(-0.7, 0.3, 0.75), 1.45], ["RightUpperLeg", Vector3(0.07, -0.12, 0.02), Vector3(0.8, -0.1, 0.5), 1.2], ["LeftUpperLeg", Vector3(-0.07, -0.15, 0.02), Vector3(-0.75, -0.15, 0.6), 1.35], ["Hips", Vector3(0.0, 0.0, 0.10), Vector3(0.12, 0.05, 1.0), 2.3]]
		for q in L.size():
			_cik(pj, c, ["diken%d" % (q % 3), L[q][0], L[q][1], L[q][2], L[q][3], 0.62, 0.008 * q], 0.62)
		_yonga(pj, o, Vector3.ZERO, 10, 7.0, 0.15)
		var g: Vector3 = pj.gp(c.global_position)
		for q in 5:
			var a := q * TAU / 5.0 + 0.3
			Y._toz(pj, g + UP * 0.15, 0.7, 0.55, Vector3(cos(a), 0.1, sin(a)) * 1.8, Y.YER, 0.5)
		pj.hit(c, o, 3.0, pj.inf(c, "yaemugura_no_mai", 1.7, {"knock": 12.0, "kind": "heavy", "bleed": 5.0, "hitstop": 0.12}))
		pj.shake(0.6)
		_catlak(o, 0.75, 1.0)
		Sfx.play("hit_heavy", o, 1.0))


# ------------------------------------------------------------------ 539 Genji
static func _dart(s: float, ad := "parmak") -> Node3D:   # -Z ileri giden kemik mermi
	var k := Node3D.new()
	var n := _k(ad)
	k.add_child(n)
	n.basis = Basis(Vector3.RIGHT, -PI * 0.5) * Basis.from_scale(Vector3(0.75, 1.0, 0.75) * s)
	return k


static func genji_no_mai(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 2.1)
	LazyFx.g("KekkeiFXA")._mark(pj, c, 2.2)
	_onkol(pj, c, true, 1.15, 0.80)
	var d0: Vector3 = pj._face(c, tt)
	var kc := [c]
	var kt := [tt]
	var avuc := {"LeftUpperArm": Vector3(0.10, -0.05, 1.0), "LeftLowerArm": Vector3(0.02, 0.06, 1.0)}
	var cek := {"LeftUpperArm": Vector3(0.35, -0.55, 0.40), "LeftLowerArm": Vector3(-0.20, 0.55, 0.80)}
	var K := [J.K(0.0, 0.35, -46, 0, SAG_YUK, cek, LG.SHIFT), J.K(0.09, 0.40, -40, 4, SAG_YUK, cek, LG.SHIFT), J.K(0.17, 0.52, 44, 20, SAG_CAP, cek, LG.PIVOT), J.K(0.32, 0.52, 30, 14, SAG_CAP, cek, LG.PIVOT)]
	for k in 5:
		K.append(J.K(0.42 + k * 0.07, 0.45, -34, 10, KUR_R, avuc, LG.STEPIN))
		K.append(J.K(0.45 + k * 0.07, 0.46, -30, 5, KUR_R, {"LeftUpperArm": Vector3(0.12, 0.0, 0.95), "LeftLowerArm": Vector3(0.0, 0.16, 0.97)}, LG.STEPIN))
	var kap_r := {"RightUpperArm": Vector3(-0.40, -0.60, 0.35), "RightLowerArm": Vector3(0.45, 0.35, 0.70)}
	var kap_l := {"LeftUpperArm": Vector3(0.40, -0.60, 0.35), "LeftLowerArm": Vector3(-0.45, 0.35, 0.70)}
	K.append_array([J.K(0.80, 0.90, 0, 26, J.G_R, J.G_L, LG.LOW), J.K(0.90, 0.10, 0, -8, SAG_YUK, SOL_YUK, LG.HOP), J.K(1.12, 0.55, 0, 40, kap_r, kap_l, LG.HOP), J.K(1.20, 0.40, 0, 66, J.C_R, J.C_L, LG.HOP), J.K(1.50, 0.35, 0, 58, J.C_R, J.C_L, LG.HOP), J.K(1.80, 0.60, 0, 20, J.G_R, J.G_L, LG.LOW), J.K(2.10, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	J.poz(pj, c, 2.10, 0.16, K)   # sırt hedefe döner: kemikler sırttan fırlar
	_catlak(c.global_position, 1.1)
	pj.after(0.16, func():
		if not pj.live(c):
			return
		var at: Vector3 = c.global_position + UP * 1.1 + d0 * 1.2
		_bicak_iz(pj, kc, d0, 2.15, 1.45, -1.35, 0.95, 0.34)
		for h in pj.hit(c, at, 2.1, pj.inf(c, "genji_no_mai", 0.5, {"knock": 6.0, "kind": "heavy", "bleed": 2.0})):
			if is_instance_valid(h):
				_yonga(pj, h.global_position + UP * 1.1, d0, 4, 5.0, 0.13)
		Sfx.play("blade", at, 1.0))
	for k in 5:
		pj.after(0.42 + k * 0.07, func():
			if not pj.live(c):
				return
			var from: Vector3 = pj.hand_pos(c, false) + d0.cross(UP) * (k - 2) * 0.035
			var yn: Vector3 = (pj.aim_at(c, VFX.canli(kt), from) + Vector3(randf_range(-0.05, 0.05), randf_range(-0.03, 0.05), randf_range(-0.05, 0.05))).normalized()
			var n := _dart(0.26)
			pj.shot(c, from, yn, 44.0, n, pj.inf(c, "genji_no_mai", 0.16, {"knock": 0.6, "kind": "light", "bleed": 1.0}), null, false, 1.0, func(pp, _h): _yonga(pj, pp, -yn, 3, 3.0, 0.10))
			_iz_birak(pj, n, from, 0.055, 7)   # her parmağın ayrı beyaz izi
			_siyir(from, 1.5 + 0.05 * k)
			_catlak(from, 1.8, 0.3))
	pj.after(0.85, func():
		if pj.live(c) and c is CharacterBody3D:
			c.velocity = UP * 13.0 - d0 * 2.0
			var g: Vector3 = pj.gp(c.global_position)
			for q in 4:
				Y._toz(pj, g + UP * 0.1, 0.6, 0.5, Vector3(cos(q * 1.6), 0.1, sin(q * 1.6)) * 1.5, Y.YER, 0.5))
	var land := {"p": Vector3.ZERO}
	pj.after(1.2, func():
		if not pj.live(c):
			return
		var x = VFX.canli(kt)
		land["p"] = pj.gp(x.global_position) if x != null and pj.live(x) else pj.gp(c.global_position + d0 * 5.0)
		for q in 7:
			var a := (q - 3) * 0.36
			_cik(pj, c, ["diken%d" % (q % 3), "UpperChest" if q % 2 == 0 else "Spine", Vector3(0.05 * (q - 3) * 0.6, 0.02, -0.10), Vector3(sin(a), cos(a) * 0.8, -0.75), 0.55 + 0.18 * (q % 3), 0.42, 0.01 * q], 0.5)
		var o: Vector3 = c.global_position + UP * 1.3
		for k in 14:
			var q: Vector3 = land["p"] + Vector3(randf_range(-1.3, 1.3), 0.0, randf_range(-1.3, 1.3))
			var dir: Vector3 = (q - o).normalized()
			var n := _dart(1.0, "mermi")
			var pr = pj.shot(c, o, dir, 38.0, n, pj.inf(c, "genji_no_mai", 0.16, {"knock": 0.3, "kind": "light", "bleed": 1.0}), null, true, 0.8)
			pr.radius = 0.5
			if k % 3 == 0:
				_iz_birak(pj, n, o, 0.09, 6)
			pj.after(o.distance_to(q) / 38.0, func(): _saplan(pj, pj.gp(q), dir, randf_range(1.2, 1.8), 1.15 + randf() * 0.3))   # saplanan kemik yığında kalır
		_catlak(o, 0.8, 1.0)
		Sfx.play("throw", o, 0.8))
	pj.after(1.95, func():
		if not pj.live(c):
			return
		var p: Vector3 = land["p"]
		_yonga(pj, p + UP * 0.6, UP * 0.5, 22, 9.0, 0.20)
		for q in 5:
			var a := q * TAU / 5.0
			Y._toz(pj, pj.gp(p) + UP * 0.2, 0.9, 0.6, Vector3(cos(a), 0.2, sin(a)) * 2.0, Y.YER, 0.55)
		pj.hit(c, p + UP * 0.6, 2.8, pj.inf(c, "genji_no_mai", 0.9, {"knock": 9.0, "kind": "heavy", "bleed": 4.0, "hitstop": 0.1}))
		pj.shake(0.5)
		_catlak(p, 0.6, 1.0)
		Sfx.play("hit_heavy", p, 1.2))


static func _iz_birak(pj, n: Node3D, p0: Vector3, en: float, uz: int) -> void:
	var ki := [n]
	var iz := [p0]
	I.serit(pj, 1.0, en, IZ, func(_u: float) -> Array:
		var x = VFX.canli(ki)
		if x != null and x.is_inside_tree():
			iz.append(x.global_position)
		else:
			iz.pop_front()
		if iz.size() > uz:
			iz.pop_front()
		return iz.duplicate() if iz.size() > 2 else [], {"sa": func(_u, s): return s})


static func _saplan(pj, p: Vector3, dir: Vector3, L: float, dur: float) -> void:
	var b := J._yon(-dir, UP) * Basis(UP, randf() * TAU)
	var n := _k("mermi")
	I.koy(pj, n, p + dir * 0.25)
	var tw := n.create_tween()
	tw.tween_method(func(u: float):   # saplanınca kısa titrer
		n.basis = Basis(b.x, 0.10 * sin(u * 34.0) * (1.0 - u)) * b * Basis.from_scale(Vector3(0.55, 1.0, 0.55) * L), 0.0, 1.0, 0.28)
	tw.tween_interval(maxf(0.0, dur - 0.55))
	tw.tween_method(func(v: float): n.set_instance_shader_parameter("cop", v), 0.0, 1.0, 0.3)
	tw.tween_callback(n.queue_free)
	Y._toz(pj, p + UP * 0.05, 0.35, 0.4, UP * 0.6, Y.YER, 0.45)


# ------------------------------------------------------------------ 540 Kazaguruma
static func kazaguruma(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 16.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Üstüne inilecek hedef yok", Color(1, 0.7, 0.5))
		return
	pj.busy(c, 1.3)
	LazyFx.g("KekkeiFXA")._mark(pj, c, 1.6)
	var p0: Vector3 = c.global_position
	_yonga(pj, p0 + UP, UP * 0.5, 6, 4.0, 0.13)
	for q in 3:
		Y._toz(pj, pj.gp(p0) + UP * 0.2, 0.6, 0.5, Vector3(cos(q * 2.1), 0.3, sin(q * 2.1)) * 1.2, Y.YER, 0.5)
	var top: Vector3 = tt.global_position + UP * 7.0
	c.global_position = top
	var kc := [c]
	var kt := [tt]
	var don := [0.0]
	var son := [top]
	var bit := [-1.0]
	# matkap profili: yukarıda uzun ve geniş, aşağı indikçe kısalıp tek uçta toplanan kemikler; gövde ortada açıkta
	const N := 26
	var R := []
	for i in N:
		var s := i / float(N - 1)   # 0 omuz hizası .. 1 ayak ucu
		R.append([s, i * 2.4, randf_range(0.85, 1.12)])
	var t0 := Combat.saat_ms()
	_dizi(pj, "bicak", N, 1.25, func(i: int, el: float) -> Transform3D:
		var x = VFX.canli(kc)
		if x != null and bit[0] < 0.0:
			son[0] = x.global_position
		var s: float = R[i][0]
		var a: float = float(R[i][1]) + don[0]
		var r := Vector3(cos(a), 0, sin(a))
		var tn := Vector3(-sin(a), 0, cos(a))
		var ac := smoothstep(0.02 + 0.10 * s, 0.14 + 0.10 * s, el)
		ac = ac + 0.12 * sin(ac * PI)
		var kap := 0.0 if bit[0] < 0.0 else smoothstep(0.30, 0.55, el - bit[0])
		var k0: Vector3 = son[0] + UP * lerpf(1.35, 0.25, s) + r * lerpf(0.16, 0.07, s)   # kök gövdede
		var uc: Vector3 = son[0] + UP * lerpf(1.05, -1.15, pow(s, 0.85)) + (r * lerpf(1.45, 0.03, pow(s, 0.80)) + tn * lerpf(-0.75, 0.0, s)) * float(R[i][2])   # uç profil üstünde, dönüşe yatık
		var v := uc - k0
		var L := v.length() * ac * (1.0 - kap)
		return Transform3D(J._yon(v / v.length(), tn) * Basis.from_scale(Vector3(1.5, maxf(0.001, L), 1.5)), k0))
	var dik_r := {"RightUpperArm": Vector3(0.20, -0.85, 0.45), "RightLowerArm": Vector3(0.75, 0.30, 0.55)}
	var dik_l := {"LeftUpperArm": Vector3(-0.20, -0.85, 0.45), "LeftLowerArm": Vector3(-0.75, 0.25, 0.60)}
	var ayak := {"RightUpperLeg": Vector3(0.05, -1.0, 0.10), "RightLowerLeg": Vector3(0.05, -1.0, -0.05), "LeftUpperLeg": Vector3(-0.05, -1.0, 0.05), "LeftLowerLeg": Vector3(-0.05, -1.0, -0.12)}
	J.poz(pj, c, 1.25, 0.6, [J.K(0.0, 0.0, 0, 0, dik_r, dik_l, ayak), J.K(0.58, 0.0, 0, 4, dik_r, dik_l, ayak), J.K(0.66, 0.95, 0, 34, dik_r, dik_l, LG.LOW), J.K(0.95, 0.80, 0, 26, dik_r, dik_l, LG.LOW), J.K(1.25, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var hits := {"n": 0, "tick": 0}
	pj.every(0.6, 1.0 / 60.0, func(_i, k):
		var x: Node3D = VFX.canli(kc)
		if x == null or not pj.live(x):
			return
		var y = VFX.canli(kt)
		var base: Vector3 = (y.global_position if y != null and pj.live(y) else top - UP * 7.0)
		var p: Vector3 = top.lerp(base + UP * 0.3, k * k)
		x.global_position = p
		if x is CharacterBody3D:
			x.velocity = Vector3.ZERO
		if "facing" in x:
			x.facing += 0.35 + 0.35 * k
		don[0] -= 0.35 + 0.55 * k
		hits["tick"] += 1
		if hits["tick"] % 5 == 0:   # dönüşün teğetinde kopuk iz yayları: aşağı daralır
			var h := randf()
			var r := lerpf(1.55, 0.25, h)
			var a := randf() * TAU
			LazyFx.g("IntonV2").yay(pj, 0.16, lerpf(0.16, 0.06, h), IZ, func():
				var q = VFX.canli(kc)
				return (q.global_position if q != null else son[0]) + UP * lerpf(1.05, -0.95, h), Vector3.RIGHT, Vector3.FORWARD, func(u: float): return [r, a + u * 2.6, a + u * 2.6 + 1.5, 1.0 - smoothstep(0.3, 1.0, u)])
		if k > 0.55 and int(k * 20.0) > hits["n"]:
			hits["n"] = int(k * 20.0)
			pj.hit(x, p, 2.2, pj.inf(x, "kazaguruma", 0.3, {"knock": 0.0, "kind": "light", "bleed": 1.5, "hitstop": 0.03}))
			_yonga(pj, p, UP * 0.3, 2, 5.0, 0.13)
			_siyir(p, 1.2 + 0.1 * (hits["n"] % 4), 0.6),
	func():
		var x: Node3D = VFX.canli(kc)
		bit[0] = (Combat.saat_ms() - t0) / 1000.0
		if x == null or not pj.live(x):
			return
		var p: Vector3 = pj.gp(x.global_position)
		son[0] = p + UP * 0.75   # uç yere gömülü kalır
		_delik(pj, p, 1.5)
		_yonga(pj, p + UP * 0.5, UP * 0.4, 14, 8.0, 0.18)
		pj.hit(x, p + UP * 0.8, 3.2, pj.inf(x, "kazaguruma", 1.4, {"knock": 12.0, "kind": "heavy", "bleed": 4.0, "hitstop": 0.12}))
		pj.shake(0.8)
		_catlak(p, 0.65, 1.0)
		Sfx.play("hit_heavy", p, 0.9))
	Sfx.play("wind", top, 1.4)
	_catlak(top, 1.0, 0.8)


## Matkabın açtığı yer: burgu yönünde savrulan toprak + birkaç kalkık taş
static func _delik(pj, p: Vector3, r: float) -> void:
	I.leke(pj, p + UP * 0.05, r * 0.8, [Color("1A1212"), Color("2C1D18"), Color("4A3226")], 0.08, 1.6, 0.8)
	for k in 9:
		var a := k * TAU / 9.0 + randf() * 0.3
		var o := Vector3(cos(a), 0, sin(a))
		var v := o * 1.6 + Vector3(sin(a), 0, -cos(a)) * 1.5
		Y._toz(pj, pj.gp(p + o * r * 0.4) + UP * 0.15, 0.8, 0.65, v + UP * 0.6, Y.YER, 0.6)
	Y._tas(pj, p + UP * 0.1, 9, 6.0, 0.15)


# ------------------------------------------------------------------ 541 Keyaki
static func keyaki(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 6.0)
	pj.busy(c, 1.4)
	LazyFx.g("KekkeiFXA")._mark(pj, c, 1.6)
	var d: Vector3 = pj._jump_at(c, tt, 0.0, 9.0)
	var kc := [c]
	var kt := [tt]
	_onkol(pj, c, true, 0.80, 0.56)
	var alt := {"RightUpperArm": Vector3(-0.35, -0.85, -0.25), "RightLowerArm": Vector3(-0.10, -0.95, 0.30)}
	var kal := {"RightUpperArm": Vector3(-0.05, 0.75, 0.62), "RightLowerArm": Vector3(0.02, 0.92, 0.38)}
	var ger := {"RightUpperArm": Vector3(-0.30, 0.85, -0.25), "RightLowerArm": Vector3(-0.05, 0.80, -0.55)}
	var asa := {"RightUpperArm": Vector3(0.0, -0.80, 0.60), "RightLowerArm": Vector3(0.02, -0.90, 0.42)}
	J.poz(pj, c, 1.42, 0.2, [J.K(0.0, 0.70, -30, 30, alt, J.G_L, LG.LOW), J.K(0.12, 1.0, -44, 44, alt, J.G_L, LG.LOW), J.K(0.20, 0.10, 34, -16, kal, J.V_L, LG.PIVOT), J.K(0.34, 0.05, 38, -20, kal, J.V_L, LG.PIVOT),   # yükü bacaklar kaldırır
		J.K(0.50, 0.30, 0, 0, J.G_R, J.G_L, LG.SHIFT), J.K(0.60, 0.35, -36, -14, ger, SOL_YUK, LG.HOP), J.K(0.66, 0.45, 26, 62, asa, J.V_L, LG.HOP), J.K(1.02, 0.45, 26, 60, asa, J.V_L, LG.HOP), J.K(1.42, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	_catlak(c.global_position, 1.1)
	pj.after(0.2, func():
		if not pj.live(c):
			return
		var f: Vector3 = pj.fwd(c, VFX.canli(kt))
		var at: Vector3 = c.global_position + UP * 1.0 + f * 1.2
		_bicak_iz(pj, kc, f, 1.7, -1.25, 1.5, 0.12, 0.30, 1.1)
		var g: Vector3 = pj.gp(c.global_position)
		for q in 4:
			Y._toz(pj, g + UP * 0.1, 0.55, 0.5, Vector3(cos(q * 1.6 + 0.4), 0.1, sin(q * 1.6 + 0.4)) * 1.7, Y.YER, 0.5)
		for h in pj.hit(c, at, 2.0, pj.inf(c, "keyaki", 0.6, {"knock": 0.5, "launch": 13.0, "kind": "heavy", "hitstop": 0.06})):
			if is_instance_valid(h):
				_yonga(pj, h.global_position + UP, UP, 4, 5.0, 0.13)
		Sfx.play("blade", at, 0.9))
	pj.after(0.62, func():
		if not pj.live(c):
			return
		var x = VFX.canli(kt)
		var base: Vector3 = x.global_position if x != null and pj.live(x) else c.global_position + d * 2.0 + UP * 3.0
		_yonga(pj, c.global_position + UP, Vector3.ZERO, 4, 4.0, 0.12)
		c.global_position = base + UP * 2.6 - d * 0.6
		if c is CharacterBody3D:
			c.velocity = UP * 2.0
		_catlak(c.global_position, 0.9, 1.0)
		# koldan aşağı: ortada uzun ana uç, çevresinde farklı boylarda dar demet
		const N := 16
		var R := []
		for i in N:
			var a := i * 2.4
			var r := 0.0 if i == 0 else sqrt(i / float(N)) * 0.95
			R.append([Vector3(cos(a) * r, 0, sin(a) * r), 1.0 if i == 0 else randf_range(0.62, 0.92), randf() * TAU])
		var el_: Callable = J.kon(pj, c, "RightLowerArm", 0.8)
		var hd := base
		_dizi(pj, "diken0", N, 0.72, func(i: int, el: float) -> Transform3D:
			var T: Transform3D = el_.call()
			var y: Vector3 = T.basis.y.normalized()
			var o: Vector3 = T.origin + y * (0.05 + 0.012 * i)
			var v: Vector3 = (hd + (R[i][0] as Vector3) - UP * 0.35) - o
			var u := clampf((el - 0.006 * i) / 0.09, 0.0, 1.0)
			var L := v.length() * float(R[i][1]) * (1.0 - pow(1.0 - u, 2.5)) * (1.0 - smoothstep(0.42 + 0.008 * i, 0.70, el))
			return Transform3D(J._yon(v.normalized(), Vector3(cos(R[i][2]), 0, sin(R[i][2]))) * Basis.from_scale(Vector3(0.62 if i > 0 else 0.95, maxf(0.001, L), 0.62 if i > 0 else 0.95)), o))
		LazyFx.g("IntonV2").ciz(pj, base + UP * 3.2, base - UP * 0.4, 0.16, 0.20, IZ)
		_yonga(pj, base + UP * 0.8, -UP * 0.3, 12, 7.0, 0.16)
		pj.hit(c, base + UP * 0.8, 2.6, pj.inf(c, "keyaki", 2.3, {"knock": 6.0, "launch": -14.0, "kind": "heavy", "bleed": 6.0, "hitstop": 0.14}))
		var g: Vector3 = pj.gp(base)
		pj.after(0.12, func():
			Y._tas(pj, g + UP * 0.1, 7, 5.0, 0.14)
			for q in 5:
				Y._toz(pj, g + UP * 0.15, 0.8, 0.6, Vector3(cos(q * 1.26), 0.15, sin(q * 1.26)) * 2.0, Y.YER, 0.55))
		pj.shake(0.7)
		Sfx.play("hit_heavy", c.global_position, 1.0))


# ------------------------------------------------------------------ 542 Tessenka: Hana
static func tessenka_no_mai_hana(pj, c: Node3D, t: Node3D) -> void:
	LazyFx.g("KekkeiFXA")._mark(pj, c, 2.0)
	pj.busy(c, 1.2)
	pj._jugo_piston(c, 1.2, 1.5)
	var kc := [c]
	var hiz := [0.0, 0.0]
	const L := 2.55
	var ts := 1.62
	# altı burgulu yaprak: bilekten başlayıp sırayla üst üste kapanır; hepsi aynı uçta birleşir. İçte düz taşıyıcı döner değil
	for k in 7:
		var n := _k("oz" if k == 0 else "yaprak")
		J.bagla(pj, c, "RightLowerArm", n, ts, func(b: Transform3D, el: float) -> Transform3D:
			var x = VFX.canli(kc)
			var f: Vector3 = _on(x) if x != null else Vector3.FORWARD
			var y: Vector3 = b.basis.y.normalized().lerp(f, smoothstep(0.30, 0.48, el) * 0.9).normalized()
			if k == 1:
				hiz[1] = minf(1.0, float(hiz[1]) + 0.02) if el > 0.36 else 0.0
				hiz[0] += 0.62 * float(hiz[1]) * (1.0 - smoothstep(1.05, 1.45, el))
			var ge := 0.02 if k == 0 else 0.06 + k * 0.05
			var u := clampf((el - ge) / 0.20, 0.0, 1.0)
			var ac := (1.0 - pow(1.0 - u, 3.0)) * (1.0 - smoothstep(1.36 + 0.02 * k, 1.60, el))
			var ay := (1.0 - u) * 0.9 + 0.25 * smoothstep(1.30, 1.55, el)   # kapanmadan önce yaprak açık durur, sonda gevşer
			var B := J._yon(y, UP) * Basis(UP, 0.0 if k == 0 else k * TAU / 6.0 + hiz[0] + ay)
			var e := 1.0 + ay * 0.5
			return Transform3D(B * Basis.from_scale(Vector3(1.75 * e, L, 1.75 * e) * maxf(0.001, ac)), b.origin - y * 0.10))
		if k > 0:
			pj.after(0.06 + k * 0.05, func():
				if is_instance_valid(c):
					_catlak(c.global_position, 0.75 + 0.07 * k, 0.6))
	var tut := {"LeftUpperArm": Vector3(-0.35, -0.40, 0.75), "LeftLowerArm": Vector3(-0.85, 0.05, 0.40)}
	J.poz(pj, c, 1.62, 0.55, [J.K(0.0, 0.3, 0, 5, J.G_R, J.G_L, LG.FIGHT), J.K(0.24, 0.70, -50, 8, KUR_R, tut, LG.SHIFT), J.K(0.46, 0.78, -56, 10, KUR_R, tut, LG.SHIFT), J.K(0.56, 0.50, 46, 30, SAPLA_R, DENGE_L, LG.STEPIN), J.K(0.95, 0.52, 48, 32, SAPLA_R, DENGE_L, LG.STEPIN), J.K(1.25, 0.55, 36, 18, SAPLA_R, DENGE_L, LG.STEPIN), J.K(1.62, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	pj.after(0.5, func():
		if not is_instance_valid(c):
			return
		var hits := []
		var sa := {"n": 0}
		Jutsu._dash(c, t, 0.35, 34.0, func(pt):
			var fd: Vector3 = c.face_dir()
			var bound_mul := 1.0
			for e2 in pj.enemies_near(c, pt + fd * 1.5, 1.8):
				if e2.has_method("has_status") and e2.has_status("bind"):
					bound_mul = 1.6
			for h in pj.hit(c, pt + fd * 1.5, 1.8, pj.inf(c, "tessenka_no_mai_hana", 1.7 * bound_mul, {"knock": 16.0, "launch": 3.0, "kind": "heavy", "pierce_guard": true, "hitstop": 0.1}), hits):
				hits.append(h)
				var q: Vector3 = h.global_position + UP
				_yonga(pj, q, fd, 9, 7.0, 0.18)
				_catlak(q, 0.7, 1.0)
				Sfx.play("hit_heavy", q, 0.8)
				for k in 3:   # burgu yönünde yırtılan üç kopuk yay
					LazyFx.g("IntonV2").yay(pj, 0.28, 0.16 - 0.03 * k, IZ, func(): return q + fd * 0.25 * k, fd.cross(UP).normalized(), UP, func(u: float): return [lerpf(0.35, 0.95 + 0.25 * k, 1.0 - pow(1.0 - u, 2.0)), k * 2.1 + u * 2.0, k * 2.1 + u * 2.0 + 1.3, 1.0 - smoothstep(0.3, 1.0, u)])
			sa["n"] += 1
			if sa["n"] % 3 == 1:
				var a: float = sa["n"] * 0.9
				var off := fd.cross(UP) * cos(a) * 0.55 + UP * sin(a) * 0.55
				LazyFx.g("IntonV2").ciz(pj, pt + off + UP * 0.2 + fd * 1.0, pt + off + UP * 0.2 - fd * 1.3, 0.18, 0.07, IZ)
				Y._toz(pj, pj.gp(c.global_position) + UP * 0.15, 0.6, 0.5, -fd * 2.0 + UP * 0.4, Y.YER, 0.5)))
	Sfx.play("whoosh", c.global_position, 0.6)


# ------------------------------------------------------------------ 543 Tessenka: Tsuru
static func tessenka_no_mai_tsuru(pj, c: Node3D, t: Node3D) -> void:
	LazyFx.g("KekkeiFXA")._mark(pj, c, 2.0)
	var tt = pj.tg(c, t, 16.0)
	if tt == null:
		return
	var kc := [c]
	var kt := [tt]
	var son := [tt.global_position]
	var bs: float = pj.body_scale(tt)
	var ense := {"RightUpperArm": Vector3(-0.35, 0.78, -0.20), "RightLowerArm": Vector3(0.55, 0.10, -0.80)}   # omurgayı enseden çeker
	var sav := {"RightUpperArm": Vector3(-0.15, 0.35, 0.90), "RightLowerArm": Vector3(0.0, 0.10, 1.0)}
	var cek := {"RightUpperArm": Vector3(-0.35, -0.55, 0.20), "RightLowerArm": Vector3(0.10, 0.10, 0.98)}
	J.poz(pj, c, 1.75, 0.24, [J.K(0.0, 0.35, -26, 10, ense, J.G_L, LG.SHIFT), J.K(0.12, 0.45, -44, -8, SAG_YUK, J.V_L, LG.SHIFT), J.K(0.24, 0.45, 40, 26, sav, DENGE_L, LG.STEPIN), J.K(0.50, 0.42, 34, 20, sav, DENGE_L, LG.STEPIN),
		J.K(0.68, 0.72, -34, -16, cek, DENGE_L, LG.SHIFT), J.K(1.15, 0.78, -46, -22, cek, DENGE_L, LG.SHIFT), J.K(1.55, 0.70, -40, -14, cek, DENGE_L, LG.SHIFT), J.K(1.75, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var el_: Callable = J.kon(pj, c, "RightHand", 2.0)
	var a0 := [0.0]
	Z.zincir(pj, 1.95, func(e: float) -> Array:
		var x = VFX.canli(kt)
		if x != null:
			son[0] = x.global_position
		var A: Vector3 = (el_.call() as Transform3D).origin
		var T: Vector3 = son[0]
		var d := (T - A) * Vector3(1, 0, 1)
		var uz := d.length()
		d = d / uz if uz > 0.05 else Vector3.FORWARD
		var sd := d.cross(UP)
		if e < 0.2:
			a0[0] = atan2(-d.z, -d.x)
		var g := smoothstep(0.10, 0.34, e)
		var r := lerpf(1.1, 0.30, g) * bs
		var B := T + Vector3(cos(a0[0]), 0, sin(a0[0])) * r + UP * 0.55 * bs
		var dal := (1.0 - smoothstep(0.35, 0.62, e))   # savruluşta S kıvrımı, çekişte gerilir
		var P := []
		for i in 22:
			var u := i / 21.0
			P.append(A.lerp(B, u) + UP * sin(u * PI) * (1.15 * dal + 0.10) + sd * sin(u * TAU + 0.6) * (0.55 * dal * uz * 0.18 + 0.03) - UP * 0.18 * sin(u * PI) * (1.0 - dal))
		for i in range(1, 30):
			var u := i / 29.0
			var a: float = a0[0] + u * TAU * 1.9
			P.append(T + Vector3(cos(a), 0, sin(a)) * r * (1.0 + 0.05 * sin(u * 9.0)) + UP * (0.55 + 0.75 * u) * bs)
		return P, {"olc": 0.30, "maks": 90, "bag": kt, "mesh": _model("omur"), "ucmesh": _model("diken1"), "adim": 0.80, "tekdon": 0.0, "mal": _m(), "uz": func(e): return clampf(e / 0.24, 0.0, 1.0) * (1.0 - smoothstep(1.66, 1.92, e)),
		"ger": func(e): return smoothstep(0.35, 0.60, e), "isi": func(_e, _s): return 0.0, "coz": func(_e): return 0.0})
	_catlak(c.global_position, 0.9, 1.0)
	for k in 5:
		pj.after(0.05 + 0.045 * k, func():
			if is_instance_valid(c):
				_catlak(c.global_position, 1.3 + 0.1 * k, 0.35))
	pj.st(tt, "bind", 1.6)
	pj.every(1.6, 1.0 / 30.0, func(_i, k):
		var x: Node3D = VFX.canli(kc)
		var y = VFX.canli(kt)
		if x == null:
			return
		if k > 0.35 and y != null and pj.live(y):   # çek
			var v: Vector3 = x.global_position - y.global_position
			v.y = 0
			if v.length() > 1.6:
				y.global_position = pj.gp(y.global_position + v.normalized() * 0.5)
				if _i % 5 == 0:
					Y._toz(pj, y.global_position + UP * 0.1, 0.5, 0.45, -v.normalized() * 1.0 + UP * 0.3, Y.YER, 0.5), func():
		var y = VFX.canli(kt)
		if y != null and pj.live(y) and is_instance_valid(c):
			pj.hit(c, y.global_position + UP, 1.2, pj.inf(c, "tessenka_no_mai_tsuru", 1.2, {"knock": 4.0, "kind": "heavy"}))
			pj.st(y, "bind", 1.5)
			_yonga(pj, y.global_position + UP, Vector3.ZERO, 7, 5.0, 0.15)
			_catlak(y.global_position, 0.7, 1.0))
	Sfx.play("whoosh", c.global_position, 1.1)


# ------------------------------------------------------------------ 544 Karamatsu
static func karamatsu_no_mai(pj, c: Node3D, _t: Node3D) -> void:
	LazyFx.g("KekkeiFXA")._mark(pj, c, 6.0)
	# omuz, kaburga, önkol, sırt, uyluk; el ve yüz çevresi boş
	var L := [["RightShoulder", Vector3(0.10, 0.06, 0.0), Vector3(0.75, 0.85, 0.10), 0.52], ["RightUpperArm", Vector3(0.05, -0.02, 0.0), Vector3(0.95, 0.25, -0.35), 0.44], ["RightUpperArm", Vector3(0.04, -0.12, -0.02), Vector3(0.85, -0.10, 0.45), 0.34],
		["LeftShoulder", Vector3(-0.10, 0.06, 0.0), Vector3(-0.70, 0.90, -0.15), 0.48], ["LeftUpperArm", Vector3(-0.05, -0.03, 0.0), Vector3(-1.0, 0.10, 0.30), 0.40], ["LeftUpperArm", Vector3(-0.04, -0.13, -0.02), Vector3(-0.80, 0.30, -0.55), 0.36],
		["Chest", Vector3(0.13, 0.02, 0.05), Vector3(0.75, -0.05, 0.70), 0.42], ["Chest", Vector3(-0.13, -0.02, 0.05), Vector3(-0.65, 0.10, 0.80), 0.46], ["Spine", Vector3(0.12, 0.0, 0.06), Vector3(0.90, -0.25, 0.45), 0.34], ["Spine", Vector3(-0.12, 0.03, 0.04), Vector3(-0.95, -0.15, 0.30), 0.38], ["Spine", Vector3(0.03, 0.02, 0.11), Vector3(0.15, -0.10, 1.0), 0.36],
		["UpperChest", Vector3(0.05, 0.05, -0.10), Vector3(0.35, 0.55, -0.85), 0.62], ["UpperChest", Vector3(-0.07, 0.0, -0.10), Vector3(-0.55, 0.30, -0.85), 0.54], ["Chest", Vector3(0.0, -0.03, -0.11), Vector3(0.05, 0.05, -1.0), 0.50], ["Spine", Vector3(0.05, 0.0, -0.10), Vector3(0.45, -0.25, -0.90), 0.40],
		["RightLowerArm", Vector3(0.03, -0.04, -0.02), Vector3(0.75, 0.15, -0.65), 0.38], ["RightLowerArm", Vector3(0.03, -0.12, 0.0), Vector3(0.90, -0.05, 0.10), 0.27], ["LeftLowerArm", Vector3(-0.03, -0.04, -0.02), Vector3(-0.70, 0.20, -0.70), 0.35], ["LeftLowerArm", Vector3(-0.03, -0.12, 0.0), Vector3(-0.95, 0.05, 0.05), 0.29],
		["RightUpperLeg", Vector3(0.08, -0.12, 0.0), Vector3(0.95, 0.15, 0.10), 0.36], ["LeftUpperLeg", Vector3(-0.08, -0.16, 0.0), Vector3(-0.95, 0.10, 0.25), 0.33], ["RightLowerLeg", Vector3(0.04, -0.08, 0.02), Vector3(0.45, 0.10, 0.85), 0.28], ["LeftLowerLeg", Vector3(-0.04, -0.06, 0.02), Vector3(-0.35, 0.15, 0.90), 0.30]]
	const DUR := 5.0
	var kc := [c]
	var ger_r := {"RightUpperArm": Vector3(-0.62, -0.72, 0.10), "RightLowerArm": Vector3(-0.30, -0.80, 0.45)}
	var ger_l := {"LeftUpperArm": Vector3(0.62, -0.72, 0.10), "LeftLowerArm": Vector3(0.30, -0.80, 0.45)}
	J.poz(pj, c, 0.75, 0.2, [J.K(0.0, 0.25, 0, 6, J.G_R, J.G_L, LG.FIGHT), J.K(0.12, 0.60, 0, 24, J.C_R, J.C_L, LG.SHIFT), J.K(0.24, 0.35, 0, -12, ger_r, ger_l, LG.FIGHT), J.K(0.50, 0.35, 0, -8, ger_r, ger_l, LG.FIGHT), J.K(0.75, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var f0 := _on(c)
	pj.after(0.10, func():
		if not is_instance_valid(c):
			return
		for i in L.size():
			var q: Array = L[i]
			var yd: Vector3 = (f0.cross(UP) * (q[2] as Vector3).x + UP * (q[2] as Vector3).y + f0 * (q[2] as Vector3).z).normalized()   # bakış sabitken yönü
			_cik(pj, c, ["diken%d" % (i % 3), q[0], q[1], q[2], q[3], 0.36, 0.012 * i], DUR, func(el: float) -> float:
				var x = VFX.canli(kc)
				if x == null or not x.has_meta("karamatsu_vur"):
					return 1.0
				var v: Array = x.get_meta("karamatsu_vur")   # [an ms, geldiği yön]
				var g: float = (Combat.saat_ms() - int(v[0])) / 1000.0
				if g < 0.0 or g > 0.7:
					return 1.0
				var taraf := smoothstep(0.1, 0.8, yd.rotated(UP, _on(x).signed_angle_to(f0, UP) * -1.0).dot(v[1]))   # yalnız vurulan tarafın uçları titrer
				return 1.0 + 0.16 * taraf * sin(g * 85.0 + i) * exp(-g * 6.0) + 0.0 * el, 0.4)
		var g: Vector3 = pj.gp(c.global_position)
		for q in 4:
			Y._toz(pj, g + UP * 0.1, 0.5, 0.5, Vector3(cos(q * 1.6), 0.1, sin(q * 1.6)) * 1.3, Y.YER, 0.45)
		_yonga(pj, c.global_position + UP * 1.1, Vector3.ZERO, 6, 4.0, 0.11)
		_catlak(c.global_position, 0.8, 1.0))
	if c is Player:
		Buffs.add("karamatsu", 5.0, {"_name": "Karamatsu no Mai", "_desc": "yakın dövüşle vuran kemiklere saplanır"})
	elif c.has_method("add_buff"):
		c.add_buff("karamatsu", 5.0, {})
	Sfx.play("hit_heavy", c.global_position, 1.1)
	_catlak(c.global_position, 1.3, 0.7)


# ------------------------------------------------------------------ 545 Sawarabi
static func sawarabi_no_mai(pj, c: Node3D, t: Node3D) -> void:
	LazyFx.g("KekkeiFXA")._mark(pj, c, 3.0)
	var center: Vector3 = pj.gp(Jutsu._aim_ground(c, t, 10.0, 25.0))
	pj.busy(c, 0.8)
	var yer_r := {"RightUpperArm": Vector3(-0.15, -0.70, 0.65), "RightLowerArm": Vector3(0.0, -0.95, 0.30)}
	var yer_l := {"LeftUpperArm": Vector3(0.15, -0.70, 0.65), "LeftLowerArm": Vector3(0.0, -0.95, 0.30)}
	J.poz(pj, c, 1.30, 0.2, [J.K(0.0, 0.3, 0, 10, SAG_YUK, SOL_YUK, LG.FIGHT), J.K(0.16, 1.05, 0, 58, yer_r, yer_l, LG.LOW), J.K(0.85, 1.05, 0, 54, yer_r, yer_l, LG.LOW), J.K(1.30, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	const DUR := 10.0
	var n := 120
	var kam := (c.global_position - center) * Vector3(1, 0, 1)
	kam = kam.normalized() if kam.length() > 0.1 else Vector3.BACK
	var M := [[], [], []]   # her gövde türünün [yer, taban, çıkış, çöküş] listesi
	var KAT := []
	for k in n:
		var ring := sqrt(float(k) / n)
		var a := k * 2.4
		var p := center + Vector3(cos(a), 0, sin(a)) * ring * 18.0
		var h := randf_range(3.5, 9.0) * (1.25 - ring * 0.4)
		var on_ := (p - center).dot(kam) / 18.0   # +1 kullanıcıya yakın yüz
		var tur := 0 if on_ > 0.15 or k % 5 == 0 else (1 if k % 3 != 0 else 2)
		if tur == 0:
			h *= 0.72
		var ge := ring * 0.8
		var E := [Vector2(randf_range(-0.30, 0.30), randf_range(-0.30, 0.30)), randf() * TAU]
		var ana := _dik_b(E[0], E[1], h, h * (0.62 if tur == 0 else 0.80))
		KAT.append([p, ana, ge])
		M[tur].append([p, ana, ge, DUR + randf() * 0.35])
		# küme: ana gövdenin dibine sokulan iki üç küçük sivri; kümelerin arası boş kalır
		for q in 2 + k % 2:
			var b := a + q * 2.3 + randf()
			var ho := h * randf_range(0.22, 0.48)
			var of := Vector3(cos(b), 0, sin(b)) * (0.55 + 0.05 * h)
			M[1 if q == 0 else 2 * (q % 2)].append([p + of, _dik_b(Vector2(of.z, -of.x) * 0.45, randf() * TAU, ho, ho * 0.85), ge + 0.05 + 0.04 * q, DUR + randf() * 0.35])
		pj.after(ge, func():
			var vs: Array = pj.enemies_near(c, p, 1.6)
			for e in vs:
				pj.hit(c, e.global_position + UP, 1.2, pj.inf(c, "sawarabi_no_mai", 0.7, {"knock": 2.0, "launch": 6.0, "kind": "heavy"}))
				pj.st(e, "bind", 2.0)
			if k % 4 == 0:
				var g: Vector3 = pj.gp(p)
				for i in 2:
					Y._toz(pj, g + UP * 0.25, 1.3, 0.8, Vector3(cos(a + i * 2.0), 0.7, sin(a + i * 2.0)) * 1.6, Y.YER, 0.6)
			if k % 9 == 0:
				Y._tas(pj, pj.gp(p) + UP * 0.1, 3, 6.0, 0.22)
			if k % 12 == 0:
				_catlak(p, 0.6 + 0.05 * (k % 5), 0.8))
	for i in 3:
		_orman(pj, M[i], "orman%d" % i, DUR + 1.0)
	_govde_kati(pj, KAT, DUR)
	pj.after(0.2, func():
		pj.shake(1.0)
		Sfx.play("earth", center, 0.6))
	# kanon: lanet mührü II'deyken Kimimaro kemik ormanıyla birleşir, hedefin kör noktasındaki kemikten çıkıp bitirir
	var j2: bool = Buffs.has("juin2") if c is Player else (c.get("buffs") != null and c.buffs.has("juin2"))
	var tt = pj.tg(c, t, 30.0)
	if j2 and tt:
		var kt := [tt]
		pj.after(1.3, func():
			var x = VFX.canli(kt)
			if x == null or not (pj.live(c) and pj.live(x)):
				return
			var back: Vector3 = -x.face_dir() if x.has_method("face_dir") else Vector3.BACK
			_yonga(pj, c.global_position + UP, UP * 0.4, 8, 5.0, 0.15)
			c.global_position = pj.gp(x.global_position + back * 1.4)
			_dogur(pj, c.global_position + back * 0.35, back)
			if c is Player:
				c.combat.face_to(x)
			_onkol(pj, c, true, 1.1, 0.75)
			J.poz(pj, c, 0.80, 0.1, [J.K(0.0, 0.45, -48, 10, KUR_R, J.G_L, LG.SHIFT), J.K(0.08, 0.45, 46, 24, SAPLA_R, DENGE_L, LG.STEPIN), J.K(0.45, 0.45, 44, 22, SAPLA_R, DENGE_L, LG.STEPIN), J.K(0.80, 0.15, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
			Combat.popup_text(x.global_position + UP * 2.5, "Kemikten çıktı!", Color(0.97, 0.95, 0.88))
			pj.hit(c, x.global_position + UP, 1.3, pj.inf(c, "sawarabi_no_mai", 1.4, {"knock": 14.0, "launch": 3.0, "kind": "heavy", "pierce_guard": true}))
			_catlak(x.global_position, 0.8, 1.0))


static func _dik_b(e: Vector2, don: float, h: float, en: float) -> Basis:
	return Basis(Vector3.RIGHT, e.x) * Basis(Vector3.BACK, e.y) * Basis(UP, don) * Basis.from_scale(Vector3(en, h, en))


static func _orman(pj, L: Array, ad: String, dur: float) -> void:
	if L.is_empty():
		return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = _model(ad)
	mm.instance_count = L.size()
	var o: Vector3 = L[0][0]
	for i in L.size():
		var p: Vector3 = pj.gp(L[i][0]) - UP * 0.15
		mm.set_instance_transform(i, Transform3D(L[i][1], p - o))
		mm.set_instance_custom_data(i, Color(L[i][2], L[i][3], 0, 0))
	var x := MultiMeshInstance3D.new()
	x.multimesh = mm
	var m := (I.cached("kagm_orman", func(): return Y._mal(ORMAN_SH, "kag_orman", KEM)) as ShaderMaterial).duplicate() as ShaderMaterial
	x.material_override = m
	x.extra_cull_margin = 20.0
	I.koy(pj, x, o)
	var tw := x.create_tween()
	tw.tween_method(func(v: float): m.set_shader_parameter("saat", v), 0.0, dur, dur)
	tw.tween_callback(x.queue_free)


## Kemik gövdeleri katıdır: her biri kendi eğik konisi kadar çarpışır, çıktığı an eklenir
static func _govde_kati(pj, L: Array, dur: float) -> void:
	var sb := StaticBody3D.new()
	I.koy(pj, sb, L[0][0])
	var ks := [sb]
	for q in L:
		pj.after(float(q[2]) + 0.05, func():
			var s = VFX.canli(ks)
			if s == null:
				return
			var pts := PackedVector3Array()
			for i in 6:
				pts.append(Vector3(cos(TAU * i / 6.0) * 0.15, 0.0, sin(TAU * i / 6.0) * 0.15))
				pts.append(Vector3(cos(TAU * i / 6.0) * 0.07, 0.45, sin(TAU * i / 6.0) * 0.07))
			pts.append(Vector3(0.0, 0.92, 0.0))
			for i in pts.size():
				pts[i] = (q[1] as Basis) * pts[i]
			var sh := ConvexPolygonShape3D.new()
			sh.points = pts
			var cs := CollisionShape3D.new()
			cs.shape = sh
			s.add_child(cs)
			cs.global_position = pj.gp(q[0]) - UP * 0.15)
	pj.free_after(dur + 0.3, sb)


## Kullanıcının içinden çıktığı kemik: gövde yarılır, iki parçası yana yatar
static func _dogur(pj, p: Vector3, back: Vector3) -> void:
	var sd := back.cross(UP)
	_dizi(pj, "orman1", 3, 1.3, func(i: int, el: float) -> Transform3D:
		var yn := [sd, -sd, back][i] as Vector3
		var u := smoothstep(0.0, 0.10, el)
		var ay := smoothstep(0.02, 0.28, el) * (0.55 if i < 2 else 0.30)
		var y := (UP + yn * ay).normalized()
		var L := [3.0, 2.7, 3.6][i] as float
		return Transform3D(J._yon(y, back) * Basis.from_scale(Vector3(3.4, maxf(0.001, L * u * (1.0 - smoothstep(0.95, 1.28, el))), 3.4)), pj.gp(p) + yn * 0.28 - UP * 0.1))


# ------------------------------------------------------------------ 546 Yanagi
static func yanagi_no_mai(pj, c: Node3D, _t: Node3D) -> void:
	const ID := "yanagi_no_mai"
	pj.busy(c, 0.9)
	LazyFx.g("KekkeiFXA")._mark(pj, c, 1.2)
	var kc := [c]
	const DUR := 0.98
	# dirsek ve diz bıçakları dönüşün teğetine yatar: her yön değişiminde biri öne uzar, öbürü bedene çekilir
	var B := [["RightLowerArm", 0.02, 0.85, 0], ["LeftLowerArm", 0.02, 0.85, 1], ["RightLowerLeg", 0.0, 0.62, 1], ["LeftLowerLeg", 0.0, 0.62, 0]]
	for q in B:
		var n := _k("bicak")
		n.set_instance_shader_parameter("islak", 1.0)
		var sag := String(q[0]).begins_with("Right")
		var kol := String(q[0]).ends_with("Arm")
		J.bagla(pj, c, q[0], n, DUR, func(b: Transform3D, el: float) -> Transform3D:
			var x = VFX.canli(kc)
			var m: Vector3 = x.global_position if x != null else b.origin
			var r := (b.origin - m) * Vector3(1, 0, 1)
			r = r.normalized() if r.length() > 0.02 else Vector3.RIGHT
			var tur := 0 if el < 0.32 else (1 if el < 0.52 else 2)
			var yn := 1.0 if tur != 1 else -1.0
			var tn := UP.cross(r) * yn
			var y: Vector3 = b.basis.y.normalized()
			var v := (tn * -0.80 + r * 0.55 + (y * 0.25 if kol else UP * 0.15)).normalized()   # bıçak hareketin ardından teğete yatar
			var one: bool = (tur + int(q[3])) % 2 == 0
			var hed := 1.0 if one else 0.42
			var gec := [0.08, 0.32, 0.52][tur] as float
			var on_once := 1.0 if (tur + 1 + int(q[3])) % 2 == 0 else 0.42
			var k := lerpf(on_once if tur > 0 else 0.0, hed, smoothstep(gec, gec + 0.09, el))
			k *= 1.0 - smoothstep(DUR - 0.2, DUR - 0.03, el)
			return Transform3D(J._yon(v, tn) * Basis.from_scale(Vector3(0.95, maxf(0.001, float(q[2]) * k), 0.95)), b.origin + r * 0.03 + (y * 0.02 if kol else Vector3.ZERO) + (UP * 0.02 if sag else Vector3.ZERO)))
	for q in 5:   # sırt uçları geride kalır
		var a := (q - 2) * 0.5
		_cik(pj, c, ["diken%d" % (q % 3), "UpperChest" if q % 2 == 0 else "Chest", Vector3(0.05 * (q - 2), 0.03, -0.10), Vector3(sin(a) * 0.7, 0.55 + 0.25 * cos(a), -0.85), 0.48 + 0.10 * (q % 2), 0.36, 0.05 + 0.015 * q], DUR)
	var ya := {"RightUpperArm": Vector3(-0.90, 0.10, 0.15), "RightLowerArm": Vector3(-0.40, 0.25, 0.85)}
	var yb := {"LeftUpperArm": Vector3(0.90, 0.0, 0.15), "LeftLowerArm": Vector3(0.40, 0.10, 0.85)}
	var ka := {"RightUpperArm": Vector3(0.25, -0.40, 0.85), "RightLowerArm": Vector3(0.90, 0.20, 0.30)}
	var kb := {"LeftUpperArm": Vector3(-0.25, -0.40, 0.85), "LeftLowerArm": Vector3(-0.90, 0.20, 0.30)}
	J.poz(pj, c, DUR + 0.12, 0.15, [J.K(0.0, 0.4, 0, 6, J.C_R, J.C_L, LG.SHIFT), J.K(0.08, 0.60, 70, 18, ka, kb, LG.SHIFT), J.K(0.16, 0.45, -70, 8, ya, kb, LG.PIVOT_L), J.K(0.30, 0.45, -170, 8, ya, yb, LG.PIVOT_L),
		J.K(0.37, 0.60, -40, 20, ka, yb, LG.STEPIN), J.K(0.50, 0.55, 90, 14, ka, yb, LG.PIVOT), J.K(0.57, 0.40, -60, 4, ya, kb, LG.PIVOT_L), J.K(0.74, 0.35, -250, 6, ya, yb, LG.PIVOT_L), J.K(0.88, 0.45, -345, 12, ya, yb, LG.LOW), J.K(DUR + 0.12, 0.15, -360, 0, J.G_R, J.G_L, LG.FIGHT)])
	_catlak(c.global_position, 1.1, 1.0)
	for k in 3:
		pj.after(0.15 + k * 0.2, func():
			if not pj.live(c):
				return
			var at: Vector3 = c.global_position + UP * 1.0
			var f := _on(c)
			var a := k * 2.1
			var yn := -1.0 if k != 1 else 1.0
			var V = LazyFx.g("IntonV2")
			var yat := (k - 1) * 0.32
			var u := f
			var v := (f.cross(UP) * cos(yat) + UP * sin(yat)).normalized()
			for q in 3:   # biri dirsek (geniş), biri diz (alçak, kısa), biri ince ağız izi
				V.yay(pj, 0.26, [0.30, 0.20, 0.07][q], [KEM, KEM, IZ][q], func():
					var x = VFX.canli(kc)
					return (x.global_position if x != null else at) + UP * [1.25, 0.55, 1.27][q], u, v, func(s: float):
						var b := a + yn * lerpf(0.0, 3.6, 1.0 - pow(1.0 - minf(1.0, s * 1.8), 2.0)) + q * 0.4
						var w := lerpf(1.9, 0.4, s) * (0.7 if q == 1 else 1.0)
						return [[1.75, 1.25, 1.62][q], minf(b, b - yn * w), maxf(b, b - yn * w), 1.0 - smoothstep(0.35, 1.0, s)])
			for h in pj.hit(c, at, 2.2, pj.inf(c, ID, 0.5, {"knock": 5.0, "kind": "heavy", "bleed": 3.0})):
				if is_instance_valid(h):
					_yonga(pj, h.global_position + UP, (h.global_position - c.global_position).normalized(), 5, 5.0, 0.14)
			Sfx.play("blade", at, 1.0 + 0.12 * k, 0.8)
			_siyir(at, 1.2, 0.6))
	Sfx.play("whoosh", c.global_position, 1.3)
