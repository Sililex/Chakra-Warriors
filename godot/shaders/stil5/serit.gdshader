shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;
// sancak gibi ruzgar seridi: ust yuz acik, alt yuz koyu, kesik desen geriye akar, bosluk seklin parcasi
instance uniform float acil = 0.0; instance uniform float kok = 0.0; instance uniform float tohum = 0.0;
float rnd(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float gur(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(rnd(i), rnd(i + vec2(1, 0)), f.x), mix(rnd(i + vec2(0, 1)), rnd(i + vec2(1, 1)), f.x), f.y); }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float u = UV.x, v = UV.y, t = TIME * 5.5;
	{ hd_k *= (hd_ken((acil) - (u))); hd_k *= (hd_ken((u) - (kok))); }
	float k = 1.0 - abs(v * 2.0 - 1.0);
	float dal = gur(vec2(u * 5.0 - t * 0.6 + tohum * 30.0, tohum * 9.0)) - 0.5;
	float vv = v + dal * 0.10;
	float tel = gur(vec2(u * 3.2 - t + tohum * 20.0, vv * 15.0 + tohum * 40.0));      // boydan boya uzun teller
	float iri = gur(vec2(u * 6.0 - t * 1.3 + tohum * 11.0, vv * 3.5));
	float en = smoothstep(0.0, 0.50, acil - u + (tel - 0.5) * 0.30) * smoothstep(0.0, 0.40, u - kok + 0.03);
	float g = tel * 1.25 + iri * 0.60 + k * 0.42 * en - 1.24 - (1.0 - en) * 0.75;
	float on = hd_sm(0.0, 0.03, 0.045 * smoothstep(0.15, 0.8, en) * smoothstep(0.30, 0.55, iri) - abs(v - 0.90));   // hizli on kenar cizgisi
	float perde = smoothstep(-0.50, 0.10, g) * 0.16 * en * smoothstep(0.0, 0.25, k);
	float ana = hd_sm(0.0, 0.05, g);
	vec3 c = FRONT_FACING ? mix(vec3(0.20, 0.52, 0.50), vec3(1.5, 1.9, 1.8), hd_sm(0.05, 0.16, g)) : mix(vec3(0.04, 0.17, 0.22), vec3(0.30, 0.68, 0.64), smoothstep(0.08, 0.20, g));
	ALBEDO = mix(c, vec3(2.0, 2.3, 2.2), on);
	ALPHA = max(max(ana * 0.92, perde), on);
	if (ALPHA < 0.01) discard;
	if (hd_k < 0.01) { discard; }
	ALPHA *= hd_k;
}
