extends RefCounted
## Kage emirleri (2026-11-30 kullanıcı: "Kage olup hiçbir şeye karar veremiyoruz: savaş açamıyoruz, operasyon düzenleyemiyoruz,
## ANBU ile gözetleme yapamıyoruz, klanları kendimize katamıyoruz, klanları yok etmek için emir veremiyoruz").
## Hepsi ANBU Komutanı (makamın arka duvarı) ve Kıdemli Danışman üzerinden konuşarak verilir; Kage masası (defter) sonuçları yazar.
##  · Gerekçesiz savaş: ilişki ne olursa olsun ilan edilir; bedeli halk, klanlar ve öteki köyler öder (saldırgan damgası).
##  · Gizli operasyon (ANBU): casusluk / sabotaj / suikast. Hazır bir takım gerçekten gider (Kage takım sistemi), başarı gücüne bağlı;
##    başarısızlıkta yakalanma ihtimali: ilişki çöker, ağır işte hedef köy savaş ilan eder.
##  · Klanı köye katmak: başka köyde Kage'sine küsmüş klana sığınma teklifi; klan gerçekten taşınır (ClanFolk.move_clan).
##  · Klanı yok etme emri (kanon: Uchiha katliamı): ANBU bir gecede yapar; sağ kalan kaçar, öteki klanlar korkar, sızarsa halk döner.
const OPS := {
	"teisatsu": {"name": "Teisatsu (casusluk)", "rank": "B", "days": 2, "catch": 0.35, "rel": -15,
		"desc": "Hedef köyün Kage'si, savaşları, müttefikleri ve gizli hazırlıkları öğrenilir; o köyle savaşta takımların bir yıl üstün."},
	"bōryaku": {"name": "Bōryaku (sabotaj)", "rank": "A", "days": 2, "catch": 0.45, "rel": -25,
		"desc": "Depolar, köprüler, kervanlar: hedef köyün cephesi bir yıl zayıflar; müttefikleri suçu birbirine atar."},
	"ansatsu": {"name": "Ansatsu (suikast)", "rank": "S", "days": 3, "catch": 0.55, "rel": -40,
		"desc": "Hedef köyün gerçek bir ninjası öldürülür. Yakalanırsa savaş çıkar."},
}
## Akatsuki istihbaratı (2026-12-27 Discord önerisi): ANBU takımı ya da tek bir jōnin yollanır; takım güçlü ama göze batar, jōnin
## sessiz ama yalnız. Bilgi üç kademe: üyeler -> av hedefleri -> sığınak. Ölebilir, pusuya düşebilir ya da örgütün teklifine kanabilir.
const AKA_ZOR := 170
const AKA_GUN := 3

static func L():
	return LazyFx.g("Lang")


static func WR():
	return LazyFx.g("WorldRelations")


static func CP():
	return LazyFx.g("ClanPolitics")


static func D() -> Dictionary:
	if not Game.profile.has("kage_ops"):
		Game.profile["kage_ops"] = {"intel": {}, "sabo": {}}
	return Game.profile["kage_ops"]


# ================================================================== savaş
## ANBU Komutanı: her büyük köye savaş (ilişki -40 üstündeyse gerekçesiz: bedelli)
static func war_options(vid: String) -> Array:
	var opts := []
	for v in WR().GREAT + WR().MINOR:
		if v == vid or WR().at_war(vid, v) or Game.village(v).is_empty():
			continue
		var vv: String = v
		var unjust: bool = WR().rel(vid, vv) > -40
		var lab: String = L().t("%s'ye savaş ilan et") % WR().vn(vv)
		if unjust:
			lab += L().t(" (gerekçesiz: halk ve klanlar tepki verir)")
		if WR().annexed(vv) == vid:
			lab += L().t(" (ilhaklı köy: bağımsızlığını ilan eder)")
		if WR().treaty(vid, vv) != "":
			lab += L().t(" (antlaşmayı bozar!)")
		opts.append({"label": lab, "cb": func(): _confirm_war(vid, vv, unjust)})
	return opts


static func _confirm_war(vid: String, foe: String, unjust: bool) -> void:
	var txt: String = L().t("%s ile savaş, Kage-sama? Ninjalarımız ölecek, cephe köyleri yanacak.") % WR().vn(foe)
	if unjust:
		txt += "\n" + L().t("Ortada bir saldırı yok: konsey, klanlar ve halk bunu haksız bir savaş sayacak; öteki köyler bizi saldırgan bilecek.")
	Hud.dialog(L().t("ANBU Komutanı"), txt, [
		{"label": L().t("Savaş ilan et"), "cb": func(): declare(vid, foe, unjust)},
		{"label": L().t("Vazgeç"), "cb": func(): pass}])


static func declare(vid: String, foe: String, unjust: bool) -> void:
	if WR().treaty(vid, foe) != "":
		WR().break_treaty(vid, foe)
	WR().declare_war(vid, foe)
	if unjust:
		for c in CP().clans_of(vid):
			CP().change(vid, c, -6)
		Missions._rep(vid, -10)
		for v in WR().GREAT:
			if v != vid and v != foe:
				WR().change(v, vid, -8)   # saldırgan damgası
		Kage.add_log(L().t("%s'ye gerekçesiz savaş ilan edildi: klanlar huzursuz, öteki köyler bizi saldırgan sayıyor.") % WR().vn(foe))
	Hud.banner(L().t("SAVAŞ"), L().t("%s'ye savaş ilan edildi.") % WR().vn(foe), Color(0.95, 0.3, 0.25))


## Savaş gücüne katkı (WorldRelations.battle bonusu): casusluk ve sabotaj
## Bu köy bizim makamın planını kopyaladı mı (WorldRelations "casus" olayı); ANBU casus kampını dağıtınca silinir
static func calindi(v: String) -> bool:
	return Aging.clock() < float((D().get("bize", {}) as Dictionary).get(v, 0.0))


static func bizden_cal(v: String) -> void:
	if not D().has("bize"):
		D()["bize"] = {}
	D()["bize"][v] = Aging.clock() + Aging.YEAR


static func battle_bonus(a: String, b: String) -> float:
	if a != Progress.home():
		return 0.0
	var now := Aging.clock()
	var bonus := -0.12 if calindi(b) else 0.0   # planlarımız onlarda: aynı üstünlük karşı tarafta
	if now < float((D()["intel"] as Dictionary).get(b, 0.0)):
		bonus += 0.12
	if now < float((D()["sabo"] as Dictionary).get(b, 0.0)):
		bonus += 0.18
	return bonus


# ================================================================== gizli operasyon
static func op_villages(vid: String) -> Array:
	return (WR().GREAT + WR().MINOR).filter(func(v): return v != vid and not Game.village(v).is_empty())


static func ops_menu(vid: String) -> void:
	var opts := []
	for v in op_villages(vid):
		var vv: String = v
		var st: String = WR().state(vid, vv)
		opts.append({"label": "%s (%s, %+d)" % [WR().vn(vv), L().t(st), WR().rel(vid, vv)], "cb": func(): _op_pick(vid, vv)})
	opts.append({"label": L().t("Vazgeç"), "cb": func(): pass})
	Hud.dialog(L().t("ANBU Komutanı"), L().t("Hangi köye gizli operasyon, Kage-sama? Yakalanırsak bütün yük köyümüzün omzuna biner."), opts)


static func _op_pick(vid: String, tgt: String) -> void:
	var opts := []
	for k in OPS:
		var o: Dictionary = OPS[k]
		var kk: String = k
		opts.append({"label": "%s — %s" % [L().t(String(o["name"])), L().t(String(o["desc"]))], "cb": func():
			if kk == "ansatsu":
				_target_pick(vid, tgt)
			else:
				_squad_pick(vid, tgt, kk, "")})
	opts.append({"label": L().t("Vazgeç"), "cb": func(): pass})
	Hud.dialog(L().t("ANBU Komutanı"), L().t("%s'de ne yapılsın?") % WR().vn(tgt), opts)


## Suikast hedefi: o köyün gerçek ninjaları (en güçlü jōnin'ler; Kage en zor)
static func targets(tgt: String) -> Array:
	var ps: Array = WorldPeople.all().values().filter(func(q): return WorldPeople.alive(q) and String(q.get("village", "")) == tgt and not WorldPeople.is_rogue(q) and int(q.get("rank", 0)) >= 2)
	ps.sort_custom(func(a, b): return int(a["level"]) > int(b["level"]))
	return ps.slice(0, 6)


static func _target_pick(vid: String, tgt: String) -> void:
	var opts := []
	for p in targets(tgt):
		var pid := String(p["id"])
		var kg: bool = String(p.get("kage", "")) != ""
		opts.append({"label": "%s%s (Güç %d)" % [String(p["name"]), L().t(" — Kage") if kg else "", int(p["level"])], "cb": func(): _squad_pick(vid, tgt, "ansatsu", pid)})
	if opts.is_empty():
		Hud.dialog(L().t("ANBU Komutanı"), L().t("O köyde hedef alınacak bilinen bir ninja yok."), [])
		return
	opts.append({"label": L().t("Vazgeç"), "cb": func(): pass})
	Hud.dialog(L().t("ANBU Komutanı"), L().t("Kim?"), opts)


static func _diff(op: String, pid: String) -> int:
	var d := int(Kage.RANK_POWER[String(OPS[op]["rank"])])
	if pid != "":
		var p: Dictionary = WorldPeople.get_p(pid)
		d = maxi(d, int(float(p.get("level", 60)) * (1.6 if String(p.get("kage", "")) != "" else 1.1)))
	return d


static func _squad_pick(vid: String, tgt: String, op: String, pid: String) -> void:
	var k: Dictionary = Kage.st()
	var opts := []
	var diff := _diff(op, pid)
	for i in (k["squads"] as Array).size():
		var sq: Dictionary = k["squads"][i]
		if String(sq["status"]) != "hazır":
			continue
		var ii: int = i
		var job := {"op": op, "tgt": tgt, "pid": pid, "diff": diff, "rank": String(OPS[op]["rank"]), "title": "", "pay": 0}
		var ch: float = Kage.success_chance(sq, job)
		opts.append({"label": L().t("%s (güç %d, başarı ~%%%d)") % [String(sq["name"]), int(sq["power"]), int(ch * 100.0)], "cb": func(): send(vid, ii, tgt, op, pid)})
	if opts.is_empty():
		Hud.dialog(L().t("ANBU Komutanı"), L().t("Hazır takım yok, Kage-sama. Görevden dönmelerini bekleyin."), [])
		return
	opts.append({"label": L().t("Vazgeç"), "cb": func(): pass})
	Hud.dialog(L().t("ANBU Komutanı"), L().t("Hangi takım gitsin? Zorluk %d.") % diff, opts)


static func send(vid: String, si: int, tgt: String, op: String, pid: String) -> void:
	var k: Dictionary = Kage.st()
	var sq: Dictionary = k["squads"][si]
	var o: Dictionary = OPS[op]
	var title: String = L().t(String(o["name"])) + " — " + WR().vn(tgt)
	if pid != "":
		title += " (%s)" % String(WorldPeople.get_p(pid).get("name", ""))
	var job := {"id": randi(), "op": op, "tgt": tgt, "pid": pid, "diff": _diff(op, pid), "rank": String(o["rank"]), "title": title, "client": L().t("Gizli"), "pay": 0, "days": int(o["days"])}
	sq["status"] = "görevde"
	sq["busy"] = float(o["days"]) * Kage.DAY_LEN
	sq["job"] = job
	Kage.add_log(L().t("%s gizli göreve çıktı: %s") % [String(sq["name"]), title])
	Hud.msg(L().t("%s yola çıktı. Dönünce ANBU Komutanı rapor verir.") % String(sq["name"]), Color(0.75, 0.8, 0.95), 5.0)


## Kage._finish_job çağırır (job.op varsa): sonuç
static func result(sq: Dictionary, job: Dictionary, ok: bool) -> void:
	if String(job["op"]) == "akatsuki":
		_aka_takim(sq, job, ok)
		return
	var vid := Progress.home()
	var tgt := String(job["tgt"])
	var op := String(job["op"])
	var o: Dictionary = OPS[op]
	var tn: String = WR().vn(tgt)
	sq["status"] = "hazır"
	var rep := ""
	if ok:
		sq["morale"] = mini(100, int(sq["morale"]) + 6)
		match op:
			"teisatsu":
				D()["intel"][tgt] = Aging.clock() + Aging.YEAR
				rep = _intel_report(tgt)
			"bōryaku":
				D()["sabo"][tgt] = Aging.clock() + Aging.YEAR
				for al in WR().allies_of(tgt):
					WR().change(tgt, String(al), -10)   # suç birbirine atılır
				rep = L().t("Sabotaj başarılı: %s'nin depoları ve köprüleri yandı; cephesi bir yıl zayıf. Müttefikleri birbirini suçluyor.") % tn
			"ansatsu":
				var p: Dictionary = WorldPeople.get_p(String(job["pid"]))
				if not p.is_empty() and WorldPeople.alive(p):
					WorldPeople._die(p, "gece yarısı bir suikastçının kılıcıyla öldü")
					rep = L().t("Suikast başarılı: %s öldü. İz bırakılmadı.") % String(p["name"])
		Kage.add_log("✔ " + String(job["title"]) + ": " + rep)
		Hud.dialog(L().t("ANBU Komutanı"), rep, [])
		return
	# başarısız: yaralı döner, yakalanma ihtimali
	sq["morale"] = maxi(10, int(sq["morale"]) - 20)
	sq["status"] = "yaralı"
	sq["busy"] = Kage.DAY_LEN
	var caught: bool = LazyFx.g("Zincir").birik(D(), "iz_" + String(tgt), float(o["catch"]))   # aynı köyde her başarısızlık iz bırakır
	if caught:
		WR().change(vid, tgt, int(o["rel"]))
		rep = L().t("Operasyon başarısız ve takımımız yakalandı: %s olanları biliyor (ilişki %d).") % [tn, int(o["rel"])]
		if (sq["members"] as Array).size() > 2 and int(sq["morale"]) < 50:
			var who = (sq["members"] as Array).pop_back()
			rep += " " + L().t("%s esir düştü, geri dönmedi.") % String(who["name"])
			sq["power"] = Kage._sum_pow(sq)
		if op != "teisatsu" and (WR().rel(vid, tgt) <= WR().WAR_AT or op == "ansatsu") and not WR().at_war(vid, tgt):
			WR().declare_war(tgt, vid)
			rep += " " + L().t("%s bize savaş ilan etti!") % tn
	else:
		rep = L().t("Operasyon başarısız ama takım iz bırakmadan çekildi.")
	Kage.add_log("✘ " + String(job["title"]) + ": " + rep)
	Hud.dialog(L().t("ANBU Komutanı"), rep, [])


# ------------------------------------------------------------------ Akatsuki istihbaratı
static func aka_kademe() -> int:
	return int((D().get("aka", {}) as Dictionary).get("kad", 0))


## Örgütün av hedefini öğrenen köy jinchūriki'sini bir yıl korur (WorldAkatsuki._hunt)
static func aka_uyari() -> bool:
	return Aging.clock() < float((D().get("aka", {}) as Dictionary).get("koru", 0.0))


static func _aka_ekip() -> Array:
	if not D().has("casus"):
		D()["casus"] = []
	return D()["casus"]


static func aka_menu(vid: String) -> void:
	if not WorldAkatsuki.exists():
		Hud.dialog(L().t("ANBU Komutanı"), L().t("Akatsuki diye bir örgütün izine henüz rastlamadık, Kage-sama. Duyarsak ilk siz bileceksiniz."), [])
		return
	if WorldAkatsuki.player_in():
		Hud.dialog(L().t("ANBU Komutanı"), L().t("Akatsuki dosyası... sizin emrinizle kapatılmıştı, Kage-sama."), [])
		return
	var opts := []
	var k: Dictionary = Kage.st()
	var job := {"op": "akatsuki", "diff": AKA_ZOR}
	for i in (k["squads"] as Array).size():
		var sq: Dictionary = k["squads"][i]
		if String(sq["status"]) != "hazır" or (sq["members"] as Array).is_empty():
			continue
		var ii: int = i
		opts.append({"label": L().t("ANBU takımı: %s (güç %d, başarı ~%%%d)") % [String(sq["name"]), int(sq["power"]), int(Kage.success_chance(sq, job) * 100.0)], "cb": func(): _aka_yolla_takim(ii)})
	for p in aka_joninler(vid):
		var pid := String(p["id"])
		opts.append({"label": L().t("Jōnin: %s (Güç %d, başarı ~%%%d)") % [String(p["name"]), int(p["level"]), int(_aka_sans(p) * 100.0)], "cb": func(): _aka_yolla_jonin(pid)})
	if opts.is_empty():
		Hud.dialog(L().t("ANBU Komutanı"), L().t("Yollayacak kimse yok, Kage-sama: takımlar görevde, jōnin'ler de köy dışında."), [])
		return
	opts.append({"label": L().t("Vazgeç"), "cb": func(): pass})
	var bil: String = [L().t("Haklarında hiçbir şey bilmiyoruz."), L().t("Üyelerini biliyoruz; kimin peşinde olduklarını bilmiyoruz."), L().t("Üyelerini ve hedeflerini biliyoruz; sığınaklarını bilmiyoruz."), L().t("Sığınaklarını bile biliyoruz; yeni giden bilgiyi tazeler.")][clampi(aka_kademe(), 0, 3)]
	Hud.dialog(L().t("ANBU Komutanı"), bil + "\n" + L().t("Akatsuki'nin peşine kimi yollayalım? Takım güçlüdür ama göze batar; tek jōnin sessizdir ama yalnızdır. Dönmeyebilirler. Köye bağı zayıf olanı örgüt kendine çekebilir."), opts)


## Köyün gerçek jōnin'leri (Kage, tutsak, görevde olan ve oyuncunun yanındakiler hariç), en güçlü altısı
static func aka_joninler(vid: String) -> Array:
	var ps: Array = WorldPeople.all().values().filter(func(q): return WorldPeople.alive(q) and String(q.get("village", "")) == vid and not WorldPeople.is_rogue(q) \
		and int(q.get("rank", 0)) >= 3 and String(q.get("kage", "")) == "" and not q.get("missing", false) and not q.get("porg", false) and not q.has("jailed") and not WorldAkatsuki.is_member(q))
	ps.sort_custom(func(a, b): return int(a["level"]) > int(b["level"]))
	return ps.slice(0, 6)


static func _aka_sans(p: Dictionary) -> float:
	return clampf(0.2 + float(p["level"]) / 330.0 + int(Kage.st()["upg"].get("istihbarat", 0)) * 0.06, 0.1, 0.9)


static func _aka_yolla_takim(si: int) -> void:
	var sq: Dictionary = Kage.st()["squads"][si]
	if String(sq["status"]) != "hazır":
		return
	sq["status"] = "görevde"
	sq["busy"] = float(AKA_GUN) * Kage.DAY_LEN
	sq["job"] = {"id": randi(), "op": "akatsuki", "tgt": "", "pid": "", "diff": AKA_ZOR, "rank": "S", "title": L().t("Akatsuki istihbaratı"), "client": L().t("Gizli"), "pay": 0, "days": AKA_GUN}
	Kage.add_log(L().t("%s Akatsuki'nin izini sürmeye çıktı.") % String(sq["name"]))
	Hud.msg(L().t("%s yola çıktı. Dönünce ANBU Komutanı rapor verir.") % String(sq["name"]), Color(0.75, 0.8, 0.95), 5.0)


static func _aka_yolla_jonin(pid: String) -> void:
	var p: Dictionary = WorldPeople.get_p(pid)
	if p.is_empty() or not WorldPeople.alive(p) or p.get("missing", false):
		return
	p["missing"] = true   # köyde görünmez, başka işe alınmaz; dönünce kalkar
	_aka_ekip().append({"pid": pid, "bit": Aging.clock() + AKA_GUN * Kage.DAY_LEN})
	WorldPeople.log_event(p, "Akatsuki'nin izini sürmek için gizlice köyden çıktı")
	Kage.add_log(L().t("%s Akatsuki'nin izini sürmeye çıktı.") % String(p["name"]))
	Hud.msg(L().t("%s yola çıktı. Dönünce ANBU Komutanı rapor verir.") % String(p["name"]), Color(0.75, 0.8, 0.95), 5.0)
	Game.save_soon()


## Kage._process her kare çağırır (iç işi saniyede bir): süresi dolan jōnin'in akıbeti. Kagelik bitse de kişi geri döner.
static var _aka_t := 0.0
static func tick(dt: float) -> void:
	_aka_t -= dt
	if _aka_t > 0.0 or not (Game.profile.get("kage_ops") is Dictionary) or Game.paused:
		return
	_aka_t = 1.0
	var l: Array = D().get("casus", [])
	for c in l.duplicate():
		if Aging.clock() < float(c["bit"]):
			continue
		l.erase(c)
		var p: Dictionary = WorldPeople.get_p(String(c["pid"]))
		if p.is_empty() or not WorldPeople.alive(p):
			continue
		p["missing"] = false
		if Kage.is_kage() and not WorldPeople.is_rogue(p):
			_aka_jonin(p)
		return


## Kanma payı: köye bağı zayıf ya da yasta olan kişi teklife daha açık (sadakat 80 üstü kanmaz)
static func _aka_kanar(p: Dictionary) -> bool:
	return LazyFx.g("Zincir").inat(String(p.get("id", "")), "akatsuki") < clampf((80.0 - float(p.get("loyalty", 50))) / 100.0, 0.0, 0.6) + (0.15 if p.get("grief", false) else 0.0)


static func _aka_jonin(p: Dictionary) -> void:
	var nm := String(p["name"])
	if not WorldAkatsuki.exists():
		_aka_rapor(true, L().t("%s döndü: örgüt dağılmış, ortada Akatsuki kalmamış.") % nm)
		return
	var sans := _aka_sans(p)   # gücü ve istihbarat ofisi: yeterse görünmez, azsa yaralanır, çok azsa ölür
	if sans >= 0.6:
		_aka_bilgi(1)
		_aka_rapor(true, L().t("%s kimseye görünmeden döndü.") % nm + "\n" + aka_rapor_metni())
		return
	if _aka_kanar(p):
		_aka_don(p)
		return
	if sans >= 0.4:   # pusu: kaçıp yaralı döner, gördüğü kadarını anlatır
		var gordu := sans >= 0.5
		if gordu:
			_aka_bilgi(1)
		WorldPeople.log_event(p, "Akatsuki'nin pususundan yaralı kurtuldu")
		_aka_rapor(gordu, L().t("%s pusuya düştü; ağır yaralı ama sağ döndü.") % nm + ("\n" + aka_rapor_metni() if gordu else " " + L().t("İşe yarar bir şey öğrenemedi.")))
		return
	var kim := _aka_uye()
	WorldPeople._die(p, "Akatsuki'nin izini sürerken %s tarafından öldürüldü" % kim)
	var not_: bool = int(Kage.st()["upg"].get("istihbarat", 0)) >= 1   # ölmeden önce yolladığı şahin
	if not_:
		_aka_bilgi(1)
	_aka_rapor(false, L().t("%s geri dönmeyecek, Kage-sama. %s onu öldürmüş.") % [nm, kim] + ("\n" + L().t("Ölmeden önce şahiniyle bir not yollamış.") + "\n" + aka_rapor_metni() if not_ else ""))


static func _aka_uye() -> String:
	var ms: Array = WorldAkatsuki.members()
	return String(ms.pick_random()["name"]) if not ms.is_empty() else L().t("Akatsuki'nin bir üyesi")


## Taraf değiştirir: gerçekten kaçak olur (Bingo Kitabı), yeterince güçlüyse boş yüzüğü takar; köyün planlarını da götürür
static func _aka_don(p: Dictionary) -> void:
	WorldPeople.defect(p, "Akatsuki'nin peşine yollandı, teklifine kandı ve köyüne sırt çevirdi")
	var ek := ""
	var sl: Array = WorldAkatsuki.D()["slots"]
	var bos := sl.find("", 1)
	if bos >= 0 and int(p["level"]) >= WorldAkatsuki.MEMBER_LV and not WorldAkatsuki.player_leads() and not WorldAkatsuki._ring_held():
		sl[bos] = String(p["id"])
		WorldPeople.log_event(p, "Akatsuki'ye katıldı; %s yüzüğünü taktı" % WorldAkatsuki.ring(bos))
		ek = " " + L().t("Artık %s yüzüğünü takıyor.") % WorldAkatsuki.ring(bos)
	if D().has("aka"):
		D()["aka"]["koru"] = 0.0   # korumanın nasıl kurulduğunu örgüt öğrendi
	Missions._rep(Progress.home(), -4)
	_aka_rapor(false, L().t("%s bize ihanet etti, Kage-sama. Örgütün teklifine kanıp köye sırt çevirdi.") % String(p["name"]) + ek)
	Hud.banner(L().t("İHANET"), L().t("%s Akatsuki'nin yanına geçti.") % String(p["name"]), Color(0.9, 0.3, 0.3))


static func _aka_takim(sq: Dictionary, job: Dictionary, ok: bool) -> void:
	sq["status"] = "hazır"
	var nm := String(sq["name"])
	if not WorldAkatsuki.exists():
		_aka_rapor(true, L().t("%s döndü: örgüt dağılmış, ortada Akatsuki kalmamış.") % nm)
		return
	if ok:
		sq["morale"] = mini(100, int(sq["morale"]) + 6)
		_aka_bilgi(2 if int(Kage.st()["upg"].get("istihbarat", 0)) >= 2 else 1)
		_aka_rapor(true, L().t("%s kimseye görünmeden döndü.") % nm + "\n" + aka_rapor_metni())
		return
	sq["status"] = "yaralı"
	sq["busy"] = Kage.DAY_LEN
	sq["morale"] = maxi(10, int(sq["morale"]) - 25)
	var txt: String = L().t("%s pusuya düştü.") % nm
	var ms: Array = sq["members"]
	if ms.size() > 2 and int(sq["morale"]) < 60:
		var who: Dictionary = ms.pop_at(randi_range(1, ms.size() - 1))
		var CF = LazyFx.g("ClanFolk")
		var vid := Progress.home()
		var fp: Dictionary = CF.rec(vid, String(who["cid"])).get("m", {}).get(String(who["pid"]), {}) if who.has("pid") else {}
		if not fp.is_empty() and Kage.gonul(sq) < 0.0:   # klanı Kage'ye bağlı olan kanmaz
			CF.kill_one(vid, String(who["cid"]), fp, "köyünden kaçtı")
			var np: Dictionary = WorldPeople.new_person(vid, 3, "" if CF.is_fam(String(who["cid"])) else String(who["cid"]))
			if np.is_empty():
				txt += " " + L().t("%s geri dönmedi.") % String(who["name"])
			else:
				np["name"] = String(who["name"])
				np["female"] = bool(fp.get("f", false))
				np["look"] = WorldPeople._make_look(np)
				np["level"] = maxi(int(np["level"]), CF.level_of(fp))
				sq["power"] = Kage._sum_pow(sq)
				Kage.add_log("✘ " + txt)
				_aka_don(np)
				return
		else:
			if not fp.is_empty():
				CF.kill_one(vid, String(who["cid"]), fp, "Akatsuki'nin izini sürerken öldü")
				if not CF.is_fam(String(who["cid"])):
					CP().change(vid, String(who["cid"]), -6, L().t("%s görevde öldü") % String(who["name"]))
			txt += " " + L().t("%s öldü.") % String(who["name"])
		sq["power"] = Kage._sum_pow(sq)
	if int(Kage.st()["upg"].get("istihbarat", 0)) >= 1:
		_aka_bilgi(1)
		txt += "\n" + L().t("Yine de elleri boş dönmediler.") + "\n" + aka_rapor_metni()
	_aka_rapor(false, txt)


static func _aka_bilgi(n: int) -> void:
	if not D().get("aka") is Dictionary:
		D()["aka"] = {"kad": 0, "koru": 0.0}
	var a: Dictionary = D()["aka"]
	a["kad"] = mini(3, int(a["kad"]) + n)
	if int(a["kad"]) >= 2:
		a["koru"] = Aging.clock() + Aging.YEAR
	if int(a["kad"]) >= 3:
		var c: Vector3 = WorldAkatsuki.cave_pos()
		if c != Vector3.ZERO:
			Game.profile["waypoint"] = [c.x, c.y, c.z, L().t("Akatsuki sığınağı")]


static func aka_rapor_metni() -> String:
	var s: Array = []
	var kad := aka_kademe()
	if kad >= 1:
		var ld: Dictionary = WorldAkatsuki.leader()
		if not ld.is_empty():
			s.append(L().t("Lider: %s (Güç %d)") % [String(ld["name"]), int(ld["level"])])
		var ad: Array = WorldAkatsuki.members().filter(func(q): return q != ld).map(func(q): return "%s (%s, %d)" % [String(q["name"]), WR().vn(String(q["village"])), int(q["level"])])
		s.append(L().t("Üyeler: %s") % (", ".join(PackedStringArray(ad)) if not ad.is_empty() else L().t("yok")))
	if kad >= 2:
		var hd: Array = []
		var asg: Dictionary = WorldAkatsuki.D()["assign"]
		var bs: Dictionary = TailedBeasts.beasts()
		for key in asg:
			var b := String(asg[key])
			if b == "":
				continue
			var hv := String(((bs.get(b, {}) as Dictionary).get("host", {}) as Dictionary).get("village", ""))
			hd.append(TailedBeasts._bname(b) + (" (%s)" % WR().vn(hv) if hv != "" else ""))
		s.append(L().t("Peşinde oldukları: %s") % (", ".join(PackedStringArray(hd)) if not hd.is_empty() else L().t("şu an kimse")))
		s.append(L().t("Bir yıl boyunca jinchūriki'miz sıkı korumada: örgütün onu alması yarı yarıya zor."))
	if kad >= 3:
		s.append(L().t("Sığınakları bulundu; yerini haritanızda işaretledim."))
	return "\n".join(PackedStringArray(s))


static func _aka_rapor(iyi: bool, txt: String) -> void:
	Kage.add_log(("✔ " if iyi else "✘ ") + L().t("Akatsuki istihbaratı") + ": " + txt.replace("\n", " · "))
	Hud.dialog(L().t("ANBU Komutanı"), txt, [])
	Game.save_soon()


static func _intel_report(tgt: String) -> String:
	var lines := []
	lines.append(L().t("Casusluk raporu: %s") % WR().vn(tgt))
	var kp: Dictionary = CP()._kage_person(tgt)
	if not kp.is_empty():
		lines.append(L().t("Kage: %s (Güç %d)") % [String(kp.get("name", "?")), int(kp.get("level", 0))])
	var ws: Array = WR().wars_of(tgt)
	lines.append(L().t("Savaştığı köyler: %s") % (", ".join(PackedStringArray(ws.map(func(x): return WR().vn(String(x))))) if not ws.is_empty() else L().t("yok")))
	var al: Array = WR().allies_of(tgt)
	lines.append(L().t("Müttefikleri: %s") % (", ".join(PackedStringArray(al.map(func(x): return WR().vn(String(x))))) if not al.is_empty() else L().t("yok")))
	var plots: Array = CP().clans_of(tgt).filter(func(c): return int(CP().rec(tgt, c).get("plot", 0)) >= 1)
	if not plots.is_empty():
		lines.append(L().t("Gizlice toplanan klanlar: %s") % ", ".join(PackedStringArray(plots.map(func(c): return CP().cn(c)))))
	var jin: Array = []
	var bs: Dictionary = TailedBeasts.beasts()
	for b in bs:
		var h: Dictionary = (bs[b] as Dictionary).get("host", {})
		if String(h.get("village", "")) == tgt:
			jin.append(TailedBeasts._bname(String(b)))
	if not jin.is_empty():
		lines.append(L().t("Jinchūriki: %s") % ", ".join(PackedStringArray(jin)))
	lines.append(L().t("Bir yıl boyunca bu köyle savaşta takımlarımız bir adım önde."))
	return "\n".join(PackedStringArray(lines))


# ================================================================== klanlar
## Kıdemli Danışman: sığınma teklifi ve yok etme emri
static func clan_options(vid: String) -> Array:
	return [
		{"label": L().t("Başka köyden bir klanı köye kat"), "cb": func(): _absorb_menu(vid)},
		{"label": L().t("Bir klanın yok edilmesini emret"), "cb": func(): _purge_menu(vid)},
	]


## Sığınma adayı: başka köyde Kage'sine küsmüş (bağlılık -20 altı) ya da köyü düşmüş klanlar
static func absorb_candidates(vid: String) -> Array:
	var out := []
	for v in WR().GREAT + WR().MINOR:
		if v == vid:
			continue
		var fallen: bool = LazyFx.g("VillageFall").down(v)
		for c in CP().clans_of(v):
			if CP().clans_of(vid, true).has(c):
				continue
			if fallen or int(CP().rec(v, c)["rel"]) <= -20:
				out.append([v, c])
	return out


static func absorb_cost(v: String, c: String) -> int:
	return 20000 + CP().pop(v, c) * 600


static func _absorb_menu(vid: String) -> void:
	var opts := []
	for vc in absorb_candidates(vid):
		var v := String(vc[0])
		var c := String(vc[1])
		var paid := absorb_paid(v, c)
		opts.append({"label": (L().t("%s klanı (%s, %d kişi) — %d Ryō") % [CP().cn(c), WR().vn(v), CP().pop(v, c), absorb_cost(v, c)]) + ((L().t(" (ödenen %d)") % paid) if paid > 0 else ""), "cb": func(): absorb(vid, v, c)})
	if opts.is_empty():
		Hud.dialog(L().t("Kıdemli Danışman"), L().t("Şu an başka köyde Kage'sine küsmüş, yurt arayan bir klan yok. Klanların dertleri büyüdükçe kapımızı çalan olur."), [])
		return
	opts.append({"label": L().t("Vazgeç"), "cb": func(): pass})
	Hud.dialog(L().t("Kıdemli Danışman"), L().t("Kage'sine küsmüş klanlar sığınak arıyor. Onlara ev, mahalle ve koruma sözü veririz; geldikleri köy bunu unutmaz."), opts)


## Sığınma bedeli parça parça ödenebilir (2026-12-10 Discord: "Uchiha 800k, bir kerede imkânsız"): hazineden ya da kendi cebinden
## ödenen pay klan başına birikir (kayıtta), tamamlanınca klan yerleşir.
static func absorb_paid(fr: String, c: String) -> int:
	return int((Kage.st().get("absorb_paid", {}) as Dictionary).get(fr + "|" + c, 0))


static func _absorb_pay(vid: String, fr: String, c: String, from_treasury: bool) -> void:
	var k: Dictionary = Kage.st()
	if not k.has("absorb_paid"):
		k["absorb_paid"] = {}
	if not CP().clans_of(fr).has(c):   # klan çoktan yerleşti / dağıldı
		return
	var key := fr + "|" + c
	var left := absorb_cost(fr, c) - absorb_paid(fr, c)
	var have: int = int(k["funds"]) if from_treasury else int(Game.profile.get("ryo", 0))
	var pay := mini(left, have)
	if pay <= 0:
		Hud.msg(L().t("Ödeyecek para yok."), Color(1, 0.6, 0.4))
		return
	if from_treasury:
		k["funds"] = int(k["funds"]) - pay
	else:
		Game.profile["ryo"] = int(Game.profile["ryo"]) - pay
	k["absorb_paid"][key] = absorb_paid(fr, c) + pay
	Hud.msg(L().t("%s klanının sığınağına %d Ryō ödendi (%d / %d).") % [CP().cn(c), pay, absorb_paid(fr, c), absorb_cost(fr, c)], Color(0.95, 0.85, 0.5))
	absorb(vid, fr, c)


static func absorb(vid: String, fr: String, c: String) -> void:
	var cost := absorb_cost(fr, c)
	var k: Dictionary = Kage.st()
	var paid := absorb_paid(fr, c)
	if paid < cost:
		var left := cost - paid
		var po := []
		if int(k["funds"]) > 0:
			po.append({"label": L().t("Hazineden öde (%d Ryō)") % mini(left, int(k["funds"])), "cb": func(): _absorb_pay(vid, fr, c, true)})
		if int(Game.profile.get("ryo", 0)) > 0:
			po.append({"label": L().t("Kendi cebinden öde (%d Ryō)") % mini(left, int(Game.profile.get("ryo", 0))), "cb": func(): _absorb_pay(vid, fr, c, false)})
		po.append({"label": L().t("Sonra"), "cb": func(): pass})
		Hud.dialog(L().t("Kıdemli Danışman"), L().t("%s klanının sığınma bedeli %d Ryō; şimdiye dek %d ödendi, %d kaldı. Parça parça ödeyebilirsiniz; ödenen kaybolmaz.") % [CP().cn(c), cost, paid, left], po)
		return
	(k.get("absorb_paid", {}) as Dictionary).erase(fr + "|" + c)
	var n: int = CP().pop(fr, c)
	LazyFx.g("ClanFolk").move_clan(c, fr, vid)
	var pd: Dictionary = CP().D()
	if pd.has(fr):
		(pd[fr] as Dictionary).erase(c)
	var r: Dictionary = CP().rec(vid, c)
	r["rel"] = 25   # sığınağı veren Kage'ye minnet
	WR().change(vid, fr, -15)
	for c2 in CP().clans_of(vid):
		if c2 != c:
			CP().change(vid, c2, -3)   # yerleşik klanlar mahalle paylaşımından hoşnut değil
	Kage.add_log(L().t("%s klanı (%d kişi) %s'den köyümüze sığındı (−%d Ryō).") % [CP().cn(c), n, WR().vn(fr), cost])
	WR()._news(L().t("%s klanı %s'yi terk edip %s'ye sığındı.") % [CP().cn(c), WR().vn(fr), WR().vn(vid)])
	Hud.banner(L().t("YENİ KLAN"), L().t("%s klanı köye yerleşti: %d kişi. %s bunu unutmayacak.") % [CP().cn(c), n, WR().vn(fr)], Color(0.95, 0.85, 0.5))


static func _purge_menu(vid: String) -> void:
	var opts := []
	var kc: String = Kage.kage_clan(vid)
	for c in CP().clans_of(vid):
		if c == kc:
			continue
		var cc: String = c
		opts.append({"label": L().t("%s klanı (%d kişi, %d ninja)") % [CP().cn(c), CP().pop(vid, c), LazyFx.g("ClanFolk").ninjas(vid, c).size()], "cb": func(): _purge_confirm(vid, cc)})
	opts.append({"label": L().t("Vazgeç"), "cb": func(): pass})
	Hud.dialog(L().t("Kıdemli Danışman"), L().t("...Bunu gerçekten istiyor musunuz, Kage-sama? Hangi klan?"), opts)


static func _purge_confirm(vid: String, c: String) -> void:
	var plot: bool = int(CP().rec(vid, c).get("plot", 0)) >= 1
	var txt: String = L().t("%s klanının tamamı, çocuklar dahil, bir gecede. ANBU yapar; kimse bilmeyecek. Ama sağ kalan biri olursa intikam peşine düşer, öteki klanlar korkar ve sır sızarsa halk sizi asla affetmez.") % CP().cn(c)
	if plot:
		txt += "\n" + L().t("(Klan gizlice darbe hazırlığında: konsey bunu bir ölçüde anlayışla karşılar.)")
	Hud.dialog(L().t("Kıdemli Danışman"), txt, [
		{"label": L().t("Emri ver"), "cb": func(): purge(vid, c)},
		{"label": L().t("Vazgeç"), "cb": func(): pass}])


static func purge(vid: String, c: String) -> void:
	var CF = LazyFx.g("ClanFolk")
	var plot: bool = int(CP().rec(vid, c).get("plot", 0)) >= 1
	var total: int = CP().pop(vid, c)
	var spare: int = 1   # kanon: biri hep kurtulur
	var dead: int = CF.kill(vid, c, maxi(0, total - spare), "%s katliamında öldü" % CP().cn(c))
	var surv := ""
	if spare > 0:
		var left: Array = CF.members(vid, c).filter(func(p): return not p.get("d", false))
		if not left.is_empty():
			surv = CF.pname(left[0], c)
			CP().rec(vid, c)["avenger"] = surv
	var r: Dictionary = CP().rec(vid, c)
	r["seat"] = false
	r["plot"] = 0
	for c2 in CP().clans_of(vid):
		if c2 != c:
			CP().change(vid, c2, -8 if plot else -15)   # korku
	var leaked: bool = not plot or int(Kage.st()["upg"].get("istihbarat", 0)) < 1   # darbe planı yoksa kimse gerekçeye inanmaz
	if leaked:
		Missions._rep(vid, -25)
		for v in WR().GREAT:
			if v != vid:
				WR().change(v, vid, -6)
		WR()._news(L().t("Söylenti: %s klanı bir gecede yok edildi. Emri köyün Kage'sinin verdiği konuşuluyor.") % CP().cn(c), Color(1, 0.4, 0.4))
	else:
		WR()._news(L().t("%s klanı bir gecede yok oldu. Faili bilinmiyor.") % CP().cn(c), Color(1, 0.55, 0.5))
	var msg: String = L().t("%s klanından %d kişi öldü.") % [CP().cn(c), dead]
	if surv != "":
		msg += " " + L().t("Biri kurtuldu: %s. İntikam yemini ettiği söyleniyor.") % surv
	msg += " " + (L().t("Sır sızdı: halk ve öteki köyler biliyor.") if leaked else L().t("Sır şimdilik saklı."))
	Kage.add_log(L().t("Yok etme emri: ") + msg)
	Hud.dialog(L().t("ANBU Komutanı"), msg, [])
