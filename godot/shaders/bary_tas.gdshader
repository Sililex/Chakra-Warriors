shader_type spatial;
// Baryon'un katı parçaları: kopuk kaya levha (kenarı kor) ve kara mühür çizgisi. K.g kenar
render_mode cull_disabled;
#include "res://shaders/kmod.gdshaderinc"
uniform bool kuy = false;
uniform int tur = 0;
uniform float ac = 1.0;
uniform float omr = 1.0;
varying vec3 kp;
void vertex() { kp = VERTEX; if (kuy) { float s = UV.x; kuyruk(VERTEX, NORMAL, UV); VERTEX += NORMAL * 0.008 * sin(TIME * 2.5 + s * 40.0); } }
void fragment() {
	vec3 n = normalize(NORMAL); if (dot(n, VIEW) < 0.0) n = -n;
	if (min(ac * 1.35, omr * 1.25 + 0.05) - UV.x * 0.95 < 0.0) discard;
	if (tur == 1) { ALBEDO = vec3(0.012, 0.002, 0.004); ROUGHNESS = 0.6; }
	else { float d = ns(kp * 60.0); ALBEDO = mix(vec3(0.016, 0.011, 0.011), vec3(0.07, 0.045, 0.040), d); ROUGHNESS = 0.7;
		EMISSION = vec3(1.0, 0.20, 0.015) * (pow(COLOR.g, 6.0) * (1.7 + 0.6 * sin(TIME * 3.0 + kp.z * 9.0)) + 0.012) * isi * (1.0 - 0.75 * catlak); }
	NORMAL = n;
}
