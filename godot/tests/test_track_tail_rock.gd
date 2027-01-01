extends Node
## İz sürme ve gölge takibi hattı dağın / kayanın içinden geçmesin. "TT ..." satırları; eski = düz hat, yeni = oyunun kurduğu hat.
## Seçenekler ../_tmp/tt_opts.txt: VIDS, N (tür başına görev), WALK (tür başına baştan sona yürütülen görev)

var main: Node


func _in_rock(p: Vector3) -> bool:
	var sp = main.world.get_world_3d().direct_space_state
	var o := Vector3(p.x, Game.ground_height(p.x, p.z) + 0.8, p.z)
	if sp.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + Vector3.UP * 900.0, 1)).is_empty():
		return false
	var n := 0
	for i in 8:
		var d := Vector3(cos(TAU * i / 8.0), 0, sin(TAU * i / 8.0))
		if not sp.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + d * 260.0, 1)).is_empty():
			n += 1
	return n >= 7


func _bad(p: Array) -> int:
	var n := 0
	for q in p:
		n += int(_in_rock(q))
	return n


func _shut(p: Array) -> int:
	var n := 0
	for i in range(1, p.size()):
		n += int(Missions.WalkRoute.blocked(p[i - 1], p[i]))
	return n


func _len(p: Array) -> float:
	var l := 0.0
	for i in range(1, p.size()):
		l += p[i - 1].distance_to(p[i])
	return l


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "iwa", "element": "doton", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await get_tree().create_timer(3.0).timeout
	Hud.close_dialog()
	await _out()
	var opts := {"VIDS": "iwa", "N": "8", "WALK": "0"}
	for w in FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join("../_tmp/tt_opts.txt")).split(" ", false):
		opts[w.get_slice("=", 0).strip_edges()] = w.get_slice("=", 1).strip_edges()
	Missions.set_meta("tt_v", float(opts.get("V", "2.7")))   # uzun hatta hızlandırma
	for vid in String(opts["VIDS"]).split(","):
		var v: Dictionary = Game.village(vid)
		var g := Game.from_map(Vector2(float(v["x"]), float(v["y"]) + float(v["r"]) * 0.5))
		main.player.respawn(Vector3(g.x, Game.ground_height(g.x, g.z) + 1.0, g.z))
		await get_tree().create_timer(8.0).timeout
		for kind in String(opts.get("KIND", "track,tail")).split(","):
			var tot := [0, 0, 0, 0]
			for k in range(int(opts.get("K0", "0")), int(opts["N"])):
				seed(2000 + k)
				var s := {}
				var nxt := {}
				if kind == "track":
					var q: Dictionary = Missions._q_track(vid, "C")
					s = q["steps"][1]
					nxt = q["steps"][2]
				else:
					var ta = Missions._spot(vid, 150, 260)
					var tb = Missions._near_spot(ta, 180, 240)
					if opts.has("TF"):   # zorlu hat: iz sürme görevinin uzun, dağ kesen hattında takip
						var tq: Dictionary = Missions._q_track(vid, "C")
						ta = tq["steps"][1]["from"]
						tb = tq["steps"][1]["to"]
					s = {"kind": "tail", "at": ta, "to": tb, "enemy": "rogue", "suspect": {"name": "Tobe Haruo", "hp": 900.0, "level": 30, "power": 2.0, "flee": true}, "text": "x"}
					nxt = {"kind": "kill", "at": tb, "enemy": "rogue", "n": 1, "text": "x"}
				var a: Vector3 = Missions._w(s["from"] if kind == "track" else s["at"])
				var b: Vector3 = Missions._w(s["to"])
				main.player.respawn(a + Vector3(2, 1, 0))
				await get_tree().create_timer(1.5).timeout
				if Interiors.inst.inside != "":
					print("TT .. ev içinde: ", Interiors.inst.inside)
					await _out()
					main.player.respawn(a + Vector3(2, 1, 0))
					await get_tree().create_timer(1.5).timeout
				if main.player.global_position.distance_to(a) > 60.0:
					print("TT .. OYUNCU UZAK %.0f" % main.player.global_position.distance_to(a))
				var old: Array = Missions._path(a, b, 7.0)
				var ob := _bad(old)
				var os := _shut(old)
				Missions.accept({"title": "TT", "brief": "x", "rank": "C", "village": vid, "type": "quest", "giver": "Görev Masası", "steps": [s, nxt]})
				var wf := 0
				var lg := []   # görev kendiliğinden silinirse son hâli görünsün
				var w0 := 0
				while (w0 < 20 or Missions.st.has("rt")) and wf < 3000:
					w0 += 1
					wf += int(Missions.st.has("rt"))
					var ee = Missions.st.get("suspect")
					if is_instance_valid(ee):
						ee.set_meta("aw", 0.0)   # oyuncu dibinde: fark edilip dövüş çıkmasın (hat ölçülüyor)
					lg.append("kare=%d adim=%s can=%.0f oyuncu=%s supheli=%s uzak=%.1f aw=%s ts=%.1f dt=%.3f durum=%s" % [w0, Missions.active().get("step"), main.player.hp, main.player.global_position, ee.global_position if is_instance_valid(ee) else null, float(Missions.st.get("far_t", -1.0)), ee.get_meta("aw", 0.0) if is_instance_valid(ee) else null, Engine.time_scale, get_process_delta_time(), ee.state if is_instance_valid(ee) else "-"])
					if Missions.active().is_empty():
						break
					await get_tree().process_frame
				if Missions.active().is_empty():
					for q in lg.slice(maxi(0, lg.size() - 4)):
						print("TT .. SILINDI ", q)
				var e = Missions.st.get("suspect")
				var p: Array = Missions.st["prints"] if kind == "track" else (e.path if is_instance_valid(e) else [])
				if p.is_empty():
					print("TT %s %s %d YOL YOK etkin=%s adim=%s st=%s supheli=%s ic=%s" % [vid, kind, k, Missions.active().get("title"), Missions.active().get("step"), Missions.st.keys(), e, Interiors.inst.inside])
					Missions.abandon()
					continue
				var nb := _bad(p)
				var ns := _shut(p)
				var to: Vector3 = Missions._w(Missions._cur()["to"])
				tot[0] += int(ob > 0); tot[1] += int(os > 0); tot[2] += int(nb > 0); tot[3] += int(ns > 0)
				print("TT %s %s %d eski: icinde=%d kapali=%d uz=%.0f | yeni: icinde=%d kapali=%d uz=%.0f nokta=%d son_hedef=%.0f sonraki=%.0f kare=%d" % [vid, kind, k, ob, os, _len(old), nb, ns, _len(p), p.size(), p[-1].distance_to(to), Missions._w(Missions.active()["steps"][1]["at"]).distance_to(to), wf])
				if k < int(opts["WALK"]) or (int(opts["WALK"]) < 0 and wf > 0):   # WALK=-1: yalnız yolu aranmış olanlar
					await _go(vid, kind, k)
				Missions.abandon()
				await get_tree().create_timer(0.2).timeout
			print("TT TOPLAM %s %s eski_icinde=%d eski_kapali=%d yeni_icinde=%d yeni_kapali=%d / %s" % ([vid, kind] + tot + [opts["N"]]))
	print("TT BITTI")
	get_tree().quit()


## Yeni oyun evde başlar: dışarı çıkıldığı doğrulanana dek dene
func _out() -> void:
	for i in 6:
		if Interiors.inst.inside != "":
			Interiors.inst.exit()
		await get_tree().create_timer(1.0).timeout
		if i > 0 and Interiors.inst.inside == "":
			return


## Baştan sona: takipte şüpheli yürür (oyuncu 30 m arkada, algı kapalı), izde oyuncu izden ize koşar
func _go(vid: String, kind: String, k: int) -> void:
	seed(k)
	var inside := 0
	var still := 0.0
	var worst := 0.0
	var jump := 0
	var t := 0.0
	var last := Vector3.INF
	var dog_far := 0.0
	var ran := true
	var pt := 0.0
	while t < 280.0 and int(Missions.active().get("step", -1)) == 0:
		Engine.time_scale = 6.0
		Engine.physics_ticks_per_second = 360
		Engine.max_physics_steps_per_frame = 32
		await get_tree().process_frame
		t += get_process_delta_time()
		main.player.hp = main.player.max_hp
		if int(Missions.active().get("step", -1)) != 0:
			break
		var pos: Vector3
		if kind == "tail":
			var e = Missions.st.get("suspect")
			if not is_instance_valid(e) or e.dead:
				ran = false
				break
			e.set_meta("aw", 0.0)
			e.speed = float(Missions.get_meta("tt_v", 2.7))
			pos = e.global_position
			var bk: Vector3 = pos + Vector3(sin(e.facing), 0, cos(e.facing)) * 30.0
			main.player.global_position = Vector3(bk.x, Game.ground_height(bk.x, bk.z) + 0.1, bk.z)
			main.player.velocity = Vector3.ZERO
		else:
			var pr: Array = Missions.st["prints"]
			var goal: Vector3 = pr[mini(int(Missions.st["idx"]), pr.size() - 1)]
			pos = main.player.global_position
			pos = pos.move_toward(Vector3(goal.x, pos.y, goal.z), 9.0 * get_process_delta_time())
			pos.y = Game.ground_height(pos.x, pos.z) + 0.1
			main.player.global_position = pos
			main.player.velocity = Vector3.ZERO
			var dog = MissionWork.inst.dog_d.get("dog") if is_instance_valid(MissionWork.inst) else null
			if is_instance_valid(dog):
				dog_far = maxf(dog_far, dog.global_position.distance_to(pos))
				inside += int(_in_rock(dog.global_position))
		if last != Vector3.INF:
			var m := pos.distance_to(last)
			jump += int(m > 4.0)
			still = still + get_process_delta_time() if m < 0.004 else 0.0
			worst = maxf(worst, still)
		last = pos
		if kind == "tail" and _in_rock(pos):
			inside += 1
			var sp = main.world.get_world_3d().direct_space_state
			var o := Vector3(pos.x, Game.ground_height(pos.x, pos.z) + 0.8, pos.z)
			var up: Dictionary = sp.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + Vector3.UP * 900.0, 1))
			var ds := []
			for i in 8:
				var h: Dictionary = sp.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + Vector3(cos(TAU * i / 8.0), 0, sin(TAU * i / 8.0)) * 260.0, 1))
				ds.append(roundi(o.distance_to(h["position"])) if not h.is_empty() else -1)
			print("TT .. iceride t=%.1f poz=%s tavan=%.1f m %s yanlar=%s og=%s" % [t, pos, up["position"].y - o.y, str(up["collider"].get_path()).right(60), ds, Missions._og_ok(pos, sp)])
		if t >= pt:
			pt += 20.0
			var pr2: Array = Missions.st.get("prints", [])
			var su = Missions.st.get("suspect")
			print("TT .. t=%.0f poz=%s arama=%s idx=%s/%d chk=%s hedef=%s yol=%s" % [t, pos, Missions.st.has("rt"), Missions.st.get("idx"), pr2.size(), Missions.st.get("chk"), pr2[mini(int(Missions.st["idx"]), pr2.size() - 1)] if pr2.size() > 0 else null, "%d/%d" % [su.path_i, su.path.size()] if is_instance_valid(su) else ""])
	Engine.time_scale = 1.0
	Engine.physics_ticks_per_second = 60
	print("TT YURU %s %s %d vardi=%s sure=%.0f iceride=%d en_uzun_durma=%.1f sicrama=%d kopek_uzak=%.0f" % [vid, kind, k, ran and int(Missions.active().get("step", -1)) == 1, t, inside, worst, jump, dog_far])
