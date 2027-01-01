extends Node
## Tören sırasında basılan F sohbet sıraya yazmasın. Bahçede.
var main: Node
var pl
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _foto(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/gorev/ht_%s.jpg" % ad), 0.88)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(85.0, true, false, true).timeout.connect(func(): print("DN sure doldu"); get_tree().quit())
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "kısa", "hair": Color(0.3, 0.3, 0.36), "eye": Color(0.2,0.2,0.2), "skin": Color(0.9,0.75,0.62), "top": Color(0.4, 0.4, 0.5), "pants": Color(0.2,0.2,0.25)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "": await Interiors.inst.exit()
	pl = Game.player
	Game.profile["level"] = 90
	pl.respawn(Game.TEST_BAHCE + Vector3(0, 1, 0))
	await _w(1.5)
	Progress.set_story(4)
	Progress.promote(1)
	LazyFx.g("GeninSquad").ensure_formed()
	await _w(4.0)
	var uy: Array = main.find_children("*", "", true, false).filter(func(n): return n.has_method("_talk") and "members" in n)
	Game.profile["rank"] = 1
	var sq: Node = uy[0]
	var h := Enemy.new()
	h.setup(LazyFx.g("GeninSquad").sensei_arch(45))
	main.add_child(h)
	h.set_physics_process(false)
	sq.set_process(false)
	sq.members = [{"key": "sensei", "node": h}]
	print("SO durum ", Game.profile.get("squad", {}).get("state", "-"))
	Ceremony.start("genin", {"grant": func(): pass, "done": func(): pass, "ekip": []})
	await _w(1.0)
	for acik in [false, true]:
		Ceremony.cur.set_process_input(acik)
		Ceremony.cur.queued.clear()
		for k in 3:
			h.global_position = pl.global_position + Vector3(1.2, 0, 0)
			for bas in [true, false]:
				var e := InputEventAction.new()
				e.action = "interact"; e.pressed = bas
				Input.parse_input_event(e)
				await _w(0.15)
		print("SO duzeltme %s: siradaki sohbet %d" % ["acik" if acik else "kapali", Ceremony.cur.queued.size()])
	print("DN bitti")
	get_tree().quit()
