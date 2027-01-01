class_name MurekkepV2
## Efsane Yolu: Sekiz Kuyruk (121-127) ve Mürekkep Ustası (128-136). Hayvanlar plan/blender/kuchiyose/yol_murekkep.py. Oynanış sayıları eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const SU = preload("res://scripts/combat/fx/silah_ustasi.gd")
const K = preload("res://scripts/combat/fx/kuchi_fx.gd")
const KB = preload("res://scripts/combat/fx/kurbaga_v2.gd")
const YB = preload("res://scripts/combat/fx/yilan_yolu_v2b.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const SIY := [Color("07070B"), Color("191A24"), Color("4B5068")]
const KAG := Color("F1ECDD")
const TAKO := [Color("34152E"), Color("864468"), Color("DDA0B0")]
const MOR := [Color("2C0F4A"), Color("8A3FC4"), Color("E9BEFF")]


# ---------------------------------------------------------------- fırça darbesi (şerit malzemesi)
const FIRCA_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.03);
uniform vec3 c1 : source_color = vec3(0.1);
uniform vec3 c2 : source_color = vec3(0.3);
varying float al;
""" + I.GUR + """
void vertex() { al = COLOR.a; }
void fragment() {
	float y = abs(UV.y * 2.0 - 1.0), s = UV.x;
	float kil = ivn(vec3(UV.y * 26.0, s * 2.2, 1.0)) * 0.65 + ivn(vec3(UV.y * 60.0, s * 5.0, 4.0)) * 0.35;      // kıl izleri
	float is = smoothstep(0.0, 0.10, s);                                      // başta ıslak, sona doğru kurur
	float esik = 0.18 + 0.42 * smoothstep(0.35, 1.0, s) + (1.0 - al) * 0.6;
	if (kil < esik - (1.0 - y) * 0.16 || y > 0.86 + 0.14 * kil) { discard; }
	vec3 c = mix(c0, c1, smoothstep(0.45, 0.75, kil));
	c = mix(c, c2, smoothstep(0.80, 0.90, kil) * is * 0.8);
	ALBEDO = c;
	ALPHA = 0.96;
}
"""


static func _firca_m(pal := SIY) -> ShaderMaterial:
	return I.cached("mrk_firca" + pal[1].to_html(), func(): return Y._mal(FIRCA_SH, "mrk_firca", pal))


static func _darbe(pj, dur: float, en: float, yol: Callable, kw := {}) -> MeshInstance3D:
	var x: MeshInstance3D = I.serit(pj, dur, en, SIY, yol, kw)
	x.material_override = _firca_m(kw.get("pal", SIY))
	return x


static func _m(ad: String) -> MeshInstance3D:
	return KB.yontu(ad, SIY, KAG, KAG, Color("343A52"), 0.55, 0, "yol_murekkep")


static func _damla(pj, p: Vector3, d: Vector3, n: int, hiz := 4.0, s := 0.12, pal := SIY) -> void:   # ağır mürekkep damlaları
	var T := []
	for i in n:
		T.append([(d + Vector3(randf_range(-1, 1), randf_range(-0.2, 1.0), randf_range(-1, 1)) * 0.75).normalized() * hiz * randf_range(0.5, 1.2), randf_range(0.55, 1.3) * s])
	var yr: float = pj.gp(p).y + 0.04
	KB._damlalar(pj, pal, n, 0.80, func(i: int, el: float) -> Array:
		var v: Vector3 = T[i][0]
		var q := p + v * el + Vector3.DOWN * 7.5 * el * el
		var k: float = float(T[i][1]) * (1.0 - smoothstep(0.55, 0.80, el))
		if q.y < yr:
			return [Transform3D(Basis.from_scale(Vector3(k * 2.2, k * 0.12, k * 2.2)), Vector3(q.x, yr, q.z)), 0.5, 1.0]
		return [Transform3D(KB._yb(v + Vector3.DOWN * 15.0 * el, Vector3.RIGHT) * Basis.from_scale(Vector3(k, k * 1.7, k)), q), 0.5, 1.0])


static func _leke(pj, at: Vector3, r: float, dur: float, acil := 0.5) -> void:
	KB._gol(pj, pj.gp(at), r, dur, SIY, 0.0, acil)


# ---------------------------------------------------------------- vantuzlu kol: canlı boru + iç yüzünde vantuzlar
static func _kol(pj, dur: float, n: int, yol: Callable, r0: float, pal := TAKO, sayi := 14, al := Callable()) -> void:
	KB.teller(pj, dur, n, yol, func(_k: int, s: float) -> float: return r0 * (1.0 - 0.80 * pow(s, 0.85)) * sqrt(maxf(0.0, 1.0 - pow(s, 7.0))) + 0.002, KB.tel_m(pal, 1.0), al, 1.0, 9)
	if sayi <= 0:
		return
	var bel := {}
	var vm: Material = KB.yontu("vantuz", [pal[1], pal[2].lerp(Color.WHITE, 0.25), Color("FFF4EA")], pal[0], pal[1], Color.WHITE, 0.5, 0, "yol_murekkep").material_override
	var x: MultiMeshInstance3D = I.suru(pj, K.parca("yol_murekkep", "vantuz", 0).mesh, pal, n * sayi, dur, func(i: int, u: float) -> Array:
		var k: int = i / sayi
		var el := u * dur
		if not bel.has(k) or bel[k][0] != el:
			bel[k] = [el, yol.call(k, el)]
		var P: Array = bel[k][1]
		var m := P.size()
		var a: float = al.call(el) if al.is_valid() else 1.0
		if m < 5 or a < 0.3:
			return SU._gizli()
		var s := lerpf(0.10, 0.94, (i % sayi) / float(maxi(1, sayi - 1)))
		var w := clampi(int(s * (m - 1)), 2, m - 3)
		var p: Vector3 = (P[w] as Vector3).lerp(P[w + 1], s * (m - 1) - floorf(s * (m - 1)))
		var t := ((P[w + 1] as Vector3) - (P[w - 1] as Vector3))
		if t.length() < 0.001:
			return SU._gizli()
		t = t.normalized()
		var ic := (P[w + 2] as Vector3) + (P[w - 2] as Vector3) - (P[w] as Vector3) * 2.0          # kıvrımın içi
		ic -= t * ic.dot(t)
		ic = (ic.normalized() if ic.length() > 0.004 else Vector3.DOWN) + Vector3.DOWN * 0.25
		ic = (ic - t * ic.dot(t)).normalized()
		var r := r0 * (1.0 - 0.86 * pow(s, 0.85)) + 0.012
		var b := KB._yb(ic, t)
		var yn := t.cross(ic) * (0.34 if i % 2 == 0 else -0.34) * r
		return [Transform3D(b * Basis.from_scale(Vector3.ONE * r * 0.95), p + ic * r * 0.74 + yn), 0.5, 1.0])
	x.material_override = vm


# ================================================================== SEKİZ KUYRUK
const PERDE_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
uniform float el = 0.0;
varying vec2 q;
""" + I.GUR + """
void vertex() {
	float s = UV.x, v = UV.y;                              // s yay boyunca, v 0 üst .. 1 alt
	float ac = 1.0 - pow(1.0 - clamp(el / 0.42, 0.0, 1.0), 2.2);
	float th = mix(-1.05, 1.05, s) + (1.0 - ac) * 0.9;
	float r = mix(0.6, 8.6, ac) * (0.86 + 0.14 * cos(th * 1.7)) + sin(s * 13.0 + el * 5.0) * 0.28 * ac;
	float dus = max(0.0, el - 0.22);
	float ust = 1.55 + 1.15 * sin(ac * 1.9) - 3.4 * dus * dus;
	float lob = 0.45 + 0.75 * pow(ivn(vec3(s * 9.0, 3.0, 1.0)), 1.6) * smoothstep(0.1, 0.8, el);          // alt kenar loblarla uzar
	float boy = (0.5 + 1.25 * ac) * mix(1.0, lob + 0.45, v);
	float y = ust - v * boy;
	r += v * 0.35 * sin(el * 7.0 + s * 6.0);
	VERTEX = vec3(sin(th) * r, y, -cos(th) * r);
	q = UV;
}
void fragment() {
	float nx = q.x * 17.0, uz = smoothstep(0.05, 0.75, el), lb = 0.0, pr = 0.0;
	for (int i = -1; i <= 1; i++) {                                                        // yapışkan loblar: her biri kendi boyunda, ucu yuvarlak
		float id = floor(nx) + float(i), h = ih(vec3(id, 1.0, 2.0)), g = ih(vec3(id, 4.0, 2.0));
		float a = (nx - id - 0.5 - (g - 0.5) * 0.5) / (0.30 + 0.34 * g);
		float e = (0.10 + 0.42 * h * h * uz + 0.10 * uz) * exp(-a * a * 1.7);
		if (e > lb) { lb = e; pr = a; }
	}
	lb += 0.46 + 0.05 * sin(q.x * 11.0);
	float yir = ivn(vec3(q.x * 26.0, q.y * 2.0 - el * 1.5, 2.0));                              // aşağı akan çizgiler
	float bit = smoothstep(0.60, 1.05, el);
	float yrt = ivn(vec3(q.x * 13.0, q.y * 1.6 + el * 0.8, 7.0));
	if (q.y > lb || q.y < 0.05 + 0.10 * ivn(vec3(q.x * 14.0, 1.0, 5.0)) || yrt < bit * 0.95) { discard; }
	vec3 c = mix(vec3(0.012, 0.010, 0.022), vec3(0.055, 0.035, 0.09), smoothstep(0.42, 0.55, yir));
	c = mix(c, vec3(0.30, 0.13, 0.47), smoothstep(0.62, 0.68, yir) * smoothstep(0.10, 0.45, q.y));                       // içteki mor yansıma
	c = mix(c, vec3(0.42, 0.20, 0.62), smoothstep(0.10, 0.045, abs(pr + 0.42)) * smoothstep(0.42, 0.60, q.y) * step(q.y, lb - 0.05));   // lobun parlak yanı
	c = mix(c, vec3(0.86, 0.74, 0.98), smoothstep(0.045, 0.02, abs(lb - q.y - 0.055)) * smoothstep(0.5, 0.2, abs(pr + 0.15)));      // uçtaki ıslak parıltı
	ALBEDO = c;
}
"""


static func _izgara(nx: int, ny: int) -> ArrayMesh:
	return I.cached("mrk_iz%d_%d" % [nx, ny], func() -> ArrayMesh:
		var p := PlaneMesh.new()
		p.size = Vector2(1, 1)
		p.subdivide_width = nx
		p.subdivide_depth = ny
		var a := ArrayMesh.new()
		a.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, p.get_mesh_arrays())
		return a)


static func hachibi_murekkep(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var d: Vector3 = pj.fwd(c, t)
	var A := {"RightUpperArm": Vector3(-0.55, -0.65, -0.52), "RightLowerArm": Vector3(-0.35, -0.55, -0.75)}
	var B := {"LeftUpperArm": Vector3(0.55, -0.65, -0.52), "LeftLowerArm": Vector3(0.35, -0.55, -0.75)}
	J.poz(pj, c, 1.0, 0.05, [J.K(0.0, 0.30, 0, -20, A, B, LG.FIGHT), J.K(0.08, 0.42, -26, 34, A, B, LG.STEPIN), J.K(0.36, 0.42, 26, 32, A, B, LG.STEPIN), J.K(0.62, 0.30, 12, 14, J.G_R, J.G_L, LG.FIGHT), J.K(1.0, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var kc := [c]
	var m := ShaderMaterial.new()
	m.shader = I.cached("mrk_perde", func():
		var s: Shader = Shader.new()
		s.code = Game.sh(PERDE_SH)
		return s)
	var x: MeshInstance3D = I.mi(_izgara(56, 12), m)
	x.extra_cull_margin = 12.0
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	I.koy(pj, x, pj.gp(c.global_position))
	x.global_basis = Basis.looking_at(d, UP)
	var tw := x.create_tween()
	tw.tween_method(func(v: float): m.set_shader_parameter("el", v), 0.0, 1.10, 1.10)
	tw.tween_callback(x.queue_free)
	var sg := d.cross(UP)
	KB.teller(pj, 0.46, 4, func(k: int, el: float) -> Array:                       # ağızdan perdeye giden kalın kök
		var y = VFX.canli(kc)
		if y == null:
			return []
		var o: Vector3 = pj._mouth_pos(y) + d * 0.12
		var a := lerpf(-1.0, 1.0, clampf(el / 0.40, 0.0, 1.0)) * 0.9
		var u := (d * cos(a) + sg * sin(a))
		var L := minf(1.0, el / 0.14) * 4.2
		var P := []
		for i in 10:
			var s := i / 9.0
			P.append(o + u * L * s + sg * (k - 1.5) * 0.16 * s * L * 0.5 + UP * (0.35 * sin(s * 2.4) - 0.5 * s * s))
		return P, func(k: int, s: float) -> float: return 0.05 + 0.13 * s * (0.8 + 0.2 * sin(k * 2.0)), KB.tel_m([Color("050409"), Color("1B1228"), Color("7650A0")], 1.0), func(el: float) -> float: return 1.0 - smoothstep(0.34, 0.46, el), 1.0, 7)
	KB._damlalar(pj, SIY, 1, 0.12, func(_i: int, el: float) -> Array:                 # yanakta toplanan yoğun damla
		var y = VFX.canli(kc)
		if y == null:
			return SU._gizli()
		var s := 0.20 * sin(clampf(el / 0.12, 0.0, 1.0) * PI * 0.7)
		return [Transform3D(KB._yb(d, UP) * Basis.from_scale(Vector3(s, s, s)), pj._mouth_pos(y) + d * 0.08), 0.5, 1.0])
	for i in 5:
		var a := lerpf(-0.8, 0.8, i / 4.0)
		var q: Vector3 = c.global_position + (d * cos(a) + sg * sin(a)) * (6.6 + 1.0 * sin(i * 2.1))
		pj.after(0.72 + 0.04 * i, func(): _leke(pj, q, 1.5 + 0.4 * sin(i * 1.7), 3.0, 0.5))
	for e in pj.enemies_near(c, c.global_position + d * 7.0, 7.0):
		pj.st(e, "slow", 3.0)
		if e.has_method("lose_target"):
			e.lose_target(3.0)
		pj.after(0.25, func(): _yuze(pj, e, 2.6))
	Sfx.play("water", c.global_position, 0.7)


## Yalnız etkilenende: yüzüne yapışıp aşağı uzayan loblar; oyuncuysa ekranın kenarında leke
const KENAR_SH := """
shader_type canvas_item;
uniform float a = 0.0;
""" + I.GUR + """
void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	float ke = max(abs(q.x), abs(q.y) * 0.96);
	float n = ivn(vec3(UV * vec2(7.0, 4.0), 1.0)) * 0.6 + ivn(vec3(UV.x * 26.0, UV.y * 3.0 - TIME * 0.12, 5.0)) * 0.4;
	float m = smoothstep(0.0, 0.03, ke + n * 0.42 - 1.16 + 0.20 * (a - 1.0) * 2.0);
	COLOR = vec4(mix(vec3(0.02, 0.015, 0.035), vec3(0.16, 0.09, 0.24), smoothstep(0.7, 0.8, n)), m * 0.96 * step(0.01, a));
}
"""


static func _yuze(pj, e, dur: float) -> void:
	if not pj.live(e):
		return
	var ke := [e]
	KB.teller(pj, dur, 6, func(k: int, el: float) -> Array:
		var x = VFX.canli(ke)
		if x == null or not pj.live(x):
			return []
		var fd: Vector3 = x.face_dir() if x.has_method("face_dir") else Vector3.FORWARD
		var sg := fd.cross(UP)
		var by := I.boy(x) / 1.8
		var o: Vector3 = KB._bas(x) + (fd * 0.115 + sg * (k - 2.5) * 0.042 + UP * 0.035 * sin(k * 2.3)) * by
		var L := (0.05 + 0.15 * (0.6 + 0.4 * sin(k * 1.9)) * smoothstep(0.0, 1.2, el)) * by
		var P := []
		for i in 6:
			P.append(o + Vector3.DOWN * L * i / 5.0 + fd * 0.012 * sin(i * 1.4))
		return P, func(_k: int, s: float) -> float: return 0.020 + 0.012 * smoothstep(0.6, 1.0, s) * (1.0 - smoothstep(0.94, 1.0, s)), KB.tel_m(SIY, 1.0), func(el: float) -> float: return 1.0 - smoothstep(dur - 0.5, dur, el), 1.0, 6)
	if e is Player:
		var cl := CanvasLayer.new()
		cl.layer = 5
		var r := ColorRect.new()
		r.set_anchors_preset(Control.PRESET_FULL_RECT)
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var m := ShaderMaterial.new()
		m.shader = I.cached("mrk_kenar", func():
			var s: Shader = Shader.new()
			s.code = Game.sh(KENAR_SH)
			return s)
		r.material = m
		cl.add_child(r)
		pj.get_tree().current_scene.add_child(cl)
		var tw := cl.create_tween()
		tw.tween_method(func(v: float): m.set_shader_parameter("a", v), 0.0, 1.0, 0.15)
		tw.tween_interval(dur - 0.8)
		tw.tween_method(func(v: float): m.set_shader_parameter("a", v), 1.0, 0.0, 0.65)
		tw.tween_callback(cl.queue_free)


# ------------------------------------------------------------------ 122 Takoashi Bunshin
static func _burgu(at: Vector3, el: float, ac: float, h: float, donus: float) -> Array:   # yerde kıvrık → halka halka yükselen → beden
	var P := []
	for i in 34:
		var s := i / 33.0
		var a := s * TAU * donus + el * 3.0
		var yat := 0.95 * (1.0 - s * 0.85)                                       # yerdeki kıvrım yarıçapı
		var dik := (0.40 - 0.18 * sin(s * PI) + 0.10 * smoothstep(0.75, 0.9, s)) * (1.0 - smoothstep(0.92, 1.0, s) * 0.8)
		var r := lerpf(yat, dik, ac)
		P.append(at + Vector3(cos(a) * r, 0.10 + h * s * ac + 0.05 * sin(a * 2.0) * (1.0 - ac), sin(a) * r))
	return P


static func takoashi_bunshin_no_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.6)
	var A := {"RightUpperArm": Vector3(-0.35, -0.80, 0.45), "RightLowerArm": Vector3(-0.15, -0.85, 0.50)}
	var A2 := {"RightUpperArm": Vector3(-0.75, 0.15, 0.60), "RightLowerArm": Vector3(-0.55, 0.75, 0.35)}
	J.poz(pj, c, 0.95, 0.35, [J.K(0.0, 0.34, -14, 26, A, J.G_L, LG.LOW), J.K(0.12, 0.46, -18, 32, A, J.G_L, LG.LOW), J.K(0.36, 0.20, -20, -6, A2, J.G_L, LG.FIGHT), J.K(0.62, 0.20, -20, -4, A2, J.G_L, LG.FIGHT), J.K(0.95, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var at: Vector3 = pj.gp(c.global_position + c.face_dir().cross(UP) * 3.0)
	var h := I.boy(c) * 0.98
	_kol(pj, 0.62, 1, func(_k: int, el: float) -> Array: return _burgu(at, el, smoothstep(0.10, 0.38, el), h, 3.2), 0.17, TAKO, 22, func(el: float) -> float: return smoothstep(-0.05, 0.10, el) * (1.0 - smoothstep(0.42, 0.62, el)))
	_leke(pj, at, 1.0, 0.9, 0.2)
	pj.after(0.35, func():
		if not pj.live(c):
			return
		var g: Node3D = I.kopya(pj, c, TAKO, {"fade": 1.0})                         # kol bacak ve omuza dönüşür
		if g != null:
			g.global_position = at
			I.kop_git(g, "fade", 1.0, 0.0, 0.30)
			I.sil(g, 0.34)
		var cl = pj.decoy(c, at, 12.0, func(p):
			var pj2 = PathJutsu.get_pinst()
			if pj2 == null:
				return
			var b: Vector3 = pj2.gp(p)
			_kol(pj2, 0.80, 1, func(_k: int, el: float) -> Array: return _burgu(b, -el * 2.0, 1.0 - smoothstep(0.10, 0.62, el), h, 3.2), 0.17, TAKO, 22, func(el: float) -> float: return 1.0 - smoothstep(0.52, 0.80, el))
			_damla(pj2, b + UP * 0.9, UP, 9, 3.0, 0.10, TAKO)
			_leke(pj2, b, 1.2, 1.2, 0.4))
		if cl:
			cl.set_meta("no_smoke", true))
	Sfx.play("water", at, 0.9)


# ------------------------------------------------------------------ 123 Bijū Rariatto
const ELEK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
varying float al;
""" + I.GUR + """
float kir(float x, float t) { float i = floor(x); return mix(ih(vec3(i, t, 1.0)), ih(vec3(i + 1.0, t, 1.0)), fract(x)); }
void vertex() { al = COLOR.a; }
void fragment() {
	float y = UV.y, s = UV.x, f = floor(TIME * 20.0), b = 0.0, k = 0.0;
	float kn = sin(clamp(s, 0.02, 0.98) * 3.14159);
	for (int i = 0; i < 4; i++) {                                             // dört kırık kol: ana hat kalın, yan dallar incelir
		float fi = float(i), yy = 0.16 + 0.17 * fi + (kir(s * (9.0 + 3.0 * fi) + fi * 7.0, f + fi * 13.0) - 0.5) * (0.16 + 0.14 * fi);
		float w = (i == 0 ? 0.105 : 0.060 - 0.010 * fi) * kn * (0.6 + 0.8 * kir(s * 7.0 + fi, f + 3.0));
		float d = abs(y - yy);
		b = max(b, step(d, w));
		k = max(k, step(d, w * 0.45));
	}
	float bag = step(abs(fract(s * 6.0 + kir(y * 5.0, f) * 0.6) - 0.5), 0.018 + 0.02 * kir(s * 6.0, f)) * step(0.12, y) * step(y, 0.70);     // kollar arası atlama
	b = max(b, bag);
	if (b < 0.5 || kir(s * 11.0, f + 9.0) > al * 1.3) { discard; }
	ALBEDO = mix(mix(vec3(0.09, 0.30, 0.86), vec3(0.24, 0.62, 1.0), smoothstep(0.8, 0.1, y)), vec3(0.93, 0.99, 1.0) * 1.35, k);
}
"""


static func _elek_m() -> ShaderMaterial:
	return I.cached("mrk_elek_m", func():
		var m := ShaderMaterial.new()
		m.shader = Shader.new()
		m.shader.code = Game.sh(ELEK_SH)
		return m)


static func hachibi_lariat(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var d: Vector3 = pj.fwd(c, t)
	var sg := d.cross(UP).normalized()
	var YAN := {"RightUpperArm": Vector3(-0.96, 0.05, -0.25), "RightLowerArm": Vector3(-0.98, 0.10, 0.10)}
	var SAV := {"RightUpperArm": Vector3(-0.45, 0.08, 0.90), "RightLowerArm": Vector3(-0.10, 0.10, 0.99)}
	var SOL := {"LeftUpperArm": Vector3(0.85, -0.30, -0.45), "LeftLowerArm": Vector3(0.60, 0.15, -0.78)}
	J.poz(pj, c, 1.05, 0.3, [J.K(0.0, 0.30, -34, 14, YAN, SOL, LG.SHIFT), J.K(0.16, 0.42, -52, 26, YAN, SOL, LG.LOW), J.K(0.30, 0.40, 28, 24, SAV, SOL, LG.STEPIN), J.K(0.52, 0.42, 46, 16, SAV, SOL, LG.STEPIN), J.K(1.05, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	c.velocity = d * 14.0 + Vector3(0, c.velocity.y, 0)
	var kc := [c]
	var ey := I.serit(pj, 0.62, 0.42, SIY, func(u: float) -> Array:                    # koldaki akım kabuğu
		var x = VFX.canli(kc)
		if x == null:
			return []
		var a := I.kemik(x, "RightUpperArm", 0.78)
		var b := I.kemik(x, "RightHand", 0.7)
		var P := []
		for i in 8:
			P.append(a.lerp(b + (b - a).normalized() * 0.25, i / 7.0) + UP * 0.05 * sin(i * 2.0 + u * 60.0))
		return P, {"incel": 0.4})
	ey.material_override = _elek_m()
	var S := {"o": c.global_position}
	var X := [0.0]
	var ust := I.serit(pj, 0.72, 0.62, SIY, func(u: float) -> Array:                   # mavi üst yay
		var el := u * 0.72
		var x = VFX.canli(kc)
		if x != null and el < 0.36:
			S["o"] = x.global_position
		var o: Vector3 = (S["o"] as Vector3) + UP * 1.55
		var on := smoothstep(0.14, 0.34, el)
		var ar := smoothstep(0.30, 0.66, el)
		var ay := smoothstep(0.34, 0.70, el)
		if on < 0.05:
			return []
		var P := []
		for i in 20:
			var a := lerpf(-1.75 + 2.4 * ar, -1.75 + 3.4 * on, i / 19.0)
			P.append(o + (d * cos(a) + sg * -sin(a)) * (2.1 + 0.9 * ay) + UP * ((a + 0.2) * -0.30 * (1.0 + 2.2 * ay)))
		return P, {"sa": func(u: float, _s: float) -> float: return 1.0 - smoothstep(0.75, 1.0, u), "incel": 0.8})
	ust.material_override = _elek_m()
	_kol(pj, 1.10, 1, func(_k: int, el: float) -> Array:                              # mor organik alt yay: ağır kol sonradan döner
		var x = VFX.canli(kc)
		if x == null:
			return []
		var o := I.kemik(x, "UpperChest", 0.72) + sg * -0.10 - d * 0.10
		var on := smoothstep(0.02, 0.18, el)
		var a := lerpf(2.5, -0.95, smoothstep(0.15, 0.42, el)) + 2.9 * smoothstep(0.68, 1.05, el)
		var uz := 3.0 * on * (1.0 - 0.80 * smoothstep(0.80, 1.10, el))
		var P := []
		for i in 24:
			var s := i / 23.0
			var b := a + (1.05 * smoothstep(0.15, 0.34, el) * (1.0 - smoothstep(0.42, 0.60, el)) + 0.35 * sin(el * 6.0)) * s * s
			P.append(o + (d * cos(b) + sg * -sin(b)) * uz * s + UP * (-0.75 * sin(s * 2.2) * on + 0.5 * s * s * (0.4 + b * 0.18)))
		return P, 0.21, TAKO, 13)
	pj.after(0.3, func():
		if not pj.live(c):
			return
		var L = Combat.hit_zone(c, c.global_position, d, 4.0, 120.0, 2.5, pj.inf(c, "hachibi_lariat", 2.2, {"knock": 18.0, "launch": 8.0, "kind": "heavy", "element": "raiton", "hitstop": 0.12}))
		for e in L:
			if is_instance_valid(e):
				var p: Vector3 = e.global_position + UP * I.boy(e) * 0.6 - d * 0.4            # iki iz X biçiminde ayrılır
				for w in 2:
					var y := (sg * (1.0 if w == 0 else -1.0) + UP * 0.85).normalized()
					var q := I.serit(pj, 0.34, 0.42, SIY, func(u: float) -> Array:
						var P := []
						var e2 := 1.0 - pow(1.0 - u, 3.0)
						for i in 9:
							P.append(p + y * lerpf(-1.5 + 1.2 * u, 1.5 + 0.5 * u, i / 8.0) + (sg * (1.0 if w == 0 else -1.0)) * 0.30 * e2 - d * 0.1 * w)
						return P, {"sa": func(u: float, _s: float) -> float: return 1.0 - u * u})
					q.material_override = _elek_m() if w == 0 else KB.tel_m(TAKO, 1.0)
		pj.shake(0.6))
	Sfx.play("punch", c.global_position, 0.7)


# ------------------------------------------------------------------ 124 Takoashi Ude: biri döver, biri dolanır
static func hachibi_ahtapot_kollari(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 14.0)
	var dmg := float(pj.inf(c, "hachibi_ahtapot_kollari", 0.8, {}).get("dmg", 30.0))
	var A := {"RightUpperArm": Vector3(-0.70, -0.55, -0.40), "RightLowerArm": Vector3(-0.45, -0.45, 0.65)}
	var B := {"LeftUpperArm": Vector3(0.70, -0.55, -0.40), "LeftLowerArm": Vector3(0.45, -0.45, 0.65)}
	J.poz(pj, c, 1.6, 0.3, [J.K(0.0, 0.30, 0, 20, A, B, LG.LOW), J.K(0.12, 0.52, 0, 36, A, B, LG.LOW), J.K(0.34, 0.46, 0, 24, A, B, LG.LOW), J.K(1.15, 0.44, 0, 22, A, B, LG.LOW), J.K(1.6, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var kc := [c]
	for k in 3:
		var kk := k
		pj.after(0.1 + k * 0.18, func():
			if pj.live(c):
				_ude(pj, kc, tt, kk, dmg))
	pj.shake(0.4)
	Sfx.play("earth", c.global_position, 0.7)


## Tek kol: uzanır, yakalar (bağ 1 sn), geri çekerken yakaladığını taşır, yere çarpar
static func _ude(pj, kc: Array, tt, k: int, dmg: float) -> void:
	var c: Node3D = kc[0]
	const OL := 0.6                                                           # ölçek: insan boyu
	var hed: Node3D = tt if tt and pj.live(tt) else null
	var aim: Vector3 = (hed.global_position if hed else c.global_position + c.face_dir() * 9.0) + Vector3(randf_range(-1.5, 1.5), 0, randf_range(-1.5, 1.5))
	var bh := (1.7 + k * 0.15) * 0.7
	var kt := [hed]
	var goal := func() -> Vector3:
		var h = VFX.canli(kt) if hed != null else null
		return h.global_position + UP * float(h.height) * 0.5 if h != null and pj.live(h) else aim
	var out := clampf((c.global_position + UP * bh).distance_to(goal.call()) / 90.0, 0.2, 0.55)
	var S := {"yak": null, "son": goal.call(), "vur": -1.0, "vp": Vector3.ZERO, "g": goal.call()}
	var dolan := k == 1                                                         # ortadaki hedefin arkasından dolanır, ötekiler tepeden vurur
	var w: float = [-1.0, 1.0, -0.35][k]
	var T0 := out + 0.2
	var T1 := T0 + 0.45
	Sfx.play("whoosh", c.global_position, 0.6)
	_kol(pj, T1 + 0.55, 1, func(_i: int, el: float) -> Array:
		var y = VFX.canli(kc)
		if y == null:
			return []
		var fd: Vector3 = y.face_dir()
		var sg := fd.cross(UP)
		var o := I.kemik(y, "UpperChest", 0.72) - fd * 0.14 + sg * 0.12 * w - UP * 0.10 * k
		if el < T0:
			S["g"] = goal.call()
		var g: Vector3 = S["g"]
		var e := ease(clampf(el / out, 0.0, 1.0), 0.4)
		var ge := smoothstep(T0, T1, el)
		var L := maxf(o.distance_to(g), 0.5)
		var yn := ((g - o) * Vector3(1, 0, 1)).normalized()
		var ys := yn.cross(UP)
		var top := o + UP * (1.5 + 0.35 * k) - yn * 0.55 + ys * w * 1.9             # önce yukarı-geri kavis
		var ucu := g
		if S["vur"] >= 0.0:
			var z := smoothstep(0.0, 0.45, el - float(S["vur"]) - 0.10)
			ucu = (S["vp"] as Vector3).lerp(o + UP * 0.5, z)
		elif el > T0:
			ucu = g.lerp(o + yn * minf(L, 1.6) + UP * 1.5, sin(ge * PI) * 0.75)         # kaldırıp geri çarpar
			ucu = ucu.lerp(S["yer"] if S.has("yer") else g, smoothstep(0.72, 1.0, ge))
		var uz := e if S["vur"] < 0.0 else 1.0 - 0.9 * smoothstep(0.15, 0.55, el - float(S["vur"]))
		if uz < 0.04:
			return []
		var orta := o.lerp(ucu, 0.55) + UP * (L * (0.18 + 0.10 * k) + 0.5) + ys * w * 1.6
		var P := []
		for i in 30:
			var s := i / 29.0
			var u := s * uz
			var a := o.lerp(top, u).lerp(top.lerp(orta, u), u)
			var b := top.lerp(orta, u).lerp(orta.lerp(ucu, u), u)
			var p := a.lerp(b, u)
			p += (ys * sin(el * 8.0 + s * 6.0) + UP * cos(el * 7.0 + s * 5.0)) * 0.11 * sin(s * PI)
			if dolan and s > 0.66 and e > 0.75 and S["vur"] < 0.0:                       # arkasından sarılır, sıkar, gevşer
				var q := (s - 0.66) / 0.34
				var sk := 0.52 - 0.13 * smoothstep(out, out + 0.12, el)
				var an := -1.2 + q * TAU * 1.25
				p = p.lerp(ucu + (yn * -cos(an) + ys * sin(an)) * sk + UP * (0.25 - 0.55 * q), smoothstep(0.0, 0.25, q) * smoothstep(0.75, 1.0, e))
			elif S["vur"] >= 0.0 and s > 0.70:                                          # yere vuran uç yassılaşıp yatar
				var q2 := (s - 0.70) / 0.30
				var ya := 1.0 - smoothstep(0.10, 0.30, el - float(S["vur"]))
				p = p.lerp((S["vp"] as Vector3) + yn * (q2 - 0.5) * 1.5 + UP * 0.09, ya * smoothstep(0.0, 0.3, q2))
			P.append(p)
		return P, 0.23 + 0.03 * k, TAKO, 14)
	pj.after(out, func():                                                          # yakalama
		var y = VFX.canli(kc)
		if y == null or not is_instance_valid(y):
			return
		var g: Vector3 = goal.call()
		for f in Combat.hit_sphere(y, g, 2.2 * OL, {"dmg": dmg * 0.25, "element": "raiton", "knock": 0.0, "kind": "light"}):
			if not BijuuArts._is_giant(f):
				BijuuArts._bind(f, 1.0)
				S["yak"] = [f]
				break)
	pj.after(T0, func():
		if S["yak"] == null:
			return
		pj.every(0.45, 1.0 / 60.0, func(_i, kf):                                       # yakalanan ucun yanında taşınır
			var f = VFX.canli(S["yak"])
			var y = VFX.canli(kc)
			if f == null or y == null:
				return
			var bas: Vector3 = y.global_position + UP * bh
			var e2: float = 1.0 - ease(clampf(float(kf), 0.0, 1.0), 1.8)
			f.global_position = bas.lerp(S["g"], e2) - UP * float(f.height) * 0.5
			S["yer"] = pj.gp(f.global_position)
			if f is CharacterBody3D:
				f.velocity = Vector3.ZERO, Callable()))
	pj.after(T1, func():                                                           # çarpma
		var y = VFX.canli(kc)
		if y == null or not is_instance_valid(y):
			return
		var f = VFX.canli(S["yak"]) if S["yak"] != null else null
		var p: Vector3 = f.global_position if f != null else y.global_position + BijuuArts._fwd(y) * 2.5 * OL
		S["vp"] = pj.gp(p)
		S["vur"] = T1
		_cakil(pj, pj.gp(p), (pj.gp(p) - y.global_position))
		Combat.hit_sphere(y, p + UP * OL, 3.5 * OL, {"dmg": dmg * 0.5, "element": "raiton", "knock": 26.0, "launch": 14.0, "kind": "heavy", "hitstop": 0.12})
		Sfx.play("hit_heavy", p, 0.7)
		pj.shake(0.7))


static func _cakil(pj, p: Vector3, y: Vector3) -> void:   # uzun, tek yönlü çöküntü
	var yn := (y * Vector3(1, 0, 1)).normalized()
	I.leke(pj, p, 0.75, [Color("2A1C16"), Color("5B4334"), Color("8C6C54")], 0.05, 3.0, 0.8, yn * 1.4)
	LazyFx.g("KapiV2")._dilim(pj, p, 7, 1.15, 0.55, 2.4, yn, 1.6)
	LazyFx.g("KapiV2")._alcak_toz(pj, p, 5, 1.3, 0.7)


# ------------------------------------------------------------------ 125 Nanatō Ranbu
const CELIK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
varying float al;
""" + I.GUR + """
void vertex() { al = COLOR.a; }
void fragment() {
	float s = UV.x, y = UV.y;
	float en = pow(s, 1.3) * smoothstep(1.0, 0.90, s);                          // kuyrukta kıl, başta geniş, uçta sivri
	float kes = ivn(vec3(y * 15.0, s * 2.5, 2.0));
	if (y > en || kes < 0.62 * (1.0 - s) + 0.45 * smoothstep(0.35, 1.0, y / max(en, 0.01)) - 0.06 + 0.7 * (1.0 - al)) { discard; }
	float k = y / max(en, 0.01);
	vec3 c = mix(vec3(1.0) * 1.3, vec3(0.36, 0.58, 0.86), smoothstep(0.16, 0.24, k));
	c = mix(c, vec3(0.10, 0.17, 0.36), smoothstep(0.50, 0.62, k));
	ALBEDO = c;
	ALPHA = mix(1.0, 0.75, smoothstep(0.2, 0.6, k));
}
"""


static func _celik(pj, dur: float, en: float, yol: Callable) -> void:
	var x := I.serit(pj, dur, en, SIY, yol, {"incel": 0.0, "sa": func(u: float, _s: float) -> float: return 1.0 - smoothstep(0.35, 1.0, u)})
	x.material_override = I.cached("mrk_celik_m", func():
		var m := ShaderMaterial.new()
		m.shader = Shader.new()
		m.shader.code = Game.sh(CELIK_SH)
		return m)


static func hachibi_yedi_kilic(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 1.3)
	# Nanatō şart (need weapon:nanato): gerçek yedi kılıç gövdede, beden iki tur breakdance dönüşü
	LazyFx.g("NanatoFX").draw_real(c)
	LazyFx.g("NanatoFX").play_step(c, 3, 0.85)
	var kc := [c]
	pj.every(1.2, 0.15, func(i, k):
		var y: Node3D = VFX.canli(kc)
		if not pj.live(y):
			return
		var o: Vector3 = y.global_position
		var f: Vector3 = (y.face_dir() * Vector3(1, 0, 1)).normalized()
		var sg := f.cross(UP)
		var a0: float = float(k) * TAU * 5.0
		var h: float = [0.45, 1.05, 1.60][int(i) % 3]                          # üç yükseklik sırayla
		var eg: float = [0.10, -0.16, 0.24][int(i) % 3]
		for j in 2:
			var r := 2.65 - 0.34 * j
			var a1 := a0 + j * 2.5
			_celik(pj, 0.30, 0.34 - 0.10 * j, func(u: float) -> Array:
				var on := clampf(u / 0.35, 0.0, 1.0)
				var P := []
				for q in 16:
					var a := a1 + 1.75 * on * q / 15.0
					P.append(o + UP * (h + eg * sin(a - a0) * r * 0.5) + (f * cos(a) + sg * sin(a)) * r)
				return P)
		for e in pj.hit(y, o + UP, 3.2, pj.inf(y, "hachibi_yedi_kilic", 0.35, {"knock": 4.0, "kind": "light", "bleed": 1.5})):
			if is_instance_valid(e):                                          # vuran kılıcın ucu kısa süre beyaz
				var p: Vector3 = e.global_position + UP * h
				var ys := (p - o).cross(UP).normalized()
				LazyFx.g("IntonV2").ciz(pj, p - ys * 0.42 + UP * eg, p + ys * 0.42 - UP * eg, 0.16, 0.12, [Color("8FA0B8"), Color("FFFFFF"), Color("FFFFFF")]), func():
		var y: Node3D = VFX.canli(kc)
		if y == null or not pj.live(y):
			return
		for j in 7:                                                          # duruşta yedi ağız yeniden ayrılır
			var a := lerpf(-1.9, 1.9, j / 6.0)
			var fd: Vector3 = y.face_dir()
			var yn := (fd.cross(UP) * sin(a) + UP * cos(a) * 0.8 + fd * 0.35).normalized()
			var o2: Vector3 = y.global_position + UP * 1.1
			LazyFx.g("IntonV2").ciz(pj, o2 + yn * 0.75, o2 + yn * (1.35 + 0.15 * sin(j * 2.0)), 0.20, 0.055, [Color("5A6A82"), Color("C8D4E4"), Color("FFFFFF")]))
	Sfx.play("blade", c.global_position, 0.6)


# ------------------------------------------------------------------ 126 Bijū Koromo
const KOROMO_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.17, 0.06, 0.3);
uniform vec3 c1 : source_color = vec3(0.5, 0.25, 0.77);
uniform vec3 c2 : source_color = vec3(0.9, 0.75, 1.0);
uniform float bas = 0.0;
uniform float kap = 0.0;
""" + I.GUR + YB.YOL + """
void vertex() { VERTEX += NORMAL * 0.030; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 w = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 g = (k[1] * vec4(w, 1.0)).xyz;
	float u, par; vec2 q;
	bool v = yol(w, u, q, par);
	float om = length(vec2(abs(g.x) - 0.20, (g.y - 0.14) * 0.9));                     // omuzdan örülür
	float ac = max(bas * 1.25 - kap * 1.4, 0.0);
	float n = ivn(w * 13.0 + vec3(0.0, -TIME * 0.7, 0.0));
	if (om > ac * 1.15 + (n - 0.5) * 0.14) { discard; }
	vec2 z = vec2(v ? q.y * 26.0 : g.x * 18.0, w.y * 17.0 - TIME * 0.5);
	float ip = abs(fract(z.x + z.y) - 0.5) * 2.0, ip2 = abs(fract(z.x - z.y) - 0.5) * 2.0;     // iki yönlü örgü
	float or = max(smoothstep(0.80, 0.92, ip) , smoothstep(0.80, 0.92, ip2) * step(0.5, fract((z.x + z.y) * 0.5)));
	float ke = 1.0 - abs(dot(normalize(NORMAL), VIEW));
	vec3 c = mix(c0, c1, smoothstep(0.35, 0.75, ke * 0.8 + n * 0.35));
	c = mix(c, c2, max(or * 0.75 * smoothstep(0.55, 0.25, om), smoothstep(0.80, 0.92, ke)));
	c = mix(c, vec3(1.0, 0.95, 1.0) * 1.2, smoothstep(0.07, 0.02, abs(om - ac * 1.15)) * step(0.05, ac) * step(ac, 1.2));
	ALBEDO = c;
	ALPHA = clamp(0.16 + 0.66 * smoothstep(0.45, 0.90, ke) + 0.45 * or * smoothstep(0.55, 0.25, om), 0.0, 0.92);
}
"""


static func hachibi_kuyruk_zirhi(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.9)
	var A := {"RightUpperArm": Vector3(-0.45, -0.60, 0.65), "RightLowerArm": Vector3(0.75, 0.15, 0.60)}
	var B := {"LeftUpperArm": Vector3(0.45, -0.60, 0.65), "LeftLowerArm": Vector3(-0.75, 0.25, 0.60)}
	var A2 := {"RightUpperArm": Vector3(-0.85, -0.40, -0.10), "RightLowerArm": Vector3(-0.60, -0.70, 0.35)}
	var B2 := {"LeftUpperArm": Vector3(0.85, -0.40, -0.10), "LeftLowerArm": Vector3(0.60, -0.70, 0.35)}
	J.poz(pj, c, 1.2, 0.5, [J.K(0.0, 0.30, 0, 22, A, B, LG.LOW), J.K(0.34, 0.50, 0, 34, A, B, LG.LOW), J.K(0.55, 0.32, 0, -12, A2, B2, LG.LOW), J.K(0.90, 0.32, 0, -8, A2, B2, LG.LOW), J.K(1.2, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	if c is Player:
		Buffs.add("kuyruk_ortusu", 20.0, {"melee": 1.4, "armor": 0.75, "speed": 1.1, "_name": "Kuyruk Örtüsü", "_desc": "kollar yakındakileri otomatik vurur"})
	var kc := [c]
	YB._giy(pj, c, YB._golge(KOROMO_SH, "mrk_koromo", MOR), 20.0, 0.60, 0.9, func() -> bool: return pj.live(VFX.canli(kc)))
	var S := {"k": -1, "v": -9.0, "p": Vector3.ZERO, "el": 0.0, "y": Vector3.ZERO, "o": c.global_position, "yaw": 0.0, "bit": 19.2, "say": 0}
	var yol := func(k: int, el: float) -> Array:                                          # sekiz kuyruk dört derinlikte; uçlar hareketin gerisinden gelir
		var x = VFX.canli(kc)
		if x == null or x.get("visible") == false:
			return []
		if k == 0 or el != S["el"]:
			var dt: float = clampf(el - float(S["el"]), 0.0, 0.1)
			if el != S["el"]:
				S["y"] = (S["y"] as Vector3).lerp((x.global_position - (S["o"] as Vector3)) / maxf(dt, 0.008) * 0.055, minf(1.0, dt * 6.0)).limit_length(1.1)
				S["o"] = x.global_position
				S["el"] = el
		var fd: Vector3 = x.face_dir()
		var sg := fd.cross(UP)
		var by := I.boy(x) / 1.8
		var kat := k % 4
		var w := -1.0 if k < 4 else 1.0
		var ac := smoothstep(0.35 + 0.05 * k, 0.95 + 0.05 * k, el)
		var ka := smoothstep(float(S["bit"]) + 0.09 * (3 - kat), float(S["bit"]) + 0.09 * (3 - kat) + 0.55, el)      # dıştan merkeze katlanır
		var L := (1.95 - 0.16 * kat) * by * ac * (1.0 - 0.94 * ka)
		if L < 0.06:
			return []
		var o := I.kemik(x, "Hips", 0.55) - fd * 0.12 * by + UP * 0.08 + sg * 0.05 * w
		var ya := w * (0.22 + 0.36 * kat) * (1.0 - 0.8 * ka)
		var yn := (-fd * cos(ya) + sg * sin(ya)).normalized()
		var z: float = el - float(S["v"])
		var vr := (smoothstep(0.0, 0.10, z) * (1.0 - smoothstep(0.20, 0.55, z))) if k == S["k"] and z < 0.6 else 0.0
		var P := []
		for i in 16:
			var s := i / 15.0
			var kv := 0.62 - 0.36 * kat + 0.10 * sin(el * 1.7 + k * 1.3 - s * 1.8)
			var p := o + yn * L * s * (1.0 - 0.18 * s) + UP * L * (-0.20 * sin(s * PI) + (kv + 0.55) * s * s) + yn * -0.35 * L * pow(s, 4.0)
			var kr := smoothstep(0.62, 1.0, s) * 2.4
			p += (yn * (1.0 - cos(kr)) * (0.5 if kat % 2 == 0 else -0.7) - UP * sin(kr) * 0.10 * kat) * 0.26 * L * 0.5
			p += (sg * sin(el * 2.1 + k * 0.9 - s * 2.6) * 0.16 + UP * cos(el * 1.8 + k - s * 2.2) * 0.07) * s * by
			p -= (S["y"] as Vector3) * s * s * (0.6 + 0.2 * kat)
			if vr > 0.0:
				var u := s
				var q := o.lerp(o + UP * 1.7 * by + yn * 0.5, u).lerp((o + UP * 1.7 * by).lerp(S["p"], u), u)
				p = p.lerp(q, vr)
			P.append(p)
		return P
	var pal := [Color("35124E"), Color("8747B0"), Color("E3B2F2")]
	_kol(pj, 20.0, 8, yol, 0.125 * I.boy(c) / 1.8, pal, 7)
	pj.every(20.0, 0.8, func(_i, _k):
		var y: Node3D = VFX.canli(kc)
		if not pj.live(y):
			return
		for e in pj.enemies_near(y, y.global_position, 4.0):
			S["say"] += 1
			S["k"] = [2, 6, 1, 5, 3, 7, 0, 4][int(S["say"]) % 8]
			S["v"] = S["el"]
			S["p"] = e.global_position + UP * I.boy(e) * 0.6
			var ks: int = S["k"]
			var t0: float = S["el"]
			KB.teller(pj, 0.40, 1, func(_a: int, el: float) -> Array: return yol.call(ks, t0 + el), func(_a: int, s: float) -> float: return 0.150 * (1.0 - 0.84 * s) + 0.02, KB.tel_m([Color("B35CF0"), Color("F0C4FF"), Color("FFFFFF")]), func(el: float) -> float: return 1.0 - smoothstep(0.10, 0.40, el), 1.0, 7)      # yalnız saldıran parlar
			e.take_hit(pj.inf(y, "hachibi_kuyruk_zirhi", 0.3, {"knock": 6.0, "kind": "light"}))
			break, Callable())
	pj.shake(0.6)
	Sfx.play("roar", c.global_position, 0.9)


# ------------------------------------------------------------------ 127 Hachibi: Bijūdama
const TOP_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque, shadows_disabled;
instance uniform float sik = 1.0;
varying vec3 lp;
""" + I.GUR + """
void vertex() { lp = VERTEX; }
void fragment() {
	float ke = 1.0 - abs(dot(normalize(NORMAL), VIEW));
	float n = ivn(lp * 5.0 + vec3(0.0, TIME * 1.6, 0.0));
	float es = mix(0.30, 0.66, sik);                                      // sıkıştıkça mor çeper incelir
	vec3 c = mix(vec3(0.012, 0.006, 0.02), vec3(0.11, 0.03, 0.18), smoothstep(es - 0.2, es, ke + (n - 0.5) * 0.12));
	c = mix(c, vec3(0.50, 0.14, 0.78) * 1.1, smoothstep(es, es + 0.05, ke + (n - 0.5) * 0.12));
	c = mix(c, vec3(0.95, 0.72, 1.0) * 1.3, smoothstep(0.87, 0.92, ke + (n - 0.5) * 0.08));
	ALBEDO = c;
}
"""
const KABUK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform float u = 0.0;
varying vec3 lp;
""" + I.GUR + """
void vertex() { lp = VERTEX; VERTEX += NORMAL * (ivn(VERTEX * 2.2) - 0.5) * 0.22; }
void fragment() {
	float ke = 1.0 - abs(dot(normalize(NORMAL), VIEW));
	float a = atan(lp.z, lp.x);
	float n = ivn(vec3(lp * 4.2 + vec3(0.0, -u * 2.0, 0.0))) * 0.62 + ivn(lp * 11.0 + u) * 0.38;
	float yir = smoothstep(0.12, 0.95, u);                                   // geniş yırtıklarla açılıp dağılır
	if (n < 0.22 + yir * 0.62) { discard; }
	float kn = smoothstep(0.045, 0.030, n - 0.22 - yir * 0.62);                // yırtık kenarı parlak
	vec3 c = mix(vec3(0.10, 0.02, 0.17), vec3(0.42, 0.11, 0.66), smoothstep(0.40, 0.62, n));
	c = mix(c, vec3(0.78, 0.42, 0.98), smoothstep(0.70, 0.90, ke));
	c = mix(c, vec3(0.96, 0.66, 1.0) * 1.2, kn);
	ALBEDO = c;
	ALPHA = mix(0.55, 0.95, max(kn, ke)) * (1.0 - smoothstep(0.80, 1.0, u));
}
"""


static func _kure() -> Mesh:
	return I.cached("mrk_kure", func():
		var s: SphereMesh = SphereMesh.new()
		s.radius = 1.0
		s.height = 2.0
		s.radial_segments = 40
		s.rings = 22
		return s)


static func _top(s: float) -> MeshInstance3D:
	var x: MeshInstance3D = I.mi(_kure(), I.cached("mrk_top_m", func():
		var m := ShaderMaterial.new()
		m.shader = Shader.new()
		m.shader.code = Game.sh(TOP_SH)
		return m))
	x.scale = Vector3.ONE * s
	return x


static func hachibi_ahtapot_topu(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.3)
	var tt = pj.tg(c, t, 34.0)
	var d: Vector3 = pj.fwd(c, t)
	var from: Vector3 = pj._mouth_pos(c) + c.face_dir() * 1.4
	var A := {"RightUpperArm": Vector3(-0.75, -0.55, -0.30), "RightLowerArm": Vector3(-0.60, -0.70, 0.30)}
	var B := {"LeftUpperArm": Vector3(0.75, -0.55, -0.30), "LeftLowerArm": Vector3(0.60, -0.70, 0.30)}
	J.poz(pj, c, 1.5, 0.5, [J.K(0.0, 0.40, 0, 8, A, B, LG.LOW), J.K(0.40, 0.55, 0, -8, A, B, LG.LOW), J.K(0.50, 0.46, 0, 34, A, B, LG.STEPIN), J.K(0.62, 0.62, 0, 16, A, B, LG.LOW), J.K(1.1, 0.40, 0, 12, A, B, LG.LOW), J.K(1.5, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var top := _top(0.02)
	pj.scene_add(top, from)
	var kt := [top]
	var tw := top.create_tween()
	tw.tween_method(func(u: float):
		var x = VFX.canli(kt)
		if x != null:
			x.scale = Vector3.ONE * (0.92 * smoothstep(0.0, 0.7, u) - 0.36 * smoothstep(0.75, 1.0, u) + 0.02)
			x.set_instance_shader_parameter("sik", smoothstep(0.45, 1.0, u)), 0.0, 1.0, 0.5)
	for yr in 2:                                                               # açık ve koyu parçalar ters yönlerden çekilir
		var pal := [Color("C9B8E8"), Color("F2E6FF"), Color("FFFFFF")] if yr == 0 else [Color("0A0510"), Color("2A0E3E"), Color("8A3FC4")]
		var w := 1.0 if yr == 0 else -1.0
		KB._damlalar(pj, pal, 22, 0.48, func(i: int, el: float) -> Array:
			var z := (el - 0.012 * i) / 0.22
			if z < 0.0 or z > 1.0:
				return SU._gizli()
			var f := i * 2.39996
			var yn := (Vector3(cos(f), sin(i * 1.7) * 0.7, sin(f)) + d.cross(UP) * w * 1.3).normalized()
			var r := lerpf(2.7, 0.30, z * z)
			var b := Basis(d, w * z * 2.2)
			var p := from + b * yn * r
			return [Transform3D(KB._yb(from - p + b * yn.cross(d) * w * 0.8, d) * Basis.from_scale(Vector3(0.13, 0.13 + 0.40 * z, 0.13) * (0.7 + 0.5 * sin(i * 2.1))), p), 0.5, 1.0])
	tw.tween_callback(func():
		top.queue_free()
		if not pj.live(c):
			return
		var g := Node3D.new()
		var k := _top(0.62)
		g.add_child(k)
		var dr: Vector3 = pj.aim_at(c, tt, from)
		_canak(pj, from - dr * 0.35, -dr, 1.7, 0.30)                                     # arkasında kısa basınç çanağı
		var pr = pj.shot(c, from, dr, 30.0, g, pj.inf(c, "hachibi_ahtapot_topu", 3.0, {"knock": 26.0, "launch": 8.0, "kind": "heavy", "hitstop": 0.15}), null, false, 1.6, func(p, _h):
			_bijupatla(pj, p)
			pj.hit(c, p, 8.0, pj.inf(c, "hachibi_ahtapot_topu", 1.4, {"knock": 22.0, "launch": 8.0, "kind": "heavy"}))
			pj.shake(1.6))
		pr.radius = 1.0
		var kp := [pr]
		var H := []
		KB.teller(pj, 1.7, 3, func(i: int, el: float) -> Array:                              # üç burulan mor kuyruk
			var x = VFX.canli(kp)
			if i == 0:
				if x != null:
					H.append(x.global_position)
					if H.size() > 13:
						H.pop_front()
				elif not H.is_empty():
					H.pop_front()
			if H.size() < 4:
				return []
			var P := []
			for j in H.size():
				var s := j / float(H.size() - 1)
				var a := TAU * i / 3.0 + s * 3.4 - el * 15.0
				P.append((H[j] as Vector3) + (dr.cross(UP).normalized() * cos(a) + UP * sin(a)) * 0.55 * s * (1.4 - s * 0.6))
			return P, func(_k: int, s: float) -> float: return 0.02 + 0.14 * s * s, KB.tel_m(MOR), Callable(), 1.0, 6))
	Sfx.play("roar", c.global_position, 0.7)


static func _canak(pj, p: Vector3, z: Vector3, r: float, dur: float) -> void:   # geriye açılan çanak: kenarı yırtık şeritler
	var ys := z.cross(UP).normalized()
	var us := ys.cross(z)
	KB.teller(pj, dur, 11, func(k: int, el: float) -> Array:
		var u := el / dur
		var a := TAU * k / 11.0 + 0.2 * sin(k * 3.0)
		var e := 1.0 - pow(1.0 - u, 3.0)
		var P := []
		for i in 8:
			var s := lerpf(0.55 * u, 1.0, i / 7.0)
			var b := a + s * 0.35
			P.append(p + (ys * cos(b) + us * sin(b)) * r * e * sin(s * 1.5) + z * r * 0.75 * e * (1.0 - cos(s * 1.5)))
		return P, func(_k: int, s: float) -> float: return 0.13 * sin(clampf(s, 0.05, 0.98) * PI), KB.tel_m(MOR), func(el: float) -> float: return 1.0 - smoothstep(dur * 0.6, dur, el), 0.3, 6)


static func _bijupatla(pj, p: Vector3) -> void:
	var cek := _top(0.75)                                                       # siyah çekirdek bir an kalır
	pj.scene_add(cek, p)
	var tw := cek.create_tween()
	tw.tween_property(cek, "scale", Vector3.ONE * 1.35, 0.05)
	tw.tween_property(cek, "scale", Vector3.ONE * 1.05, 0.12)
	tw.tween_property(cek, "scale", Vector3.ONE * 0.02, 0.10).set_ease(Tween.EASE_IN)
	tw.tween_callback(cek.queue_free)
	pj.after(0.11, func():
		var m := ShaderMaterial.new()
		m.shader = I.cached("mrk_kabuk", func():
			var s: Shader = Shader.new()
			s.code = Game.sh(KABUK_SH)
			return s)
		var x: MeshInstance3D = I.mi(_kure(), m)
		x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		pj.scene_add(x, p)
		var kx := [x]
		var t2 := x.create_tween()
		t2.tween_method(func(u: float):
			var y = VFX.canli(kx)
			if y != null:
				var e := 1.0 - pow(1.0 - u, 3.6)
				y.scale = Vector3(1.0, 0.82, 1.0) * lerpf(1.2, 8.0, e)
				m.set_shader_parameter("u", u), 0.0, 1.0, 0.60)
		t2.tween_callback(x.queue_free)
		var g: Vector3 = pj.gp(p)
		LazyFx.g("KapiV2")._dilim(pj, g, 15, 4.2, 1.15, 3.0, Vector3.ZERO, 1.0)
		LazyFx.g("KapiV2")._alcak_toz(pj, g, 11, 5.6, 1.1, [Color("3A2C42"), Color("7C6A84"), Color("C9B8CE")])
		I.leke(pj, g, 4.6, [Color("0E0714"), Color("24122F"), Color("4B2560")], 0.12, 4.0, 1.0))
	Sfx.play("boom", p, 0.6)


# ================================================================== MÜREKKEP USTASI
const CIZ_R := {"RightUpperArm": Vector3(-0.30, -0.62, 0.72), "RightLowerArm": Vector3(0.20, -0.45, 0.87)}
const CIZ_R2 := {"RightUpperArm": Vector3(-0.70, -0.25, 0.66), "RightLowerArm": Vector3(-0.60, -0.05, 0.80)}
const TOMAR_L := {"LeftUpperArm": Vector3(0.45, -0.70, 0.55), "LeftLowerArm": Vector3(-0.25, -0.15, 0.96)}


static func _ciz_poz(pj, c: Node3D, vur: float, L: float, yon := 1.0) -> void:   # tomarı tut, tek uzun fırça hamlesi, geri çek
	J.poz(pj, c, L, vur, [J.K(0.0, 0.34, 16 * yon, 26, CIZ_R, TOMAR_L, LG.LOW), J.K(vur * 0.4, 0.46, 22 * yon, 34, CIZ_R, TOMAR_L, LG.LOW), J.K(vur, 0.40, -26 * yon, 26, CIZ_R2, TOMAR_L, LG.LOW), J.K(vur + 0.18, 0.18, -30 * yon, -4, CIZ_R2, TOMAR_L, LG.FIGHT), J.K(L, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])


# ---------------------------------------------------------------- parşömen: yere serilen kâğıt, üstünde çizgi ilerler
const TOMAR_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
uniform float ac = 0.0;
uniform float ciz = 0.0;
uniform float sil = 0.0;
uniform float tur = 0.0;                 // 0 omurga çizgisi, 1 iki yay, 2 iri omuz lekeleri, 3 vantuz dizisi
uniform float adet = 1.0;
varying float isk;
""" + I.GUR + """
void vertex() {
	float s = UV.x * 2.0 - 1.0;
	float a = max(ac, 0.02), uc = max(0.0, abs(s) - 0.90) / 0.10;             // uçları rulo
	VERTEX.x = VERTEX.x * a;
	float th = uc * 6.6;
	VERTEX.y += uc > 0.0 ? 0.10 * (1.0 - cos(th)) * (1.0 - uc * 0.3) : 0.02 * sin(UV.x * 9.0);
	VERTEX.x -= sign(s) * (uc > 0.0 ? uc * 0.10 - 0.09 * sin(th) * 0.6 : 0.0);
	isk = uc > 0.0 ? sin(th) : 0.0;
}
float fir(float d, float w, vec2 p) { return smoothstep(w, w * 0.75, d + (ivn(vec3(p * vec2(9.0, 40.0), 2.0)) - 0.5) * w * 0.9); }
void fragment() {
	vec2 u = UV;
	vec3 c = mix(vec3(0.82, 0.74, 0.58), vec3(0.95, 0.91, 0.80), smoothstep(0.35, 0.65, ivn(vec3(u * vec2(12.0, 5.0), 1.0))));
	c *= 1.0 - 0.28 * smoothstep(0.1, 0.9, isk);
	if (abs(u.y - 0.5) > 0.455) { c = vec3(0.42, 0.16, 0.13); }                   // kumaş kenar
	float m = 0.0;
	if (tur < 0.5) {
		float x = fract(u.x * adet), id = floor(u.x * adet);
		float yy = 0.5 + 0.20 * sin(x * 4.6 + id * 1.9 - 0.8);
		float w = 0.050 * sin(clamp(x, 0.02, 0.98) * 3.14159);
		m = fir(abs(u.y - yy), w, u) * step(x, clamp(ciz * 1.5 - id * 0.22, 0.0, 1.0));
	} else if (tur < 1.5) {
		for (int i = 0; i < 2; i++) { float o = i == 0 ? 0.33 : 0.67, w = i == 0 ? 1.0 : 0.72;
			float yy = o + 0.10 * w - 0.17 * w * pow(sin(u.x * 3.14159), 1.6) + (i == 0 ? 0.05 : -0.03) * sin(u.x * 9.0);
			m = max(m, fir(abs(u.y - yy), 0.040 * sin(clamp(u.x, 0.05, 0.95) * 3.14159), u) * step(u.x, clamp(ciz * 1.3 - float(i) * 0.3, 0.0, 1.0))); }
	} else if (tur < 2.5) {
		for (int i = 0; i < 2; i++) { vec2 o = (u - vec2(i == 0 ? 0.28 : 0.72, 0.5)) * vec2(2.4, 1.0); m = max(m, step(length(o) + (ivn(vec3(u * 9.0, 4.0)) - 0.5) * 0.30, 0.40 * clamp(ciz * 1.4 - float(i) * 0.3, 0.0, 1.0))); }
	} else {
		float yy = 0.5 + 0.18 * sin(u.x * 8.0 + ciz * 5.0);
		m = fir(abs(u.y - yy), 0.030, u) * step(u.x, ciz);
		float x = fract(u.x * 13.0) - 0.5, r = length(vec2(x / 13.0 * 3.0, u.y - yy - 0.085));
		m = max(m, step(abs(r - 0.045), 0.014) * step(floor(u.x * 13.0) / 13.0, ciz));
	}
	c = mix(c, vec3(0.045, 0.042, 0.065), m);
	if (ivn(vec3(u * vec2(9.0, 4.0), 7.0)) < sil * 1.05) { discard; }
	ALBEDO = c * (0.90 + 0.10 * isk);
}
"""


static func _tomar(pj, p: Vector3, en: Vector3, uz: Vector2, tur: int, adet: int, dur: float) -> void:   # en: tomarın açıldığı yön
	var m := ShaderMaterial.new()
	m.shader = I.cached("mrk_tomar", func():
		var s: Shader = Shader.new()
		s.code = Game.sh(TOMAR_SH)
		return s)
	m.set_shader_parameter("tur", float(tur))
	m.set_shader_parameter("adet", float(adet))
	var x: MeshInstance3D = I.mi(_izgara(70, 4), m)
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	I.koy(pj, x, p)
	x.global_basis = Basis(en, UP, en.cross(UP)) * Basis.from_scale(Vector3(uz.x, 1.0, uz.y))
	var tw := x.create_tween()
	tw.tween_method(func(el: float):
		m.set_shader_parameter("ac", _yay(el / 0.20))
		m.set_shader_parameter("ciz", smoothstep(0.08, 0.36, el))
		m.set_shader_parameter("sil", smoothstep(dur - 0.45, dur, el)), 0.0, dur, dur)
	tw.tween_callback(x.queue_free)


static func _yay(u: float) -> float:
	u = clampf(u, 0.0, 1.0)
	return 1.0 + 2.2 * pow(u - 1.0, 3.0) + 1.2 * pow(u - 1.0, 2.0)


# ---------------------------------------------------------------- dört ayaklı mürekkep hayvan
static func _hayvan(bas: String) -> Dictionary:
	var kok := Node3D.new()
	var gv := Node3D.new()
	gv.position.y = 1.0
	kok.add_child(gv)
	var gm := _m("kap_govde")
	gv.add_child(gm)
	var by := Node3D.new()
	by.position = Vector3(0, 0.25, -1.04)
	gv.add_child(by)
	by.add_child(_m(bas))
	var cn := Node3D.new()
	cn.position = Vector3(0, -0.06, -0.10)
	by.add_child(cn)
	cn.add_child(_m("kap_cene"))
	var D := {"kok": kok, "gv": gv, "gm": gm, "bas": by, "cene": cn, "b": [], "f": randf() * 6.0, "son": 0.0}
	for i in 4:                                                    # ön sağ, ön sol, arka sağ, arka sol
		var w := 1.0 if i % 2 == 0 else -1.0
		var u := Node3D.new()
		u.position = Vector3(0.20 * w, -0.12, -0.52) if i < 2 else Vector3(0.19 * w, -0.08, 0.60)
		gv.add_child(u)
		u.add_child(_m("kap_on" if i < 2 else "kap_ar"))
		var a := Node3D.new()
		a.position = Vector3(0, -0.40, 0.07) if i < 2 else Vector3(0, -0.38, -0.12)
		u.add_child(a)
		a.add_child(_m("kap_on2" if i < 2 else "kap_ar2"))
		D["b"].append([u, a])
	return D


## f: adım fazı, kos: 0 durur .. 1 dörtnala, sic: 0..1 havada uzanış, vur: pençe
static func _yuru(D: Dictionary, el: float, kos: float, sic := 0.0, vur := 0.0) -> void:
	var dt := clampf(el - float(D["son"]), 0.0, 0.1)
	D["son"] = el
	D["f"] += dt * lerpf(2.2, 13.0, kos)
	var f: float = D["f"]
	var gv: Node3D = D["gv"]
	gv.position.y = 1.0 + 0.07 * kos * sin(f * 1.0) + 0.012 * sin(el * 2.6)
	gv.rotation.x = 0.13 * kos * cos(f) - 0.10 * sic - 0.20 * vur
	(D["gm"] as Node3D).scale = Vector3(1.0 + 0.012 * sin(el * 2.6), 1.0 + 0.012 * sin(el * 2.6), 1.0 + 0.08 * kos * sin(f + 0.6) + 0.12 * sic)
	(D["bas"] as Node3D).rotation = Vector3(-0.10 * kos * cos(f - 0.5) + 0.06 * sin(el * 1.7) + 0.10 * sic, 0.12 * sin(el * 1.1) * (1.0 - kos), 0)
	(D["cene"] as Node3D).rotation.x = -0.12 - 0.35 * maxf(sic, vur) - 0.10 * kos
	for i in 4:
		var on := i < 2
		var ph := f + ([0.0, 0.55, PI - 0.3, PI + 0.25][i] as float)
		var u := 0.72 * kos * sin(ph)
		var a := (-1.05 if on else 0.75) * kos * maxf(0.0, cos(ph))
		if sic > 0.0:
			u = lerpf(u, 1.15 if on else -0.95, sic)
			a = lerpf(a, 0.10 if on else 0.35, sic)
		if vur > 0.0 and i == 0:
			u = lerpf(u, 1.75, vur)
			a = lerpf(a, -0.5, vur)
		(D["b"][i][0] as Node3D).rotation.x = u
		(D["b"][i][1] as Node3D).rotation.x = a


static func _kuyruk(pj, D: Dictionary, dur: float) -> void:   # fırça kuyruğu: kökten uca geciken S
	var kg := [D["gv"]]
	var S := {"o": Vector3.ZERO, "y": Vector3.ZERO, "el": 0.0}
	KB.teller(pj, dur, 1, func(_k: int, el: float) -> Array:
		var g = VFX.canli(kg)
		if g == null or not g.is_inside_tree():
			return []
		var X: Transform3D = g.global_transform
		var s0 := X.basis.get_scale().x
		var o: Vector3 = X * Vector3(0, 0.20, 1.0)
		if S["o"] != Vector3.ZERO:
			S["y"] = (S["y"] as Vector3).lerp((o - (S["o"] as Vector3)) / maxf(0.008, el - float(S["el"])) * 0.05, 0.2).limit_length(0.6)
		S["o"] = o
		S["el"] = el
		var P := []
		for i in 10:
			var s := i / 9.0
			P.append(X * Vector3(0.20 * sin(el * 3.0 - s * 2.6) * s, 0.20 - 0.18 * sin(s * 2.4) + 0.55 * s * s, 1.0 + 0.62 * s) - (S["y"] as Vector3) * s * s * s0)
		return P, func(_k: int, s: float) -> float: return 0.042 + 0.045 * smoothstep(0.70, 0.86, s) * (1.0 - smoothstep(0.88, 1.0, s)) - 0.030 * smoothstep(0.9, 1.0, s), KB.tel_m(SIY), Callable(), 1.0, 7)


## Hayvan çizgilerine geri açılır: her uzuv bir fırça darbesi olup yere serilir
static func _coz(pj, X: Transform3D) -> void:
	var L := [[Vector3(0, 1.25, -1.4), Vector3(0, 1.05, 1.0)], [Vector3(0.2, 0.9, -0.5), Vector3(0.25, 0, -0.5)], [Vector3(-0.2, 0.9, -0.5), Vector3(-0.25, 0, -0.6)], [Vector3(0.2, 0.9, 0.6), Vector3(0.25, 0, 0.6)], [Vector3(-0.2, 0.9, 0.6), Vector3(-0.25, 0, 0.7)]]
	var yr: float = pj.gp(X.origin).y + 0.07
	for k in L.size():
		var a: Vector3 = X * (L[k][0] as Vector3)
		var b: Vector3 = X * (L[k][1] as Vector3)
		var sv := Vector3(sin(k * 2.0), 0, cos(k * 2.0)) * 0.7
		_darbe(pj, 0.75, 0.34 if k == 0 else 0.17, func(u: float) -> Array:
			var dus := smoothstep(0.10 + 0.05 * k, 0.85, u)
			var P := []
			for i in 10:
				var s := i / 9.0
				var p := a.lerp(b, s) + UP * 0.15 * sin(s * PI) + sv * dus * (0.4 + 0.6 * s) + X.basis.x * 0.35 * sin(s * 6.0 + k) * dus
				p.y = lerpf(p.y, yr, clampf(dus * 1.25 - 0.25 * s, 0.0, 1.0))
				P.append(p)
			return P, {"incel": 0.4, "sa": func(u: float, _s: float) -> float: return 1.0 - smoothstep(0.65, 1.0, u)})
	_leke(pj, X.origin, 1.0, 1.0, 0.5)
	_damla(pj, X.origin + UP * 0.8, UP, 8, 2.6, 0.10)


# ------------------------------------------------------------------ 128 Sumi Bunshin
static func sumi_bunshin_no_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	_ciz_poz(pj, c, 0.22, 0.9)
	var at: Vector3 = c.global_position + c.global_transform.basis.x * 2.5
	var g: Vector3 = pj.gp(at)
	var h := I.boy(c)
	var sg: Vector3 = c.face_dir().cross(UP)
	_leke(pj, g, 1.05, 1.0, 0.28)
	for w in [-1.0, 1.0]:                                                      # iki dik boya darbesi omuzda buluşur
		_darbe(pj, 0.55, 0.30, func(u: float) -> Array:
			var z := clampf(u / 0.45, 0.0, 1.0)
			var ka := smoothstep(0.55, 1.0, u)
			var P := []
			for i in 14:
				var s := lerpf(ka, 1.0, i / 13.0) * z
				var y := h * 0.86 * minf(1.0, s * 1.22)
				var x := lerpf(0.42, 0.20, minf(1.0, s * 1.3)) * (1.0 - smoothstep(0.82, 1.0, s))
				P.append(g + sg * w * x + UP * (y - 0.06 * smoothstep(0.85, 1.0, s)))
			return P, {"incel": 0.25})
	var gh: Node3D = I.kopya(pj, c, SIY, {"fade": 1.0})
	if gh != null:                                                             # boya insan biçimini doldurur, sonra renk belirir
		gh.global_position = g
		gh.scale = Vector3(0.75, 0.10, 0.75)
		var tw := gh.create_tween()
		tw.tween_interval(0.08)
		tw.tween_property(gh, "scale", Vector3(1.03, 1.03, 1.03), 0.20).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
		tw.tween_callback(func(): I.kop_git(gh, "fade", 1.0, 0.0, 0.32))
		tw.tween_interval(0.36)
		tw.tween_callback(gh.queue_free)
	var cl = pj.decoy(c, at, 12.0, func(p: Vector3):
		var pj2 = PathJutsu.get_pinst()   # klon geç vurulunca yakalanan pj boş olabilir
		if pj2 == null or not is_instance_valid(c):
			return
		var b: Vector3 = pj2.gp(p)
		KB.teller(pj2, 0.85, 9, func(k: int, el: float) -> Array:                      # aşağı süzülen çizgiler
			var a := TAU * k / 9.0
			var y0 := h * (0.95 - 0.30 * fposmod(k * 0.37, 1.0)) * (1.0 - smoothstep(0.25, 0.80, el))
			var r := 0.20 + 0.30 * smoothstep(0.2, 0.8, el)
			var P := []
			for i in 9:
				var s := i / 8.0
				P.append(b + Vector3(cos(a + s), 0, sin(a + s)) * (0.16 + r * s * s) + UP * (y0 * (1.0 - s) + 0.05))
			return P, func(_k: int, s: float) -> float: return 0.055 + 0.055 * smoothstep(0.5, 1.0, s), KB.tel_m(SIY, 1.0), func(el: float) -> float: return 1.0 - smoothstep(0.6, 0.85, el), 1.0, 7)
		_damla(pj2, b + UP * 1.1, UP, 14, 4.2, 0.13)
		_leke(pj2, b, 2.0, 3.0, 0.6)
		for e in pj2.enemies_near(c, p, 5.0):
			pj2.st(e, "slow", 3.0)
			if e.has_method("lose_target"):
				e.lose_target(2.5))
	if cl:
		cl.set_meta("no_smoke", true)
	Sfx.play("water", at, 1.2, 0.6)


# ------------------------------------------------------------------ 129 Sumigasumi
const SIS_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform float el = 0.0;
uniform float toh = 0.0;
uniform float gec = 0.0;
varying vec2 q;
""" + I.GUR + """
void vertex() { q = UV * 2.0 - 1.0; VERTEX.y += (0.5 - abs(q.x) * abs(q.x)) * 0.10; }
void fragment() {
	float ac = smoothstep(gec, gec + 0.45, el), bit = smoothstep(4.9, 6.1, el);
	vec2 p = q * vec2(2.6, 1.6);
	float kil = ivn(vec3(p.x * 1.4 + toh, p.y * 13.0, 1.0)) * 0.5 + ivn(vec3(p.x * 3.0 + toh, p.y * 30.0, 4.0)) * 0.5;       // yatay kıl izleri
	float bic = 1.0 - length(q * vec2(0.93, 1.0 + 0.25 * sin(q.x * 3.0 + toh)));
	float ke = bic + (kil - 0.5) * 0.42 * (1.0 + abs(q.x));                                                             // kuru dış kenar
	float yay = step(q.x, -1.1 + 2.3 * ac);
	float pen = ivn(vec3(p * 1.25 + vec2(el * 0.06, 0.0), toh + el * 0.05));                                               // düzensiz pencereler
	float es = 0.30 + 0.62 * bit;
	if (ke < 0.10 || yay < 0.5 || pen < es + (kil - 0.5) * 0.10) { discard; }
	float kn = smoothstep(0.075, 0.02, pen - es) + smoothstep(0.20, 0.10, ke);
	vec3 c = mix(vec3(0.020, 0.020, 0.032), vec3(0.075, 0.078, 0.115), smoothstep(0.40, 0.66, kil));
	c = mix(c, vec3(0.30, 0.32, 0.42), clamp(kn, 0.0, 1.0) * smoothstep(0.45, 0.65, kil) * 0.8);
	ALBEDO = c;
	ALPHA = 0.93;
}
"""


static func sumigasumi_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var d: Vector3 = pj.fwd(c, t)
	var A := {"RightUpperArm": Vector3(-0.80, 0.10, -0.55), "RightLowerArm": Vector3(-0.55, 0.45, -0.65)}
	var A2 := {"RightUpperArm": Vector3(-0.20, -0.05, 0.98), "RightLowerArm": Vector3(0.35, -0.10, 0.93)}
	var A3 := {"RightUpperArm": Vector3(0.45, -0.10, 0.88), "RightLowerArm": Vector3(0.85, 0.05, 0.50)}
	J.poz(pj, c, 1.0, 0.1, [J.K(0.0, 0.30, -40, -4, A, J.G_L, LG.SHIFT), J.K(0.10, 0.40, 6, 18, A2, J.C_L, LG.STEPIN), J.K(0.32, 0.40, 42, 16, A3, J.C_L, LG.STEPIN), J.K(0.6, 0.30, 34, 8, A3, J.C_L, LG.STEPIN), J.K(1.0, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var center: Vector3 = c.global_position + d * 7.0
	var sg := d.cross(UP).normalized()
	var o: Vector3 = pj.hand_pos(c, true)
	for k in 3:                                                               # fırçanın yatık ucundan açılan kalın darbeler
		_darbe(pj, 0.55, 0.46 + 0.16 * k, func(u: float) -> Array:
			var z := clampf(u / 0.6, 0.0, 1.0)
			var P := []
			for i in 14:
				var s := z * i / 13.0
				P.append(o + d * 7.0 * s + sg * (k - 1) * 2.6 * s * s + sg * (1.6 * s * (1.0 - s)) + UP * (0.5 * sin(s * 2.8) + 0.25 * k * s))
			return P, {"incel": 0.55, "sa": func(u: float, _s: float) -> float: return 1.0 - smoothstep(0.55, 1.0, u)})
	var PEN := []                                                                    # düzensiz pencereler: lekenin içinden oyulan boşluklar
	for k in 5:
		var a := k * 1.42 + randf() * 0.6
		var r := 2.0 + 2.6 * fposmod(k * 0.618, 1.0)
		PEN.append([Vector3(cos(a) * r, 1.1 + 0.7 * fposmod(k * 0.377, 1.0), sin(a) * r), 1.25 + 0.55 * fposmod(k * 0.71, 1.0)])
	var N := 84
	var T := []
	for q in N:
		var a := q * 2.39996
		var r := 6.0 * sqrt((q + 0.5) / N)
		var y := (0.30 + 2.25 * fposmod(q * 0.618, 1.0)) * (1.0 - 0.55 * pow(r / 6.0, 3.0))
		var v := Vector3(cos(a) * r, y, sin(a) * r)
		var ic := 0.0
		for w in PEN:
			ic = maxf(ic, 1.0 - smoothstep(float(w[1]) * 0.75, float(w[1]) * 1.35, v.distance_to(w[0])))
		T.append([v, ic, 0.50 + 0.34 * fposmod(q * 0.377, 1.0), 0.05 + r * 0.045])
	var zm: Vector3 = pj.gp(center)
	LazyFx.g("IburiV2").duman(pj, N, 6.2, func(i: int, el: float) -> Array:
		var q: Array = T[i]
		var u := clampf((el - float(q[3])) / 0.55, 0.0, 1.0)
		if u <= 0.0:
			return [o, Vector3.ONE * 0.01, Vector3.ZERO, 0.3, 1.0, 0.0]
		var k := 1.0 - pow(1.0 - u, 3.0)
		var v: Vector3 = q[0]
		var son := smoothstep(4.7 + 0.5 * fposmod(i * 0.71, 1.0), 6.0, el)                    # ağırlaşıp çöker
		var ps := o.lerp(zm + v, k) + Vector3(sin(el * 0.5 + i), 0.4 * sin(el * 0.7 + i * 2.0), cos(el * 0.45 + i * 1.3)) * 0.12
		ps.y = lerpf(ps.y, zm.y + 0.1, son * son)
		var kap := smoothstep(4.0, 4.9, el)                                                  # pencereler kapanır, boşluklar birleşir
		var r2: float = (0.20 + 0.80 * k) * float(q[2]) * (1.0 - float(q[1]) * 0.97 * k * (1.0 - kap))
		var ince := lerpf(1.0, 0.45, son)
		return [ps, Vector3(r2 * 1.5, r2 * 0.70 * ince, r2 * 1.1), Vector3.ZERO, clampf(0.18 + 0.22 * v.y, 0.0, 1.0), smoothstep(5.5, 6.1, el), 0.0], [Color("0A0A10"), Color("1F2230"), Color("59617E")])
	for k in 17:                                                                     # kuru kenar: lekenin altından dışa çekilen, ucu taranmış yer darbeleri
		var a0 := TAU * k / 17.0 + 0.22 * sin(k * 2.7)
		var rr := 4.1 + 0.5 * sin(k * 1.9)
		var uz := 2.1 + 1.5 * fposmod(k * 0.618, 1.0)
		var eg := 0.35 * sin(k * 1.3)
		pj.after(0.35 + 0.03 * k, func():
			_darbe(pj, 5.2, 0.34 + 0.30 * fposmod(k * 0.71, 1.0), func(u: float) -> Array:
				var z := 1.0 - pow(1.0 - clampf(u / 0.07, 0.0, 1.0), 2.0)
				var P := []
				for i in 13:
					var s := z * i / 12.0
					var a := a0 + eg * s * s
					P.append((pj.gp(zm + Vector3(cos(a), 0, sin(a)) * (rr + uz * s)) as Vector3) + UP * (0.10 + 0.30 * (1.0 - s) * (1.0 - s)))
				return P, {"incel": 1.0, "yer": true, "sa": func(u: float, _s: float) -> float: return 1.0 - smoothstep(0.84, 1.0, u)}))
	for k in 9:
		var a := k * 2.39996
		var p := zm + Vector3(cos(a), 0, sin(a)) * 5.2 * sqrt((k + 0.5) / 9.0)
		pj.after(4.9 + 0.09 * k, func(): _damla(pj, p + UP * 1.3, Vector3.DOWN, 7, 1.6, 0.13))      # ağır damlalara dönüşür
	pj.after(5.4, func(): _leke(pj, center, 3.4, 1.6, 0.6))
	var kc := [c]
	pj.every(6.0, 0.5, func(_i, _k):
		var y: Node3D = VFX.canli(kc)
		if not is_instance_valid(y):
			return
		for e in pj.enemies_near(y, center, 7.0):
			pj.st(e, "slow", 0.6)
			if e.has_method("lose_target"):
				e.lose_target(0.6), Callable())
	Sfx.play("wind", c.global_position, 0.7)


# ------------------------------------------------------------------ 130 Chōjū Giga
## Mürekkep yaratığın görünüşü: baş kâğıttan önce kalkar, geri kalan çizim onu izler
static func _giydir(pj, u, D: Dictionary, boy: float, kagit: Vector3) -> void:
	var kok: Node3D = D["kok"]
	u.vis.add_child(kok)
	var ku := [u]
	var S := {"v": -9.0, "el": 0.0, "o": u.global_position, "h": 0.0}
	u.olay = func(ne: String, p) -> void:
		var x = VFX.canli(ku)
		if ne == "vurus":
			S["v"] = S["el"]
			if p != null:
				for i in 3:
					_kuru(pj, p, i, x.face_dir() if x != null else Vector3.FORWARD, 0.9)
		elif ne == "git" and x != null:
			_coz(pj, Transform3D(Basis(UP, x.facing).scaled(Vector3.ONE * boy), x.global_position))
	var omur: float = float(u.life) + 0.5
	var ofs: Vector3 = kagit - u.global_position
	var tw := kok.create_tween()
	tw.tween_method(func(el: float):
		var x = VFX.canli(ku)
		if x == null:
			return
		var dt: float = maxf(el - float(S["el"]), 0.0001)
		S["el"] = el
		var hz: float = ((x.global_position - (S["o"] as Vector3)) * Vector3(1, 0, 1)).length() / dt
		S["o"] = x.global_position
		S["h"] = lerpf(S["h"], clampf(hz / 9.0, 0.0, 1.0), 0.15)
		var cik := smoothstep(0.30, 0.62, el)
		var bs := _yay((el - 0.12) / 0.22)
		var z: float = el - float(S["v"])
		var vr := (smoothstep(0.0, 0.07, z) * (1.0 - smoothstep(0.12, 0.34, z))) if z < 0.4 else 0.0
		_yuru(D, el, S["h"] * cik, 0.0, vr)
		kok.scale = Vector3.ONE * boy
		(D["bas"] as Node3D).scale = Vector3.ONE * maxf(0.02, bs)
		(D["gm"] as Node3D).scale *= Vector3(maxf(cik, 0.03), maxf(cik, 0.03), maxf(0.25 + 0.75 * cik, 0.03))
		for i in 4:
			(D["b"][i][0] as Node3D).scale = Vector3.ONE * maxf(0.03, smoothstep(0.34 + 0.05 * i, 0.60 + 0.05 * i, el))
		(D["gv"] as Node3D).position.y -= 0.85 * (1.0 - cik)
		kok.global_position = x.global_position + ofs * (1.0 - smoothstep(0.25, 0.65, el)), 0.0, omur, omur)
	_kuyruk(pj, D, omur)


static func _kuru(pj, p: Vector3, i: int, d: Vector3, L: float) -> void:   # pençe: kuru fırça kesiği
	var sg := d.cross(UP).normalized()
	var y := (UP * 0.8 + sg * 0.55).normalized()
	var o := p + sg * (i - 1) * 0.22 - d * 0.15
	_darbe(pj, 0.30, 0.15, func(u: float) -> Array:
		var z := clampf(u / 0.3, 0.0, 1.0)
		var P := []
		for q in 8:
			var s := q / 7.0 * z
			P.append(o + y * L * (0.5 - s) + d * 0.16 * sin(s * PI))
		return P, {"sa": func(u: float, _s: float) -> float: return 1.0 - smoothstep(0.4, 1.0, u)})


static func choju_giga(pj, c: Node3D, _t: Node3D) -> void:
	_ciz_poz(pj, c, 0.24, 1.0)
	var fd: Vector3 = (c.face_dir() * Vector3(1, 0, 1)).normalized()
	var sg := fd.cross(UP).normalized()
	var base: Vector3 = pj.gp(c.global_position + fd * 1.5) + UP * 0.06
	_tomar(pj, base, sg, Vector2(2.7, 0.95), 0, 3, 1.5)
	var L = ClanConstruct.spawn(c, "ink", 3, Jutsu._jd("choju_giga"), true)
	for i in L.size():
		_giydir(pj, L[i], _hayvan("kap_bas" if i == 1 else "aslan_bas"), 0.92 if i == 1 else 1.0, base + sg * (i - 1) * 0.85)
	Sfx.play("th_paper", c.global_position, 0.9)


# ------------------------------------------------------------------ 131 Sumi Nagashi
static func sumi_nagashi(pj, c: Node3D, t: Node3D) -> void:
	var id := "sumi_nagashi"
	var tt = pj.tg(c, t, 17.0)
	var d: Vector3 = pj._face(c, tt)
	pj.busy(c, 0.8)
	var DK := {"RightUpperArm": Vector3(-0.25, -0.35, 0.90), "RightLowerArm": Vector3(0.0, -0.80, 0.60)}
	J.poz(pj, c, 1.0, 0.15, [J.K(0.0, 0.16, 0, 6, DK, J.G_L, LG.FIGHT), J.K(0.14, 0.24, 0, 14, DK, J.G_L, LG.FIGHT), J.K(0.60, 0.22, 0, 10, DK, J.G_L, LG.FIGHT), J.K(1.0, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var o: Vector3 = pj.gp(c.global_position + d * 0.6)
	var end: Vector3 = pj.gp(tt.global_position if tt else c.global_position + d * 11.0)
	var sg := UP.cross(d).normalized()
	var h0: Vector3 = pj.hand_pos(c, true)
	KB._damlalar(pj, SIY, 1, 0.14, func(_i: int, el: float) -> Array:                   # iri tek damla
		var u := el / 0.14
		return [Transform3D(KB._yb(Vector3.DOWN, d) * Basis.from_scale(Vector3(0.17, 0.26, 0.17)), h0.lerp(o + UP * 0.05, u * u)), 0.5, 1.0])
	var YOL_ := []
	for i in 40:
		var u := i / 39.0
		YOL_.append(pj.gp(o.lerp(end, u) + sg * sin(u * 15.0) * 0.8 * sin(u * PI)) + UP * 0.05)
	var S := {"yak": -1.0}
	KB.teller(pj, 3.2, 3, func(k: int, el: float) -> Array:                             # zemini izleyen üç kollu ağır akış
		var on := clampf((el - 0.10 - 0.015 * k) / 0.50, 0.0, 1.0)
		var ar := smoothstep(0.62, 1.5 if S["yak"] < 0.0 else 2.2, el)                    # kuyruk da hedefe çekilir
		if on - ar < 0.05:
			return []
		var P := []
		for i in 26:
			var s := lerpf(ar, on, i / 25.0) * 39.0
			var a := int(s)
			var p: Vector3 = (YOL_[a] as Vector3).lerp(YOL_[mini(a + 1, 39)], s - a)
			P.append(p + sg * (k - 1) * 0.17 * (1.0 + 0.7 * sin(s * 0.7 + k * 2.0)))
		return P, func(k: int, s: float) -> float: return ([0.15, 0.24, 0.13][k]) * (0.55 + 0.45 * s) * (1.0 - 0.6 * smoothstep(0.94, 1.0, s)), KB.tel_m(SIY, 1.0), func(el: float) -> float: return 1.0 - smoothstep(2.4, 3.2, el), 0.28, 8)
	_leke(pj, o, 0.55, 1.0, 0.2)
	Sfx.play("water", o, 0.7, 0.4)
	var cw = weakref(c)
	pj.after(0.62, func():
		var cc = cw.get_ref()
		var caught = null
		if cc != null and pj.live(cc):
			var bd := 2.6
			for e in pj.enemies_near(cc, end, 2.6):
				var q: float = e.global_position.distance_to(end)
				if q < bd:
					bd = q
					caught = e
		if caught != null:
			S["yak"] = 1.0
			_yilanlar(pj, cw, caught, id, end)
		else:
			_yilan_bos(pj, end))


const YILAN_R := 0.052

static func _yilan_r(k: int, s: float) -> float:   # boyun ince, baş üçgen
	return YILAN_R * (0.95 + 0.2 * sin(k * 2.0)) * (1.0 - 0.35 * smoothstep(0.75, 0.90, s) + 1.15 * smoothstep(0.90, 0.955, s) - 1.55 * smoothstep(0.96, 1.0, s))


static func _yilanlar(pj, cw: WeakRef, e: Node3D, id: String, _end: Vector3) -> void:
	var T := 2.3
	pj.st(e, "bind", T)
	var cc = cw.get_ref()
	if cc != null and pj.live(cc):
		e.take_hit(pj.inf(cc, id, 0.45, {"knock": 0.0, "kind": "light", "hitstop": 0.04}))
	var ke := [e]
	var h := I.boy(e)
	var R := 0.30 * clampf(h / 1.72, 0.7, 6.0)
	KB.teller(pj, T, 4, func(k: int, el: float) -> Array:
		var x = VFX.canli(ke)
		if x == null:
			return []
		var o: Vector3 = x.global_position
		var on := smoothstep(0.0, 0.42 + 0.05 * k, el)
		var coz := smoothstep(T - 0.45, T, el)
		var sk := 1.0 - 0.14 * absf(sin(maxf(0.0, el - 0.5) * PI / 0.65))                    # düğüm nabız nabız sıkılır
		var ph := k * TAU / 4.0
		var P := []
		for i in 34:
			var u := i / 33.0 * on
			var a := ph + u * (2.0 + k * 0.28) * TAU * (1.0 if k % 2 == 0 else -1.0)
			var y := lerpf(0.06, h * (0.55 + k * 0.13), u) * (1.0 - coz)
			var r := R * (1.28 - 0.30 * absf(sin(y / h * PI * 1.1 + 0.3))) * sk + (1.0 - u) * 0.34 + coz * 0.5
			if i > 29:                                                                    # baş dışarı doğrulup hedefe bakar
				r += 0.09 * (i - 29) * (1.0 - coz)
				y += 0.045 * (i - 29) * (1.0 - coz)
			P.append(o + Vector3(cos(a) * r, y + 0.05, sin(a) * r))
		return P, func(k: int, s: float) -> float: return _yilan_r(k, s) * clampf(h / 1.72, 0.8, 4.0) * 1.25, KB.tel_m(SIY, 1.0), func(el: float) -> float: return 1.0 - smoothstep(T - 0.3, T, el), 0.85, 7)
	var ew = weakref(e)
	pj.every(T - 0.3, 0.65, func(_i, _k):
		var c2 = cw.get_ref()
		var e2 = ew.get_ref()
		if c2 != null and pj.live(c2) and e2 != null and pj.live(e2):
			e2.take_hit(pj.inf(c2, id, 0.18, {"knock": 0.0, "kind": "light", "hitstop": 0.0})), Callable())
	pj.after(T - 0.35, func():
		var x = VFX.canli(ke)
		if x != null:
			_leke(pj, x.global_position, 1.3, 1.2, 0.4))


static func _yilan_bos(pj, at: Vector3) -> void:   # kaçışta başlar boşa doğrulur, boş lekeye dökülür
	KB.teller(pj, 0.85, 4, func(k: int, el: float) -> Array:
		var h := 0.95 * sin(clampf(el / 0.85, 0.0, 1.0) * PI) * (0.8 + 0.2 * sin(k * 2.0))
		var a := TAU * k / 4.0 + 0.5
		var P := []
		for i in 14:
			var s := i / 13.0
			P.append(at + Vector3(cos(a + s * 1.4), 0, sin(a + s * 1.4)) * (0.55 - 0.30 * s) + UP * (0.05 + h * s) - Vector3(cos(a), 0, sin(a)) * 0.2 * smoothstep(0.7, 1.0, s) * h)
		return P, func(k: int, s: float) -> float: return _yilan_r(k, s) * 1.3, KB.tel_m(SIY, 1.0), Callable(), 0.85, 7)
	pj.after(0.55, func():
		_leke(pj, at, 1.5, 1.5, 0.3)
		_damla(pj, at + UP * 0.4, UP, 7, 2.4, 0.10))


# ------------------------------------------------------------------ 132 Chōjū Giga: Ryū
static func hoki_sumi_ryu(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 28.0)
	_ciz_poz(pj, c, 0.38, 1.25)
	var fd: Vector3 = c.face_dir()
	var ta: Vector3 = pj.gp(c.global_position + fd * 1.25) + UP * 0.06
	_tomar(pj, ta, fd.cross(UP).normalized(), Vector2(2.5, 0.85), 0, 1, 1.6)
	pj.after(0.4, func():
		if not pj.live(c):
			return
		var from: Vector3 = c.global_position + UP * 1.3 + fd * 1.0
		var g := Node3D.new()
		var bs := Node3D.new()
		g.add_child(bs)
		bs.add_child(_m("ryu_bas"))
		var cn := Node3D.new()
		cn.position = Vector3(0, -0.20, -0.28)
		bs.add_child(cn)
		cn.add_child(_m("ryu_cene"))
		var S := {"H": [ta, ta.lerp(from, 0.5) + UP * 0.25, from], "bit": -1.0, "f": fd}
		var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 22.0, g, pj.inf(c, "hoki_sumi_ryu", 1.8, {"knock": 14.0, "kind": "heavy"}), tt, false, 1.8, func(p: Vector3, _h):
			_ryu_vur(pj, p, S["f"]))
		var kp := [pr]
		var kb := [bs, cn]
		var ktt := [tt]
		var ILE := func(el: float) -> void:                                             # baş yolunu biriktirir; gövde geçtiği yerden kıvrılarak gelir
			if S.get("son", -1.0) == el:
				return
			S["son"] = el
			var x = VFX.canli(kp)
			var H: Array = S["H"]
			if x != null:
				S["f"] = x.vel.normalized()
				var sg: Vector3 = (S["f"] as Vector3).cross(UP).normalized()
				var of := sg * 0.75 * sin(el * 9.0) + UP * 0.45 * sin(el * 7.0 + 0.6)
				of *= smoothstep(0.0, 0.25, el)
				var hd: Node3D = VFX.canli(ktt)
				if hd != null:
					of *= smoothstep(1.0, 4.0, x.global_position.distance_to(hd.global_position + UP))
				if is_instance_valid(kb[0]):
					var s := 1.05 * _yay(el / 0.20)
					(kb[0] as Node3D).global_position = x.global_position + of
					(kb[0] as Node3D).scale = Vector3.ONE * maxf(s, 0.03)
					(kb[0] as Node3D).rotation = Vector3(0.35 * cos(el * 7.0), -0.45 * cos(el * 9.0), -0.25 * sin(el * 9.0))
					(kb[1] as Node3D).rotation.x = -0.28 - 0.22 * sin(el * 11.0)
				H.append(x.global_position + of)
			elif S["bit"] < 0.0:
				S["bit"] = el
		var GOV := func(el: float, n: int) -> Array:
			var H: Array = S["H"]
			var L := 5.2
			if S["bit"] >= 0.0:
				L *= 1.0 - smoothstep(0.0, 0.42, el - float(S["bit"]))                        # kuyruk son noktaya kadar akar
			var P := []
			var kalan := L
			var adim := 5.2 / (n - 1)
			var i := H.size() - 1
			var p: Vector3 = H[i]
			P.append(p)
			var ist := adim
			while i > 0 and kalan > 0.0 and P.size() < n:
				var a: Vector3 = H[i - 1]
				var dd := p.distance_to(a)
				if dd >= ist:
					p = p.lerp(a, ist / maxf(dd, 0.0001))
					P.append(p)
					kalan -= ist
					ist = adim
				else:
					ist -= dd
					p = a
					i -= 1
			return P
		KB.teller(pj, 2.6, 1, func(_k: int, el: float) -> Array:
			ILE.call(el)
			var P: Array = GOV.call(el, 34)
			return P if P.size() > 4 else [], func(_k: int, s: float) -> float: return 0.27 * (1.0 - 0.88 * pow(s, 1.5)) * (0.92 + 0.08 * sin(s * 60.0)), KB.tel_m([Color("08080D"), Color("20222E"), Color("E8E4D6")]), Callable(), 1.0, 10)
		var fm: Material = _m("ryu_sirt").material_override
		var fn: MultiMeshInstance3D = I.suru(pj, K.parca("yol_murekkep", "ryu_sirt", 0).mesh, SIY, 15, 2.6, func(i: int, u: float) -> Array:      # sırt yelesi
			var P: Array = GOV.call(u * 2.6, 34)
			var j := 2 + i * 2
			if P.size() < j + 2:
				return SU._gizli()
			var on: Vector3 = ((P[j - 1] as Vector3) - (P[j + 1] as Vector3)).normalized()
			var ust := (UP - on * UP.dot(on)).normalized()
			var s := 1.0 - j / 36.0
			return [Transform3D(Basis(on.cross(ust), ust, -on) * Basis.from_scale(Vector3.ONE * (0.5 + 0.75 * s)), (P[j] as Vector3) + ust * 0.20 * s), 0.5, 1.0])
		fn.material_override = fm
		KB.teller(pj, 1.9, 2, func(k: int, el: float) -> Array:                             # bıyıklar
			var b = VFX.canli([kb[0]])
			if b == null or not b.is_inside_tree() or VFX.canli(kp) == null:
				return []
			var X: Transform3D = b.global_transform
			var w := 1.0 if k == 0 else -1.0
			var P := []
			for i in 11:
				var s := i / 10.0
				P.append(X * Vector3(w * (0.14 + 0.55 * sin(s * 2.2) + 0.12 * sin(el * 9.0 - s * 6.0) * s), 0.02 - 0.25 * s + 0.18 * sin(el * 8.0 - s * 5.0 + k) * s, -1.10 + 2.1 * s * s))
			return P, func(_k: int, s: float) -> float: return 0.032 * (1.0 - 0.85 * s), KB.tel_m(SIY), Callable(), 1.0, 5)
		var kur := []
		_darbe(pj, 2.6, 0.62, func(u: float) -> Array:                                   # her dönüşte havada kalan kuru iz
			var H: Array = S["H"]
			var el := u * 2.6
			while kur.size() < H.size():
				kur.append(el)
			var P := []
			for i in range(H.size() - 1, -1, -2):
				if el - float(kur[i]) > 0.85:
					break
				P.append((H[i] as Vector3) + UP * 0.05)
			return P if P.size() > 3 else [], {"incel": 0.3, "sa": func(_u: float, s: float) -> float: return 0.85 * (1.0 - s)}))
	Sfx.play("th_paper", c.global_position, 0.8)


static func _ryu_vur(pj, p: Vector3, f: Vector3) -> void:
	var sg := f.cross(UP).normalized()
	for i in 8:                                                                  # yele siyah sıçramalara ayrılır
		var a := (i - 3.5) * 0.42
		var y := (UP * cos(a) + sg * sin(a) - f * 0.35).normalized()
		_darbe(pj, 0.40, 0.34 + 0.12 * sin(i * 2.0), func(u: float) -> Array:
			var e := 1.0 - pow(1.0 - u, 3.0)
			var P := []
			for q in 9:
				var s := lerpf(0.55 * u, 1.0, q / 8.0)
				P.append(p + y * (0.2 + 2.1 * e * s) + (sg * sin(i * 1.7) * 0.5 + Vector3.DOWN * 0.8 * u) * s * s)
			return P, {"sa": func(u: float, _s: float) -> float: return 1.0 - smoothstep(0.35, 1.0, u)})
	_damla(pj, p, -f * 0.6 + UP * 0.4, 16, 5.5, 0.15)
	_leke(pj, p, 1.7, 2.5, 0.35)
	pj.after(0.44, func():                                                         # kuyruk son noktayı koyar
		var g: Vector3 = pj.gp(p)
		I.leke(pj, g + UP * 0.02, 0.62, SIY, 0.05, 1.6, 0.6)
		_damla(pj, g + UP * 0.1, UP, 6, 2.5, 0.09))
	Sfx.play("water", p, 0.8)


# ------------------------------------------------------------------ 133 Fūinjutsu: Okutopasu Hōrudo
const YAZI_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform float ac = 0.0;
uniform float cok = 0.0;
""" + I.GUR + """
void fragment() {
	vec2 u = UV * vec2(16.0, 3.0);
	vec2 id = floor(u), h = fract(u);
	float r1 = ih(vec3(id, 1.0)), r2 = ih(vec3(id, 2.0)), r3 = ih(vec3(id, 3.0));
	if (r3 > ac * 1.05) { discard; }
	float m = step(abs(h.x - 0.5), 0.36) * step(abs(h.y - 0.25 - 0.4 * r1), 0.055) + step(abs(h.x - 0.35 - 0.3 * r2), 0.055) * step(abs(h.y - 0.5), 0.38) + step(abs(h.x + h.y - 0.8 - 0.4 * r3), 0.07) * step(0.4, r1) * step(length(h - 0.5), 0.42);
	if (m < 0.5) { discard; }
	ALBEDO = mix(vec3(0.05, 0.045, 0.07), vec3(1.0, 0.55, 0.30) * 1.2, cok);
	ALPHA = 0.97;
}
"""


static func fuinjutsu_okutopasu_horudo(pj, c: Node3D, t: Node3D) -> void:
	var center: Vector3 = pj.gp(Jutsu._aim_ground(c, t, 6.0, 16.0))
	var fd := ((center - c.global_position) * Vector3(1, 0, 1))
	fd = fd.normalized() if fd.length() > 0.05 else c.face_dir()
	var sg := fd.cross(UP).normalized()
	_ciz_poz(pj, c, 0.20, 1.0)
	_tomar(pj, center + UP * 0.05, sg, Vector2(3.1, 1.0), 3, 1, 4.2)
	var list: Array = pj.enemies_near(c, center, 12.0).slice(0, 4)
	for ek in list.size():
		var e: Node3D = list[ek]
		_okto(pj, e, center + UP * 0.08 + sg * (ek - 1.5) * 0.5, ek)
		pj.st(e, "bind", 3.5)
		var ew = weakref(e)
		var cw = weakref(c)
		pj.every(3.5, 0.5, func(_i, _k):
			var e2 = ew.get_ref()
			var c2 = cw.get_ref()
			if pj.live(e2) and is_instance_valid(c2):
				pj.hit(c2, e2.global_position + UP, 0.8, pj.inf(c2, "fuinjutsu_okutopasu_horudo", 0.2, {"knock": 0.0})), Callable())
	Sfx.play("water", center, 0.5)


static func _okto(pj, e: Node3D, from: Vector3, ek: int) -> void:
	var ke := [e]
	var h := I.boy(e)
	var r0: float = (float(e.get("radius")) if e.get("radius") != null else 0.4) * 0.72 + 0.08
	const N := 3
	var yol := func(k: int, el: float) -> Array:                                       # üç kol: baldır, bel, göğüs; ters sırada gevşer
		var x = VFX.canli(ke)
		if x == null:
			return []
		var o: Vector3 = x.global_position
		var on := smoothstep(0.02 + 0.07 * k, 0.32 + 0.07 * k, el - ek * 0.03)
		var gev := smoothstep(2.95 + 0.18 * (N - 1 - k), 3.45 + 0.18 * (N - 1 - k), el)
		var uz := on * (1.0 - 0.92 * gev)
		if uz < 0.05:
			return []
		var y0 := h * (0.20 + 0.24 * k)
		var v := (from - o) * Vector3(1, 0, 1)
		var a0 := atan2(v.z, v.x)
		var w := 1.0 if k % 2 == 0 else -1.0
		var tut := o + Vector3(cos(a0), 0, sin(a0)) * (r0 + 0.12) + UP * y0
		var bas := from + v.normalized().cross(UP) * (k - 1) * 0.30 if v.length() > 0.05 else from
		var P := []
		for i in 32:
			var s := i / 31.0 * uz
			if s < 0.45:
				var u := s / 0.45
				var m := (bas + tut) * 0.5 + UP * (1.1 + 0.5 * k)
				P.append(bas.lerp(m, u).lerp(m.lerp(tut, u), u) + v.normalized().cross(UP) * 0.12 * sin(u * 6.0 + el * 4.0 + k) * sin(u * PI))
			else:
				var u := (s - 0.45) / 0.55
				var a := a0 + w * u * TAU * 1.35
				var sk := 1.0 + 0.10 * sin(el * 7.0 + k) - 0.10 * smoothstep(0.5, 0.7, el)
				P.append(o + Vector3(cos(a), 0, sin(a)) * (r0 + 0.10 - 0.04 * u) * sk + UP * (y0 + h * 0.13 * u + 0.05 * sin(a * 2.0)))
		return P
	_kol(pj, 4.0, N, yol, 0.135, [Color("08080D"), Color("20212D"), Color("5C6280")], 12)
	# kolların arasında beliren yazı; kilitte tek damgaya çöker
	var m := ShaderMaterial.new()
	m.shader = I.cached("mrk_yazi", func():
		var s: Shader = Shader.new()
		s.code = Game.sh(YAZI_SH)
		return s)
	var x: MeshInstance3D = I.mi(I.cached("mrk_silindir", func():
		var s: CylinderMesh = CylinderMesh.new()
		s.top_radius = 1.0
		s.bottom_radius = 1.0
		s.height = 1.0
		s.cap_top = false
		s.cap_bottom = false
		s.radial_segments = 28
		return s), m)
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	I.koy(pj, x, e.global_position)
	var kx := [x]
	var tw := x.create_tween()
	tw.tween_method(func(el: float):
		var q = VFX.canli(kx)
		var y = VFX.canli(ke)
		if q == null or y == null:
			return
		var ck := smoothstep(0.95, 1.20, el)
		m.set_shader_parameter("ac", smoothstep(0.35, 0.80, el))
		m.set_shader_parameter("cok", ck)
		q.visible = ck < 0.99
		q.global_position = y.global_position + UP * h * lerpf(0.52, 0.64, ck)
		q.global_basis = Basis(UP, el * 0.9) * Basis.from_scale(Vector3((r0 + 0.20) * (1.0 - 0.75 * ck), h * 0.70 * (1.0 - 0.85 * ck), (r0 + 0.20) * (1.0 - 0.75 * ck))), 0.0, 1.25, 1.25)
	tw.tween_callback(x.queue_free)
	pj.after(1.18, func():
		var y = VFX.canli(ke)
		if y == null or not pj.live(y):
			return
		var fd: Vector3 = y.face_dir() if y.has_method("face_dir") else Vector3.FORWARD
		_damga(pj, ke, h, fd, 2.2)
		Sfx.play("seal", y.global_position, 0.8, 0.7))


const DAMGA_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
instance uniform float a = 0.0;
varying vec2 q;
""" + I.GUR + """
void vertex() { q = UV * 2.0 - 1.0; }
void fragment() {
	float r = length(q), an = atan(q.y, q.x);
	float n = ivn(vec3(q * 7.0, 1.0));
	float m = step(abs(max(abs(q.x), abs(q.y)) - 0.80), 0.075);
	for (int i = 0; i < 4; i++) { float b = an + float(i) * 1.5708 + r * 2.6; b = mod(b + 3.14159, 6.28318) - 3.14159; m = max(m, step(abs(b) * r, 0.075 * (1.1 - r)) * step(r, 0.66)); }
	m = max(m, step(r, 0.15));
	if (m < 0.5 || n < 0.22 || n > a * 1.4) { discard; }
	ALBEDO = mix(vec3(0.05, 0.045, 0.07), vec3(0.72, 0.13, 0.10), step(0.70, max(abs(q.x), abs(q.y))));
	ALPHA = 0.97;
}
"""


static func _damga(pj, ke: Array, h: float, _fd: Vector3, dur: float) -> void:
	var x: MeshInstance3D = I.mi(I.cached("mrk_kare", func():
		var q: QuadMesh = QuadMesh.new()
		q.size = Vector2(1, 1)
		return q), I.cached("mrk_damga_m", func():
		var m := ShaderMaterial.new()
		m.shader = Shader.new()
		m.shader.code = Game.sh(DAMGA_SH)
		return m))
	I.koy(pj, x, ke[0].global_position)
	var kx := [x]
	var tw := x.create_tween()
	tw.tween_method(func(el: float):
		var q = VFX.canli(kx)
		var y = VFX.canli(ke)
		if q == null or y == null:
			return
		var fd: Vector3 = y.face_dir() if y.has_method("face_dir") else Vector3.FORWARD
		q.global_position = I.kemik(y, "UpperChest", 0.70) + fd * 0.19 * h / 1.8
		q.global_basis = Basis.looking_at(-fd, UP) * Basis.from_scale(Vector3.ONE * h * (0.21 + 0.14 * (1.0 - smoothstep(0.0, 0.10, el))))
		q.set_instance_shader_parameter("a", smoothstep(0.0, 0.05, el) * (1.0 - smoothstep(dur - 0.4, dur, el))), 0.0, dur, dur)
	tw.tween_callback(x.queue_free)


# ------------------------------------------------------------------ 134 Chōshin Giga
static func choshin_giga(pj, c: Node3D, _t: Node3D) -> void:
	_ciz_poz(pj, c, 0.30, 1.1)
	var fd: Vector3 = (c.face_dir() * Vector3(1, 0, 1)).normalized()
	var sg := fd.cross(UP).normalized()
	_tomar(pj, pj.gp(c.global_position + fd * 1.5) + UP * 0.06, sg, Vector2(3.6, 1.3), 2, 1, 1.8)
	for u in ClanConstruct.spawn(c, "ink", 1, Jutsu._jd("choshin_giga"), true):
		u.dmg *= 2.8
		u.max_hp *= 3.0
		u.hp = u.max_hp
		u.radius *= 2.0
		_dev(pj, u)
	Sfx.play("roar", c.global_position, 0.8)


static func _dev(pj, u) -> void:
	var kok := Node3D.new()
	u.vis.add_child(kok)
	var gv := Node3D.new()
	kok.add_child(gv)
	gv.add_child(_m("dev_govde"))
	var bs := Node3D.new()
	bs.position = Vector3(0, 1.44, -0.02)
	gv.add_child(bs)
	bs.add_child(_m("dev_bas"))
	var U := {}
	for w in [1.0, -1.0]:
		for q in [["kol", Vector3(0.86 * w, 1.05, 0), "dev_ustkol", Vector3(0, -0.72, 0), "dev_onkol", gv], ["bac", Vector3(0.28 * w, 1.72, 0), "dev_but", Vector3(0, -0.78, 0), "dev_baldir", kok]]:
			var a := Node3D.new()
			a.position = q[1]
			(q[5] as Node3D).add_child(a)
			var am := _m(q[2])
			am.scale.x = w
			a.add_child(am)
			var b := Node3D.new()
			b.position = q[3]
			a.add_child(b)
			var bm := _m(q[4])
			bm.scale.x = w
			b.add_child(bm)
			U[String(q[0]) + ("R" if w > 0.0 else "L")] = [a, b]
	var ku := [u]
	var S := {"v": -9.0, "el": 0.0, "o": u.global_position, "h": 0.0, "f": 0.0, "n": 0}
	u.olay = func(ne: String, p) -> void:
		var x = VFX.canli(ku)
		if ne == "vurus":
			S["v"] = S["el"]
			S["n"] += 1
			if x != null:                                                                # ağır hamlede alt kenardan damlalar
				_damla(pj, x.global_position + UP * 1.7, x.face_dir(), 12, 4.5, 0.17)
				if p != null:
					_darbe(pj, 0.34, 0.85, func(uu: float) -> Array:
						var P := []
						var sd: Vector3 = x.face_dir().cross(UP) if is_instance_valid(x) else Vector3.RIGHT
						for i in 12:
							var s := i / 11.0 * clampf(uu / 0.3, 0.0, 1.0)
							P.append((p as Vector3) + sd * (1.5 - 3.0 * s) * (1.0 if int(S["n"]) % 2 == 0 else -1.0) + UP * (0.9 - 1.1 * s))
						return P, {"sa": func(uu: float, _s: float) -> float: return 1.0 - smoothstep(0.35, 1.0, uu)})
		elif ne == "git" and x != null:
			_sutun(pj, x.global_position)
	var omur: float = float(u.life) + 0.5
	var tw := kok.create_tween()
	tw.tween_method(func(el: float):
		var x = VFX.canli(ku)
		if x == null:
			return
		var dt: float = maxf(el - float(S["el"]), 0.0001)
		S["el"] = el
		var hz: float = ((x.global_position - (S["o"] as Vector3)) * Vector3(1, 0, 1)).length() / dt
		S["o"] = x.global_position
		S["h"] = lerpf(S["h"], clampf(hz / 9.0, 0.0, 1.0), 0.12)
		var ko: float = S["h"]
		S["f"] += dt * lerpf(1.4, 8.5, ko)
		var f: float = S["f"]
		var by := smoothstep(0.10, 0.42, el)                                              # bacaklardan yükselir
		var gy := _yay((el - 0.30) / 0.30)
		var ky := smoothstep(0.48, 0.75, el)
		var hy := _yay((el - 0.58) / 0.24)
		var z: float = el - float(S["v"])
		var hz2 := (smoothstep(0.0, 0.07, z) * (1.0 - smoothstep(0.18, 0.55, z))) if z < 0.6 else 0.0
		var sag := int(S["n"]) % 2 == 0
		kok.scale = Vector3.ONE * 1.05
		kok.position.y = 0.05 * absf(sin(f)) * ko
		gv.position.y = 1.80 * by - 0.05 + 0.02 * sin(el * 1.8) - 0.12 * hz2
		gv.scale = Vector3(maxf(gy, 0.03), maxf(gy, 0.03), maxf(gy, 0.03))
		gv.rotation = Vector3(-0.10 * ko - 0.30 * hz2, (0.55 if sag else -0.55) * hz2 + 0.10 * ko * sin(f), 0.03 * sin(el * 1.3))
		bs.scale = Vector3.ONE * maxf(hy, 0.03)
		bs.rotation = Vector3(0.14 * hz2, 0.16 * sin(el * 0.8) * (1.0 - ko), 0)
		for w in ["R", "L"]:
			var sn := 1.0 if w == "R" else -1.0
			var bc: Array = U["bac" + w]
			(bc[0] as Node3D).scale = Vector3.ONE * maxf(by, 0.03)
			(bc[0] as Node3D).position.y = 1.72 * maxf(by, 0.02)
			var ad := sin(f + (0.0 if sn > 0.0 else PI))
			(bc[0] as Node3D).rotation = Vector3(0.62 * ko * ad + 0.10 * (1.0 - ko) * sn, 0, 0.09 * sn)
			(bc[1] as Node3D).rotation.x = -0.70 * ko * maxf(0.0, cos(f + (0.0 if sn > 0.0 else PI))) - 0.08
			var kl: Array = U["kol" + w]
			var vr: float = hz2 if (w == "R") == sag else 0.0
			(kl[0] as Node3D).scale = Vector3.ONE * maxf(ky, 0.03)
			(kl[0] as Node3D).rotation = Vector3(-0.50 * ko * ad + 1.55 * vr + 0.12, 0, sn * (0.30 - 0.15 * vr))
			(kl[1] as Node3D).rotation.x = 0.85 - 0.65 * vr + 0.25 * ko, 0.0, omur, omur)
	_leke(pj, u.global_position, 2.1, 1.6, 0.4)


static func _sutun(pj, p: Vector3) -> void:   # beden uzun yazı sütunlarına çözülür
	var g: Vector3 = pj.gp(p)
	for k in 9:
		var a := k * 2.4
		var r := 0.35 + 0.75 * fposmod(k * 0.41, 1.0)
		var o := g + Vector3(cos(a), 0, sin(a)) * r
		var h := 3.5 - 1.1 * r
		_darbe(pj, 1.0 + 0.05 * k, 0.30, func(u: float) -> Array:
			var dus := smoothstep(0.12 + 0.03 * k, 0.95, u)
			var P := []
			for i in 12:
				var s := i / 11.0
				P.append(o + UP * (h * s * (1.0 - dus) + 0.06) + Vector3(cos(a), 0, sin(a)) * (0.12 * sin(s * 11.0 + k) + 0.6 * dus * (1.0 - s)))
			return P, {"incel": 0.15, "sa": func(u: float, _s: float) -> float: return 0.80 - 0.8 * smoothstep(0.7, 1.0, u)})
	_leke(pj, g, 2.4, 2.0, 0.8)
	_damla(pj, g + UP * 1.8, UP, 16, 3.4, 0.17)


# ------------------------------------------------------------------ 135 Chōjū Giga: Tora
static func hoki_sumi_tora(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 24.0)
	_ciz_poz(pj, c, 0.32, 1.15)
	var fd: Vector3 = c.face_dir()
	var sg := fd.cross(UP)
	_tomar(pj, pj.gp(c.global_position + fd * 1.4) + UP * 0.06, sg.normalized(), Vector2(3.2, 1.0), 1, 1, 1.4)
	for k in 2:
		var w := -1.0 if k == 0 else 1.0
		pj.after(0.35, func():
			if not pj.live(c):
				return
			var f2: Vector3 = c.face_dir()
			var at: Vector3 = pj.gp(c.global_position + f2 * 1.5 + f2.cross(UP) * w * 1.5)
			var goal: Vector3 = pj.gp(tt.global_position if tt and pj.live(tt) else at + f2 * 10.0)
			var D := _hayvan("kap_bas")
			var kok: Node3D = D["kok"]
			pj.scene_add(kok, at)
			_kuyruk(pj, D, 0.95)
			var y := (goal - at) * Vector3(1, 0, 1)
			y = y.normalized() if y.length() > 0.05 else f2
			var fz := 0.30 * k                                                            # sıçrayışlar yarım adım ayrı
			var kk := [kok]
			var tw := kok.create_tween()
			tw.tween_method(func(el: float):
				var x = VFX.canli(kk)
				if x == null:
					return
				var u := clampf(el / 0.5, 0.0, 1.0)
				var gu := u * u
				var cik := smoothstep(0.0, 0.14, el)
				var sic := sin(clampf((u - 0.12 - fz * 0.5) / (0.88 - fz * 0.5), 0.0, 1.0) * PI)
				var p := at.lerp(goal - y * 0.9, gu)
				var kv := (1.0 - cik)
				x.global_position = pj.gp(p) + UP * (1.15 * sic * (1.0 - 0.25 * k) - 0.75 * kv)
				x.global_basis = Basis(UP, atan2(-y.x, -y.z)) * Basis(Vector3.RIGHT, 0.55 * cos(clampf(u * 1.1, 0.0, 1.0) * PI) * smoothstep(0.05, 0.25, u) + 0.55 * kv) * Basis.from_scale(Vector3.ONE * (1.05 - 0.6 * kv))
				_yuru(D, el, 1.0 - 0.8 * sic, sic * 0.95, smoothstep(0.42, 0.5, el)), 0.0, 0.5, 0.5)
			tw.tween_callback(func():
				for i in 3:
					_kuru(pj, goal + UP * 1.15 + y.cross(UP) * w * 0.15, i, y, 1.7)
				_damla(pj, goal + UP, y * 0.5 + UP * 0.3, 10, 4.2, 0.13)
				if pj.live(c):
					pj.hit(c, goal + UP, 2.5, pj.inf(c, "hoki_sumi_tora", 1.0, {"knock": 12.0, "launch": 3.0, "kind": "heavy"})))
			tw.tween_method(func(u: float):                                                  # lekeye karışır, en son kuyruk ucu
				var x = VFX.canli(kk)
				if x != null:
					x.global_position.y -= 0.022
					x.scale = Vector3(1.05, 1.05 * (1.0 - 0.85 * u), 1.05)
					for g in x.find_children("*", "MeshInstance3D", true, false):
						g.set_instance_shader_parameter("sil", smoothstep(0.1, 1.0, u)), 0.0, 1.0, 0.36)
			tw.tween_callback(kok.queue_free)
			pj.after(0.55, func(): _leke(pj, goal - y * 0.8, 1.4, 2.0, 0.35)))
	Sfx.play("roar", c.global_position, 1.2)


# ------------------------------------------------------------------ 136 Chōjū Giga: Tori
static func hoki_sumi_tori(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.6)
	var AR := {"RightUpperArm": Vector3(-0.95, 0.10, 0.25), "RightLowerArm": Vector3(-0.92, 0.25, 0.30)}
	var AL := {"LeftUpperArm": Vector3(0.95, 0.10, 0.25), "LeftLowerArm": Vector3(0.92, 0.25, 0.30)}
	J.poz(pj, c, 0.9, 0.15, [J.K(0.0, 0.42, 0, 26, CIZ_R, J.G_L, LG.LOW), J.K(0.14, 0.40, 0, 4, AR, AL, LG.LOW), J.K(0.45, 0.50, 0, 18, J.G_R, J.G_L, LG.LOW), J.K(0.9, 0.20, 0, 8, J.G_R, J.G_L, LG.FIGHT)])
	var kok := Node3D.new()
	var gv := Node3D.new()
	kok.add_child(gv)
	gv.add_child(_m("tori_govde"))
	var W := []
	for w in [1.0, -1.0]:
		var a := Node3D.new()
		a.position = Vector3(0.32 * w, 0.10, -0.30)
		gv.add_child(a)
		var am := _m("tori_kanat")
		am.scale.x = w
		a.add_child(am)
		var b := Node3D.new()
		b.position = Vector3(1.40 * w, 0, 0)
		a.add_child(b)
		var bm := _m("tori_uc")
		bm.scale.x = w
		b.add_child(bm)
		W.append([a, b, w])
	var holder: Node3D = c.model if "model" in c and c.model else c
	holder.add_child(kok)
	kok.position = Vector3(0, -0.36, 0)
	c.velocity.y = 12.0
	if c is Player:
		Buffs.add("sumi_tori", 8.0, {"speed": 1.5, "_name": "Mürekkep Kuşu", "_desc": "kuşun sırtında süzülürsün"})
	var g0: Vector3 = pj.gp(c.global_position)
	var fd: Vector3 = c.face_dir()
	for w in [-1.0, 1.0]:                                                            # kanat eksenleri yere çizilir
		_darbe(pj, 0.7, 0.40, func(u: float) -> Array:
			var z := clampf(u / 0.25, 0.0, 1.0)
			var P := []
			for i in 12:
				var s := z * i / 11.0
				P.append(g0 + UP * 0.07 + fd.cross(UP) * w * 3.1 * s + fd * (0.5 * sin(s * 2.6) - 0.5 * s))
			return P, {"yer": true, "sa": func(u: float, _s: float) -> float: return 1.0 - smoothstep(0.5, 1.0, u)})
	_leke(pj, g0, 1.2, 1.0, 0.3)
	var kk := [kok]
	var kc := [c]
	var S := {"f": 0.0, "son": 0.0}
	var bitir := func() -> void:                                                       # inişte ya da süre sonunda bir kez
		var x = VFX.canli(kk)
		if x == null:
			return
		var p: Vector3 = x.global_position
		var sg: Vector3 = x.global_basis.x.normalized()
		for w in [-1.0, 1.0]:                                                        # kanatlar iki yana boya bırakır
			_darbe(pj, 0.9, 0.85, func(u: float) -> Array:
				var P := []
				for i in 11:
					var s := i / 10.0
					P.append(p + sg * w * (0.4 + 2.6 * s) + UP * (0.35 * sin(s * 2.4) - 1.1 * u * u * (0.4 + s)))
				return P, {"incel": 0.45, "sa": func(u: float, _s: float) -> float: return 1.0 - smoothstep(0.15, 1.0, u)})
		_darbe(pj, 1.5, 0.13, func(u: float) -> Array:                                    # son tüy çizgiye döner
			var P := []
			var o := p + UP * (0.8 - 1.5 * u) + sg * 0.5 * sin(u * 7.0)
			for i in 7:
				P.append(o + (sg * cos(u * 3.0) + UP * 0.5 * sin(u * 5.0)) * (i / 6.0 - 0.5) * 0.9)
			return P)
		_damla(pj, p, Vector3.DOWN, 12, 2.0, 0.14)
		x.queue_free()
	var tw := kok.create_tween()
	tw.tween_method(func(el: float):
		var x = VFX.canli(kk)
		var y = VFX.canli(kc)
		if x == null or y == null:
			return
		if el > 0.9 and (y as Node3D).global_position.y - (pj.gp((y as Node3D).global_position) as Vector3).y < 0.35:                                 # yere konunca kuş boyaya döner
			bitir.call()
			return
		var dt: float = el - float(S["son"])
		S["son"] = el
		var hz := clampf(Vector2(y.velocity.x, y.velocity.z).length() / 14.0, 0.0, 1.0)
		var yk: float = clampf(y.velocity.y / 8.0, 0.0, 1.0)
		S["f"] += dt * (4.0 + 5.0 * yk + 1.5 * hz)
		var f: float = S["f"]
		var gu := _yay(el / 0.24)
		var ka := _yay((el - 0.12) / 0.26)
		var ku := _yay((el - 0.24) / 0.30)
		gv.scale = Vector3.ONE * maxf(gu, 0.03)
		gv.position.y = 0.06 * sin(f - 0.7) - 0.14 * exp(-maxf(0.0, el - 0.4) * 5.0) * smoothstep(0.3, 0.45, el)
		gv.rotation.x = 0.42 * (1.0 - smoothstep(0.1, 0.6, el)) + 0.05 * sin(f) - 0.08 * hz            # önce göğsünü kaldırır
		var gen := lerpf(0.28, 0.75, maxf(yk, 0.35))
		for q in W:
			var w: float = q[2]
			(q[0] as Node3D).basis = Basis(UP, -w * (0.10 + 0.22 * hz)) * Basis(Vector3.BACK, w * (0.14 + gen * sin(f))) * Basis.from_scale(Vector3(maxf(ka, 0.03), 1, lerpf(0.4, 1.0, ka)))
			(q[1] as Node3D).basis = Basis(UP, -w * (0.12 + 0.15 * hz)) * Basis(Vector3.BACK, w * (-0.05 + gen * 0.95 * sin(f - 1.05))) * Basis.from_scale(Vector3(maxf(ku, 0.03), 1, lerpf(0.4, 1.0, ku))), 0.0, 8.0, 8.0)
	tw.tween_callback(bitir)
	pj.every(8.0, 0.1, func(_i, _k):
		var y: Node3D = VFX.canli(kc)
		if pj.live(y) and y.velocity.y < -1.0:
			y.velocity.y = -1.0, Callable())
	Sfx.play("wind", c.global_position, 1.2)
