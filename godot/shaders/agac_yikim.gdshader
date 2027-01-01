shader_type spatial;
// 2026-12-23: devrilen / yanan ağaç. Aynı ağaç modeli iki kez çizilir: kırık yerin altı kütük, üstü devrilen gövde.
// Ateş alttan yukarı yürür: önce kor bandı, arkasında kömür; yaprak kor bandının arkasında kesilip düşer (saydamlık yok, yalnız kesme).
render_mode cull_disabled, specular_disabled;
uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_enable;
uniform vec4 renk : source_color = vec4(1.0);
uniform bool yaprak = false;
uniform bool dokulu = true;
uniform bool kose_renk = false;
uniform vec3 uv_olcek = vec3(1.0);
uniform float esik = 0.5;
uniform float boy = 10.0;      // model boyu (m, ölçek 1)
uniform float tac_y = 5.0;
instance uniform float yan = 0.0;       // 0 = sağlam, 1 = tamamı kömür
instance uniform float kor = 1.0;       // kor bandının parlaklığı (yangın bitince söner)
instance uniform vec2 kes = vec2(-1000.0, 1000.0);   // çizilen yükseklik aralığı (model uzayı)
varying vec3 yer;
varying vec3 tac_n;

float rast(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float gurultu(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = mix(mix(mix(rast(i), rast(i + vec3(1, 0, 0)), f.x), mix(rast(i + vec3(0, 1, 0)), rast(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(rast(i + vec3(0, 0, 1)), rast(i + vec3(1, 0, 1)), f.x), mix(rast(i + vec3(0, 1, 1)), rast(i + vec3(1)), f.x), f.y), f.z);
	return a;
}

void vertex() {
	yer = VERTEX;
	tac_n = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(normalize(VERTEX - vec3(0.0, tac_y, 0.0) + vec3(0.0001)), 0.0)).xyz);
}

void fragment() {
	// kırık kenar kıymıklı: açı boyunca hızlı değişen diş
	vec4 c = dokulu ? texture(tex, UV * uv_olcek.xy) : vec4(1.0);
	if (yaprak && c.a < esik) {
		discard;   // yaprak kartının boşluğu: gürültü hesabından önce (2026-12-27: 170 yanan ağaçta FPS 38'e iniyordu)
	}
	if (kes.x > -900.0 || kes.y < 900.0) {
		float dis = (gurultu(vec3(yer.xz * 9.0, 1.7)) - 0.5) * 0.09 * min(boy * 0.12, 3.0);
		if (yer.y + dis < kes.x || yer.y + dis > kes.y) {
			discard;
		}
	}
	vec3 r = c.rgb * renk.rgb * (kose_renk ? COLOR.rgb : vec3(1.0));
	bool ic = !FRONT_FACING && !yaprak;
	vec3 isi = vec3(0.0);
	vec3 kn = vec3(0.0);
	if (ic) {
		// gövdenin içi boş görünmesin: bakış ışını kırık düzleme düşürülür, orada yıllık halkalı çiğ odun çizilir
		vec3 kam = (inverse(MODEL_MATRIX) * vec4(INV_VIEW_MATRIX[3].xyz, 1.0)).xyz;
		vec3 yo = yer - kam;
		float ky = kes.y < 900.0 ? kes.y : kes.x;
		vec3 v = kam + yo * ((ky - kam.y) / (abs(yo.y) < 0.0001 ? 0.0001 : yo.y));
		float hr = length(v.xz) * 26.0 / max(boy * 0.09, 0.5) + gurultu(v * 3.0) * 1.6;
		r = mix(vec3(0.66, 0.46, 0.25), vec3(0.46, 0.29, 0.14), step(0.62, fract(hr)));
		isi = r * 0.06;
		kn = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(0.0, kes.y < 900.0 ? 1.0 : -1.0, 0.0, 0.0)).xyz);
	}
	if (yan > 0.001) {
		float n = gurultu(yer * (26.0 / max(boy, 4.0))) * 0.7 + gurultu(yer * (70.0 / max(boy, 4.0))) * 0.3;
		float f = yan * 1.55 - clamp(yer.y / boy, 0.0, 1.0) * 0.95 - n * 0.42;   // >0: ateş buraya ulaştı
		if (yaprak && f > 0.11) {
			discard;
		}
		if (f > 0.10) {
			r = mix(vec3(0.050, 0.043, 0.042), vec3(0.115, 0.098, 0.092), step(0.55, n));   // kömür: iki düz ton
			float catlak = step(0.70, gurultu(yer * (120.0 / max(boy, 4.0)))) * kor;
			isi = vec3(1.0, 0.26, 0.03) * catlak * 0.8;
		} else if (f > 0.045) {
			r = vec3(0.35, 0.08, 0.02);
			isi = vec3(0.95, 0.22, 0.03) * 0.75 * kor;
		} else if (f > 0.0) {
			r = vec3(0.6, 0.3, 0.05);
			isi = vec3(1.0, 0.50, 0.08) * 0.95 * kor;
		} else if (f > -0.09) {
			r *= 0.55;   // ısıdan kavrulmuş
		}
	}
	ALBEDO = r;
	EMISSION = isi;
	ROUGHNESS = 1.0;
	if (yaprak) {
		NORMAL = tac_n;
	} else if (ic) {
		NORMAL = kn;
	}
}
void light() {
	float d = dot(NORMAL, LIGHT);
	float w = yaprak ? clamp(d * 0.55 + 0.45, 0.0, 1.0) : clamp(d, 0.0, 1.0);
	// yaprak güneşin gölgesini almaz (yaprak_kart ile aynı): yoksa toplu çizimden çıkan ağaç birden kararıyor
	DIFFUSE_LIGHT += LIGHT_COLOR * (yaprak && LIGHT_IS_DIRECTIONAL ? 1.0 : ATTENUATION) * w / PI;
}
