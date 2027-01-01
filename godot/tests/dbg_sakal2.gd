extends Node
## Kan sistemi çekimi (test bahçesi): darbe, kesik, duvar, göl
var main: Node
const D := "../_tmp/kan/"
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(D + ad + ".png")
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	get_tree().create_timer(95.0).timeout.connect(func(): get_tree().quit())
	await _w(2.0)
	Hud.close_dialog()
	var pl = main.player
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	var at: Vector3 = Game.TEST_BAHCE
	at.y = Game.ground_height(at.x, at.z) + 0.1
	pl.respawn(at)
	await _w(2.0)
	Hud.close_dialog()
	Hud.visible = false
	pl.set_physics_process(false)
	pl.global_position = at
	pl.rotation.y = 0.0
	Game.profile["age"] = 24
	pl.rebuild_model()
	var cam := Camera3D.new()
	cam.fov = 42.0
	main.add_child(cam)
	cam.make_current()
	var Y = LazyFx.g("Yara")
	var b0: Vector3 = at
	var M = LazyFx.g("Menus")
	var kat := CanvasLayer.new()
	kat.layer = 90
	add_child(kat)
	var lk: Dictionary = {"gender": "m", "age": "child", "hair": Color(0.3, 0.2, 0.1), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.3, 0.2, 0.1), "clan": "none", "hair_style": CharacterModel.VroidFace.random_hair("a", "m"), "vr": CharacterModel.VroidFace.random_vr("a", "m")}
	var kutular := []
	for n in 3:
		var v := VBoxContainer.new()
		v.position = Vector2(40 + n * 840, 60)
		v.custom_minimum_size = Vector2(780, 0)
		kat.add_child(v)
		kutular.append(v)
	var say := [0]
	var ciz := func() -> void: say[0] += 1
	M._hair_panel(kutular[0], lk, ciz)
	var bas := func(kutu: Node) -> void:
		for l in kutu.find_children("*", "Label", true, false):
			if String(l.text).to_upper().begins_with("SAKAL") or String(l.text).to_upper().begins_with("BEARD"):
				var d: Array = l.get_parent().find_children("*", "Button", true, false)
				(d[-1] as Button).pressed.emit()
				return
		print("KAN HATA satir yok")
	bas.call(kutular[0])
	print("KAN berber ileri -> ", lk.get("beard"), " yenileme ", say[0])
	for k in kutular[0].get_children(): k.free()
	M._hair_panel(kutular[0], lk, ciz)
	bas.call(kutular[0])
	print("KAN berber ileri2 -> ", lk.get("beard"))
	M._cvsec = "Saç"
	M._sakal_satir(kutular[1], lk, ciz)
	var kiz := lk.duplicate(); kiz["gender"] = "f"
	M._hair_panel(kutular[2], kiz, ciz)
	var var_mi := false
	for l in kutular[2].find_children("*", "Label", true, false):
		if String(l.text).to_upper().begins_with("SAKAL"): var_mi = true
	print("KAN kadinda satir ", var_mi)
	await _cek("sakal_secici")
	# yaratıcı bölümü + önizleme görünüşü
	var st: Dictionary = lk.duplicate(true)
	for k in kutular[1].get_children(): k.free()
	var kart := func() -> VBoxContainer: return kutular[1]
	M._creator_vroid(st, kart, func(_a, _b, _c, _d): return kutular[1], func(_a, _b, _c): pass, ciz, ciz)
	bas.call(kutular[1])
	print("KAN yaratici ileri -> ", st.get("beard"))
	# oyuncunun kendi modeli: yaş büyüyünce çıkıyor mu
	for y in ["child", "adult"]:
		var l2 := st.duplicate(true); l2["age"] = y
		var m := CharacterModel.new(); add_child(m); m.setup(l2)
		print("KAN ", y, " sakal ", m.sakal_mi != null)
	# kayda gidip gelme
	print("KAN kayit ", JSON.parse_string(JSON.stringify({"b": st["beard"]})))
	get_tree().quit()
