extends Node
## Teşhis: (1) MODE=bake  VID önbelleğindeki uyanık grupların kutusu neden sıfır; (2) MODE=lock  ev setleri aynı anda iki iş parçacığından istenince
var main: Node
var _beat := 0
var _run := true
var _where := ""
var _wwhere := ""
var _th := Thread.new()


func _process(_dt: float) -> void:
	_beat = Time.get_ticks_msec()


func _watch() -> void:
	var said := 0
	while _run:
		OS.delay_msec(500)
		var d := Time.get_ticks_msec() - _beat
		if d > 6000 and d - said > 8000:
			said = d
			print("ID DONDU %.0f sn ana=%s arka=%s" % [d / 1000.0, _where, _wwhere])
		elif d < 1000:
			said = 0


func _ready() -> void:
	_beat = Time.get_ticks_msec()
	_th.start(_watch)
	await get_tree().process_frame
	if OS.get_environment("MODE") == "lock":
		await _lock()
	else:
		for vid in OS.get_environment("VIDS").split(","):
			await _bake(vid)
	print("ID SON")
	_run = false
	_th.wait_to_finish()
	get_tree().quit()


func _bake(vid: String) -> void:
	var fp: Array = VillageBake._find(vid)
	if fp.is_empty():
		print("ID %s: önbellek yok" % vid)
		return
	var box := {}
	var t := WorkerThreadPool.add_task(VillageBake._read_job.bind(fp[0], fp[1], box))
	while not WorkerThreadPool.is_task_completed(t):
		await get_tree().process_frame
	WorkerThreadPool.wait_for_task_completion(t)
	for pass_i in 2:
		var bad := 0
		for mm in box["mm"]:
			if mm.get_aabb().size.length() < 0.001:
				bad += 1
		print("ID %s gecis %d: uyanik ornek %d, sifir kutulu %d" % [vid, pass_i, (box["mm"] as Array).size(), bad])
		for i in 5:
			await get_tree().process_frame
	var aw := 0
	var sl := 0
	var z := 0
	var shown := 0
	var all: Array = []
	for p in box["parts"]:
		if p[0] is MultiMeshInstance3D:
			all.append(p[0])
		all.append_array(p[0].find_children("*", "MultiMeshInstance3D", true, false))
	for mi in all:
		var mm: MultiMesh = mi.multimesh
		if mm == null:
			continue
		if mm.instance_count == 0:
			sl += 1
			continue
		aw += 1
		if mm.get_aabb().size.length() < 0.001:
			z += 1
			if shown < 8:
				shown += 1
				print("ID   sifir: %s n=%d gor=%d mesh=%s mkutu=%s ozel=%s t0=%s menzil=%s fmt=%d" % [mi.name, mm.instance_count, mm.visible_instance_count,
					mm.mesh, mm.mesh.get_aabb() if mm.mesh else "-", mm.custom_aabb, mm.get_instance_transform(0), mi.visibility_range_end, mm.transform_format])
	print("ID %s toplam: uyanik %d, uyuyan %d, sifir kutulu %d" % [vid, aw, sl, z])
	VillageBake._drop(box["root"], box["parts"], 0)


func _lock() -> void:
	HouseKit._warmed = true
	for st in ["iwa", "suna", "snow", "kumo", "kiri", "ame", "kusa", "taki", "oto", "yu", "shimo", "tani", "nami"]:
		var p := "res://scripts/world/%s_b/houses.gd" % st
		_where = st + " bekliyor"
		var t := WorkerThreadPool.add_task(func():
			_wwhere = st + " load"
			var s = load(p)
			_wwhere = st + " ensure"
			s.ensure()
			_wwhere = st + " bitti")
		OS.delay_msec(int(OS.get_environment("GAP")) if OS.get_environment("GAP") != "" else 5)
		var t0 := Time.get_ticks_msec()
		_where = st + " load"
		var s2 = load(p)
		_where = st + " ensure"
		if OS.get_environment("PUMP") != "":
			var n := 0
			while not s2._mx.try_lock():
				if OS.get_environment("PUMP") == "rs":
					RenderingServer.force_sync()
				n += 1
				if n % 3000 == 0:
					print("ID pompa %s %d" % [st, n])
				OS.delay_msec(1)
			s2._mx.unlock()
		s2.ensure()
		_where = st + " bitti"
		print("ID kilit %s: ana %d ms, sablon %d" % [st, Time.get_ticks_msec() - t0, s2.templates.size()])
		while not WorkerThreadPool.is_task_completed(t):
			await get_tree().process_frame
		WorkerThreadPool.wait_for_task_completion(t)
		await get_tree().process_frame
