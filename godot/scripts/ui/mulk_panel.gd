extends RefCounted
## Dükkân defteri: satılıksa ilan (bedel, günlük kazanç, şart), seninse kasa / fiyat / eleman / son günlerin hesabı.
## Evdeki masadan bütün dükkânların listesi (liste()).


static func T(s: String) -> String:
	return LazyFx.g("Lang").t(s)


static func _ac(bas: String, w: float) -> Array:
	var M = LazyFx.g("Menus")
	var U = LazyFx.g("UI")
	Hud.close_dialog()
	Game.ui_open = true
	Game.mouse(false)
	var bg: Control = M._full(0.5)
	var cc := CenterContainer.new()
	cc.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.add_child(cc)
	var k: PanelContainer = U.panel()
	k.custom_minimum_size = Vector2(w, 0)
	cc.add_child(k)
	var v: VBoxContainer = U.vbox(12)
	k.add_child(v)
	v.add_child(U.header(bas, 26))
	M._close_button(bg, func(): Hud.close_dialog())
	return [bg, v]


static func ac(vid: String, tur: String) -> void:
	var K = LazyFx.g("Mulk")
	var U = LazyFx.g("UI")
	var k: String = K.anahtar(vid, tur)
	if K.hepsi().has(k):
		_sahip(k)
		return
	var a := _ac("%s — %s" % [T(String(K.TUR[tur]["ad"])), WorldPeople.vname(vid)], 760)
	var v: VBoxContainer = a[1]
	v.add_child(U.label(T("Devren satılık dükkân"), 19, U.GOLD, HORIZONTAL_ALIGNMENT_LEFT, true))
	var m: Label = U.label(T("Sahibi köyden ayrılıyor, dükkânını güvendiği birine bırakmak istiyor. Tezgâhtar kalır, kazanç senin olur."), 17, U.CREAM)
	m.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	m.custom_minimum_size = Vector2(690, 0)
	v.add_child(m)
	v.add_child(_satir("Bedel", "%d Ryō" % K.bedel(vid, tur)))
	v.add_child(_satir("Günlük kazanç", T("yaklaşık %d Ryō") % int(K.gelir({"vid": vid, "tur": tur}))))
	v.add_child(_satir("Cebindeki para", "%d Ryō" % int(Game.profile.get("ryo", 0))))
	var nd: String = K.neden_alinmaz(vid, tur)
	if nd != "":
		var n: Label = U.label(nd, 16, Color(1, 0.65, 0.5))
		n.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		n.custom_minimum_size = Vector2(690, 0)
		v.add_child(n)
	var h: HBoxContainer = U.hbox(14)
	v.add_child(h)
	h.add_child(U.button(T("Vazgeç"), func(): Hud.close_dialog(), 200))
	h.add_child(U.spacer())
	var b: Button = U.primary(T("Satın al"), func():
		if K.al(vid, tur):
			_sahip(k), 260)
	b.disabled = nd != ""
	h.add_child(b)


static func _satir(bas: String, deger: String, renk = null) -> Control:
	var U = LazyFx.g("UI")
	var h: HBoxContainer = U.hbox(10)
	var l: Label = U.label(T(bas), 16, U.MUTED)
	l.custom_minimum_size = Vector2(210, 0)
	h.add_child(l)
	var d: Label = U.label(deger, 18, renk if renk != null else U.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true)
	d.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(d)
	return h


static func _sahip(k: String) -> void:
	var K = LazyFx.g("Mulk")
	var U = LazyFx.g("UI")
	var M = LazyFx.g("Menus")
	var r: Dictionary = K.hepsi().get(k, {})
	if r.is_empty():
		return
	var burada: bool = Interiors.inst != null and Interiors.inst.inside == String(r["tur"]) and K._koy_of(Interiors.inst) == String(r["vid"])
	var a := _ac(K.ad(r), 860)
	var v: VBoxContainer = a[1]
	var kp: String = K.kapali(r)
	v.add_child(_satir("Durum", T(kp) if kp != "" else (T("Haraççılar dadanmış") if not (r["dert"] as Dictionary).is_empty() else T("Müşteri alıyor")), Color(1, 0.65, 0.5) if kp != "" or not (r["dert"] as Dictionary).is_empty() else Color(0.7, 0.95, 0.65)))
	v.add_child(_satir("Kasadaki para", "%d Ryō" % int(r["kasa"])))
	v.add_child(_satir("Bugüne dek kazandırdığı", "%d Ryō" % int(r["toplam"])))
	v.add_child(M._arrow_row("Fiyatlar", K.FIYAT.map(func(x): return T(x)), int(r["fiyat"]), func(i: int):
		r["fiyat"] = i
		Game.save_soon()))
	var fn: Label = U.label(T("Ucuz: az kazanır, köyde sevilirsin. Pahalı: yalnız ünlü ve itibarlı bir sahibin dükkânı bu fiyata dolar."), 14, U.MUTED)
	fn.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	fn.custom_minimum_size = Vector2(790, 0)
	v.add_child(fn)
	for rol in [["yon", "İşletmeci", "kazancı her gün sana yollar, dükkânı daha iyi işletir"], ["kor", "Koruma", "hırsızı ve haraççıyı kapıda karşılar"]]:
		v.add_child(_eleman(k, r, rol))
	v.add_child(U.label(T("Defter"), 15, U.GOLD, HORIZONTAL_ALIGNMENT_LEFT, true))
	var df: Array = (r["defter"] as Array).slice(0, 5)
	var bg := int(Aging.clock() / K.GUN)
	for e in df:
		var g: int = bg - int(e[0])
		var h: HBoxContainer = U.hbox(10)
		var z: Label = U.label(T("bugün") if g <= 0 else (T("dün") if g == 1 else T("%d gün önce") % g), 14, U.MUTED)
		z.custom_minimum_size = Vector2(120, 0)
		h.add_child(z)
		var m: Label = U.label(String(e[1]), 15, U.CREAM)
		m.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		m.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
		h.add_child(m)
		if int(e[2]) != 0:
			h.add_child(U.label("%+d Ryō" % int(e[2]), 15, Color(0.7, 0.95, 0.65) if int(e[2]) > 0 else Color(1, 0.6, 0.5), HORIZONTAL_ALIGNMENT_RIGHT, true))
		v.add_child(h)
	var alt: HBoxContainer = U.hbox(14)
	v.add_child(alt)
	alt.add_child(U.button(T("Dükkânı sat (%d Ryō)") % int(K.bedel(String(r["vid"]), String(r["tur"])) * 0.7), func():
		Hud.dialog(K.ad(r), T("Dükkânı satmak istediğine emin misin? Elemanların işsiz kalır."), [
			{"label": T("Sat"), "cb": func(): K.sat(k)},
			{"label": T("Vazgeç"), "cb": func(): _sahip(k)}]), 300))
	alt.add_child(U.spacer())
	var b: Button = U.primary(T("Kasayı al (%d Ryō)") % int(r["kasa"]) if burada else T("Kasa dükkânda alınır"), func():
		K.kasa_al(r)
		_sahip(k), 320)
	b.disabled = not burada or int(r["kasa"]) <= 0
	alt.add_child(b)


static func _eleman(k: String, r: Dictionary, rol: Array) -> Control:
	var K = LazyFx.g("Mulk")
	var U = LazyFx.g("UI")
	var F = LazyFx.g("Friends")
	var c: PanelContainer = U.card(Color(0, 0, 0, 0), 12, 10.0)
	var h: HBoxContainer = U.hbox(14)
	c.add_child(h)
	var fid := String(r.get(rol[0], ""))
	var f: Dictionary = F.all().get(fid, {})
	if not f.is_empty():
		h.add_child(LazyFx.g("FamilyTab")._portrait(F.look_of(f), 60))
	var y: VBoxContainer = U.vbox(1)
	y.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	y.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(y)
	y.add_child(U.label(T(String(rol[1])), 14, U.GOLD, HORIZONTAL_ALIGNMENT_LEFT, true))
	if f.is_empty():
		y.add_child(U.label(T(String(rol[2])), 15, U.MUTED))
	else:
		var nm: Label = U.label(String(f["name"]), 18, U.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true)
		nm.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
		y.add_child(nm)
		y.add_child(U.label(T("Güç %d") % K.guc(fid) + "  ·  " + T("günlük %d Ryō") % K.ucret(fid, String(rol[0])) + ("" if F.available(f) else "  ·  " + T("şu an çalışamıyor")), 14, U.MUTED))
		h.add_child(U.button(T("İşten çıkar"), func():
			K.cikar(k, String(rol[0]))
			F.add_bond(fid, -6)
			_sahip(k), 180))
	h.add_child(U.button(T("Eleman tut") if f.is_empty() else T("Değiştir"), func(): _aday(k, r, rol), 180))
	return c


static func _aday(k: String, r: Dictionary, rol: Array) -> void:
	var K = LazyFx.g("Mulk")
	var U = LazyFx.g("UI")
	var F = LazyFx.g("Friends")
	var l: Array = K.adaylar(String(r["vid"]), String(rol[0]))
	var a := _ac(T("%s arıyorsun") % T(String(rol[1])), 760)
	var v: VBoxContainer = a[1]
	if l.is_empty():
		v.add_child(U.label(T("Bu köyde şu an iş arayan yok. Tanıdıklarınla bağını 25'e çıkar ya da yarın yine bak."), 17, U.MUTED))
	var sv: VBoxContainer = LazyFx.g("Menus")._scroll(v, 700, minf(520.0, l.size() * 92.0 + 8.0))
	for o in l:
		var ad: Dictionary = o
		var c: PanelContainer = U.card(Color(0, 0, 0, 0), 12, 8.0)
		sv.add_child(c)
		var h: HBoxContainer = U.hbox(14)
		c.add_child(h)
		h.add_child(LazyFx.g("FamilyTab")._portrait(F.look_of(F.all()[ad["fid"]]) if ad.has("fid") else WorldPeople.look_of(WorldPeople.get_p(String(ad["wid"]))), 60))
		var y: VBoxContainer = U.vbox(1)
		y.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		y.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(y)
		var nm: Label = U.label(String(ad["ad"]), 18, U.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true)
		nm.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
		y.add_child(nm)
		y.add_child(U.label("%s  ·  %s  ·  %s" % [ad["not"], T("Güç %d") % int(ad["guc"]), T("günlük %d Ryō") % int(ad["ucret"])], 14, U.MUTED))
		h.add_child(U.primary(T("İşe al"), func():
			K.ise_al(k, String(rol[0]), ad)
			_sahip(k), 160))
	v.add_child(U.button(T("Geri"), func(): _sahip(k), 200, "arrow"))


## Evdeki masa: bütün dükkânların
static func liste() -> void:
	var K = LazyFx.g("Mulk")
	var U = LazyFx.g("UI")
	var a := _ac(T("Mülklerin"), 860)
	var v: VBoxContainer = a[1]
	if K.hepsi().is_empty():
		var m: Label = U.label(T("Henüz bir dükkânın yok. Köylerdeki çay evi, eczane, terzi, parşömenci, silahçı ve hanların kapı yanındaki ilan panosundan devralabilirsin."), 17, U.MUTED)
		m.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		m.custom_minimum_size = Vector2(790, 0)
		v.add_child(m)
		return
	var sv: VBoxContainer = LazyFx.g("Menus")._scroll(v, 800, minf(560.0, K.hepsi().size() * 84.0 + 8.0))
	for k in K.hepsi():
		var kk: String = k
		var r: Dictionary = K.hepsi()[k]
		var c: PanelContainer = U.card(Color(0, 0, 0, 0), 12, 10.0)
		sv.add_child(c)
		var h: HBoxContainer = U.hbox(14)
		c.add_child(h)
		var y: VBoxContainer = U.vbox(1)
		y.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(y)
		y.add_child(U.label(K.ad(r), 18, U.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true))
		var dr: String = K.kapali(r)
		y.add_child(U.label("%s  ·  %s" % [T("Kasa: %d Ryō") % int(r["kasa"]), T(dr) if dr != "" else (T("Haraççılar dadanmış") if not (r["dert"] as Dictionary).is_empty() else T("Müşteri alıyor"))], 14, U.MUTED))
		h.add_child(U.button(T("Defterini aç"), func(): _sahip(kk), 190))
		h.add_child(U.button(T("Haritada göster"), func():
			var q: Vector3 = K.kapi(r)
			if q != Vector3.INF:
				Game.profile["waypoint"] = [q.x, q.y, q.z, K.ad(r)]
				Game.profile["track"] = "waypoint"
				Hud.msg(T("Haritada işaretlendi: %s") % K.ad(r), Color(1, 0.88, 0.6), 4.0)
			Hud.close_dialog(), 210))
