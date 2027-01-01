// Saç maskesi: başlık (alın koruyucu, şapka, sarık...) bölgesinde saç başlığın dışına taşmasın.
// hm_xf: mesh yerel -> karakter model uzayı (Y yukarı, +Z yüz). Dilimler: y0..y1 arasında elips (merkez cx,cz; yarıçap rx,rz) dışı atılır.
// Düzlemler: dot(n, p) > d olan saç atılır (şapka/kapüşon içinde kalan saç zaten görünmez, dışarı taşan kesilir).
uniform bool hm_on = false;
uniform mat4 hm_xf = mat4(1.0);
uniform vec4 hm_slab0 = vec4(9.0, -9.0, 1.0, 1.0);   // y0, y1, rx, rz
uniform vec2 hm_c0 = vec2(0.0);
uniform vec4 hm_slab1 = vec4(9.0, -9.0, 1.0, 1.0);
uniform vec2 hm_c1 = vec2(0.0);
uniform vec2 hm_tilt = vec2(0.0);   // dilim eğimi (y / z): öndeki alın bandı arkaya doğru iner
uniform vec4 hm_plane0 = vec4(0.0, 1.0, 0.0, 99.0);
uniform vec4 hm_plane1 = vec4(0.0, 1.0, 0.0, 99.0);
// Koni (geniş şapka): tepe (x, y, z) + w = yarıçap/yükseklik oranı (0 = kapalı); hm_cone_b = (kenar y, iç pay)
uniform vec4 hm_cone = vec4(0.0, 0.0, 0.0, 0.0);
uniform vec2 hm_cone_b = vec2(99.0, 0.0);
uniform vec2 hm_press = vec2(0.0);   // bant saçı sıkar: şeridin üstünde saçın bu mesafede (m) içeri toplanması (0 = yalnız kes)
uniform float hm_ring[24];            // bandın kendi çevresi: merkezden (hm_rc) 24 yönde yarıçap
uniform vec2 hm_rc = vec2(0.0);
uniform vec4 hm_pt = vec4(0.0);        // sıkan bandın eğimi: dilim 0 (y/x, y/z), dilim 1 (y/x, y/z)
uniform float hm_uzak = 99.0;         // bandın bu kadar (m) dışından geçen saç serbest: yüksek at kuyruğu bandın arkasından iner
varying vec3 hm_p;

float hm_ring_at(vec2 q) {
	float k = (atan(q.y, q.x) + PI) / TAU * 24.0 - 0.5;
	int i = int(floor(k));
	return mix(hm_ring[(i + 24) % 24], hm_ring[(i + 25) % 24], fract(k));
}

bool hm_out_slab(vec3 p, vec4 s, vec2 c, float tl) {
	float y = p.y - tl * (p.z - c.y);
	if (y < s.x || y > s.y) return false;
	vec2 q = (p.xz - c) / s.zw;
	return dot(q, q) > 1.0;
}

bool hm_out_band(vec3 p, vec4 s, vec2 tl) {
	vec2 q = p.xz - hm_rc;
	float y = p.y - dot(tl, q);
	if (y < s.x || y > s.y) return false;
	float tas = length(q) - hm_ring_at(q);
	return tas > 0.004 && tas < hm_uzak;
}

bool hm_cut(vec3 p) {
	if (!hm_on) return false;
	return (hm_press.x <= 0.0 && hm_out_slab(p, hm_slab0, hm_c0, hm_tilt.x)) || (hm_press.y <= 0.0 && hm_out_slab(p, hm_slab1, hm_c1, hm_tilt.y))
		|| (hm_press.x > 0.0 && hm_out_band(p, hm_slab0, hm_pt.xy)) || (hm_press.y > 0.0 && hm_out_band(p, hm_slab1, hm_pt.zw))
		|| dot(hm_plane0.xyz, p) > hm_plane0.w || dot(hm_plane1.xyz, p) > hm_plane1.w
		|| (hm_cone.w > 0.0 && p.y > hm_cone_b.x && (p.y > hm_cone.y || length(p.xz - hm_cone.xz) > (hm_cone.y - p.y) * hm_cone.w - hm_cone_b.y));
}

// Bant saçı KESMEZ, SIKAR: banda yaklaşan saç yumuşakça bandın iç yüzüne toplanır, altından geçip yeniden açılır
// (yalnız kesilince bandın hemen üstündeki saç bandın dışına taşıp bere kenarı gibi duruyordu)
vec3 hm_squeeze(vec3 p, vec4 s, float f, vec2 tl) {
	if (f <= 0.0) return p;
	vec2 q = p.xz - hm_rc;
	float y = p.y - dot(tl, q);
	float w = y > s.y ? 1.0 - smoothstep(0.0, f, y - s.y) : (y < s.x ? 1.0 - smoothstep(0.0, f * 0.35, s.x - y) : 1.0);
	float l = length(q);
	float r = hm_ring_at(q);
	if (w <= 0.0 || l <= r) return p;
	w *= 1.0 - smoothstep(hm_uzak * 0.55, hm_uzak, l - r);
	p.xz = hm_rc + q / l * mix(l, r, w);
	return p;
}

vec3 hm_vertex(vec3 v) {
	if (!hm_on || hm_press.x + hm_press.y <= 0.0) return v;
	vec3 o = (hm_xf * vec4(v, 1.0)).xyz;
	vec3 p = hm_squeeze(hm_squeeze(o, hm_slab0, hm_press.x, hm_pt.xy), hm_slab1, hm_press.y, hm_pt.zw);
	return v + inverse(mat3(hm_xf)) * (p - o);
}
