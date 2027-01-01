extends Node
## YENİ DÜNYA 1a: Blender gökyüzü + bulut modelleri. Oyuncunun yerinden 5 yöne bakış, 6 saat + kapalı hava.
## Görüntü _tmp/sky_show/*.png. Çıktı satırları "SKY".
var main: Node


func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.1, 0.15, 0.3), "skin": Color(0.9, 0.75, 0.6), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	await main._start_new_game()
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "":
		Interiors.inst.exit()
		await _w(3.0)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../_tmp/sky_show"))
	var env = main.world.env
	env.use_bl_sky()
	print("SKY bulut sayısı ", env.clouds_bl._items.size())
	var cam := Camera3D.new()
	cam.far = 4000.0
	cam.fov = 70.0
	get_tree().current_scene.add_child(cam)
	cam.make_current()
	Hud.visible = false
	var p: Vector3 = main.player.global_position + Vector3(0, 60, 0)
	var times := {"a_sabah": 0.28, "b_ogle": 0.45, "c_ikindi": 0.64, "d_altin": 0.70, "e_aksam": 0.745, "f_gece": 0.9}
	for nm in times:
		env.time_of_day = times[nm]
		env.weather = "açık"
		await _w(1.5)
		for k in 2:
			var yaw: float = k * PI + (0.0 if nm != "e_aksam" and nm != "a_sabah" else 0.0)
			cam.global_position = p
			cam.rotation = Vector3(deg_to_rad(12), yaw, 0)
			await _w(0.6)
			get_viewport().get_texture().get_image().save_png("res://../_tmp/sky_show/%s_%d.png" % [nm, k])
	env.time_of_day = 0.45
	env.overcast = 1.0
	env.weather = "yağmur"
	await _w(2.0)
	cam.rotation = Vector3(deg_to_rad(12), 0, 0)
	await _w(0.6)
	get_viewport().get_texture().get_image().save_png("res://../_tmp/sky_show/g_kapali_0.png")
	print("SKY bitti")
	get_tree().quit()
