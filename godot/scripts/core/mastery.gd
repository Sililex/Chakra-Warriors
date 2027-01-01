class_name Mastery
extends RefCounted
## YAPTIKÇA GELİŞME (seviye sistemi yerine). profile["mastery"] = {anahtar: 0..∞} — ÜST SINIR YOK.
## Her şey kullanılarak gelişir; azalan getiri (yükseldikçe yavaşlar ama hiç durmaz). Görünen "seviye" yok:
## eski seviye kontrolleri (jutsu şartı, düşman ölçeği) ustalıklardan türeyen GÜÇ değerini (profile["level"]) kullanır.

const KEYS := ["ninjutsu", "taijutsu", "kenjutsu", "chakra", "dayaniklilik", "hiz", "genjutsu", "fuinjutsu", "iryo", "senjutsu", "kuchiyose", "shurikenjutsu", "gizlilik"]
const NAMES := {"ninjutsu": "Ninjutsu", "taijutsu": "Taijutsu", "kenjutsu": "Kenjutsu", "chakra": "Chakra Kontrolü", "dayaniklilik": "Dayanıklılık", "hiz": "Hız",
	"genjutsu": "Genjutsu", "fuinjutsu": "Fūinjutsu", "iryo": "Iryō Ninjutsu (Tıbbi)", "senjutsu": "Senjutsu", "kuchiyose": "Kuchiyose", "shurikenjutsu": "Shurikenjutsu", "gizlilik": "Gizlilik"}
## Teknik kategorisi -> ustalık dalı (yapıldıkça o dal gelişir; yapabilme şartı da o dala bakar)
const BRANCH := {"genjutsu": "genjutsu", "fuinjutsu": "fuinjutsu", "medical": "iryo", "senjutsu": "senjutsu", "summoning": "kuchiyose",
	"kenjutsu": "kenjutsu", "taijutsu": "taijutsu"}


## Kapı teknikleri: yasak teknik diye kayıtlı ama saf beden gücü (chakra değil stamina yer)
const KAPI_TAI := ["omote_renge", "ura_renge", "asakujaku", "hirudora", "sekizo", "yagai"]
## Başka dalda kayıtlı ama bedenle yapılan teknikler (kullanıcı 2026-12-27: "taijutsu jutsularının hepsini taijutsuya bağla"):
## Jūken, Hibiki yumrukları, Jūgo'nun piston kolu, Shikotsumyaku dansları, klonlu tekme serileri
const TAI_EK := ["hachimon", "juken", "juuken_64", "jukenho_ichigekishin", "shotei", "hakke_kusho", "hakke_kuhekisho", "kaiten",
	"uzumaki_naruto_rendan", "rakkasan", "bunshin_kakato", "hibiki_dakyo", "hibiki_shinsho", "hibiki_zankyo", "hibiki_kyokyaku",
	"kassokuken", "kassokuken_reishiki", "funsai", "kaatsu", "jugo_jet_yumruk", "jugo_balta_kol", "juin_bakusatsu_kyo",
	]
## Kemik bıçakla yapılan danslar KENJUTSU (2026-12-30 oyuncu önerisi); kemiği yaratan / fırlatan teknikler ninjutsu kalır.
const KEN_EK := ["tsubaki_no_mai", "yaemugura_no_mai", "genji_no_mai", "kazaguruma", "keyaki", "yanagi_no_mai", "karamatsu_no_mai",
	"tessenka_no_mai_hana", "tessenka_no_mai_tsuru"]
## Göz / yılan / kan genjutsuları ("genjutsuları da genjutsuya bağla")
const GEN_EK := ["genjutsu_sharingan", "magen_shinkarasu", "magen_kasegui_no_jutsu", "magen_kyo_tenchi_ten", "magen_karasu_bunshin",
	"tsukuyomi", "kotoamatsukami", "kotoamatsukami_kobo", "sharinnegan_genjutsu", "ketsumu_no_jutsu", "jagei_jubaku", "senpo_kawazu_naki"]


static func branch_of(j: Dictionary) -> String:
	var id := String(j.get("id", ""))
	if String(j.get("learn", "")) == "path:kapi" or id in KAPI_TAI or id in TAI_EK:
		return "taijutsu"
	if id in KEN_EK:
		return "kenjutsu"
	if id in GEN_EK:
		return "genjutsu"
	return String(BRANCH.get(String(j.get("category", "ninjutsu")), "ninjutsu"))
const SP_PER := 4.0   # her 4 toplam ustalık puanında 1 yetenek puanı
## Gelişme hızı (kullanıcı 2026-11-05: "30-40 dk'da rahat jōnin oluyorsun, en az 3-4 saat sürmeli"): bütün kazanımlar x0.17 (~6 kat yavaş;
## dv/dt = miktar x _rate(v) olduğundan aynı ustalığa varış süresi tam 1/0.17 katı uzar)
const SPEED := 0.155   # 2026-11-08: eğri yumuşadı (aşağıda), jōnin ~3.5 sa aynı kalsın diye hafif düşürüldü


static func get_v(p: Dictionary, key: String) -> float:
	return float(p.get("mastery", {}).get(key, 0.0)) + gen_bonus(p)


## Nesil bonusu (2026-12-10 kullanıcı: "her çocuğa geçişte kalıcı fazladan mastery, yaşa göre, spamla fullenmesin; +10 pasif + normal
## oyun"): her nesil geçişinde ölenin yaşına göre 0..10 eklenir, birikir, kalıcıdır. Antrenmanla kazanılan değerden AYRI durur
## (kazanım hızı ham değerden hesaplanır, bonus onu yavaşlatmaz); her ustalık dalına aynı pay eklenir.
const GEN_MAX := 10.0
static func gen_bonus(p: Dictionary) -> float:
	return float(p.get("gen_bonus", 0.0))


## Ölenin yaşından bu nesle düşen pay: 16 yaşından önce 0, 60 yaşında tam (genç ölüp tekrar tekrar doğmak kazandırmaz)
static func gen_bonus_for(years: float) -> float:
	return GEN_MAX * clampf((years - 16.0) / 44.0, 0.0, 1.0)


## Ustalık kazan: azalan getiri; tam puan eşiklerinde bildirim, toplamdan yetenek puanı, güç değeri güncellenir
static func gain(p: Dictionary, key: String, amount: float) -> void:
	if p.is_empty() or amount <= 0.0:
		return
	if not p.has("mastery"):
		p["mastery"] = {}
	var m: Dictionary = p["mastery"]
	var v = float(m.get(key, 0.0))
	amount *= 1.0 + Stats.skill(p, "xp")   # eski "tecrübe" yetenekleri ustalık hızına
	amount *= SPEED
	amount *= Exams.xp_mult()   # Akademi Eğitmeni uzmanlığı: ustalık +%15 (eski XP bonusu)
	amount *= Cheats.xp_mul(p)   # hile: ustalık çarpanı
	if p.has("limbs") and LazyFx.g("Limbs").organ_p(p, "brain"):
		amount *= 0.65   # baş yarası
	if p == Game.profile and Buffs.has("tok"):
		amount *= 1.1   # tok karın (MealInvite): yemek yiyen daha iyi gelişir
	if p == Game.profile and key in GUC_DAL:
		amount *= rakip_kat(p)
	var nv = v + amount * _rate(v)
	m[key] = nv
	if int(nv) > int(v):
		Hud.float_text("%s %d" % [NAMES.get(key, key), int(nv)], Color(0.6, 0.95, 1.0))
		Sfx.play("pickup", null, 1.3, 0.35)
		if int(nv) % 10 == 0:
			Hud.banner(NAMES.get(key, key).to_upper(), "Ustalık %d" % int(nv), Color(0.6, 0.95, 1.0))
	elif int(nv * 4.0) > int(v * 4.0):   # yavaş gelişimde de artış görünsün: her çeyrek puanda küçük yazı (6 kat yavaşlatmadan sonra tam sayı çok seyrek geliyordu)
		if Game.player and is_instance_valid(Game.player):
			Combat.popup_text(Game.player.global_position + Vector3.UP * 2.1, "%s %.2f" % [NAMES.get(key, key), nv], Color(0.55, 0.85, 0.95))
	# ikinci / üçüncü chakra doğası: ninjutsu 40 / 75'te seçim (eski yetenek ağacı düğümü yerine)
	# (her tam puanda bakılır: eski kayıtta eşiği çoktan geçmiş ya da seçimi kapatmış oyuncu da hakkını alır)
	if key == "ninjutsu" and int(nv) > int(v) and p == Game.profile and el_bekliyor(p):
		# dövüşün ortasında pencere açılmaz (tıklarken kapanıp hak kayboluyordu): haber verilir, seçim Ustalık sekmesinde durur
		if Game.player and is_instance_valid(Game.player) and Game.player.in_fight():
			Hud.msg("Yeni bir chakra doğası açıldı. Dövüşten sonra Tab > Ustalık'tan seç.", Color(0.6, 0.95, 1.0), 7.0)
		else:
			LazyFx.g("Menus")._pick_element.call_deferred(null)
	# can/chakra/stamina sınırını doğrudan büyüten ustalıklar: artış hemen statlara yansısın (eskiden yalnız Güç atlayınca
	# yenileniyordu — dayak yiyip dayanıklılık artsa da can barı aynı kalıyordu)
	if key in ["dayaniklilik", "chakra", "taijutsu"] and int(nv * 4.0) > int(v * 4.0) and Game.player and is_instance_valid(Game.player) and Game.player.has_method("apply_profile_stats"):
		Game.player.apply_profile_stats()
	var old_lv = int(p.get("level", 1))
	refresh_level(p)
	if int(p["level"]) != old_lv:
		Progress.on_power_changed()


## Ninjutsu ustalığına göre taşınabilecek temel doğa sayısı: 40 / 75 / 110 / 150'de birer doğa daha (beş doğanın hepsi)
const EL_AT := [40.0, 75.0, 110.0, 150.0]
static func el_bekliyor(p: Dictionary) -> bool:
	var base = (p.get("elements", []) as Array).filter(func(e): return e in KgPaths.BASE).size()
	return base < mini(el_allowed(get_v(p, "ninjutsu")), KgPaths.BASE.size())


static func el_allowed(nin: float) -> int:
	var n = 1
	for t in EL_AT:
		if nin >= t:
			n += 1
	return n


## Doğa ustalığı: o doğadan teknik kullandıkça artar (ninjutsu ile aynı azalan getiri). İki doğada ustalaşan onları
## tek chakrada birleştirmeyi öğrenir (KgPaths.try_fuse).
static func el_v(p: Dictionary, el: String) -> float:
	return float(p.get("el_mastery", {}).get(el, 0.0))


static func gain_el(p: Dictionary, el: String, amount: float) -> void:
	if p.is_empty() or amount <= 0.0 or not el in KgPaths.BASE:
		return
	if not p.has("el_mastery"):
		p["el_mastery"] = {}
	var v = el_v(p, el)
	var nv = v + amount * (1.0 + Stats.skill(p, "xp")) * SPEED * Exams.xp_mult() * Cheats.xp_mul(p) * _rate(v)
	p["el_mastery"][el] = nv
	if int(nv) > int(v):
		Hud.float_text("%s %d" % [Elements.NAMES.get(el, el), int(nv)], Color(0.8, 0.9, 1.0))
		KgPaths.try_fuse(p)


## GÜÇ DÖVÜŞTEN (kullanıcı 2026-12-22): kazanç son dövüşülen rakibin gücüne bakar. Dengi / güçlüsü tam ve fazla, zayıfı az öğretir;
## rakipsiz çalışma (kukla, boşa atış, meditasyon) başta işe yarar, Güç 30'dan sonra söner, 100'de neredeyse hiç.
const GUC_DAL := ["ninjutsu", "taijutsu", "kenjutsu", "chakra", "dayaniklilik"]
const RAKIP_SN := 15.0
static var _rakip_lv := 0.0
static var _rakip_t := -99.0


static func rakip_gor(lv: float) -> void:
	if Game.now() - _rakip_t > RAKIP_SN or lv >= _rakip_lv:   # aynı dövüşte en güçlü rakip sayılır
		_rakip_lv = lv
		_rakip_t = Game.now()
	elif lv >= _rakip_lv * 0.8:
		_rakip_t = Game.now()


static func rakip_kat(p: Dictionary) -> float:
	var g := float(power(p))
	if Game.now() - _rakip_t > RAKIP_SN:
		return lerpf(1.0, 0.05, clampf((g - 30.0) / 70.0, 0.0, 1.0))
	if g < 15.0:
		return 1.0
	var r := _rakip_lv / g
	return lerpf(0.08, 1.0, clampf((r - 0.4) / 0.5, 0.0, 1.0)) if r < 0.9 else clampf(1.0 + (r - 0.9) * 1.25, 1.0, 1.75)


## Büyük zafer: Kage, kuyruklu canavar, Akatsuki üyesi, Bingo hedefi ilk kez yenilince dört dal birden sıçrar
static func zafer(p: Dictionary, kim: String, lv: float) -> void:
	var f: Dictionary = p.get("zafer", {})
	if kim == "" or f.has(kim) or p.is_empty() or not p.has("mastery"):
		return
	var g := float(power(p))
	if lv < g * 0.7:
		return
	f[kim] = int(lv)
	p["zafer"] = f
	var n := clampf(4.0 * lv / maxf(g, 20.0), 3.0, 10.0)
	var m: Dictionary = p["mastery"]
	for k in ["ninjutsu", "chakra", "dayaniklilik", "kenjutsu" if get_v(p, "kenjutsu") > get_v(p, "taijutsu") else "taijutsu"]:
		m[k] = float(m.get(k, 0.0)) + n
	refresh_level(p)
	Hud.banner(LazyFx.g("Lang").t("BÜYÜK ZAFER"), LazyFx.g("Lang").t("Bu dövüş seni değiştirdi. Güç %d") % power(p), Color(1.0, 0.82, 0.35))


## kazanım hızı: dalın değeri büyüdükçe YAVAŞLAMAZ (azalma yalnız power() eğrisinde: iki kez yavaşlatma 200'ü 37 saate çıkarıyordu).
## Dengiyle dövüşen için hesap: Güç 60 ~3.2 sa, 100 ~6.7, 150 ~11, 200 ~16, 250 ~21.5
static func _rate(v: float) -> float:
	return 0.9 if v < 100.0 else 1.1


static func total(p: Dictionary) -> float:
	var t = 0.0
	for k in KEYS:
		t += get_v(p, k)
	return t


## GÜÇ (eski seviyenin yerine geçen iç değer, 1..100): ninjutsu, en iyi dövüş dalı, chakra, dayanıklılık ortalaması
static func power(p: Dictionary) -> int:
	var fight = maxf(get_v(p, "taijutsu"), get_v(p, "kenjutsu"))
	var avg = (get_v(p, "ninjutsu") + fight + get_v(p, "chakra") + get_v(p, "dayaniklilik")) / 4.0
	# eğri: başta hızlı yükselir (ustalık ort. 10 -> güç ~20, 50 -> ~62); dünya ölçeği: köy jōnin'i ~60-85, ANBU ~80-100, Bingo S 110-200, efsaneler 200+
	return maxi(1, int(round(100.0 * pow(avg / 100.0, 0.7))))   # üst sınır yok


## Sıradaki Güç puanına ilerleme (0..1): HUD'daki Güç çubuğu (eskiden toplam ustalık / 600 — "EXP" diye anlamsız doluyordu)
static func power_progress(p: Dictionary) -> float:
	var fight = maxf(get_v(p, "taijutsu"), get_v(p, "kenjutsu"))
	var avg = (get_v(p, "ninjutsu") + fight + get_v(p, "chakra") + get_v(p, "dayaniklilik")) / 4.0
	var pc = 100.0 * pow(maxf(avg, 0.0) / 100.0, 0.7) + 0.5   # power() round() ile yuvarlar
	return pc - floorf(pc)


## Yakın dövüşün dalı: silah çekiliyse ya da kemik danslarıyla (Shikotsumyaku) dövüşüyorsa kenjutsu, değilse taijutsu
static func dovus_dali(p: Dictionary) -> String:
	if FightingStyles.player_key(p) == "style_kaguya":
		return "kenjutsu"
	return "kenjutsu" if String(LazyFx.g("Gear").weapon(p).get("style", "fist")) != "fist" and bool(p.get("weapon_drawn", false)) else "taijutsu"


static func refresh_level(p: Dictionary) -> void:
	if p.has("mastery") and not p.has("kemik_ken") and String(p.get("clan", "")) == "kaguya":
		p["kemik_ken"] = true   # eski kayıt: danslarla taijutsuda kazanılan emek kenjutsuya da sayılır
		p["mastery"]["kenjutsu"] = maxf(float(p["mastery"].get("kenjutsu", 0.0)), float(p["mastery"].get("taijutsu", 0.0)))
	var old_lv = int(p.get("level", 1))
	p["level"] = power(p)
	if p == Game.profile:
		FightingStyles.on_power(p, old_lv, int(p["level"]))   # klan / kan soyu tarzı bu güçte uyanır
	p["xp"] = 0


## Kendi dalıyla açılan teknik mi: taijutsu ve genjutsu tekniklerinin şartı genel Güç değil o dalın ustalığı. İlk basamak
## teknikler (Güç 5 ve altı) eskisi gibi Güç ile açılır: dalı geliştirmeye onlarla başlanır.
static func dal_sarti(j: Dictionary) -> String:
	var br := branch_of(j)
	return br if br in ["taijutsu", "genjutsu"] and int(j.get("level", 1)) > 5 and not String(j.get("learn", "")).begins_with("eye:") else ""


## Şart sayısı: teknik verisindeki Güç, dal ustalığına aynı eğriyle çevrilir (Güç 10 -> 4, 18 -> 9, 34 -> 22)
## Tekniğin istediği Güç (kullanıcı kararı 2026-12-20, 2027-01-01'de işlendi: "jutsulara ulaşmak aşırı kolay"): B 30-60, A 70-130,
## S en az 150. Aralık içindeki yeri tekniğin ağırlığı (chakra bedeli + verideki basamağı) belirler. Klan, kan sınırı, göz, dükkân,
## düşman: hepsi aynı. Verideki "level" yalnız ATIŞ zorluğudur (eskiden öğrenilmiş teknik atılabilir kalır).
static func guc(j: Dictionary) -> int:
	var lv := float(j.get("level", 1))
	var r := String(j.get("canon_rank", ""))
	if r == "":
		r = ["E", "D", "C", "B", "A", "S"][clampi(int(j.get("tier", 2)), 0, 5)]
	var c := float(j.get("cost", 20))
	match r:
		"B":
			return 20 if lv <= 8.0 else int(round(30.0 + 12.0 * clampf((c - 10.0) / 30.0, 0.0, 1.0) + 18.0 * clampf((lv - 10.0) / 22.0, 0.0, 1.0)))
		"A":
			return int(round(70.0 + 30.0 * clampf((c - 20.0) / 40.0, 0.0, 1.0) + 30.0 * clampf((lv - 18.0) / 32.0, 0.0, 1.0)))
		"S":
			return int(round(150.0 + 35.0 * clampf((c - 30.0) / 80.0, 0.0, 1.0) + 35.0 * clampf((lv - 28.0) / 52.0, 0.0, 1.0)))
	return int(lv)


static func sart_sayi(j: Dictionary) -> int:
	var lv := guc(j)
	return lv if dal_sarti(j) == "" else ceili(100.0 * pow(lv / 100.0, 1.0 / 0.7))


static func sart_var(p: Dictionary, j: Dictionary) -> bool:
	var br := dal_sarti(j)
	return (float(p.get("level", 1)) if br == "" else get_v(p, br)) >= float(sart_sayi(j))


## "Güç 12" / "Taijutsu ustalığı 9"
static func sart_ad(j: Dictionary) -> String:
	var br := dal_sarti(j)
	return "Güç" if br == "" else "%s ustalığı" % String(NAMES[br])


static func sart_yazi(j: Dictionary) -> String:
	return LazyFx.g("Lang").t(sart_ad(j) + " %d") % sart_sayi(j)


## Ninjutsu yeterliliği: jutsunun rütbe şartına göre (j.level 1..100). "" = atabilir, "fail:x" = x olasılıkla mühür bozulur, aksi engel
const MUHURSUZ := ["dokugiri", "shirogane_doku_kiri"]   # ağızdan / kukladan üflenen zehir: el mührü yok, "mühür bozuldu" olmaz (2027-01-01 oyuncu)
static func cast_check(p: Dictionary, j: Dictionary) -> String:
	var cat = String(j.get("category", "ninjutsu"))
	if cat == "taijutsu" or branch_of(j) == "taijutsu" or String(j.get("virtual", "")) != "":   # yumruk / tekmede bozulacak mühür yok: şartı öğrenirken
		return ""
	var need = float(j.get("level", 1))
	var br = branch_of(j)
	# kendi dalının ustalığı; ninjutsu ustalığının %80'i taban (eski kayıtlar, dallar yeni eklendi)
	var nin = maxf(get_v(p, br), get_v(p, "ninjutsu") * (0.8 if br != "ninjutsu" else 1.0))
	if br == "genjutsu":   # yalnız kendi dalı; göz teknikleri gözle gelir
		if String(j.get("learn", "")).begins_with("eye:") or need <= 5.0:
			return ""
		nin = get_v(p, br)
	# tekniğin şartı her yerde "Güç N" diye yazılır (Yollar, parşömen, dükkân): dal ustalığı da Güç ile aynı eğriye çevrilir
	# (eskiden ham ustalıkla kıyaslanıyordu: Güç 32 oyuncunun dal ustalığı ~20 -> "Güç 32" teknik çıkmıyordu)
	nin = 100.0 * pow(maxf(nin, 0.0) / 100.0, 0.7)
	if need <= 3.0:
		return ""
	if nin < need * 0.55 and br != "genjutsu":   # bu dalda bilinen teknik denenebilir (çoğu tutmaz ama öğretir)
		return "%s ustalığın yetersiz (%d / %d) — bu tekniği yapamazsın" % [NAMES.get(br, "Ninjutsu"), int(nin), int(need)]
	if nin < need and String(j.get("id", "")) in MUHURSUZ:
		return ""
	if nin < need:
		return "fail:%.3f" % clampf((need - nin) / (need * 0.45), 0.05, 0.85)
	return ""


## Mühür hızı çarpanı (1 = normal yavaş ve okunur; usta ninjada 0.45'e kadar hızlanır)
static func seal_speed(p: Dictionary, br := "ninjutsu") -> float:
	var v := get_v(p, "ninjutsu")
	if br in ["taijutsu", "genjutsu"]:   # kendi dalının ustası o mühürleri de hızlı dizer
		v = maxf(v, get_v(p, br))
	return lerpf(1.35, 0.45, minf(1.0, v / 100.0)) / (1.0 + maxf(0.0, v - 100.0) / 300.0)
