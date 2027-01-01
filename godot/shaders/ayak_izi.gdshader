shader_type spatial;
// Ayak izi (ground_marks.gd): zeminin rengiyle ÇARPILIR (blend_mul): gece / gölge / köy ışığı zeminden gelir, iz yalnız çukurun gölgesini ve
// kenarın ışığını ekler. Çukur gerçek derinlikte görünür: bakış ışını yükseklik haritasında yürütülür (eğik bakınca karşı duvar görünür),
// güneşe doğru ikinci yürüyüş çukurun kendi gölgesini verir. Harita: plan/iz_atlas.py
render_mode blend_mul, unshaded, depth_draw_never, shadows_disabled, fog_disabled, cull_back;

uniform sampler2D harita : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 gunes = vec3(0.35, 0.8, 0.45);   // güneşe / aya doğru (dünya)
uniform float ortam = 0.5;                    // gökten gelen ışık payı (kapalı hava ve gece 1'e yakın)
uniform float simdi = 0.0;                    // sn, 1024'te döner

varying flat vec4 iz;      // hücre (+8 = sağ ayak, +16 = karlı zemin), derinlik m, doğuş, ömür
varying vec3 goz;          // göz yönü (izin yerel ekseni, m)
varying vec3 isik;
varying float olcek;

const vec2 BOY = vec2(0.42, 0.84);

void vertex() {
	iz = INSTANCE_CUSTOM;
	mat3 m = mat3(MODEL_MATRIX);
	olcek = length(m[0]);
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	goz = transpose(m) * (CAMERA_POSITION_WORLD - w) / olcek;
	isik = transpose(m) * gunes / olcek;
	float yas = mod(simdi - iz.z + 1024.0, 1024.0);
	if (iz.w <= 0.0 || yas > iz.w) VERTEX = vec3(0.0);   // sönmüş iz: ekrana hiç gelmez
	POSITION = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(VERTEX, 1.0));
	POSITION.z += 0.00035 * POSITION.w;   // zemin üçgenleriyle titreşmesin (ters derinlik: + = öne)
}

float yuk(vec2 uv, int k) {   // -1 = tam derin, 0 = zemin, + = kabartı
	vec2 q = clamp(uv, vec2(0.004), vec2(0.996));
	vec2 a = (vec2(float(k & 3), float(k >> 2)) + q * vec2(1.0, 1.0)) * vec2(0.25, 0.5);
	return textureLod(harita, a, 0.0).r * 2.0 - 1.0;
}

void fragment() {
	int k = int(iz.x + 0.5);
	bool karda = k >= 16;   // pati ve toynak her zeminde aynı biçim; çukurun rengi basılan zeminden
	k &= 15;
	bool sag = k >= 8;
	k &= 7;
	float yas = mod(simdi - iz.z + 1024.0, 1024.0);
	float guc = 1.0 - smoothstep(0.55, 1.0, yas / max(iz.w, 0.01));   // zamanla dolar: önce sığlaşır, sonra silinir
	float der = iz.y / olcek * mix(0.35, 1.0, guc);
	vec2 uv = UV;
	vec3 g = normalize(goz), l = normalize(isik);
	if (sag) { uv.x = 1.0 - uv.x; g.x = -g.x; l.x = -l.x; }
	vec2 ip = (vec2(float(k & 3), float(k >> 2)) + clamp(uv, vec2(0.004), vec2(0.996))) * vec2(0.25, 0.5);
	vec3 ham = textureGrad(harita, ip, dFdx(UV) * vec2(0.25, 0.5), dFdy(UV) * vec2(0.25, 0.5)).rgb;
	vec3 renk = vec3(1.0);
	float al = ham.b * guc;
	if (k == 3) {   // çimen: çukur yok, yatmış ot (koyu dip + parlayan yaprak sırtı)
		float t = ham.r * 2.0 - 1.0;
		renk = mix(vec3(1.0), t < 0.0 ? vec3(0.62, 0.66, 0.5) : vec3(1.22, 1.2, 1.05), clamp(abs(t) * 1.3, 0.0, 1.0));
	} else {
		// 1) göz ışını: yüzeyden aşağı, çukurun duvarına / tabanına değene kadar
		vec2 kay = -g.xz / max(g.y, 0.16) * der / BOY;
		float s = 0.0, onc = 0.0, h1 = 0.0;
		vec2 p = uv;
		for (int i = 0; i < 14; i++) {
			s = float(i) / 14.0;
			p = uv + kay * s;
			h1 = min(yuk(p, k), 0.0);
			if (-s <= h1) break;
			onc = s;
		}
		for (int i = 0; i < 4; i++) {
			float o = (s + onc) * 0.5;
			if (-o <= min(yuk(uv + kay * o, k), 0.0)) s = o; else onc = o;
		}
		p = uv + kay * s;
		float h = yuk(p, k);
		// 2) yüzey eğimi (m/m)
		vec2 e = vec2(0.0036) / BOY;
		float dx = (yuk(p + vec2(e.x, 0.0), k) - yuk(p - vec2(e.x, 0.0), k)) * der / 0.0072;
		float dz = (yuk(p + vec2(0.0, e.y), k) - yuk(p - vec2(0.0, e.y), k)) * der / 0.0072;
		vec3 n = normalize(vec3(-dx, 1.0, -dz));
		// 3) çukurun kendi gölgesi
		float golge = 1.0;
		vec2 yol = l.xz / max(l.y, 0.18) * der / BOY;
		for (int i = 1; i <= 8; i++) {
			float t = float(i) / 8.0 * 1.3;
			float ust = yuk(p + yol * t, k) - (h + t);
			golge = min(golge, 1.0 - smoothstep(0.0, 0.16, ust));
		}
		float duz = max(l.y, 0.12);
		float vur = clamp(max(dot(n, l), 0.0) / duz, 0.0, 1.55) * golge;
		// çukurun dibi gökyüzünün azını görür: derinleştikçe koyulaşır, basamak basamak (oyunun boyama dili)
		float dip = clamp(-h, 0.0, 1.0);
		float koyu = karda ? 0.62 : (k == 2 ? 0.5 : 0.46);
		float kapali = 1.0 - koyu * (smoothstep(0.12, 0.3, dip) * 0.55 + smoothstep(0.55, 0.72, dip) * 0.45);
		float m = ortam * kapali * (0.62 + 0.38 * n.y) + (1.0 - ortam) * vur * mix(1.0, kapali, 0.75);
		vec3 ton = karda ? vec3(0.42, 0.58, 0.86) : (k == 2 ? vec3(0.26, 0.21, 0.17) : vec3(0.46, 0.36, 0.30));   // gölgenin rengi: karda mavi, kumda sıcak kahve
		renk = m < 1.0 ? mix(ton, vec3(1.0), smoothstep(0.0, 1.0, m)) : vec3(1.0 + (m - 1.0) * 0.8);
		if (k == 2) renk *= mix(1.0, 0.74, smoothstep(0.1, 0.6, -h));   // çamur: ezilen yer ıslak ve koyu
	}
	ALBEDO = mix(vec3(1.0), renk, clamp(al, 0.0, 1.0));
}
