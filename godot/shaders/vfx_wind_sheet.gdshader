// Anime rüzgâr perdesi: yumuşak kenarlı, yarı saydam beyaz-mavimsi akış; içinde boyuna akan parlak çizgiler.
// VfxTrail kurdelesine giyilir. UV.x 0=baş 1=kuyruk, UV.y enine. Sert kenar / geometrik kabuk görünmez.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, blend_mix;

uniform vec4 tint : source_color = vec4(0.86, 0.95, 1.0, 1.0);
uniform vec4 line_col : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform float opacity = 0.55;
uniform float lines = 9.0;
uniform float speed = 5.0;

float hash(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float vn(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), u.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), u.x), u.y);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float x = UV.x;
	float y = UV.y * 2.0 - 1.0;
	// perde kuyruğa doğru incelir, kenarları dalgalı ve yumuşak
	float wob = (vn(vec2(x * 5.0 - TIME * speed * 0.6, 3.1)) - 0.5) * 0.35;
	float half_w = mix(1.0, 0.25, x);
	float v = abs(y - wob) / half_w;
	{ hd_k *= (hd_ken((1.0) - (v))); }
	float edge = 1.0 - smoothstep(0.35, 1.0, v);
	// boyuna akan çizgiler (anime hız/akım çizgisi)
	float l = vn(vec2(x * 2.5 - TIME * speed, (y - wob) * lines));
	float streak = smoothstep(0.55, 0.85, l);
	// baş yumuşak açılır, kuyruk söner
	float fade = hd_sm(0.0, 0.08, x) * (1.0 - smoothstep(0.45, 1.0, x));
	vec3 c = mix(tint.rgb, line_col.rgb, streak);
	ALBEDO = c;
	ALPHA = COLOR.a * opacity * fade * edge * (0.35 + 0.65 * streak) * tint.a;
	if (hd_k < 0.01) { discard; }
	ALPHA *= hd_k;
}
