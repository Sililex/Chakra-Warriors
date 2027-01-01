shader_type spatial;
// Rinpun rüzgâr hilali: parlak ön kenar, geriye incelen yeşil-altın tüy çizgileri
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform float sol = 1.0;
uniform float u = 0.0;
void fragment() {
	float r = COLOR.r, a = COLOR.g, uc = sin(a * PI), k = ns(vec3(a * 46.0, r * 2.0 - u * 14.0, 2.0));
	float al = pow(1.0 - r, 1.3) * (0.25 + 0.9 * smoothstep(0.35, 0.75, k)) + smoothstep(0.16, 0.0, r);
	ALBEDO = mix(vec3(0.30, 0.95, 0.42), vec3(1.0, 0.90, 0.45), smoothstep(0.35, 0.0, r)) * (1.0 + 0.9 * smoothstep(0.12, 0.0, r)); ALPHA = clamp(al * uc * sol, 0.0, 1.0);
}
