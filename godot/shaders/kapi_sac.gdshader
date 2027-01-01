shader_type spatial;
// Ölüm Kapısı: saç kan buharıyla kızarır, uçlarına doğru yanar
render_mode cull_back, depth_draw_never, shadows_disabled;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform float guc = 1.0;
varying vec3 rp;
void vertex() { rp = VERTEX; VERTEX += NORMAL * 0.0012; }
void fragment() { float n = ns(rp * vec3(26.0, 9.0, 26.0) + vec3(0.0, -TIME * 2.2, 0.0)), f = 1.0 - clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0);
	ALBEDO = mix(vec3(0.42, 0.01, 0.015), vec3(0.95, 0.12, 0.05), n); EMISSION = vec3(1.0, 0.13, 0.05) * (0.25 + 0.9 * smoothstep(0.45, 0.8, n) + 0.8 * pow(f, 2.0)) * guc; ROUGHNESS = 0.6; ALPHA = 0.80 * guc; }
