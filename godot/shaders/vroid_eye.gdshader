// VRoid iris: göz rengi + dōjutsu desenleri (iki göz aynı dokuda: sol yarı / sağ yarı)
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque;
// iris göz beyazının hemen önünde: hafif öne çekilerek sıralama sorunsuz
#include "res://shaders/mangekyo.gdshaderinc"
#include "res://shaders/dojutsu_goz.gdshaderinc"
#include "res://shaders/yuz_sekil.gdshaderinc"

uniform sampler2D tex : source_color, filter_linear_mipmap, hint_default_white;
uniform vec4 eye_color : source_color = vec4(0.3, 0.5, 0.9, 1.0);
uniform int dojutsu = 0;
uniform int sage_eyes = 0;
uniform int beast_eyes = 0;   // canavar gözü (BeastEyes): 1 dikey yarık (tilki/kedi) 2 yatay çubuk (at/öküz) 3 küçük yuvarlak (kaplumbağa/sümüklü)
                              // 4 Shukaku (yıldız bebek + dört nokta) 5 böcek peteği 6 On Kuyruk (halkalar + tomoe) 7 Baryon (yarık + koyu kızıl)
uniform vec4 beast_iris : source_color = vec4(1.0, 0.55, 0.1, 1.0);
uniform vec4 beast_iris_l : source_color = vec4(1.0, 0.55, 0.1, 1.0);
uniform float beast_isik = 0.0;
uniform int tomoe = 3;
uniform int dojutsu_l = 0;
uniform int tomoe_l = 3;
uniform vec4 ms_r_a = vec4(0.0, 3.0, 1.5, 0.5);
uniform vec4 ms_r_b = vec4(0.22, 0.0, 0.0, 0.6);
uniform vec4 ms_l_a = vec4(0.0, 3.0, 1.5, 0.5);
uniform vec4 ms_l_b = vec4(0.22, 0.0, 0.0, 0.6);
uniform vec4 ms_col_r : source_color = vec4(0.9, 0.05, 0.06, 1.0);
uniform vec4 ms_col_l : source_color = vec4(0.9, 0.05, 0.06, 1.0);
uniform vec4 ms_r_c = vec4(0.0, 0.0, 0.0, 1.0); uniform vec4 ms_r_a2 = vec4(0.0); uniform vec4 ms_r_b2 = vec4(0.0); uniform vec4 ms_r_c2 = vec4(0.0, 0.0, 0.0, 1.0); uniform vec4 ms_r_a3 = vec4(0.0); uniform vec4 ms_r_b3 = vec4(0.0); uniform vec4 ms_r_c3 = vec4(0.0, 0.0, 0.0, 1.0);   // ek desen katmanları (b.y = 0 kapalı)
uniform vec4 ms_l_c = vec4(0.0, 0.0, 0.0, 1.0); uniform vec4 ms_l_a2 = vec4(0.0); uniform vec4 ms_l_b2 = vec4(0.0); uniform vec4 ms_l_c2 = vec4(0.0, 0.0, 0.0, 1.0); uniform vec4 ms_l_a3 = vec4(0.0); uniform vec4 ms_l_b3 = vec4(0.0); uniform vec4 ms_l_c3 = vec4(0.0, 0.0, 0.0, 1.0);
uniform vec2 iris_c_r = vec2(0.255, 0.52);   // dokuda sağ göz irisi merkezi
uniform vec2 iris_c_l = vec2(0.745, 0.52);
uniform vec2 iris_rad = vec2(0.085, 0.2);     // iris yarıçapı (u, v)
uniform float hit_flash = 0.0;
uniform float kapi_ak = 0.0;   // Yaşam Kapısı ve üstü: gözbebekleri silinir (altındaki göz akı görünür)
uniform float simple_hl = 0.0;   // 1: dokudaki süslü (yıldız/artı) parıltılar iris rengine karışır, yerine yuvarlak tek anime parlaması (VRoid kadın yüzü)
uniform vec3 eye_c_r = vec3(-0.032, 1.62, 0.08);
uniform vec3 eye_c_l = vec3(0.032, 1.62, 0.08);
uniform float iris_r3 = 0.011;
uniform float dj_ak = 0.0;   // 1: dōjutsu deseni göz akı yüzeyinde tek parça çizilir (vroid_sclera), iris parçası hiç çizilmez
uniform vec2 iris_r2 = vec2(0.0);   // iris yarı en/boy (model uzayı); >0 ise desen gerçek iris geometrisine oturur
varying vec3 lp;

void vertex() {
	lp = VERTEX;
	VERTEX.xy += ifade2.yz;   // bakış
}

// Rinnegan: model uzayında göz merkezinden ince, eşit aralıklı halkalar — iris ve göz akı kesintisiz (referans: Sasuke/Nagato)
// 2026-12-06 (Discord referansı, kullanıcı onayıyla): siyah bebek, koyu mor iç disk, dışında geniş aralıklı kalın siyah halkalar.
// Ölçüler referans gözden (yarı yükseklik 250 px, yarı genişlik 410 px) oyun gözüne (85 x 235 px, ir ~ yarı yükseklik) oranlandı:
// bebek 0.24 ir, iç disk 0.62 ir, halka aralığı 0.72 ir, çizgi 0.08 ir (ilk denemede 0.36 hâlâ sıktı) -> göz yarısında 4-5 halka (eskiden 10-12 ince halka).

void fragment() {
	vec4 tx = texture(tex, UV);
	vec4 c = tx;
	float eye_side = UV.x > 0.5 ? 1.0 : -1.0;
	vec2 iq = (UV - (UV.x > 0.5 ? iris_c_l : iris_c_r)) / iris_rad;
	{
		float l = dot(tx.rgb, vec3(0.3, 0.59, 0.11));
		// VRoid iris: kahverengi doku -> oyuncunun göz rengi (parlak vurgu korunur)
		float hl = smoothstep(0.75, 0.95, l) * (1.0 - simple_hl);
		float lu = mix(l, min(l, 0.5), simple_hl);
		c = vec4(mix(eye_color.rgb * (0.35 + lu * 1.5), tx.rgb, hl), tx.a);
		if (simple_hl > 0.5) {
			float hd = length((iq - vec2(-0.32, -0.34)) * vec2(1.0, 0.85));
			c.rgb = mix(c.rgb, vec3(1.0), 1.0 - smoothstep(0.17, 0.22, hd));
		}
		int dk = dj_tur(eye_side > 0.0 ? dojutsu_l : dojutsu, sage_eyes, beast_eyes);
		int tm = eye_side > 0.0 ? tomoe_l : tomoe;
		if (dk == 6) {
			// rinnegan: tüm iris yüzeyi lila, eşmerkezli halkalar (dokudaki asıl iris/bebek görünmez), küçük bebek
			c = vec4(rinne_col(lp, lp.x > 0.0 ? eye_c_l : eye_c_r, iris_r3 * 0.72), tx.a);
		} else if (dk > 0) {
			vec2 q = iq;
			float daa = fwidth(length(q)) * 0.75 + 0.002;
			float mm = 0.0;
			vec3 mbase = (eye_side > 0.0 ? beast_iris_l : beast_iris).rgb;
			if (dk == 4 || dk == 5) {
				vec4 ma = eye_side > 0.0 ? ms_l_a : ms_r_a;
				vec4 mb = eye_side > 0.0 ? ms_l_b : ms_r_b;
				mbase = (eye_side > 0.0 ? ms_col_l : ms_col_r).rgb;
				mm = step(0.5, ms_full(q, ma, mb, eye_side > 0.0 ? ms_l_c : ms_r_c, eye_side > 0.0 ? ms_l_a2 : ms_r_a2, eye_side > 0.0 ? ms_l_b2 : ms_r_b2, eye_side > 0.0 ? ms_l_c2 : ms_r_c2, eye_side > 0.0 ? ms_l_a3 : ms_r_a3, eye_side > 0.0 ? ms_l_b3 : ms_r_b3, eye_side > 0.0 ? ms_l_c3 : ms_r_c3, TIME));
			}
			c = vec4(dj_iris(dk, q, daa, tm, mbase, mm, 1.0), 1.0);
			if (beast_eyes > 0) c.rgb *= 1.0 + beast_isik;
		}
	}
	int dkf = dj_tur(eye_side > 0.0 ? dojutsu_l : dojutsu, sage_eyes, beast_eyes);
	if (tx.a < 0.4 || (kapi_ak > 0.5 && dkf == 0) || (dkf > 0 && (dj_ak > 0.5 || (dkf != 6 && length(iq) > 1.0)))) discard;   // dōjutsu: iris tam yuvarlak, çevresinde eski doku kalmaz
	ALBEDO = mix(c.rgb, vec3(1.0), hit_flash);
}
