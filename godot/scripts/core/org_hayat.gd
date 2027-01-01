extends RefCounted
## Örgütün içi (2026-12-25 kullanıcı: "gerçek bir örgüt yönetiyor hissi olsun"): sağ kol, üye görevleri, bağlılık, ücret, toplantı ve kararlar,
## köylerdeki ajanlar, sığınağa baskın. Dışarıdaki işler OrgSefer'de. Üyeler dünyanın gerçek ninjalarıdır (WorldPeople).
## Kayıt: porg = {sagkol, rapor, karar, karar_t, baskin, ajan {köy: {id, t, yakalandi}}, haber [..], pay, siginan [..], anma [..]}
const GOREV := {
	"akinci": ["Akıncı", "Seferde önde gider: takımın gücüne kendi gücünün onda biri kadar ekler."],
	"nobetci": ["Nöbetçi", "Kapıyı tutar, yolu kollar: baskın haberi daha erken gelir."],
	"sifaci": ["Şifacı", "Yaralıların başında durur: iki kat çabuk ayağa kalkarlar."],
	"egitmen": ["Eğitmen", "Her gün kendinden zayıf üyeleri çalıştırır, güçlendirir."],
	"ulak": ["Ulak", "Köy köy dolaşır: her gün dışarıdan bir haber getirir."],
}
const PAY := [["Üyelere az (%15)", 0.15, -2], ["Hakça (%35)", 0.35, 2], ["Üyelere bol (%55)", 0.55, 5]]
const GUN := 300.0         # dünya saati sn: örgütün bir günü (PlayerOrg.TICK ile aynı)
const BASKIN_HABER := 240.0
const BASKIN_NOBET := 420.0
## Konuşma huyu kişinin kimliğinden (hep aynı kişi aynı huyda)
const HUY := ["ates", "sakin", "alayci", "sadik"]

static var _baskin := {}   # sahnedeki baskın: {"nodes"}
static var _ajan_npc := {} # köy -> sahnedeki ajan (Villager)
static var _t := 0.0


static func PO():
	return LazyFx.g("PlayerOrg")


static func OS_():
	return LazyFx.g("OrgSefer")


static func D() -> Dictionary:
	return PO().D()


static func L():
	return LazyFx.g("Lang")


static func huy(p: Dictionary) -> String:
	return HUY[absi(hash(String(p["id"]))) % HUY.size()]


static func gorev(p: Dictionary) -> String:
	return String(p.get("porg_gorev", "akinci"))


static func gorev_ver(p: Dictionary, g: String) -> void:
	p["porg_gorev"] = g


static func olan(g: String) -> Array:
	return PO().members().filter(func(p): return gorev(p) == g and not WorldDay.hurt(p))


static func sagkol() -> Dictionary:
	var p: Dictionary = WorldPeople.get_p(String(D().get("sagkol", "")))
	return p if not p.is_empty() and WorldPeople.alive(p) and p.get("porg", false) else {}


# ------------------------------------------------------------------ sığınak salonu
## Interiors._rogue_hideout çağırır: üyeler sırada dizilmez; herkes işinin başında. [F] ile konuşulur.
static func oda_kur(I) -> void:
	var gezen: Array = OS_()._mesgul_ids()
	var sk := sagkol()
	var ms: Array = PO().members().filter(func(p): return not String(p["id"]) in gezen and not LazyFx.g("Friends").takimda(p))
	var ranza := 0
	var bos := 0
	# ateş başı, erzak rafı, ranza önü, ilan panosu, salon ortası
	const YER := [[5.4, 27.6, 220.0], [-5.4, 16.2, 40.0], [6.2, 30.5, -90.0], [4.6, 41.0, 160.0], [-3.4, 34.0, 120.0], [2.6, 17.4, 200.0], [6.0, 20.0, -60.0]]
	for p in ms:
		var pid := String(p["id"])
		var lk: Dictionary = WorldPeople.look_of(p).duplicate()
		lk["whole"] = true
		var ad := String(p["name"])
		var x := 0.0
		var z := 0.0
		if WorldDay.hurt(p):
			x = 12.0   # alt ranza
			z = 12.2 + 2.95 * (ranza % 5)
			ranza += 1
			I.person("patient", x, z, -90.0, ad, _sozler(p), {"look_extra": lk, "y": 0.45})
		elif not sk.is_empty() and pid == String(sk["id"]):
			x = 1.9
			z = 14.9
			I.person("guard", x, z, 0.0, "%s\n%s" % [ad, L().t("Sağ kolun")], _sozler(p), {"look_extra": lk})
		elif gorev(p) == "nobetci":
			x = -1.6
			z = 5.2
			I.person("guard", x, z, 0.0, ad, _sozler(p), {"look_extra": lk})
		elif gorev(p) == "sifaci":
			x = 9.8
			z = 14.0
			I.person("guard", x, z, 90.0, ad, _sozler(p), {"look_extra": lk})
		else:
			if bos >= YER.size():
				continue
			var y: Array = YER[bos]
			bos += 1
			x = float(y[0])
			z = float(y[1])
			I.person("spar" if gorev(p) == "egitmen" else "guard", x, z, float(y[2]), ad, _sozler(p), {"look_extra": lk})
		I.act(x, z, 1.9, "porg_uye", L().t("[F] %s ile konuş") % ad, {"pid": pid})
	for sid in D().get("siginan", []):   # sığınanlar (Kakurega): örgüte üye değil, burada yaşar
		var sp: Dictionary = WorldPeople.get_p(String(sid))
		if not sp.is_empty() and WorldPeople.alive(sp) and bos < YER.size():
			var sy: Array = YER[bos]
			bos += 1
			I.person("sitter", float(sy[0]), float(sy[1]), float(sy[2]), String(sp["name"]), ["Burada ilk kez bütün gece uyudum.", "Size bir borcum var; nasıl ödeyeceğimi bilmiyorum."], {"look_extra": WorldPeople.look_of(sp), "floor_sit": true})


static func _sozler(p: Dictionary) -> Array:
	if WorldDay.hurt(p):
		return ["Yarın ayaktayım. Öbür gün de olabilir.", "Beni taşıyan sendin, değil mi?"]
	if OS_().bag(p) < 25:
		return ["...", "Payımı ne zaman göreceğim?", "Bazıları burada bedavaya kan döküyor."]
	return {"ates": ["Yeni iş var mı? Oturmaktan paslandım.", "Bir dahakine en öne ben geçerim."],
		"sakin": ["Dışarısı sessiz. Sessizlik iyi değildir.", "Bıçağımı biledim, dualarımı ettim."],
		"alayci": ["Şef geldi, herkes çalışıyormuş gibi yapsın.", "Bu çorbayı düşmana içirsek savaş biter."],
		"sadik": ["Sen nereye, biz oraya.", "Bu sancağın altında ilk kez evimde gibiyim."]}[huy(p)]


## Kapıdan girince: sağ kolun günün özetini yüzüne anlatır (yoksa en eski üye)
static func karsila() -> void:
	var d := D()
	var rp: Array = d.get("rapor", [])
	var kr: Dictionary = d.get("karar", {})
	if rp.is_empty() and kr.is_empty():
		return
	var p := sagkol()
	if p.is_empty():
		var ms: Array = PO().members()
		if ms.is_empty():
			return
		p = ms[0]
	var s: Array = [L().t("\"Hoş geldin şef.\"")]
	for r in rp.slice(-3):
		var kim: String = ", ".join(PackedStringArray(r["kim"]))
		if r["ok"]:
			s.append(L().t("\"%s işi tamam. %s sağ salim döndü, kasaya %d Ryō girdi.\"") % [L().t(String(r["ad"])), kim if kim != "" else L().t("Takım"), int(r["kasa"])])
		else:
			s.append(L().t("\"%s işi olmadı. Bunu saklamayacağım; adamların başı önde.\"") % L().t(String(r["ad"])))
	d["rapor"] = []
	var yarali: Array = PO().members().filter(func(q): return WorldDay.hurt(q))
	if not yarali.is_empty():
		s.append(L().t("\"%s ranzada yatıyor. Yanına uğrarsan sevinir.\"") % ", ".join(PackedStringArray(yarali.map(func(q): return String(q["name"])))))
	var kus: Array = PO().members().filter(func(q): return OS_().bag(q) < 30)
	if not kus.is_empty():
		s.append(L().t("\"%s huzursuz. Geceleri ayrı oturuyor.\"") % String(kus[0]["name"]))
	if d.has("baskin"):
		s.append(L().t("\"Ve kötü haber: %s peşimizde, yola çıkmışlar.\"") % (String(d["baskin"]["ad"]) if d["baskin"].has("ad") else WorldPeople.vname(String(d["baskin"]["vid"]))))
	var o := []
	if not kr.is_empty():
		s.append(L().t("\"Bir de senin karar vermen gereken bir şey var.\""))
		o.append({"label": L().t("Herkesi masaya çağır"), "cb": toplanti})
	o.append({"label": L().t("Eline sağlık. Dağılabilirsiniz."), "cb": func(): pass})
	Hud.dialog(String(p["name"]), "\n".join(PackedStringArray(s)), o)


# ------------------------------------------------------------------ üyeyle konuşma
static func konus(pid: String) -> void:
	var p: Dictionary = WorldPeople.get_p(pid)
	if p.is_empty():
		return
	var b: int = OS_().bag(p)
	var hal: String = L().t("Sana canını verir.") if b >= 80 else (L().t("Sana güveniyor.") if b >= 50 else (L().t("Aklı başka yerde.") if b >= 25 else L().t("Gitmeyi düşünüyor.")))
	var o := []
	if not WorldDay.hurt(p):
		if String(sagkol().get("id", "")) != pid:
			o.append({"label": L().t("Sağ kolum sen olacaksın"), "cb": func():
				D()["sagkol"] = pid
				OS_().bag(p, 10)
				Hud.dialog(String(p["name"]), L().t("\"Ben mi? ...Sen yokken buraya kimse dokunamaz. Söz.\""), [])})
		o.append({"label": L().t("Görevini değiştir (şimdi: %s)") % L().t(String(GOREV[gorev(p)][0])), "cb": func(): _gorev_sec(pid)})
	o.append({"label": L().t("Kasadan kese ver (500 Ryō)"), "cb": func():
		if int(D().get("funds", 0)) < 500:
			Hud.dialog(String(p["name"]), L().t("\"Kasa boş, biliyorum. Lafın yeter şimdilik.\""), [])
			return
		D()["funds"] = int(D()["funds"]) - 500
		OS_().bag(p, 8)
		Sfx.play("coin")
		Hud.dialog(String(p["name"]), {"ates": L().t("\"Bununla yeni bir kılıç alacağım. İlk düşmanı sana adarım.\""), "sakin": L().t("\"Köydeki anneme yollarım. Sağ ol.\""),
			"alayci": L().t("\"Rüşvet mi bu? Kabul ediyorum.\""), "sadik": L().t("\"Para için burada değilim. Ama teşekkür ederim.\"")}[huy(p)], [])})
	o.append({"label": L().t("Silah ver..."), "cb": func(): LazyFx.g("Friends").weapon_dialog(String(p["name"]), p, func(): pass)})
	o.append({"label": L().t("İşine dön"), "cb": func(): pass})
	Hud.dialog(String(p["name"]), "%s\n\n%s" % [L().t("\"%s\"") % L().t(String(_sozler(p).pick_random())), L().t("Güç %d    Bağlılık %d / 100: %s") % [int(p["level"]), b, hal] + ("\n" + L().t("Kendini senden güçlü görüyor: her gün biraz daha soğuyor.") if LazyFx.g("OrgAlim").boyun_egmez(p) else "")], o)


static func _gorev_sec(pid: String) -> void:
	var p: Dictionary = WorldPeople.get_p(pid)
	var o := []
	for g in GOREV:
		var g2: String = g
		o.append({"label": L().t(String(GOREV[g][0])), "tip": L().t(String(GOREV[g][1])), "cb": func():
			gorev_ver(p, g2)
			Hud.msg(L().t("%s artık: %s") % [String(p["name"]), L().t(String(GOREV[g2][0]))], Color(0.85, 0.9, 1.0))})
	Hud.dialog(String(p["name"]), L().t("\"Ne iş verirsen yaparım.\""), o)


# ------------------------------------------------------------------ kararlar: toplantı masası
## Sıradaki mesele: dünyanın o anki hâlinden doğar. {tur, a, b, ...}
static func _karar_uret() -> Dictionary:
	var ms: Array = PO().members().filter(func(p): return not WorldDay.hurt(p))
	if ms.size() < 2:
		return {}
	var hav := []
	ms.sort_custom(func(a, b): return OS_().bag(a) < OS_().bag(b))
	if OS_().bag(ms[0]) < 40 and int(D().get("funds", 0)) > 2000:
		hav.append({"tur": "calinti", "a": String(ms[0]["id"]), "miktar": int(int(D()["funds"]) * 0.2)})
	hav.append({"tur": "kavga", "a": String(ms[0]["id"]), "b": String(ms[1]["id"])})
	for p in ms:
		if not WorldPeople.is_rogue(p) or String(p.get("village", "")) == "":
			continue
		hav.append({"tur": "aile", "a": String(p["id"]), "vid": String(p["village"])})
		break
	if not Orgs.random_orgs().is_empty():
		hav.append({"tur": "rakip", "ad": String(Orgs.random_orgs()[0]["name"]), "miktar": 2000 + OS_().un() * 10})
	for v in WorldPeople.MAJOR:
		for w in LazyFx.g("WorldRelations").wars_of(v):
			var dv: String = w if w is String else LazyFx.g("WorldRelations").other(String(w), v)
			hav.append({"tur": "savas", "vid": v, "dusman": dv, "miktar": 8000})
			break
	return hav.pick_random()


static func _soz(p: Dictionary, metin: String) -> String:
	return "%s: \"%s\"" % [String(p.get("name", "?")), L().t(metin)]


## Üyeler masanın çevresine oturur, iki kişi ayrı görüş söyler, kararı sen verirsin; karar bağlılıkları oynatır
static func toplanti() -> void:
	var kr: Dictionary = D().get("karar", {})
	if kr.is_empty():
		Hud.dialog(String(D()["name"]), L().t("Masada konuşulacak bir mesele yok. Herkes işinin başında."), [])
		return
	await _masaya_otur()
	var ms: Array = PO().members()
	var a: Dictionary = WorldPeople.get_p(String(kr.get("a", "")))
	var b: Dictionary = WorldPeople.get_p(String(kr.get("b", "")))
	var baska: Array = ms.filter(func(p): return String(p["id"]) != String(kr.get("a", "")) and String(p["id"]) != String(kr.get("b", "")))
	var s1: Dictionary = baska[0] if baska.size() > 0 else ms[0]
	var s2: Dictionary = baska[1] if baska.size() > 1 else ms[-1]
	match String(kr["tur"]):
		"calinti":
			_mesele(L().t("Kasada %d Ryō eksik. Herkes %s'ye bakıyor.") % [int(kr["miktar"]), String(a["name"])] + "\n\n" + _soz(s1, "Bir kere çalan yine çalar. Kapıyı göster.") + "\n" + _soz(s2, "Neden yaptığını soran oldu mu?"), [
				[L().t("Herkesin önünde sor: neden?"), func():
					OS_().bag(a, 22)
					D()["funds"] = int(D()["funds"]) - int(kr["miktar"]) / 2
					return _soz(a, "Kardeşim hasta. Utandım, söyleyemedim. ...Yarısı duruyor, al.")],
				[L().t("Payından kes, konu kapansın"), func():
					OS_().bag(a, -6)
					return _soz(a, "...Anlaşıldı.")],
				[L().t("Örgütten at"), func():
					_ayril(a, false)
					for q in PO().members(): OS_().bag(q, 3)
					return _soz(s1, "Doğru olan buydu.")]])
		"kavga":
			_mesele(L().t("%s ile %s gece birbirine girmiş; biri öbürünü korkaklıkla suçluyor.") % [String(a["name"]), String(b["name"])] + "\n\n" + _soz(a, "O geri çekilmese kimse yaralanmazdı!") + "\n" + _soz(b, "Çekilmesem hepimiz ölürdük."), [
				[L().t("%s haklı") % String(a["name"]), func():
					OS_().bag(a, 10); OS_().bag(b, -14)
					return _soz(b, "Bunu aklımda tutacağım.")],
				[L().t("%s haklı") % String(b["name"]), func():
					OS_().bag(b, 10); OS_().bag(a, -14)
					return _soz(a, "Demek öyle.")],
				[L().t("Bir dahaki sefere ikiniz birlikte gideceksiniz"), func():
					OS_().bag(a, 4); OS_().bag(b, 4)
					D()["ikili"] = [String(a["id"]), String(b["id"])]
					return _soz(s1, "İşte buna şef derim.")]])
		"aile":
			var vn := WorldPeople.vname(String(kr["vid"]))
			_mesele(L().t("%s, %s'de kalan ailesinden mektup almış: köy, kaçağın ailesini sorguya çekiyor.") % [String(a["name"]), vn] + "\n\n" + _soz(s1, "Tuzak olabilir. Tam da bunu bekliyorlar.") + "\n" + _soz(s2, "Yarın sıra benim aileme gelir."), [
				[L().t("Onları oradan çıkaracağız"), func():
					OS_().bag(a, 30)
					for q in PO().members(): OS_().bag(q, 4)
					var o: Dictionary = OS_()._is("in", "B", Missions._near_spot(OS_()._koy_xy(String(kr["vid"])), 450, 800, true), "Aileyi kurtarma", "%s'nin ailesi köy dışındaki bir karakolda tutuluyor. Nöbetçileri dağıtın, onları çıkarın.", [String(a["name"])], {"kasa": 0})
					OS_().isler().append(o)
					return _soz(a, "Bunu ömrüm boyunca unutmam. İş panoda.")],
				[L().t("Para yolla, sınırdan geçirsinler (3000 Ryō)"), func():
					if int(D().get("funds", 0)) < 3000:
						OS_().bag(a, -6)
						return _soz(a, "Kasada o para yok, biliyorum...")
					D()["funds"] = int(D()["funds"]) - 3000
					OS_().bag(a, 16)
					return _soz(a, "Yola çıkmışlar bile. Sağ ol şef.")],
				[L().t("Yapabileceğimiz bir şey yok"), func():
					OS_().bag(a, -30)
					return L().t("%s masadan kalkıyor; kimse bir şey söylemiyor.") % String(a["name"])]])
		"rakip":
			_mesele(L().t("%s ulak yollamış: bu topraklarda iş yapan herkes onlara pay verirmiş. İstedikleri %d Ryō.") % [String(kr["ad"]), int(kr["miktar"])] + "\n\n" + _soz(s1, "Ulağın kulağını kesip geri yollayalım.") + "\n" + _soz(s2, "Daha hazır değiliz. Bu yıl öderiz, seneye onlar öder."), [
				[L().t("Öde"), func():
					D()["funds"] = maxi(0, int(D().get("funds", 0)) - int(kr["miktar"]))
					D()["un"] = maxi(0, OS_().un() - 15)
					return _soz(s1, "Köylerde bunu konuşacaklar.")],
				[L().t("Gelsinler de alsınlar"), func():
					D()["un"] = OS_().un() + 15
					D()["baskin"] = {"vid": "", "ad": String(kr["ad"]), "t": Aging.clock() + _uyari_sure(), "n": 5}
					return _soz(s1, "Kapıyı sağlamlaştırırım.")]])
		"savas":
			_mesele(L().t("%s ile %s savaşta. %s gizlice haber yolladı: %d Ryō karşılığı onların safında dövüşmemizi istiyorlar.") % [WorldPeople.vname(String(kr["vid"])), WorldPeople.vname(String(kr["dusman"])), WorldPeople.vname(String(kr["vid"])), int(kr["miktar"])] + "\n\n" + _soz(s1, "Büyük para. Büyük mezar.") + "\n" + _soz(s2, "Kazanan köyün bize borcu olur."), [
				[L().t("Kabul"), func():
					var o2: Dictionary = OS_()._is("in", "A", Missions._near_spot(OS_()._koy_xy(String(kr["dusman"])), 600, 1000, true), "Savaş sözleşmesi", "%s sınırındaki öncü kampı dağıtın.", [WorldPeople.vname(String(kr["dusman"]))], {"kasa": int(kr["miktar"])})
					OS_().isler().append(o2)
					return _soz(s2, "İş panoda. Yanımıza en iyileri alalım.")],
				[L().t("Bu bizim savaşımız değil"), func():
					for q in PO().members(): OS_().bag(q, 2)
					return _soz(s1, "Akıllıca.")]])
	D().erase("karar")
	D()["karar_t"] = Aging.clock() + GUN * randf_range(2.0, 4.0)


static func _mesele(metin: String, sec: Array) -> void:
	var o := []
	for s in sec:
		var cb: Callable = s[1]
		o.append({"label": String(s[0]), "cb": func():
			var cevap = cb.call()
			Hud.dialog(String(D()["name"]), String(cevap), [])
			Game.save_soon()})
	Hud.dialog(L().t("Toplantı"), metin, o)


## Salondaki üyeler masanın çevresine yürür / oturur (sahne: gerçek kişiler, 2 sn)
static func _masaya_otur() -> void:
	var I = Interiors.inst
	if I == null or I.inside != "rogue_hideout":
		return
	var adlar: Array = PO().members().filter(func(p): return not WorldDay.hurt(p)).map(func(p): return String(p["name"]))
	var i := 0
	for v in I.npcs:
		if not is_instance_valid(v) or not String(v.display_override).split("\n")[0] in adlar:
			continue
		var a := PI * (0.15 + 0.7 * i / maxf(1.0, adlar.size() - 1.0))
		var q: Vector3 = I.L(cos(a) * 2.7, 0.05, 13.5 + sin(a) * 2.3)
		v.home = q
		v.goal = q
		v.fixed_face = false
		i += 1
		if i >= 8:
			break
	await I.get_tree().create_timer(2.0).timeout


# ------------------------------------------------------------------ ücret, bağlılık, gün
static func pay_i() -> int:
	return clampi(int(D().get("pay", 1)), 0, PAY.size() - 1)


static func ucret() -> int:
	var s := 0.0
	for p in PO().members():
		s += float(p["level"]) * 2.0 + pow(maxf(0.0, float(p["level"]) - 100.0), 2.0) / 20.0   # usta ninja pahalıdır
	return int(s * (0.6 if yapi("ambar") else 1.0))   # ambar: karnı tok adam daha azına razı


# ------------------------------------------------------------------ sığınağın gelişimi (görünür yapılar)
const YAPI := {
	"kule": ["Gözcü kulesi", 6000, "Baskın haberi üç dakika daha erken gelir."],
	"ambar": ["Erzak ambarı", 5000, "Üyelerin karnı doyar: günlük ücret %40 azalır."],
	"talim": ["Talim yeri", 8000, "Senden zayıf her üye her gün biraz güçlenir."],
	"sifa": ["Şifa köşesi", 7000, "Yaralılar iki kat çabuk ayağa kalkar."],
}
## yapı -> avludaki yeri [sağ, ön, dönüş]
const YAPI_YER := {"kule": [-12.5, 15.0, 0.5], "ambar": [-13.4, 8.2, 1.2], "talim": [10.4, 18.6, -0.5]}


static func yapi(ad: String) -> bool:
	return ad in (D().get("yapi", []) as Array)


static func yapi_kur(ad: String) -> String:
	var f := int(YAPI[ad][1])
	var kasa := int(D().get("funds", 0))
	if kasa + int(Game.profile.get("ryo", 0)) < f:
		return L().t("Yeterli para yok (%d Ryō gerekli; kasa + cebin).") % f
	D()["funds"] = maxi(0, kasa - f)
	if f > kasa:
		Progress.add_ryo(-(f - kasa))
	(D().get_or_add("yapi", []) as Array).append(ad)
	for p in PO().members():
		OS_().bag(p, 3)
	if is_instance_valid(Orgs._hideout_node):   # avlu yeni hâliyle kurulur
		Orgs._hideout_node.queue_free()
		Orgs._hideout_node = null
	return L().t("%s kuruldu. Adamların etrafına toplanmış, birbirinin omzuna vuruyor.") % L().t(String(YAPI[ad][0]))


## Orgs._ensure_hideout çağırır: sancak + kurulan yapılar mağara ağzının önünde
static func avlu_kur(kok: Node3D, agiz: Vector3, fz: Vector3, fx: Vector3) -> void:
	if not PO().exists():
		return
	var PR = load("res://scripts/world/parsel.gd")
	var ters: Transform3D = kok.global_transform.affine_inverse()
	var koy := func(ad: String, x: float, z: float, a: float) -> void:
		var q: Vector3 = agiz + fx * x + fz * z
		q.y = Game.ground_height(q.x, q.z)
		PR.bosalt(q.x, q.z, 5.0)
		Orgs.hideout_model(kok, ad, ters * q, a, 200.0, 0.0)
	koy.call("og_sancak_%s_%s" % [String(D()["goal"]), String(D().get("renk", "kan"))], 2.4, 5.0, PI)
	for y in YAPI_YER:
		if yapi(String(y)):
			var k: Array = YAPI_YER[y]
			koy.call("og_" + String(y), float(k[0]), float(k[1]), float(k[2]))


## Salonun içindeki parçalar: şifa köşesi ranzaların başında, anma duvarı ateşin karşısında (ölen üyelerin adları tahtalarda)
static func salon_esya(I) -> void:
	if yapi("sifa"):
		_ic(I, "og_sifa", 9.6, 11.0, PI)
	var an: Array = D().get("anma", [])
	if an.is_empty():
		return
	_ic(I, "og_anma", 6.9, 36.6, -PI * 0.5)
	for i in mini(10, an.size()):
		var l := Label3D.new()
		l.text = String(an[an.size() - 1 - i]).replace(" ", "\n")
		l.font_size = 40
		l.pixel_size = 0.0022
		l.modulate = Color(0.16, 0.1, 0.06)
		l.outline_size = 0
		I.room.add_child(l)
		l.global_position = I.L(6.9 - 0.125, 1.72 - int(i / 5) * 0.68, 36.6 + (-1.2 + (i % 5) * 0.6))
		l.rotation.y = -PI * 0.5
	I.act(5.4, 36.6, 2.0, "porg_anma", L().t("[F] Anma duvarında dur"))


static func _ic(I, ad: String, x: float, d: float, a: float) -> void:
	var n: Node3D = (load("res://assets/world_bl/siginak/%s.glb" % ad) as PackedScene).instantiate()
	I.room.add_child(n)
	n.global_position = I.L(x, 0.0, d)
	n.rotation.y = a


static func anma() -> void:
	var an: Array = D().get("anma", [])
	for p in PO().members():
		if Aging.clock() > float(D().get("anma_t", 0.0)):
			OS_().bag(p, 3)
	D()["anma_t"] = Aging.clock() + GUN * 4.0
	Hud.dialog(L().t("Anma duvarı"), "%s\n\n%s" % [", ".join(PackedStringArray(an)), L().t("Mumlardan birini yakıyorsun. Arkanda ayak sesleri duruyor; kimse konuşmuyor.")], [])


static func _ayril(p: Dictionary, hain: bool) -> void:
	(D()["members"] as Array).erase(String(p["id"]))
	p.erase("porg")
	if String(D().get("sagkol", "")) == String(p["id"]):
		D().erase("sagkol")
	if hain:
		var al := int(int(D().get("funds", 0)) * 0.3)
		D()["funds"] = int(D().get("funds", 0)) - al
		WorldPeople.log_event(p, "%s örgütünün kasasını alıp kaçtı" % String(D()["name"]))
		Hud.banner(L().t("İHANET"), L().t("%s gece kasadan %d Ryō alıp kaçtı. Yerimizi biliyor.") % [String(p["name"]), al], Color(0.95, 0.35, 0.3))
		D()["hain"] = String(p["id"])
		var vid := String(p.get("village", ""))
		if vid != "" and not D().has("baskin"):   # yerini köyüne satar
			D()["baskin"] = {"vid": vid, "t": Aging.clock() + GUN * 1.5, "n": 5}
	else:
		Hud.msg(L().t("%s örgütten ayrıldı.") % String(p["name"]), Color(0.95, 0.7, 0.6), 6.0)


## PlayerOrg.tick her gün çağırır
static func gun() -> void:
	var d := D()
	var ms: Array = PO().members()
	# ücret: kasada varsa ödenir, yoksa herkes küser
	var u := ucret()
	if int(d.get("funds", 0)) >= u:
		d["funds"] = int(d["funds"]) - u
	elif not ms.is_empty():
		for p in ms:
			OS_().bag(p, -4)
		Hud.msg(L().t("Kasada ücret ödeyecek para kalmadı (%d Ryō gerekiyordu). Üyeler homurdanıyor.") % u, Color(0.95, 0.65, 0.5), 6.0)
	var sif := (1 if not olan("sifaci").is_empty() else 0) + (1 if yapi("sifa") else 0)
	for p in ms:
		if WorldDay.hurt(p):
			p["hurt_t"] = float(p["hurt_t"]) - GUN * sif
		elif yapi("talim") and int(p["level"]) < int(Game.profile.get("level", 1)):
			p["level"] = int(p["level"]) + 1
	for eg in olan("egitmen"):
		for p in ms:
			if int(p["level"]) < int(eg["level"]) - 10:
				p["level"] = int(p["level"]) + 1
	if not olan("ulak").is_empty():
		haber_ekle(false)
	for vid in d.get("ajan", {}):
		_ajan_gun(String(vid))
	LazyFx.g("OrgAlim").gun()
	# en küskün üye: gider ya da kasayla kaçar
	for p in ms:
		if OS_().bag(p) <= 8 and String((d.get("duello", {}) as Dictionary).get("pid", "")) != String(p["id"]):
			_ayril(p, int(p["level"]) >= 60 and huy(p) != "sadik")
			break
	if not d.has("karar") and Aging.clock() >= float(d.get("karar_t", 0.0)) and ms.size() >= 2:
		var k := _karar_uret()
		if not k.is_empty():
			d["karar"] = k
			Hud.msg(L().t("Sağ kolundan haber var: sığınakta senin kararını bekleyen bir mesele çıktı.") if not sagkol().is_empty() else L().t("Sığınakta senin kararını bekleyen bir mesele çıktı."), Color(0.95, 0.85, 0.55), 6.0)
	_baskin_dogur()


# ------------------------------------------------------------------ ajanlar ve haber
static func ajan_yolla(pid: String, vid: String) -> void:
	(D().get_or_add("ajan", {}) as Dictionary)[vid] = {"id": pid, "t": Aging.clock(), "iz": 0}
	Hud.msg(L().t("%s kılık değiştirip %s yoluna çıktı. Köye uğrarsan onunla yüz yüze konuşabilirsin.") % [String(WorldPeople.get_p(pid)["name"]), WorldPeople.vname(vid)], Color(0.85, 0.8, 1.0), 6.0)


static func ajan_cek(vid: String) -> void:
	(D()["ajan"] as Dictionary).erase(vid)


## Her gün: ajan haber yollar; uzun süre aynı köyde kalan ajanın izi birikir (panoda görünür), 10'da yakalanır. Geri çekmek senin kararın.
static func _ajan_gun(vid: String) -> void:
	var a: Dictionary = D()["ajan"][vid]
	if a.get("yakalandi", false):
		return
	a["iz"] = int(a.get("iz", 0)) + 1
	haber_ekle(false, vid)
	if int(a["iz"]) >= 10:
		a["yakalandi"] = true
		D().erase("isler")   # kurtarma işi panoya düşer
		var p: Dictionary = WorldPeople.get_p(String(a["id"]))
		Hud.banner(L().t("AJAN YAKALANDI"), L().t("%s, %s'de ele geçti. Konuşmadan önce çıkarılmalı.") % [String(p["name"]), WorldPeople.vname(vid)], Color(0.95, 0.45, 0.35))


## Haber dünyanın gerçek kaydından: savaş niyeti, Akatsuki'nin hedefi, kuyruklunun yeri, Bingo'daki kaçağın yeri
static func haber_ekle(degerli: bool, vid := "") -> void:
	var h: Array = D().get_or_add("haber", [])
	var hav := []
	if WorldAkatsuki.exists():
		for k in (WorldAkatsuki.D().get("assign", {}) as Dictionary):
			hav.append({"tur": "aka", "canavar": String(WorldAkatsuki.D()["assign"][k]), "deger": 5000})
	for id in WorldAkatsuki._free_beasts():
		hav.append({"tur": "canavar", "canavar": String(id), "deger": 3000})
	for e in Missions._bingo()["list"]:
		if String(e.get("status", "")) == "alive" and Missions.bounty_trackable(int(e["id"])):
			hav.append({"tur": "kacak", "bid": int(e["id"]), "ad": String(e.get("name", e.get("alias", "?"))), "deger": 1500})
	var WR = LazyFx.g("WorldRelations")
	for v in ([vid] if vid in WorldPeople.MAJOR else WorldPeople.MAJOR):
		for q in WorldPeople.MAJOR:
			if q != v and int(WR.rel(v, q)) < -45:
				hav.append({"tur": "savas", "vid": v, "dusman": q, "deger": 4000})
	hav = hav.filter(func(x): return not h.any(func(y): return String(y["tur"]) == String(x["tur"]) and str(y.get("canavar", y.get("bid", y.get("vid", "")))) == str(x.get("canavar", x.get("bid", x.get("vid", ""))))))
	if hav.is_empty():
		return
	hav.sort_custom(func(a, b): return int(a["deger"]) > int(b["deger"]))
	h.append(hav[0] if degerli else hav.pick_random())
	while h.size() > 6:
		h.pop_front()


static func haber_yazi(x: Dictionary) -> String:
	match String(x["tur"]):
		"aka": return L().t("Akatsuki'nin bir takımı %s'nin peşinde.") % TailedBeasts._bname(String(x["canavar"]))
		"canavar": return L().t("%s'nin ini belli.") % TailedBeasts._bname(String(x["canavar"]))
		"kacak": return L().t("Aranan %s'nin saklandığı yer biliniyor.") % String(x["ad"])
		"savas": return L().t("%s, %s'ye karşı savaş hazırlığında.") % [WorldPeople.vname(String(x["vid"])), WorldPeople.vname(String(x["dusman"]))]
	return ""


## Haberi kullan: haritada gerçek yer işaretlenir (savaş haberi: hedef köyü uyarmak = o köyle dostluk)
static func haber_kullan(x: Dictionary) -> void:
	(D()["haber"] as Array).erase(x)
	match String(x["tur"]):
		"kacak":
			Missions.track_bounty(int(x["bid"]))
		"savas":
			Kage.change_relation(String(x["dusman"]), 20)
			Hud.msg(L().t("%s uyarıldı: sınır nöbeti ikiye katlandı. Bunu unutmayacaklar.") % WorldPeople.vname(String(x["dusman"])), Color(0.8, 0.95, 0.8), 6.0)
		_:
			var w: Vector3 = TailedBeasts.where_is(String(x["canavar"]))
			if w != Vector3.INF:
				Game.profile["waypoint"] = [w.x, w.y, w.z, TailedBeasts._bname(String(x["canavar"]))]
				Game.profile["track"] = "waypoint"


static func haber_sat(x: Dictionary) -> void:
	(D()["haber"] as Array).erase(x)
	D()["funds"] = int(D().get("funds", 0)) + int(x["deger"])
	Sfx.play("coin")
	Hud.msg(L().t("Haber satıldı: kasaya %d Ryō.") % int(x["deger"]), Color(0.95, 0.85, 0.5))


## Ajan köyde gerçekten durur: oyuncu o köydeyken çay evinin önünde kılık değiştirmiş üye, [F] ile yüz yüze rapor
static func _ajan_sahne() -> void:
	var pl: Node3D = Game.player
	for vid in D().get("ajan", {}):
		var a: Dictionary = D()["ajan"][vid]
		var n = _ajan_npc.get(vid)
		var burada: bool = not a.get("yakalandi", false) and Vector2(float(OS_()._koy_xy(vid)[0]), float(OS_()._koy_xy(vid)[1])).distance_to(Game.to_map(pl.global_position)) < float(Game.village(vid).get("r", 200)) * 1.2
		if not burada:
			if is_instance_valid(n):
				n.queue_free()
				_ajan_npc.erase(vid)
			continue
		if is_instance_valid(n) or OS_()._icerde():
			continue
		var kapi := Vector3.INF
		for it in Interact.items:
			if String(it.get("kind", "")) == "enter" and String(it.get("room", "")) in ["teahouse", "ramen", "inn"] and (it["pos"] as Vector3).distance_to(pl.global_position) < 400.0:
				kapi = it["pos"]
				break
		if kapi == Vector3.INF:
			continue
		var p: Dictionary = WorldPeople.get_p(String(a["id"]))
		var v := Villager.new()
		v.role = "keeper"
		v.display_override = L().t("Gezgin")
		var lk: Dictionary = WorldPeople.look_of(p).duplicate()
		for k in ["set", "band", "band_style", "outer_style"]:
			lk.erase(k)
		v.look_extra = lk
		v.stay = true
		pl.get_tree().current_scene.add_child(v)
		var q: Vector3 = Missions.open_ground(kapi + (pl.global_position - kapi).normalized() * 4.0, 8.0)
		v.global_position = q
		v.home = q
		_ajan_npc[vid] = v
		Interact.add({"pos": q, "radius": 2.4, "kind": "porg_ajan", "vid": vid, "npc": v, "label": L().t("[F] Gezginin yanına otur")})


static func ajan_konus(vid: String) -> void:
	var a: Dictionary = (D().get("ajan", {}) as Dictionary).get(vid, {})
	if a.is_empty():
		return
	var p: Dictionary = WorldPeople.get_p(String(a["id"]))
	var iz := int(a.get("iz", 0))
	var hal: String = L().t("\"Kimse şüphelenmiyor.\"") if iz < 4 else (L().t("\"Aynı muhafız üç gündür aynı masada oturuyor.\"") if iz < 8 else L().t("\"Enselerindeyim. Beni çek, yoksa bir daha göremezsin.\""))
	var o := []
	if not a.get("yuzyuze", false):
		o.append({"label": L().t("Ne öğrendin?"), "cb": func():
			a["yuzyuze"] = true
			haber_ekle(true, vid)
			var h: Array = D().get("haber", [])
			Hud.dialog(String(p["name"]), L().t("Bardağını çevirirken fısıldıyor: \"%s\"") % (haber_yazi(h[-1]) if not h.is_empty() else "..."), [])})
	o.append({"label": L().t("Görevin bitti, sığınağa dön"), "cb": func():
		ajan_cek(vid)
		OS_().bag(p, 6)
		Hud.dialog(String(p["name"]), L().t("\"Ben hesabı öderim. Sen önden çık.\""), [])})
	o.append({"label": L().t("Dikkatli ol"), "cb": func(): pass})
	Hud.dialog(L().t("Gezgin"), hal, o)


# ------------------------------------------------------------------ sığınağa baskın
## Kime zarar verdiysen o gelir: köy seferleri ve ün düşmanlık biriktirir; haber (ulak / nöbetçi) baskından önce ulaşır
static func _uyari_sure() -> float:
	return (BASKIN_NOBET if not olan("nobetci").is_empty() else BASKIN_HABER) + (180.0 if yapi("kule") else 0.0)


static func _baskin_dogur() -> void:
	var d := D()
	if d.has("baskin") or OS_().un() < 60 or Missions.quiet():
		return
	d["kin"] = int(d.get("kin", 0)) + 1
	if int(d["kin"]) < 8:   # sekiz günde bir
		return
	d["kin"] = 0
	var vid := String(d.get("target", ""))
	if vid == "":
		vid = String(Orgs.flags().get("rogue_from", "")) if Orgs.is_rogue() else ""
	if vid == "":
		var kotu: Array = WorldPeople.MAJOR.filter(func(v): return v != Progress.home())
		kotu.sort_custom(func(a, b): return int(LazyFx.g("WorldRelations").rel(Progress.home(), a)) < int(LazyFx.g("WorldRelations").rel(Progress.home(), b)))
		vid = String(kotu[0])
	d["baskin"] = {"vid": vid, "t": Aging.clock() + _uyari_sure(), "n": 3 + OS_().rutbe()}
	var hp: Vector3 = Orgs.hideout_pos()
	Hud.banner(L().t("SIĞINAK BASILACAK"), L().t("%s bir takım çıkardı, yerimizi biliyorlar. Yetişirsen kapıda karşılarız.") % WorldPeople.vname(vid), Color(0.95, 0.45, 0.35))
	Game.profile["waypoint"] = [hp.x, hp.y, hp.z, L().t("Örgütün sığınağı")]
	Game.profile["track"] = "waypoint"


static func _baskin_tick() -> void:
	var d := D()
	if not d.has("baskin"):
		return
	var b: Dictionary = d["baskin"]
	var hp: Vector3 = Orgs.hideout_pos()
	var kim: String = String(b["ad"]) if b.has("ad") else WorldPeople.vname(String(b["vid"]))
	if _baskin.is_empty():
		if Aging.clock() < float(b["t"]):
			return
		if not OS_()._icerde() and Game.player.global_position.distance_to(hp) < 220.0:
			if Missions.quiet() and Missions.active().get("porg_is", "") == "":
				b["t"] = Aging.clock() + 30.0   # başka bir işin ortasındasın: kapıya biraz geç varırlar
			else:
				_baskin_kur(b, hp, kim)
			return
		if OS_()._icerde() and Interiors.inst.inside == "rogue_hideout":
			if not b.has("cagri"):
				b["cagri"] = true
				Hud.msg(L().t("Nöbetçi içeri koşuyor: \"Kapıdalar!\""), Color(1.0, 0.5, 0.4), 6.0)
			if Aging.clock() < float(b["t"]) + 60.0:
				return
		# yetişemedin: içeridekilerin gücü konuşur
		var biz := 0.0
		for p in OS_().bosta():
			biz += float(p["level"])
		var onlar := float(OS_().KISI_GUC[OS_().RK[OS_().rutbe()]]) * float(b["n"])
		d.erase("baskin")
		if biz >= onlar:
			d["un"] = OS_().un() + 12
			Hud.msg(L().t("Sığınak basıldı ama adamların %s takımını geri çevirdi.") % kim, Color(0.8, 0.95, 0.8), 6.0)
		else:
			var al := int(int(d.get("funds", 0)) * 0.4)
			d["funds"] = int(d.get("funds", 0)) - al
			for p in OS_().bosta().slice(0, 2):
				p["hurt_t"] = Aging.clock() + OS_().YARA
			Hud.banner(L().t("SIĞINAK BASILDI"), L().t("%s takımı kasadan %d Ryō aldı; içeride yaralılar var.") % [kim, al], Color(0.95, 0.35, 0.3))
		return
	var canli: Array = (_baskin["nodes"] as Array).filter(func(e): return is_instance_valid(e) and not e.is_dead())
	if canli.is_empty() or Game.player.is_dead():
		var ok: bool = canli.is_empty()
		for e in canli:
			e.queue_free()
		for e in _baskin["biz"]:
			var pid: String = String(e.get_meta("porg_uye", "")) if is_instance_valid(e) else ""
			if pid != "" and not OS_()._dusen.has(pid):   # ayakta kalan içeri döner; düşenin yarası hâlâ sarılabilir
				OS_()._gonder(pid)
		_baskin = {}
		d.erase("baskin")
		if ok:
			d["un"] = OS_().un() + 25
			for p in PO().members():
				OS_().bag(p, 6)
			Hud.banner(L().t("BASKIN PÜSKÜRTÜLDÜ"), L().t("%s takımı kapıda kaldı. Adamların seni omuzlarına almak istiyor.") % kim, Color(0.75, 0.95, 0.7))


static func _baskin_kur(b: Dictionary, hp: Vector3, kim: String) -> void:
	var nodes := []
	var biz := []
	var ag: Node3D = Orgs._hideout_node
	var on: Vector3 = ag.global_transform.basis.z.normalized() if is_instance_valid(ag) else Vector3.BACK
	var lv := int(OS_().KISI_GUC[OS_().RK[OS_().rutbe()]])
	var gercek: Array = WorldDay.war_party(String(b["vid"]), int(b["n"])) if String(b["vid"]) != "" else []
	for i in int(b["n"]):
		var e: Enemy
		if i < gercek.size():
			e = Kage._real_ninja(gercek[i], "enemy")
		else:
			var a: Dictionary = Enemy.archetype("rogue", i)
			a["respawn"] = false
			if String(b["vid"]) != "":
				a["look"] = Missions._uniform(a["look"], String(b["vid"]))
			Enemy.arm(a)
			LazyFx.g("Stats").npc_ninja(a, lv)
			e = Enemy.new()
			e.setup(a)
		Game.player.get_tree().current_scene.add_child(e)
		var q: Vector3 = Missions.open_ground(hp + on * 45.0 + Vector3(cos(i * 1.3), 0, sin(i * 1.3)) * 7.0, 15.0)
		e.global_position = q
		e.home = hp
		e.wander_to = hp + on * 6.0
		nodes.append(e)
	var i2 := 0
	for p in OS_().bosta().slice(0, 4):
		if Orgs._on_stage(String(p["id"])):
			continue
		var m: Enemy = OS_()._uye_dogur(String(p["id"]), hp + on * 5.0 + Vector3(cos(i2 * 1.6), 0, sin(i2 * 1.6)) * 4.0)
		OS_()._ekip[String(p["id"])] = m
		biz.append(m)
		i2 += 1
	_baskin = {"nodes": nodes, "biz": biz}
	Hud.banner(L().t("BASKIN!"), L().t("%s sığınağın kapısında!") % kim, Color(0.95, 0.3, 0.25))


# ------------------------------------------------------------------ darbeden sonra: tahta kim oturacak
static func tahta_kim(vid: String) -> void:
	var ms: Array = PO().members().filter(func(p): return not WorldDay.hurt(p))
	ms.sort_custom(func(a, b): return int(a["level"]) > int(b["level"]))
	var o := []
	for p in ms.slice(0, 5):
		var pid := String(p["id"])
		o.append({"label": L().t("%s (Güç %d, bağlılık %d)") % [String(p["name"]), int(p["level"]), OS_().bag(p)], "cb": func(): PO().tahta(vid, pid)})
	var ic: Dictionary = WorldPeople.get_p(String(D().get("icerden", "")))
	if not ic.is_empty() and WorldPeople.alive(ic) and String(ic["village"]) == vid:
		var iid := String(ic["id"])
		o.append({"label": L().t("%s — köyün kendi evladı") % String(ic["name"]), "tip": L().t("Halk onu benimser; haraç vermez ama köy sana dost kalır."), "cb": func(): PO().tahta(vid, iid)})
	if o.is_empty():
		PO().tahta(vid, "")
		return
	Hud.dialog(L().t("Makam boş"), L().t("%s Kage'si diz çöktü. Meydanda herkes sana bakıyor: şapkayı kime vereceksin?") % WorldPeople.vname(vid), o)


static func tick(dt: float) -> void:
	if Game.player == null or not is_instance_valid(Game.player):
		return
	_t -= dt
	if _t > 0.0:
		return
	_t = 0.5
	_ajan_sahne()
	_baskin_tick()


static func sifirla() -> void:
	_baskin = {}
	_ajan_npc.clear()
