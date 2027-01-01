shader_type spatial;
// 2026-12-21: yaprak kartı. Işık kartın kendi normalinden değil, tacın ortasından dışa bakan yönden alınır:
// kart normali kareden kareye kümeyi aydınlık / karanlık arasında atlatıyordu (ölçüm). Gölge almaz (taç gölgesi yere düşer).
render_mode cull_disabled, specular_disabled, shadows_disabled;
uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_disable;
uniform float tac_y = 4.0;
uniform vec2 tac_xz = vec2(0.0);   // taç ortasının yatay yeri (ham yüklenen çit / çalı sırasında örgü ortası)
uniform float esik = 0.5;
uniform bool hazir_n = false;   // malzeme başına tek parça model: taç yönü köşe normaline işlenmiş (tools/glb_tek_parca.py)
varying vec3 tac_n;
varying vec3 v_dunya;
varying flat float v_kamera;   // 1 = oyuncunun kamerası; gölge çiziminde 0 (orada göz ışığın kendisi: ışıktan oyuncuya tünel açılıp yerde aydınlık oval kalıyordu)
// oyuncu (göğüs hizası; w = 1 etkin): kamera -> oyuncu çizgisinin çevresindeki yapraklar noktalı olarak açılır
// (2026-12-21 kullanıcı: "ağaçlarda Ctrl ile atlarken hiçbir şey göremiyorum, çalılar ekranı kapatıyor")
global uniform vec4 g_odak;
void vertex() {
	vec3 d = hazir_n ? NORMAL : VERTEX - vec3(tac_xz.x, tac_y, tac_xz.y);
	v_dunya = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_kamera = distance(INV_VIEW_MATRIX[3].xyz, MAIN_CAM_INV_VIEW_MATRIX[3].xyz) < 0.05 ? 1.0 : 0.0;
	tac_n = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(normalize(d + vec3(0.0001)), 0.0)).xyz);
}
void fragment() {
	vec4 c = texture(tex, UV);
	ALBEDO = c.rgb * COLOR.rgb;
	ALPHA = c.a;
	ALPHA_SCISSOR_THRESHOLD = esik;
	if (g_odak.w > 0.5 && v_kamera > 0.5) {
		vec3 k = INV_VIEW_MATRIX[3].xyz;
		vec3 d = g_odak.xyz - k;
		float L = length(d);
		float t = clamp(dot(v_dunya - k, d) / max(L * L, 0.001), 0.0, 1.0);
		float r = length(v_dunya - (k + d * t));
		// boru: kameraya yakın uçta 1.6 m, oyuncuda 1.1 m; oyuncunun arkası (t = 1) açılmaz
		float ac = (1.0 - smoothstep(mix(1.6, 1.1, t) * 0.7, mix(1.6, 1.1, t), r)) * (1.0 - smoothstep(0.88, 0.97, t));
		ac = max(ac, 1.0 - smoothstep(0.8, 1.6, length(v_dunya - k)));   // kameranın dibindeki yaprak
		float dz = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))));
		if (ac > dz) {
			discard;
		}
	}
	NORMAL = tac_n;
}
void light() {
	float w = clamp(dot(tac_n, LIGHT) * 0.55 + 0.45, 0.0, 1.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * w / PI;
}
