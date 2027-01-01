class_name IryoV2
## Efsane Yolu: Tıbbi ninjutsu (042, 044-046, 048-050). İyileştirme, zehir, süre ve menzil sayıları eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const J3 = preload("res://scripts/combat/fx/jugo_v3.gd")
const H = preload("res://scripts/combat/fx/hiden_v2.gd")
const YB = preload("res://scripts/combat/fx/yilan_yolu_v2b.gd")
const SU = preload("res://scripts/combat/fx/silah_ustasi.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const YESIL := [Color("1E6B4E"), Color("6FD79A"), Color("EAFFE4")]
const YESIM := [Color("2C7F78"), Color("8FE3CF"), Color("F4FFFA")]
const ZEHIR := [Color("2A1236"), Color("7A3F9A"), Color("C99BDC")]
const SISR := [Color("3A2348"), Color("6E4A80"), Color("B596C2")]
const SOLUK := [Color("5C7362"), Color("BFD8BE"), Color("F6FFEC")]
const AVUC_R := {"RightUpperArm": Vector3(-0.28, -0.52, 0.80), "RightLowerArm": Vector3(0.52, 0.18, 0.83)}
const AVUC_L := {"LeftUpperArm": Vector3(0.28, -0.52, 0.80), "LeftLowerArm": Vector3(-0.52, 0.18, 0.83)}

const BAS := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled, blend_mix;
uniform vec3 c0 : source_color = vec3(0.1);
uniform vec3 c1 : source_color = vec3(0.5);
uniform vec3 c2 : source_color = vec3(0.9);
uniform float bas = 0.0;
uniform float kap = 0.0;
uniform float vur = 1.0;       // son iyileşme vuruşundan beri 0..1
uniform float faz = 0.0;
"""


# ------------------------------------------------------------------ 042 Shousen
const ZAR_SH := BAS + I.GUR + YB.YOL + """
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 g = (k[1] * vec4(wp, 1.0)).xyz;
	if (abs(g.x) > 0.21 || g.y > 0.17 || g.y < -0.42 || abs(g.z) > 0.23) { discard; }
	float a = atan(g.x, g.z);
	float n = ivn(wp * 26.0);
	vec4 o = vec4(0.0);
	for (int i = 0; i < 2; i++) {                                    // gövdeyi iki eğik yönden saran iki ince zar
		float s = i == 0 ? 1.0 : -1.0;
		float yc = -0.10 + 0.10 * s * sin(a) - 0.045 * s;
		float ga = 0.052 + 0.010 * n;
		float d = abs(g.y - yc) - ga;
		float ad = (a * s + 3.1416) / 6.2832;                        // bir yandan sarılır, sonunda aynı yoldan bileğe çekilir
		if (d > 0.0 || ad > bas * 1.05 || ad < kap * 1.05) { continue; }
		float kn = smoothstep(-0.012, -0.003, d);
		float uc = smoothstep(0.05, 0.0, abs(ad - bas * 1.05)) * step(bas, 0.99);
		float dm = smoothstep(0.10, 0.03, abs(fract(ad * 13.0 + abs(g.y - yc) * 6.0) - 0.5)) * 0.6 + smoothstep(0.004, 0.001, abs(g.y - yc));   // yaprak damarı
		vec3 c = mix(c0, c1, 0.55 + 0.35 * n);
		c = mix(c, c2, clamp(kn + uc + dm * 0.5, 0.0, 1.0));
		float al = 0.34 + 0.55 * clamp(kn + uc, 0.0, 1.0) + 0.22 * dm;
		o = mix(o, vec4(c, 1.0), al * (1.0 - o.a * 0.4));
		o.a = max(o.a, al);
	}
	// açık damarlar: her vuruşta uçlar ortada birleşir, sonra söner
	float yr = abs(g.y + 0.10);
	float ko = floor(a * 3.2);
	float x = fract(a * 3.2) - 0.5 + 0.10 * sin(g.y * 60.0 + ko * 2.0);
	float ac = 0.13 * (1.0 - smoothstep(0.0, 0.45, vur));
	float dl = smoothstep(0.085, 0.03, abs(x)) * step(ac, yr) * step(yr, 0.15) * (1.0 - smoothstep(0.55, 1.0, vur)) * step(0.25, bas) * (1.0 - kap);
	float dg = smoothstep(0.030, 0.005, length(vec2(x * 0.09, yr))) * smoothstep(0.30, 0.45, vur) * (1.0 - smoothstep(0.55, 0.9, vur));
	o.rgb = mix(o.rgb, c2, clamp(dl + dg, 0.0, 1.0));
	o.a = max(o.a, max(dl, dg));
	if (o.a < 0.02) { discard; }
	ALBEDO = o.rgb;
	ALPHA = clamp(o.a, 0.0, 1.0);
}
"""


static func _zar(pj, c: Node3D, dur: float, saat: Dictionary) -> void:
	var t0: float = saat["t"]
	YB._giy(pj, c, YB._golge(ZAR_SH, "iryo_zar", YESIL), dur, 0.40, 0.45, func() -> bool: return true, func(_el: float, ms: ShaderMaterial):
		ms.set_shader_parameter("vur", fposmod((Combat.saat_ms() - t0) / 200.0, 1.0)))


static func shousen(pj, c: Node3D, _t: Node3D) -> void:
	J.poz(pj, c, 2.3, 0.3, [J.K(0.0, 0.14, 0, 8, J.G_R, J.G_L, LG.FIGHT), J.K(0.18, 0.22, 0, 10, AVUC_R, AVUC_L, LG.FIGHT), J.K(1.95, 0.20, 0, 8, AVUC_R, AVUC_L, LG.FIGHT), J.K(2.3, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("heal", c.global_position)
	var kc := [c]
	var hr: Callable = J.kon(pj, c, "RightHand", 2.6)
	var hl: Callable = J.kon(pj, c, "LeftHand", 2.6)
	# içbükey avuçların arasında açılan yaprak; açılınca ikiye ayrılıp zar olur
	I.suru(pj, I.yaprak_mesh(), YESIL, 2, 0.62, func(i: int, u: float) -> Array:
		var y = VFX.canli(kc)
		if y == null:
			return SU._gizli()
		var el := u * 0.62
		var a: Vector3 = (hr.call() as Transform3D).origin
		var b: Vector3 = (hl.call() as Transform3D).origin
		var d: Vector3 = y.face_dir()
		var s := -1.0 if i == 0 else 1.0
		var yn: Vector3 = d.cross(UP).normalized()
		var ac := YB.YS.cik(el / 0.22)
		var ay := smoothstep(0.26, 0.52, el)
		var bz := Basis(yn, UP, -d).rotated(UP, s * (0.15 + 0.85 * ac + 0.6 * ay)).rotated(d, s * 0.35 * ay)
		var p := (a + b) * 0.5 + d * (0.10 - 0.22 * ay) + UP * (0.10 - 0.04 * ay) + yn * s * 0.20 * ay
		return [Transform3D(bz * Basis.from_scale(Vector3(0.20 * ac * (1.0 + ay * 0.8), 0.27 * ac, 0.20)), p), 0.62 + 0.3 * float(i), 1.0 - smoothstep(0.42, 0.60, el)])
	var saat := {"t": Combat.saat_ms() + 300}
	pj.after(0.30, func():
		if not pj.live(c):
			return
		_zar(pj, c, 1.75, saat)
		var n := 0
		for f in pj.get_tree().get_nodes_in_group("fighters"):
			if f != c and n < 4 and not Combat.hostile(c, f) and f.global_position.distance_to(c.global_position) < 5 and f.get("hp") != null:
				n += 1
				_zar(pj, f, 1.75, saat))
	# bitişte zar bileğe çekilir
	pj.after(2.0, func():
		if not pj.live(c):
			return
		for i in 2:
			var h: Callable = hr if i == 0 else hl
			I.serit(pj, 0.5, 0.075, YESIL, func(u: float) -> Array:
				var y = VFX.canli(kc)
				if y == null:
					return []
				var a: Vector3 = I.kemik(y, "UpperChest", 0.68) - UP * 0.10 + y.face_dir() * 0.14
				var b: Vector3 = (h.call() as Transform3D).origin
				var o := []
				for q in 13:
					var s := lerpf(smoothstep(0.35, 1.0, u), smoothstep(0.0, 0.45, u), q / 12.0)
					o.append(a.lerp(b, s) + (y.face_dir() * 0.12 + UP * 0.05) * sin(s * PI))
				return o))
	pj.every(2.0, 0.2, func(_i, _k):
		var y: Node3D = VFX.canli(kc)
		if y == null:
			return
		if y is Player:
			y.hp = minf(y.max_hp, y.hp + 4.0 * LazyFx.g("Stats").jutsu_mult(Game.profile, "iryo"))
		for f in pj.get_tree().get_nodes_in_group("fighters"):
			if f != y and not Combat.hostile(y, f) and f.global_position.distance_to(y.global_position) < 5 and f.get("hp") != null:
				f.hp = minf(f.max_hp, f.hp + 4.0))


# ------------------------------------------------------------------ 044 Shikon no Jutsu
## İpler: fn(i, el) -> [a, b, sarkma, ışık] ya da []
static func _ip(pj, dur: float, n: int, kal: float, fn: Callable) -> void:
	const SEG := 7
	var P := {}
	I.suru(pj, SU._tel_mesh(), SOLUK, n * SEG, dur, func(i: int, u: float) -> Array:
		var k := i / SEG
		if i % SEG == 0:
			var r: Array = fn.call(k, u * dur)
			P[k] = [] if r.is_empty() else [SU._sark(r[0], r[1], r[2], SEG), r[3]]
		if P[k].is_empty():
			return SU._gizli()
		var a: Vector3 = P[k][0][i % SEG]
		var b: Vector3 = P[k][0][i % SEG + 1]
		var d := b - a
		if d.length() < 0.002:
			return SU._gizli()
		var y := d.normalized()
		var bz := Basis(Quaternion(UP, y)) if absf(y.y) < 0.999 else Basis(Vector3.RIGHT, PI if y.y < 0.0 else 0.0)
		return [Transform3D(bz * Basis.from_scale(Vector3(kal, d.length() * 1.04, kal)), (a + b) * 0.5), 0.30 + 0.70 * float(P[k][1]), 0.25 + 0.75 * float(P[k][1])])


static func shikon_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.6)
	var fd: Vector3 = pj.fwd(c, t)
	var at: Vector3 = pj.gp(c.global_position + fd * 3.0)
	var U0 := {"RightUpperArm": Vector3(-0.22, -0.45, 0.86), "RightLowerArm": Vector3(0.05, 0.05, 1.0)}
	var U1 := {"RightUpperArm": Vector3(-0.30, -0.05, 0.95), "RightLowerArm": Vector3(-0.05, 0.72, 0.69)}
	J.poz(pj, c, 1.6, 0.5, [J.K(0.0, 0.24, -10, 10, U0, J.C_L, LG.SHIFT), J.K(0.40, 0.30, -12, 14, U0, J.C_L, LG.SHIFT), J.K(0.75, 0.14, 8, -4, U1, J.C_L, LG.STEPIN), J.K(1.25, 0.12, 8, -6, U1, J.C_L, LG.FIGHT), J.K(1.6, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("th_shadow", at, 0.6)
	I.leke(pj, at, 0.75, [Color("17120F"), Color("33291F"), Color("5A4A38")], 0.35, 1.6, 0.6, fd * 0.9)
	var kc := [c]
	var kd := [null]
	const EK := ["RightUpperArm", "LeftUpperArm", "RightLowerArm", "LeftLowerArm", "RightLowerLeg", "LeftLowerLeg"]
	const ZM := [0.50, 0.55, 0.72, 0.78, 0.94, 1.0]         # önce omuz, sonra dirsek, sonra diz gerilir
	var h: Callable = J.kon(pj, c, "RightHand", 1.9)
	_ip(pj, 1.7, 6, 0.011, func(i: int, el: float) -> Array:
		if VFX.canli(kc) == null:
			return []
		var p: Vector3 = (h.call() as Transform3D).origin + fd.cross(UP).normalized() * (i - 2.5) * 0.026 + fd * 0.07
		var d = VFX.canli(kd)
		var yer := at + fd.cross(UP).normalized() * 0.35 * (1.0 if i % 2 == 0 else -1.0) + fd * (0.5 - 0.3 * int(i / 2.0))
		var u := smoothstep(0.12, 0.45, el)                   # parmaklardan sarkan lifler uzanır
		var son := (p + Vector3.DOWN * (0.15 + 0.45 * minf(el / 0.15, 1.0))).lerp(yer, u)
		var ger := smoothstep(ZM[i] - 0.05, ZM[i] + 0.10, el)
		if d != null:
			son = son.lerp(I.kemik(d, EK[i], 0.6), smoothstep(0.50, 0.56, el))
		return [p, son, lerpf(0.42 * u, 0.0, ger), lerpf(0.35, 1.0, ger) * (1.0 - smoothstep(1.40, 1.68, el))])
	pj.after(0.5, func():
		if not pj.live(c):
			return
		var d = ShadowClone.new()
		d.team = c.team
		var lk = CharacterModel.default_look()
		lk.merge({"skin": Color(0.72, 0.74, 0.7), "top": Color(0.35, 0.33, 0.3), "top2": Color(0.3, 0.28, 0.26), "pants": Color(0.25, 0.24, 0.22),
			"hair": Color(0.3, 0.3, 0.3), "face_mark": "kırışık", "band_style": "slashed"}, true)
		d.look = lk
		d.life = 20.0
		pj.get_tree().current_scene.add_child(d)
		d.global_position = at
		d.max_hp = 1.0
		kd[0] = d
		if "facing" in d:
			d.facing = atan2(-fd.x, -fd.z)
		d.set_physics_process(false)                          # iplerle kalkarken henüz yürümez
		var yt := {"RightUpperArm": Vector3(-0.75, -0.35, -0.55), "RightLowerArm": Vector3(-0.45, -0.60, -0.65)}
		var yl := {"LeftUpperArm": Vector3(0.75, -0.35, -0.55), "LeftLowerArm": Vector3(0.45, -0.60, -0.65)}
		var om := {"RightUpperArm": Vector3(-0.85, 0.50, 0.10), "RightLowerArm": Vector3(-0.20, -0.95, 0.15)}
		var ol := {"LeftUpperArm": Vector3(0.85, 0.35, 0.10), "LeftLowerArm": Vector3(0.20, -0.95, 0.15)}
		var dr := {"RightUpperArm": Vector3(-0.80, 0.10, 0.45), "RightLowerArm": Vector3(-0.35, 0.60, 0.70)}
		var dl := {"LeftUpperArm": Vector3(0.80, 0.00, 0.45), "LeftLowerArm": Vector3(0.35, 0.50, 0.78)}
		var sr := {"RightUpperArm": Vector3(-0.35, -0.90, 0.10), "RightLowerArm": Vector3(-0.10, -0.98, 0.15)}
		var sl := {"LeftUpperArm": Vector3(0.35, -0.90, 0.10), "LeftLowerArm": Vector3(0.10, -0.98, 0.15)}
		J.poz(pj, d, 1.05, 0.4, [J.K(0.0, 0.05, 0, -6, yt, yl, LG.FIGHT), J.K(0.14, 0.10, -14, -24, om, ol, LG.FIGHT), J.K(0.32, 0.55, 10, -10, dr, dl, LG.LOW), J.K(0.55, 0.42, 0, 20, dr, dl, LG.LOW), J.K(0.75, 0.10, 0, 26, sr, sl, LG.FIGHT), J.K(1.05, 0.08, 0, 14, sr, sl, LG.FIGHT)])
		var dm = d.get("model")
		if dm:
			var rx: float = dm.rotation.x
			dm.rotation.x = rx - 1.45
			var tw: Tween = dm.create_tween()
			tw.tween_property(dm, "rotation:x", rx - 1.05, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			tw.tween_property(dm, "rotation:x", rx - 0.35, 0.24).set_trans(Tween.TRANS_SINE)
			tw.tween_property(dm, "rotation:x", rx, 0.30).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		pj.after(0.70, func():
			if is_instance_valid(d):
				d.set_physics_process(true))
		Y._toz(pj, at + UP * 0.12, 0.7, 0.6, UP * 0.15, Y.YER, 0.5)
		LazyFx.g("SpacetimeFXA")._dead_eyes(pj, d)
		# ayaktayken eklemlerden yukarı kısa ipler; etki bitince ışık kesilir, baş ve kollar düşer
		var bit := {"t": -1.0}
		_ip(pj, 20.0, 6, 0.008, func(i: int, el: float) -> Array:
			var x = VFX.canli(kd)
			if x == null or (x.has_method("is_dead") and x.is_dead()):
				return []
			if bit["t"] < 0.0 and float(x.get("life") if x.get("life") != null else 1.0) < 0.75:
				bit["t"] = el
				J.poz(pj, x, 0.8, 0.3, [J.K(0.0, 0.1, 0, 6, J.G_R, J.G_L, LG.FIGHT), J.K(0.30, 0.55, 8, 42, sr, sl, LG.LOW), J.K(0.8, 0.70, 10, 52, sr, sl, LG.LOW)])
			var g := smoothstep(0.9, 1.3, el) * (1.0 if bit["t"] < 0.0 else 1.0 - smoothstep(0.0, 0.25, el - bit["t"]))
			if g < 0.01:
				return []
			var p: Vector3 = I.kemik(x, EK[i], 0.6)
			return [p, p + UP * (0.55 + 0.10 * (i % 3)) * g + Vector3(sin(el * 2.0 + i), 0, cos(el * 1.7 + i)) * 0.05, 0.0, 0.55 * g])
		Combat.popup_text(at + UP * 2.4, "Ceset kalktı!", Color(0.6, 0.85, 0.6)))


# ------------------------------------------------------------------ 045 Saikan Chūshutsu
const CANAK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
instance uniform float kir = 0.0;
instance uniform float a = 1.0;
varying vec3 lp;
varying vec3 wn;
""" + I.GUR + """
void vertex() {
	lp = VERTEX;
	VERTEX.y += (sin(VERTEX.x * 22.0 + TIME * 7.0) + cos(VERTEX.z * 19.0 - TIME * 6.0)) * 0.012;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	float r = length(lp.xz);
	float fr = 1.0 - abs(dot(NORMAL, VIEW));
	float is = clamp(wn.y * 0.5 + 0.5, 0.0, 1.0);
	vec3 su = mix(vec3(0.10, 0.36, 0.50), vec3(0.42, 0.80, 0.88), smoothstep(0.25, 0.65, is));
	float dal = sin(atan(lp.x, lp.z) * 2.0 + r * 9.0 - TIME * 5.0);
	float n = ivn(lp * 5.0 + vec3(0.0, TIME * 0.5, 0.0));
	float zh = smoothstep(0.06, -0.06, r - kir * 0.85 - dal * 0.10 * kir - (n - 0.5) * 0.25) * step(0.01, kir);   // ortada toplanan zehir
	vec3 c = mix(su, mix(vec3(0.16, 0.05, 0.22), vec3(0.52, 0.24, 0.66), step(0.55, n)), zh);
	float pr = smoothstep(0.66, 0.80, fr) + smoothstep(0.03, 0.0, abs(r - 0.93)) * step(-0.05, lp.y);
	float ks = step(0.70, ivn(vec3(lp.xz * 4.0 + 5.0, TIME * 0.8))) * step(0.3, is);
	c = mix(c, vec3(0.94, 1.0, 1.0), clamp(pr + ks * 0.5, 0.0, 1.0));
	ALBEDO = c;
	ALPHA = a * clamp(0.38 + zh * 0.5 + pr * 0.55 + ks * 0.25, 0.0, 1.0);
}
"""


static func _canak_mesh() -> ArrayMesh:   # içbükey su çanağı: altı yuvarlak, üstü çukur, dudağı kalın
	return I.cached("iry_canak", func() -> ArrayMesh:
		var P := [[0.02, -0.62], [0.42, -0.54], [0.74, -0.34], [0.95, -0.04], [1.0, 0.06], [0.93, 0.10], [0.72, -0.04], [0.40, -0.14], [0.02, -0.17]]
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in P.size() - 1:
			var tg := Vector2(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]).normalized()
			for q in 26:
				for w in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
					var a: float = (q + w[1]) * TAU / 26.0
					var s: Array = P[i + w[0]]
					st.set_normal(Vector3(cos(a) * tg.y, -tg.x, sin(a) * tg.y))
					st.add_vertex(Vector3(cos(a) * s[0], s[1], sin(a) * s[0]))
		return st.commit())


static func saikan_chushutsu_no_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 1.2)
	var A1 := {"RightUpperArm": Vector3(-0.25, -0.25, 0.93), "RightLowerArm": Vector3(0.45, -0.10, 0.88)}
	J.poz(pj, c, 1.5, 0.2, [J.K(0.0, 0.14, 0, 6, J.G_R, J.G_L, LG.FIGHT), J.K(0.20, 0.24, -8, 12, A1, AVUC_L, LG.FIGHT), J.K(0.92, 0.26, -10, 10, A1, AVUC_L, LG.FIGHT), J.K(1.10, 0.18, 8, 2, A1, J.C_L, LG.FIGHT), J.K(1.5, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("water", c.global_position, 1.3, 0.6)
	var kc := [c]
	var h: Callable = J.kon(pj, c, "RightHand", 1.9)
	var kap := I.mi(_canak_mesh(), Y._mal(CANAK_SH, "iry_canak", ZEHIR))
	pj.scene_add(kap, (h.call() as Transform3D).origin)
	var kk := [kap]
	var yer := func() -> Vector3:
		var y = VFX.canli(kc)
		return (h.call() as Transform3D).origin + (y.face_dir() * 0.10 if y != null else Vector3.ZERO) - UP * 0.17
	var tw := kap.create_tween()
	tw.tween_method(func(el: float):
		kap.global_position = yer.call()
		var s: float = 0.19 * YB.YS.cik(el / 0.16) * (1.0 - smoothstep(1.32, 1.52, el))
		var sk := smoothstep(0.92, 1.04, el) * (1.0 - smoothstep(1.08, 1.22, el))      # damla ayrılırken boyun sıkışır
		kap.scale = Vector3(s * (1.0 - 0.28 * sk), s * (1.0 + 0.35 * sk) + 0.001, s * (1.0 - 0.28 * sk)) + Vector3.ONE * 0.001
		kap.set_instance_shader_parameter("kir", smoothstep(0.25, 0.92, el) * 0.8 * (1.0 - smoothstep(1.02, 1.10, el)))
		kap.set_instance_shader_parameter("a", 1.0 - smoothstep(1.36, 1.52, el)), 0.0, 1.54, 1.54)
	tw.tween_callback(kap.queue_free)
	# zehir lifleri bedenden çıkar, dar bir boyunda birleşip çanağın ortasına akar
	for k in 5:
		var bone: String = ["UpperChest", "Hips", "LeftLowerArm", "Neck", "LeftUpperLeg"][k]
		var bk := 0.10 + 0.05 * k
		J3.hortum(pj, 1.12, func(el: float) -> Array:
			var y = VFX.canli(kc)
			var x = VFX.canli(kk)
			if y == null or x == null or el < bk:
				return []
			var fd: Vector3 = y.face_dir()
			var sd := fd.cross(UP).normalized()
			var src: Vector3 = I.kemik(y, bone, 0.6) + fd * 0.09
			var b: Vector3 = x.global_position + UP * 0.02
			var by := b + (src - b).normalized() * 0.16 + UP * 0.10       # ortak dar boyun
			var uz := smoothstep(0.0, 0.28, el - bk)
			var ks := smoothstep(0.86, 1.08, el)
			var o := []
			for i in 13:
				var s := lerpf(ks, uz, i / 12.0)
				var p: Vector3 = src.lerp(by, minf(s / 0.72, 1.0)) if s < 0.72 else by.lerp(b, (s - 0.72) / 0.28)
				var bl := sin(minf(s / 0.72, 1.0) * PI)
				o.append(p + (sd * sin(k * 2.1) + UP * cos(k * 1.7) * 0.6 + fd * 0.5) * 0.15 * bl + sd * 0.018 * sin(s * 16.0 - el * 20.0 + k) * bl)
			return o, func(s: float) -> float: return 0.017 * (1.0 - 0.62 * exp(-pow((s - 0.75) / 0.13, 2.0))) * smoothstep(0.0, 0.10, s), func(el: float, s: float) -> float: return 0.5 * pow(maxf(0.0, sin(s * 14.0 - el * 18.0 + k)), 3.0), func(_el: float) -> float: return 1.0, ZEHIR)
	pj.after(1.0, func():                       # kirli damla boynundan kopar, yere düşer
		var p: Vector3 = yer.call() - UP * 0.10
		var g: Vector3 = pj.gp(p)
		var sm := SphereMesh.new()
		sm.radius = 1.0
		sm.height = 2.0
		sm.radial_segments = 14
		sm.rings = 8
		var dm := I.mi(sm, Y._mal(DAMLA_SH, "iry_damla", ZEHIR))
		pj.scene_add(dm, p)
		dm.scale = Vector3.ONE * 0.01
		var td := dm.create_tween()
		td.tween_method(func(u: float):
			dm.global_position = p - UP * 0.11 * u
			dm.scale = Vector3(0.050 * u, 0.050 * u + 0.055 * sin(u * PI), 0.050 * u) + Vector3.ONE * 0.001, 0.0, 1.0, 0.14)
		td.tween_property(dm, "global_position", g + UP * 0.03, 0.30).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		td.tween_callback(func():
			I.leke(pj, g, 0.28, ZEHIR, 0.10, 2.0, 0.8)
			I.sac(pj, I.kiymik_mesh(), ZEHIR, g + UP * 0.04, 7, 2.2, 0.4, 0.07, {"yon": UP * 0.8, "dus": 8.0})
			Sfx.play("water", g, 1.6, 0.4)
			dm.queue_free()))
	pj.after(1.1, func():
		var y: Node3D = VFX.canli(kc)
		if y != null and pj.live(y):
			for s in ["poison", "slow", "bind", "stun", "burn"]:
				if y.has_method("clear_status"):
					y.clear_status(s)
				elif "statuses" in y:
					y.statuses.erase(s)
			pj.heal(y, y.max_hp * 0.25)
			Combat.popup_text(y.global_position + UP * 2.6, "Zehir çekildi", YESIL[1]))


const DAMLA_SH := """
shader_type spatial;
render_mode unshaded, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.1);
uniform vec3 c1 : source_color = vec3(0.5);
uniform vec3 c2 : source_color = vec3(0.9);
varying vec3 wn;
void vertex() { wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz); }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float is = dot(normalize(wn), normalize(vec3(0.45, 0.80, 0.40))) * 0.5 + 0.5;
	vec3 c = mix(c0, c1, hd_sm(0.42, 0.52, is));
	ALBEDO = mix(c, mix(c2, vec3(1.0), 0.5), hd_sm(0.90, 0.94, is));
}
"""


# ------------------------------------------------------------------ 046 Dokugiri
const SIS_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.1);
uniform vec3 c1 : source_color = vec3(0.5);
uniform vec3 c2 : source_color = vec3(0.9);
uniform sampler2D dt : hint_depth_texture, repeat_disable, filter_nearest;
instance uniform float ac = 0.0;      // açılma
instance uniform float eri = 0.0;     // kenardan iri delikler
instance uniform float tb = 0.0;      // taban kalkışı
instance uniform float th = 0.0;
varying vec3 lp;
varying vec3 wn;
""" + I.GUR + """
float sekil(vec3 p) { return ivn(p * 1.9 + vec3(th, TIME * 0.10, -TIME * 0.16)) * 0.65 + ivn(p * 4.3 + vec3(TIME * 0.12, th, 0.0)) * 0.35; }
float kabar(vec3 p) {
	vec3 q = p * 2.3 + vec3(th, TIME * 0.07, -TIME * 0.10);
	return (1.0 - abs(ivn(q) * 2.0 - 1.0)) * 0.6 + (1.0 - abs(ivn(q * 2.1 + 4.0) * 2.0 - 1.0)) * 0.4;
}
void vertex() {
	vec3 p = VERTEX;
	float n = sekil(p);
	p *= 0.70 + 0.34 * n + 0.30 * kabar(p);
	float on = smoothstep(-0.2, 1.0, -p.z);                       // ön dudak yukarı kıvrılıp geri devrilir
	p.y += on * on * 0.55 * (0.6 + n);
	p.z += on * on * p.y * 0.55;
	p.y = max(p.y, 0.0) + tb * 0.5 * (1.0 - min(length(p.xz), 1.0));
	lp = p;
	VERTEX = p;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL + vec3(0.0, 0.25, 0.0), 0.0)).xyz);
}
void fragment() {
	float n = sekil(lp * 1.3 + 3.0);
	float kv = sin(length(lp.xz - vec2(0.15, -0.2)) * 9.0 + n * 6.0 + atan(lp.x, lp.z) * 2.0 - TIME * 0.9);   // sarmal kıvrım boyası
	vec3 e = vec3(0.09, 0.0, 0.0);                                    // kabarıklık: gürültünün eğimi yüzeyi tombul tombul böler
	float k0 = kabar(lp);
	vec3 eg = vec3(kabar(lp + e.xyy) - k0, kabar(lp + e.yxy) - k0, kabar(lp + e.yyx) - k0) / 0.09;
	float is = clamp(dot(normalize(normalize(wn) - eg * 0.75), normalize(vec3(0.45, 0.80, 0.40))) * 0.5 + 0.5, 0.0, 1.0);
	float t = is * 0.72 + k0 * 0.30 + kv * 0.05;
	vec3 c = mix(c0, c1, smoothstep(0.38, 0.52, t));
	c = mix(c, mix(c1, c2, 0.55), smoothstep(0.80, 0.94, t));
	float fr = abs(dot(NORMAL, VIEW));
	float al = smoothstep(0.05, 0.55, fr) * 0.82;
	float ky = 1.0 - smoothstep(0.25, 1.05, length(lp.xz));
	float dl = ivn(lp * 2.6 + vec3(th * 2.0));
	al *= smoothstep(eri * 1.35 - 0.10, eri * 1.35 + 0.06, dl * 0.6 + ky * 0.55);        // delik önce kenarda büyür
	float d0 = texture(dt, SCREEN_UV).r;
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, d0, 1.0);
	al *= smoothstep(0.0, 0.45, VERTEX.z - v.z / v.w);
	ALBEDO = c;
	ALPHA = clamp(al * smoothstep(0.0, 0.25, ac), 0.0, 1.0);
}
"""


static func dokugiri(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.7)
	var d: Vector3 = pj.fwd(c, t)
	var center: Vector3 = pj.gp(c.global_position + d * 6.0)
	var sd := d.cross(UP).normalized()
	J.poz(pj, c, 0.95, 0.22, [J.K(0.0, 0.10, 0, -10, J.G_R, J.G_L, LG.SHIFT), J.K(0.14, 0.12, 0, -18, J.C_R, J.C_L, LG.SHIFT), J.K(0.26, 0.34, 0, 26, J.C_R, J.C_L, LG.STEPIN), J.K(0.65, 0.34, 0, 24, J.C_R, J.C_L, LG.STEPIN), J.K(0.95, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("wind", c.global_position, 0.6)
	Sfx.play("th_steam", c.global_position, 0.7, 0.7)
	var kc := [c]
	# dudak önünde sıkışan mor kama
	I.suru(pj, I.kiymik_mesh(), ZEHIR, 3, 0.50, func(i: int, u: float) -> Array:
		var y = VFX.canli(kc)
		if y == null:
			return SU._gizli()
		var el := u * 0.50
		var a: Vector3 = I.kemik(y, "Head", 0.86) + y.face_dir() * 0.14 - UP * 0.01
		var sk := smoothstep(0.0, 0.18, el)
		var at := smoothstep(0.20, 0.42, el)
		var b := Basis(Quaternion(UP, (d + Vector3.DOWN * 0.35 * at).normalized())).rotated(d, i * 1.05)
		var s := (0.10 + 0.9 * sk) * (1.0 + at * 2.2)
		return [Transform3D(b * Basis.from_scale(Vector3(0.75 - 0.35 * sk + at * 2.0, 0.30, 0.75 - 0.35 * sk + at * 2.0) * s), a + d * (0.10 + 1.6 * at * at)), 0.25 + 0.35 * i, 1.0 - smoothstep(0.34, 0.50, el)])
	var sm: SphereMesh = I.cached("iry_sis_ag", func() -> SphereMesh:
		var x := SphereMesh.new()
		x.radius = 1.0
		x.height = 2.0
		x.radial_segments = 56
		x.rings = 28
		return x)
	# alçaktan yayılan, birbirinin üstüne binen üç kıvrımlı lob
	for k in 3:
		var n := I.mi(sm, Y._mal(SIS_SH, "iry_sis", SISR))
		var son: Vector3 = center + [sd * -1.9 + d * -0.6, sd * 1.8 + d * 0.3, d * 1.9][k]
		son = pj.gp(son)
		var olc: Vector3 = [Vector3(3.3, 1.15, 3.1), Vector3(3.2, 1.45, 3.3), Vector3(3.0, 1.0, 3.2)][k]
		var bas: Vector3 = pj._mouth_pos(c) + d * 0.3
		pj.scene_add(n, bas)
		n.rotation.y = atan2(-d.x, -d.z) + [0.55, -0.45, 0.05][k]
		n.scale = Vector3.ONE * 0.05
		n.set_instance_shader_parameter("th", 7.3 * k)
		var tw := n.create_tween()
		tw.tween_interval(0.20 + 0.09 * k)
		tw.tween_method(func(u: float):
			var e := 1.0 - pow(1.0 - u, 2.6)
			n.set_instance_shader_parameter("ac", u)
			n.global_position = bas.lerp(son, e) - UP * sin(e * PI) * 0.35
			n.scale = olc * lerpf(0.10, 1.0, pow(e, 1.3)), 0.0, 1.0, 0.95)
		tw.tween_method(func(u: float): n.scale = olc * (1.0 + 0.05 * sin(u * 9.0 + k)), 0.0, 1.0, 5.1)
		tw.tween_method(func(u: float):               # zarar alanı biterken: iri delikler, sonra taban kalkar
			n.set_instance_shader_parameter("eri", u)
			n.set_instance_shader_parameter("tb", smoothstep(0.45, 1.0, u))
			n.global_position = son + UP * 0.6 * smoothstep(0.5, 1.0, u), 0.0, 1.0, 1.15)
		tw.tween_callback(n.queue_free)
	pj.every(7.0, 0.5, func(_i, _k):
		var y: Node3D = VFX.canli(kc)
		if y == null:
			return
		for e in pj.enemies_near(y, center, 5.0):
			pj.st(e, "slow", 1.0)
			e.take_hit(pj.inf(y, "dokugiri", 0.12, {"knock": 0.0, "kind": "light", "element": ""})), Callable())


# ------------------------------------------------------------------ 048 Chakura no Mesu
const NESTER_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.1);
uniform vec3 c1 : source_color = vec3(0.5);
uniform vec3 c2 : source_color = vec3(0.9);
instance uniform float ac = 0.0;
varying vec2 q;
void vertex() { q = UV; }
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float ke_k = 1.0;
	ke_k *= ke_ad(q.x, ac); if (ke_k <= 0.004) { discard; }
	float sirt = hd_sm(0.17, 0.12, q.y);                        // el kenarındaki opak yeşim sırt
	float agiz = hd_sm(0.90, 0.955, q.y);                        // keskin beyaz ağız
	float oluk = hd_sm(0.03, 0.01, abs(q.y - 0.52)) * ke_ad(0.12, q.x) * ke_ad(q.x, 0.74);
	float yan = hd_sm(0.02, 0.0, abs(fract(q.x * 3.0 - q.y * 0.9 - TIME * 0.35) - 0.5) - 0.07);
	vec3 c = mix(c0, c1, smoothstep(0.10, 0.75, q.y));
	c = mix(c, c2, clamp(agiz + oluk * 0.55 + yan * 0.35 * (1.0 - sirt), 0.0, 1.0));
	c = mix(c, c0 * 0.85, sirt * 0.8);
	float uc = smoothstep(ac - 0.10, ac, q.x) * ke_ad(ac, 0.99);
	ALBEDO = mix(c, c2, uc);
	ALPHA = clamp(0.30 + sirt * 0.65 + agiz * 0.68 + oluk * 0.3 + yan * 0.16 + uc * 0.5, 0.0, 0.97);
	ALPHA *= ke_k;
}
"""


static func _nester_mesh() -> ArrayMesh:   # Y boy (parmak yönü), X serçe parmağa doğru ağız; hafif çift bombeli
	return I.cached("iry_nester", func() -> ArrayMesh:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for yuz in [-1.0, 1.0]:
			for i in 16:
				for j in 4:
					for w in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
						var s: float = (i + w[0]) / 16.0
						var v: float = (j + w[1]) / 4.0
						var en := 0.085 * pow(maxf(0.0, 1.0 - pow(s, 3.2)), 0.8) * smoothstep(-0.18, 0.22, s) + 0.001
						var ky := 0.050 * s * s                       # sırt uca doğru ağza kıvrılır
						st.set_uv(Vector2(s, v))
						st.set_normal(Vector3(0, 0, yuz))
						st.add_vertex(Vector3(ky * 0.5 + en * v, -0.05 + 0.40 * s, yuz * 0.007 * (1.0 - v) * (1.0 - s * 0.7)))
		return st.commit())


static func chakura_no_mesu(pj, c: Node3D, _t: Node3D) -> void:
	var A := {"RightUpperArm": Vector3(-0.42, -0.45, 0.78), "RightLowerArm": Vector3(0.10, 0.50, 0.86)}
	var B := {"LeftUpperArm": Vector3(0.42, -0.45, 0.78), "LeftLowerArm": Vector3(-0.10, 0.30, 0.95)}
	J.poz(pj, c, 0.95, 0.3, [J.K(0.0, 0.1, 0, 4, J.G_R, J.G_L, LG.FIGHT), J.K(0.16, 0.24, -12, 10, AVUC_R, AVUC_L, LG.FIGHT), J.K(0.40, 0.30, 14, 12, A, B, LG.LOW), J.K(0.70, 0.28, 12, 10, A, B, LG.LOW), J.K(0.95, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var B_ := []
	var m = c.get("model")
	for sg in ["Right", "Left"]:
		var ba = pj.bone_attach(c, sg + "Hand")
		if ba == null or m == null or m.get("skel") == null:
			continue
		var sk: Skeleton3D = m.skel
		var ih: int = sk.find_bone(sg + "Hand")
		var x := Vector3.BACK                                  # serçe parmak yönü elin kendi uzayında
		var y := Vector3.UP
		var i1: int = sk.find_bone(sg + "IndexProximal")
		var i4: int = sk.find_bone(sg + "LittleProximal")
		var i2: int = sk.find_bone(sg + "MiddleProximal")
		var ofs := Vector3(0, 0.05, 0)
		if ih >= 0 and i1 >= 0 and i4 >= 0 and i2 >= 0:
			var g := sk.get_bone_global_rest(ih).affine_inverse()
			var p1 := g * sk.get_bone_global_rest(i1).origin
			var p4 := g * sk.get_bone_global_rest(i4).origin
			y = (g * sk.get_bone_global_rest(i2).origin).normalized()
			x = p4 - p1
			x = (x - y * x.dot(y)).normalized()
			ofs = p4 * 0.62 + x * 0.012
		var n := I.mi(_nester_mesh(), Y._mal(NESTER_SH, "iry_nester", YESIM))
		ba.add_child(n)
		n.transform = Transform3D(Basis(x, y, x.cross(y)), ofs)
		I.git(n, "ac", 0.0, 1.02, 0.24, 0.14)
		B_.append([ba, n])
	Sfx.play("chakra", c.global_position, 1.7, 0.5)
	Sfx.play("blade", c.global_position, 1.8, 0.3)
	if c is Player:
		Buffs.add("chakura_no_mesu", 12.0, {"melee": 1.25, "_name": "Chakra Neşteri", "_desc": "vurduğun düşman yavaşlar (kas kesildi)"})
	pj.after(11.75, func():
		for q in B_:
			if is_instance_valid(q[1]):
				I.git(q[1], "ac", 1.02, 0.0, 0.22))
	var kc := [c]
	pj.every(12.0, 0.25, func(_i, _k):
		var y: Node3D = VFX.canli(kc)
		if y == null:
			return
		for e in pj.enemies_near(y, y.global_position, 2.2):
			if randf() < 0.25:
				pj.st(e, "slow", 2.0)
				_kesik(pj, y, e), func():
		for q in B_:
			if is_instance_valid(q[0]):
				q[0].queue_free())


## Derinin üstünde birbirine doğru içe kayan iki ince çizgi; dışarı hiçbir şey saçılmaz
static func _kesik(pj, c: Node3D, e: Node3D) -> void:
	var ke := [e]
	var d: Vector3 = (c.global_position - e.global_position) * Vector3(1, 0, 1)
	d = d.normalized() if d.length() > 0.05 else e.face_dir()
	var sd := d.cross(UP).normalized()
	var eg := randf_range(-0.7, 0.7)
	var hy := randf_range(0.52, 0.72)
	var y := (UP * cos(eg) + sd * sin(eg)).normalized()
	var x := y.cross(d).normalized()
	Sfx.play("blade", e.global_position, 1.7, 0.3)
	I.suru(pj, I.kiymik_mesh(), YESIM, 2, 0.42, func(i: int, u: float) -> Array:
		var h = VFX.canli(ke)
		if h == null:
			return SU._gizli()
		var s := -1.0 if i == 0 else 1.0
		var ar := 0.085 * (1.0 - smoothstep(0.05, 0.75, u)) + 0.006
		var p: Vector3 = h.global_position + UP * I.boy(h) * hy + d * 0.15 + x * s * ar + y * s * 0.05 * (1.0 - u)
		return [Transform3D(Basis(x, y, d) * Basis.from_scale(Vector3(0.11, 0.34 * smoothstep(0.0, 0.2, u), 0.05)), p), 0.95, 1.0 - smoothstep(0.65, 1.0, u)])


# ------------------------------------------------------------------ 049 In'yu Shōmetsu
const KAFES_SH := BAS + I.GUR + YB.YOL + """
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 g = (k[1] * vec4(wp, 1.0)).xyz;
	if (abs(g.x) > 0.24 || g.y > 0.20 || g.y < -0.44 || g.z < -0.02 || abs(g.z) > 0.24) { discard; }
	vec2 p = vec2(g.x, g.y + 0.09);
	float r = abs(p.x) * 1.25 + abs(p.y);                                 // elmas biçimli bölge
	float n = ivn(wp * 20.0);
	const float H = 0.040;
	vec2 e = vec2(p.x * 1.25 + p.y, p.x * 1.25 - p.y) / H;                // baklava örgü
	vec2 id = floor(e);
	vec2 f = abs(fract(e) - 0.5);
	float tel = max(f.x, f.y);
	float ust = step(0.5, fract((id.x + id.y) * 0.5));
	float hr = (abs(id.x + 0.5) + abs(id.y + 0.5)) * H * 0.5;             // hücre halkası (merkezden uzaklık)
	float sn = 0.25 * bas * (1.0 - smoothstep(0.0, 0.70, faz)) + 0.001;    // örgü kenardan içeri kapanır
	float al = 0.0; vec3 c = c1;
	if (r < sn + 0.02 && hr < sn) {
		float ka = smoothstep(0.045, 0.0, sn - hr);
		float t = smoothstep(0.38, 0.45, tel);
		c = mix(c0, c1, ust * 0.7 + 0.3 * n);
		c = mix(c, c2, ka * 0.8 + t * 0.25);
		al = t * (0.80 + 0.2 * ust) + (1.0 - t) * (0.10 + 0.35 * ka);
	}
	// son hücre: küçük elmas gibi parlayıp söner
	float el = smoothstep(0.60, 0.72, faz) * (1.0 - smoothstep(0.80, 1.0, faz)) * bas;
	float b = 0.032 * (1.0 - smoothstep(0.78, 1.0, faz) * 0.8);
	if (r < b && el > 0.01) {
		float yz = step(p.x * p.y, 0.0) * 0.35 + step(0.0, p.y) * 0.35;
		c = mix(c1, c2, yz + smoothstep(b * 0.72, b, r));
		al = max(al, el);
	}
	al *= 1.0 - kap;
	if (al < 0.02) { discard; }
	ALBEDO = c;
	ALPHA = clamp(al, 0.0, 1.0);
}
"""


static func in_yu_shometsu(pj, c: Node3D, _t: Node3D) -> void:
	var A := {"RightUpperArm": Vector3(-0.10, -0.62, 0.78), "RightLowerArm": Vector3(0.88, 0.10, 0.20)}
	var B := {"LeftUpperArm": Vector3(0.10, -0.80, 0.58), "LeftLowerArm": Vector3(-0.88, -0.05, 0.25)}
	J.poz(pj, c, 1.0, 0.2, [J.K(0.0, 0.1, 0, 4, J.G_R, J.G_L, LG.FIGHT), J.K(0.18, 0.28, 0, 14, A, B, LG.FIGHT), J.K(0.60, 0.26, 0, 10, A, B, LG.FIGHT), J.K(0.80, 0.12, 0, -6, AVUC_R, AVUC_L, LG.FIGHT), J.K(1.0, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("heal", c.global_position, 0.9, 0.7)
	if c is Player:
		Buffs.add("in_yu_shometsu", 15.0, {"_name": "Hücre Yenileme", "_desc": "her sn canın %4'ü yenilenir"})
	var kc := [c]
	YB._giy(pj, c, YB._golge(KAFES_SH, "iryo_kafes", YESIL), 15.0, 0.35, 0.4, func() -> bool:
		var x = VFX.canli(kc)
		return x != null and (not x.has_method("is_dead") or not x.is_dead()), func(el: float, ms: ShaderMaterial):
		ms.set_shader_parameter("faz", fposmod(el, 1.0) if el > 0.0 else 0.0))
	pj.every(15.0, 1.0, func(_i, _k):
		var x: Node3D = VFX.canli(kc)
		if x != null and pj.live(x):
			pj.heal(x, x.max_hp * 0.04), Callable())


# ------------------------------------------------------------------ 050 Sōzō Saisei
const MOR := [Color("3A1450"), Color("8E3FB4"), Color("E7B6FF")]
const DESEN_SH := BAS + "uniform vec3 g1 : source_color = vec3(0.44, 0.92, 0.60);\nuniform vec3 g2 : source_color = vec3(0.92, 1.0, 0.90);\n" + I.GUR + YB.YOL + """
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float u; vec2 q; float par;
	if (!yol(wp, u, q, par)) { discard; }
	vec3 hd = (k[0] * vec4(wp, 1.0)).xyz;
	vec3 gg = (k[1] * vec4(wp, 1.0)).xyz;
	float n = ivn(wp * 24.0);
	float d = 1.0;                                                    // desene uzaklık (m)
	float yl = 0.0;                                                   // alından yol 0..1
	if (par < 0.5) {
		if (hd.z < 0.01) { discard; }
		vec2 p = vec2(hd.x, hd.y - 0.085);
		float el = (abs(p.x) * 1.35 + abs(p.y)) - 0.012;               // alındaki küçük işaret
		float kl = abs(abs(p.x) - 0.022 - 0.30 * pow(max(0.0, -p.y + 0.012), 1.25) - 0.004 * sin(p.y * 90.0)) - 0.0042;
		if (p.y > 0.016) { kl = 1.0; }
		d = min(el, kl);
		yl = el < 0.003 ? 0.0 : length(p) * 1.0;
	} else if (par < 1.5) {
		float x = abs(gg.x), y = gg.y;
		float a1 = abs(x - 0.030 - 0.55 * max(0.0, 0.10 - abs(y - 0.02)) ) - 0.0075;       // göğüste iki yana açılan kollar
		float a2 = abs(y - 0.095 + 0.35 * x - 0.010 * sin(x * 40.0)) - 0.0080;              // omza giden kol
		float a3 = abs(x - 0.060 - 0.12 * sin((y + 0.10) * 9.0)) - 0.0065 + step(0.0, y) * 1.0;
		d = min(min(a1, a2 + step(x, 0.03)), a3);
		yl = 0.17 + length(vec2(x, max(0.0, 0.15 - y))) * 0.75;
	} else {
		float f = 0.080;                                                // kolda: boyuna şeritler + eklemde halka
		float y = q.y + 0.013 * sin(q.x * 23.0);
		float s1 = abs(y - floor(y / f + 0.5) * f) - 0.0080 * (0.55 + 0.45 * sin(q.x * 38.0));
		float hl = abs(fract(q.x / 0.130) - 0.5) * 0.130 - 0.0075;
		d = min(s1, max(hl, -(abs(sin(q.y * 40.0)) - 0.25) * 0.02));
		yl = (par > 2.5 ? 0.68 : 0.40) + (q.x - (par > 2.5 ? 0.26 : 0.0)) * 1.1;
	}
	d += (n - 0.5) * 0.003;
	float ek = floor(yl * 7.0) / 7.0;                                    // eklem eklem: her adımda bir bölüm açılır
	float sr = min(bas, 1.0 - kap) * 1.30;
	float acil = clamp((sr - mix(yl, ek, 0.6)) * 9.0, 0.0, 1.0);
	float kd = 0.010 * (1.0 - acil);
	float al = 0.0; vec3 c = c1;
	if (d + kd < 0.0 && acil > 0.01) {
		c = mix(c1, c0, smoothstep(-0.0005, -0.0040, d));
		c = mix(c, c2, (1.0 - smoothstep(0.0, 0.8, acil)) + smoothstep(-0.0022, -0.0006, d) * 0.35);
		al = 0.94;
	}
	// iyileşme vuruşu: ayrı bölgelerde açık yeşil dikişler çakar
	if (vur < 1.0 && par > 0.5) {
		vec2 s = par < 1.5 ? vec2(gg.y + 0.3, gg.x) : q;
		s += vec2(ih(vec3(faz, 1.0, par)), ih(vec3(faz, 2.0, par))) * 0.3;
		vec2 h = vec2(0.17, 0.115);
		vec2 id = floor(s / h);
		vec2 f = (fract(s / h) - 0.5) * h;
		float sec = step(0.55, ih(vec3(id, faz + 3.0)));
		f.y += 0.010 * sin(f.x * 55.0 + id.y);
		float boy = 0.052 * smoothstep(0.0, 0.22, vur);
		float hat = step(abs(f.x), boy) * smoothstep(0.0032, 0.0016, abs(f.y));
		float dk = step(abs(f.x), boy) * smoothstep(0.0024, 0.0010, abs(abs(fract(f.x / 0.017) - 0.5) * 0.017)) * step(abs(f.y), 0.013 * (1.0 - smoothstep(0.5, 0.9, vur)) + 0.002);
		float v = max(hat, dk) * sec * (1.0 - smoothstep(0.60, 1.0, vur));
		c = mix(c, mix(g1, g2, step(vur, 0.35)), v);
		al = max(al, v);
	}
	if (al < 0.02) { discard; }
	ALBEDO = c;
	ALPHA = clamp(al, 0.0, 1.0);
}
"""


static func sozo_saisei(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.8)
	var A := {"RightUpperArm": Vector3(-0.22, -0.62, 0.75), "RightLowerArm": Vector3(0.60, 0.66, 0.45)}
	var B := {"LeftUpperArm": Vector3(0.22, -0.62, 0.75), "LeftLowerArm": Vector3(-0.60, 0.66, 0.45)}
	var A2 := {"RightUpperArm": Vector3(-0.62, -0.72, 0.10), "RightLowerArm": Vector3(-0.35, -0.72, 0.60)}
	var B2 := {"LeftUpperArm": Vector3(0.62, -0.72, 0.10), "LeftLowerArm": Vector3(0.35, -0.72, 0.60)}
	J.poz(pj, c, 1.4, 0.3, [J.K(0.0, 0.14, 0, 8, A, B, LG.FIGHT), J.K(0.25, 0.22, 0, 14, A, B, LG.FIGHT), J.K(0.55, 0.12, 0, -14, A2, B2, LG.FIGHT), J.K(1.05, 0.14, 0, -10, A2, B2, LG.FIGHT), J.K(1.4, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("heal", c.global_position, 0.8)
	Sfx.play("seal", c.global_position, 0.7, 0.6)
	LazyFx.g("Limbs").yenile(c)   # açıklamasındaki "her yara": kopan uzuv, kırık, organ yarası da
	for st in ["poison", "burn", "bleed", "slow", "weak", "armor_break", "armor_broken", "chilled", "shocked"]:
		c.statuses.erase(st)
	pj.heal(c, c.max_hp)
	if c is Player:
		Game.profile["life"] = Aging.lifespan() - 1.0   # ömürden yer: hücrelerin bölünme sayısı sınırlı
		Hud.msg(LazyFx.g("Lang").t("Bütün yaraların kapandı. Ömründen bir yıl gitti."), Color(0.8, 0.7, 1.0), 4.0)
		Buffs.add("sozo_saisei", 10.0, {"armor": 0.92, "_name": "Yaradılış Yenilenmesi", "_desc": "tam iyileşme + 10 sn her sn canın %2'si yenilenir (ömürden yer)"})
	var kc := [c]
	YB._giy(pj, c, YB._golge(DESEN_SH, "iryo_desen", MOR), 9.6, 1.15, 0.75, func() -> bool:
		var x = VFX.canli(kc)
		return x != null and (not x.has_method("is_dead") or not x.is_dead()), func(el: float, ms: ShaderMaterial):
		var w := el                                            # vuruşlar ayrı ayrı: saniyede bir
		ms.set_shader_parameter("vur", clampf(fposmod(w, 1.0) / 0.62, 0.0, 1.0))
		ms.set_shader_parameter("faz", floorf(w)))
	pj.every(10.0, 1.0, func(_i, _k):
		var x: Node3D = VFX.canli(kc)
		if x != null and pj.live(x):
			pj.heal(x, x.max_hp * 0.02), Callable())
