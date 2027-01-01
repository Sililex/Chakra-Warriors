extends Node
## Bellek + FPS: Konoha'da sabit noktalar ve hızlı uçuş; FPSTAG ile görüntü alır
var main
func st(tag: String, cam: Camera3D, sec: float, a: Vector3, b: Vector3) -> void:
	var ts: Array = []
	var t0 := Time.get_ticks_usec()
	var last := t0
	while Time.get_ticks_usec() - t0 < sec * 1e6:
		cam.global_position = a.lerp(b, (Time.get_ticks_usec() - t0) / (sec * 1e6))
		await get_tree().process_frame
		var n := Time.get_ticks_usec()
		ts.append((n - last) / 1000.0)
		last = n
	ts.sort()
	var s := 0.0
	for x in ts: s += x
	print("FPSV %-8s ort %.1f FPS | p99 %.1f ms | en uzun %.1f ms | bellek %.0f MB tampon %.0f" % [tag, 1000.0 * ts.size() / s, ts[int(ts.size() * 0.99)], ts[-1], RenderingServer.get_rendering_info(5) / 1048576.0, RenderingServer.get_rendering_info(4) / 1048576.0])
func _ready() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	Interiors.inst.exit()
	await get_tree().create_timer(8.0).timeout
	var k: Node3D = main.get_tree().root.find_child("Konoha", true, false)
	var v = Game.village("konoha")
	var c := Vector3(float(v["x"]), 0, -float(v["y"]))
	c.y = Game.ground_height(c.x, c.z)
	var cam := Camera3D.new()
	cam.far = 8000.0
	add_child(cam)
	cam.make_current()
	var tag := OS.get_environment("FPSTAG")
	var i := 0
	for o in [[Vector3(0, 6, 60), Vector3(0, 4, -60)], [Vector3(-260, 14, 200), Vector3(-160, 4, 100)], [Vector3(300, 70, 300), Vector3(0, 0, 0)]]:
		var a: Vector3 = c + o[0]
		a.y = Game.ground_height(a.x, a.z) + o[0].y
		cam.look_at_from_position(a, c + o[1])
		await get_tree().create_timer(1.5).timeout
		await st("nokta%d" % i, cam, 4.0, a, a)
		get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://../_tmp/vf_%s_%d.jpg" % [tag, i]), 0.92)
		i += 1
	var h := Vector3(0, 40, 0)
	for sp in [70.0, 300.0, 70.0, 300.0]:
		var a := c + Vector3(-500, 0, 100) + h
		var b := a + Vector3(1000, 0, 0)
		cam.look_at_from_position(a, b + Vector3(0, -60, 0))
		await get_tree().create_timer(1.0).timeout
		await st("ucus%d" % int(sp), cam, minf(1000.0 / sp, 8.0), a, a.lerp(b, minf(sp * 8.0 / 1000.0, 1.0)))
	var asleep := 0
	var tot := 0
	for n in k.find_children("*", "MultiMeshInstance3D", true, false):
		tot += 1
		if n.multimesh and n.multimesh.instance_count == 0: asleep += 1
	print("FPSV uyuyan %d / %d" % [asleep, tot])
	get_tree().quit()
