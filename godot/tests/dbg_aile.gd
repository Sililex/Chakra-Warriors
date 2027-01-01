extends Node
## Rastgele başlangıç ailesi: dağılım, dört kader (ev halkı, yatak, konuşma, para), ev görüntüsü
var main: Node
const OUT := "res://../_tmp/aile/"

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await get_tree().create_timer(4.0).timeout
	while main.loading != null:
		await get_tree().create_timer(0.5).timeout
	var K: Script = load("res://scripts/core/kin.gd")
	var KT: Script = load("res://scripts/core/kin_talk.gd")
	var TK: Script = load("res://scripts/core/talk.gd")
	var pr: Dictionary = Game.profile
	print("AILE ilk oyun: ", pr.get("kin_fate", {}), " para ", pr.get("ryo"), " | ", K.call("fate_text"))
	var say := {}
	var sib := {}
	var yalniz := 0
	for i in 4000:
		var fa: Dictionary = K.call("roll_fate")
		say[fa["ev"]] = int(say.get(fa["ev"], 0)) + 1
		var n: int = (fa["sib"] as Array).size()
		sib[n] = int(sib.get(n, 0)) + 1
		if String(fa["ev"]) == "yetim" and n == 0 and String(fa["care"]) == "":
			yalniz += 1
	print("AILE dagilim 4000: ", say, " kardes ", sib, " tek basina ", yalniz)
	var cam := Camera3D.new()
	add_child(cam)
	cam.fov = 78.0
	var kader: Array = [
		{"ad": "ikisi3", "ev": "ikisi", "sib": [{"f": true, "elder": true}, {"f": false, "elder": false}, {"f": true, "elder": false}], "care": ""},
		{"ad": "babasiz1", "ev": "babasız", "sib": [{"f": false, "elder": false}], "care": ""},
		{"ad": "annesiz2", "ev": "annesiz", "sib": [{"f": false, "elder": true}, {"f": true, "elder": false}], "care": ""},
		{"ad": "yetim_nine", "ev": "yetim", "sib": [{"f": true, "elder": false}], "care": "nine"},
		{"ad": "yetim_abla", "ev": "yetim", "sib": [{"f": true, "elder": true}], "care": ""},
		{"ad": "yetim_tek", "ev": "yetim", "sib": [], "care": ""}]
	for kd in kader:
		var ids: Dictionary = pr.get("kin_ids", {})
		for r in ids:
			Friends.all().erase(ids[r])
		pr.erase("kin_ids")
		pr.erase("kin_made")
		pr["ryo"] = 150
		pr["story"] = 0
		pr["inventory"] = {"kunai": 1, "shuriken": 1, "salve": 2, "pill": 1}
		pr["kin_fate"] = {"ev": kd["ev"], "sib": kd["sib"], "care": kd["care"]}
		K.call("ensure")
		K.call("_start_goods", String(kd["ev"]))
		var h := String(K.call("head"))
		print("AILE == ", kd["ad"], " para ", pr["ryo"], " canta ", pr["inventory"], " evi ceviren ", Friends.all().get(h, {}).get("title", "-"), " ogreten ", Friends.all().get(String(K.call("teacher")), {}).get("title", "-"))
		print("AILE    ", K.call("fate_text"))
		var ters := 0
		var deneme := 0
		for r in pr["kin_ids"]:
			var id := String(pr["kin_ids"][r])
			var f: Dictionary = Friends.all()[id]
			print("AILE    ", r, " ", f["title"], " ", f["name"], " yas ", int(Aging.person_years(f)), " durum '", f["status"], "' secenek ", (K.call("opts", id, null) as Array).map(func(o): return o["label"]))
			if String(f["status"]) != "":
				continue
			var kk := String(KT.call("key", f))
			for q in 60:
				var lines: Array = [Friends.greeting(id), KT.call("hello", kk, "Deneme")]
				for key in ["antrenman", "aile", "şaka", "dedikodu", "övgü"]:
					var t: Array = TK.call("kin_topic", f, kk, key)
					lines.append(t[0])
				lines.append_array(KT.call("meal", kk))
				for ev in ["gift_like", "gift_hate", "gift_ok", "gift_cold", "gift_spam", "provoke", "sorry_ok", "sorry_no", "flirt_start", "friend_only", "compliment", "date_yes", "date_no", "breakup", "baby", "propose_no", "meet"]:
					lines.append(TK.call("react", f, ev, "Dango"))
				for l in lines:
					deneme += 1
					if not KT.call("fits", String(l), kk):
						ters += 1
						if ters < 4:
							print("AILE    TERS ", kk, ": ", l)
		print("AILE    soz ", deneme, " ters ", ters)
		if Interiors.inst.inside != "":
			await Interiors.inst.exit()
			await get_tree().create_timer(0.8).timeout
		for it in Interact.items:
			if String(it.get("room", "")) == "home_player" and not it.get("interior", false):
				Game.player.global_position = it.get("out", it["pos"]) + Vector3(0, 0.5, 0)
				await Interiors.inst.enter(it)
				break
		await get_tree().create_timer(5.0).timeout
		var hl = HomeLife.cur
		print("AILE    ev ici '", Interiors.inst.inside, "' ev sahibi ", is_instance_valid(hl) and is_instance_valid(hl.sp), " digerleri ", hl.folk.size() if is_instance_valid(hl) else -1)
		if is_instance_valid(hl):
			cam.global_position = Interiors.inst.L(-hl.W * 0.5 + 0.7, hl.H - 0.45, 0.8)
			cam.look_at(Interiors.inst.L(hl.W * 0.14, 0.2, hl.D * 0.5))
			cam.make_current()
			await get_tree().create_timer(0.6).timeout
			get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path(OUT) + "ev_%s.jpg" % kd["ad"], 0.9)
	print("AILE BITTI")
	get_tree().quit()
