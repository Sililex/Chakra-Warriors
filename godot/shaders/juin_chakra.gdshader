shader_type spatial;
// Lanetli mührün chakrası: kapkara dil, kenarı mor yanar; bedene dolanarak yükselip yırtılır
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, blend_mix;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform float t = 0.0;
varying vec4 k;
varying vec3 lp;
void vertex() {
	k = COLOR; lp = VERTEX;
	float e = 1.0 - pow(1.0 - t, 2.2), a = -(t * 2.6 + k.b * 0.8), ca = cos(a), sa = sin(a);
	VERTEX.xz = mat2(vec2(ca, sa), vec2(-sa, ca)) * VERTEX.xz * (0.75 + 0.55 * e);
	VERTEX.y *= 0.45 + 0.85 * e;
}
void fragment() {
	float g = t * 1.55 - k.b * 0.25, s = k.g, b = smoothstep(g, g - 0.25, s) * smoothstep(g - 1.0, g - 0.42, s);
	float n = fb(lp * vec3(9.0, 3.4, 9.0) + vec3(0.0, -t * 7.0, k.b * 9.0));
	float o = 1.0 - k.r, a = smoothstep(0.18 + t * 0.55, 0.34 + t * 0.55, o * 0.62 + n * 0.72) * b;
	float ke = smoothstep(0.66, 0.30, o * 0.62 + n * 0.72 - t * 0.45);
	ALBEDO = mix(vec3(0.030, 0.010, 0.050), mix(vec3(0.50, 0.12, 0.95), vec3(0.96, 0.82, 1.0), ke * ke), ke) * (1.0 + ke * 0.8);
	ALPHA = clamp(a * (0.92 - 0.35 * t), 0.0, 1.0);
}
