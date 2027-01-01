shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_opaque;
// Katon: Akanebi boyası. UV.x = parça boyunca (0 baş, 1 uç), UV.y = enine.
// Boya: krem öz -> kehribar -> mercan -> erik; kenar yumuşak, uç fırça gibi yırtılır, sonda eriyerek biter.
uniform int tur = 0;          // 0 öz, 1 kurdele / yele, 2 yaprak, 3 yer dalgası
uniform float hiz = 2.2;
uniform float sik = 5.0;      // fırça izinin enine sıklığı
instance uniform float erime = 0.0;   // 0 bütün, 1 yok
instance uniform float isi = 0.0;
instance uniform float tohum = 0.0;
instance uniform float acil = 1.0;    // yaprak / dalga: ucun vardığı yer
varying vec3 yer;

float rnd(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float gur(vec2 p, float sar) {      // enine sar tekrarlı gürültü: damlanın dikişi görünmez
	vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	float y0 = mod(i.y, sar), y1 = mod(i.y + 1.0, sar);
	return mix(mix(rnd(vec2(i.x, y0)), rnd(vec2(i.x + 1.0, y0)), f.x), mix(rnd(vec2(i.x, y1)), rnd(vec2(i.x + 1.0, y1)), f.x), f.y);
}

void vertex() {
	yer = VERTEX;
	if (tur == 0) VERTEX += NORMAL * (gur(vec2(UV.x * 5.0 - TIME * 5.0, UV.y * 6.0), 6.0) - 0.4) * 0.30 * smoothstep(0.45, 0.85, UV.x);
	if (tur == 1) VERTEX += vec3(sin(UV.x * 9.0 - TIME * 13.0 + tohum), cos(UV.x * 8.0 - TIME * 11.0 + tohum), 0.0) * 0.16 * UV.x;
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float t = TIME * hiz + tohum * 7.0;
	float u = UV.x;
	float kay = gur(vec2(u * 3.0 - t * 0.8, UV.y * 4.0), 4.0) - 0.5;
	float iri = gur(vec2(u * 3.5 - t + kay, UV.y * sik + kay * 0.8), sik);
	float ince = gur(vec2(u * 8.0 - t * 1.8 + kay * 2.0, UV.y * sik * 3.0 + kay), sik * 3.0);
	float firca = iri * 0.65 + ince * 0.35;
	float kenar = 1.0;
	float T;
	float a = 1.0;
	if (tur == 0) {
		float bak = abs(dot(normalize(NORMAL), normalize(VIEW)));
		T = 0.22 + bak * 0.80 - u * 0.70 + (firca - 0.5) * 1.5;
		a = smoothstep(0.0, 0.16, firca + 0.55 - smoothstep(0.35, 1.0, u) * 1.1);
	} else {
		kenar = 1.0 - abs(UV.y * 2.0 - 1.0);
		if (tur == 3) kenar = 1.0;
		float uc = tur == 1 ? smoothstep(0.30, 1.0, u) : smoothstep(0.15, 1.0, u);
		float govde = kenar * 1.05 + (firca - 0.5) * 1.9 - uc * 0.62;
		if (tur == 3) govde = sin(3.1416 * clamp(u, 0.0, 1.0)) * 0.75 + (firca - 0.5) * 2.2 - 0.30;
		a = hd_sm(0.12, 0.20, govde);
		T = govde * 0.72 - u * 0.34 + 0.12;
	}
	if (tur >= 2) a *= 1.0 - smoothstep(acil - 0.12, acil, u);
	// eriyerek bitiş: delik kenarı son anda kor gibi parlar
	float er = firca - erime * 1.15 + 0.08;
	a *= hd_sm(0.0, 0.07, er);
	T += isi + (1.0 - smoothstep(0.05, 0.20, er)) * hd_ken((erime) - (0.02)) * 0.35;
	vec3 c = mix(vec3(0.16, 0.008, 0.050), vec3(1.45, 0.12, 0.020), smoothstep(0.06, 0.20, T));
	c = mix(c, vec3(2.7, 0.85, 0.02), smoothstep(0.34, 0.48, T));
	c = mix(c, vec3(6.5, 4.9, 1.3), smoothstep(0.66, 0.84, T));
	ALBEDO = c;
	ALPHA = clamp(a, 0.0, 1.0);
}
