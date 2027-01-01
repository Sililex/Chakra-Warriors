shader_type spatial;
render_mode unshaded, cull_front, depth_test_disabled, depth_draw_never, shadows_disabled, fog_disabled, blend_premul_alpha;
// Katon: Akanebi. Yuvarlak parlak kor + üstünde fırça darbesi gibi geriye akan yarı saydam alev katmanları.
// Işın alevin içinden geçer, katmanlar üst üste biner; dış çizgi ve düz boya yok. tur 0: uçan top (ileri -Z), 1: çarpma (yukarı +Y)
uniform sampler3D gurultu : repeat_enable, filter_linear;
uniform sampler2D derin : hint_depth_texture, filter_nearest;
uniform int tur = 0;
uniform int adim = 56;
uniform vec3 kmin = vec3(-1.8, -1.8, -1.5);
uniform vec3 kmax = vec3(1.8, 1.8, 4.6);
instance uniform float an = 0.0;
instance uniform float tohum = 0.0;

// akış boyunca uzayan alev darbesi: 0 boşluk .. 1 darbenin sırtı
float darbe(vec3 q) {
	// iki iri katman, ince tel yok; sırtlar sivriltilmiş ki dil dil okunsun
	vec2 a = textureLod(gurultu, q, 0.0).rg;
	float b = textureLod(gurultu, q * 1.55 + vec3(a.g * 0.26, a.g * 0.26, 0.41), 0.0).g;
	float s = 1.0 - abs(a.g * 2.0 - 1.0);
	return smoothstep(0.22, 0.88, s * 0.58 + b * 0.50);
}

// x: yoğunluk, y: ısı
vec2 ates(vec3 p) {
	if (tur == 0) {
		float z = p.z, r = length(p.xy), arka = max(z, 0.0);
		float kabuk = z < 0.0 ? length(p) : r / max(mix(sqrt(max(1.0 - z * z, 0.0)), 0.93 * (1.0 - arka / 4.3), smoothstep(0.30, 0.75, z)), 0.05) + 0.03 * arka;     // önde küre, arkada uzayan zarf
		if (kabuk > 1.6) return vec2(0.0);
		float don = z * 0.55 - an * 2.4, c = cos(don), s = sin(don);
		vec3 q = vec3(c * p.x - s * p.y, s * p.x + c * p.y, 0.0) / max(1.0 - arka * 0.10, 0.5);
		float n = darbe(vec3(q.xy * 0.29, z * 0.085 - an * 0.78) + tohum);
		float kor = 1.0 - smoothstep(0.45, 0.90, length(p));                                // yuvarlak kor hep okunur
		float sinir = 1.04 + (n - 0.55) * (0.05 + 0.62 * smoothstep(0.0, 1.7, z));        // ön yarı tam yuvarlak, arka dillenir
		float dil = smoothstep(0.0, 0.06, sinir - kabuk);
		dil *= smoothstep(0.0, 0.14, n - 0.16 + 0.30 * smoothstep(0.7, -0.2, z) - smoothstep(0.3, 3.7, z) * 0.74);             // kuyruk darbelere ayrılıp incelir
		float isi = 0.36 + kor * 0.66 + (n - 0.5) * 0.92 - smoothstep(0.3, 3.4, z) * 0.42 - smoothstep(0.62, 1.05, kabuk) * 0.34;
		return vec2(max(kor * 3.0, dil * mix(0.16 + 0.42 * n, 0.9, smoothstep(0.4, 1.3, z))), isi + kor * 0.35);      // kabuk ince: parlak öz içinden vurur
	}
	float e = 1.0 - 0.62 * exp(-an * 10.0), y = max(p.y, 0.0), r = length(p.xz);
	float a = an * 0.9 + y * 0.16, c = cos(a), s = sin(a);
	vec3 q = vec3(c * p.x - s * p.z, 0.0, s * p.x + c * p.z);
	float n = darbe(vec3(q.x * 0.25, y * 0.042 - an * 0.40, q.z * 0.25) + tohum);
	float H = (1.1 + 2.1 * e) * (0.14 + 1.45 * n) * (1.0 + 0.45 * an) * (0.72 + 0.28 * smoothstep(0.0, 0.8, r));
	float u = y / H;
	float uu = clamp(u, 0.0, 1.0);
	float W = (0.60 + 1.45 * e) * (0.45 + 1.05 * sin(3.1416 * pow(uu, 0.62) * 0.92 + 0.12)) * (0.30 + 1.10 * n) * (1.0 - uu * uu * 0.55);   // dip dar, karın şişkin, tepe diller
	if (u > 1.0) W = 0.0;
	float g = smoothstep(0.0, 0.10, W - r);
	float yen = smoothstep(0.05, 0.50, an);
	g *= smoothstep(0.0, 0.12, n + 0.12 - yen * (1.20 - 0.22 * min(u, 1.0)));                  // darbeler aralanarak erir, dipten başlar
	float hr = 0.5 + 2.7 * (1.0 - exp(-an * 7.0));
	float hal = (1.0 - smoothstep(0.0, 0.55, abs(r - hr) + y * 1.5)) * (1.0 - smoothstep(0.05, 0.40, an)) * smoothstep(0.25, 0.6, n);
	float isi = 0.20 + 0.95 * exp(-an * 13.0) + (n - 0.5) * 1.05 + (1.0 - smoothstep(0.0, 1.2, r)) * 0.28 - u * 0.46 - an * 0.45;
	return vec2(max(g * (0.6 + 0.5 * n), hal), isi);
}

vec3 boya(float T) {
	float k = T * 5.0, kf = fract(k);
	T = mix(T, (floor(k) + smoothstep(0.25, 0.75, kf)) / 5.0, 0.70);      // el boyaması gibi ton basamağı, geçişi yumuşak
        // yumuşak, doygun geçiş; en soğuk yer koyu kızıl, siyah / mor yok
	vec3 c = mix(vec3(0.45, 0.010, 0.050), vec3(1.40, 0.075, 0.028), smoothstep(-0.05, 0.26, T));
	c = mix(c, vec3(2.1, 0.40, 0.012), smoothstep(0.22, 0.48, T));
	c = mix(c, vec3(3.0, 1.20, 0.06), smoothstep(0.46, 0.74, T));
	return mix(c, vec3(6.0, 4.7, 1.9), smoothstep(0.76, 1.12, T));
}

void fragment() {
	mat4 ters = inverse(MODEL_MATRIX);
	vec3 goz = (ters * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz;
	vec3 yer = (ters * INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 yon = normalize(yer - goz);
	vec3 t0 = (kmin - goz) / yon, t1 = (kmax - goz) / yon;
	vec3 a = min(t0, t1), b = max(t0, t1);
	float g = max(max(max(a.x, a.y), a.z), 0.0), c = min(min(b.x, b.y), b.z);
	vec4 dp = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(derin, SCREEN_UV).r, 1.0);
	float sahne = length((ters * INV_VIEW_MATRIX * vec4(dp.xyz / dp.w, 1.0)).xyz - goz);
	float son = min(c, sahne);
	if (son <= g) discard;
	float dt = (c - g) / float(adim);
	float t = g + dt * fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
	vec3 renk = vec3(0.0); float gec = 1.0;
	for (int i = 0; i < adim; i++) {
		if (t > son || gec < 0.02) break;
		vec2 o = ates(goz + yon * t);
		if (o.x > 0.002) {
			float al = 1.0 - exp(-o.x * 13.0 * dt * smoothstep(0.0, 0.3, sahne - t));
			renk += gec * al * boya(o.y);
			gec *= 1.0 - al;
		}
		t += dt;
	}
	float A = 1.0 - gec;
	if (A < 0.004) discard;
	ALBEDO = renk;                    // önceden çarpılmış; ışıyan kenar arkasını tam örtmez
	ALPHA = A * 0.92;
}
