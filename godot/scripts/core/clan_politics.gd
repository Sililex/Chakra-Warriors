extends RefCounted
## Kage – klan ilişkileri, darbe girişimi, iç işleri (2026-11-28 madde 34).
## Kanon örnek: Uchiha – Konoha. Kyūbi saldırısından sonra güvensizlik → gözetim → klan darbe planlar → ihbar / kırım.
## Her köyde her klanın Kage'ye bağlılığı (-100..100) tutulur; dünya kendi kendine işler (oyuncu merkezli değil):
##  · Kage'nin kendi klanı, konseyde koltuğu olan klanlar ve ödenek bağlılığı yükseltir; gözetim, kayırmacılık, görevde
##    ölen üyeler düşürür. NPC Kage de aynı araçları kullanır (yapay zekâ eşitliği): bağlılığı düşen klana ödenek / koltuk.
##  · Bağlılık ≤ PLOT_AT → klan gizlice darbe hazırlar (gözetimdeyse Kage önceden öğrenir). Bağlılık ≥ CALM'a çıkarsa plan dağılır.
##  · Darbe günü: Kage oyuncuysa ve köydeyse Kage binasında gerçek dövüş; değilse güç karşılaştırması. Başarı = klanın
##    en güçlüsü Kage olur (oyuncu devrilir); başarısızlık = klan kırımı (üyelerin çoğu ölür).
##  · Oyuncu darbeci klandansa (Kage değilken): katıl / reddet / Kage'ye ihbar et (Itachi'nin ikilemi).
const PLOT_AT := -60
const CALM := -35
const TICK := 60.0             # gerçek sn
const PLOT_MIN := Aging.YEAR * 0.35   # darbe hazırlığı: 14-25 dk oyun (Kage'nin duyup davranmasına vakit kalır)
const PLOT_MAX := Aging.YEAR * 0.6
const KUSKUN := -40            # bu bağlılığın altında klan takımlara ve köy savunmasına ninja vermez
const LIVE_MAX := 600.0        # canlı darbe en çok bu kadar sürer (gerçek sn)
const GIFT := 8000
const PACIFY := 30000
## Kanon başlangıç bağlılıkları (köy, klan): Kyūbi saldırısı sonrası Konoha Uchiha'ya güvenmez
const CANON_START := {"konoha|uchiha": -25, "konoha|hyuga": 35, "konoha|senju": 50, "kiri|yuki": -30, "kiri|kaguya": -40}

static var _t := 20.0
static var live := {}           # canlı darbe: {vid, clan, nodes: [Enemy], t}


static func D() -> Dictionary:
	if not Game.profile.has("clan_pol"):
		Game.profile["clan_pol"] = {}
	return Game.profile["clan_pol"]


## Köyün klanları: kanon listesi (ClanFolk.POP, gerçek nüfus) — yok olmuşlar hariç (all=true: onlar da)
static func clans_of(vid: String, all := false) -> Array:
	var CF = LazyFx.g("ClanFolk")
	return CF.clans(vid).filter(func(c): return not CF.is_fam(c) and (all or CF.count(vid, c) > 0))   # aileler siyasette yok


static func rec(vid: String, clan: String) -> Dictionary:
	var d := D()
	if not d.has(vid):
		d[vid] = {}
	if not d[vid].has(clan):
		var base := int(CANON_START.get(vid + "|" + clan, randi_range(5, 30)))
		d[vid][clan] = {"rel": base, "plot": 0, "plot_at": 0.0, "watch": false, "seat": false}
	return d[vid][clan]


static func members(vid: String, clan: String) -> Array:
	var out := WorldPeople.all().values().filter(func(p): return String(p.get("clan", "")) == clan and String(p["village"]) == vid and WorldPeople.alive(p) and not WorldPeople.is_rogue(p))
	out.sort_custom(func(a, b): return int(a["level"]) > int(b["level"]))
	return out


## Klanın gücü: kayıtlı ninjaları (rütbe) + isimli üyeleri
static func power(vid: String, clan: String) -> float:
	return float(LazyFx.g("ClanFolk").power(vid, clan))


static func pop(vid: String, clan: String) -> int:
	return int(LazyFx.g("ClanFolk").count(vid, clan))


## why: bağlılığın neden değiştiği (oyuncu Kage'nin defterinde görünür); boşsa süren kararın başlığı (neden) yazılır
static var neden := ""


static func change(vid: String, clan: String, n: int, why := "") -> void:
	var r := rec(vid, clan)
	r["rel"] = clampi(int(r["rel"]) + n, -100, 100)
	var w := why if why != "" else neden
	if w == "" or n == 0 or not player_kage_of(vid):
		return
	var son: Array = r.get("son", [])
	if not son.is_empty() and String(son[0][2]) == w and int(son[0][0]) == int(Kage.st()["day"]):
		son[0][1] = int(son[0][1]) + n   # aynı günün aynı sebebi tek satır
	else:
		son.push_front([int(Kage.st()["day"]), n, w])
	if son.size() > 5:
		son.resize(5)
	r["son"] = son


## Bağlılığın çekildiği nokta ve sebepleri: [hedef, [[sebep, sayı]...]]
static func hedef(vid: String, c: String) -> Array:
	var r := rec(vid, c)
	var L = LazyFx.g("Lang")
	var t := 10
	var s := []
	if c == Kage.kage_clan(vid):
		t += 40
		s.append([L.t("Kage'nin klanı"), 40])
	if r.get("seat", false):
		t += 20
		s.append([L.t("konseyde koltuk"), 20])
	if r.get("watch", false):
		t -= 25
		s.append([L.t("ANBU gözetimi"), -25])
	var kc := Kage.kage_clan(vid)
	if kc != "" and kc != c and kayirma(vid, c):
		t -= 15
		s.append([L.t("%s klanı kayrılıyor") % cn(kc), -15])
	return [t, s]


## Kage kendi klanını kayırıyor mu: kendi klanı konseyde, bu klan değil ve arada belirgin fark var (sebepsiz yakınma yok)
static func kayirma(vid: String, c: String) -> bool:
	var kc := Kage.kage_clan(vid)
	if kc == "" or kc == c or rec(vid, c).get("seat", false) or not clans_of(vid).has(kc):
		return false
	return bool(rec(vid, kc).get("seat", false)) and int(rec(vid, kc)["rel"]) - int(rec(vid, c)["rel"]) >= 25


## Küskün klan: takımlara ve köy savunmasına ninja vermez (her köyde aynı kural)
static func kuskun(vid: String, c: String) -> bool:
	if c == "" or not (D().get(vid, {}) as Dictionary).has(c):
		return false
	return int(D()[vid][c]["rel"]) <= KUSKUN


## Klanın günlük hazine payı: gönlü ne kadar hoşsa o kadar
static func pay(vid: String, c: String) -> int:
	var rel := int(rec(vid, c)["rel"])
	var f: float = 1.0 if rel >= 40 else (0.6 if rel >= 10 else (0.25 if rel >= -20 else 0.0))
	return int(round(clampf(LazyFx.g("ClanFolk").ninjas(vid, c).size() * 6.0, 60.0, 400.0) * f / 10.0)) * 10


static func paylar(vid: String) -> int:
	var s := 0
	for c in clans_of(vid):
		s += pay(vid, c)
	return s


static func player_kage_of(vid: String) -> bool:
	return Kage.is_kage() and Progress.home() == vid


static func cn(clan: String) -> String:
	return ClanWorld.clan_name(clan) if ClanWorld.clan_name(clan) != "" else clan.capitalize()


# ------------------------------------------------------------------ dünya saati
static func tick(dt: float) -> void:
	if Game.profile.is_empty() or Game.player == null or not WorldPeople.data().get("init", false):
		return
	if not live.is_empty():
		_live_tick(dt)
	# köy turları ayrı karelere yayılır (2026-11-30: beş köy aynı karede ~1 sn takılma yapıyordu)
	if not _q.is_empty():
		# her karede tek klan: bir köyün bütün klanları aynı karede 35-77 ms tutuyordu
		var q = _q.pop_front()
		if q is String:
			if not LazyFx.g("VillageFall").down(q):
				var todo: Array = clans_of(q).map(func(c): return [q, c])
				todo.append([q, ""])
				_q = todo + _q
		elif String(q[1]) == "":
			LazyFx.g("ClanCouncil").tick(q[0])   # konsey: mevsimlik / olağanüstü toplantı
		else:
			_clan_tick(q[0], q[1])
		return
	_t -= dt
	if _t > 0.0:
		return
	_t = TICK
	_q = Kage.GREAT.duplicate()
	var ev := Progress.home()
	if not ev in _q and player_kage_of(ev):   # küçük köyün başı: onun klanları da yaşar (dertleri, konseyi, darbesi hiç işlemiyordu)
		_q.append(ev)


static var _q: Array = []


static func _clan_tick(vid: String, c: String) -> void:
	var kclan := Kage.kage_clan(vid)
	var cs := clans_of(vid)
	var seats := 0
	for k in cs:
		if bool(rec(vid, k).get("seat", false)):
			seats += 1
	var r := rec(vid, c)
	# yavaş kayma: Kage'nin klanı ve konseydeki klan yukarı, gözetimdeki aşağı, yoksa nötre (10) doğru. Uzaklıkla orantılı:
	# eskiden her dakika 2 puan silinirdi, verilen ödenek de kırgınlık da on dakikada iz bırakmadan uçuyordu
	var fark: int = int(hedef(vid, c)[0]) - int(r["rel"])
	r["kay"] = float(r.get("kay", 0.0)) + clampf(float(fark) / 60.0, -1.0, 1.0)   # birikir, 1 puanı bulunca işler (zar yok)
	if absf(float(r["kay"])) >= 1.0:
		r["rel"] = int(r["rel"]) + signi(int(r["kay"]))
		r["kay"] = 0.0
	# olaylar (dünyanın kendi akışı); oyuncunun köyünde yalnız gerçek sebepler (takım görevleri, savaş, kararlar) konuşur
	if not player_kage_of(vid):
		_grievance(vid, c, kclan)
	_kus_bak(vid, c, r)
	# NPC Kage iç işleri: bağlılığı düşen klana ödenek / konsey koltuğu (oyuncu Kage ise masadan kendisi yapar)
	# Sıcak ya da temkinli Kage yarım yılda bir gönül alır; soğuk ve sert olan aldırmaz, klan darbeye kadar gider (zar yok)
	var km: Vector2 = LazyFx.g("WorldRelations").leader(vid)
	if not player_kage_of(vid) and int(r["rel"]) < -30 and (km.y > -0.2 or km.x < -0.3) and Aging.clock() - float(r.get("gonul_t", -1e9)) >= Aging.YEAR * 0.5:
		r["gonul_t"] = Aging.clock()
		if seats < LazyFx.g("ClanCouncil").SEATS and not r.get("seat", false):
			r["seat"] = true
			seats += 1
			_log(vid, "%s, %s klanına konseyde koltuk verdi." % [Kage.kage_name(vid), cn(c)])
		else:
			change(vid, c, 12)
	LazyFx.g("AnbuGizli").npc_gozetim(vid, r, c)
	_plot_tick(vid, c, r)
	LazyFx.g("ClanLead").npc_order(vid, c)   # Kage öbür klanlardan da vergi / asker ister (oyuncunun klanıyla aynı)
	LazyFx.g("ClanIssues").scan(vid, c)   # gerçek durumdan doğan klan dertleri (sözcüler makama gelir)


## Klanın sesi GERÇEK olaylardan çıkar (2027-01-01): ölen üyesi, kayrılan klan, yükselen ninjası. Sebep yoksa klan susar.
static func _grievance(vid: String, c: String, kclan: String) -> void:
	var r := rec(vid, c)
	var olu := 0
	var terfi := 0
	for p in WorldPeople.all().values():
		if String(p.get("clan", "")) != c or String(p["village"]) != vid:
			continue
		if not WorldPeople.alive(p):
			olu += 1
		elif not WorldPeople.is_rogue(p):
			terfi += int(p["rank"])
	var ilk: bool = not r.has("g_olu")
	var d_olu: int = olu - int(r.get("g_olu", olu))
	var d_terfi: int = terfi - int(r.get("g_terfi", terfi))
	r["g_olu"] = olu
	r["g_terfi"] = terfi
	if ilk:
		return
	if d_olu > 0:
		change(vid, c, -mini(18, 6 * d_olu))
		_log(vid, "%s klanından ninjalar öldü; klan görev dağılımını sorguluyor." % cn(c))
	elif kclan != "" and kayirma(vid, c) and Aging.clock() - float(r.get("g_kayir", -1e9)) > Aging.YEAR * 0.25:
		r["g_kayir"] = Aging.clock()
		change(vid, c, -10)
		_log(vid, "%s klanı, Kage'nin %s klanını kayırdığından yakınıyor." % [cn(c), cn(kclan)])
	elif d_terfi > 0 and d_olu == 0:
		change(vid, c, mini(10, 5 * d_terfi))
		_log(vid, "%s klanının başarısı köyde anıldı." % cn(c))


## Klan küsünce / barışınca: takımlardan ninjasını çeker, geri verir
static func _kus_bak(vid: String, c: String, r: Dictionary) -> void:
	var rel := int(r["rel"])
	if rel <= KUSKUN and not r.get("kustu", false):
		r["kustu"] = true
		if player_kage_of(vid):
			var L = LazyFx.g("Lang")
			Kage.add_log(L.t("%s klanı küstü: ninjalarını takımlardan çekti, köy savunmasına gelmeyecek.") % cn(c))
			Hud.msg(L.t("%s klanı sana küstü. Ninjaları takımlardan ayrılıyor; gönüllerini almazsan darbeye gider.") % cn(c), Color(1.0, 0.6, 0.45), 8.0)
	elif rel > KUSKUN + 10 and r.get("kustu", false):
		r["kustu"] = false
		if player_kage_of(vid):
			Kage.add_log(LazyFx.g("Lang").t("%s klanı yumuşadı: ninjaları yeniden takımlara katılıyor.") % cn(c))


static func _log(vid: String, text: String) -> void:
	if player_kage_of(vid):
		Kage.add_log(text)


static func _plot_tick(vid: String, c: String, r: Dictionary) -> void:
	var plot := int(r.get("plot", 0))
	if plot == 0 and int(r["rel"]) <= PLOT_AT and pop(vid, c) >= 10:
		r["plot"] = 1
		r["plot_at"] = Aging.clock() + lerpf(PLOT_MAX, PLOT_MIN, clampf((-float(r["rel"]) - 50.0) / 50.0, 0.0, 1.0))   # ne kadar öfkeliyse o kadar çabuk
		r["told"] = false
		if player_kage_of(vid) and r.get("watch", false):
			_tell_kage(vid, c)
		_invite_player(vid, c)
	elif plot == 1:
		if polis_gozu(vid, c) and player_kage_of(vid) and not r.get("told", false):
			_tell_kage(vid, c, true)
		if int(r["rel"]) >= CALM:
			r["plot"] = 0
			_log(vid, "%s klanındaki huzursuzluk yatıştı." % cn(c))
			return
		if player_kage_of(vid) and r.get("watch", false) and not r.get("told", false):
			_tell_kage(vid, c)
		_anbu_recruit(vid, c, r)
		if Aging.clock() >= float(r["plot_at"]) and live.is_empty():
			var gs := sides(vid, c)
			if float(gs[0]) < float(gs[1]) * 0.85 and int(r["rel"]) > -85:   # gücü yetmeyen klan bekler, müttefik arar; yalnız gözü dönmüş olan yine de kalkışır
				r["plot_at"] = Aging.clock() + Aging.YEAR * 0.25
				return
			if r.get("yalan", false):
				LazyFx.g("AnbuGizli").yalan_cikti(vid, c)
			_coup(vid, c)


## Askerî polis (Uchiha'ya verilen yetki): öbür klanların gizli toplantıları gözetim olmadan da Kage'nin kulağına gelir
static func polis_gozu(vid: String, c: String) -> bool:
	return vid == "konoha" and c != "uchiha" and bool(rec(vid, "uchiha").get("police", false)) and pop(vid, "uchiha") > 0


## Gözetimdeki klanın planı Kage'ye ulaşır (kanon: Itachi'nin ihbarı / ANBU gözetimi)
static func _tell_kage(vid: String, c: String, polis := false) -> void:
	var r := rec(vid, c)
	r["told"] = true
	if polis and not r.get("watch", false):
		r["watch"] = true   # ihbar gelen klan gözetime girer: ANBU komutanı seçenekleri açılır
		Kage.add_log(LazyFx.g("Lang").t("Keimu Butai: %s klanı gece gizlice toplanıyor.") % cn(c))
	Kage.add_log("ANBU: %s klanı darbe hazırlığında." % cn(c))
	LazyFx.g("ClanIssues").messenger(vid, c, LazyFx.g("Lang").t("Kage-sama, gözetimdeki %s klanı gizlice toplanıyor: darbe hazırlığı. Makamınızda ANBU komutanı ayrıntıları bekliyor.") % cn(c), true)


## DARBECİ ANBU'YU YÖNETİR (2026-12-10, kanon: Danzō / Kök — darbe Kage'nin gölge birimini ele geçirmeden yürümez):
## oyuncu ANBU ise ve başka bir klan darbe hazırlıyorsa, darbecilerin elindeki maskeli bir kaptan gece gelip onu ister.
## Kabul: darbe gecesi Kage'nin nöbeti çekilir (darbe güçlenir). Ret: sır tutulur. İhbar: Kage önceden bastırır.
static func _anbu_recruit(vid: String, c: String, r: Dictionary) -> void:
	if r.has("anbu_ask") or int(Game.profile.get("rank", 0)) != 4 or Kage.is_kage() or Progress.home() != vid or String(Game.profile.get("clan", "")) == c or Orgs.is_rogue():
		return
	if not HomeLife.night() or Game.player == null or Hud.dialog_open() or not Missions.active().is_empty():
		return
	r["anbu_ask"] = true
	var msg: String = LazyFx.g("Lang").t("Sesini alçalt. %s klanı Kage'yi devirecek ve ANBU'nun yarısı bizimle. Darbe gecesi Kage'nin nöbetini sen çekeceksin: kulenin batı kanadı boş kalacak. Karşılığında yeni düzende birliğin başına geçersin.") % cn(c)
	var opts := [
		{"label": LazyFx.g("Lang").t("Kabul et: nöbeti çekeceğim"), "cb": func():
			r["anbu_turned"] = true
			LazyFx.g("Journal").add("%s klanının darbesi için ANBU nöbetini çekmeyi kabul ettim." % cn(c))},
		{"label": LazyFx.g("Lang").t("Reddet ve sus"), "cb": func(): r["anbu_refused"] = true},
		{"label": LazyFx.g("Lang").t("Kage'ye ihbar et"), "cb": func(): _inform(vid, c)}]
	LazyFx.g("ClanIssues").messenger(vid, c, msg, true, "", LazyFx.g("Lang").t("Maskeli ANBU Kaptanı"), Interiors.anbu_look("anbu_yilan", randi(), vid), opts)


## Oyuncu darbeci klandansa: katıl / reddet / ihbar et
static func _invite_player(vid: String, c: String) -> void:
	if Kage.is_kage() or Progress.home() != vid or String(Game.profile.get("clan", "")) != c or Orgs.is_rogue():
		return
	var head = members(vid, c)
	var hn := String(head[0]["name"]) if not head.is_empty() else cn(c)
	var opts := [{"label": "Klanımın yanındayım (darbeye katıl)", "cb": func(): _join(vid, c)}]
	if int(Game.profile.get("rank", 0)) == 4:   # oyuncu ANBU: darbeyi gölge birimle yönetir (Kage'nin nöbetini çeker)
		opts.append({"label": "Katıl ve ANBU'yu yönet: darbe gecesi Kage'nin nöbetini çek", "cb": func(): _join_anbu(vid, c)})
	opts.append({"label": "Katılmayacağım", "cb": func(): change(vid, c, -5)})
	opts.append({"label": "Kage'ye ihbar et", "cb": func(): _inform(vid, c)})
	Hud.dialog("Klan Toplantısı", "%s seni gece toplantısına çağırdı: %s klanı, %s'i devirip köyün yönetimini almaya karar verdi. Darbe yakında. Klanın senden yanında olmanı bekliyor." % [hn, cn(c), Kage.kage_name(vid)], opts)


static func _join_anbu(vid: String, c: String) -> void:
	_join(vid, c)
	rec(vid, c)["anbu_turned"] = true
	LazyFx.g("Journal").add("Darbe gecesi ANBU nöbetini çekecek, gölge birimi klanım için yöneteceğim.")


static func _join(vid: String, c: String) -> void:
	rec(vid, c)["joined"] = true
	LazyFx.g("Journal").add("%s klanının darbe planına katıldım." % cn(c))


## İhbar: Kage önceden bilir, klanı darbe gününden önce bastırır (kırım). İhbar eden köyde saygı görür, klanında hain
static func _inform(vid: String, c: String) -> void:
	var r := rec(vid, c)
	Missions._rep(vid, 40)
	LazyFx.g("Journal").add("%s klanının darbe planını Kage'ye ihbar ettim." % cn(c), "milestone")
	Hud.news("İHBAR", "%s planı öğrendi. Darbe gününden önce klanın üzerine gidilecek." % Kage.kage_name(vid), Color(0.85, 0.75, 0.5))
	r["informed"] = true
	_purge(vid, c, 0.75, "darbe planı ihbar edilince düzenlenen baskında öldürüldü")


# ------------------------------------------------------------------ darbe günü
static func _coup(vid: String, c: String) -> void:
	var r := rec(vid, c)
	r["plot"] = 2
	if player_kage_of(vid) or (Progress.home() == vid and not Orgs.is_rogue() and not Missions.quiet()):   # köydeysen darbe önünde olur, Kage olmasan da
		var at_home: bool = LazyFx.g("VillageFall").vid_at(Game.player.global_position, 1.1) == vid
		if at_home and not Game.player.is_dead():
			_live_start(vid, c)
			return
	_abstract(vid, c)


## Klanlar arası dostluk (-100..100): Kage'ye bakışları benzeyen ve konseyde birlikte oturan klanlar yakın; hediyeler ayrıca birikir
static func _tie_key(a: String, b: String) -> String:
	return a + "|" + b if a < b else b + "|" + a


static func tie(vid: String, a: String, b: String) -> int:
	var ra := rec(vid, a)
	var rb := rec(vid, b)
	var add := int((Game.profile.get("clan_ties", {}) as Dictionary).get(vid + "|" + _tie_key(a, b), 0))
	return clampi(25 - absi(int(ra["rel"]) - int(rb["rel"])) / 2 + (10 if ra.get("seat", false) and rb.get("seat", false) else 0) + add, -100, 100)


static func tie_add(vid: String, a: String, b: String, n: int) -> void:
	if not Game.profile.has("clan_ties"):
		Game.profile["clan_ties"] = {}
	var k := vid + "|" + _tie_key(a, b)
	Game.profile["clan_ties"][k] = clampi(int(Game.profile["clan_ties"].get(k, 0)) + n, -100, 100)


## Darbenin iki tarafı [darbeciler, Kage'nin yanı] (şans katılmadan; klan ekranı da bunu gösterir)
static func sides(vid: String, c: String) -> Array:
	var cp := power(vid, c)
	if bool(rec(vid, c).get("joined", false)):
		cp += float(Game.profile.get("level", 1)) * 1.5   # oyuncu darbeye katıldı
	if bool(rec(vid, c).get("anbu_turned", false)):
		cp += 160.0   # ANBU nöbeti çekildi: Kage'nin gölge muhafızı darbe gecesi yok
	if c == "uchiha" and bool(rec(vid, c).get("police", false)):
		cp *= 1.2   # köyün polisi darbecilerin elinde
	var kp := 0.0
	if player_kage_of(vid):
		kp += float(Game.profile.get("level", 1)) * 1.5
	else:
		var kw := _kage_person(vid)
		kp += float(kw.get("level", 200)) * 1.5
	for p in WorldPeople.all().values():   # klansız isimli ninjalar Kage'nin yanında
		if String(p["village"]) == vid and String(p.get("clan", "")) == "" and WorldPeople.alive(p) and not WorldPeople.is_rogue(p) and int(p["rank"]) >= 2:
			kp += float(p["level"]) * 0.5
	for c2 in clans_of(vid):   # sadık klanlar (bağlılığı olumlu) darbeye karşı Kage'yi savunur
		if c2 != c and int(rec(vid, c2)["rel"]) > 0:
			kp += power(vid, c2) * 0.4
	for c2 in clans_of(vid):   # Kage'ye kırgın müttefik klan darbecilerin yanında yer alır
		if c2 != c and int(rec(vid, c2)["rel"]) <= 0 and tie(vid, c, c2) >= 40:
			cp += power(vid, c2) * 0.4
	return [cp, kp]


## Uzaktan sonuç: klanın gücü ↔ Kage + sadık ninjalar
static func _abstract(vid: String, c: String) -> void:
	var s := sides(vid, c)
	if float(s[0]) >= float(s[1]) * 0.9:   # baskın veren bir adım önde; gerisini güç belirler
		_succeed(vid, c)
	else:
		_fail(vid, c)


static func _kage_person(vid: String) -> Dictionary:
	var wid := String(Kage.reign(vid).get("wid", ""))
	return WorldPeople.all().get(wid, {}) if wid != "" else {}


static func _succeed(vid: String, c: String) -> void:
	var r := rec(vid, c)
	var ms := members(vid, c)
	var vn := WorldPeople.vname(vid)
	var title := Progress.kage_title(vid)
	var old := Kage.kage_name(vid) if not player_kage_of(vid) else String(Game.profile.get("name", ""))
	var exiled := false
	var old_kw := _kage_person(vid) if not player_kage_of(vid) else {}
	if player_kage_of(vid):
		# 2026-11-30 (kullanıcı: "bastıramazsa Kage'liği düşsün, köyden kovulsun, kaçak ninja olsun"): devrilen Kage köyde kalamaz
		Game.profile["rank"] = 5
		LazyFx.g("Journal").add("%s klanının darbesiyle %s makamından düşürüldüm ve köyden kovuldum." % [cn(c), title], "milestone")
		exiled = true
	var fh: Dictionary = LazyFx.g("ClanFolk").head(vid, c)
	if not ms.is_empty():
		_crown(vid, ms[0], "%s klanının darbesiyle devrildi" % cn(c))
	elif not fh.is_empty():
		_crown_folk(vid, c, fh, "%s klanının darbesiyle devrildi" % cn(c))
	else:
		Kage.succeed(vid, "darbeyle devrildi")
	r["plot"] = 0
	r["rel"] = 60
	for c2 in clans_of(vid):
		if c2 != c:
			change(vid, c2, -15)
	TailedBeasts._news("DARBE", "%s'de darbe! %s klanı %s'i devirdi; yeni %s %s." % [vn, cn(c), old, title, Kage.kage_name(vid)], Color(0.9, 0.3, 0.25))
	if exiled and not Orgs.is_rogue():
		LazyFx.g("KageGuard").despawn()
		Hud.banner(LazyFx.g("Lang").t("KÖYDEN KOVULDUN"), LazyFx.g("Lang").t("Yeni %s seni köyden sürdü. Alın bandın çizildi; artık kaçak bir ninjasın.") % title, Color(0.9, 0.25, 0.2))
		Orgs._defect_apply()
	elif not old_kw.is_empty() and WorldPeople.alive(old_kw) and LazyFx.g("WorldRelations").leader(vid).y < 0.3:   # yeni Kage yumuşaksa köyde kalmasına izin verir
		WorldPeople.defect(old_kw, "darbeyle devrilip köyden kovuldu")   # AI eşitliği: devrilen NPC Kage de çoğunlukla sürülür
	if bool(r.get("joined", false)) and not Kage.is_kage():
		Missions._rep(vid, 20)


static func _fail(vid: String, c: String) -> void:
	var r := rec(vid, c)
	var vn := WorldPeople.vname(vid)
	_purge(vid, c, 0.7, "%s klanının darbe girişiminde öldürüldü" % cn(c))
	TailedBeasts._news("DARBE BASTIRILDI", "%s'de %s klanının darbe girişimi bastırıldı. Klanın çoğu öldü." % [vn, cn(c)], Color(0.85, 0.5, 0.3))
	if bool(r.get("joined", false)) and Progress.home() == vid and not Orgs.is_rogue():
		Hud.banner("DARBE BAŞARISIZ", "Darbeye katıldığın öğrenildi. Köyünden kaçmak zorundasın.", Color(0.9, 0.25, 0.2))
		Orgs._defect_apply()


## Kırım: klanın bir kısmı ölür (kanon: Uchiha), kalanın bağlılığı sıfırlanır, plan biter
static func _purge(vid: String, c: String, frac: float, why: String) -> void:
	var r := rec(vid, c)
	var ms := members(vid, c)
	var n := int(ceil(ms.size() * frac))
	for i in n:
		WorldPeople._die(ms[i], why)
	var CF = LazyFx.g("ClanFolk")   # kayıtlı nüfus: siviller dahil (kanon: Uchiha kırımı)
	CF.kill(vid, c, int(ceil(CF.members(vid, c).size() * frac)), why, false)
	r["plot"] = 0
	r["rel"] = -10
	r["joined"] = false
	r["watch"] = true


## Darbecinin başı Kage olur (WorldDay ile aynı yol: gerçek kişi şapkayı alır)
## Kage görevi kendi isteğiyle bırakır, halefini kendisi seçer (kanon: Hokage halefini gösterir); jōnin olarak köyünde kalır
static func devret_menu(vid: String) -> void:
	var L = LazyFx.g("Lang")
	var ps: Array = WorldPeople.all().values().filter(func(p): return String(p["village"]) == vid and WorldPeople.alive(p) and not WorldPeople.is_rogue(p) \
		and not p.get("missing", false) and int(p["rank"]) >= 2 and WorldPeople.get_p(String(p["id"])) == p)
	ps.sort_custom(func(a, b): return float(a["level"]) > float(b["level"]))
	var opts := []
	for p in ps.slice(0, 3):
		var pp: Dictionary = p
		opts.append({"label": L.t("%s (Güç %d) halefim olsun") % [String(pp["name"]), int(pp["level"])], "cb": func(): _devret(vid, pp)})
	opts.append({"label": L.t("Vazgeç, bu şapka benim"), "cb": func(): pass})
	Hud.dialog(L.t("Kıdemli Danışman"), L.t("...Emin misiniz, %s-sama? Şapkayı bir kez verirseniz geri almak için yeniden aday olmanız gerekir. Köy sizin göstereceğiniz ismi kabul edecektir.") % Progress.kage_title(vid), opts)


static func _devret(vid: String, wp: Dictionary) -> void:
	var L = LazyFx.g("Lang")
	var title: String = Progress.kage_title(vid)
	Game.profile["rank"] = 5
	LazyFx.g("Journal").add(L.t("%s şapkasını kendi elimle %s'e verdim.") % [title, String(wp["name"])], "milestone")
	_crown(vid, wp, "önceki %s şapkayı kendi eliyle devretti" % title)
	LazyFx.g("KageGuard").despawn()
	Hud.dialog(L.t("Kıdemli Danışman"), L.t("Köy sizi unutmayacak. %s-sama, buyurun; makam artık sizin.") % String(wp["name"]), [])
	Game.save_soon()
	var I = Interiors.inst
	while Hud.dialog_open():
		await Game.get_tree().create_timer(0.2).timeout
	if I != null and I.inside in ["kage", "hokage"]:
		I.switch_room(String(I.door.get("room", "kage")), vid)   # makamda artık yeni Kage oturuyor


static func _crown(vid: String, wp: Dictionary, why: String) -> void:
	var gen := int(Kage.reign(vid).get("gen", 4)) + 1
	WorldDay.kage_leave(vid, why)
	WorldDay.kage_take(wp, vid)
	var persona := {}
	var wl := WorldPeople.look_of(wp)
	for k in ["gender", "hair", "hair_style", "skin"]:
		if wl.has(k):
			persona[k] = [wl[k].r, wl[k].g, wl[k].b] if wl[k] is Color else wl[k]
	if not Game.profile.has("reigns"):
		Game.profile["reigns"] = {}
	Game.profile["reigns"][vid] = {"name": String(wp["name"]), "gen": gen, "persona": persona, "friend": "", "wid": String(wp["id"]), "clan": String(wp.get("clan", ""))}
	Hud.news("YENİ %s: %s" % [Progress.kage_title(vid).to_upper(), String(wp["name"]).to_upper()], "%s, %s." % [WorldPeople.vname(vid), why], Color(0.9, 0.4, 0.3))


## Darbeci klanın başı (kayıtlı üye) Kage olur
static func _crown_folk(vid: String, c: String, p: Dictionary, why: String) -> void:
	var gen := int(Kage.reign(vid).get("gen", 4)) + 1
	WorldDay.kage_leave(vid, why)
	var nm: String = LazyFx.g("ClanFolk").pname(p, c)
	if not Game.profile.has("reigns"):
		Game.profile["reigns"] = {}
	Game.profile["reigns"][vid] = {"name": nm, "gen": gen, "persona": {"gender": "f" if p.get("f", false) else "m"}, "friend": "", "clan": c, "folk": String(p["id"])}
	p["kage"] = vid
	Hud.news("YENİ %s: %s" % [Progress.kage_title(vid).to_upper(), nm.to_upper()], "%s, %s." % [WorldPeople.vname(vid), why], Color(0.9, 0.4, 0.3))


# ------------------------------------------------------------------ canlı darbe (Kage oyuncu, köyde)
static func _live_start(vid: String, c: String) -> void:
	var at: Vector3 = LazyFx.g("VillageFall").flag_pos(vid)   # Kage binasının kapısı
	var nodes := []
	var ms := members(vid, c)
	var CF = LazyFx.g("ClanFolk")
	var want: int = mini(10, 3 + int(CF.ninjas(vid, c).size() / 25))   # kalabalık klan daha çok darbeci getirir
	var fused := {}
	for i in range(mini(3, ms.size()), want):   # isimlilerin yanında klanın kayıtlı ninjaları
		var fp: Dictionary = CF.pick_fighter(vid, c, fused)
		if fp.is_empty():
			break
		var fe: Enemy = CF.make_enemy(vid, c, fp)
		fe.set_meta("coup", c)
		fe.display_name = "%s (darbeci)" % CF.pname(fp, c)
		Game.get_tree().current_scene.add_child(fe)
		var fq: Vector3 = Missions.open_ground(at + Vector3(cos(i * 0.7) * 11.0, 0, sin(i * 0.7) * 11.0), 20.0)
		fe.global_position = fq
		fe.home = fq
		fe.wander_to = Game.player.global_position
		nodes.append(fe)
	for i in mini(3, ms.size()):
		var e: Enemy = Kage._real_ninja(ms[i], "enemy")
		e.set_meta("coup", c)
		e.display_name = "%s (darbeci)" % String(ms[i]["name"])
		Game.get_tree().current_scene.add_child(e)
		var q: Vector3 = Missions.open_ground(at + Vector3(cos(i * 1.05) * 9.0, 0, sin(i * 1.05) * 9.0), 20.0)
		e.global_position = q
		e.home = q
		e.wander_to = Game.player.global_position
		nodes.append(e)
	# ANBU (2026-12-10): darbeciler gölge birimi ele geçirdiyse maskeliler onların yanında; yoksa sadık ANBU çatılardan iner
	var r0 := rec(vid, c)
	if not r0.has("anbu_side"):
		r0["anbu_side"] = "coup" if (bool(r0.get("anbu_turned", false)) or int(r0["rel"]) <= -70) else "kage"
	var turned: bool = String(r0["anbu_side"]) == "coup" and not bool(r0.get("watch", false))   # gözetimdeki klan ANBU'yu devşiremez
	for i in (2 if turned else 3):
		var a: Dictionary = Orgs._village_arch(vid, i, "anbu")
		a["respawn"] = false
		a["look"] = Interiors.anbu_look(["anbu_kurt", "anbu_kedi", "anbu_kus", "anbu_ayi"][i % 4], randi(), vid)
		a["name"] = "ANBU (darbeci)" if turned else "ANBU"
		LazyFx.g("Stats").npc_ninja(a, randi_range(80, 100))
		var ae := Enemy.new()
		ae.setup(a)
		if turned:
			ae.set_meta("coup", c)
		else:
			ae.team = "player"
			ae.set_meta("coup_sadik", true)
			ae.set_meta("teammate", true)
		Game.get_tree().current_scene.add_child(ae)
		var aq: Vector3 = Missions.open_ground(at + Vector3(cos(i * 2.1 + 0.4) * 7.0, 0, sin(i * 2.1 + 0.4) * 7.0), 15.0)
		ae.global_position = aq + Vector3.UP * 7.0   # çatıdan iner (Shunshin): düşüp yere konar
		ae.home = aq
		ae.state = "leap"
		ae.velocity = Vector3(0, -2.0, 0)
		if ae.nameplate and not turned:
			ae.nameplate.modulate = Color(0.55, 0.85, 1.0)
		if turned:
			nodes.append(ae)
	if not player_kage_of(vid):
		_live_halk(vid, c, nodes, at)
		return
	live = {"vid": vid, "clan": c, "nodes": nodes, "t": 0.0}
	Hud.banner("DARBE!", "%s klanı Kage binasını kuşattı. Makamını savun!" % cn(c), Color(0.95, 0.2, 0.2))
	if turned:
		Hud.msg("ANBU'nun bir kısmı darbecilere katıldı! Gölge birimin sana ihanet etti.", Color(1, 0.5, 0.4))
	else:
		Hud.msg("ANBU çatılardan indi: \"Kage-sama, yanınızdayız!\"", Color(0.6, 0.85, 1.0))
	Game.profile["waypoint"] = [at.x, at.y, at.z, "Kage binası"]
	Game.profile["track"] = "waypoint"
	Sfx.play("roar", null, 0.6, 0.5)


## Darbe gecesi köydesin ama Kage değilsin: katıldıysan klanının yanında, katılmadıysan Kage'nin yanında ya da uzakta
static func _live_halk(vid: String, c: String, nodes: Array, at: Vector3) -> void:
	var kat: bool = bool(rec(vid, c).get("joined", false))
	var sadik: Array = Game.get_tree().get_nodes_in_group("fighters").filter(func(e): return e.has_meta("coup_sadik"))
	# Kage kendi binasını savunur; düşerse makam darbecilerindir
	var kage: Enemy = Orgs.kage_fighter(vid)
	kage.set_meta("respawn", false)
	for m in ["village_guard", "faction", "kage_of"]:   # halefi darbenin sonucu belirler, ayrı ölüm yolu işlemez
		if kage.has_meta(m):
			kage.remove_meta(m)
	kage.set_meta("elite_boss", "S")
	kage.display_name = Kage.kage_name(vid)
	kage.global_position = Missions.open_ground(at, 15.0)
	kage.home = kage.global_position
	sadik.append(kage)
	for e in sadik:
		e.team = "enemy" if kat else "player"
		if kat:
			e.remove_meta("teammate")
		else:
			e.set_meta("teammate", true)
	if kat:
		for e in nodes:
			e.team = "player"
			e.set_meta("teammate", true)
	var karsi: Array = sadik if kat else nodes
	live = {"vid": vid, "clan": c, "nodes": karsi, "hepsi": nodes + sadik, "kage": kage, "t": 0.0, "halk": true, "kat": kat}
	Hud.banner("DARBE!", LazyFx.g("Lang").t("%s klanı Kage binasını bastı. Yerin klanının yanı." if kat else "%s klanı Kage binasını bastı. Kage'yi savunabilir ya da uzak durabilirsin.") % cn(c), Color(0.95, 0.2, 0.2))
	Game.profile["waypoint"] = [at.x, at.y, at.z, "Kage binası"]
	Game.profile["track"] = "waypoint"
	Sfx.play("roar", null, 0.6, 0.5)


## Canlı darbe sonuna kadar oynanmadıysa: iki tarafın gücü, sahada ayakta kalanların payıyla (düşen ve yaralanan sayılır).
## Oyuncu Kage ise ve düştüyse kendi gücü artık sayılmaz; kalan sadık klanlar ve ninjalar makamı tutabiliyor mu
static func _yarim(vid: String, c: String) -> bool:
	var s := sides(vid, c)
	var pay := func(l: Array) -> float:
		var t := 0.0
		var k := 0.0
		for e in l:
			if not is_instance_valid(e):
				t += 1.0
				continue
			t += 1.0
			if not Combat.out(e):
				k += clampf(e.hp / maxf(1.0, e.max_hp), 0.0, 1.0)
		return k / t if t > 0.0 else 1.0
	var kat: bool = live.get("kat", false)
	var hepsi: Array = live.get("hepsi", live["nodes"])
	var karsi: Array = live["nodes"]
	var oteki: Array = hepsi.filter(func(e): return not e in karsi)
	var cp: float = float(s[0]) * float(pay.call(oteki if kat else karsi))
	var kp: float = float(s[1])
	if live.get("halk", false):
		kp *= float(pay.call(karsi if kat else oteki))
	elif player_kage_of(vid):
		kp -= float(Game.profile.get("level", 1)) * 1.5
	return cp >= kp * 0.9


static func _halk_bitir(vid: String, c: String, darbe: int) -> void:
	for e in live["hepsi"]:
		if is_instance_valid(e) and not e.is_dead():
			e.queue_free()
	live = {}
	var w = Game.profile.get("waypoint")
	if w is Array and w.size() > 3 and String(w[3]) == "Kage binası":
		Game.profile.erase("waypoint")
	if darbe > 0:
		_succeed(vid, c)
	elif darbe < 0:
		_fail(vid, c)
	else:
		_abstract(vid, c)


static func _live_tick(dt: float) -> void:
	live["t"] = float(live["t"]) + dt
	var alive_n := 0
	for e in live["nodes"]:
		if not Combat.out(e):
			alive_n += 1
	var vid := String(live["vid"])
	var c := String(live["clan"])
	if live.get("halk", false):
		live["yakin"] = live.get("yakin", false) or Game.player.global_position.distance_to(LazyFx.g("VillageFall").flag_pos(vid)) < 60.0
		if Combat.out(live["kage"]):
			var kw := _kage_person(vid)
			_halk_bitir(vid, c, 1)
			if not kw.is_empty() and WorldPeople.alive(kw):
				WorldPeople._die(kw, "%s klanının darbesinde öldürüldü" % cn(c), true)
			return
		if alive_n == 0:
			var kat: bool = live["kat"]
			var yakin: bool = live["yakin"]
			_halk_bitir(vid, c, 1 if kat else -1)
			if yakin and not kat:
				Missions._rep(vid, 40)
				LazyFx.g("Journal").add("%s klanının darbesine karşı Kage'nin yanında dövüştüm." % cn(c), "milestone")
		elif float(live["t"]) > 240.0 or Game.player.is_dead():
			_halk_bitir(vid, c, 1 if _yarim(vid, c) else -1)   # sen yokken / düşünce: sahada kalanların gücü belirler
		return
	if alive_n == 0:
		live = {}
		_fail(vid, c)
		Hud.banner("DARBE BASTIRILDI", "%s klanının darbecileri düştü. Makamın senin." % cn(c), Color(1.0, 0.85, 0.45))
		LazyFx.g("Journal").add("%s klanının darbesini bizzat bastırdım." % cn(c), "milestone")
		return
	if float(live["t"]) > LIVE_MAX or Game.player.is_dead():
		var aldi := _yarim(vid, c)
		for e in live["nodes"]:
			if is_instance_valid(e) and not e.is_dead():
				e.queue_free()
		live = {}
		if aldi:
			_succeed(vid, c)
		else:
			_fail(vid, c)
			Hud.banner("DARBE BASTIRILDI", LazyFx.g("Lang").t("Sadık ninjalar %s klanının kalan darbecilerini durdurdu.") % cn(c), Color(0.75, 0.85, 0.95))


# ------------------------------------------------------------------ Kage masası (oyuncu Kage): iç işleri
static func gift(vid: String, c: String) -> String:
	var k = Kage.st()
	if int(k["funds"]) < GIFT:
		return "Hazinede yeterli para yok."
	k["funds"] = int(k["funds"]) - GIFT
	change(vid, c, 12, LazyFx.g("Lang").t("Hazineden ödenek"))
	return LazyFx.g("Lang").t("%s klanına ödenek verildi (+12 bağlılık).") % cn(c)


static func toggle_seat(vid: String, c: String) -> String:
	var r := rec(vid, c)
	if r.get("seat", false):
		r["seat"] = false
		change(vid, c, -15, LazyFx.g("Lang").t("Konseyden çıkarıldı"))
		return "%s klanı konseyden çıkarıldı (−15 bağlılık)." % cn(c)
	var seats := clans_of(vid).filter(func(x): return bool(rec(vid, x).get("seat", false))).size()
	if seats >= LazyFx.g("ClanCouncil").SEATS:
		return "Konseyde boş koltuk yok (en çok altı klan)."
	r["seat"] = true
	change(vid, c, 15, LazyFx.g("Lang").t("Konseye alındı"))
	for c2 in clans_of(vid):
		if c2 != c:
			change(vid, c2, -4, LazyFx.g("Lang").t("Koltuk %s klanına verildi") % cn(c))
	return "%s klanı konseye alındı (+15; diğer klanlar −4)." % cn(c)


static func toggle_watch(vid: String, c: String) -> String:
	var r := rec(vid, c)
	r["watch"] = not r.get("watch", false)
	if r["watch"]:
		change(vid, c, -10, LazyFx.g("Lang").t("ANBU gözetimi"))
		if int(r.get("plot", 0)) == 1:
			_tell_kage(vid, c)
		return "%s klanı ANBU gözetimine alındı (−10 bağlılık; darbe hazırlığı olursa önceden öğrenirsin)." % cn(c)
	return "%s klanı üzerindeki gözetim kaldırıldı." % cn(c)


## Kage masası olay kartı: darbe hazırlığı
static func resolve(ev: Dictionary, choice: String) -> String:
	var vid := String(ev["village"])
	var c := String(ev["clan"])
	var r := rec(vid, c)
	match choice:
		"uzlas":
			var k = Kage.st()
			if int(k["funds"]) < PACIFY:
				return "Hazinede yeterli para yok."
			k["funds"] = int(k["funds"]) - PACIFY
			r["plot"] = 0
			r["rel"] = maxi(int(r["rel"]) + 45, CALM + 5)
			return "%s klanıyla uzlaşıldı: istekleri karşılandı, plan dağıldı." % cn(c)
		"baskin":
			_purge(vid, c, 0.5, "darbe hazırlığı yüzünden düzenlenen önleyici baskında öldürüldü")
			for c2 in clans_of(vid):
				if c2 != c:
					change(vid, c2, -10, LazyFx.g("Lang").t("%s klanına önleyici baskın") % cn(c))
			Missions._rep(vid, -10)
			return "Önleyici baskın: %s klanının darbecileri ezildi. Diğer klanlar tedirgin (−10)." % cn(c)
		_:
			return "Darbe gününü bekliyorsun. Köydeysen Kage binasında karşılayacaksın."


# ------------------------------------------------------------------ makamda konuşmalar (menü yok; oyun içinde insanlarla)
static func loyalty_word(rel: int) -> String:
	var L = LazyFx.g("Lang")
	if rel >= 40:
		return L.t("sadık")
	if rel >= 10:
		return L.t("memnun")
	if rel >= -20:
		return L.t("kırgın")
	if rel >= -59:
		return L.t("öfkeli")
	return L.t("darbe fısıltıları var")


## Kıdemli Danışman: köyün klanlarını sözle anlatır (nüfus, ninja, gönül durumu, bekleyen sözcüler)
static func advisor_report(vid: String) -> void:
	_advisor_report2(vid)


static func _advisor_report2(vid: String) -> void:
	var L = LazyFx.g("Lang")
	var CF = LazyFx.g("ClanFolk")
	var cs: Array = clans_of(vid)
	var lines := []
	var tot := 0
	for c in cs:
		tot += pop(vid, c)
	lines.append(L.t("Köyümüzde %d klan, toplam %d klan üyesi yaşıyor.") % [cs.size(), tot])
	for c in cs.slice(0, 5):
		lines.append(L.t("%s: %d kişi, %d ninja — %s.") % [cn(c), pop(vid, c), CF.ninjas(vid, c).size() + members(vid, c).size(), loyalty_word(int(rec(vid, c)["rel"]))])
	var angry := cs.filter(func(c): return int(rec(vid, c)["rel"]) < -20)
	if not angry.is_empty():
		lines.append(L.t("Öfkeli klanlar: %s. Onlara kulak verin.") % ", ".join(PackedStringArray(angry.map(func(c): return cn(c)))))
	var seats := cs.filter(func(c): return bool(rec(vid, c).get("seat", false)))
	lines.append((L.t("Konseyde oturan klanlar: %s.") % ", ".join(PackedStringArray(seats.map(func(c): return cn(c))))) if not seats.is_empty() else L.t("Konseyde henüz klan temsilcisi yok; klan başlarını mahallelerinde ziyaret edip davet edebilirsiniz."))
	var w: int = LazyFx.g("ClanIssues").waiting(vid).size()
	if w > 0:
		lines.append(L.t("Makamın önünde %d klan sözcüsü sizi bekliyor.") % w)
	var VR = LazyFx.g("VillageRise")
	if vid in VR.minors():
		lines.append(VR.status_line(vid))
		if not VR.waiting(vid).is_empty():
			lines.append(L.t("Kapıda %d göçmen aile grubu bekliyor.") % VR.waiting(vid).size())
	Hud.dialog(L.t("Kıdemli Danışman"), "
".join(PackedStringArray(lines)), LazyFx.g("BeastTransfer").kage_options(vid) + LazyFx.g("VillageRise").options(vid) + LazyFx.g("KageOrders").clan_options(vid) + [{"label": L.t("Şapkayı devretmek istiyorum"), "cb": func(): devret_menu(vid)}])


## ANBU komutanı: gözetim emirleri + bilinen darbe hazırlığına karşı karar
static func anbu_talk(vid: String) -> void:
	var L = LazyFx.g("Lang")
	var cs: Array = clans_of(vid)
	var watched := cs.filter(func(c): return bool(rec(vid, c).get("watch", false)))
	var plots := watched.filter(func(c): return int(rec(vid, c).get("plot", 0)) == 1)
	var txt: String = L.t("Emredin, Kage-sama.")
	if not watched.is_empty():
		txt += " " + L.t("Gözetimimizdeki klanlar: %s.") % ", ".join(PackedStringArray(watched.map(func(c): return cn(c))))
	for c in plots:
		txt += "
" + L.t("%s klanı gizlice toplanıyor: %d kişi, toplam Güç %d. Darbe yakın.") % [cn(c), pop(vid, c), int(power(vid, c))]
	var opts := []
	for c in plots:
		var cc: String = c
		var ev := {"village": vid, "clan": cc}
		opts.append({"label": L.t("%s ile uzlaş (−30.000)") % cn(cc), "cb": func(): Hud.dialog(L.t("ANBU Komutanı"), resolve(ev, "uzlas"), [])})
		opts.append({"label": L.t("%s klanına önleyici baskın") % cn(cc), "cb": func(): Hud.dialog(L.t("ANBU Komutanı"), resolve(ev, "baskin"), [])})
	opts.append_array(LazyFx.g("KageGuard").options())   # korumaları bırak / geri çağır
	opts.append_array(LazyFx.g("KageOrders").war_options(vid))   # savaş ilanı (gerekçesizi de: bedelli) ANBU komutanından
	opts.append({"label": L.t("Gizli operasyon düzenle (casusluk, sabotaj, suikast)"), "cb": func(): LazyFx.g("KageOrders").ops_menu(vid)})
	opts.append({"label": L.t("Akatsuki'nin izini sürdür (ANBU takımı ya da jōnin)"), "cb": func(): LazyFx.g("KageOrders").aka_menu(vid)})
	opts.append({"label": L.t("Bir klanı gözetime al"), "cb": func(): _anbu_pick(vid, false)})
	if not watched.is_empty():
		opts.append({"label": L.t("Gözetimi kaldır"), "cb": func(): _anbu_pick(vid, true)})
	Hud.dialog(L.t("ANBU Komutanı"), txt, opts)


static func _anbu_pick(vid: String, lift: bool) -> void:
	var L = LazyFx.g("Lang")
	var opts := []
	for c in clans_of(vid):
		if bool(rec(vid, c).get("watch", false)) != lift:
			continue
		var cc: String = c
		opts.append({"label": cn(cc), "cb": func(): Hud.dialog(L.t("ANBU Komutanı"), toggle_watch(vid, cc), [])})
	Hud.dialog(L.t("ANBU Komutanı"), L.t("Hangi klan?") , opts)


## Klan başıyla mahallesinde görüşme (ClanResident.talk ekler): ödenek, konsey daveti, klanın hali
static func head_options(r: Node) -> Array:
	if not r.has_meta("clan_folk"):
		return []
	var cf: Array = r.get_meta("clan_folk")
	var vid := String(cf[0])
	var c := String(cf[1])
	var p: Dictionary = LazyFx.g("ClanFolk").rec(vid, c).get("m", {}).get(String(cf[2]), {})
	if p.is_empty() or not p.get("hd", false) or not player_kage_of(vid):
		return []
	var L = LazyFx.g("Lang")
	var who := String(r.display)
	var rr := rec(vid, c)
	var out := []
	out.append({"label": L.t("Klanın hali nasıl?"), "cb": func():
		var t: String = L.t("Klanımız %d kişi; %d ninjamız var. Size karşı gönlümüz: %s.") % [pop(vid, c), LazyFx.g("ClanFolk").ninjas(vid, c).size(), loyalty_word(int(rr["rel"]))]
		var iss: Array = LazyFx.g("ClanIssues").issues(vid, c)
		if not iss.is_empty():
			t += " " + L.t("Derdimizi makamınızda anlattık: %s.") % LazyFx.g("ClanIssues").title(vid, c, iss[0])
		Hud.dialog(who, t, [])})
	out.append({"label": L.t("Klanına ödenek ver (−8.000)"), "cb": func(): Hud.dialog(who, gift(vid, c), [])})
	out.append({"label": L.t("Klanından bir isteğim var"), "cb": func(): istek_menu(vid, c, who)})
	out.append({"label": L.t("Konseyden çıkar") if rr.get("seat", false) else L.t("Konseye davet et"), "cb": func(): Hud.dialog(who, toggle_seat(vid, c), [])})
	return out


# ------------------------------------------------------------------ Kage'nin klanlardan isteği (klan başı oyuncuysa aynı istekler ona gelir)
const ISTEK_ARA := Aging.YEAR / 4.0   # klan başına mevsimde bir istek


static func istek_pay(vid: String, c: String) -> int:
	return clampi(2000 + LazyFx.g("ClanFolk").ninjas(vid, c).size() * 40, 2000, 8000) / 100 * 100


static func istek_menu(vid: String, c: String, who: String) -> void:
	var L = LazyFx.g("Lang")
	var r := rec(vid, c)
	if Aging.clock() < float(r.get("istek_t", -1.0)):
		Hud.dialog(who, L.t("Bu mevsim klanımdan bir şey istediniz zaten, Kage-sama. Bizim de bir belimiz var."), [])
		return
	var opts := []
	var n := istek_pay(vid, c)
	opts.append({"label": L.t("Hazineye katkı (%d Ryō)") % n, "cb": func(): Hud.dialog(who, istek(vid, c, "vergi"), [])})
	opts.append({"label": L.t("En iyi ninjalarından biri takımlarıma katılsın"), "cb": func(): Hud.dialog(who, istek(vid, c, "asker"), [])})
	var foe: String = LazyFx.g("ClanLead")._foe(vid, c)
	if foe != "":
		opts.append({"label": L.t("%s klanıyla barışın (ziyafet hazineden, −3.000)") % cn(foe), "cb": func(): Hud.dialog(who, istek(vid, c, "baris"), [])})
	opts.append({"label": L.t("Vazgeç"), "cb": func(): pass})
	Hud.dialog(who, L.t("Dinliyorum, Kage-sama. Klanım köyün parçası; ama her isteğin bir ağırlığı vardır."), opts)


static func istek(vid: String, c: String, k: String) -> String:
	var L = LazyFx.g("Lang")
	var r := rec(vid, c)
	var rel := int(r["rel"])
	var st: Dictionary = Kage.st()
	match k:
		"vergi":
			r["istek_t"] = Aging.clock() + ISTEK_ARA
			if rel < 0:
				change(vid, c, -4, L.t("Kırgınken katkı istendi"))
				return L.t("Kapımızı yalnız para gerekince mi çalıyorsunuz? Hayır, Kage-sama.")
			var n := istek_pay(vid, c)
			st["funds"] = int(st["funds"]) + n
			change(vid, c, -6, L.t("Hazineye katkı istendi"))
			Kage.add_log(L.t("%s klanı hazineye %d Ryō katkı verdi.") % [cn(c), n])
			return L.t("%d Ryō akşama hazinede olur. Karşılığını köyün bize bakışında görmek isteriz.") % n
		"asker":
			if rel < 10:
				r["istek_t"] = Aging.clock() + ISTEK_ARA
				change(vid, c, -2, L.t("Kırgınken ninja istendi"))
				return L.t("Ninjalarımı, bana sırtını dönen bir Kage'nin emrine vermem.")
			var CF = LazyFx.g("ClanFolk")
			var used: Array = Kage._used_members() + LazyFx.g("KageGuard").D().get("ids", [])
			var ms: Array = CF.members(vid, c).filter(func(p): return int(p["r"]) >= 2 and not p.get("hd", false) and not p.get("d", false) and not ("%s|%s" % [c, p["id"]]) in used)
			ms.sort_custom(func(a, b): return CF.level_of(a) > CF.level_of(b))
			var sq: Array = (st["squads"] as Array).filter(func(s): return String(s["status"]) == "hazır" and (s["members"] as Array).size() < 5)
			sq.sort_custom(func(a, b): return int(a["power"]) < int(b["power"]))
			if ms.is_empty() or sq.is_empty():
				return L.t("Boşta verebileceğim biri yok, Kage-sama.") if ms.is_empty() else L.t("Takımlarınızın hepsi görevde ya da dolu. Dönsünler, yine konuşalım.")
			r["istek_t"] = Aging.clock() + ISTEK_ARA
			var mm: Dictionary = Kage.uye(c, ms[0])
			(sq[0]["members"] as Array).append(mm)
			sq[0]["power"] = Kage._sum_pow(sq[0])
			change(vid, c, -3, L.t("Takımlara ninja istendi"))
			Kage.add_log(L.t("%s klanından %s (%s), %s kadrosuna katıldı.") % [cn(c), mm["name"], mm["rank"], Kage.tad(sq[0])])
			return L.t("%s bugünden itibaren %s ile çıkacak. Onu sağ getirin.") % [mm["name"], Kage.tad(sq[0])]
		"baris":
			var foe: String = LazyFx.g("ClanLead")._foe(vid, c)
			if foe == "":
				return L.t("Köyde kimseyle kavgamız kalmadı, Kage-sama.")
			if int(st["funds"]) < 3000:
				return L.t("Hazinede yeterli para yok.")
			st["funds"] = int(st["funds"]) - 3000
			r["istek_t"] = Aging.clock() + ISTEK_ARA
			tie_add(vid, c, foe, 30)
			change(vid, c, 3, L.t("%s klanıyla barış ziyafeti") % cn(foe))
			change(vid, foe, 3, L.t("%s klanıyla barış ziyafeti") % cn(c))
			LazyFx.g("ClanScene").add(vid, c, "toren", "baris")
			Kage.add_log(L.t("%s ile %s klanları Kage'nin sofrasında barıştı.") % [cn(c), cn(foe)])
			return L.t("%s klanıyla aynı sofraya otururuz. Siz isterseniz ilk kâseyi ben uzatırım.") % cn(foe)
	return ""
