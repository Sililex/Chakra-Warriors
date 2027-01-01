extends RefCounted
## KAGE ZİNCİRİ (kullanıcı kararı 2027-01-01: "kage sistemini de bir zincire mantığa bağlayalım", "her şey zincir olmalı").
## Köyler arasında yaşanan her şey İZ bırakır (kim kime ne yaptı). İz kapanmadıkça husumettir; husumet önce belirtisini gösterir
## (yığınak, suikastçı haberi, emeklilik sözü), oyuncu araya girebilir, sonra sonucu gelir ve o da yeni iz bırakır.
## Burada zar yok: sebebi olmayan olay olmaz. Oyuncu hiçbir şey yapmazsa dünya kendi sonucunu yaşar.

const Y := Aging.YEAR
const IZ_OMRU := Y * 2.0
const KAN := ["catisma", "kacirma", "casus", "bozdu", "baskin", "suikast"]   # hesabı sorulan işler
const EMEKLI := 62.0


static func WR():
	return LazyFx.g("WorldRelations")


static func L():
	return LazyFx.g("Lang")


static func D() -> Dictionary:
	if not Game.profile.has("kage_z"):
		Game.profile["kage_z"] = {"iz": [], "surec": {}, "yigin": {}, "suik": {}, "kyas": {}}
	return Game.profile["kage_z"]


# ------------------------------------------------------------------ izler
## yapan, kurban'a bunu yaptı
static func iz(ne: String, yapan: String, kurban: String) -> void:
	if Game.profile.is_empty() or yapan == kurban or yapan == "" or kurban == "":
		return
	var l: Array = D()["iz"]
	l.push_front({"ne": ne, "y": yapan, "k": kurban, "t": Aging.clock()})
	if l.size() > 40:
		l.resize(40)


## kurban'ın yapan'dan soracağı, kapanmamış en yeni hesap ({} = yok)
static func hesap(kurban: String, yapan: String, neler := KAN) -> Dictionary:
	for i in D()["iz"]:
		if String(i["k"]) == kurban and String(i["y"]) == yapan and String(i["ne"]) in neler and Aging.clock() - float(i["t"]) < IZ_OMRU:
			return i
	return {}


static func kapat(kurban: String, yapan: String) -> void:
	D()["iz"] = (D()["iz"] as Array).filter(func(i): return not (String(i["k"]) == kurban and String(i["y"]) == yapan))


static func ne_yazi(ne: String) -> String:
	match ne:
		"catisma": return L().t("sınırda dökülen kan")
		"kacirma": return L().t("kaçırılan gençler")
		"casus": return L().t("çalınan sırlar")
		"bozdu": return L().t("bozulan antlaşma")
		"baskin": return L().t("köylerine yapılan baskın")
		"suikast": return L().t("Kage'lerine kurulan suikast")
	return ""


static func _dost(a: String, b: String) -> bool:
	return WR().treaty(a, b) != "" or WR().pact(a, b) == "ittifak" or WR().annexed(a) == b or WR().annexed(b) == a


# ------------------------------------------------------------------ köyüne baskın
## Baskının sebebi: savaş, kapanmamış hesap ya da atılgan bir Kage'nin açık düşmanlığı. Döner: [köy, sebep yazısı] / []
static func baskin_sebebi(home: String) -> Array:
	var en := []
	var er := 999
	for v in Kage.GREAT:
		if v == home or _dost(home, v):
			continue
		var r: int = WR().rel(home, v)
		var h := hesap(v, home)
		var why := ""
		if WR().at_war(home, v):
			why = L().t("Savaş sürüyor.")
		elif r <= -40 and not h.is_empty():
			why = L().t("Sebep: %s.") % ne_yazi(String(h["ne"]))
		elif r <= -70 and WR().leader(v).x > 0.0:
			why = L().t("Kage'leri köyümüzü açıkça düşman görüyor.")
		if why != "" and r < er:
			er = r
			en = [v, why]
	return en


## Kage._raid_tick çağırır. Önce yığınak haberi; bir sonraki bakışta sebep hâlâ duruyorsa baskın gelir, kalktıysa birlikler çekilir.
## Döner: baskını yapacak köy / ""
static func baskin_turu(home: String) -> String:
	var yg: Dictionary = D()["yigin"]
	var s := baskin_sebebi(home)
	if not yg.is_empty():
		var v := String(yg["v"])
		D()["yigin"] = {}
		if s.is_empty() or String(s[0]) != v:
			if String(yg.get("home", "")) == home:
				WR()._news(L().t("%s sınırımıza yığdığı birlikleri geri çekti.") % WR().vn(v), Color(0.75, 0.95, 0.75))
			return ""
		kapat(v, home)   # hesabını sordu
		iz("baskin", v, home)   # şimdi bizim ondan soracağımız bir hesap var
		D()["son_baskin"] = Aging.clock()
		return v
	if s.is_empty() or Aging.clock() - float(D().get("son_baskin", -Y)) < Y * 0.4:
		return ""
	D()["yigin"] = {"v": s[0], "home": home}
	WR()._news(L().t("%s, sınırımıza birlik yığıyor. %s Arayı düzeltmezsek köyümüze yürüyecekler.") % [WR().vn(String(s[0])), String(s[1])], Color(1, 0.65, 0.45))
	return ""


# ------------------------------------------------------------------ Kage değişimi
static func kage_yasi(v: String) -> float:
	var r: Dictionary = Kage.reign(v)
	var wp: Dictionary = WorldPeople.get_p(String(r.get("wid", "")))
	if not wp.is_empty():
		return Aging.person_years(wp)
	var fs: Dictionary = LazyFx.g("Friends").all()
	if fs.has(String(r.get("friend", ""))):
		return Aging.person_years(fs[String(r["friend"])])
	var nm: String = Kage.kage_name(v)
	var ky: Dictionary = D()["kyas"]
	if not ky.has(v) or String(ky[v]["ad"]) != nm:
		ky[v] = {"ad": nm, "yas": 38.0 + float(absi(hash(nm)) % 22), "t": Aging.aclock()}
	return float(ky[v]["yas"]) + (Aging.aclock() - float(ky[v]["t"])) / Y


static func kage_gucu(v: String) -> float:
	var wp: Dictionary = WorldPeople.get_p(String(Kage.reign(v).get("wid", "")))
	return maxf(200.0, float(wp.get("level", 0))) * koruma(v)   # Kage = köyün en güçlüsü (Orgs.kage_fighter)


## Kage'si öldürülen köy yenisinin başına kat kat nöbetçi diker: dört yılda gevşer
static func koruma(v: String) -> float:
	var r: Dictionary = Kage.reign(v)
	var why := String(r.get("why", ""))
	if not ("öldürül" in why or "suikast" in why or "öldü" in why):
		return 1.0
	return 1.0 + 0.5 * clampf(1.0 - (Aging.clock() - float(r.get("t", -1e9))) / (Y * 4.0), 0.0, 1.0)


## Yeni Kage kendinden önce başlayan işlerden sorumlu tutulmaz
static func acemi(v: String) -> bool:
	return Aging.clock() - float(Kage.reign(v).get("t", -1e9)) < Y * 3.0


## Köyde o an bulunan, Kage'nin yanına yetişecek en güçlü dört ninja (görevde / yaralı / küskün klandan olan sayılmaz)
static func muhafiz(v: String) -> Array:
	var o: Array = WorldPeople.all().values().filter(func(p): return String(p["village"]) == v and WorldDay._free(p) and int(p["rank"]) >= 2 and not WorldDay.away(p) and not WorldDay.hurt(p) and not LazyFx.g("ClanPolitics").kuskun(v, String(p["clan"])))
	o.sort_custom(func(a, b): return float(a["level"]) > float(b["level"]))
	return o.slice(0, 4)


## Kage'ye ulaşmak isteyenin aşması gereken güç: Kage + muhafızlar birlikte. Birlikte dövüşenlerin gücü karelerin toplamından:
## dört orta ninja bir ustayı zorlar ama dört katı güçte değildir. Zar yok, yalnız hesap
static func savunma(v: String, kage_orada := true) -> float:
	var t := pow(kage_gucu(v), 2.0) if kage_orada else 0.0
	for p in muhafiz(v):
		t += pow(float(p["level"]), 2.0)
	return sqrt(t)


const PUSU := 1.15   # suikastçı anı kendi seçer
static func suikast_orani(v: String, wp: Dictionary, can := 1.0) -> float:
	var oyuncu_kage: bool = Kage.is_kage() and v == Progress.home()
	return float(wp["level"]) * PUSU * can / maxf(1.0, savunma(v, not oyuncu_kage or _oyuncu_koyde(v)))


## Oyuncu araya girmediyse: < 0.85 suikastçı ölür, < 1 kaçar, < 1.2 bir muhafız ölür ve Kage yaralanır, üstünde Kage ölür
static func _suikast_sonucu(v: String, x: String, wp: Dictionary, benim: bool, can: float) -> void:
	var oran := suikast_orani(v, wp, can)
	if oran < 0.85:
		WorldPeople._die(wp, "%s'i öldürmeye kalkıştı ve öldürüldü" % Kage.kage_name(v))
		_engellendi(v, x, wp, false)
		return
	if oran >= 1.2 and not benim:
		D()["surec"].erase(v)
		kapat(x, v)
		iz("suikast", x, v)
		Kage.succeed(v, "bir suikaste kurban gitti")
		WR().change(v, x, -40)
		if not WR().at_war(v, x):
			WR().declare_war(v, x)
		return
	wp["hurt_t"] = Aging.clock() + Y * 0.3
	if oran >= 1.0:
		var m := muhafiz(v)
		if not m.is_empty():
			WorldPeople._die(m[0], "%s'i bir suikastçıdan korurken öldü" % Kage.kage_name(v))
			WR()._news(L().t("%s, %s'i korurken can verdi.") % [String(m[0]["name"]), Kage.kage_name(v)], Color(1, 0.6, 0.5))
		var kp: Dictionary = WorldPeople.get_p(String(Kage.reign(v).get("wid", "")))
		if not kp.is_empty() and not benim:
			kp["hurt_t"] = Aging.clock() + Y * 0.3
	_engellendi(v, x, wp, false)


static func _basla(v: String, ne: String, sure: float, ek := {}) -> void:
	var s := {"ne": ne, "t": Aging.clock() + sure, "ad": Kage.kage_name(v)}
	s.merge(ek)
	D()["surec"][v] = s


## Konsey savaşı kaybeden Kage'yi sorgular (WorldRelations._end_war): yalnız savaşı isteyen, atılgan Kage şapkasını bırakır
static func savas_kaybi(v: String) -> bool:
	return WR().leader(v).x > 0.0 and not acemi(v)


static func tur() -> void:
	if Game.profile.is_empty():
		return
	var home := Progress.home()
	var sr: Dictionary = D()["surec"]
	for v in Kage.GREAT:
		if not Game.world_info["villages"].any(func(x): return String(x["id"]) == v) or LazyFx.g("VillageFall").down(v):
			sr.erase(v)
			continue
		var benim: bool = Kage.is_kage() and v == home
		if sr.has(v):
			_ilerle(v, sr[v], benim)
			continue
		if not benim and kage_yasi(v) >= EMEKLI:
			_basla(v, "emekli", Y * 0.5)
			WR()._news(L().t("%s yaşlandığını söyledi: şapkayı devredeceği kişiyi arıyor.") % Kage.kage_name(v), Color(0.9, 0.85, 0.7))
			continue
		_suikast_bak(v, home, benim)


static func _suikast_bak(v: String, home: String, benim: bool) -> void:
	for x in Kage.GREAT:
		if x == v or _dost(v, x) or WR().rel(v, x) > -60 or WR().leader(x).x <= 0.2 or (Kage.is_kage() and x == home):
			continue
		var h := hesap(x, v, ["catisma", "kacirma", "bozdu", "suikast"])
		if h.is_empty() or Aging.clock() - float((D()["suik"] as Dictionary).get(x + ">" + v, -99999.0)) < Y * 3.0:
			continue
		var ps: Array = WR()._people(x, 2)
		if ps.is_empty():
			continue
		ps.sort_custom(func(a, b): return float(a["level"]) > float(b["level"]))
		if suikast_orani(v, ps[0]) < 0.85:
			continue   # boşuna ölüme adam yollanmaz; hesap durur, başka yoldan (yığınak, zirve) sorulur
		D()["suik"][x + ">" + v] = Aging.clock()
		_basla(v, "suikast", Y * 0.15, {"x": x, "kim": String(ps[0]["id"])})
		if v == home and not Orgs.is_rogue() and _dengi(ps[0]):
			Hud.banner(L().t("ANBU UYARISI"), L().t("%s bir suikastçı yola çıkardı. Hedef: %s. Sebep: %s. Köyde kal.") % [WR().vn(x), Kage.kage_name(v), ne_yazi(String(h["ne"]))], Color(1, 0.55, 0.4))
		return


static func _ilerle(v: String, s: Dictionary, benim: bool) -> void:
	if String(s["ad"]) != Kage.kage_name(v):   # Kage bu arada başka sebeple değişti
		D()["surec"].erase(v)
		_sahne_sil(s)
		return
	if Aging.clock() < float(s["t"]):
		return
	if String(s["ne"]) == "emekli":
		D()["surec"].erase(v)
		Kage.succeed(v, "yaşlandı ve şapkasını bıraktı")
		return
	# suikast: oyuncu o köydeyse gözünün önünde olur
	var x := String(s["x"])
	var wp: Dictionary = WorldPeople.get_p(String(s["kim"]))
	if wp.is_empty() or not WorldPeople.alive(wp) or _dost(v, x):
		D()["surec"].erase(v)   # suikastçı yolda öldü ya da köyler barıştı
		_sahne_sil(s)
		return
	var can := 1.0   # sen gitmeden açtığın yaralar hesaba girer
	if _sahne.has(v):
		var e = _sahne[v]
		if not is_instance_valid(e) or e.is_dead():
			_sahne.erase(v)
			_engellendi(v, x, wp, true)
			return
		if float(s["t"]) + 240.0 > Aging.clock() and _oyuncu_koyde(v):
			return
		can = clampf(e.hp / maxf(1.0, e.max_hp), 0.05, 1.0)
		_sahne_sil(s, v)   # oyuncu kaçtı / köyden çıktı: Kage ile suikastçı baş başa
	elif v == Progress.home() and not Orgs.is_rogue() and _dengi(wp) and _oyuncu_koyde(v) and not Missions.quiet():
		var at: Vector3 = Missions.open_ground(Game.player.global_position + Vector3(sin(Game.player.rotation.y), 0, cos(Game.player.rotation.y)) * 22.0, 25.0)
		var e2: Enemy = Kage._real_ninja(wp, "enemy")
		e2.set_meta("respawn", false)
		Game.player.get_tree().current_scene.add_child(e2)
		e2.global_position = at
		e2.home = at
		e2.target = Game.player
		_sahne[v] = e2
		Hud.banner(L().t("SUİKASTÇI KÖYDE"), L().t("%s, %s için geldi. Onu durdur!") % [String(wp["name"]), Kage.kage_name(v)], Color(1, 0.35, 0.3))
		return
	_suikast_sonucu(v, x, wp, benim, can)


static var _sahne := {}   # köy -> suikastçı düğümü


static func _sahne_sil(_s: Dictionary, v := "") -> void:
	for k in _sahne.keys():
		if v == "" or k == v:
			if is_instance_valid(_sahne[k]):
				_sahne[k].queue_free()
			_sahne.erase(k)


## Suikastçının karşısına ancak ona direnebilecek oyuncu çağrılır; ANBU bir akademi öğrencisini uyarmaz
static func _dengi(wp: Dictionary) -> bool:
	return Kage.is_kage() or Combat.power_of(Game.player) >= float(wp["level"]) * 0.5


static func _oyuncu_koyde(v: String) -> bool:
	return Game.player != null and (Interiors.inst == null or Interiors.inst.inside == "") and not Game.player.is_dead() \
		and LazyFx.g("VillageFall").vid_at(Game.player.global_position, 1.0) == v


static func _engellendi(v: String, x: String, wp: Dictionary, oyuncu: bool) -> void:
	D()["surec"].erase(v)
	kapat(x, v)
	iz("suikast", x, v)   # şimdi v, x'ten hesap sorar (zirvede ya da baskınla)
	WR().change(v, x, -20)
	WR()._news(L().t("%s'e kurulan suikast boşa çıktı. Suikastçı: %s (%s).") % [Kage.kage_name(v), String(wp["name"]), WR().vn(x)], Color(1, 0.75, 0.5))
	if oyuncu:
		if WorldPeople.alive(wp) and not wp.has("jailed"):   # senin elinden düşen gerçekten ölür
			WorldPeople._die(wp, L().t("%s'i öldürmeye kalkıştı ve öldürüldü") % Kage.kage_name(v))
		Missions._rep(v, 20)
		Hud.banner(L().t("SUİKAST ENGELLENDİ"), L().t("%s hayatını sana borçlu (+20 itibar).") % Kage.kage_name(v), Color(0.6, 1.0, 0.7))


## Yeni Kage'nin sana bakışı: kendi mizacı (sıcak yaklaşır, atılgan uzak durur) ve aradaki hesap
static func yeni_bakis(v: String) -> int:
	var lt: Vector2 = WR().leader(v)
	return clampi(int(lt.y * 12.0 - maxf(0.0, lt.x) * 8.0), -15, 15) - (0 if hesap(v, Progress.home()).is_empty() else 5)


# ------------------------------------------------------------------ makama gelen olaylar
## Asayiş 0-100: sınırın güvenliği. Her gün iner (savaşta daha hızlı), köyde hazır bekleyen takımlar yavaşlatır; devriye ve
## püskürtülen baskın yükseltir. Düşünce haydut türer. Yağmur üst üste yağarsa sel, uzun kuraklıkta yangın / kum fırtınası.
static var _yag := 0.0
static var _gecen := 0.0


static func hava(dt: float) -> void:
	_gecen += dt
	if Game.world != null and Game.world.env != null and String(Game.world.env.region_weather) == "yağmur":
		_yag += dt


static func gun(k: Dictionary) -> void:
	var home := Progress.home()
	var hazir := (k["squads"] as Array).filter(func(s): return String(s.get("status", "")) == "hazır").size()
	var dus := 5.0 - minf(3.0, hazir * 0.75) + (3.0 if not WR().wars_of(home).is_empty() else 0.0)
	k["asayis"] = clampf(float(k.get("asayis", 70.0)) - dus, 0.0, 100.0)
	if _gecen > 30.0:
		if _yag / _gecen > 0.35:
			k["islak"] = int(k.get("islak", 0)) + 1
			k["kuru"] = 0
		else:
			k["islak"] = maxi(0, int(k.get("islak", 0)) - 1)
			k["kuru"] = int(k.get("kuru", 0)) + 1
	_yag = 0.0
	_gecen = 0.0


static func asayis(n: float) -> void:
	var k: Dictionary = Kage.st()
	k["asayis"] = clampf(float(k.get("asayis", 70.0)) + n, 0.0, 100.0)


## Şartı tutan, en acil olay; sebep yoksa {} (o gün sakin geçer)
static func olay(k: Dictionary) -> Dictionary:
	var home := Progress.home()
	var acik := (k["events"] as Array).map(func(e): return String(e.get("type", "")))
	if not "istila" in acik:
		var s := baskin_sebebi(home)
		var sv: bool = not s.is_empty() and WR().at_war(home, String(s[0]))
		if not s.is_empty() and (sv or Aging.clock() - float(D().get("son_baskin", -Y)) >= Y * 0.4):
			if not sv:   # hesabını sormaya geldi; artık bizim ondan soracağımız bir hesap var
				kapat(String(s[0]), home)
				iz("baskin", String(s[0]), home)
				D()["son_baskin"] = Aging.clock()
			return {"type": "istila", "village": s[0], "sebep": s[1]}
	if not "afet" in acik:
		if int(k.get("islak", 0)) >= 2:
			k["islak"] = 0
			return {"type": "afet", "title": "Sel baskını", "sebep": L().t("Günlerdir yağan yağmur dereleri taşırdı.")}
		if int(k.get("kuru", 0)) >= 20:
			k["kuru"] = 0
			return {"type": "afet", "title": "Kum fırtınası" if home == "suna" else "Orman yangını", "sebep": L().t("Haftalardır yağmur düşmedi.")}
	if not "baskin" in acik and float(k.get("asayis", 70.0)) < 35.0:
		return {"type": "baskin", "sebep": L().t("Sınır devriyesiz kaldı; haydutlar bunu fırsat bildi.")}
	var m := _mektup(k, home)
	if not m.is_empty():
		return m
	if not "festival" in acik and WR().wars_of(home).is_empty() and Aging.clock() - float(k.get("festival_t", -Y)) >= Y:
		k["festival_t"] = Aging.clock()
		return {"type": "festival", "sebep": L().t("Köy barışta ve bir yıldır şenlik yapılmadı.")}
	return {}


static func _mektup(k: Dictionary, home: String) -> Dictionary:
	var son: Dictionary = k.get("mektup_t", {})
	k["mektup_t"] = son
	var uy: Array = Kage.GREAT.filter(func(v): return v != home and not WR().at_war(home, v) and Aging.clock() - float(son.get(v, -Y)) >= Y * 0.5 \
		and not (k["events"] as Array).any(func(e): return String(e.get("village", "")) == v))
	uy.sort_custom(func(a, b): return WR().rel(home, a) > WR().rel(home, b))
	for v in uy:   # sırrı çalınan köy, seninle arası iyiyse hakemliğini ister
		for o in Kage.GREAT:
			if o != home and o != v and WR().rel(home, v) >= 0 and not WR().at_war(home, o) and not hesap(v, o, ["casus"]).is_empty():
				son[v] = Aging.clock()
				return {"type": "mektup", "village": v, "k": "parsomen", "v2": o}
	for v in uy:
		if float(k.get("asayis", 70.0)) < 55.0 and WR().rel(home, v) >= -10:
			son[v] = Aging.clock()
			return {"type": "mektup", "village": v, "k": "devriye"}
	var fl: Dictionary = Exams.flags().get("chunin_host", {}) if Exams.flags().get("chunin_host") is Dictionary else {}
	if Aging.clock() >= float(fl.get("until", 0.0)):
		for v in uy:
			if WR().rel(home, v) >= 10 and v in ChuninExam.HOSTS:
				son[v] = Aging.clock()
				return {"type": "mektup", "village": v, "k": "sinav"}
	return {}


# ------------------------------------------------------------------ zirve
## Zirvede hesap sorulur: kapanmamış en yeni iz (savaşta olmayan iki büyük köy arasında)
static func zirve_hesabi(uyeler: Array) -> Dictionary:
	for i in D()["iz"]:
		var a := String(i["k"])
		var b := String(i["y"])
		if a in uyeler and b in uyeler and not WR().at_war(a, b) and not hesap(a, b).is_empty():
			return {"t": "hesap", "a": a, "b": b, "by": a, "ne": String(hesap(a, b)["ne"])}
	return {}


## Zirveyi basmanın sebebi: Akatsuki canavar avındayken Kage'leri bir arada yakalamak ister; yoksa ev sahibi köyün kendi S sınıfı
## kaçağı eski Kage'sini bulur. Demir Ülkesi'ni samuraylar korur: orayı yalnız kriz zirvesinde Akatsuki basar. {} = baskın yok
static func zirve_baskincisi(c: Dictionary) -> Dictionary:
	if WorldAkatsuki.player_in():
		return {}
	var host := String(c.get("host", ""))
	if WorldAkatsuki.exists() and (c.get("kriz", false) or (host != "tetsu" and Orgs.is_hunting())):
		var ps: Array = WorldAkatsuki.members().filter(func(p): return String(p.get("id", "")) != WorldAkatsuki.partner_of("player"))
		if not ps.is_empty():
			ps.sort_custom(func(a, b): return int(a["level"]) > int(b["level"]))
			return ps[0]
	if host == "tetsu" or Aging.clock() - float(D().get("zirve_kacak", -99999.0)) < Y * 3.0:
		return {}
	var ks: Array = WorldPeople.all().values().filter(func(q): return WorldPeople.alive(q) and WorldPeople.is_rogue(q) and String(q["village"]) == host \
		and not q.get("missing", false) and not q.get("porg", false) and not q.get("at_peace", false) and int(q["level"]) >= 150)
	ks.sort_custom(func(a, b): return int(a["level"]) > int(b["level"]))
	return ks[0] if not ks.is_empty() else {}
