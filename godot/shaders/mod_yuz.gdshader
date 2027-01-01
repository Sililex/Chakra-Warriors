shader_type spatial;
// Mod yüz boyası: yüz derisinin üst geçişi. Göz yerleri yüzün kendi ölçüsünden (eye_c_r / eye_c_l)
// tur 7 Hakuja (mor göz gölgesi)  8 Samehada (göz altı solungaç çizgileri)  9 Senninka (koyu göz çevresi)  10 Bilge (turuncu göz kapağı)
render_mode blend_mix, depth_draw_never, cull_back, shadows_disabled;
uniform int tur = 10;
uniform float guc = 1.0;
uniform float kabar = 0.0;
uniform vec3 eye_c_r;
uniform vec3 eye_c_l;
varying vec3 lp;
void vertex() { lp = VERTEX; VERTEX += NORMAL * 0.0004; }
void fragment() {
	vec3 o = (eye_c_r + eye_c_l) * 0.5; float D = abs(eye_c_r.x - eye_c_l.x) * 0.5; vec2 q = vec2(abs(lp.x - o.x) - D, lp.y - o.y) / D; vec3 c = vec3(0.0); float a = 0.0;   // q.x: burundan dışa
	if (abs(lp.z - o.z) > D * 2.2) discard;
	if (tur == 10) {
		float r = length(vec2(q.x - 0.06 - q.y * 0.18, q.y - 0.10) / vec2(0.78, 0.56)); a = 1.0 - smoothstep(0.86, 1.0, r); c = mix(vec3(0.93, 0.36, 0.05), vec3(0.72, 0.17, 0.03), smoothstep(0.55, 1.0, r));
	} else if (tur == 7) {
		float r = length(vec2(q.x - 0.10 + q.y * 0.10, q.y - 0.06) / vec2(0.95, 0.52)), k = (1.0 - smoothstep(0.02, 0.05, abs(q.x + 0.42 + (q.y + 0.2) * 0.30))) * step(q.y, 0.1) * step(-1.05, q.y); a = max(1.0 - smoothstep(0.86, 1.0, r), k); c = mix(vec3(0.38, 0.13, 0.46), vec3(0.22, 0.05, 0.30), smoothstep(0.4, 1.0, r));
	} else if (tur == 8) {
		for (int i = 0; i < 3; i++) { float y = q.y + 0.62 + float(i) * 0.17 + (q.x - 0.1) * (q.x - 0.1) * 0.35; a = max(a, (1.0 - smoothstep(0.022, 0.048, abs(y))) * (1.0 - smoothstep(0.36, 0.42, abs(q.x - 0.16)))); } c = vec3(0.07, 0.09, 0.15);
	} else if (tur == 9) {
		float r = length(vec2(q.x - 0.05, q.y) / vec2(0.80, 0.55)); a = (1.0 - smoothstep(0.60, 1.05, r)) * 0.9; float d = (1.0 - smoothstep(0.05, 0.13, abs(q.x - 0.25 - (q.y + 0.5) * 0.25))) * step(q.y, -0.3) * smoothstep(-1.7, -0.4, q.y); a = max(a, d); c = vec3(0.11, 0.065, 0.07);
	} else discard;
	ALBEDO = c; ROUGHNESS = 0.8; SPECULAR = 0.1; ALPHA = a * guc * 0.94;
}
