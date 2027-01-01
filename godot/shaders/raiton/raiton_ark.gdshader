shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
// Raiton enerji boyası (plan/blender/raiton/shader_uret.py). Öz HDR parlar, öz -> bant geçişli, kenar bandın koyu tonu (kara çizgi yok).
// COLOR.r ton (0..4)/8, g kopma sırası, b kabuk, a nabız payı; UV = (boyunca, rastgele)
uniform float parla = 2.60;
instance uniform float ara = 0.0;
instance uniform float isi = 0.0;
instance uniform float yirt = 0.0;
instance uniform float tohum = 0.0;
instance uniform float katman = 0.0;
uniform float dil_boy = 0.0;
uniform int akis = 0;
uniform vec3 c_beyaz = vec3(4.0, 4.0, 4.0);
uniform vec3 c_sari = vec3(0.4, 1.4, 3.0);
uniform vec3 c_turuncu = vec3(0.1, 0.4, 1.6);
uniform vec3 c_kizil = vec3(0.03, 0.08, 0.5);
uniform vec3 c_kor = vec3(0.01, 0.01, 0.06);
uniform vec4 boya = vec4(0.0, 0.0, 0.0, 0.0);   // nabız: gövde boyunca sayı, hız (1/sn), boy payı, nabzın tonu
uniform int yol_n = 0;                          // >1: gövde bu noktalar boyunca bükülür (kement)
uniform float yol_boy = 1.0;
uniform vec3 yol[24];

void vertex() {
	if (yol_n > 1) {
		float s = clamp(-VERTEX.z / yol_boy, 0.0, 1.0) * float(yol_n - 1);
		int i = min(int(s), yol_n - 2);
		vec3 a = yol[i], b = yol[i + 1];
		vec3 g = b - a;
		g = length(g) > 0.0001 ? normalize(g) : vec3(0.0, 0.0, 1.0);
		vec3 sg = cross(g, vec3(0.0, 1.0, 0.0));
		sg = length(sg) > 0.05 ? normalize(sg) : vec3(1.0, 0.0, 0.0);
		vec3 us = cross(sg, g);
		VERTEX = mix(a, b, s - float(i)) + sg * VERTEX.x + us * VERTEX.y;
	}
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	if ((COLOR.b > 0.5) == FRONT_FACING) discard;
	{ hd_k *= (hd_ken((COLOR.g + 0.001) - (yirt))); }
	int k = int(COLOR.r * 8.0 + 0.5);
	if (boya.x > 0.0 && COLOR.a > 0.5) {
		float t = floor(TIME * 15.0) / 15.0;
		if (fract(UV.x * boya.x + UV.y * 7.0 + tohum - t * boya.y) < boya.z) k = int(boya.w + 0.5);
	}
	float f = clamp(1.0 - abs(dot(normalize(NORMAL), normalize(VIEW))), 0.0, 1.0);   // gövdenin kenarına doğru 0 -> 1
	vec3 col;
	if (k <= 0) col = mix(c_beyaz * parla, c_sari * (0.5 + 0.5 * parla), smoothstep(0.35, 0.95, f));
	else if (k == 1) col = mix(c_sari * 1.25, c_turuncu, smoothstep(0.2, 0.9, f));
	else if (k == 2) col = mix(c_turuncu, c_kizil, smoothstep(0.3, 1.0, f));
	else if (k == 3) col = c_kizil;
	else col = mix(c_turuncu, c_kizil, 0.6);       // eski kara kontur: bandın koyu tonu, ince
	ALBEDO = col;
	if (hd_k < 0.5) { discard; }
}
