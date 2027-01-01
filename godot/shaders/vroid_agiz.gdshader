// VRoid ağız içi (dudak, diş, dil): ışıksız, kesme; ifadeyle birlikte oynar
shader_type spatial;
render_mode unshaded, cull_back;
#include "res://shaders/yuz_sekil.gdshaderinc"
uniform sampler2D tex : source_color, filter_linear_mipmap, hint_default_white;
uniform vec4 tint : source_color = vec4(1.0);
void vertex() { VERTEX += yuz_kayma(VERTEX.x, CUSTOM0, CUSTOM1, CUSTOM2, CUSTOM3); }
void fragment() {
	vec4 t = texture(tex, UV) * tint;
	if (t.a < 0.5) discard;
	ALBEDO = t.rgb;
}
