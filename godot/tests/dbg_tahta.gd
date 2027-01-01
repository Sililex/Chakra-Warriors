extends Node
## Yeraltı tahtası: 14 ilan tahtanın içinde kalıyor mu, sona kaydırılınca son sıra görünüyor mu
var main: Node
func _w(t: float) -> void: await get_tree().create_timer(t, true, false, true).timeout
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("res://../_tmp/isik/%s.jpg" % ad, 0.88)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.start_creator(96)
	await main._start_new_game(true)
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	await _w(2.0)
	Hud.close_dialog()
	var B = LazyFx.g("RogueJobs").BOARD
	var l: Array = Missions.board_missions(B, true)
	var ilk := l.size()
	while l.size() < 14: l.append(l[l.size() % ilk].duplicate(true))
	LazyFx.g("Menus").mission_board(B)
	await _w(1.6)
	await _cek("tahta_ust")
	var sc: ScrollContainer = LazyFx.g("Menus")._live_scrolls()[0]
	sc.scroll_vertical = 99999
	await _w(0.3)
	await _cek("tahta_alt")
	var son: Control = sc.get_child(0).get_child(-1)
	print("TAHTA ilk %d gosterilen %d kaydirma %d son kagit alt %.0f kutu alt %.0f" % [ilk, sc.get_child(0).get_child_count(), sc.scroll_vertical, son.get_global_rect().end.y, sc.get_global_rect().end.y])
	get_tree().quit()
