extends Node
## Başlangıç kıyafetleri akışı: yaratma ekranı (erkek / kadın / rastgele), dükkân havuzu, köy genini seçimi (bütün köyler), kayıttaki eski genin
## Çalıştır: AD=appdata_kul bash _tmp/sinav/kos3.sh dbg_genin_akis akis 110 TEST_ALANI=1   Çıktı: _tmp/kiyafet_bl/kiyas/akis_*.jpg
var main: Node
const OUT := "D:/Naruto 3D Game/_tmp/kiyafet_bl/kiyas/"
var hata := 0


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	var im: Image = get_viewport().get_texture().get_image()
	im.convert(Image.FORMAT_RGB8)
	im.resize(1600, 900, Image.INTERPOLATE_LANCZOS)
	im.save_jpg(OUT + ad + ".jpg", 0.92)
	print("CEKILDI ", ad)


func _bak(ad: String, ok: bool, ek = "") -> void:
	if not ok:
		hata += 1
	print("AKIS %s %s %s" % ["TAMAM" if ok else "HATA", ad, str(ek)])


func _ready() -> void:
	await get_tree().process_frame
	var O = load("res://scripts/actors/outfits.gd")
	var W = load("res://scripts/core/world_people.gd")
	var SE = CharacterModel.SetEl
	var CWd = load("res://scripts/core/clan_world.gd")
	# --- yaratma ekranı
	Menus._ctab = "kiyafet"
	main.start_creator(3)
	await _w(1.6)
	var s: Dictionary = main.creator_state
	_bak("ilk açılış erkek", s.get("start_set") == "genin_hayate", s.get("start_set"))
	_bak("erkek listesi 5", Gear.start_sets("m").size() == 5, Gear.start_sets("m"))
	_bak("kadın listesi 5", Gear.start_sets("f").size() == 5, Gear.start_sets("f"))
	await _cek("akis_1_erkek")
	s["start_set"] = "genin_yamaji"
	main._update_preview()
	Menus.creator(main, s, main._update_preview, main._start_new_game)
	await _w(1.2)
	await _cek("akis_2_yamaji")
	s["gender"] = "f"
	main._update_preview()
	Menus.creator(main, s, main._update_preview, main._start_new_game)
	await _w(1.2)
	_bak("kadına geçince", String(s["start_set"]) in Gear.start_sets("f"), s["start_set"])
	await _cek("akis_3_kadin")
	for i in 20:
		Menus._creator_random(s)
		if not String(s["start_set"]) in Gear.start_sets(String(s["gender"])):
			_bak("rastgele", false, s["start_set"])
	# --- oyuna başla: seçilen kıyafet üstünde
	s["gender"] = "f"; s["start_set"] = "genin_suzume"; s["name"] = "Test"; s["village"] = "konoha"; s["clan"] = "none"
	main._start_new_game()
	await _w(2.5)
	Hud.close_dialog()
	_bak("oyuncunun üstünde", Gear.equipped(Game.profile, "set").get("id") == "genin_suzume", Gear.equipped(Game.profile, "set").get("id"))
	# --- dükkân: seçilmeyenler ve eski başlangıç kıyafetleri dönen listede (dönemin tohumu saate bağlı: havuz köy adıyla değiştirilir)
	var gor := {}
	for i in 400:
		for id in Gear.shop_stock("c", "k%d" % i):
			gor[id] = int(gor.get(id, 0)) + 1
	for id in Gear.start_sets("f"):
		_bak("dükkânda " + id, gor.has(id), gor.get(id, 0))
	var eski: Array = (["set_genin", "set_shinobi", "set_suna", "set_uchiha", "set_goken"] + Gear.STRIKER.START).filter(func(i): return Gear.sex_ok(i, "f") and String(Gear.item(i).get("village", "")) in ["", "konoha"])
	_bak("eski başlangıçlar dükkânda", eski.all(func(i): return gor.has(i)), eski.filter(func(i): return not gor.has(i)))
	_bak("erkek kıyafeti kadına çıkmaz", not gor.has("genin_hayate"))
	# --- geninler
	for v in ["konoha", "suna", "kiri", "kumo", "iwa", "oto", "taki", "kusa", "ame", "yu", "shimo"]:
		var say := {}
		for i in 60:
			var L: Dictionary = O.roll("genin", v)
			say[L.get("set_id")] = int(say.get(L.get("set_id"), 0)) + 1
		_bak("sokak genini " + v, say.keys().all(func(k): return k in Gear.START_SETS) and say.size() >= 6, say.size())
		var say2 := {}
		for i in 60:
			var fem := i % 2 == 0
			var lk: Dictionary = W.look_of({"id": "t%s%d" % [v, i], "village": v, "clan": "", "rank": 0, "female": fem, "look": {"gender": "f" if fem else "m", "set_id": ["set_genin", "set_suna", "set_oto", "set_kenpo", null][i % 5]}})
			say2[lk.get("set_id")] = int(say2.get(lk.get("set_id"), 0)) + 1
			if not Gear.sex_ok(String(lk.get("set_id")), "f" if fem else "m"):
				_bak("cinsiyet", false, lk.get("set_id"))
		_bak("kayıttaki genin " + v, say2.keys().all(func(k): return k in Gear.START_SETS) and say2.size() == 10, say2.size())
	var a1: Dictionary = W.look_of({"id": "ayni", "village": "kiri", "rank": 0, "female": true, "look": {"gender": "f"}})
	var a2: Dictionary = W.look_of({"id": "ayni", "village": "kiri", "rank": 0, "female": true, "look": {"gender": "f"}})
	_bak("aynı kişi hep aynı", a1["set_id"] == a2["set_id"] and a1.get("set_dye") == a2.get("set_dye"), [a1["set_id"], a1.get("set_dye")])
	# --- sokakta 12 genin: klan görünüşü yolundan (cinsiyet sonradan belli olur), köy zemininde
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE + Vector3(0, 0.3, 0))
	pl.input_locked = 99.0
	main.world.env.time_of_day = 0.45
	Cheats.weather = "clear"
	await _w(1.5)
	Hud.visible = false
	var L2 := []
	for i in 12:
		var fem := i % 2 == 0
		var lk: Dictionary = CWd.clan_look("", "genin", ["konoha", "suna", "kiri", "kumo", "iwa", "oto"][i / 2], fem, ["teen", "child", "adult"][i % 3])
		var m = CharacterModel.new()
		main.add_child(m)
		m.global_position = pl.global_position + Vector3((i % 6 - 2.5) * 0.95, 0, -4.0 - (i / 6) * 1.5)
		m.setup(lk)
		m.rotation.y = PI
		m.play("idle", 0.0, 1.0, true)
		L2.append(m)
		print("SOKAK ", i, " ", lk.get("set_id"), " cins ", lk["gender"], " yaş ", lk.get("age"), " boya ", lk.get("set_dye"), " alın ", lk.get("band_style"))
	pl.visible = false
	var cc := Camera3D.new()
	main.add_child(cc)
	cc.fov = 42.0
	cc.global_position = pl.global_position + Vector3(0, 1.5, 2.2)
	cc.look_at(pl.global_position + Vector3(0, 0.85, -4.6), Vector3.UP)
	cc.current = true
	await _w(1.5)
	await _cek("akis_4_sokak")
	_bak("BİTTİ, hata sayısı", hata == 0, hata)
	get_tree().quit()
