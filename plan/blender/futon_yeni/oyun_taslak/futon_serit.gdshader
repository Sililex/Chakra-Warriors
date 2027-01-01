// TASLAK (oyunda denenmedi). Yeri: shaders/futon/futon_serit.gdshader. Üretim biçimi: plan/blender/futon_yeni/hava.py
// COLOR.r = palet sırası / 8, COLOR.g = parçanın kopma eşiği, COLOR.b = zemin rengi payı. Saydamlık yok, yalnız discard.
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
instance uniform float katman = 0.0;   // oynatıcı yazar; burada kullanılmaz
instance uniform float ara = 0.0;      // kareler basamaklı: ara değer bilerek yok
instance uniform float yirt = 0.0;     // 0..1 bitişte parça parça kopma
instance uniform float isi = 1.0;
instance uniform float tohum = 0.0;
instance uniform vec3 zemin = vec3(-1.0);   // atıldığı yerin toprak rengi (doğrusal); -1 = paletteki
uniform vec3 p0; uniform vec3 p1; uniform vec3 p2; uniform vec3 p3; uniform vec3 p4; uniform vec3 p5; uniform vec3 p6; uniform vec3 p7;
global uniform float g_night;
void fragment() {
	if (COLOR.g < yirt) discard;
	int i = int(round(COLOR.r * 8.0));
	vec3 c = i == 0 ? p0 : i == 1 ? p1 : i == 2 ? p2 : i == 3 ? p3 : i == 4 ? p4 : i == 5 ? p5 : i == 6 ? p6 : p7;
	if (zemin.x >= 0.0 && (i == 4 || i == 5)) c = mix(c, zemin * (i == 4 ? 0.62 : 1.18), COLOR.b);
	ALBEDO = c * mix(1.0, 0.45, g_night);
}
