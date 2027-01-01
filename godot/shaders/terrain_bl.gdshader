// YENİ DÜNYA zemin (Blender biyom dokuları). Karışım: köşe rengi R = orman zemini, G = toprak yol, B = çakıl / ıslak kıyı,
// A = yosun (0 = yok); kalan = kısa çimen. Kenar geçişi yükseklik dokusuyla (çimen yolun taşlarının arasına sızar, düz bulanık geçiş yok).
// Tekrar gizleme: iki ölçekli örnek + büyük ölçekli ton lekesi. Dik yamaçta (>35°) ayrı kaya dokusu.
shader_type spatial;
render_mode diffuse_toon;

uniform sampler2D t_grass : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_forest : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_path : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_gravel : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_moss : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_rock : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D h_grass : filter_linear_mipmap, repeat_enable;
uniform sampler2D h_path : filter_linear_mipmap, repeat_enable;
uniform sampler2D h_gravel : filter_linear_mipmap, repeat_enable;
uniform sampler2D n_path : hint_normal, filter_linear_mipmap, repeat_enable;
uniform float tile = 5.0;

varying vec3 wp;
varying vec3 wn;

float h21(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float vn(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }

vec3 tex2(sampler2D s, vec2 p) {
	// iki ölçek, ikincisi döndürülmüş: tekrar deseni kırılır
	vec2 q = mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)) * p * 0.37 + 0.31;
	return mix(texture(s, p).rgb, texture(s, q).rgb, 0.35);
}

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	vec2 uv = wp.xz / tile;
	vec3 g = tex2(t_grass, uv);
	float big = vn(wp.xz / 60.0) * 0.6 + vn(wp.xz / 17.0) * 0.4;
	g *= mix(0.88, 1.1, big);
	g = mix(g, g * vec3(1.06, 1.0, 0.82), smoothstep(0.62, 0.8, vn(wp.xz / 35.0 + 9.0)) * 0.6);   // güneşte sararmış lekeler
	vec3 col = g;
	float hg = texture(h_grass, uv).r;
	// yükseklik tabanlı karışım: w (köşe ağırlığı) + doku yüksekliği farkı
	float wf = COLOR.r;
	float wpth = COLOR.g;
	float wgr = COLOR.b;
	float wms = COLOR.a;
	vec3 f = tex2(t_forest, uv * 0.8);
	f = mix(f * 1.15, g * 0.8, 0.3);   // orman zemini: çimenle bağlı, koyu kahve leke olmasın
	col = mix(col, f, smoothstep(0.4, 0.6, wf + (0.5 - hg) * 0.3));
	vec3 ms = tex2(t_moss, uv);
	col = mix(col, ms, smoothstep(0.4, 0.6, wms + (0.5 - hg) * 0.3));
	float hp = texture(h_path, uv * 0.9).r;
	vec3 pth = tex2(t_path, uv * 0.9);
	col = mix(col, pth, smoothstep(0.42, 0.58, wpth + (hp - hg) * 0.35));
	float hv = texture(h_gravel, uv * 1.4).r;
	vec3 gv = tex2(t_gravel, uv * 1.4);
	col = mix(col, gv, smoothstep(0.42, 0.58, wgr + (hv - hg) * 0.4));
	// dik yamaç: kaya
	float steep = hd_sm(0.78, 0.66, wn.y);
	vec3 rk = texture(t_rock, vec2(wp.x + wp.z, wp.y) / 8.0).rgb;
	col = mix(col, rk, steep);
	ALBEDO = col;
	ROUGHNESS = 0.95;
	SPECULAR = 0.1;
}
