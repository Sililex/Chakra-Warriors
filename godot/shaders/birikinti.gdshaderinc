// Islak zeminde su birikintisi şekli ve fener izi deseni. Izgaraya oturan değer gürültüsü "kare kare" birikinti veriyordu
// (kullanıcı 2026-12-24); burada eğim gürültüsü + hafif bükme: yuvarlak, düzensiz kenar. Dönüş yaklaşık -0.6..0.6.
float bk_h(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z) * 6.28318; }
float bk_n(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	vec2 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	float a = bk_h(i), b = bk_h(i + vec2(1.0, 0.0)), c = bk_h(i + vec2(0.0, 1.0)), d = bk_h(i + vec2(1.0, 1.0));
	return mix(mix(dot(vec2(cos(a), sin(a)), f), dot(vec2(cos(b), sin(b)), f - vec2(1.0, 0.0)), u.x),
		mix(dot(vec2(cos(c), sin(c)), f - vec2(0.0, 1.0)), dot(vec2(cos(d), sin(d)), f - vec2(1.0, 1.0)), u.x), u.y);
}
float birikinti(vec2 xz) {
	vec2 q = mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)) * xz * 0.20;
	q += vec2(bk_n(q * 1.7 + 3.1), bk_n(q * 1.7 + 47.7)) * 0.30;
	return bk_n(q) * 0.78 + bk_n(q * 2.1 + 19.0) * 0.20 + bk_n(q * 4.7 + 7.0) * 0.05;
}
float islak_iz(vec2 xz) {   // fener izi: kesintisiz, hafif kırışık
	vec2 q = mat2(vec2(0.6, 0.8), vec2(-0.8, 0.6)) * xz;
	return 0.62 + 0.38 * smoothstep(-0.30, 0.30, bk_n(q * 0.8) * 0.7 + bk_n(q * 2.3 + 9.0) * 0.3);
}
