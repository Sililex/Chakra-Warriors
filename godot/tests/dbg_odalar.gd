extends Node
## Blender odaları bahçede (TEST_ALANI=1): IS=ini -> Akatsuki ini (üye gözüyle gece + öğle, tören, liderlik devri: heykeldeki canavarlar kalıyor mu, diriltme);
## IS=zirve -> altı zirve salonu; IS=bos -> örgütsüz mağara + çağırma. Görüntü _tmp/tokumu/od_*.jpg, satırlar "OD ..."
var main: Node
var WA
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _foto(ad: String) -> void:
	for i in 3: await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1600, 900, Image.INTERPOLATE_LANCZOS)
	im.save_jpg("D:/Naruto 3D Game/_tmp/tokumu/od_%s.jpg" % ad, 0.9)
var cam: Camera3D
func _bak(k: Vector3, t: Vector3, f := 62.0) -> void:   # oda ölçüsü: x, y yükseklik, z derinlik
	var o: Vector3 = Interiors.inst.origin
	cam.global_position = o + Vector3(k.x, k.y, -k.z)
	cam.look_at(o + Vector3(t.x, t.y, -t.z))
	cam.fov = f
	cam.current = true
func _gir(oda: String, ek := {}) -> void:
	if Interiors.inst.inside != "": await Interiors.inst.exit(); await _w(0.6)
	var pp: Vector3 = Game.player.global_position
	var it := {"pos": pp, "out": pp + Vector3(0, 0, 3.0), "room": oda, "kind": "enter"}
	it.merge(ek)
	var t0 := Time.get_ticks_msec()
	await Interiors.inst.enter(it)
	print("OD giriş ", oda, " ", ek.get("vid", ""), " ", Time.get_ticks_msec() - t0, " ms, oda=", Interiors.inst.inside)
	await _w(1.2)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "kısa", "rank": 2}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(1.5)
	Hud.close_dialog()
	WA = WorldAkatsuki
	WorldDay.auto = false
	cam = Camera3D.new(); add_child(cam); cam.far = 900
	Hud.show_game_hud(false)
	var isler := OS.get_environment("IS").split(",")
	if "ini" in isler: await _ini()
	if "bos" in isler: await _bos()
	if "zirve" in isler: await _zirve()
	if "makam" in isler: await _makam()
	print("OD BITTI")
	Game.delete_slot(96); Game.profile = {}
	get_tree().quit()
func _saat(s: float) -> void:
	main.world.env.time_of_day = s
func _kur() -> void:   # örgüt: Rinnegan'lı NPC lider + üyeler
	var WP = WorldPeople
	var ks: Array = WP.all().values()
	var uy: Array = ks.filter(func(q): return q is Dictionary and WP.alive(q) and int(q.get("level", 0)) >= 40 and String(q.get("kage", "")) == "")
	uy.sort_custom(func(a, b): return int(a["level"]) > int(b["level"]))
	print("OD dünya kişisi ", ks.size(), " aday ", uy.size())
	var d: Dictionary = WA.D()
	var sl: Array = []
	for i in 10: sl.append(String(uy[i]["id"]) if i < uy.size() else "")
	uy[0]["eye"] = [6, 6]
	d["slots"] = sl; d["leader"] = sl[0]; d["phase"] = "kane"; d["assign"] = {}; d["funds"] = 0
	if (d.get("cave", []) as Array).size() < 2: d["cave"] = WA._pick_cave()
func _ini() -> void:
	_kur()
	var d: Dictionary = WA.D()
	var WJ = LazyFx.g("WorldJubi")
	var ids: Array = WJ.NINE.slice(0, 8)
	for id in ids:
		TailedBeasts.beasts()[id]["state"] = "mazo"
	WJ.D()["mazo"] = ids.duplicate(); WJ.D()["by"] = String(d["leader"]); WJ.D()["stage"] = "gather"
	d["slots"][9] = "player"; d["me"] = {"ring": 9}
	Exams.flags()["akatsuki_member"] = true
	_saat(0.0)
	await _gir("akatsuki_cave")
	Hud.close_dialog()
	await _w(5.5)
	print("OD gölge ", AkatsukiCave.shades.size(), " göz ", AkatsukiCave.statue.eyes_open if is_instance_valid(AkatsukiCave.statue) else -1)
	main.player.cam.current = true if "cam" in main.player and main.player.cam is Camera3D else false
	await _foto("oyuncu_gece")
	_bak(Vector3(0, 2.4, 6), Vector3(0, 17, 70)); await _foto("giris_gece")
	_bak(Vector3(-3, 3, 44), Vector3(0, 25, 84)); await _foto("salon_gece")
	_bak(Vector3(-13.5, 29.5, 60), Vector3(-14, 28.6, 78), 42); await _foto("el")
	_bak(Vector3(-10.0, 30.6, 71), Vector3(-14.2, 31.2, 78), 40); await _foto("uye")
	_bak(Vector3(6, 30, 58), Vector3(0, 32, 82), 48); await _foto("yuz")
	_bak(Vector3(4, 2.6, 34), Vector3(14.5, 1.9, 42), 55); await _foto("pano")
	_bak(Vector3(10, 7, 74), Vector3(-3, 6, 6), 70); await _foto("geri")
	_saat(0.5); await _w(1.0)
	_bak(Vector3(0, 2.4, 6), Vector3(0, 17, 70)); await _foto("giris_ogle")
	# tören
	TailedBeasts.beasts()[WJ.NINE[8]]["state"] = "aka_seal"; TailedBeasts.beasts()[WJ.NINE[8]]["seal_end"] = Aging.clock() + 500.0
	AkatsukiCave.gather(Interiors.inst); await _w(2.5)
	_bak(Vector3(24, 9, 30), Vector3(0, 17, 74)); await _foto("toren")
	AkatsukiCave.seal_fx_off()
	TailedBeasts.beasts()[WJ.NINE[8]]["state"] = "wild"
	# liderlik devri: heykeldeki 8 canavar kalmalı
	var lid := String(d["leader"])
	WA._take_lead(lid, false)
	for i in 6: WJ.world_tick()
	print("OD devir: lider=", d["leader"], " heykelde=", WA.mazo_n(), " sahibi=", WJ.D()["by"], " toplanan=", WJ.gathered().size())
	print("OD neden(8)= ", WJ.revive_why())
	WJ._into_mazo({"id": "player", "name": "Deneme"}, WJ.NINE[8])
	for i in 3: WJ.world_tick()
	print("OD dokuz: heykelde=", WA.mazo_n(), " toplanan=", WJ.gathered().size(), " diriltebilir(gözsüz)=", WJ.can_revive(), " neden=", WJ.revive_why())
	Hud.close_dialog()
	# heykelden kurtarma: lider olarak + baskıncı olarak
	WA.D()["leader"] = lid; WA.D()["slots"][0] = lid; WA.D()["me"] = {}; WA.D()["slots"][9] = ""; Exams.flags()["akatsuki_member"] = false
	WorldPeople.get_p(lid).erase("dead"); WorldPeople.get_p(lid)["alive"] = true
	WA.sok_ok = false
	WA.sok_dialog(); await _w(0.4)
	print("OD kurtarma penceresi: ", Hud.last_options.map(func(o): return String(o.get("label", ""))))
	Hud.close_dialog(); WA._koruma(); await _w(1.5)
	print("OD koruma ", WA.raid.size()); 
	_bak(Vector3(0, 5, 34), Vector3(0, 4, 60)); await _foto("koruma")
	for e in WA.raid: e.queue_free()
	await _w(0.3); WA._raid_tick(); await _w(0.3)
	print("OD korumasız=", WA.sok_ok)
	Game.player.chakra = 500.0
	Game.player.global_position = Interiors.inst.L(-6, 0.1, 46)
	_bak(Vector3(16, 5, 36), Vector3(0, 12, 72)); WA._sok("kokuo", 100.0); await _w(1.5); await _foto("sokme1"); await _w(1.3); await _foto("sokme2"); await _w(1.8)
	print("OD sonra: kokuo=", TailedBeasts.beast_state("kokuo"), " heykelde=", WA.mazo_n(), " serbest süre=", TailedBeasts.beasts()["kokuo"].has("free_t"), " | ", Hud.last_options.map(func(o): return String(o.get("label", ""))))
	Hud.close_dialog()
func _bos() -> void:
	Game.profile.erase("aka")
	_saat(0.0)
	await _gir("akatsuki_cave")
	_bak(Vector3(0, 6, 40), Vector3(0, 6, 96)); await _foto("bos")
	AkatsukiCave._statue(Interiors.inst, true); await _w(3.0); await _foto("bos_yukselen")
	await _w(3.6); await _foto("bos_cikti")
func _zirve() -> void:
	_saat(0.45)
	for v in ["konoha", "suna", "kiri", "kumo", "iwa", "tetsu"]:
		await _gir("summit" if v == "tetsu" else "zirve", {"vid": v})
		var D := 24.0 if v == "tetsu" else 19.0
		_bak(Vector3(0, 4.4, 1.6), Vector3(0, 0.6, D * 0.55), 68); await _foto("zirve_" + v)
		_bak(Vector3(6.6, 3.4, D - 2.6), Vector3(-2, 0.8, D * 0.42), 68); await _foto("zirve_" + v + "_arka")

func _makam() -> void:   # öteki köylerin Kage makamları: masanın önünden, arkasından ve zemin kat
	_saat(0.45)
	var ks := OS.get_environment("KOY").split(",") if OS.get_environment("KOY") != "" else PackedStringArray(["suna", "kiri", "kumo", "iwa", "kusa", "ame", "taki", "oto", "yu", "shimo", "tani"])
	for v in ks:
		await _gir("kage", {"vid": v})
		var o: Vector3 = Interiors.inst.origin
		var m := Vector3.INF
		var en := -1.0
		for it in Interiors.inst.items:
			var kd := String(it.get("kind", ""))
			var y: float = (it["pos"] as Vector3).y - o.y
			if kd in ["kage_desk", "kage_audience", "kage_seat", "kage"] and y >= en:
				en = y; m = it["pos"] as Vector3 - o
		print("OD makam ", v, " masa ", m, " türler ", Interiors.inst.items.map(func(i): return String(i.get("kind", ""))))
		m = Interiors.inst.office_seat - o   # makam koltuğu (hangi kattaysa)
		var on: Vector3 = Interiors.inst.office_stand - o
		print("OD koltuk ", v, " ", m.snapped(Vector3.ONE * 0.1), " durma ", on.snapped(Vector3.ONE * 0.1))
		var yn := Vector3(on.x - m.x, 0, on.z - m.z).normalized()
		_bak(Vector3(m.x + yn.x * 9.0 + 2.6, m.y + 3.0, -(m.z + yn.z * 9.0)), Vector3(m.x, m.y + 1.1, -m.z), 70); await _foto("makam_" + v)
		_bak(Vector3(m.x - yn.x * 0.4, m.y + 2.6, -(m.z - yn.z * 0.4)), Vector3(m.x + yn.x * 8.0, m.y + 0.8, -(m.z + yn.z * 8.0)), 80); await _foto("makam_" + v + "_arka")
