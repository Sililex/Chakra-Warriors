shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, fog_disabled;
// Efsane yolları KATI boya: beş düz renk, iki basamak ışık, kontur modelin içinde (ters yüzlü dış kabuk). Saydamlık, gürültü, ortak kalıp yok:
// biçim tamamen her tekniğin kendi Blender modelindedir. Kaynak: plan/blender/efsane/shader/efsane_kati.gdshader
// Köşe rengi: r = renk sırası (0 beyaz, .25 sarı, .5 turuncu, .75 kızıl, 1 kor), g = ışıktan etkilenme (1 evet, 0 düz), b = söküm sırası, a = 0 kontur
instance uniform float ara = 0.0;
instance uniform float isi = 0.0;
instance uniform float yirt = 0.0;
instance uniform float tohum = 0.0;
instance uniform float katman = 0.0;
uniform float dil_boy = 0.0;
uniform vec3 c_beyaz = vec3(1.0);
uniform vec3 c_sari = vec3(0.6);
uniform vec3 c_turuncu = vec3(0.6, 0.1, 0.05);
uniform vec3 c_kizil = vec3(0.05, 0.07, 0.25);
uniform vec3 c_kor = vec3(0.01);
uniform vec4 ek = vec4(0.30, 0.52, 0.0, 0.0);   // gölge eşiği, gölge koyuluğu, -, -
global uniform float g_night;
varying vec3 wn;

void vertex() {
	vec3 hiz = vec3(UV.x, UV2.x, UV.y - 1.0);
	VERTEX += hiz * ara;
	wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
}

void fragment() {
	if (yirt > 0.0 && COLOR.b < yirt) discard;
	vec3 c = c_kor;
	if (COLOR.a > 0.5) {
		float i = COLOR.r * 4.0;
		c = i < 0.5 ? c_beyaz : (i < 1.5 ? c_sari : (i < 2.5 ? c_turuncu : (i < 3.5 ? c_kizil : c_kor)));
		float d = dot(normalize(wn), normalize(vec3(0.42, 0.78, 0.46)));
		if (COLOR.g > 0.5 && d < ek.x + isi) c *= ek.y;
	}
	ALBEDO = c * mix(vec3(1.0), vec3(0.42, 0.50, 0.78), g_night);
}
