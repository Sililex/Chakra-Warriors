shader_type spatial;
// Kin'en korları: yanık yerde altın köz damarları (UV = açı, uzaklık)
render_mode cull_disabled;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform float u = 0.0;
uniform float sey = 1.0;
uniform float harla = 0.0;
varying vec3 w;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float a = UV.x * TAU, r = UV.y, kn = 0.70 + 0.5 * (fb(vec3(cos(a) * 2.4, sin(a) * 2.4, 6.0) + w * 0.2) - 0.4), i = kn - r; if (i < 0.0) discard;
	float n = fb(vec3(w.xz * 3.2, u * 0.25)), d = 1.0 - smoothstep(0.0, 0.07, abs(n - 0.5)), g = 0.7 + 0.3 * sin(u * 5.0 + n * 40.0), k = d * g * sey * smoothstep(1.0, 0.25, r) + harla * 0.5 * smoothstep(0.45, 0.7, n) * sey;
	ALBEDO = vec3(0.020, 0.014, 0.010); ROUGHNESS = 1.0; EMISSION = mix(vec3(1.0, 0.20, 0.02), vec3(1.0, 0.72, 0.25), clamp(k, 0.0, 1.0)) * k * 2.6; ALPHA = smoothstep(0.0, 0.22, i) * (0.45 + 0.45 * sey);
}
