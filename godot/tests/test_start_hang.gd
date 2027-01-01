extends Node
## Yeni oyun başlangıcı kilitleniyor mu: START köyünde başlar, köy kurulana kadar bekler. Ayrı iş parçacığı ana döngünün nabzını yazar
## (ana döngü durursa SH DONDU satırı çıkar). Son satır: SH SONUC.
var main: Node
var _beat := 0
var _run := true
var _th := Thread.new()


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _process(_dt: float) -> void:
	_beat = Time.get_ticks_msec()


func _watch() -> void:
	var said := 0
	while _run:
		OS.delay_msec(500)
		var d := Time.get_ticks_msec() - _beat
		if d > 8000 and d - said > 8000:
			said = d
			print("SH DONDU %.0f sn" % (d / 1000.0))
		elif d < 1000:
			said = 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_beat = Time.get_ticks_msec()
	_th.start(_watch)
	await get_tree().process_frame
	var vid := OS.get_environment("START") if OS.get_environment("START") != "" else "iwa"
	main.creator_state = {"slot": 98, "name": "Test", "gender": "m", "clan": "none", "element": "doton", "village": vid, "hair_style": "diken",
		"hair": Color(0.3, 0.2, 0.12), "top": Color(0.15, 0.2, 0.33), "top2": Color(0.15, 0.15, 0.17), "pants": Color(0.15, 0.15, 0.17),
		"top_style": "ceket", "pants_style": "ninja", "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	print("SH basla ", vid)
	var t0 := Time.get_ticks_msec()
	main._start_new_game()
	var ok := false
	while Time.get_ticks_msec() - t0 < 100000:
		await _w(0.25)
		if Interiors.inst != null and Interiors.inst.inside != "" and not Interiors.inst.busy:
			ok = true
			break
	print("SH evde=%s %.1f sn" % [ok, (Time.get_ticks_msec() - t0) / 1000.0])
	var vs = Game.world.find_child("VillageStream", true, false)
	while vid != "konoha" and not (vs.built.has(vid) and vs.built[vid]["done"]) and Time.get_ticks_msec() - t0 < 200000:
		await _w(0.25)
	print("SH SONUC %s ev=%s koy=%s %.1f sn" % [vid, ok, vid == "konoha" or (vs.built.has(vid) and vs.built[vid]["done"]), (Time.get_ticks_msec() - t0) / 1000.0])
	_run = false
	_th.wait_to_finish()
	get_tree().quit()
