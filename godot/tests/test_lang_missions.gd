extends Node
## İngilizcede akademi hikâyesini ve beş köyün bütün görev türlerini adım adım yürütür (adım işi yapılmaz, sıradakine geçilir);
## ekrana çıkan her yazı + görevin bütün sözleri _tmp/i18n/audit_gorev.jsonl'a:  python tools/i18n_audit.py _tmp/i18n/audit_gorev.jsonl
var main: Node
var out: FileAccess
var seen := {}
var acc := 0.0
const SLOT := 197
const SHOWN := ["title", "brief", "giver", "text", "say", "say_if", "line", "label", "reply", "reply_bad", "finds", "reunion_say", "name", "ename", "desc"]


func _put(tag: String, t: String) -> void:
	if t.length() >= 2 and not seen.has(t):
		seen[t] = true
		out.store_line(JSON.stringify([tag, t]))


func _scan(n: Node) -> void:
	for c in n.get_children():
		if (c is CanvasItem or c is Node3D) and not c.visible:
			continue
		if c is Label or c is Button or c is RichTextLabel or c is Label3D:
			_put("ekran", c.text if c is RichTextLabel or c.auto_translate_mode == Node.AUTO_TRANSLATE_MODE_DISABLED else c.tr(c.text))
		_scan(c)


func _process(dt: float) -> void:
	acc += dt
	if out and acc > 0.1 and Lang.is_en():
		acc = 0.0
		_scan(get_tree().root)


func _deep(v: Variant, shown := false) -> void:
	if v is Dictionary:
		for k in v:
			_deep(v[k], String(k) in SHOWN)
	elif v is Array:
		for x in v:
			_deep(x, shown)
	elif v is String and shown:
		_put("soz", Lang.t(v))


func _w(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	DirAccess.make_dir_recursive_absolute("D:/proje/Naruto 3D/_tmp/i18n")
	main.creator_state = {"slot": SLOT, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.9, 0.45, 0.12), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	Lang.apply("en")
	out = FileAccess.open("D:/proje/Naruto 3D/_tmp/i18n/audit_gorev.jsonl", FileAccess.WRITE)
	main._start_new_game()
	await get_tree().create_timer(4.0).timeout
	Hud.close_dialog()
	# akademi hikâyesi
	for i in 5:
		if i == 4:
			Progress.promote(1)
		Progress.set_story(i)
		_put("hikaye", Lang.t(Progress.objective_text()))
		if i == 3:
			Game.profile["flags"]["academy_passed"] = true
			_put("hikaye", Lang.t(Progress.objective_text()))
		await _w(20)
	print("HIKAYE adım=", Progress.story())
	var n := 0
	var steps := 0
	# uzun sürer (köy başına ~4 dk): _tmp/i18n/koyler.txt varsa yalnız orada yazan köyler (ör. "kiri,kumo")
	var vs := ["konoha", "suna", "kiri", "kumo", "iwa"]
	if FileAccess.file_exists("D:/proje/Naruto 3D/_tmp/i18n/koyler.txt"):
		vs = Array(FileAccess.get_file_as_string("D:/proje/Naruto 3D/_tmp/i18n/koyler.txt").strip_edges().split(","))
	for v in vs:
		Missions.board_village = v
		var ms: Array = []
		for r in ["D", "C", "B", "A", "S"]:
			ms.append_array(Missions._templates(r, v))
			for sp in MissionGen.specs(v, [r], 6):
				var m2: Dictionary = Missions._from_spec(v, sp)
				if not m2.is_empty():
					m2.merge({"rank": r, "village": v, "type": "quest", "giver": m2.get("giver", "")}, true)
					ms.append(m2)
		for m in ms:
			n += 1
			_deep(m)
			Missions._brief(m)
			await _w(3)
			_scan(get_tree().root)
			Hud.close_dialog()
			Missions.accept(m)
			_deep(Missions.active())
			var guard := 0
			while not Missions.active().is_empty() and guard < 12:
				guard += 1
				steps += 1
				await _w(2)
				var s: Dictionary = Missions._cur()
				var id = s.get("npc_id", s.get("npc", {}).get("id", ""))
				var np = Missions.npcs.get(id)
				if np != null and is_instance_valid(np) and Missions.on_quest_talk(np):
					await _w(2)
				_scan(get_tree().root)
				Hud.close_dialog()
				if Missions.active().is_empty():
					break
				var i0 := int(Missions.active()["step"]) + 1
				if i0 >= int(Missions.active()["count"]):
					Missions.complete()
				else:
					Missions.active()["step"] = i0
					Missions._begin_step()
			_scan(get_tree().root)
			if not Missions.active().is_empty():
				Missions.abandon()
		out.flush()
		print("GOREV köy=", v, " görev=", n, " adım=", steps, " yazı=", seen.size())
	out.close()
	out = null
	Game._flush_saves()
	Game.delete_slot(SLOT)
	Lang.apply("tr")
	print("BITTI")
	get_tree().quit()
