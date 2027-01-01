extends Node
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ready() -> void:
	await get_tree().process_frame
	main.shot_dir = "D:/Naruto 3D Game/_tmp/liste30"
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "konoha", "element": "katon", "hair_style": "s1"}
	main._start_new_game()
	main.player.respawn(Game.TEST_BAHCE)
	await _w(3.0)
	Hud.close_dialog()
	var pr = Game.profile
	pr["level"] = 85
	pr["rank"] = 1
	pr["natures"] = ["mokuton"]
	pr["elements"] = ["suiton", "doton", "katon"]
	Progress.clan_unlocks(false)
	print("SO mokuton ogrenilen=", pr["learned"].filter(func(j): return String(Data.jutsu.get(j, {}).get("element", "")) == "mokuton").size())
	for j in Data.jutsu:
		if not String(j).begins_with("_") and String(Data.jutsu[j].get("element", "")) in ["katon", "suiton"] and String(Data.jutsu[j].get("learn", "")) == "scroll" and not j in pr["learned"]: pr["learned"].append(j)
	var MN = LazyFx.g("Menus")
	var kat = pr["learned"].filter(func(j): return String(Data.jutsu.get(j, {}).get("element", "")) == "katon")
	MN.ninja_menu(main, "jutsu", kat[0])
	await _w(1.2)
	await main.shot("jm_0")
	MN._jutsu_gizli(pr)["el"].append("katon")
	MN.ninja_menu(main, "jutsu", pr["learned"].filter(func(j): return String(Data.jutsu.get(j, {}).get("element", "")) == "mokuton")[0])
	await _w(1.2)
	await main.shot("jm_1")
	print("SO BITTI")
	get_tree().quit()
