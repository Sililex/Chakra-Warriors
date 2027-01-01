shader_type spatial;
render_mode cull_disabled;
// Duvara / kapıya asılı bez (konoha_set_b, konoha_kapi): üstü askıda sabit, aşağı indikçe rüzgârda ağır ağır dalgalanır. z ekseni duvardan dışarı.
uniform vec3 renk : source_color = vec3(0.70, 0.13, 0.10);
uniform float tepe = -0.55;   // askının yerel yüksekliği
uniform float boy = 2.55;
void vertex() {
	float a = clamp((tepe - VERTEX.y) / boy, 0.0, 1.0);
	float f = MODEL_MATRIX[3].x * 0.31 + MODEL_MATRIX[3].z * 0.17;
	float r = 0.55 + 0.45 * sin(TIME * 0.41 + f);
	VERTEX.z += a * r * (0.10 + 0.07 * sin(TIME * 2.2 - VERTEX.y * 2.6 + VERTEX.x * 1.4 + f));
	VERTEX.x += a * a * 0.03 * sin(TIME * 1.3 + f);
}
void fragment() {
	ALBEDO = renk;
	ROUGHNESS = 0.95;
	SPECULAR = 0.15;
	BACKLIGHT = renk * 0.3;
}
