shader_type spatial;
// Kin'en alevi: K.r kök 0 - uç 1; öz altın, uca doğru turuncu - kızıl, en uçta erir
render_mode cull_disabled, unshaded, depth_prepass_alpha, shadows_disabled;
#include "res://shaders/kmod.gdshaderinc"
uniform bool kuy = false;
uniform float dalga = 0.012;
varying vec3 kp;
void vertex() {
	kp = VERTEX; float k = COLOR.r;
	if (kuy) { kuyruk(VERTEX, NORMAL, UV); kp = VERTEX; }
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz * 9.0; float t = TIME * 6.0;
	VERTEX += vec3(sin(w.y + t), 0.6 * sin(w.x * 1.3 + t * 1.2), cos(w.y * 1.1 + t * 0.9)) * dalga * k;
}
void fragment() {
	float fr = 1.0 - abs(dot(normalize(NORMAL), VIEW)), n = ns(kp * 14.0 + vec3(0.0, -TIME * 2.2, 0.0));
	float t = clamp(COLOR.r * 0.72 + fr * 0.30 + (n - 0.5) * 0.28, 0.0, 1.0);
	vec3 c = t < 0.36 ? mix(vec3(1.0, 0.56, 0.06), vec3(1.0, 0.32, 0.008), t / 0.36) : t < 0.66 ? mix(vec3(1.0, 0.32, 0.008), vec3(1.0, 0.12, 0.002), (t - 0.36) / 0.30) : mix(vec3(1.0, 0.12, 0.002), vec3(0.70, 0.022, 0.001), (t - 0.66) / 0.34);
	ALBEDO = c * mix(1.35, 0.75, t) * isi * (1.0 - 0.6 * catlak);
	ALPHA = COLOR.g * (1.0 - smoothstep(0.70, 1.0, COLOR.r + (n - 0.5) * 0.25)) * mix(1.0, 0.6, catlak);
}
