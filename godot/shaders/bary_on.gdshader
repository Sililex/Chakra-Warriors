shader_type spatial;
// Baryon pelerininin derinlik ön çizimi: yalnız en öndeki yüz boyanır (ön / arka yüz karışıp testere dişi izi yapmaz)
render_mode cull_disabled, unshaded, depth_draw_always, shadows_disabled;
#define DERIN
#include "res://shaders/bary.gdshaderinc"
