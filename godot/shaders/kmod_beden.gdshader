shader_type spatial;
// 4-10 kuyruklu modların beden örtüsü (kıyafetin üstünde; dinlenme konumu CUSTOM0). tur = kuyruk sayısı
render_mode cull_disabled, depth_draw_always;
#include "res://shaders/kmod.gdshaderinc"
uniform int tur = 4;
uniform vec3 kumas = vec3(0.075, 0.006, 0.004);
uniform vec3 kenar = vec3(1.0, 0.16, 0.02);
uniform float kenar_g = 1.0;
uniform float head_cut = 9.0;
uniform float grow = 0.004;
uniform float sac = 0.0;
uniform float ort = 0.92;
uniform float bel = 0.95;
uniform float boyun = 1.45;
varying vec3 rp;
float cz(float d, float g) { return 1.0 - smoothstep(g * 0.7, g, abs(d)); }
void vertex() { rp = sac > 0.5 ? VERTEX : CUSTOM0.xyz; float g = grow;
	if (tur == 6) g += (sac > 0.5 ? 0.002 : 0.010) * (0.4 + ns(rp * vec3(13.0, 5.0, 13.0) + vec3(0.0, TIME * 0.45, 0.0)));
	VERTEX += NORMAL * g; if (tur == 6 && sac < 0.5) VERTEX.y -= 0.010 * ns(rp * vec3(20.0, 3.0, 20.0) + vec3(0.0, TIME * 0.45, 0.0));
	if (sac < 0.5) { vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX += inverse(mat3(MODEL_MATRIX)) * (normalize(CAMERA_POSITION_WORLD - w) * 0.005); } }
void fragment() {
	if (rp.y > head_cut) discard;
	vec3 N_ = normalize(NORMAL); if (dot(N_, VIEW) < 0.0) N_ = -N_;
	float d = clamp(dot(N_, VIEW), 0.0, 1.0), f = 1.0 - d, fr = pow(f, 2.2), a = ns(rp * 24.0) * 0.5 + ns(rp * 7.0) * 0.5, ak = ns(rp * 6.0 + vec3(0.0, -TIME * 0.6, 0.0));
	vec3 c = kumas * (0.65 + 0.8 * a), e = kenar * fr * kenar_g * (0.5 + 1.1 * smoothstep(0.3, 0.7, ak)); float ru = 0.55;
	if (tur == 4) e += vec3(1.0, 0.10, 0.01) * 0.5 * smoothstep(0.66, 0.80, ns(rp * 17.0 + vec3(0.0, -TIME * 0.25, 0.0))) * smoothstep(0.35, 0.7, ak);
	if (tur == 5) e += vec3(1.0, 0.18, 0.06) * 0.35 * smoothstep(0.55, 0.75, ak);
	if (tur == 6) { float s = ns(rp * vec3(13.0, 5.0, 13.0) + vec3(0.0, TIME * 0.45, 0.0)); c = mix(vec3(0.17, 0.14, 0.36), vec3(0.52, 0.47, 0.80), s); vec3 sd = f < 0.55 ? mix(vec3(0.22, 0.14, 0.60), vec3(0.50, 0.42, 1.0), f / 0.55) : f < 0.78 ? mix(vec3(0.50, 0.42, 1.0), vec3(0.35, 0.95, 0.90), (f - 0.55) / 0.23) : mix(vec3(0.35, 0.95, 0.90), vec3(1.0, 0.55, 0.85), (f - 0.78) / 0.22); e = sd * mix(0.07, 0.65, pow(f, 1.8)); ru = 0.09 + 0.4 * catlak; }
	if (tur == 7) { c = mix(kumas, vec3(0.03, 0.22, 0.16), smoothstep(0.2, 0.7, f)) * (0.7 + 0.7 * a); ru = 0.32; }
	if (tur == 8) { float l = 0.5 + 0.5 * sin((rp.x * 1.3 + rp.z) * 210.0 + 5.0 * ns(rp * vec3(30.0, 5.0, 30.0))); c = mix(kumas * 0.35, kumas * 2.3, l * l); ru = 0.42; }
	if (tur == 9) {   // altın alev kumaşı + kara mühürler: göğüste çift çizgi, karında girdap, kol / baldır halkaları plakada
		float al = ns(rp * vec3(9.0, 5.0, 9.0) + vec3(0.0, -TIME * 1.3, 0.0)) * 0.6 + ns(rp * vec3(22.0, 11.0, 22.0) + vec3(0.0, -TIME * 2.2, 0.0)) * 0.4;
		c = mix(vec3(0.85, 0.24, 0.006), vec3(1.0, 0.55, 0.05), smoothstep(0.3, 0.7, al)); e = c * 0.62 + kenar * fr * 1.1;
		if (sac < 0.5) { float k = 0.0, on = step(0.02, rp.z), y = rp.y - bel; vec2 q = vec2(rp.x, y - 0.03); float r = length(q), an = atan(q.y, q.x);
			k = max(k, on * step(abs(rp.x), 0.12) * max(cz(abs(rp.x) - 0.026, 0.0075), 0.0) * smoothstep(0.115, 0.125, y) * (1.0 - smoothstep(boyun - bel - 0.06, boyun - bel - 0.05, y)));
			k = max(k, on * (1.0 - step(0.072, r)) * cz(fract((an / 6.28318) - r * 28.0 + 0.5) - 0.5, 0.24)); k = max(k, on * step(0.080, r) * step(r, 0.128) * cz((fract((an - (r - 0.085) * 6.0) / 0.785398) - 0.5) * 0.785398 * r, 0.0085 * (1.0 - (r - 0.080) / 0.052)));
			vec2 b = vec2(rp.x, rp.y - (boyun - 0.17)); float rb = length(b), ab = atan(b.y, b.x); vec2 mg = vec2((fract(ab / 0.5585 + 0.5) - 0.5) * 0.5585 * rb, rb - 0.092); k = max(k, (1.0 - on) * step(rp.z, -0.02) * max(1.0 - smoothstep(0.012, 0.0145, length(mg)), step(0.0, mg.x) * step(mg.x, 0.024) * cz(length(mg - vec2(0.004, -0.004)) - 0.016, 0.0042)));
			c = mix(c, vec3(0.010, 0.005, 0.003), k); e *= 1.0 - k; } }
	if (tur == 10) e += vec3(0.55, 0.10, 1.0) * 0.55 * smoothstep(0.47, 0.50, ns(rp * 11.0)) * (1.0 - smoothstep(0.50, 0.54, ns(rp * 11.0))) * (0.6 + 0.4 * sin(TIME * 2.0 + rp.y * 9.0));
	if (tur == 10 && sac > 0.5) { c = vec3(0.80, 0.78, 0.78) * (0.7 + 0.5 * a); e = kenar * fr * 0.3; }
	if (tur == 20) {   // Baryon: kıyafet görünür; yalnız kenar yanar, üstünde yukarı akan ince ömür damarları
		float dm = 1.0 - abs(ns(rp * vec3(8.0, 4.0, 8.0) + vec3(0.0, -TIME * 0.5, 0.0)) * 2.0 - 1.0); dm = pow(dm, 26.0) * smoothstep(0.35, 0.65, ak);
		ALBEDO = kenar; EMISSION = kenar * isi * (pow(f, 4.5) * 1.3 + dm * 0.9) * (1.0 - 0.7 * catlak); ROUGHNESS = 1.0; SPECULAR = 0.0; ALPHA = clamp(pow(f, 4.5) * 0.50 + dm * 0.30, 0.0, 0.6) * (sac > 0.5 ? 0.6 : 1.0); NORMAL = N_;
	} else {
	ALBEDO = c; EMISSION = e * isi * (1.0 - 0.7 * catlak) * (tur == 9 ? 1.0 : mix(1.0, 0.45, sac)); ROUGHNESS = ru; ALPHA = sac > 0.5 ? 0.92 : ort; SPECULAR = 0.5; NORMAL = N_; }
}
