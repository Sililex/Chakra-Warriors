shader_type spatial;
// Sangokō: bedende dallanan mercan damarı; kökten uca doğru uzar (doku: r damar, g öz, b kökten uzaklık)
render_mode unshaded, cull_back, blend_mix, depth_draw_never, shadows_disabled;
uniform sampler2D desen : hint_default_black, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float ac = 1.0;
uniform float isi = 1.0;
varying float sira;
void vertex() { sira = COLOR.r; VERTEX += NORMAL * 0.006; vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX += inverse(mat3(MODEL_MATRIX)) * (normalize(CAMERA_POSITION_WORLD - w) * 0.012); }
void fragment() {
	vec3 d = texture(desen, UV).rgb;
	float uz = 1.0 - smoothstep(ac * 1.5 - sira * 0.4 - 0.06, ac * 1.5 - sira * 0.4, d.b);
	float atim = 0.8 + 0.6 * smoothstep(0.86, 1.0, sin(d.b * 7.0 - TIME * 2.4 + sira * 6.28));
	ALBEDO = mix(vec3(1.0, 0.030, 0.045), vec3(1.0, 0.36, 0.28), d.g) * 2.6 * isi * atim;
	ALPHA = smoothstep(0.10, 0.60, d.r) * uz * clamp(isi, 0.0, 1.0);
}
