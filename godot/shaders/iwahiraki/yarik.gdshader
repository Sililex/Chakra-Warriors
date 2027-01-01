shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
// yerdeki yarık: koyu oyuk, içinde sönen aşı boyası ışık. cizgi 1: yol boyunca tek yarık, 0: ortadan dağılan çatlaklar
uniform float cizgi = 0.0;
instance uniform float kor = 1.0;
instance uniform float sol = 1.0;
instance uniform float tohum = 0.0;
float rnd(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float gur(vec2 p, float sar) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); float a = mod(i.y, sar), b = mod(i.y + 1.0, sar);
	return mix(mix(rnd(vec2(i.x, a)), rnd(vec2(i.x + 1.0, a)), f.x), mix(rnd(vec2(i.x, b)), rnd(vec2(i.x + 1.0, b)), f.x), f.y); }

void fragment() {
	vec2 p = (UV - 0.5) * 2.0;
	float n = gur(p * 5.0 + tohum * 30.0, 999.0) - 0.5, n2 = gur(p * 13.0 + 7.0, 999.0) - 0.5;
	float d = length(p), m;
	if (cizgi > 0.5) m = abs(p.x + n * 0.55 + n2 * 0.18) / 0.24 + smoothstep(0.75, 1.0, abs(p.y)) * 1.2;
	else {
		float a = atan(p.y, p.x) + n * 0.9 * d + n2 * 0.25, k = abs(fract(a / 6.28318 * 9.0 + tohum) - 0.5) * 2.0;
		m = (1.0 - k) * d * 5.2 / max(0.02, 1.0 - d) * 0.55;
		m = min(m, d * 5.0) + smoothstep(0.55, 0.85, d) * 1.2;
	}
	float oy = 1.0 - smoothstep(0.75, 1.0, m), ic = 1.0 - smoothstep(0.25, 0.60, m);
	ALBEDO = mix(vec3(0.030, 0.016, 0.012), mix(vec3(1.6, 0.30, 0.02), vec3(4.2, 2.3, 0.5), ic), clamp(ic * 1.4, 0.0, 1.0) * kor);
	ALPHA = oy * sol;
}
