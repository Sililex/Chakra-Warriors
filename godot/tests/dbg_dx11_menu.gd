extends "res://tests/dbg_dx11.gd"
## DirectX 11'de Ayarlar > Görüntü sekmesi, iki dilde
func _ready() -> void:
	out = OS.get_environment("OUT")
	DirAccess.make_dir_recursive_absolute(out)
	await _w(4.0)
	var M = load("res://scripts/ui/menus.gd")
	for l in ["tr", "en"]:
		LazyFx.g("Lang").apply(l)
		M.settings(func(): pass)
		await _w(0.5)
		M._set_tab = "graphics"
		M.settings(func(): pass)
		await _w(0.8)
		for k in 2:
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(out.path_join("%s%d.png" % [l, k]))
			for sc in get_tree().root.find_children("*", "ScrollContainer", true, false):
				sc.scroll_vertical = 99999
			await _w(0.5)
	get_tree().quit()
