"""Raiton'un kendi gölgelendiricisi -> _tmp/taijutsu_yeni/paket/shaders/taijutsu/taijutsu_ark.gdshader (başka doğanın boyası kullanılmaz)"""
import os
K = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); D = K + '/_tmp/taijutsu_yeni/paket/shaders/taijutsu/'; os.makedirs(D, exist_ok=True)
S = '''shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
// Taijutsu boyası. Üretildi: plan/blender/taijutsu/shader_uret.py. Opak: öz + bant + kontur; kabukların (COLOR.b) yalnız arka yüzü çizilir.
// COLOR.r ton (0..4)/8, g kopma sırası (yirt büyüdükçe parça parça kopar), b kabuk, a nabız payı; UV = (boyunca, rastgele)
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
uniform float parla = 2.4;     // öz HDR çarpanı: oyunun parıltısı (glow) özü yakar (kullanıcı 2026-12-22: "çizgi film gibi, koddan farkı ne")
uniform float parla_bant = 1.5;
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

void fragment() {
	if ((COLOR.b > 0.5) == FRONT_FACING) discard;
	if (COLOR.g + 0.001 < yirt) discard;
	int k = int(COLOR.r * 8.0 + 0.5);
	if (boya.x > 0.0 && COLOR.a > 0.5) {
		float t = floor(TIME * 15.0) / 15.0;      // adım adım: kare kare akar
		if (fract(UV.x * boya.x + UV.y * 7.0 + tohum - t * boya.y) < boya.z) k = int(boya.w + 0.5);
	}
	vec3 T[5] = vec3[5](c_beyaz * parla, c_sari * parla_bant, c_turuncu, c_kizil, c_kor);
	if (k >= 4) {
		ALBEDO = mix(c_kizil, c_kor, 0.45);   // kontur: kara değil, koyu renkli ince kenar
	} else {
		// bant içinde öz -> orta -> kenar geçişi (bakış açısına göre); saydamlık yok
		float e = 1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0);
		float g = smoothstep(0.35, 0.95, e);
		ALBEDO = mix(T[k], T[min(k + 1, 3)], g * 0.85);
	}
}
'''
open(D + 'taijutsu_ark.gdshader', 'w', encoding='utf8', newline='').write(S); print('yazildi')
