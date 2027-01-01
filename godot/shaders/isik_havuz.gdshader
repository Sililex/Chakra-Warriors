shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, depth_test_disabled, cull_front, shadows_disabled, fog_disabled;
// Uzak fener / pencere ışığı (lights.gd): gerçek ışık hakkı oyuncunun yakınına yeter; ötesinde her fener, derinlikten bulunan yüzeye
// (yer, duvar, karakter) kendi ışığını toplar. Yakında gerçek ışık açıldıkça bu söner: ikisi birbirini tamamlar, ışık birden yanıp sönmez.
uniform sampler2D derinlik : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D ekran : hint_screen_texture, filter_nearest, repeat_disable;
uniform vec3 ortam = vec3(0.05, 0.08, 0.2);   // gecenin ortam ışığı (doğrusal): yüzeyin kendi rengi = ekrandaki renk / ortam
uniform vec3 oyuncu = vec3(0.0);
uniform vec2 kes = vec2(60.0, 15.0);   // gerçek ışığın bittiği uzaklık: fener, pencere
uniform float uzak = 400.0;
uniform float gece = 0.0;
varying flat vec3 v_m;
varying flat vec4 v_c;
void vertex() {
	vec3 m = MODEL_MATRIX[3].xyz;
	float d = distance(m, oyuncu);
	float k = INSTANCE_CUSTOM.y > 0.5 ? kes.y : kes.x;
	float g = gece * INSTANCE_CUSTOM.z * smoothstep(k * 0.7, k, d) * (1.0 - smoothstep(uzak * 0.7, uzak, d));
	v_m = (VIEW_MATRIX * vec4(m, 1.0)).xyz;
	v_c = vec4(COLOR.rgb * g, INSTANCE_CUSTOM.x);
	VERTEX *= g > 0.004 ? INSTANCE_CUSTOM.x * 1.02 : 0.0;
}
void fragment() {
	float z = textureLod(derinlik, SCREEN_UV, 0.0).r;
	vec4 p = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0);
	vec3 y = p.xyz / p.w;
	vec3 f = v_m - y;
	float r = length(f) / v_c.w;
	vec3 n = normalize(cross(dFdx(y), dFdy(y)));
	n *= sign(dot(n, -y));
	float l = 0.35 + 0.65 * max(0.0, dot(n, f / max(length(f), 0.001)));
	float a = max(0.0, 1.0 - r * r);
	// yüzeyin rengi olmadan toplanan ışık uzaktaki sokağı gri sis gibi gösteriyordu (2026-12-24)
	vec3 s = textureLod(ekran, SCREEN_UV, 0.0).rgb / max(ortam, vec3(1e-5));
	float en = max(s.r, max(s.g, s.b));
	vec3 yuzey = mix(vec3(0.42, 0.33, 0.25), s / max(en, 1e-4) * clamp(en, 0.12, 0.85), smoothstep(0.0, 0.04, en));
	ALBEDO = v_c.rgb * yuzey * a * a * l;
}
