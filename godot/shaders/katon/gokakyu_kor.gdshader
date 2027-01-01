shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
// Savrulan kıvılcım: sarıdan kızıla soğur, küçülerek söner
void vertex() { COLOR = COLOR; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float u = COLOR.a;
	ALBEDO = mix(mix(vec3(0.6, 0.05, 0.015), vec3(1.4, 0.3, 0.01), hd_ken((u) - (0.3))), vec3(2.2, 1.2, 0.02), hd_ken((u) - (0.65)));   // anime boya: üç keskin ton
}
