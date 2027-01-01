extends Node
## Sınav gözetmenleriyle konuşma + "Kendini tanıt": tören gözetmeni (jōnin üniforması), salon gözetmeni, adaylar. Çökme denetimi
var main: Node


func _kisi(ad: String, rol: String, lk: Dictionary, ic: bool, at: Vector3) -> Villager:
	var v := Villager.new()
	v.role = rol
	v.display_override = ad
	v.look_extra = lk
	v.interior = ic
	get_tree().current_scene.add_child(v)
	v.global_position = at
	v.home = at
	v.goal = at
	return v


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.85, 0.3, 0.12), "top": Color(0.9, 0.45, 0.12), "eye": Color(0.2, 0.4, 0.9), "skin": Color(0.96, 0.8, 0.66)}
	await main._start_new_game()
	await get_tree().create_timer(2.0).timeout
	Hud.close_dialog()
	var p0: Vector3 = main.player.global_position
	var U: Dictionary = LazyFx.g("Outfits").uniform("jonin", "konoha")
	var L := [["Sınav Gözetmeni", "guard", U, false], ["Baş Gözetmen", "guard", U, false], ["Ön Eleme Gözetmeni", "teacher", {}, true], ["Kenta (aday)", "teacher", {}, true], ["Sınav Gözetmeni", "guard", U, true]]
	for i in L.size():
		var k: Array = L[i]
		var v := _kisi(k[0], k[1], k[2], k[3], p0 + Vector3(2.0 + i * 1.5, 0.2, 2))
		await get_tree().create_timer(0.6).timeout
		print("GOZ ", i, " ", k[0], " konuş")
		v.talk()
		await get_tree().create_timer(0.4).timeout
		var o: Array = Hud.last_options
		print("GOZ ", i, " seçenek ", o.map(func(z): return z.get("label")))
		for z in o:
			if String(z.get("label", "")).begins_with("Kendini"):
				print("GOZ ", i, " tanış")
				z["cb"].call()
				await get_tree().create_timer(1.2).timeout
				print("GOZ ", i, " tanıştı ", v.display, " kimlik ", v.get_meta("friend_id", ""))
				Hud.close_dialog()
				v.talk()
				await get_tree().create_timer(0.6).timeout
				print("GOZ ", i, " ikinci konuşma ", Hud.last_options.map(func(y): return y.get("label")))
				var fid := String(v.get_meta("friend_id", ""))
				v.queue_free()
				await get_tree().create_timer(2.5).timeout
				print("GOZ ", i, " silindi, kayıt duruyor ", LazyFx.g("Friends").all().has(fid))
				break
		Hud.close_dialog()
	Hud.close_dialog()
	await get_tree().create_timer(6.0).timeout
	print("GOZ bitti, çökme yok")
	get_tree().quit()
