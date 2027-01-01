shader_type spatial;
render_mode cull_disabled;
// sokak feneri dizisi: direklerde sabit, ortaya dogru artan ruzgar salinimi (her dizi kendi yerine gore farkli evrede)
uniform sampler2D doku : source_color, filter_linear_mipmap;
uniform float yari = 7.8;
global uniform float g_night;
void vertex() {
	float w = max(0.0, cos(clamp(VERTEX.x / yari, -1.0, 1.0) * 1.5708));
	float f = MODEL_MATRIX[3].x * 0.31 + MODEL_MATRIX[3].z * 0.17;
	VERTEX.z += w * (sin(TIME * 1.3 + f) * 0.17 + sin(TIME * 2.7 + f * 2.0 + VERTEX.x * 0.9) * 0.05);
	VERTEX.x += w * sin(TIME * 2.1 + f + VERTEX.x * 1.7) * 0.03;
}
void fragment() {
	vec3 c = texture(doku, UV).rgb * COLOR.rgb;
	ALBEDO = c;
	ROUGHNESS = 0.9;
	float k = smoothstep(0.1, 0.3, COLOR.r - COLOR.g);      // yalnız kırmızı kâğıt yanar (ip ve başlık değil)
	float tit = 1.0 - 0.06 * sin(TIME * 6.0 + NODE_POSITION_WORLD.x + UV.x * 40.0);
	EMISSION = c * k * mix(vec3(0.35), vec3(2.6, 1.75, 1.05) * tit, g_night) + vec3(0.16, 0.05, 0.012) * k * g_night;
	ALBEDO = c * (1.0 - 0.6 * k * g_night);
}
