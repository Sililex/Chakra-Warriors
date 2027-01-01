// VRoid yüz çizgileri (kaş, kirpik, göz çizgisi): ışıksız, saydam kenarlı; ifadeyle birlikte oynar
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque;
#include "res://shaders/yuz_sekil.gdshaderinc"
uniform sampler2D tex : source_color, filter_linear_mipmap, hint_default_white;
uniform vec4 tint : source_color = vec4(1.0);
void vertex() { VERTEX += yuz_kayma(VERTEX.x, CUSTOM0, CUSTOM1, CUSTOM2, CUSTOM3); }
void fragment() {
	vec4 t = texture(tex, UV) * tint;
	ALBEDO = t.rgb;
	ALPHA = t.a;
}
