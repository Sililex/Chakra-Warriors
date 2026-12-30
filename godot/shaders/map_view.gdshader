// Ground of the full-screen map (scripts/ui/map_view.gd): terrain colour, relief light, height lines and water,
// worked out per pixel from the real world height, so it stays sharp from the whole world down to one street.
shader_type canvas_item;

#include "res://shaders/world_height.gdshaderinc"

uniform sampler2D albedo_map : source_color, filter_linear, repeat_disable;
uniform vec2 center;        // world x, z in the middle of the picture
uniform float mpp = 1.0;    // metres per pixel
uniform vec2 view_px = vec2(1600.0, 900.0);

void fragment() {
	vec2 xz = center + (UV - 0.5) * view_px * mpp;
	vec2 uv = (xz - world_rect.xy) / world_rect.zw;
	float s = max(5.0, mpp * 1.3);
	float h = world_height(xz);
	float gx = (world_height(xz + vec2(s, 0.0)) - h) / s;
	float gz = (world_height(xz + vec2(0.0, s)) - h) / s;
	float far = clamp(log2(max(mpp, 1.0)) / 5.3, 0.0, 1.0);
	// light from the north-west; relief is raised when far out, else hills disappear
	float lit = (gx + gz) * mix(0.7, 2.0, far);
	float shade = 1.0 + clamp(lit, -0.42, 0.34);
	vec3 c = texture(albedo_map, uv).rgb;
	float grey = dot(c, vec3(0.3, 0.59, 0.11));
	c = mix(vec3(grey), c, 0.82);
	c = mix(c, vec3(0.93, 0.87, 0.74), 0.16);          // paper tone
	c *= shade;
	// height lines, spacing by zoom
	float stepm = mpp < 3.0 ? 10.0 : (mpp < 10.0 ? 25.0 : 100.0);
	float k = h / stepm;
	float w = max(length(vec2(gx, gz)) * mpp / stepm, 1e-4);
	float line = 1.0 - smoothstep(0.6, 1.4, abs(fract(k - 0.5) - 0.5) / w);
	line *= 1.0 - smoothstep(0.12, 0.3, w);            // too dense: drop
	c = mix(c, c * 0.62, line * 0.4 * step(1.0, h));
	// water
	float px = max(length(vec2(gx, gz)) * mpp, 1e-3);
	float wet = smoothstep(px, -px, h);
	vec3 sea = mix(vec3(0.36, 0.60, 0.71), vec3(0.13, 0.27, 0.41), 1.0 - exp(min(h, 0.0) / 22.0));
	c = mix(c, sea, wet);
	float shore = exp(-abs(h) / max(px * 1.6, 0.35));
	c = mix(c, vec3(0.95, 0.93, 0.83), shore * 0.28 * step(0.002, px));
	// beyond the edge of the world: open sea
	vec2 o = max(-uv, uv - 1.0) * world_rect.zw;
	float outside = smoothstep(-2500.0, 0.0, max(o.x, o.y)) * smoothstep(1.0, -1.0, h);
	c = mix(c, vec3(0.13, 0.27, 0.41), max(outside, step(0.0, max(o.x, o.y))));
	vec2 q = UV - 0.5;
	c *= 1.0 - smoothstep(0.35, 0.8, length(q)) * 0.4;
	COLOR = vec4(c, 1.0);
}
