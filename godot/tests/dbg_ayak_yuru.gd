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
	# egimli yer ara
	var yer := at
	var en := 9.0
	for ix in range(-40, 41):
		for iz in range(-40, 41):
			var x := at.x + ix * 25.0
			var z := at.z + iz * 25.0
			var h := Game.ground_height(x, z)
			var e1 := absf(Game.ground_height(x + 8, z) - Game.ground_height(x - 8, z)) / 16.0
			var e2 := absf(Game.ground_height(x, z + 8) - Game.ground_height(x, z - 8)) / 16.0
			var s := absf(Vector2(e1, e2).length() - 0.28)
			if s < en and not Game.islak(x, z): en = s; yer = Vector3(x, h, z)
	print("KAN egimli yer ", yer, " fark ", en)
	pl.respawn(yer + Vector3(0, 1, 30))
	await _w(1.5)
	var kam := Camera3D.new(); add_child(kam); kam.fov = 50.0; kam.make_current()
	var K := "res://assets/chars/"
	var AZ = load("res://scripts/actors/ayak_zemin.gd")
	for l in [["kuchiyose/gamabunta/gamabunta", 14.0, 6.0], ["kuchiyose/bull/bull", 9.0, 5.0], ["bijuu/kokuo/kokuo", 30.0, 10.0]]:
		var inst: Node3D = load(K + l[0] + ".glb").instantiate()
		main.add_child(inst)
		var sk: Skeleton3D = inst.find_children("*", "Skeleton3D", true, false)[0]
		var ap: AnimationPlayer = inst.find_children("*", "AnimationPlayer", true, false)[0]
		var ust := 0.01
		for b in sk.get_bone_count(): ust = maxf(ust, (sk.global_transform * sk.get_bone_global_rest(b).origin).y - inst.global_position.y)
		inst.scale = Vector3.ONE * (float(l[1]) / ust)
		AZ.tak(sk)
		var m = sk.get_node("AyakZemin")
		var ad: String = String(l[0]).get_file()
		if not ap.has_animation("walk"): print("KAN ", ad, " yurume klibi yok ", ap.get_animation_list())
		else: ap.get_animation("walk").loop_mode = Animation.LOOP_LINEAR; ap.play("walk")
		await _w(0.3)   # bacak listesi kurulsun (kapalıyken de ölçülebilsin)
		for ac in [false, true]:
			m.active = ac
			var o := {"bos": 0.0, "gom": 0.0, "n": 0, "top": 0.0, "sic": 0.0, "nan": 0, "once": [], "t": 0.0, "gt": 0.0}
			var f := func():
				var ys := []
				for b in m.bacak:
					var P: Vector3 = sk.global_transform * sk.get_bone_global_pose(b["ayak"]).origin
					if not P.is_finite(): o["nan"] += 1
					ys.append(P.y - float(b["h"]) * sk.global_transform.basis.get_scale().y - Game.ground_height(P.x, P.z))
				if ys.is_empty() or o["t"] < 1.0: return   # ilk saniye: yerine konma
				if ys.min() < o["gom"]: o["gt"] = o["t"]
				o["bos"] = maxf(o["bos"], ys.min()); o["gom"] = minf(o["gom"], ys.min()); o["top"] += absf(ys.min()); o["n"] += 1
				var hy: float = (sk.global_transform * sk.get_bone_global_pose(sk.find_bone("hips")).origin).y
				var gy: float = hy - inst.global_position.y
				if o["once"].size() == 1: o["sic"] = maxf(o["sic"], absf(gy - float(o["once"][0])))
				o["once"] = [gy]
			sk.skeleton_updated.connect(f)
			var t := 0.0
			while t < 4.0:
				var d: float = get_process_delta_time(); t += d; o["t"] = t
				var x: float = yer.x + (t - 2.0) * float(l[2]) * 0.5
				inst.global_position = Vector3(x, Game.ground_height(x, yer.z), yer.z)
				inst.rotation.y = PI * 0.5
				if absf(t - 2.0) < d * 0.6:
					kam.global_position = inst.global_position + Vector3(0.3, 0.3, 1.6) * float(l[1])
					kam.global_position.y = maxf(kam.global_position.y, Game.ground_height(kam.global_position.x, kam.global_position.z) + 1.5)
					kam.look_at(inst.global_position + Vector3.UP * float(l[1]) * 0.35); kam.make_current()
					await _cek("yuru_%s_%d" % [ad, int(ac)])
				await get_tree().process_frame
			sk.skeleton_updated.disconnect(f)
			print("KAN YURU ", ad, " ", "ACIK" if ac else "kapali", " en alcak ayak: ort sapma %.2f m, en cok havada %.2f, en cok gomulu %.2f, kalca kare sicramasi %.3f, bozuk %d, kare %d, en derin an %.1f sn" % [o["top"] / maxi(1, o["n"]), o["bos"], o["gom"], o["sic"], o["nan"], o["n"], o["gt"]])
		inst.queue_free()
	get_tree().quit()
