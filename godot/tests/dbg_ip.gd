extends "res://tests/dbg_kmod.gd"
## Kukla ipleri: ip başlangıcı ile parmak ucunun ekrandaki yeri arası fark (cm) + el yakın plan
func _ready() -> void:
	process_priority = 900
	await get_tree().process_frame
	main.shot_dir = "D:/Naruto 3D Game/_tmp/mod/ip"
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "shirogane", "skin": Color(0.95, 0.8, 0.7), "eye": Color(0.3, 0.2, 0.1), "village": "suna", "element": "katon", "hair_style": "s1", "hair": Color(0.08, 0.08, 0.1), "top": Color(0.3, 0.3, 0.5), "bottom": Color(0.2, 0.2, 0.25), "outfit": ""}
	main._start_new_game()
	pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(2.5)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	main.world.env.time_of_day = 0.42
	for n in main.world.find_children("*", "MultiMeshInstance3D", true, false):
		n.visible = false
	cc = Camera3D.new()
	main.add_child(cc)
	cc.fov = 38.0
	cc.make_current()
	pl.max_chakra = 9000.0
	pl.chakra = 9000.0
	var sk: Skeleton3D = pl.model.skel
	var bag := []
	for sd in ["Right", "Left"]:
		for f in ["Thumb", "Index", "Middle", "Ring", "Little"]:
			var ba := BoneAttachment3D.new()
			ba.bone_name = sd + f + "Distal"
			sk.add_child(ba)
			bag.append(ba)
	var d := Enemy.new() if false else null
	var pj = LazyFx.g("PathJutsu").get_pinst()
	for id in ["kugutsu_no_jutsu", "kugutsu_samidare"]:
		pj.call("p_" + id, pl, d) if pj.has_method("p_" + id) else LazyFx.g("ClanJutsu").inst().call("c_" + id, pl, d)
		_k = [30.0, 2.3, 1.35, 1.15]
		await _w(1.4)
		var en := 0.0
		var eski := 0.0
		for q in 20:
			await RenderingServer.frame_post_draw
			var u: Array = ClanConstruct.fingertips(pl)
			for i in 10:
				var g: Transform3D = bag[i].get_global_transform_interpolated()
				en = maxf(en, (g.origin + g.basis.y.normalized() * 0.022).distance_to(u[i]) * 100.0)
				eski = maxf(eski, g.origin.distance_to(sk.global_transform * sk.get_bone_global_pose(sk.find_bone(bag[i].bone_name)).origin) * 100.0)
		print("SO %s fark simdi %.1f cm, eski hesap %.1f cm" % [id, en, eski])
		await main.shot(id + "_on")
		_k = [150.0, 3.4, 1.7, 1.2]
		await _w(0.25)
		await main.shot(id + "_arka")
		await _w(3.0)
	get_tree().quit()
