extends Node
## Ctrl atlayışı (kısa basış ve basılı tutma) yapılara giriyor mu (kullanıcı 2026-12-24 "ctrl bazen duvarlara giriyor"): köy sokaklarından yapılara doğru
## kısa basışla ve basılı tutarak atlanır, her fizik adımında gövde bir yapının İÇİNDE mi (altı yöne ışın, arka yüze çarpan sayısı) ve el / ayak / baş
## duvardan geçmiş mi bakılır. KOYLER=konoha,suna  N=köy başına sıçrama.
const MRK := {"konoha": Vector3(-500, 0, 750), "suna": Vector3(-18220, 0, 13400), "kiri": Vector3(32040, 0, 7080), "kumo": Vector3(22610, 0, -18390), "iwa": Vector3(-12670, 0, -17520), "ame": Vector3(-12460, 0, 120)}
var main: Node
var pl
var _q := PhysicsRayQueryParameters3D.new()


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _isin(a: Vector3, b: Vector3, arka := true) -> Dictionary:
	_q.from = a
	_q.to = b
	_q.collision_mask = 1
	_q.hit_back_faces = arka
	_q.hit_from_inside = false
	_q.exclude = [pl.get_rid()]
	return pl.get_world_3d().direct_space_state.intersect_ray(_q)


## içeride: yatay dört yön + yukarıdan en az dördü ilk olarak yüzeyin ARKASINA çarpıyor
func _icerde(p: Vector3) -> int:
	var n := 0
	for d in [Vector3.RIGHT, Vector3.LEFT, Vector3.FORWARD, Vector3.BACK, Vector3.UP]:
		var h := _isin(p, p + d * 30.0)
		if not h.is_empty() and (h["normal"] as Vector3).dot(d) > 0.05:
			n += 1
	return n


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://").path_join("../_tmp/sicrama"))
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "nara", "element": "doton", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	await main._start_new_game()
	await _w(1.5)
	Hud.close_dialog()
	pl = main.player
	if Interiors.inst and Interiors.inst.inside != "":
		await Interiors.inst.exit()
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.42
	seed(7)
	var N := int(OS.get_environment("N")) if OS.get_environment("N") != "" else 40
	for koy in (OS.get_environment("KOYLER") if OS.get_environment("KOYLER") != "" else "konoha").split(","):
		var m: Vector3 = MRK[koy]
		pl.respawn(Vector3(m.x, Game.ground_height(m.x, m.z) + 1.0, m.z))
		await _w(4.0)
		Hud.close_dialog()
		var ic := 0
		var uzuv := 0
		var n := 0
		var dene := 0
		var foto := 0
		var kesik := 0
		var atl := [0, 0]
		var yok := [0, 0]
		var uzak := {}
		while n < N and dene < N * 12:
			dene += 1
			# sokakta açık bir nokta + 5..30 m ötesinde duvar olan bir yön
			var a := randf() * TAU
			var r := randf_range(20.0, 260.0)
			var p := Vector3(m.x + cos(a) * r, 0, m.z + sin(a) * r)
			p.y = Game.ground_height(p.x, p.z) + 0.1
			var g := p + Vector3.UP * 1.0
			if _icerde(g) >= 2 or not _isin(g, g + Vector3.UP * 20.0).is_empty():
				continue
			var yon := Vector3.ZERO
			var en := 99.0
			for k in 12:
				var d := Vector3.RIGHT.rotated(Vector3.UP, TAU * k / 12.0)
				var h := _isin(g, g + d * 30.0)
				if not h.is_empty() and g.distance_to(h["position"]) > 1.0 and g.distance_to(h["position"]) < en and randf() < 0.7:
					en = g.distance_to(h["position"])
					yon = d
			if yon == Vector3.ZERO:
				continue
			n += 1
			pl.global_position = p
			pl.velocity = Vector3.ZERO
			pl.wall_n = Vector3.ZERO
			pl.leap_charge = -1.0
			pl.yaw = rad_to_deg(atan2(-yon.x, -yon.z))
			pl.facing = deg_to_rad(pl.yaw)
			pl.input_locked = 0.0
			await get_tree().physics_frame
			await get_tree().physics_frame
			Input.action_press("forward")
			var tutma: bool = n % 2 == 0      # tek: kısa basış, çift: basılı tutup uzağa (1,3 sn)
			var hiz_us: float = [0.0, 40.0, 100.0][(n / 2) % 3]
			if not Game.profile.has("mastery"):
				Game.profile["mastery"] = {}
			Game.profile["mastery"]["hiz"] = hiz_us
			Input.action_release("forward")
			pl.chakra = pl.max_chakra
			Input.action_press("leap")
			pl.dal.bas()
			await _w(1.3 if tutma else 0.06)
			if tutma and foto < 3 and n >= 4:
				get_viewport().get_texture().get_image().save_png("res://../_tmp/sicrama/%s_%d_tut.png" % [koy, foto])
			var hd: Dictionary = pl.dal.hedef
			Input.action_release("leap")
			await get_tree().physics_frame
			await get_tree().physics_frame
			if not pl.dal.ucus:
				yok[int(tutma)] += 1
				continue
			var bas_y: Vector3 = pl.dal._a
			var son_y: Vector3 = pl.dal._b
			uzak[hiz_us] = maxf(float(uzak.get(hiz_us, 0.0)), bas_y.distance_to(son_y)) if tutma else float(uzak.get(hiz_us, 0.0))
			atl[int(tutma)] += 1
			var gecti := false
			var uz := ""
			var once: Vector3 = pl.global_position
			for k in 190:
				await get_tree().physics_frame
				if tutma and foto < 3 and n >= 4 and k in [int(pl.dal._T * 8.0), int(pl.dal._T * 32.0), int(pl.dal._T * 58.0)]:
					get_viewport().get_texture().get_image().save_png("res://../_tmp/sicrama/%s_%d_%d.png" % [koy, foto, k])
				if not pl.dal.ucus and k > 4:
					if k > 8 and pl.global_position.distance_to(son_y) > 3.0:
						kesik += 1
						print("SICRAMA %s yarıda kaldı: hedef %s, kalan %.1f m, tutma %s" % [koy, str(son_y.snapped(Vector3.ONE * 0.1)), pl.global_position.distance_to(son_y), str(tutma)])
					break
				var c: Vector3 = pl.global_position + Vector3.UP * 0.9
				var s := _icerde(c)
				if s >= 4 and not gecti:
					gecti = true
					ic += 1
					print("SICRAMA %s İÇERDE tutma %s adım %d çıkış %s yön %s önceki %s şimdi %s hız %.0f duvarda=%s arka %d" % [koy, str(tutma), k, str(p.snapped(Vector3.ONE * 0.1)), str(yon.snapped(Vector3.ONE * 0.01)), str(once.snapped(Vector3.ONE * 0.01)), str(pl.global_position.snapped(Vector3.ONE * 0.01)), pl.velocity.length(), str(pl.wall_n != Vector3.ZERO), s])
				once = pl.global_position
				if uz == "" and k % 3 == 0 and pl.model and pl.model.skel:
					var sk: Skeleton3D = pl.model.skel
					for bn in ["Head", "LeftHand", "RightHand", "LeftFoot", "RightFoot"]:
						var bi := sk.find_bone(bn)
						if bi < 0:
							continue
						var b: Vector3 = sk.global_transform * sk.get_bone_global_pose(bi).origin
						var h := _isin(c, b, false)
						if not h.is_empty() and b.distance_to(h["position"]) > 0.12:
							uz = "%s %.2f m, adım %d, duvarda=%s" % [bn, b.distance_to(h["position"]), k, str(pl.wall_n != Vector3.ZERO)]
							uzuv += 1
							if uzuv <= 6:
								print("SICRAMA %s uzuv duvardan geçti: %s yer %s" % [koy, uz, str(pl.global_position.snapped(Vector3.ONE * 0.1))])
							break
			if tutma and n >= 4:
				foto += 1
			if gecti:
				print("SICRAMA    1,6 sn sonra: yer %s arka %d" % [str(pl.global_position.snapped(Vector3.ONE * 0.1)), _icerde(pl.global_position + Vector3.UP * 0.9)])
		print("SICRAMA %s: %d sıçrama, yapı içine giren %d, uzvu duvardan geçen %d" % [koy, n, ic, uzuv])
		print("SICRAMA %s: kısa %d (hedefsiz %d), uzun %d (hedefsiz %d), yarıda kalan %d, en uzak (ustalık -> m) %s" % [koy, atl[0], yok[0], atl[1], yok[1], kesik, str(uzak)])
	print("SICRAMA bitti")
	get_tree().quit()
