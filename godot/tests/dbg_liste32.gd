extends Node
## Ayarlar (dil / parlaklık), gece aydınlığı, ihanet penceresi, Ironman sınav yenilgisi
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _s(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/liste30/l32_%s.png" % ad)
func _dug(n: Node, yazi: String) -> Button:
	for b in n.find_children("*", "Button", true, false):
		if b.is_visible_in_tree() and yazi in b.text: return b
	return null
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "konoha", "element": "katon", "hair_style": "s1"}
	main._start_new_game()
	for _i in 80:
		if not main.get("loading"): break
		await _w(0.5)
	Hud.close_dialog()
	while Interiors.inst.busy: await _w(0.2)
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	await _w(2.0)
	var pl = main.player
	var pr = Game.profile
	main.world.env.time_of_day = 0.42
	var M = LazyFx.g("Menus")
	for d in ["tr", "en"]:
		Game.settings["lang"] = d
		LazyFx.g("Lang").apply(d)
		for t in ["general", "graphics"]:
			M._set_tab = t
			M.settings(func(): pass)
			M._set_tab = t
			await _w(0.6)
			for sc in get_tree().root.find_children("*", "ScrollContainer", true, false):
				if sc.is_visible_in_tree():
					for l in sc.find_children("*", "Label", true, false):
						if l.is_visible_in_tree() and (l.text.begins_with("Parlaklık") or l.text.begins_with("Brightness") or l.text.begins_with("Kendi dilini") or l.text.begins_with("Add your own")):
							sc.ensure_control_visible(l)
							sc.scroll_vertical += 150
							break
			await _w(0.4)
			await _s("ayar_%s_%s" % [d, t])
			M.settings_cancel()
			await _w(0.4)
	Game.settings["lang"] = "tr"
	LazyFx.g("Lang").apply("tr")
	var olay := []
	Orgs.ihanet_sor("Köyüne ihanet etmiş sayılacaksın: kaçak ninja olursun, av-ninjaları peşine düşer ve adın Bingo Kitabı'na yazılır.", "Evet, köyden kaç", func(): olay.append("evet"), func(): olay.append("geri"))
	await _w(0.8)
	await _s("ihanet")
	var b := _dug(get_tree().root, "vazgeçtim")
	if b: b.pressed.emit()
	await _w(0.6)
	Orgs.ihanet_sor("x", "Evet, köyden kaç", func(): olay.append("evet"))
	await _w(0.8)
	b = _dug(get_tree().root, "köyden kaç")
	if b: b.pressed.emit()
	await _w(0.6)
	print("SO ihanet penceresi: ", olay)
	Hud.close_dialog()
	pr["ironman"] = true
	ChuninExam.stage = 2
	pl.hp = 0.0
	Progress.on_player_died()
	for _i in 24:
		await _w(0.5)
		if pl.hp > 1.0: break
	print("SO %s Ironman sınavda yenildi: karakter duruyor=%s can=%.0f sınav=%s menüde=%s" % ["TAMAM" if not Game.profile.is_empty() and pl.hp > 1.0 else "SORUN", not Game.profile.is_empty(), pl.hp, ChuninExam.stage, not is_instance_valid(main.player)])
	print("SO BITTI")
	get_tree().quit()
