shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled;
// Keep the tattoo strokes, teeth and eye colors independent of the fire.
uniform float hit_flash = 0.0;
uniform float near_fade = 0.0;   // oyuncunun kendi dev formu kamerayı kapatmasın

void fragment() {
	if (near_fade > 0.0) {
		float k = smoothstep(near_fade * 0.55, near_fade, length(VERTEX));
		if (k < 0.85 && fract(dot(FRAGCOORD.xy, vec2(0.0671, 0.00583)) * 52.98) > k * 0.9 + 0.1) { discard; }
	}
    vec3 rgb = max(COLOR.rgb, vec3(0.001, 0.002, 0.008));
    ALBEDO = OUTPUT_IS_SRGB ? pow(rgb,vec3(1.0 / 2.2)) : rgb;
	ALBEDO = mix(ALBEDO, vec3(1.0), hit_flash);
}
