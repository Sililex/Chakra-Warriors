shader_type spatial;
// Isobu'nun Baryon dalgası: öne kıvrılan su sırtı, tepesi köpük; sonunda delik delik dağılır
render_mode cull_disabled, depth_draw_never, shadows_disabled;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform float u = 0.0;
varying float yk;
void vertex() {
	float x = VERTEX.x, v = VERTEX.y, b = sin(clamp(u * 7.0, 0.0, 1.0) * 1.5708) * (1.0 - smoothstep(0.55, 1.0, u)), en = 1.2 + 1.5 * u;
	float h = (2.3 - 0.9 * x * x) * b * (0.85 + 0.3 * ns(vec3(x * 4.0, u * 8.0, 1.0)));
	VERTEX = vec3(x * en, sin(v * 1.9) * h, -0.9 * (1.0 - v) * b + 0.75 * v * v * v * b - 0.55 * x * x); yk = v; NORMAL = normalize(vec3(0.2 * x, 0.5, 1.0 - v));
}
void fragment() {
	vec3 p = vec3(UV.x * 9.0, UV.y * 5.0 - TIME * 3.5, u * 3.0); float n = ns(p) * 0.6 + ns(p * 2.7) * 0.4, ko = smoothstep(0.55, 0.95, yk + (n - 0.5) * 0.7);
	ALBEDO = mix(mix(vec3(0.0, 0.10, 0.13), vec3(0.02, 0.45, 0.45), n), vec3(0.85, 1.0, 0.97), ko); EMISSION = mix(vec3(0.0, 0.10, 0.10), vec3(0.25, 0.55, 0.50), ko); ROUGHNESS = 0.08; SPECULAR = 0.7;
	ALPHA = (0.62 + 0.35 * ko) * smoothstep(0.0, 0.08, UV.x) * smoothstep(1.0, 0.92, UV.x) * smoothstep(u * 1.35 - 0.55, u * 1.35 - 0.35, n);
}
