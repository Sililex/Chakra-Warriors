// Görev hedefi ışık sütunu: yumuşak kenarlı, yukarı doğru sönen, toplamalı
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;

uniform vec4 col : source_color = vec4(1.0, 0.72, 0.18, 1.0);
uniform float fade = 1.0;
varying float t;

void vertex() {
	t = VERTEX.y / 260.0 + 0.5;  // 0 taban, 1 tepe
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float edge = pow(clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 2.0);
	float vert = (1.0 - t) * (1.0 - t) * hd_sm(0.0, 0.01, t);
	float pulse = 0.85 + 0.15 * sin(TIME * 2.5 - t * 40.0);
	ALBEDO = col.rgb * edge * vert * pulse * 0.9 * fade;
}
