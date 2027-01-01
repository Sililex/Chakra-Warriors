extends Node
## Yıkılan köy binaları yerinde onarılıyor mu: KV köyünün bütün işlevli binaları yıkılır, oyuncu köydeyken onarım beklenir (hızlı).
## "ON köy|oda|yıkıldı|şantiye|geri geldi|çarpışma|..." ; ET ile görüntü _tmp/onarim/
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _foto(ad: String) -> void:
	await RenderingServer.frame_post_draw
	var im: Image = get_viewport().get_texture().get_image()
	im.resize(1280, 720, Image.INTERPOLATE_BILINEAR)
	im.save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/onarim/%s_%s.jpg" % [OS.get_environment("KV"), ad]), 0.9)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	var vid := OS.get_environment("KV")
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": vid, "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(1.5)
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy: break
		if not Interiors.inst.busy: Interiors.inst.exit()
		await _w(1.0)
	Hud.close_dialog()
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.42
	var pl = Game.player
	pl.hp = pl.max_hp
	var VB = LazyFx.g("VillageBlast")
	var VR = LazyFx.g("VillageRuin")
	var kok = null
	for k in 60:
		kok = VR._root_of(vid)
		if kok != null: break
		await _w(1.0)
	await _w(3.0)
	var kapilar: Array = []
	var gor := {}
	for it in Interact.items:
		var oda := String(it.get("room", ""))
		if String(it.get("kind", "")) != "enter" or oda == "" or gor.has(oda) or VillageFall.vid_at(it["pos"], 1.1) != vid: continue
		gor[oda] = true
		kapilar.append(it)
	print("ON %s kök %s kapı %d: %s" % [vid, kok != null, kapilar.size(), str(gor.keys())])
	# oyuncu Kage binasının önünde dursun
	var kage = null
	for it in kapilar:
		if String(it["room"]) in ["kage", "hokage"]: kage = it
	if kage == null: kage = kapilar[0]
	var kp: Vector3 = kage.get("out", kage["pos"])
	pl.global_position = kp + Vector3.UP
	await _w(4.0)
	# kapısı açılan binaları bul: kapı yakınındaki çarpışmalar
	var cam := Camera3D.new()
	cam.far = 4000.0
	cam.fov = 60.0
	main.add_child(cam)
	Hud.visible = false
	VB._index(kok)
	var tum: Array = []
	for it in kapilar:
		var p: Vector3 = it.get("out", it["pos"])
		var n0: int = VB._down.size()
		VB.hit(p, 9.0, WorldDamage)
		tum.append([it, p])
	print("ON sırada ", VB._q.size())
	var yakin := {}
	# önce sağlam hâlin resmi (yıkım ilk karede başlamadan sıra bekletilir)
	var q0: Array = VB._q.duplicate()
	VB._q.clear()
	var bak: Array = []   # [ad, kamera yeri, hedef]
	for od in [["hokage", "kage"], ["hospital"], ["academy"], ["weapon_shop"]]:
		for e in tum:
			if not String(e[0]["room"]) in od: continue
			var hedef: Vector3 = e[1]
			var boy := 7.0
			for q in q0:
				if q[1].distance_to(e[1]) < 1.0 and float(q[0]["top"]) - e[1].y > boy:
					boy = float(q[0]["top"]) - e[1].y
					hedef = q[0]["pos"]
			var yon: Vector3 = e[1] - hedef
			yon.y = 0
			yon = yon.normalized() if yon.length() > 1.0 else Vector3.BACK
			var c: Vector3 = hedef + (yon + yon.cross(Vector3.UP) * 0.45).normalized() * (boy * 1.5 + 24.0) + Vector3.UP * (boy * 0.6 + 5.0)
			c.y = maxf(c.y, Game.ground_height(c.x, c.z) + 4.0)
			bak.append([od[0], c, hedef + Vector3.UP * boy * 0.35])
	cam.make_current()
	var hepsi := func(asama: int) -> void:
		for q in bak:
			cam.global_position = q[1]
			cam.look_at(q[2])
			await _w(0.5)
			await _foto("%s_%d" % [q[0], asama])
	await hepsi.call(1)
	VB._q.append_array(q0)
	while not VB._q.is_empty(): await get_tree().process_frame
	await _w(2.5)
	await hepsi.call(2)
	var kayit: Array = []
	for e in tum:
		var g: Dictionary = VB.yikik(VB.SAN.kapi_yeri(e[0]))
		kayit.append([String(e[0]["room"]), g, e[0]])
	var toplam: int = VB._down.size()
	print("ON yıkılan yapı ", toplam)
	# yıkık binaya girilemez
	Interiors.inst.enter(kage)
	await _w(0.6)
	print("ON yıkıkken Kage binasına giriş: ", "GİRİLDİ" if Interiors.inst.inside != "" or Interiors.inst.busy else "engellendi", " son yazı")
	if Interiors.inst.inside != "" or Interiors.inst.busy:
		await _w(4.0)
		Interiors.inst.exit()
		await _w(2.0)
	pl.global_position = kp + (kp - VB.yikik(VB.SAN.kapi_yeri(kage)).get("pos", kp - Vector3.BACK)).normalized() * 30.0
	pl.global_position.y = Game.ground_height(pl.global_position.x, pl.global_position.z) + 1.0
	var SAN = VB.SAN
	for g in VB._down: g["t"] = float(g["t"]) - 41.0
	SAN.hiz = 12.0
	var kg: Dictionary = VB.yikik(VB.SAN.kapi_yeri(kage))
	var t0 := Time.get_ticks_msec()
	var enuzun := 0.0
	var bas := false
	var orta := false
	var hiz1 := false
	while not VB._down.is_empty() and Time.get_ticks_msec() - t0 < 60000:
		var a := Time.get_ticks_usec()
		await get_tree().process_frame
		enuzun = maxf(enuzun, (Time.get_ticks_usec() - a) / 1000.0)
		pl.hp = pl.max_hp
		if not orta and not kg.is_empty() and float(kg.get("ilerleme", 0.0)) > 0.5:
			orta = true
			await hepsi.call(3)
			SAN.hiz = 60.0
	print("ON kalan yıkık %d, %.0f sn, en uzun kare %.0f ms" % [VB._down.size(), (Time.get_ticks_msec() - t0) / 1000.0, enuzun])
	await _w(3.0)
	for k in 40:
		if load("res://scripts/world/mesh_cut.gd").idle(): break
		await _w(0.5)
	await _w(0.8)
	await hepsi.call(4)
	for e in kayit:
		var g: Dictionary = e[1]
		if g.is_empty():
			print("ON %s|%s|YIKILMADI" % [vid, e[0]])
			continue
		var kapali := 0
		for s in g["shapes"]:
			if is_instance_valid(s) and s.disabled: kapali += 1
		print("ON %s|%s|%s|model %s|h %.0f|süre %.0f|kapalı çarpışma %d|%s" % [vid, e[0], SAN.ad(g), g.get("k2", "-"), float(g["h"]), SAN.sure(g) + 40.0, kapali, "GERİ GELDİ" if not VB._down.any(func(x): return is_same(x, g)) else "HÂLÂ YIKIK"])
	Hud.visible = true
	Interiors.inst.enter(kage)
	await _w(3.0)
	print("ON onarımdan sonra giriş: ", Interiors.inst.inside)
	print("ON BITTI")
	get_tree().quit()
