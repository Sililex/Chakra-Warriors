shader_type spatial;
// Yeni Konoha'nın ortak malzemesi. Bina başına boya: çatı rengi + sıva rengi numarası (MultiMesh özel verisi ya da örnek değeri "boya").
// Yalnız çatı dokusu / çatı saçağı alnı / panjur (atlas karesi 11 ve 5) ve sıva boyanır; pencere, ahşap, taş, tabela kendi renginde kalır.
uniform sampler2DArray dizi : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
// UV2.x = katman: 0 sıva, 1 çatı, 2 beton, 3 parça atlası (bina başına tek çizim)
instance uniform vec4 boya = vec4(0.0);
varying flat vec2 v_boya;
const vec3 CATI[7] = { vec3(1.0), vec3(0.125, 0.245, 0.36), vec3(0.15, 0.2, 0.265), vec3(0.12, 0.25, 0.25), vec3(0.2, 0.31, 0.44), vec3(0.25, 0.16, 0.11), vec3(0.3, 0.25, 0.16) };
const vec3 SIVA[7] = { vec3(1.0), vec3(1.06, 1.07, 1.07), vec3(0.78, 0.95, 1.12), vec3(1.12, 0.9, 0.6), vec3(0.84, 0.98, 0.8), vec3(1.14, 0.84, 0.74), vec3(0.8, 0.78, 0.78) };
#include "res://shaders/birikinti.gdshaderinc"
global uniform float g_wet;
float kar(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float gur(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(kar(i), kar(i + vec2(1.0, 0.0)), f.x), mix(kar(i + vec2(0.0, 1.0)), kar(i + vec2(1.0, 1.0)), f.x), f.y);
}
void vertex() {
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
	if (tur == 3) {   // Ame: yanan pencere (kare 0) ve kırmızı uyarı lambası (kare 10)
		ivec2 k4 = ivec2(floor(UV * 4.0));
		float p = max(0.0, ALBEDO.r - 0.5) * 2.0;
		if (k4 == ivec2(0, 0)) EMISSION = ALBEDO * p * 0.9;
		if (k4 == ivec2(2, 2)) EMISSION = vec3(1.0, 0.1, 0.07) * 2.2;
	}
	ROUGHNESS = 0.55;
	SPECULAR = 0.4;
	if (COLOR.a < 0.5 && g_wet > 0.02) {   // set yolunun taş döşemesi: yağmurda koyulaşır, parlar; çukurlarda su birikir (2026-12-24)
		vec3 w = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
		float gol = smoothstep(0.17, 0.20, birikinti(w.xz));
		ALBEDO *= mix(1.0, mix(0.72, 0.5, gol), g_wet);
		ROUGHNESS = mix(0.55, mix(0.24, 0.05, gol), g_wet);
		SPECULAR = mix(0.4, 0.9, g_wet);
		METALLIC = mix(0.12, 0.42, gol) * g_wet;
	}
}
