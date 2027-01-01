extends Node
## İngilizcede konuşma ve görev üreticilerini binlerce kez çalıştırır, her sözü çevirip _tmp/i18n/audit_soz.jsonl'a döker:
##   python tools/i18n_audit.py _tmp/i18n/audit_soz.jsonl
var main: Node
var out: FileAccess
var seen := {}
const SLOT := 197


func _say(tag: String, s: Variant) -> void:
	var t := String(s)
	if t.length() < 2 or seen.has(t):
		return
	seen[t] = true
	out.store_line(JSON.stringify([tag, Lang.t(t)]))


func _deep(tag: String, v: Variant) -> void:
	if v is String:
		_say(tag, v)
	elif v is Array:
		for x in v:
			_deep(tag, x)


func _mk(nm: String, extra: Dictionary) -> String:
	var id = Friends.add_person(nm, {"gender": "f", "hair": Color(0.2, 0.1, 0.1)}, 2, "patrol", "konoha", Game.player.global_position)
	Friends.all()[id].merge(extra, true)
	return id


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	DirAccess.make_dir_recursive_absolute("D:/proje/Naruto 3D/_tmp/i18n")
	out = FileAccess.open("D:/proje/Naruto 3D/_tmp/i18n/audit_soz.jsonl", FileAccess.WRITE)
	main.creator_state = {"slot": SLOT, "name": "Test", "gender": "m", "clan": "yuki", "village": "konoha", "element": "suiton", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.1, 0.1, 0.1), "skin": Color(0.9, 0.75, 0.6), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await get_tree().create_timer(3.0).timeout
	Hud.close_dialog()
	Lang.apply("en")
	var ids := {"es": _mk("Ayame", {"romance": "eş", "bond": 90}), "sevgili": _mk("Emi", {"romance": "sevgili", "bond": 70}), "cocuk": _mk("Ren", {"child": true, "bond": 80}), "ogrenci": _mk("Sota", {"pupil": true, "bond": 50, "rank": 0}), "hoca": _mk("Genma", {"squad_key": "sensei", "bond": 50}), "takim": _mk("Kaito", {"squad_key": "a", "bond": 50}), "dost": _mk("Hana", {"bond": 80}), "arkadas": _mk("Miki", {"bond": 30}), "tanidik": _mk("Yuna", {"bond": 5})}
	for k in Kin.pr().get("kin_ids", {}):
		ids["kin_" + String(k)] = String(Kin.pr()["kin_ids"][k])
	var pl = Game.player
	for rank in 6:
		Game.profile["rank"] = rank
		Aging.set_years(Game.profile, [8.0, 13.0, 17.0, 22.0, 35.0, 65.0][rank])
		pl.hp = pl.max_hp * (0.2 if rank % 2 == 1 else 1.0)
		for r in ids:
			var f: Dictionary = Friends.all()[ids[r]]
			for tr in ["ciddi", "neşeli", "utangaç", "gururlu", "sıcakkanlı", "alaycı"]:
				f["trait"] = tr
				_say("selam", Friends.greeting(ids[r]))
				_say("selam", Talk.hello(f))
				for key in ["antrenman", "aile", "şaka", "dedikodu", "övgü"]:
					var tp: Array = Talk.topic(f, key)   # [söz, [[iç kimlik, görünen yanıt], ...]]
					_say("konu", tp[0])
					for rp in tp[1]:
						_say("yanıt", rp[1])
				for ev in Talk.REACT:
					_say("tepki", Talk.react(f, ev, "Dango kutusu"))
		for i in 40:
			for kind in ["inn", "weapon", "gate", "ramen"]:
				_say("esnaf", Talk.keeper(kind))
			_say("koy", Talk.village_news())
		for c in Data.clans:
			for eye in 4:
				for i in 6:
					_say("klan", Talk.clan_hello(c, "Takumi", eye))
	pl.hp = pl.max_hp
	for v in ["konoha", "suna", "kiri", "kumo", "iwa"]:
		for r in ["D", "C", "B", "A", "S"]:
			for sp in MissionGen.specs(v, [r], 60):
				for k in sp:
					if k in ["t", "b", "s1", "s2", "s", "w1s", "w2s", "c", "item", "k1", "k2", "kin", "en", "g", "boss"]:
						_deep("gorev_" + k, sp[k])
	out.flush()
	print("SOZ toplam=", seen.size())
	# Adı değişen Kiri takımı: eski kayıtta kimlikle durur; kaydet → yükle → aynı kimlik, yeni ad
	var id := "set_kiri_atki"
	(Game.profile["gear"] as Array).append({"uid": 987654, "id": id})
	Game.profile["equip"]["set"] = 987654
	var ok: bool = Game.save_game()
	Game._flush_saves()
	var raw := FileAccess.get_file_as_string(Game.save_path(SLOT))
	var ld: bool = Game.load_game(SLOT)
	print("KAYIT yazıldı=", ok, " yüklendi=", ld, " takılı=", Gear.equipped(Game.profile, "set"), " ad=", Gear.item(id).get("name"), " dosyada ad geçiyor=", raw.contains("Kiri Atki") or raw.contains("Kiri Erimaki"), " dosyada kimlik=", raw.contains(id))
	Game.delete_slot(SLOT)
	print("KAYIT silindi=", not FileAccess.file_exists(Game.save_path(SLOT)))
	Lang.apply("tr")
	print("BITTI")
	get_tree().quit()
