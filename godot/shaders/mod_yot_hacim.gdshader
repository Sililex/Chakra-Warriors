shader_type spatial;
// Yōton Chakra Modu: lavdan yayılan geniş, titreyen ısı; içinde yavaş kabaran turuncu kütleler (Rōshi)
render_mode unshaded, cull_front, depth_test_disabled, depth_draw_never, shadows_disabled, blend_premul_alpha, fog_disabled;
#include "res://shaders/mod_hacim.gdshaderinc"
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 ro = CAMERA_POSITION_WORLD, rd = normalize(wp - ro); vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(derin, SCREEN_UV).r, 1.0);
	vec2 ar = aralik(ro, rd, MODEL_MATRIX, length(v.xyz / v.w)); if (ar.y <= ar.x) discard;
	const int N = 20; float ad = (ar.y - ar.x) / float(N), t = ar.x + ad * h3(vec3(FRAGCOORD.xy, 1.0)), orta = dot((ka[0].xyz + kb[0].xyz) * 0.5 - ro, rd), a = 0.0; vec3 c = vec3(0.0);
	for (int i = 0; i < N; i++) {
		vec3 p = ro + rd * t, q = p / olc; float arka = smoothstep(-0.05, 0.30, t - orta);
		float d = alan(p, 0.52, 1.1), en = 0.42 * olc * (1.0 + 0.5 * kabar);
		if (d < en) {
			float s = clamp(d / en, 0.0, 1.0), n = fb(vec3(q.x * 3.0 + sin(q.y * 9.0 + TIME * 7.0) * 0.05, q.y * 1.6 - TIME * 1.3, q.z * 3.0));
			float y = pow(1.0 - s, 1.3) * smoothstep(0.30 + s * 0.30, 0.75, n) * mix(0.02, 1.0, arka);
			vec3 r = mix(vec3(0.85, 0.12, 0.02), vec3(1.0, 0.42, 0.08), smoothstep(0.05, 0.40, y)); r = mix(r, vec3(1.0, 0.78, 0.36), smoothstep(0.45, 0.85, y));
			float al = 1.0 - exp(-y * ad * 6.5 / olc); c += (1.0 - a) * al * r * 1.1; a += (1.0 - a) * al;
		}
		if (a > 0.96) break;
		t += ad;
	}
	ALBEDO = c * guc; ALPHA = a * guc;
}
