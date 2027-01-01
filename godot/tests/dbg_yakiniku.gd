extends Node
## 2026-12-29 akşam oyuncu listesi: yılan ini çıkışı, dağılmış kargo, Kumo sızması, cesetten kalp, yakınların yeri, genin takımı, jutsu penceresi. Çıktı "L29 ..."
var main: Node
var pl

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _bak(ok: bool, ne: String) -> void:
	print("L29 %s %s" % ["TAMAM" if ok else "HATA ", ne])

func _process(_d: float) -> void:
	if pl != null and is_instance_valid(pl) and pl.hp > 0.0: pl.hp = pl.max_hp

func _foto(ad: String) -> void:
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1600, int(1600.0 * im.get_height() / im.get_width()))
	im.save_jpg("D:/Naruto 3D Game/_tmp/liste_1229b/t_%s.jpg" % ad, 0.88)

func _bekle(f: Callable, sn: float) -> bool:
	var t := 0.0
	while t < sn:
		if f.call(): return true
		await _w(0.2); t += 0.2
	return f.call()

func _git(p: Vector3) -> void:
	pl.respawn(Vector3(p.x, Game.ground_height(p.x, p.z) + 0.3, p.z))
	await _w(2.0)

func _ready() -> void:
	await get_tree().process_frame
	main._menu_sessiz(true)
	var kulak: AudioListener3D = main._menu_kulak
	_bak(kulak != null and kulak.is_current() and kulak.global_position.y > 5000.0, "menüde dünya sesi duyulmuyor")
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "kısa", "hair": Color(0.12, 0.1, 0.1), "top": Color(0.3, 0.3, 0.35), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await _w(3.0)
	while main.loading != null: await _w(0.3)
	pl = Game.player
	Game.profile["rank"] = 5
	var II = Interiors.inst
	await _bekle(func(): return not II.busy, 20.0)
	await _w(1.5)
	Hud.close_dialog()
	if II.inside != "":
		II.exit()
		await _bekle(func(): return II.inside == "" and not II.busy, 15.0)
	_bak(II.inside == "", "evden çıkıldı")
	await _w(1.0)
	_bak(not kulak.is_current(), "oyunda dinleyici yine karakterde")
	var bb: Array = Interact.items.filter(func(it): return String(it.get("room", "")) == "bbq" and String(it.get("vid", "konoha")) == "konoha")
	if not bb.is_empty():
		await _git(bb[0]["pos"])
		II.enter(bb[0])
		await _bekle(func(): return II.inside != "" and not II.busy, 15.0)
		await _w(4.0)
		Hud.root.visible = false
		var c2 := Camera3D.new()
		add_child(c2)
		var dm: Array = II.room.find_children("*", "GPUParticles3D", true, false)
		for n in II.npcs:
			if is_instance_valid(n) and n.get("role") == "customer":
				var en := Vector3.INF
				for q in dm:
					if q.global_position.distance_to(n.global_position) < en.distance_to(n.global_position) or en == Vector3.INF: en = q.global_position
				var hp: Vector3 = n._hips_w()
				var qr := []
				for zz in range(-8, 9):
					var pp: Vector3 = hp + (en - n.global_position) * Vector3(1, 0, 1) / 1.05 * (zz * 0.1)
					var pq := PhysicsRayQueryParameters3D.create(Vector3(pp.x, II.origin.y + 0.72, pp.z), Vector3(pp.x, II.origin.y + 0.02, pp.z), 1 | 16)
					var ph: Dictionary = get_viewport().world_3d.direct_space_state.intersect_ray(pq)
					qr.append("-" if ph.is_empty() else "%.2f/%d" % [ph["position"].y - II.origin.y, ph["collider"].collision_layer])
				print("L29 BILGI kalça ", (hp - II.origin).snapped(Vector3.ONE * 0.01), " yer ", (n.global_position - II.origin).snapped(Vector3.ONE * 0.01), " kayma ", n._seat_off.snapped(Vector3.ONE * 0.01), " y ", n._seat_y - II.origin.y, " masaya doğru yükseklik: ", " ".join(qr))
				var y: Vector3 = (en - n.global_position) * Vector3(1, 0, 1)
				var on: Vector3 = n.model.skel.global_transform.basis.z * Vector3(1, 0, 1)
				print("L29 BILGI müşteri masaya bakış %.2f (1 = tam masaya, -1 = sırtı dönük), uzaklık %.2f" % [on.normalized().dot(y.normalized()), y.length()])
		_bak(not dm.is_empty(), "ızgara dumanı sayısı %d" % dm.size())
		var fr = LazyFx.g("Friends")
		var ark: Node3D = fr.inst()._spawn_npc(String(fr.all().keys()[0]), pl.global_position, false)
		await _w(0.5)
		_bak(II.seat_pair(ark), "arkadaşla masaya oturuldu")
		for n in [pl, ark]:
			var en2: Vector3 = dm[0].global_position
			for q in dm:
				if q.global_position.distance_to(n.global_position) < en2.distance_to(n.global_position): en2 = q.global_position
			var y2: Vector3 = (en2 - n.global_position) * Vector3(1, 0, 1)
			var b2: float = (n.model.skel.global_transform.basis.z * Vector3(1, 0, 1)).normalized().dot(y2.normalized())
			_bak(b2 > 0.6, "%s masaya bakış %.2f" % ["oyuncu" if n == pl else "arkadaş", b2])
		if not dm.is_empty():
			var o: Vector3 = dm[0].global_position
			for q in [["izgara", Vector3(1.6, 0.5, 1.7)], ["izgara_u", Vector3(-1.2, 1.3, 3.2)]]:
				c2.global_position = o + q[1]
				c2.look_at(o + Vector3(0, 0.35, 0))
				c2.make_current()
				await _w(0.7)
				await _foto("h_" + q[0])
	print("L29 BITTI")
	get_tree().quit()


## Durağan görüntüde ardışık kareler arasındaki ortalama fark [ortalama, en büyük]
func _titre() -> Array:
	var on: Image = null
	var L := []
	for i in 40:
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.resize(96, 54, Image.INTERPOLATE_BILINEAR)
		im.convert(Image.FORMAT_RGB8)
		if on != null:
			var d := 0.0
			var A := on.get_data()
			var B := im.get_data()
			for k in range(0, A.size(), 3): d += absf(A[k] - B[k])
			L.append(d / (A.size() / 3.0) / 255.0)
		on = im
	var t := 0.0
	for x in L: t += x
	return [t / L.size(), L.max()]
