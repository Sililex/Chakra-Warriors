shader_type spatial;
// Altı Yol Bilge Modu: bedeni ince turuncu bir hale çizer, üstünden altın kıvılcım telleri kopar
render_mode unshaded, cull_front, depth_test_disabled, depth_draw_never, shadows_disabled, blend_premul_alpha, fog_disabled;
#include "res://shaders/mod_hacim.gdshaderinc"
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 ro = CAMERA_POSITION_WORLD, rd = normalize(wp - ro); vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(derin, SCREEN_UV).r, 1.0);
	vec2 ar = aralik(ro, rd, MODEL_MATRIX, length(v.xyz / v.w)); if (ar.y <= ar.x) discard;
	const int N = 18; float ad = (ar.y - ar.x) / float(N), t = ar.x + ad * h3(vec3(FRAGCOORD.xy, 1.0)), orta = dot((ka[0].xyz + kb[0].xyz) * 0.5 - ro, rd), a = 0.0; vec3 c = vec3(0.0);
	for (int i = 0; i < N; i++) {
		vec3 p = ro + rd * t, q = p / olc; float arka = smoothstep(-0.05, 0.30, t - orta);
		float d = alan(p, 0.70, 1.0), en = 0.20 * olc * (1.0 + 0.7 * kabar);
		if (d < en) {
			float s = clamp(d / en, 0.0, 1.0), n = ns(vec3(q.x * 9.0, q.y * 2.6 - TIME * 2.8, q.z * 9.0));
			float y = (pow(1.0 - s, 2.2) * 0.9 + 0.7 * smoothstep(0.62, 0.88, n) * (1.0 - s)) * mix(0.01, 1.0, arka);
			vec3 r = mix(vec3(1.0, 0.86, 0.36), vec3(1.0, 0.40, 0.03), smoothstep(0.0, 0.75, s));
			float al = 1.0 - exp(-y * ad * 10.0 / olc); c += (1.0 - a) * al * r * 1.2; a += (1.0 - a) * al;
		}
		if (a > 0.96) break;
		t += ad;
	}
	ALBEDO = c * guc; ALPHA = a * guc;
}
