shader_type spatial;
// Baryon pelerinleri: K.r kökten uca, K.g kenar, K.b çeşit; öz -> orta -> parlak kenar. desen: canavarın kendi dokusu
render_mode cull_disabled, unshaded, depth_draw_never, shadows_disabled;
#include "res://shaders/bary.gdshaderinc"
