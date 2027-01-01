extends Node
## çoklu örnek düğümü kurmanın maliyeti nerede (mikro ölçüm)
func _ready() -> void:
	var kok := Node3D.new()
	add_child(kok)
	var m := BoxMesh.new()
	var buf := PackedFloat32Array()
	buf.resize(12 * 300)
	for i in 300:
		buf[i * 12] = 1; buf[i * 12 + 5] = 1; buf[i * 12 + 10] = 1; buf[i * 12 + 3] = i
	var N := 3000
	var t := Time.get_ticks_usec()
	var mms := []
	for i in N:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = m
		mms.append(mm)
	print("MAL mm.new+mesh ", (Time.get_ticks_usec() - t) / N, " us"); t = Time.get_ticks_usec()
	for mm in mms:
		mm.instance_count = 300
	print("MAL instance_count ", (Time.get_ticks_usec() - t) / N); t = Time.get_ticks_usec()
	for mm in mms:
		mm.buffer = buf
	print("MAL buffer ", (Time.get_ticks_usec() - t) / N); t = Time.get_ticks_usec()
	var ns := []
	for mm in mms:
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.cast_shadow = 0
		mi.visibility_range_end = 170.0
		mi.visibility_range_end_margin = 30.0
		ns.append(mi)
	print("MAL dugum ", (Time.get_ticks_usec() - t) / N); t = Time.get_ticks_usec()
	for mi in ns:
		kok.add_child(mi)
	print("MAL add_child ", (Time.get_ticks_usec() - t) / N); t = Time.get_ticks_usec()
	for mi in ns:
		mi.global_position = Vector3(1, 2, 3)
	print("MAL konum ", (Time.get_ticks_usec() - t) / N); t = Time.get_ticks_usec()
	print("MAL dinleyici ", get_tree().node_added.get_connections().size())
	for q in get_tree().node_added.get_connections():
		print("MAL  ", q["callable"])
	for ad in ["hicbiri", "_keep_node", "_thr_node_added"]:
		for q in get_tree().node_added.get_connections():
			if String(q["callable"].get_method()) == ad:
				get_tree().node_added.disconnect(q["callable"])
		for mi in ns:
			kok.remove_child(mi)
		t = Time.get_ticks_usec()
		for mi in ns:
			kok.add_child(mi)
		print("MAL add_child dinleyicisiz ", ad, " ", (Time.get_ticks_usec() - t) / N)
	var ns2 := []
	for i in N:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = m
		mm.instance_count = 300
		mm.buffer = buf
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		ns2.append(mi)
	t = Time.get_ticks_usec()
	for mi in ns2:
		kok.add_child(mi)
	print("MAL yeni dugum, dinleyici yok ", (Time.get_ticks_usec() - t) / N)
	t = Time.get_ticks_usec()
	for i in N:
		var bos := MultiMeshInstance3D.new()
		kok.add_child(bos)
	print("MAL bos dugum ", (Time.get_ticks_usec() - t) / N)
	# hangisi pahalı: örnek sayısı mı, düğüm başına sabit mi, sıradaki GPU işinin beklenmesi mi
	for sayi in [1, 30, 300]:
		var b2 := buf.slice(0, 12 * sayi)
		var l := []
		t = Time.get_ticks_usec()
		for i in N:
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = m
			mm.instance_count = sayi
			mm.buffer = b2
			l.append(mm)
		var t1 := Time.get_ticks_usec()
		RenderingServer.force_sync()
		var t2 := Time.get_ticks_usec()
		var l2 := []
		for mm in l:
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			l2.append(mi)
		var t3 := Time.get_ticks_usec()
		for mi in l2:
			kok.add_child(mi)
		var t4 := Time.get_ticks_usec()
		RenderingServer.force_sync()
		print("MAL sayi %d: kur %d, esitle %d, dugum %d, ekle %d, esitle %d" % [sayi, (t1 - t) / N, (t2 - t1) / N, (t3 - t2) / N, (t4 - t3) / N, (Time.get_ticks_usec() - t4) / N])
	# aynı çoklu örneği paylaşan düğümler
	var ort := MultiMesh.new()
	ort.transform_format = MultiMesh.TRANSFORM_3D
	ort.mesh = m
	ort.instance_count = 300
	ort.buffer = buf
	t = Time.get_ticks_usec()
	for i in N:
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = ort
		kok.add_child(mi)
	print("MAL ortak ornek ", (Time.get_ticks_usec() - t) / N)
	t = Time.get_ticks_usec()
	for i in N:
		var mi := MeshInstance3D.new()
		mi.mesh = m
		kok.add_child(mi)
	print("MAL duz mesh ", (Time.get_ticks_usec() - t) / N)
	t = Time.get_ticks_usec()
	for i in N:
		var mi := MeshInstance3D.new()
		mi.mesh = m
		mi.visibility_range_end = 100.0
		kok.add_child(mi)
	print("MAL duz mesh menzilli ", (Time.get_ticks_usec() - t) / N)
	get_tree().quit()
