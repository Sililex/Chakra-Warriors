// Göz parıltısı katmanı (VRoid): dōjutsu / canavar / bilge gözü açıkken o gözde çizilmez (desenin üstünde leke gibi kalıyordu)
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never;
uniform sampler2D tex : source_color, filter_linear_mipmap, hint_default_transparent;
uniform vec4 tint : source_color = vec4(1.0);
uniform vec2 gizle = vec2(0.0);   // x sağ göz (model -x), y sol göz
#include "res://shaders/yuz_sekil.gdshaderinc"
varying float yan;
void vertex() { yan = VERTEX.x; VERTEX.xy += ifade2.yz * 0.8; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	{ hd_k *= (hd_ken((0.5) - ((yan > 0.0 ? gizle.y : gizle.x)))); }
	vec4 t = texture(tex, UV) * tint;
	ALBEDO = t.rgb;
	ALPHA = t.a;
	if (hd_k < 0.01) { discard; }
	ALPHA *= hd_k;
}
