extends Node
## Tek Ebedi göz Susanoo vermez; iki göz verir; eski yanlış hak silinir; gerçek hak gözsüz de kalır
var main: Node

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 97, "name": "Deneme", "gender": "m", "clan": "uchiha", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await get_tree().create_timer(3.0).timeout
	while main.loading != null:
		await get_tree().create_timer(0.5).timeout
	var pl = Game.player
	for i in 40:
		if pl != null:
			break
		await get_tree().create_timer(0.5).timeout
		pl = Game.player
	var ey = pl.combat.modes.eyes
	var pr = Game.profile
	var G = LazyFx.g("Gear")
	if not pr.get("flags") is Dictionary:
		pr["flags"] = {}
	var dene = func(ad: String, sag: String, sol: String, bayrak: bool, cift: bool):
		pr["flags"].erase("ems_susanoo")
		pr["flags"].erase("ems_susanoo_cift")
		if bayrak:
			pr["flags"]["ems_susanoo"] = true
		if cift:
			pr["flags"]["ems_susanoo_cift"] = true
		if not pr.get("equip") is Dictionary:
			pr["equip"] = {}
		for q in [["sag_goz", sag], ["sol_goz", sol]]:
			if q[1] == "":
				pr["equip"].erase(q[0])
			else:
				var no: int = 900000 + int(pr["gear"].size())
				pr["gear"].append({"uid": no, "id": q[1], "lvl": 3})
				pr["equip"][q[0]] = no
		ey._blind_tick(0.016)
		print("SO   tek_ms %s goz_kademe %s" % [Susanoo.tek_ms(pr), Susanoo.goz_kademe(pr)])
		print("SO %s: sag %s sol %s acilir %s hak %s" % [ad, ey._raw_kind("sag"), ey._raw_kind("sol"), ey._can_susanoo(), Susanoo.bound(pr)])
	print("SO kusam alani ", G.equipped(pr, "sag_goz"), " anahtarlar ", pr.keys().filter(func(k): return "eq" in String(k)))
	dene.call("tek ebedi", "goz_ems", "", false, false)
	dene.call("tek ebedi eski hak", "goz_ems", "", true, false)
	dene.call("tek mangekyo eski hak", "goz_mangekyo", "", true, false)
	dene.call("iki mangekyo", "goz_mangekyo", "goz_mangekyo", false, false)
	dene.call("iki ebedi", "goz_ems", "goz_ems", false, false)
	dene.call("gozsuz gercek hak", "", "", true, true)
	var M2 = load("res://scripts/core/meal_invite.gd")
	var esk = Game.settings.get("hayatta_kalma", "hafif")
	Game.settings["hayatta_kalma"] = "zor"
	M2.fed()
	pr["ate_t"] = Aging.clock() - 1100.0
	print("SO tokken aclik ", M2.aclik(), " ac mi ", M2.hungry())
	Buffs.remove("tok")
	print("SO etki bitince aclik ", M2.aclik())
	Game.settings["hayatta_kalma"] = esk
	get_tree().quit()
