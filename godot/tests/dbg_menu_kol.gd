extends Node
## 1) jutsu menüsü (simge, süzgeç, rütbe) görüntüsü  2) yürüme / koşmada ön kol - gövde açıklığı (yetişkin ve çocuk, cm)
var main: Node


func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("D:/Naruto 3D Game/_tmp/sinav/menu_%s.jpg" % ad, 0.9)


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.85, 0.3, 0.12), "top": Color(0.9, 0.45, 0.12), "eye": Color(0.2, 0.4, 0.9), "skin": Color(0.96, 0.8, 0.66)}
	await main._start_new_game()
	await get_tree().create_timer(2.0).timeout
	Hud.close_dialog()
	var pr: Dictionary = Game.profile
	for id in ["genjutsu_sharingan", "juken", "katon_goukakyuu", "omote_renge", "doton_doryuheki"]:
		if Data.jutsu.has(id) and not id in pr["learned"]:
			pr["learned"].append(id)
	if Interiors.inst and Interiors.inst.inside != "":
		Interiors.inst.exit()
		await get_tree().create_timer(2.0).timeout
	main.world.env.time_of_day = 0.45
	var ak: Vector3 = Game.konoha_bl.O + Vector3(-240, 0, 630)
	ak.y = Game.ground_height(ak.x, ak.z + 14.0)
	main.player.respawn(ak + Vector3(0, 0.5, 26))
	await get_tree().create_timer(6.0).timeout
	Hud.visible = false
	var km := Camera3D.new()
	get_tree().current_scene.add_child(km)
	km.global_position = ak + Vector3(6, 9, 34)
	km.look_at(ak + Vector3(0, 2, 0))
	km.make_current()
	await get_tree().create_timer(1.0).timeout
	await _cek("akademi")
	var kapi := ak + Vector3(0, 1.6, 9)
	km.global_position = kapi
	km.look_at(ak + Vector3(0, 1.2, 0))
	await get_tree().create_timer(0.6).timeout
	await _cek("akademi_kapi")
	var tp: Vector3 = LazyFx.g("Exams").find_point(["training"]) if not (Exams is Object) else Exams.find_point(["training"])
	main.player.respawn(tp + Vector3(0, 0.6, 0))
	await get_tree().create_timer(7.0).timeout
	var say := {}
	for n in get_tree().root.find_children("*", "TrainingDummy", true, false):
		var d := Vector2(n.global_position.x - tp.x, n.global_position.z - tp.z).length()
		var a := "40 m içinde" if d < 40.0 else ("120 m içinde" if d < 120.0 else "uzak")
		say[a] = int(say.get(a, 0)) + 1
		if d < 40.0:
			print("TALIM kukla ", (n.global_position - tp).snapped(Vector3.ONE * 0.1), " zeminden ", snappedf(n.global_position.y - Game.ground_height(n.global_position.x, n.global_position.z), 0.01))
	print("TALIM yer ", tp.round(), " köke göre ", (tp - Game.konoha_bl.O).round(), " kukla ", say)
	km.global_position = tp + Vector3(9, 6.0, 5)
	km.look_at(tp + Vector3(-4, 0.5, 18))
	await get_tree().create_timer(0.8).timeout
	await _cek("talim")
	get_tree().quit()
