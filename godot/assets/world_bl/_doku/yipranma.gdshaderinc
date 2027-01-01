// Konoha yapılarının yıpranma katmanı (konoha_bl.gd _weather_mat + kb_tek.gdshader ortak okur); fragment içine eklenir
	{
		vec3 w_p = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
		vec3 w_n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
		vec3 w_o = NODE_POSITION_WORLD;
		float w_h = w_p.y - w_o.y;
		float w_id = fract(sin(dot(floor(w_o.xz * 0.37), vec2(12.9898, 78.233))) * 43758.5453);
		vec2 w_q = w_p.xz + w_p.y * 0.0;
		float w_u = abs(w_n.x) > abs(w_n.z) ? w_p.z : w_p.x;
		float w_low = fract(sin(dot(floor(vec2(w_u * 0.9, 0.0)), vec2(41.3, 17.1))) * 9187.31);
		float w_n1 = fract(sin(dot(floor(w_p.xz * 0.25 + w_p.y * 0.25), vec2(7.13, 3.71))) * 1931.7);
		// yumuşak değer gürültüsü
		vec2 w_g = vec2(w_u * 0.35, w_p.y * 0.35);
		vec2 w_i = floor(w_g); vec2 w_f = fract(w_g); w_f = w_f * w_f * (3.0 - 2.0 * w_f);
		float w_a = fract(sin(dot(w_i, vec2(127.1, 311.7))) * 43758.5);
		float w_b = fract(sin(dot(w_i + vec2(1, 0), vec2(127.1, 311.7))) * 43758.5);
		float w_c = fract(sin(dot(w_i + vec2(0, 1), vec2(127.1, 311.7))) * 43758.5);
		float w_d = fract(sin(dot(w_i + vec2(1, 1), vec2(127.1, 311.7))) * 43758.5);
		float w_vn = mix(mix(w_a, w_b, w_f.x), mix(w_c, w_d, w_f.x), w_f.y);
		vec3 w_col = ALBEDO;
		// binaya özgü ton (aynı modelin kopyaları birbirinin aynısı durmasın)
		w_col *= mix(vec3(0.93, 0.92, 0.9), vec3(1.03, 1.01, 0.97), w_id);
		if (abs(w_n.y) < 0.6) {
			// sıva pürüzü + geniş leke (iki ölçek)
			vec2 w_g2 = vec2(w_u * 2.2, w_p.y * 2.2);
			vec2 w_i2 = floor(w_g2); vec2 w_f2 = fract(w_g2); w_f2 = w_f2 * w_f2 * (3.0 - 2.0 * w_f2);
			float w_vn2 = mix(mix(fract(sin(dot(w_i2, vec2(127.1, 311.7))) * 43758.5), fract(sin(dot(w_i2 + vec2(1, 0), vec2(127.1, 311.7))) * 43758.5), w_f2.x),
				mix(fract(sin(dot(w_i2 + vec2(0, 1), vec2(127.1, 311.7))) * 43758.5), fract(sin(dot(w_i2 + vec2(1, 1), vec2(127.1, 311.7))) * 43758.5), w_f2.x), w_f2.y);
			w_col *= mix(0.9, 1.03, w_vn) * mix(0.97, 1.01, w_vn2);
			w_col = mix(w_col, w_col * vec3(0.86, 0.8, 0.7), smoothstep(0.65, 0.9, w_vn) * 0.35);
			// dipte toprak sıçraması (düzensiz üst kenar)
			float w_base = 1.0 - smoothstep(0.35, 1.5 + w_vn2 * 0.9, w_h);
			w_col = mix(w_col, w_col * vec3(0.74, 0.66, 0.56), w_base * 0.55);
			w_col *= mix(0.92, 1.02, clamp(w_h / 7.0, 0.0, 1.0));   // anime arka planı: aşağıdan yukarı yumuşak ton geçişi
			// yağmur izi: dikey ince şeritler, yukarıdan aşağı söner
			// yağmur izi: yumuşak dikey akıntılar (yatayda ince gürültü, dikeyde uzun), kat hizasından aşağı söner
			float w_x = w_u * 1.7 + w_id * 31.0;
			float w_xi = floor(w_x); float w_xf = fract(w_x); w_xf = w_xf * w_xf * (3.0 - 2.0 * w_xf);
			float w_col1 = mix(fract(sin(w_xi * 91.7) * 4371.3), fract(sin((w_xi + 1.0) * 91.7) * 4371.3), w_xf);
			float w_x2 = w_u * 5.3 + w_id * 7.0;
			float w_x2i = floor(w_x2); float w_x2f = fract(w_x2); w_x2f = w_x2f * w_x2f * (3.0 - 2.0 * w_x2f);
			float w_col2 = mix(fract(sin(w_x2i * 37.3) * 2711.9), fract(sin((w_x2i + 1.0) * 37.3) * 2711.9), w_x2f);
			float w_y0 = 2.7 + floor(w_h / 2.9) * 2.9;
			float w_fade = clamp(1.0 - (w_y0 - w_h) / (0.8 + w_col1 * 2.4), 0.0, 1.0);
			float w_str = smoothstep(0.55, 0.85, w_col1 * 0.6 + w_col2 * 0.4) * w_fade;
			w_col *= 1.0 - w_str * 0.1;
		} else if (w_n.y > 0.6) {
			// çatı / düz yüzey: kir + yosun lekesi
			vec2 w_r = w_p.xz * 0.45;
			vec2 w_ri = floor(w_r); vec2 w_rf = fract(w_r); w_rf = w_rf * w_rf * (3.0 - 2.0 * w_rf);
			float w_r1 = mix(mix(fract(sin(dot(w_ri, vec2(127.1, 311.7))) * 43758.5), fract(sin(dot(w_ri + vec2(1, 0), vec2(127.1, 311.7))) * 43758.5), w_rf.x),
				mix(fract(sin(dot(w_ri + vec2(0, 1), vec2(127.1, 311.7))) * 43758.5), fract(sin(dot(w_ri + vec2(1, 1), vec2(127.1, 311.7))) * 43758.5), w_rf.x), w_rf.y);
			w_col *= mix(0.86, 1.02, w_r1);
			w_col = mix(w_col, w_col * vec3(0.7, 0.85, 0.5), smoothstep(0.6, 0.85, w_r1) * 0.35);
		}
		ALBEDO = w_col;
	}
