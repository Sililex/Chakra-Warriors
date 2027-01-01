class_name Stats
extends RefCounted
## Profil (sözlük) üzerinden türetilmiş değerler.


## Klan pasif bonusu (data/clans.json "bonus": hp, chakra düz; melee, jutsu, speed oran)
static func clan_bonus(p: Dictionary, key: String) -> float:
	return float(Data.clans.get(p.get("clan", "none"), {}).get("bonus", {}).get(key, 0.0)) + preload("res://scripts/core/hayat.gd").bonus(p, key)   # + hayat modu iyi / kötü yönleri


# ------------------------------------------------------------------ yetenek ağacı (data/skills.json)
## Öğrenilen düğümlerin bir etkisinin toplamı (ör. "melee", "seal_speed", "leap")
## Yetenek ağacı kaldırıldı (2026-11-02): eski düğüm etkileri artık USTALIKTAN türer (yaptıkça gelişme) + Efsane Yolu bonusları
static func skill(p: Dictionary, key: String) -> float:
	var M = func(k: String) -> float: return Mastery.get_v(p, k)
	var v = 0.0
	match key:
		"guard": v = M.call("taijutsu") * 0.004
		"def": v = 0.0   # alınan hasar azaltma kaldırıldı (kullanıcı 2026-11-16)
		"regen_chakra": v = M.call("chakra") * 0.01
		"regen_hp": v = M.call("dayaniklilik") * 0.01
		"poison_resist": v = M.call("dayaniklilik") * 0.004
		"wall_run", "leap": v = M.call("hiz") * 0.004
		"throw_dmg": v = M.call("kenjutsu") * 0.005
		"gen_resist": v = maxf(M.call("chakra"), M.call("genjutsu")) * 0.004   # genjutsuyu bilen onu tanır
		"sense", "stealth": v = M.call("chakra") * 0.004
		"gen_power": v = M.call("genjutsu") * 0.004
		"combo":
			var tai: float = M.call("taijutsu")
			if bool(p.get("weapon_drawn", false)) and not Gear.weapon(p).is_empty():
				tai = maxf(tai, M.call("kenjutsu"))
			v = vurus_hizi(tai)
	return v + LegendPaths.passive(p, key)


## Taijutsu dövüş hızı (2026-12-27): vuruş ve animasyonu bu oranda hızlanır; düşman da aynı eğriyi kullanır (Enemy).
## Ustalık 25: +%10, 50: +%17, 100: +%25, 300: +%38; büyüdükçe yavaşlar, +%50'yi geçmez
static func vurus_hizi(tai: float) -> float:
	return 0.5 * tai / (tai + 100.0)


## Öğrenilen düğümler bu bayrağı açıyor mu (ör. "genjutsu", "gentle_fist", "elem2")
## Açılımlar: hikâye bayrakları (profile.skills: sage, gates, jinchuriki...) ya da ustalık eşiği (yaptıkça gelişme)
const UNLOCK_AT := {"kai": ["chakra", 20.0], "sensor": ["chakra", 35.0], "multi_throw": ["kenjutsu", 25.0], "genjutsu": ["genjutsu", 30.0],
	"elem2": ["ninjutsu", 40.0], "elem3": ["ninjutsu", 75.0], "strong_fist": ["taijutsu", 40.0], "wire": ["kenjutsu", 30.0],
	"barrier": ["ninjutsu", 50.0], "shape": ["ninjutsu", 50.0], "scroll_store": ["ninjutsu", 20.0], "gen_reflect": ["genjutsu", 60.0],
	"scalpel": ["chakra", 45.0], "mark_teleport": ["ninjutsu", 80.0], "byakugou": ["chakra", 90.0], "uzun_atlama": ["hiz", 80.0]}
static func has_unlock(p: Dictionary, flag: String) -> bool:
	if flag in p.get("skills", []):
		return true
	if flag == "gentle_fist":
		return String(p.get("clan", "")) == "hyuga" and Mastery.get_v(p, "taijutsu") >= 15.0
	var u = UNLOCK_AT.get(flag)
	return u != null and Mastery.get_v(p, u[0]) >= float(u[1])


## Element bonusu: el_main (ana doğa), el_all, el_<doğa>
static func element_bonus(p: Dictionary, el: String) -> float:
	if el == "":
		return 0.0
	var v = skill(p, "el_all") + skill(p, "el_" + el)
	var els: Array = p.get("elements", [])
	if not els.is_empty() and els[0] == el:
		v += skill(p, "el_main")
	return v


## Silah stili bonusu (w_<stil> + w_all)
static func weapon_bonus(p: Dictionary, style: String) -> float:
	return skill(p, "w_all") + skill(p, "w_" + style)


## Düğüm öğrenilebilir mi? "" = evet, değilse Türkçe sebep
static func skill_block(p: Dictionary, sid: String) -> String:
	var n = Data.skills.get("nodes", {}).get(sid)
	if n == null:
		return "Bilinmeyen yetenek"
	if sid in p.get("skills", []):
		return "Zaten öğrenildi"
	if int(p.get("level", 1)) < int(n["level"]):
		return "Ustalık gücü %d gerekli" % int(n["level"])
	if int(p.get("sp", 0)) < int(n["cost"]):
		return "%d yetenek puanı gerekli" % int(n["cost"])
	for r in n["req"]:
		if not r in p.get("skills", []):
			return "Önce: %s" % Data.skills["nodes"].get(r, {}).get("name", r)
	var need: Dictionary = n.get("need", {})
	if need.get("clanless", false) and String(p.get("clan", "none")) != "none":
		return "Yalnızca klansız ninjalar"
	if need.has("rank") and Gear.eff_rank(p) < int(need["rank"]):
		return "%s rütbesi gerekli" % Data.RANKS[mini(int(need["rank"]), Data.RANKS.size() - 1)]
	if need.get("eye", false) and p.get("look", {}).get("eye_r") == null and p.get("look", {}).get("eye_l") == null:
		return "Bir dōjutsu gözü gerekli"
	if need.has("clan_any") and not String(p.get("clan", "")) in need["clan_any"]:
		var ek = int(need.get("or_eye", 0))
		var has_eye = false
		for k in ["eye_r", "eye_l"]:
			var e = p.get("look", {}).get(k)
			if e != null and int(e.get("kind", 0)) == ek:
				has_eye = true
		if not has_eye:
			return "Klan şartı: %s" % ", ".join(need["clan_any"])
	if need.get("kg", false) and p.get("natures", []).is_empty() and not Data.clans.get(String(p.get("clan", "")), {}).has("kg_natures"):
		return "Bir kekkei genkai gerekli"
	return ""


## Öğren: puanı düşer, etkileri uygular. elem2/elem3 için doğa seçimi çağıranın işidir.
static func learn_skill(p: Dictionary, sid: String) -> bool:
	if skill_block(p, sid) != "":
		return false
	p["sp"] = int(p["sp"]) - int(Data.skills["nodes"][sid]["cost"])
	p["skills"].append(sid)
	return true


## Sıfırlama: ağaç düğümlerinin puanı geri verilir (sennin, jinchūriki gibi hikâye bayrakları kalır)
## Klan yenilenme çarpanları (oyuncu ve NPC aynı): Uzumaki can 3x / chakra 1.5x, Senju (ya da nakil Senju hücresi) can 2x / chakra 2x
static func clan_hp_regen(clan: String, senju_dna := false) -> float:
	if clan == "uzumaki":
		return 3.0
	if clan == "senju" or senju_dna:
		return 2.0
	return 1.0


static func clan_chakra_regen(clan: String, senju_dna := false) -> float:
	return maxf(float(Data.clans.get(clan, {}).get("regen", 1.0)), 2.0 if senju_dna else 1.0)


## Klanın chakra havuzu çarpanı (data/clans.json "reserve", oyuncu Cottos'un önerisi 2026-12-30). Senju hücresi / kanı başka klanda
## havuzu iki katına çıkarır; zaten dev havuzlu klanda üst sınır REZERV_TAVAN. Oyuncu ve düşman aynı.
const REZERV_TAVAN := 2.4
static func clan_reserve(clan: String, senju_dna := false) -> float:
	var r := float(Data.clans.get(clan, {}).get("reserve", 1.0))
	return maxf(r, minf(r * 2.0, REZERV_TAVAN)) if senju_dna and clan != "senju" else r


## JİNCHŪRİKİ (kullanıcı 2026-12-30: "jinchuuriki olmak da chakra versin... ama onu dengelemen lazım"): kuyruk sayısı arttıkça havuz büyür,
## ama payın yalnız %40'ı baştan gelir, gerisi canavarın güveniyle açılır. Bedeli: canavarın chakrası sahibinin kontrolünü bozar
## (Naruto'nun genç hâli), güven tam olana dek dolum %30'a kadar yavaşlar. Klan havuzuyla toplanır, tavan JIN_TAVAN. Düşman jinchūriki aynı.
const JIN_TAVAN := 2.8
static func jin_havuz(kuyruk: int, guven: float) -> float:
	return (0.30 + 0.07 * kuyruk) * lerpf(0.4, 1.0, clampf(guven / 100.0, 0.0, 1.0)) if kuyruk > 0 else 0.0


static func jin_dolum(kuyruk: int, guven: float) -> float:
	return lerpf(0.7, 1.0, clampf(guven / 100.0, 0.0, 1.0)) if kuyruk > 0 else 1.0


## [kuyruk sayısı, güven]: oyuncunun etkin canavarı (On Kuyruk: 10, tam uyum)
static func jin_of(p: Dictionary) -> Array:
	if p.get("jubi_jinchuriki", false):
		return [10, 100.0]
	var id := String(p.get("jinchuriki", ""))
	if id == "":
		return [0, 0.0]
	return [int(LazyFx.g("BeastModels").INFO.get(id, {}).get("tails", 0)), float(TailedBeasts.trust(id))]


## CHAKRA DOLUMU (/sn, 2026-12-30): C ile doldurma kalktı; dolumu chakra kontrolü belirler. Dövüşte de sürer; dövüşten çıkınca
## hemen değil 5. saniyeden sonra yavaş yavaş hızlanır (kaçıp doldurup dönmek işe yaramasın). Oyuncu ve düşman aynı.
const SAKIN_BAS := 5.0
const SAKIN_TAM := 25.0
const SAKIN_KAT := 6.0
static func chakra_dolum(ustalik: float, clan: String, senju_dna: bool, sakin: float) -> float:
	return (0.5 + ustalik * 0.04) * clan_chakra_regen(clan, senju_dna) * lerpf(1.0, SAKIN_KAT, clampf((sakin - SAKIN_BAS) / (SAKIN_TAM - SAKIN_BAS), 0.0, 1.0))


static func respec(p: Dictionary) -> int:
	var nodes: Dictionary = Data.skills.get("nodes", {})
	var back = 0
	var keep = []
	for sid in p.get("skills", []):
		if nodes.has(sid) and not sid in ["elem2", "elem3", "genjutsu"]:
			back += int(nodes[sid]["cost"])
		else:
			keep.append(sid)
	p["skills"] = keep
	p["sp"] = int(p.get("sp", 0)) + back
	return back


## Dükkân fiyatı (Pazarlıkçı, Tüccar Dostu, Diplomat): en fazla %35 indirim
## Kekkei genkai doğaları (kg düğümü bunlara güç verir)
const KG_NATURES := ["mokuton", "hyoton", "yoton", "futton", "ranton", "shakuton", "bakuton", "jiton", "shoton", "jinton", "jinton_swift", "koton", "taiton", "meiton", "deiton"]


## Oyuncu kaynaklı jutsunun kategori/doğa çarpanı (genjutsu, fūinjutsu, kekkei genkai)
static func jutsu_cat_mult(p: Dictionary, category: String, el: String) -> float:
	var m = 1.0
	if category == "genjutsu":
		m += skill(p, "gen_power")
	if category == "fuinjutsu":
		m += skill(p, "fuin")
	if el in KG_NATURES:
		m += skill(p, "kg")
	return m


## Algılama yarıçapı (minimap/pusula düşman gösterimi): temel 70 m
static func sense_radius(p: Dictionary) -> float:
	if has_unlock(p, "sensor"):
		return 600.0
	return 70.0 * (1.0 + skill(p, "sense") * 4.0)


## Tek kullanımlık aletler (kanon: Kahraman Suyu, Inochi no Karē, Bijūgan): alet yuvasında ama her kullanımda biri düşer
const SINGLE_USE_TOOLS := ["eiyu_mizu", "inochi_kare", "bijugan"]


## Tekrar kullanılan araçlar: bir kez alınır, bitmez. Öbür bütün aletler, merhem ve Asker Hapı SAYILIDIR (kullanıcı 2026-12-27)
const KALICI_ALET := ["hiko_tsubasa", "yuki_ita", "okarina", "boenkyo", "nuno_maki", "sode_kunai"]
const SERI_ALET := ["kunai", "shuriken", "senbon"]   # paketle satılır, kısa beklemeli, saplandığı yerden toplanır
static func unlimited(id: String) -> bool:
	return id in KALICI_ALET


## Eski kayıt: aletler "sende var" diye 1 yazılıydı; bir kez başlangıç sayısına tamamlanır
static func normalize_unlimited(p: Dictionary) -> void:
	var inv: Dictionary = p.get("inventory", {})
	for k in inv.keys():
		if unlimited(String(k)) and int(inv[k]) > 1:
			inv[k] = 1
	if p.get("alet_sayili", false):
		return
	p["alet_sayili"] = true
	for k in inv.keys():
		var id := String(k)
		if int(inv[k]) > 0 and String(Data.items.get(id, {}).get("kind", "")) == "throw" and not unlimited(id) and not id in SINGLE_USE_TOOLS:
			inv[k] = maxi(int(inv[k]), 20 if id in SERI_ALET else 5)
	for id in ["salve", "pill"]:
		inv[id] = maxi(int(inv.get(id, 0)), 3)


## Oyuncunun eşyasından n adet düş (kalıcı araç düşmez); biten alet seçiliyse sıradakine geçilir
static func harca(id: String, n := 1) -> void:
	if unlimited(id) or Game.has_meta("sandbox"):
		return
	var inv: Dictionary = Game.profile.get("inventory", {})
	inv[id] = maxi(0, int(inv.get(id, 0)) - n)
	if int(inv[id]) == 0 and String(Game.profile.get("throw_sel", "")) == id:
		Hud.msg("%s bitti." % Data.items.get(id, {"name": id})["name"], Color(1, 0.75, 0.5))
		PlayerCombat.next_tool()


## Dükkânda bir alışta gelen adet (satışta fiyat buna bölünür)
static func paket(id: String) -> int:
	return 10 if id in SERI_ALET else 1


static func alet_bekleme(id: String) -> float:
	return 3.0 if id in SERI_ALET else PlayerCombat.TOOL_CD


## Sarf malzemesi istif sınırı: merhem/hap 10, atılabilir 40; "carry" ile artar
static func carry_cap(p: Dictionary, id: String) -> int:
	var base = 40 if id in ["kunai", "shuriken", "senbon"] else (20 if id in ["tag", "smoke", "hikaridama", "togarashi_dama", "kibaku_fuda"] else 10)
	return int(base * (1.0 + skill(p, "carry")))


static func price(base: int) -> int:
	var pazar := 0.0   # Kage'nin pazar yatırımı: seviye başına yüzde 5
	if Kage.is_kage():
		pazar = 0.05 * int(Kage.st()["upg"].get("pazar", 0))
	return int(round(base * clampf(1.0 + skill(Game.profile, "shop") - pazar, 0.6, 1.0)))


## Ninja can eğrisi (NPC ninjalarla ORTAK): Güç/seviye L olan bir ninjanın tabanı. Sınav rakipleri ve köy ninjaları
## (events._rival_enemy 180 + L*18, Enemy.setup x(0.75 + L*0.004)) bununla aynı; oyuncu da aynı kuralla — eskiden oyuncu
## 100 + dayanıklılık*8 ile aynı Güç'teki NPC'nin 1/3'ü kadar candaydı.
static func ninja_hp(lv: float) -> float:
	return (180.0 + lv * 18.0) * (0.75 + lv * 0.004)


## NPC ninja eğrisi (TEK KAYNAK): Güç L olan bir ninjanın canı ve gücü. Rol çarpanı yalnız elitler için küçük pay
## (köy muhafızı 1.1, köy jōnin takımı 1.2, ANBU/av-ninjası 1.35). Eskiden her kaynak kendi formülünü kullanıyordu:
## aynı rütbedeki yol jōnin'i ile köy jōnin'i arasında 3-4 kat fark vardı (biri çok kolay, öteki kesilemiyordu).
## Can: Enemy.setup ninja türlerinde ayrıca x(0.75 + L*0.004) uygular (oyuncunun ninja_hp'siyle aynı eğri).
static func npc_ninja(a: Dictionary, lv: int, role := 1.0) -> void:
	a["level"] = lv
	a["hp"] = (180.0 + lv * 18.0) * role
	a["power"] = npc_power(lv) * lerpf(1.0, role, 0.5)
	a["npc_curve"] = true   # Enemy.setup ayrıca seviye çarpanı uygulamaz (oyuncuda karşılığı yok)


## Aynı Güç = aynı vuruş: Güç L'deki oyuncunun ustalık ortalaması (Mastery.power'ın tersi) -> oyuncunun hasar çarpanı
## (1 + ustalık x 0.045). Eskiden NPC Güç'le doğrusal (1.3 + L x 0.035) ve üstüne x(1 + L x 0.003) "yetenek ağacı"
## çarpanı alıyordu; oyuncunun yetenek puanları hasara bir şey katmadığı için aynı Güç'te NPC %27 (Güç 60) .. %13 (Güç 100) sert vuruyordu.
static func npc_power(lv: float) -> float:
	var avg = 100.0 * pow(maxf(lv, 1.0) / 100.0, 1.0 / 0.7)
	return 1.0 + avg * 0.045


## NPC ninjanın chakra ustalığı karşılığı: jutsu kullanan ninja chakrasını oyuncu gibi yaptıkça büyütür — gerçek oyuncu kaydında
## chakra ustalığı ortalamanın ~2.4 katı (Güç 107: ortalama 110, chakra 262). Eskiden havuz 80 + Güç x 3.5 idi: Güç 80 ninja
## 3 jutsuda kuruyup 50 sn'de bir jutsu atabiliyordu (aynı Güçteki oyuncunun dörtte biri).
## Güç L'deki oyuncunun ortalama ustalığı (Mastery.power'ın tersi): NPC'nin dal ustalığı karşılığı (shurikenjutsu bekleme kısalması vb.)
static func npc_avg_mastery(lv: float) -> float:
	return 100.0 * pow(maxf(lv, 1.0) / 100.0, 1.0 / 0.7)


static func npc_chakra_mastery(lv: float) -> float:
	return 100.0 * pow(maxf(lv, 1.0) / 100.0, 1.0 / 0.7) * 2.0


## [C] chakra toplama hızı (/sn): chakra ustalığıyla büyür — eskiden hep 32/sn (ustalık 50'de havuz 430: 13 sn); şimdi
## ustalık 50'de 80/sn (~5 sn), havuz büyüdükçe doldurma süresi kısalır (gelişim hissedilsin)
static func charge_rate(p: Dictionary) -> float:
	return 32.0 * (1.0 + Mastery.get_v(p, "chakra") * 0.03)


static func max_hp(p: Dictionary) -> float:
	var v = ninja_hp(float(Mastery.power(p))) + Mastery.get_v(p, "dayaniklilik") * 8.0   # Güç tabanı (NPC ile aynı) + dayanıklılık idmanı
	return (v + Gear.stat(p, "hp") + clan_bonus(p, "hp") + skill(p, "hp")) * (0.8 if p.has("limbs") and LazyFx.g("Limbs").organ_p(p, "heart") else 1.0)


## Stamina (beden gücü): taijutsu chakra değil stamina harcar (anime: taijutsu chakrasız beden tekniği).
## Dayanıklılık ve taijutsu ustalığıyla büyür (yaptıkça gelişme), ekipman "stamina" ekleyebilir
static func max_stamina(p: Dictionary) -> float:
	return 100.0 + Mastery.get_v(p, "dayaniklilik") * 6.0 + Mastery.get_v(p, "taijutsu") * 2.0 + Gear.stat(p, "stamina")


## Taijutsu stamina bedeli (oyuncu + NPC ortak): verideki maliyet x2.5 — eskiden 14-22 stamina, 5-7 sn beklemede
## stamina tamamen doluyordu (neredeyse bedava). Dolu barla art arda 2-3 teknik.
const TAI_STAMINA := 2.5
static func tai_stamina_cost(j: Dictionary) -> float:
	return float(j.get("cost", 0)) * (1.5 if String(j.get("id", "")) in Mastery.KAPI_TAI else TAI_STAMINA)   # kapı tekniği ayrıca can yakar; NPC'nin 100'lük barına sığar


static func is_taijutsu(j: Dictionary) -> bool:
	return String(j.get("category", "")) == "taijutsu" or String(j.get("id", "")) in Mastery.KAPI_TAI


## Jutsu bedeli sabittir (Güç ile büyümez): chakra rezervini geliştiren aynı tekniği daha çok atar, yetmeyen hiç atamaz.
const JUTSU_COST_K := 1.6   # 2.0 idi: "çok chakra yiyor" (2027-01-01 oyuncular); düşman da aynı bedeli öder


static func max_chakra(p: Dictionary) -> float:
	var jin := jin_of(p)
	var kat := clan_reserve(String(p.get("clan", "")), load("res://scripts/combat/eyes.gd").has_senju_dna(p))
	var v = (80.0 + Mastery.get_v(p, "chakra") * 7.0) * maxf(kat, minf(kat + jin_havuz(jin[0], jin[1]), JIN_TAVAN))   # chakra kontrolü ustalığı x klanın havuzu
	return v + Gear.stat(p, "chakra") + clan_bonus(p, "chakra") + skill(p, "chakra")


## Durum penceresi: rezervin nereden geldiği (tek satırlık açıklama) ve dolum hızı
static func rezerv_yazi(p: Dictionary) -> String:
	var T = LazyFx.g("Lang")
	var clan := String(p.get("clan", ""))
	var dna: bool = load("res://scripts/combat/eyes.gd").has_senju_dna(p)
	var s: Array = [T.t("Taban (chakra kontrolü): %d") % int(80.0 + Mastery.get_v(p, "chakra") * 7.0)]
	s.append(T.t("Klan: x%s") % str(clan_reserve(clan)))
	if dna and clan != "senju":
		s.append(T.t("Senju hücresiyle: x%s") % str(snappedf(clan_reserve(clan, true), 0.01)))
	var j := jin_of(p)
	if int(j[0]) > 0:
		s.append(T.t("Canavarın: +%%%d (güven %d)") % [int(round(jin_havuz(j[0], j[1]) * 100.0)), int(j[1])])
	var ek := int(Gear.stat(p, "chakra") + clan_bonus(p, "chakra") + skill(p, "chakra"))
	if ek != 0:
		s.append(T.t("Ekipman ve özellikler: %+d") % ek)
	return "  •  ".join(s)


static func melee_mult(p: Dictionary) -> float:
	# yumruk taijutsu, silah kenjutsu ustalığı
	# ustalık başına %4.5: aynı Güç'teki NPC'nin vuruş eğrisiyle (1.3 + Güç x 0.035) eşit — eskiden %2.5 ile aynı Güç'teki
	# NPC oyuncudan %50 sert vuruyordu, ustalık kasmak hissedilmiyordu (ustalık 50 -> x3.25, NPC Güç 62 -> x3.47)
	var m = (1.0 + Mastery.get_v(p, Mastery.dovus_dali(p)) * 0.045) * (LazyFx.g("Limbs").melee_mul_p(p) if p.has("limbs") else 1.0)
	m += skill(p, "melee")
	m += clan_bonus(p, "melee")
	m *= Buffs.mod("melee") * (1.0 + Gear.stat(p, "melee") * 0.6)
	return m


static func jutsu_mult(p: Dictionary, branch := "ninjutsu") -> float:
	# tekniğin kendi dalının ustalığı (genjutsu, fūinjutsu, iryō, senjutsu, kuchiyose, kenjutsu, taijutsu); ninjutsunun yarısı taban
	var mv = Mastery.get_v(p, "ninjutsu")
	if branch != "ninjutsu":
		mv = Mastery.get_v(p, branch) if branch in ["taijutsu", "genjutsu"] else maxf(Mastery.get_v(p, branch), mv * 0.5)   # bu ikisi yalnız kendi dalıyla
	var m = 1.0 + mv * 0.045   # yakın dövüşle aynı eğri (NPC gücüyle eşit)
	m += skill(p, "jutsu")
	m += clan_bonus(p, "jutsu")
	# taijutsu teknikleri bedenin gücüyle vurur: kapılar / Raiton zırhı gibi yakın dövüş güçlendirmeleri işler (kanon: Lotus kapıyla)
	m *= Buffs.mod("melee") if branch == "taijutsu" else Buffs.mod("jutsu")
	return m
