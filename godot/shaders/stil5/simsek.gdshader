shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
// ana kanal sabit, yan dallar sirayla yenilenir; beyaz ince oz, mavi govde, lacivert centik
instance uniform float acil = 0.0; instance uniform float kok = 0.0; instance uniform float tohum = 0.0; instance uniform float guc = 1.0;
float rnd(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float u = UV.x, a = abs(UV.y * 2.0 - 1.0), kare = floor(TIME * 13.0);
	{ hd_k *= (hd_ken((acil) - (u))); hd_k *= (hd_ken((u) - (kok))); }
	float yan = rnd(vec2(floor(u * 13.0) + tohum * 40.0, kare));
	float w = mix(1.0, 0.45, hd_ken((yan) - (0.62))) * guc * hd_sm(0.0, 0.12, acil - u + 0.02) * hd_sm(0.0, 0.10, u - kok + 0.02);
	{ hd_k *= (hd_ken((w) - (a))); }
	float r = a / max(w, 0.01);
	vec3 c = mix(vec3(3.2, 4.2, 5.0), vec3(0.16, 0.85, 2.7), hd_sm(0.26, 0.34, r));
	c = mix(c, vec3(0.035, 0.05, 0.42), hd_sm(0.72, 0.80, r));
	ALBEDO = mix(c, vec3(4.2, 4.8, 5.0), hd_sm(0.10, 0.0, acil - u) * hd_ken((0.7) - (r)));
	if (hd_k < 0.5) { discard; }
}
