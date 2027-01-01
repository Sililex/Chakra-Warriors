extends RefCounted
## Jutsu arama: Tab > Jutsu listesinin arama kutusu, süzgeçleri ve sonuç sıralaması (2026-12-31 "millet aradığını bulamıyor").
## - Yazarken süzer (Enter yok), harf hatasını bağışlar, Türkçe / İngilizce / romaji karışık aranır: "ateş duvar", "su b rütbe", "uchiha", "kiri"
## - Adın yanında doğa, tür, etki, köy, klan, öğrenme yeri, menzil ve rütbe de aranan metne girer
## - Öğrendiklerinde ararken bilmediğin eşleşmeler de altta ayrı başlıkla gelir

const PER := 60
const RUTBE := {"E": 0, "D": 1, "C": 2, "B": 3, "A": 4, "S": 5}

# kimlik, görünen ad, eşleşen değerler, arama eş anlamlıları
const TUR := [
	["mermi", "Mermi / atış", ["projectile", "line"], "mermi atis firlatma projectile shot"],
	["isin", "Işın", ["beam"], "isin huzme beam ray"],
	["alan", "Geniş alan", ["aoe", "field", "cone", "aura"], "alan genis area aoe patlama"],
	["yakin", "Yakın vuruş", ["melee", "touch", "rush", "dash"], "yakin vurus dovus melee close combat"],
	["duvar", "Duvar / kalkan", ["wall", "shield", "counter"], "duvar kalkan savunma koruma wall shield defense block"],
	["bag", "Bağlama / mühür", ["bind", "seal"], "baglama tutma hapis muhur bind seal hold prison"],
	["genjutsu", "Genjutsu", ["genjutsu_stun"], "genjutsu yanilsama illusion"],
	["klon", "Klon", ["clone"], "klon bunshin kopya clone"],
	["cagri", "Çağrı", ["summon"], "cagri cagirma kuchiyose summon"],
	["guc", "Güçlendirme / mod", ["buff", "self_buff", "self", "mode", "transform", "eye"], "guclendirme mod donusum buff mode transform"],
	["sifa", "İyileştirme", ["heal", "revive"], "iyilestirme sifa can heal medical"],
	["gizli", "Gizlenme / algı", ["stealth", "sensor", "utility"], "gizlenme gorunmez algi iz stealth invisible sensor"],
	["isinla", "Işınlanma", ["teleport"], "isinlanma teleport"],
	["tuzak", "Tuzak", ["trap"], "tuzak trap"],
	["zayif", "Zayıflatma", ["debuff"], "zayiflatma debuff weaken"]]
const ETKI := [
	["yak", "Yakar", "yakar yakan yanma burn burning"],
	["sersem", "Sersemletir", "sersemletir sersemleten carpar stun"],
	["tut", "Hareketsiz bırakır", "hareketsiz tutar felc immobilize root"],
	["yavas", "Yavaşlatır", "yavaslatir yavaslatan slow"],
	["sifa", "Can verir", "iyilestirir can heal"],
	["hasarsiz", "Hasar vermez", "hasarsiz no damage"]]
const KAYNAK := [
	["akademi", "Akademi", "akademi academy"],
	["parsomen", "Parşömenci", "parsomen parsomenci dukkan scroll shop"],
	["egitmen", "Köy eğitmeni", "egitmen hoca trainer teacher"],
	["klan", "Klan tekniği", "klan clan hiden"],
	["kg", "Kekkei genkai", "kekkei genkai kan soy bloodline"],
	["goz", "Göz tekniği", "goz dojutsu eye"],
	["yol", "Efsane Yolu", "efsane yol yolu legend path"],
	["gorev", "Özel görev", "ozel gorev quest mission"],
	["sennin", "Sennin modu", "sennin bilge sage"],
	["silah", "Silah tekniği", "silah weapon"],
	["canavar", "Kuyruklu canavar", "kuyruklu canavar biju jinchuriki tailed beast"],
	["sozlesme", "Çağrı sözleşmesi", "sozlesme contract"],
	["yasak", "Yasak / gizli yer", "yasak kinjutsu gizli forbidden"]]
const MENZIL := [["", "Hepsi"], ["short", "Yakın"], ["mid", "Orta"], ["long", "Uzak"], ["self", "Kendine"]]
const MENZIL_AD := {"short": "yakin menzil short range", "mid": "orta menzil mid range", "long": "uzak menzil long range", "self": "kendine self"}
const DOGA_AD := {"katon": "ates fire", "suiton": "su water", "fuuton": "ruzgar wind futon", "raiton": "simsek yildirim lightning", "doton": "toprak earth",
	"mokuton": "ahsap agac wood", "hyoton": "buz ice", "yoton": "lav lava magma", "futton": "buhar boil steam", "ranton": "firtina storm", "bakuton": "patlama explosion",
	"jinton": "toz parcacik dust particle", "shakuton": "kavurma scorch", "jiton": "miknatis magnet kum sand", "shoton": "kristal crystal", "koton": "celik steel",
	"taiton": "tayfun typhoon", "meiton": "karanlik dark", "jinton_swift": "hiz swift", "deiton": "camur mud"}
static func dallar() -> Array:
	return M().JUTSU_CATS.filter(func(r): return r[0] != "bijuu") + DALLAR   # canavar teknikleri "Nereden öğrenilir"de


const DALLAR := [["kenjutsu", "Kenjutsu"], ["bukijutsu", "Bukijutsu"]]   # kategori listesinde eksik kalanlar
const DURUM := ["Hepsi", "Bildiklerim", "Bilmediklerim", "Şu an öğrenebileceklerim", "Doğama uyanlar"]
const RUT := ["Hepsi", "E", "D", "C", "B", "A", "S"]
const MUHUR := ["Hepsi", "Mühürsüz", "1-3 mühür", "4 ve üstü"]
const SIRA := ["En uygun", "Ada göre", "Rütbe (yüksekten)", "Şartı en düşük", "Hasar (yüksekten)", "Bedel (ucuzdan)", "Bekleme (kısadan)"]

static var f := {}          # açık süzgeçler: anahtar -> seçilen sıra (0 = hepsi)
static var acik := false    # ayrıntılı süzgeçler açık mı
static var _ix := {}        # kimlik -> arama kaydı
static var _ix_key := ""


static func M(): return LazyFx.g("Menus")
static func U(): return LazyFx.g("UI")
static func T(s: String) -> String: return LazyFx.g("Lang").t(s)


static func kaynak(j: Dictionary) -> String:
	var lp := String(j.get("learn", ""))
	var a := lp.get_slice(":", 0)
	match a:
		"academy", "element": return "akademi"
		"scroll": return "parsomen"
		"trainer": return "akademi" if lp.contains("academy") else "egitmen"
		"clan": return "klan"
		"kg": return "kg"
		"eye": return "goz"
		"path": return "yol"
		"quest", "special", "signature":
			return "yol" if LegendPaths.quest_path_name(String(j.get("id", ""))) != "" else "gorev"
		"sage": return "sennin"
		"weapon": return "silah"
		"beast": return "canavar"
		"contract": return "sozlesme"
		"kinjutsu", "shrine", "locked": return "yasak"
	return ""


static func etkiler(j: Dictionary) -> Array:
	var o := []
	var el := String(j.get("element", ""))
	var shp := String(j.get("shape", ""))
	var t := int(j.get("tier", 2))
	if el in ["katon", "yoton"]: o.append("yak")
	if el in ["raiton", "ranton"] and t >= 2: o.append("sersem")
	if shp in ["bind", "genjutsu_stun"]: o.append("tut")
	if el == "shakuton": o.append("yavas")
	if shp in ["heal", "revive"]: o.append("sifa")
	if shp in ["buff", "self_buff", "self", "transform", "heal", "teleport", "clone", "summon", "genjutsu_stun", "bind", "mode", "utility", "sensor", "stealth"]:
		o.append("hasarsiz")
	return o


static func _bul(tablo: Array, id: String) -> Array:
	for r in tablo:
		if r[0] == id: return r
	return []


## Her tekniğin aranabilir kaydı; dil ya da teknik sayısı değişince yeniden kurulur
static func dizin() -> Dictionary:
	var key := "%s_%d_%s" % [T("Hepsi"), Data.jutsu.size(), String(Game.profile.get("clan", ""))]
	if key == _ix_key: return _ix
	_ix_key = key
	_ix = {}
	var CW = ClanWorld
	var klan_of := {}
	for c in Data.clans:
		if c == "none" or not Data.clans[c] is Dictionary: continue
		for jid in CW.clan_jutsu_ids(String(c)):
			if not klan_of.has(jid): klan_of[jid] = []
			klan_of[jid].append(String(c))
	for jid in Data.jutsu:
		if String(jid).begins_with("_") or not Data.jutsu[jid] is Dictionary: continue
		var j: Dictionary = Data.jutsu[jid]
		var els: Array = (j.get("elements", []) as Array).duplicate()
		if String(j.get("element", "")) != "" and not j["element"] in els: els.append(j["element"])
		var kl: Array = klan_of.get(jid, [])
		var lp := String(j.get("learn", ""))
		var koy := []
		if lp.begins_with("trainer:") and not Game.village(lp.substr(8)).is_empty(): koy.append(lp.substr(8))
		for c in kl:
			for v in Data.clans[c].get("villages", []):
				if not v in koy: koy.append(v)
		var tur := ""
		var et := []
		for r in TUR:
			if String(j.get("shape", "")) in r[2]:
				tur = r[0]
				et.append_array([r[3], T(r[1])])
		var efk := etkiler(j)
		for e in efk:
			var r := _bul(ETKI, e)
			et.append_array([r[2], T(r[1])])
		var ky := kaynak(j)
		if ky != "":
			var r := _bul(KAYNAK, ky)
			et.append_array([r[2], T(r[1])])
		for e in els: et.append_array([String(e), M()._el_name(String(e)), DOGA_AD.get(e, "")])
		for c in kl: et.append(CW.clan_name(String(c)))
		for v in koy: et.append_array([String(v), String(Game.village(String(v)).get("name", ""))])
		var kat := String(j.get("category", ""))
		et.append(kat)
		for r in M().JUTSU_CATS:
			if r[0] == kat: et.append(T(r[1]))
		var mz := String(j.get("range", "") if j.get("range") != null else "").to_lower()
		for m in MENZIL_AD:
			if mz.contains(m): et.append(MENZIL_AD[m])
		if lp.begins_with("path:"): et.append(T(String(LegendPaths.PATHS.get(lp.substr(5), {}).get("name", ""))))
		if lp.begins_with("eye:"): et.append(Progress.eye_name(lp.substr(4)))
		if lp.begins_with("weapon:"): et.append(String(LazyFx.g("Gear").item(lp.substr(7)).get("name", "")))
		if (j.get("seals", []) as Array).is_empty(): et.append("muhursuz no seal")
		_ix[jid] = {"ad": sade(String(j.get("name", jid)) + " " + String(j.get("name_en", "")) + " " + LazyFx.g("JutsuNames").english(String(jid), j)), "an": sade(T(String(j.get("meaning", ""))) + " " + String(j.get("meaning", ""))),
			"et": " " + sade(" ".join(et)), "ac": sade(T(String(j.get("desc", "")))), "tur": tur, "efk": efk, "ky": ky, "koy": koy, "kl": kl, "els": els, "mz": mz}
		_ix[jid]["bit"] = String(_ix[jid]["ad"]).replace(" ", "")
		_ix[jid]["kel"] = String(_ix[jid]["ad"] + " " + _ix[jid]["an"]).split(" ", false)
	return _ix


## Küçük harf, uzatma işaretsiz, noktalama yerine boşluk
static func sade(s: String) -> String:
	s = M()._sade(s)
	for r in [["â", "a"], ["î", "i"], ["û", "u"], [":", " "], ["(", " "], [")", " "], [",", " "], [".", " "], ["'", ""], ["’", ""], ["/", " "], ["–", " "], ["—", " "], ["ou", "o"], ["uu", "u"], ["oo", "o"]]:
		s = s.replace(r[0], r[1])
	return s


## Kaç harf farklı (sınırı aşınca durur); yan yana iki harfin yer değiştirmesi tek hata
static func _fark(a: String, b: String, sinir: int) -> int:
	if absi(a.length() - b.length()) > sinir: return sinir + 1
	var pp := []
	var p := range(b.length() + 1)
	for i in a.length():
		var c := [i + 1]
		var enaz := i + 1
		for k in b.length():
			var v: int = mini(mini(int(p[k + 1]) + 1, int(c[k]) + 1), int(p[k]) + (0 if a[i] == b[k] else 1))
			if i > 0 and k > 0 and a[i] == b[k - 1] and a[i - 1] == b[k]: v = mini(v, int(pp[k - 1]) + 1)
			c.append(v)
			enaz = mini(enaz, v)
		if enaz > sinir: return sinir + 1
		pp = p
		p = c
	return int(p[b.length()])


## Yazılanı kelimelere ayır; "b rütbe", "rank s", "s-rank" rütbe şartı olur
static func coz(q: String) -> Dictionary:
	var ws: Array = Array(sade(q).split(" ", false))
	var rut := ""
	for i in ws.size():
		if ws[i] in ["rutbe", "rutbeli", "rank", "sinif", "seviye"]:
			for k in [i - 1, i + 1]:
				if k >= 0 and k < ws.size() and RUTBE.has(String(ws[k]).to_upper()):
					rut = String(ws[k]).to_upper()
					ws[k] = ""
					ws[i] = ""
					break
	return {"ws": ws.filter(func(w): return w != ""), "rut": rut}


## Uygunluk puanı (0 = eşleşmez). Her kelime bir yerde geçmeli; ad en değerli, açıklama en az.
static func puan(r: Dictionary, j: Dictionary, c: Dictionary, yakin: bool) -> float:
	if c["rut"] != "" and String(j.get("canon_rank", "")) != c["rut"]: return 0.0
	var ws: Array = c["ws"]
	if ws.is_empty(): return 1.0
	var tam := " ".join(ws)
	var top := 0.0
	if r["ad"] == tam or r["ad"].begins_with(tam + " "): top += 200.0
	elif (" " + r["ad"]).contains(" " + tam): top += 120.0
	elif tam.length() >= 4 and r["bit"].contains(tam.replace(" ", "")): top += 90.0   # "kagebunshin" = kage bunshin
	if ws.size() == 1 and tam.length() <= 2: top = 0.0
	if top > 0.0: return top + 10.0 / maxf(1.0, String(r["ad"]).length())
	for w in ws:
		var p := 0.0
		if w.length() <= 2:   # "su", "ay": başka kelimenin başı değil, kelimenin kendisi
			for a in [["ad", 60.0], ["et", 50.0], ["an", 35.0], ["ac", 10.0]]:
				if (" " + String(r[a[0]]) + " ").contains(" " + w + " "): p = maxf(p, a[1])
			if p <= 0.0 and ws.size() == 1 and (" " + r["ad"]).contains(" " + w): p = 20.0
		elif (" " + r["ad"]).contains(" " + w): p = 60.0
		elif w.length() >= 3 and r["ad"].contains(w): p = 40.0
		elif (" " + r["an"]).contains(" " + w): p = 35.0
		elif r["et"].contains(" " + w): p = 30.0
		elif w.length() >= 3 and (" " + r["ac"]).contains(" " + w): p = 10.0
		elif w.length() >= 5 and r["ac"].contains(w): p = 5.0
		elif yakin and w.length() >= 4:
			var sn := 1 if w.length() < 7 else 2
			for k in r["kel"]:
				var d := _fark(w, k, sn)
				if d > sn and w.length() >= 5 and k.length() > w.length() and _fark(w, k.left(w.length()), 1) <= 1: d = sn + 1
				if d <= sn + 1 and (d <= sn or k.length() > w.length() and w.length() >= 5 and _fark(w, k.left(w.length()), 1) <= 1): p = maxf(p, 28.0 - 6.0 * d)
		if p <= 0.0:
			if not yakin or ws.size() < 2: return 0.0
			top -= 100.0   # kelimelerden biri tutmadı: hiç tam eşleşme yoksa en çok tutanlar gösterilir
			continue
		top += p
	return maxf(top, 0.0) if not yakin else (top + 1.0 / maxf(1.0, String(r["ad"]).length()) if top > -100.0 * (ws.size() - 1) + 1.0 else 0.0)


static func secenek(k: String) -> Array:
	match k:
		"durum": return DURUM
		"kat": return dallar().map(func(r): return r[1])
		"doga": return M().JUTSU_ELEMS.map(func(r): return r[1])
		"tur": return ["Hepsi"] + TUR.map(func(r): return r[1])
		"etki": return ["Hepsi"] + ETKI.map(func(r): return r[1])
		"menzil": return MENZIL.map(func(r): return r[1])
		"rutbe": return RUT
		"yer": return ["Hepsi"] + KAYNAK.map(func(r): return r[1])
		"koy": return ["Hepsi"] + koyler().map(func(v): return String(Game.village(v).get("name", v)))
		"klan": return ["Hepsi"] + klanlar().map(func(c): return ClanWorld.clan_name(c))
		"muhur": return MUHUR
		"sira": return SIRA
	return ["Hepsi"]


static func koyler() -> Array:
	var o := []
	for r in dizin().values():
		for v in r["koy"]:
			if not v in o: o.append(v)
	o.sort_custom(func(a, b): return String(Game.village(a).get("name", a)) < String(Game.village(b).get("name", b)))
	return o


static func klanlar() -> Array:
	var o := []
	for r in dizin().values():
		for c in r["kl"]:
			if not c in o: o.append(c)
	o.sort_custom(func(a, b): return sade(ClanWorld.clan_name(a)) < sade(ClanWorld.clan_name(b)))
	return o


static func secili(k: String) -> int:
	return int(f.get(k, 0))


static func sayisi() -> int:
	return f.keys().filter(func(k): return k != "sira" and int(f[k]) > 0).size()


## Süzgeçlere uyuyor mu. L: önden çözülmüş seçimler (her teknikte yeniden aranmasın)
static func _uyar(jid: String, j: Dictionary, r: Dictionary, L: Dictionary, bilinen: Dictionary) -> bool:
	if L["kat"] != "" and String(j.get("category", "")) != L["kat"]: return false
	if L["doga"] == "yok":
		if not r["els"].is_empty(): return false
	elif L["doga"] != "" and not L["doga"] in r["els"]: return false
	if L["tur"] != "" and r["tur"] != L["tur"]: return false
	if L["etki"] != "" and not L["etki"] in r["efk"]: return false
	if L["menzil"] != "" and not r["mz"].contains(L["menzil"]): return false
	if L["rutbe"] != "" and String(j.get("canon_rank", "")) != L["rutbe"]: return false
	if L["yer"] != "" and r["ky"] != L["yer"]: return false
	if L["koy"] != "" and not L["koy"] in r["koy"]: return false
	if L["klan"] != "" and not L["klan"] in r["kl"]: return false
	var mh: int = (j.get("seals", []) as Array).size()
	match secili("muhur"):
		1: if mh > 0: return false
		2: if mh < 1 or mh > 3: return false
		3: if mh < 4: return false
	match secili("durum"):
		1: if not bilinen.has(jid): return false
		2: if bilinen.has(jid): return false
		3: if bilinen.has(jid) or Progress.can_learn(jid) != "": return false
		4:
			for e in r["els"]:
				if not Progress.has_nature(String(e)): return false
	return true


## Sonuç: {"var": kapsamdaki eşleşmeler, "dis": kapsam dışında kalan eşleşmeler, "yakin": harf hatası bağışlandı mı}
static func ara(q: String, kapsam: Array, bilinen_l: Array, disari: bool) -> Dictionary:
	var D := dizin()
	var bilinen := {}
	for b in bilinen_l: bilinen[String(b)] = true
	var ic := {}
	for b in kapsam: ic[String(b)] = true
	var al := func(tablo: Array, k: String) -> String: return "" if secili(k) == 0 else String(tablo[secili(k) - 1][0])
	var kats: Array = dallar()
	var kv := koyler() if secili("koy") > 0 else []
	var kk := klanlar() if secili("klan") > 0 else []
	var L := {"kat": String(kats[secili("kat")][0]), "doga": String(M().JUTSU_ELEMS[secili("doga")][0]), "tur": al.call(TUR, "tur"), "etki": al.call(ETKI, "etki"),
		"menzil": String(MENZIL[secili("menzil")][0]), "rutbe": "" if secili("rutbe") == 0 else RUT[secili("rutbe")], "yer": al.call(KAYNAK, "yer"),
		"koy": "" if kv.is_empty() else String(kv[secili("koy") - 1]), "klan": "" if kk.is_empty() else String(kk[secili("klan") - 1])}
	var c := coz(q)
	var aday := []
	for jid in D:
		if not disari and not ic.has(jid): continue
		if _uyar(String(jid), Data.jutsu[jid], D[jid], L, bilinen): aday.append(jid)
	var P := {}
	var yakin := false
	for tur in 2:
		for jid in aday:
			var p := puan(D[jid], Data.jutsu[jid], c, tur == 1)
			if p != 0.0: P[jid] = p
		if tur == 1 and not P.is_empty():   # yalnız en yakınlar
			var enb: float = P.values().max()
			for k in P.keys():
				if P[k] < enb - 7.0: P.erase(k)
		if not P.is_empty(): break
		yakin = true   # hiç yok: harf hatasıyla bir daha
	var iq := P.keys().filter(func(k): return ic.has(k))
	var ds := P.keys().filter(func(k): return not ic.has(k))
	return {"var": sirala(iq, P, q, kapsam), "dis": sirala(ds, P, q, []), "yakin": yakin and not P.is_empty()}


static func sirala(ids: Array, P: Dictionary, q: String, dogal: Array) -> Array:
	var s := secili("sira")
	if s == 0 and q.strip_edges() == "" and not dogal.is_empty():
		var v := {}
		for k in ids: v[k] = true
		return dogal.filter(func(k): return v.has(String(k)))   # arama yokken öğrenme sırası bozulmaz
	var K := {}
	for id in ids:
		var j: Dictionary = Data.jutsu[id]
		var ad := sade(String(j.get("name", id)))
		var rk := int(RUTBE.get(String(j.get("canon_rank", "")), -1))
		var v := 0.0
		match s:
			0: v = -float(P[id])
			2: v = -rk
			3: v = float(j.get("level", 1))
			4: v = -float(M()._jutsu_dmg(j))
			5: v = float(LazyFx.g("Stats").tai_stamina_cost(j) if LazyFx.g("Stats").is_taijutsu(j) else PlayerCombat.jutsu_cost(j))
			6: v = float(Combat.jutsu_cd(j))
		K[id] = [v, ad]
	ids.sort_custom(func(a, b): return K[a][1] < K[b][1] if is_equal_approx(K[a][0], K[b][0]) else K[a][0] < K[b][0])
	return ids


# ------------------------------------------------------------------ görünüm
## ◀ seçili değer ▶; değere tıklayınca bütün seçenekler liste olarak açılır
static func secici(ad: String, labels: Array, idx: int, cb: Callable, w := 176) -> Control:
	var v = U().vbox(1)
	v.add_child(U().label(LazyFx.g("Lang").upper(T(ad)), 11, U().GOLD if idx == 0 else U().ACCENT, HORIZONTAL_ALIGNMENT_LEFT, true))
	var h = U().hbox(3)
	v.add_child(h)
	idx = clampi(idx, 0, labels.size() - 1)
	var ok := func(t: String, d: int) -> Button:
		var b: Button = M()._arrow_btn(t, func():
			Sfx.play("click")
			cb.call(posmod(idx + d, labels.size())))
		b.custom_minimum_size = Vector2(30, 34)
		return b
	h.add_child(ok.call("◀", -1))
	var m := Button.new()
	m.text = T(String(labels[idx]))
	m.clip_text = true
	m.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	m.custom_minimum_size = Vector2(w, 34)
	m.add_theme_font_size_override("font_size", 14)
	m.add_theme_font_override("font", U().font(true))
	for st in ["normal", "hover", "pressed", "focus"]:
		m.add_theme_stylebox_override(st, U()._box(Color(U().ACCENT, 0.22) if idx > 0 else Color(1, 1, 1, 0.1 if st == "hover" else 0.045), Color(1, 1, 1, 0.14), 1, 4, 6))
	m.add_theme_color_override("font_color", U().CREAM)
	m.pressed.connect(func():
		var pm := PopupMenu.new()
		pm.theme = U().theme()
		pm.max_size = Vector2i(420, 520)
		pm.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
		for i in labels.size():
			pm.add_radio_check_item(T(String(labels[i])), i)
			pm.set_item_checked(i, i == idx)
		m.add_child(pm)
		pm.id_pressed.connect(func(i): cb.call(i))
		pm.popup_hide.connect(pm.queue_free)
		var r := m.get_screen_position()
		pm.popup(Rect2i(Vector2i(r + Vector2(0, m.size.y + 2)), Vector2i(int(m.size.x), 0))))
	h.add_child(m)
	h.add_child(ok.call("▶", 1))
	return v


## Sol sütunun üst kısmı: arama + süzgeçler + sonuç ızgarası. O = {main, picked, learned, acik, klan, klan_ad, gizli: Callable}
static func kur(left: Control, O: Dictionary) -> void:
	var MM = M()
	var ust = U().hbox(10)
	left.add_child(ust)
	var le := LineEdit.new()
	le.name = "JutsuAra"
	le.placeholder_text = "Jutsu ara: ad, doğa, köy, klan, tür, etki..."
	le.text = MM._jf_text
	le.clear_button_enabled = true
	le.custom_minimum_size = Vector2(240, 44)
	le.add_theme_font_size_override("font_size", 18)
	le.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	le.size_flags_vertical = Control.SIZE_SHRINK_END
	ust.add_child(le)
	var kaps := HBoxContainer.new()
	ust.add_child(kaps)
	var sz := HFlowContainer.new()
	sz.add_theme_constant_override("h_separation", 12)
	sz.add_theme_constant_override("v_separation", 6)
	left.add_child(sz)
	var bilgi = U().hbox(10)
	left.add_child(bilgi)
	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	left.add_child(sc)
	var gv = U().vbox(12)
	gv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(gv)
	var X := {}   # karşılıklı çağrılan işlevler
	X["listele"] = func() -> void: _listele(O, bilgi, sc, gv, X)
	X["suz"] = func() -> void: _suzgecler(O, kaps, sz, X)
	X["yenile"] = func(bas := true) -> void:
		if bas: MM._jf_page = 0
		if not X.is_empty() and is_instance_valid(sz):
			X["suz"].call()
			X["listele"].call()
			if bas: sc.scroll_vertical = 0
	X["le"] = le
	var bek := Timer.new()
	bek.one_shot = true
	bek.wait_time = 0.16
	bek.process_mode = Node.PROCESS_MODE_ALWAYS
	left.add_child(bek)
	bek.timeout.connect(func(): X["yenile"].call())
	le.text_changed.connect(func(t):
		MM._jf_text = t
		bek.start())
	le.text_submitted.connect(func(_t):
		bek.stop()
		X["yenile"].call())
	left.tree_exiting.connect(func(): X.clear())   # işlevler birbirini tutmasın
	X["suz"].call()
	X["listele"].call()


static func _bosalt(n: Node) -> void:
	for c in n.get_children():
		n.remove_child(c)
		c.queue_free()


static func _suzgecler(O: Dictionary, kaps: Control, sz: Control, X: Dictionary) -> void:
	_bosalt(kaps)
	_bosalt(sz)
	var MM = M()
	var km := ["learned", "all"]
	var kl := [T("Öğrendiklerim (%d)") % O["acik"].size(), T("Jutsu Kitabı (%d)") % dizin().size()]
	if not O["klan"].is_empty():
		km.append("clan")
		kl.append(T("%s Teknikleri (%d)") % [O["klan_ad"], O["klan"].size()])
	kaps.add_theme_constant_override("separation", 10)
	kaps.add_child(secici("Nerede", kl, maxi(0, km.find(MM._jf_mode)), func(i):
		MM._jf_mode = km[i]
		(X["yenile"] as Callable).call_deferred(), 190))
	var n := sayisi()
	var ab: Button = U().button((T("Süzgeçler (%d)") % n if n > 0 else T("Süzgeçler")) + ("  ▲" if acik else "  ▼"), func():
		acik = not acik
		(X["suz"] as Callable).call_deferred(), 150)
	ab.custom_minimum_size.y = 36
	ab.size_flags_vertical = Control.SIZE_SHRINK_END
	kaps.add_child(ab)
	var satir := [["kat", "Dal"], ["doga", "Doğa"], ["rutbe", "Rütbe"]]
	if acik:
		satir += [["tur", "Tür"], ["etki", "Etki"], ["durum", "Durum"], ["yer", "Nereden öğrenilir"], ["koy", "Köy"], ["klan", "Klan"], ["menzil", "Menzil"], ["muhur", "Mühür sayısı"]]
	satir.append(["sira", "Sıralama"])
	for s in satir:
		var k: String = s[0]
		sz.add_child(secici(s[1], secenek(k), secili(k), func(i):
			f[k] = i
			(X["yenile"] as Callable).call_deferred(), 128))
	if MM._jf_mode == "learned" and O["gizli_n"] > 0:
		sz.add_child(secici("Liste", ["Gizliler hariç", "Hepsi", T("Gizlenenler (%d)") % O["gizli_n"]], MM._jf_gizli, func(i):
			MM._jf_gizli = i
			(X["yenile"] as Callable).call_deferred(), 128))


static func _listele(O: Dictionary, bilgi: Control, sc: ScrollContainer, gv: Control, X: Dictionary) -> void:
	_bosalt(bilgi)
	_bosalt(gv)
	var MM = M()
	var q: String = MM._jf_text
	var suzgec := q.strip_edges() != "" or sayisi() > 0
	var kapsam: Array = O["acik"] if MM._jf_mode == "learned" else (O["klan"] if MM._jf_mode == "clan" else dizin().keys())
	var S := ara(q, kapsam, O["learned"], suzgec and MM._jf_mode != "all")
	var v: Array = S["var"]
	if MM._jf_mode == "learned" and q.strip_edges() == "" and MM._jf_gizli != 1:
		v = v.filter(func(k): return O["gizli"].call(k) == (MM._jf_gizli == 2))
	var tum: Array = v + S["dis"]
	var sayfa := maxi(1, int(ceil(tum.size() / float(PER))))
	MM._jf_page = clampi(MM._jf_page, 0, sayfa - 1)
	var yz := T("%d teknik") % tum.size()
	if not S["dis"].is_empty():
		yz = T("%d sonuç  •  %d tanesi bu listede, %d tanesi Jutsu Kitabı'nda") % [tum.size(), v.size(), S["dis"].size()]
	if S["yakin"]: yz += "  •  " + T("tam eşleşme yok, en yakınlar gösteriliyor")
	var bl = U().label(yz, 14, U().MUTED)
	bl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bl.clip_text = true
	bilgi.add_child(bl)
	if suzgec:
		var tb: Button = U().button("Aramayı temizle", func():
			var s0 := secili("sira")
			f.clear()
			f["sira"] = s0
			MM._jf_text = ""
			if is_instance_valid(X.get("le")): X["le"].text = ""
			(X["yenile"] as Callable).call_deferred(), 150)
		tb.custom_minimum_size.y = 32
		bilgi.add_child(tb)
	if sayfa > 1:
		var git := func(d: int) -> void:
			MM._jf_page = posmod(MM._jf_page + d, sayfa)
			(func():
				X["yenile"].call(false)
				if is_instance_valid(sc): sc.scroll_vertical = 0).call_deferred()
		for a in [["◀", -1], ["", 0], ["▶", 1]]:
			if a[1] == 0:
				bilgi.add_child(U().label(T("Sayfa %d / %d") % [MM._jf_page + 1, sayfa], 14, U().CREAM))
			else:
				var b: Button = MM._arrow_btn(a[0], func(): git.call(a[1]))
				b.custom_minimum_size = Vector2(34, 32)
				bilgi.add_child(b)
	if tum.is_empty():
		var bos = U().label("Henüz bir jutsu bilmiyorsun. Akademi hocanla konuş!" if O["learned"].is_empty() and not suzgec else "Bu aramaya uyan teknik yok. Bir süzgeci kaldır ya da başka bir kelime dene: ateş duvar, su b rütbe, Uchiha, sersemletir.", 16, U().MUTED)
		bos.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		gv.add_child(bos)
		return
	var bas: int = MM._jf_page * PER
	var grid: HFlowContainer = null
	for i in range(bas, mini(tum.size(), bas + PER)):
		if grid == null or i == v.size():
			if i >= v.size() and MM._jf_mode != "all":
				gv.add_child(U().header("Jutsu Kitabı'ndan (bu listede olmayanlar)", 17))
			grid = HFlowContainer.new()
			grid.add_theme_constant_override("h_separation", 12)
			grid.add_theme_constant_override("v_separation", 12)
			grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			gv.add_child(grid)
		var jid := String(tum[i])
		var card: Button = MM._jutsu_card(jid, jid == O["picked"], func(): MM.ninja_menu(O["main"], "jutsu", jid))
		if jid in O["learned"]:
			card.set_drag_forwarding(func(_at):
				card.set_drag_preview(MM._jutsu_drag_preview(jid))
				return {"jutsu": jid, "from_slot": -1}, Callable(), Callable())
		else:
			card.modulate = Color(1, 1, 1, 0.62)
			var ky := _bul(KAYNAK, String(dizin()[jid]["ky"]))
			if not ky.is_empty():
				var kyl = U().label(ky[1], 12, U().GOLD)
				kyl.position = Vector2(66, 66)
				kyl.size = Vector2(150, 18)
				kyl.clip_text = true
				card.add_child(kyl)
		grid.add_child(card)
