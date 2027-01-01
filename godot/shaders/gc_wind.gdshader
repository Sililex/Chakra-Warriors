// YENİ DÜNYA zemin örtüsü (Blender gc_* modelleri, MultiMesh): renk köşe renginden (Blender'da boyandı),
// rüzgâr salınımı UV.y ağırlığıyla (0 = dip, 1 = uç; Blender modelinde öyle yazıldı). Örnek başına faz dünya konumundan.
shader_type spatial;
render_mode cull_disabled, diffuse_toon, specular_disabled;

uniform float sway = 0.12;
uniform float speed = 1.3;
uniform vec2 wind_dir = vec2(0.8, 0.6);
uniform float fade_far = 90.0;

void vertex() {
	vec3 wp = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float ph = dot(wp.xz, vec2(0.21, 0.17));
	float k = UV.y * UV.y;
	float g = sin(TIME * speed + ph) * 0.7 + sin(TIME * speed * 2.3 + ph * 1.7) * 0.3;
	float gust = 0.6 + 0.4 * sin(TIME * 0.35 + dot(wp.xz, wind_dir) * 0.02);
	VERTEX.xz += wind_dir * g * sway * k * gust;
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	// 2026-12-16 kullanıcı: "çimenler lamba gibi yanıp sönüyor": kartın kendi normali (yarısı) rüzgârla döndükçe ve arka
	// yüzde motorun ters çevirmesiyle keskin toon eşiğini bir aşıp bir geçemiyordu. Çimen = zemin: ışığı dünya yukarısından
	// (kamera / salınım / yüz değiştirmez), zeminle aynı tonda
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	ALBEDO = COLOR.rgb;
	// kontur efekti (outline_post) ince bitkiyi pürüzlülük < 0,06 işaretinden tanır: işaret yokken sallanan her tutama siyah
	// kontur çizilip siliniyordu (ölçüm 2026-12-16: kontur açık 525, kapalı 39 yanıp sönen piksel)
	ROUGHNESS = 0.02;
	float d = length(VERTEX);
	{ hd_k *= (hd_ken((fade_far) - (d))); }
	if (hd_k < 0.5) { discard; }
}
