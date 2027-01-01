extends Node
## Köy merdivenleri: çevresi 25 cm ızgarayla taranır (yerden adım adım en çok kaç metre çıkılıyor), sonra oyuncu yürür; fotoğraf _tmp/merdiven/
const AD := {"ame": ["ame_metal_stair", "ame_spiral_stair_metal"], "suna": ["s2_ince_kule"]}
const G := 0.25
var main: Node
var sp: PhysicsDirectSpaceState3D
var cam: Camera3D

func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout

## noktadaki bütün üst yüzeyler (yukarıdan aşağı)
func _katlar(x: float, z: float, y0: float, y1: float) -> Array:
	var o := []
	var y := y1
	for i in 10:
		var e := PhysicsRayQueryParameters3D.create(Vector3(x, y, z), Vector3(x, y0 - 1.0, z), 1)
		e.exclude = [main.player.get_rid()]
		e.hit_back_faces = false
		var r := sp.intersect_ray(e)
		if r.is_empty():
			break
		if (r["normal"] as Vector3).y > 0.55:
			o.append((r["position"] as Vector3).y)
		y = (r["position"] as Vector3).y - 0.3
		if y < y0:
			break
	return o

## yerden başlayıp en çok 0.45 m basamakla ulaşılan en yüksek yer: [en yüksek, yol noktaları]
func _tara(m: Vector3, r: float, h: float) -> Array:
	var n := int(r / G)
	var kat := {}
	for i in range(-n, n + 1):
		for j in range(-n, n + 1):
			kat[Vector2i(i, j)] = _katlar(m.x + i * G, m.z + j * G, m.y - 2.0, m.y + h)
		if i % 6 == 0:
			await get_tree().physics_frame
	var geldi := {}
	var sira := []
	for k in kat:
		if absi(k.x) == n or absi(k.y) == n:
			for y in kat[k]:
				if absf(y - Game.terrain_height(m.x + k.x * G, m.z + k.y * G)) < 0.6:
					var a := Vector3i(k.x, roundi(y * 20.0), k.y)
					geldi[a] = null
					sira.append(a)
	var en = null
	var q := 0
	while q < sira.size():
		var a: Vector3i = sira[q]
		q += 1
		if en == null or a.y > en.y:
			en = a
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var k2: Vector2i = Vector2i(a.x, a.z) + d
			for y in kat.get(k2, []):
				var b := Vector3i(k2.x, roundi(y * 20.0), k2.y)
				if not geldi.has(b) and b.y - a.y <= 9 and a.y - b.y <= 16:
					geldi[b] = a
					sira.append(b)
	var yol := []
	var c = en
	while c != null:
		yol.push_front(Vector3(m.x + c.x * G, c.y / 20.0, m.z + c.z * G))
		c = geldi[c]
	return [(en.y / 20.0 - m.y) if en != null else -9.0, yol]

func _yuru(yol: Array) -> float:
	var pl = main.player
	pl.set_physics_process(true)
	pl.respawn(yol[0] + Vector3.UP * 0.6)
	await _w(1.0)
	var i := 1
	var t := 0.0
	Input.action_press("forward")
	while i < yol.size() and t < 22.0:
		var d: Vector3 = (yol[i] - pl.global_position) * Vector3(1, 0, 1)
		if d.length() < 0.45:
			i += 1
			continue
		pl.yaw = rad_to_deg(atan2(-d.x, -d.z))
		await get_tree().physics_frame
		t += 1.0 / 60.0
	Input.action_release("forward")
	return pl.global_position.y

func _foto(ad: String, m: Vector3, r: float, h: float) -> void:
	for a in 2:
		var b := 0.7 + a * 2.4
		cam.global_position = m + Vector3(sin(b) * r, h, cos(b) * r)
		cam.look_at(m + Vector3.UP * h * 0.35)
		cam.make_current()
		await _w(0.6)
		get_viewport().get_texture().get_image().save_jpg("res://../_tmp/merdiven/%s_%d.jpg" % [ad, a])

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.42
	var pl = main.player
	pl.set_physics_process(false)
	cam = Camera3D.new()
	cam.far = 4000.0
	cam.fov = 60.0
	get_tree().current_scene.add_child(cam)
	cam.make_current()
	sp = pl.get_world_3d().direct_space_state
	for vid in OS.get_environment("KV").split(","):
		var v: Dictionary = Game.village(vid)
		var c := Vector3(float(v["x"]), 0, -float(v["y"]))
		c.y = Game.terrain_height(c.x, c.z) + 0.5
		pl.global_position = c
		var SB = load("res://scripts/world/suna_bl.gd")
		for k in 60:
			await _w(1.0)
			if vid == "konoha" and k > 6 or SB.son != null and is_instance_valid(SB.son) and SB.son.vid == vid:
				break
		await _w(3.0)
		var isler := []   # [ad, merkez, yarıçap, yükseklik]
		if vid == "konoha":
			var kb = Game.konoha_bl
			for r in kb.ARCS:
				for a in kb.STAIR_A:
					var p: Vector2 = kb._arc_pt(float(r), a)
					if p.y > kb.CLIFF_Z + 2.0 and p.distance_to(kb.WALL_C) < kb.WALL_R - 8.0:
						isler.append(["set%d_%d" % [int(r), int(a * 100)], Vector3(p.x, 0, p.y) + kb.O, 11.0, 12.0])
		else:
			var j = JSON.parse_string(FileAccess.get_file_as_string("res://data/world/sehir/%s.json" % vid))
			for ad in AD[vid]:
				var n := 0
				for e in j["yapi"] + j["esya"]:
					if e[0] == ad and n < 4:
						n += 1
						isler.append(["%s%d" % [ad, n], c + Vector3(float(e[1]), 0, float(e[2])), 7.0, 26.0])
		for e in isler:
			var m: Vector3 = e[1]
			pl.set_physics_process(false)
			m.y = Game.terrain_height(m.x, m.z)
			pl.global_position = m + Vector3(0, 30, 0)
			await _w(1.2)
			await _foto("%s_%s" % [vid, e[0]], m, float(e[2]) + 5.0, 8.0)
			var o: Array = await _tara(m, e[2], e[3])
			var son := -9.0
			if (o[1] as Array).size() > 3:
				son = await _yuru(o[1])
			print("MERDIVEN %s %s çıkılabilen %.1f m, yürüyen oyuncu %.1f m | FPS %d" % [vid, e[0], o[0], son - m.y, Engine.get_frames_per_second()])
	print("MERDIVEN bitti")
	get_tree().quit()
