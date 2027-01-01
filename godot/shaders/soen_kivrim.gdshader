shader_type spatial;
// Sōen: bedendeki sarmal yarıklar; içlerinden mavi alev görünür (COLOR.r sıra: mod açılırken tek tek belirir)
render_mode blend_mix, cull_back, depth_draw_never, unshaded, shadows_disabled;
uniform float isi = 1.0;
uniform float ac = 1.0;
uniform sampler2D desen : hint_default_black, filter_linear_mipmap_anisotropic, repeat_disable;
varying float sr;
void vertex() { sr = COLOR.r; VERTEX += NORMAL * 0.0065;
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX += inverse(mat3(MODEL_MATRIX)) * (normalize(CAMERA_POSITION_WORLD - w) * 0.008); }
void fragment() {
	vec3 d = texture(desen, UV).rgb;
	float g = smoothstep(sr * 0.8, sr * 0.8 + 0.2, ac) * (0.86 + 0.14 * sin(TIME * 3.0 + sr * 40.0));
	ALBEDO = mix(vec3(0.02, 0.20, 1.0), mix(vec3(0.05, 0.40, 1.0), vec3(0.55, 0.90, 1.0), d.b), d.r) * mix(1.3, 3.6, d.r) * isi;
	ALPHA = max(d.r, d.g * 0.70) * g * clamp(isi, 0.25, 1.0);
}
