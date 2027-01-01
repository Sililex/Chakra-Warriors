// Yara izleri ve kıyafet yırtıkları: dinlenme konumunda (bedenin sabit yerinde) çizilir, bedenle birlikte hareket eder.
// a = yer + yarı boy, b = yön + tür (1 kesik, 2 yanık, 3 yıldırım, 4 ezik), c = yüzey normali + yarı en
uniform int yr_n = 0;
uniform vec4 yr_a[6];
uniform vec4 yr_b[6];
uniform vec4 yr_c[6];
uniform int yt_n = 0;
uniform vec4 yt_a[12];
uniform vec4 yt_b[12];
uniform vec4 yt_c[12];   // w'nin tam kısmı 1: altından ten görünür, 0: koyu içlik

float yr_h(vec2 p) { uvec2 q = floatBitsToUint(p + vec2(17.31, 5.77)); uint h = (q.x * 1597334677u) ^ (q.y * 3812015801u); h = (h ^ (h >> 15u)) * 2246822519u; return float((h ^ (h >> 13u)) & 0xffffffu) / 16777215.0; }
float yr_vn(vec2 p) {
	vec2 i = floor(p), f = fract(p), u = f * f * (3.0 - 2.0 * f);
	return mix(mix(yr_h(i), yr_h(i + vec2(1, 0)), u.x), mix(yr_h(i + vec2(0, 1)), yr_h(i + vec2(1, 1)), u.x), u.y);
}
// yerel düzlem: x boy (-1..1 yarı boyla), y yan (m); z < 0: bu yüzeyde değil
vec3 yr_uv(vec3 p, vec4 a, vec4 b, vec4 c) {
	vec3 d = p - a.xyz;
	float dn = dot(d, c.xyz);
	if (abs(dn) > 0.075) return vec3(9.0, 9.0, -1.0);
	return vec3(dot(d, b.xyz) / a.w, dot(d, cross(c.xyz, b.xyz)), 1.0);
}
vec3 yara_ten(vec3 c, vec3 p) {
	for (int i = 0; i < yr_n; i++) {
		vec3 q = yr_uv(p, yr_a[i], yr_b[i], yr_c[i]);
		if (q.z < 0.0 || abs(q.x) > 1.5) continue;
		float L = yr_a[i].w, w = yr_c[i].w, sd = yr_a[i].x * 91.0 + float(i) * 7.3;
		int k = int(yr_b[i].w + 0.5);
		if (k == 2) {   // yanık: benekli, kenarı belirsiz, hafif parlak doku
			vec2 m = vec2(q.x * L, q.y);
			float r = length(m) / L + (yr_vn(m * 90.0 + sd) - 0.5) * 0.55;
			float in_ = 1.0 - smoothstep(0.62, 0.86, r);
			float bn = yr_vn(m * 260.0 + sd);
			c = mix(c, c * mix(vec3(0.80, 0.50, 0.44), vec3(1.0, 0.72, 0.66), bn), in_ * 0.85);
			c = mix(c, c * vec3(0.72, 0.48, 0.42), (smoothstep(0.55, 0.70, r) - smoothstep(0.74, 0.90, r)) * 0.6);
			continue;
		}
		float t = clamp(1.0 - q.x * q.x, 0.0, 1.0);
		float yan = q.y + (yr_vn(vec2(q.x * 5.0 + sd, 1.0)) - 0.5) * w * 1.8;
		if (k == 3) {   // yıldırım: kırık ana çizgi + iki yana dallar
			float z = abs(fract(q.x * 2.5 + 0.25) - 0.5) - 0.25;
			yan = q.y - z * L * 0.35;
			float dal = abs(abs(q.y - z * L * 0.35) - fract(q.x * 3.5 + 0.2) * L * 0.42);
			c = mix(c, c * vec3(0.80, 0.50, 0.48), (1.0 - smoothstep(w * 0.25, w * 0.6, dal)) * t * step(fract(q.x * 3.5 + 0.2), 0.7) * 0.8);
		}
		float e = abs(yan);
		float en = w * (0.35 + 0.65 * sqrt(t)) * step(abs(q.x), 1.0);
		if (en <= 0.0) continue;
		float dis = 1.0 - smoothstep(en * 0.9, en * 1.7, e);   // koyu kenar
		float ic = 1.0 - smoothstep(en * 0.35, en * 0.75, e);   // açık, parlak öz
		c = mix(c, c * vec3(0.70, 0.42, 0.38), dis * 0.85 * smoothstep(0.0, 0.12, t));
		c = mix(c, min(c * vec3(1.35, 1.28, 1.25), vec3(1.0)), ic * 0.55 * smoothstep(0.0, 0.2, t));
		if (k == 4) {   // dikiş izi
			float dk = abs(fract(q.x * 3.0) - 0.5) * L / 3.0;
			c = mix(c, c * vec3(0.72, 0.46, 0.42), (1.0 - smoothstep(0.0006, 0.0014, dk)) * step(e, w * 3.0) * step(abs(q.x), 0.85) * 0.8);
		}
	}
	return c;
}
vec3 yirtik_bez(vec3 c, vec3 p, vec3 ten) {
	for (int i = 0; i < yt_n; i++) {
		vec3 q = yr_uv(p, yt_a[i], yt_b[i], yt_c[i]);
		if (q.z < 0.0 || abs(q.x) > 2.0) continue;
		float L = yt_a[i].w, w = fract(yt_c[i].w), sd = yt_a[i].y * 57.0 + float(i) * 3.1;
		vec2 m = vec2(q.x * L, q.y);
		float ince = yr_vn(m * 420.0 + sd);
		vec3 alt_ = yt_c[i].w >= 1.0 ? ten : vec3(0.045, 0.045, 0.055) * (0.8 + 0.4 * ince);
		if (int(yt_b[i].w + 0.5) == 2) {   // yanık delik: kömürleşmiş kenar, çevresi kavruk
			float r = length(m) / L + (yr_vn(m * 70.0 + sd) - 0.5) * 0.7 + (ince - 0.5) * 0.12;
			c *= mix(vec3(1.0), vec3(0.42, 0.33, 0.27), 1.0 - smoothstep(0.75, 1.35, r));
			c = mix(c, vec3(0.022, 0.018, 0.016), 1.0 - smoothstep(0.66, 0.80, r));
			c = mix(c, alt_, 1.0 - smoothstep(0.50, 0.54, r));
			continue;
		}
		float t = 1.0 - q.x * q.x;
		if (t <= 0.0) continue;
		float en = w * t * (0.75 + 0.5 * yr_vn(vec2(q.x * 7.0 + sd, 2.0)));
		float e = abs(q.y + (yr_vn(vec2(q.x * 4.0 + sd, 5.0)) - 0.5) * w * 0.8) + (ince - 0.5) * 0.0022;
		c *= mix(1.0, 0.55, (1.0 - smoothstep(en + 0.0015, en + 0.006, e)));   // kıvrılan kenarın gölgesi
		vec3 ip = min(c * 2.6 + 0.05, vec3(1.0));   // saçaklanan iplik ucu
		float sac_ = step(0.55, yr_vn(vec2(m.x * 900.0, sd)));
		c = mix(c, ip, (1.0 - smoothstep(en, en + 0.0016, e)) * sac_ * 0.6);
		float ac_ = 1.0 - smoothstep(en - 0.0010, en, e);
		c = mix(c, alt_, ac_);
		c = mix(c, ip, ac_ * step(0.80, yr_vn(vec2(m.x * 700.0, sd + 9.0))) * 0.55 * smoothstep(en * 0.2, en, e));   // yarığı geçen iplikler
	}
	return c;
}
// Kan lekesi: a = yer + yarıçap, b = süzülme yönü + tür (0 yara lekesi, 1 sıçrama; kesirli kısım kuruluk), c = normal + yoğunluk
uniform int kn_n = 0;
uniform vec4 kn_a[8];
uniform vec4 kn_b[8];
uniform vec4 kn_c[8];
vec3 kan_leke(vec3 c, vec3 p) {
	for (int i = 0; i < kn_n; i++) {
		float R = kn_a[i].w;
		vec3 q = yr_uv(p, kn_a[i], kn_b[i], kn_c[i]);
		if (q.z < 0.0 || abs(q.x) > 3.2 || abs(q.y) > R * 1.6) continue;
		vec2 m = vec2(q.x * R, q.y);
		float sd = kn_a[i].x * 71.0 + kn_a[i].y * 37.0, al = 0.0;
		if (kn_b[i].w < 1.0) {
			float r = length(m) / R + (yr_vn(m * 55.0 + sd) - 0.5) * 0.75 + (yr_vn(m * 240.0 + sd) - 0.5) * 0.2;
			al = 1.0 - smoothstep(0.60, 0.82, r);
			al = max(al, (1.0 - smoothstep(0.80, 1.12, r)) * 0.45);   // kumaşa emilen soluk kenar
			float sn = m.y / 0.012, k = floor(sn), h = yr_h(vec2(k, floor(sd)));
			float boy = R * (0.5 + 2.4 * h) * step(0.42, yr_h(vec2(floor(sd), k + 3.0))) * step(abs(m.y), R * 0.75);
			float dy = abs(fract(sn) - 0.5 + 0.16 * sin(m.x * 160.0 + h * 9.0)) * 0.012;
			al = max(al, step(0.0, m.x) * (1.0 - smoothstep(boy * 0.94, boy + 0.0005, m.x)) * (1.0 - smoothstep(0.0016, 0.0027, dy)));   // aşağı süzülen çizgiler
		} else {
			vec2 g = m / 0.0125, hc = floor(g);
			float h = yr_h(hc + floor(sd)), h2 = yr_h(hc.yx + 5.0 + floor(sd));
			vec2 o = (fract(g) - 0.5 - (vec2(h, h2) - 0.5) * 0.45) * 0.0125;
			o.x *= 0.62;   // uçuş yönünde uzamış damla
			float rd = 0.0005 + 0.0042 * h * h * h2;
			al = (1.0 - smoothstep(rd * 0.8, rd * 1.15, length(o))) * step(length(m) / R, 0.35 + 0.75 * h2);
		}
		vec3 kr = mix(vec3(0.150, 0.004, 0.007), vec3(0.055, 0.010, 0.008), fract(kn_b[i].w));   // taze → kurumuş
		c = mix(c, kr * (0.8 + 0.35 * yr_vn(m * 330.0)), al * kn_c[i].w);
	}
	return c;
}
