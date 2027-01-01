extends Node
## Çeviri eşleştiricisi denetimi: katalogdaki HER kayıt oyundaki gibi doldurulup (ad / sayı) tek başına, başka cümlenin
## önünde / arkasında ve "+ ", "✓ " gibi işaretlerle birlikte sorulur. Beklenen: parçaların kendi çevirilerinin birleşimi.
## Ekran açmaz, kayda dokunmaz. Oyuncu bildirimi 2026-12-30: "Of the Yuki clan, Takumi. Hoş geldin ufaklık. ..." (yarım çeviri).
const PRE := "Yuki klanından Takumi. "
const PRE_EN := "Of the Yuki clan, Takumi. "
const POST := " Bizdensin; avluda yerin hep var."
## [ekrana gelen yazı, beklenen]
const CASES := [
	["Yuki klanından Takumi. Hoş geldin ufaklık. Büyükler seni soruyordu.", "Of the Yuki clan, Takumi. Welcome, little one. The elders were asking about you."],
	["+ Ödül avcısı: 5 Bingo kaydı", "+ Bounty hunter: 5 Bingo entries"],
	["Konuş: Hana", "Talk: Hana"],
	["Hastanede ilaç stoku bitti. Ormandan şifalı ot getir. Biraz acele edersen iyi olur.", "The hospital has run out of medicine. Bring medicinal herbs from the forest. You'd better hurry a little."],
	["Kız kardeşim Kazue akademiye başladı. Beni örnek alıyormuş. Bu beni korkutuyor aslında.", "My sister Kazue started at the Academy. Apparently she looks up to me. That actually scares me."],
	["Yaşın artık 7. Bizdensin; avluda yerin hep var.", "You are now 7 years old. You're one of us; there's always a place for you in the courtyard."],
	["+1 Merhem", "+1 Salve"],
]
var main: Node
var fails := 0


func ok(cond: bool, what: String) -> void:
	if not cond:
		fails += 1
	print("%s %s" % ["GECTI" if cond else "KALDI", what])


## Yer tutucuları sırayla örnek değerle doldurur
func fill(s: String, rx: RegEx) -> String:
	var o := ""
	var pos := 0
	var n := 0
	for m in rx.search_all(s):
		o += s.substr(pos, m.get_start() - pos)
		var sp := m.get_string()
		if sp == "%%":
			o += "%"
		elif sp.ends_with("s") or sp.ends_with("c"):
			o += ["Takumi", "Hanae", "Kiyoshi", "Renji", "Sumire"][n % 5]
			n += 1
		elif sp.ends_with("f"):
			o += "2.5"
		else:
			o += "7"
		pos = m.get_end()
	return o + s.substr(pos)


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	var old := TranslationServer.get_locale()
	main.creator_state = {"slot": 97, "name": "Test", "gender": "m", "clan": "yuki", "element": "suiton", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await get_tree().create_timer(2.0).timeout
	Lang.apply("en")
	for c in CASES:
		var g := Lang.t(c[0])
		ok(g == c[1], "%s => %s" % [c[0], g])
	var rx := RegEx.create_from_string("%(?:%|[-+0#]*\\d*(?:\\.\\d+)?[sdfixXc])")
	var ends := RegEx.create_from_string("[.!?…]$")
	var cnt := {}
	var bad := {}
	var slow := []
	var total_us := 0
	var asked := 0
	var post_en := Lang.t(POST.strip_edges())
	var step := maxi(1, int(OS.get_environment("LANG_STEP")))
	var i := 0
	for k in Lang.inst.exact:
		i += 1
		if i % step != 0:
			continue
		if i % 200 == 0:
			await get_tree().process_frame
		var key := String(k)
		var src := (fill(key, rx) if "%" in key else key).strip_edges()
		if src.length() < 3 or src.to_lower() == src.to_upper():
			continue
		var base := Lang.t(src)
		var tests := []
		for q in [["isaret", "+ "], ["onay", "✓ "]]:
			if not Lang.inst.exact.has(q[1] + src) and Lang.inst._tmpl(q[1] + src, -1, 0, false, 2) == "":   # işaretli kendi kaydı yoksa
				tests.append([q[0], q[1] + src, q[1] + base])
		if "%" in key:
			tests.append(["tek", src, fill(String(Lang.inst.exact[k]), rx).strip_edges()])
		if ends.search(src) != null and not "\n" in src and src.substr(0, 1) != src.substr(0, 1).to_lower():
			tests.append(["once", PRE + src, PRE_EN + base])
			tests.append(["sonra", src + POST, base + " " + post_en])
			tests.append(["soz", "Takumi: \"" + src + "\"", "Takumi: \"" + base + "\""])
			tests.append(["arada", PRE + src + POST, PRE_EN + base + " " + post_en])
		if ends.search(src) == null and not "\n" in src and not "•" in src:
			tests.append(["liste", "Hana   •   " + src + "   •   Kiyoshi", "Hana   •   " + base + "   •   Kiyoshi"])
		for t in tests:
			var t0 := Time.get_ticks_usec()
			var got := Lang.t(t[1])
			var us := Time.get_ticks_usec() - t0
			total_us += us
			asked += 1
			if us > 8000:
				slow.append([us, t[1]])
			cnt[t[0]] = int(cnt.get(t[0], 0)) + 1
			if t[0] == "liste":   # ayraç çevresindeki boşluk sayısı önemsiz, sözcükler aynı olmalı
				got = " ".join(got.split(" ", false))
				t[2] = " ".join(String(t[2]).split(" ", false))
			if got != t[2]:
				if not bad.has(t[0]):
					bad[t[0]] = []
				bad[t[0]].append([t[1], got, t[2]])
	for g in cnt:
		var b: Array = bad.get(g, [])
		print("DENETIM %s: %d / %d hatalı" % [g, b.size(), cnt[g]])
		ok(b.is_empty(), "%s bağlamı" % g)
		for e in b:
			print("  HATA ", g, " | ", JSON.stringify(e))
	slow.sort_custom(func(a, b): return a[0] > b[0])
	print("SURE ortalama %.2f ms, 8 ms üstü %d / %d" % [total_us / 1000.0 / maxi(asked, 1), slow.size(), asked])
	for s in slow.slice(0, 5):
		print("  YAVAS %.1f ms | %s" % [s[0] / 1000.0, String(s[1]).left(160)])
	# gerçek konuşma işlevi: klan üyesinin selamı (bildirilen ekran) bütün klanlarda
	var trx := RegEx.create_from_string("[çğışÇĞİŞ]")
	var left := {}
	var n_talk := 0
	for clan in Talk.CLAN_HELLO:
		for own in [true, false]:
			var keep = Game.profile.get("clan", "")
			Game.profile["clan"] = clan if own else "yok"
			for r in 30:
				var h: String = Talk.clan_hello(clan, "Yuki Takumi", r % 3)
				n_talk += 1
				var e := Lang.t(h)
				if trx.search(e) != null:
					left[h] = e
			Game.profile["clan"] = keep
	for h in left:
		print("  SELAM ", h, " => ", left[h])
	ok(left.is_empty(), "klan selamı %d örnek, Türkçe kalan %d" % [n_talk, left.size()])
	for g in Journal.GOALS:
		var e := Lang.t("+ " + String(Journal.GOALS[g]["name"]))
		print("  HEDEF ", e)
		ok(trx.search(e) == null, "hedef düğmesi " + g)
	# bildirilen iki ekranın kendisi: klan üyesi penceresi + Görevler sekmesindeki hedef düğmeleri
	var hello := ""
	for r in 200:
		hello = Talk.clan_hello("yuki", "Yuki Takumi", 0)
		if "Büyükler" in hello:
			break
	Hud.dialog("Yuki Takumi", hello, [{"label": "Yuki klanını anlat", "cb": func(): pass}])
	for f in 240:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("D:/proje/Naruto 3D/_tmp/dil_klan.png")
	Hud.close_dialog()
	JournalUI.picker_open = true
	Game.profile["story"] = 999
	print("SERBEST ", Journal.is_free())
	Menus.ninja_menu(main, "missions")
	for f in 60:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("D:/proje/Naruto 3D/_tmp/dil_hedef.png")
	Hud.close_dialog()
	Lang.apply(old)
	print("BITTI hata=%d" % fails)
	get_tree().quit()
