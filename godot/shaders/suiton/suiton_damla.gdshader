shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
// Üretildi: plan/blender/suiton/shader_uret.py. Suiton tekniklerinin savrulan damlaları (her tekniğin kendi damla modeliyle): beyaz çekirdek, mavi kıyı
global uniform float g_night;
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float bak = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	vec3 c = mix(vec3(0.30, 0.62, 0.86), vec3(0.92, 0.98, 1.0), hd_ken((bak) - (0.40)));   // iki keskin ton (anime boya)
	c *= mix(vec3(1.0), vec3(0.42, 0.50, 0.78), g_night);
	ALBEDO = c * COLOR.rgb;
}
