extends Node
## Oyun içi çeviri düzeltme: Almanca'da satır düzelt, ekranda değişsin, sıfırlayınca dönsün; başka dil etkilenmesin
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await _w(8.0)
	var L = LazyFx.g("Lang")
	var S = load("res://scripts/ui/ceviri/kayit.gd")
	var ana: String = S.ROOT + "/de.json"
	if FileAccess.file_exists(ana):
		print("SO de duzeltmesi zaten var, dokunulmadi")
		get_tree().quit()
		return
	var k := "Kendi dilini ekle"
	var kb := "Konuş: %s"
	L.apply("tr")
	print("SO tr pencere=%s" % L.duzelt_ac(get_tree().root))
	L.apply("de")
	var ilk: String = L.t(k)
	Game.settings["lang"] = "de"
	LazyFx.g("Menus")._set_tab = "general"
	LazyFx.g("Menus").settings(func(): pass)
	await _w(1.0)
	var w = L.duzelt_ac(LazyFx.g("Menus")._set_bg)
	await _w(0.5)
	w._query.text = ilk
	w._search()
	print("SO de ilk=%s arama=%d" % [ilk, w._hits.size()])
	w._load_selected(k)
	w._entry.text = "DENEME DUZELTME"
	w._changed()
	await _w(0.3)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("../_tmp/liste30/ceviri.jpg", 0.9)
	w._save_current()
	print("SO kayit=%s | ekranda=%s" % [w._status.text, L.t(k)])
	w._load_selected(kb)
	w._entry.text = "Rede jetzt"
	w._changed()
	print("SO isaret silinince kaydedilemez=%s" % w._save.disabled)
	w._entry.text = "Rede: %s"
	w._changed()
	w._save_current()
	print("SO kalip=%s" % L.t("Konuş: Hana"))
	L.apply("en")
	print("SO en=%s / %s" % [L.t(k), L.t("Konuş: Hana")])
	L.apply("de")
	print("SO de tekrar=%s" % L.t(k))
	w._apply_result(w.store.reset_all("de"), "x")
	print("SO sifirlaninca=%s" % L.t(k))
	w.queue_free()
	for e in ["", ".bak", ".tmp"]:
		if FileAccess.file_exists(ana + e): DirAccess.remove_absolute(ProjectSettings.globalize_path(ana + e))
	print("SO BITTI")
	get_tree().quit()
