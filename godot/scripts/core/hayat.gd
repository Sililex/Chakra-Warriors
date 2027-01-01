extends RefCounted
## HAYAT MODU (2026-12-29): karakter yaratmadan, kaderi zar atar gibi çekilen bir hayat. Beğenilmezse yeniden atılır.
## Klan, kekkei genkai soyu, aile (Kin), jinchūriki (TailedBeasts) ve uzuv (Limbs) oyunun kendi sistemleridir;
## burada yalnız zar, iyi / kötü yönler ve hayata başlarken bunların uygulanması var.

const JIN_CHANCE := 0.04
const LIMB_CHANCE := 0.03
const KG_CHANCE := 0.08        # klansız birinin kekkei genkai soyuyla doğması
const CLANLESS := 0.45
const GOZ_CHANCE := 0.05       # kanında göz olmayan birinin dōjutsu ile doğması
const UCHIHA_TAM := 0.08       # Uchiha'nın üç tomoe ile doğması (yoksa bir tomoe)
const KLAN_GOZU := {"uchiha": "goz_sharingan", "hyuga": "goz_byakugan", "chinoike": "goz_ketsuryugan"}
const GOZ_AD := {"goz_sharingan": "Sharingan", "goz_byakugan": "Byakugan", "goz_ketsuryugan": "Ketsuryūgan", "goz_rinnegan": "Rinnegan"}

## iyi yönler / kötü yönler: b = klan bonusuyla aynı anahtarlar (Stats.clan_bonus), m = başlangıç ustalığı, ryo = başlangıç parası
const TRAITS := {
	"chakra_buyuk": {"iyi": true, "ad": "Geniş chakra deposu", "etki": "+40 chakra", "b": {"chakra": 40}},
	"demir_beden": {"iyi": true, "ad": "Demir beden", "etki": "+40 can", "b": {"hp": 40}},
	"dovuscu": {"iyi": true, "ad": "Doğuştan dövüşçü", "etki": "yakın dövüş +%10", "b": {"melee": 0.10}},
	"jutsu_deha": {"iyi": true, "ad": "Jutsu dehası", "etki": "jutsu gücü +%8", "b": {"jutsu": 0.08}},
	"cevik": {"iyi": true, "ad": "Rüzgâr gibi hızlı", "etki": "hız +%6", "b": {"speed": 0.06}},
	"erken": {"iyi": true, "ad": "Erken gelişen", "etki": "Ninjutsu ve Taijutsu ustalığı 8'den başlar", "m": {"ninjutsu": 8.0, "taijutsu": 8.0}},
	"kontrol": {"iyi": true, "ad": "Keskin chakra kontrolü", "etki": "Chakra Kontrolü ustalığı 12'den başlar", "m": {"chakra": 12.0}},
	"zengin": {"iyi": true, "ad": "Varlıklı aile", "etki": "1.500 Ryō ile başlar", "ryo": 1500},
	"chakra_zayif": {"iyi": false, "ad": "Zayıf chakra", "etki": "-30 chakra", "b": {"chakra": -30}},
	"hastalikli": {"iyi": false, "ad": "Hastalıklı beden", "etki": "-30 can", "b": {"hp": -30}},
	"cilik": {"iyi": false, "ad": "Cılız", "etki": "yakın dövüş -%10", "b": {"melee": -0.10}},
	"daginik": {"iyi": false, "ad": "Dağınık zihin", "etki": "jutsu gücü -%8", "b": {"jutsu": -0.08}},
	"agir": {"iyi": false, "ad": "Ağır ayaklı", "etki": "hız -%5", "b": {"speed": -0.05}},
	"borclu": {"iyi": false, "ad": "Borçlu aile", "etki": "parasız başlar", "ryo": 0},
}
const KARSIT := [["chakra_buyuk", "chakra_zayif"], ["demir_beden", "hastalikli"], ["dovuscu", "cilik"], ["jutsu_deha", "daginik"], ["cevik", "agir"], ["zengin", "borclu"]]
const UZUV_AD := {"arm_l": "Sol kolun olmadan doğdun", "arm_r": "Sağ kolun olmadan doğdun", "leg_l": "Sol bacağın olmadan doğdun", "leg_r": "Sağ bacağın olmadan doğdun"}


static func bonus(p: Dictionary, key: String) -> float:
	var v := 0.0
	for t in p.get("traits", []):
		v += float((TRAITS.get(String(t), {}) as Dictionary).get("b", {}).get(key, 0.0))
	return v


static func _karsit(a: String, liste: Array) -> bool:
	for k in KARSIT:
		if a in k and (liste.has(k[0]) or liste.has(k[1])):
			return true
	return false


static func _sec(iyi: bool, n: int, liste: Array) -> void:
	var havuz: Array = TRAITS.keys().filter(func(k): return TRAITS[k]["iyi"] == iyi)
	havuz.shuffle()
	for k in havuz:
		if n > 0 and not _karsit(k, liste):
			liste.append(k)
			n -= 1


static func zar() -> Dictionary:
	var gender: String = "m" if randf() < 0.5 else "f"
	var clans: Array = Data.clans.keys().filter(func(k): return k != "none" and not String(k).begins_with("_") and Data.clans[k] is Dictionary and Data.clans[k].has("villages"))
	var clan: String = "none" if randf() < CLANLESS else String(clans.pick_random())
	var village: String = String((Data.clans[clan]["villages"] as Array).pick_random())
	var soy := ""
	if clan == "none" and randf() < KG_CHANCE:
		var SOY: Dictionary = LazyFx.g("KgPaths").SOY
		var uygun: Array = SOY.keys().filter(func(k): return village in SOY[k]["villages"])
		if not uygun.is_empty():
			soy = String(uygun.pick_random())
	var traits: Array = []
	_sec(true, 2 if randf() < 0.35 else 1, traits)
	_sec(false, 2 if randf() < 0.25 else 1, traits)
	var jin := ""
	if randf() < JIN_CHANCE:
		jin = ["shukaku", "matatabi", "isobu", "son_goku", "kokuo", "saiken", "chomei", "gyuki", "kurama"].pick_random()
	var uzuv := ""
	if randf() < LIMB_CHANCE:
		uzuv = String(UZUV_AD.keys().pick_random())
	var goz := ""
	var goz_lv := 1
	if KLAN_GOZU.has(clan):
		goz = KLAN_GOZU[clan]
		if clan == "uchiha" and randf() < UCHIHA_TAM:
			goz_lv = 3
	elif randf() < GOZ_CHANCE:
		var z := randf()
		goz = "goz_ketsuryugan" if z < 0.45 else "goz_byakugan" if z < 0.85 else "goz_rinnegan"
	var adlar: Array = ClanWorld.GIVEN_F if gender == "f" else ClanWorld.GIVEN_M
	return {"gender": gender, "name": String(adlar.pick_random()), "clan": clan, "village": village, "soy": soy,
		"element": String(["katon", "futon", "raiton", "doton", "suiton"].pick_random()), "traits": traits, "jin": jin, "uzuv": uzuv, "goz": goz, "goz_lv": goz_lv,
		"aile": Kin.roll_fate()}


## Yeni profil kurulunca (oyun başlamadan): özellikler, aile kaderi, eksik uzuv
static func uygula(h: Dictionary) -> void:
	var pr: Dictionary = Game.profile
	pr["hayat_modu"] = true
	pr["traits"] = (h["traits"] as Array).duplicate()
	pr["kin_fate"] = (h["aile"] as Dictionary).duplicate(true)
	for t in pr["traits"]:
		var d: Dictionary = TRAITS[t]
		if d.has("ryo"):
			pr["ryo"] = int(d["ryo"])
		if d.has("m"):
			var m: Dictionary = pr.get("mastery", {})
			for k in d["m"]:
				m[k] = maxf(float(m.get(k, 0.0)), float(d["m"][k]))
			pr["mastery"] = m
	var goz := String(h.get("goz", ""))
	if goz != "" and (not KLAN_GOZU.has(h["clan"]) or int(h["goz_lv"]) > 1):   # klanın olağan gözünü Gear kendisi verir
		var G = LazyFx.g("Gear")
		G.ensure(pr)
		for slot in ["sag_goz", "sol_goz"]:
			G.grant(pr, goz, slot, null, null, {"lvl": int(h["goz_lv"]), "origin": "dogustan", "xp": 0.0})
		pr["flags"]["born_eyes"] = true
		G.apply_look(pr)
	if String(h["uzuv"]) != "":
		pr["limbs"] = {String(h["uzuv"]): {"s": "lost", "t": 0.0}}


static func aile_yazisi(f: Dictionary) -> String:
	var L = LazyFx.g("Lang")
	var o: Array = [L.t({"ikisi": "Annen ve baban hayatta.", "babasız": "Baban yok; seni annen büyütüyor.", "annesiz": "Annen yok; seni baban büyütüyor.", "yetim": "Yetimsin."}[String(f["ev"])])]
	if String(f["care"]) != "":
		o.append(L.t("Sana %s bakıyor.") % L.t(String(Kin.CARE[String(f["care"])][2])))
	var n: int = (f["sib"] as Array).size()
	o.append(L.t("Kardeşin yok.") if n == 0 else L.t("Bir kardeşin var.") if n == 1 else L.t("%d kardeşin var.") % n)
	var evde: int = n + (2 if f["ev"] == "ikisi" else 1 if f["ev"] != "yetim" else (1 if String(f["care"]) != "" else 0))
	o.append(L.t("Evde sen dahil %d kişi.") % (evde + 1))
	return " ".join(PackedStringArray(o))


# ------------------------------------------------------------------ pencere
static func ac(main: Node, h: Dictionary = {}) -> void:
	if h.is_empty():
		h = zar()
	var UI = LazyFx.g("UI")
	var L = LazyFx.g("Lang")
	LazyFx.g("Menus").clear()
	var root := Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	Hud.dialog_layer.add_child(root)
	var pnl := PanelContainer.new()
	pnl.add_theme_stylebox_override("panel", UI.glass(18, 28, 0.9))
	pnl.set_anchors_preset(Control.PRESET_CENTER)
	pnl.grow_horizontal = Control.GROW_DIRECTION_BOTH
	pnl.grow_vertical = Control.GROW_DIRECTION_BOTH
	root.add_child(pnl)
	var v: VBoxContainer = UI.vbox(8)
	v.custom_minimum_size = Vector2(760, 0)
	pnl.add_child(v)
	var satir := func(baslik: String, deger: String, renk: Color) -> void:
		var r: HBoxContainer = UI.hbox(14)
		var a: Label = UI.label(L.t(baslik), 16, UI.MUTED)
		a.custom_minimum_size = Vector2(190, 0)
		r.add_child(a)
		var b: Label = UI.label(deger, 18, renk)
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		r.add_child(b)
		v.add_child(r)
	v.add_child(UI.label(L.t("HAYATIN"), 15, Color(1.0, 0.62, 0.2), HORIZONTAL_ALIGNMENT_LEFT, true))
	var cn: String = ClanWorld.clan_name(h["clan"]) if h["clan"] != "none" else ""
	v.add_child(UI.label(("%s %s" % [cn, h["name"]]).strip_edges(), 40, UI.TEXT, HORIZONTAL_ALIGNMENT_LEFT, true))
	satir.call("Cinsiyet", L.t("Kız") if h["gender"] == "f" else L.t("Erkek"), UI.CREAM)
	satir.call("Köy", L.t(String(Game.village(h["village"]).get("name", h["village"]))), UI.CREAM)
	satir.call("Klan", cn if cn != "" else L.t("Klansız"), UI.CREAM)
	satir.call("Chakra doğası", String(h["element"]).capitalize().replace("Futon", "Fūton"), UI.CREAM)
	var kg: String = L.t("Yok")
	if h["soy"] != "":
		kg = L.t(String(LazyFx.g("KgPaths").SOY[h["soy"]]["name"]))
	elif h["clan"] != "none":
		var c: Dictionary = Data.clans[h["clan"]]
		if c.has("kg_natures"):
			kg = L.t("Klanının kanında")
	satir.call("Kekkei genkai", kg, UI.GOLD if kg != L.t("Yok") else UI.CREAM)
	var gz: String = String(h.get("goz", ""))
	var gy: String = L.t("Sıradan")
	if gz != "":
		gy = String(GOZ_AD[gz])
		if gz == "goz_sharingan":
			gy += " " + (L.t("(üç tomoe)") if int(h["goz_lv"]) >= 3 else L.t("(bir tomoe)"))
	satir.call("Gözlerin", gy, UI.GOLD if gz != "" else UI.CREAM)
	satir.call("Aile", aile_yazisi(h["aile"]), UI.CREAM)
	satir.call("Kuyruklu canavar", L.t("İçine mühürlü: %s") % String(LazyFx.g("BeastModels").INFO[h["jin"]]["name"]) if h["jin"] != "" else L.t("Yok"), UI.GOLD if h["jin"] != "" else UI.CREAM)
	satir.call("Beden", L.t(String(UZUV_AD[h["uzuv"]])) if h["uzuv"] != "" else L.t("Sağlam"), Color(1.0, 0.45, 0.4) if h["uzuv"] != "" else UI.CREAM)
	v.add_child(UI.spacer(0, 8, false))
	for t in h["traits"]:
		var d: Dictionary = TRAITS[t]
		satir.call("İyi yönün" if d["iyi"] else "Kötü yönün", "%s  (%s)" % [L.t(String(d["ad"])), L.t(String(d["etki"]))], Color(0.55, 0.9, 0.5) if d["iyi"] else Color(1.0, 0.55, 0.45))
	v.add_child(UI.spacer(0, 14, false))
	# Oyun modu (oyuncu isteği 2027-01-01): yeniden atılan zar seçimi bozmaz
	var demir: bool = h.get("ironman", false)
	var ms: HBoxContainer = UI.hbox(14)
	var ma: Label = UI.label(L.t("Oyun Modu"), 16, UI.MUTED)
	ma.custom_minimum_size = Vector2(190, 0)
	ms.add_child(ma)
	var cevir := func() -> void:
		h["ironman"] = not demir
		ac(main, h)
	ms.add_child(UI.button("◀", cevir, 48))
	var md: Label = UI.label("Ironman" if demir else L.t("Normal"), 18, UI.ACCENT if demir else UI.CREAM, HORIZONTAL_ALIGNMENT_CENTER)
	md.custom_minimum_size = Vector2(130, 0)
	md.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ms.add_child(md)
	ms.add_child(UI.button("▶", cevir, 48))
	v.add_child(ms)
	var mn: Label = UI.label(L.t("Ironman: ölüm kalıcıdır. Karakterin ölünce kayıt silinir; yalnız yolunu devralacak bir çocuğun varsa oyun onunla sürer.") if demir else L.t("Normal: yenilince hastanede uyanırsın."), 14, UI.ACCENT if demir else UI.MUTED)
	mn.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(mn)
	v.add_child(UI.spacer(0, 8, false))
	var alt: HBoxContainer = UI.hbox(12)
	v.add_child(alt)
	alt.add_child(UI.button(L.t("Yeniden Doğ"), func():
		var yeni := zar()
		yeni["ironman"] = demir
		ac(main, yeni), 240))
	alt.add_child(UI.button(L.t("Bu Hayatı Yaşa"), func(): main.start_life(h), 240))
	alt.add_child(UI.button(L.t("Geri"), func(): LazyFx.g("Menus").main_menu(main), 160))
