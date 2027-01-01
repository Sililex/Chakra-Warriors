extends CanvasLayer
## Ironman bitti: karakterin hayat dökümü (Istatistik.ozet), ana menünün üstünde açılır. Enter / Esc / düğme kapatır.
var _o := {}
var _not: Label


static func ac(o: Dictionary) -> Node:
	var s = load("res://scripts/ui/son_ekran.gd").new()
	s._o = o
	Game.get_tree().root.add_child(s)
	return s


func _ready() -> void:
	layer = 120
	process_mode = Node.PROCESS_MODE_ALWAYS
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var U = LazyFx.g("UI")
	var kok := Control.new()
	kok.set_anchors_preset(Control.PRESET_FULL_RECT)
	kok.theme = U.theme()
	add_child(kok)
	var ark := ColorRect.new()
	ark.color = Color(0.035, 0.045, 0.075)
	ark.set_anchors_preset(Control.PRESET_FULL_RECT)
	kok.add_child(ark)
	var g: TextureRect = U.girdap(900.0, Color(1, 0.6, 0.25, 0.05))
	g.set_anchors_and_offsets_preset(Control.PRESET_CENTER, Control.PRESET_MODE_KEEP_SIZE)
	kok.add_child(g)
	var pay := MarginContainer.new()
	pay.set_anchors_preset(Control.PRESET_FULL_RECT)
	for k in ["left", "right"]:
		pay.add_theme_constant_override("margin_" + k, 48)
	for k in ["top", "bottom"]:
		pay.add_theme_constant_override("margin_" + k, 26)
	kok.add_child(pay)
	var h: HBoxContainer = U.hbox(34)
	pay.add_child(h)
	# sol: karakterin kendisi
	var sol: VBoxContainer = U.vbox(4)
	sol.custom_minimum_size.x = 330
	h.add_child(sol)
	var on: Control = load("res://scripts/ui/menus.gd")._model_preview(_o["look"], Vector3(0, 1.0, -4.4), Vector3(0, 0.84, 0), 33.0, true, Vector2(330, 400))
	on.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sol.add_child(on)
	sol.add_child(_yaz(U.label(_o["ad"], 30, U.CREAM, HORIZONTAL_ALIGNMENT_CENTER, true)))
	if _o["lakap"] != "":
		sol.add_child(_yaz(U.label("«%s»" % _o["lakap"], 18, Color(1.0, 0.78, 0.4), HORIZONTAL_ALIGNMENT_CENTER)))
	var kim: Array = [_o["rutbe"], _o["koy"], _o["klan"]].filter(func(x): return x != "")
	sol.add_child(_yaz(U.label("  •  ".join(PackedStringArray(kim)), 16, U.MUTED, HORIZONTAL_ALIGNMENT_CENTER)))
	sol.add_child(_yaz(U.label("%s %d  •  %d %s" % [Lang.t("Güç"), _o["guc"], _o["yas"], Lang.t("yaşında")], 18, U.TEXT, HORIZONTAL_ALIGNMENT_CENTER, true)))
	# sağ: başlık, süre, dört bölüm, son anılar
	var sag: VBoxContainer = U.vbox(12)
	sag.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(sag)
	var ust: HBoxContainer = U.hbox(20)
	sag.add_child(ust)
	ust.add_child(U.baslik("BİR NİNJANIN HAYATI", 26))
	ust.add_child(U.spacer())
	var sv: VBoxContainer = U.vbox(0)
	ust.add_child(sv)
	sv.add_child(U.label("Hayatta kaldığın süre", 14, U.MUTED, HORIZONTAL_ALIGNMENT_RIGHT))
	sv.add_child(U.label(_o["sure"], 30, Color(1.0, 0.78, 0.4), HORIZONTAL_ALIGNMENT_RIGHT, true))
	sag.add_child(_yaz(U.label(_o["olum"], 21, Color(1.0, 0.5, 0.42))))
	var iz := GridContainer.new()
	iz.columns = 2
	iz.size_flags_vertical = Control.SIZE_EXPAND_FILL
	iz.add_theme_constant_override("h_separation", 14)
	iz.add_theme_constant_override("v_separation", 12)
	sag.add_child(iz)
	for b in _o["bolum"]:
		var kart: PanelContainer = U.card(U.ACCENT)
		kart.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		kart.size_flags_vertical = Control.SIZE_EXPAND_FILL
		var v: VBoxContainer = U.vbox(7)
		kart.add_child(v)
		v.add_child(U.label(b[0], 22, Color(1.0, 0.78, 0.4), HORIZONTAL_ALIGNMENT_LEFT, true))
		for s in b[1]:
			var sr: HBoxContainer = U.hbox(10)
			sr.add_child(U.label(s[0], 20, U.MUTED))
			var d: Label = U.label(s[1], 21, U.CREAM, HORIZONTAL_ALIGNMENT_RIGHT, true)
			d.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			d.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
			d.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
			sr.add_child(d)
			v.add_child(sr)
		iz.add_child(kart)
	if not (_o["anilar"] as Array).is_empty():
		var av: VBoxContainer = U.vbox(2)
		sag.add_child(av)
		av.add_child(U.label("SON ANILAR", 15, Color(1.0, 0.78, 0.4), HORIZONTAL_ALIGNMENT_LEFT, true))
		for a in _o["anilar"]:
			var al: Label = _yaz(U.label(a, 16, U.TEXT))
			al.autowrap_mode = TextServer.AUTOWRAP_OFF
			al.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
			av.add_child(al)
	var alt: HBoxContainer = U.hbox(14)
	sag.add_child(alt)
	_not = U.label("", 14, Color(0.6, 1, 0.6))
	_not.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_not.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	alt.add_child(_not)
	alt.add_child(U.button("Resmini kaydet", _resim, 200))
	alt.add_child(U.primary("Ana menü", _kapat, 200))
	kok.modulate.a = 0.0
	create_tween().tween_property(kok, "modulate:a", 1.0, 0.8)


func _yaz(l: Label) -> Label:
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	return l


## Arkadaşına göstermek isteyene: ekranın resmi Resimler klasörüne
func _resim() -> void:
	var ad := "Chakra Warriors %s.png" % Time.get_datetime_string_from_system().replace(":", "-").replace("T", " ")
	var yol := OS.get_system_dir(OS.SYSTEM_DIR_PICTURES).path_join(ad)
	var ok := get_viewport().get_texture().get_image().save_png(yol) == OK
	_not.text = Lang.t("Kaydedildi: %s") % yol if ok else Lang.t("Resim kaydedilemedi.")


func _kapat() -> void:
	queue_free()


func _input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_ESCAPE, KEY_ENTER, KEY_KP_ENTER]:
		get_viewport().set_input_as_handled()
		_kapat()
