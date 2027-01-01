shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;
// Fuuton: Usuginu boyası. Hava görünmez; görünen yalnız ince ipek telleri: sedef beyazı, içte soluk nane, bir kenarda ince çivit çizgi.
uniform float hiz = 2.6;
uniform float sik = 9.0;
uniform float dolu = 0.5;
instance uniform float erime = 0.0;
instance uniform float tohum = 0.0;
instance uniform float acil = 1.2;
float rnd(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float gur(vec2 p, float sar) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); float a = mod(i.y, sar), b = mod(i.y + 1.0, sar);
	return mix(mix(rnd(vec2(i.x, a)), rnd(vec2(i.x + 1.0, a)), f.x), mix(rnd(vec2(i.x, b)), rnd(vec2(i.x + 1.0, b)), f.x), f.y); }

void vertex() { VERTEX += NORMAL * sin(UV.x * 11.0 - TIME * 12.0 + tohum * 6.0) * 0.07 * UV.x; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float u = UV.x, v = UV.y, t = TIME * hiz + tohum * 9.0;
	float iri = gur(vec2(u * 2.2 - t, v * 3.0 + tohum * 5.0), 64.0);
	float tel = gur(vec2(u * 2.4 - t * 1.4, v * sik + iri * 1.6), 256.0);
	float kenar = 1.0 - abs(v * 2.0 - 1.0);
	float uc = smoothstep(0.0, 0.16, u) * (1.0 - smoothstep(0.62, 1.0, u));
	float g = tel * 1.15 + iri * 0.75 + kenar * 0.25 - 1.32 + dolu * 0.75 - (1.0 - uc) * 0.75 - erime * 1.2;
	g -= smoothstep(acil - 0.2, acil, u) * 2.0;
	float ana = hd_sm(0.0, 0.10, g);
	float perde = smoothstep(-0.75, 0.25, g) * 0.20 * uc * (1.0 - erime);                 // tellerin arasındaki ince tül
	float cizgi = hd_sm(0.05, 0.09, v) * (1.0 - hd_sm(0.13, 0.17, v)) * hd_sm(0.32, 0.42, iri) * uc * (1.0 - smoothstep(0.4, 0.8, erime));
	vec3 c = mix(vec3(0.22, 0.66, 0.66), vec3(2.1, 2.3, 2.2), smoothstep(0.08, 0.42, g));
	c = mix(c, vec3(0.03, 0.09, 0.34), cizgi);
	ALBEDO = c;
	ALPHA = clamp(max(max(ana * 0.88, perde), cizgi * 0.9), 0.0, 1.0);
}
