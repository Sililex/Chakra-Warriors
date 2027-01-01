// Cel alev kütlesi (ateş topu, alev akışı, alev ejderhası): kayan 3B gürültü, 4 sert renk bandı,
// gürültüyle aşınan dalgalı silüet, koyu kırmızı kontur. Opak (alfa testi) → sahne çizgisi de oturur.
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque, shadows_disabled;

uniform vec4 c_core : source_color = vec4(1.0, 0.99, 0.86, 1.0);
uniform vec4 c_hot : source_color = vec4(1.0, 0.86, 0.22, 1.0);
uniform vec4 c_mid : source_color = vec4(1.0, 0.48, 0.06, 1.0);
uniform vec4 c_edge : source_color = vec4(0.82, 0.13, 0.03, 1.0);
uniform vec4 c_line : source_color = vec4(0.3, 0.04, 0.02, 1.0);
uniform float speed = 2.2;
uniform float scale = 2.4;
uniform float erode = 0.42;        // silüet aşınması
uniform float glow = 1.35;
uniform float swirl = 1.2;
uniform float wobble = 0.12;
uniform vec3 flow = vec3(0.0, 1.0, 0.0);   // nesne uzayında akış yönü
uniform float alpha_cut = 0.0;      // >0: tüm kütleyi eritir (sönme animasyonu)
uniform float fres_k = 1.0;
uniform float streak = 0.0;        // >0: gürültü akış yönünde uzar -> anime alev dilleri (ref katon.png: pul pul uzun yalazlar)
uniform float inner_lines = 0.0;   // >0: bant sınırlarında koyu turuncu iç kontur (boyalı alev katmanları)         // <1: kenar aşınması zayıf (boyuna bakılan tüp gövdeler kaybolmasın)

varying vec3 lp;

float hash(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float vn(vec3 p) {
	vec3 i = floor(p), f = fract(p);
	vec3 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1,0,0)), u.x), mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), u.x), u.y),
	           mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), u.x), mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), u.x), u.y), u.z);
}

uniform float tongue = 0.0;   // >0: üst yarı sivri, titreyen alev dillerine çekilir (Amaterasu, meşale)

varying float pfade;
varying float pseed;
void vertex() {
	lp = VERTEX;
	// parçacık olarak kullanıldığında (patlama/alev parçaları): örnek başına farklı desen + ömür sonunda aşınarak söner
	pfade = 1.0 - clamp(COLOR.a, 0.0, 1.0);
	pseed = float(INSTANCE_ID);
	float w = vn(VERTEX * 3.1 - flow * TIME * speed * 1.4) - 0.5;
	VERTEX += NORMAL * w * wobble * 2.0;
	if (tongue > 0.0) {
		float up = max(0.0, lp.y + 0.1);
		float lick = vn(vec3(lp.x * 4.0, lp.z * 4.0, TIME * speed * 1.7)) ;
		VERTEX.xz *= 1.0 - clamp(up * tongue * 1.5, 0.0, 0.85);
		VERTEX.y += up * tongue * (0.6 + lick * 1.6);
	}
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float fres = (1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0)) * fres_k;
	vec3 p = lp * scale + vec3(pseed * 3.7, 0.0, pseed * 1.9);
	float a = TIME * swirl;
	p.xz = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * p.xz;
	if (streak > 0.0) {
		vec3 fl = normalize(flow + vec3(1e-4));
		float al = dot(p, fl);
		p = (p - fl * al) + fl * al * (1.0 - streak * 0.75);   // akış boyunca seyrek gürültü = uzun alev dilleri
	}
	p -= flow * TIME * speed;
	float n = vn(p) * 0.55 + vn(p * 2.3 + vec3(3.1, 7.7, 1.3)) * 0.3 + vn(p * 5.2) * 0.15;
	float v = fres * 0.95 + (n - 0.5) * 1.0;
	{ hd_k *= (hd_ken((0.97 - max(alpha_cut, pfade * 1.1)) - (fres + (n - 0.5) * erode * 2.2))); }
	// yumuşak geçişli bantlar (anime kademesi korunur ama keskin yapay disk görünmez); parlak çekirdek küçük
	float e = 0.018;   // Storm: sert bantlar
	vec3 col = c_core.rgb;
	col = mix(col, c_hot.rgb, smoothstep(0.1 - e, 0.1 + e, v));
	col = mix(col, c_mid.rgb, smoothstep(0.33 - e, 0.33 + e, v));
	col = mix(col, c_edge.rgb, smoothstep(0.6 - e, 0.6 + e, v));
	col = mix(col, c_line.rgb, smoothstep(0.86 - e * 0.6, 0.86 + e * 0.6, v));
	if (inner_lines > 0.0) {
		// alev katmanlarının sınırında ince koyu turuncu çizgi (anime boyama: her yalazın konturu)
		float ln = (1.0 - hd_sm(0.0, 0.022, abs(v - 0.33))) + (1.0 - hd_sm(0.0, 0.02, abs(v - 0.6)));
		col = mix(col, c_edge.rgb * 0.7, clamp(ln, 0.0, 1.0) * inner_lines);
	}
	// iç dalgalanma: sıcak/soğuk damarlar (düz renk alanı kalmasın)
	col *= 0.86 + 0.28 * vn(p * 3.7 + vec3(TIME * 0.7));
	// Storm alev dilleri: akış yönünde hızla yukarı kayan parlak sarı-beyaz yalaz çizgileri
	float along = dot(lp, normalize(flow + vec3(1e-4)));
	float lick = step(0.82, sin(along * 9.0 * scale - TIME * speed * 7.0 + n * 9.0) * 0.5 + 0.5) * hd_ken((n) - (0.5)) * (1.0 - smoothstep(0.55, 0.8, v));
	col = mix(col, c_core.rgb, lick * 0.8);
	col *= mix(1.0, glow, 0.55);   // parlama yarıya: göz yormasın
	float mx = max(col.r, max(col.g, col.b));
	col = mix(col, col / mx * (1.0 + (mx - 1.0) * 0.15), hd_ken((mx) - (1.0)));// tonu koru
	ALBEDO = col;
	if (hd_k < 0.5) { discard; }
}
