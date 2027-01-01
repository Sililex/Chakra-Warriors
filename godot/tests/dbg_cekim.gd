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
	process_mode = Node.PROCESS_MODE_ALWAYS
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "element": "raiton", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.25, 0.4), "pants": Color(0.1, 0.1, 0.12), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.1, 0.1, 0.1)}
	main._start_new_game()
	while main.loading != null or main.player == null:
		await bekle(0.5)
	await bekle(2.0)
	if Hud.dialog_open():
		Hud.close_dialog()
	var p = main.player
	# çekim tuşu
	Missions.target_marker = p.global_position + p.cam_forward() * 40.0
	Missions.has_marker = true
	await bekle(0.5)
	await foto("cekim_1_acik")
	await tus(KEY_F11)
	await bekle(0.3)
	print("SO gizli=", not Hud.visible)
	await foto("cekim_2_gizli")
	await tus(KEY_TAB)
	await bekle(0.6)
	print("SO tab acik=", Game.ui_open, " gorunur=", Hud.visible)
	await foto("cekim_3_tab")
	await tus(KEY_TAB)
	await bekle(0.4)
	print("SO tab kapandi gizli=", not Hud.visible, " ui=", Game.ui_open)
	await tus(KEY_ESCAPE)
	await get_tree().create_timer(0.6, true).timeout
	print("SO esc=", Game.paused, " gorunur=", Hud.visible)
	await foto("cekim_4_esc")
	await tus(KEY_ESCAPE)
	await bekle(0.4)
	print("SO esc kapandi gizli=", not Hud.visible)
	await tus(KEY_F11)
	await bekle(0.4)
	print("SO geri geldi=", Hud.visible)
	await foto("cekim_5_geri")
	var L = LazyFx.g("Lang")
	L.apply("fa")
	await bekle(1.5)
	await foto("fa_1_hud")
	Hud.dialog(L.t("Ayarlar"), L.t("Uzun atlama Hız ustalığı 80'de açılır (şu an %d).") % 5 + "\n" + L.t("Arayüz dili. Hemen uygulanır."), [{"label": L.t("Kaydet"), "cb": func(): pass}, {"label": L.t("Vazgeç"), "cb": func(): pass}])
	await bekle(1.0)
	await foto("fa_2_konusma")
	Hud.close_dialog()
	await bekle(0.3)
	await tus(KEY_TAB)
	await bekle(1.0)
	await foto("fa_3_menu")
	await tus(KEY_TAB)
	await bekle(0.3)
	L.apply("tr")
	await bekle(1.0)
	await foto("fa_4_turkce")
	Hud.visible = false
	var W = MissionWork.I()
	var at: Vector3 = p.global_position + Vector3(40, 0, 0)
	var d: Dictionary = W.site("hunt_camp", at)
	var c := Camera3D.new()
	add_child(c)
	c.global_position = d["root"].global_position + Vector3(3.5, 2.8, 6.0)
	c.look_at(d["root"].global_position + Vector3.UP)
	c.make_current()
	await bekle(0.6)
	await foto("fa_5_cardak")
	print("SO kati=", d["root"].find_children("*", "CollisionShape3D", true, false).size())
	print("SO BITTI")
	get_tree().quit()
