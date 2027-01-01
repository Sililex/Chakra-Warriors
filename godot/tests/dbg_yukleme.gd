extends Node
## Yükleme ekranı: başta / ortada / sonda görüntü -> _tmp/yukleme/*.jpg
var main: Node

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	DirAccess.make_dir_recursive_absolute("D:/Naruto 3D Game/_tmp/yukleme")
	var kat := CanvasLayer.new()
	kat.layer = 120
	add_child(kat)
	var y := LoadingScreen.new()
	y.set_anchors_preset(Control.PRESET_FULL_RECT)
	kat.add_child(y)
	for o in [5.0, 50.0, 95.0]:
		var b = y.find_child("B", true, false)
		if b is ProgressBar:
			b.value = o
		await get_tree().create_timer(1.5).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("D:/Naruto 3D Game/_tmp/yukleme/y_%d.jpg" % int(o), 0.9)
		print("YUKLEME ", o, " cubuk=", b)
	print("YUKLEME BITTI")
	get_tree().quit()
