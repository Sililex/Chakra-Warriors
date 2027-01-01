extends "res://tests/dbg_exam_ground.gd"
## Chūnin sınavı orman aşaması gerçek akışla: oyuncu uzaktan başlatılır, bölge yüklendikten sonra kayanın içinde mi?
## ES_HOSTS=iwa,suna  ES_N=6 (köy başına deneme; rastgele açı). Kapalı: üstü ve 8 yanın en az 7'si çarpışmayla kapalı.


func _enclosed(p: Vector3) -> int:
	var space := get_viewport().world_3d.direct_space_state
	var o := p + Vector3.UP * 1.2
	var ex := [main.player.get_rid()]
	var up := PhysicsRayQueryParameters3D.create(o, o + Vector3.UP * 700.0, 1, ex)
	if space.intersect_ray(up).is_empty():
		return 0
	var n := 1
	for i in 8:
		var d := Vector3(cos(TAU * i / 8.0), 0, sin(TAU * i / 8.0))
		if not space.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + d * 260.0, 1, ex)).is_empty():
			n += 1
	return n


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken",
		"hair": Color(0.3, 0.2, 0.12), "top": Color(0.15, 0.2, 0.33), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	main._start_new_game()
	await _wait(3.0)
	var t0 := Time.get_ticks_msec()
	while Interiors.inst and (Interiors.inst.busy or Interiors.inst.inside == "") and Time.get_ticks_msec() - t0 < 25000:
		await get_tree().process_frame
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	var home: Vector3 = main.player.global_position
	var ex = ChuninExam
	var hosts := OS.get_environment("ES_HOSTS").split(",", false)
	if hosts.is_empty():
		hosts = PackedStringArray(["iwa", "suna", "kiri", "kumo", "konoha"])
	var n := int(OS.get_environment("ES_N")) if OS.get_environment("ES_N") != "" else 4
	var bad := 0
	var b_out := Vector3.ZERO
	var space := get_viewport().world_3d.direct_space_state
	for host in hosts:
		ChuninExam.host = host
		var c: Vector3 = ChuninExam.forest_center()
		var fr: float = ChuninExam._forest_r()
		if OS.get_environment("ES_UZAK") == "":
			if host != "konoha":
				await main.fast_travel(host)
			main.player.respawn(Vector3(c.x, Game.ground_height(c.x, c.z) + 0.5, c.z))
			await _wait(15.0)
			# aynı açılarda yayınlanan ve şimdiki yer seçimi
			var o := 0
			var w := 0
			for i in 72:
				var s0: Vector3 = c + Vector3(cos(TAU * i / 72.0), 0, sin(TAU * i / 72.0)) * fr * 0.85
				var q_old := _old_open(s0, 30.0, space)
				var q_new: Vector3 = Missions.open_ground(s0, 30.0)
				var eo := _enclosed(Vector3(q_old.x, Game.ground_height(q_old.x, q_old.z), q_old.z)) >= 8
				var en := _enclosed(Vector3(q_new.x, Game.ground_height(q_new.x, q_new.z), q_new.z)) >= 8
				o += int(eo)
				w += int(en)
				if eo or en:
					print("ES   %s açı %d eski %s yeni %s" % [host, i * 5, "İÇERİDE" if eo else "açık", "İÇERİDE" if en else "açık"])
			print("ES %s yüklü köy, 72 açı: yayınlanan içeride %d, şimdiki içeride %d" % [host, o, w])
		for k in n:
			main.player.respawn(home)
			await _wait(1.0)
			var vs = main.world.find_child("VillageStream", true, false)
			if vs and host != "konoha":
				vs.unload(host)
			await _wait(1.0)
			seed(1000 + k * 7)
			await ChuninExam._forest()
			var a: Vector3 = main.player.global_position
			await _wait(10.0)
			var b: Vector3 = main.player.global_position
			var e := _enclosed(b)
			bad += int(e >= 8)
			b_out = b
			print("ES %s #%d uzaktan doğuş %s sonra %s zemin %.1f kapalı %d/9 %s" % [host, k, a.round(), b.round(), Game.ground_height(b.x, b.z), e, "KAYANIN İÇİNDE" if e >= 8 else ""])
			for cp in ChuninExam.st["camps"]:
				var cq := Vector3(cp["pos"][0], Game.ground_height(cp["pos"][0], cp["pos"][2]), cp["pos"][2])
				if _enclosed(cq) >= 8:
					bad += 1
					print("ES   kamp kayanın içinde ", cq.round())
			for m in ChuninExam.team:
				if _enclosed(m.global_position) >= 8:
					bad += 1
					print("ES   takım arkadaşı kayanın içinde ", m.global_position.round())
			if k < 3:
				DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://") + "../_tmp/es")
				get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://") + "../_tmp/es/%s_%d.png" % [host, k])
			ChuninExam.stage = 0
		if host == "iwa":
			for xz in [Vector2(-13826, -18184), Vector2(-14059, -18267), Vector2(b_out.x, b_out.z)]:
				var rp := Vector3(xz.x, Game.ground_height(xz.x, xz.y), xz.y)
				var sl: bool = Missions.sealed_in_rock(rp)
				var qq: Vector3 = Missions.open_ground(rp, 120.0)
				print("ES kurtarma %s kapalı=%s -> %s kapalı %d/9" % [rp.round(), sl, qq.round(), _enclosed(qq)])
	print("ES BİTTİ kötü=", bad)
	get_tree().quit()


## Yayınlanan sürümün (v0.635.0) yer seçimi: dağ içi denetimi yok
func _old_open(p: Vector3, max_r: float, space) -> Vector3:
	p = Game.out_of_wall(p)
	var r := 0.0
	while r <= max_r * 3.0:
		var n := 1 if r == 0.0 else 12
		var off := randf() * TAU
		for i in n:
			var a := off + TAU * i / n
			var q := p + Vector3(cos(a) * r, 0, sin(a) * r)
			if _old_ok(q, space):
				return q
		r += 1.5
	return p


func _old_ok(q: Vector3, space) -> bool:
	var gh: float = Game.ground_height(q.x, q.z)
	if Game.in_village_wall(q.x, q.z) or Game.world.vegetation.trunk_near(q.x, q.z, 2.5):
		return false
	var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(q.x, gh + 60.0, q.z), Vector3(q.x, gh - 1.0, q.z), 1))
	if not hit.is_empty() and float(hit["position"].y) > gh + 1.0:
		return false
	var up: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(q.x, gh + 0.6, q.z), Vector3(q.x, gh + 60.0, q.z), 1))
	return up.is_empty() or up["collider"] is CharacterBody3D
