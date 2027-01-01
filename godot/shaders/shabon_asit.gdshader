shader_type spatial;
// Shabon asidi: göl (UV = açı, uzaklık) ve damla
render_mode cull_disabled;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform bool damla = false;
uniform float u = 1.0;
uniform float sey = 1.0;
varying vec3 w;
void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 c = vec3(0.28, 0.75, 0.03); float al = 0.93;
	if (!damla) {
		float a = UV.x * TAU, r = UV.y, kn = (0.62 + 0.55 * (fb(vec3(cos(a) * 1.7, sin(a) * 1.7, 0.0) + w * 0.2) - 0.25)) * u * (0.35 + 0.65 * sey), i = kn - r; if (i < 0.0) discard;
		float h = ns(vec3(w.xz * 3.0, TIME * 0.7)), b = 0.0; vec2 p = w.xz * 3.6, g = floor(p);
		for (int x = -1; x < 2; x++) for (int y = -1; y < 2; y++) { vec2 q = g + vec2(float(x), float(y)); float z = h3(vec3(q, 5.0)), s = fract(TIME * (0.35 + z * 0.5) + z * 7.0), R = 0.30 * z * s; float d = distance(p, q + vec2(h3(vec3(q, 1.0)), h3(vec3(q, 2.0)))); b = max(b, smoothstep(R * 0.6, R, d) * step(d, R) * step(s, 0.93)); }
		c = mix(vec3(0.07, 0.22, 0.01), vec3(0.42, 0.88, 0.05), smoothstep(0.0, 0.22, i) * 0.55 + h * 0.4); c = mix(c, vec3(0.95, 1.0, 0.45), max(b, smoothstep(0.05, 0.0, i) * 0.7));
		vec3 n = vec3(dFdx(h), 0.0, dFdy(h)); NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(ns(vec3(w.xz * 5.0, TIME)) - 0.5, 2.2, ns(vec3(w.xz * 5.0 + 9.0, TIME)) - 0.5)), 0.0)).xyz); al = smoothstep(0.0, 0.03, i) * (0.35 + 0.6 * sey);
	}
	ALBEDO = c; ROUGHNESS = 0.08; SPECULAR = 0.7; EMISSION = c * 0.30; ALPHA = al;
}
