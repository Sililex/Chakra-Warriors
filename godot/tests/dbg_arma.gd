extends Node
## Kaçakların alın bandı çizik mi: oyuncu (törensiz kaçış), dünya kaçakları, kaçak düşman kalıpları. Görüntü _tmp/ciz/
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _foto(cm: Node3D, ad: String) -> void:
	var tg: Vector3 = cm.global_position + Vector3(0, 1.58, 0)
	var ha: int = cm.skel.find_bone("Head")
	if ha >= 0: tg = (cm.skel.global_transform * cm.skel.get_bone_global_pose(ha)).origin + Vector3(0, 0.08, 0)
	cam.global_position = tg + cm.global_transform.basis * Vector3(0.15, 0.05, -1.1) * (1.0 if not ad.begins_with("k13") else 5.0)
	cam.look_at(tg); cam.current = true
	for i in 12: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im = im.get_region(Rect2i(im.get_width() / 2 - 400, im.get_height() / 2 - 400, 800, 800)); im.resize(400, 400)
	im.save_png("D:/Naruto 3D Game/_tmp/ciz/%s.png" % ad)
var cam: Camera3D
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "rank": 2}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(2.0)
	Hud.close_dialog(); Hud.visible = false
	cam = Camera3D.new(); add_child(cam); cam.fov = 30
	var pl = main.player
	print("SO oyuncu once ", pl.model.look.get("band_style"))
	Game.profile["equip"] = Game.profile.get("equip", {})
	pl.model.look["band"] = Color(0.15,0.2,0.45)
	Game.profile["owned_gear"] = Game.profile.get("owned_gear", {})
	LazyFx.g("Gear").grant(Game.profile, "alin_koruyucu", "kafa")
	LazyFx.g("Gear").apply_look(Game.profile)
	pl.rebuild_model()
	Hud.visible = true
	Game.profile["rank"] = 2; Game.profile["ryo"] = 50000; Game.profile["age"] = 20
	if not Game.profile.has("rep"): Game.profile["rep"] = {}
	Game.profile["rep"]["konoha"] = 60
	Game.profile["flags"].erase("rogue")
	for i in [11, 40, 56]:
		LazyFx.g("ClanLead").form = true
		print("SO neden ", LazyFx.g("ClanLead").found_why())
		LazyFx.g("ClanLead")._f = {"name": "Deneme", "crest": i, "col": i % 8}
		Menus.ninja_menu(main, "clan")
		await _w(0.8)
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image(); im.resize(960, 540); im.save_png("D:/Naruto 3D Game/_tmp/ciz/z_arma_%d.png" % i)
	print("SO bitti")
	Game.delete_slot(96); Game.profile = {}
	get_tree().quit()
