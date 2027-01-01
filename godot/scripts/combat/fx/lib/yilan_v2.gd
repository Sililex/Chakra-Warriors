extends RefCounted
## Bütün yen / gölge yılanlarının ortak bedeni: boynu çeneden ince başlar, orta beden genişler, kuyrukta daralır;
## pullar üç geniş tonla gruplanır. Baş iki parça (kafatası + menteşeli alt çene, meta "cene").

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")

const DERI_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.2);
uniform vec3 c1 : source_color = vec3(0.5);
uniform vec3 c2 : source_color = vec3(0.8);
varying vec3 wn;
void vertex() { wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz); }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float v = UV.y;
	float w = 1.0 - abs(v - 0.5) * 2.0;   // 1 karın, 0 sırt
	float sy = fract(UV.x * 2.6);
	float eg = abs(sy - 0.5) * 2.0;
	float eyer = hd_sm(0.08, 0.02, w - 0.46 * (1.0 - eg * eg));   // sırtta geniş eyer lekeleri
	vec2 g = vec2(UV.x * 15.0, v * 10.0);
	g.y += mod(floor(g.x), 2.0) * 0.5;
	vec2 f = fract(g) - 0.5;
	float d = abs(f.x) + abs(f.y) * 0.8;
	float pul = smoothstep(0.62, 0.28, d);   // iri pul yüzü
	float is = clamp(wn.y * 0.55 + 0.52, 0.0, 1.0);
	float t = is * 0.62 + pul * 0.20 - eyer * 0.42 + 0.08;
	vec3 col = mix(c0, c1, smoothstep(0.22, 0.40, t));
	col = mix(col, mix(c1, c2, 0.55), smoothstep(0.66, 0.82, t));
	float bel = hd_sm(0.62, 0.68, w);
	float bant = smoothstep(0.75, 0.95, abs(fract(UV.x * 11.0) - 0.5) * 2.0);
	col = mix(col, mix(mix(c1, c2, 0.35), c2, is) * (1.0 - 0.30 * bant), bel);
	float fr = 1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	col = mix(col, c2, smoothstep(0.72, 0.95, fr) * smoothstep(0.55, 0.9, is) * 0.65);
	ALBEDO = col;
}
"""

const BAS_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.2);
uniform vec3 c1 : source_color = vec3(0.5);
uniform vec3 c2 : source_color = vec3(0.8);
varying vec3 wn;
varying vec3 lp;
void vertex() { lp = VERTEX; wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz); }
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	vec3 w = wn * (FRONT_FACING ? 1.0 : -1.0);
	float is = clamp(w.y * 0.5 + 0.55, 0.0, 1.0);
	vec3 col = COLOR.rgb;
	if (COLOR.a < 0.5) {   // deri: r = ton
		vec2 g = vec2(lp.z * 11.0, lp.x * 11.0);
		g.y += mod(floor(g.x), 2.0) * 0.5;
		vec2 f = fract(g) - 0.5;
		float pul = smoothstep(0.62, 0.30, abs(f.x) + abs(f.y) * 0.8) * ke_ad(0.0, lp.y);
		float bnt = hd_sm(0.045, 0.02, abs(abs(lp.x) - 0.10 - 0.16 * smoothstep(-0.5, 0.2, lp.z))) * ke_ad(0.02, lp.y);
		float t = is * 0.62 + pul * 0.18 + COLOR.r * 0.5 - bnt * 0.35 - 0.05;
		col = mix(c0, c1, smoothstep(0.24, 0.42, t));
		col = mix(col, c2, smoothstep(0.68, 0.88, t));
		if (!FRONT_FACING) { col = vec3(0.45, 0.13, 0.20); }
	} else {
		col *= mix(0.70, 1.10, is);
	}
	ALBEDO = col;
}
"""


static func mal(kod: String, ad: String, pal: Array) -> ShaderMaterial:
	return I.cached("yln_%s_%s_%s" % [ad, pal[0].to_html(), pal[2].to_html()], func():
		var m = ShaderMaterial.new()
		m.shader = I.cached("yln_sh_" + ad, func():
			var s = Shader.new()
			s.code = Game.sh(kod)
			return s)
		for i in 3:
			m.set_shader_parameter("c%d" % i, pal[i])
		return m)


static func deri(pal: Array) -> ShaderMaterial:
	return mal(DERI_SH, "deri", pal)


static func palet(sirt: Color, karin: Color) -> Array:   # eski renk çiftinden üç ton
	return [sirt.darkened(0.45), sirt.lightened(0.22), karin]


static func _t(st: SurfaceTool, P: Array, R: Array, n: int, renk: Color) -> void:
	var K = P.size()
	var H = []
	for i in K:
		var tg: Vector3 = (P[mini(i + 1, K - 1)] - P[maxi(i - 1, 0)]).normalized()
		var x = Vector3.UP.cross(tg)
		x = x.normalized() if x.length() > 0.05 else Vector3.RIGHT
		var y = tg.cross(x).normalized()
		var r: Vector2 = R[i] if R[i] is Vector2 else Vector2(R[i], R[i])
		var h = []
		for k in n:
			var a = TAU * k / n
			h.append([P[i] + x * cos(a) * r.x + y * sin(a) * r.y, (x * cos(a) / maxf(r.x, 0.001) + y * sin(a) / maxf(r.y, 0.001)).normalized()])
		H.append(h)
	for i in K - 1:
		for k in n:
			var j = (k + 1) % n
			for q in [[i, k], [i + 1, j], [i, j], [i, k], [i + 1, k], [i + 1, j]]:
				st.set_color(renk)
				st.set_normal(H[q[0]][q[1]][1])
				st.add_vertex(H[q[0]][q[1]][0])


static func _kafa() -> ArrayMesh:   # -Z ileri; boyun arkada
	return I.cached("yln_kafa", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		_t(st, [Vector3(0, 0, 0.42), Vector3(0, 0.0, 0.30), Vector3(0, 0.02, 0.12), Vector3(0, 0.045, -0.06), Vector3(0, 0.05, -0.22), Vector3(0, 0.03, -0.42), Vector3(0, 0.0, -0.60), Vector3(0, -0.02, -0.70), Vector3(0, -0.02, -0.735)],
			[Vector2(0.16, 0.15), Vector2(0.20, 0.16), Vector2(0.33, 0.17), Vector2(0.32, 0.17), Vector2(0.25, 0.155), Vector2(0.185, 0.11), Vector2(0.14, 0.08), Vector2(0.08, 0.05), Vector2(0.01, 0.01)], 16, Color(0.25, 0, 0, 0))
		var goz = Color(0.98, 0.80, 0.22, 1)
		var kara = Color(0.05, 0.03, 0.06, 1)
		var dis = Color(0.98, 0.95, 0.85, 1)
		for s in [-1.0, 1.0]:
			_t(st, [Vector3(0.24 * s, 0.105, -0.13), Vector3(0.235 * s, 0.11, -0.20), Vector3(0.20 * s, 0.10, -0.28)], [0.012, Vector2(0.050, 0.048), 0.012], 8, goz)
			_t(st, [Vector3(0.268 * s, 0.14, -0.205), Vector3(0.276 * s, 0.11, -0.21), Vector3(0.266 * s, 0.075, -0.21)], [0.003, 0.012, 0.003], 5, kara)
			_t(st, [Vector3(0.30 * s, 0.155, -0.04), Vector3(0.255 * s, 0.175, -0.18), Vector3(0.16 * s, 0.125, -0.36)], [0.010, Vector2(0.055, 0.026), 0.006], 6, Color(0.0, 0, 0, 0))   # kaş çıkıntısı
			_t(st, [Vector3(0.085 * s, -0.06, -0.56), Vector3(0.09 * s, -0.17, -0.585), Vector3(0.085 * s, -0.27, -0.53)], [0.030, 0.021, 0.002], 6, dis)
			_t(st, [Vector3(0.055 * s, 0.035, -0.69), Vector3(0.062 * s, 0.045, -0.672)], [0.010, 0.012], 5, kara)
		return st.commit())


static func _cene() -> ArrayMesh:   # menteşe (0,0,0)
	return I.cached("yln_cene", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		_t(st, [Vector3(0, -0.01, 0.12), Vector3(0, -0.02, 0.0), Vector3(0, -0.025, -0.25), Vector3(0, -0.02, -0.50), Vector3(0, -0.01, -0.68), Vector3(0, 0.0, -0.74)],
			[Vector2(0.14, 0.03), Vector2(0.27, 0.050), Vector2(0.215, 0.048), Vector2(0.145, 0.038), Vector2(0.09, 0.026), 0.005], 14, Color(0.55, 0, 0, 0))
		_t(st, [Vector3(0, 0.028, -0.02), Vector3(0, 0.030, -0.3), Vector3(0, 0.022, -0.62)], [Vector2(0.18, 0.012), Vector2(0.15, 0.014), Vector2(0.05, 0.008)], 8, Color(0.62, 0.20, 0.28, 1))
		var dil = Color(0.72, 0.12, 0.22, 1)
		_t(st, [Vector3(0, 0.05, -0.30), Vector3(0, 0.055, -0.70), Vector3(0, 0.03, -0.95)], [0.020, 0.014, 0.010], 5, dil)
		for s in [-1.0, 1.0]:
			_t(st, [Vector3(0, 0.03, -0.94), Vector3(0.05 * s, 0.03, -1.05), Vector3(0.10 * s, 0.07, -1.16)], [0.010, 0.008, 0.001], 4, dil)
			_t(st, [Vector3(0.07 * s, 0.01, -0.60), Vector3(0.07 * s, 0.10, -0.62)], [0.014, 0.001], 5, Color(0.98, 0.95, 0.85, 1))
		return st.commit())


static func bas(s: float, pal: Array) -> Node3D:
	var k = Node3D.new()
	var g = Node3D.new()
	k.add_child(g)
	g.scale = Vector3.ONE * s
	var m = mal(BAS_SH, "bas", pal)
	g.add_child(I.mi(_kafa(), m))
	var c = I.mi(_cene(), m)
	g.add_child(c)
	c.position = Vector3(0, -0.075, 0.04)
	c.rotation.x = -0.12
	k.set_meta("cene", c)
	return k
