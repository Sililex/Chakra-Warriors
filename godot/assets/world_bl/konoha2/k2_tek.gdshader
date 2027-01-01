shader_type spatial;
// Yeni Konoha'nın ortak malzemesi. Bina başına boya: çatı rengi + sıva rengi numarası (MultiMesh özel verisi ya da örnek değeri "boya").
// Yalnız çatı dokusu / çatı saçağı alnı / panjur (atlas karesi 11 ve 5) ve sıva boyanır; pencere, ahşap, taş, tabela kendi renginde kalır.
uniform sampler2DArray dizi : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
// UV2.x = katman: 0 sıva, 1 çatı, 2 beton, 3 parça atlası (bina başına tek çizim)
instance uniform vec4 boya = vec4(0.0);
varying flat vec2 v_boya;
const vec3 CATI[7] = { vec3(1.0), vec3(0.125, 0.245, 0.36), vec3(0.15, 0.2, 0.265), vec3(0.12, 0.25, 0.25), vec3(0.2, 0.31, 0.44), vec3(0.25, 0.16, 0.11), vec3(0.3, 0.25, 0.16) };
const vec3 SIVA[7] = { vec3(1.0), vec3(1.06, 1.07, 1.07), vec3(0.78, 0.95, 1.12), vec3(1.12, 0.9, 0.6), vec3(0.84, 0.98, 0.8), vec3(1.14, 0.84, 0.74), vec3(0.8, 0.78, 0.78) };
// gece pencere ışığı: bina bina, kat kat değişen sıcak ışık (bazı odalar karanlık); pencere kaydı ve çerçeve koyu kalır
global uniform float g_night;
varying vec3 v_yer;
varying flat uint v_toh;
#include "res://shaders/oda_zar.gdshaderinc"
float pencere_isik(vec2 k, float esik) {
	vec2 p = smoothstep(vec2(0.05), vec2(0.09), k) * smoothstep(vec2(0.95), vec2(0.91), k) * smoothstep(vec2(0.025), vec2(0.05), abs(k - 0.5));
	// 2026-12-21 kullanıcı: "tüm lambalar yanıyor, doğal dağıt": oda başına zar (kat 2.8 m x 2.4 m hücre); odaların ~%60'ı karanlık
	vec3 oda_c = floor(vec3(v_yer.x / 2.4, v_yer.y / 2.8, v_yer.z / 2.4));
	float z = oda_zar(ivec3(oda_c), v_toh);
	return p.x * p.y * step(esik, z) * mix(0.55, 1.0, fract(z * 7.31)) * g_night;
}
void vertex() {
	v_yer = VERTEX;
	v_toh = oda_yer(MODEL_MATRIX[3].xyz);
	vec4 b = INSTANCE_CUSTOM.w > 0.5 ? INSTANCE_CUSTOM : boya;
	v_boya = b.xy;
}
void fragment() {
	vec3 c = COLOR.rgb;
	int tur = int(UV2.x * 4.0);
	int k = int(v_boya.x + 0.5);
	int s = int(v_boya.y + 0.5);
	bool cati = tur == 1;
	if (tur == 3 && k > 0) {
		ivec2 q = ivec2(floor(UV * 4.0));
		cati = q == ivec2(3, 2) || q == ivec2(1, 1);
	}
	if (cati && k > 0 && k < 7) {
		c = CATI[k] * max(c.r, max(c.g, c.b)) * 1.75;
	}
	if (tur == 0 && s > 0 && s < 7) {
		c *= SIVA[s];
	}
	ALBEDO = texture(dizi, vec3(UV, float(tur))).rgb * c;
	if (tur == 3 && all(lessThan(UV - floor(UV), vec2(0.25)))) {   // cam karesi
		EMISSION = vec3(1.0, 0.66, 0.30) * 1.5 * pencere_isik(fract(UV * 4.0), UV2.y > 0.95 ? 0.0 : UV2.y > 0.8 ? 0.2 : 0.6);
	}
	ROUGHNESS = 0.95;
	SPECULAR = 0.2;
}
