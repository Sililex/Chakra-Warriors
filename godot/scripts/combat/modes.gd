extends RefCounted
## Modlar (Tab > Modlar, tek tuş B): bedeni / durumu bir süre değiştiren her şey jutsu yuvasında değil burada.
## Sekmede seçili mod B'ye dokununca açılır (kademeli modlarda bir kademe yükselir), B basılı tutulunca kapanır.
## Kanon bedeller: jinchūriki pelerini (kontrolsüz: bedeni yakar, öfke krizi; kontrollü: chakra yer), Sekiz Kapı (bedeni yırtar: can),
## Sennin Modu (doğa enerjisi tükenir), mod jutsuları (kendi süresi + bekleme), Baryon Modu (bitince canavar bitkin düşer).
## AI eşitliği: NPC'ler aynı mod jutsularını kendi jutsu listesinden atar (süre / bekleme aynı), jinchūriki NPC pelerini EnemyJin.
const BijuBag := preload("res://scripts/core/biju_bag.gd")   # canavarla bağ

## Mod olan jutsular (yuvaya takılmaz; eski kayıtlarda yuvadakiler buraya geçer)
const MODE_JUTSU := ["kyubi_chakura_modo", "barion_modo", "cho_modo", "yoton_chakura_modo", "sennin_modo", "hakuja_sennin_modo",
	"rikudo_sennin_modo", "rikudo_senjutsu", "senninka", "jugo_ofke", "juin_ni_no_dankai", "tsukuyomi_mode", "tenseigan_chakura_modo",
	"hoshigaki_gyojin", "raiton_chakura_modo", "raiton_armor", "raigeki_no_yoroi", "doton_iwa_no_yoroi", "sanmai_no_shinka"]

## Sistem modları (jutsu değil): sıra sekmedeki sıra
const SYSTEM := ["cloak", "kurama_link", "biju", "biju_chakra", "biju_link", "biju_baryon", "gates", "sage"]

const NAMES := {"cloak": "Jinchūriki Pelerini", "kurama_link": "Kurama Bağ Modu", "biju": "Bijū Modu", "gates": "Hachimon Tonkō", "sage": "Sennin Mōdo (sözleşme diyarı)",
	"jugo_ofke": "Senninka (Jūgo ichizoku)", "senninka": "Senninka (doğa bedeni)"}   # aynı adlı modlar sekmede ayrışsın
const DESC := {
	"cloak": "Canavarın chakrası bedenini sarar: Sürüm 1 (kuyruk kuyruk) → Sürüm 2. Kontrol etmiyorsan bedenini yakar ve öfke krizine sürükler; kontrol ediyorsan chakranı yer.",
	"kurama_link": "Kurama ile tam güven: altın Kurama pelerini, chakra kolları. Kurama kendi chakrasını verir, bedelini az chakrayla ödersin.",
	"biju": "Canavarın tam bedeni, senin iradenle. Kontrol etmeyen için öfke krizi demektir; kontrol eden için en büyük güç. Chakra hızla erir.",
	"gates": "Sekiz Kapı: her kapı gücünü ve hızını katlar, ama kaslarını yırtar — açıkken canın erir. Sekizinci kapı ölümdür.",
	"sage": "Kımıldamadan doğa enerjisi topla, sonra bilge gibi savaş. Enerji tükenince mod biter.",
	"biju_chakra": "Canavarının chakrası bedenini ince bir örtü gibi sarar (Kyūbi Chakra Modu'nun karşılığı): her canavarın kendi dokusu ve vuruş gücü. Açık kaldıkça chakra yer.",
	"biju_link": "Canavarınla tam güven: onun kuyrukları ve parçaları seninle (Kurama Bağ Modu'nun karşılığı). Canavar kendi chakrasını verir.",
	"biju_baryon": "İkinizin yaşam gücü çekirdek gibi kaynaşır: kısa süre her şeyi aşan güç. Açıkken can erir; bitince canavarın bitkin düşer, Baryon uzun süre kapalı.",
}
const COST := {"cloak": "Kontrolsüz: can yanar, öfke krizi • Kontrollü: chakra", "kurama_link": "Az chakra", "biju": "Çok chakra", "gates": "Can (kapı başına artar)", "sage": "Doğa enerjisi",
	"biju_chakra": "Chakra", "biju_link": "Az chakra", "biju_baryon": "Can erir; bitince canavar bitkin (15 dk Baryon yok)"}


static func _m():
	return Game.player.combat.modes if Game.player and Game.player.combat else null


## Kurama da öteki canavarlar gibi aynı üç kademe satırından açılır (2026-12-08 kullanıcı: "link mode niye Kurama'ya özel,
## en başta çıkıyor"): Chakra Modu = Kyūbi Chakura Mōdo, Bağ Modu = Kurama Bağ Modu, Baryon = Barion Mōdo
const KURAMA_OF := {"biju_chakra": "kyubi_chakura_modo", "biju_link": "kurama_link", "biju_baryon": "barion_modo"}
const KURAMA_ONLY := ["kurama_link", "kyubi_chakura_modo", "barion_modo"]
static func _kur(id: String) -> String:
	if KURAMA_OF.has(id) and TailedBeasts.player_jinchuriki() == "kurama":
		return String(KURAMA_OF[id])
	return id


static func is_mode_jutsu(jid: String) -> bool:
	return jid in MODE_JUTSU


static func name_of(id: String) -> String:
	if _kur(id) != id:
		return name_of(_kur(id))
	if id in ["biju_chakra", "biju_link", "biju_baryon"]:
		return LazyFx.g("BijuModes").tier_name(["biju_chakra", "biju_link", "biju_baryon"].find(id) + 1)
	if NAMES.has(id):
		return String(NAMES[id])
	return String(Data.jutsu.get(id, {}).get("name", id))


## Sekmede gösterilecek bütün modlar (kilitliler dahil): sistem modları + öğrenilmiş ya da öğrenilebilir mod jutsuları
static func all_ids() -> Array:
	var o: Array = SYSTEM.duplicate()
	o.erase("kurama_link")
	for j in MODE_JUTSU:
		if Data.jutsu.has(j) and not j in KURAMA_ONLY:
			o.append(j)
	return o


## Sahip olunan mod (2026-12-08 kullanıcı: "sahip olunmayan mod görünmesin"): kaynağı oyuncuda var mı (canavar, yol, sözleşme,
## öğrenilmiş teknik). Güç / dinlenme / güven gibi geçici kilitler sahipliği bozmaz: mod listede kalır, nedeni yazar.
static func owned(id: String) -> bool:
	var jin: String = TailedBeasts.player_jinchuriki()
	match id:
		"cloak", "biju_chakra", "biju_link", "biju_baryon":
			return jin != ""
		"biju":
			return jin != "" and jin != "raiju"
		"gates":
			return LegendPaths.joined("kapi")
		"sage":
			var m = _m()
			return m != null and not m.sage_contracts().is_empty()
	return id in Game.profile.get("learned", []) or (id in KURAMA_ONLY and jin == "kurama")


static func owned_ids() -> Array:
	var o: Array = all_ids().filter(func(i): return owned(String(i)))
	if "sage" in o:   # sözleşmeden gelen Sennin Modu varken aynı modun teknik kopyası listede ikinci kez görünmesin
		o.erase("sennin_modo")
	return o


## Modların Güç şartı (2026-12-08 kullanıcı: "modların belli güç seviyeleri olmalı, adam hepsini çat çat açıyorsa saçma").
## Dünya ölçeği: köy jōnin'i 60-85, ANBU 80-100, Bingo S 110-200, efsaneler 200+. NPC aynı eşikler (BijuModes.npc_start, EnemyJin).
## Kontrolsüz pelerin sızıntısı (öfke) Güçten bağımsız: kanonda çocuk Naruto'da da açılır.
const POWER_NEED := {"biju_chakra": 70, "kyubi_chakura_modo": 70, "biju": 100, "biju_link": 130, "kurama_link": 130,
	"biju_baryon": 170, "barion_modo": 170, "sage": 60, "sennin_modo": 60, "hakuja_sennin_modo": 90, "senninka": 50,
	"rikudo_sennin_modo": 200, "rikudo_senjutsu": 200, "tenseigan_chakura_modo": 170, "raiton_chakura_modo": 110,
	"raigeki_no_yoroi": 100, "raiton_armor": 90, "yoton_chakura_modo": 90, "cho_modo": 80, "sanmai_no_shinka": 80,
	"juin_ni_no_dankai": 50, "hoshigaki_gyojin": 60, "doton_iwa_no_yoroi": 50, "tsukuyomi_mode": 150}
static func power_need(id: String) -> int:
	return int(POWER_NEED.get(_kur(id), 0))


## Açılabilir mi: "" = evet, değilse nedeni (nasıl açılacağı)
static func lock_reason(id: String) -> String:
	if _kur(id) != id:
		return lock_reason(_kur(id))
	var why := _lock_core(id)
	var rl := reopen_left(id)
	if why == "" and rl > 0.0:
		why = Lang.t("Beden toparlanıyor: %d sn sonra yeniden açılır.") % int(ceil(rl))
	var need := power_need(id)
	if why == "" and need > 0 and not Game.profile.is_empty():
		var pw: int = Mastery.power(Game.profile)
		if pw < need:
			return LazyFx.g("Lang").t("Güç %d gerekir (şu an %d).") % [need, pw]
	return why


static func _lock_core(id: String) -> String:
	var jin: String = TailedBeasts.player_jinchuriki()
	match id:
		"cloak":
			if jin != "" and rest_left() > 0.0:
				return LazyFx.g("Lang").t("Canavarın Baryon'dan sonra bitkin (%d sn).") % int(ceil(rest_left()))
			return "" if jin != "" else "İçinde mühürlü bir Kuyruklu Canavar olmalı."
		"kurama_link":
			if jin != "kurama":
				return "Kurama'nın jinchūriki'si olmalısın."
			if not TailedBeasts.bound("kurama"):
				return "Önce Kurama'nın chakrasını zihin dünyasında savaşarak al (mod kapalıyken [B] basılı: zihin dünyası)."
			if TailedBeasts.trust("kurama") < BijuBag.LINK:
				return LazyFx.g("Lang").t("Kurama ile bağın bu moda yetmiyor: güven %d / %d.") % [int(TailedBeasts.trust("kurama")), int(BijuBag.LINK)]
			return ""
		"biju":
			if jin == "" or jin == "raiju":
				return "Bir Kuyruklu Canavarın jinchūriki'si olmalısın."
			if not TailedBeasts.bound(jin):
				return "Canavarının chakrasını zihin dünyasında savaşarak almalısın; yoksa tam dönüşüm öfke krizidir (pelerinin en üst kademesi)."
			return ""
		"gates":
			return "" if LegendPaths.joined("kapi") else "Sekiz Kapı Yolu'nu bul ve bir ustadan öğren (Tab > Yollar)."
		"sage":
			var m = _m()
			return "" if m != null and not m.sage_contracts().is_empty() else "Bir sözleşme hayvanının diyarında Sennin antrenmanını bitir."
		"biju_chakra", "biju_link", "biju_baryon":
			var why0: String = LazyFx.g("BijuModes").lock_reason(["biju_chakra", "biju_link", "biju_baryon"].find(id) + 1)
			if why0 != "":
				return why0
			if id == "biju_baryon" and rest_left("baryon") > 0.0:
				return LazyFx.g("Lang").t("Baryon'dan sonra canavarın dinleniyor (%d dk).") % int(ceil(rest_left("baryon") / 60.0))
			if rest_left() > 0.0:
				return LazyFx.g("Lang").t("Canavarın bitkin, chakrasını veremiyor (%d sn).") % int(ceil(rest_left()))
			return ""
	if not Data.jutsu.has(id):
		return "?"
	if not id in Game.profile.get("learned", []) and not (id in KURAMA_ONLY and jin == "kurama"):
		return "Henüz öğrenmedin."
	if id == "barion_modo" and (jin != "kurama" or not TailedBeasts.bound("kurama") or TailedBeasts.trust("kurama") < 100.0):
		return "Kurama'nın chakrasını almış ve onunla tam güvene ulaşmış olmalısın (Kurama Bağ Modu)."
	if id == "barion_modo" and rest_left("baryon", "kurama") > 0.0:
		return LazyFx.g("Lang").t("Baryon'dan sonra Kurama dinleniyor (%d dk).") % int(ceil(rest_left("baryon", "kurama") / 60.0))
	if id in ["kyubi_chakura_modo", "barion_modo"] and rest_left("rest", "kurama") > 0.0:
		return LazyFx.g("Lang").t("Kurama bitkin, chakrasını veremiyor (%d sn).") % int(ceil(rest_left("rest", "kurama")))
	if id == "rikudo_sennin_modo" and not rikudo_ok(id):
		return "Yalnız On Kuyruk'un jinchūriki'si açabilir."
	if id == "rikudo_senjutsu" and not rikudo_ok():
		return "Altı Yol gücü gerekir: On Kuyruk'un jinchūriki'si ol ya da canavarının chakrasını alıp Sennin Modunu öğren."
	if id == "kyubi_chakura_modo" and not TailedBeasts.bound("kurama"):
		return "Kurama'nın chakrasını zihin dünyasında savaşarak almalısın."
	return ""


static func selected() -> String:
	var s := String(Game.profile.get("mode_sel", ""))
	if s == "" or not s in owned_ids():
		var ow := owned_ids()
		for id in ow:
			if lock_reason(id) == "":
				return id
		return String(ow[0]) if not ow.is_empty() else ""
	return s


static func select(id: String) -> void:
	Game.profile["mode_sel"] = id


## Mod açık mı (sekmede "AÇIK" yazısı ve B basılı tutma)
static func is_on(id: String) -> bool:
	var m = _m()
	if m == null:
		return false
	if _kur(id) != id:
		return is_on(_kur(id))
	match id:
		"cloak":
			return m.cloak != null and m.cloak.level >= 1 and m.cloak.level <= 5 and not bool(m.cloak.get_meta("link", false))
		"kurama_link":
			return m.cloak != null and m.cloak.level == 5 and bool(m.cloak.get_meta("link", false))
		"biju":
			return m.cloak != null and m.cloak.level == 6
		"gates":
			return m.gates > 0
		"sage":
			return m.sage
		"biju_chakra", "biju_link", "biju_baryon":
			return LazyFx.g("BijuModes").tier == ["biju_chakra", "biju_link", "biju_baryon"].find(id) + 1
		"tsukuyomi_mode":
			return Game.now() < float(m.p.get_meta("tsuku_modu", 0.0))
		"jugo_ofke":   # iki aşaması ayrı durum
			return Buffs.has("jugo_senninka") or Buffs.has("jugo_senninka2")
	var bn := buff_of(id)
	return bn != "" and Buffs.has(bn)


## Mod süreleri (sn, kanon: kullanıcı 2026-12-08 "bu süreler şaka mı"; eskiden çoğu 20 sn). Bedel süreden değil kanon
## bedelinden gelir (chakra, can, körlük); canla ödenen Baryon kısa kalır. Oyuncu ve NPC aynı tablo.
const MODE_S := {"sennin_modo": 300.0, "hakuja": 300.0, "rikudo_sennin": 600.0, "rikudo_senjutsu": 600.0, "kyubi_chakura": 300.0,
	"tenseigan_modo": 300.0, "yoton_chakura": 180.0, "raiton_armor": 120.0, "raiton_chakura_modo": 120.0, "cho_modo": 90.0,
	"gyojin": 180.0, "jugo_senninka": 90.0, "jugo_senninka2": 60.0, "juin1": 300.0, "juin2": 180.0, "senninka": 90.0, "barion": 180.0}
static func mode_s(buff: String, def := 20.0) -> float:
	return float(MODE_S.get(buff, def))


## Mod hâlâ açık mı (oyuncu: Buffs; NPC: kendi buff kaydı)
static func mode_live(c: Node, buff: String) -> bool:
	if c == null or not is_instance_valid(c):
		return false
	if c == Game.player:
		return Buffs.has(buff)
	return true   # NPC: mod süresi boyunca (kapatma tuşu yok)


## Mod görünüşünün ömrü: dt aralıkla tick(i) çağırır; mod kapanınca (başka mod açıldı, B ile kapatıldı), süre dolunca ya da
## sahibi yok olunca done() bir kez çağrılır. Görünüş modla birlikte biter (uzun sürelerde sabit zamanlayıcı kalıntı bırakıyordu).
static func watch(c: Node, buff: String, dur: float, dt: float, tick := Callable(), done := Callable()) -> void:
	if c == null or not is_instance_valid(c):
		if done.is_valid():
			done.call()
		return
	var tm := Timer.new()
	tm.wait_time = dt
	c.add_child(tm)
	var st := {"t": 0.0, "i": 0, "end": false}
	var fin := func():
		if st["end"]:
			return
		st["end"] = true
		if is_instance_valid(tm):
			tm.queue_free()
		if done.is_valid():
			done.call()
	tm.timeout.connect(func():
		st["t"] = float(st["t"]) + dt
		if float(st["t"]) >= dur or (float(st["t"]) > 1.5 and not mode_live(c, buff)):
			fin.call()
			return
		if tick.is_valid():
			tick.call(int(st["i"]))
		st["i"] = int(st["i"]) + 1)
	tm.tree_exiting.connect(func():
		if not st["end"]:
			st["end"] = true
			if done.is_valid():
				done.call())
	tm.start()


## Mod görünüşünü toplama: fx_begin büyüden önce sahibin / modelin / iskeletin çocuklarını not alır; fx_new büyüden hemen
## sonra yeni eklenenleri (örtü, aura, kıvılcım, top) verir. Mod erken kapanınca bunlar fx_kill ile söner (görünüş üst üste binmez).
static func _fx_hosts(c: Node) -> Array:
	var out: Array = [c]
	var m = c.get("model")
	if is_instance_valid(m) and m is Node:
		out.append(m)
		var sk = m.get("skel")
		if is_instance_valid(sk) and sk is Node:
			out.append(sk)
	return out


static func fx_begin(c: Node) -> Dictionary:
	var snap := {}
	if c == null or not is_instance_valid(c):
		return snap
	for h in _fx_hosts(c):
		for ch in h.get_children():
			snap[ch.get_instance_id()] = true
	return snap


static func fx_new(c: Node, snap: Dictionary) -> Array:
	var out: Array = []
	if c == null or not is_instance_valid(c):
		return out
	var m = c.get("model")
	var keep: Array = []
	if is_instance_valid(m) and m is Node:
		keep.append(m)
	for h in _fx_hosts(c):
		for ch in h.get_children():
			if not snap.has(ch.get_instance_id()) and not ch in keep and not ch is CollisionShape3D and not ch is Camera3D:
				out.append(ch)
	return out


static func fx_kill(nodes: Array) -> void:
	for n in nodes:
		if n == null or not is_instance_valid(n):
			continue
		if n is GPUParticles3D or n is CPUParticles3D:
			n.emitting = false
			n.get_tree().create_timer(1.0).timeout.connect(func():
				if is_instance_valid(n):
					n.queue_free())
		else:
			n.queue_free()


## Mod jutsusunun bıraktığı buff adı (açık mı / kapat)
const BUFF_OF := {"kyubi_chakura_modo": "kyubi_chakura", "barion_modo": "barion", "cho_modo": "cho_modo", "yoton_chakura_modo": "yoton_chakura",
	"sennin_modo": "sennin_modo", "hakuja_sennin_modo": "hakuja", "rikudo_sennin_modo": "rikudo_sennin", "rikudo_senjutsu": "rikudo_senjutsu",
	"senninka": "senninka", "jugo_ofke": "jugo_senninka", "juin_ni_no_dankai": "juin2", "tenseigan_chakura_modo": "tenseigan_modo",
	"hoshigaki_gyojin": "gyojin", "raiton_chakura_modo": "raiton_chakura_modo", "raiton_armor": "raiton_armor",
	"raigeki_no_yoroi": "raigeki_no_yoroi", "doton_iwa_no_yoroi": "iwa_no_yoroi", "sanmai_no_shinka": "sanmai_no_shinka"}
static func buff_of(id: String) -> String:
	return String(BUFF_OF.get(id, ""))


## B dokun: seçili modu aç / bir kademe yükselt
static func tap() -> void:
	var m = _m()
	if m == null:
		return
	if _avatardan_in(m):
		return
	var id := selected()
	if id == "":
		Hud.msg("Açabileceğin bir mod yok. (Tab > Modlar)", Color(0.8, 0.8, 0.85))
		return
	id = _kur(id)
	var why := lock_reason(id)
	if why != "":
		Hud.msg("%s: %s" % [name_of(id), why], Color(1, 0.7, 0.45), 3.0)
		return
	if not is_on(id) and not _close_others(id):
		return
	match id:
		"cloak":
			if m.cloak.level == 6:
				return
			m.cloak.set_meta("link", false)
			var nx: int = BeastCloak.next_level(m.cloak.level, BeastCloak.beast_tails(m.cloak.beast_id()))
			if m.cloak.level >= 5 or nx > m.cloak.max_level():
				Hud.msg("Pelerin en üst kademede (Sürüm 2). Tam dönüşüm: Bijū Modu.", m.cloak.chakra_col(), 2.5)
				return
			# kanon: kontrol edemediğin canavarın chakrasını isteyerek ancak 3 kuyruğa dek çekersin; 4. kuyruk / Sürüm 2 yalnız
			# öfkeyle sızar (can düştükçe kendiliğinden, BeastCloak._untamed_tick) — 2026-12-08 kullanıcı: "4'ten sonra göte giriyor"
			if nx >= 4 and not TailedBeasts.bound(m.cloak.beast_id()) and nx > int(m.cloak.leak_lvl) and TailedBeasts.trust() < float(BeastCloak.SAFE_TRUST[mini(nx, 6)]):
				Hud.msg(LazyFx.g("Lang").t("Kontrol edemediğin canavarın chakrasını isteyerek daha fazla çekemezsin (güven %d / %d): ötesi yalnız öfkeyle sızar, canın azaldıkça.") % [int(TailedBeasts.trust()), int(BeastCloak.SAFE_TRUST[mini(nx, 6)])], m.cloak.chakra_col(), 3.0)
				return
			m.cloak.set_level(nx)
		"kurama_link":
			if is_on(id):
				_avatar(m)   # Bağ Modu açıkken B: dev altın Kurama avatarı
				return
			m.cloak.set_meta("link", true)
			m.cloak.set_level(5)
			Hud.banner("KURAMA BAĞ MODU", "Kurama ile tek beden: altın chakra pelerini", Color(1.0, 0.82, 0.28))
		"biju":
			if m.cloak.level != 6:
				m.cloak.set_level(6)
		"gates":
			m.next_gate()
		"sage":
			if not m.sage:
				m.toggle_sage()
		"biju_chakra", "biju_link":
			var BM = LazyFx.g("BijuModes")
			if BM.tier == 3:
				return
			var want := 1 if id == "biju_chakra" else 2
			if BM.tier == 2:   # Bağ Modu açıkken B: canavarın chakra avatarı (tam dönüşüm, kendi chakrasından)
				_avatar(m)
				return
			if BM.tier == want:   # zaten açık (2026-12-08 kullanıcı: ikinci basış üst kademeye geçmesin; her mod ayrı seçilir)
				return
			BM.start(want)
		"biju_baryon":
			var BM = LazyFx.g("BijuModes")
			if BM.tier == 3:
				return
			BM.start(3)   # 2026-12-08 kullanıcı: "emin misiniz" sorma
		_:
			if is_on(id) and not (id == "jugo_ofke" and not Buffs.has("jugo_senninka2")):   # Senninka: ikinci B 2. aşama
				Hud.msg("%s zaten açık." % name_of(id), Color(0.85, 0.85, 0.9), 1.5)
				return
			Game.player.combat.begin_cast(id)


## B basılı: seçili modu kapat (Ölüm Kapısı, Baryon ve süreli mod jutsuları kapanmaz)
## Tam bağda bir üst kademe: canavarın chakra avatarı (BeastCloak tam dönüşümü, avatar görünüşüyle)
static func _avatar(m) -> void:
	if m.cloak == null or m.cloak.beast_id() == "" or m.cloak.max_level() < 6:
		Hud.msg("Canavarının tam bedenine geçemezsin.", Color(1, 0.7, 0.45), 2.5)
		return
	if not _close_others("biju"):
		return
	var BM = LazyFx.g("BijuModes")
	if BM.tier > 0:
		BM.stop()
	m.cloak.set_meta("avatar", true)
	m.cloak.set_level(6)


## Herhangi bir mod / pelerin / dönüşüm açık mı (B basılıyı kapatma mı zihin dünyası mı diye ayırır)
static func any_on() -> bool:
	var m = _m()
	if m == null:
		return false
	if (m.cloak != null and m.cloak.level > 0) or m.gates > 0 or m.sage or LazyFx.g("BijuModes").tier > 0:
		return true
	var sel := selected()
	return sel != "" and is_on(sel)


static func hold() -> void:
	var m = _m()
	if m != null and m.cloak != null and m.cloak.level == 6 and m.cloak.ride_id == "":
		_close("biju")   # canavar bedenindeyken basılı B: hangi mod seçili olursa olsun hepsi söner
		return
	var s := selected()
	if s != "" and is_on(s):
		_close(_kur(s))
		return
	for o in all_ids():   # seçili mod kapalı ama başka biri açık: açık olan söner
		if is_on(o):
			_close(_kur(o))
			return
	if m != null and m.cloak != null and m.cloak.level > 0:
		_close("cloak")


## Canavar bedenindeyken B'ye dokun: insan bedenine, chakra moduna dön (2026-12-25 oyuncu: "tekrar basınca her şey kapanıyor").
## Bağı yeten Bağ Modu'na iner, yetmeyen pelerine.
static func _avatardan_in(m) -> bool:
	if m.cloak == null or m.cloak.level != 6 or m.cloak.ride_id != "" or m.cloak.rampage_t > 0.0 or m.cloak.leak_lvl > 0:
		return false
	var kur: bool = m.cloak.beast_id() == "kurama"
	if lock_reason("kurama_link" if kur else "biju_link") == "":
		if kur:
			m.cloak.set_meta("link", true)
			m.cloak.set_level(5)
		else:
			m.cloak.set_level(0)
			LazyFx.g("BijuModes").start(2)
	else:
		m.cloak.set_level(4 if m.cloak.max_level() >= 4 else 1)
	return true


## Hangi mod hangisiyle birlikte açık kalır (2026-12-31 kullanıcının verdiği liste, 23 mod; iki yönlü). Listede olmayan çift
## birbirini kapatır. Oyuncu ve NPC aynı tablo.
const SIRA := {"sage": 1, "sennin_modo": 1, "hakuja_sennin_modo": 2, "rikudo_sennin_modo": 3, "rikudo_senjutsu": 4, "jugo_ofke": 5,
	"senninka": 6, "juin_ni_no_dankai": 7, "tsukuyomi_mode": 8, "tenseigan_chakura_modo": 9, "hoshigaki_gyojin": 10,
	"raiton_chakura_modo": 11, "raiton_armor": 12, "raigeki_no_yoroi": 13, "doton_iwa_no_yoroi": 14, "sanmai_no_shinka": 15,
	"cloak": 16, "biju": 17, "biju_chakra": 18, "kyubi_chakura_modo": 18, "biju_link": 19, "kurama_link": 19,
	"biju_baryon": 20, "barion_modo": 20, "gates": 21, "cho_modo": 22, "yoton_chakura_modo": 23}
const BIRLIKTE := {1: [9, 11, 12, 13, 14, 16, 17, 18, 19, 21, 22, 23],
	2: [9, 11, 12, 13, 14, 16, 17, 18, 19, 21, 22, 23],
	3: [11, 12, 13, 14, 23],
	4: [9, 11, 12, 13, 14, 16, 17, 18, 19, 21, 22, 23],
	5: [11, 12, 13, 14, 16, 18, 19, 21, 22, 23],
	6: [11, 12, 13, 14, 16, 18, 19, 21, 22, 23],
	7: [11, 12, 13, 14, 16, 18, 19, 21, 22, 23],
	9: [1, 2, 4, 16, 18, 19, 21],
	10: [11, 12, 13, 14, 16, 23],
	11: [1, 2, 3, 4, 5, 6, 7, 10, 16, 18, 19, 21, 22],
	12: [1, 2, 3, 4, 5, 6, 7, 10, 16, 18, 19, 21, 22],
	13: [1, 2, 3, 4, 5, 6, 7, 10, 16, 18, 19, 21, 22],
	14: [1, 2, 3, 4, 5, 6, 7, 10, 16, 18, 19, 21, 22],
	16: [1, 2, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 21, 22, 23],
	17: [1, 2, 4],
	18: [1, 2, 4, 5, 6, 7, 9, 11, 12, 13, 14, 21, 22, 23],
	19: [1, 2, 4, 5, 6, 7, 9, 11, 12, 13, 14, 21, 22, 23],
	21: [1, 2, 4, 5, 6, 7, 9, 11, 12, 13, 14, 16, 18, 19, 23],
	22: [1, 2, 4, 5, 6, 7, 11, 12, 13, 14, 16, 18, 19, 23],
	23: [1, 2, 3, 4, 5, 6, 7, 10, 16, 18, 19, 21, 22]}


static func uyar(a: String, b: String) -> bool:
	return int(SIRA.get(b, 0)) in BIRLIKTE.get(int(SIRA.get(a, 0)), [])


## Açık olan modlar (oyuncu)
static func acik() -> Array:
	var o: Array = []
	for i in all_ids():
		if is_on(i):
			o.append(_kur(i))
	return o


static func kapanir(id: String) -> bool:
	var m = _m()
	return not (id in ["biju_baryon", "barion_modo", "tsukuyomi_mode"] or (id == "gates" and m != null and m.gates >= 8)
		or (id in ["cloak", "biju", "kurama_link"] and m != null and m.cloak != null and m.cloak.leak_lvl > 0))


## Modlar sekmesi: bu modla birlikte açılabilenlerin adları
static func birlikte_yazi(id: String) -> String:
	var ad: Array = []
	for o in all_ids():
		if o != "sennin_modo" and uyar(_kur(id), _kur(o)) and not name_of(o) in ad:
			ad.append(name_of(o))
	return "" if ad.is_empty() else ", ".join(PackedStringArray(ad))


## NPC'nin açık modları (aynı tablo)
static func npc_acik(e) -> Array:
	var o: Array = []
	for id in BUFF_OF:
		if e.buffs.has(BUFF_OF[id]):
			o.append(id)
	if e.has_meta("biju_mode"):
		o.append(["biju_chakra", "biju_link", "biju_baryon"][clampi(int(e.get_meta("biju_mode")[1]) - 1, 0, 2)])
	var jl := int(e.get_meta("jin_lvl", 0))
	if jl > 0:
		o.append("biju" if jl >= 6 else "cloak")
	if LazyFx.g("PathJutsu").gate_level(e) > 0:
		o.append("gates")
	if Game.now() < float(e.get_meta("tsuku_modu", 0.0)):
		o.append("tsukuyomi_mode")
	return o


## NPC bu mod tekniğini şimdi açabilir mi: açık modların hepsiyle uyuşmalı
static func npc_uyar(e, id: String) -> bool:
	if not is_mode_jutsu(id):
		return true
	for k in npc_acik(e):
		if k == id and id == "jugo_ofke":
			continue   # ikinci aşama
		if not uyar(k, id):
			return false
	return true


## NPC canavar chakrasına geçerken uyuşmayan mod teknikleri söner (oyuncudaki geçişle aynı)
static func npc_kapat(e, id: String) -> void:
	for b in BUFF_OF:
		if e.buffs.has(BUFF_OF[b]) and not uyar(b, id):
			e.buffs.erase(BUFF_OF[b])
	LazyFx.g("ModGorunum").ayikla(e)


## NPC'de de her fazladan mod chakra yer; chakrası biterse mod teknikleri söner
static func npc_yuk(e, dt: float) -> void:
	var n := npc_acik(e).size()
	if n < 2 or not "chakra" in e:
		return
	e.chakra = float(e.chakra) - (n - 1) * (3.0 + float(e.max_chakra) * 0.015) * dt
	if e.chakra <= 0.0:
		e.chakra = 0.0
		for b in BUFF_OF:
			if e.buffs.has(BUFF_OF[b]):
				e.buffs.erase(BUFF_OF[b])
				npc_buff_ended(e, BUFF_OF[b])
		LazyFx.g("ModGorunum").ayikla(e)


## Yeni mod açılırken onunla uyuşmayan açık modlar kapanır; kapatılamayan (Baryon, Ölüm Kapısı, kontrolsüz pelerin) uyuşmuyorsa yeni mod açılmaz
static func _close_others(id: String) -> bool:
	var kapat: Array = []
	for o in all_ids():
		var k := _kur(o)
		if k == id or not is_on(o) or uyar(k, id):
			continue
		if k in ["cloak", "biju"] and id in ["cloak", "biju", "kurama_link"]:
			continue   # pelerin kademeleri aynı sistem: set_level geçişi yapar
		if not kapanir(k):
			Hud.msg(Lang.t("%s açıkken bu mod açılamaz.") % name_of(o), Color(1, 0.7, 0.45), 2.5)
			return false
		kapat.append(k)
	for k in kapat:
		_close(k)
	return true


static func _close(id: String) -> void:
	var m = _m()
	if m == null:
		return
	match id:
		"cloak", "kurama_link", "biju":
			if m.cloak and m.cloak.level > 0:
				if m.cloak.leak_lvl > 0:
					Hud.msg("Canavarın chakrası bırakmıyor — onu kontrol etmiyorsun.", m.cloak.chakra_col(), 2.5)
				else:
					m.cloak.set_level(0)
		"gates":
			if m.gates > 0 and m.gates < 8:
				m.gates = 0
				Buffs.remove("gates")
				m._set_aura("gates", null)
				m._gate_look(0)
				Hud.msg("Kapılar kapandı.", Color(0.8, 0.9, 0.8))
		"sage":
			if m.sage:
				m._end_sage()
		"biju_chakra", "biju_link":
			if LazyFx.g("BijuModes").tier in [1, 2]:
				LazyFx.g("BijuModes").stop()
		"biju_baryon":
			if LazyFx.g("BijuModes").tier == 3:
				Hud.msg("Baryon durdurulamaz: ateş sönene kadar yanar.", Color(1, 0.5, 0.5), 2.5)
		_:
			var bn := buff_of(id)
			if id == "jugo_ofke" and Buffs.has("jugo_senninka2"):
				bn = "jugo_senninka2"
			if id == "barion_modo":
				Hud.msg("Baryon Modu durdurulamaz: ateş sönene kadar yanar.", Color(1, 0.5, 0.5), 2.5)
			elif bn != "" and Buffs.has(bn):
				Buffs.remove(bn)
				Hud.msg("%s kapandı." % name_of(id), Color(0.8, 0.85, 0.9))


## Her kare (PlayerModes._process): Baryon sonu. (Sekiz Kapı can bedeli PlayerModes._process'te, pelerin bedeli BeastCloak'ta)
static func tick(dt: float) -> void:
	_baryon_watch()
	LazyFx.g("BijuModes").tick(dt)
	_fatigue_watch(dt)


## Baryon bitince canavar bitkin düşer (2026-12-08 kullanıcı: "yaratığı öldürme işi bozuk, cooldown girsin yeter"; kanonda Kurama
## ölüyordu): BARYON_CD boyunca Baryon yok, BEAST_REST boyunca canavarın hiçbir modu / pelerini açılmaz (oyun saatiyle, kayıtta)
const BARYON_CD := 900.0   # 2026-12-08 kullanıcı: 30 dk çok, 15 dk
const BEAST_REST := 180.0


## Bitkinlik CANAVAR BAŞINA (2026-12-08 kullanıcı: "Gyūki ile bitkin oldum, öbür canavara geçtim, o da bitkin görünüyor")
static func baryon_rest(id := "") -> void:
	if id == "":
		id = TailedBeasts.player_jinchuriki()
	var now: float = Aging.clock()
	var by: Dictionary = Game.profile.get("beast_rest_by", {})
	by[id] = {"baryon": now + BARYON_CD, "rest": now + BEAST_REST}
	Game.profile["beast_rest_by"] = by
	Hud.banner("CANAVARIN BİTKİN", "Baryon'un ateşi söndü. Canavarın derin bir uykuya çekildi: bir süre chakrasını veremez.", Color(1, 0.55, 0.3))
	Sfx.play("roar", Game.player.global_position, 0.55, 0.4)


## kalan dinlenme (sn): "rest" canavarın bütün modları, "baryon" yalnız Baryon
static func rest_left(kind := "rest", id := "") -> float:
	if id == "":
		id = TailedBeasts.player_jinchuriki()
	var r: Dictionary = (Game.profile.get("beast_rest_by", {}) as Dictionary).get(id, {})
	return maxf(0.0, float(r.get(kind, 0.0)) - Aging.clock())


static func _baryon_watch() -> void:
	if Buffs.has("barion"):
		Game.profile["baryon_lit"] = true
		return
	if not bool(Game.profile.get("baryon_lit", false)):
		return
	Game.profile["baryon_lit"] = false
	baryon_rest("kurama")


## Eski kayıt / yeni öğrenme: yuvadaki mod jutsuları yuvadan çıkar (Modlar sekmesine)
static func migrate_slots(pr: Dictionary) -> void:
	var slots: Array = pr.get("slots", [])
	for i in slots.size():
		if slots[i] != null and String(slots[i]) in MODE_JUTSU:
			if String(pr.get("mode_sel", "")) == "":
				pr["mode_sel"] = String(slots[i])
			slots[i] = ""

## Açık modun düz vuruş kombosu (dövüş tarzı): mod açıkken silahsız kombo onun tarzına döner (oyuncu + NPC aynı tablo)
##   canavar pelerini / Kyūbi / Baryon -> canavarın tarzı, Kapılar -> Gōken, Sennin -> kurbağa kata, Hakuja -> yılan,
##   Rikudō -> Gudōdama küreleri, Jūgo / Lanet mührü 2 -> Senninka, Raiton zırhı -> Yotsuki nintaijutsu, Chō modu -> Akimichi
const BUFF_STYLE := {"kyubi_chakura_modo": "style_kuy_kurama", "barion_modo": "style_bar_kurama", "cho_modo": "style_akimichi",
	"sennin_modo": "style_gama", "hakuja_sennin_modo": "style_yilan", "rikudo_sennin_modo": "style_jubi", "rikudo_senjutsu": "style_jubi",
	"senninka": "style_jugo", "jugo_ofke": "style_jugo",
	"raiton_chakura_modo": "style_yotsuki", "raiton_armor": "style_yotsuki"}


static func player_style() -> String:
	var m = _m()
	if m == null:
		return ""
	if m.cloak != null and m.cloak.level >= 1 and m.cloak.level <= 5:
		if not bool(m.cloak.get_meta("link", false)) and LazyFx.g("Pelerin").var_mi(m.cloak.beast_id()):
			return LazyFx.g("Pelerin").tarz(m.cloak.beast_id(), m.cloak.level)
		return "style_jin_" + String(m.cloak.beast_id())
	var BM = LazyFx.g("BijuModes")
	if BM.tier in [1, 2] and LazyFx.g("KuyrukMod").kombolu(BM.bid):   # kuyrukların da vurduğu kombo
		return "style_kuy_" + String(BM.bid)
	if BM.tier == 3 and LazyFx.g("KuyrukMod").BARY.has(BM.bid):   # Baryon: her canavarın kendi kombosu
		return "style_bar_" + String(BM.bid)
	if BM.tier > 0:
		return "style_jubi" if BM.bid == "jubi" else "style_jin_" + String(BM.bid)
	if m.gates > 0:
		return LazyFx.g("KapiGorunum").tarz(m.gates)   # dört kademe: 1-3 / 4-6 / 7 / 8
	if p_kapi(m) > 0:   # Hachimon Tonkō tekniğiyle açılan kapılar da aynı kombo
		return LazyFx.g("KapiGorunum").tarz(p_kapi(m))
	if m.sage:
		# 2026-12-09 Discord (23shot): yılan sözleşmesiyle açılan Sennin'de yakın dövüş kurbağa katasıydı -> yılan sanatı
		return "style_yilan" if String(m.sage_kind) == "yılan" else "style_gama"
	if Buffs.has("juin2") and m.p != null and m.p.has_meta("juin_bicim"):   # lanetli mührün beş biçimi, beş ayrı kombo
		return LazyFx.g("JuinGorunum").tarz(m.p)
	if LazyFx.g("ModGorunum").tarz(m.p) != "":
		return LazyFx.g("ModGorunum").tarz(m.p)
	for id in BUFF_STYLE:
		if Buffs.has(buff_of(id)):
			return String(BUFF_STYLE[id])
	return ""


static func p_kapi(m) -> int:
	return LazyFx.g("PathJutsu").gate_level(m.p) if m.p != null and m.p.has_meta("gates") else 0


static func npc_style(e) -> String:
	if e.has_meta("gates"):
		var kg: int = LazyFx.g("PathJutsu").gate_level(e)
		if kg > 0:
			return LazyFx.g("KapiGorunum").tarz(kg)
	if e.arch.has("beast") and int(e.get_meta("jin_lvl", 0)) >= 1 and int(e.get_meta("jin_lvl", 0)) <= 5:
		if not String((e.get_meta("jin_look", {}) as Dictionary).get("key", "")).contains("/true/") and LazyFx.g("Pelerin").var_mi(String(e.arch["beast"])):
			return LazyFx.g("Pelerin").tarz(String(e.arch["beast"]), int(e.get_meta("jin_lvl", 0)))
		return "style_jin_" + String(e.arch["beast"])
	if e.has_meta("biju_mode") and int(e.get_meta("biju_mode")[1]) <= 2 and LazyFx.g("KuyrukMod").kombolu(String(e.get_meta("biju_mode")[0])):
		return "style_kuy_" + String(e.get_meta("biju_mode")[0])
	if e.has_meta("biju_mode") and LazyFx.g("KuyrukMod").BARY.has(String(e.get_meta("biju_mode")[0])):
		return "style_bar_" + String(e.get_meta("biju_mode")[0])
	if e.has_meta("biju_mode"):
		return "style_jin_" + String(e.get_meta("biju_mode")[0])
	if e.has_meta("juin_bicim"):
		return LazyFx.g("JuinGorunum").tarz(e)
	if LazyFx.g("ModGorunum").tarz(e) != "":
		return LazyFx.g("ModGorunum").tarz(e)
	for id in BUFF_STYLE:
		if e.buffs.has(buff_of(id)):
			return String(BUFF_STYLE[id])
	return ""


## Mod kapanınca bedel (kanon: Kyūbi örtüsü / Kapılar / Sennin sonrası Naruto, Gai, Lee yere çöker): kısa bitkinlik —
## yavaş, zayıf vuruş, zayıf jutsu. Mod değiştirmek (pelerinden Bağ Moduna geçmek) bitkinlik vermez; NPC aynı (Fighter.buff bitişi).
# 2026-12-09 kullanıcı: "mod bitkinliği çok az, en az 1 dk… 5 dk falan yap, debufflarını da arttır"
const TIRED_S := {"cloak": 180.0, "kurama_link": 240.0, "biju": 300.0, "gates": 300.0, "sage": 0.0, "sennin_modo": 0.0, "barion_modo": 360.0, "biju_chakra": 180.0, "biju_link": 240.0, "biju_baryon": 360.0,
	"raigeki_no_yoroi": 0.0, "doton_iwa_no_yoroi": 0.0, "sanmai_no_shinka": 0.0, "tsukuyomi_mode": 0.0}   # kısa zırhlar: bedeli tekniğin kendisi
const KISA := ["raigeki_no_yoroi", "doton_iwa_no_yoroi", "sanmai_no_shinka", "tsukuyomi_mode"]
const TIRED_MODS := {"speed": 0.6, "melee": 0.65, "jutsu": 0.7}
static var _was := {}
static var _acc := 0.0


## Kapanınca yeniden açma beklemesi (2026-12-08 kullanıcı: "elle kapatınca geri açılabiliyor, cooldownu yok mu"): mod bitince
## (elle, süre dolunca ya da chakra bitince) bu kadar sn açılmaz. Oyuncu ve NPC aynı. Baryon'un ayrıca canavar uykusu var.
const REOPEN_S := {"cloak": 30.0, "gates": 45.0, "sage": 45.0, "biju": 90.0, "biju_chakra": 60.0, "biju_link": 90.0, "biju_baryon": 180.0,
	"kurama_link": 90.0, "kyubi_chakura_modo": 60.0, "barion_modo": 180.0, "rikudo_sennin_modo": 120.0, "rikudo_senjutsu": 120.0,
	"juin_ni_no_dankai": 90.0, "tenseigan_chakura_modo": 90.0, "raigeki_no_yoroi": 0.0, "doton_iwa_no_yoroi": 0.0, "sanmai_no_shinka": 0.0, "tsukuyomi_mode": 0.0}
const REOPEN_DEF := 60.0
static var _reopen := {}


## Kayıt değişince (başka yuva / ana menü): bir karakterin mod izleri ötekine taşınmasın
static func reset_state() -> void:
	_was.clear()
	_reopen.clear()
	_acc = 0.0
	LazyFx.g("BijuModes").tier = 0
	LazyFx.g("BijuModes").bid = ""
static func reopen_s(id: String) -> float:
	return float(REOPEN_S.get(id, REOPEN_DEF))


static func reopen_left(id: String) -> float:
	return maxf(0.0, float(_reopen.get(_kur(id), 0.0)) - Game.now())


static func tired_for(id: String) -> float:
	# Sennin Modu (2026-12-25 oyuncu isteği): doğa enerjisi bedeni terk eder, beden çökmez; yalnız yılan bilgeliği bedeni zorlar
	if id == "sage" and _m() != null and String(_m().sage_kind) == "yılan":
		return 90.0
	return float(TIRED_S.get(id, 180.0))


## Sekiz Kapı yorgunluğu (2026-12-27 oyuncu isteği, kanon): Gai 1-5'i yorulmadan açar, bedel 6'dan başlar; çocuk Lee'yi ilk kapı
## bile tüketir. Bedenin alıştığı kapı sayısı taijutsu ustalığından, tavanı yaştan gelir. Oyuncu ve NPC aynı.
const KAPI_TAI := [30.0, 45.0, 60.0, 75.0, 90.0]
const KAPI_YAS := [[14.0, 0], [16.0, 2], [18.0, 4]]   # bu yaştan küçükse en çok bu kadar; 18'den sonra 5


static func kapi_tai(c: Node) -> float:
	if c == null or c == Game.player:
		return Mastery.get_v(Game.profile, "taijutsu")
	return LazyFx.g("Stats").npc_avg_mastery(float(c.get("level")) if c.get("level") != null else 1.0)


static func kapi_yas(c: Node) -> float:
	if c == null or c == Game.player:
		return Aging.years(Game.profile) if Game.profile.has("born_t") else 20.0
	var md = c.get("model")
	var lk = md.get("look") if md != null and is_instance_valid(md) else null
	if not lk is Dictionary:
		return 20.0
	if lk.has("years"):
		return float(lk["years"])
	return float({"child": 10.0, "teen": 14.0, "young": 17.0}.get(String(lk.get("age", "adult")), 20.0))


static func kapi_yas_tavan(y: float) -> int:
	for k in KAPI_YAS:
		if y < float(k[0]):
			return int(k[1])
	return KAPI_TAI.size()


## Yorulmadan açılabilen en yüksek kapı (0-5)
static func kapi_alisik(c: Node = null) -> int:
	var tai := kapi_tai(c)
	var n := 0
	for t in KAPI_TAI:
		if tai >= float(t):
			n += 1
	return mini(n, kapi_yas_tavan(kapi_yas(c)))


## Kapılar kapanınca bitkinlik (sn): alışkın olunan kapılar yormaz, üstündeki her kapı uzatır
static func kapi_yorgun(c: Node, g: int) -> float:
	var asan := g - kapi_alisik(c)
	return 0.0 if asan <= 0 else 90.0 + 30.0 * float(asan)


static func _kapi_bekleme(g: int) -> float:
	return reopen_s("gates") if kapi_yorgun(null, g) > 0.0 else 10.0


## Modlar sekmesindeki satır
static func kapi_bilgi() -> String:
	var n := kapi_alisik()
	var s: String = Lang.t("Bedenin şu an hiçbir kapıya alışkın değil: her kapı seni yorar.") if n == 0 else Lang.t("Bedenin %d. kapıya kadar alışkın: o kapılar kapanınca yorulmazsın.") % n
	if n >= KAPI_TAI.size():
		return s + " " + Lang.t("6, 7 ve 8. kapı herkesi yorar.")
	if kapi_tai(null) >= float(KAPI_TAI[n]):
		return s + " " + Lang.t("Sıradaki kapı için büyümen gerek: bedenin henüz genç.")
	return s + " " + Lang.t("Sıradaki kapı için taijutsu ustalığı %d gerekir.") % int(KAPI_TAI[n])


static func _fatigue_watch(dt: float) -> void:
	_acc += dt
	if _acc < 0.25:
		return
	_acc = 0.0
	var now := {}
	var any := false
	var m0 = _m()
	# Bağ Modu'ndan canavarın bedenine geçmek modu kapatmaz: bitkinlik ve yeniden açma beklemesi ancak hepsi sönünce başlar
	var beden: bool = m0 != null and m0.cloak != null and m0.cloak.level == 6 and bool(m0.cloak.get_meta("avatar", false))
	for id in all_ids():
		now[id] = is_on(id) or (beden and _kur(id) in ["kurama_link", "biju_link"])
		any = any or bool(now[id])
	for id in now:
		if bool(_was.get(id, false)) and not bool(now[id]):
			var kid := _kur(id)
			_reopen[kid] = Game.now() + (_kapi_bekleme(int(_was.get("_gate_max", 1))) if id == "gates" else reopen_s(kid))
			if Data.jutsu.has(kid) and Game.player and Game.player.combat:
				var cdd: Dictionary = Game.player.combat.cooldowns
				cdd[kid] = maxf(float(cdd.get(kid, 0.0)), reopen_s(kid))
	for id in now:
		if bool(_was.get(id, false)) and not bool(now[id]) and not any:
			var d := tired_for(id)
			if id == "gates":
				d = kapi_yorgun(null, int(_was.get("_gate_max", 1)))
				if d <= 0.0:
					Hud.msg(Lang.t("Kapılar kapandı: bedenin bu kapılara alışkın, yorulmadın."), Color(0.7, 1, 0.75), 3.0)
					break
			if id in KISA:
				continue
			if d <= 0.0:
				Hud.msg(Lang.t("%s kapandı: doğa enerjisi bedenini terk etti.") % name_of(id), Color(0.8, 1, 0.8), 3.0)
				break
			Buffs.add("mode_tired", d, TIRED_MODS)
			Hud.msg(Lang.t("%s kapandı: beden bitkin (%d sn).") % [name_of(id), int(d)], Color(1, 0.7, 0.45), 4.0)
			break
	var m = _m()
	now["_gate_max"] = maxi(int(_was.get("_gate_max", 0)), m.gates) if m != null and m.gates > 0 else 0
	_was = now


## NPC: mod buff'ı bitince aynı bitkinlik (Fighter buff döngüsü çağırır)
static func npc_buff_ended(f, bname: String) -> void:
	if bname == "biju_mode":
		LazyFx.g("BijuModes").npc_end(f)
		f.add_buff("mode_tired", tired_for("biju"), TIRED_MODS)
		return
	for id in BUFF_OF:
		if String(BUFF_OF[id]) == bname:
			var yor := float(TIRED_S.get(id, 180.0))
			if yor > 0.0:
				f.add_buff("mode_tired", yor, TIRED_MODS)
			var jc = f.get("jcd")
			if jc is Dictionary:   # yeniden açma beklemesi oyuncuyla aynı
				jc[id] = maxf(float(jc.get(id, 0.0)), Game.now() + reopen_s(id))
			return


## Kanon: Altı Yol gücü On Kuyruk'u bedenine alan (Obito, Madara) ya da canavarıyla tek olmuş bir Sennin'e (Naruto) gelir
static func rikudo_ok(id := "") -> bool:
	if bool(Game.profile.get("jubi_jinchuriki", false)):
		return true
	if id == "rikudo_sennin_modo":   # 2026-12-30 oyuncu: Altı Yol Bilge Modu canavar güveniyle açılınca On Kuyruk'u almak boşa gidiyordu; Naruto'nun yolu Rikudō Senjutsu
		return false
	var jin: String = TailedBeasts.player_jinchuriki()
	if jin == "" or jin == "raiju" or not TailedBeasts.bound(jin):
		return false
	var m = _m()
	return "sennin_modo" in Game.profile.get("learned", []) or (m != null and not m.sage_contracts().is_empty())

