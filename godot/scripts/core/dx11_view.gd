extends CanvasLayer
## DirectX 11 (uyumluluk çizicisi) 3B görünümü. Motorun kendi yolunda MSAA ya da %100 dışı çözünürlük ölçeği, derinlik + şablon
## tamponunu işlemci üzerinden kopyalatıyor: kare başına sabit ~35 ms (ölçüm: 75 -> 19 FPS). Burada 3B sahne tam iç çözünürlükte bir
## ara görüntüye çizilir (ölçek = kök görünümün scaling_3d_scale'i, oyunun geri kalanı eskisi gibi onu ayarlar), sonra FXAA ile
## ekrana büyütülür; arayüz tam çözünürlükte üstte kalır. Kamera aynıdır: çizim sunucusunda ara görüntüye de bağlanır.

const SHOW := """shader_type canvas_item;
render_mode unshaded, blend_disabled;
uniform sampler2D view : filter_linear, repeat_disable;
uniform float fxaa = 1.0;
float lum(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }
void fragment() {
	vec2 px = 1.0 / vec2(textureSize(view, 0));
	vec3 m = textureLod(view, UV, 0.0).rgb;
	vec3 col = m;
	if (fxaa > 0.5) {
		float lnw = lum(textureLod(view, UV + vec2(-0.5, -0.5) * px, 0.0).rgb);
		float lne = lum(textureLod(view, UV + vec2(0.5, -0.5) * px, 0.0).rgb);
		float lsw = lum(textureLod(view, UV + vec2(-0.5, 0.5) * px, 0.0).rgb);
		float lse = lum(textureLod(view, UV + vec2(0.5, 0.5) * px, 0.0).rgb);
		float lm = lum(m);
		float lo = min(lm, min(min(lnw, lne), min(lsw, lse)));
		float hi = max(lm, max(max(lnw, lne), max(lsw, lse)));
		if (hi - lo > max(0.03, hi * 0.09)) {
			vec2 dir = vec2(-((lnw + lne) - (lsw + lse)), (lnw + lsw) - (lne + lse));
			float red = max((lnw + lne + lsw + lse) * 0.03125, 0.0078125);
			dir = clamp(dir / (min(abs(dir.x), abs(dir.y)) + red), vec2(-8.0), vec2(8.0)) * px;
			vec3 a = 0.5 * (textureLod(view, UV - dir * 0.16667, 0.0).rgb + textureLod(view, UV + dir * 0.16667, 0.0).rgb);
			vec3 b = a * 0.5 + 0.25 * (textureLod(view, UV - dir * 0.5, 0.0).rgb + textureLod(view, UV + dir * 0.5, 0.0).rgb);
			float lb = lum(b);
			col = (lb < lo || lb > hi) ? a : b;
		}
	}
	COLOR = vec4(col, 1.0);
}
"""
const DecalFix = preload("res://scripts/core/dx11_decal.gd")

var fxaa := true:
	set(v):
		fxaa = v
		if _mat:
			_mat.set_shader_parameter("fxaa", 1.0 if v else 0.0)
var sv: SubViewport
var _mat: ShaderMaterial
var _cam := RID()


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = -120
	sv = SubViewport.new()
	sv.name = "Gorunum"
	sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	sv.gui_disable_input = true
	sv.handle_input_locally = false
	add_child(sv)
	_mat = ShaderMaterial.new()
	_mat.shader = Shader.new()
	_mat.shader.code = Game.sh(SHOW)
	_mat.set_shader_parameter("view", sv.get_texture())
	fxaa = fxaa
	var r := ColorRect.new()
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	r.material = _mat
	add_child(r)
	get_tree().root.disable_3d = true
	_sync()
	RenderingServer.frame_pre_draw.connect(_sync)
	get_tree().node_added.connect(func(n: Node):
		if n is Decal:
			DecalFix.attach(n))


func _sync() -> void:
	if not is_inside_tree():
		return
	var root := get_tree().root
	var s := clampf(root.scaling_3d_scale, 0.25, 1.0)
	var sz := Vector2i((Vector2(root.size) * s).round()).max(Vector2i(16, 16))
	if sv.size != sz:
		sv.size = sz
	if sv.positional_shadow_atlas_size != root.positional_shadow_atlas_size:
		sv.positional_shadow_atlas_size = root.positional_shadow_atlas_size
	if sv.mesh_lod_threshold != root.mesh_lod_threshold:
		sv.mesh_lod_threshold = root.mesh_lod_threshold
	if sv.use_occlusion_culling != root.use_occlusion_culling:
		sv.use_occlusion_culling = root.use_occlusion_culling
	if sv.use_debanding != root.use_debanding:
		sv.use_debanding = root.use_debanding
	var c := root.get_camera_3d()
	var id := c.get_camera_rid() if c else RID()
	if id != _cam:
		_cam = id
		RenderingServer.viewport_attach_camera(sv.get_viewport_rid(), id)
