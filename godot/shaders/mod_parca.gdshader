shader_type spatial;
// Modların Blender parçaları: kumaş (etek, yen), sert parça (magatama, asa, boynuz, kabuk), chakra tutamı.
// CUSTOM0 = kök, CUSTOM1 = yer - kök. COLOR: r tohum, g salınım payı, b oyuk/sırt, a tür (0 kumaş / kabuk, 0.5 chakra tutamı, 1 kara / metal)
render_mode cull_disabled, depth_prepass_alpha, shadows_disabled, world_vertex_coords;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform int tur = 1;
uniform float guc = 1.0;
uniform float kabar = 0.0;
uniform vec3 yel = vec3(0.0);
uniform mat3 yaw = mat3(1.0);
uniform vec4 bacak[4];   // sol diz, sol ayak, sağ diz, sağ ayak (dünya); w = yarıçap
uniform float sarkik = 1.0;   // 1: kumaş dünyada düşey sarkar (kalça eğilse de)
varying vec2 kv; varying vec4 rk; varying float yk; varying vec3 lp;
uniform vec3 k0 = vec3(0.90, 0.97, 1.0);
uniform vec3 k1 = vec3(0.10, 0.42, 1.0);
uniform float hiz = 1.3;
vec3 it(vec3 p, vec3 a, vec3 b, float r) { vec3 ba = b - a; float h = clamp(dot(p - a, ba) / max(dot(ba, ba), 1e-4), 0.0, 1.0); vec3 o = a + ba * h, d = p - o; d.y = 0.0; float l = max(length(d), 1e-3); return p + d / l * max(0.0, r - l); }
void vertex() {
	kv = UV; rk = COLOR; lp = CUSTOM0.xyz + CUSTOM1.xyz; float s = COLOR.g; vec3 kok = (MODEL_MATRIX * vec4(CUSTOM0.xyz, 1.0)).xyz; float ol = length(yaw[0]);
	if (tur == 5) {   // yay: yerinde titrer, ucu savrulur
		float an = floor(TIME * 22.0); VERTEX += vec3(sin(an * 3.1 + s * 9.0), cos(an * 4.7 + s * 11.0), sin(an * 5.3 + s * 8.0)) * 0.012 * ol * sin(s * 3.14159) - yel * s * 0.018;
	} else if (COLOR.a > 0.25 && COLOR.a < 0.75 && tur <= 4) {   // tutam: kökü kafada, ucu dünyada yukarı
		vec3 o = yaw * CUSTOM1.xyz; o.y *= 1.0 + 0.10 * sin(TIME * 4.3 + COLOR.r * 40.0) + 0.6 * kabar; o += vec3(sin(TIME * 5.1 + s * 4.0 + COLOR.r * 31.0), 0.0, cos(TIME * 4.4 + s * 4.6 + COLOR.r * 23.0)) * s * s * 0.035 * ol; VERTEX = kok + o - yel * s * s * 0.030;
	} else if (s > 0.001 && tur <= 3) {
		vec3 kc = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz; vec3 w = VERTEX;
		if (sarkik > 0.5) w = mix(w, kc + yaw * (inverse(MODEL_MATRIX) * vec4(VERTEX, 1.0)).xyz, smoothstep(0.0, 0.35, s));
		float dl = sin(TIME * 2.3 + UV.x * 14.0 + s * 3.0) * 0.5 + sin(TIME * 3.7 + UV.x * 23.0 - s * 5.0) * 0.3; vec3 ds = w - kc; ds.y = 0.0; ds = normalize(ds + vec3(1e-4));
		w += ds * dl * 0.030 * s * ol * (1.0 + 2.0 * kabar) - yel * s * s * 0.028; w.y += s * s * min(length(yel), 14.0) * 0.012;
		if (sarkik > 0.5 && s > 0.08) { w = it(w, bacak[0].xyz, bacak[1].xyz, bacak[1].w * (0.9 + 0.25 * s)); w = it(w, bacak[2].xyz, bacak[3].xyz, bacak[3].w * (0.9 + 0.25 * s)); w = it(w, kc, bacak[0].xyz, bacak[0].w); w = it(w, kc, bacak[2].xyz, bacak[2].w); }
		VERTEX = w;
	} else if (tur == 7 && sarkik > 0.5) {   // belden çıkan yılan: bedeni dolanır, başı ağır ağır gezinir
		vec3 kc = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz; float a = smoothstep(0.55, 1.0, s); VERTEX = mix(VERTEX, kc + yaw * (inverse(MODEL_MATRIX) * vec4(VERTEX, 1.0)).xyz, smoothstep(0.0, 0.12, s));
		VERTEX += yaw * vec3(sin(TIME * 1.1) * 0.10 * a, sin(TIME * 1.7) * 0.05 * a + sin(TIME * 1.4 + s * 16.0) * 0.012, cos(TIME * 0.9) * 0.07 * a + sin(TIME * 1.2 + s * 13.0) * 0.015 * smoothstep(0.05, 0.3, s)) - yel * smoothstep(0.1, 1.0, s) * 0.014;
	} else if ((tur == 4 || tur == 8) && sarkik > 0.5) {   // kuyruk: köke bağlı kıvrılma
		float a = s * s; VERTEX += yaw * vec3(sin(TIME * 2.1 - s * 4.0) * 0.16 * a, cos(TIME * 1.7 - s * 3.0) * 0.07 * a, 0.0) - yel * a * 0.022;
	}
	yk = VERTEX.y;
}
float tomoe(vec2 p) { float b = length(p) - 1.0, k = max(length(p - vec2(-1.1, -0.2)) - 2.15, 2.0 - length(p - vec2(-2.1, 0.5))); k = max(k, p.y); return 1.0 - smoothstep(-0.12, 0.12, min(b, k)); }
void fragment() {
	vec3 n = normalize(FRONT_FACING ? NORMAL : -NORMAL); float f = 1.0 - clamp(abs(dot(n, VIEW)), 0.0, 1.0), s = rk.g, a = 1.0, ro = 0.8, mt = 0.0; vec3 c, e; vec3 wn = normalize((INV_VIEW_MATRIX * vec4(n, 0.0)).xyz); float nw = wn.y * 0.5 + 0.5, ic = FRONT_FACING ? 1.0 : 0.62;
	if (tur == 5) {
		float w = fract(TIME * hiz + rk.r * 5.0), g = 1.0 - f; c = mix(k1, k0, smoothstep(0.45, 0.95, g)); e = c * 1.9; a = step(s, w * 9.0) * (1.0 - smoothstep(0.16, 0.42, w)) * smoothstep(0.0, 0.35, g) * smoothstep(0.0, 0.05, s);
	} else if (tur == 6) {   // kaya
		float n1 = fb(lp * 16.0 + rk.r * 9.0), n2 = ns(lp * 95.0), ct = 1.0 - smoothstep(0.0, 0.055, abs(ns(lp * 13.0 + rk.r * 30.0) * 2.0 - 1.0)); c = mix(vec3(0.27, 0.235, 0.20), vec3(0.50, 0.455, 0.39), smoothstep(0.30, 0.68, n1)); c *= 0.82 + 0.26 * n2 + 0.22 * rk.b; c = mix(c, vec3(0.10, 0.085, 0.07), ct * 0.75); e = vec3(0.0); ro = 0.97;
	} else if (tur == 7) {
		if (rk.a > 0.75 && s > 0.5) { c = vec3(0.95, 0.72, 0.05); e = c * 0.5; ro = 0.2; }
		else if (rk.a > 0.75) { c = mix(vec3(0.74, 0.76, 0.72), vec3(0.42, 0.50, 0.50), smoothstep(0.3, 1.0, kv.y)) * (0.86 + 0.20 * smoothstep(0.2, 0.8, abs(fract(kv.y * 9.0) - 0.5) * 2.0)); e = c * 0.04; ro = 0.5; }
		else { float sr = s > 0.9999 ? 18.0 : 150.0; vec2 g = vec2(kv.x * 26.0, kv.y * sr); vec2 d = abs(fract(vec2(g.x + g.y, g.x - g.y) * 0.5) - 0.5); float pul = smoothstep(0.34, 0.49, max(d.x, d.y)), kr = smoothstep(-0.55, -0.80, wn.y); c = mix(vec3(0.88, 0.89, 0.85), vec3(0.50, 0.56, 0.55), pul * 0.8); c = mix(c, vec3(0.90, 0.86, 0.76) * (0.80 + 0.2 * step(0.25, fract(kv.y * sr * 0.5))), kr); e = c * 0.05; ro = 0.38; }
	} else if (tur == 8) {
		if (rk.a > 0.25) { float yl = 0.5 + 0.5 * sin(kv.x * 75.0); c = mix(vec3(0.22, 0.285, 0.365), vec3(0.13, 0.165, 0.23), smoothstep(0.35, 1.0, kv.y)) * (0.86 + 0.18 * yl); }
		else { float kr = smoothstep(-0.25, -0.65, wn.y); c = mix(vec3(0.20, 0.265, 0.345), vec3(0.80, 0.82, 0.83), kr); }
		c *= 0.90 + 0.18 * ns(lp * 120.0); e = c * 0.05; ro = 0.36;
	} else if (tur == 9) {
		float n = abs(ns(lp * 21.0) * 2.0 - 1.0), yl = 0.5 + 0.5 * sin(kv.x * 44.0 + ns(lp * 14.0) * 5.0);
		if (rk.a > 0.75) { c = vec3(0.05, 0.025, 0.02); e = vec3(1.0, 0.38, 0.06) * (0.25 + 1.3 * kabar) * smoothstep(0.2, 1.0, kv.y); }
		else { c = mix(vec3(0.36, 0.285, 0.28), vec3(0.60, 0.50, 0.475), smoothstep(0.1, 0.9, rk.a > 0.25 ? kv.y : rk.b * 0.6 + 0.4 * yl)); c = mix(c, vec3(0.20, 0.15, 0.155), (1.0 - smoothstep(0.02, 0.16, n)) * 0.55); if (rk.a > 0.25 && kv.y > 0.6) c = mix(c, vec3(0.76, 0.68, 0.60), (kv.y - 0.6) * 1.6); e = c * 0.05; }
		ro = 0.72;
	} else if (rk.a > 0.25 && rk.a < 0.75) {
		vec3 t0 = tur == 1 ? vec3(0.86, 1.0, 0.97) : tur == 2 ? vec3(1.0, 0.92, 0.55) : vec3(1.0, 0.80, 0.34), t1 = tur == 1 ? vec3(0.03, 0.82, 0.68) : tur == 2 ? vec3(1.0, 0.52, 0.05) : vec3(0.95, 0.16, 0.01);
		float g = 1.0 - f, q = g * (1.0 - s * 0.7) + 0.15 * sin(s * 12.0 - TIME * 6.0 + rk.r * 20.0); c = mix(t1, t0, smoothstep(0.25, 0.85, q)); e = c * 1.1; a = smoothstep(0.02, 0.40, g) * (1.0 - smoothstep(0.55, 1.0, s)) * 0.92;
	} else if (rk.a >= 0.75) {
		if (tur == 3 && kv.y >= 0.0 && sarkik < 0.5) { c = vec3(0.10, 0.09, 0.105); ro = 0.42; mt = 0.3; e = vec3(0.0); }
		else { c = vec3(0.018, 0.015, 0.02); e = (tur == 2 ? vec3(1.0, 0.45, 0.05) : vec3(0.25, 0.25, 0.32)) * pow(f, 3.0) * 0.5; ro = 0.5; }
	} else if (tur == 1) {
		float kat = smoothstep(0.25, 0.9, rk.b), uc = smoothstep(0.80, 0.97, s + 0.05 * sin(kv.x * 60.0 + TIME * 2.0)), ln = 1.0 - smoothstep(0.0, 0.5, abs(fract(kv.x * 9.0 + 0.4 * sin(s * 4.0 + rk.r * 9.0)) - 0.5) * 7.0);
		c = mix(vec3(0.40, 0.94, 0.86), vec3(0.84, 1.0, 0.97), kat); c = mix(c, vec3(0.05, 0.72, 0.60), clamp(ln * 0.45 * s + uc * 0.9 + smoothstep(0.55, 1.0, f) * 0.8, 0.0, 1.0)); e = c * 0.95 * ic; c *= 0.25; a = 1.0 - smoothstep(0.90, 1.0, s + 0.06 * sin(kv.x * 41.0 - TIME * 3.0));
	} else if (tur == 2) {
		float et = smoothstep(0.885, 0.89, s) * (1.0 - smoothstep(0.945, 0.95, s)), kn = 1.0 - smoothstep(0.018, 0.022, min(kv.x, 1.0 - kv.x)), tm = 0.0;
		if (s > 0.62 && s < 0.86) tm = tomoe(vec2((fract(kv.x * 9.0) - 0.5) * 7.0, (s - 0.74) * -36.0));
		float k = clamp(max(et, max(kn, tm)), 0.0, 1.0); vec3 al = mix(vec3(1.0, 0.70, 0.20), vec3(1.0, 0.90, 0.52), smoothstep(0.2, 0.9, rk.b)); al = mix(al, vec3(1.0, 0.46, 0.05), smoothstep(0.55, 1.0, f) * 0.8);
		c = mix(al, vec3(0.04, 0.03, 0.02), k); e = al * 0.95 * ic * (1.0 - k); c *= 0.25;
	} else if (tur == 3) {
		float kn = max(smoothstep(0.945, 0.955, s), 1.0 - smoothstep(0.014, 0.018, min(kv.x, 1.0 - kv.x)));
		c = mix(vec3(0.77, 0.765, 0.765), vec3(0.90, 0.89, 0.865), smoothstep(0.1, 0.8, rk.b)) * (0.90 + 0.12 * ns(vec3(kv.x * 30.0, s * 9.0, 0.0))); c = mix(c, vec3(0.05, 0.045, 0.06), kn) * ic; e = c * 0.10; ro = 0.92;
	} else {
		vec3 w = vec3(cos(kv.x * 6.28318), sin(kv.x * 6.28318), s * 9.0) * 1.9; float n1 = abs(ns(w + 3.0) * 2.0 - 1.0), n2 = abs(ns(w * 1.8) * 2.0 - 1.0), ct = 1.0 - smoothstep(0.03, 0.22, min(n1, n2)), sc = 0.55 + 0.45 * sin(s * 7.0 - TIME * 1.6) * 0.5 + 0.35 * s;
		vec3 lav = mix(vec3(0.95, 0.14, 0.01), vec3(1.0, 0.62, 0.12), smoothstep(0.4, 0.95, sc)); c = mix(vec3(0.12, 0.05, 0.04) * (0.6 + 0.8 * n1), lav, ct); e = lav * ct * 1.35 + vec3(1.0, 0.28, 0.03) * pow(f, 2.2) * 0.8 + lav * smoothstep(0.75, 1.0, s) * 0.8;
	}
	if (tur >= 6 || (tur == 3 && rk.a < 0.75)) { vec3 p2 = pow(c, vec3(2.2)); e = rk.a > 0.75 && tur != 7 ? e : p2 * vec3(0.30, 0.25, 0.20); c = p2; }   // renkler göz uzayında yazıldı; gölgede gök mavisine kaçmasın diye hafif sıcak dolgu
	ALBEDO = c; EMISSION = e + vec3(0.4) * kabar * step(rk.a, 0.75) * (tur >= 6 ? 0.08 : tur == 3 ? 0.2 : 1.0); ROUGHNESS = ro; METALLIC = mt; SPECULAR = 0.25; NORMAL = n; ALPHA = a * guc;
}
