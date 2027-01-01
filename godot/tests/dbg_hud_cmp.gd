extends Node
## Motorun kendi çizimi ile UIMesh'in aynı çizimi piksel piksel aynı mı (yamadan sonra godot/tests/ içine kopyalanıp koşulur)
const M = preload("res://scripts/ui/ui_mesh.gd")
var main: Node


func _scene(c: Control, mesh: bool) -> void:
	var o = M.new()
	var sq = PackedVector2Array([Vector2(20, 20), Vector2(60, 25), Vector2(55, 70), Vector2(15, 60)])
	var sqc = PackedColorArray([Color.RED, Color.GREEN, Color(0, 0, 1, 0.5), Color.WHITE])
	var loop = sq.duplicate()
	loop.append(sq[0])
	var open = PackedVector2Array([Vector2(90, 20), Vector2(130, 30), Vector2(100, 60), Vector2(140, 80)])
	if mesh:
		o.poly(sq, sqc)
		o.circle(Vector2(180, 50), 24.0, Color(1, 0.5, 0.2, 0.6))
		o.rect(Rect2(150, 90, 40.5, 12.25), Color(0.2, 0.9, 0.4, 0.7))
	else:
		c.draw_polygon(sq, sqc)
		c.draw_circle(Vector2(180, 50), 24.0, Color(1, 0.5, 0.2, 0.6))
		c.draw_rect(Rect2(150, 90, 40.5, 12.25), Color(0.2, 0.9, 0.4, 0.7))
	var y = 0.0
	for w in [0.8, 1.5, 3.0, 6.0]:
		for aa in [true, false]:
			var a = Vector2(20, 110 + y)
			if mesh:
				o.polyline(loop, Color(0, 0, 0, 0.6), w, aa)
				o.polyline(open, Color(1, 1, 0, 0.7), w, aa)
				o.arc(Vector2(180, 50), 30.0 + w * 2.0, 0.0, TAU, 40, Color(1, 1, 1, 0.5), w, aa)
				o.line(a, a + Vector2(100, 7), Color(1, 1, 1, 0.8), w, aa)
			else:
				c.draw_polyline(loop, Color(0, 0, 0, 0.6), w, aa)
				c.draw_polyline(open, Color(1, 1, 0, 0.7), w, aa)
				c.draw_arc(Vector2(180, 50), 30.0 + w * 2.0, 0.0, TAU, 40, Color(1, 1, 1, 0.5), w, aa)
				c.draw_line(a, a + Vector2(100, 7), Color(1, 1, 1, 0.8), w, aa)
			y += 13.0
	if mesh:
		o.draw(c)


func _ready() -> void:
	for sc in [0.72, 0.825, 1.0, 1.533]:
		var im: Array = []
		var calls: Array = []
		for mesh in [false, true]:
			var vp = SubViewport.new()
			vp.size = Vector2i(400, 400)
			vp.disable_3d = true
			vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			var bg = ColorRect.new()
			bg.color = Color(0.3, 0.35, 0.4)
			bg.size = Vector2(400, 400)
			vp.add_child(bg)
			var c = Control.new()
			c.scale = Vector2(sc, sc)
			c.draw.connect(_scene.bind(c, mesh))
			vp.add_child(c)
			add_child(vp)
			for k in 3:
				await RenderingServer.frame_post_draw
			im.append(vp.get_texture().get_image())
			calls.append(RenderingServer.viewport_get_render_info(vp.get_viewport_rid(), RenderingServer.VIEWPORT_RENDER_INFO_TYPE_CANVAS, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME))
			vp.queue_free()
		var da: PackedByteArray = im[0].get_data()
		var db: PackedByteArray = im[1].get_data()
		var mx = 0
		var n = 0
		for i in da.size():
			var d = absi(da[i] - db[i])
			mx = maxi(mx, d)
			n += 1 if d > 1 else 0
		print("HUDCMP ölçek=%s en büyük fark=%d/255, >1 olan=%d, çağrı %d -> %d" % [sc, mx, n, calls[0], calls[1]])
	print("HUDCMP bitti")
	get_tree().quit()
