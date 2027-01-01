shader_type spatial;
// Kin'en patlaması: merkezden fırlayan altın alev dilleri (COLOR = boy, -, rastgele)
render_mode unshaded, cull_disabled, shadows_disabled;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform float u = 0.0;
varying vec3 v;
void vertex() { v = VERTEX; float g = 1.0 - pow(1.0 - clamp(u * 1.5 + 0.12, 0.0, 1.0), 3.0); VERTEX *= g * (0.85 + 0.3 * COLOR.b); VERTEX += (vec3(ns(v * 3.0 + u * 5.0), ns(v * 3.0 + 7.0), ns(v * 3.0 + u * 4.0 + 13.0)) - 0.5) * 0.35 * COLOR.r; }
void fragment() {
	float t = COLOR.r, f = fb(v * 4.0 + vec3(0.0, -u * 3.0, 0.0)); if (f < u * 1.25 - 0.45 + t * u * 0.7 - 0.12) discard;
	float s = clamp(t + u * 0.55 + (f - 0.5) * 0.45, 0.0, 1.0); vec3 c = s < 0.45 ? mix(vec3(1.0, 0.93, 0.62), vec3(1.0, 0.62, 0.13), s / 0.45) : mix(vec3(1.0, 0.62, 0.13), vec3(0.95, 0.18, 0.02), (s - 0.45) / 0.55);
	ALBEDO = c * mix(1.9, 1.0, s);
}
