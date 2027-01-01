shader_type spatial;
render_mode unshaded, cull_back;
// Doton: Iwahiraki kayası: boyanmış üç ton, yatay katman çizgileri, dipten sızan aşı boyası ışık
instance uniform float sicak = 0.0;
instance uniform float tohum = 0.0; instance uniform float sonum = 0.0;
varying vec3 yer;
varying vec3 dn;
float rnd(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float gur(vec2 p, float sar) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); float a = mod(i.y, sar), b = mod(i.y + 1.0, sar);
	return mix(mix(rnd(vec2(i.x, a)), rnd(vec2(i.x + 1.0, a)), f.x), mix(rnd(vec2(i.x, b)), rnd(vec2(i.x + 1.0, b)), f.x), f.y); }

void vertex() { yer = VERTEX; dn = normalize(mat3(MODEL_MATRIX) * NORMAL); }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	{ hd_k *= ((sonum > 0.0) ? hd_ken((gur(yer.xy * 3.0 + yer.z, 999.0)) - (sonum * 1.02)) : 1.0); }
	vec3 n = normalize(dn);
	float isik = dot(n, normalize(vec3(0.45, 0.80, 0.35))) + (gur(yer.xy * 2.6 + tohum * 20.0, 999.0) - 0.5) * 0.35;
	float us = smoothstep(0.0, 3.0, yer.y) * 0.16;
	vec3 c = mix(vec3(0.060, 0.030, 0.028), vec3(0.235, 0.115, 0.060), hd_sm(-0.42, -0.36, isik + us));
	c = mix(c, vec3(0.42, 0.235, 0.115), hd_sm(0.20, 0.26, isik + us));
	c = mix(c, vec3(0.80, 0.55, 0.29), hd_sm(0.66, 0.72, isik + us));
	float kat = gur(vec2(yer.y * 3.4 + tohum * 9.0, yer.x * 0.7 + yer.z * 0.7), 999.0);
	c *= mix(1.0, 0.66, hd_sm(0.60, 0.64, kat) * (1.0 - hd_sm(0.70, 0.74, kat)));
	float yatay = yer.x + yer.z * 0.7;
	float ts = abs(fract(yatay * 0.55 + tohum) - 0.5) * 0.34 + abs(fract(yatay * 1.7) - 0.5) * 0.10;
	float ky = yer.y * 0.85 + ts;
	float sr = floor(ky);
	float tab = abs(fract(ky) - 0.5) * 2.0;
	float kx = yatay * 0.75 + sr * 0.37 + abs(fract(ky * 2.0) - 0.5) * 0.25;
	float derz = abs(fract(kx) - 0.5) * 2.0;
	float var_ = step(0.45, fract(sin((floor(kx) + sr * 17.0) * 12.9898) * 43758.5));
	float cat = min(1.0 - tab, mix(1.0, 1.0 - derz, var_));
	c = mix(vec3(0.085, 0.042, 0.032), c, hd_sm(0.018, 0.040, cat));
	c = mix(c, c * 1.45, hd_sm(0.040, 0.050, cat) * (1.0 - hd_sm(0.075, 0.095, cat)));
	float h = yer.y + (gur(yer.xz * 5.0 + yer.y, 999.0) - 0.5) * 0.5;
	ALBEDO = c;
	if (hd_k < 0.5) { discard; }
}
