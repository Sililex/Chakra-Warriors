extends RefCounted
## Jōnin dosyası ekranı (Tokumu): solda örgütün yaptıkları ve deliller, ortada beş şüpheli kartı, altta yapılacak iş.
## Kart: gerçek yüz + saç / klan / doğa / rütbe; deliller kartla karşılaştırılır. Şüpheli ◀ ▶ ile seçilir, elenen kartın üstü çizilir.
static var _sec := 0


static func T(s: String) -> String:
	return LazyFx.g("Lang").t(s)


static func TK():
	return LazyFx.g("Tokumu")


static func ac() -> void:
	var o: Dictionary = TK().dosyam()
	if o.is_empty():
		Hud.close_dialog()
		return
	var M = LazyFx.g("Menus")
	var U = LazyFx.g("UI")
	var d: Dictionary = o["dosya"]
	Game.ui_open = true
	Game.mouse(false)
	var bg: Control = M._full(0.6)
	var kok: PanelContainer = U.panel()
	kok.set_anchors_preset(Control.PRESET_FULL_RECT)
	kok.offset_left = 110
	kok.offset_right = -110
	kok.offset_top = 60
	kok.offset_bottom = -60
	bg.add_child(kok)
	var v: VBoxContainer = U.vbox(14)
	kok.add_child(v)
	v.add_child(U.header(T("Dosya: %s") % String(o["ad"]), 26))
	var kalan := maxi(0, int(TK().SURE) - (int(TK().bugun()) - int(d["gun"])))
	v.add_child(U.label(T("Dosya sende. Kalan süre: %d gün. Yanılma hakkın: %d.") % [kalan, int(d["hak"])], 16, U.MUTED))
	var orta: HBoxContainer = U.hbox(22)
	orta.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(orta)
	orta.add_child(_sol(o, d))
	var sag: VBoxContainer = U.vbox(14)
	sag.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	orta.add_child(sag)
	_sag(o, d, sag)
	M._close_button(bg, func(): Hud.close_dialog())


static func _yazi(tx: String, boy: int, col: Color, en: float) -> Label:
	var l: Label = LazyFx.g("UI").label(tx, boy, col)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size = Vector2(en, 0)
	return l


static func _sol(o: Dictionary, d: Dictionary) -> Control:
	var U = LazyFx.g("UI")
	var sc := ScrollContainer.new()
	sc.custom_minimum_size = Vector2(430, 0)
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var c: VBoxContainer = U.vbox(10)
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(c)
	c.add_child(U.label(T("Yaptıkları"), 18, U.GOLD, HORIZONTAL_ALIGNMENT_LEFT, true))
	for x in o["olay"]:
		var g := int(TK().bugun()) - int(x["gun"])
		c.add_child(_yazi((T("Bugün") if g <= 0 else T("%d gün önce") % g) + ": " + String(x["tx"]), 15, U.TEXT, 405))
	c.add_child(U.label(T("İzler"), 18, U.GOLD, HORIZONTAL_ALIGNMENT_LEFT, true))
	for s in d["delil"]:
		c.add_child(_yazi("•  " + String(TK().delil_yazi(String(s[0]), s[1])), 16, Color(0.8, 0.93, 1.0), 405))
	c.add_child(U.label(T("Sözler"), 18, U.GOLD, HORIZONTAL_ALIGNMENT_LEFT, true))
	if not TK()._g(o, "tanik"):
		c.add_child(_yazi(T("O gece sokakta olan iki kişi var, daha dinlemedin."), 15, U.MUTED, 405))
	else:
		var sira := [0, 1] if int(d["sira"]) == 0 else [1, 0]
		for i in sira:
			var s: Array = d["soz"][i]
			if not bool(s[3]) and TK()._g(o, "yalan"):
				c.add_child(_yazi(T("%s: yalan söylediğini kabul etti.") % String(s[4]), 15, U.MUTED, 405))
				continue
			c.add_child(_yazi("%s: «%s»" % [String(s[4]), String(TK().soz_yazi(String(s[0]), s[1]))], 16, Color(1.0, 0.9, 0.72), 405))
			if not TK()._g(o, "vurdu"):
				var ix: int = i
				var b: Button = U.button(T("Bu söz izlerle çelişiyor, yüzüne vur"), func(): TK().yuzune_vur(o, ix), 360)
				b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
				c.add_child(b)
	return sc


static func _sag(o: Dictionary, d: Dictionary, sag: VBoxContainer) -> void:
	var U = LazyFx.g("UI")
	var sup: Array = d["sup"]
	_sec = clampi(_sec, 0, sup.size() - 1)
	sag.add_child(U.label(T("O kapıya eli uzanan beş kişi"), 18, U.GOLD, HORIZONTAL_ALIGNMENT_LEFT, true))
	var h: HBoxContainer = U.hbox(12)
	sag.add_child(h)
	for i in sup.size():
		h.add_child(_kart(o, d, String(sup[i]), i == _sec))
	var bitti := String(d["son"]) != ""
	var adlar := sup.map(func(id): return String(WorldPeople.get_p(String(id)).get("name", "?")))
	if not bitti:
		sag.add_child(LazyFx.g("Menus")._arrow_row("Şüpheli", adlar, _sec, func(i: int):
			_sec = i
			ac.call_deferred()))
	else:
		sag.add_child(_yazi({"tutuk": T("Köstebek bulundu ve tutuklandı."), "cift": T("Köstebek artık senin yazdığını götürüyor. Yuvada nöbet az."), "kac": T("Köstebek köyden çıktı. Borcunu yuvanın yerini söyleyerek ödedi.")}[String(d["son"])], 17, Color(0.75, 0.95, 0.8), 620))
	var sid := String(sup[_sec])
	var mesgul: bool = not Missions.active().is_empty()
	var git := func(tur: String, kim := ""):
		if not Missions.active().is_empty():
			Hud.msg(T("Elindeki görevi bitir, sonra."), Color(1, 0.8, 0.5))
			return
		Hud.close_dialog()
		Missions.accept(TK().gorev(o, tur, kim))
	var r1: HBoxContainer = U.hbox(12)
	sag.add_child(r1)
	if not bitti:
		r1.add_child(U.button(T("Kartı geri al") if d["ele"].get(sid, false) else T("Bu kişiyi ele"), func():
			d["ele"][sid] = not bool(d["ele"].get(sid, false))
			ac.call_deferred(), 240))
		r1.add_child(U.primary(T("Bununla yüzleş"), func(): git.call("yuzles", sid), 260))
	sag.add_child(U.spacer(0, 4, false))
	sag.add_child(U.label(T("Yapılacaklar"), 18, U.GOLD, HORIZONTAL_ALIGNMENT_LEFT, true))
	var r2: HBoxContainer = U.hbox(12)
	sag.add_child(r2)
	if not TK()._g(o, "tanik"):
		r2.add_child(U.button(T("Tanıkları dinle"), func(): git.call("tanik"), 230))
	if not TK()._g(o, "defter"):
		r2.add_child(U.button(T("Nöbet defterini oku"), func():
			if LazyFx.g("VillageFall").vid_at(Game.player.global_position, 1.0) != String(o["vid"]):
				Hud.msg(T("Defter köyde, Kage binasında."), Color(1, 0.8, 0.5))
				return
			TK().defter(o)
			Sfx.play("pickup", Game.player.global_position, 0.5, 1.3)
			ac.call_deferred(), 260))
	if not TK()._g(o, "kurye"):
		r2.add_child(U.button(T("Gece kuryeyi izle"), func(): git.call("kurye"), 250))
	var y := int(d["yuva"])
	if y > 0:
		r2.add_child(U.primary(T("Yuvaya baskın"), func(): git.call("baskin"), 230))
	sag.add_child(_yazi([T("Yuvanın yeri bilinmiyor. Kuryeyi izle, yalancıyı konuştur ya da köstebeği bul."), T("Yuvanın yeri biliniyor ama örgüt tetikte: başları orada olmayabilir. Kuryeyi görünmeden izlersen emin olursun."),
		T("Yuvanın yeri biliniyor, başları içeride. Baskın gece yapılır.")][y], 15, U.MUTED, 620))
	if mesgul:
		sag.add_child(_yazi(T("Elinde bir görev var; bitince buradan devam edersin."), 15, Color(1, 0.8, 0.55), 620))


static func _kart(o: Dictionary, d: Dictionary, id: String, secili: bool) -> Control:
	var U = LazyFx.g("UI")
	var p: Dictionary = WorldPeople.get_p(id)
	var k: PanelContainer = U.card(U.GOLD if secili else Color(0, 0, 0, 0), 12, 12.0)
	k.custom_minimum_size = Vector2(150, 0)
	k.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var v: VBoxContainer = U.vbox(5)
	k.add_child(v)
	var ele: bool = d["ele"].get(id, false)
	var pr: Control = LazyFx.g("FamilyTab")._portrait(WorldPeople.look_of(p), 124, ele)
	pr.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(pr)
	if ele:
		var x := Control.new()
		x.set_anchors_preset(Control.PRESET_FULL_RECT)
		x.mouse_filter = Control.MOUSE_FILTER_IGNORE
		x.draw.connect(func():
			x.draw_line(Vector2(14, 14), x.size - Vector2(14, 14), Color(0.86, 0.16, 0.12, 0.9), 7.0, true)
			x.draw_line(Vector2(x.size.x - 14, 14), Vector2(14, x.size.y - 14), Color(0.86, 0.16, 0.12, 0.9), 7.0, true))
		pr.add_child(x)
	var ad: Label = U.label(String(p.get("name", "?")), 17, U.CREAM, HORIZONTAL_ALIGNMENT_CENTER, true)
	ad.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(ad)
	for t in TK().kart_yazi(p):
		var l: Label = U.label(String(t), 15, U.MUTED if ele else U.TEXT, HORIZONTAL_ALIGNMENT_CENTER)
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		v.add_child(l)
	if WorldDay.friend_of(id) != "":
		v.add_child(U.label(T("Dostun"), 14, Color(0.6, 0.95, 0.7), HORIZONTAL_ALIGNMENT_CENTER))
	if TK()._g(o, "defter"):
		var n: Label = U.label(String(TK().defter_yazi(o, id)), 13, Color(0.65, 0.95, 0.7) if TK().temiz(o, id) else Color(1, 0.75, 0.5), HORIZONTAL_ALIGNMENT_CENTER)
		n.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		v.add_child(n)
	return k
