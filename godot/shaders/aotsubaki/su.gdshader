shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_always;
// Suiton: Aotsubaki boyası. Lacivert gölge -> kobalt -> camgöbeği -> beyaz köpük; köpük uçta ve kenarda toplanır. UV.x boyunca, UV.y enine
uniform int tur = 0;        // 0 mızrak, 1 şerit, 2 taç yaprak, 3 sütun, 4 yer halkası
uniform float hiz = 2.4;
uniform float sik = 6.0;
instance uniform float erime = 0.0;
instance uniform float tohum = 0.0;
instance uniform float acil = 1.2;
float rnd(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float gur(vec2 p, float sar) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); float a = mod(i.y, sar), b = mod(i.y + 1.0, sar);
	return mix(mix(rnd(vec2(i.x, a)), rnd(vec2(i.x + 1.0, a)), f.x), mix(rnd(vec2(i.x, b)), rnd(vec2(i.x + 1.0, b)), f.x), f.y); }

void vertex() { if (tur < 2) VERTEX += NORMAL * (gur(vec2(UV.x * 7.0 - TIME * 6.0, UV.y * 6.0), 6.0) - 0.5) * 0.16 * UV.x; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float u = UV.x, t = TIME * hiz + tohum * 9.0;
	float k = gur(vec2(u * 2.6 - t * 0.7, UV.y * 4.0), 4.0) - 0.5;
	float iri = gur(vec2(u * 2.6 - t + k, UV.y * sik + k * 1.2), sik);
	float ince = gur(vec2(u * 6.0 - t * 1.7, UV.y * sik * 4.0 + k * 2.0), sik * 4.0);
	float f = iri * 0.62 + ince * 0.38;
	float kenar = (tur == 1 || tur == 2) ? 1.0 - abs(UV.y * 2.0 - 1.0) : 1.0;
	float bak = abs(dot(normalize(NORMAL), normalize(VIEW)));
	float g = 1.0;                                     // gövde: sıfırın altı yırtık
	if (tur == 0) g = f + 0.62 - smoothstep(0.45, 1.0, u) * 1.15;
	if (tur == 1) g = kenar * 0.9 + f * 1.1 - 0.62 - smoothstep(0.45, 1.0, u) * 0.6;
	if (tur == 2) g = kenar * 1.5 + f * 0.9 - 0.42 - smoothstep(0.80, 1.0, u) * 0.60;
	if (tur == 3) g = f + 0.30 - smoothstep(0.25, 0.95, u) * 1.05;
	if (tur == 4) g = sin(3.1416 * u) * 0.9 + f * 1.2 - 0.95;
	g -= erime * 1.7 * (0.55 + f);
	g -= smoothstep(acil - 0.10, acil, u) * 2.0;
	float a = hd_sm(0.0, 0.05, g);
	float T = 0.23 + f * 0.70 + (1.0 - bak) * 0.16;
	if (tur == 2) T += u * 0.18 - 0.10;
	float kopuk = 1.0 - hd_sm(0.03, 0.12, g);    // yırtılan her kenarda köpük çizgisi
	kopuk = max(kopuk, hd_sm(0.67, 0.72, ince * 0.5 + iri * 0.5 + (tur == 0 ? 0.10 * (1.0 - u) : 0.10 * u)));
	vec3 c = mix(vec3(0.004, 0.022, 0.14), vec3(0.008, 0.13, 0.70), hd_sm(0.36, 0.43, T));
	c = mix(c, vec3(0.02, 0.60, 1.30), hd_sm(0.55, 0.62, T));
	c = mix(c, vec3(0.35, 1.45, 1.75), hd_sm(0.66, 0.72, T));
	c = mix(c, vec3(2.0, 2.5, 2.6), kopuk);
	ALBEDO = c;
	ALPHA = a * mix(0.86, 1.0, kopuk);
}
