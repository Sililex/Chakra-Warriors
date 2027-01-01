"""Suiton maddelerinin gölgelendiricileri: yalnız gövdeyi kare arası akıtan köşe bölümü Katon aracından (katon_alev.gdshader) alınır,
yüzey (su boyası) baştan ve her madde kendi. python plan/blender/suiton/shader_uret.py -> godot/shaders/suiton/suiton_<madde>.gdshader
Renk adları Katon aracıyla aynı kalır (önizleme ve oynatıcı aynı adları verir), suda anlamları:
  c_beyaz = köpük / akış çizgisi beyazı, c_sari = ışık alan açık su, c_turuncu = orta ton, c_kizil = gölgedeki koyu ton, c_kor = kontur / derin
Köşe rengi: r = köpük (Blender'da damga 'isi' değeri), g = çukur, b = kalınlık, a = fırça çizgisi (Alan.murekkep)."""
import os
K = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); D = K + '/godot/shaders/suiton/'
s = open(K + '/godot/shaders/katon/katon_alev.gdshader', encoding='utf8').read().replace('\r\n', '\n')
bas = s[s.index('instance uniform float ara'):s.index('void fragment()')]
bas = bas.replace('varying vec3 vp;', 'uniform vec4 ek = vec4(0.0, 0.0, 0.0, 0.0);   // maddenin kendi ayarları\nglobal uniform float g_night;\nvarying vec3 vp;\nvarying vec3 vw;\nvarying vec3 wnor;\nvarying float vomur;')
bas = bas.replace('	// boya uzayı\n', '	wnor = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;\n	vw = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;\n	vomur = omur;\n	// boya uzayı\n')
GIR = '''	vec3 q = vq;
	vec3 kay = vec3(gur(q * 0.7 + 5.0), gur(q * 0.7 + 23.0), gur(q * 0.7 + 41.0)) - 0.5;
	float n1 = gur(q + kay * 2.4);
	float n2 = gur(q * 2.3 + kay * 4.0 + 11.0);
	float leke = n1 * 0.62 + n2 * 0.38;
	float bak = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	if (yirt > 0.0 && leke < yirt * 1.05 - 0.05) discard;
	vec3 N = normalize(wnor);
	float kp = COLOR.r + isi + (n2 - 0.5) * 0.55;            // köpük: Blender'da işaretlenen yerler, kenarı kabarık
	if (katman > 0.0 && kp < boya.w + katman * 0.25) discard;   // üst katmanlar yalnız köpükte: köpük gövdeden kabarır
'''
TON = '''	float T = dot(N, normalize(vec3(0.35, 0.80, 0.45))) * 0.5 + 0.5 + (leke - 0.5) * boya.x + ek.z;
	vec3 c = mix(c_kizil, c_turuncu, smoothstep(0.36, 0.41, T));
	c = mix(c, c_sari, smoothstep(0.70, 0.75, T));
	float l = abs(gur(q * ek.x + kay * 1.6 + 31.0) * 2.0 - 1.0);
	float cz = smoothstep(boya.z, boya.z * 0.5, l) * step(0.001, boya.z);
'''
KOP = '''	float f = smoothstep(boya.w, boya.w + 0.03, kp);
	float fk = smoothstep(boya.w - 0.11, boya.w - 0.03, kp) * (1.0 - f);
'''
SON = '''	float fw = max(0.02, fwidth(COLOR.a));
	c = mix(c, c_kor, smoothstep(0.5 - fw, 0.5 + fw, COLOR.a));
	c *= mix(vec3(1.0), vec3(0.42, 0.50, 0.78), g_night);
	ALBEDO = c;
'''
M = {}
M['ejder'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Su ejderi: soluk yeşilimsi mavi gövde, içinden akan beyaz damar çizgileri ve beyaz kontur (Suiryūdan). boya: leke, kontur eşiği, damar kalınlığı, köpük eşiği; ek: damar sıklığı, -, ton kayması, köpük kenarı koyuluğu',
              GIR + TON + KOP + '''	c = mix(c, c_beyaz, cz);
	c = mix(c, c_kor, fk * ek.w);
	c = mix(c, c_beyaz, f);
	c = mix(c, c_beyaz, smoothstep(boya.y, boya.y * 0.45, bak));
''' + SON)
M['duvar'] = ('unshaded, cull_disabled, shadows_disabled, fog_disabled', 'Su seddi: açık gök mavisi duvar, tepede kabaran köpük sırtı, yatay beyaz dalga çizgisi (Suijinheki). boya: leke, kontur eşiği, çizgi kalınlığı, köpük eşiği; ek: çizgi sıklığı, dalga çizgisi yüksekliği (m), ton kayması, köpük kenarı koyuluğu',
              GIR + TON + KOP + '''	float dal = abs(vp.y - ek.y - 0.35 * sin(vp.x * 1.3 + vp.z * 1.1 + TIME * 1.5) - 0.18 * (n1 - 0.5));
	c = mix(c, c_beyaz, smoothstep(0.10, 0.05, dal) * step(0.01, ek.y));
	c = mix(c, c_beyaz, cz * 0.85);
	c = mix(c, c_kor, fk * ek.w);
	c = mix(c, c_beyaz, f);
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak) * 0.6);
	vec2 fc = mod(floor(FRAGCOORD.xy), 4.0);
	float bay = (mod(fc.x + fc.y * 2.0, 4.0) * 4.0 + mod(fc.x * 3.0 + fc.y, 4.0)) / 16.0;   // 4x4 düzenli tarama
	if (smoothstep(3.2, 7.5, length(vw - CAMERA_POSITION_WORLD)) < bay * 0.92 + 0.04) discard;
''' + SON)
M['cam'] = ('unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled, fog_disabled', 'Saydam parlak su (Suikōdan köpekbalığı): doygun mavi, ortası saydam, kenarı dolu; boyuna beyaz hız çizgileri, burunda köpük. boya: leke, kenar genişliği, çizgi kalınlığı, köpük eşiği; ek: çizgi sıklığı, orta örtücülük, ton kayması, -',
              GIR + TON + KOP + '''	c = mix(c, c_beyaz, cz);
	float ken = smoothstep(boya.y, 0.08, bak);
	c = mix(c, c_kor, ken * 0.45);
	c = mix(c, c_beyaz, smoothstep(0.16, 0.06, bak));
	c = mix(c, c_beyaz, f);
''' + SON + '''	ALPHA = clamp(mix(ek.y, 1.0, max(ken, max(f, cz))) * (1.0 - yirt), 0.0, 1.0);
''')
M['derin'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Ağır koyu sel (Daibakufu): lacivert gövde, uzun ince beyaz akış telleri, önde gri çizgili kabarık köpük topakları. boya: leke, kontur eşiği, tel kalınlığı, köpük eşiği; ek: tel sıklığı, -, ton kayması, köpük kenarı koyuluğu',
              GIR + TON + KOP + '''	c = mix(c, c_beyaz, cz * (1.0 - smoothstep(0.5, 0.9, COLOR.g)));
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak));
	vec3 kc = mix(c_beyaz * 0.80, c_beyaz, smoothstep(0.30, 0.70, dot(N, normalize(vec3(0.35, 0.80, 0.45))) * 0.5 + 0.5 + (n1 - 0.5) * 0.4));
	c = mix(c, c_kor, fk * ek.w);
	c = mix(c, kc, f);
''' + SON)
M['serpinti'] = ('unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled, fog_disabled', 'Tanecikli su serpintisi (Teppōdama): gri-mavi, benek benek dağılan kenar, içte koyu sıçrama lekeleri. boya: leke, kenar dağılması, benek eşiği, köpük eşiği; ek: benek sıklığı, örtücülük, ton kayması, -',
              GIR + TON + KOP + '''	float tan = gur(vp * ek.x + vec3(tohum * 31.0, TIME * 0.7, 0.0)) * 0.6 + gur(vp * ek.x * 2.3 + 17.0) * 0.4;
	float ken = smoothstep(boya.y, 0.0, bak);
	if (tan < boya.z + ken * 0.55 + yirt * 0.4) discard;
	c = mix(c, c_kor, smoothstep(0.62, 0.70, n2) * 0.7);
	c = mix(c, c_beyaz, f);
''' + SON + '''	ALPHA = ek.y * (1.0 - yirt * 0.5);
''')
M['basinc'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Basınçlı ince su jeti (Suidanha): bakana dönük yüzü beyaz çekirdek, kıyısı buz mavisi, koyu çelik kontur; boyunca koşan basınç atımları. boya: leke, kontur eşiği, atım boşluğu, köpük eşiği; ek: atım sıklığı, atım hızı, ton, köpük kenarı',
              GIR + TON + KOP + '''	float uz = length(vp);
	float at = fract(uz * ek.x - TIME * ek.y + n1 * 0.4);
	if (uz > 1.5 && at < boya.z) discard;
	c = mix(c, c_beyaz, smoothstep(0.55, 0.80, bak));
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak));
	c = mix(c, c_kor, fk * ek.w);
	c = mix(c, c_beyaz, f);
''' + SON)
M['turkuaz'] = ('unshaded, cull_disabled, shadows_disabled, fog_disabled', 'Turkuaz su borusu (Mizurappa): iki sert tonlu parlak turkuaz, içinde sivri beyaz parıltı lekeleri, kıyısı beyaz sıçrama. boya: leke, beyaz kıyı eşiği, parıltı eşiği, köpük eşiği; ek: parıltı sıklığı, -, ton, köpük kenarı',
              GIR + '''	float T = dot(N, normalize(vec3(0.35, 0.80, 0.45))) * 0.5 + 0.5 + (leke - 0.5) * boya.x + ek.z;
	vec3 c = mix(c_turuncu, c_sari, smoothstep(0.52, 0.56, T));
	float pa = gur(q * ek.x + kay * 2.0 + 7.0);
	c = mix(c, c_beyaz, smoothstep(boya.z, boya.z + 0.02, pa) * smoothstep(0.45, 0.6, T));
	c = mix(c, c_kizil, smoothstep(0.30, 0.26, T));
''' + KOP + '''	c = mix(c, c_kor, fk * ek.w);
	c = mix(c, c_beyaz, f);
	c = mix(c, c_beyaz, smoothstep(boya.y, boya.y * 0.5, bak));
''' + SON)
M['burgu'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Burgulu su dişi (Suigadan): koyu deniz mavisi gövdeye dolanan beyaz sarmal oluklar, ucu köpük. boya: leke, kontur eşiği, oluk kalınlığı, köpük eşiği; ek: sarmal sıklığı, dönüş hızı, ton, köpük kenarı',
              GIR + TON + KOP + '''	float sar = fract(atan(vp.x, vp.y) / 6.2832 * 3.0 + vp.z * ek.x - TIME * ek.y + (n1 - 0.5) * 0.15);
	c = mix(c, c_beyaz, smoothstep(boya.z, boya.z * 0.5, abs(sar - 0.5)));
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak));
	c = mix(c, c_kor, fk * ek.w);
	c = mix(c, c_beyaz, f);
''' + SON)
M['kopek'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Dev su köpekbalığı (Daikōdan): koyu camgöbeği gövde, boyuna uzanan beyaz hız çizgileri, kalın koyu kontur. boya: leke, kontur eşiği, hız çizgisi kalınlığı, köpük eşiği; ek: çizgi sıklığı, çizgi akışı, ton, köpük kenarı',
              GIR + TON + KOP + '''	float hc = abs(fract(vp.x * ek.x * 0.7 + vp.y * ek.x + gur(vec3(vp.z * 0.15 + TIME * ek.y, 3.0, 7.0)) * 0.6) - 0.5);
	c = mix(c, c_beyaz, smoothstep(boya.z, boya.z * 0.4, hc) * smoothstep(0.45, 0.62, T));
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.45, bak));
	c = mix(c, c_kor, fk * ek.w);
	c = mix(c, c_beyaz, f);
''' + SON)
M['deniz'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Ağızdan boşalan deniz (Bakusui Shōha): gri-deniz mavisi, merkezden dışa ışınsal uzanan ince beyaz çizgiler (kaynakta sel yüzeyi böyle), kabaran yerde köpük. boya: leke, kontur eşiği, çizgi kalınlığı, köpük eşiği; ek: çizgi sayısı, çizgi kıvrımı, ton, köpük kenarı',
              GIR + TON + KOP + '''	float rr = length(vp.xz);
	float ra = atan(vp.x, vp.z) / 6.2832 * ek.x + rr * ek.y + (n1 - 0.5) * 0.5;
	float ci = abs(fract(ra) - 0.5);
	c = mix(c, c_beyaz, smoothstep(boya.z, boya.z * 0.4, ci) * smoothstep(1.0, 3.0, rr) * smoothstep(0.2, 0.5, N.y) * 0.9);
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak) * 0.8);
	c = mix(c, c_kor, fk * ek.w);
	c = mix(c, c_beyaz, f);
''' + SON)
M['serit'] = ('unshaded, cull_disabled, shadows_disabled, fog_disabled', 'Dönen su şeritleri (Suishōha): soluk gri-mavi ince şerit, boyunca yatay beyaz akış çizgileri, kıyısı beyaz. boya: leke, kıyı eşiği, çizgi kalınlığı, köpük eşiği; ek: çizgi sıklığı, akış hızı, ton, köpük kenarı',
              GIR + TON + KOP + '''	float yc = abs(fract(vp.y * ek.x + atan(vp.x, vp.z) * 0.3 - TIME * ek.y + (n1 - 0.5) * 0.4) - 0.5);
	c = mix(c, c_beyaz, smoothstep(boya.z, boya.z * 0.4, yc) * 0.85);
	c = mix(c, c_beyaz, smoothstep(boya.y, boya.y * 0.4, bak));
	c = mix(c, c_kor, fk * ek.w);
	c = mix(c, c_beyaz, f);
''' + SON)
M['el'] = ('unshaded, cull_disabled, shadows_disabled, fog_disabled', 'Dalga eli (Suihachi): koyu yosun yeşili-deniz suyu, iki sert ton, köpük tepeleri gri gölgeli beyaz, gövdede kıvrık açık damarlar. boya: leke, kontur eşiği, damar kalınlığı, köpük eşiği; ek: damar sıklığı, -, ton, köpük kenarı',
              GIR + '''	float T = dot(N, normalize(vec3(0.35, 0.80, 0.45))) * 0.5 + 0.5 + (leke - 0.5) * boya.x + ek.z;
	vec3 c = mix(c_kizil, c_sari, smoothstep(0.50, 0.54, T));
	float dm = abs(gur(q * ek.x + kay * 2.2 + 13.0) * 2.0 - 1.0);
	c = mix(c, c_turuncu, smoothstep(boya.z, boya.z * 0.5, dm));
''' + KOP + '''	vec3 kc = mix(c_beyaz * 0.78, c_beyaz, smoothstep(0.45, 0.6, T));
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak));
	c = mix(c, c_kor, fk * ek.w);
	c = mix(c, kc, f);
''' + SON)
M['kasirga'] = ('unshaded, blend_mix, depth_draw_opaque, cull_back, shadows_disabled, fog_disabled', 'Avuçtan burgu akıntı (Hahonryū): yarı saydam gri-mavi, eksen çevresinde dönen beyaz girdap çizgileri, kıyısı dolu. boya: leke, kıyı eşiği, girdap çizgi kalınlığı, köpük eşiği; ek: girdap sıklığı, dönüş hızı, saydamlık, -',
              GIR + TON + KOP + '''	float gd = abs(fract(atan(vp.x, vp.y) / 6.2832 * 2.0 + vp.z * ek.x - TIME * ek.y + (n1 - 0.5) * 0.3) - 0.5);
	float cg = smoothstep(boya.z, boya.z * 0.4, gd);
	c = mix(c, c_beyaz, cg);
	float ken = smoothstep(boya.y, 0.08, bak);
	c = mix(c, c_kor, ken * 0.5);
	c = mix(c, c_beyaz, f);
''' + SON + '''	ALPHA = clamp(mix(ek.z + 0.35, 1.0, max(ken, max(f, cg))) * (1.0 - yirt), 0.0, 1.0);
''')
M['fiskiye'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Ağızdan fışkıran beyaz su (Suidan): neredeyse beyaz, açık mavi gölge bandı, boyuna uzun ince gri akış çizgileri, gri kontur. boya: leke, kontur eşiği, çizgi kalınlığı, köpük eşiği; ek: çizgi sıklığı, akış hızı, ton, köpük kenarı',
              GIR + TON + KOP + '''	float ak = abs(fract(atan(vp.x, vp.y) / 6.2832 * ek.x + (n2 - 0.5) * 0.3) - 0.5);
	c = mix(c, c_kor, smoothstep(boya.z, boya.z * 0.4, ak) * 0.55 * smoothstep(0.2, 0.6, bak));
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak));
	c = mix(c, c_kor, fk * ek.w);
	c = mix(c, c_beyaz, f);
''' + SON)
M['inci'] = ('unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled, fog_disabled', 'Su tanesi (Mizudeppō): berrak cam gibi damla, tepede parlak beyaz ışık lekesi, mavi kıyı, ortası saydam. boya: leke, kıyı eşiği, ışık lekesi boyu, köpük eşiği; ek: -, orta saydamlık, ton, -',
              GIR + TON + KOP + '''	float ken = smoothstep(boya.y, 0.05, bak);
	c = mix(c, c_kor, ken * 0.6);
	float par = smoothstep(1.0 - boya.z, 1.0 - boya.z * 0.6, dot(normalize(NORMAL), normalize(vec3(-0.35, 0.45, 0.82))));   // bakana dönük sol üstte ışık lekesi
	c = mix(c, c_beyaz, max(par, f));
''' + SON + '''	ALPHA = clamp(mix(ek.y, 1.0, max(ken, max(par, f))) * (1.0 - yirt), 0.0, 1.0);
''')
M['girdap'] = ('unshaded, cull_disabled, shadows_disabled, fog_disabled', 'Azgın akıntı / girdap (Daibakuryū): koyu deniz mavisi, merkez çevresinde dönen kalın beyaz sarmal kollar. boya: leke, kontur eşiği, kol kalınlığı, köpük eşiği; ek: sarmal sıklığı, dönüş hızı, ton, köpük kenarı',
              GIR + TON + KOP + '''	float rr = length(vp.xz);
	float sp = abs(fract(atan(vp.x, vp.z) / 6.2832 * 3.0 + rr * ek.x - TIME * ek.y + (n1 - 0.5) * 0.35) - 0.5);
	c = mix(c, c_beyaz, smoothstep(boya.z, boya.z * 0.55, sp) * smoothstep(0.3, 1.2, rr));
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak));
	c = mix(c, c_kor, fk * ek.w);
	c = mix(c, c_beyaz, f);
''' + SON)
M['dolu'] = ('unshaded, blend_mix, depth_draw_opaque, cull_back, shadows_disabled, fog_disabled', 'Su dolusu (Amearare): yuvarlak berrak su topu, içinde kıvrık açık mavi akış izi, sol üstte beyaz ışık, koyu mavi kıyı. boya: leke, kıyı eşiği, ışık lekesi boyu, köpük eşiği; ek: iç iz sıklığı, orta saydamlık, ton, -',
              GIR + TON + KOP + '''	float ken = smoothstep(boya.y, 0.05, bak);
	c = mix(c, c_kor, ken * 0.7);
	float iz = abs(gur(q * ek.x + kay * 2.0 + 7.0) * 2.0 - 1.0);
	c = mix(c, c_beyaz, smoothstep(0.12, 0.05, iz) * 0.7 * (1.0 - ken));
	float par = smoothstep(1.0 - boya.z, 1.0 - boya.z * 0.6, dot(normalize(NORMAL), normalize(vec3(-0.35, 0.45, 0.82))));
	c = mix(c, c_beyaz, max(par, f));
''' + SON + '''	ALPHA = clamp(mix(ek.y, 1.0, max(ken, max(par, f))) * (1.0 - yirt), 0.0, 1.0);
''')
M['ip'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Su kırbacı (Suiben): beyaza yakın soluk su ipi, boyunca burgulu gri çizgiler, gri kontur. boya: leke, kontur eşiği, burgu kalınlığı, köpük eşiği; ek: burgu sıklığı, akış hızı, ton, -',
              GIR + TON + KOP + '''	float bg = abs(fract(atan(vp.x, vp.z) / 6.2832 * 2.0 + vp.y * ek.x - TIME * ek.y) - 0.5);
	c = mix(c, c_kor, smoothstep(boya.z, boya.z * 0.4, bg) * 0.6);
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak));
	c = mix(c, c_beyaz, f);
''' + SON)
M['selale'] = ('unshaded, cull_disabled, shadows_disabled, fog_disabled', 'Şelale (Takitsubo): beyaz perde, dikine akan açık mavi şerit bantlar, dipte beyaz köpük. boya: leke, kontur eşiği, bant kalınlığı, köpük eşiği; ek: bant sıklığı, akış hızı, ton, -',
              GIR + TON + KOP + '''	float bn = gur(vec3(atan(vp.x, vp.z) * ek.x, vp.y * 0.15 + TIME * ek.y, 3.0));
	c = mix(c, c_sari, smoothstep(0.5 - boya.z, 0.5 + boya.z, bn));
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak) * 0.7);
	c = mix(c, c_beyaz, f);
''' + SON)
M['kutle'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Su kütlesi (Suijinchū): soluk camgöbeği, iki ton, akış yönünde uzun açık çizgiler, sivri kuyruk uçları beyaz. boya: leke, kontur eşiği, çizgi kalınlığı, köpük eşiği; ek: çizgi sıklığı, akış hızı, ton, köpük kenarı',
              GIR + TON + KOP + '''	float ak = abs(fract(vp.z * ek.x + vp.x * 0.4 + (n1 - 0.5) * 0.6 + TIME * ek.y) - 0.5);
	c = mix(c, c_beyaz, smoothstep(boya.z, boya.z * 0.4, ak) * 0.6);
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak));
	c = mix(c, c_kor, fk * ek.w);
	c = mix(c, c_beyaz, f);
''' + SON)
M['sutun'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Dik su sütunu (Suichū): beyaz-mavi düz gövde, boyunca dikine yukarı akan ince beyaz çizgiler, dipte ve tepede köpük. boya: leke, kontur eşiği, çizgi kalınlığı, köpük eşiği; ek: çizgi sayısı, akış hızı, ton, köpük kenarı',
              GIR + TON + KOP + '''	float az = atan(vp.x, vp.z) / 6.2832;
	float dk = abs(fract(az * ek.x + gur(vec3(az * 6.0, vp.y * 0.25 - TIME * ek.y, 2.0)) * 0.5 + (n1 - 0.5) * 0.2) - 0.5);
	c = mix(c, c_beyaz, smoothstep(boya.z, boya.z * 0.35, dk) * 0.9);
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak) * 0.8);
	c = mix(c, c_kor, fk * ek.w);
	c = mix(c, c_beyaz, f);
''' + SON)
M['kure'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Dev su küresi (Daikaisuidan): soluk gri-beyaz, uçuş ekseni çevresinde iç içe dönen ince koyu halka çizgileri, önü ve izi beyaz köpük. boya: leke, kontur eşiği, halka kalınlığı, köpük eşiği; ek: halka sıklığı, dönüş hızı, ton, köpük kenarı',
              GIR + TON + KOP + '''	float rr = length(vp.xy);
	float hl = abs(fract(rr * ek.x + atan(vp.y, vp.x) / 6.2832 * 0.6 - TIME * ek.y + (n1 - 0.5) * 0.35) - 0.5);
	c = mix(c, c_kizil, smoothstep(boya.z, boya.z * 0.4, hl) * 0.8);
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak));
	c = mix(c, c_kor, fk * ek.w);
	c = mix(c, c_beyaz, f);
''' + SON)
M['kiyi'] = ('unshaded, cull_disabled, shadows_disabled, fog_disabled', 'Kırılan dalga (Haran Banshō): koyu lacivert gövde, yükseldikçe sert sınırla açık maviye geçen, tepesi beyaz sivri köpük; gölette dönen koyu su. boya: leke, kontur eşiği, sınır pürüzü, köpük eşiği; ek: açık mavi yüksekliği (m), sınır gürültüsü (m), ton, köpük kenarı',
              GIR + '''	float T = dot(N, normalize(vec3(0.35, 0.80, 0.45))) * 0.5 + 0.5 + (leke - 0.5) * boya.x + ek.z;
	vec3 c = mix(c_kizil, c_turuncu, smoothstep(0.42, 0.47, T));
	float hy = vp.y + (gur(q * 1.7 + kay * 3.0) - 0.5) * ek.y + (n2 - 0.5) * boya.z;
	c = mix(c, c_sari, smoothstep(ek.x, ek.x + 0.05, hy));
''' + KOP + '''	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak) * 0.8);
	c = mix(c, c_kor, fk * ek.w);
	c = mix(c, c_beyaz, f);
''' + SON)
M['yilan'] = ('unshaded, cull_disabled, shadows_disabled, fog_disabled', 'Koyu yılan suyu (Ja no Kuchi): kurşuni mavi gövde, üstünde düzensiz daha koyu lekeler, ince açık akış çizgileri. boya: leke, kontur eşiği, koyu leke eşiği, köpük eşiği; ek: leke sıklığı, çizgi sıklığı, ton, köpük kenarı',
              GIR + TON + KOP + '''	float mo = gur(vp * ek.x + kay * 1.4 + 9.0) * 0.7 + gur(vp * ek.x * 2.6 + 3.0) * 0.3;
	c = mix(c, c_kor, smoothstep(boya.z, boya.z + 0.025, mo) * 0.75);
	float ac = abs(fract(vp.y * ek.y + gur(vp * 0.4 + 5.0) * 1.6) - 0.5);
	c = mix(c, c_sari, smoothstep(0.04, 0.015, ac) * 0.7);
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak) * 0.7);
	c = mix(c, c_kor, fk * ek.w);
	c = mix(c, c_beyaz, f);
''' + SON)
M['yildiz'] = ('unshaded, cull_disabled, shadows_disabled, fog_disabled', 'Su kurşunu ve yıldız sıçrama (Mizudeppō Nichō): soluk camgöbeği, ortası beyaz, içinde küçük koyu benekler (kabarcık), ince kontur. boya: leke, kontur eşiği, benek eşiği, köpük eşiği; ek: benek sıklığı, beyaz orta yarıçapı (m), ton, -',
              GIR + TON + KOP + '''	float bn = gur(vp * ek.x + vec3(tohum * 17.0, 0.0, 0.0));
	c = mix(c, c_kizil, smoothstep(boya.z, boya.z + 0.02, bn) * 0.85);
	c = mix(c, c_beyaz, smoothstep(ek.y, ek.y * 0.5, length(vp)) * 0.8);
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak) * 0.6);
	c = mix(c, c_beyaz, f);
''' + SON)
M['sel'] = ('unshaded, cull_disabled, shadows_disabled, fog_disabled', 'Bin köpekbalığı seli (Senshokukō): koyu lacivert dev duvar, önünde boydan boya zikzak beyaz köpük çizgisi, altı daha koyu; üstünde dikine beyaz serpinti benekleri. boya: leke, kontur eşiği, benek eşiği, köpük eşiği; ek: zikzak yüksekliği, zikzak genliği (0 = yok), ton, köpük konturu',
              GIR + TON + KOP + '''	float zz = vp.y - ek.x - ek.y * (abs(fract(vp.x * 0.38 + (n1 - 0.5) * 0.25) - 0.5) * 2.0 - 0.5);
	float on = step(0.01, ek.y);
	c = mix(c, c_kor, smoothstep(0.0, -0.5, zz) * smoothstep(-1.6, -0.6, zz) * 0.55 * on);
	c = mix(c, c_beyaz, smoothstep(0.17, 0.07, abs(zz - 0.05)) * on);
	float sp = gur(vec3(vp.x * 5.0, vp.y * 0.6 + TIME * 1.2, vp.z * 5.0) + kay * 0.4);
	c = mix(c, c_beyaz, smoothstep(boya.z, boya.z + 0.02, sp) * smoothstep(0.3, 0.8, zz) * on);
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak) * 0.7);
	c = mix(c, c_kor, fk * ek.w);
	c = mix(c, c_beyaz, f);
''' + SON)
M['surup'] = ('unshaded, blend_mix, depth_draw_opaque, cull_disabled, shadows_disabled, fog_disabled', 'Yapışkan şurup (Mizuame Nabara): bal / toprak rengi yarı saydam parlak örtü, üstünde ince koyu camgöbeği akış çizgileri ve beyaz parlama şeritleri. boya: leke, kenar genişliği, çizgi kalınlığı, köpük eşiği; ek: çizgi sıklığı, saydamlık, ton, parlama',
              GIR + TON + KOP + '''	float st = abs(gur(vec3(vp.x, vp.y * 4.0, vp.z) * ek.x + kay * 1.8 + 3.0) * 2.0 - 1.0);
	float ci = smoothstep(boya.z, boya.z * 0.4, st);
	c = mix(c, c_kor, ci * 0.85);
	float pr = smoothstep(0.035, 0.012, abs(gur(vec3(vp.x, vp.y * 3.0, vp.z) * ek.x * 0.6 + kay * 2.2 + 17.0) - 0.62)) * ek.w;
	c = mix(c, c_beyaz, pr);
	float ken = smoothstep(boya.y, 0.05, bak);
	c = mix(c, c_kizil, ken * 0.5);
	c = mix(c, c_beyaz, f);
''' + SON + '''	ALPHA = clamp(mix(ek.y, 1.0, max(ken * 0.7, max(ci, max(pr, f)))) * (1.0 - yirt), 0.0, 1.0);
''')
M['hapis'] = ('unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled, fog_disabled', 'Su hapsi (Suirō): açık mavi saydam küre, kenarı koyu mavi, içinde dönen kıvrık beyaz akış çizgileri; içindeki görünür. boya: leke, kenar genişliği, çizgi kalınlığı, köpük eşiği; ek: çizgi sıklığı, saydamlık, ton, dönüş hızı',
              GIR + TON + KOP + '''	vec3 pn = normalize(vp + vec3(0.0001));
	float sw = abs(fract(atan(pn.x, pn.z) / 6.2832 * 2.0 + pn.y * ek.x + (n1 - 0.5) * 0.6 - TIME * ek.w) - 0.5);
	float sw2 = abs(fract(atan(pn.y, pn.x) / 6.2832 * 2.0 - pn.z * ek.x * 0.8 + (n2 - 0.5) * 0.5 + TIME * ek.w * 0.7 + 0.3) - 0.5);
	float cz2 = max(smoothstep(boya.z, boya.z * 0.35, sw), smoothstep(boya.z * 0.8, boya.z * 0.3, sw2) * 0.8);
	float ken = smoothstep(boya.y, 0.05, bak);
	c = mix(c, c_kor, ken * 0.85);
	c = mix(c, c_beyaz, cz2 * 0.9);
	c = mix(c, c_beyaz, f);
''' + SON + '''	ALPHA = clamp(mix(ek.y, 1.0, max(ken * 0.9, max(cz2 * 0.85, f))) * (1.0 - yirt), 0.0, 1.0);
''')
M['kalkan'] = ('unshaded, blend_mix, depth_draw_opaque, cull_back, shadows_disabled, fog_disabled', 'Su kalkanı (Tate Eboshi): soluk gri-mavi yarı saydam kubbe, yüzeyinde kıvrılıp halkalanan beyaz girdap çizgileri, ince koyu kontur. boya: leke, kontur eşiği, çizgi kalınlığı, köpük eşiği; ek: girdap sıklığı, saydamlık, ton, akış',
              GIR + TON + KOP + '''	vec3 wq = vp * ek.x + vec3(0.0, -TIME * ek.w, 0.0);
	vec3 wk = vec3(gur(wq * 0.8 + 3.0), gur(wq * 0.8 + 19.0), gur(wq * 0.8 + 37.0)) - 0.5;
	float gd = abs(fract(gur(wq + wk * 3.2) * 4.0) - 0.5);
	float cz2 = smoothstep(boya.z, boya.z * 0.4, gd);
	float ken = smoothstep(boya.y, 0.05, bak);
	c = mix(c, c_beyaz, cz2 * 0.85);
	c = mix(c, c_kor, ken * 0.7);
	c = mix(c, c_beyaz, f);
''' + SON + '''	ALPHA = clamp(mix(ek.y, 1.0, max(ken * 0.8, max(cz2 * 0.8, f))) * (1.0 - yirt), 0.0, 1.0);
''')
M['macun'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Sarmal şurup (Mizuame Bakujō): koyu krem sarısı kalın macun, altı koyu bej, ışığa bakan yerde keskin beyaz parlak hilal, ince koyu kontur. boya: leke, kontur eşiği, ince çizgi kalınlığı, köpük eşiği; ek: çizgi sıklığı, hilal eşiği, ton, hilal gücü',
              GIR + TON + KOP + '''	float sp = dot(N, normalize(vec3(-0.35, 0.80, 0.50))) + (n2 - 0.5) * 0.18;
	float hl = smoothstep(ek.y, ek.y + 0.025, sp);
	c = mix(c, c_kizil, cz * 0.35);
	c = mix(c, c_beyaz, hl * ek.w);
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak) * 0.85);
	c = mix(c, c_beyaz, f);
''' + SON)
M['kremsi'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Şurup tüfeği (Mizuame Teppō): beyaza yakın gri ağır kütle, akış yönünde uzanan keskin beyaz parlak şeritler, içi kara delikler (kaplayan kütlede), koyu kontur. boya: leke, kontur eşiği, şerit kalınlığı, köpük eşiği; ek: şerit sıklığı, delik oranı (0 = yok), ton, parlak eşiği',
              GIR + TON + KOP + '''	vec3 sq = vec3(vp.x * ek.x, vp.y * ek.x, vp.z * ek.x * 0.18) + kay * 0.8;
	float seri = smoothstep(boya.z, boya.z * 0.5, abs(gur(sq + 7.0) - 0.5)) * smoothstep(0.55, 0.7, T);
	float del = smoothstep(1.0 - ek.y, 1.0 - ek.y + 0.02, gur(vp * 1.3 + kay * 1.2 + 51.0)) * step(0.001, ek.y);
	float hl = smoothstep(ek.w, ek.w + 0.02, dot(N, normalize(vec3(-0.3, 0.85, 0.45))) + (n2 - 0.5) * 0.12);
	c = mix(c, c_beyaz, max(seri, hl * 0.9));
	c = mix(c, c_kizil * 0.7, smoothstep(boya.y, boya.y * 0.4, bak));
	c = mix(c, c_beyaz, f);
	c = mix(c, c_kor, del);
''' + SON)
M['vizkoz'] = ('unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled, fog_disabled', 'Yapışkan su (Nensuikai): yarı saydam soluk gri mercek, kalın kenar daha koyu ve dolu, içinde ince ışık kırılma çizgileri, üstte beyaz parlak leke. boya: leke, kenar genişliği, kırılma çizgisi kalınlığı, köpük eşiği; ek: çizgi sıklığı, saydamlık, ton, parlak eşiği',
              GIR + TON + KOP + '''	float ken = smoothstep(boya.y, 0.05, bak);
	float ci = smoothstep(boya.z, boya.z * 0.4, abs(gur(vp * ek.x + kay * 2.0 + 9.0) * 2.0 - 1.0));
	float hl = smoothstep(ek.w, ek.w + 0.03, dot(N, normalize(vec3(-0.3, 0.85, 0.45))) + (n2 - 0.5) * 0.2);
	c = mix(c, c_kor, ken * 0.75);
	c = mix(c, c_sari, ci * 0.6);
	c = mix(c, c_beyaz, hl);
	c = mix(c, c_beyaz, f);
''' + SON + '''	ALPHA = clamp(mix(ek.y, 1.0, max(ken * 0.85, max(ci * 0.4, max(hl, f)))) * (1.0 - yirt), 0.0, 1.0);
''')
M['kin'] = ('unshaded, cull_disabled, shadows_disabled, fog_disabled', 'Kin bulutu (Uramiame): koyu kurşuni-mavi yağmur bulutu, alt yüzünde merkezden iç içe dönen koyu sarmal çizgiler. boya: leke, kontur eşiği, sarmal çizgi kalınlığı, köpük eşiği; ek: sarmal sıkılığı, kol sayısı, ton, dönüş hızı',
              GIR + TON + KOP + '''	float rr = length(vp.xz) + 0.001;
	float sp = fract(atan(vp.z, vp.x) / 6.2832 * ek.y + log(rr + 0.6) * ek.x * 3.0 - TIME * ek.w + (n1 - 0.5) * 0.35);
	float kol = smoothstep(boya.z, boya.z * 0.4, abs(sp - 0.5));
	c = mix(c, c_kor, kol * 0.85);
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak) * 0.5);
	c = mix(c, c_beyaz, f);
''' + SON)
M['tasan'] = ('unshaded, cull_disabled, shadows_disabled, fog_disabled', 'Biriken kin suyu (Uramiame): açık camgöbeği iki tonlu su, yüzeyde ağ gibi dallanan beyaz köpük çizgileri, kıyısı beyaz köpük. boya: leke, kontur eşiği, ağ çizgisi kalınlığı, köpük eşiği; ek: ağ sıklığı, akış hızı, ton, köpük kenarı',
              GIR + TON + KOP + '''	vec2 vq2 = vec2(vp.x * 0.45, vp.z * 1.3) * ek.x + vec2(TIME * ek.y, TIME * ek.y * 0.4) + kay.xy * 2.6;
	vec2 ig = floor(vq2);
	vec2 fq = fract(vq2);
	float d1 = 8.0;
	float d2 = 8.0;
	for (int j = -1; j <= 1; j++) {
		for (int i = -1; i <= 1; i++) {
			vec2 o = vec2(float(i), float(j));
			vec2 h = fract(sin(vec2(dot(ig + o, vec2(127.1, 311.7)), dot(ig + o, vec2(269.5, 183.3)))) * 43758.5453);
			float dd = length(o + h - fq);
			if (dd < d1) { d2 = d1; d1 = dd; } else if (dd < d2) { d2 = dd; }
		}
	}
	c = mix(c, c_kizil, smoothstep(0.56, 0.6, n1) * 0.8);
	c = mix(c, c_beyaz, smoothstep(boya.z, boya.z * 0.4, d2 - d1) * smoothstep(0.38, 0.5, gur(vp * 0.35 + kay + 77.0)));
	c = mix(c, c_kor, fk * ek.w);
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak) * 0.6);
	c = mix(c, c_beyaz, f);
''' + SON)
M['igne'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Su iğnesi (Sensatsu Suishō): bakana dönük yüzü beyaz çekirdek, kıyısı açık buz mavisi, ince koyu mavi kontur; patlamada iki ton açık mavi ve ince çizgiler. boya: leke, kontur eşiği, çizgi kalınlığı (0 = yok), köpük eşiği; ek: çizgi sıklığı, beyaz çekirdek eşiği, ton, ışık tonu (0 = bakış, 1 = güneş)',
              GIR + TON + KOP + '''	c = mix(mix(c_turuncu, c_sari, smoothstep(0.25, 0.55, bak + (leke - 0.5) * boya.x)), c, ek.w);
	c = mix(c, c_kizil, cz * 0.7);
	c = mix(c, c_beyaz, smoothstep(ek.y, ek.y + 0.08, bak));
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak));
	c = mix(c, c_beyaz, f);
''' + SON)
M['sabun'] = ('unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled, fog_disabled', 'Su balonu (Mizufūsen): neredeyse saydam gövde, kıyısında bakış açısıyla kayan gökkuşağı yanardönerliği, ince leylak kontur, üstte beyaz parlak hilal. boya: leke, kıyı genişliği, -, köpük eşiği; ek: gökkuşağı sıklığı, gökkuşağı gücü, orta saydamlık, parlak eşiği',
              GIR + KOP + '''	float ken = smoothstep(boya.y, 0.04, bak);
	vec3 gk = 0.5 + 0.5 * cos(6.2832 * (bak * ek.x + n1 * 0.6 + TIME * 0.05 + vec3(0.0, 0.33, 0.67)));
	vec3 c = mix(c_sari, c_turuncu, smoothstep(0.42, 0.58, n2));
	c = mix(c, gk * 0.55 + c_sari * 0.45, ken * ek.y);
	c = mix(c, c_kor, smoothstep(0.07, 0.02, bak) * 0.8);
	float hl = smoothstep(ek.w, ek.w + 0.02, dot(N, normalize(vec3(-0.4, 0.8, 0.45))) + (n2 - 0.5) * 0.1);
	c = mix(c, c_beyaz, hl);
	c = mix(c, c_beyaz, f);
''' + SON + '''	ALPHA = clamp(mix(ek.z, 1.0, max(ken * 0.75, max(hl, f))) * (1.0 - yirt), 0.0, 1.0);
''')
M['dikenli'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Balon patlaması (Mizufūsen): krem-bej iki tonlu sivri dişli patlama, dikenler boyunca koyu bej ışınsal çizgiler, ince kahve kontur. boya: leke, kontur eşiği, ışın kalınlığı, köpük eşiği; ek: ışın sıklığı, -, ton, -',
              GIR + TON + KOP + '''	vec3 rd = normalize(vp + vec3(1e-4));
	float isn = smoothstep(boya.z, boya.z * 0.4, abs(gur(rd * ek.x + kay * 0.6 + 3.0) - 0.5));
	c = mix(c, c_kizil, isn * 0.6);
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak));
	c = mix(c, c_beyaz, f);
''' + SON)
M['fiskin'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Kukla jeti (Yōame no Mai): bakana dönük yüzü bembeyaz, kıyısı gri-mavi gölge, boyuna beyaz hız çizgileri, ince koyu gri-mavi kontur. boya: leke, kontur eşiği, çizgi kalınlığı, köpük eşiği; ek: çizgi sıklığı, beyaz çekirdek eşiği, ton, -',
              GIR + TON + KOP + '''	c = mix(c, c_beyaz, cz);
	c = mix(c, c_beyaz, smoothstep(ek.y, ek.y + 0.06, bak + (leke - 0.5) * 0.2));
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak));
	c = mix(c, c_beyaz, f);
''' + SON)
M['tel'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Çakra ipi (Yōame no Mai): parlak mavi ince ip, ortası açık, boyunca akan beyaz ışık atımları. boya: -, kontur eşiği, -, -; ek: atım sıklığı, atım hızı, -, atım gücü',
              GIR + '''	vec3 c = mix(c_turuncu, c_sari, smoothstep(0.2, 0.7, bak));
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak) * 0.6);
	float at = smoothstep(0.8, 0.97, fract(-vp.z * ek.x + TIME * ek.y + tohum));
	c = mix(c, c_beyaz, at * ek.w);
''' + SON)
M['parilti'] = ('unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled', 'Yağmur birikintisi (Ame Kakure): soluk gri-yeşil yarı saydam ıslak parıltı, merkezden açılan ince açık halkalar, köpüksüz yumuşak kıyı. boya: leke, -, halka kalınlığı, köpük eşiği; ek: halka sıklığı, halka hızı, saydamlık, -',
              GIR + KOP + '''	float rr = length(vp.xz);
	float hk = smoothstep(boya.z, boya.z * 0.4, abs(fract(rr * ek.x - TIME * ek.y + (n1 - 0.5) * 0.3) - 0.5));
	vec3 c = mix(c_turuncu, c_sari, smoothstep(0.35, 0.65, leke));
	c = mix(c, c_kizil, smoothstep(0.62, 0.7, n2) * 0.5);
	c = mix(c, c_beyaz, hk * 0.7);
	c = mix(c, c_beyaz, f * 0.6);
''' + SON + '''	ALPHA = clamp((ek.z + hk * 0.3 + smoothstep(0.6, 0.72, n2) * 0.12) * smoothstep(0.0, 0.5, bak) * (1.0 - yirt), 0.0, 1.0);
''')
M['perde'] = ('unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled', 'Yağmura çözülen beden (Ame Kakure): soluk gri-beyaz ince yağmur çizgileri, bakana dönük orta açık, kıyı gri, yarı saydam. boya: leke, -, -, -; ek: -, saydamlık, -, -',
              GIR + '''	vec3 c = mix(c_kizil, c_sari, smoothstep(0.15, 0.6, bak));
	c = mix(c, c_beyaz, smoothstep(0.75, 0.95, bak) * 0.8);
''' + SON + '''	ALPHA = clamp(ek.y * smoothstep(0.0, 0.35, bak) * (1.0 - yirt), 0.0, 1.0);
''')
M['hortum'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Su sütunu (Suigun Suima): camgöbeği-yeşil iki tonlu kalın sütun, üstünde dolanan açık nane rengi sarmal şeritler, tabanda beyaz köpük, koyu yeşil kontur. boya: leke, kontur eşiği, şerit kalınlığı, köpük eşiği; ek: sarmal sıklığı (1/m), kol sayısı, ton, dönüş hızı',
              GIR + TON + KOP + '''	float hb = fract(atan(vp.x, vp.z) / 6.2832 * ek.y + vp.y * ek.x - TIME * ek.w + (n1 - 0.5) * 0.25);
	float bant = smoothstep(boya.z, boya.z * 0.5, abs(hb - 0.5));
	c = mix(c, mix(c_sari, c_beyaz, 0.6), bant * 0.9);
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak) * 0.7);
	c = mix(c, c_beyaz, f);
''' + SON)
M['cise'] = ('unshaded, cull_back, shadows_disabled, fog_disabled', 'Yağmur halkası / çakralı damla (Ukojizai): kurşuni soluk gri-mavi, bakana dönük orta beyaz; çakralı damlada iç ışık. boya: leke, kontur eşiği, -, köpük eşiği; ek: -, beyaz çekirdek eşiği, ton, iç ışık',
              GIR + TON + KOP + '''	c = mix(c, c_beyaz, smoothstep(ek.y, ek.y + 0.08, bak));
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak));
	c += c_beyaz * ek.w * smoothstep(0.3, 1.0, bak);
	c = mix(c, c_beyaz, f);
''' + SON)
M['algi'] = ('unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled, fog_disabled', 'Algı küresi (Kanchi Suikyū): camgibi saydam küre, kıyısı açık camgöbeği, alt yarısında dalgalı yüzeyli koyu mavi su, yüzünde bakana dönük iç içe ince beyaz halkalar dışa kayar. boya: leke, kıyı genişliği, halka kalınlığı, köpük eşiği; ek: halka sayısı (0 = yok), halka hızı, taban saydamlık, alt su saydamlığı',
              GIR + KOP + '''	float yuz = -0.06 + 0.025 * sin(vp.x * 9.0 + TIME * 2.0) + 0.02 * sin(vp.z * 7.0 - TIME * 1.6);
	float alt = smoothstep(yuz + 0.015, yuz - 0.015, vp.y) * step(0.001, ek.w);
	float ken = smoothstep(boya.y, 0.04, bak);
	vec3 c = mix(c_sari, c_turuncu, ken);
	c = mix(c, c_kizil, alt * (0.75 + 0.25 * n1));
	float hy = smoothstep(0.012, 0.0, abs(vp.y - yuz)) * step(0.001, ek.w);
	float hr = fract(sqrt(max(0.0, 1.0 - bak * bak)) * ek.x - TIME * ek.y);
	float hl = smoothstep(boya.z, boya.z * 0.4, abs(hr - 0.5)) * step(0.001, ek.x) * (1.0 - alt * 0.6);
	c = mix(c, c_beyaz, max(hl * 0.9, hy));
	c = mix(c, c_kor, smoothstep(0.08, 0.02, bak) * 0.8);
	c = mix(c, c_beyaz, f);
''' + SON + '''	ALPHA = clamp((ek.z + ken * 0.45 + alt * ek.w + hl * 0.55 + hy * 0.6 + f * 0.5) * (1.0 - yirt), 0.0, 1.0);
''')
M['asit'] = ('unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled, fog_disabled', 'Asit kabarcığı / asit çamuru / buhar (Santōka): mod 0 = saydam, gri konturlu, kıyısı hafif yanardöner kabarcık zarı ve beyaz parlak nokta; mod 1 = ışıklı iki-üç tonlu opak çamur / buhar, koyu kontur. boya: leke, kontur eşiği, -, köpük eşiği; ek: -, sırt çizgisi (çamur halkası), zar saydamlığı, mod',
              GIR + KOP + '''	float T = dot(N, normalize(vec3(0.35, 0.80, 0.45))) * 0.5 + 0.5 + (leke - 0.5) * boya.x;
	vec3 ct = mix(c_kizil, c_turuncu, smoothstep(0.36, 0.41, T));
	ct = mix(ct, c_sari, smoothstep(0.70, 0.75, T));
	ct = mix(ct, c_kor, smoothstep(boya.y, boya.y * 0.4, bak) * 0.8);
	float ken = smoothstep(0.45, 0.04, bak);
	vec3 gk = 0.5 + 0.5 * cos(6.2832 * (bak * 1.3 + n1 * 0.5 + TIME * 0.04 + vec3(0.0, 0.33, 0.67)));
	vec3 cf = mix(c_sari, gk * 0.45 + c_sari * 0.55, ken);
	cf = mix(cf, c_kor, smoothstep(0.08, 0.02, bak) * 0.85);
	float hl = smoothstep(0.93, 0.95, dot(N, normalize(vec3(-0.4, 0.8, 0.45))) + (n2 - 0.5) * 0.1);
	cf = mix(cf, c_beyaz, hl);
	float sr = smoothstep(0.0, 0.025, vp.y) * (1.0 - smoothstep(0.05, 0.08, vp.y));
	ct = mix(ct, c_kor, sr * ek.y);
	vec3 c = mix(cf, ct, ek.w);
	c = mix(c, c_beyaz, f);
''' + SON + '''	ALPHA = clamp(mix(ek.z + ken * 0.5 + hl + smoothstep(0.08, 0.02, bak) * 0.6, 1.0, ek.w) * (1.0 - yirt), 0.0, 1.0);
''')
M['ayna'] = ('unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled', 'Su aynası (Mizukagami): mod 1 = dik su diski: açık camgöbeği parlak orta, dışa doğru koyulaşan, dönen koyu yeşil-mavi yırtık girdap şeritleri, çaprazdan kayan ayna parıltısı; mod 0 = çizilen su halkası / vuruş / dağılma: açık camgöbeği gövde, koyu yeşil-mavi gölge lekeleri, beyaz köpük ve kontur. boya: leke, kontur eşiği, şerit kalınlığı, köpük eşiği; ek: girdap kolu sayısı, dönüş hızı, saydamlık, mod',
              GIR + KOP + '''	float T = dot(N, normalize(vec3(0.35, 0.80, 0.45))) * 0.5 + 0.5 + (leke - 0.5) * boya.x;
	vec3 cs = mix(c_kizil, c_turuncu, smoothstep(0.30, 0.35, T + (n1 - 0.5) * 0.5));
	cs = mix(cs, c_sari, smoothstep(0.68, 0.73, T));
	cs = mix(cs, c_kor, smoothstep(boya.y, boya.y * 0.4, bak) * 0.7);
	float r = length(vp.xy);
	float an = atan(vp.y, vp.x);
	float sp = fract(an / 6.2832 * ek.x + r * 0.9 - TIME * ek.y + (n1 - 0.5) * 0.35);
	float sr = smoothstep(boya.z, boya.z * 0.55, abs(sp - 0.5)) * smoothstep(0.25, 0.75, r) * step(0.45, gur(vec3(an * 2.0, r * 3.0, 7.0) + kay));
	vec3 cd = mix(c_beyaz, c_sari, smoothstep(0.1, 1.0, r));
	cd = mix(cd, c_turuncu, smoothstep(0.9, 1.4, r) * 0.6);
	cd = mix(cd, c_kizil, sr * 0.85);
	float pa = smoothstep(0.12, 0.0, abs(fract((vp.x + vp.y) * 0.22 - TIME * 0.25) - 0.5) - 0.04);
	cd = mix(cd, c_beyaz, pa * 0.55 * (1.0 - sr));
	vec3 c = mix(cs, cd, ek.w);
	c = mix(c, c_beyaz, f);
''' + SON + '''	ALPHA = clamp(mix(1.0, ek.z + sr * 0.6 + pa * 0.25 + smoothstep(1.0, 1.45, r) * 0.3, ek.w) * (1.0 - yirt) + f * 0.4, 0.0, 1.0);
''')
M['kiragi'] = ('unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled', 'Kırağı (Shimogakure): soluk mavimsi beyaz; yüzü küçük kristal yüzeylere bölünmüş (her yüzey ayrı parlaklık), arada göz kırpan beyaz parıltılar; perde ve sis yarı saydam, aşağı kayan ince dikey çizgili. boya: leke, kontur eşiği, çizgi kalınlığı, köpük eşiği; ek: kristal sıklığı, dikey çizgi sıklığı (0 = yok), saydamlık (1 = katı), parıltı',
              GIR + KOP + '''	float T = dot(N, normalize(vec3(0.35, 0.80, 0.45))) * 0.5 + 0.5 + (leke - 0.5) * boya.x;
	vec3 hc = floor(vw * ek.x);
	float yz = h31(hc + 3.0);
	T += (yz - 0.5) * 0.35;
	vec3 c = mix(c_kizil, c_turuncu, smoothstep(0.34, 0.40, T));
	c = mix(c, c_sari, smoothstep(0.62, 0.68, T));
	vec3 fr = fract(vw * ek.x) - 0.5;
	float ke = smoothstep(0.44, 0.5, max(abs(fr.x), abs(fr.z)));
	c = mix(c, c_beyaz, ke * 0.35 * step(0.99, ek.z));
	float cz = smoothstep(boya.z, boya.z * 0.4, abs(fract(vp.x * ek.y + vp.z * ek.y * 0.7 + n1 * 0.6) - 0.5)) * step(0.001, ek.y);
	float ak = gur(vec3(vp.x * ek.y, vp.y * 0.8 + TIME * 1.6, vp.z * ek.y));
	c = mix(c, c_beyaz, cz * smoothstep(0.35, 0.7, ak));
	float pr = step(0.985, h31(floor(vw * 14.0) + floor(TIME * 3.0 + yz * 7.0))) * ek.w;
	c = mix(c, c_beyaz, max(pr, f));
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak) * 0.6 * step(0.99, ek.z));
''' + SON + '''	float al = ek.z >= 0.99 ? 1.0 : (ek.z + cz * smoothstep(0.35, 0.7, ak) * 0.5 + pr) * smoothstep(0.0, 0.35, bak + 0.1);
	ALPHA = clamp(al * (1.0 - yirt) + f * 0.3, 0.0, 1.0);
''')
M['kamakiri'] = ('unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled, fog_disabled', 'Su peygamberdevesi (Iryō Mizukamakiri): cam gibi saydam soluk camgöbeği; boyunca boğum boğum ince beyaz halkalar, kıyıda açık mavi dolgu, en dışta ince koyu kontur ve parlak çizgi. boya: leke, kıyı genişliği, boğum kalınlığı, köpük eşiği; ek: boğum sıklığı, parlak çizgi, saydamlık, -',
              GIR + KOP + '''	float ken = smoothstep(boya.y, 0.05, bak);
	vec3 c = mix(c_sari, c_turuncu, ken);
	c = mix(c, c_kizil, smoothstep(0.55, 0.8, ken) * (0.5 + 0.5 * n1));
	float bg = smoothstep(boya.z, boya.z * 0.4, abs(fract(vomur * ek.x + (n1 - 0.5) * 0.1) - 0.5)) * step(0.001, ek.x);
	c = mix(c, c_beyaz, bg * 0.8);
	float hl = smoothstep(0.9, 0.95, dot(N, normalize(vec3(-0.5, 0.75, 0.45))) + (n2 - 0.5) * 0.12) * ek.y;
	c = mix(c, c_beyaz, hl);
	c = mix(c, c_kor, smoothstep(0.1, 0.03, bak) * 0.9);
	c = mix(c, c_beyaz, f);
''' + SON + '''	ALPHA = clamp((ek.z + ken * 0.5 + bg * 0.45 + hl * 0.6 + smoothstep(0.1, 0.03, bak) * 0.7 + f * 0.6) * (1.0 - yirt), 0.0, 1.0);
''')
KAB = '''	float ken = smoothstep(boya.y, 0.03, bak);
	vec3 gk = 0.5 + 0.5 * cos(6.2832 * (bak * ek.x + n1 * 0.4 + vp.y * 0.15 + TIME * 0.05 + vec3(0.0, 0.33, 0.67)));
	vec3 cf = mix(c_sari, gk * 0.55 + c_sari * 0.45, ken);
	cf = mix(cf, c_kor, smoothstep(0.07, 0.015, bak) * 0.8);
	float hl = smoothstep(0.955, 0.97, dot(N, normalize(vec3(-0.45, 0.75, 0.5))) + (n2 - 0.5) * 0.06);
	float h2 = smoothstep(0.975, 0.985, dot(N, normalize(vec3(0.5, -0.3, 0.8))));
	cf = mix(cf, c_beyaz, max(hl, h2 * 0.7));
	float T = dot(N, normalize(vec3(0.35, 0.80, 0.45))) * 0.5 + 0.5 + (leke - 0.5) * boya.x;
	vec3 ct = mix(c_kizil, c_turuncu, smoothstep(0.36, 0.41, T));
	ct = mix(ct, c_sari, smoothstep(0.70, 0.75, T));
	ct = mix(ct, c_kor, smoothstep(0.3, 0.12, bak) * 0.8);
'''
M['hiromori'] = ('unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled', 'Köpük kalkanı (Hōmatsu Hiromori): neredeyse görünmez iri zar; kıyısında kalın gökkuşağı bandı (dönerek kayar), üstte ince beyaz pencere parıltısı, zarda yer yer göz kırpan dört köşeli yıldız parıltıları; mod 1 = patlayan zarın ışıklı su parçaları. boya: leke, kıyı genişliği, -, köpük eşiği; ek: gökkuşağı sıklığı, yıldız, saydamlık, mod',
              GIR + KOP + KAB + '''	float yd = step(0.993, h31(floor(vw * 9.0) + floor(TIME * 2.0))) * ek.y;
	cf = mix(cf, c_beyaz, yd);
	vec3 c = mix(cf, ct, ek.w);
	c = mix(c, c_beyaz, f);
''' + SON + '''	ALPHA = clamp(mix(ek.z + ken * 0.55 + max(hl, h2 * 0.7) + yd + smoothstep(0.07, 0.015, bak) * 0.5, 1.0, ek.w) * (1.0 - yirt), 0.0, 1.0);
''')
M['tadayoi'] = ('unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled, fog_disabled', 'Süzülen köpük (Hōmatsu Tadayoi): saydam sabun zarı, kıyısı gökkuşağı, ince gri kontur, üst-solda pencere biçimli beyaz yansıma ve alt-sağda küçük ikinci parıltı, altına çökmüş süt beyazı ince köpük tortusu; mod 1 = patlamanın ışıklı su / köpük parçaları. boya: leke, kıyı genişliği, -, köpük eşiği; ek: gökkuşağı sıklığı, tortu yüksekliği, saydamlık, mod',
              GIR + KOP + KAB + '''	float tr = smoothstep(ek.y + 0.04, ek.y - 0.04, normalize(vp).y + (n1 - 0.5) * 0.12) * step(0.001, ek.y);
	cf = mix(cf, c_beyaz, tr * 0.55);
	vec3 c = mix(cf, ct, ek.w);
	c = mix(c, c_beyaz, f);
''' + SON + '''	ALPHA = clamp(mix(ek.z + ken * 0.5 + max(hl, h2 * 0.7) + tr * 0.4 + smoothstep(0.07, 0.015, bak) * 0.6, 1.0, ek.w) * (1.0 - yirt), 0.0, 1.0);
''')
M['damla'] = None   # savrulan damla: ayrı yazılır (aşağıda)
M['sis'] = ('unshaded, cull_disabled, shadows_disabled, fog_disabled', 'Kirigakure sisi: OPAK anime bulut kütlesi (yarı saydam sis değil, CLAUDE.md 25): beyaz tepe, soluk gri-mavi orta, mavi-gri gölge, koyu mavi kontur; yüzeyde yavaş kayan yatay kıvrım çizgileri. Kameraya ek.x..ek.y m kala düzenli ızgarayla kesilir: sisin içindeki yalnız yakınını görür (kanon). boya: leke, kontur eşiği, kıvrım çizgisi kalınlığı, köpük (beyaz tepe) eşiği; ek: kesme başlangıcı, kesme sonu (m), ton, kıvrım hızı',
              GIR + '''	float T = dot(N, normalize(vec3(0.25, 0.90, 0.35))) * 0.5 + 0.5 + (leke - 0.5) * boya.x + ek.z;
	vec3 c = mix(c_kizil, c_turuncu, smoothstep(0.40, 0.44, T));
	c = mix(c, c_sari, smoothstep(0.66, 0.70, T));
	float kv = abs(fract(vp.y * 1.6 + (n1 - 0.5) * 0.9 + sin(vp.x * 0.5 + TIME * ek.w) * 0.25) - 0.5);
	c = mix(c, c_kizil, smoothstep(boya.z, boya.z * 0.4, kv) * step(0.001, boya.z) * 0.7);
''' + KOP + '''	c = mix(c, c_beyaz, f);
	c = mix(c, c_kor, smoothstep(boya.y, boya.y * 0.4, bak) * 0.85);
	vec2 fc = mod(floor(FRAGCOORD.xy), 4.0);
	float bay = (mod(fc.x + fc.y * 2.0, 4.0) * 4.0 + mod(fc.x * 3.0 + fc.y, 4.0)) / 16.0;
	if (smoothstep(ek.x, ek.y, length(vw - CAMERA_POSITION_WORLD)) < bay * 0.94 + 0.03) discard;
''' + SON)
if __name__ == '__main__':
    os.makedirs(D, exist_ok=True)
    sys_ = __import__('sys'); sys_.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import anime_boya
    for k, v in M.items():
        if v is None: continue
        rm, ac, fr = v
        rm, fr = anime_boya.uygula(rm, fr, True)   # CLAUDE.md 25: keskin bant + kontur, saydam katman yok
        open(D + 'suiton_%s.gdshader' % k, 'w', encoding='utf8', newline='').write('shader_type spatial;\nrender_mode %s;\n// Üretildi: plan/blender/suiton/shader_uret.py. %s\n' % (rm, ac) + bas + 'void fragment() {\n' + fr + '}\n')
    open(D + 'suiton_damla.gdshader', 'w', encoding='utf8', newline='').write('''shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
// Üretildi: plan/blender/suiton/shader_uret.py. Suiton tekniklerinin savrulan damlaları (her tekniğin kendi damla modeliyle): beyaz çekirdek, mavi kıyı
global uniform float g_night;
void fragment() {
	float bak = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	vec3 c = mix(vec3(0.30, 0.62, 0.86), vec3(0.92, 0.98, 1.0), step(0.40, bak));   // iki keskin ton (anime boya)
	c *= mix(vec3(1.0), vec3(0.42, 0.50, 0.78), g_night);
	ALBEDO = c * COLOR.rgb;
}
''')
    print('yazildi', *[k for k in M])
