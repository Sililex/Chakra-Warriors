extends Node
var main: Node
func _ready() -> void:
	await get_tree().create_timer(6.0).timeout
	var K = LazyFx.g("KiyafetMod")
	var G = LazyFx.g("Gear")
	K.KOK = ProjectSettings.globalize_path("res://").path_join("../_tmp/mod_deneme").simplify_path()
	var yol: String = K.hazirla()
	print("SO klasor=", yol, " setler=", K.SETS.keys(), " hata=", K.hatalar)
	var i := 0
	var L := []
	for s in [["m", "ss_hai_zukin"], ["m", "mod_zz_kizil"], ["f", "mod_zz_kizil"], ["m", "mod_zz_doku"], ["m", "mod_zz_bozuk"], ["f", "mod_silinmis"]]:
		var cm = load("res://scripts/actors/character_model.gd").new()
		add_child(cm)
		cm.setup({"gender": s[0], "set_id": s[1], "hair_style": "diken", "hair": Color(0.15, 0.1, 0.1)})
		cm.position = Vector3(i * 1.1, 300, 0)
		if cm.has_method("play"): cm.play("run" if i in [2, 3] else "idle")
		L.append(cm)
		i += 1
	print("SO hata2=", K.hatalar)
	Game.profile = {"name": "T", "look": {"gender": "m"}, "gear": [], "equip": {}, "rank": 0, "learned": []}
	var raf: Array = G.shop_stock("c", "konoha")
	print("SO rafta=", raf.filter(func(q): return String(q).begins_with("mod_")), " kadin raf=", K.raf("f"))
	var uid: int = G.grant(Game.profile, "mod_zz_kizil", "set")
	print("SO alindi uid=%d ad=%s kusanili=%s" % [uid, G.item("mod_zz_kizil")["name"], G.equipped(Game.profile, "set").get("id")])
	var isik := DirectionalLight3D.new()
	add_child(isik)
	isik.rotation_degrees = Vector3(-35, 25, 0)
	var c := Camera3D.new()
	add_child(c)
	c.fov = 38
	Hud.root.visible = false
	for y in [1, -1]:
		c.global_position = Vector3(2.75, 301.3, 5.4 * y)
		c.look_at(Vector3(2.75, 300.85, 0))
		c.make_current()
		await get_tree().create_timer(1.5).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("../_tmp/gorev/mod_%s.jpg" % ("on" if y > 0 else "arka"), 0.9)
	print("SO BITTI")
	get_tree().quit()
