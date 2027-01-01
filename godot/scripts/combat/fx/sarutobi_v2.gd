class_name SarutobiV2
## Sarutobi (klan 243, 245, 246, 251), Senju (252), Shimura (254, 260, 261, 262). Oynanış sayıları eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const MO = preload("res://scripts/combat/fx/momochi_v2.gd")
const ML = preload("res://scripts/combat/fx/lib/mokuton_lib.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const YerIzi = preload("res://scripts/world/yer_izi.gd")
const UP := Vector3.UP
const PAL := [Color("603528"), Color("D56F2A"), Color("FFE18B")]
const SEN := [Color("273E38"), Color("66845D"), Color("C4D69A")]
const SHI := [Color("537A70"), Color("A3D8B1"), Color("ECFFF4")]
const MUR := [Color("0D1413"), Color("22302C"), Color("ECFFF4")]
const MUK := [Color("0D1413"), Color("22302C"), Color("4E6A60")]
const CEL := [Color("4A5058"), Color("A9B1BB"), Color("F4F7FA")]
const KABUK := Color(0.40, 0.39, 0.29)

## Bıçaktan uzayan düz, saydam yüzey: UV.x boy, UV.y sırt 0 -> ağız 1
const KESIT_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
instance uniform float bas = 1.0;
instance uniform float kuy = 0.0;
instance uniform float fade = 1.0;
""" + I.GUR + """
void fragment() {
	float u = UV.x;
	float e = UV.y;
	if (u > bas || u < kuy) {
		discard;
	}
	float n = ivn(vec3(u * 22.0 - TIME * 10.0, e * 5.0, 1.0));
	float ag = smoothstep(0.82, 0.97, e);
	float srt = smoothstep(0.10, 0.0, e);
	float lif = smoothstep(0.52, 0.80, n) * (1.0 - e * 0.4);
	float on = bas < 0.999 ? smoothstep(bas - 0.10, bas, u) : 0.0;
	ALBEDO = mix(mix(c0, c1, 0.55 + 0.45 * e), c2, clamp(max(ag, lif * 0.55) + on * 0.5, 0.0, 1.0));
	ALPHA = clamp(0.20 + e * 0.26 + lif * 0.22 + ag * 0.6 + srt * 0.30, 0.0, 0.96) * fade * smoothstep(0.0, 0.06, u - kuy + 0.012);
}
"""

## Mühür kâğıdı: üst köşeleri titrer, üstünde fırça yazısı
const KAGIT_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
""" + I.RENK + """
instance uniform float faz = 0.0;
instance uniform float yan = 0.0;
varying float kiv;
void vertex() {
	float h = 1.0 - UV.y;
	float x = abs(UV.x - 0.5) * 2.0;
	kiv = h * h * x;
	VERTEX.z += kiv * (0.055 + 0.045 * sin(TIME * 23.0 + faz + UV.x * 4.0)) + 0.012 * h * sin(TIME * 13.0 + faz);
}
float ci(vec2 p, vec2 a, vec2 b, float w) {
	vec2 v = b - a;
	float u = clamp(dot(p - a, v) / dot(v, v), 0.0, 1.0);
	return length(p - a - v * u) - w * (1.0 - 0.5 * u);
}
void fragment() {
	vec2 p = (UV * 2.0 - 1.0) * vec2(0.46, 1.0);
	float d = 9.0;
	d = min(d, ci(p, vec2(0.0, -0.80), vec2(0.02, 0.78), 0.055));
	d = min(d, ci(p, vec2(-0.27, -0.52), vec2(0.28, -0.58), 0.050));
	d = min(d, ci(p, vec2(-0.20, -0.22), vec2(0.22, -0.27), 0.045));
	d = min(d, ci(p, vec2(-0.02, 0.0), vec2(-0.30, 0.34), 0.050));
	d = min(d, ci(p, vec2(0.03, 0.0), vec2(0.30, 0.36), 0.050));
	d = min(d, ci(p, vec2(-0.18, 0.58), vec2(0.20, 0.54), 0.045));
	float ke = smoothstep(0.86, 0.94, max(abs(p.x) / 0.46, abs(p.y)));
	vec3 col = mix(vec3(0.96, 0.89, 0.74), c2, 0.35) * (0.90 + kiv * 1.2);
	col = mix(col, c0, max(smoothstep(0.012, -0.012, d), ke * 0.45));
	ALBEDO = mix(col, c2 * 1.2, yan * 0.7);
}
"""

## Etiketler arasında gerilen zar: ger 0 sarkık, 1 gergin
const ZAR_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
instance uniform float ger = 0.0;
instance uniform float ac = 0.0;
instance uniform float fade = 1.0;
instance uniform float sark = 1.2;
""" + I.GUR + """
void vertex() {
	float k = sin(UV.x * 3.14159);
	VERTEX.z += k * sark * (1.0 - ger) * (0.35 + UV.y * 0.65);
	VERTEX.y *= mix(1.0, 1.0 - 0.45 * k * (1.0 - ger), UV.y);
}
void fragment() {
	float u = UV.x;
	float v = UV.y;
	if (abs(u - 0.5) * 2.0 < 1.0 - ac) {   // iki etiketten ortaya doğru kapanır
		discard;
	}
	float n = ivn(vec3(u * 5.0, v * 26.0 - u * 2.0, 3.0));
	float lif = smoothstep(0.56, 0.86, n);
	float ust = smoothstep(0.90, 0.985, v) + smoothstep(0.05, 0.0, v) * 0.6;
	float yan = smoothstep(0.94, 1.0, abs(u - 0.5) * 2.0);
	ALBEDO = mix(mix(c0, c1, 0.6 + 0.4 * v), c2, clamp(ust + lif * 0.6 + yan, 0.0, 1.0));
	ALPHA = clamp(0.20 + lif * 0.25 + ust * 0.6 + yan * 0.5 + ger * 0.06, 0.0, 0.95) * fade;
}
"""

## Mühür yüzü: COLOR = üçgen koordinatı, kenara koşut yazı sıraları
const YUZ_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
instance uniform float bas = 1.0;
instance uniform float fade = 1.0;
""" + I.GUR + """
void fragment() {
	float h = COLOR.b;            // tabandan (0) tepeye (1)
	if (h > bas) {
		discard;
	}
	float ke = min(min(COLOR.r, COLOR.g), COLOR.b);
	float x = (COLOR.g - COLOR.r) * 6.0;
	float sir = h * 7.0;
	float r = fract(sir);
	float no = floor(sir);
	float cz = smoothstep(0.10, 0.05, abs(r - 0.12));
	float bo = ih(vec3(floor(x * 2.2 + no * 0.7), no, 2.0));
	float fx = fract(x * 2.2 + no * 0.7);
	float yz = smoothstep(0.17, 0.11, abs(fx - 0.5) * (0.6 + bo)) * smoothstep(0.22, 0.28, r) * smoothstep(0.62 + bo * 0.25, 0.56 + bo * 0.25, r) * step(0.22, bo);
	yz = max(yz, smoothstep(0.07, 0.04, abs(r - 0.45)) * smoothstep(0.42, 0.36, abs(fx - 0.5)) * step(0.5, bo));
	float kn = smoothstep(0.035, 0.012, ke);
	float on = bas < 0.999 ? smoothstep(bas - 0.08, bas, h) : 0.0;
	float n = ivn(vec3(x, h * 5.0 - TIME * 0.7, 1.0));
	ALBEDO = mix(mix(c0, c1, 0.35 + n * 0.6), c2, clamp(max(kn, max(cz * 0.8, yz)) + on, 0.0, 1.0));
	ALPHA = clamp(0.24 + n * 0.16 + kn * 0.7 + cz * 0.35 + yz * 0.55 + on * 0.5, 0.0, 0.96) * fade;
}
"""

## Göz hizasına oturan karanlık kuşak: iki şakaktan ortaya kapanır, son açıklık ince yarık
const KUSAK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
instance uniform float k = 0.0;
""" + I.GUR + """
void fragment() {
	float x = abs(UV.x - 0.5) * 2.0;
	float y = abs(UV.y - 0.5) * 2.0;
	float n = ivn(vec3(UV.x * 7.0, UV.y * 3.0, TIME * 0.8));
	float gen = mix(1.05, 0.22, smoothstep(0.0, 0.65, k));
	float yuk = mix(1.4, 0.05, smoothstep(0.45, 0.95, k));
	float ac = 1.0 - smoothstep(0.75, 1.0, length(vec2(x / gen, y / yuk)));
	ac *= 1.0 - smoothstep(0.97, 1.0, k) * 0.75;
	float ka = smoothstep(1.0, 0.35, y + (n - 0.5) * 0.9 + x * x * 0.25);
	ALBEDO = mix(c0 * 0.22, c2, ac * smoothstep(0.45, 0.8, k));
	ALPHA = clamp(ka * (1.0 - ac) * smoothstep(0.0, 0.15, k) + ac * smoothstep(0.45, 0.8, k) * 0.9 * step(y, 0.5), 0.0, 1.0) * smoothstep(1.0, 0.55, x + (n - 0.5) * 0.3);
}
"""

## Göğüsteki dört işaret: ortadan dört yöne açılır, arkasında kuru mürekkep izi bırakır
const DORT_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
instance uniform float ac = 0.0;
instance uniform float fade = 1.0;
""" + I.GUR + """
float ku(vec2 p, vec2 b) {
	vec2 d = abs(p) - b;
	return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0);
}
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	p.y = -p.y;
	float d = 9.0;
	float iz = 0.0;
	for (int q = 0; q < 4; q++) {
		float g = clamp(ac * 2.2 - float(q) * 0.28, 0.0, 1.0);
		if (g <= 0.0) {
			continue;
		}
		float a = float(q) * 1.5708;
		vec2 yn = vec2(sin(a), cos(a));
		vec2 l = vec2(p.x * yn.y - p.y * yn.x, dot(p, yn));
		float yer = mix(0.06, 0.58, g);
		for (int s = 0; s < 3; s++) {
			float y0 = l.y - yer - (float(s) - 1.0) * 0.115;
			float w = 0.20 * g;
			float bl = mod(float(q + s), 2.0) < 0.5 ? ku(vec2(l.x, y0), vec2(w, 0.022)) : min(ku(vec2(abs(l.x) - w * 0.62, y0), vec2(w * 0.38, 0.022)), 9.0);
			d = min(d, bl - 0.012);
		}
		float kr = ivn(vec3(l * 26.0, float(q)));
		iz = max(iz, smoothstep(0.035, 0.0, abs(l.x + sin(l.y * 9.0) * 0.02)) * step(0.03, l.y) * step(l.y, yer) * step(0.42, kr));
	}
	float n = ivn(vec3(p * 13.0, 1.0));
	float a2 = max(smoothstep(0.018, -0.018, d + (n - 0.5) * 0.03), iz * 0.75);
	float ha = smoothstep(0.10, 0.0, d);
	ALBEDO = mix(c1, c0, a2);
	ALPHA = max(a2, ha * 0.25) * fade;
}
"""

## Mürekkep küresi: dört temas noktasından sınıra yayılır
const KURE_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
instance uniform float bas = 0.0;
instance uniform float fade = 1.0;
varying vec3 lp;
""" + I.GUR + """
void vertex() {
	lp = normalize(VERTEX);
}
void fragment() {
	float m = max(max(dot(lp, normalize(vec3(1.0, 0.35, 0.0))), dot(lp, normalize(vec3(-1.0, 0.35, 0.0)))), max(dot(lp, normalize(vec3(0.0, 0.35, 1.0))), dot(lp, normalize(vec3(0.0, 0.35, -1.0)))));
	float n = ivn(lp * 5.0 + vec3(0.0, TIME * 0.6, 0.0)) * 0.6 + ivn(lp * 13.0) * 0.4;
	float u = (1.0 - m) + (n - 0.5) * 0.35;
	float kn = bas * 1.35;
	float ic = smoothstep(kn, kn - 0.06, u);
	float on = smoothstep(kn - 0.14, kn - 0.02, u) * ic;
	float fr = 1.0 - abs(dot(normalize(NORMAL), VIEW));
	float al = atan(lp.z, lp.x);
	float bur = ivn(vec3(cos(al) * 2.0 + lp.y * 2.6 + TIME * 0.9, sin(al) * 2.0 - lp.y * 2.6, lp.y * 9.0 + TIME * 1.6));
	float cz = smoothstep(0.62, 0.80, bur);
	vec3 col = mix(c0, c1, cz * 0.8 + fr * 0.4);
	col = mix(col, c2, clamp(smoothstep(0.90, 0.99, fr) * 0.55 + on * 0.55 * (1.0 - smoothstep(0.9, 1.0, bas)), 0.0, 1.0));
	ALBEDO = col;
	ALPHA = ic * fade * (0.62 + fr * 0.33 + cz * 0.12);
}
"""

## Hedefin altındaki toprak: kab ile kabarır, cok ile ortası içeri göçer
const TUMSEK_SH := """
shader_type spatial;
render_mode cull_disabled, shadows_disabled;
instance uniform float kab = 0.0;
instance uniform float cok = 0.0;
instance uniform float fade = 1.0;
instance uniform vec3 toprak = vec3(0.45, 0.34, 0.23);
instance uniform float olc = 1.0;
varying float vr;
varying vec3 vp;
""" + I.GUR + """
float hy(vec2 p) {
	float r = length(p);
	float a = atan(p.y, p.x);
	float n = ivn(vec3(cos(a) * 2.2, sin(a) * 2.2, r * 3.0));
	float t = (1.0 - smoothstep(0.0, 1.0, r)) * (0.75 + n * 0.5);
	float du = exp(-pow((r - 0.62) * 5.0, 2.0)) * (0.7 + n * 0.7);
	return t * 0.55 * kab * (1.0 - cok) + (du * 0.20 - (1.0 - smoothstep(0.1, 0.62, r)) * 0.06) * cok;
}
void vertex() {
	vr = length(VERTEX.xz);
	vp = VERTEX;
	float e = 0.03;
	float h = hy(VERTEX.xz);
	NORMAL = normalize(vec3(h - hy(VERTEX.xz + vec2(e, 0.0)), e, h - hy(VERTEX.xz + vec2(0.0, e))));
	VERTEX.y += h;
}
void fragment() {
	float a = atan(vp.z, vp.x);
	float n = ivn(vec3(vp.xz * 9.0, 1.0));
	float n2 = ivn(vec3(cos(a) * 5.0, sin(a) * 5.0, 7.0));
	float ya = abs(fract(a * 1.43 + (n - 0.5) * 0.35) - 0.5);
	float yar = smoothstep(0.075 * (1.3 - vr), 0.0, ya) * step(vr, 0.55 + n2 * 0.4) * max(kab, cok);
	vec3 col = mix(toprak * 0.78, toprak * 1.12, smoothstep(0.3, 0.7, n));
	col = mix(col, toprak * 0.24, max(yar, cok * (1.0 - smoothstep(0.18, 0.58, vr + (n - 0.5) * 0.2)) * 0.9));
	ALBEDO = col;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
	ALPHA = fade * (1.0 - smoothstep(0.72, 0.98, vr + (n2 - 0.5) * 0.25)) * smoothstep(0.0, 0.2, max(kab, cok));
}
"""


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func _mt(kod: String, ad: String, pal: Array) -> ShaderMaterial:
	return I.cached("srt_m_" + ad, func(): return Y._mal(kod, "srt_" + ad, pal))


static func nefes(p: Vector3, g := 1.0) -> void:   # dolu nefes + tok hava
	Sfx.play("wind", p, 1.25, 0.6 * g)
	Sfx.play("swing_heavy", p, 0.85, 0.7 * g)


static func emis(p: Vector3, g := 1.0) -> void:   # kısa emiş + sert ıslık
	Sfx.play("wind", p, 1.8, 0.45 * g)
	Sfx.play("whoosh", p, 1.7, 0.6 * g)


# ================================================================== 243 Chakura-tō: Maichimonji
static func _kesit_mesh() -> ArrayMesh:   # +Z boyunca 1 birim; sırt düz (x=0), ağız dışa hafif bombeli, uçta birleşir
	var st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var N = 28
	var P = []
	for i in N + 1:
		var u = float(i) / N
		var w = (0.55 + 0.45 * sin(u * PI * 0.75)) * sqrt(maxf(0.0, 1.0 - pow(u, 5.0)))
		P.append([Vector3(0, 0, u), Vector3(w * 0.5, 0.05 * sin(u * PI), u), Vector3(w, 0, u), u])
	for i in N:
		for b in 2:
			for q in [[i, b], [i + 1, b], [i + 1, b + 1], [i, b], [i + 1, b + 1], [i, b + 1]]:
				st.set_uv(Vector2(P[q[0]][3], q[1] * 0.5))
				st.add_vertex(P[q[0]][q[1]])
	return st.commit()


static func chakura_to_maichimonji(pj, c: Node3D, t: Node3D) -> void:
	var id = "chakura_to_maichimonji"
	var tt = pj.tg(c, t, 15.0)
	var d: Vector3 = pj.fwd(c, t)
	pj.busy(c, 0.6)
	pj._face(c, tt)
	MO.cek(c)
	# bıçak göğüs hizasında yatay: sırt kıpırdamaz, gövde tek parça döner
	var ku = {"RightUpperArm": Vector3(0.55, -0.05, 0.80), "RightLowerArm": Vector3(0.95, 0.05, 0.25)}
	var so = {"LeftUpperArm": Vector3(0.35, -0.35, 0.65), "LeftLowerArm": Vector3(-0.60, 0.25, 0.70)}
	var vu = {"RightUpperArm": Vector3(-0.45, 0.02, 0.90), "RightLowerArm": Vector3(-0.55, 0.02, 0.85)}
	J.poz(pj, c, 0.72, 0.30, [J.K(0.0, 0.25, -30, 4, ku, so, LG.SHIFT, Vector3(-0.35, 0, 0.94)), J.K(0.22, 0.42, -46, 8, ku, so, LG.SHIFT, Vector3(-0.35, 0, 0.94)),
		J.K(0.32, 0.46, 34, 14, vu, J.G_L, LG.STEPIN, Vector3(0, 0, 1)), J.K(0.52, 0.46, 40, 14, vu, J.G_L, LG.STEPIN, Vector3(-0.2, 0, 1)), J.K(0.72, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("wind", c.global_position, 1.35, 0.55)
	var n = I.mi(I.cached("srt_kesit", _kesit_mesh), _mt(KESIT_SH, "kesit", PAL))
	n.extra_cull_margin = 20.0
	I.koy(pj, n, c.global_position)
	var el: Callable = J.kon(pj, c, "RightHand", 0.75)
	var s := {"L": 0.2, "w": 0.10, "a": 0.0}
	var kn := [n]
	var yon = func(a: float) -> Basis:
		var z := d.rotated(UP, a)
		var x := z.cross(UP).normalized()   # kesici kenar sağa bakar
		return Basis(x, x.cross(-z).normalized(), z) * Basis(Vector3(0, 0, 1), -0.62)   # hafif yatık: her açıdan yüzeyi okunur
	pj.every(0.70, 1.0 / 60.0, func(_i, _k):
		var q = VFX.canli(kn)
		if q != null:
			q.global_transform = Transform3D(yon.call(s["a"]) * Basis.from_scale(Vector3(s["w"], 1.0, s["L"])), el.call().origin))
	var tw = n.create_tween()   # önce bıçak boyu kadar uzar, sonra tek nefeste menzile açılır
	tw.tween_method(func(v: float): s["L"] = lerpf(0.2, 1.3, v); s["w"] = lerpf(0.08, 0.22, v); s["a"] = 0.55, 0.0, 1.0, 0.24)
	tw.tween_interval(0.05)
	tw.tween_method(func(v: float): s["L"] = lerpf(1.3, 15.4, v); s["w"] = lerpf(0.22, 1.15, v); s["a"] = lerpf(0.10, 0.0, v), 0.0, 1.0, 0.07)
	tw.tween_method(func(v: float): s["a"] = lerpf(0.0, -0.06, v), 0.0, 1.0, 0.14)
	tw.tween_method(func(v: float):
		var q = VFX.canli(kn)
		if q != null:
			q.set_instance_shader_parameter("kuy", v), 0.0, 1.0, 0.16)
	tw.tween_callback(n.queue_free)
	var cw = weakref(c)
	pj.after(0.3, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var a = cc.global_position + UP * 1.1 + d * 0.5
		var b = a + d * 15.0
		for k in 10:
			pj.hit(cc, a.lerp(b, k / 9.0), 0.9, pj.inf(cc, id, 0.25, {"knock": 6.0, "kind": "heavy"}))
		nefes(a)
		var x := d.cross(UP).normalized()
		for k in 6:   # ağzın altındaki toz iki yana yatar
			var g: Vector3 = pj.gp(a + d * (1.5 + k * 2.4))
			Y._toz(pj, g + UP * 0.2, 0.75, 0.55, x * (1.3 if k % 2 == 0 else -1.3) + UP * 0.1, Y.YER, 0.5)
			YerIzi.ekle(g, 0.9, 3, 2.0, d)
		if tt != null and is_instance_valid(tt) and pj.live(tt):
			var h: Vector3 = tt.global_position + UP * 1.1 * ClanJutsu.body_scale(tt)
			I.sac(pj, I.kiymik_mesh(), PAL, h, 7, 4.2, 0.3, 0.06, {"yon": d + x * 0.6, "dus": 5.0}))


# ================================================================== 245 Kongō Fūin: En'yō Fūsatsu
static func _kagit_mesh() -> ArrayMesh:
	var q = PlaneMesh.new()
	q.orientation = PlaneMesh.FACE_Z
	q.size = Vector2(0.46, 1.0)
	q.subdivide_width = 5
	q.subdivide_depth = 7
	q.center_offset = Vector3(0, 0.5, 0)
	var a = ArrayMesh.new()
	a.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, q.get_mesh_arrays())
	return a


static func kagit(s := 1.0) -> MeshInstance3D:
	var n = I.mi(I.cached("srt_kagit", _kagit_mesh), _mt(KAGIT_SH, "kagit", PAL))
	n.scale = Vector3.ONE * s
	n.set_instance_shader_parameter("faz", randf() * 6.0)
	return n


## Enma'nın eli: geniş avuç, uzun boğumlu kalın parmaklar, kısa aşağıda başparmak, bilekte tüy. Avuç -Y, parmaklar +Z
static func maymun_eli(s: float) -> Node3D:
	var r = Node3D.new()
	var m = I.mat("govde", PAL, {"lif": 1.0})
	r.add_child(I.mi(I.cached("srt_avuc", func(): return I.boru([Vector3(0, 0.62, -1.15), Vector3(0, 0.34, -0.80), Vector3(0, 0.08, -0.42), Vector3(0, 0.0, -0.10), Vector3(0, 0.02, 0.25), Vector3(0, 0.0, 0.50)],
		[0.10, 0.26, 0.30, 0.46, 0.50, 0.30], 16, 0.55)), m))
	var ps = []
	for f in 4:
		var kk = Node3D.new()
		r.add_child(kk)
		kk.position = Vector3((f - 1.5) * 0.25, 0.02, 0.44 - absf(f - 1.4) * 0.05)
		kk.rotation.y = (f - 1.5) * 0.10
		var zn = [kk]
		var on: Node3D = kk
		for q in 3:
			var L: float = [0.42, 0.34, 0.27][q] * [0.94, 1.05, 1.0, 0.84][f]
			var R: float = [0.125, 0.112, 0.095][q]
			on.add_child(I.mi(I.cached("srt_p%d_%d" % [f, q], func():
				return I.boru([Vector3(0, 0, -0.13), Vector3(0, 0.0, -0.09), Vector3(0, 0.0, -0.02), Vector3(0, 0.022, L * 0.42), Vector3(0, 0.0, L * 0.86), Vector3(0, 0, L + 0.03), Vector3(0, 0, L + 0.09)], [0.006, R * 0.70, R * 1.02, R * 0.84, R * 1.02, R * 0.74, 0.006], 14)), m))
			if q == 2:
				var ti = I.mi(I.cached("srt_tirnak", func(): return I.boru([Vector3(0, 0.05, 0.10), Vector3(0, 0.07, 0.22), Vector3(0, 0.02, 0.36)], [0.055, 0.06, 0.004], 7, 0.45)), I.mat("govde", CEL))
				on.add_child(ti)
				ti.position = Vector3(0, 0, L - 0.16)
			else:
				var j = Node3D.new()
				on.add_child(j)
				j.position = Vector3(0, 0, L)
				zn.append(j)
				on = j
		ps.append(zn)
	var bp = Node3D.new()
	r.add_child(bp)
	bp.position = Vector3(-0.42, -0.06, -0.05)
	bp.rotation.y = -0.65
	bp.add_child(I.mi(I.cached("srt_bas", func(): return I.boru([Vector3(0, 0, -0.10), Vector3(0, 0, 0.18), Vector3(0.02, -0.03, 0.40), Vector3(0.05, -0.05, 0.56)], [0.15, 0.125, 0.11, 0.03], 10)), m))
	ps.append([bp])
	for k in 16:   # bilek tüyü: iki sıra, geriye yatık kıvrık tutam
		var a = TAU * k / 16.0 + (k % 2) * 0.2
		var o = Vector3(cos(a) * 0.30, 0.10 + sin(a) * 0.20, -0.42 - (k % 2) * 0.20)
		var ds = Vector3(cos(a), sin(a) * 0.8 + 0.25, 0)
		r.add_child(I.mi(I.boru([o, o + ds * 0.16 + Vector3(0, 0.02, -0.12), o + ds * 0.20 + Vector3(0, 0.10, -0.36)], [0.10, 0.075, 0.004], 7), m))
	r.set_meta("p", ps)
	r.scale = Vector3.ONE * s
	return r


static func kapat(h, k: float) -> void:
	if h == null or not is_instance_valid(h):
		return
	var ps: Array = h.get_meta("p")
	for f in ps.size():
		var z: Array = ps[f]
		var g = clampf(k * 1.25 - f * 0.07, 0.0, 1.1)
		if z.size() == 1:
			z[0].rotation.x = 0.85 * k
			continue
		for j in z.size():
			z[j].rotation.x = g * [0.95, 1.10, 0.95][j]


static func kongo_fuin_enyo_fusatsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 18.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Kongō Fūin: kafeslenecek hedef yok", Color(1, 0.85, 0.4))
		return
	pj.busy(c, 1.0)
	var id = "kongo_fuin_enyo_fusatsu"
	var d: Vector3 = pj._face(c, tt)
	pj._yama_seal(c)
	var bs = ClanJutsu.body_scale(tt)
	var cen: Vector3 = pj.gp(tt.global_position)
	var cw = weakref(c)
	var tw = weakref(tt)
	var hp0: Vector3 = pj.hand_pos(c)
	var S := 1.25 * lerpf(1.0, bs, 0.5)
	var R := 2.4
	var uc = []   # etiketlerin yeri ve içe eğik ucu
	var TA = []
	for k in 4:
		var a = k * TAU / 4.0 + PI * 0.25
		var o := Vector3(cos(a), 0, sin(a))
		var p: Vector3 = pj.gp(cen + o * R)
		var tag = kagit(S)
		I.koy(pj, tag, hp0)
		TA.append(tag)
		var x := UP.cross(o).normalized()
		var y := (UP - o * 0.42).normalized()   # içe eğik saplanır
		var b := Basis(x, y, x.cross(y).normalized()).scaled(Vector3.ONE * S)
		uc.append([p, p + y * S * 0.96])
		tag.global_basis = Basis(x, o, x.cross(o)).scaled(Vector3.ONE * S)
		var q = tag.create_tween()
		q.tween_interval(k * 0.045)
		q.tween_property(tag, "global_position", p - y * 0.10, 0.15).set_ease(Tween.EASE_IN)
		q.parallel().tween_property(tag, "global_basis", b, 0.15)
		q.tween_callback(func():
			Sfx.play("th_paper", p, 1.1 + k * 0.08, 0.7)
			Y._toz(pj, p + UP * 0.1, 0.5, 0.45, o * 0.4, Y.YER, 0.5)
			I.git(tag, "yan", 1.0, 0.0, 0.5))
	Sfx.play("wind", c.global_position, 1.3, 0.5)
	var ZR = []
	for k in 4:   # komşu iki etiket arasında gerilen zar
		var A = uc[k]
		var B = uc[(k + 1) % 4]
		var im = SurfaceTool.new()
		im.begin(Mesh.PRIMITIVE_TRIANGLES)
		var o0: Vector3 = (A[0] + B[0]) * 0.5
		var x := ((B[0] as Vector3) - (A[0] as Vector3)).normalized()
		var ic := _duz(cen - o0)
		var bz := Basis(x, UP, ic)
		var bt := bz.inverse()
		for iu in 14:
			for iv in 6:
				for q in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
					var u = (iu + q[0]) / 14.0
					var v = (iv + q[1]) / 6.0
					var ap: Vector3 = (A[0] as Vector3).lerp(A[1], v)
					var bp: Vector3 = (B[0] as Vector3).lerp(B[1], v)
					im.set_uv(Vector2(u, v))
					im.add_vertex(bt * (ap.lerp(bp, u) - o0))
		var z = I.mi(im.commit(), _mt(ZAR_SH, "zar", PAL))
		z.basis = bz
		I.koy(pj, z, o0)
		ZR.append(z)
		I.git(z, "ac", 0.0, 1.0, 0.14, 0.24 + k * 0.02)
		var zt = I.git(z, "ger", 0.0, 1.0, 0.16, 0.34 + k * 0.02)
		zt.set_trans(Tween.TRANS_BACK)
	var temiz = func(sn: float):
		for z in ZR:
			if is_instance_valid(z):
				I.git(z, "fade", 1.0, 0.0, sn)
				I.sil(z, sn + 0.02)
		for g in TA:
			if is_instance_valid(g):
				var q = g.create_tween()
				q.tween_property(g, "scale", Vector3(g.scale.x, 0.01, g.scale.z), sn).set_ease(Tween.EASE_IN)
				q.tween_callback(g.queue_free)
	var cage = func():
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			temiz.call(0.3)
			return
		var sc = 1.55 * bs
		var hand = maymun_eli(sc)
		var top: Vector3 = x.global_position + UP * ((float(x.height) if "height" in x else 1.8) + 0.28 * bs) - d * 0.42 * sc
		I.koy(pj, hand, top + UP * 3.2 - d * 1.2)
		hand.global_basis = Basis(UP.cross(d), UP, d).scaled(Vector3.ONE * sc)
		kapat(hand, 0.0)
		var hw = weakref(hand)
		for g in hand.find_children("*", "GeometryInstance3D", true, false):
			I.git(g, "fade", 0.0, 0.88, 0.16)
		var ht = hand.create_tween()
		ht.tween_property(hand, "global_position", top, 0.20).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
		ht.tween_method(func(k: float): kapat(hw.get_ref(), k), 0.0, 1.0, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		pj.after(0.2, func():
			var x3 = tw.get_ref()
			if x3 == null:
				return
			for k in 7:   # yumruk oturunca toz çevreye yatar
				var o := Vector3(cos(k * TAU / 7.0), 0, sin(k * TAU / 7.0))
				Y._toz(pj, pj.gp(x3.global_position + o * 0.8 * bs) + UP * 0.2, 0.9 * bs, 0.6, o * 1.5 * bs, Y.YER, 0.55)
			Sfx.play("th_palm", x3.global_position, 0.6, 0.9)
			pj.shake(0.25))
		pj.st(x, "bind", 4.2)
		pj.st(x, "sealed", 4.2)
		Combat.popup_text(x.global_position + Vector3.UP * 3.0, "Maymun eli kafesledi!", Color(1, 0.85, 0.3))
		Sfx.play("seal", x.global_position, 0.8)
		var s = {"open": false}
		var open = func():
			if s["open"]:
				return
			s["open"] = true
			temiz.call(0.35)
			var h2 = hw.get_ref()
			if h2 != null:
				var t2 = (h2 as Node3D).create_tween()
				t2.tween_method(func(k: float): kapat(hw.get_ref(), k), 1.0, 0.1, 0.2)
				t2.tween_callback(func():
					var h3 = hw.get_ref()
					if h3 != null:
						I.son(h3, 0.0, 0.3))
		pj.every(4.0, 0.1, func(i, _k):
			var c2 = cw.get_ref()
			var x2 = tw.get_ref()
			if s["open"]:
				return
			if c2 == null or x2 == null or not pj.live(c2) or not pj.live(x2):
				open.call()
				return
			if i % 5 == 4:
				x2.take_hit(pj.inf(c2, id, 0.22, {"knock": 0.0, "launch": 0.0, "kind": "crush", "hitstop": 0.0}))
				var h4 = hw.get_ref()   # her sıkışta parmaklar bir kat daha kapanır
				if h4 != null:
					var qt = (h4 as Node3D).create_tween()
					qt.tween_method(func(k: float): kapat(hw.get_ref(), k), 1.0, 1.10, 0.06)
					qt.tween_method(func(k: float): kapat(hw.get_ref(), k), 1.10, 1.0, 0.16)
				for z in ZR:
					if is_instance_valid(z):
						I.git(z, "ger", 0.55, 1.0, 0.25)
				if "chakra" in c2:   # kullanıcıyı çabuk yorar
					c2.chakra = maxf(0.0, c2.chakra - c2.max_chakra * 0.045)
					if c2.chakra <= 0.0:
						if "statuses" in x2:
							x2.statuses.erase("bind")
							x2.statuses.erase("sealed")
						Combat.popup_text(x2.global_position + Vector3.UP * 2.6, "Kurtuldu!", Color(1, 0.6, 0.4))
						open.call(), open)
	pj.after(0.45, cage)


# ================================================================== 246 Fūinjutsu: Sanpō Fūin
static func fuinjutsu_sanpo_fuin(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 10.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Sanpō Fūin: mühürlenecek hedef yok", Color(0.75, 0.9, 1.0))
		return
	pj.busy(c, 1.5)
	var id = "fuinjutsu_sanpo_fuin"
	var d: Vector3 = pj._face(c, tt)
	var cen: Vector3 = pj.gp(tt.global_position)
	var R := 3.2
	var cw = weakref(c)
	var ko = []
	for k in 3:
		ko.append(pj.gp(cen + (-d).rotated(UP, k * TAU / 3.0) * R))
	c.global_position = ko[0]
	if c is CharacterBody3D:
		c.velocity = Vector3.ZERO
	pj._face(c, tt)
	pj._yama_seal(c)
	var clones = []
	for k in [1, 2]:
		LazyFx.g("AcademyFX").poof(ko[k] + UP)
		var cl = pj.decoy(c, ko[k], 2.0)
		cl.set_physics_process(false)
		cl.rotation.y = atan2(-(cen - ko[k]).x, -(cen - ko[k]).z)
		if cl.get("model") and cl.model.get("overlay"):
			cl.model.overlay.set_pose("seal", 1.0)
		clones.append(weakref(cl))
	Sfx.play("th_smoke", cen, 0.9)
	pj.st(tt, "bind", 1.2)
	var kok = Node3D.new()
	I.koy(pj, kok, cen)
	var tepe := UP * 4.6
	var loc = []
	for p in ko:
		loc.append(p - cen + UP * 0.08)
	var YU = []
	for k in 3:   # üç yüz: kendi taban kenarında menteşeli, dışta yere yatık başlar, içeri katlanır
		var a: Vector3 = loc[k]
		var b: Vector3 = loc[(k + 1) % 3]
		var m := (a + b) * 0.5
		var e := (b - a).normalized()
		var v := tepe - m
		var dis := _duz(m)
		var bz := Basis(e, UP, e.cross(UP))
		var piv = Node3D.new()
		kok.add_child(piv)
		piv.position = m
		piv.basis = bz
		var bt := bz.inverse()
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var Q = [bt * (a - m), bt * (b - m), bt * v]
		for q in 3:
			st.set_color([Color(1, 0, 0), Color(0, 1, 0), Color(0, 0, 1)][q])
			st.add_vertex(Q[q])
		var y = I.mi(st.commit(), _mt(YUZ_SH, "yuz", PAL))
		piv.add_child(y)
		var vl := bt * v
		var dl := bt * dis
		var ac: float = atan2(vl.y, vl.z) - atan2(0.0, dl.z)   # yatıktan dike dönüş (yerel X çevresi)
		ac = wrapf(ac, -PI, PI)
		y.rotation.x = ac
		YU.append(y)
		I.git(y, "bas", 0.0, 1.0, 0.36, 0.05)   # yazı sıraları kenardan dışa yazılır
		var q2 = y.create_tween()
		q2.tween_interval(0.45 + k * 0.03)
		q2.tween_property(y, "rotation:x", 0.0, 0.26).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
		pj.after(0.10 + k * 0.05, func(): LazyFx.g("IntonV2").ciz(pj, cen + a, cen + b, 0.8, 0.10, PAL))   # üç köşeyi bağlayan taban çizgisi
	Sfx.play("seal", cen, 0.9)
	pj.after(0.45, func(): Sfx.play("wind", cen, 1.0, 0.7))
	pj.after(0.74, func():
		if is_instance_valid(kok):
			I.nokta(pj, cen + tepe, 0.6, PAL, 0.03, 0.05, 0.22, {"yildiz": 0.6})
			Sfx.play("th_palm", cen, 0.7, 0.8))
	pj.after(0.95, func():
		for wc in clones:
			var k2 = wc.get_ref()
			if k2 != null and is_instance_valid(k2) and not k2.is_dead():
				k2.vanish()
		if not is_instance_valid(kok):
			return
		var rt = kok.create_tween()
		rt.tween_property(kok, "global_position", cen + UP * 22.0, 0.45).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		rt.parallel().tween_property(kok, "scale", Vector3(0.45, 1.7, 0.45), 0.45)
		rt.parallel().tween_property(kok, "rotation:y", 1.1, 0.45)
		rt.tween_callback(kok.queue_free)
		for k in 3:   # köşelerin göğe çektiği üç ince iz
			var p0: Vector3 = ko[k]
			I.serit(pj, 0.7, 0.26, PAL, func(u: float) -> Array:
				var k1 = 1.0 - pow(1.0 - minf(1.0, u * 1.6), 2.0)
				var k0 = clampf(u * 1.7 - 0.7, 0.0, 1.0)
				var o = []
				for i in 12:
					var s = lerpf(k0, k1, i / 11.0)
					o.append(p0.lerp(cen, 0.75 * s).lerp(cen + UP * 20.0, s * s))
				return o if k1 - k0 > 0.02 else [])
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		for e in pj.enemies_near(cc, cen, R * 0.75):
			e.take_hit(pj.inf(cc, id, 2.6, {"knock": 0.0, "launch": 24.0, "kind": "heavy", "hitstop": 0.14, "stun": 1.2, "attacker": cc}))
		cukur(pj, cen, 2.9, 7.0)
		pj.shake(0.9)
		Sfx.play("boom", cen, 0.8))


## Kalan çukur: kabaran dudak, içe göçmüş koyu orta, kenarda dışa devrilmiş toprak dilimleri
static func cukur(pj, p: Vector3, r: float, kal: float) -> void:
	tumsek(pj, p, r * 1.35, kal, 0.0, 0.16)
	YerIzi.ekle(p, r, 4, kal)
	J.catlak(pj, p, r * 1.5, kal - 0.8, 0.0)
	Y._tas(pj, p + UP * 0.4, 16, 9.0, 0.24)
	for k in 9:
		var o := Vector3(cos(k * TAU / 9.0), 0, sin(k * TAU / 9.0))
		Y._toz(pj, pj.gp(p + o * r * 0.7) + UP * 0.4, 1.5, 0.95, o * 2.0 + UP * 0.6, Y.YER, 0.6)


static func _alan_mesh() -> ArrayMesh:
	var st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 12:
		for k in 40:
			for q in [[0, 0], [1, 1], [0, 1], [0, 0], [1, 0], [1, 1]]:
				var r = (i + q[0]) / 12.0
				var a = TAU * (k + q[1]) / 40.0
				st.set_normal(UP)
				st.add_vertex(Vector3(cos(a) * r, 0, sin(a) * r))
	return st.commit()


## kab_sn: kabarma süresi (0 = yok), cok_sn: göçme süresi
static func tumsek(pj, p: Vector3, r: float, kal: float, kab_sn: float, cok_sn: float, bekle := 0.0) -> MeshInstance3D:
	var n = I.mi(I.cached("srt_alan", _alan_mesh), I.cached("srt_tumsek", func():
		var m = ShaderMaterial.new()
		var s = Shader.new()
		s.code = Game.sh(TUMSEK_SH)
		m.shader = s
		return m))
	I.koy(pj, n, pj.gp(p) + UP * 0.05)
	n.scale = Vector3(r, r * 0.8, r)
	var tc: Color = preload("res://scripts/combat/fx/lib/doton_lib.gd").pal(p)["body"].srgb_to_linear()
	n.set_instance_shader_parameter("toprak", Vector3(tc.r, tc.g, tc.b))
	if kab_sn > 0.0:
		I.git(n, "kab", 0.0, 1.0, kab_sn).set_trans(Tween.TRANS_BACK)
	I.git(n, "cok", 0.0, 1.0, cok_sn, kab_sn + bekle)
	I.git(n, "fade", 1.0, 0.0, 0.8, kal)
	I.sil(n, kal + 0.85)
	return n


# ================================================================== 251 Shuriken Kage Bunshin Tajū
static func _yildiz_mesh() -> ArrayMesh:   # oyunun shurikeni, dönme düzlemi yatay
	var sb = MB.new()
	CharacterModel._w_star(sb, Vector3.ZERO, 0.19 * 1.7, 0.06 * 1.7, 4, Color(0.62, 0.64, 0.68), Color(0.15, 0.15, 0.17))
	var b = MB.new()
	b.add_mesh(sb, Transform3D(Basis(Vector3.RIGHT, PI * 0.5), Vector3.ZERO))
	return b.build(null)


const DISK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float a = atan(p.y, p.x) / 6.28318;
	float s = fract(a * 4.0 - TIME * 7.0 + r * 0.6);
	float iz = pow(s, 2.5);
	float ke = smoothstep(1.0, 0.94, r) * smoothstep(0.70, 0.93, r);
	ALBEDO = mix(c1, c2, max(ke, iz * 0.6));
	ALPHA = clamp(iz * smoothstep(0.15, 0.6, r) * smoothstep(1.0, 0.96, r) * 0.34 + ke * iz * 0.55, 0.0, 0.8);
}
"""


static func shuriken(s := 1.0) -> Node3D:   # döner yıldız + dönme düzlemini gösteren ince disk
	var r = Node3D.new()
	var y = I.mi(I.cached("srt_yildiz", _yildiz_mesh), Props.toon())
	r.add_child(y)
	y.scale = Vector3.ONE * s
	var q = I.mi(I.cached("srt_disk", func():
		var pm = PlaneMesh.new()
		pm.size = Vector2(0.72, 0.72)
		return pm), _mt(DISK_SH, "disk", [CEL[0], PAL[1].lerp(CEL[1], 0.6), PAL[2]]))
	r.add_child(q)
	q.scale = Vector3.ONE * s
	return r


static func sarutobi_shuriken_tajuu(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var id = "sarutobi_shuriken_tajuu"
	var tt = pj.tg(c, t, 28.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 12.0)
	pj._face(c, tt)
	pj.anim(c, "throw", 1.4)
	var cw = weakref(c)
	var h := {"m": Vector3.ZERO, "d": Vector3.FORWARD}
	pj.after(0.15, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var from: Vector3 = pj.hand_pos(cc, true)
		var mid := from.lerp(at + UP * 1.2, 0.35) + UP * 0.5
		h["m"] = mid
		h["d"] = _duz(at - from)
		var sh = shuriken(1.25)
		I.koy(pj, sh, from)
		var tw = sh.create_tween()
		tw.tween_property(sh, "global_position", mid, 0.25)
		tw.tween_property(sh, "global_position", mid + (mid - from).normalized() * 0.9, 0.08)
		tw.tween_callback(sh.queue_free)
		var dn = sh.create_tween().set_loops(8)
		dn.tween_property(sh, "rotation:y", TAU, 0.05).as_relative()
		LazyFx.g("IntonV2").ciz(pj, from, mid, 0.32, 0.05, PAL)
		Sfx.play("throw", from, 1.0))
	pj.after(0.4, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc) or h["m"] == Vector3.ZERO:
			return
		var mid: Vector3 = h["m"]
		var d: Vector3 = h["d"]
		var x := d.cross(UP).normalized()
		Sfx.play("th_paper", mid, 1.3, 0.8)
		for sr in 7:   # sıra sıra açılır: 4, 6, 8 ... 16; hepsi ilk shurikenin yatay düzleminde
			var n = 4 + sr * 2
			pj.after(sr * 0.035, func():
				var c2 = cw.get_ref()
				if c2 == null or not pj.live(c2):
					return
				Sfx.play("throw_kunai", mid, 1.1 + sr * 0.07, 0.55)
				var gen = 0.35 + sr * 0.22          # doğduğu sıranın yarı genişliği
				var hg = 1.0 + sr * 0.5             # hedefte ulaştığı yarı genişlik
				var y = 0.35 + (sr % 4) * 0.38
				var der = -3.4 + sr * 1.15          # her sıra bir öncekinin arkasına iner
				for q in n:
					var u = (float(q) / (n - 1)) * 2.0 - 1.0
					var kat = -absf(u) * 0.5        # sıranın kanatları hafif geride: açılan yelpaze
					var from: Vector3 = mid + x * u * gen + d * kat * gen + UP * (sr * 0.09 - 0.2)
					var goal: Vector3 = at + x * u * hg + d * der + UP * y
					var pr = pj.shot(c2, from, (goal - from).normalized(), 34.0, shuriken(1.0), pj.inf(c2, id, 0.065, {"knock": 1.0, "kind": "light", "bleed": 1.0}), null, false, 1.0)
					pr.spin = Vector3(0, 28.0, 0))
		pj.after(0.36, func():   # yere saplananlar aynı sıra düzeninde kalır
			var mm = MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = I.cached("srt_yildiz", _yildiz_mesh)
			mm.instance_count = 22
			for i in 22:
				var sr = i % 5
				var yy = (float(i / 5) / 4.0) * 2.0 - 1.0
				var p: Vector3 = pj.gp(at + x * yy * (1.6 + sr * 0.6) + d * (-2.4 + sr * 1.3)) + UP * 0.10
				mm.set_instance_transform(i, Transform3D(Basis(UP, i * 1.7) * Basis(Vector3.RIGHT, 1.0 + 0.1 * (i % 3)), p - at))
			var yr = MultiMeshInstance3D.new()
			yr.multimesh = mm
			yr.material_override = Props.toon()
			I.koy(pj, yr, at)
			var yt = yr.create_tween()
			yt.tween_interval(2.1)
			yt.tween_property(yr, "global_position", at - UP * 0.4, 0.5)
			yt.tween_callback(yr.queue_free)))


# ================================================================== 252 Kokuangyo no Jutsu
static func _kusak_mesh() -> ArrayMesh:   # başın önünü saran kısa kuşak (-Z ön)
	var st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 24:
		for q in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
			var u = (i + q[0]) / 24.0
			var a = lerpf(-1.75, 1.75, u)
			st.set_uv(Vector2(u, 1.0 - q[1]))
			st.add_vertex(Vector3(sin(a) * 0.118, (q[1] - 0.5) * 0.115, -cos(a) * 0.135 + 0.055))
	return st.commit()


static func kokuangyo(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.4)
	var tt = pj.tg(c, t, 18.0)
	var victims = []
	if tt:
		victims.append(tt)
	for e in pj.enemies_near(c, c.global_position + pj.fwd(c, t) * 6.0, 7.0):
		if not e in victims and victims.size() < 3:
			victims.append(e)
	pj._yama_seal(c)
	# kaplan mührü: iki elin arasındaki dar aralıktan sızan tek dik ışık
	var el = (pj.live_hand(c, true) + pj.live_hand(c, false)) * 0.5
	var on := _duz(c.face_dir()) if c.has_method("face_dir") else Vector3.FORWARD
	var yr = I.nokta(pj, el + on * 0.07 + UP * 0.06, 0.20, SEN, 0.04, 0.22, 0.25)
	yr.scale = Vector3(0.035, 0.21, 0.035)
	var bn = I.leke(pj, pj.gp(c.global_position), 1.1, [SEN[0] * 0.5, SEN[0], SEN[1]], 0.18, 0.45, 0.3)
	bn.scale.y = 1.0
	for e in victims:
		var gm = Eyes.genjutsu_land(c, e, false)
		if gm <= 0.0:
			continue
		var dur = 6.0 * gm
		if e == Game.player:
			e.apply_status("kokuangyo", dur)
		else:
			if e.has_method("lose_target"):
				e.lose_target(dur)
			if e.has_method("apply_status"):
				e.apply_status("kokuangyo", dur)
		_karart(pj, e, dur)
	Sfx.play("genjutsu", c.global_position, 0.55)
	Sfx.play("th_shadow", c.global_position, 0.6, 0.8)


static func _karart(pj, e: Node3D, dur: float) -> void:
	var n = I.mi(I.cached("srt_kusak", _kusak_mesh), _mt(KUSAK_SH, "kusak", SEN))
	I.koy(pj, n, e.global_position)
	var ke := [e]
	var kn := [n]
	var IV = LazyFx.g("IntonV2")
	var s := {"k": 0.0, "t": 0.0, "son": false}
	var bs = ClanJutsu.body_scale(e)
	# yerdeki ufuk iki yandan ayağa doğru yutulur
	var g: Vector3 = pj.gp(e.global_position)
	for q in [-1.0, 1.0]:
		var x: Vector3 = IV.on(e).cross(UP) * q
		var lk = I.leke(pj, g + x * 2.3 * bs, 1.5 * bs, [SEN[0] * 0.35, SEN[0] * 0.8, SEN[1]], 0.15, 0.55, 0.45)
		lk.create_tween().tween_property(lk, "global_position", g + x * 0.5 * bs + UP * 0.055, 0.45).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	pj.every(dur + 0.4, 1.0 / 60.0, func(_i, _k):
		var x = VFX.canli(ke)
		var m = VFX.canli(kn)
		if m == null:
			return
		if x == null or not pj.live(x):
			m.queue_free()
			return
		s["t"] += 1.0 / 60.0
		if s["t"] > 0.2 and not s["son"] and x.has_method("has_status") and not x.has_status("kokuangyo"):
			s["son"] = true   # Kai: önce ayağın altı geri gelir
			var gg: Vector3 = pj.gp(x.global_position)
			I.nokta(pj, gg + UP * 0.1, 0.5, SEN, 0.04, 0.1, 0.3, {"a": 0.7}).scale = Vector3(1.1, 0.12, 1.1)
			Y._toz(pj, gg + UP * 0.12, 0.7, 0.5, UP * 0.1, Y.YER, 0.5)
			Sfx.play("th_palm", gg, 0.7, 0.5)
		s["k"] = clampf(s["k"] + (-1.0 / 60.0 / 0.35 if s["son"] else 1.0 / 60.0 / 0.50), 0.0, 1.0)
		if s["son"] and s["k"] <= 0.0:
			m.queue_free()
			return
		m.set_instance_shader_parameter("k", s["k"])
		var z: Vector3 = IV.on(x)
		m.global_transform = Transform3D(Basis(z.cross(UP), UP, -z).scaled(Vector3.ONE * bs * 1.12), IV.goz(x) - z * 0.075 * bs), func():
		if is_instance_valid(n):
			n.queue_free())


# ================================================================== 254 Ura Shishō Fūin
static func _isaret(pj, c: Node3D, kal: float, sn: float) -> void:
	var ch = pj.bone_attach(c, "UpperChest")
	if ch == null:
		return
	var q = I.mi(I.cached("dort", func():
		var qm = QuadMesh.new()
		qm.size = Vector2(2, 2)
		return qm), _mt(DORT_SH, "dort", MUR))
	ch.add_child(q)
	q.position = Vector3(0, 0.04, 0.155)
	q.scale = Vector3.ONE * 0.19
	I.git(q, "ac", 0.0, 1.0, sn)
	I.git(q, "fade", 1.0, 0.0, 0.4, kal)
	pj.free_after(kal + 0.45, ch)


static func ura_shisho_fuin(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 1.2)
	var gR = {"RightUpperArm": Vector3(-0.35, -0.55, 0.55), "RightLowerArm": Vector3(0.70, 0.45, 0.45)}
	var gL = {"LeftUpperArm": Vector3(0.45, -0.75, 0.10), "LeftLowerArm": Vector3(0.25, -0.75, 0.45)}
	var aR = {"RightUpperArm": Vector3(-0.85, -0.25, 0.25), "RightLowerArm": Vector3(-0.60, -0.15, 0.75)}
	var aL = {"LeftUpperArm": Vector3(0.85, -0.25, 0.25), "LeftLowerArm": Vector3(0.60, -0.15, 0.75)}
	J.poz(pj, c, 1.2, 0.5, [J.K(0.0, 0.05, 0, 6, gR, gL, LG.FIGHT), J.K(0.35, 0.05, 0, 10, gR, gL, LG.FIGHT), J.K(0.55, 0.12, 0, -10, aR, aL, LG.FIGHT), J.K(0.95, 0.10, 0, -8, aR, aL, LG.FIGHT), J.K(1.2, 0.05, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	pj.after(0.25, func():
		if is_instance_valid(c) and pj.live(c):
			_isaret(pj, c, 2.0, 0.6)
			emis(c.global_position, 0.8)
			Sfx.play("th_ink", c.global_position, 0.8, 0.8))
	c.set_meta("ura_shisho", true)
	if c is Player:
		Buffs.add("ura_shisho", 600.0, {"_name": "Ura Shishō Fūin", "_desc": "ölürsen çevrendekileri bedenine mühürlersin"})
		Hud.msg("Mühür göğsüne çizildi: ölürsen çevrendekileri de götürürsün.", Color(0.75, 0.75, 0.8), 3.0)
	elif c.has_method("add_buff"):
		c.add_buff("ura_shisho", 600.0, {})
	Sfx.play("seal", c.global_position, 0.5)


## Ölüm anı: göğüsteki dört işaretten çıkan mürekkep kolları genişleyen kürenin sınırına taşınır
static func ura_patla(pj, c: Node3D, at: Vector3, R: float) -> void:
	_isaret(pj, c, 1.5, 0.3)
	for k in 4:
		var o := Vector3(cos(k * TAU / 4.0), 0.35, sin(k * TAU / 4.0)).normalized()
		var x := UP.cross(o).normalized()
		var P = []
		var W = []
		for i in 14:
			var u = i / 13.0
			P.append(at + o * R * 0.99 * u + x * sin(u * PI * 1.5) * 0.9 * (1.0 - u * 0.5) + UP * sin(u * PI) * 0.6)
			W.append(lerpf(0.10, 0.30, u) * (1.0 if i < 13 else 0.2))
		var kl = I.kol(pj, P, W, MUK, 0.42, 0.18 + k * 0.03)
		kl.set_instance_shader_parameter("yakin", 0.6)
		I.cek(kl, 1.35, 0.45)
	var sm = I.mi(I.cached("srt_kure", func():
		var s = SphereMesh.new()
		s.radius = 1.0
		s.height = 2.0
		s.radial_segments = 48
		s.rings = 24
		return s), _mt(KURE_SH, "kure", MUR))
	I.koy(pj, sm, at)
	sm.scale = Vector3.ONE * 0.1
	I.git(sm, "bas", 0.0, 1.0, 0.45, 0.42)
	var tw = sm.create_tween()
	tw.tween_interval(0.35)
	tw.tween_property(sm, "scale", Vector3.ONE * R, 0.45).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_interval(0.6)
	tw.tween_property(sm, "scale", Vector3.ONE * 0.05, 0.5).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	tw.tween_callback(sm.queue_free)
	I.leke(pj, pj.gp(at), R * 1.05, MUK, 0.5, 1.5, 0.5)
	var T = []
	for i in 46:
		T.append([randf() * TAU, randf_range(-0.2, 0.9), randf()])
	I.suru(pj, I.kiymik_mesh(), MUR, 46, 1.95, func(i: int, u: float) -> Array:   # sınırdan cesede akan mürekkep damlaları
		var el_ = u * 1.95
		var k = clampf((el_ - 0.85 - T[i][2] * 0.5) / 0.55, 0.0, 1.0)
		var a: float = T[i][0] + k * 1.6
		var q := Vector3(cos(a) * cos(T[i][1]), sin(T[i][1]), sin(a) * cos(T[i][1]))
		return [Transform3D(Basis(Quaternion(UP, q)) * Basis.from_scale(Vector3(0.07, 0.55, 0.07)), at + q * R * 0.95 * (1.0 - k * k)), 0.3 + 0.7 * T[i][2] * 0.4, 1.0 if k > 0.001 and k < 0.98 else 0.0])
	Sfx.play("seal", at, 0.4)
	Sfx.play("th_ink", at, 0.5, 1.0)
	Sfx.play("wind", at, 0.7, 0.8)


# ================================================================== 260 Taiju Kaihō
static func taiju_kaiho(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.1)
	var id = "taiju_kaiho"
	var tt = pj.tg(c, t, 9.0)
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "crouch", 1.5)
	var q: Vector3 = pj.gp(c.global_position + d * 3.4)
	if tt and tt.global_position.distance_to(c.global_position) < 9.0:
		q = pj.gp(c.global_position + d * clampf(c.global_position.distance_to(tt.global_position), 2.8, 6.0))
	var cw = weakref(c)
	var eg: Vector3 = pj.gp(c.global_position + d * 0.5)
	var x := d.cross(UP).normalized()
	emis(c.global_position)
	Sfx.play("earth", c.global_position, 0.8)
	var rng = RandomNumberGenerator.new()
	rng.randomize()
	# avucun önünden tek kök: ağaca yaklaştıkça kalınlaşır, gövdeye döner
	var L0 := maxf(0.5, q.distance_to(eg))
	var P = []
	var W = []
	for i in 12:
		var u = i / 11.0
		var p: Vector3 = pj.gp(eg.lerp(q, u) + x * sin(u * PI * 2.0) * 0.22) - eg
		P.append(p + UP * (0.05 + 0.40 * u * u))
		W.append(lerpf(0.10, 0.85, u * u))
	var gk = ML.Geo.new()
	var kl = ML.tube(gk, P, W, {"sides": 11, "gnarl": 0.14, "cap_end": false})
	var kn = ML.inst(pj, gk.build(), eg, {"body": KABUK, "taper": 1.0, "ow": 0.02, "nf": 2.0})
	ML.life(kn, kl, 0.36, 2.6, 0.55, 0.0, {"out": "sink", "depth": 1.4, "taper": 1.0})
	for k in 5:
		pj.after(0.06 + k * 0.06, func(): Y._tas(pj, pj.gp(eg.lerp(q, (k + 1) / 6.0)) + UP * 0.1, 4, 3.4, 0.09))
	pj.after(0.38, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var g = ML.Geo.new()
		# gövde: kökün yönünden kıvrılıp doğrulan tek kalın sütun
		var G = []
		var GR = []
		for i in 13:
			var u = i / 12.0
			G.append(Vector3.ZERO + d * (sin(u * PI * 0.9) * 0.9) + x * sin(u * 5.0) * 0.22 * u + UP * 11.0 * u)
			GR.append(1.75 * lerpf(1.0, 0.48, pow(u, 0.7)) + 0.9 * pow(1.0 - u, 6.0))
		ML.tube(g, G, GR, {"sides": 16, "gnarl": 0.16, "seed": rng.randf() * 9.0, "cap_end": false})
		var tl := 11.0
		var tips: Array = []
		for k in 9:   # dallar yukarıda geniş açılır: önce yana, sonra yukarı kıvrılır
			var a = TAU * k / 9.0 + rng.randf_range(-0.2, 0.2)
			var ui = 8 + (k % 3) * 2
			var kk: Vector3 = G[mini(ui, 12)]
			var o := Vector3(cos(a), 0, sin(a))
			var Lb = rng.randf_range(6.0, 8.5) * (1.0 - 0.14 * (k % 3))
			var yk = Vector3(-o.z, 0, o.x) * rng.randf_range(-1.0, 1.0)
			var D = []
			var DR = []
			for i in 10:
				var u = i / 9.0
				D.append(kk + o * Lb * (u * 0.62 + 0.38 * sin(u * PI * 0.5)) * 0.95 + yk * u * u + UP * (Lb * 0.42 * u * u + 0.35 * sin(u * 7.0) * u))
				DR.append(lerpf(0.62 - 0.08 * (k % 3), 0.05, pow(u, 0.75)))
			var s0 = 11.0 * mini(ui, 12) / 12.0
			tl = maxf(tl, ML.tube(g, D, DR, {"sides": 8, "gnarl": 0.12, "s0": s0, "seed": k * 1.7, "cap_end": false}))
			tips.append(D[9])
			for m in 3:   # ince dallar
				var ii = 4 + m * 2
				var ba: Vector3 = D[ii]
				var yn := (o.rotated(UP, (-0.9 if m % 2 == 0 else 0.9) + rng.randf_range(-0.3, 0.3)) + UP * rng.randf_range(0.2, 0.7)).normalized()
				var Lk = Lb * rng.randf_range(0.26, 0.40)
				tl = maxf(tl, ML.tube(g, [ba, ba + yn * Lk * 0.4 + UP * 0.1, ba + yn * Lk * 0.75 + UP * 0.35, ba + yn * Lk + UP * 0.7], [DR[ii] * 0.6, DR[ii] * 0.42, 0.06, 0.0], {"sides": 6, "gnarl": 0.1, "s0": s0 + Lb * ii / 9.0, "cap_end": false}))
				tips.append(ba + yn * Lk + UP * 0.7)
		for k in 7:   # gövde dibinden taşan kökler
			var a = TAU * k / 7.0 + rng.randf() * 0.3
			var o := Vector3(cos(a), 0, sin(a))
			var Lr = rng.randf_range(3.2, 5.0)
			var D = []
			var DR = []
			for i in 8:
				var u = i / 7.0
				var w: Vector3 = pj.gp(q + o.rotated(UP, sin(u * 4.0 + k) * 0.16) * (0.7 + Lr * u)) - q
				D.append(w + UP * (0.95 * pow(1.0 - u, 2.5) - 0.12 * u))
				DR.append(lerpf(0.55, 0.05, u))
			ML.tube(g, D, DR, {"sides": 9, "gnarl": 0.14, "seed": k * 2.3, "cap_end": false})
		var agac = ML.inst(pj, g.build(), q, {"body": KABUK, "taper": 2.0, "ow": 0.045, "nf": 7.0, "seed": rng.randf() * 10.0})
		ML.life(agac, tl, 0.45, 2.2, 0.55, 0.0, {"out": "sink", "depth": 6.0, "taper": 2.0})
		_tac(pj, q, tips, rng)
		tumsek(pj, q, 4.2, 3.0, 0.0, 0.12)
		YerIzi.ekle(q, 2.8, 4, 4.0)
		J.catlak(pj, q, 5.0, 2.6, 0.0)
		Y._tas(pj, q + UP * 0.4, 16, 8.0, 0.26)
		for k in 9:
			var o := Vector3(cos(k * TAU / 9.0), 0, sin(k * TAU / 9.0))
			Y._toz(pj, pj.gp(q + o * 1.8) + UP * 0.5, 1.7, 1.0, o * 2.4 + UP * 0.5, Y.YER, 0.6)
		pj.shake(0.7)
		Sfx.play("boom", q, 0.75)
		Sfx.play("th_wood", q, 0.6, 1.0)
		for e in pj.enemies_near(cc, q, 5.6):
			if not is_instance_valid(e) or e.is_dead():
				continue
			var v: Vector3 = e.global_position - q
			v.y = 0
			var dirv = v.normalized() if v.length() > 0.2 else d
			e.take_hit(pj.inf(cc, id, 2.3, {"knock": 26.0, "launch": 6.5, "kind": "heavy", "element": "mokuton", "hitstop": 0.08, "dir": dirv}))
		pj.every(3.2, 0.06, func(_i, _k):   # savunma: gövde atılanları keser
			var c2 = cw.get_ref()
			for p in pj.get_tree().get_nodes_in_group("projectiles"):
				if is_instance_valid(p) and p.get("shooter") != c2 and Vector2(p.global_position.x - q.x, p.global_position.z - q.z).length() < 2.2 and p.global_position.y < q.y + 14.0:
					ML.chips(pj, p.global_position, 6, 5.0, {"size": 0.25})
					Sfx.play("th_wood", p.global_position, 1.4, 0.5)
					p.queue_free()))


## Dal uçlarında açılan yapraklar: dal bittikten sonra uçtan büyür, ağaç batarken dökülür
static func _tac(pj, q: Vector3, tips: Array, rng: RandomNumberGenerator) -> void:
	var n = tips.size() * 13
	var T = []
	for i in n:
		var r = rng.randf_range(0.2, 1.35)
		var o := Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.45, 0.7), rng.randf_range(-1, 1)).normalized()
		T.append([(tips[i / 13] as Vector3) + o * r, Basis.from_euler(Vector3(rng.randf_range(-0.7, 0.7), rng.randf() * TAU, rng.randf_range(-0.6, 0.6))), rng.randf_range(0.45, 0.80), rng.randf(), rng.randf() * TAU])
	var DUR := 3.45
	I.suru(pj, I.yaprak_mesh(), [Color("2F5145"), Color("6FA884"), Color("D6F5DC")], n, DUR, func(i: int, u: float) -> Array:
		var el = u * DUR
		var a: Array = T[i]
		var bu = smoothstep(0.34 + a[3] * 0.16, 0.62 + a[3] * 0.16, el)
		var ds = maxf(0.0, el - 2.35 - a[3] * 0.4)   # dökülme
		var p: Vector3 = q + a[0] + UP * (sin(el * 3.0 + a[4]) * 0.05 - 1.6 * ds * ds - ds * 1.2) + Vector3(sin(ds * 5.0 + a[4]), 0, cos(ds * 4.0 + a[4])) * ds * 0.6
		return [Transform3D((a[1] as Basis) * Basis(Vector3.RIGHT, ds * 3.0) * Basis.from_scale(Vector3.ONE * a[2] * maxf(0.01, bu)), p), 0.15 + a[3] * 0.7, 1.0 - smoothstep(0.92, 1.0, u)])


# ================================================================== 261 Bakuretsu Jusō
static func kol_kok(pj, c: Node3D, dur: float, n := 3) -> void:   # ön kola dolanan kökler
	var ba = pj.bone_attach(c, "RightLowerArm")
	if ba == null:
		return
	for k in n:
		var g = ML.Geo.new()
		var P = ML.helix(0.062, 0.050, 0.27, 1.5, 18, k * TAU / n)
		var W = []
		for i in P.size():
			W.append(0.020 + 0.010 * sin(i * 0.9 + k) + 0.012 * i / P.size())
		var L = ML.tube(g, P, W, {"sides": 6, "gnarl": 0.1, "cap_end": false})
		var m = ML.inst(pj, g.build(), Vector3.ZERO, {"parent": ba, "body": KABUK, "taper": 0.1, "ow": 0.004, "nf": 0.6})
		ML.life(m, L, 0.14, dur - 0.4, 0.22, k * 0.02, {"taper": 0.1})
	pj.free_after(dur + 0.1, ba)


static func bakuretsu_juso(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var id = "bakuretsu_juso"
	var tt = pj.tg(c, t, 16.0)
	var _d = pj._face(c, tt)
	var ge = {"RightUpperArm": Vector3(-0.55, -0.25, -0.70), "RightLowerArm": Vector3(-0.10, 0.30, 0.90)}
	var uz = {"RightUpperArm": Vector3(-0.08, 0.02, 1.0), "RightLowerArm": Vector3(0.0, 0.03, 1.0)}
	var ds = {"LeftUpperArm": Vector3(0.10, -0.45, 0.80), "LeftLowerArm": Vector3(-0.75, 0.15, 0.55)}   # öteki el bileği destekler
	J.poz(pj, c, 0.9, 0.18, [J.K(0.0, 0.30, -32, -4, ge, J.G_L, LG.SHIFT), J.K(0.13, 0.42, -40, -6, ge, J.G_L, LG.SHIFT), J.K(0.20, 0.50, 26, 18, uz, ds, LG.STEPIN), J.K(0.70, 0.50, 24, 16, uz, ds, LG.STEPIN), J.K(0.9, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	kol_kok(pj, c, 1.15)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	emis(c.global_position)
	Sfx.play("th_wood", c.global_position, 1.3, 0.8)
	pj.after(0.18, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		var from: Vector3 = pj.hand_pos(cc)
		var to: Vector3 = from + cc.face_dir() * 11.0
		if x and pj.live(x):
			to = x.global_position + UP * 1.0
		var dv := (to - from).normalized()
		var L := minf(from.distance_to(to), 16.0)
		to = from + dv * L
		var sd := dv.cross(UP).normalized()
		if sd.length() < 0.1:
			sd = Vector3.RIGHT
		var up2 := sd.cross(dv).normalized()
		var g = ML.Geo.new()
		var rl := 0.0
		for k in 5:   # beş kök örülür, uçta tek mızrağa birleşir
			var ph = k * TAU / 5.0
			var P: Array = []
			var W: Array = []
			for i in 22:
				var u = i / 21.0
				var a = ph + u * L * 0.55
				var rad = (0.10 + 0.13 * sin(minf(1.0, u * 1.6) * PI * 0.5)) * (1.0 - smoothstep(0.78, 0.98, u))
				P.append(dv * (L - 0.45) * u + (sd * cos(a) + up2 * sin(a)) * rad)
				W.append(lerpf(0.085, 0.10, u) * (1.0 + 0.18 * sin(u * 19.0 + k)))
			rl = maxf(rl, ML.tube(g, P, W, {"sides": 7, "gnarl": 0.12, "seed": k * 2.1, "cap_end": false}))
		# mızrak ucu: köşeli yontulmuş kama
		rl = maxf(rl, ML.tube(g, [dv * (L - 1.35), dv * (L - 0.85), dv * (L - 0.35), dv * (L + 0.22)], [0.10, 0.27, 0.17, 0.0], {"sides": 5, "hard": true, "s0": maxf(0.0, rl - 1.35), "cap_end": false}))
		var mz = ML.inst(pj, g.build(), from, {"body": KABUK, "taper": 0.9, "ow": 0.018, "nf": 1.4})
		ML.life(mz, rl, 0.15, 0.62, 0.30, 0.0, {"taper": 0.9})
		for k in 3:   # saplanış: yol boyunca üç vuruş
			pj.after(0.08 + k * 0.05, func():
				var c2 = cw.get_ref()
				if c2 == null or not pj.live(c2):
					return
				Combat.hit_zone(c2, from, dv, L + 0.6, 12.0, 2.4, pj.inf(c2, id, 0.6, {"knock": 2.0, "kind": "heavy", "element": "mokuton", "bleed": 3.0, "hitstop": 0.03})))
		pj.after(0.34, func():   # uç dışarı patlar: dikenler mızraktan menteşeli gibi dışa açılır
			var c2 = cw.get_ref()
			if c2 == null or not pj.live(c2):
				return
			var gb = ML.Geo.new()
			var sl := 0.0
			for k in 11:
				var ring = k % 2
				var a = TAU * k / 11.0 + randf_range(-0.12, 0.12)
				var o := (sd * cos(a) + up2 * sin(a)).normalized()
				var Ls = [2.0, 1.45][ring] * randf_range(0.85, 1.15)
				var b0: Vector3 = -dv * (0.15 + 0.35 * ring)
				var yn: Vector3 = (o + dv * [0.55, -0.15][ring]).normalized()
				var D = [b0, b0 + yn * Ls * 0.30 + dv * 0.10, b0 + yn * Ls * 0.65 + dv * 0.05, b0 + yn * Ls - dv * 0.22]
				sl = maxf(sl, ML.tube(gb, D, [0.13, 0.095, 0.055, 0.0], {"sides": 5, "hard": true, "cap_end": false}))
				for m in 2:   # yan çatal
					var bb: Vector3 = D[1 + m]
					var yy: Vector3 = (yn + (o.cross(dv) * (0.8 if m == 0 else -0.8))).normalized()
					sl = maxf(sl, ML.tube(gb, [bb, bb + yy * Ls * 0.18, bb + yy * Ls * 0.34], [0.06, 0.04, 0.0], {"sides": 4, "hard": true, "s0": Ls * (0.30 + 0.33 * m), "cap_end": false}))
			var pt = ML.inst(pj, gb.build(), to, {"body": KABUK.lightened(0.12), "taper": 0.35, "ow": 0.016, "nf": 1.6})
			ML.life(pt, sl, 0.07, 0.55, 0.25, 0.0, {"taper": 0.35})
			I.sac(pj, I.kiymik_mesh(), SHI, to, 10, 6.0, 0.32, 0.07, {"yon": dv * 0.5, "dus": 5.0})
			ML.splinters(pj, to, 5, 0.6, 7.0)
			ML.chips(pj, to, 12, 7.0, {"size": 0.3})
			pj.shake(0.4)
			Sfx.play("th_wood", to, 0.8)
			Sfx.play("th_flesh", to, 0.9, 0.6)
			pj.hit(c2, to, 3.0, pj.inf(c2, id, 1.6, {"knock": 14.0, "launch": 3.0, "kind": "heavy", "element": "mokuton", "bleed": 4.0, "hitstop": 0.07}))))


# ================================================================== 262 Ne Bakusō
static func ne_bakuso(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 20.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Ne Bakusō: köklerin yükseleceği hedef yok", Color(0.8, 0.7, 0.5))
		return
	pj.busy(c, 1.1)
	var id = "ne_bakuso"
	var d: Vector3 = pj._face(c, tt)
	var yu = {"RightUpperArm": Vector3(-0.35, 0.65, 0.45), "RightLowerArm": Vector3(-0.05, 0.60, 0.75)}
	var as_ = {"RightUpperArm": Vector3(-0.12, -0.45, 0.85), "RightLowerArm": Vector3(0.0, -0.65, 0.75)}
	J.poz(pj, c, 1.1, 0.14, [J.K(0.0, 0.25, -22, -8, yu, J.G_L, LG.SHIFT), J.K(0.08, 0.35, -26, -10, yu, J.G_L, LG.SHIFT), J.K(0.18, 0.75, 20, 34, as_, J.G_L, LG.LOW), J.K(0.75, 0.75, 20, 34, as_, J.G_L, LG.LOW), J.K(1.1, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	kol_kok(pj, c, 1.2)
	var cw = weakref(c)
	var tw = weakref(tt)
	var x := d.cross(UP).normalized()
	var dig: Vector3 = pj.gp(c.global_position + d * 2.6)
	emis(c.global_position)
	Sfx.play("earth", c.global_position, 0.9)
	pj.after(0.10, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var hp: Vector3 = pj.hand_pos(cc)
		var g = ML.Geo.new()
		var rl := 0.0
		for k in 3:   # koldan çıkan kalın kökler kavisle toprağa dalar
			var son: Vector3 = dig + x * (k - 1) * 0.60 + d * (0.35 if k == 1 else 0.0) - UP * 0.7
			var P = ML.bez(Vector3.ZERO, (hp + son) * 0.5 + UP * (1.25 + 0.2 * k) + d * 0.5 - hp, son - hp, 14)
			var W = []
			for i in 14:
				W.append(lerpf(0.07, 0.25, minf(1.0, i / 8.0)))
			rl = maxf(rl, ML.tube(g, P, W, {"sides": 10, "gnarl": 0.16, "seed": k * 1.9, "cap_end": false}))
		var m = ML.inst(pj, g.build(), hp, {"body": KABUK, "taper": 0.7, "ow": 0.018, "nf": 1.2})
		ML.life(m, rl, 0.20, 0.75, 0.3, 0.0, {"taper": 0.7})
		tumsek(pj, dig, 1.7, 2.4, 0.0, 0.10)
		YerIzi.ekle(dig, 1.1, 4, 3.0)
		Y._tas(pj, dig + UP * 0.2, 8, 5.0, 0.14))
	# toprağın altında ilerleyen tek kabarık hat
	var L0: float = c.global_position.distance_to(tt.global_position)
	var bk := [tt]
	for k in 6:
		var u = (k + 1) / 7.0
		pj.after(0.20 + u * 0.24, func():
			var p: Vector3 = pj.gp(dig + d * maxf(0.4, L0 - 2.6) * u + x * sin(k * 1.8) * 0.18)
			tumsek(pj, p, 0.95, 1.0, 0.07, 0.5, 0.25)
			Y._tas(pj, p + UP * 0.1, 3, 3.0, 0.08))
	pj.after(0.38, func():
		var e = VFX.canli(bk)
		if e != null and pj.live(e):   # hedefin altı önce kabarır, kökler çıkarken içeri göçer
			tumsek(pj, e.global_position, 2.6 * ClanJutsu.body_scale(e), 3.0, 0.15, 0.20, 0.04)
			Sfx.play("earth", e.global_position, 0.6, 0.8))
	pj.after(0.55, func():
		var cc = cw.get_ref()
		var e = tw.get_ref()
		if cc == null or e == null or not pj.live(cc) or not pj.live(e):
			return
		var at: Vector3 = pj.gp(e.global_position)
		var bs = ClanJutsu.body_scale(e)
		var g = ML.Geo.new()
		var tl := 0.0
		for k in 7:   # çevreden kalkan iri kökler hedefin üstüne kapanır, uçları birbirinin altından geçer
			var a = TAU * k / 7.0 + 0.3
			var o := Vector3(cos(a), 0, sin(a))
			var yk := Vector3(-o.z, 0, o.x)
			var yks = 2.35 + (k % 3) * 0.35
			var P = []
			var W = []
			for i in 14:
				var u = i / 13.0
				var r0 = lerpf(1.55, 0.42, smoothstep(0.35, 0.95, u)) - 0.55 * smoothstep(0.9, 1.0, u)
				P.append((o.rotated(UP, u * u * 1.1) * r0 + UP * (-0.5 + (yks + 0.5) * sin(u * PI * 0.56)) + yk * sin(u * 6.0 + k) * 0.07) * bs)
				W.append(lerpf(0.33, 0.07, pow(u, 0.8)) * bs)
			tl = maxf(tl, ML.tube(g, P, W, {"sides": 10, "gnarl": 0.17, "seed": k * 1.3, "cap_end": false}))
		var kafes = ML.inst(pj, g.build(), at, {"body": KABUK, "taper": 1.0, "ow": 0.03, "nf": 2.0})
		ML.life(kafes, tl, 0.28, 1.7, 0.45, 0.0, {"out": "sink", "depth": 1.5, "taper": 1.0})
		var g2 = ML.Geo.new()   # içeride bacaktan göğse dolanan kök
		var hp = ML.helix(0.55 * bs, 0.40 * bs, 1.5 * bs, 2.3, 26, randf() * TAU)
		var hr: Array = []
		for i in hp.size():
			hr.append(lerpf(0.15, 0.06, float(i) / (hp.size() - 1)) * bs)
		var hl = ML.tube(g2, hp, hr, {"sides": 8, "gnarl": 0.14, "cap_end": false})
		var sar = ML.inst(pj, g2.build(), at, {"body": KABUK.lightened(0.06), "taper": 0.8, "ow": 0.02, "nf": 2.0})
		ML.life(sar, hl, 0.32, 1.35, 0.3, 0.10, {"taper": 0.8})
		YerIzi.ekle(at, 1.8 * bs, 4, 4.0)
		Y._tas(pj, at + UP * 0.3, 12, 6.5, 0.20 * bs)
		for k in 6:   # içeri göçen toprak: toz merkeze doğru çekilir
			var o := Vector3(cos(k * TAU / 6.0), 0, sin(k * TAU / 6.0))
			Y._toz(pj, pj.gp(at + o * 2.0 * bs) + UP * 0.2, 1.0 * bs, 0.55, -o * 1.1 * bs, Y.YER, 0.55)
		pj.shake(0.5)
		Sfx.play("boom", at, 0.9)
		Sfx.play("th_wood", at, 0.7)
		e.take_hit(pj.inf(cc, id, 1.2, {"knock": 0.0, "launch": 1.5, "kind": "heavy", "element": "mokuton", "hitstop": 0.06}))
		pj.st(e, "bind", 2.0)
		Combat.popup_text(at + Vector3.UP * 3.2, "Kökler gömdü!", Color(0.8, 0.65, 0.4))
		for y in pj.enemies_near(cc, at, 2.8):
			if y != e and is_instance_valid(y) and not y.is_dead():
				y.take_hit(pj.inf(cc, id, 0.6, {"knock": 9.0, "launch": 3.0, "kind": "heavy", "element": "mokuton"}))
		var kf := [kafes, sar]
		pj.after(1.42, func():   # parçalanmadan önce sıkışır
			for q in 2:
				if is_instance_valid(kf[q]):
					(kf[q] as Node3D).create_tween().tween_property(kf[q], "scale", Vector3(0.66, 1.06, 0.66), 0.28).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
			Sfx.play("th_wood", at, 1.1, 0.7))
		pj.after(1.7, func():
			var c2 = cw.get_ref()
			var x2 = tw.get_ref()
			if c2 == null or not pj.live(c2):
				return
			var p2: Vector3 = at
			if x2 and pj.live(x2):
				p2 = x2.global_position
			for q in 2:
				if is_instance_valid(kf[q]):
					kf[q].queue_free()
			ML.splinters(pj, p2 + UP * 1.2, 14, 1.0, 9.0, {"col": KABUK})
			ML.chips(pj, p2 + UP * 1.2, 18, 9.0, {"size": 0.38})
			I.sac(pj, I.kiymik_mesh(), SHI, p2 + UP * 1.1, 12, 6.5, 0.32, 0.08, {"dus": 4.0})
			for k in 6:
				var o := Vector3(cos(k * TAU / 6.0), 0, sin(k * TAU / 6.0))
				Y._toz(pj, p2 + o * 0.6 + UP * 0.7, 1.2, 0.7, o * 1.8 + UP * 0.4, Y.YER, 0.55)
			pj.shake(0.6)
			Sfx.play("th_wood", p2, 0.7)
			Sfx.play("boom", p2, 1.2, 0.6)
			pj.hit(c2, p2 + UP, 3.2, pj.inf(c2, id, 2.6, {"knock": 16.0, "launch": 5.0, "kind": "heavy", "element": "mokuton", "bleed": 3.0, "hitstop": 0.08}))))
