shader_type spatial;
render_mode cull_disabled;
// Sunagakure'nin ortak malzemesi. Boya numarası: toplu çizimde örneğin özel verisi (x sıva, y bez, w=1), tek başına duran
// modelde (yıkık hâl) "boya_sabit". Sıva ve bez boyanır; taş, ahşap, cam, tabela kendi renginde kalır.
uniform sampler2D doku : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform int tur = 0;   // 0 sıva, 1 kaya, 2 beton, 3 parça atlası, 4 bez (rüzgârda dalgalanır)
uniform vec4 boya_sabit = vec4(0.0);
uniform float gece = 0.0;
varying flat vec2 v_boya;
const vec3 SIVA[8] = { vec3(1.0), vec3(1.04, 0.93, 0.74), vec3(1.10, 0.74, 0.57), vec3(1.10, 1.13, 1.16), vec3(0.88, 0.84, 0.80), vec3(1.06, 0.60, 0.42), vec3(0.80, 0.98, 1.02), vec3(1.10, 1.03, 0.90) };
const vec3 BEZ[6] = { vec3(1.0), vec3(0.10, 0.36, 0.42), vec3(0.72, 0.40, 0.10), vec3(0.42, 0.08, 0.13), vec3(0.66, 0.55, 0.38), vec3(0.13, 0.24, 0.40) };
varying vec3 v_w;
#include "res://shaders/oda_zar.gdshaderinc"
void vertex() {
	v_w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec4 b = INSTANCE_CUSTOM.w > 0.5 ? INSTANCE_CUSTOM : boya_sabit;
	v_boya = b.xy;
	if (tur == 4) {
		vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		float a = 1.0 - COLOR.a;
		float f = w.x * 0.9 + w.z * 0.7;
		VERTEX += NORMAL * a * (sin(TIME * 1.7 + f) * 0.16 + sin(TIME * 3.9 + f * 2.3 + w.y * 1.6) * 0.06);
	}
}
void fragment() {
	vec3 t = texture(doku, UV).rgb;
	vec3 c = COLOR.rgb;
	int s = int(v_boya.x + 0.5);
	int k = int(v_boya.y + 0.5);
	if (tur == 0 && s > 0 && s < 8) {
		c *= SIVA[s];
	}
	if (tur == 4 && k > 0 && k < 6 && c.r > c.g * 2.0) {
		c = BEZ[k] * (c.r / 0.42);
	}
	ALBEDO = t * c;
	if (tur == 3) {
		ivec2 q = ivec2(floor(fract(UV) * 4.0));
		if (q == ivec2(1, 0)) {
			EMISSION = ALBEDO * vec3(1.5, 1.0, 0.5) * gece * smoothstep(0.25, 0.6, t.r);   // ışıklı pencere / tabela
		} else if (q == ivec2(0, 0) && gece > 0.0) {   // gece: pencerelerin bir kısmında kandil ışığı (cam mavimsi, çerçeve kahve)
			float e = oda_zar(ivec3(floor(v_w / 3.1)), 0u);
			EMISSION = vec3(1.0, 0.55, 0.2) * 0.75 * gece * step(0.52, e) * (1.0 - smoothstep(0.05, 0.11, t.r));
		} else if (q == ivec2(0, 3)) {
			EMISSION = ALBEDO * vec3(1.4, 1.0, 0.6) * (0.15 + 1.6 * gece);   // fener
		}
	}
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
	ROUGHNESS = 0.95;
	SPECULAR = 0.15;
}
