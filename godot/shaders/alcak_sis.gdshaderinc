// Alçak sis tabakası (Ame): yoğunluk yükseldikçe üstel azalır, bakış çizgisi boyunca toplanır -> yakın çevre açık, sokak dipleri
// sisli, kule tepeleri sisin üstünde. alcak.x yoğunluk (0 = kapalı), y taban kotu, z yükseklik ölçeği, w yakında açık kalan uzaklık.
uniform vec4 alcak = vec4(0.0);

float alcak_sis(vec2 uv, float d, mat4 inv_proj, mat4 inv_view, vec3 kam) {
	vec4 v = inv_proj * vec4(uv * 2.0 - 1.0, max(d, 1e-6), 1.0);
	vec3 yon = mat3(inv_view) * (v.xyz / v.w);
	float L = min(length(yon), 2600.0);
	yon = normalize(yon);
	float t = L - alcak.w;
	if (t <= 0.0) {
		return 0.0;
	}
	vec3 p = kam + yon * alcak.w;
	vec3 q = kam + yon * L;
	// tabakanın üstü dümdüz çizgi olmasın: geniş, yavaş dalga
	float dal = (sin(q.x * 0.011 + TIME * 0.05) + sin(q.z * 0.014 - TIME * 0.04 + q.x * 0.005)) * 3.0;
	float ry = exp(-max(p.y - alcak.y - dal, -4.0) / alcak.z);
	float rq = exp(-max(q.y - alcak.y - dal, -4.0) / alcak.z);
	float fark = q.y - p.y;
	float yol = abs(fark) < 0.6 ? (ry + rq) * 0.5 * t : (ry - rq) * alcak.z * t / fark;   // iki uç arasındaki tam toplam
	return 1.0 - exp(-alcak.x * max(yol, 0.0));
}
