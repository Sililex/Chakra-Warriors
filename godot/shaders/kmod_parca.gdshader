shader_type spatial;
// 4-10 kuyruklu modların katı parçaları (kuyruk, boynuz, plaka, lif, kök); boya Blender tasarımının rampaları. K = COLOR
render_mode cull_disabled;
#include "res://shaders/kmod.gdshaderinc"
uniform int tur = 41;
uniform bool kuy = false;
varying vec3 kp;
vec3 r3(vec3 a, vec3 b, vec3 c, float m, float t) { return t < m ? mix(a, b, clamp(t / m, 0.0, 1.0)) : mix(b, c, clamp((t - m) / (1.0 - m), 0.0, 1.0)); }
void vertex() { kp = VERTEX; if (kuy) { kuyruk(VERTEX, NORMAL, UV); kp = vec3(kp.xy * 3.0, UV.x * 1.5 + UV.y * 7.0); } }
void fragment() {
	vec3 n = normalize(NORMAL); if (dot(n, VIEW) < 0.0) n = -n;
	float fr = pow(1.0 - clamp(dot(n, VIEW), 0.0, 1.0), 2.0); vec3 k = COLOR.rgb, a = vec3(0.5), e = vec3(0.0); float ru = 0.5, me = 0.0, sp = 0.5, cc = 0.0;
	float sol = 1.0 - 0.75 * catlak;
	if (tur == 40) { a = mix(vec3(0.10, 0.006, 0.004), vec3(0.40, 0.02, 0.008), k.r); e = vec3(1.0, 0.10, 0.01) * 0.22; ru = 0.6; }
	else if (tur == 41) {   // Enkō yelesi: koyu dip, kor uç
		a = r3(vec3(0.018, 0.002, 0.002), vec3(0.20, 0.005, 0.003), vec3(0.62, 0.025, 0.005), 0.5, k.r * 0.75 + k.b * 0.25);
		float ko = pow(k.r, 3.0) * k.g * (0.85 + 0.25 * sin(TIME * 3.0 + k.b * 20.0)); e = r3(vec3(0.5, 0.01, 0.0), vec3(1.0, 0.055, 0.003), vec3(1.0, 0.40, 0.04), 0.45, ko) * ko * 3.4; ru = 0.55; }
	else if (tur == 42) { a = mix(mix(vec3(0.30, 0.17, 0.08), vec3(0.86, 0.66, 0.42), k.r), vec3(0.022, 0.016, 0.016), smoothstep(0.48, 0.54, k.g)); e = vec3(1.0, 0.20, 0.02) * k.b * 3.0; ru = 0.38; }
	else if (tur == 50) { a = r3(vec3(0.72, 0.76, 0.80), vec3(0.92, 0.93, 0.93), vec3(1.0), 0.6, k.b) * 0.86; e = mix(vec3(1.0, 0.16, 0.06), vec3(1.0, 0.30, 0.12), k.g) * k.g * 1.5; ru = 0.28; }
	else if (tur == 51) { a = k.b < 0.45 ? mix(vec3(0.88, 0.87, 0.82), vec3(0.86, 0.82, 0.74), k.b / 0.45) : r3(vec3(0.86, 0.82, 0.74), vec3(0.34, 0.17, 0.08), vec3(0.12, 0.055, 0.03), 0.31, (k.b - 0.45) / 0.55); a *= 0.9; ru = 0.35; }
	else if (tur == 52) { a = k.b < 0.4 ? mix(vec3(0.62, 0.66, 0.70), vec3(0.90, 0.90, 0.88), k.b / 0.4) : r3(vec3(0.90, 0.90, 0.88), vec3(0.70, 0.56, 0.42), vec3(0.24, 0.11, 0.055), 0.53, (k.b - 0.4) / 0.6); a *= 0.88; e = mix(vec3(1.0, 0.22, 0.08), vec3(1.0, 0.45, 0.22), k.g) * k.g * 2.0; ru = 0.30; }
	else if (tur == 60) {   // Shabon sümüğü: parlak, kenarı sedef
		float ak = ns(kp * vec3(16.0, 16.0, 9.0) + vec3(0.0, TIME * 0.35, -TIME * 0.25)); a = mix(vec3(0.24, 0.20, 0.50), vec3(0.60, 0.55, 0.88), clamp(k.b + 0.35 * (ak - 0.5), 0.0, 1.0));
		float f = 1.0 - clamp(dot(n, VIEW), 0.0, 1.0); vec3 c = f < 0.45 ? mix(vec3(0.22, 0.14, 0.60), vec3(0.50, 0.42, 1.0), f / 0.45) : f < 0.70 ? mix(vec3(0.50, 0.42, 1.0), vec3(0.35, 0.95, 0.90), (f - 0.45) / 0.25) : mix(vec3(0.35, 0.95, 0.90), vec3(1.0, 0.55, 0.85), (f - 0.70) / 0.30);
		e = c * mix(0.08, 0.75, pow(f, 1.6)); ru = 0.07 + 0.45 * catlak; sp = 0.7; cc = 1.0; a = mix(a, a * vec3(0.7, 0.62, 0.5), catlak); }
	else if (tur == 70) {   // Rinpun kitini: bakış açısıyla yeşil - mavi - altın
		float f = 1.0 - clamp(dot(n, VIEW), 0.0, 1.0); vec3 c = f < 0.35 ? mix(vec3(0.02, 0.24, 0.085), vec3(0.02, 0.42, 0.30), f / 0.35) : f < 0.62 ? mix(vec3(0.02, 0.42, 0.30), vec3(0.05, 0.30, 0.62), (f - 0.35) / 0.27) : mix(vec3(0.05, 0.30, 0.62), vec3(0.80, 0.58, 0.12), clamp((f - 0.62) / 0.25, 0.0, 1.0));
		a = c * mix(0.45, 1.5, k.b); e = vec3(1.0, 0.62, 0.10) * k.g * 1.5 + c * 0.10; ru = 0.20; me = 0.45; cc = 1.0; }
	else if (tur == 80) { float t = k.b; a = t < 0.35 ? mix(vec3(0.030, 0.008, 0.018), vec3(0.19, 0.060, 0.100), t / 0.35) : t < 0.75 ? mix(vec3(0.19, 0.060, 0.100), vec3(0.42, 0.19, 0.27), (t - 0.35) / 0.4) : mix(vec3(0.42, 0.19, 0.27), vec3(0.60, 0.34, 0.42), (t - 0.75) / 0.25); e = vec3(1.0, 0.10, 0.10) * (k.g * 1.6 + fr * 0.30); ru = 0.36; }
	else if (tur == 81) { float t = k.b; a = t < 0.45 ? mix(vec3(0.10, 0.035, 0.055), vec3(0.34, 0.16, 0.22), t / 0.45) : t < 0.8 ? mix(vec3(0.34, 0.16, 0.22), vec3(0.62, 0.48, 0.48), (t - 0.45) / 0.35) : mix(vec3(0.62, 0.48, 0.48), vec3(0.85, 0.76, 0.70), (t - 0.8) / 0.2); ru = 0.38; }
	else if (tur == 82) { a = mix(vec3(0.30, 0.10, 0.14), vec3(0.95, 0.82, 0.80), k.b); ru = 0.30; }
	else if (tur == 91) { a = vec3(0.010, 0.005, 0.003); ru = 0.55; }
	else if (tur == 100) {   // Shinju kabuğu: yarık dibi mor ışır
		float t = clamp(k.b + 0.22 * (ns(kp * vec3(60.0, 60.0, 60.0)) - 0.5), 0.0, 1.0); a = t < 0.35 ? mix(vec3(0.030, 0.018, 0.030), vec3(0.26, 0.21, 0.18), t / 0.35) : t < 0.7 ? mix(vec3(0.26, 0.21, 0.18), vec3(0.62, 0.56, 0.47), (t - 0.35) / 0.35) : mix(vec3(0.62, 0.56, 0.47), vec3(0.86, 0.81, 0.71), (t - 0.7) / 0.3);
		e = vec3(0.55, 0.10, 1.0) * k.g * (1.8 + 0.7 * sin(TIME * 2.0 + kp.z * 9.0)); ru = 0.72; }
	else if (tur == 101) { a = mix(vec3(0.02, 0.0, 0.0), vec3(0.9, 0.85, 0.82), k.b); e = vec3(1.0, 0.05, 0.04) * k.g * 2.2; ru = 0.15; }
	ALBEDO = a * mix(1.0, 0.75, catlak); EMISSION = e * isi * sol; ROUGHNESS = ru; METALLIC = me; SPECULAR = sp; CLEARCOAT = cc; CLEARCOAT_ROUGHNESS = 0.05; NORMAL = n;
}
