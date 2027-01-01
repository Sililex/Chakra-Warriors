extends Node
## Gerçek oyunda en düşük kalitede ekran kartı belleği (GTX 1050 Ti oyuncusunun ayarı: görüş 0,40)
var main
func _ready() -> void:
	await get_tree().process_frame
	Game.set_quality4(0)
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	main._start_new_game()
	for w in 40:
		await get_tree().create_timer(0.5).timeout
		if Interiors.inst.inside != "" and not Interiors.inst.busy and w > 6:
			break
	Hud.close_dialog()
	Interiors.inst.exit()
	await get_tree().create_timer(12.0).timeout
	var n0 := 0
	var n := 0
	for m in get_tree().root.find_children("*", "MultiMeshInstance3D", true, false):
		n += 1
		if m.multimesh and m.multimesh.instance_count == 0: n0 += 1
	print("OYV %s gorus %.2f | toplam %.0f doku %.0f tampon %.0f MB | uyuyan %d / %d" % [RenderingServer.get_current_rendering_driver_name(), Game.settings["view"], RenderingServer.get_rendering_info(5) / 1048576.0, RenderingServer.get_rendering_info(3) / 1048576.0, RenderingServer.get_rendering_info(4) / 1048576.0, n0, n])
	get_tree().quit()
