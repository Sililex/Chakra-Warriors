// DirectX 11 (uyumluluk çizicisi) mürekkep çizgileri: yüzey yönü / pürüzlülük dokusu bu çizicide yok. Çimen ve yapraklar şablon
// tamponuna 1 yazar, çizgi o piksellere çizilmez. Çizgi yalnız ÖNDEKİ yüzeyin kenarına düşer: yaprağın arkasındaki zemin tırtıklanmaz.
// Vinyet / flaş / ton outline_post_mobile.gdshader'da; bu dosya onun next_pass'i.
shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, fog_disabled, blend_mix;
stencil_mode read, compare_not_equal, 1;

uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
uniform float thickness = 1.9;
uniform float strength = 0.85;
uniform vec4 line_color : source_color = vec4(0.06, 0.04, 0.05, 1.0);
uniform float max_dist = 380.0;

void vertex() {
	POSITION = vec4(VERTEX.xy * 2.0, 1.0, 1.0);
}

float lin_depth(vec2 uv, mat4 inv_proj) {
	float d = texture(depth_tex, uv).r * 2.0 - 1.0;
	vec4 v = inv_proj * vec4(uv * 2.0 - 1.0, d, 1.0);
	return -v.z / v.w;
}

void fragment() {
	vec2 px = thickness / VIEWPORT_SIZE;
	vec2 uv = SCREEN_UV;
	float d0 = lin_depth(uv, INV_PROJECTION_MATRIX);
	float dl = lin_depth(uv - vec2(px.x, 0.0), INV_PROJECTION_MATRIX);
	float dr = lin_depth(uv + vec2(px.x, 0.0), INV_PROJECTION_MATRIX);
	float du = lin_depth(uv + vec2(0.0, px.y), INV_PROJECTION_MATRIX);
	float dd = lin_depth(uv - vec2(0.0, px.y), INV_PROJECTION_MATRIX);
	// eğimli düz yüzeyde iki yan birbirini götürür; öndeki kenarda toplam pozitif kalır
	float de = (max(dl + dr - 2.0 * d0, 0.0) + max(du + dd - 2.0 * d0, 0.0)) / max(d0, 0.3);
	float edge = smoothstep(0.10, 0.28, de);
	edge *= 1.0 - smoothstep(max_dist * 0.4, max_dist, d0);
	ALBEDO = line_color.rgb;
	ALPHA = edge * strength;
}
