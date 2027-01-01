extends Node
## 2026-12-27: parşömenle elle jutsu öğrenme ve çanta
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _ok(ad: String, iyi: bool, ek := "") -> void:
	print("DORT %s %s %s" % ["GECTI" if iyi else "KALDI", ad, ek])
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.2, 0.15, 0.1), "eye": Color(0.2, 0.15, 0.1), "skin": Color(0.96, 0.8, 0.66), "top": Color(0.2, 0.32, 0.22), "bottom": Color(0.15, 0.15, 0.17), "pants": Color(0.15, 0.15, 0.17), "age": "adult"}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	await _w(3.0)
	Hud.close_dialog()
	var pl = Game.player
	var pr: Dictionary = Game.profile
	var inv: Dictionary = pr["inventory"]
	var C = LazyFx.g("JutsuCalisma")
	pr["elements"] = ["katon", "suiton"]
	if not pr.has("mastery"):
		pr["mastery"] = {}
	for m in ["ninjutsu", "taijutsu", "genjutsu", "kenjutsu", "chakra", "dayaniklilik", "shurikenjutsu", "fuinjutsu", "iryo", "kuchiyose"]:   # Güç ustalıktan hesaplanır: elle yazılan sayı bir saniyede geri dönüyordu
		pr["mastery"][m] = 100.0
	pr["level"] = 100
	pr["rank"] = 3
	pl.apply_profile_stats()
	Progress._ensure_scroll_items()
	var iid := ""
	for k in Data.items:
		var it = Data.items[k]
		if it is Dictionary and it.get("kind", "") == "scroll" and Data.jutsu.has(it.get("jutsu", "")):
			var jj: Dictionary = Data.jutsu[it["jutsu"]]
			if String(jj.get("element", "")) == "katon" and (jj.get("seals", []) as Array).size() >= 3 and not it["jutsu"] in pr["learned"] and int(jj.get("level", 1)) <= 100:
				iid = k
				break
	print("DORT parsomen ", iid)
	var jid := String(Data.items[iid]["jutsu"])
	pr["ryo"] = 99999
	Hud._buy(iid, "Parşömen", [iid])
	await _w(0.3)
	_ok("alinca_cantaya_girer", int(inv.get(iid, 0)) == 1 and not jid in pr["learned"], "%s, ryo %d" % [jid, int(pr["ryo"])])
	var r0 := int(pr["ryo"])
	Hud._buy(iid, "Parşömen", [iid])
	_ok("ikinci_kez_satilmaz", int(pr["ryo"]) == r0)
	Hud.close_dialog()
	main.resume()
	Game._migrate_jutsu_ids()
	_ok("kayit_acilisinda_durur", int(inv.get(iid, 0)) == 1)
	main._pause()
	LazyFx.g("Menus")._inv_filter = "all"
	LazyFx.g("Menus")._inv_sel = iid
	LazyFx.g("Menus").ninja_menu(main, "inv")
	await _w(0.8)
	await _cek("canta")
	main.resume()
	await _w(0.3)
	var w = load("res://scripts/ui/muhur_calisma.gd").ac(jid)
	await _w(1.0)
	_ok("pencere_acik_kalir", is_instance_valid(w) and Game.ui_open)
	var c0: float = pl.chakra
	w._basla()
	_ok("chakra_yer", pl.chakra < c0, "%.0f -> %.0f" % [c0, pl.chakra])
	_tus(C.tuslar()[C.MUHURLER.find(String(w.sira[0]))])
	await _w(0.35)
	_ok("dogru_tus_ilerler", w.idx == 1, "faz %s" % w.faz)
	await _cek("muhur")
	_tus(C.tuslar()[(C.MUHURLER.find(String(w.sira[1])) + 1) % 12])
	await _w(0.2)
	_ok("yanlis_muhur_bozar", w.faz == "son" and C.yapilan(jid) == 0, w.yazi)
	var g: int = C.gerekli(jid)
	C.kayit()[jid] = {"ok": g - 2}
	for tur in 2:
		pl.chakra = pl.max_chakra
		w._basla()
		_ok("sira_gizli", w._gizli())
		while is_instance_valid(w) and w.faz == "muhur":
			_tus(C.tuslar()[C.MUHURLER.find(String(w.sira[w.idx]))])
			await _w(0.12)
		if tur == 0:
			await _w(0.4)
			await _cek("denge")
		var bit := Game.now() + 20.0   # gerçek boşluk tuşuyla dengele
		var bas := false
		while is_instance_valid(w) and w.faz == "denge" and Game.now() < bit:
			var ist: bool = (w.ibre + w.hiz * 0.35 > w.bant) == (String(w.j.get("element", "")) == "katon")
			if ist != bas:
				bas = ist
				_tus(KEY_SPACE, bas)
			await get_tree().process_frame
		_tus(KEY_SPACE, false)
		print("DORT tur %d yapilan %d / %d, bilinen %s" % [tur, C.yapilan(jid), g, jid in pr["learned"]])
		await _w(0.3)
	_ok("ogrenildi", jid in pr["learned"] and int(inv.get(iid, 0)) == 0 and not is_instance_valid(w))
	_ok("oyun_serbest", not Game.ui_open and pl.hp > 0.0)
	pr["ryo"] = 5000
	var hj := ""
	print("DORT guc %d" % int(pr["level"]))
	for k in Data.jutsu:
		if not String(k).begins_with("_") and Data.jutsu[k] is Dictionary and String(Data.jutsu[k].get("learn", "")).begins_with("trainer:") and Progress.can_learn(k) == "":
			hj = k
			break
	Progress._buy_learn(hj, 100)
	_ok("hoca_deftere_yazar", hj in C.notlar() and not hj in pr["learned"] and int(pr["ryo"]) == 4900, hj)
	Progress._buy_learn(hj, 100)
	_ok("hoca_iki_kez_almaz", int(pr["ryo"]) == 4900)
	print("DORT BITTI")
	Game.delete_slot(96)
	Game.profile = {}
	get_tree().quit()

func _tus(kod: int, bas := true) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = kod
	e.keycode = kod
	e.pressed = bas
	Input.parse_input_event(e)

func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("res://../_tmp/calisma_%s.jpg" % ad, 0.92)
