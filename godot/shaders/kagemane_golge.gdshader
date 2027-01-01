shader_type spatial;
render_mode unshaded, cull_front, depth_test_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Kagemane no Jutsu lekesi (kaynak: refs/kagemane/kaynak.txt, önizleme: plan/blender/klan_onizleme/kagemane.py): yere yapışık, opak siyah,
// kenarı bıçak gibi; parıltı, duman, kabartma yok. Leke kemiklerin yerdeki izi: ucu daralan kapsüllerin yumuşak birleşmeli uzaklık alanı.
// Kutu yalnız kapsayıcıdır: her pikselin altındaki yüzey derinlikten bulunur, bu yüzden çatıya, merdivene, yamaca kendiliğinden oturur.
const int N = 72;
uniform sampler2D derin : hint_depth_texture, filter_nearest;
uniform vec3 orta;             // dünya konumu; dizilerdeki her nokta buna göre
uniform vec4 a[72];            // xyz + yarıçap
uniform vec4 b[72];
uniform ivec3 say = ivec3(0);  // kullanıcı, dil, hedef kapsülleri (bu sırayla)
uniform vec4 dolma = vec4(0.0);   // xz temas noktası, z = dolan yarıçap, w = 1: tamamı
uniform vec4 bacak_a[8];
uniform vec4 bacak_b[8];
uniform int bacak = 0;
uniform vec3 renk : source_color = vec3(0.078, 0.078, 0.133);
uniform float firca = 0.0;     // dilin ardında kalan soluk mor kuru fırça katmanının eni (m); kilitte içeri çekilir
uniform float gece = 0.0;      // 1: gece. Siyah leke karanlık zeminde seçilmiyordu (2026-12-24): kenarının içine ince, soluk mor-mavi ay ışığı çizgisi

float fg(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	vec4 h = fract(sin(vec4(dot(i, vec2(12.7, 31.1)), dot(i + vec2(1.0, 0.0), vec2(12.7, 31.1)), dot(i + vec2(0.0, 1.0), vec2(12.7, 31.1)), dot(i + vec2(1.0), vec2(12.7, 31.1)))) * 437.5);
	return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y);
}

vec2 kapsul(vec3 p, vec4 A, vec4 B) {   // uzaklık, zemin yüksekliği
	vec2 v = B.xz - A.xz;
	float u = clamp(dot(p.xz - A.xz, v) / max(dot(v, v), 1e-6), 0.0, 1.0);
	return vec2(length(p.xz - A.xz - v * u) - mix(A.w, B.w, u), mix(A.y, B.y, u));
}

float kat(float d, float q, float k) {
	float h = clamp(0.5 + 0.5 * (d - q) / k, 0.0, 1.0);
	return mix(d, q, h) - k * h * (1.0 - h);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	vec4 g = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(derin, SCREEN_UV).r, 1.0);
	vec3 p = mat3(INV_VIEW_MATRIX) * (g.xyz / g.w) + (CAMERA_POSITION_WORLD - orta);
	float d = 9.0;
	float en = 9.0;
	float y = 0.0;
	float pay = 0.18;
	int i = 0;
	for (; i < say.x; i++) {
		vec2 q = kapsul(p, a[i], b[i]);
		d = kat(d, q.x, 0.13);
		if (q.x < en) { en = q.x; y = q.y; }
	}
	float dl = 9.0;
	for (; i < say.x + say.y; i++) {
		vec2 q = kapsul(p, a[i], b[i]);
		dl = min(dl, q.x);
		if (q.x < en) { en = q.x; y = q.y; pay = 0.4; }
	}
	d = kat(d, dl, 0.12);   // dil göle bir kez kaynaşır
	float dolu = 1.0;
	if (say.z > 0) {
		float h = 9.0;
		for (; i < say.x + say.y + say.z; i++) {
			vec2 q = kapsul(p, a[i], b[i]);
			h = kat(h, q.x, 0.13);
			if (q.x < en) { en = q.x; y = q.y; pay = 0.18; }
		}
		if (h < d) {
			float o = clamp((dolma.z + 0.45 - length(p.xz - dolma.xy)) / 0.45, 0.0, 1.0);
			dolu = d > 0.0 ? max(o * o * (3.0 - 2.0 * o), dolma.w) : 1.0;
		}
		d = kat(d, h, 0.1);
	}
	float yk = p.y - y;
	{ hd_k *= (hd_ken((pay) - (yk))); hd_k *= (hd_ken((yk) - (-0.6))); }
	for (int k = 0; k < bacak; k++) {   // gölgenin üstünde duran bacak ve ayak boyanmaz
		vec3 v = bacak_b[k].xyz - bacak_a[k].xyz;
		float u = clamp(dot(p - bacak_a[k].xyz, v) / max(dot(v, v), 1e-6), 0.0, 1.0);
		if (yk > 0.03 && length(p - bacak_a[k].xyz - v * u) < bacak_a[k].w) {
			discard;
		}
	}
	float kenar = max(fwidth(d), 0.002);
	ALBEDO = mix(renk, vec3(0.13, 0.13, 0.27), gece * smoothstep(-0.085 - kenar, -0.04, d));
	float ana = (1.0 - smoothstep(-kenar, kenar, d)) * dolu;
	float fr = 0.0;
	if (firca > 0.003) {   // kuru fırça: seyrek, kenarı kopuk
		float ku = fg(p.xz * 9.0) * 0.55 + fg(p.xz * 31.0) * 0.45;
		fr = smoothstep(firca, firca * 0.55, dl + (ku - 0.5) * firca * 1.4) * smoothstep(0.38, 0.52, ku) * 0.72;
	}
	ALBEDO = mix(vec3(0.26, 0.235, 0.36), ALBEDO, ana);
	ALPHA = max(ana, fr);
	if (hd_k < 0.01) { discard; }
	ALPHA *= hd_k;
}
