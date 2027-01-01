// Susanoo: dolgun renkli chakra bedeni. Yalnız en öndeki yüzey çizilir (derinlik yazar, arkadaki sahneyle kendisi karışır):
// katmanlar üst üste binip sütleşmez, içindeki kullanıcı seçilir. Açık renk kontur + zırh plaka çizgileri (animedeki çizgi işçiliği).
// Köşe rengi parça türünü taşır (r): 1 chakra eti, 0.8 zırh plakası (ızgara çizgili), 0.6 kemik, 0.4 açık çizgi, 0.15 koyu oyuk; g = ton.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_always, fog_disabled;

uniform sampler2D scr : hint_screen_texture, filter_linear, repeat_disable;
uniform vec4 col : source_color = vec4(0.55, 0.35, 1.0, 1.0);
uniform vec4 rim_col : source_color = vec4(0.55, 0.35, 1.0, 1.0);   // kenar rengi (iki tonlu Susanoo)
uniform float density = 1.0;     // dolgunluk (0.3 hayalet .. 2 dolu)
uniform float glow = 1.0;        // kontur parlaklığı
uniform float flow_speed = 1.0;  // içindeki chakra akış hızı
uniform float ground_y = -100000.0;   // yere gömülü kademeler: zemin altı çizilmez
uniform float cut_y = 0.0;       // >0: dinlenme pozunda bu yüksekliğin altı çizilmez (üst gövde kademesi)
uniform float force_kind = 0.0;  // >0: bütün yüzey bu türden boyanır (canavar kuyrukları Susanoo plakasına bürünür)
uniform float grid_k = 1.0;      // lamel ızgarasının ölçeği (canavar gövdesi büyük birimlerle kurulu)
uniform float flesh_a = 1.0;     // chakra etinin dolgunluk çarpanı (canavarın giydiği zırhta et silikleşir, plaka kalır)
uniform float all_a = 1.0;       // tüm yüzeyin dolgunluk çarpanı (canavar bedenindeki ince enerji katmanı)
uniform vec4 yuz = vec4(0.0);     // tek parça derili canavarda başın yeri + yarıçapı (dünya): plaka orada açılır, yüz görünür
uniform float near_fade = 0.0;   // >0: kameraya bu mesafeden yakın yüzey noktalı şeffaflaşır (oyuncunun kendi zırhlı canavarı)
uniform float vcol = 1.0;        // 0: gövde ağı (köşe rengi tür taşımaz, hepsi chakra eti)

float hash(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float vnoise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), u.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), u.x), u.y);
}

varying vec3 wp;
varying vec3 rest;
varying vec3 op;
varying vec3 on;
varying float kind;
varying float tone;
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	rest = CUSTOM0.xyz;
	op = dot(rest, rest) > 0.000001 ? rest : VERTEX;
	on = NORMAL;
	kind = force_kind > 0.0 ? force_kind : mix(1.0, COLOR.r, vcol);
	tone = mix(1.0, COLOR.g, vcol);
}

void fragment() {
	if (cut_y > 0.0 && rest.y > 0.0001 && rest.y < cut_y) discard;
	if (wp.y < ground_y) discard;
	if (near_fade > 0.0) {
		float nk = smoothstep(near_fade * 0.55, near_fade, length(VERTEX));
		if (nk < 0.85 && fract(dot(FRAGCOORD.xy, vec2(0.0671, 0.00583)) * 52.98) > nk * 0.9 + 0.1) discard;
	}
	float ndv = clamp(abs(dot(normalize(NORMAL), VIEW)), 0.0, 1.0);
	float rim = pow(1.0 - ndv, 2.2);
	float tt = TIME * flow_speed;
	// enerji akışı ve akan eş-yükselti çizgileri (önceki sürümün boyaması: dünya uzayında, yukarı akar)
	float flow = vnoise(wp.xz * 0.6 + vec2(0.0, -tt * 1.4) + wp.y * 0.4) * 0.6 + vnoise(wp.xy * 1.7 - vec2(tt * 0.8, tt * 2.0)) * 0.4;
	float n2 = vnoise(wp.xy * 0.9 + vec2(wp.z * 0.7, -tt * 0.6)) * 0.6 + vnoise(wp.zy * 1.9 + vec2(tt * 0.3, -tt * 1.1)) * 0.4;
	float lines = clamp(1.0 - smoothstep(0.02, 0.09, abs(fract(n2 * 6.0) - 0.5)), 0.0, 1.0);
	float flick = 0.85 + 0.15 * sin(tt * 9.0 + wp.y * 2.0);
	float fill = 0.5;       // iç dolgu: enerji gibi yarı saydam
	float bright = 0.0;
	float k2 = 0.0;         // ikinci renge kayma
	if (kind < 0.3) {            // koyu oyuk (göz çukuru, ağız içi, başlık gölgesi)
		vec3 bgd = texture(scr, SCREEN_UV).rgb;
		ALBEDO = mix(bgd, col.rgb * 0.1, 0.92);
	} else {
		if (kind < 0.5) {        // açık çizgi (sarmal, kenar şeridi, mücevher): ikinci renk, parlak
			k2 = 1.0;
			bright = 0.75;
			fill = 0.92;
			lines = 0.0;
		} else if (kind < 0.7) { // kemik: ikinci renge yakın, dolgun
			k2 = 0.7;
			bright = 0.45;
			fill = 0.88;
			lines *= 0.4;
		} else if (kind < 0.9) { // zırh plakası: lamel çizgileri akan çizgilere eklenir
			vec3 an = abs(normalize(on));
			float u = an.y > 0.8 ? op.x : (an.z > an.x ? op.x : op.z);
			float v = an.y > 0.8 ? op.z : op.y;
			float ch = 0.17 * grid_k, cw = 0.044 * grid_k;
			float fv = fract(v / ch);
			float fu = fract(u / cw);
			float dv = min(fv, 1.0 - fv) * ch, du = min(fu, 1.0 - fu) * cw;
			float wv = max(0.0045 * grid_k, fwidth(v) * 1.1), wu = max(0.0045 * grid_k, fwidth(u) * 1.1);
			float grid = max(1.0 - smoothstep(0.0, wv, dv), 1.0 - smoothstep(0.0, wu, du));
			grid *= clamp(0.012 * grid_k / max(fwidth(u), 0.0001), 0.0, 1.0);   // uzakta ızgara kırpışmasın
			lines = max(lines * 0.5, grid);
			fill = 0.62;
		}
		// anime boyaması (2026-12-22, referans _tmp/sus/ref): içi koyu ve yarı saydam, lekeli; kenarda keskin parlak kontur bandı,
		// onun içinde ince orta ton bandı. Yumuşak geçiş yok: bantlar smoothstep ile dar.
		if (kind >= 0.9) { lines *= 0.25; }   // chakra eti: animede temiz, kas çizgisi geometriden
		float e1 = 1.0 - ndv;
		float edge = smoothstep(0.58, 0.64, e1);
		float mid = smoothstep(0.34, 0.39, e1) * (1.0 - edge);
		float mott = step(0.56, vnoise(wp.xy * 0.22 + vec2(wp.z * 0.3, -tt * 0.25)) * 0.65 + vnoise(wp.zy * 0.5 - vec2(tt * 0.15, tt * 0.4)) * 0.35);
		vec3 deep = col.rgb * (0.66 - 0.12 * mott) * mix(1.0, tone, 0.6);
		vec3 lit = mix(col.rgb, rim_col.rgb, 0.35 + k2 * 0.4) * 1.05;
		vec3 hi = mix(rim_col.rgb, vec3(1.0), 0.42) * (1.35 + bright * 0.4) * glow;
		vec3 c = mix(deep, lit, mid * 0.85 + k2 * 0.25);
		c = mix(c, hi, clamp(edge + lines * 0.85, 0.0, 1.0));
		c *= flick;
		float a = fill * 0.74 + mott * 0.05 + mid * 0.18 + edge * 0.6 + lines * 0.5;
		a = a * mix(0.6, 1.0, clamp(density, 0.0, 1.0)) + (density - 1.0) * 0.12;
		vec3 bg = texture(scr, SCREEN_UV).rgb;
		a *= all_a * (kind >= 0.9 ? flesh_a : 1.0);
		if (yuz.w > 0.0) a *= mix(0.12, 1.0, smoothstep(yuz.w * 0.85, yuz.w * 1.1, distance(wp, yuz.xyz)));
		ALBEDO = mix(bg, c, clamp(a, 0.04, 0.96));
	}
}
