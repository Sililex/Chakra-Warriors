extends Node
## Konoha + Suna yeni takımları: köy ninjaları, terfi, elçi, dükkân
var main: Node
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await get_tree().create_timer(4.0).timeout
	while main.loading != null:
		await get_tree().create_timer(0.5).timeout
	var G: Script = load("res://scripts/core/gear.gd")
	var O: Script = load("res://scripts/actors/outfits.gd")
	for v in ["konoha", "suna", "kiri", "kumo", "iwa", "yu"]:
		for a in ["chunin", "jonin"]:
			var s := {}
			for k in 6:
				var L: Dictionary = O.call("roll", a, v)
				s[String(L.get("set_id", "-"))] = true
			var L2: Dictionary = CharacterModel.default_look()
			O.call("village_set", L2, v, a == "jonin")
			print("KOYTAK ", v, " ", a, " dogan ", s.keys(), " yerlesik ", L2.get("set_id", "-"))
	var pr: Dictionary = Game.profile
	for v in ["konoha", "suna", "kiri"]:
		pr["village"] = v
		for r in [2, 3]:
			Progress.promote(r)
			await get_tree().create_timer(0.6).timeout
			print("KOYTAK terfi ", v, " ", r, " giyilen ", G.call("equipped", pr, "set").get("id", "-"), " model ", Game.player.model.look.get("set_id", "-"))
	pr["village"] = "konoha"
	var st := {}
	for k in 80:
		for id in G.call("shop_stock", "c", "k%d" % k):
			st[id] = true
	for id in ["set_kogarashi", "set_kuretake", "set_shamal", "set_hakusa", "set_chunin", "set_jonin", "set_suna_chunin", "set_suna_jonin"]:
		print("KOYTAK dukkan ", id, " ", st.has(id), " ", G.call("item", id).get("price"))
	print("KOYTAK BITTI")
	get_tree().quit()
