shader_type spatial;
// Shabon köpüğü: ince zar, sedef renk bantları, içinde yüzen baloncuklar
render_mode cull_disabled, depth_draw_never, shadows_disabled;
#include "res://shaders/kmod_ns.gdshaderinc"
varying vec3 v;
void vertex() { v = normalize(VERTEX); float d = (ns(v * 2.2 + TIME * 0.9) - 0.5) * 0.10; VERTEX += NORMAL * d; }
void fragment() {
	float f = pow(1.0 - abs(dot(NORMAL, VIEW)), 2.2), q = fb(v * 2.1 + vec3(0.0, TIME * 0.22, 0.0)) * 3.2 + f * 1.4 + v.y * 0.7;
	vec3 s = 0.5 + 0.5 * cos(TAU * (q + vec3(0.0, 0.33, 0.62)));
	ALBEDO = vec3(0.55, 0.50, 0.85) * 0.25; EMISSION = mix(vec3(0.60, 0.55, 1.0), s, 0.55) * (0.10 + 1.0 * f); ROUGHNESS = 0.04; SPECULAR = 0.9; ALPHA = clamp(0.10 + 0.70 * f + 0.10 * s.g, 0.0, 0.9);
}
