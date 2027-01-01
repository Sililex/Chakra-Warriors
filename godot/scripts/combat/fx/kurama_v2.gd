class_name KuramaV2
## Kurama resim genjutsuları (klan 196-205) + Shūjin Juin (155). Oynanış sayıları eskisiyle aynı.
## Düzen: kullanıcı havaya ıslak kenarlı bir resim boyar; hedefin yanında önce düz mürekkep lekesi, sonra içinden hacim çıkar;
## çözülürken son çizgiler boya gibi akar.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const KR = preload("res://scripts/combat/fx/karatachi_v2.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const YerIzi = preload("res://scripts/world/yer_izi.gd")
const PAL := [Color("42304F"), Color("B46883"), Color("F7D6B8")]
const MUR := [Color("1A1022"), Color("42304F"), Color("8A5678")]
const SIM := [Color("42304F"), Color("C9A05A"), Color("FFF2C8")]
const ATS := [Color("7E2A1C"), Color("EE7A30"), Color("FFE2A0")]
const YSL := [Color("1C3426"), Color("3F6E3C"), Color("93B45E")]
const KZL := [Color("4A0E1C"), Color("AE2236"), Color("EE7480")]
const TAS := [Color("382B40"), Color("7E6674"), Color("CBAA9C")]

const TUVAL_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
uniform int motif = 0;
uniform vec3 vurgu : source_color = vec3(1.0);
instance uniform float k = 0.0;
instance uniform float aks = 0.0;
instance uniform float kat = 0.0;
instance uniform float tohum = 0.0;
""" + I.GUR + """
void vertex() {
	float q = abs(fract(UV.x * 2.5) - 0.5) * 2.0;
	VERTEX.x *= 1.0 - kat * 0.7;
	VERTEX.z += (q - 0.5) * kat * 0.55;
	VERTEX.y -= aks * aks * 0.35 * ivn(vec3(UV.x * 14.0, 1.0, tohum));
}
float cz(vec2 p, vec2 a, vec2 b, float w) {
	vec2 d = b - a;
	float h = clamp(dot(p - a, d) / dot(d, d), 0.0, 1.0);
	return 1.0 - smoothstep(w * 0.75, w, length(p - a - d * h));
}
vec3 resim(vec2 p, float n) {
	float yy = p.y + (n - 0.5) * 0.25;
	vec3 z = mix(mix(c1, c2, 0.55), mix(c0, c1, 0.45), smoothstep(-0.5, 0.9, yy));
	float f = 0.0;
	float v = 0.0;
	if (motif == 0) {
		vec2 q[6] = { vec2(0.05, 1.0), vec2(-0.22, 0.42), vec2(0.16, 0.30), vec2(-0.12, -0.18), vec2(0.20, -0.28), vec2(0.0, -0.95) };
		for (int i = 0; i < 5; i++) { v = max(v, cz(p, q[i], q[i + 1], 0.10 - 0.012 * float(i))); f = max(f, cz(p + vec2(0.07, 0.03), q[i], q[i + 1], 0.13)); }
	} else if (motif == 1) {
		f = max(max(cz(p, vec2(-0.55, -0.7), vec2(-0.50, 0.15), 0.07), cz(p, vec2(0.55, -0.7), vec2(0.48, 0.12), 0.07)), max(cz(p, vec2(-0.72, 0.10), vec2(0.0, 0.72), 0.08), cz(p, vec2(0.72, 0.06), vec2(0.0, 0.72), 0.08)));
		f = max(f, cz(p, vec2(-0.6, 0.12), vec2(0.6, 0.08), 0.06));
		v = max(smoothstep(0.24, 0.16, length((p - vec2(-0.18, -0.28 + 0.06 * n)) * vec2(1.2, 0.8))), smoothstep(0.22, 0.14, length((p - vec2(0.24, -0.20)) * vec2(1.4, 0.7))));
	} else if (motif == 2) {
		float e = 0.16 + 0.10 * n + 0.10 * (0.6 - p.y);
		f = smoothstep(e + 0.05, e, abs(p.x)) * step(p.y, 0.45);
		v = smoothstep(0.05, 0.02, abs(abs(p.x) - e - 0.03)) * step(p.y, 0.45);
	} else if (motif == 3) {
		for (int i = 0; i < 4; i++) {
			vec2 o = p - vec2(-0.55 + 0.38 * float(i), 0.18 * sin(float(i) * 2.1));
			float r = length(o);
			float a = atan(o.y, o.x) + float(i);
			v = max(v, smoothstep(0.075, 0.045, abs(fract((r * 3.2 - a / 6.2832)) - 0.5) * 0.31) * step(r, 0.34));
			v = max(v, cz(p, vec2(-0.55 + 0.38 * float(i), -0.95), vec2(-0.40 + 0.38 * float(i), -0.15), 0.05));
		}
	} else if (motif == 4) {
		vec2 g = vec2(p.x * 7.0, p.y * 1.6 + p.x * 0.3);
		float h = ih(vec3(floor(g.x), 3.0, 1.0));
		v = smoothstep(0.30, 0.18, abs(fract(g.x) - 0.5)) * smoothstep(0.45, 0.6, fract(g.y + h)) * step(p.y, 0.65);
		f = smoothstep(0.45, 0.65, p.y + 0.2 * n);
	} else if (motif == 5) {
		for (int i = 0; i < 4; i++) {
			float x = -0.62 + 0.42 * float(i);
			vec2 o = p - vec2(x, 0.0);
			float eg = o.y * 0.12 * (mod(float(i), 2.0) * 2.0 - 1.0);
			float ic = step(abs(o.x + eg), 0.15) * step(abs(o.y), 0.62);
			f = max(f, step(abs(o.x + eg), 0.18) * step(abs(o.y), 0.67) - ic);
			v = max(v, ic * smoothstep(0.35, 0.75, fract(o.y * 0.7 + o.x * 1.6 + 0.2)));
		}
	} else if (motif == 6) {
		float r = length(p);
		float a = atan(p.y, p.x);
		f = smoothstep(0.35, 0.65, fract(a / 6.2832 * 2.0 + r * 1.9)) * smoothstep(0.95, 0.6, r);
		f = max(f, smoothstep(0.34, 0.26, r));
	} else if (motif == 7) {
		f = max(smoothstep(0.17, 0.14, length(p - vec2(0.0, 0.48))), cz(p, vec2(0.0, 0.3), vec2(0.02, -0.15), 0.15));
		f = max(f, max(cz(p, vec2(0.0, -0.15), vec2(-0.2, -0.85), 0.08), cz(p, vec2(0.0, -0.15), vec2(0.24, -0.82), 0.08)));
		f = max(f, max(cz(p, vec2(0.0, 0.25), vec2(-0.42, 0.40), 0.06), cz(p, vec2(0.0, 0.25), vec2(0.40, 0.02), 0.06)));
	} else {
		float h = 0.35 * p.x * p.x - 0.1;
		f = smoothstep(h + 0.03, h - 0.03, p.y) * 0.8;
		v = smoothstep(0.20, 0.17, length(p - vec2(0.25, 0.40)));
		f = max(f, smoothstep(0.03, 0.0, abs(p.y - h - 0.35 + 0.7 * abs(p.x + 0.35))) * step(h, p.y));
	}
	z = mix(z, c0 * 0.75, clamp(f, 0.0, 1.0) * 0.92);
	return mix(z, vurgu, clamp(v, 0.0, 1.0));
}
void fragment() {
	vec2 u = UV;
	float kil = ivn(vec3(u.x * 3.0, u.y * 60.0, tohum)) * 0.6 + ivn(vec3(u.x * 9.0, u.y * 130.0, tohum)) * 0.4;
	float sat = floor(u.y * 6.0);
	float yn = mod(sat, 2.0) < 0.5 ? u.x : 1.0 - u.x;
	float uc = ih(vec3(sat, tohum, 2.0));
	float bs = clamp(k * 1.8 - sat * 0.13, 0.0, 1.0) * (1.10 - 0.08 * uc);   // satır satır geniş fırça
	float ke = min(yn - 0.02 - 0.10 * uc * kil, bs - yn + (kil - 0.5) * 0.10);
	float dk = min(u.y, 1.0 - u.y) - 0.03 * kil - 0.015;
	float m = min(ke, dk);
	float ak = aks * 1.25 - (0.25 + 0.75 * u.y) + (ivn(vec3(u.x * 16.0, u.y * 2.0, tohum)) - 0.5) * 0.5;   // çözülürken yukarıdan aşağı akar
	if (m < 0.0 || ak > 0.0) { discard; }
	vec2 p = (u * 2.0 - 1.0) * vec2(1.0, -1.0);
	p += normalize(inverse(mat3(VIEW_MATRIX * MODEL_MATRIX)) * VIEW).xy * 0.12;   // hafif yanlış perspektif
	float n = ivn(vec3(p * vec2(2.0, 5.0), tohum));
	vec3 col = resim(p + (kil - 0.5) * 0.03, n);
	col *= 0.90 + 0.20 * kil;
	col = mix(c0 * 0.6, col, smoothstep(0.0, 0.035, m) * 0.85 + 0.15);   // ıslak kenar
	col = mix(col, c2, smoothstep(0.06, 0.035, m) * smoothstep(0.02, 0.035, m) * 0.5);
	ALBEDO = col;
}
"""

## Boyanmış hacim: geniş kuru fırça tonları, mürekkep kenar. yol 1 = UV.x boyunca büyür, 0 = yükseklikle
const BOYA_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
uniform float yol = 0.0;
uniform float boy_ = 3.0;
uniform float siki = 1.0;
instance uniform float bas = 1.3;
instance uniform float aks = 0.0;
instance uniform float kor = 0.0;
varying vec3 lp;
varying vec3 wn;
""" + I.GUR + """
void vertex() {
	if (yol > 0.5 && bas < 1.2) {
		VERTEX = mix(CUSTOM0.xyz, VERTEX, smoothstep(bas, bas - 0.10, UV.x));
	}
	lp = VERTEX;
	VERTEX.y -= aks * aks * 1.1 * ivn(vec3(VERTEX.x * 7.0, 2.0, VERTEX.z * 7.0)) * smoothstep(0.0, 0.6, VERTEX.y);
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	float kil = ivn(vec3(lp.x * 5.0, lp.y * 26.0, lp.z * 5.0) * siki) * 0.55 + ivn(lp * 3.0 * siki) * 0.45;
	float nn = ivn(lp * vec3(6.0, 2.0, 6.0) + 7.0);
	if (yol > 0.5) { if (UV.x > bas) { discard; } }
	else if (lp.y / boy_ > bas + (kil - 0.5) * 0.25) { discard; }
	if (aks * 1.3 - 0.15 > nn * 0.55 + 0.45 * (1.0 - lp.y / boy_)) { discard; }
	vec3 w = wn * (FRONT_FACING ? 1.0 : -1.0);
	float is = clamp(w.y * 0.35 + 0.5 + dot(w, normalize(vec3(0.7, 0.0, 0.4))) * 0.30, 0.0, 1.0);
	float t = is * 0.65 + (kil - 0.5) * 0.65 + COLOR.r * 0.35;
	vec3 col = mix(c0, c1, smoothstep(0.30, 0.42, t));
	col = mix(col, c2, smoothstep(0.70, 0.86, t));
	float fr = 1.0 - clamp(abs(dot(normalize(NORMAL), normalize(VIEW))), 0.0, 1.0);
	col = mix(col, c0 * 0.55, smoothstep(0.62, 0.90, fr + (kil - 0.5) * 0.3) * 0.9);
	col = mix(col, vec3(1.5, 0.6, 0.2), kor * smoothstep(0.55, 0.75, nn));
	ALBEDO = col;
}
"""

const UCURUM_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
uniform float yari = 2.6;
instance uniform float ac = 0.0;
instance uniform float yon = 0.0;
instance uniform float fade = 1.0;
varying vec3 lp;
varying vec3 wp;
""" + I.GUR + """
void vertex() { lp = VERTEX; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float gen(float z) {
	float s = clamp(1.0 - pow(abs(z) / yari, 2.0), 0.0, 1.0);
	return ac * (0.95 + 0.35 * sin(z * 3.1) * 0.5 + 0.22 * (ivn(vec3(z * 2.2, 1.0, 4.0)) - 0.5)) * pow(s, 0.6);
}
void fragment() {
	float cs = cos(yon);
	float sn = sin(yon);
	vec2 p = vec2(lp.x * cs + lp.z * sn, -lp.x * sn + lp.z * cs);   // x yarığa dik
	float w = gen(p.y);
	if (abs(p.x) > w || w < 0.01) { discard; }
	vec3 v = normalize(wp - CAMERA_POSITION_WORLD);
	vec2 d = vec2(v.x * cs + v.z * sn, -v.x * sn + v.z * cs);
	float t = (sign(d.x) * w - p.x) / (abs(d.x) < 0.02 ? 0.02 * sign(d.x) : d.x);
	float der = max(0.0, -v.y * t);
	float z = p.y + d.y * t;
	float ky = der + TIME * 7.0;   // uzak duvarlar yukarı kayar
	float n = ivn(vec3(z * 1.5, ky * 0.9, sign(d.x) * 5.0));
	float tab = fract(ky * 0.55 + n * 0.6);
	float t3 = 0.35 + 0.65 * tab - smoothstep(0.86, 1.0, tab) * 0.8 + (ivn(vec3(z * 6.0, ky * 3.0, 2.0)) - 0.5) * 0.35;
	vec3 col = mix(c0, c1, smoothstep(0.25, 0.5, t3));
	col = mix(col, c2, smoothstep(0.75, 0.95, t3));
	col *= exp(-der * 0.42) * 1.05;
	col = mix(vec3(0.05, 0.03, 0.08), col, exp(-der * 0.25));
	ALBEDO = col;
	ALPHA = fade * smoothstep(0.0, 0.05, w - abs(p.x));
}
"""

const DELIK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
instance uniform float ac = 0.0;
instance uniform float fade = 1.0;
varying vec3 wp;
""" + I.GUR + """
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float a = UV.x * TAU;
	float r = UV.y;
	float don = 2.4 * log(r + 0.12) + TIME * 3.2;   // içeri kıvrılan fırça kolları
	float kil = ivn(vec3(cos(a + don * 0.5) * 3.0, sin(a + don * 0.5) * 3.0, r * 9.0));
	float kol = sin(a * 5.0 + don * 5.0) * 0.5 + 0.5;
	float ic = 0.58 * ac;
	float dis = smoothstep(ac, ac * 0.55, r + (kil - 0.5) * 0.25);
	float kl = smoothstep(0.42, 0.62, kol + (kil - 0.5) * 0.6) * dis;
	float cek = smoothstep(ic + 0.03, ic - 0.02, r);
	vec3 V = normalize(wp - CAMERA_POSITION_WORLD);
	float dr = clamp(r / max(ic, 0.01), 0.0, 1.0);
	float d2 = (1.0 - dr) * 2.2;
	float hal = sin((a + d2 * 1.6 + TIME * 3.2) * 3.0 + V.x * 2.0 * d2) * 0.5 + 0.5;
	vec3 cuk = mix(vec3(0.03, 0.02, 0.05), mix(c0, c1, smoothstep(0.6, 0.95, hal)), pow(dr, 2.4) * 0.9);
	vec3 col = mix(mix(c0 * 0.6, c1, smoothstep(0.5, 0.9, kil) * 0.7), cuk, cek);
	ALBEDO = col;
	ALPHA = max(kl * 0.92, cek) * fade;
}
"""

const AYNA_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
instance uniform float k = 0.0;
instance uniform float aks = 0.0;
instance uniform float tohum = 0.0;
""" + I.GUR + """
void vertex() { VERTEX.y -= aks * aks * 0.3 * ivn(vec3(UV.x * 12.0, 1.0, tohum)); }
void fragment() {
	vec2 u = UV;
	float kil = ivn(vec3(u.x * 40.0, u.y * 6.0, tohum));
	float m = min(min(u.x, 1.0 - u.x) * 1.1, min(u.y, 1.0 - u.y) * 2.4) - 0.015 * kil;
	if (m < 0.0 || 1.0 - u.y > k * 1.1 + (kil - 0.5) * 0.1 || aks * 1.3 - 0.2 > kil * 0.5 + 0.5 * u.y) { discard; }
	vec3 V = normalize(inverse(mat3(VIEW_MATRIX * MODEL_MATRIX)) * VIEW);
	float s = fract((u.y * 1.2 + u.x * 0.7 + V.x * 0.8) * 0.9 + tohum);
	float par = smoothstep(0.50, 0.55, s) * smoothstep(0.72, 0.66, s) + 0.6 * smoothstep(0.78, 0.80, s) * smoothstep(0.85, 0.83, s);
	vec3 col = mix(vec3(0.42, 0.45, 0.58), vec3(0.74, 0.76, 0.84), u.y * 0.3 + (1.0 - u.y) * 0.7);
	col = mix(col, vec3(0.98, 0.96, 0.95), par * 0.55);
	float cr = 1.0 - smoothstep(0.050, 0.060, m);
	vec3 ck = mix(c0, c1, smoothstep(0.35, 0.8, kil));
	ck = mix(ck, c2, smoothstep(0.036, 0.046, m) * 0.7);
	ALBEDO = mix(col, ck, cr);
}
"""

const DON_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
uniform vec3 mrk = vec3(0.0);
uniform vec3 sag = vec3(1.0, 0.0, 0.0);
uniform float cat = 0.0;
uniform float k = 0.0;
varying vec3 wp;
varying vec3 wn;
""" + I.GUR + """
void vertex() { VERTEX += NORMAL * 0.004; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz); }
void fragment() {
	vec2 p = vec2(dot(wp - mrk, sag), wp.y - mrk.y);   // derinlik yok: tek düzlem
	vec2 g = p * vec2(9.0, 7.0);
	float bd = 9.0;
	float bd2 = 9.0;
	vec2 kim = vec2(0.0);
	for (int i = -1; i <= 1; i++) { for (int j = -1; j <= 1; j++) {
		vec2 c = floor(g) + vec2(float(i), float(j));
		vec2 o = c + vec2(ih(vec3(c, 1.0)), ih(vec3(c, 2.0)));
		float d = length((g - o) * vec2(0.7, 1.0));
		if (d < bd) { bd2 = bd; bd = d; kim = c; } else if (d < bd2) { bd2 = d; }
	} }
	float kil = ivn(vec3(p.x * 14.0, p.y * 60.0, 3.0));
	if (p.y / 1.9 > k * 1.2 + (kil - 0.5) * 0.15) { discard; }
	float is = dot(wn, normalize(vec3(0.4, 0.75, 0.3))) * 0.5 + 0.5;
	float t = floor((is * 0.8 + ih(vec3(kim, 5.0)) * 0.35 + (kil - 0.5) * 0.25) * 3.0) / 2.0;
	vec3 col = mix(c0, c1, clamp(t, 0.0, 1.0));
	col = mix(col, c2, clamp(t - 1.0, 0.0, 1.0) + smoothstep(0.75, 0.9, t) * 0.7);
	float fr = 1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	col = mix(col, c0 * 0.6, smoothstep(0.55, 0.8, fr));
	float yr = smoothstep(0.10 * cat, 0.03 * cat, bd2 - bd) * step(0.01, cat) * step(ih(vec3(kim, 9.0)), cat);
	col = mix(col, vec3(1.0, 0.95, 0.86), yr);
	ALBEDO = col;
}
"""

const UFUK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
instance uniform float k = 0.0;
instance uniform float bur = 0.0;
instance uniform float kir = 0.0;
varying vec2 uu;
varying float gol;
""" + I.GUR + """
void vertex() {
	uu = UV;
	float pu = abs(fract(UV.x * 5.0) - 0.5) * 2.0;
	float pv = abs(UV.y - 0.5) * 2.0;
	float ks = smoothstep(0.55, 1.30, length(vec2(pu, pv)));   // köşeler
	vec3 p = VERTEX;
	float n = ivn(p * 2.6 + 3.0);
	float ic = bur * ks * (0.45 + 0.25 * n);
	p.xz *= 1.0 - ic - bur * (n - 0.5) * 0.16;
	p.y = mix(p.y, 1.5, bur * ks * 0.40) + bur * (n - 0.5) * 0.25;
	gol = ic * 1.4 + bur * (n - 0.5) * 1.2;
	vec3 mr = CUSTOM0.xyz;
	vec3 of = VERTEX - mr;
	vec3 rd = normalize(vec3(mr.x, 0.0, mr.z));
	vec3 tg_ = vec3(-rd.z, 0.0, rd.x);
	vec3 he = vec3(0.0, 1.05, 0.0);
	float hz = clamp(kir * 1.25 - CUSTOM0.w * 0.25, 0.0, 1.0);
	vec3 yo = normalize(mr * vec3(0.62, 0.8, 0.62) - he);
	vec3 q = mix(mr * vec3(0.62, 0.8, 0.62), he + yo * 0.25, hz * hz) + tg_ * dot(of, tg_) * 0.35 + yo * of.y * 1.1 + cross(yo, tg_) * dot(of, tg_) * 0.12;
	VERTEX = mix(p, q, smoothstep(0.0, 0.25, kir));
}
void fragment() {
	float kil = ivn(vec3(uu.x * 90.0, uu.y * 9.0, 2.0)) * 0.6 + ivn(vec3(uu.x * 30.0, uu.y * 40.0, 5.0)) * 0.4;
	if (uu.y > k * 1.15 + (kil - 0.5) * 0.12) { discard; }
	float x = uu.x * 31.4159;
	float dag = 0.40 + 0.10 * sin(x * 1.0) + 0.05 * sin(x * 2.0 + 1.0) + 0.02 * kil;
	float tep = 0.22 + 0.05 * sin(x * 1.0 + 2.0) + 0.02 * kil;
	vec3 col = mix(c2, mix(c1, c2, 0.4), smoothstep(0.5, 1.0, uu.y + (kil - 0.5) * 0.4));
	col = mix(col, mix(c1, c0, 0.35), smoothstep(dag + 0.01, dag - 0.01, uu.y));
	col = mix(col, vec3(0.36, 0.50, 0.44), smoothstep(tep + 0.01, tep - 0.01, uu.y));
	float gu = length(vec2((fract(uu.x * 5.0) - 0.62) * 1.25, uu.y - 0.78));
	col = mix(col, vec3(0.88, 0.36, 0.30), smoothstep(0.10, 0.09, gu));
	col = mix(col, c0, smoothstep(0.03, 0.015, min(uu.y, 1.0 - uu.y)));
	float pu = abs(fract(uu.x * 5.0) - 0.5) * 2.0;
	col = mix(col, vec3(0.94, 0.88, 0.76), smoothstep(0.955, 0.965, pu));
	col *= 1.0 - clamp(gol, -0.25, 0.55) * 0.9;
	if (!FRONT_FACING && kir < 0.05) { col = mix(vec3(0.86, 0.78, 0.64), vec3(0.72, 0.63, 0.50), kil) * (1.0 - clamp(gol, 0.0, 0.5)); }
	ALBEDO = col;
}
"""

const IDO_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
instance uniform float bas = 1.2;
instance uniform float aks = 0.0;
varying vec3 lp;
varying vec3 wn;
""" + I.GUR + """
void vertex() {
	float n = ivn(VERTEX * 2.2 + vec3(0.0, -TIME * 0.9, 0.0));
	VERTEX += NORMAL * (n - 0.45) * 0.16 * (1.0 - 0.7 * UV.x);
	lp = VERTEX;
	VERTEX.y -= aks * aks * 1.6 * ivn(vec3(VERTEX.x * 5.0, 2.0, VERTEX.z * 5.0)) * smoothstep(0.0, 0.8, VERTEX.y);
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	float kil = ivn(vec3(lp.x * 5.0, lp.y * 1.6 - TIME * 0.7, lp.z * 5.0)) * 0.6 + ivn(vec3(lp.x * 14.0, lp.y * 3.0 - TIME * 1.1, lp.z * 14.0)) * 0.4;
	if (lp.y / 3.6 > bas + (kil - 0.5) * 0.3 || aks * 1.3 - 0.15 > kil) { discard; }
	float fr = 1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	float is = wn.y * 0.4 + 0.5;
	vec3 col = mix(vec3(0.06, 0.035, 0.09), c0, smoothstep(0.40, 0.75, kil * 0.7 + is * 0.4));
	col = mix(col, c1, smoothstep(0.62, 0.92, fr) * smoothstep(0.35, 0.65, kil) * 0.85);
	ALBEDO = col;
}
"""

const MASKE_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
instance uniform vec3 bak = vec3(0.0);
instance uniform float ac = 0.4;
instance uniform float aks = 0.0;
varying vec3 lp;
""" + I.GUR + """
void vertex() { lp = VERTEX; VERTEX.y -= aks * aks * 0.8 * ivn(vec3(VERTEX.x * 6.0, 1.0, 2.0)); }
void fragment() {
	float kil = ivn(vec3(lp.x * 8.0, lp.y * 24.0, 1.0));
	if (aks * 1.25 - 0.15 > kil) { discard; }
	vec2 p = lp.xy;
	float fr = 1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	vec3 col = mix(c2, mix(c1, c2, 0.45), smoothstep(0.35, 0.75, kil * 0.5 + fr * 0.7));
	if (lp.z < 0.0) {
		for (int i = 0; i < 2; i++) {
			float s = i == 0 ? -1.0 : 1.0;
			vec2 e = p - vec2(0.17 * s, 0.06);
			e = vec2(e.x * s, e.y);
			e.y -= e.x * 0.45;
			float h = (0.05 + 0.085 * ac) * (1.0 - pow(abs(e.x) / 0.15, 2.0));
			float goz = smoothstep(0.012, -0.004, abs(e.y) - h) * step(abs(e.x), 0.15);
			col = mix(col, vec3(0.05, 0.02, 0.07), goz);
			vec2 ir = p - vec2(0.17 * s, 0.06) - bak.xy * 0.06;
			float r = length(ir);
			col = mix(col, vec3(1.25, 0.55, 0.45), goz * smoothstep(0.060, 0.050, r));
			col = mix(col, vec3(0.1, 0.02, 0.05), goz * smoothstep(0.022, 0.016, r));
			float yas = smoothstep(0.022, 0.010, abs(p.x - 0.17 * s - 0.015 * sin(p.y * 22.0))) * step(p.y, 0.0) * step(-0.42 - 0.08 * s, p.y);
			col = mix(col, c0 * 0.6, yas);   // gözden akan boya
		}
		float ag = abs(p.y + 0.30 - 0.9 * p.x * p.x - 0.03 * sin(p.x * 46.0));
		col = mix(col, vec3(0.06, 0.02, 0.07), smoothstep(0.022 + 0.05 * ac, 0.010 + 0.05 * ac, ag) * step(abs(p.x), 0.22));
		float ct = abs(p.x + 0.08 + 0.05 * sin(p.y * 19.0) + 0.03 * sin(p.y * 43.0));
		col = mix(col, c0, smoothstep(0.012, 0.005, ct) * step(0.16, p.y));
	}
	col = mix(col, vec3(0.07, 0.04, 0.10), smoothstep(-0.03, 0.02, lp.z + (kil - 0.5) * 0.03));
	col = mix(col, c0 * 0.5, smoothstep(0.70, 0.85, fr));
	ALBEDO = col;
}
"""

const MUHUR_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
instance uniform float k = 0.0;
instance uniform float yak = 0.0;
instance uniform float fade = 1.0;
""" + I.GUR + """
void fragment() {
	vec2 p = (UV * 2.0 - 1.0) * vec2(1.0, -1.0);
	float n = ivn(vec3(p * 14.0, 1.0));
	p += (n - 0.5) * 0.03;
	float en = 9.0;
	float r = length(p);
	for (int i = 0; i < 6; i++) {   // altı kol: dışa uzar, uçları içeri kıvrılır
		float a0 = float(i) * 1.0472 + 0.3;
		vec2 y = vec2(cos(a0), sin(a0));
		vec2 q = vec2(-y.y, y.x);
		for (int j = 0; j < 16; j++) {
			float s = float(j) / 15.0;
			if (s > k) { break; }
			float dv = s < 0.55 ? 0.0 : (s - 0.55) / 0.45;
			vec2 c = y * (0.12 + min(s, 0.55) * 1.15);
			float b = dv * 4.6;
			c += (y * sin(b) + q * (1.0 - cos(b))) * 0.17 * (1.0 - 0.35 * dv);
			c += q * 0.05 * sin(s * 8.0);
			en = min(en, length(p - c) - mix(0.075, 0.022, s));
		}
	}
	en = min(en, abs(r - 0.10) - 0.035 * step(0.02, k));
	float a = smoothstep(0.02, -0.01, en);
	float dis = smoothstep(0.11, 0.0, en) * (1.0 - a);
	vec3 col = mix(vec3(0.03, 0.02, 0.05), vec3(1.6, 0.55, 0.30), yak * smoothstep(0.35, 0.7, n + 0.2));
	ALBEDO = mix(mix(vec3(0.35, 0.20, 0.42), vec3(1.4, 0.5, 0.25), yak), col, a);
	ALPHA = max(a * 0.97, dis * (0.22 + 0.6 * yak)) * fade;
}
"""


static func _m(kod: String, ad: String, pal: Array, kw := {}) -> ShaderMaterial:
	return I.cached("krm_%s_%s_%s" % [ad, pal[1].to_html(), str(kw)], func():
		var m = Y._mal(kod, "krm_" + ad, pal)
		for q in kw:
			m.set_shader_parameter(q, kw[q])
		return m)


static func _dort() -> Mesh:
	return I.cached("krm_dort", func():
		var q = PlaneMesh.new()
		q.orientation = PlaneMesh.FACE_Z
		q.size = Vector2(1, 1)
		q.subdivide_width = 20
		q.subdivide_depth = 6
		return q)


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func ses(p: Vector3, g := 1.0) -> void:   # kâğıt sürtünmesi + uzak yankı
	Sfx.play("th_paper", p, 0.85, 0.9 * g)
	Sfx.play("genjutsu", p, 0.75, 0.5 * g)


## Havaya boyanan resim + boyama pozu. motif: 0 şimşek, 1 ev, 2 yar, 3 sarmaşık, 4 yağmur, 5 ayna, 6 delik, 7 beden, 8 ufuk
static func boya(pj, c: Node3D, motif: int, vur: Color, dur := 1.0) -> void:
	var a0 = {"RightUpperArm": Vector3(0.42, -0.25, 0.80), "RightLowerArm": Vector3(0.75, 0.30, 0.62)}
	var a1 = {"RightUpperArm": Vector3(-0.72, 0.12, 0.66), "RightLowerArm": Vector3(-0.55, 0.50, 0.68)}
	var a2 = {"RightUpperArm": Vector3(0.30, -0.45, 0.80), "RightLowerArm": Vector3(0.62, -0.10, 0.80)}
	var a3 = {"RightUpperArm": Vector3(-0.60, -0.35, 0.70), "RightLowerArm": Vector3(-0.30, -0.25, 0.95)}
	var sl = {"LeftUpperArm": Vector3(0.18, -0.85, 0.35), "LeftLowerArm": Vector3(-0.35, 0.15, 0.92)}
	J.poz(pj, c, 0.85, 0.4, [J.K(0.0, 0.1, 20, 4, a0, sl, LG.FIGHT), J.K(0.13, 0.15, -14, -4, a1, sl, LG.FIGHT), J.K(0.24, 0.2, 18, 6, a2, sl, LG.STEPIN), J.K(0.38, 0.25, -16, 4, a3, sl, LG.STEPIN), J.K(0.55, 0.2, 14, 12, {"RightUpperArm": Vector3(0.0, -0.10, 1.0), "RightLowerArm": Vector3(0.0, 0.05, 1.0)}, sl, LG.STEPIN), J.K(0.85, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var f: Vector3 = c.face_dir()
	var x = f.cross(UP)
	var n = I.mi(_dort(), _m(TUVAL_SH, "tuval", PAL, {"motif": motif, "vurgu": vur}))
	I.koy(pj, n, c.global_position + f * 0.95 + x * 0.12 + UP * 1.42)
	n.global_basis = Basis(x, UP, -f) * Basis(UP, 0.16) * Basis(Vector3.BACK, 0.05) * Basis.from_scale(Vector3(1.55, 1.10, 1.0))
	n.set_instance_shader_parameter("tohum", randf() * 20.0)
	I.git(n, "k", 0.0, 1.0, 0.36)
	var tw = I.git(n, "kat", 0.0, 0.55, 0.22, dur * 0.62)   # görüntü sabitlenir, sonra çerçevenin derinliği katlanır
	tw.set_trans(Tween.TRANS_BACK)
	I.git(n, "aks", 0.0, 1.0, 0.34, maxf(0.1, dur - 0.34))
	I.sil(n, dur + 0.02)
	# fırça ucu: elin çizdiği ıslak iz
	var el_ = J.kon(pj, c, "RightHand", 0.6)
	var H = []
	I.serit(pj, 0.5, 0.075, [PAL[0], vur.lerp(PAL[1], 0.3), PAL[2]], func(u: float) -> Array:
		if u < 0.8:
			var b: Transform3D = el_.call()
			H.append(b.origin + b.basis.y.normalized() * 0.16)
		if H.size() > 12 or (u >= 0.8 and H.size() > 1):
			H.pop_front()
		return H.duplicate(), {"mod": 1.0})


## Hedefte tutma: hasar kapısı aynı; gözde ince renk çekilmesi yerine başın yanında kısa fırça izleri
static func tut(pj, c: Node3D, x: Node3D) -> float:
	var gm = Eyes.genjutsu_land(c, x, true)
	if gm > 0.0:
		if x == Game.player and Game.world:
			Game.world.env.flash_tint(Color(0.35, 0.1, 0.4, 0.22), 1.2)
		var kx := [x]
		var bs = ClanJutsu.body_scale(x)
		for q in 2:
			I.serit(pj, 0.9, 0.055 * bs, PAL, func(u: float) -> Array:
				var e = VFX.canli(kx)
				if e == null:
					return []
				var o = []
				var bas_: Vector3 = I.kemik(e, "Head", 0.9) + UP * 0.10 * bs
				for i in 12:
					var a = q * PI + u * 5.0 + i * 0.13
					o.append(bas_ + Vector3(cos(a), 0.12 * sin(a * 2.0 + q), sin(a)) * 0.30 * bs)
				return o, {"mod": 1.0, "sa": func(u: float, _s): return smoothstep(0.0, 0.15, u) * (1.0 - smoothstep(0.7, 1.0, u))})
	return gm


static func leke0(pj, p: Vector3, r: float, dur: float, pal := MUR) -> void:   # hacimden önceki düz mürekkep lekesi
	I.leke(pj, p, r, pal, 0.10, dur, 0.4)


## Ortak akış: boya → tutarsa fn(cc, x, gm)
static func akis(pj, c: Node3D, t: Node3D, id: String, menzil: float, sn: float, motif: int, vur: Color, bekle: float, fn: Callable, dur := 1.0) -> void:
	var tt = pj.tg(c, t, menzil)
	pj.busy(c, sn)
	pj._face(c, tt)
	boya(pj, c, motif, vur, dur)
	ses(c.global_position)
	if tt == null:
		return
	var cw = weakref(c)
	var tw = weakref(tt)
	pj.after(bekle, func():
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		var gm = tut(pj, cc, x)
		if gm > 0.0:
			fn.call(cc, x, gm, cw, tw))


# ================================================================== 196 Raiga
static func _kirik(a: Vector3, b: Vector3, n: int, gen: float, th: float) -> Array:
	var d = (b - a)
	var x = d.cross(Vector3(0.3, 0.1, 0.9)).normalized()
	var z = d.cross(x).normalized()
	var K = [a]
	for i in range(1, n):
		var s = float(i) / n
		K.append(a.lerp(b, s) + (x * sin(i * 2.4 + th) + z * cos(i * 3.1 + th)) * gen * (1.0 if i % 2 == 0 else -0.9))
	K.append(b)
	var o = []
	for i in K.size() - 1:
		for q in 5:
			o.append((K[i] as Vector3).lerp(K[i + 1], q / 5.0))
	o.append(b)
	return o


static func _cizgi(pj, P: Array, sn_ac: float, kal: float, sn_kp: float, en: float, pal: Array, mod := 1.0) -> void:
	var T = sn_ac + kal + sn_kp
	I.serit(pj, T, en, pal, func(u: float) -> Array:
		var m = int(P.size() * clampf(u * T / sn_ac, 0.0, 1.0))
		return P.slice(0, m) if m > 1 else [], {"mod": mod, "incel": 0.5, "sa": func(u: float, _s): return 1.0 - smoothstep(sn_ac + kal, T, u * T)})


static func kurama_genjutsu_raiga(pj, c: Node3D, t: Node3D) -> void:
	var id = "kurama_genjutsu_raiga"
	var f0: Vector3 = c.face_dir()
	akis(pj, c, t, id, 24.0, 0.9, 0, Color("FFE79A"), 0.4, func(_cc, x, gm, cw, tw):
		var sky: Vector3 = x.global_position + UP * 9.0
		# fırçanın kırık çizgisi resimden göğe büyür
		var a0 = _cc.global_position + _duz(x.global_position - _cc.global_position) * 0.95 + UP * 1.9
		_cizgi(pj, _kirik(a0, sky, 7, 0.55, 1.0), 0.16, 0.25, 0.3, 0.34, [PAL[0], PAL[1], PAL[2]])
		_cizgi(pj, _kirik(sky + Vector3(-2.2, 0.2, 0.4), sky + Vector3(2.0, 0.0, -0.5), 6, 0.35, 2.0), 0.20, 0.45, 0.3, 0.75, MUR)
		_cizgi(pj, _kirik(sky + Vector3(1.6, 0.5, 1.2), sky + Vector3(-1.4, 0.4, -1.3), 5, 0.3, 4.0), 0.20, 0.45, 0.3, 0.55, [PAL[0], PAL[1], PAL[2]])
		for k in 3:
			pj.after(k * 0.14, func():
				var c2 = cw.get_ref()
				var x2 = tw.get_ref()
				if c2 == null or x2 == null or not pj.live(x2):
					return
				var p: Vector3 = x2.global_position + UP * 1.0
				var g = pj.gp(p)
				var ust = sky + Vector3(randf_range(-1.2, 1.2), -0.2, randf_range(-1.2, 1.2))
				var son = k == 2
				var P = _kirik(ust, g, 7, 0.95 - 0.1 * k, k * 2.0 + 0.7)
				_cizgi(pj, P, 0.05, 0.10 if son else 0.05, 0.22, 0.62 if son else 0.28, MUR)   # koyu kuru fırça gölgesi
				_cizgi(pj, P, 0.05, 0.12 if son else 0.05, 0.16, 0.34 if son else 0.15, SIM, 0.0)
				for q in 2 + k:
					var i = 6 + q * 6
					if i < P.size():
						_cizgi(pj, _kirik(P[i], (P[i] as Vector3) + Vector3(randf_range(-1.3, 1.3), -1.1, randf_range(-1.3, 1.3)), 3, 0.18, q), 0.05, 0.04, 0.14, 0.10, SIM, 0.0)
				I.leke(pj, g, 0.7 + k * 0.28, MUR, 0.05, 1.5, 0.5)
				I.sac(pj, I.kiymik_mesh(), SIM, g + UP * 0.2, 6 + k * 3, 5.0, 0.45, 0.07, {"dus": 9.0, "yon": UP * 0.6})
				Sfx.play("thunder", p, 1.0 + k * 0.1)
				x2.take_hit(pj.inf(c2, id, 1.25 * gm, {"knock": 2.0, "kind": "heavy", "element": "raiton", "stun": 0.6, "pierce_guard": true, "hitstop": 0.06}))))


# ================================================================== 197 Enga
static func _kiris(st: SurfaceTool, a: Vector3, b: Vector3, w: float, h: float, n: Vector3, ton: float) -> void:   # köşeli kiriş, bir ucu hafif kalın
	var y = (b - a).normalized()
	var x = n.cross(y).normalized()
	var z = x.cross(y)
	var P = []
	for q in 2:
		var o = a if q == 0 else b
		var s = 1.0 + (0.18 if q == 0 else -0.12)
		for k in [[-1, -1], [1, -1], [1, 1], [-1, 1]]:
			P.append(o + x * k[0] * w * 0.5 * s + z * k[1] * h * 0.5 * s)
	var yuz = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [0, 3, 2, 1], [4, 5, 6, 7]]
	for f in yuz:
		var nr = ((P[f[1]] as Vector3) - P[f[0]]).cross((P[f[3]] as Vector3) - P[f[0]]).normalized()
		for i in [0, 1, 2, 0, 2, 3]:
			st.set_normal(nr)
			st.set_color(Color(ton, 0, 0, 1))
			st.set_uv(Vector2.ZERO)
			st.set_custom(0, Color(0, 0, 0))
			st.add_vertex(P[f[i]])


static func _st() -> SurfaceTool:
	var st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_custom_format(0, SurfaceTool.CUSTOM_RGB_FLOAT)
	return st


static func _duvar(no: int) -> ArrayMesh:   # tabandan menteşeli duvar iskeleti (z=0 düzlemi), penceresi boş
	return I.cached("krm_duvar_%d" % no, func():
		var st = _st()
		var W = 1.45
		var H = 2.35
		var e = [0.10, -0.08, 0.06, -0.12][no]   # yanlış perspektif: dikmeler hafif yatık
		var N = Vector3.BACK
		_kiris(st, Vector3(-W, 0, 0), Vector3(-W + e, H, 0), 0.20, 0.20, N, 0.3)
		_kiris(st, Vector3(W, 0, 0), Vector3(W + e, H - 0.08, 0), 0.20, 0.20, N, 0.2)
		_kiris(st, Vector3(-W - 0.15, 0.10, 0), Vector3(W + 0.15, 0.06, 0), 0.16, 0.16, N, 0.0)
		_kiris(st, Vector3(-W - 0.25 + e, H, 0), Vector3(W + 0.25 + e, H - 0.08, 0), 0.20, 0.18, N, 0.5)
		if no != 0:   # pencere
			_kiris(st, Vector3(-0.62, 0.85, 0.03), Vector3(0.62, 0.82, 0.03), 0.12, 0.16, N, 0.6)
			_kiris(st, Vector3(-0.60, 1.80, 0.03), Vector3(0.60, 1.84, 0.03), 0.12, 0.14, N, 0.6)
			_kiris(st, Vector3(-0.58, 0.8, 0.03), Vector3(-0.60, 1.86, 0.03), 0.11, 0.14, N, 0.5)
			_kiris(st, Vector3(0.58, 0.8, 0.03), Vector3(0.57, 1.86, 0.03), 0.11, 0.14, N, 0.5)
			_kiris(st, Vector3(0.0, 0.85, 0.0), Vector3(0.02, 1.8, 0.0), 0.06, 0.06, N, 0.3)
			_kiris(st, Vector3(-W + 0.1, 0.1, -0.02), Vector3(-0.62, 0.85, -0.02), 0.10, 0.08, N, 0.1)
			_kiris(st, Vector3(W - 0.1, 0.1, -0.02), Vector3(0.62, 0.85, -0.02), 0.10, 0.08, N, 0.1)
		else:   # kapı boşluğu
			_kiris(st, Vector3(-0.50, 0.0, 0.03), Vector3(-0.47, 1.85, 0.03), 0.13, 0.14, N, 0.5)
			_kiris(st, Vector3(0.52, 0.0, 0.03), Vector3(0.50, 1.88, 0.03), 0.13, 0.14, N, 0.5)
			_kiris(st, Vector3(-0.62, 1.86, 0.03), Vector3(0.66, 1.90, 0.03), 0.13, 0.16, N, 0.6)
		return st.commit())


static func _cati() -> ArrayMesh:
	return I.cached("krm_cati", func():
		var st = _st()
		for z in [-1.45, -0.5, 0.45, 1.45]:
			_kiris(st, Vector3(-1.75, 0.0, z), Vector3(0.05, 1.25, z * 0.96), 0.15, 0.13, Vector3.BACK, 0.4)
			_kiris(st, Vector3(1.75, -0.06, z), Vector3(-0.05, 1.25, z * 0.96), 0.15, 0.13, Vector3.BACK, 0.2)
		_kiris(st, Vector3(0, 1.22, -1.75), Vector3(0.06, 1.30, 1.75), 0.18, 0.16, UP, 0.7)
		_kiris(st, Vector3(-0.95, 0.60, -1.6), Vector3(-0.92, 0.62, 1.6), 0.12, 0.10, UP, 0.3)
		_kiris(st, Vector3(0.95, 0.58, -1.6), Vector3(0.92, 0.60, 1.6), 0.12, 0.10, UP, 0.3)
		return st.commit())


static func _alev() -> ArrayMesh:   # tabanı tok, ucu S kıvrımlı tek alev dili
	return I.cached("krm_alev", func(): return I.boru([Vector3(0, 0, 0), Vector3(0.03, 0.14, 0), Vector3(0.07, 0.36, 0.02), Vector3(-0.02, 0.64, 0.0), Vector3(-0.09, 0.84, 0), Vector3(0.0, 1.05, 0)], [0.05, 0.19, 0.18, 0.10, 0.045, 0.002], 8))


static func kurama_genjutsu_enga(pj, c: Node3D, t: Node3D) -> void:
	var id = "kurama_genjutsu_enga"
	akis(pj, c, t, id, 20.0, 0.9, 1, Color("F08A3C"), 0.4, func(cc, x, gm, cw, tw):
		var at: Vector3 = pj.gp(x.global_position)
		var f = _duz(at - cc.global_position)
		var hold = 2.6 * gm
		leke0(pj, at, 2.7, hold)
		var root = Node3D.new()
		I.koy(pj, root, at)
		root.global_basis = Basis(f.cross(UP), UP, -f)   # kapı atana bakar
		var bm = _m(BOYA_SH, "boya", [Color("2E1D30"), Color("8E5560"), Color("E9B79A")], {"boy_": 3.8})
		var S = []
		for q in 4:   # kirişler lekeden ayağa kalkar
			var d = Node3D.new()
			root.add_child(d)
			d.rotation.y = q * PI * 0.5
			d.position = Basis(UP, q * PI * 0.5) * Vector3(0, 0, 1.55)
			var n = I.mi(_duvar(q), bm)
			d.add_child(n)
			n.rotation.x = PI * 0.49
			var w = n.create_tween()
			w.tween_interval(0.05 + q * 0.05)
			w.tween_property(n, "rotation:x", 0.05, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			I.git(n, "kor", 0.0, 0.35, 0.5, 0.4)
			I.git(n, "aks", 0.0, 1.0, 0.45, hold - 0.1)
			S.append(n)
		var ct = I.mi(_cati(), bm)
		root.add_child(ct)
		ct.position.y = 3.6
		ct.set_instance_shader_parameter("bas", 0.0)
		I.git(ct, "bas", 0.0, 1.0, 0.18, 0.25)
		var w2 = ct.create_tween()
		w2.tween_interval(0.25)
		w2.tween_property(ct, "position:y", 2.36, 0.16).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		I.git(ct, "aks", 0.0, 1.0, 0.45, hold - 0.1)
		I.sil(root, hold + 0.5)
		pj.after(0.42, func():
			Sfx.play("th_wood", at, 0.8)
			Sfx.play("fire", at, 0.9))
		# alev pencere kenarlarından dışarı ve yukarı yalar
		var B = root.global_transform
		var L = []
		for q in 4:
			var r = Basis(UP, q * PI * 0.5)
			for i in 9:
				var u = i / 8.0
				var p = Vector3(-0.55 + 1.1 * u, 1.80, 0.10) if i % 2 == 0 else Vector3(0.57 * (1.0 if i % 4 == 1 else -1.0), 0.95 + 0.8 * u, 0.10)
				if q == 0:
					p = Vector3(-0.5 + u, 1.86, 0.10)
				L.append([B * (r * (p + Vector3(0, 0, 1.55))), (B.basis * (r * Vector3.BACK)).normalized(), randf(), randf_range(0.7, 1.25)])
		for i in 10:
			L.append([B * Vector3(randf_range(-0.9, 0.9), 3.1 + randf() * 0.5, randf_range(-1.4, 1.4)), Vector3(randf_range(-0.3, 0.3), 0, randf_range(-0.3, 0.3)), randf(), randf_range(0.8, 1.4)])
		I.suru(pj, _alev(), ATS, L.size(), hold + 0.2, func(i: int, u: float) -> Array:
			var q = L[i]
			var el = u * (hold + 0.2)
			var g = fposmod(el * 1.9 + q[2], 1.0)
			var bo = q[3] * smoothstep(0.0, 0.35, g) * (1.0 - smoothstep(0.55, 1.0, g)) * smoothstep(0.42, 0.75, el) * (1.0 - smoothstep(hold - 0.2, hold + 0.1, el))
			var y = (UP + (q[1] as Vector3) * (0.75 - 0.55 * g) + Vector3(sin(el * 7.0 + i), 0, cos(el * 6.0 + i)) * 0.12).normalized()
			return [Transform3D(J._yon(y, q[1]) * Basis.from_scale(Vector3(0.8 * (1.0 - 0.5 * g), 1.05, 0.8 * (1.0 - 0.5 * g)) * maxf(0.001, bo)), (q[0] as Vector3) + UP * g * 0.35 + (q[1] as Vector3) * g * 0.12), 0.95 - g * 0.75, 1.0])
		pj.st(x, "bind", hold)
		Combat.popup_text(at + UP * 3.2, "Yanan evde!", Color(1.0, 0.5, 0.2))
		pj.every(hold, 0.2, func(i, _k):
			var c2 = cw.get_ref()
			var x2 = tw.get_ref()
			if c2 == null or x2 == null or not pj.live(x2) or i % 2 == 1:
				return
			x2.take_hit(pj.inf(c2, id, 0.7 * gm, {"knock": 0.0, "kind": "light", "element": "katon", "burn": 1.5, "pierce_guard": true, "hitstop": 0.0}))))


# ================================================================== 198 Dangai
static func _dudak(tohum: int) -> ArrayMesh:   # yarığın bir kenarı: +X dışa; iç yüzü dik kaya
	return I.cached("krm_dudak_%d" % tohum, func():
		var rn = RandomNumberGenerator.new()
		rn.seed = 11 + tohum
		var st = _st()
		var P = []
		for i in 15:
			var z = lerpf(-2.6, 2.6, i / 14.0)
			var s = pow(clampf(1.0 - pow(absf(z) / 2.6, 2.0), 0.0, 1.0), 0.6)
			var w = (0.95 + 0.175 * sin(z * 3.1)) * s
			var h = (0.16 + 0.30 * rn.randf()) * (0.35 + 0.65 * s)
			P.append([Vector3(w - 0.03, -0.25, z), Vector3(w + rn.randf_range(-0.02, 0.05), h, z + rn.randf_range(-0.08, 0.08)), Vector3(w + 0.22 + rn.randf() * 0.12, h * 0.75, z), Vector3(w + 0.55 + rn.randf() * 0.25, -0.10, z)])
		for i in 14:
			for k in 3:
				var a: Vector3 = P[i][k]
				var b: Vector3 = P[i + 1][k]
				var d: Vector3 = P[i][k + 1]
				var e: Vector3 = P[i + 1][k + 1]
				for u in [[a, d, b], [b, d, e]]:
					var n = ((u[1] as Vector3) - u[0]).cross((u[2] as Vector3) - u[0]).normalized()
					if n.y < 0.0 and k > 0:
						n = -n
					var tn = rn.randf_range(-0.2, 0.5) if k > 0 else 0.0
					for v in u:
						st.set_normal(n)
						st.set_color(Color(tn, 0, 0, 1))
						st.set_uv(Vector2.ZERO)
						st.set_custom(0, Color(0, 0, 0))
						st.add_vertex(v)
		return st.commit())


static func kurama_genjutsu_dangai(pj, c: Node3D, t: Node3D) -> void:
	var id = "kurama_genjutsu_dangai"
	akis(pj, c, t, id, 20.0, 0.9, 2, Color("F7D6B8"), 0.4, func(cc, x, gm, cw, tw):
		var at: Vector3 = pj.gp(x.global_position)
		var f = _duz(at - cc.global_position)
		var DUR = 1.7
		leke0(pj, at, 1.2, 0.3)
		var yn = atan2(f.z, f.x) + 0.35   # yarık atanın bakışına neredeyse dik açılır
		var n = I.mi(LazyFx.g("HyugaV2").yer_mesh(pj, at, 3.0, 0.0, 0.07), _m(UCURUM_SH, "ucurum", TAS))
		I.koy(pj, n, at)
		n.set_instance_shader_parameter("yon", yn)
		var kn := [n]
		n.set_instance_shader_parameter("ac", 0.0)
		var D = []
		for q in 2:
			var d = I.mi(_dudak(q), _m(BOYA_SH, "boya", TAS, {"boy_": 3.0, "siki": 1.6}))
			I.koy(pj, d, at)
			D.append(d)
		var ayir = func(k: float):
			var z = VFX.canli(kn)
			if z == null:
				return
			z.set_instance_shader_parameter("ac", k)
			for q in 2:
				if is_instance_valid(D[q]):
					var b = Basis(UP, -yn + PI * q)
					D[q].global_basis = b * Basis.from_scale(Vector3(maxf(0.05, k), 0.25 + 0.75 * minf(1.0, k * 1.5), 1.0))
		ayir.call(0.02)
		var w = n.create_tween()
		w.tween_method(ayir, 0.02, 1.0, 0.30).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		w.tween_interval(DUR - 0.75)
		w.tween_method(ayir, 1.0, 0.02, 0.35).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		I.sil(n, DUR)
		for q in D:
			I.sil(q, DUR)
		I.sac(pj, I.kiymik_mesh(), TAS, at + UP * 0.3, 12, 3.5, 0.7, 0.13, {"dus": 12.0, "yon": UP * 0.4, "r": 0.6})
		Sfx.play("earth", at, 0.7)
		YerIzi.ekle(at, 2.0, YerIzi.YARIK, DUR - 0.3)
		var bs = ClanJutsu.body_scale(x)
		for q in 7:   # düşüş çizgileri yukarı kayar
			var a = q * 0.9
			var o = at + Vector3(cos(a), 0, sin(a)) * (0.55 + 0.1 * (q % 3)) * bs
			I.serit(pj, 0.5, 0.035, [TAS[0], TAS[1], PAL[2]], func(u: float) -> Array:
				var y0 = -0.4 + 3.2 * fposmod(u * 1.8 + q * 0.31, 1.0)
				return [o + UP * y0, o + UP * (y0 + 0.35), o + UP * (y0 + 0.8)], {"mod": 1.0})
		pj.st(x, "bind", 1.4)
		Combat.popup_text(at + UP * 3.0, "Uçurumdan düşüyor!", Color(0.6, 0.65, 0.9))
		if x.get("model"):   # beden düşer gibi yere çöker (yalnız görüntü: genjutsu)
			var mm = x.model
			var t2 = mm.create_tween()
			t2.tween_property(mm, "position:y", mm.position.y - 1.2, 0.5).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
			t2.tween_property(mm, "position:y", mm.position.y, 0.25)
		pj.after(0.55, func():
			var c2 = cw.get_ref()
			var x2 = tw.get_ref()
			if c2 == null or x2 == null or not pj.live(x2):
				return
			pj.shake(0.6)
			Sfx.play("boom", x2.global_position, 0.8)
			var g = pj.gp(x2.global_position)
			for q in 6:
				var a = q * TAU / 6.0
				Y._toz(pj, g + UP * 0.2, 1.0, 0.7, Vector3(cos(a), 0.25, sin(a)) * 1.8, TAS, 0.6)
			I.sac(pj, I.kiymik_mesh(), TAS, g + UP * 0.2, 14, 6.0, 0.8, 0.15, {"dus": 13.0, "yon": UP * 0.7})
			x2.take_hit(pj.inf(c2, id, 2.6 * gm, {"knock": 0.0, "kind": "heavy", "stun": 1.4, "pierce_guard": true, "hitstop": 0.12}))))


# ================================================================== 199 Ido
static func _ido_beden() -> ArrayMesh:   # sırt gölgesinden doğrulan kambur gövde; -Z ileri
	return I.cached("krm_ido", func():
		var st = _st()
		KR._tup(st, [Vector3(0, -0.1, 1.15), Vector3(0, 0.5, 1.35), Vector3(0, 1.2, 1.50), Vector3(0, 1.95, 1.35), Vector3(0, 2.55, 0.95), Vector3(0, 2.90, 0.45), Vector3(0, 2.98, 0.05)], [0.95, 0.62, 0.66, 0.84, 0.80, 0.46, 0.25], 22, 0.0, 0.4)
		return st.commit())


static func _ido_kol() -> ArrayMesh:   # omuz kökünde; -Z ileri, uzun parmaklar
	return I.cached("krm_ido_kol", func():
		var st = _st()
		KR._tup(st, [Vector3(0, 0, 0), Vector3(0.45, 0.02, 0.05), Vector3(0.85, -0.35, 0.05), Vector3(0.95, -0.80, -0.35), Vector3(0.80, -1.10, -0.95), Vector3(0.70, -1.18, -1.20)], [0.34, 0.27, 0.19, 0.15, 0.12, 0.17], 12, 0.2, 0.7)
		for i in 4:
			var a = (i - 1.5) * 0.30
			var k = Vector3(0.70 + (i - 1.5) * 0.09, -1.18, -1.25)
			var d = Vector3(sin(a), 0.05, -cos(a))
			KR._tup(st, [k, k + d * 0.28 + UP * 0.10, k + d * 0.52 + UP * 0.02, k + d * 0.72 - UP * 0.24], [0.065, 0.055, 0.040, 0.003], 7, 0.6, 1.0)
		return st.commit())


static func _ido_yuz() -> ArrayMesh:   # -Z yüzlü ince uzun maske
	return I.cached("krm_ido_yuz", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var A = 28
		var R = 18
		for j in R + 1:
			var v = PI * j / R
			var y = cos(v)
			for i in A + 1:
				var a = TAU * i / A
				var r = sin(v)
				var dar = 1.0 - 0.45 * smoothstep(0.1, -1.0, y)   # çeneye incelir
				var z = -cos(a) * r
				st.set_uv(Vector2(float(i) / A, float(j) / R))
				st.add_vertex(Vector3(sin(a) * r * 0.40 * dar, y * 0.56, z * (0.24 if z < 0.0 else 0.12)))
		for j in R:
			for i in A:
				var a = j * (A + 1) + i
				for q in [a, a + 1, a + A + 1, a + 1, a + A + 2, a + A + 1]:
					st.add_index(q)
		st.generate_normals()
		return st.commit())


static func kurama_ido(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 1.4)
	var id = "kurama_ido"
	var cw = weakref(c)
	pj._yama_seal(c)
	var bas_ = {"RightUpperArm": Vector3(-0.35, -0.75, 0.55), "RightLowerArm": Vector3(0.45, 0.80, 0.40), "LeftUpperArm": Vector3(0.35, -0.75, 0.55), "LeftLowerArm": Vector3(-0.45, 0.80, 0.40)}
	pj.after(0.6, func():   # başını tutar, içindeki doğrulur
		var cc = cw.get_ref()
		if cc != null and pj.live(cc):
			J.poz(pj, cc, 0.8, 0.3, [J.K(0.0, 0.1, 0, 5, J.G_R, J.G_L, LG.FIGHT), J.K(0.2, 0.5, 0, 34, bas_, {}, LG.LOW), J.K(0.5, 0.5, 0, 28, bas_, {}, LG.LOW), J.K(0.8, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)]))
	const DUR := 4.2
	var root = Node3D.new()
	I.koy(pj, root, c.global_position)
	root.rotation.y = c.facing
	var im = _m(IDO_SH, "ido", PAL)
	var govde = I.mi(_ido_beden(), im)
	root.add_child(govde)
	var kol = []
	for q in 2:
		var k = I.mi(_ido_kol(), im)
		root.add_child(k)
		k.position = Vector3(0.62 * (1 - 2 * q), 2.45, 0.85)
		k.scale = Vector3(1.0 - 2.0 * q, 1, 1)
		kol.append(k)
	im = null
	var bas0 = Node3D.new()
	root.add_child(bas0)
	bas0.position = Vector3(0, 3.02, -0.15)
	var yz = I.mi(_ido_yuz(), _m(MASKE_SH, "maske", PAL))
	bas0.add_child(yz)
	bas0.scale = Vector3.ONE * 1.25
	for n in [govde, kol[0], kol[1]]:
		n.set_instance_shader_parameter("bas", 0.0)
		I.git(n, "bas", -0.1, 1.2, 0.55, 0.05)
		I.git(n, "aks", 0.0, 1.0, 0.5, DUR - 0.5)
	I.git(yz, "aks", 1.0, 0.0, 0.30, 0.42)
	yz.set_instance_shader_parameter("aks", 1.0)
	I.git(yz, "aks", 0.0, 1.0, 0.5, DUR - 0.5)
	# saç: maskenin arkasından dalgalanan mürekkep şeritleri
	var kr := [root]
	var kb := [bas0]
	for q in 9:
		var a = (q - 4) * 0.34
		I.serit(pj, DUR - 0.2, 0.26, [Color("0E0814"), PAL[0], PAL[1]], func(u: float) -> Array:
			var b = VFX.canli(kb)
			if b == null or not b.is_inside_tree():
				return []
			var el = u * (DUR - 0.2)
			var T = (b as Node3D).global_transform
			var L = 1.5 * smoothstep(0.35, 0.8, el) * (1.0 - smoothstep(DUR - 0.7, DUR - 0.2, el))
			if L < 0.05:
				return []
			var o = []
			for i in 11:
				var s = i / 10.0
				o.append(T * Vector3(sin(a) * (0.32 + 0.35 * s) + 0.10 * sin(el * 3.0 + s * 5.0 + q), cos(a) * 0.45 + 0.10 - 0.55 * s * s * L + 0.08 * sin(el * 2.3 + s * 4.0 + q * 2.0), 0.10 + s * L * 0.85))
			return o, {"mod": 1.0, "incel": 0.6})
	I.sil(root, DUR + 0.05)
	leke0(pj, pj.gp(c.global_position - c.face_dir() * 1.1), 1.5, DUR - 0.4)
	Sfx.play("roar", c.global_position, 0.6)
	Sfx.play("th_shadow", c.global_position, 0.7)
	if c == Game.player and Game.world:
		Game.world.env.flash_tint(Color(0.3, 0.05, 0.35, 0.25), 1.5)
	var hedef = {"t": null, "ac": 0.35}
	pj.every(DUR - 0.05, 1.0 / 60.0, func(i, _k):
		var r = VFX.canli(kr)
		var cc = cw.get_ref()
		if r == null or cc == null:
			return
		var el = i / 60.0
		r.global_position = cc.global_position
		r.rotation.y = lerp_angle(r.rotation.y, cc.facing, 0.10)   # gövde geriden gelir
		govde.position.y = 0.05 * sin(el * 2.1)
		var h = hedef["t"].get_ref() if hedef["t"] != null else null
		var b: Node3D = bas0
		if not is_instance_valid(b):
			return
		var ys: Basis   # bakış ana bedenden bağımsız döner
		if h != null and is_instance_valid(h):
			var v: Vector3 = h.global_position + UP * 1.2 - b.global_position
			ys = Basis.looking_at(v.normalized(), UP)
		else:
			ys = Basis(UP, r.rotation.y + 0.9 * sin(el * 1.7)) * Basis(Vector3.RIGHT, -0.35)
		var sm = b.global_basis.orthonormalized().slerp(ys, 0.14).orthonormalized()
		b.global_basis = sm * Basis(Vector3.BACK, 0.10 * sin(el * 2.6)) * Basis.from_scale(Vector3.ONE * 1.25)
		hedef["ac"] = lerpf(hedef["ac"], 0.35, 0.04)
		if is_instance_valid(yz):
			yz.set_instance_shader_parameter("ac", hedef["ac"])
			yz.set_instance_shader_parameter("bak", Vector3(0.6 * sin(el * 4.3), 0.4 * sin(el * 3.1), 0) if h == null else Vector3.ZERO)
		for q in 2:
			if is_instance_valid(kol[q]):
				kol[q].rotation = Vector3(0.12 * sin(el * 2.0 + q) + 1.0 * maxf(0.0, hedef["ac"] - 0.45), 0.0, 0.06 * sin(el * 1.7 + q * 2.0)))
	var hit_once = {}
	pj.every(3.6, 0.3, func(i, _k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		if i % 4 == 0 and "hp" in cc:   # bedel: Ido sahibinden de yer
			cc.hp = maxf(1.0, cc.hp - cc.max_hp * 0.015)
			var r = VFX.canli(kr)
			if r != null:
				I.serit(pj, 0.6, 0.09, [PAL[0], KZL[1], KZL[2]], func(u: float) -> Array:
					var c2 = cw.get_ref()
					if c2 == null:
						return []
					var a0: Vector3 = c2.global_position + UP * 1.2
					var b0: Vector3 = a0 - c2.face_dir() * 1.2 + UP * 0.6
					var o = []
					for s in 10:
						var k = clampf(u * 1.5 - 0.5 + s * 0.05, 0.0, 1.0)
						o.append(a0.lerp(b0, k) + UP * 0.25 * sin(k * PI))
					return o)
		for e in pj.enemies_near(cc, cc.global_position, 14.0):
			var key = e.get_instance_id()
			if hit_once.has(key):
				continue
			if Eyes.genjutsu_land(cc, e, true) <= 0.0:
				hit_once[key] = true
				continue
			hit_once[key] = true
			hedef["t"] = weakref(e)
			hedef["ac"] = 1.0
			pj.st(e, "fear", 2.0)
			pence(pj, e, _duz(e.global_position - cc.global_position))
			Sfx.play("th_flesh", e.global_position, 0.7)
			e.take_hit(pj.inf(cc, id, 1.8, {"knock": 6.0, "launch": 2.0, "kind": "heavy", "stun": 1.6, "pierce_guard": true, "hitstop": 0.08})))


static func pence(pj, e: Node3D, d: Vector3) -> void:   # mürekkep pençesi: yukarıdan inen dört geniş fırça izi
	var bs = ClanJutsu.body_scale(e)
	var x = d.cross(UP)
	var p: Vector3 = e.global_position + UP * 1.15 * bs - d * 0.30 * bs
	for q in 4:
		var o = (q - 1.5) * 0.24 * bs
		var P = []
		for i in 14:
			var s = i / 13.0
			P.append(p + x * (o + (0.5 - s) * 0.55 * bs) + UP * (0.85 - s * 1.7 + 0.05 * q) * bs - d * sin(s * PI) * 0.30 * bs)
		pj.after(q * 0.018, func(): _cizgi(pj, P, 0.07, 0.10, 0.22, 0.15 * bs, MUR if q % 2 == 0 else [PAL[0], PAL[0].lerp(PAL[1], 0.5), PAL[1]]))
	leke0(pj, pj.gp(e.global_position), 0.9 * bs, 1.2)


# ================================================================== 200 Ingen Shibari
static func _yaprak_uc() -> ArrayMesh:
	return I.cached("krm_kvr", func():   # sarmaşık ucu: içe kıvrılan sülük
		var P = []
		var R = []
		for i in 16:
			var s = i / 15.0
			var a = s * 7.5
			var r = 0.32 * (1.0 - 0.75 * s)
			P.append(Vector3(sin(a) * r, 0.32 - cos(a) * r, 0.03 * s))
			R.append(0.055 * (1.0 - 0.75 * s))
		return I.boru(P, R, 7))


static func kurama_ingen_shibari(pj, c: Node3D, t: Node3D) -> void:
	var id = "kurama_ingen_shibari"
	akis(pj, c, t, id, 20.0, 0.9, 3, Color("7FA860"), 0.4, func(cc, x, gm, _cw, _tw):
		var at: Vector3 = pj.gp(x.global_position)
		var bs = ClanJutsu.body_scale(x)
		var hold = 2.0 * gm
		var T = 0.4 + hold
		leke0(pj, at, 1.5 * bs, T, [YSL[0], YSL[1].lerp(YSL[0], 0.5), YSL[1]])
		Sfx.play("th_wood", at, 1.2)
		Sfx.play("th_leaves", at, 0.9)
		var root = Node3D.new()
		I.koy(pj, root, at)
		var m = _m(BOYA_SH, "boya", YSL, {"yol": 1.0, "siki": 2.0})
		var V = []
		for k in 5:   # tuvaldeki kıvrımlar hacim kazanıp bedene sarılır
			var P = []
			var R = []
			var a0 = k * TAU / 5.0
			var yn = 1.0 if k % 2 == 0 else -1.0
			for i in 34:
				var s = i / 33.0
				var a = a0 + yn * (s * 5.6)
				var r = lerpf(1.15, 0.30, smoothstep(0.0, 0.30, s)) * bs * (1.0 - 0.18 * s)
				var y = (0.04 + (0.12 + 1.45 * pow(s, 1.25)) * smoothstep(0.05, 0.35, s) + 0.06 * sin(s * 11.0 + k)) * bs
				P.append(Vector3(cos(a) * r, y, sin(a) * r))
				R.append((0.105 - 0.060 * s) * bs * (1.0 + 0.12 * sin(s * 30.0 + k)))
			var st = _st()
			KR._tup(st, P, R, 9, 0.0, 1.0)
			for q in 6:   # dikensi sürgünler
				var i = 6 + q * 4
				var d = ((P[i] as Vector3) * Vector3(1, 0, 1)).normalized()
				KR._tup(st, [P[i], (P[i] as Vector3) + d * 0.10 * bs + UP * 0.05 * bs, (P[i] as Vector3) + d * 0.13 * bs + UP * 0.16 * bs], [0.030 * bs, 0.022 * bs, 0.002], 5, i / 33.0, i / 33.0 + 0.06)
			var n = I.mi(st.commit(), m)
			root.add_child(n)
			n.set_instance_shader_parameter("bas", 0.0)
			I.git(n, "bas", 0.0, 1.15, 0.34, k * 0.05).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
			I.git(n, "aks", 0.0, 1.0, 0.45, T - 0.05)
			V.append(n)
			var u = I.mi(_yaprak_uc(), m)   # ucu dışa kıvrılan sülük
			root.add_child(u)
			var pe: Vector3 = P[33]
			u.transform = Transform3D(J._yon(UP + pe * Vector3(1.2, 0, 1.2) / bs, pe * Vector3(1, 0, 1)), pe)
			u.scale = Vector3.ONE * 0.01
			var w = u.create_tween()
			w.tween_interval(0.30 + k * 0.05)
			w.tween_property(u, "scale", Vector3.ONE * 0.75 * bs, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			I.git(u, "aks", 0.0, 1.0, 0.45, T - 0.05)
		# düğümler: kalın ilmekler bir anda sıkışır
		for q in 3:
			var g = I.mi(I.cached("krm_dugum", func():
				var P = []
				var R = []
				for i in 41:
					var a = i / 40.0 * TAU
					P.append(Vector3(sin(a) + 2.0 * sin(2.0 * a), cos(a) - 2.0 * cos(2.0 * a), -1.1 * sin(3.0 * a)) * 0.055)
					R.append(0.047)
				var s2 = _st()
				KR._tup(s2, P, R, 8, 0.0, 0.5)
				return s2.commit()), m)
			root.add_child(g)
			var a = atan2(cc.global_position.z - at.z, cc.global_position.x - at.x) + (q - 1) * 0.9
			g.position = Vector3(cos(a) * 0.30, 0.55 + q * 0.40, sin(a) * 0.30) * bs
			g.basis = Basis(UP, -a + PI * 0.5)
			g.scale = Vector3.ONE * 0.01
			var w = g.create_tween()
			w.tween_interval(0.26 + q * 0.05)
			w.tween_property(g, "scale", Vector3.ONE * 1.55 * bs, 0.10)
			w.tween_property(g, "scale", Vector3.ONE * 0.92 * bs, 0.09).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			I.git(g, "aks", 0.0, 1.0, 0.45, T - 0.05)
		var w3 = root.create_tween()   # sıkma: bütün sarım bir kademe daralır
		w3.tween_interval(0.42)
		w3.tween_property(root, "scale", Vector3(0.86, 1.0, 0.86), 0.10).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		I.sil(root, T + 0.42)
		pj.st(x, "bind", 2.2 * gm)
		x.take_hit(pj.inf(cc, id, 0.6 * gm, {"knock": 0.0, "kind": "heavy", "hitstop": 0.05, "sure": true})))


# ================================================================== 201 Akai Ame
static func kurama_akai_ame(pj, c: Node3D, t: Node3D) -> void:
	var id = "kurama_akai_ame"
	akis(pj, c, t, id, 22.0, 0.9, 4, Color("C8283C"), 0.4, func(_cc, x, gm, cw, tw):
		var DUR = 3.0 * gm
		var top = {"p": x.global_position}
		# gökte üst üste iki geniş ıslak boya sürüşü
		for q in 2:
			I.serit(pj, DUR + 0.3, 2.4 - q * 0.9, [KZL[0].darkened(0.3 * (1 - q)), KZL[0].lerp(KZL[1], 0.4 * q), KZL[1]], func(u: float) -> Array:
				var k = smoothstep(0.0, 0.10, u)
				if k < 0.03:
					return []
				var o = []
				for i in 19:
					var s = i / 18.0 * k * 2.0 - 1.0
					o.append((top["p"] as Vector3) + Vector3(s * 2.3, 5.9 + 0.35 * q + 0.22 * sin(s * 3.0 + q * 2.0), 0.5 * sin(s * 4.0 + q * 1.6) + (q - 0.5) * 0.6))
				return o, {"mod": 1.0, "incel": 0.3, "yer": true, "sa": func(u: float, _s): return 1.0 - smoothstep(0.88, 1.0, u)})
		var N = 40
		var D = []
		for i in N:
			D.append([randf_range(-1.7, 1.7), randf_range(-1.7, 1.7), randf(), randf_range(0.7, 1.2)])
		var T = DUR + 0.25
		I.suru(pj, I.cached("krm_yagmur", func(): return I.boru([Vector3(0, 0, 0), Vector3(0, 0.08, 0), Vector3(0.01, 0.35, 0), Vector3(-0.01, 0.75, 0), Vector3(0, 1.1, 0)], [0.012, 0.050, 0.034, 0.018, 0.002], 6)), KZL, N, T, func(i: int, u: float) -> Array:
			var q = D[i]
			var el = u * T
			var g = fposmod(el * 1.35 + q[2], 1.0)
			var y = 5.8 * (1.0 - g * g)   # damla önce fırçadan uzar, sonra düşer
			var uz = 0.35 + 1.1 * smoothstep(0.0, 0.35, g)
			var a = 1.0 if el > 0.2 * q[2] and el < DUR + 0.05 else 0.0
			return [Transform3D(Basis.from_scale(Vector3(1.0, uz, 1.0) * q[3] * maxf(0.001, a)), (top["p"] as Vector3) + Vector3(q[0], y, q[1])), 0.45 + 0.4 * sin(i * 3.0), 1.0])
		Sfx.play("th_ink", x.global_position, 0.9)
		pj.every(DUR, 0.06, func(i, _k):
			var c2 = cw.get_ref()
			var x2 = tw.get_ref()
			if c2 == null or x2 == null or not pj.live(x2):
				return
			top["p"] = x2.global_position
			if i % 2 == 0:   # yüzeye çarpınca boya gibi yayılır
				var p = pj.gp(x2.global_position + Vector3(randf_range(-1.6, 1.6), 0, randf_range(-1.6, 1.6)))
				I.leke(pj, p, randf_range(0.20, 0.42), KZL, 0.10, 1.4, 0.5)
				if i % 6 == 0:
					I.sac(pj, I.kiymik_mesh(), KZL, p + UP * 0.05, 4, 2.0, 0.3, 0.04, {"dus": 9.0, "yon": UP})
			if i % 5 == 2:   # bedenden süzülen damla
				var h: Vector3 = I.kemik(x2, ["Head", "LeftUpperArm", "RightUpperArm", "Chest"][(i / 5) % 4], 0.8) + Vector3(randf_range(-0.1, 0.1), 0.06, randf_range(-0.1, 0.1))
				I.sac(pj, I.kiymik_mesh(), KZL, h, 3, 1.3, 0.35, 0.045, {"dus": 7.0, "yon": UP * 0.5})
			if i % 8 == 0 and c2 != null and pj.live(c2):
				pj.st(x2, "slow", 0.6)
				x2.take_hit(pj.inf(c2, id, 0.22 * gm, {"knock": 0.0, "kind": "light", "burn": 1.0, "hitstop": 0.0, "sure": true}))))


# ================================================================== 202 Kagami Meikyū
static func kurama_kagami_meikyu(pj, c: Node3D, t: Node3D) -> void:
	var id = "kurama_kagami_meikyu"
	akis(pj, c, t, id, 20.0, 0.9, 5, Color("E9ECF4"), 0.4, func(cc, x, gm, cw, _tw):
		var at: Vector3 = pj.gp(x.global_position)
		var DUR = 3.5 * gm
		leke0(pj, at, 3.2, 0.5)
		var am = _m(AYNA_SH, "ayna", PAL)
		var yer = []
		for k in 4:
			var a = k * TAU / 4.0 + 0.4
			var p: Vector3 = pj.gp(at + Vector3(cos(a), 0, sin(a)) * 3.0)
			var ic = _duz(at - p)
			for q in 2:   # menteşeli iki panel: biri hedefe, öteki yana kırık
				var d = Node3D.new()
				I.koy(pj, d, p)
				var x0 = ic.cross(UP)
				var ac = -0.30 if q == 0 else 0.62
				d.global_position = p - x0 * 0.0
				d.global_basis = Basis(-x0, UP, ic) * Basis(UP, ac)
				var n = I.mi(_dort(), am)
				d.add_child(n)
				n.scale = Vector3(1.35 if q == 0 else 1.0, 2.55 - 0.25 * q, 1.0)
				n.position = Vector3((-0.675 if q == 0 else 0.5), 1.30 - 0.1 * q, 0.0)
				n.rotation.z = 0.035 * (1 - 2 * q)
				n.set_instance_shader_parameter("tohum", k * 1.7 + q)
				n.set_instance_shader_parameter("k", 0.0)
				I.git(n, "k", 0.0, 1.0, 0.24, 0.05 * k + 0.05 * q)
				I.git(n, "aks", 0.0, 1.0, 0.45, DUR - 0.4)
				I.sil(d, DUR + 0.08)
				if q == 0:
					yer.append(d.global_transform * Transform3D(Basis.IDENTITY, Vector3(-0.675, 0.12, 0.03)))
			if k % 2 == 0:   # iki aynada yansıma belirir: rakip ona saldırır (dördü birden çok güçlüydü)
				pj.decoy(cc, p + (at - p).normalized() * 0.6, DUR)
		# yansımalar: aynı hareket, her panelde bir kademe geriden
		var tar = []
		var gor = [null, null, null, null]
		pj.every(DUR - 0.45, 0.28, func(_i, _k):
			var c2 = cw.get_ref()
			if c2 == null or not pj.live(c2):
				return
			var a = I.kopya(pj, c2, PAL, {})
			a.visible = false
			a.set_meta("yaw", c2.facing)
			tar.push_front(a)
			for k in 4:
				if gor[k] != null and is_instance_valid(gor[k]):
					gor[k].queue_free()
				var b = tar[mini(k, tar.size() - 1)]
				var r = I.cogalt(pj, b, at, [Color("2C2440"), Color("7A5272"), Color("F0C8B4")], {"govde": 1.0, "kenar": 0.35, "boy": 1.8})
				var Y0: Transform3D = yer[k]
				# kopya dünya yönünde: önce kendi yönünü sıfırla, aynada öne baksın, derinliği düzleştir
				r.global_transform = Transform3D(Y0.basis * Basis.from_scale(Vector3(1, 1, 0.05)) * Basis(UP, PI - b.get_meta("yaw")), Y0.origin)
				I.kop(r, "taban", Y0.origin)
				gor[k] = r
			while tar.size() > 5:
				tar.pop_back().queue_free(), func():
			for r in gor + tar:
				if r != null and is_instance_valid(r):
					r.queue_free())
		Sfx.play("th_ice", at, 1.2)
		if x.has_method("lose_target"):
			x.lose_target(1.0)
		x.take_hit(pj.inf(cc, id, 0.4 * gm, {"knock": 0.0, "kind": "light", "hitstop": 0.0, "sure": true})))


# ================================================================== 203 Kokū Rakka
static func _kagit_dudak() -> ArrayMesh:   # deliğin kenarında dışa kıvrılan yırtık ince kâğıt (yarıçap 1)
	return I.cached("krm_kagit", func():
		var rn = RandomNumberGenerator.new()
		rn.seed = 4
		var st = _st()
		var A = 72
		var U = []
		for i in A:
			U.append(maxf(0.10, 0.20 + 0.16 * sin(i * 0.52) * sin(i * 0.21 + 1.0) + rn.randf_range(-0.04, 0.05)))
		for i in A:
			for j in 6:
				var q = []
				for z in [[i, j], [i + 1, j], [i, j + 1], [i + 1, j + 1]]:
					var a = TAU * z[0] / A
					var L: float = U[z[0] % A]
					var s = z[1] / 6.0
					var b = s * 2.5   # rulo açısı
					var r = 1.0 + L * 0.42 * sin(b) - 0.02
					var y = L * 0.62 * (1.0 - cos(b)) * 0.8 + 0.02
					q.append(Vector3(cos(a) * r, y, sin(a) * r))
				for u in [[0, 1, 2], [1, 3, 2]]:
					var n = ((q[u[1]] as Vector3) - q[u[0]]).cross((q[u[2]] as Vector3) - q[u[0]]).normalized()
					for v in u:
						st.set_normal(n)
						st.set_color(Color(0.35 + 0.1 * j, 0, 0, 1))
						st.set_uv(Vector2.ZERO)
						st.set_custom(0, Color(0, 0, 0))
						st.add_vertex(q[v])
		return st.commit())


static func kurama_koku_rakka(pj, c: Node3D, t: Node3D) -> void:
	var id = "kurama_koku_rakka"
	akis(pj, c, t, id, 20.0, 0.9, 6, Color("F7D6B8"), 0.4, func(_cc, x, gm, cw, tw):
		var at: Vector3 = pj.gp(x.global_position)
		var DUR = 1.4 * gm + 0.45
		var n = I.mi(LazyFx.g("HyugaV2").yer_mesh(pj, at, 2.6, 0.0, 0.07), _m(DELIK_SH, "delik", PAL))
		I.koy(pj, n, at)
		n.set_instance_shader_parameter("ac", 0.0)
		var d = I.mi(_kagit_dudak(), _m(BOYA_SH, "boya", [Color("A98A78"), Color("E7CDB0"), Color("FFF3DE")], {"boy_": 3.0, "siki": 2.0}))
		I.koy(pj, d, at + UP * 0.05)
		var kn := [n]
		var kd := [d]
		var don := [0.0]
		var ay = func(k: float):
			var a = VFX.canli(kn)
			var b = VFX.canli(kd)
			if a != null:
				a.set_instance_shader_parameter("ac", k)
			if b != null:
				b.scale = Vector3.ONE * maxf(0.02, k * 0.58 * 2.6)
		ay.call(0.02)
		var w = n.create_tween()
		w.tween_method(ay, 0.02, 1.0, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		w.tween_interval(maxf(0.05, DUR - 0.52))
		w.tween_method(ay, 1.0, 0.02, 0.22).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		d.create_tween().tween_property(d, "rotation:y", -1.6, DUR)
		I.sil(n, DUR)
		I.sil(d, DUR)
		YerIzi.ekle(at, 1.6, YerIzi.YARIK, DUR - 0.2)
		Sfx.play("th_ink", at, 0.6)
		var bs = ClanJutsu.body_scale(x)
		# zeminden kopan boya pulları dönerek deliğe iner
		var N = 22
		I.suru(pj, I.kiymik_mesh(), PAL, N, DUR, func(i: int, u: float) -> Array:
			var g = fposmod(u * 1.7 + i / float(N), 1.0)
			var a = i * 2.4 - g * 4.5
			var r = lerpf(2.5, 0.5, g)
			var y = 0.12 + 0.35 * sin(g * PI) - 0.5 * smoothstep(0.8, 1.0, g)
			return [Transform3D(Basis.from_euler(Vector3(g * 9.0 + i, a, g * 7.0)) * Basis.from_scale(Vector3(0.10, 0.02, 0.07) * (1.3 - g) * 2.2), at + Vector3(cos(a) * r, y, sin(a) * r)), fposmod(i * 0.37, 1.0), smoothstep(0.0, 0.15, g) * (1.0 - smoothstep(0.85, 1.0, g)) * (1.0 - smoothstep(0.88, 1.0, u))])
		for q in 9:   # düşüyormuş gibi yukarı akan ince fırça çizgileri
			var a = q * 0.7
			var o = at + Vector3(cos(a), 0, sin(a)) * (0.5 + 0.14 * (q % 3)) * bs
			I.serit(pj, 1.4 * gm, 0.030, [PAL[0], PAL[1], PAL[2]], func(u: float) -> Array:
				var y0 = -0.3 + 3.0 * fposmod(u * 4.0 * gm + q * 0.37, 1.0)
				return [o + UP * y0, o + UP * (y0 + 0.4), o + UP * (y0 + 0.9)], {"mod": 1.0})
		pj.st(x, "bind", 1.4 * gm)
		pj.after(1.4 * gm, func():
			var c2 = cw.get_ref()
			var x2 = tw.get_ref()
			if c2 == null or x2 == null or not pj.live(c2) or not pj.live(x2):
				return
			var g = pj.gp(x2.global_position)
			leke0(pj, g, 1.5, 1.2)
			I.sac(pj, I.kiymik_mesh(), PAL, g + UP * 0.2, 16, 5.0, 0.7, 0.12, {"dus": 9.0, "yon": UP * 0.7})
			Sfx.play("boom", x2.global_position, 0.7)
			Sfx.play("th_paper", x2.global_position, 0.7)
			pj.shake(0.3)
			x2.take_hit(pj.inf(c2, id, 1.6 * gm, {"knock": 0.0, "launch": -3.0, "kind": "heavy", "stun": 0.8, "hitstop": 0.12, "sure": true}))))


# ================================================================== 204 Hakuchūmu
static func kurama_hakuchumu(pj, c: Node3D, t: Node3D) -> void:
	var id = "kurama_hakuchumu"
	akis(pj, c, t, id, 14.0, 1.3, 7, Color("F7D6B8"), 0.35, func(cc, x, gm, cw, tw):
		pj.st(x, "bind", 1.2)
		var f = _duz(x.global_position - cc.global_position)
		var sag = f.cross(UP)
		var bs = ClanJutsu.body_scale(x)
		# beden tek düzlemli fırça lekelerine döner, hareket yarıda donar
		var m = ShaderMaterial.new()
		m.shader = I.cached("krm_don_sh", func():
			var s = Shader.new()
			s.code = Game.sh(DON_SH)
			return s)
		for i in 3:
			m.set_shader_parameter("c%d" % i, PAL[i])
		m.set_shader_parameter("mrk", x.global_position)
		m.set_shader_parameter("sag", sag)
		var sok = Y._kat(x, m)
		x.create_tween().tween_method(func(v: float): m.set_shader_parameter("k", v), 0.0, 1.0, 0.14)
		var md = x.get("model")
		var kmd := [md]
		var eski = md.process_mode if md != null else 0
		if md != null:
			md.process_mode = Node.PROCESS_MODE_DISABLED
		var coz = func():
			sok.call()
			var q = VFX.canli(kmd)
			if q != null:
				q.process_mode = eski
		var bitti := [false]
		pj.after(1.35, func():
			if not bitti[0]:
				bitti[0] = true
				coz.call())
		# arkasında aynı resmin ıslak kenarlı zemini
		var n = I.mi(_dort(), _m(TUVAL_SH, "tuval", PAL, {"motif": 8, "vurgu": Color("E7746A")}))
		I.koy(pj, n, x.global_position + f * 0.55 * bs + UP * 1.25 * bs)
		n.global_basis = Basis(sag, UP, -f) * Basis.from_scale(Vector3(3.0, 2.6, 1.0) * bs)
		n.set_instance_shader_parameter("tohum", 3.0)
		I.git(n, "k", 0.0, 1.0, 0.16)
		var kn := [n]
		I.sil(n, 1.6)
		for k in 3:
			pj.after(0.15 + k * 0.32, func():
				var c2 = cw.get_ref()
				var x2 = tw.get_ref()
				if c2 == null or x2 == null or not pj.live(c2) or not pj.live(x2):
					return
				var v: Vector3 = x2.global_position - c2.global_position
				v.y = 0
				if v.length() > 1.6:   # dibine
					c2.global_position = pj.gp(x2.global_position - v.normalized() * 1.2)
				pj._face(c2, x2)
				pj.anim(c2, ["jab", "hook", "cross"][k], 2.4)
				m.set_shader_parameter("cat", (k + 1) / 3.0)   # resim çatlar
				var d = _duz(v)
				var hp: Vector3 = x2.global_position + UP * 1.2 * bs - d * 0.2
				LazyFx.g("IntonV2").ciz(pj, hp - sag * 0.45 + UP * (0.25 - 0.2 * k), hp + sag * 0.45 - UP * (0.2 - 0.2 * k), 0.16, 0.10, PAL, 0.1)
				I.sac(pj, I.kiymik_mesh(), PAL, hp, 5 + k * 3, 3.6, 0.5, 0.09, {"dus": 9.0, "yon": -d * 0.6 + UP * 0.3})
				Sfx.play("punch", x2.global_position, 1.0 + k * 0.1)
				Sfx.play("th_paper", x2.global_position, 1.2, 0.6)
				if k == 2 and not bitti[0]:   # resim dağılır: tuval ve lekeler savrulur, boya akar
					bitti[0] = true
					coz.call()
					var z = VFX.canli(kn)
					if z != null:
						I.git(z, "aks", 0.0, 1.0, 0.45)
						I.git(z, "kat", 0.0, 0.8, 0.30)
					I.sac(pj, I.kiymik_mesh(), PAL, hp, 26, 7.0, 0.9, 0.17, {"dus": 7.0, "r": 0.4})
					leke0(pj, pj.gp(x2.global_position), 1.0, 1.3)
				x2.take_hit(pj.inf(c2, id, (0.5 if k < 2 else 1.0) * gm, {"knock": 2.0 if k < 2 else 10.0, "kind": "heavy", "hitstop": 0.06, "pierce_guard": true}))), 0.9)


# ================================================================== 205 Gakaku Hōkai
static func _ufuk() -> ArrayMesh:   # hedefi çeviren boyalı ufuk; her üçgen ayrı parça (CUSTOM0 = orta, w = gecikme)
	return I.cached("krm_ufuk", func():
		var rn = RandomNumberGenerator.new()
		rn.seed = 8
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		st.set_custom_format(0, SurfaceTool.CUSTOM_RGBA_FLOAT)
		var A = 60
		var B = 10
		var G = []
		for j in B + 1:
			var s = []
			for i in A:
				var jx = rn.randf_range(-0.32, 0.32) if i % 12 != 0 else 0.0
				var jy = rn.randf_range(-0.32, 0.32) if j > 0 and j < B else 0.0
				s.append(Vector2((i + jx) / A, (j + jy) / B))
			s.append((s[0] as Vector2) + Vector2(1, 0))
			G.append(s)
		for j in B:
			for i in A:
				var q = [G[j][i], G[j][i + 1], G[j + 1][i], G[j + 1][i + 1]]
				for u in ([[0, 1, 2], [1, 3, 2]] if rn.randf() < 0.5 else [[0, 1, 3], [0, 3, 2]]):
					var P = []
					for v in u:
						var a = (q[v] as Vector2).x * TAU
						P.append(Vector3(cos(a) * 3.0, (q[v] as Vector2).y * 3.3, sin(a) * 3.0))
					var m = ((P[0] as Vector3) + P[1] + P[2]) / 3.0
					var g = rn.randf()
					for k in 3:
						st.set_uv(q[u[k]])
						st.set_normal(-Vector3(m.x, 0, m.z).normalized())
						st.set_custom(0, Color(m.x, m.y, m.z, g))
						st.add_vertex(P[k])
		return st.commit())


static func kurama_gakaku_hokai(pj, c: Node3D, t: Node3D) -> void:
	var id = "kurama_gakaku_hokai"
	akis(pj, c, t, id, 20.0, 1.0, 8, Color("E7746A"), 0.45, func(_cc, x, gm, cw, tw):
		var g: Vector3 = pj.gp(x.global_position)
		var at: Vector3 = x.global_position + UP
		var n = I.mi(_ufuk(), _m(UFUK_SH, "ufuk", PAL))
		n.extra_cull_margin = 4.0
		I.koy(pj, n, g)
		n.set_instance_shader_parameter("k", 0.0)
		I.git(n, "k", 0.0, 1.0, 0.14)
		I.git(n, "bur", 0.0, 1.0, 0.24, 0.10).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)   # ufuk bükülür, köşeler ortaya kırışır
		I.git(n, "kir", 0.0, 1.0, 0.20, 0.33)
		I.sil(n, 0.54)
		leke0(pj, g, 2.4, 0.5)
		pj.after(0.33, func(): Sfx.play("th_paper", at, 0.6))
		var cols = [Color("C6504A"), Color("5C7F92"), Color("E2B65A"), Color("6E9070"), Color("8A5B9C")]
		pj.after(0.53, func():
			var c2 = cw.get_ref()
			var x3 = tw.get_ref()
			if c2 == null or x3 == null or not pj.live(c2) or not pj.live(x3):
				return
			var g3 = pj.gp(x3.global_position)
			for q in 5:   # saplanan keskin parçalar + yere boya sıçraması
				var pl = [cols[q].darkened(0.45), cols[q], cols[q].lerp(PAL[2], 0.55)]
				I.sac(pj, I.kiymik_mesh(), pl, x3.global_position + UP * 1.1, 6, 6.0, 0.8, 0.14, {"dus": 9.0})
				var a = q * TAU / 5.0 + 0.4
				I.leke(pj, g3 + Vector3(cos(a), 0, sin(a)) * randf_range(0.5, 1.3), randf_range(0.35, 0.65), pl, 0.08, 2.0, 0.5)
			var kx := [x3]
			for q in 8:
				var d = Vector3(cos(q * 2.4), 0.35 * sin(q * 1.7), sin(q * 2.4)).normalized()
				var s = I.mi(I.cached("krm_sap", func(): return I.boru([Vector3(0, -0.5, 0), Vector3(0.02, 0.1, 0), Vector3(0, 0.5, 0)], [0.004, 0.10, 0.02], 4, 0.25, true)), _m(BOYA_SH, "boya", [cols[q % 5].darkened(0.5), cols[q % 5], cols[q % 5].lerp(PAL[2], 0.6)], {"boy_": 3.0, "siki": 2.0}))
				x3.add_child(s)
				s.global_transform = Transform3D(J._yon(d, UP) * Basis.from_scale(Vector3.ONE * 0.34), x3.global_position + UP * (0.7 + 0.12 * q) + d * 0.24)
				I.git(s, "aks", 0.0, 1.0, 0.4, 0.9)
				I.sil(s, 1.35)
			kx.clear()
			Sfx.play("clink", at, 1.6)
			x3.take_hit(pj.inf(c2, id, 1.6 * gm, {"knock": 4.0, "kind": "heavy", "bleed": 3.0, "hitstop": 0.1, "sure": true}))), 1.1)


# ================================================================== 155 Shūjin Juin (Karatachi)
static func _gogus() -> ArrayMesh:   # göğse oturan bombeli yama (-Z dışa)
	return I.cached("krm_gogus", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for j in 11:
			for i in 15:
				var u = i / 14.0 * 2.0 - 1.0
				var v = j / 10.0 * 2.0 - 1.0
				var a = u * 1.15
				st.set_uv(Vector2(i / 14.0, 1.0 - j / 10.0))
				st.set_normal(Vector3(sin(a), 0, -cos(a)))
				st.add_vertex(Vector3(sin(a) * 0.215, v * 0.20, -cos(a) * 0.170 - 0.012 + 0.03 * v * v))
		for j in 10:
			for i in 14:
				var a = j * 15 + i
				for q in [a, a + 1, a + 15, a + 1, a + 16, a + 15]:
					st.add_index(q)
		return st.commit())


static func shujin_juin(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 4.5)
	if tt == null:
		if c == Game.player:
			Hud.msg("Shūjin Juin: mühür basacak kadar yakın hedef yok", Color(0.75, 0.4, 0.9))
		return
	pj.busy(c, 0.8)
	var id = "shujin_juin"
	pj._face(c, tt)
	pj._jump_at(c, tt, 0.0, 9.0 if c.global_position.distance_to(tt.global_position) > 1.6 else 0.0)
	var gr = {"RightUpperArm": Vector3(-0.55, -0.55, -0.45), "RightLowerArm": Vector3(-0.15, 0.25, 0.95)}
	var it = {"RightUpperArm": Vector3(-0.08, -0.10, 1.0), "RightLowerArm": Vector3(0.05, 0.02, 1.0)}
	J.poz(pj, c, 0.75, 0.2, [J.K(0.0, 0.2, -10, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.10, 0.45, -42, 4, gr, J.G_L, LG.SHIFT), J.K(0.20, 0.40, 38, 12, it, J.G_L, LG.STEPIN), J.K(0.45, 0.40, 40, 14, it, J.G_L, LG.STEPIN), J.K(0.75, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var o = Y._ov(c)
	if o != null:
		o.fist = {"Right": -1.0}
		var ko := [o]
		pj.after(0.7, func():
			var z = VFX.canli(ko)
			if z != null:
				z.fist = {})
	var cw = weakref(c)
	var tw = weakref(tt)
	pj.after(0.2, func():
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		var DUR = 7.0
		pj.st(x, "sealed", DUR)
		pj.st(x, "slow", DUR)
		x.take_hit(pj.inf(cc, id, 0.6, {"knock": 1.0, "kind": "light", "hitstop": 0.06, "pierce_guard": true}))
		Combat.popup_text(x.global_position + UP * 2.6, "Mahkûm mührü!", Color(0.75, 0.4, 0.9))
		Sfx.play("seal", x.global_position, 0.9)
		Sfx.play("hit_staff", x.global_position, 0.8, 0.7)
		if not is_instance_valid(x):
			return
		var bs = ClanJutsu.body_scale(x)
		var n = I.mi(_gogus(), I.cached("krm_muhur_m", func():
			var m = ShaderMaterial.new()
			var s = Shader.new()
			s.code = Game.sh(MUHUR_SH)
			m.shader = s
			return m))
		var kx := [x]
		J.bagla(pj, x, "UpperChest", n, DUR, func(b: Transform3D, _el: float) -> Transform3D:
			var e = VFX.canli(kx)
			var f: Vector3 = _duz(e.face_dir()) if e != null else Vector3.FORWARD
			var y = b.basis.y.normalized()
			var z = -(f - y * f.dot(y)).normalized()
			return Transform3D(Basis(y.cross(z), y, z) * Basis.from_scale(Vector3.ONE * bs), b.origin))
		I.git(n, "k", 0.0, 1.0, 0.45)
		I.git(n, "fade", 1.0, 0.0, 0.5, DUR - 0.55)
		var kn := [n]
		var yanis = func(g: float):
			var q = VFX.canli(kn)
			if q != null:
				I.git(q, "yak", g, 0.0, 0.5)
		yanis.call(0.7)
		var d = _duz(x.global_position - cc.global_position)
		var hp: Vector3 = I.kemik(x, "UpperChest", 0.72) - d * 0.22 * bs
		for q in 6:   # avucun altından bir an taşan kollar
			var a = q * TAU / 6.0 + 0.3
			var y = (d.cross(UP) * cos(a) + UP * sin(a))
			var z = d.cross(y)
			var P = []
			for i in 14:
				var s = i / 13.0
				var b = maxf(0.0, s - 0.5) * 8.0
				P.append(hp + (y * (minf(s, 0.5) * 0.46 + 0.07 * sin(b)) + z * 0.10 * (1.0 - cos(b))) * bs)
			_cizgi(pj, P, 0.12, 0.08, 0.16, 0.055 * bs, [Color("0B0710"), Color("2A1A38"), Color("7A4C8E")])
		var p0 = {"p": x.global_position}
		pj.every(DUR, 0.1, func(i, _k):   # kaçmaya çalışırsa mühür yakar
			var c2 = cw.get_ref()
			var x2 = tw.get_ref()
			if c2 == null or x2 == null or not pj.live(x2):
				return
			if i % 5 == 4:
				var moved = (x2.global_position - p0["p"]).length()
				p0["p"] = x2.global_position
				if moved > 1.2:
					x2.take_hit(pj.inf(c2, id, 0.25, {"knock": 0.0, "kind": "light", "hitstop": 0.0, "pierce_guard": true}))
					yanis.call(1.0)
					if is_instance_valid(x2):
						I.sac(pj, I.kiymik_mesh(), ATS, I.kemik(x2, "UpperChest", 0.72), 6, 2.2, 0.4, 0.04, {"dus": 3.0, "yon": UP})))
