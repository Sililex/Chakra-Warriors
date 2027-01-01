shader_type spatial;
render_mode blend_mix, cull_back, depth_draw_opaque, diffuse_toon, specular_disabled;
// Bedene sarılan kum katmanı (material_overlay: skinli gövdeyi izler). Ayaktan reveal_h yüksekliğine kadar görünür
// (Sabaku Kyū: boyunda durur, baş dışarıda; Suna no Yoroi: tüm beden). Taneli kum + koyu çatlak çizgileri (anime).
uniform float reveal_h = 0.0;   // mesh kökünden (ayak) görünen yükseklik
uniform float top_h = 9.0;      // en üst sınır (boyun)
uniform float ayak_y = 0.0;      // ayağın dünya yüksekliği (kafa ayrı parça: kendi köküne göre ölçülünce hep kaplanıyordu)
uniform float inflate = 0.03;   // bedenin biraz dışında (kalınlık)
uniform float crack = 1.0;      // çatlak yoğunluğu
uniform vec3 sand : source_color = vec3(0.788, 0.624, 0.396);
uniform vec3 dark : source_color = vec3(0.502, 0.329, 0.216);
uniform vec3 acik : source_color = vec3(0.957, 0.831, 0.608);
uniform vec4 isabet[4];          // dünya konumu + yarıçap: yalnız vurulan bölge çokgen çokgen açılır
uniform vec4 ruzgar = vec4(0.0); // xyz yön, w açık: rüzgâr alan yüz kalın kumla silinir, öbür yan hatları gösterir
uniform float selfglow = 0.0;   // kendi başına duran kum kütlesi (Sabaku Fuyū): gölgede kararmasın

varying vec3 wpos;
varying float hloc;
varying vec3 wn;

float hash(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float vnoise(vec3 p) {
	vec3 i = floor(p); vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1,0,0)), f.x), mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), f.x), mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), f.x), f.y), f.z);
}
// hücre kenarı (çatlak)
float cells(vec3 p) {
	vec3 i = floor(p); vec3 f = fract(p);
	float d1 = 9.0; float d2 = 9.0;
	for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) {
		vec3 o = vec3(float(x), float(y), float(z));
		vec3 r = o + vec3(hash(i + o), hash(i + o + 7.1), hash(i + o + 3.3)) - f;
		float d = dot(r, r);
		if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) { d2 = d; }
	}
	return sqrt(d2) - sqrt(d1);
}

void vertex() {
	wn = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	VERTEX += NORMAL * (inflate + ruzgar.w * 0.045 * smoothstep(0.0, 0.8, dot(wn, ruzgar.xyz)));
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	hloc = wpos.y - ayak_y;
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
uint hd_u(vec3 hd_vp) { uvec3 hd_vq = floatBitsToUint(hd_vp + vec3(0.5)); uint hd_vh = (hd_vq.x * 1597334677u) ^ ((hd_vq.y ^ (hd_vq.y >> 15u)) * 3812015801u) ^ ((hd_vq.z ^ (hd_vq.z >> 13u)) * 2798796415u); hd_vh = (hd_vh ^ (hd_vh >> 15u)) * 2246822519u; hd_vh = (hd_vh ^ (hd_vh >> 13u)) * 3266489917u; return hd_vh ^ (hd_vh >> 16u); }
float hd_c(vec3 hd_vi) { return float(hd_u(hd_vi) >> 8u) / 16777216.0; }
float hd_g(vec3 hd_vp) { vec3 hd_vi = floor(hd_vp), hd_vf = hd_vp - hd_vi; hd_vf = hd_vf * hd_vf * (3.0 - 2.0 * hd_vf); return clamp((mix(mix(mix(hd_c(hd_vi), hd_c(hd_vi + vec3(1.0, 0.0, 0.0)), hd_vf.x), mix(hd_c(hd_vi + vec3(0.0, 1.0, 0.0)), hd_c(hd_vi + vec3(1.0, 1.0, 0.0)), hd_vf.x), hd_vf.y), mix(mix(hd_c(hd_vi + vec3(0.0, 0.0, 1.0)), hd_c(hd_vi + vec3(1.0, 0.0, 1.0)), hd_vf.x), mix(hd_c(hd_vi + vec3(0.0, 1.0, 1.0)), hd_c(hd_vi + vec3(1.0, 1.0, 1.0)), hd_vf.x), hd_vf.y), hd_vf.z) - 0.5) * 1.5 + 0.5, 0.0, 1.0); }
float hd_e3(vec3 hd_vp) { return hd_g(hd_vp) * 0.68 + hd_g(hd_vp * 2.3 + vec3(7.0)) * 0.32; }
float hd_e2(vec2 hd_vp) { return hd_e3(vec3(hd_vp, 0.37)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float edge = vnoise(wpos * 6.0) * 0.08;   // yükselen kumun kenarı düz çizgi olmasın
	{ hd_k *= (hd_ken((min(reveal_h, top_h) + edge) - (hloc))); }
	vec3 lp = wpos - MODEL_MATRIX[3].xyz;
	float g = vnoise(wpos * 40.0) * 0.5 + vnoise(wpos * 9.0) * 0.5;
	float is = clamp(dot(wn, normalize(vec3(0.35, 0.85, 0.40))) * 0.5 + 0.5, 0.0, 1.0);
	vec3 col = mix(dark, sand, smoothstep(0.15, 0.60, is * 0.75 + g * 0.45));
	col = mix(col, acik, smoothstep(0.75, 1.15, is * 0.75 + g * 0.45));
	float c = cells(wpos * 9.0);
	col = mix(col, dark * 0.9, (1.0 - hd_sm(0.0, 0.05, c)) * crack);
	for (int k = 0; k < 4; k++) {
		if (isabet[k].w > 0.001) {
			float d = distance(wpos, isabet[k].xyz);
			float r = isabet[k].w;
			float cc = cells(wpos * 13.0);
			float ic = 1.0 - smoothstep(r * 0.55, r, d);
			{ hd_k *= ((cc * 0.9 < ic * 0.62 - 0.05) ? hd_ken((d) - (r)) : 1.0); }
			{ hd_k *= (hd_ken((d) - (r * 0.42 + 0.06 * hd_e3((wpos * 13.0)*0.55)))); }
			col = mix(col, dark * 0.6, ic * (1.0 - smoothstep(0.0, 0.16, cc)));
		}
	}
	float band = hd_sm(0.12, 0.0, min(reveal_h, top_h) - hloc);
	col = mix(col, dark, band * 0.5);
	ALBEDO = col;
	if (ruzgar.w > 0.5) {
		ALPHA = mix(0.50, 1.0, smoothstep(-0.25, 0.35, dot(wn, ruzgar.xyz) + (g - 0.5) * 0.5));
	}
	EMISSION = col * selfglow;
	ROUGHNESS = 1.0;
	if (hd_k < 0.01) { discard; }
	ALPHA *= hd_k;
}
