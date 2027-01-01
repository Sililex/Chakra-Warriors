shader_type spatial;
// Yeni Konoha'nın ortak malzemesi. Bina başına boya: çatı rengi + sıva rengi numarası (MultiMesh özel verisi ya da örnek değeri "boya").
// Yalnız çatı dokusu / çatı saçağı alnı / panjur (atlas karesi 11 ve 5) ve sıva boyanır; pencere, ahşap, taş, tabela kendi renginde kalır.
uniform sampler2D doku : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform int tur = 0;   // 0 sıva, 1 çatı, 2 beton, 3 parça atlası
instance uniform vec4 boya = vec4(0.0);
varying flat vec2 v_boya;
const vec3 CATI[7] = { vec3(1.0), vec3(0.125, 0.245, 0.36), vec3(0.15, 0.2, 0.265), vec3(0.12, 0.25, 0.25), vec3(0.2, 0.31, 0.44), vec3(0.25, 0.16, 0.11), vec3(0.3, 0.25, 0.16) };
const vec3 SIVA[7] = { vec3(1.0), vec3(1.16, 1.22, 1.3), vec3(0.78, 0.95, 1.12), vec3(1.12, 0.9, 0.6), vec3(0.84, 0.98, 0.8), vec3(1.14, 0.84, 0.74), vec3(0.8, 0.78, 0.78) };
void vertex() {
	vec4 b = INSTANCE_CUSTOM.w > 0.5 ? INSTANCE_CUSTOM : boya;
	v_boya = b.xy;
}
void fragment() {
	vec3 c = COLOR.rgb;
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
	ALBEDO = texture(doku, UV).rgb * c;
	ROUGHNESS = 0.95;
	SPECULAR = 0.2;
}
