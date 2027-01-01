// YENİ DÜNYA zemin (Blender biyom dokuları). Karışım: köşe rengi R = orman zemini, G = toprak yol, B = çakıl / ıslak kıyı,
// A = yosun (0 = yok); kalan = kısa çimen. Kenar geçişi yükseklik dokusuyla (çimen yolun taşlarının arasına sızar, düz bulanık geçiş yok).
// Tekrar gizleme: iki ölçekli örnek + büyük ölçekli ton lekesi. Dik yamaçta (>35°) ayrı kaya dokusu.
shader_type spatial;
render_mode diffuse_burley;   // binalarla aynı ışık (çizgi film tonlaması zemini düz / kaymak gösteriyordu)

global uniform float g_wet;
uniform sampler2D t_grass : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_forest : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_path : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_gravel : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_moss : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D t_rock : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D h_grass : filter_linear_mipmap, repeat_enable;
uniform sampler2D h_path : filter_linear_mipmap, repeat_enable;
uniform sampler2D h_gravel : filter_linear_mipmap, repeat_enable;
uniform sampler2D n_path : hint_normal, filter_linear_mipmap, repeat_enable;
uniform float tile = 5.0;
// Konoha'ya özel Blender zemin dokuları (ground_konoha_tex.py): her gün yürünen, kirli, çiğnenmiş zemin
uniform sampler2D k_grass : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D k_grass_h : filter_linear_mipmap, repeat_enable;
uniform sampler2D k_dirt : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D k_dirt_h : filter_linear_mipmap, repeat_enable;
uniform sampler2D k_grime : filter_linear_mipmap, repeat_enable;
uniform bool k_on = false;
uniform sampler2D k_road : source_color, filter_linear_mipmap_anisotropic, repeat_enable;   // Blender örnek sokak (onaylı 2026-12-15) boyalı toprak yol
uniform sampler2D k_lawn : source_color, filter_linear_mipmap_anisotropic, repeat_enable;   // aynı örneğin boyalı çimeni
uniform float bump = 0.3;   // anime ile gerçekçi arası (kullanıcı 2026-12-15 "ortasını bulmak lazım")
// eğimli yerde (nehir kıyısı, set yamacı) tepeden yansıtma uzar / kayar: üç yönden yansıt
vec3 tri(sampler2D t, vec3 p, vec3 n, float sc) {
	vec3 w = pow(abs(n), vec3(4.0)); w /= (w.x + w.y + w.z);
	return texture(t, p.zy / sc).rgb * w.x + texture(t, p.xz / sc).rgb * w.y + texture(t, p.xy / sc).rgb * w.z;
}
float trih(sampler2D t, vec3 p, vec3 n, float sc) {
	vec3 w = pow(abs(n), vec3(4.0)); w /= (w.x + w.y + w.z);
	return texture(t, p.zy / sc).r * w.x + texture(t, p.xz / sc).r * w.y + texture(t, p.xy / sc).r * w.z;
}

varying vec3 wp;
varying vec3 wn;

float h21(vec2 p) { uvec2 q = uvec2(ivec2(round(p * 8.0)));   // tam sayı karma: sin() yuvarlama farkı hücre sınırında çizgi bırakıyordu
	uint n = q.x * 1597334677u ^ q.y * 3812015801u; n = (n ^ (n >> 15u)) * 2246822519u; n ^= n >> 13u; n *= 3266489917u; n ^= n >> 16u;
	return float(n >> 8u) / 16777216.0; }
float vn(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }

vec3 tex2(sampler2D s, vec2 p) {
	// iki ölçek, ikincisi döndürülmüş: tekrar deseni kırılır
	vec2 q = mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)) * p * 0.37 + 0.31;
	return mix(texture(s, p).rgb, texture(s, q).rgb, 0.35);
}


// --- Konoha sokakları (keskin, piksel başı): test_konoha_bl.gd _street ile aynı geometri ---
uniform vec2 cc = vec2(0.0, -700.0);
uniform vec2 wall_c = vec2(0.0, -60.0);
uniform float wall_r = 800.0;
uniform float cliff_z = -700.0;
uniform vec2 hill = vec2(-470.0, -160.0);
uniform vec4 uch = vec4(-310.0, 330.0, 32.0, 205.0);
uniform float arcs[6];
uniform sampler2D yol_map : filter_linear, repeat_disable;   // yol ağı: kenardan içeri mesafe (m), 1 m ızgara, konoha_bl.gd _yol_kur
uniform float br[8];
uniform int br_n = 0;
uniform float stair_a[5];
uniform bool streets_on = false;
// yol planı yapılara uyar (test_konoha_bl _plan_links): yapı izinde yol yok, yapıya patika; arena halka yolu + kapı meydanı
uniform vec2 arena_c = vec2(1e6, 1e6);
uniform vec2 arena_gate = vec2(1e6, 1e6);
uniform vec4 lk_rect[64];
uniform vec4 lk_seg[64];
uniform int lk_n = 0;

float river_x(float z) { return 380.0 + 40.0 * sin(z / 150.0) + smoothstep(-200.0, 700.0, z) * 30.0; }
float ana_x(float z) { return 26.0 * sin(3.14159265 * (clamp(z, -430.0, 740.0) - 740.0) / 390.0); }

// x: kenardan içeri mesafe (>0 sokak), y: sokak boyunca koordinat, z: 1 = kesme taş döşeme, w: yarı genişlik
void cand(inout vec4 best, float inside, float along, float paved, float hw) { if (inside > best.x) best = vec4(inside, along, paved, hw); }

vec4 street(vec2 p) {
	vec4 best = vec4(-1e9, 0.0, 0.0, 1.0);
	float x = p.x; float z = p.y;
	float d = distance(p, cc);
	float ang = atan(p.x - cc.x, p.y - cc.y);
	for (int i = 0; i < 6; i++) {
		float r = arcs[i];
		cand(best, 3.0 - abs(d - (r - 6.0)), ang * d, 0.0, 3.0);
		if (r > 280.0) cand(best, 2.5 - abs(d - (r - 26.0)), ang * d, 0.0, 2.5);
	}
	cand(best, 3.0 - abs(d - 526.0), ang * d, 0.0, 3.0);
	float dxu = x - river_x(z);
	bool in_u = z > uch.x - 2.0 && z < uch.y + 2.0 && dxu > uch.z - 2.0 && dxu < uch.w + 2.0;
	if (z > uch.y - 18.0 && z < uch.y + 18.0) cand(best, 4.0 - abs(dxu - 116.5), z, 0.0, 4.0);
	float hd = distance(p, hill);
	if (d > 530.0 && (!in_u || (dxu > uch.z + 1.0 && dxu < uch.w - 4.0 && z > uch.x + 4.0)) && hd > 104.0) {
		cand(best, textureLod(yol_map, (p + vec2(800.5, 700.5)) / vec2(1601.0, 1461.0), 0.0).r, ang * d, 0.0, 3.6);
	}
	if (z > cliff_z + 10.0 && distance(p, wall_c) < wall_r - 4.0) {
		float dr = abs(x - river_x(z));
		bool at_br = false;
		for (int i = 0; i < br_n; i++) { if (abs(z - br[i]) < 4.5) at_br = true; }
		if (dr < 19.5 && (!at_br || dr < 15.0)) best.x = -1e9;   // köprü hizasında da nehir yatağı yol değil
		cand(best, 2.0 - abs(dr - 21.5), z, 0.0, 2.0);
	}
	cand(best, 3.1 - abs(hd - 101.0), atan(x - hill.x, z - hill.y) * 101.0, 0.0, 3.1);
	if (z > hill.y + 95.0 && z < hill.y + 140.0) cand(best, 4.0 - abs(x - hill.x), z, 0.0, 4.0);
	vec2 pq = vec2(x / 1.6, z - (cc.y + 250.0));
	if (60.0 - length(pq) > 0.0) cand(best, 60.0 - length(pq) + 50.0, 0.0, 2.0, 60.0);   // meydan: en üstte, dünya koordinatlı döşeme
	for (int i = 0; i < 5; i++) {
		float a = stair_a[i];
		vec2 q = p - cc;
		float pr = dot(q, vec2(sin(a), cos(a)));
		if (pr > 265.0 && pr < 530.0) cand(best, 4.6 - abs(dot(q, vec2(cos(a), -sin(a)))), pr, 1.0, 4.6);
	}
	float da = distance(p, arena_c);
	if (da < 64.0) best.x = -1e9;
	else cand(best, 3.2 - abs(da - 68.0), atan(x - arena_c.x, z - arena_c.y) * 68.0, 0.0, 3.2);
	cand(best, 14.0 - distance(p, arena_gate), 0.0, 2.0, 14.0);
	for (int i = 0; i < lk_n; i++) {
		vec4 r = lk_rect[i];
		if (x > r.x + 1.0 && x < r.z - 1.0 && z > r.y + 1.0 && z < r.w - 1.0) best.x = -1e9;
	}
	for (int i = 0; i < lk_n; i++) {
		vec4 sg = lk_seg[i];
		vec2 a = sg.xy; vec2 ab = sg.zw - sg.xy;
		float L2 = dot(ab, ab);
		if (L2 < 0.01) continue;
		float t = clamp(dot(p - a, ab) / L2, 0.0, 1.0);
		cand(best, 1.6 - distance(p, a + ab * t), t * sqrt(L2), 0.0, 1.6);
	}
	if (distance(p, wall_c) > wall_r - 3.0) best.x = -1e9;
	return best;
}

// kesme taş döşeme: şaşırtmalı sıra, derz, taş başına ton
vec3 slabs(vec2 q, vec3 grit) {
	vec2 s = vec2(0.85, 0.52);
	float row = floor(q.y / s.y);
	vec2 c = vec2(floor(q.x / s.x + row * 0.5), row);
	vec2 f = vec2(fract(q.x / s.x + row * 0.5) * s.x, fract(q.y / s.y) * s.y);
	float e = min(min(f.x, s.x - f.x), min(f.y, s.y - f.y));
	float t = h21(c);
	vec3 st = vec3(0.72, 0.67, 0.58) * (0.78 + 0.3 * t) * mix(vec3(1.0), vec3(1.06, 1.0, 0.9), h21(c + 7.0));   // sıcak, taş taş farklı (kaymak açık değil)
	st *= mix(0.78, 1.12, dot(grit, vec3(0.333)) * 1.6);
	st *= mix(0.9, 1.04, vn(q * 0.08));
	// yıpranma: taş başına kir lekesi, ince çatlak, derzde yosun / ot
	st *= mix(1.0, 0.82, smoothstep(0.55, 0.85, vn(q * 0.9 + t * 13.0)) * step(0.55, h21(c + 3.0)));
	float crk = smoothstep(0.035, 0.0, abs(f.x * 0.6 - f.y + (t - 0.5) * 0.4)) * step(0.8, h21(c + 11.0));
	st *= 1.0 - crk * 0.45;
	vec3 grout = mix(vec3(0.36, 0.34, 0.30), vec3(0.30, 0.38, 0.20), smoothstep(0.4, 0.7, vn(q * 0.6)));
	return mix(grout, st, smoothstep(0.025, 0.07, e + (h21(c + 5.0) > 0.9 ? -0.05 : 0.0)));
}

// Konoha sokağı: açık kum toprak, geniş yumuşak lekeler + ince benek (renkler onaylı örnek mahalleden: d9c19a / cdb28a / bfa27b)
vec3 kum(vec2 p) {
	float a = vn(p / 11.0) * 0.65 + vn(p / 4.3 + 19.0) * 0.35;
	vec3 c = mix(vec3(0.610, 0.445, 0.254), vec3(0.694, 0.533, 0.323), smoothstep(0.44, 0.50, a));
	c = mix(c, vec3(0.521, 0.361, 0.198), smoothstep(0.66, 0.70, vn(p / 7.0 + 41.0) * 0.75 + vn(p / 1.9) * 0.25));
	float b = vn(p * vec2(1.3, 2.1)) * 0.6 + vn(p * vec2(3.7, 5.3) + 7.0) * 0.4;
	return c * (1.0 - 0.09 * smoothstep(0.55, 0.60, b) - 0.07 * smoothstep(0.68, 0.72, b) + 0.06 * smoothstep(0.36, 0.30, b));
}

void vertex() {
	wp = VERTEX;   // köyün YEREL koordinatı (sokak / çizgi verisi yerel; oyunda köy kökü dünyada kaydırılmış)
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	float puddle = 0.0;
	vec2 uv = wp.xz / tile;
	vec3 g = k_on ? mix(tex2(k_lawn, wp.xz / 3.1), tri(k_lawn, wp, wn, 3.0), smoothstep(0.85, 0.6, wn.y)) : tex2(t_grass, uv);   // düzde döndürülmüş ikinci ölçek: döşeme ızgarası görünmez
	if (k_on) g = mix(g, vec3(dot(g, vec3(0.333))), 0.18) * 0.95;   // oyun ton eşlemesi Blender AgX'ten doygun: örnekle eşle
	float big = vn(wp.xz / 60.0) * 0.6 + vn(wp.xz / 17.0) * 0.4;
	g *= mix(0.88, 1.1, big);
	g = mix(g, g * vec3(1.06, 1.0, 0.82), smoothstep(0.62, 0.8, vn(wp.xz / 35.0 + 9.0)) * 0.6);   // güneşte sararmış lekeler
	vec3 col = g;
	if (streets_on) {
		col *= mix(0.86, 1.08, vn(wp.xz * 0.7 + 3.0));
		float worn = smoothstep(0.68, 0.86, vn(wp.xz * 0.12 + 17.0)) * (k_on ? 0.0 : 0.8);
		col = mix(col, vec3(0.55, 0.47, 0.34) * mix(0.8, 1.1, vn(wp.xz * 2.0)), worn * smoothstep(0.3, 0.7, vn(wp.xz * 1.3)));
		col = mix(col, col * vec3(1.15, 1.05, 0.7), smoothstep(0.7, 0.9, vn(wp.xz * 0.5 + 51.0)) * 0.5);
		vec2 fc = floor(wp.xz * 3.0);
		float fl = step(0.985, h21(fc)) * smoothstep(0.3, 0.1, length(fract(wp.xz * 3.0) - 0.5));
		col = mix(col, mix(vec3(0.95, 0.92, 0.85), vec3(0.95, 0.85, 0.35), h21(fc + 1.0)), fl);
	}
	float hg = texture(h_grass, uv).r;
	// yükseklik tabanlı karışım: w (köşe ağırlığı) + doku yüksekliği farkı
	float wf = COLOR.r;
	float wpth = COLOR.g;
	float wgr = COLOR.b;
	float wms = COLOR.a;
	vec3 f = tex2(t_forest, uv * 0.8);
	f = mix(f * 1.15, g * 0.8, 0.3);   // orman zemini: çimenle bağlı, koyu kahve leke olmasın
	col = mix(col, f, smoothstep(0.4, 0.6, wf + (0.5 - hg) * 0.3));
	vec3 ms = tri(t_moss, wp, wn, tile);
	col = mix(col, ms, smoothstep(0.4, 0.6, wms + (0.5 - hg) * 0.3));
	float hp = texture(h_path, uv * 0.9).r;
	vec3 pth = tri(t_path, wp, wn, tile / 0.9);
	col = mix(col, pth, smoothstep(0.42, 0.58, wpth + (hp - hg) * 0.35));
	float hv = texture(h_gravel, uv * 1.4).r;
	vec3 gv = k_on ? tri(k_dirt, wp, wn, 3.0) * 1.1 : tri(t_gravel, wp, wn, tile / 1.4);   // nehir kıyısı: çakıllı ıslak toprak
	col = mix(col, gv, smoothstep(0.42, 0.58, wgr + (hv - hg) * 0.4));
	// dik yamaç: kaya
	float steep = smoothstep(0.78, 0.66, wn.y);
	vec3 rk = tri(t_rock, wp, wn, 8.0);
	col = mix(col, rk, steep);
	if (streets_on && wp.z < cliff_z + 30.0 && wp.z > cliff_z - 60.0 && wp.y > 31.0 && wn.y < 0.97) {
		// Hokage kayalığı yüzü: dikey çatlaklı okr kaya (kayalık modülleriyle aynı renk)
		float vx = wp.x * 0.35;
		float strata = vn(vec2(vx, wp.y * 0.02)) * 0.6 + vn(vec2(wp.x * 1.4, wp.y * 0.08)) * 0.4;
		vec3 ochre = mix(vec3(0.78, 0.6, 0.42), vec3(0.62, 0.45, 0.3), strata);
		float crack = smoothstep(0.06, 0.0, abs(fract(vx * 0.7 + vn(vec2(wp.y * 0.05, vx)) * 0.6) - 0.5) - 0.44);
		ochre *= 1.0 - crack * 0.5;
		ochre = mix(ochre, ochre * vec3(0.75, 0.85, 0.6), smoothstep(0.65, 0.85, vn(wp.xy * 0.15)) * 0.4);
		col = ochre;
	}
	if (streets_on) {
		vec4 s = street(wp.xz);
		float edge_n = (vn(wp.xz * 1.7) - 0.5) * 0.35;
		float inside = s.x;
		if (inside > (k_on ? -5.9 : -1.0)) {
			vec3 grit = tex2(t_gravel, uv * 2.2);
			vec3 road;
			float cov;
			if (s.z > 0.5) {
				vec2 q = s.z > 1.5 ? wp.xz : vec2(s.y, inside);
				road = slabs(q, grit);
				if (k_on) road *= mix(0.82, 1.0, texture(k_grime, wp.xz / 6.0).r) * mix(0.85, 1.0, texture(k_grime, wp.xz / 23.0 + 0.37).r);
				cov = smoothstep(-0.04, 0.04, inside);
			} else {
				// sıkıştırılmış toprak: açık bej, ortada iki hafif tekerlek izi, kenarda bordür taşı
				road = k_on ? kum(wp.xz)
					: mix(vec3(0.74, 0.64, 0.48), vec3(0.66, 0.56, 0.42), vn(wp.xz * 0.35)) * mix(0.7, 1.15, dot(grit, vec3(0.333)) * 1.5);
				float across = s.w - inside;   // merkezden uzaklık
				float rut = smoothstep(0.5, 0.0, abs(across - s.w * 0.45));
				if (!k_on) road *= 1.0 - rut * 0.12;
				// çamur / ıslak leke
				float mud = smoothstep(0.5, 0.75, vn(wp.xz * 0.22 + 31.0)) * 0.6 + smoothstep(0.7, 0.9, vn(wp.xz * 0.9)) * 0.4;
				road = mix(road, road * vec3(0.55, 0.47, 0.38), mud * (k_on ? 0.0 : 1.3));
				// çakıl taneleri
				vec2 pc = floor(wp.xz * 5.0);
				float peb = step(0.93, h21(pc)) * smoothstep(0.45, 0.2, length(fract(wp.xz * 5.0) - 0.5));
				if (!k_on) road = mix(road, vec3(0.5, 0.47, 0.42) * (0.8 + 0.4 * h21(pc + 2.0)), peb);
				// kenardan ve ortadan sızan ot
				float weed = smoothstep(0.62, 0.8, vn(wp.xz * 1.6 + 7.0)) * (smoothstep(1.4, 0.3, inside) + smoothstep(0.55, 0.0, abs(across)) * 0.5);
				road = mix(road, g * 0.85, weed * (k_on ? 0.0 : 0.85));
				// yol kenarı: düzensiz boylu, köşesi yuvarlak gri taş bordür; taş araları ot (referans: kullanıcı Konoha görseli)
				float sl = s.y / 0.58 + vn(vec2(s.y * 0.9, s.w)) * 0.8;
				float cell = floor(sl);
				float fx = fract(sl);
				float cw = mix(0.32, 0.5, h21(vec2(cell, s.w + 3.0)));
				if (!k_on && inside < cw && s.w > 2.2) {   // k_on: gerçek Blender bordür taşları dizilir (test_konoha_bl _kerbs)
					vec3 kerb = vec3(0.64, 0.62, 0.58) * (0.8 + 0.28 * h21(vec2(cell, s.w))) * mix(0.85, 1.05, vn(wp.xz * 6.0));
					float ex = min(fx, 1.0 - fx) * 0.58; float ey = min(inside, cw - inside);
					float rr = 0.06;
					float corner = length(max(vec2(rr) - vec2(ex, ey), vec2(0.0)));
					float stone = smoothstep(rr, rr - 0.025, corner) * step(0.0, ex - 0.012) * step(0.0, ey);
					road = mix(k_on ? mix(g * 0.9, road, 0.35) : vec3(0.38, 0.36, 0.32), kerb, stone);
				}
				cov = smoothstep(-0.05, 0.05, inside + (s.w > 2.2 ? 0.0 : edge_n));
				if (k_on) cov = smoothstep(-0.35, 0.35, inside + 2.4 + (vn(wp.xz / 6.5 + 3.0) - 0.5) * 5.0 + (vn(wp.xz * 0.9) - 0.5) * 1.6);   // kum evlerin dibine yayılır, kenarı düzensiz
			}
			col = mix(col, road, cov * (1.0 - steep));
			if (k_on && s.z < 0.5 && s.w > 2.2) {
				// su birikintisi: yol ortasında, gökyüzünü yansıtır (pürüzsüz, koyu-mavi)
				vec2 pq = wp.xz * 0.36;
				float pv = (vn(pq + 77.0) + vn(mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)) * pq * 1.6 + 13.0)) * 0.5 * 1.08 + vn(wp.xz * 1.4) * 0.05;   // iki döndürülmüş katman: yuvarlak birikinti (köşeli değil)
				float region = smoothstep(0.72, 0.78, vn(wp.xz * 0.045 + 13.0));   // birikintiler seyrek, yer yer
				float isl = smoothstep(0.12, 0.9, g_wet);   // yağmurla dolar, dinince kenardan ortaya kurur; kuru günde birikinti yok
				float pd = smoothstep(0.785, 0.80, pv + (isl - 1.0) * 0.12) * region * smoothstep(0.9, 1.6, inside) * cov * step(0.001, isl);
				float wet = smoothstep(0.72, 0.785, pv + (isl - 1.0) * 0.12) * region * smoothstep(0.9, 1.6, inside) * cov * step(0.001, isl);   // kenarında ıslak koyu halka
				col = mix(col, col * 0.72, wet * (1.0 - pd));
				float fres = pow(1.0 - clamp(dot(normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz), vec3(0.0, 1.0, 0.0)), 0.0, 1.0), 2.5);
				col = mix(col, mix(col * 0.5, vec3(0.42, 0.55, 0.72), clamp(fres * 0.4, 0.0, 0.4)), pd * 0.85);   // ıslak koyu toprak + hafif gök   // gök yansıması (bakış açısına göre)
				puddle = pd;
			}
		}
	}
	float road_w = 0.0;
	if (streets_on) { vec4 s2 = street(wp.xz); road_w = smoothstep(-0.05, 0.05, s2.x); }
	if (k_on) {
		col *= mix(0.88, 1.0, texture(k_grime, wp.xz / 9.0 + 0.5).r);   // genel kir / leke
		// kabartma: çimen / toprak yükseklik dokusundan dünya normali (yamaçta üç yönden)
		float e = 0.04;
		vec3 px = wp + vec3(e, 0.0, 0.0); vec3 pz = wp + vec3(0.0, 0.0, e);
		float h0 = mix(trih(k_grass_h, wp, wn, 4.0), trih(k_dirt_h, wp, wn, 4.0), road_w);
		float hx = mix(trih(k_grass_h, px, wn, 4.0), trih(k_dirt_h, px, wn, 4.0), road_w);
		float hz = mix(trih(k_grass_h, pz, wn, 4.0), trih(k_dirt_h, pz, wn, 4.0), road_w);
		vec3 nw = normalize(wn + vec3(-(hx - h0), 0.0, -(hz - h0)) * bump / e * 0.06);
		NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	}
	ALBEDO = col;
	ROUGHNESS = mix(0.95, 0.06, puddle);
	SPECULAR = mix(0.1, 0.6, puddle);
}
