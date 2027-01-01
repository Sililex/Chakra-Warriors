// Oyuncu çevresinde çimen: yükseklik/renk araziden, biyoma göre gizlenir, rüzgarla sallanır.
shader_type spatial;
render_mode cull_disabled, world_vertex_coords, diffuse_toon, specular_disabled;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
stencil_mode write, compare_always, 1;   // DirectX 11: çizgi katmanı bu pikselleri atlar (outline_lines_dx11)
#endif

#include "res://shaders/world_height.gdshaderinc"
global uniform float g_shade;   // güneş gölgesinin koyuluğu: gündüz < 1 (gölge tabanı kısılır), akşam / gece 1
uniform sampler2D albedo_map : source_color, filter_linear, repeat_disable;
uniform sampler2D road_tex : filter_linear, repeat_disable;
uniform vec4 road_rect;
uniform vec4 villages[16];
uniform int village_count = 0;
uniform vec3 player_pos;
global uniform vec4 push0;   // oyuncu + yakındaki dövüşçüler (xyz konum, w yarıçap): çimen dışa yatar
global uniform vec4 push1;
global uniform vec4 push2;
global uniform vec4 push3;
global uniform sampler2D g_iz : filter_nearest, repeat_disable;   // jutsunun yer izleri (yer_izi.gd): satır 0 = x, z, yarıçap, tür; satır 1 = yön xz, yükseklik, güç
global uniform float g_iz_n;
uniform float radius = 58.0;
uniform vec4 kisa_alan = vec4(0.0);   // Konoha talim sahası (orta xz, yarı boylar): bakımlı, kısa çimen

varying float tip;
varying vec3 base_col;
varying float fade;
varying vec3 wnrm;   // yaprak yüzü (dünya): güneşe dönük açık, sırtı koyu (hepsi aynı ışığı alıyordu: zemine yapıştırılmış gibi)

float hash(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }   // sinüssüz: büyük koordinatta bloklaşmaz
float vnoise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), u.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), u.x), u.y);
}
float fbm(vec2 p) { float s = 0.0, a = 0.5; for (int i = 0; i < 4; i++) { s += vnoise(p) * a; p *= 2.07; a *= 0.5; } return s; }

void vertex() {
	vec2 uv = (VERTEX.xz - world_rect.xy) / world_rect.zw;
	// köke göre ofset: bu tutamın kökü (örnek noktası) = model merkezi
	vec3 root = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	vec2 ruv = (root.xz - world_rect.xy) / world_rect.zw;
	// dünyaya sabit rastgelelik: ızgara hücresi -> kayma, dönüş, boy (oyuncu yürürken çimen yerinden oynamasın)
	vec2 cell = floor(root.xz / 0.6 + 0.5);
	vec2 jit = vec2(hash(cell + 1.7), hash(cell + 9.3)) - 0.5;
	float ang = hash(cell + 4.1) * 6.2832;
	float hs = 0.7 + hash(cell + 2.9) * 0.6;
	float hv = 0.8 + hash(cell + 6.6) * 0.6;
	vec3 root0 = root;
	root.xz += jit * 0.6;
	// yarıçap dışı tutam: tek noktaya çöker, arazi / biyom / yol / itme hesabı yapılmaz
	float d = distance(root.xz, player_pos.xz);
	if (d >= radius) {
		VERTEX = root;
		tip = 0.0;
		fade = 0.0;
		base_col = vec3(0.0);
		wnrm = vec3(0.0, 1.0, 0.0);
	} else {
	float h = world_height(root.xz);
	vec4 bio = wh_bilin(biome_map, root.xz);
	ivec2 bc = clamp(ivec2((root.xz - world_rect.xy) / macro_res), ivec2(0), ivec2(macro_size) - 1);
	int b = int(texelFetch(biome_map, bc, 0).r * 255.0 + 0.5);
	for (int i = 0; i < village_count; i++) {
		vec4 v = villages[i];
		float dk = length(root.xz - v.xy);
		if (dk > v.z * 1.15) continue;
		dk += (fbm(root.xz * 0.018) - 0.5) * v.z * 0.22 + (vnoise(root.xz * 0.13) - 0.5) * 14.0;   // arazi ile aynı dalgalı köy sınırı
		if (dk < v.z * 0.95) { b = int(v.w); }
	}
	vec2 rr = (root.xz - road_rect.xy) / max(road_rect.z, 1.0);
	bool inr = road_rect.z > 0.0 && rr.x > 0.0 && rr.y > 0.0 && rr.x < 1.0 && rr.y < 1.0;
	float rR = inr ? texture(road_tex, rr).r : bio.g;
	float rG = inr ? texture(road_tex, rr).g : 0.0;
	// toprak yol kenarı arazi ile AYNI düzensiz eşikte (çimen yolun dalgalı kenarına otursun, hafifçe üstüne taşsın)
	float ew = vnoise(root.xz * 0.07) * 0.55 + vnoise(root.xz * 0.3) * 0.3 + vnoise(root.xz * 1.3) * 0.15;
	float road = max(step(0.5, rR + (ew - 0.5) * 0.6), step(0.2, rG - rR));   // G-R: yalnız maske (ev tabanı, meydan)
	// 2 orman 4 yağmur 6 pirinç 7 çimen 9 dağ 10 bataklık 11 köy
	float ok = (b == 2 || b == 4 || b == 6 || b == 7 || b == 10) ? 1.0 : (b == 9 ? 0.5 : 0.0);
	// köy içinde sadece duvar diplerinde/bahçelerde seyrek öbekler
	float tall = 1.0;
	if (b == 16) {   // Kusa: köyün her yeri otlu; dalgalı öbeklerde bel hizasına çıkan uzun çimen
		// toprak avlularda çimen yok (arazi gölgelendiricisiyle aynı maske), aralarda ot öbekleri
		float yd = vnoise(root.xz * 0.03) * 0.7 + vnoise(root.xz * 0.11) * 0.3;
		ok = 1.0 - smoothstep(0.53, 0.56, yd);
		float tz = vnoise(root.xz * 0.045) * 0.7 + vnoise(root.xz * 0.21) * 0.3;
		tall = 1.0 + smoothstep(0.48, 0.62, tz) * 1.9;
	}
	else if (b != 11) tall = 0.45 + 1.3 * smoothstep(0.35, 0.75, vnoise(root.xz * 0.05));   // karelerle aynı boy dalgası
	if (b == 11) ok = step(0.12, hash(floor(root.xz * 0.18)));   // köy: zeminin çoğu otlu, arada az açıklık   // köy: zeminin çoğu otlu (yollar hariç); arada küçük açıklıklar
	// 13 çöl köyü, 14 taş köy, 15 karlı köy: çimen yok
	int mk_i = man_i(root.xz);
	if (mk_i >= 0) {
		vec4 mm = man_mask(mk_i, root.xz);
		ok = step(hash(cell + 12.7), mm.a * (mk_i >= 100 && b == 8 ? 0.07 : mk_i >= 100 && b == 3 ? 0.1 : 1.5));   // karda / kumda tek tük kuru ot
		road = max(step(0.42, mm.g + (ew - 0.5) * 0.6), step(0.2, rG - rR));   // yapı tabanı maskesi karelerde de geçerli
		tall = 0.45 + 1.3 * smoothstep(0.35, 0.75, vnoise(root.xz * 0.05));   // kısa çayır ile uzun ot öbekleri
		if (mm.b > 0.5) {   // çeltik: sıra sıra fide
			ok = step(abs(fract(root0.x / 1.2) - 0.5), 0.26);
			road = 0.0;
			tall = 0.95;
		}
		float ky = man_kiyi(mk_i, root.xz);   // kıyı çamurunda / kumunda ot yok, kenarında seyrek
		if (ky > 0.01) ok *= step(smoothstep(0.1, 0.42, ky + (vnoise(root.xz * 0.22) - 0.5) * 0.34), hash(cell + 31.3) * 0.98);
		bio.b = 0.0;
	}
	float kk = koy_kiyi(root.xz);   // köy gölü / deresi kıyısı: çamurda ot yok, kenarında seyrek (parsel kıyısıyla aynı eşik)
	if (kk > 0.01) ok *= step(smoothstep(0.1, 0.42, kk + (vnoise(root.xz * 0.22) - 0.5) * 0.34), hash(cell + 31.3) * 0.98);
	ok *= 1.0 - road;                       // yol / maske
	ok *= 1.0 - step(0.5, bio.b);           // ıslak
	ok *= step(0.6, h);                     // su altı
	if (ok <= 0.0) {   // maskelenen tutam: eğim yoklaması (4 yükseklik okuması) ve rüzgâr yapılmaz
		VERTEX = vec3(root.x, h - 0.05, root.z);
		tip = 0.0;
		fade = 0.0;
		base_col = vec3(0.0);
		wnrm = vec3(0.0, 1.0, 0.0);
	} else {
	// uçurum yüzü / dik yamaç: çimen yok (2026-11-27, kullanıcı: "şu duvarda artık çimen çıkmasın"; Hokage Kayası yüzü)
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec4 sh = vec4(0.0);   // DirectX 11: aynı dört örnek, world_height tek yerden çağrılır
	int sn = 4 + min(village_count, 0);
	for (int i = 0; i < sn; i++) {
		sh[i] = world_height(root.xz + (i < 2 ? vec2(i == 0 ? 1.5 : -1.5, 0.0) : vec2(0.0, i == 2 ? 1.5 : -1.5)));
	}
	float slp = max(abs(sh.x - sh.y), abs(sh.z - sh.w)) / 3.0;
#else
	float slp = max(abs(world_height(root.xz + vec2(1.5, 0.0)) - world_height(root.xz - vec2(1.5, 0.0))),
		abs(world_height(root.xz + vec2(0.0, 1.5)) - world_height(root.xz - vec2(0.0, 1.5)))) / 3.0;
#endif
	ok *= 1.0 - smoothstep(0.75, 1.0, slp);
	float rnd = hash(floor(root.xz * 3.0));
	ok *= step(rnd, 0.985);   // seyrek boşluk (kesik kesik görünmesin)
	if (ok <= 0.0) {
		VERTEX = vec3(root.x, h - 0.05, root.z);
		tip = 0.0;
		fade = 0.0;
		base_col = vec3(0.0);
		wnrm = vec3(0.0, 1.0, 0.0);
	} else {
	if (kisa_alan.z > 0.0) {
		vec2 kq = abs(root.xz - kisa_alan.xy) - kisa_alan.zw;
		float kk2 = 1.0 - smoothstep(-5.0, 5.0, max(kq.x, kq.y) + (vnoise(root.xz * 0.2) - 0.5) * 6.0);
		tall = mix(tall, clamp(tall * 0.42, 0.26, 0.5), kk2);
	}
	fade = 1.0 - smoothstep(radius * 0.7, radius, d);
	float s = ok * fade * (0.8 + rnd * 0.45);
	tip = clamp(VERTEX.y - root.y, 0.0, 1.0);
	vec3 local = VERTEX - root0;
	local = vec3(local.x * cos(ang) - local.z * sin(ang), local.y, local.x * sin(ang) + local.z * cos(ang));
	local *= vec3(hs, hs * hv * tall, hs) * s;
	vec3 n0 = NORMAL;
	wnrm = normalize(vec3(n0.x * cos(ang) - n0.z * sin(ang), n0.y, n0.x * sin(ang) + n0.z * cos(ang)));
	// rüzgar
	// rüzgar: tarlada yavaşça ilerleyen esinti dalgası + çok hafif titreşim (sakin, abartısız)
	float wave = sin(TIME * 0.9 - dot(root.xz, vec2(0.12, 0.07))) * 0.5 + 0.5;
	float w = (0.05 + wave * wave * 0.2) + sin(TIME * 2.6 + root.x * 0.9 + root.z * 0.7) * 0.04;
	local.x += w * tip * tip;
	local.z += w * 0.6 * tip * tip;
	local.y -= w * w * tip * 0.6;   // eğilen uç biraz alçalsın (uzamasın)
	// içinden geçen dövüşçü: tutam dışa doğru yatar (ezilir), geçince rüzgârla doğrulur
	vec4 ps[4] = vec4[4](push0, push1, push2, push3);
	for (int i = 0; i < 4; i++) {
		vec2 dv = root.xz - ps[i].xz;
		if (ps[i].w <= 0.0 || abs(h - ps[i].y) > 2.5 || dot(dv, dv) >= ps[i].w * ps[i].w) {
			continue;
		}
		float dl = length(dv);
		float k = clamp(1.0 - dl / max(ps[i].w, 0.01), 0.0, 1.0) * step(abs(h - ps[i].y), 2.5);
		k *= k;
		local.xz += (dl > 0.001 ? dv / dl : vec2(0.0)) * k * 0.6 * tip;
		local.y -= k * 0.55 * tip * local.y;
	}
	// jutsu izi: 1 su (akış yönüne yatar, suyun altında kalır), 2 yanık (kısalır), 3 rüzgâr (yatar, titrer), 4 yarık (kaybolur)
	float islak = 0.0, yanik = 0.0;
	int izn = clamp(int(g_iz_n), 0, 16);
	for (int i = 0; i < izn; i++) {
		vec4 za = texelFetch(g_iz, ivec2(i, 0), 0);
		vec4 zb = texelFetch(g_iz, ivec2(i, 1), 0);
		vec2 dv = root.xz - za.xy;
		float dl = length(dv);
		if (dl >= za.z * 1.15 || abs(h - zb.z) > 2.5 + za.z * 0.5) continue;
		float k = (1.0 - smoothstep(0.78, 1.0, dl / za.z + (hash(cell + 17.9) - 0.5) * 0.22)) * zb.w;   // kenar tutam tutam, düz daire değil
		vec2 yon = dot(zb.xy, zb.xy) > 0.01 ? zb.xy : (dl > 0.05 ? dv / dl : vec2(0.0));
		if (za.w < 1.5) {
			local.xz += yon * k * 0.42 * tip;
			local.y *= mix(1.0, 0.1, k);
			islak = max(islak, k);
		} else if (za.w < 2.5) {
			local *= vec3(mix(1.0, 0.8, k), mix(1.0, 0.22 + hash(cell + 41.7) * 0.2, k), mix(1.0, 0.8, k));
			yanik = max(yanik, k);
		} else if (za.w < 3.5) {
			local.xz += yon * k * (0.62 + sin(TIME * 17.0 + root.x * 2.1 + root.z * 1.7) * 0.09) * tip;
			local.y *= mix(1.0, 0.42, k);
		} else if (za.w > 4.5) {   // biçilmiş ot (şenlik alanı): bilek boyu
			local *= vec3(mix(1.0, 0.75, k), mix(1.0, (0.16 + hash(cell + 41.7) * 0.06) / max(tall, 0.6), k), mix(1.0, 0.75, k));
		} else {
			local *= 1.0 - k;
		}
	}
	VERTEX = vec3(root.x, h - 0.05, root.z) + local;
	base_col = texture(albedo_map, ruv).rgb;
	// tutam başına ton farkı (tek renk halı olmasın): açık-koyu + sarımsı / koyu yeşil
	float tv = hash(cell + 21.3), th = hash(cell + 33.1);
	base_col *= 0.86 + tv * 0.26;
	base_col *= mix(vec3(0.88, 1.03, 0.86), vec3(1.05, 1.03, 0.86), th);   // koyu doygun yeşil <-> sarımsı (mavimsi pay rengi grileştiriyordu)
	if (mk_i >= 0 || b == 2 || b == 7 || b == 6 || b == 4 || b == 10 || b == 9) {   // arazi ile aynı kural, içeride ve dışarıda
		float kuru = smoothstep(0.5, 0.62, fbm(root.xz * 0.021 + 3.0));
		base_col *= mix(vec3(1.0), vec3(1.07, 1.03, 0.88), kuru * 0.75);
		base_col = mix(vec3(dot(base_col, vec3(0.299, 0.587, 0.114))), base_col, 0.86);
		if (mk_i >= 100 && b == 8) base_col = vec3(0.36, 0.31, 0.2) * (0.8 + tv * 0.4);   // kardan çıkan kuru ot
	}
	if (b == 16) {   // Kusa: boğuk zeytin (ref ep 431), parlak çimen değil
		float bl = dot(base_col, vec3(0.299, 0.587, 0.114));
		base_col = mix(vec3(bl), base_col, 0.62) * vec3(0.98, 0.95, 0.8);
	}
	base_col *= mix(1.0, 0.62, islak);
	base_col = mix(base_col, vec3(0.05, 0.042, 0.036), yanik * 0.92);
	}
	}
	}
}

void fragment() {
	// UV.y tabanda 1, gerçek uçta 0 (tip yüksekliği 0.45-0.75 m yaprakta erken doyuyordu): renk için gerçek yaprak ekseni
	float leaf_t = clamp(1.0 - UV.y, 0.0, 1.0);
	vec3 c = base_col * mix(0.52, 1.12, smoothstep(0.0, 0.78, leaf_t));   // dip koyu (temas gölgesi)
	float vein = 1.0 - 0.14 * (1.0 - smoothstep(0.0, 0.18, abs(UV.x - 0.5)));
	c *= vein;
	c = mix(c, c * vec3(1.10, 1.07, 0.88), smoothstep(0.72, 1.0, leaf_t) * 0.45);
	c = mix(c, c * vec3(1.03, 1.06, 0.92), leaf_t * 0.35);
	float lum = dot(c, vec3(0.299, 0.587, 0.114));
	ALBEDO = max(mix(vec3(lum), c, 1.04), vec3(0.0));
	vec3 wn = FRONT_FACING ? wnrm : vec3(-wnrm.x, wnrm.y, -wnrm.z);   // arka yüz karşı yöne bakar, yukarı bileşeni aynı
	NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);
	ROUGHNESS = 0.02;  // çizgi efekti için işaret
}

void light() {
	float ndl = dot(NORMAL, LIGHT);
	if (LIGHT_IS_DIRECTIONAL) {
		// gölge zeminle aynı tonda (terrain.gdshader): gölgede mavimsi koyu, güneşte tam ışık
		float t = mix(0.62, 1.0, smoothstep(-0.25, 0.55, ndl));   // yüz yönüne göre: dönük açık, sırtı koyu (sarma: hiç kapkara olmaz)
		vec3 shade = mix(vec3(0.26, 0.4, 0.42) * g_shade * mix(0.8, 1.15, smoothstep(-0.25, 0.55, ndl)), vec3(1.0), t * ATTENUATION);   // gölgede de yüz yönü seçilsin
		DIFFUSE_LIGHT += LIGHT_COLOR * shade / PI;
	} else {
		DIFFUSE_LIGHT += LIGHT_COLOR * mix(0.4, 1.0, smoothstep(-0.25, 0.55, ndl)) * ATTENUATION / PI;
	}
}
