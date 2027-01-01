// Şehir kalabalığı: iskeletsiz, betiksiz köylü. Yürüyüş, konuşma, kaçış ve düşüş burada hesaplanır; işlemci yalnız kişi
// sokak köşesine varınca bir satır yazar. Model: plan/blender/kalabalik (UV2.x parça, UV2.y 1 - eklem payı, renk.a boya yuvası).
// INSTANCE_CUSTOM: x = hareket + 40 * tohum (tohum < 50), y = başlangıç anı (16 sn'de döner), z = hız (m/sn), w = adım evresi
shader_type spatial;
render_mode cull_disabled, diffuse_toon, specular_disabled;

global uniform float g_night;
global uniform float g_dark_night;
global uniform float g_shade;
uniform sampler2D yuz : source_color, filter_linear_mipmap, repeat_disable;
uniform float saat = 0.0;
uniform vec3 eklem[10];              // kalça, boyun, omuz L, dirsek L, omuz R, dirsek R, bacak L, diz L, bacak R, diz R
uniform vec3 kumas[12] : source_color;
uniform vec3 kumas2[8] : source_color;
uniform vec3 saclar[6] : source_color;
uniform vec3 tenler[4] : source_color;
uniform float semsiye = 0.0;         // şemsiye açanların payı (yağmur, Ame)
uniform float adim = 1.35;           // iki adımın boyu (yürürken)
uniform float uzak = 135.0;          // bu uzaklıkta noktalı erir

varying flat vec3 boya;
varying float mes;

void don(inout vec3 v, inout vec3 n, vec3 p, float a) {   // öne doğru dönüş (artı = öne)
	float c = cos(a), s = -sin(a);
	v -= p;
	v = vec3(v.x, c * v.y - s * v.z, s * v.y + c * v.z) + p;
	n = vec3(n.x, c * n.y - s * n.z, s * n.y + c * n.z);
}

void yana(inout vec3 v, inout vec3 n, vec3 p, float a) {
	float c = cos(a), s = sin(a);
	v -= p;
	v = vec3(c * v.x - s * v.y, s * v.x + c * v.y, v.z) + p;
	n = vec3(c * n.x - s * n.y, s * n.x + c * n.y, n.z);
}

void cevir(inout vec3 v, inout vec3 n, vec3 p, float a) {
	float c = cos(a), s = sin(a);
	v -= p;
	v = vec3(c * v.x + s * v.z, v.y, -s * v.x + c * v.z) + p;
	n = vec3(c * n.x + s * n.z, n.y, -s * n.x + c * n.z);
}

bool arac_mi(int pr, int har, int yuk) {      // hangi işte hangi alet görünür (parça no: plan/blender/kalabalik/arac.py)
	if (pr >= 33) return yuk == pr - 32;
	if (pr <= 13) return har == (pr == 11 ? 11 : pr == 12 ? 12 : 9);
	if (pr >= 15 && pr <= 17) return har == pr;
	if (pr >= 18 && pr <= 21) return har == (pr == 18 ? 19 : pr == 19 ? 20 : pr == 20 ? 22 : 24);
	if (pr == 22 || pr == 23) return har == 27;
	if (pr == 24 || pr == 25) return har == 21;
	if (pr == 30) return har == 18;
	if (pr == 31) return har == 23;
	return pr == 32 && har == 25;
}

void vertex() {
	float kod = floor(INSTANCE_CUSTOM.x + 0.5);
	float tohum = floor(kod / 40.0);
	int har = int(kod - tohum * 40.0);      // 0 durur, 1 yürür, 2 konuşur, 3 kaçar, 4 düşer, 5 yatar, 7 yok; iş başında: 8 satar, 9 pişirir, 10 onarır, 11 süpürür, 12 çekiçler, 13 oturur; 14-28 köye özel işler; yük taşıyan: yürür 29 önde 30 başta 31 sırıkta, durur 32 33 34
	int pr = int(UV2.x + 0.5);
	float w = 1.0 - UV2.y;
	float hiz = INSTANCE_CUSTOM.z;
	float e = mod(saat - INSTANCE_CUSTOM.y + 32.0, 16.0);
	int yuk = 0;                 // taşıdığı: 1 önde iki kolda, 2 başının üstünde, 3 omuz sırığında
	if (har >= 32) { yuk = har - 31; har = 0; }
	else if (har >= 29) { yuk = har - 28; har = 1; }
	bool otur = har == 13 || har == 18;
	vec3 v = VERTEX;
	vec3 n = NORMAL;
	// boya
	float yv = COLOR.a;
	if (yv < 0.3) boya = kumas[int(mod(tohum * 7.0, 12.0))];
	else if (yv < 0.5) boya = kumas2[int(mod(tohum * 5.0 + 1.0, 8.0))];
	else if (yv < 0.7) boya = saclar[int(mod(tohum * 3.0, 6.0))];
	else if (yv < 0.9) boya = tenler[int(mod(tohum * 3.0, 4.0))];
	else boya = vec3(1.0);
	if (yv < 0.5) boya *= 0.86;            // güneşte kumaş parlayıp turuncuya kaçmasın

	float bl = 0.0, br = 0.0, dl = 0.0, dr = 0.0, kl = 0.0, kr = 0.0, el = 0.15, er = 0.15, egil = 0.0, ziple = 0.0, bas = 0.0, bak = 0.0, ac = 0.0;
	float acl = 0.0, acr = 0.0, gov = 0.0;   // kol yana açılması (sol / sağ), gövdenin sağa sola dönüşü
	bool sem = har <= 2 && yuk == 0 && fract(tohum * 0.61803) < semsiye;   // şemsiyeli: sağ kol önde sabit
	if (har == 1 || har == 3) {
		bool kos = har == 3;
		float f = 6.2831853 * (INSTANCE_CUSTOM.w + e * hiz / (kos ? adim * 1.75 : adim));
		float g = kos ? 0.78 : 0.44;
		bl = sin(f) * g;
		br = -bl;
		dl = max(0.0, cos(f)) * (kos ? 1.35 : 0.72) + 0.06;       // öne gelen bacak dizden kırılır
		dr = max(0.0, -cos(f)) * (kos ? 1.35 : 0.72) + 0.06;
		kl = -bl * (kos ? 1.0 : 0.75);
		kr = -br * (kos ? 1.0 : 0.75);
		acl = kos ? 0.12 : 0.13;      // etek / kimono yanından geçer, el kumaşa girmez
		acr = acl;
		el = kos ? 1.45 : 0.28 + max(0.0, kl) * 0.5;
		er = kos ? 1.45 : 0.28 + max(0.0, kr) * 0.5;
		egil = kos ? 0.2 : 0.03;
		ziple = abs(cos(f)) * (kos ? 0.055 : 0.022) - (kos ? 0.03 : 0.012);
		bak = sin(saat * 0.37 + tohum) * (kos ? 0.1 : 0.22);
	} else if (har == 4 || har == 5) {
		float d = har == 5 ? 1.0 : clamp(e / 0.62, 0.0, 1.0);
		float dus = d * d * (har == 5 ? 1.0 : 1.0 - 0.06 * sin(clamp((e - 0.62) / 0.25, 0.0, 1.0) * 3.14159) * step(0.62, e));
		egil = -1.5 * dus;                         // sırtüstü: ayak ucundan geriye
		bl = 0.35 * sin(d * 3.14159) + 0.1 * dus;
		br = -0.05 * dus;
		dl = 0.5 * sin(d * 3.14159) + 0.35 * dus;
		ac = 0.9 * dus;
		el = 0.5 * dus;
		er = 0.25 * dus;
		bak = 0.5 * dus * (mod(tohum, 2.0) * 2.0 - 1.0);
	} else if (har >= 8) {
		float z = saat + tohum * 3.7;
		bak = sin(z * 0.45) * 0.3;
		egil = 0.03 + sin(z * 0.8) * 0.012;
		if (har == 8) {              // satıcı: malını düzeltir -> bekler -> kolunu kaldırıp müşteri çağırır
			float d = fract(z / 13.0) * 13.0;
			float duz = smoothstep(0.0, 0.7, d) * (1.0 - smoothstep(4.6, 5.4, d));
			float cag = smoothstep(7.4, 7.9, d) * (1.0 - smoothstep(10.6, 11.2, d));
			kl = duz * (0.75 + 0.14 * sin(z * 2.3));
			el = 0.3 + duz * (0.45 + 0.2 * sin(z * 2.3 + 1.2));
			kr = duz * (0.75 + 0.14 * sin(z * 2.9 + 2.0)) + cag * 2.35;
			er = 0.3 + duz * (0.45 + 0.2 * sin(z * 2.9)) + cag * (0.45 + 0.5 * sin(z * 6.0));
			acr = cag * 0.25;
			acl = 0.06;
			egil += duz * 0.2 - cag * 0.05;
			bas = duz * 0.32 + cag * (0.05 * sin(z * 7.0) - 0.08);
			bak *= 1.0 - duz * 0.6;
			gov = duz * 0.16 * sin(z * 0.9);
		} else if (har == 9) {       // aşçı: kepçeyle kazanı karıştırır, arada tadına bakar
			float tad = smoothstep(0.86, 0.9, fract(z / 11.0)) * (1.0 - smoothstep(0.96, 1.0, fract(z / 11.0)));
			kr = mix(0.55 + 0.13 * sin(z * 2.6), 1.25, tad);
			er = mix(0.72 + 0.10 * cos(z * 2.6), 1.75, tad);
			acr = 0.05 + 0.15 * cos(z * 2.6) * (1.0 - tad);
			kl = -0.35;
			el = 1.35;
			acl = 0.55;
			egil += 0.12 * (1.0 - tad);
			bas = mix(0.34, -0.05, tad);
			bak *= 0.3;
		} else if (har == 10) {      // onaran: iki eliyle örer / temizler
			float g = floor(z * 0.4);
			kl = 0.80 + 0.12 * sin(z * 3.1);
			kr = 0.84 + 0.13 * sin(z * 3.1 + 2.4);
			el = 0.85 + 0.22 * sin(z * 3.1 + 0.8);
			er = 0.85 + 0.24 * sin(z * 3.1 + 3.4);
			acl = -0.10;
			acr = -0.10 + 0.12 * sin(z * 1.55);
			egil += 0.10;
			bas = 0.36 - 0.3 * step(0.8, fract(g * 0.37));
			gov = 0.12 * sin(z * 0.5);
		} else if (har == 11) {      // süpüren: gövdeyle birlikte savurur, bir adım öne bir geri
			float s = sin(z * 2.2);
			gov = 0.42 * s;
			kr = 0.42 + 0.10 * cos(z * 2.2);
			er = 0.80;
			acr = 0.05 + 0.10 * s;
			kl = 0.72 - 0.08 * s;
			el = 1.15;
			acl = -0.42;
			egil += 0.17;
			bas = 0.24;
			bak = 0.0;
			bl = 0.20 + 0.06 * s;
			br = -0.16 - 0.06 * s;
			dl = 0.16;
			dr = 0.12;
		} else if (har == 12) {      // çekiç: yavaş kaldırır, hızlı vurur; üç vuruş, sonra bakar
			float d = fract(z / 5.4) * 5.4;
			float v0 = fract(min(d, 3.29) / 1.1);
			float ka = d < 3.3 ? smoothstep(0.0, 0.62, v0) * (1.0 - smoothstep(0.70, 0.80, v0)) : 0.0;
			kr = mix(0.62, 1.55, ka);
			er = mix(0.55, 1.35, ka);
			kl = 0.72;
			el = 0.55;
			acl = -0.08;
			egil += 0.26 - 0.10 * ka;
			bas = 0.28 - 0.2 * step(3.6, d);
			bak *= step(3.6, d);
			gov = -0.10 + 0.16 * ka;
			bl = 0.22;
			br = -0.18;
			dl = 0.24;
			dr = 0.10;
		} else if (har == 14) {      // yıkar, yoğurur, kazır: öne eğilip iki eliyle sırayla iter
			float s = sin(z * 3.4);
			float dur = smoothstep(0.80, 0.86, fract(z / 9.0)) * (1.0 - smoothstep(0.95, 1.0, fract(z / 9.0)));
			egil += 0.42 * (1.0 - dur * 0.8);
			kl = mix(0.62 + 0.24 * s, 0.2, dur);
			kr = mix(0.62 - 0.24 * s, 1.0, dur);
			el = mix(0.42 - 0.18 * s, 0.3, dur);
			er = mix(0.42 + 0.18 * s, 1.9, dur);      // arada alnını siler
			acl = -0.12;
			acr = -0.12;
			bas = 0.26 * (1.0 - dur);
			bak *= 0.3;
			bl = 0.18;
			br = -0.14;
			dl = 0.26;
			dr = 0.12;
		} else if (har == 15) {      // testere: uzun çekiş, kısa itiş; ara verir
			float d = fract(z / 7.0) * 7.0;
			float ca = 1.0 - smoothstep(5.2, 5.6, d) * (1.0 - smoothstep(6.6, 7.0, d));
			float s = sin(z * 4.2) * ca;
			egil += 0.30 + 0.03 * s;
			kr = 0.42 + 0.34 * s;
			er = 0.92 - 0.42 * s;
			kl = 0.78;
			el = 0.42;
			acl = 0.12;
			gov = -0.10 + 0.08 * s;
			bas = 0.26 * ca;
			bak *= 1.0 - ca;
			bl = 0.30;
			br = -0.22;
			dl = 0.34;
			dr = 0.08;
		} else if (har == 16) {      // kürek / hamam küreği: daldırır, kaldırır, yana savurur
			float d = fract(z / 3.0);
			float dal = smoothstep(0.0, 0.22, d) * (1.0 - smoothstep(0.34, 0.56, d));
			float at = smoothstep(0.46, 0.66, d) * (1.0 - smoothstep(0.78, 1.0, d));
			egil += 0.14 + 0.26 * dal;
			kr = 0.46 + 0.10 * dal + 0.28 * at;
			er = 0.62 - 0.22 * dal + 0.24 * at;
			kl = 0.86 + 0.10 * dal + 0.22 * at;
			el = 0.50;
			acl = -0.50;
			gov = 0.12 - 0.62 * at + 0.10 * dal;
			bas = 0.22 - 0.1 * at;
			bak = 0.0;
			bl = 0.26 * dal + 0.08;
			br = -0.16;
			dl = 0.30 * dal + 0.10;
			dr = 0.10;
		} else if (har == 17) {      // kazma / balta / çapa: iki elle yukarı kaldırır, hızla indirir
			float d = fract(z / 6.6) * 6.6;
			float v0 = fract(min(d, 5.39) / 1.8);
			float ka = d < 5.4 ? smoothstep(0.05, 0.60, v0) * (1.0 - smoothstep(0.70, 0.79, v0)) : 0.0;
			kr = mix(0.72, 2.35, ka);
			er = mix(0.24, 0.62, ka);
			kl = kr + 0.06;
			el = er + 0.05;
			acl = -0.46;
			acr = -0.24;
			egil += 0.34 - 0.40 * ka;
			bas = 0.16 - 0.2 * step(5.6, d);
			bak *= step(5.6, d);
			bl = 0.28;
			br = -0.24;
			dl = 0.34 - 0.2 * ka;
			dr = 0.10;
		} else if (har == 19) {      // yelpaze: ateşi / kendini yelpazeler
			float s = sin(z * 7.5) * smoothstep(-0.4, 0.1, sin(z * 0.7));
			kr = 0.42;
			er = 1.05 + 0.30 * s;
			acr = 0.06;
			kl = -0.12;
			el = 0.35;
			acl = 0.18;
			egil += 0.10;
			bas = 0.14;
		} else if (har == 20) {      // kılıç talimi: ağır kaldırış, bir adımla keskin iniş, bekleyiş
			float d = fract(z / 3.4) * 3.4;
			float ka = smoothstep(0.0, 1.1, d) * (1.0 - smoothstep(1.45, 1.60, d));
			float in_ = smoothstep(1.45, 1.60, d) * (1.0 - smoothstep(2.7, 3.4, d));
			kr = mix(0.92, 2.55, ka);
			er = mix(0.34, 0.62, ka);
			kl = kr + 0.04;
			el = er + 0.10;
			acl = -0.48;
			acr = -0.26;
			egil += 0.10 * in_ - 0.05 * ka;
			bak = 0.0;
			bl = 0.20 + 0.26 * in_;
			br = -0.18 - 0.16 * in_;
			dl = 0.16 + 0.30 * in_;
			dr = 0.06;
			ziple = -0.035 * in_;
		} else if (har == 21) {      // taş ağırlık: omuzdan başın üstüne basar
			float p = smoothstep(-0.55, 0.65, sin(z * 1.7));
			kl = mix(0.35, 2.75, p);
			el = mix(2.10, 0.28, p);
			kr = kl;
			er = el;
			acl = 0.22;
			acr = 0.22;
			egil += 0.02 - 0.06 * p;
			bas = -0.10 * p;
			bak = 0.0;
			acl += 0.02 * sin(z * 19.0) * p;
			bl = 0.12;
			br = -0.12;
			dl = 0.18 * (1.0 - p);
			dr = dl;
			ziple = -0.02 * (1.0 - p);
		} else if (har == 22) {      // yazar / boyar: fırça küçük vuruşlarla iner, geri çekilip bakar
			float d = fract(z / 8.0);
			float ger = smoothstep(0.76, 0.82, d) * (1.0 - smoothstep(0.94, 1.0, d));
			kr = mix(0.98 + 0.16 * sin(z * 1.3), 0.35, ger);
			er = mix(0.62 + 0.10 * sin(z * 3.9), 0.9, ger);
			acr = 0.10 * sin(z * 2.1) * (1.0 - ger);
			kl = 0.12;
			el = 1.35;
			acl = -0.05;
			egil += 0.08 - 0.14 * ger;
			bas = 0.06 - 0.08 * ger;
			bak *= ger;
		} else if (har == 23) {      // kuklacı: iki elinin ipleriyle oynatır
			kl = 0.70 + 0.10 * sin(z * 3.0);
			kr = 0.70 + 0.10 * sin(z * 3.0 + 2.6);
			el = 0.66 + 0.16 * sin(z * 4.3);
			er = 0.66 + 0.16 * sin(z * 4.3 + 1.9);
			acl = -0.02 + 0.06 * sin(z * 2.1);
			acr = -0.02 + 0.06 * sin(z * 2.1 + 1.0);
			egil += 0.10;
			bas = 0.24;
			bak *= 0.3;
			gov = 0.10 * sin(z * 1.1);
		} else if (har == 24) {      // anahtar: oturtur, asılıp çevirir
			float d = fract(z / 1.9);
			float ce = smoothstep(0.10, 0.55, d) * (1.0 - smoothstep(0.72, 0.95, d));
			kr = 1.35 - 0.62 * ce;
			er = 0.42 + 0.20 * ce;
			kl = 0.95;
			el = 0.42;
			acl = -0.06;
			egil += 0.10 + 0.16 * ce;
			gov = -0.10 + 0.22 * ce;
			bas = 0.12;
			bak *= 0.2;
			bl = 0.24;
			br = -0.20;
			dl = 0.20 + 0.14 * ce;
			dr = 0.08;
		} else if (har == 25) {      // kalbur: iki elle sallar, savurur
			float s = sin(z * 6.0);
			kl = 0.36 + 0.05 * s;
			kr = 0.36 + 0.05 * s;
			el = 0.98 + 0.06 * s;
			er = 0.98 + 0.06 * s;
			acl = 0.02;
			acr = 0.02;
			egil += 0.10;
			bas = 0.24;
			gov = 0.10 * sin(z * 3.0);
			bak *= 0.3;
		} else if (har == 26) {      // ip çeker: el üstüne el
			float s = sin(z * 2.6);
			kl = 1.05 + 0.62 * s;
			el = 0.72 - 0.42 * s;
			kr = 1.05 - 0.62 * s;
			er = 0.72 + 0.42 * s;
			acl = -0.20;
			acr = -0.20;
			egil += 0.10 - 0.08 * abs(s);
			gov = 0.16 * s;
			bas = 0.12;
			bak = 0.0;
			bl = 0.26;
			br = -0.24;
			dl = 0.26;
			dr = 0.10;
		} else if (har == 27) {      // davul: iki tokmak sırayla, ölçü sonunda ikisi birden
			float o = z * 1.9;
			float a = fract(o), b = fract(o + 0.5);
			float son = step(0.75, fract(o * 0.125));
			float va = smoothstep(0.0, 0.55, a) * (1.0 - smoothstep(0.80, 0.92, a));
			float vb = mix(smoothstep(0.0, 0.55, b) * (1.0 - smoothstep(0.80, 0.92, b)), va, son);
			kr = mix(0.85, 1.95, va);
			er = mix(0.35, 0.95, va);
			kl = mix(0.85, 1.95, vb);
			el = mix(0.35, 0.95, vb);
			acl = 0.10;
			acr = 0.10;
			gov = 0.14 * (va - vb);
			egil += 0.12;
			bak = 0.0;
			bas = 0.05 * sin(o * 6.283);
			bl = 0.20;
			br = -0.20;
			dl = 0.24;
			dr = 0.16;
		} else if (har == 28) {      // ateşe ellerini uzatır, ovuşturur
			float ov = smoothstep(0.1, 0.4, sin(z * 0.6));
			kl = mix(0.72, 0.50, ov);
			kr = mix(0.72, 0.50, ov) + 0.03 * sin(z * 9.0) * ov;
			el = mix(0.62, 1.22, ov) + 0.05 * sin(z * 9.0) * ov;
			er = mix(0.62, 1.22, ov) - 0.05 * sin(z * 9.0) * ov;
			acl = mix(-0.02, -0.30, ov);
			acr = acl;
			egil += 0.12;
			bas = 0.16;
			ziple = 0.006 * sin(z * 5.0) - 0.006;
		} else {                     // oturan: ellerini dizine koyar, sohbet eder / etrafına bakar
			bl = 1.46;
			br = 1.42;
			dl = 1.40 + 0.05 * sin(z * 0.7);
			dr = 1.36;
			float k = smoothstep(0.35, 0.8, sin(z * 0.41));
			kl = 0.55;
			el = 0.55;
			kr = 0.55 + k * 0.45;
			er = 0.55 + k * (0.55 + 0.3 * sin(z * 3.6));
			acl = 0.05;
			acr = 0.05;
			egil = 0.05 + 0.02 * sin(z * 0.8);
			bak = 0.45 * sin(z * 0.33);
			bas = 0.05 * k * sin(z * 3.2);
			ziple = -(eklem[0].y - 0.55);
			if (har == 18) {         // oturup biwa çalar
				kl = 0.62 + 0.05 * sin(z * 0.9);
				el = 1.45 + 0.05 * sin(z * 1.7);
				acl = 0.10;
				kr = 0.30;
				er = 1.10 + 0.13 * sin(z * 8.0) * step(0.0, sin(z * 1.4) + 0.6);
				acr = -0.22;
				bas = 0.14 + 0.06 * sin(z * 1.4);
				bak *= 0.5;
			}
		}
	} else {
		float z = saat + tohum * 1.7;
		bak = sin(z * 0.45) * 0.45;
		bas = sin(z * 0.9) * 0.04;
		egil = sin(z * 0.8) * 0.012;
		if (har == 2) {
			float k = smoothstep(-0.2, 0.5, sin(z * 0.62));        // sırası gelince elini kolunu oynatır
			er = 0.35 + k * (1.05 + 0.35 * sin(z * 4.1));
			kr = k * (0.35 + 0.12 * sin(z * 2.7));
			el = 0.35 + k * 0.4 * (0.5 + 0.5 * sin(z * 3.3 + 1.0));
			bas += k * 0.07 * sin(z * 3.7);
			bak *= 0.3;
		}
	}
	// eklem zinciri: uçtan köke
	if (yuk == 1) {
		kl = 0.30;
		kr = 0.30;
		el = 1.18;
		er = 1.18;
		acl = 0.04;
		acr = 0.04;
		egil -= 0.05;
	} else if (yuk == 2) {
		kr = 2.70;
		er = 0.62;
		acr = 0.10;
		bak *= 0.25;
		bas = 0.0;
	} else if (yuk == 3) {
		kr = 0.75;
		er = 1.75;
		acr = 0.02;
		egil += 0.05;
	}
	if (sem) {      // sapı göğsünün önünde tutar
		kr = 0.55 + kr * 0.06;
		er = 1.45;
		acr = -0.04;
	}
	if (pr == 1) { cevir(v, n, eklem[1], bak); don(v, n, eklem[1], -bas); }
	else if (pr == 3 || pr == 23 || pr == 24) { don(v, n, eklem[3], el * w); yana(v, n, eklem[2], ac + acl); don(v, n, eklem[2], kl); }
	else if (pr == 2) { yana(v, n, eklem[2], (ac + acl) * w); don(v, n, eklem[2], kl * w); }
	else if (pr >= 30) {}                             // gövdeye bağlı eşya
	else if (pr == 5 || pr > 10) { don(v, n, eklem[5], er * w); yana(v, n, eklem[4], -ac - acr); don(v, n, eklem[4], kr); }
	else if (pr == 4) { yana(v, n, eklem[4], (-ac - acr) * w); don(v, n, eklem[4], kr * w); }
	else if (pr == 7) { don(v, n, eklem[7], -dl * w); don(v, n, eklem[6], bl); }
	else if (pr == 6) { don(v, n, eklem[6], bl * w); }
	else if (pr == 9) { don(v, n, eklem[9], -dr * w); don(v, n, eklem[8], br); }
	else if (pr == 8) { don(v, n, eklem[8], br * w); }
	else if (pr == 10 && otur) {      // oturan: etek uylukların üstünden gider, dizden aşağı iner
		float d = max(eklem[0].y + 0.04 - v.y, 0.0);
		float uy = eklem[6].y - eklem[7].y;
		float on = min(d, uy);
		v = vec3(v.x * (1.0 - 0.18 * smoothstep(0.0, uy, d)), eklem[0].y + 0.02 + v.z * 0.55 * smoothstep(0.0, 0.1, d) - max(d - uy, 0.0), mix(v.z, on + v.z * 0.35, smoothstep(0.0, 0.1, d)));
	}
	else if (pr == 10) {                             // etek: önü öne giden, arkası geri kalan bacağı izler
		float on = smoothstep(-0.06, 0.0, v.z - eklem[0].z);
		don(v, n, eklem[0], mix(min(bl, br), max(bl, br), on) * w * 1.06);
		v.x *= 1.0 + 0.26 * min(abs(bl - br), 1.0) * smoothstep(0.02, 0.25, eklem[0].y - v.y);      // adım açıldıkça etek bollaşır (bacak kumaşı delmesin)
	}
	if (pr == 31) {      // kukla ipinde zıplar, döner
		float z = saat + tohum * 3.7;
		cevir(v, n, vec3(0.0, 0.0, 0.58), 0.7 * sin(z * 2.2) * step(v.y, eklem[0].y));
		v.y += (0.05 * abs(sin(z * 4.3))) * step(v.y, eklem[0].y);
		v.x += 0.05 * sin(z * 3.0) * step(v.y, eklem[0].y);
	} else if (pr == 32) {      // kalbur
		float z = saat + tohum * 3.7;
		v.y += 0.018 * sin(z * 6.0);
		v.z += 0.025 * cos(z * 6.0);
	} else if (pr == 35 && har == 1) v.y += 0.018 * sin(saat * 7.0 + v.z * 2.0) * abs(v.z);      // sırık esner
	if (har == 4 || har == 5) {
		don(v, n, vec3(0.0, 0.05, -0.05), egil);
		v.y += 0.09 * clamp(-egil, 0.0, 1.0);
	} else {
		if (pr <= 5 || pr > 10) {
			don(v, n, eklem[0], -egil);      // gövde eklemin ÜSTÜNDE: artı öne eğsin diye ters
			if (gov != 0.0) cevir(v, n, eklem[0], gov);
		}
		v.y += ziple;
		v.z += (har == 1 || har == 3) ? hiz * e : 0.0;       // yürüyüşün kendisi: köşeden köşeye düz çizgi
	}
	if (pr == 14 && sem) {}      // açık şemsiye
	else if (har == 7 || (pr > 10 && !arac_mi(pr, har, yuk))) v = vec3(0.0);   // elindeki araç yalnız işinde görünür
	VERTEX = v;
	NORMAL = normalize(n);
	mes = distance(CAMERA_POSITION_WORLD, (MODEL_MATRIX * vec4(v, 1.0)).xyz);
}

void fragment() {
	// uzakta birden belirmesin: noktalı erime (saydam katman yok)
	float k = fract(52.9829189 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715))));
	if (mes > uzak - 18.0 && k < (mes - uzak + 18.0) / 18.0) discard;
	vec3 c = texture(yuz, UV).rgb * COLOR.rgb * boya;
	ALBEDO = c;
	ROUGHNESS = 0.9;
	float rim = pow(1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 3.0);
	EMISSION = rim * 0.075 * ALBEDO * mix(1.0, 0.4, g_night) * mix(1.0, 0.025, g_dark_night);
	if (!(dot(NORMAL, NORMAL) > 1e-8)) NORMAL = vec3(0.0, 0.0, 1.0);
}

void light() {   // hazır modellerle aynı iki bantlı anime ışığı
	float ndl = dot(NORMAL, LIGHT);
	float t = smoothstep(-0.03, 0.05, ndl) * 0.6 + smoothstep(0.42, 0.5, ndl) * 0.4;
	float lit = t * ATTENUATION;
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += LIGHT_COLOR * mix(vec3(0.29, 0.32, 0.45) * g_shade, vec3(1.0), lit) / PI;
	} else {
		DIFFUSE_LIGHT += LIGHT_COLOR * (0.35 + 0.65 * t) * ATTENUATION / PI;
	}
}
