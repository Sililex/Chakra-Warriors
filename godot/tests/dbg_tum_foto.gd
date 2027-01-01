extends Node
## Oyundaki bütün kıyafet setlerinin fotoğrafı (önden + arkadan, oyunun kendi kurulumuyla), her set ayrı dosya.
## BAS / SON: listenin dilimi (bellek için parça parça koşulur). Çıktı: Ekran görüntüleri/<tarih>/kiyafetler/<tür>/<sıra> <Ad> [<id>].jpg
var main: Node
var OUT := (OS.get_environment("FOTO_YER") if OS.get_environment("FOTO_YER") != "" else "D:/Naruto 3D Game/Ekran görüntüleri/2026-12-28/kiyafetler/")


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


static func liste() -> Array:
	var L := []
	var VW = load("res://scripts/core/village_wear.gd")
	for k in Gear.SETS.keys():
		L.append([String(k), "kanon"])
	for k in Gear.START_SETS:
		if not Gear.SETS.has(k):
			L.append([String(k), "baslangic"])
	for k in Gear.STRIKER.SETS.keys():
		L.append([String(k), "dukkan_ss"])
	for k in VW.SETS.keys():
		L.append([String(k), "koylu"])
	var out := []
	var seen := {}
	for e in L:
		if seen.has(e[0]) or Gear.REMOVED_SETS.has(e[0]) or Gear.MERGED_SETS.has(e[0]) or Gear.item(e[0]).is_empty():
			continue
		seen[e[0]] = true
		out.append(e)
	return out


func _ready() -> void:
	var L := liste()
	print("TOPLAM ", L.size())
	var bas := int(OS.get_environment("BAS"))
	var son := mini(int(OS.get_environment("SON")) if OS.get_environment("SON") != "" else L.size(), L.size())
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "kısa", "hair": Color(0.12, 0.1, 0.1), "top": Color(0.32, 0.36, 0.42), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	Hud.show_game_hud(false)
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE + Vector3(0, 0.3, 0))
	await _w(2.0)
	Hud.close_dialog()
	pl.input_locked = 999.0
	var cc := Camera3D.new()
	main.add_child(cc)
	cc.current = true
	main.world.env.time_of_day = 0.5
	Cheats.weather = "clear"
	await _w(1.5)
	var yer := Game.TEST_BAHCE + Vector3(30, 1500, 0)
	var en := Environment.new()
	en.background_mode = Environment.BG_COLOR
	en.background_color = Color(0.835, 0.855, 0.865)
	en.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	en.ambient_light_color = Color(0.62, 0.64, 0.7)
	en.ambient_light_energy = 0.6
	cc.environment = en
	var kam := 0.0
	for dl in main.find_children("*", "DirectionalLight3D", true, false):
		if dl.visible and dl.light_energy > 0.2:
			var sd: Vector3 = dl.global_transform.basis.z
			kam = atan2(sd.x, sd.z) + deg_to_rad(40.0)
			break
	Hud.visible = false
	cc.projection = Camera3D.PROJECTION_ORTHOGONAL
	cc.near = 0.05
	cc.far = 40.0
	get_viewport().scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
	get_viewport().scaling_3d_scale = 2.0   # HD: iki kat çizilip küçültülür, 1440 satır tam boy kaydedilir (kullanıcı isteği 2026-12-29)
	var kd := Vector3(sin(kam), 0, cos(kam))
	var ks: Vector3 = Vector3.UP.cross(kd).normalized()
	cc.size = 2.15
	var c: Vector3 = yer + Vector3.UP * 0.95
	cc.global_position = c + kd * 12.0
	cc.look_at(c, Vector3.UP)
	for d in ["kanon", "baslangic", "dukkan_ss", "koylu"]:
		DirAccess.make_dir_recursive_absolute(OUT + d)
	var ids := Array(OS.get_environment("IDS").split(",", false))
	for i in range(bas, son):
		if not ids.is_empty() and not ids.has(L[i][0]):
			continue
		var sid: String = L[i][0]
		var it: Dictionary = Gear.item(sid)
		var sx := String(it.get("sex", ""))
		var cins := ["f"] if sx == "f" else (["m"] if sx == "m" else ["m", "f"])
		var M := []
		var k := 0
		for g in cins:
			for yon in [0.0, 180.0]:
				var lk := {"gender": g, "hair_style": "kısa" if g == "m" else "uzun", "hair": Color(0.12, 0.1, 0.1), "eye": Color(0.2, 0.2, 0.2), "skin": Color(0.96, 0.8, 0.66)}
				lk.merge(CharacterModel.default_look(), false)
				Gear.preview_set_look(lk, sid)
				if OS.get_environment("KOY") != "":
					lk["village"] = OS.get_environment("KOY")
					lk["plaka_cizik"] = OS.get_environment("CIZIK") != ""
				lk["band_style"] = "none"   # fotoğrafta alın bandı yok (kullanıcı 2026-12-29)
				var m = CharacterModel.new()
				main.add_child(m)
				m.global_position = yer + ks * ((k - (cins.size() * 2 - 1) * 0.5) * 0.92)
				m.setup(lk)
				m.rotation.y = kam + PI - deg_to_rad(20.0 + yon)
				M.append(m)
				k += 1
		await _w(0.4)
		for m in M:
			m.play("idle", 0.0, 1.0, true)
			if m.anim:
				m.anim.seek(0.3, true)
		await _w(0.15)
		for m in M:
			m.set_process(false)
			if m.anim:
				m.anim.pause()
		cc.size = 2.15
		cc.keep_aspect = Camera3D.KEEP_HEIGHT
		for _j in 3:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var im: Image = get_viewport().get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		var vw := im.get_width()
		var vh := im.get_height()
		var gen := int(vh / 2.15 * 0.92 * M.size())
		im = im.get_region(Rect2i(maxi(0, (vw - gen) / 2), 0, mini(gen, vw), vh))
		var ad := String(it.get("name", sid)).replace("/", "-").replace(":", " -").replace("\"", "").replace("?", "")
		var yol := "%s%s/%03d %s [%s].jpg" % [OUT, L[i][1], i, ad, sid]
		im.save_jpg(yol, 0.96)
		print("CEKILDI ", i, " ", sid)
		for m in M:
			m.queue_free()
		CharacterModel.SetEl._cache.clear()
		await get_tree().process_frame
	print("FOTO BITTI ", son - bas)
	get_tree().quit()
