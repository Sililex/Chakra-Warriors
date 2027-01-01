shader_type spatial;
// Anime C3 patlaması: düz turuncu küre üstünde koyu turuncu benek lekeleri (cel, iki ton), kenarda sarı parlama,
// ekvatorda ince beyaz şok halkası çizgisi. Lekeler yavaşça kayar.
render_mode unshaded, blend_mix, depth_draw_opaque, cull_back;

uniform vec4 base_col : source_color = vec4(1.0, 0.66, 0.12, 1.0);
uniform vec4 spot_col : source_color = vec4(0.93, 0.42, 0.04, 1.0);
uniform vec4 rim_col : source_color = vec4(1.0, 0.92, 0.55, 1.0);
uniform float alpha = 1.0;

varying vec3 lp;

float hash(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }

float noise(vec3 x) {
	vec3 i = floor(x);
	vec3 f = fract(x);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	lp = normalize(VERTEX);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	vec3 q = lp * 3.2 + vec3(0.0, TIME * 0.25, 0.0);
	float n = noise(q) * 0.65 + noise(q * 2.3) * 0.35;
	vec3 col = mix(base_col.rgb, spot_col.rgb, hd_ken((n) - (0.56)));
	float fres = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	col = mix(col, rim_col.rgb, hd_ken((fres) - (0.82)) * 0.8);
	float ring = 1.0 - hd_sm(0.0, 0.025, abs(lp.y + 0.05));
	col = mix(col, vec3(1.0), ring * 0.9);
	ALBEDO = col;
	ALPHA = alpha;
}
