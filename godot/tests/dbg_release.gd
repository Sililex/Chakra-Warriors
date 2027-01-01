extends Node
## İçteki / kaptaki canavarı bırakma: hemen önde belirir, kayıt temizlenir
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "uzumaki", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.9, 0.7, 0.2), "top": Color(0.9, 0.45, 0.1), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.4, 0.9), "age": "adult"}
	main._start_new_game()
	var pl: Player = main.player
	for q0 in 80:
		if main.loading == null and Interiors.inst.inside != "" and not Interiors.inst.busy: break
		await _w(0.25)
	await _w(1.0)
	Hud.close_dialog()
	TailedBeasts.make_jinchuriki("isobu", true)
	print("MK evin icinde birakma=", TailedBeasts.release_owned("isobu"), " hala icte=", TailedBeasts.held())
	if Interiors.inst.inside != "": Interiors.inst.abort()
	await _w(1.0)
	pl.max_hp = 1e9; pl.hp = 1e9
	var vs = Game.village("suna")
	pl.respawn(Game.from_map(Vector2(vs["x"] + float(vs["r"]) + 400, vs["y"])))
	await _w(2.0)
	TailedBeasts.make_jinchuriki("matatabi", true)
	TailedBeasts.set_active("isobu")
	pl.combat.modes.cloak.set_level(2)
	for id in ["isobu", "matatabi"]:
		var ok := TailedBeasts.release_owned(id)
		var b = TailedBeasts.spawned.get(id)
		print("MK ", id, " birakildi=", ok, " ayni karede var=", is_instance_valid(b), " uzaklik=%.0f boy=%.0f" % [b.global_position.distance_to(pl.global_position), b.height], " icte=", TailedBeasts.held(), " aktif='", TailedBeasts.player_jinchuriki(), "' durum=", TailedBeasts.beast_state(id), " pelerin=", pl.combat.modes.cloak.level)
		await _w(2.5)
		print("MK   2.5 sn sonra var=", is_instance_valid(b), " saldirgan=", b.aggro if is_instance_valid(b) else "-", " skill=", "jinchuriki" in Game.profile["skills"])
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/birak_%s.png" % id)
		pl.respawn(pl.global_position + Vector3(0, 0, 700))
		await _w(1.5)
	print("MF BITTI")
	Game.delete_slot(96); Game.profile = {}
	get_tree().quit()
