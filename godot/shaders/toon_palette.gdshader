// toon.gdshader + karakter renk paleti: yalnız DirectX 11 (uyumluluk çizicisi) kullanır (CharacterModel._cloth_mat)
shader_type spatial;
render_mode cull_back, diffuse_toon, specular_toon;
#define TOON_PALETTE
#include "res://shaders/toon.gdshaderinc"
