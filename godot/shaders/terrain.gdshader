// Clipmap arazi: yükseklik GPU'da makro harita + ayrıntı gürültüsünden hesaplanır (world_height.gdshaderinc).
// Anime/boyalı yüzeyler: çimen lekeleri, katmanlı kaya, kum dalgası, yol (oyuncu çevresindeki yerel yol dokusundan).
shader_type spatial;
render_mode cull_back, diffuse_toon, specular_disabled;

#include "res://shaders/world_height.gdshaderinc"

global uniform float g_shade;   // güneş gölgesinin koyuluğu: gündüz < 1 (gölge tabanı kısılır), akşam / gece 1
uniform sampler2D albedo_map : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D road_tex : filter_linear, repeat_disable;   // oyuncu çevresindeki yollar (R) - RoadMap düğümü çizer
uniform vec4 road_rect;                                         // x0, z0, boyut, -
uniform vec4 villages[16];                                      // x, z, yarıçap, zemin biyomu
uniform int village_count = 0;
uniform vec4 hokage_rock = vec4(0.0);   // x0, x1, yüz hattı (dünya z), tepe yüksekliği: altın-toprak kaya dağı
uniform float level_eps = 0.0;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
// DirectX 11 doku yuvası sınırı: sekiz gri zemin dokusu iki dokunun kanallarında (Terrain._ground_pack)
uniform sampler2D tex_pack0 : filter_linear_mipmap_anisotropic, repeat_enable;   // parke, iri taş, kaya, kum
uniform sampler2D tex_pack1 : filter_linear_mipmap_anisotropic, repeat_enable;   // orman, toprak, çimen, kar
#define TEX_COBBLE(p) texture(tex_pack0, p).r
#define TEX_STONE(p) texture(tex_pack0, p).g
#define TEX_ROCK(p) texture(tex_pack0, p).b
#define TEX_SAND(p) texture(tex_pack0, p).a
#define TEX_FOREST(p) texture(tex_pack1, p).r
#define TEX_DIRT(p) texture(tex_pack1, p).g
#define TEX_GRASS(p) texture(tex_pack1, p).b
#define TEX_SNOW(p) texture(tex_pack1, p).a
#define TEX_DIRT_G(p, dx, dy) textureGrad(tex_pack1, p, dx, dy).g
#else
uniform sampler2D tex_cobble : filter_linear_mipmap_anisotropic, repeat_enable;   // köy döşemesi (parke taşı)
uniform sampler2D tex_stone : filter_linear_mipmap_anisotropic, repeat_enable;    // cadde iri taş
uniform sampler2D tex_rock : filter_linear_mipmap_anisotropic, repeat_enable;     // yarlar / kayalıklar
uniform sampler2D tex_sand : filter_linear_mipmap_anisotropic, repeat_enable;     // çöl, kumsal
uniform sampler2D tex_forest : filter_linear_mipmap_anisotropic, repeat_enable;   // orman zemini
uniform sampler2D tex_dirt : filter_linear_mipmap_anisotropic, repeat_enable;     // köy dışı toprak yollar
uniform sampler2D tex_grass : filter_linear_mipmap_anisotropic, repeat_enable;    // çimenli zemin
uniform sampler2D tex_snow : filter_linear_mipmap_anisotropic, repeat_enable;     // kar: rüzgârla dalgalanmış kar yüzeyi
#define TEX_COBBLE(p) texture(tex_cobble, p).r
#define TEX_STONE(p) texture(tex_stone, p).r
#define TEX_ROCK(p) texture(tex_rock, p).r
#define TEX_SAND(p) texture(tex_sand, p).r
#define TEX_FOREST(p) texture(tex_forest, p).r
#define TEX_DIRT(p) texture(tex_dirt, p).r
#define TEX_GRASS(p) texture(tex_grass, p).r
#define TEX_SNOW(p) texture(tex_snow, p).r
#define TEX_DIRT_G(p, dx, dy) textureGrad(tex_dirt, p, dx, dy).r
#endif
uniform float texel = 4.0;
// YENİ DÜNYA (2026-12-16): Blender biyom dokuları (boyalı 2-3 ton, kir + leke). Yakında ayrıntı rengi; makro ton (biyom
// rengi, ölçek) korunur: doku kendi ortalamasına bölünüp çarpılır. bl_on = 0: eski görünüş
uniform float bl_on = 1.0;
uniform sampler2DArray zem : source_color, filter_linear_mipmap_anisotropic, repeat_enable;   // boyalı zemin dokuları (terrain.gd ZEMIN sırası)
uniform sampler2D ulke_map : filter_nearest, repeat_disable;   // R: ülke sırası (plan/renk.py)
uniform vec4 zem_t[17];   // ülke başına katman: açık zemin, orman altı, yar, kıyı
uniform float zem_y[17];   // patika katmanı
uniform int normal_taps = 5;   // yumuşak normal örnek sayısı: yakın halkalar 5, uzak halkalar 1 (aralık >= 16 m, fark görünmez; köşe başına 20 yükseklik hesabı GPU'yu yiyordu)
uniform float grass_tex_amt = 0.28;   // çimen zemin dokusunun gücü

varying vec3 wpos;
varying float slope;
varying float orman_k;   // orman zemini payı: yaprak aralarından düşen ışık lekeleri
varying vec3 wn;   // dünya normali (dik yarıklı kaya boyaması)
varying vec3 vbump;
global uniform float g_night;
global uniform float g_wet;      // ıslaklık (yağmur, sisli köy)
varying float v_islak;
varying float v_gol;      // su birikintisi
varying float kaya_k;   // yar payı: kaya gölgesi mavi değil, nötr
varying float vgrass;   // çimen zemini: gölge tonu gri-mor yerine mavi-yeşil   // toprak kabartması (görüş uzayı): ışıkta güneş yönüne göre açık / koyu

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float e = max(texel, 1.5);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	// DirectX 11: alttaki döngüyle aynı örnekler, world_height tek yerden çağrılır (derleyici her çağrıyı kopyalıyor)
	float h = 0.0;
	vec2 g = vec2(0.0);
	int cnt = normal_taps * 4 + 1;
	for (int j = 0; j < cnt; j++) {
		vec2 at = w.xz;
		int i = (j - 1) / 4;
		int k = (j - 1) - i * 4;
		if (j > 0) {
			vec2 o = (i == 0) ? vec2(0.0) : vec2((i == 1 || i == 2) ? e : -e, (i == 1 || i == 3) ? e : -e) * 0.75;
			float ee = (k == 0 || k == 2) ? e * 1.5 : -e * 1.5;
			at += o + (k < 2 ? vec2(ee, 0.0) : vec2(0.0, ee));
		}
		float v = world_height(at);
		if (j == 0) {
			h = v;
		} else {
			float dv = ((k == 0 || k == 2) ? v : -v);
			g += k < 2 ? vec2(dv, 0.0) : vec2(0.0, dv);
		}
	}
#else
	float h = world_height(w.xz);
	// yumuşak normal (kullanıcı: yol "köşeli köşeli"): yükseklik haritası iki doğrusal örneklendiği için tek ölçekli farkta
	// eğim her hücre sınırında sıçrıyor -> düz toprakta köşeli ışık yamaları. Çapraz komşularda ve iki ölçekte ortalama.
	vec2 g = vec2(0.0);
	for (int i = 0; i < normal_taps; i++) {
		vec2 o = (i == 0) ? vec2(0.0) : vec2((i == 1 || i == 2) ? e : -e, (i == 1 || i == 3) ? e : -e) * 0.75;
		float ee = e * 1.5;
		g.x += world_height(w.xz + o + vec2(ee, 0.0)) - world_height(w.xz + o - vec2(ee, 0.0));
		g.y += world_height(w.xz + o + vec2(0.0, ee)) - world_height(w.xz + o - vec2(0.0, ee));
	}
#endif
	g /= float(normal_taps);
	vec3 n = normalize(vec3(-g.x, 3.0 * e, -g.y));
	VERTEX.y = h - level_eps;
	NORMAL = n;
	wpos = vec3(w.x, h, w.z);
	slope = 1.0 - n.y;
	wn = n;
}

// sinüssüz hash (Hoskins): sin() büyük dünya koordinatlarında GPU'da hassasiyet kaybedip toprakta dikdörtgen ton blokları yapıyordu
#include "res://shaders/birikinti.gdshaderinc"
float hash(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float vnoise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), u.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), u.x), u.y);
}
float fbm(vec2 p) { float s = 0.0, a = 0.5; for (int i = 0; i < 4; i++) { s += vnoise(p) * a; p *= 2.07; a *= 0.5; } return s; }

// değer gürültüsü + türevi (x: değer, yz: eğim) — kabartma eğimi tek seferde (sonlu farkla 3 kez hesaplamak pahalıydı)
vec3 vnoise_d(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	vec2 du = 6.0 * f * (1.0 - f);
	float a = hash(i), b = hash(i + vec2(1, 0)), c = hash(i + vec2(0, 1)), d = hash(i + vec2(1, 1));
	float k = a - b - c + d;
	return vec3(a + (b - a) * u.x + (c - a) * u.y + k * u.x * u.y, du * vec2((b - a) + k * u.y, (c - a) + k * u.x));
}

// yuvarlak taşlar: hücre başına en fazla bir taş, hücreden taşmaz (tek hücre bakılır); kubbe yüksekliği (m) + eğim
vec3 pebbles(vec2 p, float cell, float dens, float rmin, float rmax) {
	vec2 c = floor(p / cell);
	if (hash(c + 3.7) > dens) return vec3(0.0);
	float r = mix(rmin, rmax, hash(c + 5.9));
	float sq = 1.0 + hash(c + 8.1) * 0.5;   // biraz yassı
	float m = r * sq / cell;
	vec2 o = mix(vec2(m), vec2(1.0 - m), vec2(hash(c), hash(c + 1.3)));
	vec2 d = (p / cell - c - o) * cell;
	d.x *= sq;
	float k = 1.0 - dot(d, d) / (r * r);
	if (k <= 0.0) return vec3(0.0);
	float hk = r * 0.55;
	float sk = sqrt(max(k, 0.03));
	return vec3(sqrt(k) * hk, hk * 0.5 / sk * (-2.0 / (r * r)) * vec2(d.x * sq, d.y));
}

// toprak yol kabartması (m) + eğim: yumrular + seyrek taş / çakıl tümsekleri (çatlak denendi: kıvrık solucan gibi duruyordu).
// fk / mk: ince / orta ayrıntı payı (uzakta piksel altına düşen ayrıntı söner: kıpırdama yok)
vec3 dirt_h(vec2 p, float fk, float mk) {
	vec3 n1 = vnoise_d(p * 0.7), n2 = vnoise_d(p * 2.3 + 5.1);
	vec3 h = vec3(n1.x - 0.5, n1.yz * 0.7) * 0.10 * mk + vec3(n2.x - 0.5, n2.yz * 2.3) * 0.04 * mk;
	h += pebbles(p, 0.9, 0.3, 0.07, 0.16) * 0.85 * mk;           // seyrek iri taş (7-16 cm yarıçap)
	h += pebbles(p + 17.0, 0.35, 0.45, 0.03, 0.07) * 0.85 * fk;   // çakıl
	return h;
}

// iki ölçekte okunur (tekrar deseni görünmesin)
vec3 zt(float l, vec2 p, vec2 dx, vec2 dy) {
	mat2 m = mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)) * 0.37;
	return mix(textureGrad(zem, vec3(p, l), dx, dy).rgb, textureGrad(zem, vec3(m * p + 0.31, l), m * dx, m * dy).rgb, 0.35);
}
vec3 zm(float l) { return max(textureLod(zem, vec3(0.5, 0.5, l), 12.0).rgb, vec3(0.04)); }

void fragment() {
	vgrass = 0.0;
	kaya_k = 0.0;
	orman_k = 0.0;
	vec2 uv = (wpos.xz - world_rect.xy) / world_rect.zw;
	vec3 base = texture(albedo_map, uv).rgb;
	vec4 bio = wh_bilin(biome_map, wpos.xz);
	ivec2 bc = clamp(ivec2((wpos.xz - world_rect.xy) / macro_res), ivec2(0), ivec2(macro_size) - 1);
	int b = int(texelFetch(biome_map, bc, 0).r * 255.0 + 0.5);
	// köy zemini: daire (makro harita 32 m, köy kenarı tırtıklı olmasın); ton kenara doğru ülke zeminine karışır
	float koy_k = 1.0;
	for (int i = 0; i < village_count; i++) {
		vec4 v = villages[i];
		float d = length(wpos.xz - v.xy);
		if (d > v.z * 1.15) continue;
		d += (fbm(wpos.xz * 0.018) - 0.5) * v.z * 0.22 + (vnoise(wpos.xz * 0.13) - 0.5) * 14.0;   // sınır cetvel gibi değil, dil dil (grass.gdshader ile aynı)
		if (d < v.z * 0.95) { b = int(v.w); koy_k = 1.0 - smoothstep(v.z * 0.62, v.z * 0.95, d); }
	}
	vec3 ulke_ton = base;   // ülkenin kendi zemin tonu: köy rengi kenarda buna karışır
	int mk_i = man_i(wpos.xz);
	vec4 mm = mk_i >= 0 ? man_mask(mk_i, wpos.xz) : vec4(0.0);
	int mb = b;   // karenin altındaki ülke zemini (kar, kum, kaya)
	bool kare = mk_i >= 100;
	if (mk_i >= 0) b = mm.r + (hash(floor(wpos.xz * 3.0)) - 0.5) * 0.25 > 0.45 ? 2 : 7;
	if (kare && (mb == 8 || mb == 3)) b = mb;   // kar ve çöl ülkesinde tasarlanmış kare de kar / kum kalır
	float n1 = fbm(wpos.xz * 0.08);
	float n2 = vnoise(wpos.xz * 0.9);
	float n3 = vnoise(wpos.xz * 4.0);
	float n4 = fbm(wpos.xz * 0.011);
	// ülkenin zemin takımı; sınır gürültüyle eğrilir: iki ülkenin zemini düz çizgi yerine iç içe yamalarla karışır
	vec2 uw = wpos.xz + (vec2(n4, fbm(wpos.xz * 0.011 + 40.0)) - 0.5) * 260.0 + (vec2(n1, n2) - 0.5) * 30.0;
	int zu = clamp(int(texture(ulke_map, (uw - world_rect.xy) / world_rect.zw).r * 255.0 + 0.5), 0, 16);
	if (mb == 3) zu = 2;
	vec4 zk = zem_t[zu];
	if (mb == 8) zk.x = 9.0;
	vec2 zp = wpos.xz / 5.0, zdx = dFdx(wpos.xz) / 5.0, zdy = dFdy(wpos.xz) / 5.0;
	// geniş ölçekli renk çeşitliliği (32 m doku düz görünmesin)
	base *= 0.9 + n4 * 0.22;
	if (b == 11) base = vec3(0.2, 0.42, 0.1);
	if (b == 16) base = vec3(0.17, 0.27, 0.1);   // Kusa (ref anime ep 431): boğuk zeytin yeşili, parlak değil   // köy çimeni: ot öbekleriyle aynı koyu doygun yeşil (soluk açık yeşil lekeler kalmasın)
	if (b == 13) base = vec3(0.85, 0.71, 0.52);
	if (b == 14) base = vec3(0.205, 0.21, 0.2);   // islak gri taş (kirigakure.png); açıkken kar gibi duruyordu
	if (b == 15) base = vec3(0.89, 0.91, 0.94);
	bool iwa = b == 14 && distance(wpos.xz, vec2(-12670.0, -17520.0)) < 1150.0;
	if (iwa) base = vec3(0.36, 0.335, 0.25);   // kum-gri taş (iwagakure.png)
	bool oto = b != 14 && distance(wpos.xz, vec2(2590.0, -10380.0)) < 880.0;
	bool yug = b != 14 && distance(wpos.xz, vec2(6260.0, -10150.0)) < 450.0;   // taş döşeli kaplıca kasabası
	bool ame = b == 14 && distance(wpos.xz, vec2(-12460.0, 120.0)) < 900.0;
	if (ame) base = vec3(0.10, 0.11, 0.12);   // ıslak koyu beton (amegakure.png)
	if ((b == 11 || b == 16 || b == 15) && !ame && !iwa) base = mix(ulke_ton * (0.9 + n4 * 0.22), base, koy_k);
	// boyalı çimen: büyük açık/koyu lekeler + sarımsı çiçekli alanlar
	float gfw = length(fwidth(wpos.xz));   // piksel başı metre (dal dışında: türev dallı akışta tanımsız)
	if (b == 2 || b == 7 || b == 6 || b == 11 || b == 4 || b == 10 || b == 16) {
		// net kenarlı iki basamak açık/koyu alan (anime boyama; eskisi tek yumuşak geçiş: bulanık halı)
		float patch = smoothstep(0.47, 0.51, n1) * 0.6 + smoothstep(0.6, 0.64, n1) * 0.4;
		base *= mix(0.84, 1.14, patch);
		base = mix(base, base * vec3(1.12, 1.08, 0.7), smoothstep(0.7, 0.85, fbm(wpos.xz * 0.03 + 7.0)) * 0.6);
		base *= 0.93 + n3 * 0.12;
		float gk = 1.0 - smoothstep(0.02, 0.08, gfw);   // yakın ayrıntı: uzakta söner
		if (gk > 0.0) {
			// temas gölgesi: çimen tutamlarının dibi koyu (grass.gdshader ile aynı 0.6 m ızgara + kayma: tutamın tam altına düşer)
			vec2 gc = floor(wpos.xz / 0.6 + 0.5);
			float ao = 0.0;
			for (int gy = -1; gy <= 1; gy++) {
				for (int gx = -1; gx <= 1; gx++) {
					vec2 cl = gc + vec2(float(gx), float(gy));
					vec2 ctr = cl * 0.6 + (vec2(hash(cl + 1.7), hash(cl + 9.3)) - 0.5) * 0.6;
					float hs = 0.7 + hash(cl + 2.9) * 0.6;
					float on = (b == 11) ? step(0.12, hash(floor(ctr * 0.18))) : 1.0;   // köyde çimensiz açıklıkta leke yok
					ao = max(ao, (1.0 - smoothstep(0.05 * hs, 0.22 * hs, distance(wpos.xz, ctr))) * on);   // küçük: seyrek yerde çamur birikintisi gibi durmasın
				}
			}
			base *= 1.0 + (0.05 - ao * 0.3) * gk;   // tutam dibi koyu, aralar biraz açık (ortalama parlaklık korunur)
		}
		// gerçek çimen zemini: yakında ince yaprak dokusu, uzakta iri lekeler (iki ölçek: tekrar deseni görünmesin)
		float gt = TEX_GRASS(wpos.xz * 0.16) * 0.6 + TEX_GRASS(wpos.xz * 0.023 + 0.37) * 0.4;
		base *= 1.0 + (gt - 0.5) * grass_tex_amt;   // doku gri toprak fotoğrafı: güçlüyken (0.75) yeşili kirli çamur lekesine çeviriyordu
		// koyulaşan yer kahveye değil derin yeşile gitsin: parlaklık düştükçe doygunluk artar, ton mavi-yeşile kayar
		float glum = dot(base, vec3(0.299, 0.587, 0.114));
		float gdark = clamp(1.0 - glum / 0.3, 0.0, 1.0);
		base = max(mix(vec3(glum), base, 1.0 + gdark * 0.25), vec3(0.0)) * mix(vec3(1.0), vec3(0.9, 1.0, 0.96), gdark);
		vgrass = 1.0;
	}
	// çöl köyü (Suna, suna.png): çiğnenmiş kum, sıkışmış toprak lekeleri, kenarda rüzgârın yığdığı açık kum
	if (b == 13) {
		float p1 = fbm(wpos.xz * 0.045 + 11.0);
		float p2 = fbm(wpos.xz * 0.19 + 4.0);
		// 2026-12-23 hedef resim (refs/sokak/suna_sokak.png): turuncu değil, tozlu kahve
		vec3 kum = mix(vec3(0.70, 0.60, 0.46), vec3(0.77, 0.68, 0.53), smoothstep(0.44, 0.50, p1));
		kum = mix(kum, vec3(0.57, 0.47, 0.35), smoothstep(0.53, 0.57, p2) * 0.75);   // ayak basılan koyu toprak
		kum = mix(kum, vec3(0.82, 0.74, 0.59), smoothstep(0.60, 0.63, p2 * 0.5 + p1 * 0.5) * 0.6);
		kum *= 1.0 + (TEX_DIRT(wpos.xz * 0.31) - 0.5) * 0.45;
		base = pow(kum, vec3(2.2));
	}
	if (b == 16) {
		// Kusa köy zemini (ref ep 431: evlerin önü çiğnenmiş toprak avlu, aralarda ot öbekleri ve çalı). Avlu maskesi çimen
		// gölgelendiricisiyle (grass.gdshader) ve gizlenme kuralıyla (Combat.tall_grass_at) AYNI gürültü.
		float yd = vnoise(wpos.xz * 0.03) * 0.7 + vnoise(wpos.xz * 0.11) * 0.3;
		float yard = smoothstep(0.53, 0.58, yd);
		vec3 earth = mix(vec3(0.4, 0.35, 0.28), vec3(0.5, 0.45, 0.36), smoothstep(0.42, 0.47, fbm(wpos.xz * 0.2 + 5.0)));   // gri-kahve (ref), turuncu değil
		earth = mix(earth, earth * vec3(0.8, 0.82, 0.72), smoothstep(0.6, 0.64, fbm(wpos.xz * 0.6 + 2.0)) * 0.6);   // zeytin-koyu lekeler
		earth *= 1.0 + (TEX_DIRT(wpos.xz * 0.35) - 0.5) * 0.7;
		earth = pow(earth, vec3(2.2));
		base = mix(base, earth, yard * 0.94);
	}
	if (b == 2) base *= 1.0 + (TEX_FOREST(wpos.xz * 0.12) - 0.5) * 0.7;   // orman zemini: yaprak, dal, toprak
	if (b == 3 || b == 1 || b == 13) base *= 1.0 + (TEX_SAND(wpos.xz * 0.15) - 0.5) * 0.7;   // kum dokusu
	if (b == 3 || b == 1) {
		float rip = sin(wpos.x * 1.6 + wpos.z * 0.7 + n1 * 6.0) * 0.5 + 0.5;
		base *= 0.92 + rip * 0.1 + n2 * 0.06;
	}
	if (b == 13) {
		float rip = sin(wpos.x * 1.1 + wpos.z * 0.5 + n1 * 5.0) * 0.5 + 0.5;
		base *= 0.93 + rip * 0.06 + n2 * 0.06;
	}
	if (b == 14) {
		vec2 tt = wpos.xz / 1.7;
		tt.x += step(0.5, fract(tt.y * 0.5)) * 0.5;
		vec2 f = abs(fract(tt) - 0.5);
		float joint = smoothstep(0.45, 0.49, max(f.x, f.y));
		base *= (0.9 + hash(floor(tt)) * 0.18) * (1.0 - joint * 0.3);
		base *= 1.0 + (TEX_STONE(wpos.xz * 0.35) - 0.5) * 0.8;   // taş köy döşemesi
	}
	if (b == 15 || b == 8) {
		base = mix(base, vec3(1.0), 0.12) + step(0.985, n3) * 0.22;
		// kar dokusu iki ölçekte (tekrar görünmesin) + rüzgâr sırtları + mavimsi çukurlar
		float sn = TEX_SNOW(wpos.xz * 0.12) * 0.6 + TEX_SNOW(wpos.xz * 0.021 + 0.41) * 0.4;
		base *= 0.86 * (1.0 + (sn - 0.5) * 1.2);   // beyaza patlamasın: doku görünsün
		float drift = sin(wpos.x * 0.35 + wpos.z * 0.18 + n1 * 5.0) * 0.5 + 0.5;
		base = mix(base, base * vec3(0.84, 0.9, 1.0), smoothstep(0.55, 0.95, drift) * 0.35);
	}
	// yol: yerel yol dokusu (2 m), dışında kaba makro yol
	vec2 ruv = (wpos.xz - road_rect.xy) / max(road_rect.z, 1.0);
	float rmask;
	if (road_rect.z > 0.0 && ruv.x > 0.01 && ruv.y > 0.01 && ruv.x < 0.99 && ruv.y < 0.99) {
		// 2 m/piksel maske: tek örnek + keskin eşik dikdörtgen ton blokları yapıyordu (kullanıcı: "köşeli köşeli") -> 9 noktalı yumuşatma
		vec2 tx = 1.0 / vec2(textureSize(road_tex, 0));
		rmask = texture(road_tex, ruv).r * 0.25;
		rmask += (texture(road_tex, ruv + vec2(tx.x, 0.0)).r + texture(road_tex, ruv - vec2(tx.x, 0.0)).r
			+ texture(road_tex, ruv + vec2(0.0, tx.y)).r + texture(road_tex, ruv - vec2(0.0, tx.y)).r) * 0.125;
		rmask += (texture(road_tex, ruv + tx).r + texture(road_tex, ruv - tx).r
			+ texture(road_tex, ruv + vec2(tx.x, -tx.y)).r + texture(road_tex, ruv + vec2(-tx.x, tx.y)).r) * 0.0625;
	} else {
		rmask = smoothstep(0.55, 0.9, bio.g) * 0.8;
	}
	if (mk_i >= 0) rmask = mm.g;   // karede hem ülkeler arası yol hem karenin kendi toprağı
	if (bl_on > 0.0 && mk_i >= 0 && mb != 8) {   // orman altı: çimen rengi değil ülkenin kendi boyalı orman zemini
		float oz = smoothstep(0.35, 0.7, mm.r + (n1 - 0.5) * 0.5 + (n2 - 0.5) * 0.15);
		if (oz > 0.0) base = mix(base, zt(zk.y, zp, zdx, zdy) * (mb == 2 || mb == 7 ? vec3(0.74, 0.66, 0.54) : vec3(1.0)) * (0.8 + n4 * 0.4), oz * 0.85);
		orman_k = oz * (1.0 - clamp(rmask, 0.0, 1.0) * 0.6);
	}
	// toprak yol (ref toprakyol.png): kenar dalgalı ve düzensiz (genişlik yol boyunca değişir), çim öbekleri kenara taşar
	float ew = vnoise(wpos.xz * 0.07) * 0.55 + vnoise(wpos.xz * 0.3) * 0.3 + vnoise(wpos.xz * 1.3) * 0.15;
	float rm2 = rmask + (ew - 0.5) * 0.6;
	float road = smoothstep(0.36, 0.52, rm2);
	road *= smoothstep(-0.6, 0.1, wpos.y);   // su altında (deniz seviyesi 0) yol boyanmaz
	// türevler dalın dışında (dallı akışta tanımsız); yol olmayan pikselde toprak hesabı yapılmaz (ChatGPT GRAPHICS 4/4 D)
	vec2 tx_dx = dFdx(wpos.xz);
	vec2 tx_dy = dFdy(wpos.xz);
	float fw = length(fwidth(wpos.xz));
	float fk = 1.0 - smoothstep(0.012, 0.04, fw);
	float mk = 1.0 - smoothstep(0.04, 0.15, fw);
	vec3 dnrm = vec3(0.0);
	// kenar: toprağın hemen dışında koyu çim kuşağı (çim öbeklerinin gölgesi, anime boyama gibi)
	float rim = smoothstep(0.3, 0.42, rm2) * (1.0 - road);
	base *= 1.0 - rim * 0.28;
	if (road > 0.0) {
		// lekeli toprak: büyük açık/koyu alanlar + küçük koyu benekler (çiğnenmiş toprak), ortası daha açık (yürüme izi)
		// (yol dokusu 2 m/piksel: tonu ona bağlamak kare kare desen yapıyordu -> yalnız yumuşak dünya gürültüsü)
		float blot = fbm(wpos.xz * 0.18 + vec2(13.1, 7.7));
		float blot2 = fbm(wpos.xz * 0.6 + vec2(3.3, 1.9));
		// anime boyama: açık-koyu alanlar net kenarlı iki basamak (eskisi tek yumuşak geçiş: tonlar birbirine bulanıyordu)
		vec3 dirt = mix(vec3(0.5, 0.36, 0.23), vec3(0.74, 0.58, 0.39), smoothstep(0.42, 0.47, blot) * 0.55 + smoothstep(0.58, 0.62, blot) * 0.45);
		dirt = mix(dirt, dirt * vec3(0.78, 0.8, 0.7), smoothstep(0.6, 0.64, blot2) * 0.7);           // zeytin-koyu lekeler (ref)
		dirt *= mix(0.84, 1.0, smoothstep(0.55, 0.95, rm2));   // kenara doğru koyu, orta açık (yürüme izi)
		dirt *= 0.94 + n3 * 0.1;
		dirt = pow(dirt, vec3(2.2));   // tonlar sRGB'de seçildi (lineer verilince soluk bej görünüyordu)
		if (b == 14) dirt = (ame ? vec3(0.135, 0.145, 0.155) : iwa ? vec3(0.42, 0.39, 0.30) : vec3(0.255, 0.255, 0.25)) * (0.88 + n3 * 0.16);
		if (b == 11 && distance(wpos.xz, vec2(-500.0, 750.0)) > 2500.0) { float dlk = dot(dirt, vec3(0.299, 0.587, 0.114)); dirt = mix(vec3(dlk), dirt, 0.66) * vec3(1.02, 1.0, 0.97); }   // Konoha dışı köy yolu: kızıl değil bej toprak
		if (yug) dirt = vec3(0.50, 0.445, 0.355) * (0.88 + n3 * 0.16);
		if (b == 15) dirt = vec3(0.62, 0.6, 0.56) * (0.88 + n3 * 0.16);
		if (b == 16) { float dl0 = dot(dirt, vec3(0.299, 0.587, 0.114)); dirt = mix(vec3(dl0), dirt, 0.55) * vec3(0.98, 0.97, 0.92); }   // Kusa: gri-kahve toprak yol (ref ep 431), turuncu değil
		if (b == 8) dirt = vec3(0.52, 0.47, 0.42) * (0.88 + n3 * 0.18);  // karlı yol: ıslak çakıl (dağ yolu kare içinde toprak, dışında beyazdı: sınırda düz çizgi)
		bool yaban = kare || (mk_i < 0 && b < 11);   // yolun tarifi karenin içinde ve dışında aynı: yakın / uzak zemin sınırında renk kesilmesin
		// toprak dokusu her yerde iki ölçekte (kullanıcı: "aşırı bulanık"; köy içinde hiç ince doku yoktu) + küçük çakıl benekleri
		float td = TEX_DIRT_G(wpos.xz * 0.35, tx_dx * 0.35, tx_dy * 0.35) * 0.6
			+ TEX_DIRT_G(wpos.xz * 0.09 + 0.31, tx_dx * 0.09, tx_dy * 0.09) * 0.4;
		dirt *= 1.0 + (td - 0.5) * (b != 11 ? 0.9 : 0.75);
		if (fk > 0.0) {   // çakıl benekleri yakında; uzakta piksel altı titreşim olmasın
			float peb = vnoise(wpos.xz * 6.0);
			dirt = mix(dirt, dirt * 1.25, smoothstep(0.82, 0.9, peb) * 0.6 * fk);
			dirt = mix(dirt, dirt * 0.7, smoothstep(0.85, 0.93, vnoise(wpos.xz * 5.0 + 17.0)) * 0.5 * fk);
		}
		// kabartma (kullanıcı: "düz zemin"): yükseklikten normal + oyuk koyu / tümsek açık boyama
		if (road > 0.01 && mk > 0.0) {
			vec3 hd = dirt_h(wpos.xz, fk, mk);
			float h0 = hd.x;
			vec2 dg = hd.yz;
			float dl = length(dg);
			if (dl > 0.9) dg *= 0.9 / dl;
			dnrm = vec3(-dg.x, 0.0, -dg.y) * road;
			dirt *= 1.0 + clamp(h0 * 3.5, -0.3, 0.25);
		}
		if (b == 13) {   // Suna sokağı (refs/sokak/suna_sokak.png): tozlu kahve toprak, kumun altından çıkan aşınmış taş döşeme
			float sl = dot(dirt, vec3(0.299, 0.587, 0.114));
			dirt = mix(vec3(sl), dirt, 0.58) * vec3(0.98, 0.95, 0.90);
			float acik = smoothstep(0.50, 0.56, fbm(wpos.xz * 0.055 + 3.7)) * smoothstep(0.6, 0.9, rm2) * mk;
			if (acik > 0.01) {
				vec2 tg = wpos.xz / 1.35, tc = floor(tg), en = vec2(0.0);
				float f1 = 9.0, f2 = 9.0;
				for (int iy = -1; iy <= 1; iy++) for (int ix = -1; ix <= 1; ix++) {
					vec2 c = tc + vec2(float(ix), float(iy));
					float u = distance(tg, c + 0.5 + (vec2(hash(c), hash(c + 17.3)) - 0.5) * 0.7);
					if (u < f1) { f2 = f1; f1 = u; en = c; } else if (u < f2) f2 = u;
				}
				vec3 tas = pow(vec3(0.60, 0.53, 0.43) * (0.86 + hash(en + 5.1) * 0.24), vec3(2.2)) * (1.0 + (td - 0.5) * 0.7);
				tas *= mix(0.55, 1.0, smoothstep(0.04, 0.11, f2 - f1));   // derz: koyu, net
				acik *= step(0.18, hash(en + 9.7));      // bazı taşlar kuma gömülü
				dirt = mix(dirt, tas, acik * smoothstep(0.03, 0.06, f2 - f1 + 0.05));
			}
		}
		if (yaban) {   // yaban toprağı ülkenin zemin tonuna yaslanır (her ülkede aynı kızıl toprak olmasın); karda ezilmiş kar
			vec3 yer = texture(albedo_map, uv).rgb;
			float yl = dot(yer, vec3(0.299, 0.587, 0.114)), dl1 = dot(dirt, vec3(0.299, 0.587, 0.114));
			dirt = mix(vec3(dl1), dirt, 0.72);
			dirt = mb == 8 ? mix(dirt, vec3(0.58, 0.58, 0.60) * (0.85 + n3 * 0.2), 0.55) : mix(dirt, yer * dl1 / max(yl, 0.02), mb == 3 ? 0.6 : 0.22);
		}
		if (bl_on > 0.0 && yaban) dirt = mix(dirt, zt(zem_y[zu], zp, zdx, zdy) * (0.9 + n3 * 0.2), 0.65);   // ülkenin boyalı patikası
		base = mix(base, dirt, road * 0.95);
	}
	// su kıyısı (kullanıcı: "su yolları çok yeşil, gerçekte kum / çamur gibi olur"): ıslak koyu çamur -> kum + çakıl -> seyrelen ot
	{
		float ky = max(mk_i >= 0 ? man_kiyi(mk_i, wpos.xz) : 0.0, koy_kiyi(wpos.xz));   // köy gölü / deresi de (2026-12-21: çimen suya dümdüz giriyordu)
		if (ky > 0.01) {
			float kn = (vnoise(wpos.xz * 0.22) - 0.5) * 0.34 + (vnoise(wpos.xz * 0.9 + 5.0) - 0.5) * 0.2;
			float kk = ky + kn * smoothstep(0.0, 0.2, ky);
			// boyalı doku: kuru kıyı -> ıslak koyu çamur; arada çakıl yamaları
			vec3 kr = zt(zk.w, zp, zdx, zdy) * (0.88 + n3 * 0.2) * (mb == 3 || zk.w > 17.5 ? vec3(0.9) : vec3(0.62, 0.60, 0.58));
			float ck = smoothstep(0.5, 0.6, vnoise(wpos.xz * 0.16 + 21.0) * 0.7 + vnoise(wpos.xz * 0.8 + 3.0) * 0.3);
			kr = mix(kr, zt(4.0, zp * 1.6, zdx * 1.6, zdy * 1.6), ck * 0.85 * smoothstep(0.25, 0.45, kk));
			kr *= mix(vec3(1.0), vec3(0.40, 0.37, 0.35), smoothstep(0.42, 0.62, kk));
			float ks = smoothstep(0.2, 0.36, kk);
			base *= 1.0 - smoothstep(0.08, 0.2, kk) * (1.0 - ks) * 0.2;   // ot dibi gölgesi
			base = mix(base, kr, ks);
		}
	}
	// yarlar: katmanlı kaya
	float rock = smoothstep(0.3, 0.5, slope + (n2 - 0.5) * 0.18);
	// aynı çayır kuralı karenin içinde ve dışında: kural yalnız karede geçerliyken sınırda renk bir anda değişiyordu
	if (mk_i >= 0 || b == 2 || b == 7 || b == 6 || b == 4 || b == 10 || b == 9) {
		rock = smoothstep(0.42, 0.56, slope + (n2 - 0.5) * 0.1);   // tasarlanmış yamaç: çimen tutar, yalnız gerçek yar kaya
		float kuru = smoothstep(0.5, 0.62, fbm(wpos.xz * 0.021 + 3.0)) * (1.0 - mm.r) * (1.0 - road) * (1.0 - step(0.3, mm.b)) * (kare && (mb == 8 || mb == 3) ? 0.0 : 1.0);
		base = mix(base, base * vec3(1.07, 1.03, 0.88), kuru * 0.75);   // güneş alan kuru çayır lekeleri
		base = mix(vec3(dot(base, vec3(0.299, 0.587, 0.114))), base, 0.86);
	}
	float strata = sin(wpos.y * 0.9 + n1 * 3.0) * 0.5 + 0.5;
	float strata2 = sin(wpos.y * 3.1 + n2 * 2.0) * 0.5 + 0.5;
	vec3 rockc = mix(vec3(0.45, 0.4, 0.36), vec3(0.62, 0.55, 0.47), strata);
	if (b == 3 || b == 5) rockc = mix(vec3(0.62, 0.42, 0.3), vec3(0.8, 0.6, 0.42), strata);
	if (b == 5 || mk_i >= 100) {   // yar rengi ülkenin kendi zemin tonundan (kuzeyde gri, Kaya ülkesinde toprak rengi)
		vec3 ut = texture(albedo_map, uv).rgb;
		ut = mix(vec3(dot(ut, vec3(0.299, 0.587, 0.114))), ut, 0.55);
		float rl = dot(rockc, vec3(0.299, 0.587, 0.114));
		rockc = mix(rockc, ut * rl / max(dot(ut, vec3(0.299, 0.587, 0.114)), 0.02), mk_i >= 100 ? 0.35 : 0.8);
	}
	rockc *= 0.85 + strata2 * 0.2;
	rockc *= mix(0.75, 1.0, smoothstep(0.0, 0.15, abs(fract(wpos.y * 0.25 + n1) - 0.5)));
	rockc *= 1.0 + (TEX_ROCK(vec2(wpos.x + wpos.z, wpos.y) * 0.06) - 0.5) * 1.1;   // gerçek kaya yüzeyi dokusu
	// tüm yarlar: dikey çatlaklar + kaya blokları (düz bant bant duvar gibi durmasın)
	float blk = vnoise(vec2(wpos.x * 0.045 + wpos.z * 0.045, wpos.y * 0.09));
	float crk = smoothstep(0.86, 0.95, vnoise(vec2((wpos.x + wpos.z) * 0.11, wpos.y * 0.018)));
	rockc *= (0.88 + blk * 0.24) * (1.0 - crk * 0.45);
	// köy uçurumları (oto / yu / kusa / shimo / taki resimleri): dik yarıklı sütun sütun kaya, yatay bant yok
	if ((b == 11 || b == 15 || b == 14) && !iwa && rock > 0.0) {
		float wa = abs(wn.x - wn.z) / max(abs(wn.x - wn.z) + abs(wn.x + wn.z), 0.001);
		vec2 u1 = vec2(wpos.x + wpos.z, wpos.y * 0.12);
		vec2 u2 = vec2(wpos.x - wpos.z, wpos.y * 0.12);
		float wk = smoothstep(0.35, 0.65, wa);
		float kol = mix(vnoise(u2 * 0.09), vnoise(u1 * 0.09), wk);
		float ink = mix(vnoise(u2 * 0.34 + 5.0), vnoise(u1 * 0.34 + 5.0), wk);
		float oyk = smoothstep(0.34, 0.2, kol) * 0.8 + smoothstep(0.3, 0.18, ink) * 0.45;
		vec3 kr = oto ? vec3(0.27, 0.29, 0.315) : b == 15 ? vec3(0.34, 0.36, 0.40) : b == 14 ? vec3(0.26, 0.265, 0.26) : vec3(0.45, 0.40, 0.335);
		rockc = kr * (0.78 + 0.34 * smoothstep(0.4, 0.46, kol) + 0.14 * smoothstep(0.5, 0.56, ink)) * (1.0 - clamp(oyk, 0.0, 0.62));
	}
	// Hokage Kayası: altın-toprak sarısı kaya dağı (referans), koyu oyuklar, aydınlık çıkıntılar, yer yer yeşil çalı kümeleri
	if (hokage_rock.w > 0.0 && wpos.x > hokage_rock.x - 400.0 && wpos.x < hokage_rock.y + 400.0 && wpos.z < hokage_rock.z + 120.0 && wpos.z > hokage_rock.z - 900.0) {
		float k1 = fbm(wpos.xz * 0.012 + vec2(wpos.y * 0.01));
		float k2 = vnoise(vec2((wpos.x + wpos.z) * 0.06, wpos.y * 0.035));
		vec3 gold = mix(vec3(0.42, 0.28, 0.14), vec3(0.8, 0.6, 0.3), smoothstep(0.2, 0.8, k1 * 0.6 + k2 * 0.4));
		gold = mix(gold, vec3(0.92, 0.74, 0.42), smoothstep(0.8, 0.95, k2) * 0.5);          // aydınlık çıkıntı
		float groove = vnoise(vec2((wpos.x + wpos.z) * 0.05, wpos.y * 0.008)) * 0.6 + vnoise(vec2((wpos.x + wpos.z) * 0.17, wpos.y * 0.02)) * 0.4;
		gold *= mix(1.08, 0.55, smoothstep(0.55, 0.85, groove));                               // dikey oluk gölgeleri (kontrast)
		gold *= 1.0 - smoothstep(0.86, 0.94, vnoise(vec2((wpos.x + wpos.z) * 0.12, wpos.y * 0.015))) * 0.5;   // ince çatlaklar
		gold *= 0.85 + blk * 0.3;
		float moss = smoothstep(0.62, 0.72, fbm(wpos.xz * 0.02 + vec2(7.0, wpos.y * 0.03))) * smoothstep(0.75, 0.45, slope);
		gold = mix(gold, vec3(0.22, 0.42, 0.36), moss * 0.85);                                // yeşil çalı kümeleri
		rockc = gold * 0.86 * (1.0 + (TEX_ROCK(vec2(wpos.x + wpos.z, wpos.y) * 0.05) - 0.5) * 1.4);   // kaya dokusu altın tonda da
	}
	if (bl_on > 0.0 && rock > 0.0 && (mk_i >= 0 || b < 11)) {   // yar: ülkenin boyalı kayası, yüzün baktığı yöne göre iki düzlemden
		float yx = smoothstep(0.35, 0.65, abs(wn.x) / max(abs(wn.x) + abs(wn.z), 0.001));
		vec2 q1 = vec2(wpos.x, -wpos.y) / 7.0, q2 = vec2(wpos.z, -wpos.y) / 7.0;
		vec3 kc = mix(zt(zk.z, q1, dFdx(q1), dFdy(q1)), zt(zk.z, q2, dFdx(q2), dFdy(q2)), yx);
		vec3 km = zm(zk.z);
		// 7 m'lik doku büyük yarda nokta nokta tekrar ediyordu: uzaklaştıkça ince doku söner, yerini aynı kayanın 40 m'lik iri ölçeği alır
		float uzk = smoothstep(30.0, 170.0, length(wpos - CAMERA_POSITION_WORLD));
		vec2 g1 = vec2(q1.x * 0.171 + q1.y * 0.034, q1.y * 0.127 + 0.4), g2 = vec2(q2.x * 0.171 + q2.y * 0.034, q2.y * 0.127 + 0.7);
		vec3 kb = mix(zt(zk.z, g1, dFdx(g1), dFdy(g1)), zt(zk.z, g2, dFdx(g2), dFdy(g2)), yx);
		kc = km * pow(max(kc / km, vec3(0.05)), vec3(mix(2.0, 0.35, uzk))) * pow(max(kb / km, vec3(0.05)), vec3(mix(0.7, 2.3, uzk)));   // boyalı kayanın çatlağı / lekesi uzaktan da okunsun
		rockc = mix(rockc, kc * (0.8 + blk * 0.3) * (1.0 - crk * 0.3), 0.75);
		// yakından bulanık kalmasın: aynı boyalı kayanın ince ölçeği + taş damarı (uzakta söner)
		float yk = 1.0 - smoothstep(25.0, 90.0, length(wpos - CAMERA_POSITION_WORLD));
		if (yk > 0.0) {
			vec2 r1 = q1 * 3.7 + 0.37, r2 = q2 * 3.7 + 0.37;
			vec3 ki = mix(textureGrad(zem, vec3(r1, zk.z), dFdx(r1), dFdy(r1)).rgb, textureGrad(zem, vec3(r2, zk.z), dFdx(r2), dFdy(r2)).rgb, yx) / zm(zk.z);
			rockc *= mix(vec3(1.0), clamp(pow(ki, vec3(1.8)), vec3(0.35), vec3(1.6)), yk * 0.8);
		}
	}
	base = mix(base, rockc, rock);
	kaya_k = rock;
	if (bl_on > 0.0) {
		float bk = (1.0 - smoothstep(0.1, 0.9, fw)) * bl_on;
		if (bk > 0.0) {
			float l = b == 13 ? 14.0 : b == 14 ? 26.0 : b == 15 ? 9.0 : b == 11 || b == 16 ? 0.0 : b == 1 ? 18.0 : (b == 5 || b == 9) ? 6.0 : b == 10 ? 22.0 : zk.x;
			vec3 dg = clamp(zt(l, zp, zdx, zdy) / zm(l), vec3(0.35), vec3(1.9));
			float ly = yug ? 26.0 : 2.0;
			dg = mix(dg, kare ? vec3(1.0) : clamp(zt(ly, zp, zdx, zdy) / zm(ly), vec3(0.35), vec3(1.9)), b == 14 ? 0.0 : road);   // taş köyde yol da taş döşeli
			dg = mix(dg, vec3(1.0), rock);
			base *= mix(vec3(1.0), dg, bk * 0.85);
		}
	}
	if (mk_i >= 0 && mm.b > 0.02) {   // çeltik tarlası: ıslak çamur + sığ su parıltısı
		float tar = smoothstep(0.52, 0.68, mm.b + (n3 - 0.5) * 0.15);
		// durgun sığ su: göğün soluk mavisi, altında koyu çamur; uzakta sıra sıra fide yeşili karışır
		vec3 cam = mix(vec3(0.20, 0.33, 0.36), vec3(0.27, 0.43, 0.48), n1);
		float sira = smoothstep(0.30, 0.12, abs(fract(wpos.x / 1.1) - 0.5));
		cam = mix(cam, vec3(0.16, 0.36, 0.07), mix(sira, 0.38, smoothstep(0.1, 0.5, fw)) * 0.85);
		base = mix(base, cam, tar);
	}
	// nehir kıyısı ıslaklığı + sahil
	base = mix(base, base * vec3(0.7, 0.85, 0.75), bio.b * 0.5);
	base *= mix(0.72, 1.0, smoothstep(-0.2, 1.4, wpos.y));
	float lum = dot(base, vec3(0.299, 0.587, 0.114));
	base = max(mix(vec3(lum), base, 1.12), vec3(0.0));
	// ıslak taş / yol: koyulaşır, çukurlarda keskin kenarlı su birikir; fenerlerin izi light() içinde uzar
	v_islak = 0.0;
	v_gol = 0.0;
	float puruz = 0.95;
	if (g_wet > 0.02) {
		float cd = length(wpos - CAMERA_POSITION_WORLD);
		v_islak = g_wet * (b == 14 ? 1.0 - rock : max(road, 0.25) * (1.0 - rock)) * (1.0 - smoothstep(90.0, 170.0, cd));
		float gp = birikinti(wpos.xz);
		float es = 0.30 - 0.09 * g_wet;
		float duz = smoothstep(0.982, 0.993, wn.y) * (1.0 - rock) * (b == 14 ? 1.0 : road) * (1.0 - smoothstep(60.0, 110.0, cd));
		v_gol = smoothstep(es, es + 0.016, gp) * duz;
		base *= 1.0 - 0.16 * smoothstep(es - 0.12, es, gp) * duz;   // birikintinin çevresi ıslak, koyu
		base *= mix(1.0, 0.76, v_islak);
		base = mix(base, mix(base * 0.62, vec3(0.30, 0.35, 0.40), 0.55) * (1.0 - 0.6 * g_night), v_gol);
		METALLIC = 0.42 * v_gol;
		puruz = mix(mix(0.95, 0.55, v_islak), 0.06, v_gol);
		SPECULAR = mix(0.5, 1.0, v_gol);
		dnrm *= 1.0 - v_gol;
	}
	ALBEDO = base;
	ROUGHNESS = puruz;
	vbump = mat3(VIEW_MATRIX) * dnrm * (1.0 - rock);
	NORMAL = normalize(NORMAL + vbump);
}

void light() {
	float ndl = dot(NORMAL, LIGHT);
	// ikinci bant yumuşak: düz zeminde ndl tam keskin eşiğe denk gelince her üçgen ayrı ton alıyor (kare kare zemin)
	float t = smoothstep(-0.03, 0.05, ndl) * 0.6 + smoothstep(0.1, 0.65, ndl) * 0.4;
	if (LIGHT_IS_DIRECTIONAL) {
		float at = ATTENUATION;
		if (orman_k > 0.05 && at < 0.95) {   // rüzgârla kıpırdayan ışık lekeleri
			vec2 sal = vec2(sin(TIME * 0.7), cos(TIME * 0.53)) * 0.22;
			float lk = vnoise(wpos.xz * 0.75 + sal) * 0.6 + vnoise(wpos.xz * 1.9 - sal * 1.6) * 0.4;
			at = max(at, smoothstep(0.6, 0.72, lk) * orman_k * 0.75);
		}
		vec3 shade = mix(mix(mix(vec3(0.3, 0.33, 0.5), vec3(0.26, 0.4, 0.42), vgrass), vec3(0.4, 0.39, 0.45), kaya_k) * g_shade, vec3(1.0), t * at);   // koyu, belirgin gölge (eskisi 0.5: gölgeler seçilmiyordu)
		shade *= 1.0 + clamp(dot(vbump, LIGHT) * 0.9, -0.32, 0.22) * ATTENUATION;   // tepe güneşte de kabartma seçilsin (toon bandı doyuyor)
		DIFFUSE_LIGHT += LIGHT_COLOR * shade / PI;
	} else {
		DIFFUSE_LIGHT += LIGHT_COLOR * (0.35 + 0.65 * t) * ATTENUATION / PI;
		if (v_islak > 0.02) {      // ıslak taşta fenerin izi: bakana doğru uzayan, taşların böldüğü sıcak şerit
			vec3 up = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
			vec3 r = reflect(-VIEW, up);
			float ru = dot(r, up);
			float lu = dot(LIGHT, up);
			vec3 rh = normalize(r - up * ru);
			vec3 lh = normalize(LIGHT - up * lu);
			float iz = pow(max(dot(rh, lh), 0.0), mix(46.0, 130.0, v_gol)) * exp(-abs(lu - ru) * mix(1.6, 3.2, v_gol));
			float bol = mix(islak_iz(wpos.xz), 1.0, v_gol);
			iz = smoothstep(0.10, 0.55, iz) * bol;
			SPECULAR_LIGHT += LIGHT_COLOR * iz * sqrt(max(ATTENUATION, 0.0)) * v_islak * (0.05 + 0.22 * v_gol);
		}
	}
}
