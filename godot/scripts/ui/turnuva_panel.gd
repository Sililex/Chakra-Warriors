extends RefCounted
## Turnuva panosu: bu turun maçları (yüzler, takım renkleri, kazananlar), ödül, bahis; maçına çık / izle / atla.
static var _bahis := 0


static func T(s: String) -> String:
	return LazyFx.g("Lang").t(s)


static func ac(K: Node) -> void:
	var M = LazyFx.g("Menus")
	var U = LazyFx.g("UI")
	var m: Dictionary = K.maclar[K.sira]
	var benim: bool = K._icinde(m, K.BEN)
	Hud.close_dialog()
	Game.ui_open = true
	Game.mouse(false)
	var bg: Control = M._full(0.55)
	var kok: PanelContainer = U.panel()
	kok.set_anchors_preset(Control.PRESET_FULL_RECT)
	kok.offset_left = 130
	kok.offset_right = -130
	kok.offset_top = 70
	kok.offset_bottom = -70
	bg.add_child(kok)
	var v: VBoxContainer = U.vbox(14)
	kok.add_child(v)
	v.add_child(U.header(T("Köy Turnuvası: %s") % WorldPeople.vname(K.vid), 26))
	var n: int = K.L.size()
	var tip: String = {"takim": T("ikişerli takımlar, kazanan takım tur atlar"), "dortlu": T("dört kişi tek başına, ayakta kalan iki kişi tur atlar"), "tek": T("teke tek")}[m["tip"]]
	v.add_child(U.label("%s   ·   %s%s" % [T(String(K.TUR.get(n, ""))), tip, "   ·   " + T("mühürlü tur: yalnız taijutsu") if m["kural"] == "muhurlu" else ""], 17, U.CREAM))
	var orta: HBoxContainer = U.hbox(16)
	orta.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(orta)
	for i in K.maclar.size():
		orta.add_child(_mac(K, K.maclar[i], i == K.sira))
	var alt: HBoxContainer = U.hbox(26)
	v.add_child(alt)
	var od: VBoxContainer = U.vbox(3)
	od.custom_minimum_size = Vector2(330, 0)
	alt.add_child(od)
	od.add_child(U.label(T("Birincinin ödülü"), 14, U.GOLD, HORIZONTAL_ALIGNMENT_LEFT, true))
	od.add_child(U.label(T(String(LazyFx.g("Gear").item(K.odul).get("name", "-"))) if K.odul != "" else "-", 19, U.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true))
	od.add_child(U.label(T("Bahis kazancın: %d Ryō") % K.kazanc, 14, U.MUTED))
	var bh: VBoxContainer = U.vbox(3)
	bh.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	alt.add_child(bh)
	if benim:
		var o: float = K.oran(m)
		var en: Array = K.BAHIS.filter(func(b): return b <= int(Game.profile["ryo"]))
		_bahis = clampi(_bahis, 0, en.size() - 1)
		var yz: Label = U.label("", 15, U.MUTED, HORIZONTAL_ALIGNMENT_CENTER)
		var yaz := func():
			yz.text = T("Kendine bahis yok") if en[_bahis] == 0 else T("Oran %.2f   ·   tur atlarsan %d Ryō alırsın") % [o, int(en[_bahis] * o)]
		bh.add_child(M._arrow_row("Kendine bahis", en.map(func(b): return "%d Ryō" % b), _bahis, func(i: int):
			_bahis = i
			yaz.call()))
		bh.add_child(yz)
		yaz.call()
	var dg: VBoxContainer = U.vbox(8)
	alt.add_child(dg)
	if benim:
		dg.add_child(U.primary(T("Maçına çık"), func():
			var en2: Array = K.BAHIS.filter(func(b): return b <= int(Game.profile["ryo"]))
			K.sec = {"is": "oyna", "bahis": en2[clampi(_bahis, 0, en2.size() - 1)]}, 260))
	else:
		dg.add_child(U.primary(T("Maçı izle"), func(): K.sec = {"is": "izle"}, 260))
		dg.add_child(U.button(T("Atla"), func(): K.sec = {"is": "atla"}, 260))
		if not K.BEN in K.L:
			dg.add_child(U.button(T("Arenadan ayrıl"), func(): K.sec = {"is": "cik"}, 260))
	M._close_button(bg, func(): Hud.close_dialog())


static func _mac(K: Node, m: Dictionary, simdi: bool) -> Control:
	var U = LazyFx.g("UI")
	var k: PanelContainer = U.card(U.GOLD if simdi else Color(0, 0, 0, 0), 12, 12.0)
	k.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	k.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var v: VBoxContainer = U.vbox(8)
	k.add_child(v)
	var bitti: bool = not (m["kazanan"] as Array).is_empty()
	var ts: Array = m["taraf"]
	var genis: bool = K.maclar.size() <= 2
	for i in ts.size():
		if i > 0 and m["tip"] != "dortlu":
			v.add_child(U.label("vs", 15, U.MUTED, HORIZONTAL_ALIGNMENT_CENTER))
		for id in ts[i]:
			var sid := String(id)
			var elen: bool = bitti and not sid in m["kazanan"]
			var h: HBoxContainer = U.hbox(10)
			v.add_child(h)
			var cz := ColorRect.new()   # takım rengi
			cz.color = Color(K.RENK[i], 0.35 if elen else 1.0)
			cz.custom_minimum_size = Vector2(5, 0)
			h.add_child(cz)
			var lk: Dictionary = Game.player._look_with_age() if sid == K.BEN else WorldPeople.look_of(WorldPeople.get_p(sid))
			h.add_child(LazyFx.g("FamilyTab")._portrait(lk, 104 if genis else 72, elen))
			var y: VBoxContainer = U.vbox(1)
			y.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			y.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			h.add_child(y)
			var a: Label = U.label(K.ad(sid), 18 if genis else 16, U.MUTED if elen else (U.GOLD if sid == K.BEN else U.CREAM), HORIZONTAL_ALIGNMENT_LEFT, true)
			a.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			y.add_child(a)
			var ek: String = T("Güç %d") % K.guc(sid)
			if sid != K.BEN:
				ek += "  ·  " + T(String(WorldPeople.RANK_NAMES[int(WorldPeople.get_p(sid).get("rank", 0))]))
				if WorldDay.friend_of(sid) != "":
					ek += "  ·  " + T("Dostun")
			y.add_child(U.label(T("Elendi") if elen else ek, 13, U.MUTED))
	return k
