extends Node
## Kıyafette köy şartı yok: raf, satın alma şartı, kuşanma (chūnin / jōnin / ANBU / Kage)
var main: Node
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await get_tree().create_timer(4.0).timeout
	while main.loading != null:
		await get_tree().create_timer(0.5).timeout
	var G: Script = load("res://scripts/core/gear.gd")
	var pr: Dictionary = Game.profile
	var ev := String(pr.get("village", "konoha"))
	for r in [1, 2, 3, 4, 6]:
		pr["rank"] = r
		var yab := {}
		var kapali := 0
		var ucretsiz := 0
		var enc := 0
		for k in 60:
			var st: Array = G.call("shop_stock", "c", "k%d" % k)
			enc = maxi(enc, st.size())
			for id in st:
				var it: Dictionary = G.call("item", id)
				var v := String(it.get("village", G.get_script_constant_map()["ANBU_VID"].get(id, G.get_script_constant_map()["KAGE_VID"].get(id, ""))))
				if int(it.get("price", 0)) <= 0:
					ucretsiz += 1
				if v != "" and v != ev:
					yab[id] = String(G.call("req_text", id, pr))
					if yab[id] != "":
						kapali += 1
		var sebep := {}
		for id in yab:
			sebep[yab[id]] = int(sebep.get(yab[id], 0)) + 1
		print("KOYKIY rutbe ", r, " baska koy kiyafeti rafta ", yab.size(), " sartlar ", sebep, " bedava ", ucretsiz, " en dolu raf ", enc)
	pr["rank"] = 3
	for id in ["set_suna_jonin", "set_kiri_chunin", "set_yu_osa", "set_hokage", "set_mizukage", "set_anbu_kiri"]:
		print("KOYKIY sart ", id, " -> '", G.call("req_text", id, pr), "' ozet '", G.call("req_summary", id), "'")
	G.call("grant", pr, "set_suna_jonin", "set")
	G.call("apply_look", pr)
	Game.player.rebuild_model()
	await get_tree().create_timer(2.0).timeout
	print("KOYKIY giyilen ", G.call("equipped", pr, "set").get("id", "-"))
	print("KOYKIY BITTI")
	get_tree().quit()
