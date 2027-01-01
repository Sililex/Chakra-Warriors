extends Node
## B dönüşümlerinde saç (2026-12-25, liste 47): bütün canavarlar × pelerin (3 / 6) + modlar, erkek + kadın, önden ve arkadan.
## TEST_ALANI=1. ET=ad -> _tmp/tokumu/sac_<ET>_<m|f>.jpg (satır = canavar; sütun = seviye3 ön/arka, seviye6 ön/arka, mod1, mod2, mod3 ön)
var main: Node

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "uzumaki", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.75, 0.2, 0.12)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(3.0)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	Game.profile["rank"] = 3
	var pl = Game.player
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.fov = 30
	var CL = LazyFx.g("CloakLook")
	for g in ["m", "f"]:
		var lk: Dictionary = Game.profile["look"]
		lk["gender"] = g
		Game.profile["gender"] = g
		var hs: Array = CharacterModel.hair_styles_for(g).filter(func(h): return h != "kel")
		var kareler: Array = []
		var i := 0
		for bid in ["kurama", "shukaku", "matatabi", "isobu", "son_goku", "kokuo", "saiken", "chomei", "gyuki"]:
			lk["hair_style"] = hs[(i * 7 + 3) % hs.size()]
			i += 1
			pl.rebuild_model()
			await _w(0.5)
			var st := {}
			for ad in [[3, 0], [6, 0], [0, 1], [0, 2], [0, 3]]:
				if ad[0] > 0: st = CL.apply(pl.model, st, bid, ad[0], false)
				else: st = CL.apply_mode(pl.model, st, bid, ad[1])
				await _w(0.35)
				for yon in ([1.0, -1.0] if ad[0] > 0 else [1.0]):
					var h: Vector3 = pl.global_position + Vector3(0, 1.45, 0)
					var f: Vector3 = pl.model.global_transform.basis.z.normalized()
					cam.global_position = h + (f * yon).rotated(Vector3.UP, 0.45) * 2.6 + Vector3(0, 0.15, 0)
					cam.look_at(h + Vector3(0, 0.02, 0))
					cam.current = true
					await get_tree().process_frame
					await RenderingServer.frame_post_draw
					var im := get_viewport().get_texture().get_image()
					var k := mini(im.get_width(), im.get_height())
					im = im.get_region(Rect2i((im.get_width() - k) / 2, (im.get_height() - k) / 2, k, k))
					im.resize(330, 330)
					im.convert(Image.FORMAT_RGB8)
					kareler.append(im)
			CL.clear(st)
		var W := Image.create(330 * 7, 330 * ceili(kareler.size() / 7.0), false, Image.FORMAT_RGB8)
		for k in kareler.size():
			W.blit_rect(kareler[k], Rect2i(0, 0, 330, 330), Vector2i(330 * (k % 7), 330 * (k / 7)))
		W.save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/tokumu/sac_%s_%s.jpg" % [OS.get_environment("ET") if OS.has_environment("ET") else "x", g]), 0.88)
		print("PS ", g, " kare ", kareler.size(), " saç ", pl.model.look.get("hair_style", ""), " cins ", pl.model.look.get("gender", ""))
	print("PS BITTI")
	get_tree().quit()
