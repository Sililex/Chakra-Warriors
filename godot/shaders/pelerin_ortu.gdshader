// 1. hâl: bedeni saran kaynayan chakra örtüsü (2. hâlde kara bedenin dışındaki ince hale)
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque, blend_mix, shadows_disabled;
#include "res://shaders/pelerin.gdshaderinc"
uniform vec3 oz : source_color = vec3(1.0, 0.8, 0.5);
uniform vec3 kenar : source_color = vec3(1.0, 0.15, 0.02);
uniform float sis = 0.022;      // örtünün kalınlığı
uniform float yog = 0.5;        // koyuluk: kuyruk sayısıyla artar
uniform float gel = 1.0;        // açılış: karından bedene yayılır
uniform float hiz = 1.0;
uniform float hale = 0.0;       // 2. hâlin dış halesi: kalçada söner
uniform vec3 orta = vec3(0.0, 0.95, 0.0);
varying vec3 r;
void vertex() {
	r = CUSTOM0.xyz;
	float b = pn3(r * 9.0 - vec3(0.0, TIME * 1.6 * hiz, 0.0));
	vec3 k = kabarcik(r * 8.0 - vec3(0.0, TIME * 0.35 * hiz, 0.0), TIME * hiz);
	VERTEX += NORMAL * sis * (0.45 + 0.7 * b + 0.8 * k.x);
}
void fragment() {
	float a = clamp(gel * 1.5 - length(r - orta), 0.0, 0.12) / 0.12;
	float rim = pow(1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 1.7);
	vec3 k = kabarcik(r * 15.0 - vec3(0.0, TIME * 0.5 * hiz, 0.0), TIME * hiz);
	float hal = smoothstep(0.0, 0.16, k.x) * (1.0 - smoothstep(0.16, 0.60, k.x)) * (1.0 - k.y * k.y) * smoothstep(-0.2, 0.9, k.z) * 0.8;   // kabarcığın parlak zarı
	float ak = pn3(r * 6.0 - vec3(0.0, TIME * 1.1 * hiz, 0.0));
	float uc = (1.0 - a) * step(0.001, a);
	ALBEDO = mix(kenar * (0.55 + 0.6 * ak), oz, clamp(rim * 0.75 + hal * 0.55 + uc, 0.0, 1.0)) * (1.0 + 0.5 * rim);
	a *= 1.0 - hale * (1.0 - smoothstep(0.13, 0.27, length((r - orta) * vec3(0.8, 1.0, 1.0))));
	ALPHA = clamp(yog * (0.40 + 0.35 * ak) + rim * 0.65 + hal * 0.35, 0.0, 0.96) * a;
}
