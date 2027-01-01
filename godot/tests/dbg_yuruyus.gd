extends Node
## Verilen noktalardan görüntü. N=ad:kx,kz,ky:hx,hz,hy:saat;...  (Konoha yerel koordinatı, w ile başlayan ad dünya; ky/hy zeminden) | eski: Özel mekânlar: 14 usta ini, kale, mağara ağzı, sözleşme diyarları. L=ad,ad (boş: hepsi). ODA=köy:oda,köy:oda → oda içleri
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _cek(ad: String) -> void:
	var f := 0.0
	for k in 4:
		await _w(0.4)
		f += Engine.get_frames_per_second()
	print("VADI %s FPS %.0f çizim %d üçgen %.1fM" % [ad, f / 4.0, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6])
	get_viewport().get_texture().get_image().save_png("res://../_tmp/vadi/k_in_%s.png" % ad)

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
	Hud.visible = false
	Game.world.env.time_of_day = 0.42
	var pl = main.player
	pl.set_physics_process(false)
	pl.visible = false
	# Yürünen zemin ile görünen zemin: yol boyunca 1 m aralıkla (ışın + kapsül + ağ köşeleri arası sapma)
	var yollar := []
	for e in OS.get_environment("YOL").split(";", false):
		var l := []
		for q in e.split(":"):
			var v := q.split_floats(",")
			l.append(Vector2(v[0], v[1]))
		yollar.append(l)
	var B: float = load("res://scripts/world/terrain.gd").BASE
	for yi in yollar.size():
		var l: Array = yollar[yi]
		var say := {}
		var n := 0
		var enb := 0.0
		var enk := 0.0
		for j in l.size() - 1:
			var a: Vector2 = l[j]
			var b: Vector2 = l[j + 1]
			pl.global_position = Vector3(a.x, Game.terrain_height(a.x, a.y) + 1.0, a.y)
			await _w(9.0 if j == 0 else 1.2)
			var m := a.distance_to(b)
			for t in int(m):
				var p := a.lerp(b, t / m)
				var h := Game.terrain_height(p.x, p.y)
				n += 1
				var i0 := floorf(p.x / B)
				var k0 := floorf(p.y / B)
				var fx := p.x / B - i0
				var fz := p.y / B - k0
				var g := lerpf(lerpf(Game.terrain_height(i0 * B, k0 * B), Game.terrain_height(i0 * B + B, k0 * B), fx), lerpf(Game.terrain_height(i0 * B, k0 * B + B), Game.terrain_height(i0 * B + B, k0 * B + B), fx), fz)
				enb = maxf(enb, h - g)
				enk = minf(enk, h - g)
				var sp: PhysicsDirectSpaceState3D = pl.get_world_3d().direct_space_state
				var r := PhysicsRayQueryParameters3D.create(Vector3(p.x, h + 2.4, p.y), Vector3(p.x, h - 0.5, p.y), pl.collision_mask, [pl.get_rid()])
				r.hit_from_inside = true
				var c := sp.intersect_ray(r)
				if c and c.position.y > h + 0.04:
					var co: Node = c.collider
					var ad := "%s/%s" % [co.get_parent().name, co.name]
					if not say.has(ad):
						say[ad] = [0, 0.0, p]
					say[ad][0] += 1
					say[ad][1] = maxf(say[ad][1], c.position.y - h)
		print("VADI yol %d: %d m, zemin ağdan en çok +%.2f / %.2f m, engel %s" % [yi, n, enb, enk, say])
	if OS.get_environment("TARA") != "":
		get_tree().quit()
		return
	# gerçek yürüyüş: oyuncunun kendi fiziği, ayak ile zemin arası
	pl.visible = true
	for yi in yollar.size():
		var a: Vector2 = yollar[yi][0]
		pl.global_position = Vector3(a.x, Game.terrain_height(a.x, a.y) + 0.05, a.y)
		await _w(8.0)
		pl.set_physics_process(true)
		var hav := 0
		var top := 0
		var mx := 0.0
		var yer := []
		for j in range(1, mini(yollar[yi].size(), 8)):
			var b: Vector2 = yollar[yi][j]
			for fr in 600:
				var d := Vector2(b.x - pl.global_position.x, b.y - pl.global_position.z)
				if d.length() < 3.0:
					break
				for q in ["cam_yaw", "yaw"]:
					if q in pl:
						pl.set(q, atan2(-d.x, -d.y))
				Input.action_press("move_forward" if InputMap.has_action("move_forward") else "forward")
				await get_tree().physics_frame
				top += 1
				var dh: float = pl.global_position.y - Game.terrain_height(pl.global_position.x, pl.global_position.z)
				if dh > 0.1 or not pl.grounded:
					hav += 1
					if dh > mx:
						mx = dh
					if yer.size() < 6 and hav % 15 == 1:
						yer.append([pl.global_position.round(), snappedf(dh, 0.01), pl.grounded, pl.is_on_floor()])
		print("VADI yuruyus %d: %d kare, havada %d, en çok %.2f m %s son %s" % [yi, top, hav, mx, yer, pl.global_position.round()])
		for q in ["move_forward", "forward"]:
			if InputMap.has_action(q):
				Input.action_release(q)
		pl.set_physics_process(false)
	print("VADI bitti")
	get_tree().quit()
