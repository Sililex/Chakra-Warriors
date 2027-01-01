extends Node
## Bellek gezisi: köy → uzak yerler → dönüş. Her durakta bellek ve düğüm sayısı. Q=kalite
var main: Node

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _yaz(ad: String) -> void:
	var M := 1048576.0
	var P := Performance
	var o := OS.get_memory_info()
	print("BL %s: statik %.0f, doku %.0f, tampon %.0f, video %.0f, nesne %d, kaynak %d, düğüm %d, sahipsiz %d, boş RAM %.0f" % [ad, P.get_monitor(P.MEMORY_STATIC) / M, P.get_monitor(P.RENDER_TEXTURE_MEM_USED) / M,
		P.get_monitor(P.RENDER_BUFFER_MEM_USED) / M, P.get_monitor(P.RENDER_VIDEO_MEM_USED) / M, int(P.get_monitor(P.OBJECT_COUNT)), int(P.get_monitor(P.OBJECT_RESOURCE_COUNT)),
		int(P.get_monitor(P.OBJECT_NODE_COUNT)), int(P.get_monitor(P.OBJECT_ORPHAN_NODE_COUNT)), float(o["available"]) / M])

## Bellekte duran dosya dokuları (yüklü kaynaklar)
func _dokum(ad: String) -> void:
	var f := FileAccess.open("D:/Naruto 3D Game/_tmp/bellek_%s_%s.txt" % [OS.get_environment("ET"), ad], FileAccess.WRITE)
	_tara("res://assets", f)
	f.close()

func _tara(kl: String, f: FileAccess) -> void:
	for x in DirAccess.get_directories_at(kl): _tara(kl + "/" + x, f)
	for x in DirAccess.get_files_at(kl):
		if x.ends_with(".import") and ResourceLoader.has_cached(kl + "/" + x.trim_suffix(".import")): f.store_line(kl + "/" + x.trim_suffix(".import"))

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	if OS.has_environment("Q"): Game.set_quality4(int(OS.get_environment("Q")))
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "kısa", "rank": 2}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(3.0)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "": await Interiors.inst.exit()
	await _w(8.0)
	_yaz("konoha")
	_dokum("konoha")
	var ev: Vector3 = Game.player.global_position
	var yer := {"mağara": WorldAkatsuki.cave_pos() + Vector3(600, 0, 600)}
	for v in ["suna", "kiri", "kumo", "iwa"]:
		var vv: Dictionary = Game.village(v)
		yer[v] = Game.from_map(Vector2(vv["x"], vv["y"])) if vv.has("x") else Vector3.ZERO
	for ad in yer:
		var h: Vector3 = yer[ad]
		if h == Vector3.ZERO: print("BL yer yok ", ad); continue
		Game.player.respawn(h + Vector3(0, 3, 0))
		await _w(14.0)
		Hud.close_dialog()
		_yaz(ad)
	_dokum("son")
	Game.player.respawn(ev)
	await _w(14.0)
	_yaz("konoha dönüş")
	print("BL BITTI")
	get_tree().quit()
