extends Node
## On yeni kıyafet hareket halinde: koşu ve darbe, önden / arkadan (_tmp/isik/hrk_<poz>_<yon>.jpg); sonra terziden gerçek düğmeyle satın alma ve giyme
var main: Node
const S := ["honebari", "usurai", "hibiware", "kumogasumi", "nisshoku", "ishikudaki", "sumie", "amagappa", "suisho", "takajo"]
func _w(t: float) -> void: await get_tree().create_timer(t, true, false, true).timeout
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "kısa", "hair": Color(0.12, 0.1, 0.1), "top": Color(0.32, 0.36, 0.42), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	Hud.show_game_hud(false)
	main.player.respawn(Game.TEST_BAHCE + Vector3(0, 0.3, 0))
	await _w(2.0)
	Hud.close_dialog()
	main.player.input_locked = 99.0
	Hud.visible = false
	main.world.env.time_of_day = 0.5
	var yer := Game.TEST_BAHCE + Vector3(30, 1500, 0)
	var cc := Camera3D.new()
	main.add_child(cc)
	cc.current = true
	cc.projection = Camera3D.PROJECTION_ORTHOGONAL
	cc.size = 4.9
	var en := Environment.new()
	en.background_mode = Environment.BG_COLOR
	en.background_color = Color(0.6, 0.63, 0.66)
	en.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	en.ambient_light_color = Color.WHITE
	en.ambient_light_energy = 0.7
	cc.environment = en
	var L := []
	for i in 20:
		var g := "m" if i < 10 else "f"
		var lk := {"gender": g, "hair_style": "kısa" if g == "m" else "uzun", "hair": Color(0.12, 0.1, 0.1), "eye": Color(0.2, 0.2, 0.2), "skin": Color(0.96, 0.8, 0.66)}
		lk.merge(CharacterModel.default_look(), false)
		Gear.preview_set_look(lk, "ss_" + S[i % 10])
		var m = CharacterModel.new()
		main.add_child(m)
		m.global_position = yer + Vector3((i % 10 - 4.5) * 0.8, 2.1 if i < 10 else 0.0, 0)
		m.setup(lk)
		L.append(m)
	await _w(1.0)
	cc.global_position = yer + Vector3(0, 2.0, -8)
	cc.look_at(yer + Vector3(0, 2.0, 0))
	for poz in ["slash_b", "hit_heavy", "run"]:
		for m in L: m.play(poz, 0.1, 1.0, true)
		await _w(0.22 if poz != "run" else 0.7)
		for y in [["on", 0.6], ["arka", PI + 0.6]]:
			for m in L: m.rotation.y = y[1]
			cc.global_position = yer + Vector3(0, 2.0, -8)
			cc.look_at(yer + Vector3(0, 2.0, 0))
			if poz != "run":
				for m in L: m.play(poz, 0.05, 1.0, true)
			await _w(0.25)
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg("res://../_tmp/isik/hrk_%s_%s.jpg" % [poz, y[0]], 0.9)
	for m in L: m.queue_free()
	Hud.visible = true
	Game.profile["ryo"] = 99999
	Hud.gear_shop("Terzi", ["ss_takajo", "ss_honebari"])
	await _w(0.8)
	var r0 := int(Game.profile["ryo"])
	var bas = null
	for b in Hud.dialog_layer.find_children("*", "Button", true, false):
		if b.is_visible_in_tree() and ("Satın al" in b.text or "Buy" in b.text) and "Ryō" in b.text: bas = b
	print("TERZI dugme ", bas.text if bas != null else "YOK")
	if bas != null: bas.pressed.emit()
	await _w(0.4)
	var son: Dictionary = Game.profile["gear"][-1]
	print("TERZI alinan %s, odenen %d, sart '%s'" % [son["id"], r0 - int(Game.profile["ryo"]), Gear.req_text(String(son["id"]), Game.profile)])
	Game.profile["equip"]["set"] = son["uid"]
	Gear.apply_look(Game.profile)
	print("TERZI giyilen ", Gear.equipped(Game.profile, "set").get("id"), " gorunus ", Game.profile["look"].get("set_id"))
	get_tree().quit()
