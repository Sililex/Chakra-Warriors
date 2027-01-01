// VRoid göz akı: dōjutsu tüm gözü kaplayınca (Rinnegan) göz akı da boyanır; iki göz ayrı (model uzayı x işareti)
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque;

#include "res://shaders/mangekyo.gdshaderinc"
#include "res://shaders/dojutsu_goz.gdshaderinc"
#include "res://shaders/yuz_sekil.gdshaderinc"

uniform sampler2D tex : source_color, filter_linear_mipmap, hint_default_white;
uniform vec4 tint_r : source_color = vec4(1.0);   // sağ göz (model -x)
uniform vec4 tint_l : source_color = vec4(1.0);   // sol göz (model +x)
uniform float rings_r = 0.0;
uniform float rings_l = 0.0;
uniform vec3 eye_c_r = vec3(-0.032, 1.62, 0.08);
uniform vec3 eye_c_l = vec3(0.032, 1.62, 0.08);
uniform float iris_r3 = 0.011;
uniform vec2 dj_r = vec2(0.0);   // göz tekniği deseninin yarı eni / boyu = kişinin kendi irisi (0: eski yüz)
uniform int dojutsu = 0;
uniform int tomoe = 3;
uniform int dojutsu_l = 0;
uniform int tomoe_l = 3;
uniform int sage_eyes = 0;
uniform int beast_eyes = 0;
uniform vec4 beast_iris : source_color = vec4(1.0, 0.5, 0.08, 1.0);
uniform vec4 beast_iris_l : source_color = vec4(1.0, 0.5, 0.08, 1.0);
uniform float beast_isik = 0.0;
uniform vec4 ms_r_a = vec4(0.0, 3.0, 1.5, 0.5);
uniform vec4 ms_r_b = vec4(0.22, 0.0, 0.0, 0.6);
uniform vec4 ms_l_a = vec4(0.0, 3.0, 1.5, 0.5);
uniform vec4 ms_l_b = vec4(0.22, 0.0, 0.0, 0.6);
uniform vec4 ms_col_r : source_color = vec4(0.9, 0.05, 0.06, 1.0);
uniform vec4 ms_col_l : source_color = vec4(0.9, 0.05, 0.06, 1.0);
uniform vec4 ms_r_c = vec4(0.0, 0.0, 0.0, 1.0); uniform vec4 ms_r_a2 = vec4(0.0); uniform vec4 ms_r_b2 = vec4(0.0); uniform vec4 ms_r_c2 = vec4(0.0, 0.0, 0.0, 1.0); uniform vec4 ms_r_a3 = vec4(0.0); uniform vec4 ms_r_b3 = vec4(0.0); uniform vec4 ms_r_c3 = vec4(0.0, 0.0, 0.0, 1.0);   // ek desen katmanları (b.y = 0 kapalı)
uniform vec4 ms_l_c = vec4(0.0, 0.0, 0.0, 1.0); uniform vec4 ms_l_a2 = vec4(0.0); uniform vec4 ms_l_b2 = vec4(0.0); uniform vec4 ms_l_c2 = vec4(0.0, 0.0, 0.0, 1.0); uniform vec4 ms_l_a3 = vec4(0.0); uniform vec4 ms_l_b3 = vec4(0.0); uniform vec4 ms_l_c3 = vec4(0.0, 0.0, 0.0, 1.0);
varying vec3 lp;

// Dōjutsu irisi bu yüzeye model uzayında tam yuvarlak çizilir: iris ile göz akı arasında ek yeri, eski doku ve parıltı kalmaz.
void vertex() {
	VERTEX += yuz_kayma(VERTEX.x, CUSTOM0, CUSTOM1, CUSTOM2, CUSTOM3);
	lp = VERTEX;
	lp.xy -= ifade2.yz;   // göz akına çizilen desen bakışla kayar
}

void fragment() {
	vec4 tx = texture(tex, UV);
	bool left = lp.x > 0.0;
	vec3 t = left ? tint_l.rgb : tint_r.rgb;
	float rg = left ? rings_l : rings_r;
	vec3 c = tx.rgb * t;
	vec3 ec = left ? eye_c_l : eye_c_r;
	bool kendi = dj_r.x > 0.0;
	if (!kendi || rg > 0.5) ec.y -= iris_r3 * 0.16;   // kısık gözde bebek üst kapağın altında kalmasın
	int dk = dj_tur(left ? dojutsu_l : dojutsu, sage_eyes, beast_eyes);
	if (rg > 0.5) {
		c = rinne_col(lp, ec, iris_r3 * 0.72);
	} else if (dk > 0) {
		// göz akı düz iki ton (dokudaki yumuşak gri geçiş yok), üstüne iris
		float l = dot(tx.rgb, vec3(0.3, 0.59, 0.11));
		float la = fwidth(l) + 0.004;
		c = mix(vec3(0.46, 0.46, 0.54), vec3(0.90, 0.90, 0.91), smoothstep(0.42 - la, 0.42 + la, l)) * t;
		vec2 q = vec2(lp.x - ec.x, ec.y - lp.y) / (kendi ? dj_r : vec2(iris_r3 * 0.70));
		float r = length(q);
		float aa = fwidth(r) * 0.75 + 0.002;
		float mm = 0.0;
		vec3 mbase = (left ? beast_iris_l : beast_iris).rgb;
		if (dk == 4 || dk == 5) {
			mbase = (left ? ms_col_l : ms_col_r).rgb;
			vec2 dx = dFdx(q) * 0.25;
			vec2 dy = dFdy(q) * 0.25;
			for (int i = 0; i < 4; i++) {
				vec2 k = q + dx * (i < 2 ? 1.0 : -1.0) + dy * ((i & 1) == 0 ? 1.0 : -1.0);
				mm += 0.25 * step(0.5, left ? ms_full(k, ms_l_a, ms_l_b, ms_l_c, ms_l_a2, ms_l_b2, ms_l_c2, ms_l_a3, ms_l_b3, ms_l_c3, TIME) : ms_full(k, ms_r_a, ms_r_b, ms_r_c, ms_r_a2, ms_r_b2, ms_r_c2, ms_r_a3, ms_r_b3, ms_r_c3, TIME));
			}
		}
		c = mix(dj_iris(dk, q, aa, left ? tomoe_l : tomoe, mbase, mm, 1.0), c, smoothstep(1.0 - aa, 1.0 + aa, r));
		if (beast_eyes > 0) c *= mix(1.0 + beast_isik, 1.0, smoothstep(0.95, 1.05, r));
		if (dk != 3 && dk != 8) c = mix(c, vec3(0.95), dj_parlama(q, aa, 1.0));
	}
	if (tx.a < 0.5) discard;
	ALBEDO = c;
}
