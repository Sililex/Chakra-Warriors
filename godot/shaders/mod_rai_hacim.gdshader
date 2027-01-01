shader_type spatial;
// Şimşek zırhı: bedene yapışık yumuşak kılıf, içinde anlık çakan ince damarlar (Raikage)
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
		vec3 p = ro + rd * t, q = p / olc; float arka = smoothstep(-0.05, 0.30, t - orta), y = 0.0, s = 1.0, d = alan(p, 0.80, 1.0), en = 0.24 * olc * (1.0 + 0.6 * kabar);
		if (d < en) {
			s = clamp(d / en, 0.0, 1.0);
			float an = floor(TIME * 13.0), n = ns(vec3(q.x * 7.0 + an * 1.7, q.y * 5.0, q.z * 7.0 - an)), dm = 1.0 - smoothstep(0.0, 0.10, abs(n * 2.0 - 1.0));
			y = (pow(1.0 - s, 1.6) * 0.75 + dm * (1.0 - s) * 2.2) * mix(0.012, 1.0, arka); vec3 r = mix(k1, k0, clamp(dm * 0.8 + (1.0 - s) * 0.08, 0.0, 1.0));
			float al = 1.0 - exp(-y * yog * ad * 9.0 / olc); c += (1.0 - a) * al * r * 1.2; a += (1.0 - a) * al;
		}
		if (a > 0.96) break;
		t += ad;
	}
	ALBEDO = c * guc; ALPHA = a * guc;
}
