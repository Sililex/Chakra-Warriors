shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
// Akanebi'nin yerde bıraktığı yanık: kömür lekesi + soğuyan kor damarları
instance uniform float kor = 1.0;
instance uniform float sol = 1.0;
float rnd(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float gur(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(rnd(i), rnd(i + vec2(1, 0)), f.x), mix(rnd(i + vec2(0, 1)), rnd(i + vec2(1, 1)), f.x), f.y); }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	vec2 p = (UV - 0.5) * 2.0;
	float d = length(p);
	float n = gur(p * 4.0 + 9.0) * 0.6 + gur(p * 11.0) * 0.4;
	float leke = smoothstep(0.0, 0.35, 0.95 - d - n * 0.55);
	float damar = 1.0 - hd_sm(0.0, 0.10, abs(gur(p * 5.0 + n * 1.5 + 31.0) - 0.5));
	float sicak = damar * smoothstep(0.85, 0.15, d + n * 0.3) * kor;
	ALBEDO = mix(vec3(0.018, 0.011, 0.012), mix(vec3(1.2, 0.12, 0.03), vec3(2.6, 1.2, 0.1), kor), clamp(sicak, 0.0, 1.0));
	ALPHA = leke * 0.88 * sol;
}
