shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// Boyali kutle: her teknik kendi degerlerini verir. Kose rengi R kokten uca, G evre, B katman, A yurume sirasi
uniform vec3 koyu; uniform vec3 orta; uniform vec3 acik; uniform vec3 uc_renk;
uniform vec2 sik = vec2(3.0, 6.0);     // firca izinin boyu ve eni
uniform float kontrast = 1.5;
uniform float yirt = 0.55;             // uca dogru yirtilma
uniform float damar = 0.0;             // mat kabukta parlak yarik (yag, kor)
uniform float kontur = 0.10;           // kesilen kenarda koyu cizgi
uniform float soguma = 0.26;
uniform float faz = 1.0;                // 0: parcadan parcaya kesintisiz desen (boyun halkalari)
uniform float delik = 0.0;              // golgeli bosluklar: sekil dolu kabuk gibi durmasin
instance uniform float sonum = 0.0; instance uniform float isi = 1.0; instance uniform float akis = 2.6; instance uniform float dalga = 0.06;
instance uniform float salinim = 0.1; instance uniform float kivir = 0.0; instance uniform float ton_kay = 0.0; instance uniform float evre = 0.0;
instance uniform float yuru = 2.0;
varying vec4 vc; varying vec3 dn;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
void vertex() {
	vc = COLOR; float r = vc.r, t = TIME + (vc.g * faz) * 7.0 + evre;
	VERTEX += NORMAL * (n3(VERTEX * 3.0 - vec3(0.0, 0.0, t * akis)) - 0.5) * dalga * (0.35 + r);
	VERTEX.x += sin(t * 9.0 + r * 5.0) * salinim * r * r;
	VERTEX.y += cos(t * 7.3 + r * 4.0 + 1.3) * salinim * r * r + kivir * r * r;
	dn = normalize(mat3(MODEL_MATRIX) * NORMAL);
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float r = vc.r, t = TIME + (vc.g * faz) * 7.0 + evre;
	float iri = n3(vec3(UV.x * sik.x - t * akis * 0.55, UV.y * sik.y, (vc.g * faz) * 9.0));
	float ince = n3(vec3(UV.x * sik.x * 1.7 - t * akis * 0.935, UV.y * sik.y * 3.0 + iri * 1.5, (vc.g * faz) * 5.0));
	ince = mix(ince, 0.5, smoothstep(0.35, 0.95, fwidth(UV.y) * sik.y * 3.0));   // telden ince kalan ayrıntı ortalamaya döner
	float f = iri * 0.66 + ince * 0.34;
	float d = 0.20 + f - delik - r * r * yirt - sonum * 1.25;
	{ hd_k *= (hd_ken((d) - (0.0))); hd_k *= (hd_ken((yuru + (iri - 0.5) * 0.08) - (vc.a))); }
	vec3 n = normalize(dn) * (FRONT_FACING ? 1.0 : -1.0);
	float T = 0.44 + 0.24 * dot(n, normalize(vec3(0.35, 0.85, 0.40))) + (f - 0.5) * kontrast + (vc.b - 0.5) * 0.45 - r * 0.22 + ton_kay - (1.0 - isi) * soguma;
	vec3 c = mix(koyu, orta, hd_sm(0.24, 0.29, T));
	c = mix(c, acik, hd_sm(0.64, 0.69, T));
	c = mix(c, uc_renk, hd_sm(0.93, 0.98, T));
	float yr = abs(iri - 0.5);
	c = mix(c, mix(acik, uc_renk, hd_sm(0.030, 0.010, yr)), damar * (1.0 - hd_sm(0.045, 0.055, yr)) * smoothstep(0.15, 0.45, isi));
	ALBEDO = mix(koyu, c, smoothstep(kontur * 0.4, kontur, d));
	if (hd_k < 0.5) { discard; }
}
