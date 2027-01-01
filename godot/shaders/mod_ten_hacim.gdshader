shader_type spatial;
// Tenseigan Chakra Modu: bedene yapışık turkuaz örtü; kenarı uzun, kıvrık dillere ayrılır (Toneri)
render_mode unshaded, cull_front, depth_test_disabled, depth_draw_never, shadows_disabled, blend_premul_alpha, fog_disabled;
#include "res://shaders/mod_hacim.gdshaderinc"
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 ro = CAMERA_POSITION_WORLD, rd = normalize(wp - ro); vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(derin, SCREEN_UV).r, 1.0);
	vec2 ar = aralik(ro, rd, MODEL_MATRIX, length(v.xyz / v.w)); if (ar.y <= ar.x) discard;
	const int N = 20; float ad = (ar.y - ar.x) / float(N), t = ar.x + ad * h3(vec3(FRAGCOORD.xy, 1.0)), orta = dot((ka[0].xyz + kb[0].xyz) * 0.5 - ro, rd), a = 0.0; vec3 c = vec3(0.0);
	for (int i = 0; i < N; i++) {
		vec3 p = ro + rd * t, q = p / olc; float arka = smoothstep(-0.05, 0.30, t - orta);
		float d = alan(p, 0.62, 1.0), en = 0.30 * olc * (1.0 + 0.5 * kabar);
		if (d < en) {
			float s = clamp(d / en, 0.0, 1.0); q += 0.07 * vec3(sin(q.y * 6.0 - TIME * 3.0), 0.0, cos(q.y * 5.0 - TIME * 2.6));
			float n = fb(vec3(q.x * 4.0, q.y * 2.0 - TIME * 1.5, q.z * 4.0)), y = smoothstep(s * 0.72 + 0.10, s * 0.72 + 0.20, n) * (1.0 - s * 0.6) * mix(0.015, 1.0, arka);
			vec3 r = mix(vec3(0.62, 1.0, 0.94), vec3(0.02, 0.80, 0.66), smoothstep(0.05, 0.45, s)); r = mix(r, vec3(0.0, 0.42, 0.40), smoothstep(0.55, 1.0, s));
			float al = 1.0 - exp(-y * ad * 9.0 / olc); c += (1.0 - a) * al * r * 1.15; a += (1.0 - a) * al;
		}
		if (a > 0.96) break;
		t += ad;
	}
	ALBEDO = c * guc; ALPHA = a * guc;
}
