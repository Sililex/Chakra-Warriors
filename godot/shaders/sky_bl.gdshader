// YENİ gökyüzü (Blender'da boyanmış): 6 anın gök geçişi dokusu (güneşten açı x yükseklik) + yıldız haritası.
// Bulutlar burada DEĞİL: Blender bulut modelleri (CloudField, cloud_bl.gdshader). Ayar adları eski sky.gdshader ile aynı
// (environment.gd aynı değerleri yazar) + w_* an ağırlıkları.
shader_type sky;

uniform sampler2D g_day : source_color, filter_linear, repeat_disable;
uniform sampler2D g_dawn : source_color, filter_linear, repeat_disable;
uniform sampler2D g_golden : source_color, filter_linear, repeat_disable;
uniform sampler2D g_dusk : source_color, filter_linear, repeat_disable;
uniform sampler2D g_night : source_color, filter_linear, repeat_disable;
uniform sampler2D g_storm : source_color, filter_linear, repeat_disable;
uniform sampler2D stars_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform float w_day = 1.0;
uniform float w_dawn = 0.0;
uniform float w_golden = 0.0;
uniform float w_dusk = 0.0;
uniform float w_night = 0.0;
uniform vec3 sun_tint : source_color = vec3(1.0, 0.95, 0.85);
uniform float night = 0.0;
uniform float dark_night : hint_range(0.0, 1.0) = 0.0;
uniform vec3 solar_dir = vec3(0.0, 0.6, 0.8);
uniform vec3 lunar_dir = vec3(0.0, 0.6, -0.8);
uniform float overcast = 0.0;
// eski ayarlar (environment.gd yazar; burada kullanılmaz)
uniform vec3 zenith : source_color = vec3(0.24, 0.52, 0.92);
uniform vec3 horizon : source_color = vec3(0.70, 0.84, 0.97);
uniform float cinematic_day = 0.0;
uniform float golden_hour = 0.0;
uniform float clouds = 0.55;

void sky() {
	vec3 d = EYEDIR;
	vec3 sd = normalize(solar_dir);
	// güneşten yatay açı (0 güneş yanı, 1 karşı) + yükseklik (-12..90 derece)
	vec2 dh = normalize(d.xz + vec2(1e-5));
	vec2 sh = normalize(sd.xz + vec2(1e-5));
	float a = acos(clamp(dot(dh, sh), -1.0, 1.0)) / PI;
	float el = degrees(asin(clamp(d.y, -1.0, 1.0)));
	vec2 uv = vec2(a, 1.0 - clamp((el + 12.0) / 102.0, 0.0, 1.0));
	vec3 col = texture(g_day, uv).rgb * w_day + texture(g_dawn, uv).rgb * w_dawn + texture(g_golden, uv).rgb * w_golden
		+ texture(g_dusk, uv).rgb * w_dusk + texture(g_night, uv).rgb * w_night;
	col /= max(0.001, w_day + w_dawn + w_golden + w_dusk + w_night);
	col = mix(col, texture(g_storm, uv).rgb * mix(1.0, 0.18, night), smoothstep(0.0, 0.8, overcast));
	// güneş: anime diski (düz, keskin kenar) + yumuşak hale
	float s = max(dot(d, sd), 0.0);
	float sun_vis = smoothstep(-0.03, 0.03, sd.y) * (1.0 - night) * (1.0 - overcast * 0.9);
	col = mix(col, vec3(1.0, 0.98, 0.92) * mix(vec3(1.0), sun_tint, 0.5) * 1.6, smoothstep(0.99955, 0.9997, s) * sun_vis);
	col += sun_tint * (pow(s, 40.0) * 0.35 + pow(s, 6.0) * 0.12) * sun_vis;
	// ay
	vec3 md = normalize(lunar_dir);
	float m = max(dot(d, md), 0.0);
	float moon_vis = smoothstep(-0.03, 0.03, md.y) * night * (1.0 - overcast * 0.9);
	col = mix(col, vec3(0.92, 0.95, 1.0) * 1.3, smoothstep(0.99975, 0.99985, m) * moon_vis);
	col += vec3(0.6, 0.7, 0.95) * pow(m, 60.0) * 0.12 * moon_vis;
	// yıldızlar (Blender yıldız haritası, gökyüzüyle yavaş döner)
	if (night > 0.01 && d.y > -0.05) {
		float rot = TIME * 0.002;
		vec3 rd = vec3(d.x * cos(rot) - d.z * sin(rot), d.y, d.x * sin(rot) + d.z * cos(rot));
		vec2 su = vec2(atan(rd.z, rd.x) / TAU + 0.5, acos(clamp(rd.y, -1.0, 1.0)) / PI);
		vec3 st = texture(stars_tex, su).rgb;
		col += st * night * smoothstep(-0.02, 0.2, d.y) * (1.0 - overcast) * 1.4;
	}
	COLOR = col * mix(1.0, 0.3, dark_night);
}
