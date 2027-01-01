// Küçük harita zemini: arazi rengi + yükseklik gölgesi + su (RoadMap'in tepeden kamerası bunu çizer)
shader_type spatial;
render_mode unshaded, cull_disabled;

#include "res://shaders/world_height.gdshaderinc"

uniform sampler2D albedo_map : source_color, filter_linear, repeat_disable;
uniform vec2 center;
uniform float adim = 6.0;   // kabartma gölgesinin örnek aralığı (m): uzak karolarda büyür

void fragment() {
	vec3 w = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec2 xz = w.xz;
	vec2 uv = (xz - world_rect.xy) / world_rect.zw;
	vec3 c = texture(albedo_map, uv).rgb;
	float h = world_height(xz);
	float hx = world_height(xz + vec2(adim, 0.0)) - h;
	float hz = world_height(xz + vec2(0.0, adim)) - h;
	float shade = clamp(1.0 + (hz - hx) * 0.12 * pow(6.0 / adim, 0.7), 0.6, 1.35);
	// köyün kendi zemini üstte dursun diye altındaki dünya arazisi çukurlaştırılır: orası deniz değil (2026-12-23, Konoha masmaviydi)
	bool cukur = h < 0.0 && texture(heightmap, uv).r > 1.0;
	c *= cukur ? 1.0 : shade;
	if (h < 0.0 && !cukur) c = mix(vec3(0.35, 0.62, 0.85), vec3(0.15, 0.35, 0.6), clamp(-h / 40.0, 0.0, 1.0));
	// kağıt tonu
	c = mix(c, vec3(0.94, 0.9, 0.8), 0.12);
	ALBEDO = c;
}
