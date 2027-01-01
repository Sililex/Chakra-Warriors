extends Node
## Oyuncu modları (silah, jutsu, animasyon) + çekim tuşu
var main: Node
func bekle(s: float) -> void:
	await get_tree().create_timer(s).timeout
func foto(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("../_tmp/gorev/%s.jpg" % ad, 0.9)
func tus(k: int) -> void:
	for b in [true, false]:
		var e := InputEventKey.new()
		e.keycode = k; e.physical_keycode = k; e.pressed = b
		Input.parse_input_event(e)
		await bekle(0.1)
func _ready() -> void:
	await bekle(5.0)
	main = get_tree().current_scene
	var M = LazyFx.g("Modlar")
	var G = LazyFx.g("Gear")
	M.KOK = ProjectSettings.globalize_path("res://").path_join("../_tmp/mod4").simplify_path()
	LazyFx.g("KiyafetMod").KOK = M.KOK.path_join("outfits")
	print("SO klasor=", M.hazirla(), " sayim=", M.sayim(), " hata=", M.hatalar)
	process_mode = Node.PROCESS_MODE_ALWAYS
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "element": "raiton", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.25, 0.4), "pants": Color(0.1, 0.1, 0.12), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.1, 0.1, 0.1)}
	main._start_new_game()
	while main.loading != null or main.player == null:
		await bekle(0.5)
	await bekle(2.0)
	if Hud.dialog_open():
		Hud.close_dialog()
	var p = main.player
	var pr: Dictionary = Game.profile
	print("SO rafta=", G.shop_stock("w", "konoha").filter(func(q): return String(q).begins_with("modw_")))
	pr["rank"] = 1
	G.grant(pr, "modw_zz_kilic", String(G.item("modw_zz_kilic")["slot"]))
	G.apply_look(pr)
	for f in get_tree().get_nodes_in_group("fighters"):
		if f != p: f.visible = false
	if Combat.kalabalik != null: Combat.kalabalik.set("visible", false)
	p.rebuild_model()
	await bekle(1.0)
	print("SO silah=", p.model.look.get("weapon_r"), " / ", p.model.look.get("weapon_skin_r"), " anim=", p.model.anim.current_animation, " kitap=", p.model.anim.has_animation("mod/idle"), " hata=", M.hatalar)
	pr["elements"] = ["katon"]
	print("SO egitmen=", Progress.trainer_options(["mod"]).map(func(o): return o["label"]), " engel=", ["modj_zz_kure", "modj_zz_ornek"].map(func(i): return Progress.can_learn(i)))
	for i in ["modj_zz_kure", "modj_zz_ornek", "modj_zz_katon"]:
		Progress.learn(i, false)
	var c := Camera3D.new()
	add_child(c)
	var ileri: Vector3 = -p.global_basis.z
	var yan: Vector3 = p.global_basis.x
	c.global_position = p.global_position + ileri * 3.2 + yan * 1.2 + Vector3.UP * 1.5
	c.look_at(p.global_position + Vector3.UP * 1.0)
	c.make_current()
	await bekle(0.6)
	await foto("mod4_duruz")
	await tus(KEY_N)
	await bekle(0.9)
	await foto("mod4_silah")
	ileri = p.cam_forward()
	yan = ileri.cross(Vector3.UP)
	c.global_position = p.global_position - ileri * 3.0 + yan * 5.0 + Vector3.UP * 2.0
	c.look_at(p.global_position + ileri * 5.0 + Vector3.UP)
	for i in ["modj_zz_kure", "modj_zz_ornek", "modj_zz_katon"]:
		Jutsu.execute(p, i, null)
		await bekle(0.18)
		await foto("mod4_" + i)
		await bekle(1.2)
	# silinmiş mod
	var eski := {"learned": ["modj_silinmis"]}
	M.eksik_doldur(eski)
	print("SO eksik=", Data.jutsu.has("modj_silinmis"), " silinen silah=", G.item("modw_yok")["name"], " / ", G.visual_id("modw_yok"))
	# uzun atlama Hız 80
	for h in [79.0, 80.0]:
		if not pr.has("mastery"): pr["mastery"] = {}
		pr["mastery"]["hiz"] = h
		p.leap_charge = -1.0
		var y0: Vector3 = p.global_position
		var e := InputEventKey.new()
		e.keycode = KEY_CTRL; e.physical_keycode = KEY_CTRL; e.pressed = true
		Input.parse_input_event(e)
		await bekle(0.7)
		var dolu: float = p.leap_charge
		var e2: InputEventKey = e.duplicate()
		e2.pressed = false
		Input.parse_input_event(e2)
		await bekle(0.5)
		print("SO hiz %d: dolum=%.2f mesafe=%.1f" % [int(h), dolu, p.global_position.distance_to(y0)])
		await bekle(1.5)
	print("SO BITTI")
	get_tree().quit()
