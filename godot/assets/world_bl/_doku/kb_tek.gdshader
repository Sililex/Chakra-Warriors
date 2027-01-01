shader_type spatial;
render_mode cull_disabled;
// Çok malzemeli yapıların tek malzemesi (plan/blender/malzeme_tek.py): renk köşede (karekök), UV2.x doku numarası (0 = dokusuz), UV2.y pürüz
uniform sampler2DArray dizi : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
const int AYRINTISIZ[3] = { 22, 27, 28 };   // "D_" ayrıntı dokusu olmayanlar: yumuşatılmaz
varying flat vec2 v_k;
global uniform float g_night;
#include "res://shaders/oda_zar.gdshaderinc"
void vertex() { v_k = UV2; }
void fragment() {
	bool cam = v_k.x > 99.5;   // pencere camı (plan/blender/cam_isik.py): UV.x pencere numarası, UV.y camdaki yükseklik
	int k = cam ? 0 : int(v_k.x + 0.5);
	vec3 c = COLOR.rgb * COLOR.rgb;
	vec3 uv = vec3(UV, float(max(k - 1, 0)));
	bool ham = k == AYRINTISIZ[0] || k == AYRINTISIZ[1] || k == AYRINTISIZ[2];
	vec3 d = ham ? texture(dizi, uv).rgb : mix(texture(dizi, uv, 1.3).rgb, vec3(0.8), 0.22);
	ALBEDO = k > 0 ? c * d : c;
	ROUGHNESS = v_k.y;
#include "res://assets/world_bl/_doku/yipranma.gdshaderinc"
	if (cam) {   // gece yanan oda (lights.gd aynı zarla önüne ışığını koyar)
		float z = oda_zar(ivec3(int(UV.x + 0.5), 0, 0), 0u);
		if (z > 1.0 - (v_k.x - 100.0) / 99.0) EMISSION = vec3(1.0, 0.66, 0.30) * 1.5 * mix(0.55, 1.0, fract(z * 7.31)) * (0.7 + 0.3 * UV.y) * g_night;
	}
}
