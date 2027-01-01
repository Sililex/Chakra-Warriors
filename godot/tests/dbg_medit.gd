extends "res://tests/dbg_kmod.gd"
## C meditasyonu: bağdaş, chakra barı artmıyor / kontrol artıyor, bırakınca kalkış, otururken darbe
func _ready() -> void:
	process_priority = 200
	await get_tree().process_frame
	main.shot_dir = "D:/Naruto 3D Game/_tmp/mod/sakin"
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "eye": Color(0.3, 0.2, 0.1), "village": "konoha", "element": "katon", "hair_style": "s1", "hair": Color(0.08, 0.08, 0.1), "top": Color(0.3, 0.3, 0.5), "bottom": Color(0.2, 0.2, 0.25), "outfit": ""}
	main._start_new_game()
	pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(3.0)
	Hud.close_dialog()
	main.world.env.time_of_day = 0.42
	for n in main.world.find_children("*", "MultiMeshInstance3D", true, false):
		n.visible = false
	cc = Camera3D.new()
	main.add_child(cc)
	cc.fov = 38.0
	cc.make_current()
	_k = [25.0, 3.6, 1.2, 0.7]
	var M = LazyFx.g("Mastery")
	var k0 := float(M.get_v(Game.profile, "chakra"))
	_tus("charge", true)
	for q in 240:
		await get_tree().process_frame
		var y := get_tree().current_scene.get_children().filter(func(c): return c is Label3D)
		if not y.is_empty():
			print("SO yazi: ", y[0].text)
			await _w(0.25)
			break
	await main.shot("med_on")
	print("SO otururken eylem=%s kalca=%.2f kontrol +%.4f aura=%s" % [pl.combat.action, _kalca(), float(M.get_v(Game.profile, "chakra")) - k0, pl.combat.aura != null])
	_k = [100.0, 3.6, 1.2, 0.7]
	await _w(0.3)
	await main.shot("med_yan")
	_tus("charge", false)
	await _w(1.0)
	await main.shot("med_kalkti")
	print("SO kalkinca eylem=[%s] kalca=%.2f lift=%.2f ik=%s" % [pl.combat.action, _kalca(), pl.model_lift, pl.model.overlay.foot_ik])
	_tus("charge", true)
	await _w(1.2)
	pl.take_hit({"dmg": 5.0, "knock": 4.0, "kind": "heavy"})
	await _w(0.2)
	_tus("charge", false)
	await _w(1.6)
	await main.shot("med_darbe")
	print("SO darbeden sonra eylem=[%s] kalca=%.2f lift=%.2f" % [pl.combat.action, _kalca(), pl.model_lift])
	get_tree().quit()
func _kalca() -> float:
	return (pl.model.skel.global_transform * pl.model.skel.get_bone_global_pose(pl.model.skel.find_bone("Hips"))).origin.y - pl.global_position.y
