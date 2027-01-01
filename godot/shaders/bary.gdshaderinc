#include "res://shaders/kmod.gdshaderinc"
uniform bool kuy = false;
uniform int desen = 9;
uniform vec3 oz = vec3(0.5, 0.003, 0.004);
uniform vec3 orta = vec3(1.0, 0.035, 0.03);
uniform vec3 kenar = vec3(1.0, 0.78, 0.66);
uniform float a0 = 0.78;
uniform float a1 = 0.85;
uniform float guc = 1.0;
uniform float ac = 1.0;     // açılış 0-1: enerji kökten uca yürür
uniform float dipsol = 0.0; // baş parçaları: dibi saçın içinde erir
uniform float omr = 1.0;    // kalan ömür: azaldıkça uçlar yanıp tükenir
varying vec3 kp;
void vertex() {
	kp = VERTEX * 6.0; vec4 K = COLOR;
	if (kuy) { kp = vec3(VERTEX.xy * 7.0, UV.x * 7.0 - TIME * 0.9 + UV.y * 13.0); kuyruk(VERTEX, NORMAL, UV);
		vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz * 6.0; float t = TIME * 4.0; VERTEX += vec3(sin(w.y + t), 0.5 * sin(w.x * 1.3 + t * 1.2), cos(w.y * 1.1 + t * 0.9)) * 0.012 * UV.x * (0.4 + K.g); }
	else { kp.y -= TIME * 0.7; float t = TIME * 2.6; VERTEX += NORMAL * sin(VERTEX.x * 11.0 + VERTEX.z * 7.0 + t) * 0.006 * K.r; }
#ifdef DERIN
	vec3 gz = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz; POSITION = PROJECTION_MATRIX * vec4(gz * 1.002, 1.0);   // aynı ekran yeri, kıl payı geride
#endif
}
float dg(vec3 p) { return 1.0 - abs(ns(p) * 2.0 - 1.0); }
void fragment() {
	vec3 N_ = normalize(NORMAL); if (dot(N_, VIEW) < 0.0) N_ = -N_;
	float fr = 1.0 - abs(dot(N_, VIEW)), n = ns(kp) * 0.6 + ns(kp * 2.3 + 5.0) * 0.4, s = COLOR.r, g = COLOR.g, al = 1.0, so = 1.0; vec3 ek = vec3(0.0);
	float t = g * 0.82 + fr * 0.16 + (n - 0.5) * 0.50;
	if (desen == 1) { float ta = ns(kp * vec3(9.0, 9.0, 1.4)); t += (ta - 0.5) * 0.45; ek = kenar * step(0.93, h3(kp * vec3(34.0, 34.0, 30.0))) * 1.3 * step(0.55, n); al = 0.82 + 0.3 * ta; }   // akan kum + kıvılcımlı tane
	else if (desen == 2) { float al2 = ns(kp * vec3(1.6, 1.6, 1.0) + vec3(0.0, 0.0, -TIME * 2.2)); t += (al2 - 0.5) * 0.7; al = smoothstep(0.02, 0.30, 1.05 - s * 0.55 - (1.0 - al2) * 0.75 + (1.0 - g) * 0.4); }   // alev: yalazlanır, uca doğru erir
	else if (desen == 3) { float k = pow(dg(kp * 1.7 + vec3(TIME * 0.3, 0.0, 0.0)), 6.0) + pow(dg(kp * 2.9 - vec3(0.0, TIME * 0.4, 0.0)), 8.0); ek = kenar * k * 0.55; }   // su kırılması
	else if (desen == 4) { float kb = smoothstep(0.44, 0.58, ns(kp * vec3(2.0, 2.0, 1.2))); t *= 0.9; so = mix(1.0, 0.13, kb); ek = vec3(1.0, 0.45, 0.06) * pow(dg(kp * vec3(2.0, 2.0, 1.2)), 9.0); }   // lav: soğuyan kabuk, sıcak çatlak
	else if (desen == 5) { float bu = ns(kp * vec3(0.9, 0.9, 1.3)); al = smoothstep(0.15, 0.75, bu + 0.55 - s * 0.55); t += (bu - 0.5) * 0.3; }   // buhar: uçta dağılır
	else if (desen == 6) { float z = fr * 5.0 + n * 3.5 + s * 4.0 + TIME * 0.35; ek = (0.5 + 0.5 * cos(vec3(0.0, 2.1, 4.2) + z)) * 0.34; }   // sabun zarı
	else if (desen == 7) { ek = mix(vec3(0.0, 0.35, 0.30), vec3(0.75, 0.45, 0.02), 0.5 + 0.5 * sin(COLOR.b * 5.0 + s * 6.0 - TIME * 1.6)) * 0.30 * (1.0 - g); al = 0.8 + 0.4 * n; }   // kanat ışıltısı
	else if (desen == 8) { float fi = ns(vec3(kp.x * 7.0, kp.y * 7.0, kp.z * 0.35)); t += (fi - 0.5) * 0.75; al = kuy ? smoothstep(-0.12, 0.10, fi - smoothstep(0.55, 1.0, s) * 0.42) : 1.0; }   // fırça izi
	else if (desen == 9) t = g * 0.86 + fr * 0.10 + (n - 0.5) * 0.30;
	else if (desen == 10) ek = orta * pow(dg(kp * vec3(1.6, 1.6, 0.6)), 7.0) * 1.1 * (1.0 - g);   // yaprak damarı
	vec3 c = t < 0.60 ? mix(oz, orta, smoothstep(0.05, 0.60, t)) : mix(orta, kenar, smoothstep(0.60, 0.92, t));
	float gu = guc * (t < 0.5 ? mix(0.55, 0.85, clamp(t * 2.0, 0.0, 1.0)) : mix(0.85, 1.35, clamp((t - 0.5) * 2.8, 0.0, 1.0)));
	float a = mix(a0, a1, smoothstep(0.55, 0.92, t)) * al * mix(1.0, 0.72, smoothstep(0.72, 1.0, s));
	a *= mix(1.0, smoothstep(0.03, 0.30, s), dipsol);
	float ye = ns(kp * 1.7 + 11.0), es = ac * 1.35 - s - (ye - 0.5) * 0.25, om = omr * 1.25 + 0.05 - s * 0.95 - (ye - 0.5) * 0.35; float er = min(es, om);
	if (er < 0.0) discard;
#ifdef DERIN
	if (a < 0.30) discard;
	ALBEDO = vec3(0.0); ALPHA = 0.0;
#else
	float yk = (1.0 - smoothstep(0.0, 0.10, er)) * step(min(ac, omr), 0.985);
	ALBEDO = max((c * gu * so + ek) * isi * (1.0 - 0.6 * catlak), vec3(0.0)) + kenar * yk * 1.6; ALPHA = clamp(a + yk, 0.0, 1.0) * mix(1.0, 0.6, catlak);
#endif
}
