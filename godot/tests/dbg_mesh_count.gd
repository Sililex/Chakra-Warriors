extends Node
## Sahnedeki MeshInstance3D / AnimationPlayer sayısı: hangi kökte kaç tane (Konoha'da 933 bin parça nereden)
var main: Node


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _count(n: Node, depth: int, path: String, out: Dictionary) -> Array:
	var mi := 0
	var ap := 0
	if n is MeshInstance3D:
		mi += 1
	if n is AnimationPlayer:
		ap += 1
	for c in n.get_children():
		var r := _count(c, depth + 1, path + "/" + String(c.name), out)
		mi += r[0]
		ap += r[1]
	if depth <= 4 and mi > 2000:
		out[path] = [mi, ap]
	return [mi, ap]


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	main._start_new_game()
	while main.get("loading") != null:
		await _w(0.5)
	await _w(8.0)
	var out := {}
	var tot := _count(get_tree().root, 0, "", out)
	print("MC toplam mesh ", tot[0], " anim ", tot[1])
	var ks := out.keys()
	ks.sort_custom(func(a, b): return out[a][0] > out[b][0])
	for k in ks.slice(0, 40):
		print("MC ", out[k][0], " anim ", out[k][1], "  ", k)
	# Konoha altında yapı türüne göre (kb_nm) parça sayısı
	var by := {}
	for top in get_tree().root.find_children("*", "Node3D", true, false):
		if top.has_meta("kb_nm"):
			var nm := String(top.get_meta("kb_nm"))
			var c := top.find_children("*", "MeshInstance3D", true, false).size()
			if not by.has(nm):
				by[nm] = [0, 0]
			by[nm][0] += 1
			by[nm][1] += c
	var bk := by.keys()
	bk.sort_custom(func(a, b): return by[a][1] > by[b][1])
	for k in bk.slice(0, 30):
		print("MCK %s adet %d parça %d" % [k, by[k][0], by[k][1]])
	await _fps("konoha")
	# birleşen evlerin yakın görüntüsü (görünüş aynı mı)
	var cam := Camera3D.new()
	main.add_child(cam)
	cam.fov = 55
	var shot := 0
	for nm in ["konoha_home_a", "konoha_home_b", "konoha_home_c"]:
		for top in get_tree().root.find_children("*", "Node3D", true, false):
			if String(top.get_meta("kb_nm", "")) == nm:
				var t3 := top as Node3D
				var f := -t3.global_transform.basis.z
				cam.global_position = t3.global_position + Vector3(0, 7, 0) + t3.global_transform.basis.z * 16.0 + t3.global_transform.basis.x * 6.0
				cam.look_at(t3.global_position + Vector3(0, 4, 0))
				cam.current = true
				await _w(2.5)
				get_viewport().get_texture().get_image().save_png("../_tmp/mc_%s.png" % nm)
				shot += 1
				break
	cam.current = false
	var pc := get_viewport().get_camera_3d()
	if Game.player:
		var gcam = Game.player.get_node_or_null("CamPivot")
	cam.queue_free()
	await main.fast_travel("kumo")
	await _w(20.0)
	await _fps("kumo")
	var vp := get_viewport().get_texture().get_image()
	vp.save_png("../_tmp/mc_kumo.png")
	get_tree().quit()


func _fps(tag: String) -> void:
	await _w(3.0)
	var n := 0
	var worst := 0.0
	var t0 := Time.get_ticks_usec()
	var last := t0
	while Time.get_ticks_usec() - t0 < 10000000:
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		worst = maxf(worst, (now - last) / 1000.0)
		last = now
		n += 1
	print("MCF %s FPS %.1f en uzun kare %.0f ms | çizilen nesne %d" % [tag, n / 10.0, worst, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME)])
