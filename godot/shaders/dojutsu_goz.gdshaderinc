// Dōjutsu iris çizimi, bütün göz gölgelendiricilerinde ortak (2026-12-23 kullanıcı: "böyle görünsün" + "arkada hala desen var").
// Çizgi film dili: DÜZ mat renk (geçiş ve ışıma yok), üstte kapağın düştüğü tek koyu bant, kalın siyah dış halka, net siyah desen,
// tek küçük beyaz parlama. Asıl göz rengi / dokusu bu bölgede hiç görünmez.
const vec3 DJ_INK = vec3(0.008, 0.004, 0.006);

// q: iris uzayı (kenar r = 1, y aşağı); taban renk iki düz ton
vec3 dj_flat(vec3 base, vec2 q, float aa) {
	return mix(base * 0.72, base, smoothstep(-aa, aa, q.y + 0.36 - 0.10 * q.x * q.x));
}

// tek parlama: yatık küçük elips, irisin alt yan kenarına biner; iki gözde de aynı yanda (hx)
float dj_parlama(vec2 q, float aa, float hx) {
	float h = length((q - vec2(0.68 * hx, 0.44)) * vec2(1.0, 2.3));
	return 1.0 - smoothstep(0.23 - aa * 1.5, 0.23 + aa * 1.5, h);
}

float dj_yarik(float a, float b, float en, float boy, float aa) {   // iki ucu sivrilen yarık bebek
	return (1.0 - smoothstep(-aa, aa, abs(a) - en * max(0.0, 1.0 - b * b / (boy * boy)))) * step(abs(b), boy);
}

float dj_cubuk(vec2 q, vec2 yari, float yum, float aa) {   // köşesi yuvarlatılmış çubuk
	vec2 d = abs(q) - yari + yum;
	return 1.0 - smoothstep(-aa, aa, length(max(d, vec2(0.0))) + min(max(d.x, d.y), 0.0) - yum);
}

// tür numarası: dōjutsu yoksa kuyruklu gözü 21-28, bilge gözü 11-13 aynı çizimle
int dj_tur(int dk, int sage, int beast) {
	return dk > 0 ? dk : beast > 0 ? 20 + beast : sage > 0 ? 10 + sage : 0;
}

// k: 1 sharingan, 2 byakugan, 3 ketsuryūgan, 4-5 mangekyō (ink dışarıdan), 7 tenseigan, 8 jōgan,
// 11 kurbağa bilge, 12 yılan bilge, 13 sümüklüböcek bilge, 21-28 kuyruklu canavar gözleri (renk ms_base)
vec3 dj_iris(int k, vec2 q, float aa, int tm, vec3 ms_base, float ms_mask, float hx) {
	float r = length(q);
	vec3 col;
	float ink = 0.0;
	float ring_in = 0.88;      // kalın dış halka
	vec3 ring_col = DJ_INK;
	if (k == 2) {
		// byakugan: bebeksiz, soluk; ortada belli belirsiz bebek izi, ince mor-gri kenar
		col = dj_flat(vec3(0.70, 0.68, 0.84), q, aa);
		col = mix(col * 0.86, col, smoothstep(0.30 - aa, 0.30 + aa, r));
		ring_in = 0.93;
		ring_col = vec3(0.23, 0.21, 0.33);
	} else if (k == 3) {
		// ketsuryūgan (refs/goz_1223): kapkara iris, ortasında yatay parlak pembe çubuk; göz akı kan kırmızısı (tint)
		col = vec3(0.012, 0.0, 0.003);
		col = mix(col, vec3(1.0, 0.36, 0.50), dj_cubuk(q + vec2(0.0, 0.05 * q.x * q.x), vec2(0.50, 0.10), 0.08, aa));
		ring_in = 0.90;
		ring_col = vec3(0.16, 0.002, 0.014);
	} else if (k == 7) {
		// tenseigan (refs/goz_1223): açık mavi iris, bebekten taşan beyaz ışınlı yıldız çiçek, koyu mavi bebek
		col = dj_flat(vec3(0.13, 0.36, 0.60), q, aa);
		float a = atan(q.y, q.x) / 6.2831853;
		float buyuk = 1.0 - abs(fract(a * 6.0 + 0.5) - 0.5) * 2.0;
		float kucuk = 1.0 - abs(fract(a * 18.0) - 0.5) * 2.0;
		float yil = 0.40 + 0.38 * buyuk * buyuk + 0.13 * kucuk;
		col = mix(vec3(0.80, 0.92, 0.88), col, smoothstep(yil - aa, yil + aa, r));
		col = mix(vec3(0.42, 0.70, 0.84), col, smoothstep(0.34 - aa, 0.34 + aa, r));
		col = mix(vec3(0.03, 0.15, 0.27), col, smoothstep(0.23 - aa, 0.23 + aa, r));
		ring_in = 0.91;
		ring_col = vec3(0.02, 0.07, 0.17);
	} else if (k == 8) {
		// jōgan (refs/goz_1223): göz akı koyu gri (tint), iris bembeyaz halka, içinde soluk mavi bebek
		col = vec3(0.84, 0.94, 0.97);
		col = mix(vec3(0.24, 0.50, 0.68), col, smoothstep(0.55 - aa, 0.55 + aa, r));
		col = mix(vec3(0.50, 0.75, 0.87), col, smoothstep(0.46 - aa, 0.46 + aa, r));
		ring_in = 0.87;
		ring_col = vec3(0.26, 0.55, 0.72);
	} else if (k == 11) {
		// kurbağa bilge: altın turuncu iris, yatay dikdörtgen bebek
		col = dj_flat(vec3(0.78, 0.40, 0.055), q, aa);
		ink = dj_cubuk(q, vec2(0.46, 0.14), 0.05, aa);
		ring_col = vec3(0.10, 0.035, 0.004);
	} else if (k == 12) {
		// yılan bilge: sarı iris, dikey yarık
		col = dj_flat(vec3(0.70, 0.52, 0.03), q, aa);
		ink = dj_yarik(q.x, q.y, 0.13, 0.80, aa);
		ring_col = vec3(0.05, 0.04, 0.005);
	} else if (k == 13) {
		// sümüklüböcek bilge: soluk yeşil iris, yuvarlak bebek + ince halka
		col = dj_flat(vec3(0.36, 0.60, 0.22), q, aa);
		ink = max(1.0 - smoothstep(0.22 - aa, 0.22 + aa, r), 1.0 - smoothstep(0.025 - aa, 0.025 + aa, abs(r - 0.50)));
		ring_col = vec3(0.03, 0.09, 0.02);
	} else if (k > 20) {
		// kuyruklu canavar gözleri: canavarın kendi rengi (düz), bebeği kendi gözündeki gibi
		int b = k - 20;
		vec3 ic = b == 7 ? mix(ms_base, vec3(0.55, 0.05, 0.03), 0.35) : ms_base;
		col = dj_flat(ic * 0.72, q, aa);
		ring_col = ic * 0.07;
		if (b == 1 || b == 7) ink = dj_yarik(q.x, q.y, 0.17, 0.84, aa);
		else if (b == 2) ink = dj_cubuk(q, vec2(0.60, 0.13), 0.05, aa);
		else if (b == 3) ink = 1.0 - smoothstep(0.24 - aa, 0.24 + aa, r);
		else if (b == 8) ink = max(dj_cubuk(q, vec2(0.11, 0.50), 0.03, aa), dj_cubuk(q, vec2(0.50, 0.11), 0.03, aa));
		else if (b == 4) {
			float y4 = 0.2 + 0.12 * pow(abs(cos(atan(q.y, q.x) * 2.0)), 6.0);
			ink = 1.0 - smoothstep(y4 - aa, y4 + aa, r);
			for (int i = 0; i < 4; i++) {
				float e = float(i) * 1.5708 + 0.785;
				ink = max(ink, 1.0 - smoothstep(0.10 - aa, 0.10 + aa, length(q - vec2(cos(e), sin(e)) * 0.55)));
			}
		} else if (b == 5) {
			float pt = length(fract(q * 3.2) - 0.5);
			col = mix(col, col * 0.5, smoothstep(0.36 - aa * 3.0, 0.36 + aa * 3.0, pt));
			ink = 1.0 - smoothstep(0.17 - aa, 0.17 + aa, r);
		} else if (b == 6) {
			ink = max(1.0 - smoothstep(0.13 - aa, 0.13 + aa, r), step(0.3, r) * (1.0 - smoothstep(0.020 - aa, 0.020 + aa, abs(fract(r * 3.0) - 0.5) / 3.0)));
			for (int i = 0; i < 3; i++) {
				float e = float(i) * 2.094 + 0.5;
				ink = max(ink, 1.0 - smoothstep(0.09 - aa, 0.09 + aa, length(q - vec2(cos(e), sin(e)) * 0.5)));
			}
		}
	} else if (k == 1) {
		col = dj_flat(vec3(0.37, 0.024, 0.030), q, aa);
		ink = 1.0 - smoothstep(0.19 - aa, 0.19 + aa, r);
		ink = max(ink, 1.0 - smoothstep(0.022 - aa, 0.022 + aa, abs(r - 0.55)));
		for (int i = 0; i < 3; i++) {
			if (i >= tm) break;
			float ta = 0.52 + float(i) * 6.2831 / float(max(tm, 1));
			vec2 dx = dFdx(q) * 0.25;
			vec2 dy = dFdy(q) * 0.25;
			ink = max(ink, (float(tomoe_ink(q + dx + dy, ta)) + float(tomoe_ink(q + dx - dy, ta)) + float(tomoe_ink(q - dx + dy, ta)) + float(tomoe_ink(q - dx - dy, ta))) * 0.25);   // kenar tırtıksız
		}
	} else {
		// mangekyō / ebedi mangekyō: seçilen renk matlaştırılır, desen siyah
		float l = dot(ms_base, vec3(0.3, 0.59, 0.11));
		col = dj_flat(mix(ms_base, vec3(l), 0.10) * 0.60, q, aa);
		ink = ms_mask;
	}
	col = mix(col, DJ_INK, clamp(ink, 0.0, 1.0));
	col = mix(col, ring_col, smoothstep(ring_in - aa, ring_in + aa, r));
	return k == 3 || k == 8 ? col : mix(col, vec3(0.95), dj_parlama(q, aa, hx));   // kendi ışıldayan gözde parlama yok
}

// Rinnegan: göz merkezinden bütün göze yayılan ince koyu halkalar, mat gri-mor zemin, küçük siyah bebek
// ir = göz açıklığının yarı yüksekliği; oranlar kullanıcının örneğinden ölçüldü (bebek 0.16, ilk halka 0.52, aralık 0.36)
vec3 rinne_col(vec3 p, vec3 c, float ir) {
	vec2 dv = (p - c).xy / ir;
	float d = length(dv);
	float aa = fwidth(d) * 0.8 + 0.002;
	vec3 col = mix(vec3(0.20, 0.165, 0.275), vec3(0.31, 0.265, 0.41), smoothstep(-aa, aa, 0.70 - dv.y));   // üst kapağın gölge bandı
	float dl = d < 0.34 ? 1e3 : abs(d - 0.52 - round((d - 0.52) / 0.36) * 0.36);
	col = mix(col, vec3(0.022, 0.014, 0.040), 1.0 - smoothstep(0.022 - aa, 0.022 + aa, dl));
	col = mix(DJ_INK, col, smoothstep(0.165 - aa, 0.165 + aa, d));
	return mix(col, vec3(0.95), dj_parlama(vec2(dv.x, -dv.y), aa, 1.0));
}
