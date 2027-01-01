// Mekân ve oda parçaları: köşe rengi x boyalı gri doku (yer_dizi.png; kat = renk alfası), iki bantlı anime ışığı.
shader_type spatial;
render_mode cull_back, diffuse_toon, specular_disabled;

global uniform float g_night;
global uniform float g_dark_night;
global uniform float g_shade;
uniform sampler2DArray dizi : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float guc = 0.9;

float yakin(vec3 a, vec3 b, float t) { return step(distance(a, b), t); }

void fragment() {
	vec3 v = clamp(COLOR.rgb, vec3(0.0), vec3(1.0));
	float k = COLOR.a * 16.0 - 1.0;
	float d = 1.0;
	if (k < 7.5) {
		d = texture(dizi, vec3(UV, floor(k + 0.5))).r * 2.0;
	}
	float lamp = yakin(v, vec3(1.0, 0.85, 0.5), 0.02) + yakin(v, vec3(1.0, 0.85, 0.55), 0.02);
	float np = yakin(v, vec3(0.996, 0.302, 0.702), 0.006);
	float nc = yakin(v, vec3(0.302, 0.898, 0.996), 0.006);
	float ny = yakin(v, vec3(0.996, 0.898, 0.302), 0.006);
	float nw = yakin(v, vec3(0.996, 0.749, 0.502), 0.006);
	float win = yakin(v, vec3(0.603, 0.757, 0.883), 0.006) + yakin(v, vec3(0.961, 0.903, 0.777), 0.006);
	float red = yakin(v, vec3(0.9, 0.2, 0.15), 0.012);
	d = mix(d, 1.0, clamp(lamp + np + nc + ny + nw + win, 0.0, 1.0));
	vec3 c = mix(v / 12.92, pow((v + 0.055) / 1.055, vec3(2.4)), step(0.04045, v)) * mix(1.0, d, guc);   // köşe rengi sRGB
	c = mix(c, mix(vec3(0.84, 0.81, 0.72), vec3(1.0, 0.72, 0.25), g_night), lamp * 0.85);
	ALBEDO = c;
	ROUGHNESS = 0.9;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = rim * 0.04 * c * mix(1.0, 0.4, g_night) * mix(1.0, 0.025, g_dark_night);
	EMISSION += lamp * vec3(1.0, 0.55, 0.12) * g_night * 7.0;
	EMISSION += (np * vec3(1.0, 0.25, 0.65) + nc * vec3(0.25, 0.85, 1.0) + ny * vec3(1.0, 0.85, 0.25)) * (1.6 + g_night * 2.0) + nw * vec3(1.0, 0.62, 0.3) * (0.9 + g_night * 1.6);
	EMISSION += g_night * (win * vec3(1.0, 0.7, 0.32) * 1.5 + red * vec3(1.0, 0.28, 0.12) * 1.8);
	if (any(isnan(ALBEDO)) || any(isinf(ALBEDO))) ALBEDO = vec3(0.4);
	if (any(isnan(EMISSION)) || any(isinf(EMISSION))) EMISSION = vec3(0.0);
	if (!(dot(NORMAL, NORMAL) > 1e-8)) NORMAL = vec3(0.0, 0.0, 1.0);
}

void light() {
	float ndl = dot(NORMAL, LIGHT);
	float t = smoothstep(-0.03, 0.05, ndl) * 0.6 + smoothstep(0.42, 0.5, ndl) * 0.4;
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += LIGHT_COLOR * mix(vec3(0.29, 0.32, 0.45) * g_shade, vec3(1.0), t * ATTENUATION) / PI;
	} else {
		DIFFUSE_LIGHT += LIGHT_COLOR * (0.35 + 0.65 * t) * ATTENUATION / PI;
	}
}
