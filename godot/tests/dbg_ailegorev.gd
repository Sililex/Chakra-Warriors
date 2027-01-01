extends Node
## Aile görevleri: her kaderin hikâyesi verilir, adımları kurulur, bitirilir; seçenek bir daha çıkmaz
var main: Node
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.3, 0.5), "bottom": Color(0.2, 0.2, 0.2), "eye": Color(0.3, 0.2, 0.1)}
	main._start_new_game()
	await get_tree().create_timer(4.0).timeout
	while main.loading != null:
		await get_tree().create_timer(0.5).timeout
	var K: Script = load("res://scripts/core/kin.gd")
	var Q: Script = load("res://scripts/core/kin_quests.gd")
	var pr: Dictionary = Game.profile
	pr["rank"] = 1
	var kac := 0
	for kay in ["baba", "anne", "ikisi", "tam"]:
		for i in (2 if kay == "tam" else 3):
			var ev: String = {"baba": "babasız", "anne": "annesiz", "ikisi": "yetim", "tam": "ikisi"}[kay]
			var ids: Dictionary = pr.get("kin_ids", {})
			for r in ids:
				Friends.all().erase(ids[r])
			pr.erase("kin_ids")
			pr.erase("kin_made")
			pr["active_mission"] = {}
			pr["kin_fate"] = {"ev": ev, "sib": [{"f": true, "elder": true}] if i == 0 else [], "care": "nine" if ev == "yetim" and i == 1 else ""}
			if kay == "tam":
				pr["kin_fate"]["tale_i"] = i
			K.call("ensure")
			if kay != "tam":
				pr["kin_fate"]["lost"] = (K.get_script_constant_map()["LOST"][kay] as Array)[i]
			var h := String(K.call("head"))
			var op: Array = (K.call("opts", h, null) as Array).filter(func(o): return String(o["label"]) == String(Q.get_script_constant_map()["W"])) if h != "" else []
			var inv0: Dictionary = (pr["inventory"] as Dictionary).duplicate()
			var para0 := int(pr["ryo"])
			if h != "" and op.size() == 1:
				op[0]["cb"].call()
			else:
				Q.set("_t", 0.0)
				Q.call("tick", 0.1)
			var pencere: bool = Hud.dialog_open()
			Hud.close_dialog()
			Q.call("start", h)
			var m: Dictionary = Missions.active()
			await get_tree().create_timer(0.5).timeout
			var s: Array = m.get("steps", [])
			var yer: Array = s[0]["at"] if s.size() > 0 else [0, 0]
			var vv: Dictionary = Game.village("konoha")
			var yas := int(Aging.person_years(Friends.all()[h])) if h != "" else 0
			print("GOREV ", kay, i, " evi ceviren ", Friends.all().get(h, {}).get("title", "mektup"), " yas ", yas, " secenek ", op.size(), " pencere ", pencere, " | ", LazyFx.g("Lang").t(String(m.get("title", "YOK"))),
				" adim ", s.map(func(x): return x["kind"]), " is ", s[0].get("work", "-") if s.size() > 0 else "-", " uzaklik ", int(Vector2(yer[0], yer[1]).distance_to(Vector2(vv["x"], vv["y"]))), " kurulan ", Missions.st.keys() if "st" in Missions else "?")
			if not m.is_empty():
				Q.call("done", m, true)
				pr["active_mission"] = {}
				kac += 1
			var fark := {}
			for k in pr["inventory"]:
				if int(pr["inventory"][k]) != int(inv0.get(k, 0)):
					fark[k] = int(pr["inventory"][k]) - int(inv0.get(k, 0))
			var tekrar: bool = not (Q.call("tale") as Array).is_empty()
			print("GOREV    odul ", fark, " para +", int(pr["ryo"]) - para0, " tekrar cikar ", tekrar, " son soz ", Hud.last_dialog.left(60))
			Hud.close_dialog()
	print("GOREV BITTI ", kac)
	get_tree().quit()
