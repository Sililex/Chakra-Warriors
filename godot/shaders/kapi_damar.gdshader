shader_type spatial;
// Kapılar açıkken tenin üstünde kabaran damarlar (4+); Ölüm Kapısı'nda kanı kaynayan kızgın çatlaklar. CUSTOM0 = dinlenme konumu
render_mode cull_back, depth_draw_never, shadows_disabled;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform float k = 0.5;
uniform float olum = 0.0;
varying vec3 rp;
float dam(vec3 p) { vec3 q = p + 0.018 * vec3(ns(p * 21.0), ns(p * 19.0 + 5.0), ns(p * 23.0 + 9.0)); float a = 1.0 - abs(ns(q * vec3(11.0, 13.0, 13.0)) * 2.0 - 1.0), b = 1.0 - abs(ns(q * vec3(23.0, 25.0, 25.0) + 4.0) * 2.0 - 1.0); return max(smoothstep(0.90, 0.985, a), 0.7 * smoothstep(0.93, 0.995, b) * smoothstep(0.62, 0.85, a)); }
void vertex() { rp = CUSTOM0.xyz; VERTEX += NORMAL * 0.0015; }
void fragment() {
	float v = dam(rp), ust = dam(rp + vec3(0.0, 0.0035, 0.0)), nb = 0.75 + 0.25 * sin(TIME * 7.5 - rp.y * 5.0);
	vec3 c = mix(vec3(0.27, 0.10, 0.26), vec3(0.75, 0.36, 0.42), clamp(v - ust + 0.25, 0.0, 1.0)); ALBEDO = mix(c, vec3(0.9, 0.12, 0.04), olum);
	EMISSION = vec3(1.0, 0.16, 0.05) * olum * v * nb * 1.6; ROUGHNESS = 0.45; ALPHA = clamp(v * k * nb, 0.0, 0.9);
}
