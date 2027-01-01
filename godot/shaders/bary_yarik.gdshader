shader_type spatial;
// Kurama'nın Baryon vuruşu: havayı yırtan pençe yarığı. UV.x boy, UV.y en; ak öz -> kızıl -> kara lif; uçtan uca koşar, sonra incelip kapanır
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform float u = 0.0;
varying float rs;
void vertex() { rs = COLOR.r; }
void fragment() {
	float v = clamp(u * 1.25 - rs * 0.25, 0.0, 1.0), bas = smoothstep(0.0, 0.30, v) * 1.15, x = UV.x, y = abs(UV.y - 0.5) * 2.0;
	float en = pow(sin(3.14159 * clamp(x, 0.0, 1.0)), 0.8) * (1.0 - smoothstep(0.35, 1.0, v)), n = ns(vec3(x * 14.0, UV.y * 5.0, rs * 40.0 + u * 3.0));
	float d = y / max(en, 0.001) + (n - 0.5) * 0.35;
	if (x > bas || d > 1.0) discard;
	vec3 c = d < 0.30 ? mix(vec3(1.0, 0.96, 0.92), vec3(1.0, 0.45, 0.35), d / 0.30) : mix(vec3(1.0, 0.10, 0.07), vec3(0.45, 0.0, 0.01), (d - 0.30) / 0.70);
	c = mix(c, vec3(0.03, 0.0, 0.005), smoothstep(0.62, 0.75, n) * step(0.35, d));
	ALBEDO = c * (d < 0.4 ? 1.7 : 1.15); ALPHA = 1.0 - smoothstep(0.75, 1.0, d);
}
