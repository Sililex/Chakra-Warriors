extends Node
## Akatsuki mağarasını bulan (üye olmayan) oyuncunun haritasında mağara kalır mı: yürüyerek bul, afiş, harita, kayıt -> yeniden okuma
var main: Node

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _foto(ad: String) -> void:
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1600, 900)
	im.save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/tokumu/mh_%s.jpg" % ad), 0.88)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(3.0)
	Hud.close_dialog()
	if OS.get_environment("DIL") != "":
		Game.settings["lang"] = OS.get_environment("DIL"); LazyFx.g("Lang").apply(OS.get_environment("DIL"))
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	var pl = Game.player
	var ad := func() -> Array: return Progress.gizli_yerler().map(func(g): return String(g["name"]))
	print("MH önce ", ad.call(), " üye ", WorldAkatsuki.player_in())
	var g: Vector3 = AkatsukiCave.gate_pos()
	var uz: Vector3 = g + Vector3(0, 0, 130)
	uz.y = Game.ground_height(uz.x, uz.z) + 1.0
	pl.global_position = uz
	await _w(5.0)
	print("MH 130 m uzakta ", ad.call())
	g = AkatsukiCave.gate_pos()
	pl.global_position = g + Vector3(0, 1.0, 0)
	await _w(3.0)
	print("MH kapıda ", ad.call(), " kayıtta ", Game.profile.get("gizli_yer", []))
	await _foto("afis")
	pl.global_position = uz
	await _w(1.0)
	LazyFx.g("Menus").world_map(main)
	await _w(1.5)
	await _foto("harita")
	LazyFx.g("Menus").clear()
	ExamUI._resume()
	Game.save_game()
	await _w(1.0)
	var d = Game.load_game(int(Game.profile.get("slot", 96)))
	await _w(1.0)
	print("MH kayıttan sonra ", d, " ", Game.profile.get("gizli_yer", []), " ", ad.call())
	print("MH BITTI")
	get_tree().quit()
