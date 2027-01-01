shader_type spatial;
// Gyūma mürekkebi: sivri kollu, ayna gibi kara leke (UV = açı, uzaklık) ve damla
render_mode cull_disabled;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform bool damla = false;
uniform float u = 1.0;
uniform float sey = 1.0;
varying vec3 w;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float al = 1.0;
	if (!damla) {
		float a = UV.x * TAU, s = pow(abs(sin(a * 6.5 + 3.0 * ns(vec3(cos(a) * 2.0, sin(a) * 2.0, 1.0)))), 6.0) * ns(vec3(cos(a) * 3.0 + 8.0, sin(a) * 3.0, 4.0));
		float kn = (0.52 + 0.22 * ns(vec3(cos(a) * 1.6, sin(a) * 1.6, 9.0)) + 0.62 * s) * (0.3 + 0.7 * u) * (0.45 + 0.55 * sey), i = kn - UV.y; if (i < 0.0) discard;
		NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3((ns(vec3(w.xz * 3.0, TIME * 0.35)) - 0.5) * 0.35, 1.0, (ns(vec3(w.xz * 3.0 + 5.0, TIME * 0.35)) - 0.5) * 0.35)), 0.0)).xyz); al = smoothstep(0.0, 0.03, i) * (0.25 + 0.75 * sey);
	}
	ALBEDO = vec3(0.006, 0.004, 0.012); ROUGHNESS = 0.05; SPECULAR = 0.85; float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0); EMISSION = vec3(0.30, 0.05, 0.16) * f * 0.35; ALPHA = al;
}
