extends RefCounted
## Kendi örgütünün panosu (2026-11-30 kullanıcı: "Akatsuki panosu gibi bir arayüzü kendi kurduğumuz örgüte de ekle"). Örgüt masasında F.
## Akatsuki panosuyla aynı düzen: solda sekme rayı, büyük başlık + kırmızı fırça, portreli kartlar. İş mantığı PlayerOrg / Kidnap'te.
static var tab := "genel"
static var _kv := 0


static func L():
	return LazyFx.g("Lang")


static func PO():
	return LazyFx.g("PlayerOrg")


static func AP():
	return LazyFx.g("AkatsukiPanel")


static func open(t := "") -> void:
	if t != "":
		tab = t
	ExamUI._pause()
	var UI = LazyFx.g("UI")
	var bg = Menus._full(0.65)
	var root = HBoxContainer.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.offset_left = 30; root.offset_right = -30; root.offset_top = 24; root.offset_bottom = -24
	root.add_theme_constant_override("separation", 22)
	bg.add_child(root)
	var rail = UI.vbox(10)
	rail.custom_minimum_size = Vector2(100, 0)
	root.add_child(rail)
	var tabs: Array = []
	if PO().exists():
		tabs = [["genel", "info", "Genel Bakış"], ["uye", "person", "Üyeler"], ["ara", "scroll", "Üye Ara"], ["gorev", "flame", "Seferler"], ["forma", "cloak", "Forma"]]
	else:
		tabs = [["kur", "star", "Örgüt Kur"]]
		tab = "kur" if tab != "rehine" else tab
	if not (LazyFx.g("Kidnap").D()["held"] as Array).is_empty():
		tabs.append(["rehine", "lock", "Rehineler"])
	var names: Array = tabs.map(func(x): return x[0])
	if not tab in names:
		tab = String(names[0])
	for tt in tabs:
		rail.add_child(UI.icon_button(tt[1], L().t(tt[2]), func():
			tab = tt[0]
			Menus.clear()
			open(), 90, tab == tt[0]))
	var v = UI.vbox(14)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	root.add_child(v)
	match tab:
		"kur": _tab_kur(v)
		"uye": _tab_uye(v)
		"ara": _tab_ara(v)
		"gorev": _tab_gorev(v)
		"rehine": _tab_rehine(v)
		"forma": _tab_forma(v)
		_: _tab_genel(v)
	Menus._close_button(bg, func(): ExamUI._resume())


## İşlev sonucu diyalogla söyleniyordu; panoda kısa mesaj olarak (pano yenilenir)
static func _after(fn: Callable, back: String) -> void:
	Hud.last_dialog = ""
	fn.call()
	var res: String = Hud.last_dialog
	Hud.close_dialog()
	Menus.clear()
	open(back)
	if res != "":
		Hud.msg(res.replace("\n", " "), Color(0.95, 0.8, 0.5), 6.0)


static func _grid(v: Control, cols: int) -> GridContainer:
	var sc = ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(sc)
	var g = GridContainer.new()
	g.columns = cols
	g.add_theme_constant_override("h_separation", 16)
	g.add_theme_constant_override("v_separation", 16)
	sc.add_child(g)
	return g


static func _person_look(p: Dictionary) -> Dictionary:
	var lk: Dictionary = WorldPeople.arch_of(p).get("look", {})
	return PO().dress(lk) if p.get("porg", false) else lk


# ------------------------------------------------------------------ forma
static var _fs := -1
static var _fc := [0, 0]

static func _tab_forma(v: VBoxContainer) -> void:
	var UI = LazyFx.g("UI")
	var G = LazyFx.g("Gear")
	var sets: Array = PO().uniform_sets()
	var cols: Array = PO().UNI_COLORS
	var u: Dictionary = PO().uniform()
	if _fs < 0:   # ilk açılış: kayıtlı forma (yoksa ilk set)
		_fs = maxi(0, sets.find(String(u.get("set", ""))))
		for i in 2:
			var hx := String(u.get("c%d" % (i + 1), ""))
			_fc[i] = 0
			for k in cols.size():
				if cols[k][1] != null and hx != "" and (cols[k][1] as Color).to_html(false) == hx:
					_fc[i] = k
	AP()._title(v, "FORMA", "Örgütün tek kıyafeti: bütün üyeler bunu giyer, sen de giyebilirsin.")
	if sets.is_empty():   # yalnız sahip olduğun setler forma olabilir
		v.add_child(UI.label(L().t("Forma yapabileceğin bir kıyafetin yok. Önce bir kıyafet seti edin: forma olarak yalnız sahip olduğun setler seçilebilir."), 18, UI.MUTED))
		return
	_fs = clampi(_fs, 0, sets.size() - 1)
	var sid := String(sets[_fs])
	var pick := {"set": sid, "c1": PO()._hex(cols[_fc[0]][1]), "c2": PO()._hex(cols[_fc[1]][1])}
	var h = UI.hbox(30)
	v.add_child(h)
	var me: Dictionary = Game.player._look_with_age() if Game.player else (Game.profile.get("look", {}) as Dictionary).duplicate(true)
	me["own_hair"] = true
	h.add_child(AP()._portrait(PO().dress(me, pick), Vector2(380, 520)))
	var ms: Array = PO().members()
	if not ms.is_empty():
		h.add_child(AP()._portrait(PO().dress(WorldPeople.arch_of(ms[0]).get("look", {}), pick), Vector2(380, 520)))
	var cv = UI.vbox(16)
	h.add_child(cv)
	var rows := [["Kıyafet", L().t(String(G.item(sid).get("name", sid))), func(dd): _fs = (_fs + dd + sets.size()) % sets.size()],
		["Üst rengi", L().t(String(cols[_fc[0]][0])), func(dd): _fc[0] = (_fc[0] + dd + cols.size()) % cols.size()],
		["Alt rengi", L().t(String(cols[_fc[1]][0])), func(dd): _fc[1] = (_fc[1] + dd + cols.size()) % cols.size()]]
	for r in rows:
		cv.add_child(UI.label(L().t(String(r[0])), 16, UI.MUTED))
		var row = UI.hbox(8)
		cv.add_child(row)
		var step: Callable = r[2]
		row.add_child(UI.button("◀", func():
			step.call(-1)
			Menus.clear()
			open("forma"), 48))
		var lb = UI.label(String(r[1]), 20, UI.CREAM, HORIZONTAL_ALIGNMENT_CENTER, true)
		lb.custom_minimum_size = Vector2(320, 0)
		row.add_child(lb)
		row.add_child(UI.button("▶", func():
			step.call(1)
			Menus.clear()
			open("forma"), 48))
	cv.add_child(UI.label(L().t("%d / %d") % [_fs + 1, sets.size()], 14, UI.MUTED))
	var same: bool = String(u.get("set", "")) == sid and String(u.get("c1", "")) == String(pick["c1"]) and String(u.get("c2", "")) == String(pick["c2"])
	if not same:
		cv.add_child(UI.primary(L().t("Örgütün forması bu olsun"), func():
			PO().set_uniform(sid, cols[_fc[0]][1], cols[_fc[1]][1])
			Menus.clear()
			open("forma"), 320, "cloak"))
	else:
		cv.add_child(UI.label(L().t("Örgütün şu anki forması."), 16, Color(0.6, 0.85, 0.55)))
		cv.add_child(UI.primary(L().t("Ben de giyeyim"), func():
			PO().wear_uniform()
			Menus.clear()
			open("forma"), 320, "cloak"))


## Akatsuki örgüt masasından kurulmaz: boş mağarada Gedō Mazō çağrılır (Rinnegan + 2.000 chakra); yeri işaretlenir
static func _aka_hint() -> void:
	var c: Vector3 = AkatsukiCave.gate_pos()
	Game.profile["waypoint"] = [c.x, c.y, c.z, L().t("Gedō Mazō'nun mağarası")]
	Game.profile["track"] = "waypoint"
	Hud.dialog(L().t("Akatsuki"), L().t("Kızıl bulutlar bir masada kurulmaz. Nehir Ülkesi'ndeki boş mağaranın derinliğinde Gedō Mazō uyuyor: onu Rinnegan'la ve en az %d chakrayla çağıran Akatsuki'nin lideri olur. Mağaranın yeri haritada işaretlendi.") % int(WorldAkatsuki.SUMMON_CHAKRA), [])


# ------------------------------------------------------------------ kur
static var _ad := ""
static var _rk := 0
const RENK := {"kan": "Kan kırmızısı", "gece": "Gece mavisi", "orman": "Orman yeşili", "altin": "Altın sarısı", "mor": "Gece moru"}


static func _tab_kur(v: VBoxContainer) -> void:
	var UI = LazyFx.g("UI")
	AP()._title(v, "ÖRGÜT KUR", "Amacı ne olacak? Kimleri arayacağın, örgütün dünyada ne yapacağı buna bağlı.")
	var ust = UI.hbox(18)
	v.add_child(ust)
	var le := LineEdit.new()
	le.placeholder_text = L().t("Örgütünün adı (boş bırakırsan amacın adı)")
	le.text = _ad
	le.max_length = 24
	le.custom_minimum_size = Vector2(420, 44)
	le.text_changed.connect(func(s): _ad = s)
	ust.add_child(le)
	var rk: Array = RENK.keys()
	_ok_satir(ust, "Sancak rengi", L().t(String(RENK[rk[_rk % rk.size()]])), func(dd): _rk = posmod(_rk + dd, rk.size()), "kur", 160)
	var g := _grid(v, 2)
	if Orgs.is_rogue() and not WorldAkatsuki.exists() and int(Game.profile.get("level", 1)) >= int(WorldAkatsuki.FOUND_LV * 0.7):
		var c = UI.card(Color(0.6, 0.12, 0.12))
		c.custom_minimum_size = Vector2(560, 0)
		var cv = UI.vbox(6)
		c.add_child(cv)
		cv.add_child(UI.label("Akatsuki", 24, UI.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true))
		cv.add_child(UI.label(L().t("Kanon örgüt: kaçakları yüzüklerle toplar, önce para, sonra kuyruklu canavarlar."), 14, UI.MUTED))
		cv.add_child(UI.primary(L().t("Akatsuki'yi kur (kızıl bulutlar)"), func():
			Menus.clear()
			ExamUI._resume()
			_aka_hint(), 320, "flame"))
		g.add_child(c)
	for gk in PO().GOALS:
		var gd: Dictionary = PO().GOALS[gk]
		var k2: String = gk
		var c = UI.card(UI.LINE)
		c.custom_minimum_size = Vector2(560, 0)
		var cv = UI.vbox(6)
		c.add_child(cv)
		cv.add_child(UI.label(String(gd["name"]), 24, UI.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true))
		var ac = UI.label(L().t(String(gd["desc"])), 14, UI.MUTED)   # uzun açıklama alta geçer (sağ sütun ekrandan taşıyordu)
		ac.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		ac.custom_minimum_size = Vector2(530, 0)
		cv.add_child(ac)
		if int(gd["min"]) > 0:
			cv.add_child(UI.label(L().t("Adaylar: Güç %d+") % int(gd["min"]), 13, Color(0.95, 0.85, 0.65)))
		if k2 == "kakumei":
			var vs: Array = LazyFx.g("WorldRelations").GREAT.filter(func(x): return Orgs.is_rogue() or x != Progress.home())
			var row = UI.hbox(8)
			cv.add_child(row)
			var lbl = UI.label(WorldPeople.vname(String(vs[_kv % vs.size()])), 16, UI.ACCENT, HORIZONTAL_ALIGNMENT_CENTER, true)
			lbl.custom_minimum_size = Vector2(200, 0)
			row.add_child(UI.label(L().t("Hedef köy:"), 15, UI.TEXT))
			row.add_child(UI.button("◀", func():
				_kv = (_kv - 1 + vs.size()) % vs.size()
				lbl.text = WorldPeople.vname(String(vs[_kv])), 48))
			row.add_child(lbl)
			row.add_child(UI.button("▶", func():
				_kv = (_kv + 1) % vs.size()
				lbl.text = WorldPeople.vname(String(vs[_kv])), 48))
			cv.add_child(UI.primary(L().t("Kur"), func():
				PO()._create("kakumei", String(vs[_kv % vs.size()]), _ad, String(rk[_rk % rk.size()]))
				Hud.close_dialog()
				Menus.clear()
				open("genel"), 200, "star"))
		else:
			cv.add_child(UI.primary(L().t("Kur"), func():
				PO()._create(k2, "", _ad, String(rk[_rk % rk.size()]))
				Hud.close_dialog()
				Menus.clear()
				open("genel"), 200, "star"))
		g.add_child(c)


# ------------------------------------------------------------------ genel
static func OS_():
	return LazyFx.g("OrgSefer")


static func OH():
	return LazyFx.g("OrgHayat")


static func _yenile(t: String) -> void:
	Menus.clear()
	open(t)


## ◀ yazı ▶ satırı: sec(-1 / +1) çağrılır, pano yenilenir
static func _ok_satir(v: Control, baslik: String, yazi: String, sec: Callable, sekme: String, en := 300) -> void:
	var UI = LazyFx.g("UI")
	var row = UI.hbox(8)
	v.add_child(row)
	if baslik != "":
		var b = UI.label(L().t(baslik), 15, UI.MUTED)
		b.custom_minimum_size = Vector2(120, 0)
		row.add_child(b)
	row.add_child(UI.button("◀", func():
		sec.call(-1)
		_yenile(sekme), 44))
	var lb = UI.label(yazi, 17, UI.CREAM, HORIZONTAL_ALIGNMENT_CENTER, true)
	lb.custom_minimum_size = Vector2(en, 0)
	row.add_child(lb)
	row.add_child(UI.button("▶", func():
		sec.call(1)
		_yenile(sekme), 44))


static var _yp := 0

static func _tab_genel(v: VBoxContainer) -> void:
	var UI = LazyFx.g("UI")
	var d: Dictionary = PO().D()
	var gd: Dictionary = PO().GOALS[String(d["goal"])]
	AP()._title(v, String(d["name"]).to_upper(), L().t(String(gd["desc"])))
	var g := _grid(v, 2)
	var kutu := func() -> VBoxContainer:
		var c = UI.card(UI.LINE)
		c.custom_minimum_size = Vector2(600, 0)
		var cv = UI.vbox(8)
		c.add_child(cv)
		g.add_child(c)
		return cv
	# durum: ün, üyeler, tehdit
	var b: VBoxContainer = kutu.call()
	var r: int = OS_().rutbe()
	b.add_child(UI.label(L().t("Ün: %d    Gelen işler: %s-rank'a kadar") % [OS_().un(), OS_().RK[r]], 20, UI.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true))
	if r + 1 < OS_().UN_ESIK.size():
		var bar = UI.bar(Color(0.85, 0.55, 0.2), 560, 12)
		bar.max_value = int(OS_().UN_ESIK[r + 1])
		bar.value = OS_().un()
		b.add_child(bar)
	b.add_child(UI.label(L().t("Üye: %d / %d    Toplam güç: %d") % [PO().members().size(), PO().MAX, PO().power()], 16, UI.TEXT))
	var sk: Dictionary = OH().sagkol()
	b.add_child(UI.label(L().t("Sağ kolun: %s") % String(sk["name"]) if not sk.is_empty() else L().t("Sağ kolun yok: sığınakta bir üyeyle konuşup seç."), 16, UI.TEXT if not sk.is_empty() else UI.MUTED))
	if String(d["goal"]) == "kakumei" and String(d.get("target", "")) != "":
		b.add_child(UI.label(L().t("Hedef: %s    Halkın desteği: %d / 100") % [WorldPeople.vname(String(d["target"])), int(d.get("destek", 0))], 16, UI.ACCENT))
	if d.has("baskin"):
		var bs: Dictionary = d["baskin"]
		b.add_child(UI.label(L().t("BASKIN YOLDA: %s, yaklaşık %d dakika.") % [String(bs["ad"]) if bs.has("ad") else WorldPeople.vname(String(bs["vid"])), maxi(1, int((float(bs["t"]) - Aging.clock()) / 60.0))], 17, Color(0.95, 0.4, 0.3), HORIZONTAL_ALIGNMENT_LEFT, true))
	if d.has("karar"):
		b.add_child(UI.primary(L().t("Toplantıya çağır: kararını bekliyorlar"), func():
			Menus.clear()
			ExamUI._resume()
			OH().toplanti(), 420, "person"))
	# kasa
	var k: VBoxContainer = kutu.call()
	var funds := int(d.get("funds", 0))
	k.add_child(UI.icon_label("coin", L().t("KASA"), 17, Color(0.95, 0.85, 0.65)))
	k.add_child(UI.label("%s Ryō" % AP()._num(funds), 34, UI.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true))
	k.add_child(UI.label(L().t("Günlük ücret: %d Ryō (5 dakikada bir). Ödenmezse üyeler küser.") % OH().ucret(), 14, UI.MUTED if funds >= OH().ucret() else Color(0.95, 0.6, 0.45)))
	_ok_satir(k, "Ganimet", L().t(String(OH().PAY[OH().pay_i()][0])), func(dd): d["pay"] = posmod(OH().pay_i() + dd, OH().PAY.size()), "genel")
	var ks = UI.hbox(10)
	k.add_child(ks)
	if funds > 0:
		ks.add_child(UI.button(L().t("Kasadan al (%s Ryō)") % AP()._num(funds), func():
			Progress.add_ryo(funds)
			d["funds"] = 0
			_yenile("genel"), 260))
	if int(Game.profile.get("ryo", 0)) >= 1000:
		ks.add_child(UI.button(L().t("Kasaya koy (1000 Ryō)"), func():
			Progress.add_ryo(-1000)
			d["funds"] = int(d.get("funds", 0)) + 1000
			_yenile("genel"), 260))
	# sığınak
	var hb: VBoxContainer = kutu.call()
	hb.add_child(UI.label(L().t("SIĞINAK"), 17, Color(0.95, 0.85, 0.65)))
	var var_: Array = (d.get("yapi", []) as Array).map(func(x): return L().t(String(OH().YAPI[x][0])))
	hb.add_child(UI.label(L().t("Kurulu: %s") % (", ".join(PackedStringArray(var_)) if not var_.is_empty() else "—"), 15, UI.TEXT))
	var kal: Array = OH().YAPI.keys().filter(func(x): return not OH().yapi(String(x)))
	if not kal.is_empty():
		_yp = posmod(_yp, kal.size())
		var ya: Array = OH().YAPI[kal[_yp]]
		_ok_satir(hb, "Yeni yapı", L().t(String(ya[0])), func(dd): _yp += dd, "genel")
		hb.add_child(UI.label(L().t(String(ya[2])), 14, UI.MUTED))
		hb.add_child(UI.primary(L().t("Kur (%d Ryō)") % int(ya[1]), func():
			var s: String = OH().yapi_kur(String(kal[_yp]))
			_yenile("genel")
			Hud.msg(s, Color(0.95, 0.8, 0.5), 6.0), 260, "star"))
	if d.get("build", false):
		hb.add_child(UI.label(L().t("Yer seçiliyor: köylerin dışında istediğin yere git, [F] ile kur."), 14, UI.MUTED))
		hb.add_child(UI.button(L().t("Kurmaktan vazgeç"), func():
			PO().build_cancel()
			_yenile("genel"), 260))
	else:
		hb.add_child(UI.button(L().t("Sığınağı taşı (%d Ryō)") % PO().BUILD_COST, func():
			PO().build_start()
			Menus.clear(), 260))
	# haberler
	var hv: VBoxContainer = kutu.call()
	hv.add_child(UI.label(L().t("GELEN HABERLER"), 17, Color(0.95, 0.85, 0.65)))
	var hl: Array = d.get("haber", [])
	if hl.is_empty():
		hv.add_child(UI.label(L().t("Haber yok. Bir üyeyi Ulak yap ya da köylere ajan yolla."), 14, UI.MUTED))
	for x in hl:
		var xx: Dictionary = x
		hv.add_child(UI.label(OH().haber_yazi(xx), 15, UI.TEXT))
		var hr = UI.hbox(8)
		hv.add_child(hr)
		hr.add_child(UI.button(L().t("Köyü uyar") if String(xx["tur"]) == "savas" else L().t("Haritada işaretle"), func():
			OH().haber_kullan(xx)
			_yenile("genel"), 200))
		hr.add_child(UI.button(L().t("Sat (%d Ryō)") % int(xx["deger"]), func():
			OH().haber_sat(xx)
			_yenile("genel"), 180))
	v.add_child(UI.button(L().t("Örgütü dağıt"), func():
		Hud.dialog(String(d["name"]), L().t("Örgütü dağıtırsan üyeler kendi yoluna gider. Emin misin?"), [
			{"label": L().t("Dağıt"), "cb": func():
				PO().dissolve()
				Menus.clear()
				open("kur")}, {"label": L().t("Vazgeç"), "cb": func(): pass}]), 220))


# ------------------------------------------------------------------ üyeler
static func _tab_uye(v: VBoxContainer) -> void:
	var UI = LazyFx.g("UI")
	AP()._title(v, "ÜYELER")
	var ms: Array = PO().members()
	if ms.is_empty():
		v.add_child(UI.label(L().t("Henüz üye yok. \"Üye Ara\" sekmesinden ulak gönder."), 16, UI.MUTED))
		return
	var g := _grid(v, 2)
	for p in ms:
		var pid := String(p["id"])
		var c = UI.card(UI.LINE)
		c.custom_minimum_size = Vector2(560, 0)
		var h = UI.hbox(16)
		c.add_child(h)
		h.add_child(AP()._portrait(_person_look(p), Vector2(150, 185)))
		var cv = UI.vbox(8)
		h.add_child(cv)
		cv.add_child(UI.label(String(p["name"]), 22, UI.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true))
		cv.add_child(UI.label(L().t("Güç %d") % int(p["level"]), 17, Color(0.95, 0.35, 0.3), HORIZONTAL_ALIGNMENT_LEFT, true))
		cv.add_child(UI.label(L().t("Kökeni: %s") % WorldPeople.vname(String(p["village"])), 15, Color(0.95, 0.85, 0.65)))
		var bg: int = OS_().bag(p)
		var hl: String = L().t("yaralı, ranzada") if WorldDay.hurt(p) else (L().t("dışarıda") if pid in OS_()._mesgul_ids() else L().t("sığınakta"))
		cv.add_child(UI.label(L().t("Bağlılık %d / 100    Şu an: %s") % [bg, hl], 15, Color(0.6, 0.9, 0.6) if bg >= 50 else (Color(0.95, 0.85, 0.5) if bg >= 25 else Color(0.95, 0.4, 0.35))))
		var gl: Array = OH().GOREV.keys()
		var pg: Dictionary = p
		_ok_satir(cv, "Görevi", L().t(String(OH().GOREV[OH().gorev(p)][0])), func(dd): OH().gorev_ver(pg, String(gl[posmod(gl.find(OH().gorev(pg)) + dd, gl.size())])), "uye", 150)
		cv.add_child(UI.label(L().t(String(OH().GOREV[OH().gorev(p)][1])), 13, UI.MUTED))
		var wn := String(p.get("weapon", "")) if p.has("given_wpn") else ""
		if wn != "":
			cv.add_child(UI.label(L().t("Verdiğin silah: %s") % L().t(String(Gear.item(wn).get("name", wn))), 15, Color(0.7, 0.95, 0.8)))
		for gs in (p.get("given_acc", {}) as Dictionary):
			var an := String(Gear.item(String(p["given_acc"][gs].get("id", ""))).get("name", ""))
			cv.add_child(UI.label(L().t("Verdiğin eşya: %s") % L().t(an), 15, Color(0.7, 0.95, 0.8)))
		var pp: Dictionary = p
		cv.add_child(UI.button(L().t("Silah ver..."), func():
			Menus.clear()
			Friends.weapon_dialog(String(pp["name"]), pp, func(): pass), 200))
		cv.add_child(UI.button(L().t("Kıyafet / aksesuar ver..."), func():
			Menus.clear()
			Friends.accessory_dialog(String(pp["name"]), pp, func(): pass), 200))
		cv.add_child(UI.button(L().t("Örgütten çıkar"), func():
			(PO().D()["members"] as Array).erase(pid)
			WorldPeople.get_p(pid).erase("porg")
			Menus.clear()
			open("uye"), 200))
		g.add_child(c)


# ------------------------------------------------------------------ aday ara
static func _tab_ara(v: VBoxContainer) -> void:
	var UI = LazyFx.g("UI")
	AP()._title(v, "ÜYE ARA", "Amacına uyan adaylar; her birinin şartı kartında yazar")
	v.add_child(UI.label(L().t("İtibarın: %d (Gücün + örgütün ünü + kötü şöhretin)") % LazyFx.g("OrgAlim").itibar(), 15, UI.CREAM))
	if PO().members().size() >= PO().MAX:
		v.add_child(UI.label(L().t("Örgüt dolu (%d üye).") % PO().MAX, 16, UI.MUTED))
		return
	var cs: Array = PO().candidates()
	if cs.is_empty():
		v.add_child(UI.label(L().t("Şu an bu amaca uyan aday yok. Dünya değiştikçe yenileri çıkar."), 16, UI.MUTED))
		return
	var g := _grid(v, 3)
	for p in cs:
		var pid := String(p["id"])
		var c = UI.card(UI.LINE)
		c.custom_minimum_size = Vector2(380, 0)
		var h = UI.hbox(14)
		c.add_child(h)
		h.add_child(AP()._portrait(_person_look(p), Vector2(120, 150)))
		var cv = UI.vbox(4)
		cv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(cv)
		cv.add_child(UI.label(String(p["name"]), 18, UI.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true))
		cv.add_child(UI.label(L().t("Güç %d") % int(p["level"]), 15, Color(0.95, 0.35, 0.3), HORIZONTAL_ALIGNMENT_LEFT, true))
		cv.add_child(UI.label(L().t("Kaçak") if WorldPeople.is_rogue(p) else L().t("%s ninjası (köyüne bağı zayıf)") % WorldPeople.vname(String(p["village"])), 13, UI.MUTED))
		var AL = LazyFx.g("OrgAlim")
		var tur := String(AL.sart(p)["tur"])
		var sy = UI.label(AL.sart_yazi(p), 13, Color(0.6, 0.9, 0.6) if tur == "" else Color(0.95, 0.6, 0.45) if tur in ["ad", "koy"] else Color(0.95, 0.85, 0.5))
		sy.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		cv.add_child(sy)
		cv.add_child(UI.button(L().t("Ulak gönder"), func(): _after(func(): PO()._invite(pid), "ara"), 180))
		g.add_child(c)


# ------------------------------------------------------------------ görev: seferler (OrgSefer)
static var _secim := {}   # iş kimliği -> [üye kimliği, ...] (en çok üç yer; "" = boş)
static var _aj := [0, 0]


static func _tab_gorev(v: VBoxContainer) -> void:
	var UI = LazyFx.g("UI")
	var d: Dictionary = PO().D()
	var goal := String(d["goal"])
	AP()._title(v, "SEFERLER", "Bir iş seç, kimlerin gideceğine karar ver. Başlarına geçebilir ya da takımı kendi başına yollayabilirsin.")
	var ak: Dictionary = OS_().aktif()
	if not ak.is_empty():
		var ab = AP()._box(v)
		ab.add_child(UI.label(L().t("Şu an başındasın: %s, %s") % [OS_().adi(ak["is"]), OS_().bolge(ak["is"])], 18, UI.ACCENT, HORIZONTAL_ALIGNMENT_LEFT, true))
	for y in d.get("yolda", []):
		var yb = AP()._box(v)
		yb.add_child(UI.label(L().t("Yolda: %s (%s), %s. Dönüşe %d dk.") % [OS_().adi(y["is"]), OS_().bolge(y["is"]), ", ".join(PackedStringArray((y["ids"] as Array).map(func(q): return String(WorldPeople.get_p(String(q)).get("name", "?"))))), maxi(1, int((float(y["t1"]) - Aging.clock()) / 60.0))], 16, UI.TEXT))
		var w: Vector2 = Vector2(float(y["is"]["yer"][0]), float(y["is"]["yer"][1]))
		var ad: String = OS_().adi(y["is"])
		yb.add_child(UI.button(L().t("Yerini haritada işaretle"), func():
			var p3: Vector3 = Game.from_map(w)
			Game.profile["waypoint"] = [p3.x, p3.y, p3.z, ad]
			Game.profile["track"] = "waypoint", 240))
	if goal == "kariudo":
		var free: Array = [""] + OS_().av_adaylari()
		var cur := String(d.get("hunt", ""))
		_ok_satir(v, "Av", TailedBeasts._bname(cur) if cur != "" else L().t("hedef yok"), func(dd):
			d["hunt"] = String(free[posmod(maxi(0, free.find(cur)) + dd, free.size())])
			d.erase("isler"), "gorev")
	if goal == "joho":
		_ajan_kutu(v)
	if goal == "kakumei" and OS_().aktif().is_empty():
		var kl: Array = [""] + (WorldPeople.MAJOR + WorldPeople.MINOR).filter(func(x): return x != Progress.home() and Kage.reign(String(x)).get("puppet", "") == "")
		var hd := String(d.get("target", ""))
		_ok_satir(v, "Hedef köy", WorldPeople.vname(hd) if hd != "" else L().t("hedef yok"), func(dd):
			d["target"] = String(kl[posmod(maxi(0, kl.find(hd)) + dd, kl.size())])   # hedef değişince eski köydeki destek kalmaz
			d["destek"] = 0
			d["depo"] = 0
			d.erase("icerden")
			d.erase("isler"), "gorev")
	var bos: Array = OS_().bosta().map(func(p): return String(p["id"]))
	var g := _grid(v, 2)
	var l: Array = (OS_().isler() as Array).duplicate()
	if goal == "kakumei" and String(d.get("target", "")) != "":
		var dj: Dictionary = OS_().darbe_isi()
		dj["id"] = "darbe"
		l.append(dj)
	for o in l:
		var oo: Dictionary = o
		var oid := String(oo["id"])
		var c = UI.card(UI.LINE)
		c.custom_minimum_size = Vector2(600, 0)
		var cv = UI.vbox(7)
		c.add_child(cv)
		g.add_child(c)
		cv.add_child(UI.label("[%s] %s" % [String(oo["rk"]), OS_().adi(oo)], 21, UI.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true))
		var mt = UI.label(OS_().yazi(oo), 14, UI.TEXT)
		mt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		mt.custom_minimum_size = Vector2(560, 0)
		cv.add_child(mt)
		cv.add_child(UI.label("%s%s" % [OS_().bolge(oo), L().t("    Ganimet: %d Ryō") % int(oo["kasa"]) if int(oo["kasa"]) > 0 else ""], 14, Color(0.95, 0.85, 0.65)))
		var sec: Array = _secim.get_or_add(oid, bos.slice(0, 2))
		sec = sec.filter(func(q): return q in bos)
		while sec.size() < OS_().EKIP_MAX:
			sec.append("")
		_secim[oid] = sec
		for i in OS_().EKIP_MAX:
			var i2: int = i
			var hv2: Array = [""] + bos.filter(func(q): return not q in sec or q == sec[i2])
			var p: Dictionary = WorldPeople.get_p(String(sec[i]))
			_ok_satir(cv, "%d. üye" % (i + 1), "%s (%s %d)" % [String(p["name"]), L().t("Güç"), int(p["level"])] if not p.is_empty() else "—", func(dd):
				sec[i2] = hv2[posmod(hv2.find(sec[i2]) + dd, hv2.size())], "gorev", 280)
		var ids: Array = sec.filter(func(q): return q != "")
		var yr: Array = OS_().yargi(OS_().oran(oo, ids))
		var hr = UI.hbox(10)
		cv.add_child(hr)
		hr.add_child(UI.primary(L().t("Başlarına geç"), func():
			var s: String = OS_().basina_gec(oo, ids)
			if s != "":
				Hud.msg(s, Color(1, 0.6, 0.5))
				return
			Menus.clear()
			ExamUI._resume(), 200, "flame"))
		if not String(oo["tur"]) in ["av", "darbe", "kuskun", "iz", "kapan"]:   # bunlar şefsiz olmaz
			hr.add_child(UI.button(L().t("Takımı yolla"), func():
				Hud.msg(OS_().yolla(oo, ids), Color(0.95, 0.8, 0.5), 6.0)
				_yenile("gorev"), 180))
			if not ids.is_empty():
				hr.add_child(UI.label(String(yr[0]), 15, yr[1]))
		else:
			hr.add_child(UI.label(L().t("Bu işte ekibin başında olman şart"), 14, Color(0.8, 0.8, 0.85)))
		if String(oo["tur"]) == "darbe" and int(d.get("destek", 0)) < int(OS_().DARBE_DESTEK):
			hr.get_child(0).disabled = true
			cv.add_child(UI.label(L().t("Önce köyde destek topla: %d / %d") % [int(d.get("destek", 0)), OS_().DARBE_DESTEK], 14, Color(0.95, 0.6, 0.45)))


static func _ajan_kutu(v: VBoxContainer) -> void:
	var UI = LazyFx.g("UI")
	var b = AP()._box(v)
	b.add_child(UI.label(L().t("AJANLAR"), 17, Color(0.95, 0.85, 0.65)))
	var aj: Dictionary = PO().D().get("ajan", {})
	for vid in aj:
		var vv: String = vid
		var a: Dictionary = aj[vid]
		var row = UI.hbox(10)
		b.add_child(row)
		row.add_child(UI.label(L().t("%s: %s    Şüphe %d / 10") % [WorldPeople.vname(vv), String(WorldPeople.get_p(String(a["id"])).get("name", "?")), int(a.get("iz", 0))] if not a.get("yakalandi", false) else L().t("%s: %s YAKALANDI, kurtarma işi aşağıda") % [WorldPeople.vname(vv), String(WorldPeople.get_p(String(a["id"])).get("name", "?"))], 15, UI.TEXT if int(a.get("iz", 0)) < 7 else Color(0.95, 0.6, 0.45)))
		if not a.get("yakalandi", false):
			row.add_child(UI.button(L().t("Geri çek"), func():
				OH().ajan_cek(vv)
				_yenile("gorev"), 130))
	var bos: Array = OS_().bosta()
	var ky: Array = WorldPeople.MAJOR + WorldPeople.MINOR
	ky = ky.filter(func(x): return not aj.has(x))
	if bos.is_empty() or ky.is_empty():
		return
	var row2 = UI.hbox(10)
	b.add_child(row2)
	_ok_satir(row2, "", String(bos[posmod(_aj[0], bos.size())]["name"]), func(dd): _aj[0] += dd, "gorev", 200)
	_ok_satir(row2, "", WorldPeople.vname(String(ky[posmod(_aj[1], ky.size())])), func(dd): _aj[1] += dd, "gorev", 200)
	row2.add_child(UI.primary(L().t("Ajan yolla"), func():
		OH().ajan_yolla(String(bos[posmod(_aj[0], bos.size())]["id"]), String(ky[posmod(_aj[1], ky.size())]))
		_yenile("gorev"), 180, "person"))


# ------------------------------------------------------------------ rehineler (Kidnap)
static func _tab_rehine(v: VBoxContainer) -> void:
	var UI = LazyFx.g("UI")
	var K = LazyFx.g("Kidnap")
	AP()._title(v, "REHİNELER")
	var held: Array = K.D()["held"]
	if held.is_empty():
		v.add_child(UI.label(L().t("Sığınağında rehine yok."), 16, UI.MUTED))
		return
	var g := _grid(v, 2)
	for r in held:
		var rr: Dictionary = r
		var c = UI.card(UI.LINE)
		c.custom_minimum_size = Vector2(560, 0)
		var h = UI.hbox(16)
		c.add_child(h)
		var lk: Dictionary = (rr.get("look", {}) as Dictionary).duplicate()
		h.add_child(AP()._portrait(lk, Vector2(140, 175)))
		var cv = UI.vbox(6)
		h.add_child(cv)
		cv.add_child(UI.label(String(rr["name"]), 22, UI.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true))
		cv.add_child(UI.label(L().t("%s köyünden%s") % [K._vn(String(rr["vid"])), L().t(", ninja") if bool(rr["ninja"]) else ""], 15, Color(0.95, 0.85, 0.65)))
		cv.add_child(UI.label(L().t("Fidye mektubu yolda; köyünün cevabı bekleniyor.") if rr.has("ransom") else L().t("İplerle bağlı, sana öfkeyle bakıyor."), 13, UI.MUTED))
		if not rr.has("ransom"):
			cv.add_child(UI.button(L().t("Fidye iste (%s Ryō)") % AP()._num(K._price(rr)), func(): _after(func(): K._ransom(rr), "rehine"), 240))
		if not rr.get("asked", false):
			cv.add_child(UI.button(L().t("Sorgula"), func(): _after(func(): K._interrogate(rr), "rehine"), 240))
		if bool(rr["ninja"]):
			cv.add_child(UI.button(L().t("Yanına geçmeye ikna et"), func(): _after(func(): K._persuade(rr), "rehine"), 240))
		cv.add_child(UI.button(L().t("Rehineyi serbest bırak"), func(): _after(func(): K._release(rr, true), "rehine"), 240))
		g.add_child(c)
