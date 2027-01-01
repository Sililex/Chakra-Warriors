shader_type spatial;
// Sekiz Kapı'nın bedenden kalkan buharı / alevi. CUSTOM0 = dilin kökü (bedene bağlı), geri kalanı dünyada hep yukarı kalkar; koşunca geriye yatar.
// tur 3: ince beyaz buhar  6: bedene yapışık yeşil hat + mavi şeritler  7: mavi ter buharı  8: kan buharı
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, blend_mix, world_vertex_coords;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform int tur = 6;
uniform mat3 yaw = mat3(1.0);
uniform vec3 yel = vec3(0.0);
uniform float guc = 1.0;
uniform float kabar = 0.0;   // açılışta / vuruşta kısa kabarma
varying vec3 wp; varying vec3 kk; varying float om; varying float onde;
void vertex() {
	vec3 yk = CUSTOM0.xyz, of = CUSTOM1.xyz; float s = UV.y, ev = COLOR.r;
	onde = COLOR.a > 0.5 ? 1.0 : mix(1.0, 0.38, smoothstep(0.02, 0.08, yk.z));   // önden çıkan diller ince: yüz ve göğüs okunur
	vec3 r = (MODEL_MATRIX * vec4(yk, 1.0)).xyz, o; float olc = length(yaw[0]);
	if (COLOR.a > 0.5) {   // bedeni dolanan şerit: kökü bedenin ekseni, döner
		float a = TIME * 1.9, ca = cos(a), sa = sin(a); mat3 dn = mat3(vec3(ca, 0.0, -sa), vec3(0.0, 1.0, 0.0), vec3(sa, 0.0, ca));
		NORMAL = dn * NORMAL; r = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz; o = yaw * (dn * (yk + of)); o.y += 0.05 * sin(TIME * 3.1 + s * 9.0) * olc; om = 1.0;
	} else {
		float hz = tur == 3 ? 0.75 : tur == 6 ? 1.5 : tur == 7 ? 0.8 : 1.25, t = fract(TIME * hz + ev * 7.0); om = pow(sin(3.14159 * t), 0.6);
		o = yaw * of; o.y *= mix(0.5, 1.12, smoothstep(0.0, 0.7, t)) * (1.0 + 0.5 * kabar); o.xz *= mix(0.75, 1.05, t) * (1.0 + 0.35 * kabar); o.y += t * 0.10 * COLOR.g * s;
		float sl = s * s * (0.06 + 0.10 * COLOR.g) * olc; o.x += sl * sin(TIME * 5.3 + s * 4.0 + ev * 31.0); o.z += sl * cos(TIME * 4.7 + s * 4.6 + ev * 23.0);
	}
	o -= yel * s * s * 0.055 * (0.4 + COLOR.g);
	VERTEX = r + o; wp = VERTEX; kk = vec3(ev * 17.0, s, UV.x); NORMAL = normalize(yaw * NORMAL);
}
void fragment() {
	float d = abs(dot(normalize(NORMAL), VIEW)), s = kk.y, a; vec3 c;
	float n = fb(vec3(wp.xz * 5.5, wp.y * 2.6 - TIME * (tur == 3 ? 1.0 : tur == 7 ? 1.5 : 3.0)) + kk.x);
	if (COLOR.a > 0.5) {
		float k = pow(d, 1.6), ak = 0.55 + 0.45 * sin(s * 26.0 - TIME * 9.0); c = mix(vec3(0.03, 0.26, 1.0), vec3(0.72, 0.95, 1.0), smoothstep(0.35, 0.95, k)) * 1.7; a = smoothstep(0.05, 0.5, d) * (0.55 + 0.4 * ak) * smoothstep(0.0, 0.08, s) * smoothstep(1.0, 0.8, s);
	} else if (tur == 3) {
		c = vec3(1.0, 0.965, 0.95); a = smoothstep(0.05, 0.8, d) * smoothstep(0.30, 0.62, n) * (1.0 - s) * smoothstep(0.0, 0.18, s) * 0.55 * om;
	} else if (tur == 6) {
		float q = n * 0.75 + d * 0.55 - s * 0.50; c = mix(vec3(0.03, 0.62, 0.12), vec3(0.25, 1.0, 0.32), smoothstep(0.25, 0.62, q)); c = mix(c, vec3(0.90, 1.0, 0.78), smoothstep(0.68, 0.98, q)) * 1.45; a = smoothstep(0.22, 0.50, q) * smoothstep(0.0, 0.10, s) * (1.0 - s * 0.55) * 0.52 * om;
	} else if (tur == 7) {
		float q = n * 0.85 + d * 0.45 - s * 0.42; c = mix(vec3(0.05, 0.30, 0.95), vec3(0.36, 0.72, 1.0), smoothstep(0.25, 0.60, q)); c = mix(c, vec3(0.93, 0.985, 1.0), smoothstep(0.58, 0.92, q)) * 1.25; a = smoothstep(0.20, 0.62, q) * smoothstep(0.0, 0.14, s) * (1.0 - s * 0.7) * 0.60 * om;
	} else {
		float q = n * 0.90 + d * 0.50 - s * 0.46; c = mix(vec3(0.30, 0.0, 0.015), vec3(1.0, 0.075, 0.045), smoothstep(0.18, 0.52, q)); c = mix(c, vec3(1.0, 0.45, 0.30), smoothstep(0.55, 0.80, q)); c = mix(c, vec3(1.0, 0.90, 0.80), smoothstep(0.84, 1.08, q)) * 1.5; a = smoothstep(0.17, 0.46, q) * smoothstep(0.0, 0.08, s) * (1.0 - s * 0.45) * 0.66 * om;
	}
	ALBEDO = c; ALPHA = clamp(a * guc * onde, 0.0, 0.95);
}
