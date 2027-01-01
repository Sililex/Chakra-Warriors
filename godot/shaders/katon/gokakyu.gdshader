shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, fog_disabled;
// Katon: Gōkakyū alevi. Aynı gövde iç içe katmanlar hâlinde çizilir: katman 0 sıcak çekirdek, üsttekiler akan diller (aralarından iç görünür).
// Biçim Blender'dan gelir (köşede hız, ısı, çukur); burada yalnız boya:
// akış boyunca uzayan lekeler + topak derzleri + siluete doğru koyulaşan 4 ton.
instance uniform float ara = 0.0;       // son kareden bu yana geçen süre: köşeler hızıyla akar (60 FPS)
instance uniform float isi = 0.0;       // topluca ısıt / soğut
instance uniform float yirt = 0.0;      // 0 bütün .. 1 yok: sönerken delik delik yırtılır
instance uniform float tohum = 0.0;
instance uniform float katman = 0.0;    // 0 gövde .. 1 en dış diller
uniform float dil_boy = 0.28;           // dış katmanın gövdeden uzaklığı (yarıçap = 1)
uniform int akis = 0;                   // 0 top (ileri eksen) 1 nefes 2 patlama (dışa) 3 yer alevi (yukarı)
uniform vec3 c_beyaz = vec3(1.0);
uniform vec3 c_sari = vec3(1.0, 0.8, 0.2);
uniform vec3 c_turuncu = vec3(1.0, 0.4, 0.05);
uniform vec3 c_kizil = vec3(0.7, 0.1, 0.02);
uniform vec3 c_kor = vec3(0.1, 0.02, 0.02);
varying vec3 vp;

float h31(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float gur(vec3 p) {
	vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h31(i), h31(i + vec3(1,0,0)), f.x), mix(h31(i + vec3(0,1,0)), h31(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(h31(i + vec3(0,0,1)), h31(i + vec3(1,0,1)), f.x), mix(h31(i + vec3(0,1,1)), h31(i + vec3(1,1,1)), f.x), f.y), f.z);
}

vec3 yatis(vec3 p) {     // dillerin yattığı yön
	if (akis == 0) return vec3(0.0, 0.25, 1.25);
	if (akis == 1) return vec3(0.0, 0.1, 0.5);
	if (akis == 2) return normalize(p + vec3(0.0, 1.1, 0.0)) * 0.6 + vec3(0.0, 0.9, 0.0);
	return vec3(0.0, 1.5, 0.0);
}

void vertex() {
	vec3 hiz = vec3(UV.x, UV2.x, UV.y - 1.0);
	VERTEX += hiz * ara;
	vp = VERTEX;
	float kalin = smoothstep(0.05, 0.6, COLOR.b);
	VERTEX += NORMAL * (gur(VERTEX * 5.0 + vec3(0.0, -TIME * 5.0, tohum)) - 0.5) * 0.06 * (1.0 - kalin);
	VERTEX += (NORMAL * 0.75 + yatis(vp)) * katman * dil_boy * (0.35 + 0.65 * kalin);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float t = TIME;
	vec3 q;
	if (akis == 0) {
		float a = vp.z * 0.8 - t * 1.1;
		mat2 r = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a)));
		q = vec3(r * vp.xy * 3.4, vp.z * 1.15 - t * 3.4);
	} else if (akis == 1) {
		float a = vp.z * 1.3 + t * 3.0;
		mat2 r = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a)));
		q = vec3(r * (vp.xy / (0.22 - vp.z * 0.26)) * 1.7, vp.z * 1.5 + t * 8.0);
	} else if (akis == 2) {
		vec3 d = vp + vec3(0.0, 1.1, 0.0);
		float u = length(d);
		q = d / max(u, 0.05) * (9.0 + u * 1.8) + vec3(0.0, -t * 3.2, 0.0);
	} else {
		q = vec3(vp.x * 6.5, vp.y * 2.2 - t * 4.2, vp.z * 6.5);
	}
	q += tohum * 17.0;
	vec3 kay = vec3(gur(q * 0.7 + 5.0), gur(q * 0.7 + 23.0), gur(q * 0.7 + 41.0)) - 0.5;
	float n1 = gur(q + kay * 2.4);
	float n2 = gur(q * 2.3 + kay * 4.0 + 11.0);
	float lif = 1.0 - abs(gur(q * 1.5 + kay * 3.0 + 31.0) * 2.0 - 1.0);     // ince alev çizgileri
	float leke = n1 * 0.62 + n2 * 0.38;
	float bak = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	if (katman > 0.0) {
		float esik = 0.80 - 0.42 * (1.0 - katman) * (1.0 - katman);       // yukarı çıktıkça koni gibi daralır: ucu sivri dil
		esik += smoothstep(0.42, 0.08, bak) * 0.22;                        // yandan görünen katmanlar tarak gibi dizilmesin
		{ hd_k *= (hd_ken((leke) - (esik))); }
	}
	{ hd_k *= ((yirt > 0.0) ? hd_ken((n1 * 0.6 + n2 * 0.4) - (yirt * 1.05 - 0.05)) : 1.0); }
	// ısı: yaş + lekeler; ortası kor gibi parlak, siluete ve derzlere doğru turuncu-kızıl
	float T = COLOR.r + isi + (leke - 0.5) * 1.25 + (bak - 0.62) * 0.75 - smoothstep(0.5, 0.95, COLOR.g) * 0.4;
	T -= smoothstep(0.80, 0.97, lif) * 0.30;
	T -= katman * 0.44;
	T += (n2 - 0.42) * 1.2 * (1.0 - smoothstep(0.15, 0.55, T));   // arkadan bakınca kuyruk düz turuncu kalmasın
	T = max(T, min(COLOR.r + isi, 0.12));
	vec3 c = mix(c_kor, c_kizil, hd_sm(-0.12, -0.02, T));
	c = mix(c, c_turuncu, smoothstep(0.16, 0.30, T));
	c = mix(c, c_sari, smoothstep(0.50, 0.68, T));
	c = mix(c, c_beyaz, smoothstep(0.90, 1.12, T));
	ALBEDO = c;
	if (hd_k < 0.5) { discard; }
}
