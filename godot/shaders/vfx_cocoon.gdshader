shader_type spatial;
render_mode blend_mix, unshaded, cull_back, depth_draw_never;
// Hijutsu: Mushimayu (anime): kullanıcıyı saran yarı saydam, soluk mavi-beyaz ipek koza — kenarları parlar, ipeksi dikey lifler,
// alttan yukarı örülerek kapanır (grow), içindeki kullanıcı görünür.
uniform float grow = 1.0;       // 0..1 örülme (mesh yüksekliği oranı)
uniform float height = 2.0;
uniform float t = 0.0;
uniform vec3 silk : source_color = vec3(0.78, 0.88, 1.0);
uniform vec3 glow : source_color = vec3(0.55, 0.75, 1.0);
varying vec3 lp;

float hash(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float vn(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void vertex() {
	// kozanın yüzeyi düzgün kabuk değil: ipek demetleri hafif kabarık/çökük
	float a = atan(VERTEX.x, VERTEX.z);
	VERTEX += NORMAL * ((vn(vec2(a * 3.0, VERTEX.y * 2.5)) - 0.5) * 0.09 + sin(a * 9.0 + VERTEX.y * 4.0) * 0.012);
	lp = VERTEX;
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float h01 = (lp.y + height * 0.5) / height;
	float edge = vn(vec2(atan(lp.x, lp.z) * 5.0, t * 0.5)) * 0.08;
	{ hd_k *= (hd_ken((grow + edge) - (h01))); }
	float a = atan(lp.x, lp.z);
	// ipek lifleri: çevre boyunca sık, dikeyde uzun çizgiler (hafif sarmal)
	float fib = vn(vec2(a * 22.0 + lp.y * 1.6, lp.y * 1.2 + t * 0.15));
	float fib2 = vn(vec2(a * 55.0 - lp.y * 2.0, lp.y * 3.0));
	float fres = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.2);
	float top_band = hd_sm(0.08, 0.0, grow - h01) * hd_ken((0.999) - (grow));   // örülen kenar parlak
	vec3 col = mix(silk, vec3(1.0), fib2 * 0.35);
	col = mix(col, glow, fres * 0.6);
	ALBEDO = col + glow * top_band * 0.6;
	ALPHA = clamp(0.14 + fres * 0.62 + fib * 0.16 + fib2 * 0.08 + top_band * 0.4, 0.0, 0.9);
	if (hd_k < 0.01) { discard; }
	ALPHA *= hd_k;
}
