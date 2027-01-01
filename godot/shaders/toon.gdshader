// Karakter + bina toon shader'ı: 2 bantlı anime gölge, kenar ışığı, vertex renkleri
shader_type spatial;
render_mode cull_back, diffuse_toon, specular_toon;
#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
#define TOON_PALETTE
#define TOON_EYE
#endif
#include "res://shaders/toon.gdshaderinc"
