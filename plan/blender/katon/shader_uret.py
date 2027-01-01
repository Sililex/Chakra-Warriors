"""Her maddenin kendi gölgelendiricisi: ortak olan yalnız gövdeyi hareket ettiren köşe bölümü (katon_alev.gdshader'dan), yüzey baştan ayrı.
python plan/blender/katon/shader_uret.py -> godot/shaders/katon/katon_<madde>.gdshader"""
import os
K = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); D = K + '/godot/shaders/katon/'
s = open(D + 'katon_alev.gdshader', encoding='utf8').read().replace('\r\n', '\n')
bas = s[s.index('instance uniform float ara'):s.index('void fragment()')]
bas = bas.replace('varying vec3 vp;', 'uniform vec4 ek = vec4(0.0, 0.0, 0.0, 0.0);   // maddenin kendi ayarları\nvarying vec3 vp;\nvarying vec3 wnor;\nvarying float vomur;')
bas = bas.replace('	// boya uzayı\n', '	wnor = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;\n	vomur = omur;\n	// boya uzayı\n')
ORT = '''	vec3 q = vq;
	vec3 kay = vec3(gur(q * 0.7 + 5.0), gur(q * 0.7 + 23.0), gur(q * 0.7 + 41.0)) - 0.5;
	float n1 = gur(q + kay * 2.4);
	float n2 = gur(q * 2.3 + kay * 4.0 + 11.0);
	float leke = n1 * 0.62 + n2 * 0.38;
	float bak = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	if (yirt > 0.0 && leke < yirt * 1.05 - 0.05) discard;
'''
KAT = '''	if (katman > 0.0) {
		float esik = 0.80 - 0.42 * (1.0 - katman) * (1.0 - katman) + COLOR.a * 0.75 + smoothstep(0.42, 0.08, bak) * 0.22;
		if (leke < esik) discard;
	}
'''
M = {}
M['duz'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Boyalı düz tonlar. boya: leke, kontur eşiği, katman soğuması, çizgi; ek: geçiş yumuşaklığı, çizgi sıklığı, merkez ağırlığı, çizgi rengi (0 koyu, 1 açık)', ORT + KAT + '''	float T = COLOR.r + isi + (leke - 0.5) * boya.x - katman * boya.z + (bak - 0.6) * ek.z;
	float g = max(0.004, ek.x);
	vec3 c = mix(c_kizil, c_turuncu, smoothstep(0.28 - g, 0.28 + g, T));
	c = mix(c, c_sari, smoothstep(0.58 - g, 0.58 + g, T));
	c = mix(c, c_beyaz, smoothstep(0.92 - g, 0.92 + g, T));
	if (boya.w > 0.0) {
		float l = abs(gur(q * ek.y + kay * 1.5 + 31.0) * 2.0 - 1.0);
		c = mix(c, mix(c_kor, c_beyaz, ek.w), smoothstep(boya.w, boya.w * 0.45, l) * (1.0 - COLOR.a));
	}
	c = mix(c, c_kor, smoothstep(0.75, 0.95, COLOR.g) * COLOR.a);
	if (bak < boya.y) c = c_kor;
	ALBEDO = c;
''')
M['murekkep'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Parlak sulu boya alev + üstünde koyu fırça çizgisi (COLOR.a: 0.5 = çizgi kenarı). boya: leke, kontur eşiği, kopan parça eşiği, fırça titremesi; ek: geçiş yumuşaklığı, -, merkez ağırlığı, derz çizgisi', ORT + '''	float firca = (gur(q * 1.7 + kay * 2.0 + 61.0) - 0.5) * boya.w;
	if (katman > 0.0) {                                       // gövdeden kopup savrulan koyu çizgi parçaları
		float l = abs(gur(q * 0.9 + kay * 2.2 + 31.0) * 2.0 - 1.0);
		if (l > 0.16 || leke < boya.z + 0.12 * katman) discard;
		ALBEDO = katman > 0.6 ? c_kor : mix(c_kor, c_kizil, step(l, 0.06));
	} else {
		float T = COLOR.r + isi + (leke - 0.5) * boya.x + (bak - 0.6) * ek.z;
		float g = max(0.004, ek.x);
		vec3 c = mix(c_kizil, c_turuncu, smoothstep(0.28 - g, 0.28 + g, T));
		c = mix(c, c_sari, smoothstep(0.58 - g, 0.58 + g, T));
		c = mix(c, c_beyaz, smoothstep(0.92 - g, 0.92 + g, T));
		float a = COLOR.a + firca;
		c = mix(c, c_kizil, smoothstep(0.12, 0.46, a) * 0.55);
		float f = max(0.02, fwidth(COLOR.a));
		float m = smoothstep(0.5 - f, 0.5 + f, a);
		m = max(m, smoothstep(ek.w, ek.w + 0.05, COLOR.g + firca * 0.4));
		m = max(m, step(bak, boya.y * (0.45 + 1.1 * n1)));
		ALBEDO = mix(c, c_kor, m);
	}
''')
M['isik'] = ('unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled, fog_disabled', 'Saf ışık. boya: çekirdek keskinliği, titreşim, parıltı gücü, -; ek: kenar genişliği, -, kök rengi boyu (omurga), -', ORT + '''	float T = COLOR.r + isi;
	if (katman > 0.0) {
		ALBEDO = c_kizil;
		ALPHA = smoothstep(0.0, 0.35, bak) * smoothstep(0.85, 0.40, bak) * (1.0 - katman) * boya.z * smoothstep(0.1, 0.5, T);
	} else {
		float k = pow(bak, boya.x) + (leke - 0.5) * boya.y;
		float e = max(0.08, ek.x) + (1.0 - clamp(T, 0.0, 1.0)) * 0.45;
		vec3 c = mix(c_turuncu, c_sari, smoothstep(e * 0.45, e * 0.75, k));
		c = mix(c, c_beyaz, smoothstep(e * 0.8, e * 1.15, k));
		if (ek.z > 0.0) c = mix(c_kor, c, smoothstep(0.0, ek.z, vomur));
		ALBEDO = c;
		ALPHA = smoothstep(0.0, 0.12, bak);
	}
''')
M['tul'] = ('unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled, fog_disabled', 'Yarı saydam perde. boya: leke, çizgi, -, -; ek: taban örtücülük, çizgi örtücülüğü, kenar (0 yumuşak erir, 1 kenar parlar), soğukta saydamlaşma', ORT + '''	float T = COLOR.r + isi + (leke - 0.5) * boya.x;
	vec3 c = mix(c_kizil, c_turuncu, smoothstep(0.10, 0.45, T));
	c = mix(c, c_sari, smoothstep(0.45, 0.85, T));
	c = mix(c, c_beyaz, smoothstep(0.85, 1.25, T));
	float ciz = smoothstep(0.42, 0.72, n1);
	c = mix(c, c_beyaz, ciz * boya.y);
	float kn = mix(smoothstep(0.02, 0.55, bak), 0.35 + 1.3 * pow(1.0 - bak, 1.6), ek.z);
	if (ek.z > 0.5) c = mix(c, c_beyaz, smoothstep(0.55, 0.15, bak));
	ALBEDO = c;
	ALPHA = clamp((ek.x + ek.y * ciz) * kn * mix(1.0, smoothstep(0.0, 0.8, T), ek.w), 0.0, 1.0) * (1.0 - yirt) * (katman > 0.0 ? 0.5 * (1.0 - katman) : 1.0);
''')
M['yag'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Yanan koyu yağ. boya: girdap, parlama eşiği, -, -; ek: alt-üst tonlama, -, -, -', ORT + '''	if (katman > 0.0) discard;
	vec3 N = normalize(wnor);
	float dalga = gur(vp * 0.9 + kay * 1.2 + vec3(0.0, -TIME * 0.5, tohum * 9.0));
	float T = COLOR.r * 0.55 + isi + (N.y * 0.5 + 0.2) * ek.x + (dalga - 0.5) * boya.x;
	vec3 c = mix(c_kor, c_kizil, smoothstep(0.02, 0.10, T));
	c = mix(c, c_turuncu, smoothstep(0.26, 0.34, T));
	c = mix(c, c_sari, smoothstep(0.52, 0.62, T));
	vec3 yan = normalize(N + kay * 0.5);
	float p = dot(yan, normalize(vec3(0.35, 0.80, 0.45)));
	float p2 = dot(yan, normalize(vec3(-0.70, 0.35, 0.50)));
	c = mix(c, c_beyaz, max(step(boya.y, p), step(boya.y + 0.025, p2)));
	c = mix(c, c_kizil, smoothstep(0.30, 0.16, bak));
	ALBEDO = c;
''')
M['kul'] = ('cull_back, shadows_disabled, diffuse_lambert_wrap, specular_disabled', 'Işık alan mat kül. boya: ton oynaması, kor eşiği, kor nabzı, -; ek: yarık karartma, -, -, -', ORT + KAT + '''	float T = COLOR.r + isi;
	float u = normalize(wnor).y * 0.28 + 0.5 + (leke - 0.5) * boya.x - smoothstep(0.35, 0.9, COLOR.g) * ek.x;
	u += (gur(q * 4.6 + kay * 6.0 + 91.0) - 0.5) * 0.34;   // ince lif: kaya değil, savrulan kül
	vec3 c = mix(c_kor, c_kizil, smoothstep(0.02, 0.46, u));
	c = mix(c, c_turuncu, smoothstep(0.40, 0.86, u));
	ALBEDO = c;
	NORMAL = normalize(mix(NORMAL, VIEW, 0.45));
	ROUGHNESS = 1.0;
	float yer = gur(vp * 0.55 + vec3(tohum * 5.0, -TIME * 0.12, 60.0));   // kor: yalnız yer yer, ince kıvrımlar hâlinde
	float l = abs(gur(q * 1.3 + kay * 3.0 + 77.0) * 2.0 - 1.0);
	float k = smoothstep(0.55, 0.0, l) * smoothstep(0.35, 0.65, n2) * smoothstep(boya.y, boya.y + 0.10, yer + T * 0.12 + sin(TIME * 2.2 + vp.x * 1.4 + vp.z) * boya.z);
	ALBEDO *= 1.0 - k;
	EMISSION = mix(c_sari, c_beyaz, smoothstep(0.6, 1.0, k)) * k;
''')
M['dantel'] = ('unshaded, cull_disabled, shadows_disabled, fog_disabled', 'Delikli erimiş lifler. boya: delik eşiği, kıymık eşiği, -, -; ek: ince delik sıklığı, -, -, -', ORT + '''	float d = abs(gur(q * 1.35 + kay * 3.2 + 3.0) * 2.0 - 1.0);
	float d2 = abs(gur(q * ek.x + kay * 5.0 + 51.0) * 2.0 - 1.0);
	float lif = max(1.0 - d * 1.7, (1.0 - d2 * 2.2) * 0.9);
	if (lif < boya.x + katman * 0.35 - COLOR.a) discard;
	float u = lif - boya.x - katman * 0.35 + (COLOR.r + isi - 0.7) * 0.5;
	vec3 c = mix(c_kizil, c_turuncu, smoothstep(0.06, 0.14, u));
	c = mix(c, c_sari, smoothstep(0.24, 0.32, u));
	c = mix(c, c_beyaz, smoothstep(0.52, 0.62, u));
	float kiy = gur(vp * 3.4 + vec3(0.0, -TIME * 3.0, tohum * 7.0));
	if (kiy > boya.y || COLOR.a > 0.6) c = mix(c_kor, c_kizil, step(0.55, normalize(wnor).y));
	ALBEDO = c;
''')
M['koyu'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Ağır karanlık kütle. boya: leke, çatlak genişliği, katman soğuması, -; ek: kıvrım ışığı, yükseldikçe kararma (1/m), -, -', ORT + KAT + '''	float T = (COLOR.r + isi) * 0.55 + (leke - 0.5) * boya.x + (n2 - 0.5) * 0.35 - vp.y * ek.y - katman * boya.z;
	vec3 c = mix(c_kor, c_kizil, smoothstep(0.10, 0.20, T));
	c = mix(c, c_turuncu, smoothstep(0.42, 0.50, T));
	float l = abs(gur(q * 0.9 + kay * 2.0 + 77.0) * 2.0 - 1.0);
	float par = smoothstep(0.55, 0.85, COLOR.g) * ek.x + smoothstep(boya.y, boya.y * 0.3, l) * smoothstep(0.15, 0.5, T + 0.15);
	c = mix(c, c_sari, clamp(par, 0.0, 1.0));
	c = mix(c, c_beyaz, smoothstep(1.0, 1.5, par));
	c = mix(c, c_kor, smoothstep(0.40, 0.15, bak));
	ALBEDO = c;
''')
M['serap'] = ('unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled, fog_disabled', 'Isı dalgası. boya: bükme (ekran oranı), tel genişliği, -, -; ek: ısı tonu, kenar, -, -', ORT + '''	if (katman > 0.0) discard;
	vec2 b = vec2(n1 - 0.5, n2 - 0.5) * boya.x * smoothstep(0.0, 0.5, bak);
	vec3 a = textureLod(ekran, SCREEN_UV + b, 0.0).rgb;
	float l = abs(gur(q * 1.1 + kay * 2.5 + 31.0) * 2.0 - 1.0);
	float T = COLOR.r + isi;
	float tel = smoothstep(boya.y, boya.y * 0.3, l) * smoothstep(0.30, 0.75, T);
	a = mix(a, c_turuncu, ek.x * smoothstep(0.0, 1.1, T));
	a = mix(a, mix(c_sari, c_beyaz, smoothstep(0.8, 1.2, T)), tel);
	a = mix(a, mix(c_turuncu, mix(c_sari, c_beyaz, smoothstep(0.55, 0.9, bak)), smoothstep(0.25, 0.55, bak)), smoothstep(0.62, 0.88, T) * 0.85);   // dipteki hilaller
	a = mix(a, c_sari, smoothstep(0.30, 0.05, bak) * ek.y * smoothstep(0.2, 0.8, T));
	ALBEDO = a;
	ALPHA = max(smoothstep(0.05, 0.70, bak), smoothstep(0.75, 0.95, T) * smoothstep(0.0, 0.25, bak)) * (1.0 - yirt);   // kubbenin kenarı görünmez, yalnız hava bükülür
''')
M['hayalet'] = ('unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled', 'Hayalet yüz. COLOR: r kenara uzaklık, g çizgi, b göz, a ağız boşluğu. ek: örtücülük, çizgi gücü, göz gücü, -; isi = yüzün belirmesi (-1 yok, 0 tam)', '''	float yuz = clamp(1.0 + isi, 0.0, 1.0);
	float n1 = gur(vec3(vp.x * 5.0, vp.y * 3.2 - TIME * 2.6, tohum * 30.0));
	float n2 = gur(vec3(vp.x * 12.0, vp.y * 7.0 - TIME * 4.5, tohum * 30.0 + 9.0));
	float ust = smoothstep(0.10, 0.75, vp.y);
	float sd = (COLOR.r - 0.5) * 0.4 - max(0.0, n1 * 0.6 + n2 * 0.4 - 0.25) * 0.12 * ust;
	if (sd < 0.0 || n1 * 0.6 + n2 * 0.4 < yirt) discard;
	float cev = smoothstep(0.030, 0.006, sd);
	float ic = smoothstep(0.050, 0.062, sd) * smoothstep(0.082, 0.070, sd) * ust;
	float cz = smoothstep(0.35, 0.85, COLOR.g) * yuz;
	float goz = smoothstep(0.45, 0.60, COLOR.b) * yuz;
	float ag = smoothstep(0.45, 0.60, COLOR.a) * yuz;
	float titre = 0.85 + 0.15 * sin(TIME * 9.0 + tohum * 40.0);
	vec3 c = mix(c_kor, c_kizil, n1 * 0.7 + 0.3 * smoothstep(0.5, -0.5, vp.y));
	float a = ek.x * (0.75 + 0.5 * n1) * mix(1.0, 0.55, ust);
	c = mix(c, c_turuncu, max(cev, ic * 0.7)); a = mix(a, 0.95 * ek.y, max(cev, ic * 0.6));
	c = mix(c, c_turuncu, cz); a = mix(a, 0.85 * ek.y, cz);
	c = mix(c, c_kor * 0.25, ag); a = mix(a, 0.75, ag);
	c = mix(c, mix(c_sari, c_beyaz, smoothstep(0.65, 0.9, COLOR.b)) * titre, goz); a = mix(a, ek.z, goz);
	ALBEDO = c;
	ALPHA = clamp(a, 0.0, 1.0) * (1.0 - yirt);
''')
import sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import anime_boya
for k, (rm, ac, fr) in M.items():
    rm, fr = anime_boya.uygula(rm, fr, False)   # CLAUDE.md 25: keskin bant + kontur, saydam katman yok
    b = bas
    if k == 'serap': b = b.replace('varying vec3 vp;', 'uniform sampler2D ekran : hint_screen_texture, repeat_disable, filter_linear;\nvarying vec3 vp;')
    open(D + 'katon_%s.gdshader' % k, 'w', encoding='utf8', newline='').write('shader_type spatial;\nrender_mode %s;\n// Üretildi: plan/blender/katon/shader_uret.py. %s\n' % (rm, ac) + b + 'void fragment() {\n' + fr + '}\n')
print('yazildi', *M)
