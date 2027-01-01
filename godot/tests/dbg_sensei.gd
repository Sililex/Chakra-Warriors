extends Node
## Akademi: konuşma noktası hangi kişiye bağlı, portre ile adı tutuyor mu
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.9, 0.45, 0.12), "pants": Color(0.1, 0.15, 0.3), "skin": Color(0.9, 0.75, 0.6), "eye": Color(0.2, 0.2, 0.2), "village": "konoha", "age": "adult"}
	main._start_new_game()
	for q0 in 60:
		if main.loading == null and Interiors.inst.inside != "" and not Interiors.inst.busy: break
		await _w(0.25)
	await _w(1.0)
	var I = Interiors.inst
	for vid in ["konoha", "suna", "kiri", "kumo", "iwa"]:
		I.door["vid"] = vid
		await I.switch_room("academy", vid)
		await _w(1.5)
		for it in I.items:
			if String(it["kind"]) in ["academy", "trainer"]:
				var n = it.get("npc")
				print("MK %s %s -> %s (%s)" % [vid, it["kind"], n.display if n != null and is_instance_valid(n) else "YOK", n.role if n != null and is_instance_valid(n) else ""])
				if vid == "konoha" and it["kind"] == "academy" and n != null:
					var pl = main.player
					pl.global_position = n.global_position + Vector3(0, 0, -2.6)
					pl.facing = atan2(0, -1); pl.yaw = 180.0
					await _w(0.5)
					Progress._academy()
					await _w(1.5)
					await RenderingServer.frame_post_draw
					get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/sensei_hf.png")
					Hud.close_dialog()
	print("MF BITTI")
	Game.delete_slot(96); Game.profile = {}
	get_tree().quit()
