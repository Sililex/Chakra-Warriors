extends Node
## Maske önizlemede görünüyor mu (liste 49): bütün yüz eşyaları × erkek / kadın; Tobi maskesi × bütün setler; görünüşü gizlenmiş yuva.
## TEST_ALANI=1. Çıktı "MS ...", görüntü _tmp/tokumu/maske_<m|f>.jpg (dükkândaki deneme penceresiyle aynı model)
var main: Node

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _bas_sayisi(m: Node) -> int:
	var n := 0
	for a in m.find_children("*", "BoneAttachment3D", true, false):
		if String(a.bone_name) == "Head":
			for q in a.find_children("*", "MeshInstance3D", true, false):
				if q.visible: n += 1
	return n

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.9, 0.75, 0.25)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	await _w(3.0)
	Hud.close_dialog()
	var G = LazyFx.g("Gear")
	var M = LazyFx.g("Menus")
	var pr: Dictionary = Game.profile
	pr["rank"] = 5
	G.ensure(pr)
	var kat := CanvasLayer.new()
	main.add_child(kat)
	var maskeler: Array = G.ITEMS.keys().filter(func(i): return String(G.item(i).get("slot", "")) == "yuz" and not G.item(i).get("removed", false))
	var setler: Array = G.ITEMS.keys().filter(func(i): return String(G.item(i).get("slot", "")) == "set" and not G.item(i).get("removed", false))
	if "SETS" in G: 
		for s in G.SETS: if not s in setler: setler.append(s)
	print("MS maske ", maskeler.size(), " set ", setler.size())
	for g in ["m", "f"]:
		pr["gender"] = g
		pr["look"]["gender"] = g
		G.apply_look(pr)
		var bos: Control = M._model_preview(G.try_on_look("yok_boyle_esya"), Vector3(0, 1.52, -1.5), Vector3(0, 1.5, 0), 26.0, false, Vector2(240, 240))
		kat.add_child(bos)
		var n0 := _bas_sayisi(bos.get_meta("model"))
		bos.queue_free()
		var W := Image.create(240 * 10, 240 * ceili(maskeler.size() / 10.0), false, Image.FORMAT_RGB8)
		var yok := []
		for i in maskeler.size():
			var pv: Control = M._model_preview(G.try_on_look(maskeler[i]), Vector3(0.45, 1.52, -1.45), Vector3(0, 1.5, 0), 26.0, false, Vector2(240, 240))
			kat.add_child(pv)
			var n1 := _bas_sayisi(pv.get_meta("model"))
			if n1 <= n0: yok.append("%s(%d<=%d)" % [G.item(maskeler[i])["name"], n1, n0])
			for k in 3: await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var im: Image = pv.get_child(0).get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			W.blit_rect(im, Rect2i(0, 0, 240, 240), Vector2i(240 * (i % 10), 240 * (i / 10)))
			pv.queue_free()
		W.save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/tokumu/maske_%s.jpg" % g), 0.88)
		print("MS %s boş baş %d, çizilmeyen maske: %s" % [g, n0, yok])
	# görünüşü gizli yuva
	pr["hide_look"] = {"yuz": true}
	var L: Dictionary = G.try_on_look("yuz_017")
	print("MS görünüş gizliyken denenen maske: ", L.get("face_style"))
	pr["hide_look"] = {}
	# Tobi maskesi × setler (yalnız görünüş verisi + örnek model)
	var kayip := []
	for s in setler:
		var p2: Dictionary = pr.duplicate(true)
		if G.grant(p2, s, "set") < 0: continue
		Game.profile = p2
		var L2: Dictionary = G.try_on_look("yuz_017")
		Game.profile = pr
		if L2.get("face_style") != "spiral_maske": kayip.append("%s=%s" % [s, L2.get("face_style")])
	print("MS maskeyi silen set %d: %s" % [kayip.size(), kayip.slice(0, 60)])
	print("MS BITTI")
	get_tree().quit()
