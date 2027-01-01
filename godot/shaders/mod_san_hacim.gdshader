shader_type spatial;
// Sanmai no Shinka: dumansız, ipek gibi ak altın ateş; uzun kıvrık şeritler
render_mode unshaded, cull_front, depth_test_disabled, depth_draw_never, shadows_disabled, blend_premul_alpha, fog_disabled;
#include "res://shaders/mod_hacim.gdshaderinc"
uniform vec3 k0 = vec3(1.0);
uniform vec3 k1 = vec3(0.2, 0.5, 1.0);
uniform float yog = 1.0;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 ro = CAMERA_POSITION_WORLD, rd = normalize(wp - ro); vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(derin, SCREEN_UV).r, 1.0);
	vec2 ar = aralik(ro, rd, MODEL_MATRIX, length(v.xyz / v.w)); if (ar.y <= ar.x) discard;
	const int N = 20; float ad = (ar.y - ar.x) / float(N), t = ar.x + ad * h3(vec3(FRAGCOORD.xy, 1.0)), orta = dot((ka[0].xyz + kb[0].xyz) * 0.5 - ro, rd), a = 0.0; vec3 c = vec3(0.0);
	for (int i = 0; i < N; i++) {
		vec3 p = ro + rd * t, q = p / olc; float arka = smoothstep(-0.05, 0.30, t - orta), y = 0.0, s = 1.0, d = alan(p, 0.48, 1.1), en = 0.32 * olc * (1.0 + 0.6 * kabar);
		if (d < en) {
			s = clamp(d / en, 0.0, 1.0);
			q += 0.09 * vec3(sin(q.y * 4.0 - TIME * 2.4), 0.0, cos(q.y * 3.4 - TIME * 2.0)); float n = 1.0 - abs(ns(vec3(q.x * 6.0, q.y * 1.5 - TIME * 1.7, q.z * 6.0)) * 2.0 - 1.0);
			y = smoothstep(0.50 + s * 0.38, 0.98, n) * (1.0 - s) * 2.1 * mix(0.012, 1.0, arka); vec3 r = mix(k1, k0, smoothstep(0.10, 0.60, (1.0 - s) * n));
			float al = 1.0 - exp(-y * yog * ad * 9.0 / olc); c += (1.0 - a) * al * r * 1.2; a += (1.0 - a) * al;
		}
		if (a > 0.96) break;
		t += ad;
	}
	ALBEDO = c * guc; ALPHA = a * guc;
}
