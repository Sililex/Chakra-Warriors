extends Node
## İngilizcede bütün menü ekranlarını açar, görünen her yazıyı _tmp/i18n/audit_ekran.jsonl'a döker. Ayıklama:
##   python tools/i18n_audit.py _tmp/i18n/audit_ekran.jsonl
var main: Node
var out: FileAccess
var seen := {}


func _w(n := 8) -> void:
	for i in n:
		await get_tree().process_frame


func _dump(tag: String, root: Node = null) -> void:
	await _w()
	var c := 0
	for l in (root if root else Hud.dialog_layer).find_children("*", "", true, false):
		if not (l is CanvasItem and l.is_visible_in_tree()) or l.is_queued_for_deletion():
			continue
		var ts: Array = []
		if l is Label or l is Button or l is RichTextLabel:
			ts.append(l.text if l is RichTextLabel or not l.can_auto_translate() else l.tr(l.text))
		if l is Control and l.tooltip_text != "":
			ts.append(l.tr(l.tooltip_text))
		for t in ts:
			c += 1
			if String(t).length() >= 2 and not seen.has(t):
				seen[t] = true
				out.store_line(JSON.stringify([tag, t]))
	out.flush()
	print("EKRAN %s: %d yazı" % [tag, c])


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await _w(3)
	DirAccess.make_dir_recursive_absolute("D:/proje/Naruto 3D/_tmp/i18n")
	out = FileAccess.open("D:/proje/Naruto 3D/_tmp/i18n/audit_ekran.jsonl", FileAccess.WRITE)
	Lang.apply("en")
	main.start_creator(97)
	await _w(30)
	for t in ["kimlik", "gorunum", "kiyafet"]:
		Menus._ctab = t
		main.creator_state["clan"] = "yuki"
		for k in 14:   # her seçicide sırayla ileri
			var bs := Hud.dialog_layer.find_children("*", "Button", true, false).filter(func(b): return b.is_visible_in_tree() and String(b.text) in ["▶", ">", "›"])
			if k < bs.size():
				bs[k].pressed.emit()
			await _dump("yarat_%s_%d" % [t, k])
	main.creator_state = {"slot": 97, "name": "Test", "gender": "m", "clan": "yuki", "element": "suiton", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await get_tree().create_timer(3.0).timeout
	Hud.close_dialog()
	var pr: Dictionary = Game.profile
	pr["story"] = 999
	pr["level"] = 160
	pr["rank"] = 4
	pr["ryo"] = 500000
	for k in 60:
		WorldPeople  # dünya hazır
		WorldAkatsuki.world_tick()
	for k in 4:
		Missions._bb_new()
	var i := 0
	for jid in Data.jutsu:
		i += 1
		if i % 9 == 0 and not String(jid).begins_with("_") and not jid in pr["learned"]:
			pr["learned"].append(jid)
	JournalUI.picker_open = true
	for t in Menus.TABS:
		Menus.ninja_menu(main, t[0])
		await _dump("sekme_" + t[0])
		Menus.clear()
	Menus.ninja_menu(main, "family")
	await _dump("sekme_family")
	# jutsu ayrıntıları
	i = 0
	for jid in pr["learned"]:
		i += 1
		if i % 4 == 0:
			Menus.clear()
			Menus.ninja_menu(main, "jutsu", String(jid))
			await _dump("jutsu_" + String(jid))
	for v in ["konoha", "kiri", "suna", "kumo", "iwa"]:
		Menus.clear()
		Menus.mission_board(v)
		await _dump("pano_" + v)
	Menus.clear()
	Menus.bingo_book(main)
	await _dump("bingo")
	var d: Dictionary = WorldAkatsuki.D()
	if WorldAkatsuki.exists():
		var free: int = (d["slots"] as Array).find("", 1)
		free = 1 if free < 0 else free
		d["slots"][free] = "player"
		d["me"] = {"ring": free}
		for t in ["genel", "kasa", "bingo", "uye", "hedef"]:
			Menus.clear()
			LazyFx.g("AkatsukiPanel").open(t)
			await _dump("akatsuki_" + t)
	Menus.clear()
	LazyFx.g("OrgPanel").open("kur")
	await _dump("orgut_kur")
	for t in ["gorev", "koy", "klan", "diplomasi", "olay", "kayit"]:
		Menus.clear()
		LazyFx.g("KageDesk").open(t)
		await _dump("kage_" + t)
	Menus.clear()
	Menus.pause(main)
	await _dump("duraklat")
	for tb in Menus.SET_TABS:
		Menus._set_tab = tb[0]
		Menus.settings(func(): pass)
		await _dump("ayar_" + tb[0])
	Menus.controls(func(): pass)
	await _dump("tuslar")
	Hud.close_dialog()
	Menus.clear()
	await _dump("gosterge", Hud)
	Lang.apply("tr")
	print("BITTI")
	get_tree().quit()
