// Dünya yüksekliği: makro harita (32 m) + deterministik ayrıntı gürültüsü + yüksek çözünürlüklü yamalar.
// Game.terrain_height (game.gd) ile BİREBİR aynı formül; değiştirirsen ikisini birlikte değiştir.
uniform sampler2D heightmap : filter_nearest, repeat_disable;     // makro yükseklik (RF)
uniform sampler2D biome_map : filter_nearest, repeat_disable;     // R biyom, G kaba yol, B ıslak, A ayrıntı genliği
uniform sampler2D shape_map : filter_nearest, repeat_disable;     // R sırt, G mesa, B kum tepesi, A kaya çıkıntısı
uniform vec4 world_rect;            // x0, z0 (min z), genişlik, derinlik (m)
uniform vec2 macro_size;            // piksel: W, H
uniform float macro_res = 32.0;
uniform float detail_max = 26.0;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
// DirectX 11: gölgelendirici başına 16 doku yuvası var (sonları motorun gölge / gökyüzü dokuları): yamalar alt alta tek dokuda,
// patch_info.z = yamanın ilk satırı (Game.setup_height_material)
uniform sampler2D patch_atlas : filter_nearest, repeat_disable;
#else
uniform sampler2D patch0 : filter_nearest, repeat_disable;
uniform sampler2D patch1 : filter_nearest, repeat_disable;
uniform sampler2D patch2 : filter_nearest, repeat_disable;
uniform sampler2D patch3 : filter_nearest, repeat_disable;   // Hōzuki-jō göl yatağı (Game._hozuki_patch)
#endif
// planlı köylerin arazisi (Game._koy_arazi): hepsi aynı boy, tek dizi
uniform sampler2DArray koy_h : filter_nearest, repeat_disable;
uniform vec4 koy_rect[16];   // x0, z0, boyut (0 = yok), kenar geçişi
uniform sampler2DArray koy_kiyi_m : filter_linear, repeat_disable;   // köy suyunun kıyı haritası (1 = su çizgisi, 0 = çayır): plan/arazi.py kiyi_yaz
uniform vec4 patch_rect[8];         // x0, z0 (min z), boyut (m), kenar geçişi (m); boyut 0 = yok
uniform vec3 patch_info[8];         // n (piksel), çözünürlük, atlas satırı

// bütün tasarlanmış bölgeler (scripts/world/manzara.gd): yükseklik + zemin maskesi (orman, toprak, tarla, ot)
uniform sampler2DArray man_h : filter_nearest, repeat_disable;
uniform sampler2DArray man_m : filter_linear, repeat_disable;
uniform vec4 man_rect[8];   // x0, z0, boyut, çözünürlük (m); boyut 0 = yok

// ülkelerin yol boyu kareleri (scripts/world/parsel.gd): düzenli ızgara, sıra par_ix dokusundan
uniform sampler2DArray par_h : filter_nearest, repeat_disable;
uniform sampler2DArray par_m : filter_linear, repeat_disable;
uniform sampler2D par_ix : filter_nearest, repeat_disable;
uniform vec4 par_g = vec4(0.0);   // x0, z0, kare boyu (0 = yok), çözünürlük

int par_i(vec2 xz) {
	if (par_g.z <= 0.0) return -1;
	ivec2 c = ivec2(floor((xz - par_g.xy) / par_g.z));
	ivec2 s = textureSize(par_ix, 0);
	if (c.x < 0 || c.y < 0 || c.x >= s.x || c.y >= s.y) return -1;
	return int(texelFetch(par_ix, c, 0).r * 255.0 + 0.5) - 1;
}

vec2 par_l(vec2 xz) { return mod(xz - par_g.xy, vec2(par_g.z)); }

float par_height(int k, vec2 xz) {
	vec2 f = par_l(xz) / par_g.w;
	vec2 i = floor(f);
	vec2 t = f - i;
	ivec2 a = clamp(ivec2(i), ivec2(0), textureSize(par_h, 0).xy - 2);
	return mix(mix(texelFetch(par_h, ivec3(a, k), 0).r, texelFetch(par_h, ivec3(a + ivec2(1, 0), k), 0).r, t.x),
		mix(texelFetch(par_h, ivec3(a + ivec2(0, 1), k), 0).r, texelFetch(par_h, ivec3(a + ivec2(1, 1), k), 0).r, t.x), t.y);
}

int man_i(vec2 xz) {
	for (int i = 0; i < 8; i++) {
		vec4 r = man_rect[i];
		if (r.z <= 0.0) break;
		vec2 l = xz - r.xy;
		if (l.x >= 0.0 && l.y >= 0.0 && l.x <= r.z && l.y <= r.z) return i;
	}
	int k = par_i(xz);
	if (k < 0) return -1;
	vec2 f = par_l(xz) / par_g.w;   // köy alanı (maskenin mavi kanalı): kare sayılmaz
	return texelFetch(par_m, ivec3(ivec2(f + 0.5), k), 0).b > 0.8 ? -1 : 100 + k;
}

float man_height(vec2 xz, float h) {
	int k = man_i(xz);
	if (k < 0 || k >= 100) return h;
	vec4 r = man_rect[k];
	vec2 l = xz - r.xy;
	vec2 f = l / r.w - 0.5;
	vec2 i = floor(f);
	vec2 t2 = clamp(f - i, 0.0, 1.0);
	ivec2 a = clamp(ivec2(i), ivec2(0), ivec2(int(r.z / r.w) - 2));
	float v = mix(mix(texelFetch(man_h, ivec3(a, k), 0).r, texelFetch(man_h, ivec3(a + ivec2(1, 0), k), 0).r, t2.x),
		mix(texelFetch(man_h, ivec3(a + ivec2(0, 1), k), 0).r, texelFetch(man_h, ivec3(a + ivec2(1, 1), k), 0).r, t2.x), t2.y);
	float w = clamp(min(min(l.x, l.y), min(r.z - l.x, r.z - l.y)) / 0.5, 0.0, 1.0);
	return mix(h, v, w * w * (3.0 - 2.0 * w));
}

vec4 man_mask(int k, vec2 xz) {
	if (k >= 100) return texture(par_m, vec3((par_l(xz) / par_g.w + 0.5) / float(textureSize(par_m, 0).x), float(k - 100))) * vec4(1.0, 1.0, 0.0, 1.0);
	float yt = 0.5 / float(textureSize(man_m, 0).x);   // kenarda karşı kıyının pikseline karışmasın (yol sınırda inceliyordu)
	return texture(man_m, vec3(clamp((xz - man_rect[k].xy) / man_rect[k].z, vec2(yt), vec2(1.0 - yt)), float(k)));
}

// su kıyısı payı (1 = su çizgisi, 0 = çayır): maskenin mavi kanalının 0..0.4 aralığı. Üst değerler köy alanı / tarla: dört pikselden ayrı okunur
float man_kiyi(int k, vec2 xz) {
	bool kr = k >= 100;
	vec2 f = kr ? par_l(xz) / par_g.w : (xz - man_rect[k].xy) / man_rect[k].w - 0.5;
	vec2 i = floor(f);
	vec2 t = f - i;
	int kt = kr ? k - 100 : k;
	ivec2 son = (kr ? textureSize(par_m, 0).xy : textureSize(man_m, 0).xy) - 1;
	float r = 0.0;
	for (int j = 0; j < 4; j++) {
		ivec2 d = ivec2(j & 1, j >> 1);
		ivec2 p = clamp(ivec2(i) + d, ivec2(0), son);
		float b = kr ? texelFetch(par_m, ivec3(p, kt), 0).b : texelFetch(man_m, ivec3(p, kt), 0).b;
		r += (b > 0.45 ? 0.0 : b * 2.5) * (d.x == 1 ? t.x : 1.0 - t.x) * (d.y == 1 ? t.y : 1.0 - t.y);
	}
	return r;
}

uint wh_hash(ivec2 p, uint seed) {
	uint h = uint(p.x) * 374761393u + uint(p.y) * 668265263u + seed * 2246822519u;
	h = (h ^ (h >> 13u)) * 1274126177u;
	return h ^ (h >> 16u);
}
float wh_lat(ivec2 p, uint seed) { return float(wh_hash(p, seed) & 16777215u) / 16777215.0; }
float wh_vn(vec2 p, uint seed) {
	vec2 i = floor(p);
	vec2 f = p - i;
	vec2 u = f * f * (3.0 - 2.0 * f);
	ivec2 ii = ivec2(i);
	float a = mix(wh_lat(ii, seed), wh_lat(ii + ivec2(1, 0), seed), u.x);
	float b = mix(wh_lat(ii + ivec2(0, 1), seed), wh_lat(ii + ivec2(1, 1), seed), u.x);
	return mix(a, b, u.y);
}

// texel merkezli elle bilinear (CPU ile aynı)
vec4 wh_bilin(sampler2D t, vec2 xz) {
	vec2 f = vec2((xz.x - world_rect.x) / macro_res - 0.5, (xz.y - world_rect.y) / macro_res - 0.5);
	vec2 i = floor(f);
	vec2 t2 = clamp(f - i, 0.0, 1.0);
	ivec2 a = clamp(ivec2(i), ivec2(0), ivec2(macro_size) - 2);
	vec4 v00 = texelFetch(t, a, 0);
	vec4 v10 = texelFetch(t, a + ivec2(1, 0), 0);
	vec4 v01 = texelFetch(t, a + ivec2(0, 1), 0);
	vec4 v11 = texelFetch(t, a + ivec2(1, 1), 0);
	return mix(mix(v00, v10, t2.x), mix(v01, v11, t2.x), t2.y);
}

float wh_terrace(float h, float step_h, float edge) {
	float k = h / step_h;
	float f = clamp((k - floor(k) - edge) / (1.0 - edge), 0.0, 1.0);
	f = f * f * (3.0 - 2.0 * f);
	return (floor(k) + f) * step_h;
}

float wh_patch(sampler2D t, vec4 r, vec3 info, vec2 xz, float h) {
	if (r.z <= 0.0) return h;
	vec2 l = xz - r.xy;
	if (l.x < 0.0 || l.y < 0.0 || l.x > r.z || l.y > r.z) return h;
	vec2 f = l / info.y - 0.5;
	vec2 i = floor(f);
	vec2 t2 = clamp(f - i, 0.0, 1.0);
	ivec2 a = clamp(ivec2(i), ivec2(0), ivec2(int(info.x) - 2));
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	a.y += int(info.z);
#endif
	float v = mix(mix(texelFetch(t, a, 0).r, texelFetch(t, a + ivec2(1, 0), 0).r, t2.x),
		mix(texelFetch(t, a + ivec2(0, 1), 0).r, texelFetch(t, a + ivec2(1, 1), 0).r, t2.x), t2.y);
	float e = min(min(l.x, l.y), min(r.z - l.x, r.z - l.y));
	float w = clamp(e / r.w, 0.0, 1.0);
	w = w * w * (3.0 - 2.0 * w);
	return mix(h, v, w);
}

float koy_height(vec2 xz, float h) {
	for (int k = 0; k < 16; k++) {
		vec4 r = koy_rect[k];
		if (r.z <= 0.0) return h;
		vec2 l = xz - r.xy;
		if (l.x < 0.0 || l.y < 0.0 || l.x > r.z || l.y > r.z) continue;
		int n = textureSize(koy_h, 0).x;
		vec2 f = l / (r.z / float(n)) - 0.5;
		vec2 i = floor(f);
		vec2 t = clamp(f - i, 0.0, 1.0);
		ivec2 a = clamp(ivec2(i), ivec2(0), ivec2(n - 2));
		float v = mix(mix(texelFetch(koy_h, ivec3(a, k), 0).r, texelFetch(koy_h, ivec3(a + ivec2(1, 0), k), 0).r, t.x),
			mix(texelFetch(koy_h, ivec3(a + ivec2(0, 1), k), 0).r, texelFetch(koy_h, ivec3(a + ivec2(1, 1), k), 0).r, t.x), t.y);
		float w = clamp(min(min(l.x, l.y), min(r.z - l.x, r.z - l.y)) / r.w, 0.0, 1.0);
		return mix(h, v, w * w * (3.0 - 2.0 * w));
	}
	return h;
}

// planlı köyün göl / dere kıyısı (harita parsellerindeki man_kiyi ile aynı anlam): köyün içi parsel dışında kaldığı için ayrı harita
float koy_kiyi(vec2 xz) {
	for (int k = 0; k < 16; k++) {
		vec4 r = koy_rect[k];
		if (r.z <= 0.0) return 0.0;
		vec2 l = xz - r.xy;
		if (l.x < 0.0 || l.y < 0.0 || l.x > r.z || l.y > r.z) continue;
		return texture(koy_kiyi_m, vec3(l / r.z, float(k))).r;
	}
	return 0.0;
}

float world_height(vec2 xz) {
	int pk = par_i(xz);
	float h = pk >= 0 ? par_height(pk, xz) : wh_bilin(heightmap, xz).r;
	float amp = pk >= 0 ? 0.0 : wh_bilin(biome_map, xz).a;
	if (amp > 0.002) {
		vec4 shp = wh_bilin(shape_map, xz);
		vec2 p = xz;
		float f = wh_vn(p / 300.0, 1u) * 0.5 + wh_vn(p / 150.0, 2u) * 0.3 + wh_vn(p / 70.0, 3u) * 0.2;
		float r1 = 1.0 - abs(wh_vn(p / 520.0, 4u) * 2.0 - 1.0);
		float r2 = 1.0 - abs(wh_vn(p / 230.0, 5u) * 2.0 - 1.0);
		float fine = wh_vn(p / 24.0, 6u);
		float d = (f - 0.5) + shp.r * ((r1 * r1 * 0.7 + r2 * r2 * 0.3) - 0.45) * 1.6 + (fine - 0.5) * 0.08;
		h += d * amp * detail_max;
		float gate = clamp(amp * 5.0, 0.0, 1.0);
		float mesa = shp.g * gate;
		if (mesa > 0.004) h = mix(h, wh_terrace(h + 6.0, 22.0, 0.8), mesa);
		float outc = shp.a * gate;
		if (outc > 0.004) h = mix(h, wh_terrace(h, 14.0, 0.75) + 10.0, outc);
		float dune = shp.b * gate;
		if (dune > 0.004) h += dune * pow(abs(sin((p.x * 0.9 - p.y * 0.4) / 38.0 + wh_vn(p / 300.0, 7u) * 6.0)), 1.5) * 12.0;
	}
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	int pn = 8 + min(int(macro_size.x), 0);   // sayısı derlemede bilinmeyen döngü: derleyici 8 kopya açmaz
	for (int k = 0; k < pn; k++) {
		h = wh_patch(patch_atlas, patch_rect[k], patch_info[k], xz, h);
	}
#else
	h = wh_patch(patch0, patch_rect[0], patch_info[0], xz, h);
	h = wh_patch(patch1, patch_rect[1], patch_info[1], xz, h);
	h = wh_patch(patch2, patch_rect[2], patch_info[2], xz, h);
	h = wh_patch(patch3, patch_rect[3], patch_info[3], xz, h);
#endif
	h = koy_height(xz, h);
	return man_height(xz, h);
}
