extends Node
## Silah takma şartı yalnız güç: rütbesiz güçlü takar, yüksek rütbeli zayıf takamaz
var main: Node
func _w(t: float) -> void: await get_tree().create_timer(t, true, false, true).timeout
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("res://../_tmp/isik/%s.jpg" % ad, 0.88)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.start_creator(96)
	await main._start_new_game(true)
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(2.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	await _w(2.0)
	Hud.close_dialog()
	var G = LazyFx.g("Gear")
	var hepsi: Array = G.ITEMS.keys().filter(func(k): return String(G.ITEMS[k].get("slot", "")) == "sag")
	for hal in [[0, 1], [0, 15], [0, 30], [0, 90], [0, 120], [4, 1]]:
		var q := {"rank": hal[0], "level": hal[1], "gender": "m", "look": {"gender": "m"}}
		var ol: Array = hepsi.filter(func(k): return G.req_text(k, q) == "")
		print("SILAH rutbe %d guc %d: takilabilen %d / %d" % [hal[0], hal[1], ol.size(), hepsi.size()])
	var rk := hepsi.filter(func(k): return "rütbe" in (G.req_text(k, {"rank": 0, "level": 1, "gender": "m", "look": {"gender": "m"}}) + G.req_summary(k)))
	print("SILAH rutbe yazisi kalan ", rk, " ornek ", G.req_summary("katana"), " / ", G.req_summary("samehada"), " / kiyafet ", G.req_summary("set_anbu"))
	get_tree().quit()
