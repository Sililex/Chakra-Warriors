extends Node
## Kumo Chūnin sınavı 2. aşama: köprü uçları arazi / tabliye farkı, rakip seviyeleri, köprüdeyken takım ve pusucu yükseklikleri, görüntü
var main: Node
var cc: Camera3D
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout
func _taban(x: float, z: float) -> Array:
	var h := Game.terrain_height(x, z)
	var q := PhysicsRayQueryParameters3D.create(Vector3(x, 175, z), Vector3(x, 60, z), 1)
	q.collide_with_areas = false
	var r = main.get_viewport().world_3d.direct_space_state.intersect_ray(q)
	return [h, r["position"].y if not r.is_empty() else -1.0, String(r["collider"].name).left(24) if not r.is_empty() else ""]
func _ready() -> void:
	await get_tree().process_frame
	main.shot_dir = "D:/Naruto 3D Game/_tmp/liste30"
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "kumo", "element": "katon", "hair_style": "s1"}
	main._start_new_game()
	var pl = main.player
	Game.profile["level"] = 40
	Game.profile["rank"] = 1
	for _i in 40:
		if not main.get("loading"): break
		await _w(0.5)
	Hud.close_dialog()
	while Interiors.inst.busy: await _w(0.2)
	await Interiors.inst.exit()
	print("SO ic=", Interiors.inst.inside)
	ChuninExam.host = "kumo"
	ChuninExam.st = {"written": 5, "jutsu": {}, "prelim_wins": 0, "final_wins": 0}
	ChuninExam._forest()
	Hud.close_dialog()
	pl.set("god", true)
	await _w(4.0)
	for t in ChuninExam._field():
		print("SO takim ", t.map(func(r): return "%d g%.2f can%.2f %s" % [int(r["lv"]), float(r["power"]), float(r["hp"]), "gercek" if r.has("wid") else "uretim"]))
	var K: Array = JSON.parse_string(FileAccess.get_file_as_string("D:/Naruto 3D Game/_tmp/kumo_kop.json"))
	cc = Camera3D.new()
	main.add_child(cc)
	for i in ([0] if OS.get_environment("HEPSI") == "" else range(K.size())):
		var k: Array = K[i]
		var a := Vector2(k[0], k[1])
		var b := Vector2(k[2], k[3])
		var y := (b - a).normalized()
		pl.respawn(Vector3(a.x - y.x * 8.0, 142.0, a.y - y.y * 8.0))
		await _w(2.0)
		var s := ""
		for u in [-6.0, -3.0, 0.0, 3.0, 6.0]:
			for uc in 2:
				var p: Vector2 = a + y * u if uc == 0 else b - y * u
				var r := _taban(p.x, p.y)
				s += " %s%+.0f:%.1f/%.1f" % ["A" if uc == 0 else "B", u, r[0], r[1]]
		print("SO kopru %d %s" % [i, s])
		if i in [16, 0, 5]:
			cc.make_current()
			var o := a + y * 5.0 + y.orthogonal() * 13.0
			cc.global_position = Vector3(o.x, 147, o.y)
			cc.look_at(Vector3(a.x, 139, a.y))
			await _w(0.3)
			await main.shot("ks_%d" % i)
			var m := (a + b) * 0.5
			pl.global_position = Vector3(m.x, _taban(m.x, m.y)[1] + 0.3, m.y)
			for t in ChuninExam.team:
				t.target = null
				t.global_position = pl.global_position + Vector3(70, 0, 0)
			await _w(1.5)
			print("SO kopruustu oyuncu=%.1f takim=%s" % [pl.global_position.y, ChuninExam.team.map(func(t): return snappedf(t.global_position.y, 0.1))])
			pl.global_position = Vector3(a.x - y.x * 6.0, 140.6, a.y - y.y * 6.0)
			pl.velocity = Vector3.ZERO
			pl.yaw = rad_to_deg(atan2(-y.x, -y.y))
			await _w(0.4)
			var en := 999.0
			Input.action_press("forward")
			for _k in 60:
				await _w(0.1)
				en = minf(en, pl.global_position.y)
				var dd := Vector2(pl.global_position.x, pl.global_position.z) - a
				var cs := []
				for ci in pl.get_slide_collision_count(): cs.append(String(pl.get_slide_collision(ci).get_collider().name).left(20))
				print("SO iz %.1f yan %.2f y %.2f yer=%s sprint=%.1f %s" % [dd.dot(y), dd.dot(y.orthogonal()), pl.global_position.y, pl.is_on_floor(), pl.velocity.length(), cs])
				if (Vector2(pl.global_position.x, pl.global_position.z) - a).dot(y) > (b - a).length() + 6.0: break
			Input.action_release("forward")
			for ci in pl.get_slide_collision_count(): print("SO carpan ", pl.get_slide_collision(ci).get_collider().name, " ", pl.get_slide_collision(ci).get_normal().snappedf(0.01), " ", (pl.get_slide_collision(ci).get_position() - pl.global_position).snappedf(0.01))
			print("SO durum kilit=%.1f chakra=%.0f yuz=%s y=%.2f" % [pl.input_locked, pl.chakra, pl.face_dir().snappedf(0.01), pl.global_position.y])
			print("SO yuruyus en alcak=%.1f yol=%.0f / %.0f" % [en, (Vector2(pl.global_position.x, pl.global_position.z) - a).dot(y), (b - a).length()])
			pl.global_position = Vector3(m.x, _taban(m.x, m.y)[1] + 0.3, m.y)
			var n0: int = ChuninExam.rivals.size()
			ChuninExam.st["forest_t"] = (4.0 - [16, 0, 5].find(i)) * ChuninExam.DAY_LEN - 0.2
			await _w(1.0)
			print("SO pusucu ", ChuninExam.rivals.slice(n0).map(func(t): return snappedf(t.global_position.y, 0.1)))
	print("SO BITTI")
	get_tree().quit()
