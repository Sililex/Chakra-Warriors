shader_type spatial;
// 7. ve 8. kapının vuruşundan çıkan sıkışmış hava sütunu (Hirudora / Sekizō saydam direği): yivleri döner, öne doğru koşup dağılır
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, blend_mix;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform float t = 0.0;
uniform vec3 renk = vec3(0.85, 0.95, 1.0);
uniform float guc = 1.0;
varying float yv;
void vertex() { yv = COLOR.r; float a = t * 2.6 + UV.y * 1.2, ca = cos(a), sa = sin(a); VERTEX.xy = mat2(vec2(ca, sa), vec2(-sa, ca)) * VERTEX.xy * (0.6 + 0.75 * t); }
void fragment() {
	float d = abs(dot(normalize(NORMAL), VIEW)), s = UV.y, on = t * 1.75, b = smoothstep(on, on - 0.22, s) * smoothstep(on - 0.95, on - 0.35, s);
	float n = fb(vec3(cos(UV.x * 6.28318) * 2.0, sin(UV.x * 6.28318) * 2.0, s * 3.5 - t * 7.0)), k = pow(1.0 - d, 1.5) * 0.75 + smoothstep(0.55, 0.95, yv) * 0.40;
	float a = k * b * smoothstep(0.28 + t * 0.30, 0.62 + t * 0.30, n) * smoothstep(0.0, 0.06, s);
	ALBEDO = mix(renk, vec3(1.0), smoothstep(0.45, 0.9, k * n * 1.6)) * 1.25; ALPHA = clamp(a * guc * 1.25, 0.0, 0.8);
}
