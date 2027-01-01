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
	var VF = CharacterModel.VroidFace
	var k0: Vector3 = pl.global_position + Vector3(0, 0, 6)
	var kam := Camera3D.new(); add_child(kam); kam.fov = 22.0
	var G = LazyFx.g("Gear")
	var pr: Dictionary = Game.profile
	for g in ["alin_koruyucu", "kasa", "kapuson", "sarik", "fukumen_zukin", "bez_maske"]:
		if not G.item(g).is_empty(): G.grant(pr, g, "")
	var dur := [["kasa", "alin", false], ["kasa", "alin", true], ["kasa", "boyun", true], ["kasa", "kol", true], ["fukumen_zukin", "alin", true], ["kapuson", "alin", true], ["kapuson", "boyun", true], ["fukumen_zukin", "bel", true]]
	var kisi := []
	for i in 8:
		for g in pr["gear"]:
			if String(g["id"]) == dur[i][0]: pr["equip"]["kafa"] = g["uid"]
		pr["band_wear"] = dur[i][1]; pr["band_ek"] = dur[i][2]
		G.apply_look(pr)
		var lk: Dictionary = pr["look"].duplicate(true)
		print("KAN ", dur[i], " bas ", lk.get("head_style"), " bant ", lk.get("band_style"), " ", lk.get("band_wear"), " def ", G.stat(pr, "def"))
		var m := CharacterModel.new(); add_child(m); m.setup(lk); m.play("idle")
		m.global_position = k0 + Vector3(i % 4 * 0.85, 0, 0)
		kisi.append(m)
	await _w(3.0)
	await _w(6.0)
	for i in 8: kisi[i].visible = i / 4 == 1
	for m in kisi: m.rotation.y = PI
	var h: float = k0.y + 1.25
	var bak := func(ad: String):
		var s := ""
		for m in kisi.slice(4, 6):
			var n := 0; var v := 0; var ag := []
			for c in m.find_children("*", "MeshInstance3D", true, false):
				n += 1
				if c.is_visible_in_tree() and c.mesh != null: v += 1
				else: ag.append(String(c.name) + ("" if c.mesh != null else "(bos)"))
			s += " | ag %d gorunen %d gizli %s" % [n, v, str(ag.slice(0, 8))]
		print("KAN ", ad, s)
	bak.call("once")
	kam.global_position = Vector3(k0.x + 1.27, h + 0.15, k0.z + 5.2)
	kam.look_at(Vector3(k0.x + 1.27, h, k0.z)); kam.make_current()
	var t0 := Time.get_ticks_msec()
	for f in 90:
		await get_tree().process_frame
		if f in [0, 1, 2, 4, 8, 15, 30, 60, 89]:
			bak.call("kare %d ms %d" % [f, Time.get_ticks_msec() - t0])
		if f in [3, 30, 89]:
			await _cek("govde_%d" % f)
	get_tree().quit()
