// Kurdele iz (mermi arkası): uç beyaz-sıcak, kuyruğa doğru renk ve incelme; sert kenarlı bantlar. UV.x 0=baş 1=kuyruk.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, blend_mix;

uniform vec4 c_head : source_color = vec4(1.0, 1.0, 0.9, 1.0);
uniform vec4 c_mid : source_color = vec4(1.0, 0.6, 0.15, 1.0);
uniform vec4 c_tail : source_color = vec4(0.7, 0.15, 0.05, 1.0);
uniform float additive = 0.0;

float hash(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float vn(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), u.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), u.x), u.y);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float x = UV.x;
	float v = abs(UV.y * 2.0 - 1.0);
	float n = vn(vec2(x * 8.0 - TIME * 6.0, UV.y * 3.0));
	float width = (1.0 - x) * (0.75 + 0.25 * n);
	{ hd_k *= (hd_ken((width) - (v))); }
	vec3 c = mix(mix(c_tail.rgb, c_mid.rgb, hd_ken((0.55) - (x))), c_head.rgb, hd_ken((0.2) - (x)));
	c = mix(c, c * (0.75), hd_ken((v) - (width * 0.75)));
	ALBEDO = c * (1.0 + additive);
	ALPHA = COLOR.a * (1.0 - smoothstep(0.8, 1.0, x));
	if (hd_k < 0.01) { discard; }
	ALPHA *= hd_k;
}
