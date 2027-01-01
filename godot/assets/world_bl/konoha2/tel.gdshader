shader_type spatial;
render_mode cull_disabled;
// 1 birimlik tel: boyu örneğin ölçeğinden, sarkması özel veriden (metre); uçlarda sabit, ortada hafif rüzgâr
void vertex() {
	float w = 4.0 * VERTEX.x * (1.0 - VERTEX.x);
	vec3 o = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float d = distance(o, CAMERA_POSITION_WORLD);
	VERTEX += vec3(0.0, NORMAL.y, NORMAL.z) * clamp(d * 0.0005 - 0.012, 0.0, 0.045);   // uzakta kırpışmasın
	VERTEX.y -= w * INSTANCE_CUSTOM.x;
	VERTEX.z += w * sin(TIME * 1.1 + MODEL_MATRIX[3].x * 0.3 + MODEL_MATRIX[3].z * 0.2) * 0.05;
}
void fragment() {
	ALBEDO = vec3(0.022, 0.022, 0.028);
	ROUGHNESS = 0.9;
	SPECULAR = 0.2;
}
