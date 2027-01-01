extends RefCounted
## Tab > Klan: klan başı, nüfus, köyle ve öbür klanlarla ilişki, darbe durumu, klanın köy değiştirmesi (Discord 2026-12-14).
## Kendi kuralı yok: hepsi ClanPolitics / ClanFolk kayıtlarından gelir ve oraya yazar.
const HALF_YEAR := 225.0
const MOVE_AT := -20       # Kage'ye bağlılık bunun altındaysa klan göçe razı olur (KageOrders.absorb_candidates ile aynı)
static var _to := 0


static func T(s: String) -> String:
	return LazyFx.g("Lang").t(s)


static func CP():
	return LazyFx.g("ClanPolitics")


static func CF():
	return LazyFx.g("ClanFolk")


static func _ready_at(r: Dictionary, k: String) -> bool:
	return Aging.clock() >= float(r.get(k, 0.0))


static func _tie_word(v: int) -> String:
	return T("müttefik") if v >= 40 else (T("dostça") if v >= 15 else (T("mesafeli") if v >= -15 else T("düşman")))


static func build(main: Node, body: Control) -> void:
	var U = LazyFx.g("UI")
	var sc := ScrollContainer.new()
	sc.set_anchors_preset(Control.PRESET_FULL_RECT)
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	body.add_child(sc)
	var col = U.vbox(12)
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(col)
	var vid: String = Progress.home()
	var CL = LazyFx.g("ClanLead")
	var my: String = CL.mine()
	var cs: Array = CP().clans_of(vid)
	var mine: bool = my in cs and not Orgs.is_rogue()
	if CL.form and CL.found_why() == "":
		col.add_child(CL.form_card(main))
	if mine:
		if CL.is_head():
			col.add_child(CL.lead_card(main, vid, my))
		col.add_child(_own(main, vid, my))
	elif Orgs.is_rogue():
		col.add_child(U.label(T("Kaçaksın: klan işlerine karışamazsın. Eski köyünün klanları aşağıda."), 16, U.MUTED))
	else:
		col.add_child(U.label(T("Bu köyde bir klana bağlı değilsin. Köyün klanları aşağıda."), 16, U.MUTED))
	col.add_child(U.label(T("%s klanları") % WorldPeople.vname(vid), 20, U.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true))
	for c in cs:
		if not mine or c != my:
			col.add_child(_other(main, vid, my if mine else "", c))


static func _facts(vid: String, c: String) -> String:
	var h: Dictionary = CF().head(vid, c)
	return "%s   •   %s   •   %s" % [T("Klan başı: %s") % (String(Game.profile.get("name", "")) if LazyFx.g("ClanLead").leads(vid, c) else (CF().pname(h, c) if not h.is_empty() else T("yok"))), T("%d kişi, %d ninja") % [CP().pop(vid, c), CF().ninjas(vid, c).size() + CF().named(vid, c).size()], T("Klan gücü %d") % int(CP().power(vid, c))]


static func _own(main: Node, vid: String, c: String) -> Control:
	var U = LazyFx.g("UI")
	var r: Dictionary = CP().rec(vid, c)
	var rel := int(r["rel"])
	var again := func(): Menus.ninja_menu(main, "clan")
	var card = U.card(U.ACCENT)
	var v = U.vbox(9)
	card.add_child(v)
	v.add_child(U.label(T("%s klanı") % CP().cn(c), 26, U.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true))
	v.add_child(U.label(_facts(vid, c), 15, U.TEXT))
	v.add_child(U.label(T("Kage'ye bağlılık: %d (%s)") % [rel, CP().loyalty_word(rel)] + ("   •   " + T("konseyde koltuğu var") if r.get("seat", false) else "") + ("   •   " + T("ANBU gözetiminde") if r.get("watch", false) and (Kage.is_kage() or LazyFx.g("AnbuGizli").anbu()) else ""), 16, U.GOLD))
	var b = U.bar(Color(0.45, 0.8, 0.45) if rel >= 0 else Color(0.9, 0.35, 0.3), 460, 8)
	b.max_value = 200
	b.value = rel + 100
	v.add_child(b)
	if Kage.is_kage():
		v.add_child(U.label(T("Kage sensin: klan işlerini makamından ve klan başlarıyla konuşarak yürütürsün."), 14, U.MUTED))
		return card
	var acts = U.hbox(10)
	v.add_child(acts)
	acts.add_child(U.button(T("Köyle arayı düzelt (5.000 Ryō)"), func():
		_say(mend(vid, c))
		again.call(), 290))
	acts.add_child(U.button(T("Klanı Kage'ye karşı kışkırt"), func():
		_say(incite(vid, c))
		again.call(), 270))
	LazyFx.g("AnbuGizli").kart(main, v, vid, c)
	# darbe
	var plot := int(r.get("plot", 0))
	if plot == 1:
		var sd: Array = CP().sides(vid, c)
		v.add_child(U.label(T("Klan darbe hazırlığında. Darbeciler %d, Kage'nin yanındakiler %d güç.") % [int(sd[0]), int(sd[1])], 16, Color(1, 0.55, 0.45)))
		if not r.get("joined", false):
			v.add_child(_left(U.button(T("Darbeye katıl"), func():
				CP()._join(vid, c)
				again.call(), 260)))
		else:
			v.add_child(_left(U.button(T("Darbeyi bu gece başlat"), func():
				r["plot_at"] = Aging.clock()
				_say(T("Haber salındı: klan bu gece harekete geçiyor.")), 260)))
	else:
		v.add_child(U.label(T("Darbe: bağlılık %d'e inerse klan gizlice hazırlanmaya başlar.") % CP().PLOT_AT, 14, U.MUTED))
	# göç
	var tos := targets(vid, c)
	if rel > MOVE_AT:
		v.add_child(U.label(T("Göç: klan köyünden memnun; bağlılık %d'nin altına inmeden taşınmaz.") % MOVE_AT, 14, U.MUTED))
	elif int(Game.profile.get("rank", 0)) < 2:
		v.add_child(U.label(T("Göç: klan başı seni ancak jōnin olunca dinler."), 14, U.MUTED))
	elif not tos.is_empty():
		_to = clampi(_to, 0, tos.size() - 1)
		v.add_child(Menus._arrow_row("Göç", tos.map(func(x): return WorldPeople.vname(x)), _to, func(i): _to = i))
		v.add_child(_left(U.button(T("Klanı bu köye taşı"), func():
			var to: String = tos[_to]
			main.resume()
			Hud.dialog(T("Klan başı"), T("%s'e göçersek geri dönüşü yok: eski köyümüz bizi hain sayar. Klanınla gelirsen yeni köyün orası olur.") % WorldPeople.vname(to), [
				{"label": T("Göç edelim"), "cb": func(): migrate(vid, c, to)}, {"label": T("Vazgeç"), "cb": func(): pass}]), 260)))
	return card


static func _other(main: Node, vid: String, my: String, c: String) -> Control:
	var U = LazyFx.g("UI")
	var card = U.card(Color(1, 1, 1, 0.12))
	var h = U.hbox(16)
	card.add_child(h)
	var v = U.vbox(3)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(v)
	v.add_child(U.label(CP().cn(c), 18, U.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true))
	v.add_child(U.label(_facts(vid, c), 14, U.MUTED))
	v.add_child(U.label(T("Kage'ye karşı: %s") % CP().loyalty_word(int(CP().rec(vid, c)["rel"])), 14, U.TEXT))
	LazyFx.g("AnbuGizli").kart(main, v, vid, c)
	if my != "":
		var t: int = CP().tie(vid, my, c)
		v.add_child(U.label(T("Klanınla: %s (%d)") % [_tie_word(t), t], 14, U.GOOD if t >= 15 else (U.TEXT if t >= -15 else Color(1, 0.55, 0.45))))
		h.add_child(U.button(T("Hediye gönder (2.000 Ryō)"), func():
			_say(present(vid, my, c))
			Menus.ninja_menu(main, "clan"), 250))
	return card


static func _left(n: Control) -> Control:
	n.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	return n


static func _say(t: String) -> void:
	Hud.msg(t, Color(0.95, 0.88, 0.7), 4.0)


static func _pay(n: int) -> bool:
	if int(Game.profile.get("ryo", 0)) < n:
		return false
	Progress.add_ryo(-n)
	return true


static func mend(vid: String, c: String) -> String:
	var r: Dictionary = CP().rec(vid, c)
	if not _ready_at(r, "mend_at"):
		return T("Daha yeni arabuluculuk yaptın; biraz zaman geçsin.")
	if not _pay(5000):
		return T("Yeterli Ryō yok.")
	r["mend_at"] = Aging.clock() + HALF_YEAR
	CP().change(vid, c, 10)
	return T("Klanın köyle arası yumuşadı (+10 bağlılık).")


static func incite(vid: String, c: String) -> String:
	var r: Dictionary = CP().rec(vid, c)
	if not _ready_at(r, "incite_at"):
		return T("Klan son konuşmanı hâlâ tartışıyor; biraz bekle.")
	r["incite_at"] = Aging.clock() + 45.0
	CP().change(vid, c, -12)
	if randf() < (0.45 if r.get("watch", false) else 0.2):
		Missions._rep(vid, -25)
		return T("Klanın öfkelendi (−12 bağlılık) ama sözlerin Kage'nin kulağına gitti (itibar −25).")
	return T("Klanın öfkelendi (−12 bağlılık). Kimse duymadı.")


static func present(vid: String, a: String, b: String) -> String:
	var r: Dictionary = CP().rec(vid, b)
	if not _ready_at(r, "present_at"):
		return T("Bu klana yakın zamanda hediye gönderdin.")
	if not _pay(2000):
		return T("Yeterli Ryō yok.")
	r["present_at"] = Aging.clock() + HALF_YEAR
	CP().tie_add(vid, a, b, 12)
	return T("%s klanı hediyeni kabul etti (+12 dostluk).") % CP().cn(b)


static func targets(vid: String, c: String) -> Array:
	return Progress.HOME_VILLAGES.keys().filter(func(x): return x != vid and not LazyFx.g("VillageFall").down(x) and not CP().clans_of(x, true).has(c))


static func migrate(vid: String, c: String, to: String) -> void:
	CF().move_clan(c, vid, to)
	(CP().D().get(vid, {}) as Dictionary).erase(c)
	CP().rec(to, c)["rel"] = 25
	WorldRelations.change(to, vid, -15)
	Game.profile["village"] = to
	if not Game.profile.has("rep"):
		Game.profile["rep"] = {}
	Game.profile["rep"][to] = maxi(20, int(Game.profile["rep"].get(to, 0)))
	Missions._rep(vid, -60)
	LazyFx.g("Gear").apply_look(Game.profile)
	if Game.player:
		Game.player.rebuild_model()
	LazyFx.g("Journal").add(T("%s klanıyla %s'e göç ettik.") % [CP().cn(c), WorldPeople.vname(to)], "milestone")
	Hud.banner(T("KLAN GÖÇÜ"), T("%s klanı %s'e yerleşti. Artık bu köyün ninjasısın.") % [CP().cn(c), WorldPeople.vname(to)], Color(0.95, 0.8, 0.45))
	Game.save_soon()
