extends Node
## Klan: kuruluş, başa geçme, yönetim, Kage'nin istekleri, zaman; KOY=konoha,ame,... VAR: görüntü _tmp/klan/klan_<n>.png
var main: Node
var CL: Script
var CP: Script
var CF: Script
func _w(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout

func _foto(ad: String) -> void:
	await get_tree().create_timer(2.5, true, false, true).timeout
	print("KLAN foto ", ad, " karartma ", get_tree().root.get_children().filter(func(n): return n is CanvasLayer).map(func(n): return n.name))
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://../_tmp/klan/klan_%s.png" % ad)

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": OS.get_environment("KOY0") if OS.get_environment("KOY0") != "" else "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.3, 0.5), "bottom": Color(0.2, 0.2, 0.2), "eye": Color(0.3, 0.2, 0.1), "skin": Color(0.9, 0.75, 0.62)}
	main._start_new_game()
	await _w(4.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	CL = load("res://scripts/core/clan_lead.gd")
	CP = load("res://scripts/core/clan_politics.gd")
	CF = load("res://scripts/core/clan_folk.gd")
	var pr: Dictionary = Game.profile
	var it := {"giver": "Kage", "kage_office": true}
	print("KLAN dunya hazir ", WorldPeople.data().get("init", false), " | genin secenek ", CL.kage_opts(it).size(), " neden ", CL.found_why())
	pr["rank"] = 2
	pr["ryo"] = 200000
	for vid in OS.get_environment("KOY").split(",", false):
		pr["village"] = vid
		if not pr.has("rep"):
			pr["rep"] = {}
		pr["rep"][vid] = 60
		for k in ["own_clan", "clan_lead"]:
			pr.erase(k)
		pr["active_mission"] = {}
		var evvel: Array = CP.clans_of(vid)
		var hata: String = CL.found("", 0, 0)
		var s: String = CL.found("Akebono", 1, 2)
		var c: String = CL.mine()
		var r: Dictionary = CF.rec(vid, c)
		print("KLAN ", vid, " kuruldu ", s == "", " (adsiz: ", hata, ") baska klan ", evvel.size(), " uye ", CF.members(vid, c).size(), " ninja ", CF.ninjas(vid, c).size(), " vekil ", CF.pname(CF.head(vid, c), c), " ev ", (r.get("xd", []) as Array).size(), " bas ", CL.is_head(), " bag ", CP.rec(vid, c)["rel"], " listede ", c in CP.clans_of(vid))
		CL.cash(1000)
		pr["clan_lead"]["cash"] = 30000
		var o := [CL.send(vid, c, "D"), CL.send(vid, c, "B"), CL.raise(vid, c), CL.household(vid, c), CL.gather(vid, c), CL.cash(-1000)]
		print("KLAN ", vid, " yonetim ", o, " uye ", CF.members(vid, c).size(), " soz ", CL.say(c), " kasa ", pr["clan_lead"]["cash"])
		for k in ["vergi", "asker", "is", "baris"]:
			var foe := String(CP.clans_of(vid).filter(func(x): return x != c).front()) if CP.clans_of(vid).size() > 1 else ""
			if k == "baris" and foe == "":
				continue
			for p in CF.members(vid, c):
				p.erase("away")
			pr["clan_lead"]["req"] = {"k": k, "until": Aging.clock() + 600.0, "told": true, "n": 1, "foe": foe}
			CL.audience(it)
			var soru: bool = Hud.dialog_open()
			Hud.close_dialog()
			var b0 := int(CP.rec(vid, c)["rel"])
			var cv: String = CL.accept(vid, c)
			if k == "is":
				CL.done(Missions.active(), true)
				pr["active_mission"] = {}
			print("KLAN ", vid, " istek ", k, " soru ", soru, " -> ", cv, " bag ", b0, " > ", CP.rec(vid, c)["rel"], " bitti ", (pr["clan_lead"]["req"] as Dictionary).is_empty())
		pr["clan_lead"]["req"] = {"k": "vergi", "until": Aging.clock() + 600.0, "told": true, "n": 500, "foe": ""}
		print("KLAN ", vid, " red ", CL.refuse(vid, c), " bag ", CP.rec(vid, c)["rel"])
		CP.rec(vid, c)["rel"] = 45
		var rr := []
		for k in ["odenek", "koltuk", "ev"]:
			pr["clan_lead"].erase("ask_at")
			rr.append(CL.ask(vid, c, k))
		print("KLAN ", vid, " dilek ", rr, " ev ", (r.get("xd", []) as Array).size())
		# zaman: işler döner, aidat toplanır, yeni istek gelir
		var n0: int = (pr["clan_lead"]["jobs"] as Array).size()
		for j in pr["clan_lead"]["jobs"]:
			j["end"] = 0.0
		pr["clan_lead"]["due"] = 0.0
		pr["clan_lead"]["req_at"] = 0.0
		CL._t = 0.0
		CL.tick(0.1)
		print("KLAN ", vid, " zaman: is ", n0, " > ", (pr["clan_lead"]["jobs"] as Array).size(), " kasa ", pr["clan_lead"]["cash"], " yeni istek ", pr["clan_lead"]["req"].get("k", "yok"), " uye ", CF.members(vid, c).size())
		for i in 40:
			CP._clan_tick(vid, c)
		CF._year(vid, c)
		print("KLAN ", vid, " 40 tur + 1 yil sonra uye ", CF.members(vid, c).size(), " bag ", CP.rec(vid, c)["rel"])
		if vid == OS.get_environment("KOY0"):
			print("KLAN evler ", vid, " cati ", (Builder.roof_points as Dictionary).get(vid, []).size(), " klanin evi ", CF.clan_doors(vid, c).size())
			var gr: Array = ClanWorld._groups.get(vid, []).filter(func(g): return g["clan"] == c)
			print("KLAN mahalle grubu ", gr.size(), " yer ", gr[0]["spots"] if not gr.is_empty() else [])
			CL.form = false
			CL._page()
			print("KLAN sayfa acildi ", Game.paused)
			await _foto("yonetim")
			main.resume()
	# kuruluş sayfası
	var ev: String = "konoha"
	if OS.get_environment("FOTO") == "1":
		get_tree().quit()
		return
	pr["village"] = ev
	pr.erase("own_clan")
	pr.erase("clan_lead")
	CL.form = true
	CL._page()
	await _foto("kurulus")
	main.resume()
	# var olan klanın başına geçme
	pr["clan"] = String(CP.clans_of(ev)[0])
	var k0: String = CL.mine()
	print("KLAN var olan ", k0 != "", " bas ", CL.is_head(), " chunin: ", CL.head_why(k0))
	pr["rank"] = 3
	print("KLAN jonin, soz 0: ", CL.head_why(k0))
	CL.done({"cl": ["say", ev, k0]}, true)
	CL.done({"cl": ["say", ev, k0]}, false)
	print("KLAN is sonrasi soz ", CL.say(k0))
	CL.say_add(k0, 60)
	pr["level"] = 95
	var ev_n := 0
	for i in 300:
		var v: Array = CL.vote(ev, k0)
		ev_n += 1 if int(v[0]) * 2 > int(v[1]) else 0
	print("KLAN neden '", CL.head_why(k0), "' oy kazanma %", ev_n / 3)
	CL.become(ev, k0)
	print("KLAN basa gecti ", CL.is_head(), " vekil ", CF.head(ev, k0).get("hd", false), " aidat ", CL.dues(ev, k0))
	pr["clan_say"][k0] = 0
	CL._t = 0.0
	CL.tick(0.1)
	print("KLAN soz 0 -> bas ", CL.is_head())
	print("KLAN BITTI")
	get_tree().quit()
