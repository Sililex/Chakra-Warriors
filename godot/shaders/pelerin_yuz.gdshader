// 1. hâlde yüzü saran chakra: ten altından seçilir, göz çevresi açık kalır (canavar gözü görünsün), kenarlar ve çene parlar
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, blend_mix, shadows_disabled;
#include "res://shaders/pelerin.gdshaderinc"
uniform vec3 oz : source_color = vec3(1.0, 0.8, 0.5);
uniform vec3 kenar : source_color = vec3(1.0, 0.15, 0.02);
uniform float yog = 0.5;
uniform float gel = 1.0;
uniform vec3 goz_r;
uniform vec3 goz_l;
varying vec3 r;
void vertex() { r = VERTEX; VERTEX += NORMAL * 0.0022; }
void fragment() {
	vec3 o = (goz_r + goz_l) * 0.5; float D = max(0.01, abs(goz_r.x - goz_l.x) * 0.5);
	vec2 q = vec2(abs(r.x - o.x) - D, r.y - o.y) / D;
	float ak = pn3(r * 34.0 - vec3(0.0, TIME * 1.3, 0.0)) * 0.6 + pn3(r * 75.0 - vec3(0.0, TIME * 2.0, 0.0)) * 0.4;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.5);
	float goz = smoothstep(0.50, 0.78, length((q - vec2(0.04, 0.0)) / vec2(0.90, 0.56)));   // 0 gözün içi, 1 dışı
	float cev = goz * (1.0 - smoothstep(0.7, 1.35, length(q / vec2(0.95, 0.62))));   // gözün çevresinde koyulaşma
	vec3 k = kabarcik(r * 42.0 - vec3(0.0, TIME * 0.8, 0.0), TIME);
	float hal = smoothstep(0.0, 0.16, k.x) * (1.0 - smoothstep(0.16, 0.60, k.x)) * (1.0 - k.y * k.y) * smoothstep(-0.2, 0.9, k.z);
	vec3 c = mix(kenar * (0.62 + 0.55 * ak), oz, clamp(rim * 0.7 + hal * 0.35, 0.0, 1.0));
	ALBEDO = mix(c, kenar * 0.30, cev * 0.55);
	float a = smoothstep(0.0, 1.0, gel * 1.6 - 0.6 * ak);
	ALPHA = clamp(yog + 0.16 * (ak - 0.5) + rim * 0.35 + hal * 0.15 + cev * 0.15, 0.0, 0.93) * goz * a;
}
