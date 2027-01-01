shader_type spatial;
// Mod bedeni: karakterin kendi derili örgüsünün üstüne işlenen desen. CUSTOM0 = dinlenme konumu (+X sol, +Y yukarı, +Z ön)
// tur 1 Tenseigan (turkuaz manto, çapraz yaka)  2 Altı Yol Bilge (altın beden, kara çizgiler)  3 Altı Yol cübbesi (beyaz kumaş, kara içlik)  4 lav kabuğu
render_mode cull_back, depth_prepass_alpha, shadows_disabled;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform int tur = 1;
uniform float guc = 1.0;
uniform float kabar = 0.0;
uniform float hip_y = 0.95;
uniform float chest_y = 1.25;
uniform float neck_y = 1.42;
uniform float omuz_x = 0.12;
uniform float bas_kes = 9.0;
uniform float grow = 0.008;
varying vec3 rp; varying vec3 rn;
void vertex() { rp = CUSTOM0.xyz; rn = NORMAL; VERTEX += NORMAL * grow; }
float cz(float d, float w) { return 1.0 - smoothstep(w * 0.8, w * 1.2, abs(d)); }
float tomoe(vec2 p) {   // baş + kuyruk (1 birim = baş yarıçapı)
	float b = length(p) - 1.0, k = max(length(p - vec2(-1.1, -0.2)) - 2.15, 2.0 - length(p - vec2(-2.1, 0.5))); k = max(k, p.y); return 1.0 - smoothstep(-0.12, 0.12, min(b, k));
}
void fragment() {
	if (rp.y > bas_kes) discard;
	float f = 1.0 - clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0), on = step(0.0, rp.z), nw = NORMAL.y * 0.5 + 0.5; vec3 c, e; float ro = 0.7, sf = 1.0; vec2 q = rp.xz;
	bool kol = abs(rp.x) > omuz_x + 0.035 && rp.y > hip_y;
	if (tur == 1) {
		float kv = ns(vec3(rp.x * 5.0, rp.y * 9.0, rp.z * 5.0 + 3.0)), kat = smoothstep(0.46, 0.50, kv) - smoothstep(0.50, 0.60, kv);
		float yk = kol ? 0.0 : on * max(cz(rp.x - (rp.y - hip_y - 0.10) * 0.42, 0.0045), cz(rp.x + (rp.y - hip_y - 0.16) * 0.40, 0.0045) * step(hip_y + 0.16, rp.y)) * step(hip_y + 0.08, rp.y);
		c = mix(vec3(0.80, 1.0, 0.96), vec3(0.42, 0.95, 0.86), kat * 0.6); c = mix(c, vec3(0.03, 0.66, 0.56), clamp(smoothstep(0.45, 0.95, f) + yk, 0.0, 1.0));
		c *= 0.86 + 0.18 * nw; e = c * (0.92 + 0.10 * sin(TIME * 2.2 - rp.y * 6.0));
	} else if (tur == 2) {
		float k = 0.0; vec2 g = vec2(rp.x, rp.y - hip_y - 0.085); float r = length(g);
		if (!kol && rp.y > hip_y - 0.02) {
			k = max(k, on * (max(cz(r - 0.040, 0.0085), cz(r - 0.078, 0.0065)) + 1.0 - smoothstep(0.012, 0.016, r)));
			k = max(k, on * step(0.078, r) * step(0.0, g.y) * cz(abs(rp.x) - 0.010 - max(0.0, rp.y - chest_y) * 0.55, 0.0065));
			vec2 s = vec2(-rp.x, rp.y - chest_y + 0.02); vec2 h = vec2(mod(s.x + 0.075, 0.05) - 0.025, mod(s.y + 0.09, 0.06) - 0.03);   // sırtta 3 x 3 magatama + üstte iç içe halka
			if (on < 0.5 && abs(s.x) < 0.075 && s.y > -0.09 && s.y < 0.09) k = max(k, tomoe(h / 0.0105));
			float rb = length(s - vec2(0.0, 0.125)); if (on < 0.5) k = max(k, max(cz(rb - 0.026, 0.0035), max(cz(rb - 0.014, 0.003), 1.0 - smoothstep(0.004, 0.006, rb))));
		}
		if (rp.y < hip_y - 0.03) k = max(k, cz(abs(rp.x) - 0.085 - (hip_y - rp.y) * 0.02, 0.011) * step(0.35, abs(normalize(rn).z)) + cz(rp.y - 0.16, 0.012));
		if (kol) { float yy = length(vec2(rp.y - neck_y + 0.055, rp.z)); k = max(k, max(cz(abs(rp.x) - omuz_x - 0.095, 0.007), cz(abs(rp.x) - omuz_x - 0.125, 0.012))); }
		vec3 al = mix(vec3(1.0, 0.86, 0.42), vec3(1.0, 0.56, 0.10), smoothstep(0.35, 0.95, f)); float ak = fb(vec3(rp.x * 7.0, rp.y * 5.0 - TIME * 0.9, rp.z * 7.0));
		al = mix(al, vec3(1.0, 0.95, 0.70), smoothstep(0.50, 0.72, ak) * (1.0 - f)); al *= 0.88 + 0.16 * nw; k = clamp(k, 0.0, 1.0);
		c = mix(al, vec3(0.035, 0.025, 0.02), k); e = al * 0.95 * (1.0 - k) + vec3(1.0, 0.45, 0.05) * k * pow(f, 2.0) * 0.8;
	} else if (tur == 3) {
		bool ic = rp.y < hip_y - 0.02 || (!kol && on > 0.5 && abs(rp.x) < 0.012 + max(0.0, rp.y - chest_y + 0.04) * 0.42);
		float d = ns(vec3(rp.x * 120.0, rp.y * 120.0, rp.z * 120.0)), kv = smoothstep(0.35, 0.65, ns(vec3(rp.x * 7.0, rp.y * 5.0, rp.z * 7.0)));
		c = ic ? vec3(0.045, 0.043, 0.055) : mix(vec3(0.80, 0.795, 0.79), vec3(0.90, 0.89, 0.865), kv) * (0.96 + 0.05 * d); e = c * (ic ? 0.0 : 0.10); ro = 0.92;
	} else if (tur == 5) {   // şimşek: yalnız kenar ışığı + deride koşan ince damarlar
		float an = floor(TIME * 11.0), n = ns(vec3(rp.x * 9.0 + an, rp.y * 7.0 - an * 0.7, rp.z * 9.0)), dm = 1.0 - smoothstep(0.0, 0.07, abs(n * 2.0 - 1.0));
		c = mix(vec3(0.16, 0.45, 1.0), vec3(0.85, 0.95, 1.0), dm); sf = clamp(pow(f, 2.4) * 0.75 + dm * 0.8, 0.0, 1.0); e = c * 1.2;
	} else if (tur == 7 || tur == 8 || tur == 9) {
		float cv = abs(rp.x) > omuz_x + 0.02 && rp.y > hip_y ? atan(rp.z, rp.y - neck_y + 0.05) * 0.05 : atan(rp.x, rp.z) * 0.13, bo = cv == 0.0 ? 0.0 : (abs(rp.x) > omuz_x + 0.02 && rp.y > hip_y ? rp.x : rp.y);
		if (tur == 7) {   // ak yılan derisi: baklava pullar, yer yer belirginleşir
			vec2 g = vec2(cv, bo) * 62.0; vec2 d = abs(fract(vec2(g.x + g.y, g.x - g.y) * 0.5) - 0.5); float pul = smoothstep(0.38, 0.49, max(d.x, d.y)), yer = smoothstep(0.42, 0.62, fb(rp * 5.0));
			c = mix(vec3(0.90, 0.91, 0.87), vec3(0.52, 0.58, 0.58), pul * yer * 0.75); c = mix(c, vec3(0.62, 0.70, 0.70), pow(f, 2.0) * 0.5); sf = 0.90; e = c * 0.06; ro = 0.45;
		} else if (tur == 8) {   // köpekbalığı: sırtı kurşuni, karnı ak, kaburgada solungaç; altta koyu pantolon
			float kar = smoothstep(-0.02, 0.05, rp.z) * (kol ? 0.15 : 1.0) * (1.0 - smoothstep(0.075, 0.115, abs(rp.x))); c = mix(vec3(0.20, 0.265, 0.345), vec3(0.80, 0.82, 0.83), kar);
			c *= 0.90 + 0.16 * ns(vec3(rp.x * 160.0, rp.y * 90.0, rp.z * 160.0)) + 0.10 * ns(rp * 14.0); float sol = kol ? 0.0 : step(0.085, abs(rp.x)) * step(chest_y - 0.12, rp.y) * step(rp.y, chest_y - 0.01) * cz(fract((rp.y + abs(rp.x) * 0.5) * 34.0) - 0.5, 0.13); c = mix(c, vec3(0.10, 0.08, 0.11), sol);
			if (rp.y < hip_y + 0.03 && !kol) { c = vec3(0.055, 0.060, 0.095) * (0.85 + 0.3 * ns(vec3(rp.x * 9.0, rp.y * 5.0, rp.z * 9.0))); ro = 0.95; } else ro = 0.38;
			if (rp.y < 0.17) { c = vec3(0.20, 0.265, 0.345); ro = 0.4; } e = c * 0.05;
		} else {   // Senninka: kurşuni-kahve, kabuk gibi çatlak deri
			float n = abs(ns(rp * 17.0) * 2.0 - 1.0), n2 = abs(ns(rp * 36.0 + 5.0) * 2.0 - 1.0); c = mix(vec3(0.30, 0.235, 0.235), vec3(0.50, 0.41, 0.395), smoothstep(0.05, 0.40, min(n, n2 + 0.12))); c *= 0.92 + 0.14 * nw; sf = 0.95; e = c * 0.05; ro = 0.8;
		}
	} else if (tur == 11) {   // göğüsteki gerçek ateş deriden sızar, kollara yürür
		float m1 = exp(-pow(length(rp - vec3(0.0, chest_y - 0.02, 0.08)) * 5.5, 2.0)), n = 1.0 - smoothstep(0.0, 0.16, abs(ns(vec3(rp.x * 8.0 - TIME * 0.6 * sign(rp.x), rp.y * 8.0, rp.z * 8.0)) * 2.0 - 1.0)); float kl = kol ? smoothstep(0.15, 0.6, abs(rp.x)) : 0.0;
		c = mix(vec3(1.0, 0.62, 0.16), vec3(1.0, 0.95, 0.78), m1); sf = clamp(m1 * (0.5 + 0.2 * sin(TIME * 2.6)) + n * (0.25 * m1 + 0.75 * kl) + pow(f, 3.0) * 0.35, 0.0, 1.0); e = c * 1.25;
	} else {
		vec3 w = rp * 13.0 + 0.35 * vec3(ns(rp * 9.0), ns(rp * 9.0 + 5.0), ns(rp * 9.0 + 11.0)); float n1 = abs(ns(w) * 2.0 - 1.0), n2 = abs(ns(w * 1.7 + 4.0) * 2.0 - 1.0), ct = 1.0 - smoothstep(0.02, 0.17, min(n1, n2 * 1.15));
		float sc = clamp(0.10 + 0.85 * fb(vec3(rp.x * 5.0, rp.y * 4.0 - TIME * 0.35, rp.z * 5.0)) + (kol ? smoothstep(0.30, 0.62, abs(rp.x)) * 0.35 : 0.0) + kabar * 0.4, 0.0, 1.4), nb = 0.85 + 0.15 * sin(TIME * 2.4 + rp.y * 5.0);
		vec3 lav = mix(vec3(0.95, 0.14, 0.01), vec3(1.0, 0.50, 0.06), smoothstep(0.45, 0.85, sc)); lav = mix(lav, vec3(1.0, 0.88, 0.45), smoothstep(0.85, 1.15, sc));
		float kb2 = (1.0 - ct) * (1.0 - smoothstep(0.62, 0.95, sc)); c = mix(lav, vec3(0.13, 0.055, 0.045) * (0.6 + 0.8 * n1), kb2); e = lav * (1.0 - kb2) * 1.25 * nb + vec3(1.0, 0.30, 0.04) * pow(f, 2.5) * 0.7; ro = 0.8;
	}
	bool mat = tur == 3 || tur == 7 || tur == 8 || tur == 9; if (mat) { c = pow(c, vec3(2.2)); e = c * vec3(0.30, 0.25, 0.20); } ALBEDO = c * (mat ? 1.0 : 0.25); EMISSION = e + vec3(0.6) * kabar * (mat ? 0.12 : 0.5); ROUGHNESS = ro; SPECULAR = 0.2; ALPHA = guc * sf;
}
