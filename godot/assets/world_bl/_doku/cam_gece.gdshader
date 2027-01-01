shader_type spatial;
render_mode cull_disabled;
// Kumo'nun özel yapılarının pencere camı (plan/blender/cam_isik.py): UV.x pencere numarası, UV.y camdaki yükseklik; gece odaların çoğu yanar
uniform vec3 renk : source_color = vec3(0.3, 0.44, 0.55);
uniform float pay = 0.75;
global uniform float g_night;
#include "res://shaders/oda_zar.gdshaderinc"
void fragment() {
	ALBEDO = renk * mix(0.75, 1.15, UV.y);
	ROUGHNESS = 0.35;
	float z = oda_zar(ivec3(int(UV.x + 0.5), 0, 0), 0u);
	if (z > 1.0 - pay) EMISSION = vec3(1.0, 0.66, 0.30) * 1.5 * mix(0.55, 1.0, fract(z * 7.31)) * (0.7 + 0.3 * UV.y) * g_night;
}
