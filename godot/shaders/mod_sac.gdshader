shader_type spatial;
// Mod açıkken saçın kendisi chakraya döner (üst kaplama): dipten uca ışıyan teller
render_mode unshaded, cull_disabled, shadows_disabled, blend_mix, depth_draw_never;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform vec3 oz : source_color = vec3(1.0);
uniform vec3 uc : source_color = vec3(1.0, 0.5, 0.1);
uniform float isi = 1.0;
uniform float ort = 1.0;
uniform float guc = 1.0;
uniform float kabar = 0.0;
varying vec3 q; varying vec3 wn;
void vertex() { q = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - NODE_POSITION_WORLD; wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz); VERTEX += NORMAL * 0.0015; }
void fragment() {
	float f = 1.0 - clamp(abs(dot(normalize(NORMAL), VIEW)), 0.0, 1.0), n = fb(vec3(q.x * 26.0, q.y * 7.0 - TIME * 1.4, q.z * 26.0));
	vec3 c = mix(oz, uc, clamp(smoothstep(0.30, 0.95, f) * 0.75 + smoothstep(0.52, 0.72, n) * 0.55 + (0.5 - 0.5 * wn.y) * 0.45, 0.0, 1.0));
	ALBEDO = c * (isi + 0.5 * kabar) * (0.86 + 0.14 * wn.y); ALPHA = guc * ort;
}
