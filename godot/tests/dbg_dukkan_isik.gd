extends Node
## Dükkân ışığı titriyor mu: her köyün her dükkânında kişiler gizli, kamera sabit; 48 ardışık kare küçültülür, parça parça parlaklık oynaması ölçülür.
## Işıkların ayarı da kare kare izlenir. Çıktı _tmp/isik/<köy>_<oda>.jpg   KV=köy,köy (boş: hepsi)
var main: Node
const ODA := ["weapon_shop", "pharmacy", "tailor", "scrolls", "teahouse", "inn", "bbq", "ramen", "berber", "bookstore", "dango", "shop"]
func _w(s: float) -> void: await get_tree().create_timer(s).timeout

func _gizle() -> void:
	for g in get_tree().root.find_children("*", "Skeleton3D", true, false):
		var u: Node = g
		while u != null and not u is CharacterBody3D:
			u = u.get_parent()
		if u != null: u.visible = false
	Hud.visible = false

func _olc(ad: String) -> void:
	var I = Interiors.inst
	var kare: Array = []
	var isik := {}
	for l in get_tree().root.find_children("*", "Light3D", true, false):
		if l.is_visible_in_tree(): isik[l] = [l.light_energy, l.light_energy]
	for k in 30:
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		if k == 0: im.save_jpg("res://../_tmp/isik/%s.jpg" % ad, 0.85)
		im.convert(Image.FORMAT_L8)
		while im.get_width() > 80: im.shrink_x2()
		kare.append(im.get_data())
		for l in isik:
			if is_instance_valid(l):
				isik[l][0] = minf(isik[l][0], l.light_energy); isik[l][1] = maxf(isik[l][1], l.light_energy)
	var ort := []
	for d in kare:
		var t := 0
		for b in d: t += b
		ort.append(t / float(d.size()))
	var oynak := 0
	var enb := 0
	for i in kare[0].size():
		var a := 255
		var z := 0
		for d in kare:
			a = mini(a, d[i]); z = maxi(z, d[i])
		if z - a > 12: oynak += 1
		enb = maxi(enb, z - a)
	var deg := []
	for l in isik:
		if isik[l][1] - isik[l][0] > 0.02: deg.append("%s %.2f-%.2f" % [l.get_class().left(6), isik[l][0], isik[l][1]])
	print("ISIK %s ortalama %.1f-%.1f oynak_parca %d en_buyuk %d degisen %s golgeli %d isik %d" % [ad, ort.min(), ort.max(), oynak, enb, deg, isik.keys().filter(func(l): return is_instance_valid(l) and l.shadow_enabled).size(), isik.size()])

## Kamera odanın içinde yavaşça döner / kayar: ortalama parlaklık yumuşak değişmeli; ani sıçrama (komşu iki karenin ortasından sapma) = titreme
func _hareket(ad: String) -> void:
	var c0 := get_viewport().get_camera_3d()
	var cam := Camera3D.new()
	cam.fov = 70.0
	cam.far = c0.far
	cam.environment = c0.environment
	add_child(cam)
	cam.global_position = main.player.global_position + Vector3(0, 1.7, 0)
	var y0 := c0.global_rotation.y
	cam.make_current()
	var on: PackedByteArray
	var on2: PackedByteArray
	var enb := 0.0
	var say := 0
	var yer := -1
	for k in 60:
		cam.global_rotation = Vector3(-0.12, y0 + sin(k * TAU / 60.0) * 0.03, 0)
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		var ham := im.duplicate()
		im.convert(Image.FORMAT_L8)
		while im.get_width() > 20: im.shrink_x2()   # gerçek alan ortalaması
		var d := im.get_data()
		if k > 3:
			var sap := 0.0
			for i in d.size():
				sap = maxf(sap, absf(on[i] - (on2[i] + d[i]) * 0.5) if signi(on[i] - on2[i]) != signi(d[i] - on[i]) else 0.0)
			if sap > 4.0: say += 1
			if sap > enb:
				enb = sap; yer = k
				ham.save_jpg("res://../_tmp/isik/%s_sicrama.jpg" % ad, 0.8)
		if OS.get_environment("IZ") != "":
			if k >= 34 and k < 42: ham.save_png("res://../_tmp/isik/iz_%s_%02d.png" % [ad, k])
			if k > 3:
				for i in d.size():
					if signi(on[i] - on2[i]) != signi(d[i] - on[i]) and absf(on[i] - (on2[i] + d[i]) * 0.5) > 4.0: print("IZ %s kare %d parca %d,%d: %d %d %d" % [ad, k, i % im.get_width(), i / im.get_width(), on2[i], on[i], d[i]])
		on2 = on
		on = d
	print("HAREKET %s sicrama %d/60 en_buyuk %.1f kare %d" % [ad, say, enb, yer])
	c0.make_current()
	cam.queue_free()

func _ready() -> void:
	await get_tree().process_frame
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://").path_join("../_tmp/isik"))
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.3, 0.2, 0.1), "yil_dk": 60}
	main._start_new_game()
	await _w(3.0)
	while main.loading != null: await _w(0.3)
	Hud.close_dialog()
	var c0: float = Aging.clock()
	var y0: float = Aging.player_years()
	await _w(6.0)
	print("OMUR yil_dk %d hiz %.3f 1 yas = %.1f dk" % [Game.profile["yil_dk"], Aging.age_rate(), (Aging.clock() - c0) / maxf(1e-9, Aging.player_years() - y0) / 60.0])
	var I = Interiors.inst
	for i in 20:
		if I.inside == "" and not I.busy: break
		if not I.busy: I.exit()
		await _w(0.4)
	var kv := OS.get_environment("KV").split(",", false)   # TEST_ALANI=1: köy yüklenmez, kapı bilgisi burada verilir
	var yer: Vector3 = main.player.global_position
	var n := 0
	for vid in kv:
		for od in (OS.get_environment("OD").split(",") if OS.get_environment("OD") != "" else ODA):
			if I.inside != "": continue
			await I.enter({"pos": yer, "out": yer, "room": od, "vid": vid, "seed": 3, "kind": "enter", "label": od})
			await _w(0.9)
			if I.inside == "": print("ISIK GIRILMEDI ", vid, " ", od); continue
			_gizle()
			await _w(0.3)
			var ad := "%s_%s" % [vid, od]
			await _olc(ad)
			await _hareket(ad)
			if OS.get_environment("OD") != "":
				for q in 12:   # sabit kamera: ardışık ham kareler
					await RenderingServer.frame_post_draw
					get_viewport().get_texture().get_image().save_png("res://../_tmp/isik/h_%s_%02d.png" % [ad, q])
				var gs = Game.world.env.sun
				print("GUNES %s guc %.2f golge %s gorunur %s" % [ad, gs.light_energy, gs.shadow_enabled, gs.visible])
				for hal in ["acik", "kapali"]:
					gs.visible = hal == "acik"
					await _w(0.3)
					var ilk: PackedByteArray
					for q in 40:
						await RenderingServer.frame_post_draw
						if q == 0 or q == 39:
							var im := get_viewport().get_texture().get_image()
							if q == 0: im.save_jpg("res://../_tmp/isik/gunes_%s_%s.jpg" % [ad, hal], 0.85)
							im.convert(Image.FORMAT_L8)
							im.shrink_x2()
							if q == 0: ilk = im.get_data()
							else:
								var son := im.get_data()
								var t := 0
								for z in range(0, son.size(), 7): t += 1 if absi(son[z] - ilk[z]) > 5 else 0
								print("GUNES %s %s: 40 karede degisen %%%.2f" % [ad, hal, 700.0 * t / son.size()])
				gs.visible = true
				for l in get_tree().root.find_children("*", "Light3D", true, false):
					if l.is_visible_in_tree() and l.global_position.distance_to(I.origin) < 40.0:
						print("LAMBA %s %s yer %s guc %.2f menzil %.1f golge %s" % [ad, l.get_class(), (l.global_position - I.origin).snapped(Vector3.ONE * 0.1), l.light_energy, l.get("omni_range") if l is OmniLight3D else 0.0, l.shadow_enabled])
				for g in get_tree().root.find_children("*", "GPUParticles3D", true, false):
					if g.is_visible_in_tree() and g.global_position.distance_to(I.origin) < 40.0: print("PARCACIK ", ad, " ", (g.global_position - I.origin).snapped(Vector3.ONE * 0.1))
			n += 1
			await I.exit()
			await _w(0.2)
	print("ISIK BITTI ", n)
	get_tree().quit()
