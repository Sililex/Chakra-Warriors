shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
// Üretildi: plan/blender/suiton/shader_uret.py. Kırağı (Shimogakure): soluk mavimsi beyaz; yüzü küçük kristal yüzeylere bölünmüş (her yüzey ayrı parlaklık), arada göz kırpan beyaz parıltılar; perde ve sis yarı saydam, aşağı kayan ince dikey çizgili. boya: leke, kontur eşiği, çizgi kalınlığı, köpük eşiği; ek: kristal sıklığı, dikey çizgi sıklığı (0 = yok), saydamlık (1 = katı), parıltı
instance uniform float ara = 0.0;
instance uniform float isi = 0.0;
instance uniform float yirt = 0.0;
instance uniform float tohum = 0.0;
instance uniform float katman = 0.0;
uniform float dil_boy = 0.28;
uniform int akis = 0;                       // 0 eksen boyunca, 1 merkezden dışa, 2 gövde omurgası boyunca (UV2.y)
uniform vec3 eksen = vec3(0.0, 0.0, 1.0);   // akışın gittiği yön (0) / merkez (1)
uniform vec4 sik = vec4(3.4, 1.15, 3.4, 0.8);   // enine sıklık, boyuna sıklık, akış hızı, burgu
uniform vec4 yat = vec4(0.0, 0.25, 1.25, 0.0);  // dillerin yattığı yön (xyz) + hız yönüne yatma (w)
uniform vec3 c_beyaz = vec3(4.1, 3.1, 0.35);
uniform vec3 c_sari = vec3(1.9, 0.86, 0.01);
uniform vec3 c_turuncu = vec3(1.32, 0.30, 0.006);
uniform vec3 c_kizil = vec3(0.85, 0.105, 0.012);
uniform vec3 c_kor = vec3(0.30, 0.034, 0.018);
uniform vec4 boya = vec4(1.25, 0.75, 0.48, 0.30);   // leke, merkez parlaklığı, katman soğuması, ince çizgi
uniform int yol_n = 0;                      // >1: düz gövde bu noktalar boyunca bükülür (ejder boynu, ip, kırbaç)
uniform float yol_boy = 1.0;                // modelin +Z boyu
uniform vec3 yol[24];
uniform vec4 ek = vec4(0.0, 0.0, 0.0, 0.0);   // maddenin kendi ayarları
global uniform float g_night;
varying vec3 vp;
varying vec3 vw;
varying vec3 wnor;
varying float vomur;
varying vec3 vq;

float h31(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float gur(vec3 p) {
	vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h31(i), h31(i + vec3(1.0,0.0,0.0)), f.x), mix(h31(i + vec3(0.0,1.0,0.0)), h31(i + vec3(1.0,1.0,0.0)), f.x), f.y),
		mix(mix(h31(i + vec3(0.0,0.0,1.0)), h31(i + vec3(1.0,0.0,1.0)), f.x), mix(h31(i + vec3(0.0,1.0,1.0)), h31(i + vec3(1.0,1.0,1.0)), f.x), f.y), f.z);
}

void vertex() {
	vec3 hiz = vec3(UV.x, UV2.x, UV.y - 1.0);
	float omur = 1.0 - UV2.y;               // omurga boyunca yer
	VERTEX += hiz * ara;
	vp = VERTEX;
	float kalin = smoothstep(0.05, 0.6, COLOR.b);
	vec3 y = yat.xyz + (length(hiz) > 0.05 ? normalize(hiz) : vec3(0.0)) * yat.w;
	if (akis == 1) y += normalize(vp - eksen + vec3(0.0001)) * 0.6;
	VERTEX += NORMAL * (gur(VERTEX * 5.0 + vec3(0.0, -TIME * 5.0, tohum)) - 0.5) * 0.18 * dil_boy * (1.0 - kalin);
	VERTEX += (NORMAL * 0.8 + y * 0.75) * katman * dil_boy * (0.35 + 0.65 * kalin);
	if (yol_n > 1) {
		float s = clamp(VERTEX.z / yol_boy, 0.0, 1.0) * float(yol_n - 1);
		int i = min(int(s), yol_n - 2);
		float f = s - float(i);
		vec3 a = yol[max(i - 1, 0)], b = yol[i], c = yol[i + 1], d = yol[min(i + 2, yol_n - 1)];
		vec3 m = 0.5 * (2.0 * b + (c - a) * f + (2.0 * a - 5.0 * b + 4.0 * c - d) * f * f + (3.0 * b - a - 3.0 * c + d) * f * f * f);
		vec3 g = 0.5 * ((c - a) + 2.0 * (2.0 * a - 5.0 * b + 4.0 * c - d) * f + 3.0 * (3.0 * b - a - 3.0 * c + d) * f * f);
		g = length(g) > 0.0001 ? normalize(g) : vec3(0.0, 0.0, 1.0);
		vec3 sg = cross(vec3(0.0, 1.0, 0.0), g);
		sg = length(sg) > 0.05 ? normalize(sg) : vec3(1.0, 0.0, 0.0);
		vec3 us = cross(g, sg);
		VERTEX = m + sg * VERTEX.x + us * VERTEX.y;
		NORMAL = sg * NORMAL.x + us * NORMAL.y + g * NORMAL.z;
	}
	wnor = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
	vw = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vomur = omur;
	// boya uzayı
	float t = TIME;
	if (akis == 0) {
		float s = dot(vp, eksen);
		vec3 r = vp - eksen * s;
		float a = s * sik.w - t * sik.w * 1.4;
		r = r * cos(a) + cross(eksen, r) * sin(a);
		vq = r * sik.x + eksen * (s * sik.y - t * sik.z);
	} else if (akis == 1) {
		vec3 d = vp - eksen;
		float u = length(d);
		float a = u * sik.w;
		d = d / max(u, 0.05);
		d = vec3(d.x * cos(a) - d.z * sin(a), d.y, d.x * sin(a) + d.z * cos(a));
		vq = d * (sik.x + u * sik.y) - vec3(0.0, t * sik.z, 0.0);
	} else {
		vq = NORMAL * sik.x + vec3(0.37, 0.82, 0.43) * (omur * sik.y - t * sik.z) + vp * sik.w;
	}
	vq += vec3(tohum * 17.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	vec3 q = vq;
	vec3 kay = vec3(gur(q * 0.7 + 5.0), gur(q * 0.7 + 23.0), gur(q * 0.7 + 41.0)) - 0.5;
	float n1 = gur(q + kay * 2.4);
	float n2 = gur(q * 2.3 + kay * 4.0 + 11.0);
	float leke = n1 * 0.62 + n2 * 0.38;
	float bak = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	{ hd_k *= ((yirt > 0.0) ? hd_ken((leke) - (yirt * 1.05 - 0.05)) : 1.0); }
	vec3 N = normalize(wnor);
	float kp = COLOR.r + isi + (n2 - 0.5) * 0.55;            // köpük: Blender'da işaretlenen yerler, kenarı kabarık
	{ hd_k *= ((katman > 0.0) ? hd_ken((kp) - (boya.w + katman * 0.25)) : 1.0); }   // üst katmanlar yalnız köpükte: köpük gövdeden kabarır
	float f = smoothstep(boya.w, boya.w + 0.03, kp);
	float fk = smoothstep(boya.w - 0.11, boya.w - 0.03, kp) * (1.0 - f);
	float T = dot(N, normalize(vec3(0.35, 0.80, 0.45))) * 0.5 + 0.5 + (leke - 0.5) * boya.x;
	vec3 hc = floor(vw * ek.x);
	float yz = h31(hc + 3.0);
	T += (yz - 0.5) * 0.35;
	vec3 c = mix(c_kizil, c_turuncu, hd_sm(0.34, 0.40, T));
	c = mix(c, c_sari, hd_sm(0.62, 0.68, T));
	vec3 fr = fract(vw * ek.x) - 0.5;
	float ke = hd_sm(0.44, 0.5, max(abs(fr.x), abs(fr.z)));
	c = mix(c, c_beyaz, ke * 0.35 * hd_ken((ek.z) - (0.99)));
	float cz = smoothstep(boya.z, boya.z * 0.4, abs(fract(vp.x * ek.y + vp.z * ek.y * 0.7 + n1 * 0.6) - 0.5)) * step(0.001, ek.y);
	float ak = gur(vec3(vp.x * ek.y, vp.y * 0.8 + TIME * 1.6, vp.z * ek.y));
	c = mix(c, c_beyaz, cz * smoothstep(0.35, 0.7, ak));
	float pr = step(0.985, h31(floor(vw * 14.0) + floor(TIME * 3.0 + yz * 7.0))) * (1.0 - smoothstep(0.22, 0.5, length(fract(vw * 14.0) - 0.5))) * ek.w;
	c = mix(c, c_beyaz, max(pr, f));
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak) * 0.6 * hd_ken((ek.z) - (0.99)));
	float fw = max(0.02, fwidth(COLOR.a));
	c = mix(c, c_kor, smoothstep(0.5 - fw, 0.5 + fw, COLOR.a));
	c *= mix(vec3(1.0), vec3(0.42, 0.50, 0.78), g_night);
	ALBEDO = c;
	float al = ek.z >= 0.99 ? 1.0 : (ek.z + cz * smoothstep(0.35, 0.7, ak) * 0.5 + pr) * smoothstep(0.0, 0.35, bak + 0.1);
	ALPHA = clamp(al * (1.0 - yirt) + f * 0.3, 0.0, 1.0);
	   // saydam katman yok: yalnız kesme
	// ---- ANİME BOYA (plan/blender/anime_boya.py, CLAUDE.md 25): beş tondan en yakını (keskin bant), kenarda kontur
	{
		vec3 gk = mix(vec3(1.0), vec3(0.42, 0.50, 0.78), g_night);
		vec3 a0 = max(ALBEDO / gk, vec3(0.0));
		vec3 P[5] = {c_beyaz, c_sari, c_turuncu, c_kizil, c_kor};
		vec3 en = P[0];
		float ed = 1e9;
		for (int i = 0; i < 5; i++) {
			vec3 d = log(a0 + 0.04) - log(P[i] + 0.04);
			float e = dot(d, d);
			if (e < ed) { ed = e; en = P[i]; }
		}
		float bk = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
		en = mix(en, c_kor, hd_ken((0.100) - (bk)));
		ALBEDO = en * gk;
	}

	hd_k *= hd_ken(ALPHA - 0.3);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
