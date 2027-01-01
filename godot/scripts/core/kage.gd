extends Node
## Kage sistemi (autoload "Kage"):
##  Kage adaylığı ve seçimi (konsey oyları + daimyō desteği + rakip aday + köy savunma denemesi + yemin töreni),
##  Kage olarak köy yönetimi (ninja takımlarına görev dağıtma, bütçe, akademi/hastane/savunma/pazar/istihbarat yatırımları —
##  köyde görünür değişiklikler), diplomasi (diğer köylerle ilişki/ittifak/gerilim), köy olayları, Beş Kage Zirvesi.

signal relations_changed()
signal became_kage()

const GREAT := ["konoha", "suna", "kiri", "kumo", "iwa"]
const DAY_LEN := 240.0          # Kage masasında 1 gün (gerçek saniye)
const RANK_POWER := {"D": 25, "C": 50, "B": 90, "A": 140, "S": 210}
const RANK_PAY := {"D": 4000, "C": 12000, "B": 30000, "A": 70000, "S": 160000}
## Hazineye giren pay (2026-11-30 kullanıcı: "görevden dönen takımlar aşırı para getiriyor, günlük kazanç aşırı fazla"):
## kanonda müşterinin ödediği ücretin çoğu görevi yapan ninjaya gider; köy payı %30
const VILLAGE_CUT := 0.3
## Takım başına günlük maaş (eskiden 600) ve yatırımların bakımı (KageInvest.upkeep): hazine artık kendiliğinden dolmaz
const SQUAD_WAGE := 1500
const IDLE_WAGE := 600
const UPGRADES := {
	"akademi": ["Akademi", "Her seviye yeni bir genin takımı ve daha güçlü mezunlar.", "book"],
	"hastane": ["Hastane", "Yaralı takımlar daha hızlı iyileşir, görevlerde ölüm riski azalır.", "heart"],
	"savunma": ["Savunma", "Gözcü kuleleri: baskında kapıya daha çok muhafız yetişir, istilada kayıp azalır.", "rock"],
	"pazar": ["Pazar ve Ticaret", "Günlük gelir artar; dükkânlar sana her seviyede yüzde 5 daha ucuza satar.", "coin"],
	"istihbarat": ["İstihbarat", "Takımların başarı şansı artar; Bingo Kitabı'ndaki yeni kaçakların saklandığı bölge haritada daralır.", "eye"],
}
const SQUAD_NAMES := ["Takım Hayabusa", "Takım Kagerō", "Takım Tsubaki", "Takım Raijin", "Takım Kurenai-ha", "Takım Iwatsuki", "Takım Mizuchi", "Takım Shirasagi"]
const MEMBER_NAMES := ["Arata", "Benika", "Chōji-ro", "Daigo", "Emi", "Fuyuki", "Genma-ro", "Hikari", "Isamu", "Jun", "Kaede", "Ryūsei", "Mai", "Nobu", "Otoha", "Riku", "Sakon", "Tamaki", "Ukyō", "Yae"]
const CLIENTS_KOY := ["Tüccar Loncası", "Köy Çiftçileri", "Liman Kaptanı", "Kaplıca Kasabası Muhtarı", "Sınır Köyü Muhtarı"]   # D ve C işi: saray / elçi kedi aratmaz
const CLIENTS := ["Daimyō Sarayı", "Tüccar Loncası", "Ateş Tapınağı Rahipleri", "Köy Çiftçileri", "Liman Kaptanı", "Demir Ülkesi Elçisi", "Kaplıca Kasabası Muhtarı", "Sınır Köyü Muhtarı"]
const JOBS := {"D": ["Kayıp kedi", "Tarla işi", "Tapınak temizliği", "Nehir temizliği", "Çocuk bakıcılığı", "Alışveriş taşıma"],
	"C": ["Kervan eskortu", "Haydut temizliği", "Köprü inşaatı koruması", "Yaban hayvanı avı", "Tüccar koruması"],
	"B": ["Casus avı", "Sınır devriyesi", "Kaçakçı baskını"], "A": ["Daimyō muhafızlığı", "Kaçak jōnin takibi", "Gizli belge teslimi"], "S": ["Akatsuki istihbaratı", "Savaş önleme müzakeresi", "Kuyruklu canavar takibi"]}
const KAGE_NAMES := {"konoha": "Hokage Hōjō Akitsugu", "suna": "Kazekage Sabaku-ha Raiden", "kiri": "Mizukage Kirisame Utsuho", "kumo": "Raikage Ikazuchi Gōki", "iwa": "Tsuchikage Iwanaga Dosan"}

var _decor: Node3D
var _decor_sig := ""
var _decor_t := 0.0
var _reign_t := 900.0
const REIGN_CHECK := 1500.0    # gerçek sn: her ~25 dk'da bir Kage değişimi zarı
const REIGN_REASONS := ["yaşlandı ve şapkasını bıraktı", "bir savaşta şehit düştü", "konsey tarafından görevden alındı", "bir suikaste kurban gitti", "ağır bir hastalığa yenik düştü"]


## ---------------------------------------------------------------- dinamik Kage (her oyunda farklı)
## Kage'ler zamanla değişir: emeklilik, savaş, suikast... Halef o köyün Elit Jōnin dostlarından biri olabilir
## (Friends: rank 3) ya da köyün klanlarından rastgele bir ninja. Yeni Kage'nin sana bakışı köyler arası ilişkiyi etkiler.
func reign(vid: String) -> Dictionary:
	if Game.profile.is_empty():
		return {}
	return p().get("reigns", {}).get(vid, {})


## Oyuncu Kage iken köyün ona seslenen sözcüsü (hayalet "Hokage" penceresi çıkmasın, 2026-12-25); değilken Kage'nin kendisi
func sozcu() -> String:
	return Lang.t("Köy Danışmanı") if is_kage() else String(Progress.home_info()["kage"])


func kage_name(vid: String) -> String:
	if is_kage() and vid == Progress.home():
		return "%s %s" % [Progress.kage_title(vid), String(p().get("name", ""))]
	var r = reign(vid)
	if not r.is_empty() and LazyFx.g("RogueBonds").generic_name(String(r.get("name", ""))):
		# eski kayıt: unvanla Kage olmuş ("Av-Ninjası") -> gerçek ad (dost kaydı da)
		var nn = "%s %s" % [String(Missions.BB_FAMILY.pick_random()), ClanWorld.GIVEN_M.pick_random()]
		r["name"] = nn
		var fid = String(r.get("friend", ""))
		if fid != "" and LazyFx.g("Friends").all().has(fid):
			LazyFx.g("Friends").all()[fid]["name"] = nn
	if not r.is_empty():
		return "%s %s" % [Progress.kage_title(vid), String(r["name"])]
	return KAGE_NAMES.get(vid, Progress.kage_title(vid))


## KageAttire.look için kişilik (saç/cinsiyet/ten); yoksa boş -> sabit kişilik
func kage_persona(vid: String) -> Dictionary:
	var r = reign(vid)
	if r.is_empty():
		return {}
	var out = {}
	for k in r.get("persona", {}):
		var v = r["persona"][k]
		out[k] = Color(float(v[0]), float(v[1]), float(v[2])) if v is Array else v
	return out


## ---------------------------------------------------------------- köy baskınları (savaşlar kâğıt üstünde kalmasın)
## Arası savaş seviyesinde (ilişki ≤ -40) olan bir köy, sen köyündeyken kapıya baskın düzenler (gergin köyler daha nadir).
## Baskıncılar + komutan kapıdan girer; köyün ninjaları seninle savunur. Püskürtürsen itibar ve ödül; ilişki daha da gerilir.
var _raid_t := 600.0
var raid := {}    # {"from", "nodes": [Enemy], "allies": [Enemy], "t"}


func _raid_tick(dt: float) -> void:
	if not raid.is_empty():
		_raid_watch(dt)
		return
	_raid_t -= dt
	if _raid_t > 0.0:
		return
	_raid_t = randf_range(600.0, 1100.0)
	if Orgs.is_rogue() or Missions.quiet():
		return
	var home = Progress.home()
	var v = Game.village(home)
	if v.is_empty() or Game.to_map(Game.player.global_position).distance_to(Vector2(v["x"], v["y"])) > float(v["r"]) * 1.1:
		return
	# antlaşmalı (ateşkes / saldırmazlık) ya da müttefik köy baskın göndermez (2026-11-30 kullanıcı: "non-aggression
	# ülkelerden raid gelmesin")
	var calm = func(x): return LazyFx.g("WorldRelations").treaty(home, x) != "" or LazyFx.g("WorldRelations").pact(home, x) == "ittifak"
	var foes = GREAT.filter(func(x): return x != home and relation(x) <= -40 and not calm.call(x))
	var tense = GREAT.filter(func(x): return x != home and relation(x) < 0 and relation(x) > -40 and not calm.call(x))
	var from = ""
	if not foes.is_empty() and randf() < 0.6:
		from = String(foes.pick_random())
	elif not tense.is_empty() and randf() < 0.15:
		from = String(tense.pick_random())
	if from != "":
		start_raid(from)


func _ninja_of(vid: String, i: int, lv: int, team: String, look_ov := {}) -> Enemy:
	var kind = vid if vid in ["kumo", "kiri", "iwa", "suna"] else "rogue"
	var a = Enemy.archetype(kind, i)
	a["respawn"] = false
	if kind == "rogue":
		# "kaçak" kalıbı herhangi bir köyün klanını verebiliyordu (2026-12-02 kullanıcı: "Kusa'da baskında Konoha klanları geliyor"):
		# köy ninjası yalnız köyünün kendi klanından olur, yoksa klansız sıradan ninja
		var vcl: Array = Data.clans.keys().filter(func(c): return c != "none" and vid in Data.clans[c].get("villages", []) and not WorldPeople.clan_extinct(String(c), vid))
		if not vcl.is_empty() and randf() < 0.3:
			a["clan_force"] = String(vcl.pick_random())
		else:
			a["no_clan"] = true
	LazyFx.g("Stats").npc_ninja(a, lv)
	a["xp"] = 40 + lv * 8 if team == "enemy" else 0
	a["ryo"] = 10 + lv if team == "enemy" else 0   # ceset parası (2026-12-03: 20 + 3*sv çok kolay para)
	if String(a["element"]) == "":
		a["element"] = ["katon", "suiton", "fuuton", "doton", "raiton"].pick_random()   # 5 doğa eşit
	var auto = Enemy.auto_jutsu(kind, String(a["element"]), lv)
	if not auto.is_empty():
		a["jutsu"] = auto
	var L: Dictionary = a["look"]
	L["village"] = vid
	L["band_style"] = "head"
	if vid == Progress.home():
		var hi = Progress.home_info()
		L["band"] = hi["band"]
	LazyFx.g("Outfits").village_set(L, vid)
	a["name"] = "%s %s" % [String(Game.village(vid).get("name", vid)).trim_suffix("gakure"), "Akıncısı" if team == "enemy" else "Muhafızı"]
	if not look_ov.is_empty():
		a["look"] = look_ov.duplicate(true)   # savaşa katılan köy ninjası: kendi görünüşüyle
	var e = Enemy.new()
	e.setup(a)
	e.team = team
	if team == "player":
		e.set_meta("teammate", true)
		e.set_meta("respawn", false)
	return e


## Dünyadaki gerçek kişi savaş alanına: kendi Güç'ü, klanı, gözü, jutsuları; ölürse dünyada da ölür
func _real_ninja(wp: Dictionary, team: String) -> Enemy:
	var a = WorldPeople.arch_of(wp, "jonin" if int(wp["rank"]) >= 2 else "chunin")
	var lv = int(wp["level"])
	a["xp"] = 40 + lv * 8 if team == "enemy" else 0
	a["ryo"] = 10 + lv if team == "enemy" else 0   # ceset parası (2026-12-03: 20 + 3*sv çok kolay para)
	if team == "player" and String(wp["village"]) == Progress.home():
		a["look"]["band"] = Progress.home_info()["band"]
	var e = Enemy.new()
	e.setup(a)
	e.team = team
	if team == "player":
		e.set_meta("teammate", true)
		e.set_meta("respawn", false)
	return e


func start_raid(from: String) -> void:
	var home = Progress.home()
	var v = Game.village(home)
	var gates: Array = v.get("gates", [180.0])
	var c = Vector2(v["x"], v["y"])
	# oyuncuya en yakın kapı
	var pm = Game.to_map(Game.player.global_position)
	var best = float(gates[0])
	var bd = 1e12
	for g in gates:
		var gp = c + Vector2(sin(deg_to_rad(float(g))), cos(deg_to_rad(float(g)))) * float(v["r"]) * 0.9
		if gp.distance_to(pm) < bd:
			bd = gp.distance_to(pm)
			best = float(g)
	var gate = c + Vector2(sin(deg_to_rad(best)), cos(deg_to_rad(best))) * float(v["r"]) * 0.88
	var at = Missions.open_ground(Game.from_map(gate), 40.0)
	var lv = randi_range(20, 30)   # akın gücü köylerin kendi gücü (oyuncuya göre değil)
	raid = {"from": from, "nodes": [], "allies": [], "t": 0.0, "at": at}
	var n = randi_range(6, 10)
	# akıncılar ve savunanlar dünyanın gerçek ninjaları (en güçlüsü komutan); yetmezse adsız akıncı tamamlar
	var foes: Array = WorldDay.war_party(from, n + 1)
	var sayi := maxi(5, n - 1) + kule_muhafizi()   # gözcü kuleleri: kapıya daha çok muhafız yetişir
	var guards: Array = WorldDay.war_party(home, sayi, false)
	if not foes.is_empty():
		var sum = 0
		for wp in foes:
			sum += int(wp["level"])
			WorldPeople.log_event(wp, "%s baskınına katıldı" % String(v.get("name", home)))
		lv = int(sum / float(foes.size()))   # adsız akıncılar da bu takımın gücünde
	for i in n + 1:
		var e: Enemy
		if i == n and not foes.is_empty():
			e = _real_ninja(foes[0], "enemy")
			e.display_name = "Akın Komutanı %s" % String(foes[0]["name"])
		elif i < foes.size() - 1:
			e = _real_ninja(foes[i + 1], "enemy")
		else:
			e = _ninja_of(from, i, lv + (6 if i == n else randi_range(-3, 2)), "enemy")
			if i == n:
				e.display_name = "%s Akın Komutanı" % String(Game.village(from).get("name", from)).trim_suffix("gakure")
				e.max_hp *= 2.0
				e.hp = e.max_hp
		get_tree().current_scene.add_child(e)
		var q = Missions.open_ground(at + Vector3(randf_range(-18, 18), 0, randf_range(-18, 18)), 25.0)
		e.global_position = q
		e.home = q
		e.wander_to = Game.player.global_position
		raid["nodes"].append(e)
	for i in sayi:   # köyün muhafızları da gelir: akıncı sayısına yakın (10'a 1 savunma olmasın)
		var d: Enemy
		if i < guards.size():
			d = _real_ninja(guards[i], "player")
			WorldPeople.log_event(guards[i], "Köyü %s baskınına karşı savundu" % String(Game.village(from).get("name", from)))
		else:
			d = _ninja_of(home, i, lv + randi_range(-2, 3), "player")
		get_tree().current_scene.add_child(d)
		# kapının köy tarafında, akıncılara 15-30 m: oyuncu uzaktaysa da savunma kapıda başlar (eskiden oyuncu yönünde 700 m ötede boşta kalıyorlardı)
		var inward = (Game.from_map(c) - at)
		inward.y = 0
		inward = inward.normalized() if inward.length() > 1.0 else Vector3.FORWARD
		var q = Missions.open_ground(at + inward * randf_range(15.0, 30.0) + Vector3(randf_range(-10, 10), 0, randf_range(-10, 10)), 25.0)
		d.global_position = q
		d.home = q
		d.wander_to = at
		FX.smoke_puff(q + Vector3.UP, 0.8, 10)
		raid["allies"].append(d)
	p()["waypoint"] = [at.x, at.y, at.z, "Olay: Baskın"]
	p()["track"] = "waypoint"
	var fn = String(Game.village(from).get("name", from))
	Hud.banner("BASKIN!", "%s ninjaları köyün kapısına dayandı! Köyünü savun." % fn, Color(1, 0.3, 0.25))
	Sfx.play("roar", null, 0.7, 0.5)


## Baskın sırasında yakındaki köy ninjaları (Chūnin/Jōnin, devriye, nöbetçi, ninja klan sakinleri) izlemez: savaşa katılır.
## Köylü düğümü gizlenir, yerine aynı görünüşte savaşan bir müttefik çıkar; baskın bitince köylü geri gelir.
func _raid_rally() -> void:
	raid["rally_t"] = float(raid.get("rally_t", 0.0)) - get_process_delta_time()
	if float(raid["rally_t"]) > 0.0:
		return
	raid["rally_t"] = 1.0
	if not raid.has("rallied"):
		raid["rallied"] = []
	if (raid["rallied"] as Array).size() >= 12:
		return
	var at: Vector3 = raid["at"]
	var lv = int(p().get("level", 1))
	for vg in get_tree().get_nodes_in_group("talkers"):
		if (raid["rallied"] as Array).size() >= 12:
			break
		if not vg is Villager or not vg.visible or vg.get("interior") or not LazyFx.g("Friends").is_ninja(vg):
			continue
		var gp: Vector3 = vg.global_position
		if gp.distance_to(at) > 180.0 and (Game.player == null or gp.distance_to(Game.player.global_position) > 90.0):
			continue
		var lk = vg.get("look")
		var rw = WorldPeople.get_p(String(vg.get_meta("world_person", "")))
		var d: Enemy
		if not rw.is_empty() and WorldDay._free(rw):
			d = _real_ninja(rw, "player")   # sokaktaki gerçek ninja: kendi gücü ve jutsularıyla savaşa girer
			WorldPeople.log_event(rw, "Baskında köyü savundu")
		else:
			d = _ninja_of(Progress.home(), (raid["rallied"] as Array).size(), lv + randi_range(-3, 2), "player", lk if lk is Dictionary else {})
			d.display_name = String(vg.get("display")) if vg.get("display") else d.display_name
		vg.visible = false
		vg.process_mode = Node.PROCESS_MODE_DISABLED
		(raid["rallied"] as Array).append(vg)
		_rally_add(d, gp, raid, "raid", at)


## Köyünde dövüşürken köy ninjaları yardıma gelir (2026-11-27, kullanıcı: "ben savaşırken izliyorlar"): baskın dışında da,
## oyuncu kendi köyünde ve kaçak değilken 35 m içinde onu hedef almış yabancı düşman varsa 50 m içindeki köy ninjaları (en çok 6)
## baskındaki gibi müttefike döner; düşman 6 sn görünmezse sokaktaki hallerine dönerler. Köyün kendi insanı (suç sonrası),
## düello / antrenman rakibi ve sınav dövüşleri hariç.
var assist := {}
var _assist_cd := 0.0


## Takımdakileri gönder (2026-12-03 Discord: "katılmadığım halde takımdayım, takımdan çıkma seçeneği olmalı"):
## dostlar köyde bekler, genin takımı / öğrenciler bu görevde gelmez, yardıma gelen muhafızlar dağılır, kalan yardımcılar çekilir.
func dismiss_team() -> int:
	var n := 0
	if Exams.cur != "" or int(ChuninExam.stage) != 0:
		Hud.msg("Sınav sürerken takımını gönderemezsin.", Color(1, 0.7, 0.4))
		return 0
	var F = LazyFx.g("Friends")
	for id in F.party_ids():
		if F.set_party(id, false):
			n += 1
	var sq: Dictionary = Game.profile.get("squad", {})
	if not sq.is_empty():
		sq["follow"] = false
	var ps: Dictionary = Game.profile.get("pupils", {})
	if ps is Dictionary and not ps.is_empty():
		ps["follow"] = false
	_assist_cd = 60.0
	if not assist.is_empty():
		assist["calm"] = 99.0
	for f in get_tree().get_nodes_in_group("fighters"):
		if is_instance_valid(f) and f is Enemy and not f.is_dead() and f.get_meta("teammate", false) == true:
			if f.has_meta("escort") or f.has_meta("pain_path") or f.has_meta("kage_guard") or f.has_meta("on_talk"):
				continue   # görevin korunan kişisi, kendi tekniğin (Altı Yol), Kage muhafızın, hikâye yol arkadaşı gönderilmez
			FX.smoke_puff(f.global_position + Vector3.UP, 0.8, 10)
			f.queue_free()
			n += 1
	for vg in assist.get("rallied", []):
		if is_instance_valid(vg):
			vg.visible = true
			vg.process_mode = Node.PROCESS_MODE_INHERIT
	assist = {}
	Hud.msg("Takımındakiler gitti; tek başınasın." if n > 0 else "Yanında takım yok.", Color(0.7, 0.9, 1.0))
	return n
func _assist_tick(dt: float) -> void:
	if not raid.is_empty() or Game.player == null:
		return
	var pp: Vector3 = Game.player.global_position
	var home = Progress.home()
	var hv = Game.village(home)
	var inside = not hv.is_empty() and Vector2(pp.x, -pp.z).distance_to(Vector2(hv["x"], hv["y"])) < float(hv["r"]) * 1.05
	var threats: Array = []
	if inside and not Orgs.is_rogue() and int(ChuninExam.stage) == 0 and Exams.cur == "" and not (Interiors.inst and Interiors.inst.inside != ""):
		for e in get_tree().get_nodes_in_group("fighters"):
			if not e is Enemy or e.dead or e.team != "enemy" or e.target != Game.player:
				continue
			if String(e.get_meta("faction", "")) == home or Combat.friendly_bout(e) or e.global_position.distance_to(pp) > 35.0:
				continue
			# 2026-12-03 Discord ("rastgele muhafızlarla takımdayım, katılmadım"): hedefi hâlâ sen olan ama boşta duran / kaçan
			# düşman (ör. otlukta izini kaybetmiş) tehdit sayılıyordu; muhafızlar hiç dağılmayıp takım panelinde kalıyordu
			if String(e.get("state")) in ["idle", "flee"]:
				continue
			threats.append(e)
	# muhafızların yardımı en çok 90 sn: sonra dağılır, 60 sn yeniden gelmez (bitmeyen kovalamaca takımı kalıcı yapmasın)
	if not assist.is_empty():
		assist["age"] = float(assist.get("age", 0.0)) + dt
		if float(assist["age"]) > 90.0:
			threats.clear()
			assist["calm"] = 99.0
			_assist_cd = 60.0
	_assist_cd = maxf(0.0, _assist_cd - dt)
	if _assist_cd > 0.0 and assist.is_empty():
		return
	if threats.is_empty():
		if not assist.is_empty():
			assist["calm"] = float(assist.get("calm", 0.0)) + dt
			if float(assist["calm"]) > 6.0:
				for d in assist.get("allies", []):
					if is_instance_valid(d):
						FX.smoke_puff(d.global_position + Vector3.UP, 0.8, 10)
						d.queue_free()
				for vg in assist.get("rallied", []):
					if is_instance_valid(vg):
						vg.visible = true
						vg.process_mode = Node.PROCESS_MODE_INHERIT
				assist = {}
		return
	if assist.is_empty():
		assist = {"allies": [], "rallied": [], "t": 0.0, "calm": 0.0}
	assist["calm"] = 0.0
	assist["t"] = float(assist["t"]) - dt
	if float(assist["t"]) <= 0.0 and (assist["rallied"] as Array).size() < 6:
		assist["t"] = 0.8
		var lv = int(p().get("level", 1))
		for vg in get_tree().get_nodes_in_group("talkers"):
			if (assist["rallied"] as Array).size() >= 6:
				break
			if not vg is Villager or not vg.visible or vg.get("interior") or not LazyFx.g("Friends").is_ninja(vg) or vg.global_position.distance_to(pp) > 50.0:
				continue
			var lk = vg.get("look")
			var rw = WorldPeople.get_p(String(vg.get_meta("world_person", "")))
			var d: Enemy
			if not rw.is_empty() and WorldDay._free(rw):
				d = _real_ninja(rw, "player")
			else:
				d = _ninja_of(home, (assist["rallied"] as Array).size(), lv + randi_range(-3, 2), "player", lk if lk is Dictionary else {})
				d.display_name = String(vg.get("display")) if vg.get("display") else d.display_name
			vg.visible = false
			vg.process_mode = Node.PROCESS_MODE_DISABLED
			(assist["rallied"] as Array).append(vg)
			_rally_add(d, vg.global_position, assist, "assist")
	for d in assist["allies"]:
		if not is_instance_valid(d) or d.is_dead() or (d.target != null and is_instance_valid(d.target) and not d.target.is_dead()):
			continue
		var best: Node3D = null
		var bd = 1e9
		for e in threats:
			var dd = d.global_position.distance_to(e.global_position)
			if dd < bd:
				bd = dd; best = e
		if best != null:
			d.home = best.global_position
			d.target = best
			d.state = "chase"


## Yardıma gelen köylünün savaşçı modeli sahne dışında aşama aşama kurulur, sonra sahneye çıkar. Eskiden 6 kişi aynı karede
## tam kuruluyordu: köyde saldırı başlayınca tek karede 280-410 ms donma (2026-12-14 ölçüm; baskında 12 kişiye kadar)
## which: "assist" ya da "raid" (A o sözlük); wander: baskında müttefikin yürüyeceği yer
func _rally_add(d: Enemy, at: Vector3, A: Dictionary, which: String, wander = null) -> void:
	var m = await CharacterModel.staged_model(self, d.look)
	if not is_same(get(which), A) or not is_inside_tree():   # yardım / baskın bitti, sahne değişti: hiç çıkmaz
		if is_instance_valid(m):
			m.free()
		if is_instance_valid(d):
			d.free()
		return
	if is_instance_valid(m):
		d.model = m
	get_tree().current_scene.add_child(d)
	d.global_position = at
	d.home = at
	if wander is Vector3:
		d.wander_to = wander
	(A["allies"] as Array).append(d)
	if which == "assist":
		Combat.popup_text(d.global_position + Vector3.UP * 2.3, "Köyde saldırı! Yardıma geldim!", Color(0.6, 0.9, 1.0))


## Oyuncu baskında öldü: baskıncılar kazanır — köyü yağmalayıp çekilir (itibar ve kasa kaybı), olay biter
func lose_raid() -> void:
	if raid.is_empty():
		return
	var from = String(raid["from"])
	for e in (raid["nodes"] as Array) + (raid["allies"] as Array):
		if is_instance_valid(e) and not e.is_dead():
			FX.smoke_puff(e.global_position + Vector3.UP, 0.8, 10)
			e.queue_free()
	for vg in raid.get("rallied", []):
		if is_instance_valid(vg):
			vg.visible = true
			vg.process_mode = Node.PROCESS_MODE_INHERIT
	if p().has("waypoint") and String(p()["waypoint"][3]) == "Olay: Baskın":
		p().erase("waypoint")
		p()["track"] = ""
	Missions._rep(Progress.home(), -15)
	Hud.banner("BASKIN KAYBEDİLDİ", "%s baskıncıları köyü yağmalayıp çekildi." % Game.village(from).get("name", from), Color(0.9, 0.35, 0.3))
	LazyFx.g("Journal").add("Baskında yenildim; %s köyü yağmalayıp çekildi." % Game.village(from).get("name", from), "milestone")
	raid = {}


func _raid_watch(dt: float) -> void:
	if raid.is_empty():
		return
	raid["t"] = float(raid["t"]) + dt
	_raid_rally()
	# savaşı kalıcı bırakan akıncı (Izanami, teslim) artık akıncı sayılmaz; geçici ele geçirilen sayılır (kendine gelince sürer)
	var standing = (raid["nodes"] as Array).filter(func(e): return is_instance_valid(e) and not e.is_dead())
	var alive = standing.filter(func(e): return Combat.true_team(e) == "enemy")
	for e in alive:
		if e.target == null and Game.player and e.global_position.distance_to(Game.player.global_position) < 200.0:
			e.wander_to = Game.player.global_position
	# müttefikler boşta beklemez: hedefi yoksa en yakın akıncıya yürür ve ona saldırır
	if not alive.is_empty():
		for d in raid["allies"]:
			if not is_instance_valid(d) or d.is_dead() or (d.target != null and is_instance_valid(d.target) and not d.target.is_dead()):
				continue
			var best: Node3D = null
			var bd = 1e9
			for e in alive:
				if not Combat.hostile(d, e):
					continue   # o an bizden (ele geçirilmiş): başına yığılınmaz
				var dd = d.global_position.distance_to(e.global_position)
				if dd < bd:
					bd = dd
					best = e
			if best != null:
				d.home = best.global_position   # devriye/takip tasmasi savaş alanına taşınır (eve dönüp boşta kalmasın)
				if bd < 40.0:
					d.target = best
					d.state = "chase"
				else:
					d.wander_to = best.global_position
					d.state_t = 0.0
	if alive.is_empty() or float(raid["t"]) > 600.0:
		var won = alive.is_empty()
		var from = String(raid["from"])
		for e in standing + raid["allies"]:
			if is_instance_valid(e):
				FX.smoke_puff(e.global_position + Vector3.UP, 0.8, 10)
				e.queue_free()
		for vg in raid.get("rallied", []):   # savaşa katılan köy ninjaları yeniden sokakta
			if is_instance_valid(vg):
				vg.visible = true
				vg.process_mode = Node.PROCESS_MODE_INHERIT
		if p().has("waypoint") and String(p()["waypoint"][3]) == "Olay: Baskın":
			p().erase("waypoint")
			p()["track"] = ""
		if won:
			var lv = int(p().get("level", 1))
			Progress.add_ryo(300 + lv * 40)
			Progress.add_xp(200 + lv * 30)
			Missions._rep(Progress.home(), 25)
			change_relation(from, -5)
			Hud.banner("BASKIN PÜSKÜRTÜLDÜ", "Köyün seni kahraman olarak anıyor (+25 itibar, +%d Ryō)" % (300 + lv * 40), Color(0.6, 1.0, 0.7))
		else:
			Missions._rep(Progress.home(), -10)
			Hud.banner("BASKINCILAR ÇEKİLDİ", "Köy hasar gördü; akıncılar ganimetle kaçtı.", Color(1, 0.6, 0.4))
		raid = {}


func _reign_tick(dt: float) -> void:
	_reign_t -= dt
	if _reign_t > 0.0:
		return
	_attire_fix()
	_reign_t = REIGN_CHECK * randf_range(0.7, 1.3)
	var cands = GREAT.filter(func(v): return not (is_kage() and v == Progress.home()))
	if cands.is_empty() or randf() > 0.45:
		return
	succeed(String(cands.pick_random()))


## Eski kayıt onarımı (bir kez): Kage iken üstündeki ortak "Kage Shōzoku" cübbesi köyünün kendi cübbesi + şapkasıyla değişir
## (Kazekage yeşil şapka + kırmızı kenarlı Hokage cübbesi giyiyordu)
func _attire_fix() -> void:
	if not is_kage() or Game.profile.get("flags", {}).get("kage_attire_v2", false):
		return
	Game.profile["flags"]["kage_attire_v2"] = true
	var eq = LazyFx.g("Gear").equipped(Game.profile, "set")
	if eq.is_empty() or String(eq.get("id", "")) != "set_kage":
		return
	_grant_attire()


## Belirli bir dost Kage olur (darbe / seçim kampanyası)
func force_successor(vid: String, fid: String, reason: String) -> void:
	if is_kage() and vid == Progress.home():
		Hud.msg("%s seni devirmeye kalktı ama başaramadı!" % LazyFx.g("Friends").all()[fid]["name"], Color(1, 0.5, 0.4))
		return
	if not p().has("reigns"):
		p()["reigns"] = {}
	var f: Dictionary = LazyFx.g("Friends").all()[fid]
	var title = Progress.kage_title(vid)
	var gen = int(reign(vid).get("gen", 4)) + 1
	var persona = {}
	var lk = LazyFx.g("Friends").look_of(f)
	for k in ["gender", "hair", "hair_style", "skin"]:
		if lk.has(k):
			persona[k] = [lk[k].r, lk[k].g, lk[k].b] if lk[k] is Color else lk[k]
	f["kage"] = vid
	f["party"] = false
	LazyFx.g("Friends").log_event(f, "%s oldu!" % title)
	p()["reigns"][vid] = {"name": String(f["name"]), "gen": gen, "persona": persona, "friend": fid}
	Hud.news("YENİ %s: %s" % [title.to_upper(), String(f["name"]).to_upper()], reason, Color(1, 0.8, 0.45))
	if vid != Progress.home():
		change_relation(vid, 20 if int(f["bond"]) >= 30 else (-25 if int(f["bond"]) <= -30 else 0))


## Kage'nin klanı (reign kaydı; eski kayıtlarda adın soyadından)
func kage_clan(vid: String) -> String:
	var r = reign(vid)
	if r.has("clan"):
		return String(r["clan"])
	var nm = String(r.get("name", KAGE_NAMES.get(vid, "")))
	for c in Data.clans:
		if c != "none" and ClanWorld.clan_name(c) != "" and nm.begins_with(ClanWorld.clan_name(c)):
			return c
	return ""


## Kage savaşta öldü (baskında oyuncu öldürdü): herkese haber, köy yas tutar, halef seçilir
func kage_killed(vid: String, by_player: bool) -> void:
	var old = kage_name(vid)
	var vn = String(Game.village(vid).get("name", vid))
	Hud.banner("%s ÖLDÜ" % old.to_upper(), "%s'in lideri %s." % [vn, "senin elinden düştü" if by_player else "savaşta düştü"], Color(0.9, 0.2, 0.2))
	LazyFx.g("Journal").add("%s'i öldürdüm." % old if by_player else "%s öldü." % old, "milestone")
	TailedBeasts._news("HABER", "%s öldü! %s yasta." % [old, vn])
	if by_player:
		# Kage öldüren herkesin gözünde S sınıfıdır (2026-12-31 oyuncu: Hokage'yi öldürünce kaçak rütbesi yalnız C'den B'ye çıkıyordu)
		Orgs.flags()["kage_deviren"] = true
		Orgs.add_infamy(maxi(800, int(Orgs.ROGUE_RANKS[3][0]) - Orgs.infamy()))
		change_relation(vid, -60)
		var hm := Progress.home()
		if not (hm != "" and hm != vid and LazyFx.g("WorldRelations").at_war(hm, vid)):
			# savaş ilan etmeden Kage suikastı (2026-12-03): köy halkı kan davası güder; köyün varsa o köy de sana savaş açar (kanon)
			Orgs.feud_start(vid)
			if hm != "" and hm != vid and not Orgs.is_rogue():
				LazyFx.g("WorldRelations").declare_war(vid, hm)
		LazyFx.g("VillageFall").on_kage_killed(vid, true)
		if LazyFx.g("VillageFall").siege(vid):
			return   # kuşatma: köy lidersiz kalır, yeni Kage ancak kuşatma kalkınca seçilir
	succeed(vid, "savaşta öldürüldü")


func succeed(vid: String, why := "") -> void:
	if not p().has("reigns"):
		p()["reigns"] = {}
	var old = kage_name(vid)
	var title = Progress.kage_title(vid)
	var gen = int(reign(vid).get("gen", 4)) + 1
	var who = ""
	var persona = {}
	var fid = ""
	if why == "":
		why = String(REIGN_REASONS.pick_random())
	WorldDay.kage_leave(vid, why)   # eski Kage gerçek kişiyse: şapkayı bırakır ya da ölür
	var wkage: Dictionary = {}
	# o köyün Elit Jōnin dostları önce düşünülür
	var fs: Dictionary = LazyFx.g("Friends").all()
	var strong: Array = LazyFx.g("KageArts").STRONG.get(vid, [])
	var elite = fs.keys().filter(func(k): return String(fs[k].get("village", "")) == vid and int(fs[k].get("rank", 0)) >= 3 and LazyFx.g("Friends").available(fs[k]) and String(fs[k].get("clan", "")) in strong)   # Kage hep güçlü klandan
	if not elite.is_empty() and randf() < 0.6:
		fid = String(elite.pick_random())
		var f: Dictionary = fs[fid]
		who = String(f["name"])
		var lk = LazyFx.g("Friends").look_of(f)
		for k in ["gender", "hair", "hair_style", "skin"]:
			if lk.has(k):
				persona[k] = [lk[k].r, lk[k].g, lk[k].b] if lk[k] is Color else lk[k]
		f["kage"] = vid
		f["party"] = false
		LazyFx.g("Friends").log_event(f, "%s oldu!" % title)
		f["news"] = "İnanabiliyor musun? Artık %s benim. Kapım sana her zaman açık." % title
	elif not WorldDay.kage_candidate(vid).is_empty():
		# köyün gerçek ninjalarından: en güçlü, hedefi bu olan, güçlü klandan gelen
		wkage = WorldDay.kage_candidate(vid)
		who = String(wkage["name"])
		var wl = WorldPeople.look_of(wkage)
		for k in ["gender", "hair", "hair_style", "skin"]:
			if wl.has(k):
				persona[k] = [wl[k].r, wl[k].g, wl[k].b] if wl[k] is Color else wl[k]
		WorldDay.kage_take(wkage, vid)
	else:
		var clans: Array = (LazyFx.g("KageArts").STRONG.get(vid, []) as Array).filter(func(c): return Data.clans.has(c) and not WorldPeople.clan_extinct(String(c), vid))   # Kage hep köyün güçlü klanlarından (yok olmuş klandan seçilmez)
		var fem = randf() < 0.3
		var kclan = String(clans.pick_random()) if not clans.is_empty() else ""
		who = ClanWorld.person_name(kclan, fem) if kclan != "" else "%s %s" % [String(Missions.BB_FAMILY.pick_random()), (ClanWorld.GIVEN_F if fem else ClanWorld.GIVEN_M).pick_random()]
		var hc = [Color(0.1, 0.1, 0.12), Color(0.82, 0.82, 0.84), Color(0.35, 0.22, 0.12), Color(0.6, 0.2, 0.15), Color(0.85, 0.8, 0.5)].pick_random()
		persona = {"gender": "f" if fem else "m", "hair": [hc.r, hc.g, hc.b], "hair_style": ["geriye", "kısa", "uzun", "diken", "topuz", "savas_yelesi", "bilge_yelesi"].pick_random(),
			"beard": not fem and randf() < 0.5}
	p()["reigns"][vid] = {"name": who, "gen": gen, "persona": persona, "friend": fid}
	if fid != "":
		p()["reigns"][vid]["clan"] = String(fs[fid].get("clan", ""))
	if not wkage.is_empty():
		p()["reigns"][vid]["wid"] = String(wkage["id"])
		if String(wkage["clan"]) != "":
			p()["reigns"][vid]["clan"] = String(wkage["clan"])
	if fid == "" and who != "":
		for c2 in Data.clans:
			if c2 != "none" and ClanWorld.clan_name(c2) != "" and who.begins_with(ClanWorld.clan_name(c2)):
				p()["reigns"][vid]["clan"] = c2   # Kage'nin klanı: baskında klanının en güçlü teknikleriyle dövüşür
				break
	var vn = String(Game.village(vid).get("name", vid))
	Hud.news("YENİ %s: %s" % [title.to_upper(), who.to_upper()], "%s %s. %s'in %d. %s'i yemin etti." % [old, why if why != "" else REIGN_REASONS.pick_random(), vn, gen, title], Color(1, 0.8, 0.45))
	if is_kage():
		add_log("%s: %s yeni %s oldu." % [vn, who, title])
	# yeni liderin sana bakışı köyler arası ilişkiyi kaydırır
	if vid != Progress.home() and not Game.profile.is_empty():
		if fid != "":
			var b = int(LazyFx.g("Friends").all()[fid]["bond"])
			change_relation(vid, 20 if b >= 30 else (-25 if b <= -30 else 0))
		else:
			change_relation(vid, randi_range(-15, 15))


func p() -> Dictionary:
	return Game.profile


func is_kage() -> bool:
	# kaçak (köyünü terk eden) Kage değildir: zirve, dilekçe, konsey, olaylar gelmez (2026-11-30 kullanıcı: "köyde kaçağım, zirve geliyor")
	return not Game.profile.is_empty() and int(p().get("rank", 0)) >= 6 and not Orgs.is_rogue()


func st() -> Dictionary:
	if not p().has("kage") or not p()["kage"] is Dictionary:
		p()["kage"] = {"funds": 60000, "day": 1, "t": 0.0, "squads": [], "requests": [], "upg": {"akademi": 0, "hastane": 0, "savunma": 0, "pazar": 0, "istihbarat": 0},
			"rel": {}, "events": [], "log": [], "summit": "none", "trade": {}, "alliance": {}}
		for v in GREAT:
			if v != Progress.home():
				p()["kage"]["rel"][v] = 10
		_gen_requests()   # makama yemin töreni dışından gelen Kage'nin de masası ilk günden dolu olsun
	return p()["kage"]


## Senin köyünle o köy arası (dünyanın ilişki tablosu: WorldRelations)
func relation(vid: String) -> int:
	if Game.profile.is_empty():
		return 0
	return LazyFx.g("WorldRelations").rel(Progress.home(), vid)


func change_relation(vid: String, n: int) -> void:
	if vid == Progress.home() or Game.profile.is_empty():
		return
	LazyFx.g("WorldRelations").change(Progress.home(), vid, n)
	relations_changed.emit()


func add_log(text: String) -> void:
	var lg: Array = st()["log"]
	lg.push_front("Gün %d — %s" % [int(st()["day"]), text])
	if lg.size() > 30:
		lg.resize(30)


# ================================================================== adaylık ve seçim
func candidacy_ready() -> String:
	var pr = p()
	if int(pr["rank"]) < 3:
		return "En az Jōnin olmalısın."
	if int(pr["level"]) < 180:
		return "Kage adaylığı için Güç 180 gerekli (şu an %d)." % int(pr["level"])
	if Missions.rep(Progress.home()) < 150:
		return "Köyünde 150 itibar gerekli (şu an %d)." % Missions.rep(Progress.home())
	if int(pr["missions_done"].get("S", 0)) < 5:
		return "5 S-rank görev gerekli (şu an %d)." % int(pr["missions_done"].get("S", 0))
	if Orgs.is_rogue():
		return "Kaçak bir ninja Kage olamaz."
	return ""


func offer_candidacy() -> void:
	var why = candidacy_ready()
	var kt = Progress.home_info()["kage"]
	if why != "":
		Hud.dialog(kt, "Bir gün bu koltuğa oturacağına inanıyorum. Ama henüz değil: %s" % why, [])
		return
	if Missions.active().get("hook", "") == "Kage.selection_done":
		Hud.dialog(kt, "Seçim süreci devam ediyor.", [])
		return
	Hud.dialog(kt, "Yaşlandım %s. Konsey ve daimyō yeni bir %s arıyor; adın herkesin dilinde. Aday olmak, konseyin, daimyōnun ve jōninlerin güvenini kazanmak; rakip adayla yüzleşmek ve köyü bir krizde korumak demek. Hazır mısın?" % [p()["name"], kt], [
		{"label": "Adaylığımı koyuyorum", "cb": _start_selection},
		{"label": "Henüz değil", "cb": func(): pass}])


func _start_selection() -> void:
	Progress.promote(5)
	Missions.accept(_selection_mission())


func _selection_mission() -> Dictionary:
	var vid = Progress.home()
	var kt = Progress.home_info()["kage"]
	var e1 = Missions._npc("danisman1", "Danışman Tsugumi", "elder")
	var e2 = Missions._npc("danisman2", "Danışman Gonza", "elder")
	var dm = Missions._npc("elci", "Daimyō'nun Elçisi Matsudaira", "vip")
	# rakip aday köyün gerçek kişisi: şapkaya en yakın ninja (yoksa eski uydurma aday); düello dostça, ölmez, pes eder
	var rk: Dictionary = WorldDay.kage_candidate(vid)
	var rad := String(rk.get("name", "Kurogane Daisuke"))
	var rival = Missions._npc("rakip", "Rakip Aday %s" % rad, "ninja")
	if not rk.is_empty():
		rival["look"] = (rk.get("look", {}) as Dictionary).duplicate()
	var cur_kage = Missions._npc("kage", kage_name(vid), "elder")
	cur_kage["look"]["top"] = Missions._hex(Color(0.95, 0.94, 0.9))
	var gate = Missions._inside(vid, 0.85, 0.95)
	return {"title": "%s Seçimi" % kt, "rank": "S", "village": vid, "hook": "Kage.selection_done", "giver": "Köy Konseyi",
		"brief": "Konseyin iki danışmanını, daimyōnun elçisini ikna et; rakip adayla yüzleş ve köy kapısına yapılan saldırıyı püskürterek liderliğini kanıtla. Toplanan oylar kararı belirler.",
		"steps": [
			{"kind": "talk", "at": Missions._inside(vid, 0.05, 0.2), "npc": e1, "text": "Danışman Tsugumi ile konuş.", "say": "Bir Kage'nin ilk görevi nedir sence?",
				"choices": [{"label": "Köyün çocuklarını, geleceği korumak", "ok": true, "vote": 2, "reply": "Ateşin İradesi... doğru cevap. Oyum seninle."},
					{"label": "Köyü en güçlü köy yapmak", "ok": true, "vote": 1, "reply": "Güç önemlidir ama tek başına yetmez."},
					{"label": "Düşmanları cezalandırmak", "ok": false, "vote": 0, "reply": "İntikam bir köyü yönetemez."}]},
			{"kind": "talk", "at": Missions._inside(vid, 0.05, 0.2), "npc": e2, "text": "Danışman Gonza ile konuş.", "say": "Bütçe kısıtlı: akademiye mi, sınır savunmasına mı yatırım yaparsın?",
				"choices": [{"label": "İkisine dengeli; önce yaralı ninjaların bakımı", "ok": true, "vote": 2, "reply": "Pragmatik ve vicdanlı. Beğendim."},
					{"label": "Tamamen savunmaya", "ok": true, "vote": 1, "reply": "Temkinli... savaş zamanında işe yarar."},
					{"label": "Kendi birliğime", "ok": false, "vote": 0, "reply": "Bu bir Kage'nin değil, bir hizip liderinin cevabı."}]},
			{"kind": "talk", "at": Missions._inside(vid, 0.1, 0.3), "npc": dm, "text": "Daimyō'nun elçisi ile konuş.", "say": "Daimyō köyünüzden ne bekleyebileceğini bilmek istiyor. Ülkenin askeri gücü sizsiniz.",
				"choices": [{"label": "Ülkeyi koruruz ama köy kendi kararlarını verir", "ok": true, "vote": 2, "reply": "Onurlu bir denge. Daimyō'ya olumlu rapor vereceğim."},
					{"label": "Daimyō ne isterse yaparız", "ok": true, "vote": 1, "reply": "Sadakat güzel... ama köy ninjalarına haksızlık olabilir."},
					{"label": "Bize karışmasın", "ok": false, "vote": 0, "reply": "Bu sözler sarayda iyi karşılanmaz."}]},
			{"kind": "talk", "at": Missions._inside(vid, 0.3, 0.5), "npc": rival, "text": "Rakip aday %s ile yüzleş." % rad, "say": "Konsey seni seviyor ama ben bu köyü yıllardır savunuyorum. Bir Kage'nin gücünü görmeden çekilmem.",
				"choices": [{"label": "Seni yardımcım olarak istiyorum; birlikte daha güçlüyüz", "ok": true, "vote": 2, "reply": "...Bunu beklemiyordum. Yine de gücünü göster, sonra elini sıkarım."},
					{"label": "O halde dövüşelim", "ok": true, "vote": 1, "reply": "Güzel! Arenada görüşürüz."}]},
			{"kind": "kill", "at_npc": "rakip", "at": Missions._inside(vid, 0.3, 0.5), "enemy": "rogue", "n": 1,
				"boss": {"name": "%s (rakip aday)" % rad, "hp": 4200.0, "level": 170, "power": 2.6, "person": String(rk.get("id", "")), "dostca": true}, "text": "Rakip adayı onurlu bir düelloda yen."},
			{"kind": "defend", "at": gate, "enemy": "rogue", "waves": [4, 5, 6], "text": "KRİZ: Köy kapısına saldırı! Adaylığını savunmayla kanıtla."},
			{"kind": "talk", "at": Missions._inside(vid, 0.0, 0.1), "npc": cur_kage, "text": "%s'in huzuruna çık." % kt, "say": "Konsey toplandı, oylar sayıldı..."}]}


func selection_done(m: Dictionary, ok: bool) -> void:
	var kt = Progress.home_info()["kage"]
	if not ok:
		Progress.promote(3)
		Hud.dialog("Köy Konseyi", "Seçim süreci yarıda kaldı. Adaylığın düştü; hazır olduğunda yeniden başvurabilirsin.", [])
		return
	var votes = int(m.get("flags", {}).get("votes", 0)) + int(Missions.rep(Progress.home()) / 100)
	if votes >= 6:
		if int(p()["level"]) >= 200:
			inaugurate()
		else:
			Exams.flags()["kage_elect"] = true
			Hud.dialog("Köy Konseyi", "Konsey oybirliğiyle seni seçti! Ancak gelenek gereği yemin, ancak ninjalığın zirvesinde (Güç 200) edilebilir. O güne kadar Seçilmiş %s olarak köyün en önemli görevlerini üstleneceksin." % kt, [])
			return
	else:
		Progress.promote(3)
		Hud.dialog("Köy Konseyi", "Oylar yetersiz (%d/6). Konsey seni henüz hazır görmüyor; itibarını artır ve tekrar dene." % votes, [])


func inaugurate() -> void:
	# yemin töreni (Kage Kulesi önünde, eski Kage şapkayı uzatır, halk toplanır): şapka başına konduğu an Kage olursun
	Ceremony.start("kage", {"vid": Progress.home(), "grant": _inaug_grant, "done": _inaug_done})


func _inaug_grant() -> void:
	Progress.promote(6)
	_grant_attire()


func _grant_attire() -> void:
	var pr = p()
	LazyFx.g("Gear").ensure(pr)
	# köyün kendi Kage cübbesi + şapkası (2026-11-29: herkese ortak kırmızı kenarlı cübbe veriliyordu, Kazekage şapkası yeşil cübbe kırmızı)
	var KV: Dictionary = LazyFx.g("Gear").KAGE_VID
	var my_set := "set_kage"
	var my_hat := "kage_sapkasi"
	for k in KV:
		if String(KV[k]) == Progress.home():
			if String(k).begins_with("set_"):
				my_set = String(k)
			elif String(k).ends_with("_sapkasi"):
				my_hat = String(k)
	LazyFx.g("Gear").grant(pr, my_set, "set")
	LazyFx.g("Gear").grant(pr, my_hat, "kafa", Progress.home_info()["band"].lerp(Color.WHITE, 0.6) if my_hat == "kage_sapkasi" else null)
	LazyFx.g("Gear").apply_look(pr)
	if Game.player:
		Game.player.rebuild_model()


func _inaug_done() -> void:
	var kt = Progress.home_info()["kage"]
	var pr = p()
	st()
	add_log("%s yemin etti. Yeni dönem başladı." % pr["name"])
	_ensure_squads()
	_gen_requests()
	became_kage.emit()
	Hud.banner("%s %s" % [String(Game.village(Progress.home()).get("name", "")).to_upper(), kt.to_upper()], "Yemin töreni: köy halkı tezahürat yapıyor!", Color(1, 0.75, 0.3))
	Hud.dialog("Köy Halkı", "%s! %s! Yeni %s'imiz %s!" % [kt, kt, kt, pr["name"]], [{"label": "Kage masasına geç", "cb": func(): LazyFx.g("KageDesk").open()}])
	decorate()


# ================================================================== takımlar ve görev dağıtımı
## Takım üyeleri köyün kayıtlı gerçek ninjaları (2026-11-30): lider jōnin, yanında chūnin / genin; aynı kişi iki takımda olmaz,
## Kage koruması ya da klan başı takıma alınmaz. Görevde ölen gerçekten ölür (klan kaydından düşer).
func _real_member(r: int, used: Array) -> Dictionary:
	var CF = LazyFx.g("ClanFolk")
	var vid := Progress.home()
	var guards: Array = LazyFx.g("KageGuard").D().get("ids", [])
	var cands := []
	var CPk = LazyFx.g("ClanPolitics")
	for c in CF.clans(vid):
		if CF.dispersed(vid, c) or CPk.kuskun(vid, c):   # küskün klan takımlara ninja vermez
			continue
		for pp in CF.members(vid, c):
			var key := "%s|%s" % [c, pp["id"]]
			if int(pp["r"]) == r and not pp.get("hd", false) and not pp.get("d", false) and not key in used and not key in guards:
				cands.append([c, pp])
	if cands.is_empty():
		return {}
	var x: Array = cands.pick_random()
	used.append("%s|%s" % [x[0], x[1]["id"]])
	return uye(x[0], x[1])


## Klan kaydındaki kişiden takım üyesi
func uye(cid: String, pp: Dictionary) -> Dictionary:
	var CF = LazyFx.g("ClanFolk")
	var x := [cid, pp]
	var r := clampi(int(pp["r"]), 1, 3)
	var rk: String = {1: "Genin", 2: "Chūnin", 3: "Jōnin"}[r]
	var pw: int = {1: 15, 2: 30, 3: 55}[r] + clampi(int((CF.level_of(x[1]) - 30) / 5), -5, 10) + randi_range(-3, 4) + int(st()["upg"].get("akademi", 0)) * 4   # akademi: daha iyi yetişmiş mezunlar (eskiden yalnız uydurma üyelere işliyordu); eski takım ölçeği (görev zorlukları buna göre)
	return {"name": CF.pname(x[1], x[0]), "rank": rk, "pow": pw, "cid": x[0], "pid": String(x[1]["id"])}


func _used_members() -> Array:
	var used := []
	for sq in st()["squads"]:
		for mm in sq["members"]:
			if mm.has("pid"):
				used.append("%s|%s" % [mm["cid"], mm["pid"]])
	return used


func _new_squad(i: int, power_bonus := 0) -> Dictionary:
	var used := _used_members()
	var lvl0 = int(st()["upg"].get("akademi", 0))
	var real := []
	for k0 in 3 + (1 if i % 2 == 0 else 0):
		var r0: int = (3 if i % 2 == 0 else 2) if k0 == 0 else (2 if k0 == 1 and lvl0 >= 2 else 1)
		var mm0 := _real_member(r0, used)
		if not mm0.is_empty():
			real.append(mm0)
	if real.size() >= 3:
		var pw0 = power_bonus
		for mm in real:
			pw0 += int(mm["pow"])
		var lead: String = String(real[0]["name"]).get_slice(" ", 1) if " " in String(real[0]["name"]) else String(real[0]["name"])
		return {"name": "Takım %s" % lead, "members": real, "power": pw0, "morale": 70, "status": "hazır", "busy": 0.0, "job": {}, "missions": 0}
	var names = MEMBER_NAMES.duplicate()
	names.shuffle()
	var members = []
	var lvl = int(st()["upg"].get("akademi", 0))
	for k in 3 + (1 if i % 2 == 0 else 0):
		var rk = ("Jōnin" if i % 2 == 0 else "Chūnin") if k == 0 else ("Chūnin" if k == 1 and lvl >= 2 else "Genin")
		members.append({"name": names[k], "rank": rk, "pow": {"Genin": 15, "Chūnin": 30, "Jōnin": 55}[rk] + randi_range(-4, 6) + lvl * 4})
	var pw = power_bonus
	for mm in members:
		pw += int(mm["pow"])
	return {"name": SQUAD_NAMES[i % SQUAD_NAMES.size()], "members": members, "power": pw, "morale": 70, "status": "hazır", "busy": 0.0, "job": {}, "missions": 0}


func _ensure_squads() -> void:
	var sq: Array = st()["squads"]
	# eski kayıt / ölen üyeler: takımı gerçek kişilerle yeniden kur (durumu korunur)
	var CF = LazyFx.g("ClanFolk")
	var CPk = LazyFx.g("ClanPolitics")
	for i in sq.size():
		var s0: Dictionary = sq[i]
		var bad := false
		for mm in s0["members"]:
			if not mm.has("pid"):
				bad = bad or int(s0.get("kur", -1)) != int(st()["day"])   # köyde yeterli ninja yoksa her karede yeniden kurulmasın: günde bir denenir
			elif CPk.kuskun(Progress.home(), String(mm["cid"])):
				bad = true   # klanı küstü: ninjasını çekti
			else:
				var pp: Dictionary = CF.rec(Progress.home(), String(mm["cid"])).get("m", {}).get(String(mm["pid"]), {})
				if pp.is_empty() or pp.get("d", false):
					bad = true
		if bad and s0["status"] == "hazır":
			var nw := _new_squad(i)
			for kk in ["morale", "missions"]:
				nw[kk] = s0[kk]
			if s0.has("report"):
				nw["report"] = s0["report"]   # verilmemiş rapor kaybolmasın
			nw["kur"] = int(st()["day"])
			sq[i] = nw
	var want = 4 + int(st()["upg"].get("akademi", 0))
	while sq.size() < want:
		sq.append(_new_squad(sq.size()))


func _gen_requests() -> void:
	var rq: Array = st()["requests"]
	# 2026-12-23 Discord: verilmeyen istek süresiz bekliyordu; kolaylar verildikçe S'ler birikip listeyi tıkıyordu. Müşteri birkaç gün
	# bekler, sonra işini başka köye götürür. Köyün gündelik işi (D, C) hiç eksik olmaz.
	var gun := int(st()["day"])
	for i in range(rq.size() - 1, -1, -1):
		if not rq[i].has("son"):
			rq[i]["son"] = gun + randi_range(0, 1)   # eski kayıt
		if int(rq[i]["son"]) < gun:
			rq.remove_at(i)
	while rq.size() < 7:
		var r: String = ["C", "B", "B", "B", "A", "A", "S"].pick_random()
		for g in ["C", "D"]:
			if rq.filter(func(x): return x["rank"] == g).size() < 2:
				r = g
		var job: String = JOBS[r].pick_random()
		rq.append({"id": randi(), "son": gun + randi_range(2, 4), "rank": r, "title": job, "client": (CLIENTS_KOY if r in ["D", "C"] else CLIENTS).pick_random(), "pay": int(RANK_PAY[r] * randf_range(0.8, 1.25) / 100) * 100,
			"diff": int(RANK_POWER[r] * randf_range(0.85, 1.2)), "days": {"D": 1, "C": 1, "B": 2, "A": 2, "S": 3}[r]})
	rq.sort_custom(func(a, b): return int(a["diff"]) < int(b["diff"]))


func success_chance(squad: Dictionary, req: Dictionary) -> float:
	var c = 0.5 + (float(squad["power"]) + LazyFx.g("KageInvest").squad_bonus(Progress.home()) - float(req["diff"])) / (float(req["diff"]) * 1.4)
	c += gonul(squad) * 0.0015   # klanları Kage'ye bağlı takım canını dişine takar
	c += (float(squad["morale"]) - 50.0) * 0.003 + int(st()["upg"].get("istihbarat", 0)) * 0.06 + LazyFx.g("Stats").skill(p(), "squad") * 0.5
	return clampf(c, 0.05, 0.97)


## Takımdaki ninjaların klanlarının Kage'ye bağlılığı (ortalama, -60..60)
func gonul(sq: Dictionary) -> float:
	var CPk = LazyFx.g("ClanPolitics")
	var s := 0.0
	var n := 0
	for mm in sq["members"]:
		if mm.has("cid") and not LazyFx.g("ClanFolk").is_fam(String(mm["cid"])):
			s += float(CPk.rec(Progress.home(), String(mm["cid"]))["rel"])
			n += 1
	return clampf(s / n, -60.0, 60.0) if n > 0 else 0.0


func _hazir_en_guclu() -> Variant:
	var best = null
	for sq in st()["squads"]:
		if sq["status"] == "hazır" and (sq["members"] as Array).size() > 0 and (best == null or int(sq["power"]) > int(best["power"])):
			best = sq
	return best


func _yola(sq: Dictionary, job: Dictionary, gun: float) -> void:
	sq["status"] = "görevde"
	sq["busy"] = gun * DAY_LEN
	sq["job"] = job


## Savaşta takımı cepheye gönder (2026-12-25): sonucu gerçek bir muharebedir (WorldRelations.battle), iki yandan gerçek kişiler ölür
const CEPHE_ZOR := 150


func cephe_isi(foe: String) -> Dictionary:
	return {"id": randi(), "cephe": foe, "title": LazyFx.g("Lang").t("%s cephesi") % LazyFx.g("WorldRelations").vn(foe), "rank": "A", "client": "Köy", "pay": 0, "diff": CEPHE_ZOR, "days": 2}


func cepheye(squad_i: int, foe: String) -> void:
	var sq: Dictionary = st()["squads"][squad_i]
	if sq["status"] != "hazır":
		return
	_yola(sq, cephe_isi(foe), 2.0)
	add_log(LazyFx.g("Lang").t("%s cepheye çıktı: %s ile savaş.") % [tad(sq), LazyFx.g("WorldRelations").vn(foe)])
	Sfx.play("seal", null, 1.2)


func _cephe_sonucu(req: Dictionary, ok: bool) -> Array:
	var L = LazyFx.g("Lang")
	var WR = LazyFx.g("WorldRelations")
	var home := Progress.home()
	var foe := String(req["cephe"])
	if not WR.at_war(home, foe):
		return [true, L.t("Cepheye vardığımızda savaş bitmişti; geri döndük.")]
	var b: Dictionary = WR.battle(home, foe, {home: 0.45} if ok else {foe: 0.25})
	if b.is_empty():
		return [ok, ""]
	var dead := ", ".join(PackedStringArray(b["dead"]))
	if String(b["win"]) == home:
		return [true, L.t("Cephede biz üstün geldik. %s'nin kayıpları: %s.") % [WR.vn(foe), dead]]
	return [false, L.t("Cephede geri çekildik. Kayıplarımız: %s.") % dead]


## Köy savunması (baskın / istila) sonucu: takımla, bizzat ya da karar verilmeden; gözcü kuleleri zararı azaltır
func _savunma_sonucu(req: Dictionary, ok: bool) -> String:
	var L = LazyFx.g("Lang")
	var CPk = LazyFx.g("ClanPolitics")
	var k = st()
	var home := Progress.home()
	var ist: bool = String(req["sav"]) == "istila"
	var sav := int(k["upg"].get("savunma", 0))
	if ok:
		for c in CPk.clans_of(home):
			CPk.change(home, c, 3 if ist else 1, L.t("Köy savunuldu"))
		Missions._rep(home, 10 if ist else 4)
		return L.t("Öncü birlik surlardan geri püskürtüldü; köy ayakta.") if ist else L.t("Haydutlar dağıldı, mezra kurtuldu.")
	var zarar := mini(int(k["funds"]), (20000 - sav * 4000) if ist else (6000 - sav * 1000))
	k["funds"] = int(k["funds"]) - zarar
	Missions._rep(home, -12 if ist else -6)
	if not ist:
		return L.t("Mezra yağmalandı. Halka hazineden %d Ryō yardım gitti.") % zarar
	var out: String = L.t("Birlik surları aştı, bir mahalle yandı. Onarım %d Ryō tuttu.") % zarar
	var cs: Array = CPk.clans_of(home)
	if not cs.is_empty():
		var c0: String = cs.pick_random()
		var n: int = LazyFx.g("ClanFolk").kill(home, c0, maxi(1, 3 - sav), "istilada surları savunurken düştü")
		if n > 0:
			CPk.change(home, c0, -5, L.t("İstilada %d ninjası düştü") % n)
			out += " " + L.t("Surlarda %s klanından %d ninja düştü.") % [CPk.cn(c0), n]
	return out


## Bizzat savunma görevinin kancası (Missions "Kage.savunma_bitti")
func savunma_bitti(m: Dictionary, ok: bool) -> void:
	if not is_kage():
		return
	var ek := _savunma_sonucu(m, ok)
	add_log("%s: %s" % [m.get("title", ""), ek])
	Hud.msg(ek, Color(0.75, 1.0, 0.75) if ok else Color(1.0, 0.6, 0.5), 7.0)


## Gözcü kulelerinin kapı savunmasına katkısı: gerçek baskında kademe başına iki muhafız
func kule_muhafizi() -> int:
	var kd = p().get("kage", {})
	return int((kd.get("upg", {}) as Dictionary).get("savunma", 0)) * 2 if kd is Dictionary else 0


## İstihbarat yatırımı: aranan kaçağın saklandığı bölge haritada daha dar çizilir
func iz_alani() -> float:
	var kd = p().get("kage", {})
	return 450.0 - 100.0 * (int((kd.get("upg", {}) as Dictionary).get("istihbarat", 0)) if kd is Dictionary else 0)


func assign(squad_i: int, req_id: int) -> void:
	var sq: Dictionary = st()["squads"][squad_i]
	var req = {}
	for r in st()["requests"]:
		if int(r["id"]) == req_id:
			req = r
	if req.is_empty() or sq["status"] != "hazır":
		return
	st()["requests"].erase(req)
	sq["status"] = "görevde"
	sq["busy"] = float(req["days"]) * DAY_LEN
	sq["job"] = req
	add_log("%s → %s (%s-rank, %s)" % [tad(sq), req["title"], req["rank"], req["client"]])
	Sfx.play("seal", null, 1.2)


func _finish_job(sq: Dictionary) -> void:
	var req: Dictionary = sq["job"]
	var ok = randf() < success_chance(sq, req)
	var k = st()
	if req.has("op"):   # ANBU gizli operasyonu (KageOrders): ücret yok, sonuç ANBU Komutanı'ndan
		LazyFx.g("KageOrders").result(sq, req, ok)
		sq["job"] = {}
		return
	var ek := ""   # ücretli iş değil: cephe, köy savunması, ortak devriye — sonucu raporda anlatılır
	if req.has("cephe"):
		var cs: Array = _cephe_sonucu(req, ok)
		ok = cs[0]
		ek = cs[1]
	elif req.has("sav"):
		ek = _savunma_sonucu(req, ok)
	elif req.has("devriye"):
		change_relation(String(req["devriye"]), 15 if ok else 4)
		ek = LazyFx.g("Lang").t("%s sınırı bizimle birlikte temizledi (ilişki %+d).") % [LazyFx.g("WorldRelations").vn(String(req["devriye"])), 15 if ok else 4]
	if ok:
		var cut: int = int(round(float(req["pay"]) * VILLAGE_CUT / 100.0)) * 100
		k["funds"] = int(k["funds"]) + cut
		sq["morale"] = mini(100, int(sq["morale"]) + 8)
		sq["missions"] = int(sq["missions"]) + 1
		for mm in sq["members"]:
			mm["pow"] = int(mm["pow"]) + 1
		sq["power"] = _sum_pow(sq)
		Missions._rep(Progress.home(), {"D": 1, "C": 2, "B": 4, "A": 7, "S": 12}[req["rank"]])
		sq["status"] = "hazır"
		if ek != "":
			add_log("✔ %s: %s" % [tad(sq), ek])
		else:
			add_log(LazyFx.g("Lang").t("✔ %s başarıyla döndü: %s (ücret %d, köyün payı +%d Ryō)") % [tad(sq), req["title"], int(req["pay"]), cut])
		if String(req["rank"]) in ["A", "S"]:   # büyük iş başaran ninjanın klanı gurur duyar
			for mm in sq["members"]:
				if mm.has("cid") and not LazyFx.g("ClanFolk").is_fam(String(mm["cid"])):
					LazyFx.g("ClanPolitics").change(Progress.home(), String(mm["cid"]), 2, LazyFx.g("Lang").t("%s büyük bir görevi başardı") % String(mm["name"]))
		sq["report"] = {"ok": true, "title": req["title"], "rank": req["rank"], "client": req["client"], "pay": int(req["pay"]), "cut": cut, "lost": "", "heal": 0.0, "day": int(k["day"]), "ek": ek}
	else:
		sq["morale"] = maxi(10, int(sq["morale"]) - 20)
		var heal_days = maxf(0.5, 2.0 - int(k["upg"].get("hastane", 0)) * 0.5)
		sq["status"] = "yaralı"
		sq["busy"] = heal_days * DAY_LEN
		var lost = ""
		var lost_name := ""
		if randf() < (0.25 - int(k["upg"].get("hastane", 0)) * 0.07) and (sq["members"] as Array).size() > 2:
			var who = (sq["members"] as Array).pop_back()
			lost = " — %s şehit düştü. Adı Anıt Taşı'na yazıldı." % who["name"]
			lost_name = String(who["name"])
			if who.has("pid"):   # gerçek kişi: klan kaydından düşer (şehit derdi, yas, nüfus)
				var CFk = LazyFx.g("ClanFolk")
				var pp: Dictionary = CFk.rec(Progress.home(), String(who["cid"])).get("m", {}).get(String(who["pid"]), {})
				if not pp.is_empty():
					CFk.kill_one(Progress.home(), String(who["cid"]), pp, "%s görevinde şehit düştü" % String(req["title"]))
					if not CFk.is_fam(String(who["cid"])):
						LazyFx.g("ClanPolitics").change(Progress.home(), String(who["cid"]), -6, LazyFx.g("Lang").t("%s görevde öldü") % lost_name)
		sq["power"] = _sum_pow(sq)
		Missions._rep(Progress.home(), -3)
		add_log("✘ %s başarısız: %s%s" % [tad(sq), req["title"], lost])
		sq["report"] = {"ok": false, "title": req["title"], "rank": req["rank"], "client": req["client"], "pay": int(req["pay"]), "cut": 0, "lost": lost_name, "heal": heal_days, "day": int(k["day"]), "ek": ek}
	sq["job"] = {}
	# 2026-12-05 kullanıcı: "göreve gönderdiğimiz kişiler gelip görevle ilgili rapor versin" — lider gelir, raporu bizzat verir
	LazyFx.g("KageOffice").report_arrived((k["squads"] as Array).find(sq))


func _sum_pow(sq: Dictionary) -> int:
	var pw = 0
	for mm in sq["members"]:
		pw += int(mm["pow"])
	return pw


# ================================================================== yatırımlar
func upgrade_cost(id: String) -> int:
	return 25000 * (int(st()["upg"].get(id, 0)) + 1)


func buy_upgrade(id: String) -> bool:
	var k = st()
	var lv = int(k["upg"].get(id, 0))
	if lv >= 3 or int(k["funds"]) < upgrade_cost(id):
		return false
	k["funds"] = int(k["funds"]) - upgrade_cost(id)
	k["upg"][id] = lv + 1
	add_log("Yatırım: %s seviye %d" % [UPGRADES[id][0], lv + 1])
	if id == "akademi":
		_ensure_squads()
	Missions._rep(Progress.home(), 5)
	decorate()
	Sfx.play("coin")
	return true


## Yürürlükteki ticaret antlaşmaları (savaş ya da bozulan ilişki antlaşmayı bitirir) + himayedeki küçük köylerin payı
const TICARET := 1500
const HIMAYE := 700


func ticaret_geliri() -> int:
	var WR = LazyFx.g("WorldRelations")
	var home := Progress.home()
	var s := 0
	for v in st().get("trade", {}):
		if st()["trade"][v] and WR.pact(home, String(v)) in ["ticaret", "ittifak"] and not WR.at_war(home, String(v)):
			s += TICARET
	for m in WR.MINOR:
		if m != home and WR.sway_of(m) == home:
			s += HIMAYE
	return s


func daily_income() -> int:
	var k = st()
	# taban 3.000 (9.000 idi), pazar yükseltmesi 2.500 (5.000), ticaret antlaşması 1.500 (3.500); takım maaşı 1.500 (600)
	var inc = 3000 + int(k["upg"].get("pazar", 0)) * 2500
	inc += ticaret_geliri()
	inc += LazyFx.g("ClanPolitics").paylar(Progress.home())   # klanların köy payı: gönlü hoş olan çok verir, küskün olan hiç
	# görevdeki takım tam maaş, köyde bekleyen IDLE_WAGE (2026-12-01 ölçüm: 4 takım boşta günde −3.000, ilgilenmeyen Kage borca giriyordu;
	# görevden dönen takımlar zaten hazineye pay getiriyor) — tests/dbg_treasury.gd
	for sq0 in k["squads"]:
		inc -= SQUAD_WAGE if String(sq0.get("status", "")) == "görevde" else IDLE_WAGE
	inc -= LazyFx.g("KageInvest").upkeep(Progress.home())   # binaların bakımı
	inc += int(k.get("clan_inc", 0))   # klan konularındaki kararlar (dükkân izni, vergi indirimi, maaş...)
	inc += LazyFx.g("KageInvest").income(Progress.home())   # köy yatırımları (pazar sokağı, han, tema yapıları)
	inc += LazyFx.g("WarHome").income_mod(Progress.home(), inc)   # savaşın yükü: yetim bakımı, protestoda kapanan dükkânlar
	return inc


# ================================================================== köy olayları
## Takımın görünen adı ("Takım Reiko" / "Team Reiko")
func tad(sq: Dictionary) -> String:
	return LazyFx.g("Lang").t("Takım %s") % String(sq["name"]).trim_prefix("Takım ")


## Olaylar beklemez: her birinin süresi var (gün). Süre dolunca mektup / festival / afet cevapsız sayılır, baskın ve istilada
## Savunma Komutanı eldeki en güçlü takımı kendi kararıyla gönderir (2026-12-25; "ordu sınırda" yazısı günlerce asılı kalıyordu).
const OLAY_SURE := {"mektup": 4, "festival": 5, "afet": 2, "baskin": 1, "istila": 1}


func _gen_event() -> void:
	var k = st()
	var WR = LazyFx.g("WorldRelations")
	var home := Progress.home()
	var types = ["mektup", "festival", "afet", "baskin"]
	var worst := ""
	for v in GREAT:   # savaştaki ya da düşman köy; antlaşmalı / müttefik köy istila etmez
		if v != home and (WR.at_war(home, v) or (relation(v) <= -40 and WR.treaty(home, v) == "" and WR.pact(home, v) != "ittifak")):
			if worst == "" or relation(v) < relation(worst):
				worst = v
	if worst != "":
		types.append("istila")
	var dost: Array = GREAT.filter(func(v): return v != home and not WR.at_war(home, v))
	if dost.is_empty():
		types.erase("mektup")
	# açıkta bekleyen aynı türden olay varken ikincisi gelmez (12 günde iki ayrı "Bahar Festivali" bekliyordu); mektup farklı köylerden olabilir
	var open_t := (k["events"] as Array).map(func(e): return String(e.get("type", "")))
	types = types.filter(func(x): return x == "mektup" or not x in open_t)
	if types.is_empty():
		return
	var t = types.pick_random()
	var ev = {"id": randi(), "type": t, "son": int(k["day"]) + int(OLAY_SURE[t])}
	var L = LazyFx.g("Lang")
	match t:
		"mektup":
			var v: String = dost.pick_random()
			ev["village"] = v
			ev["title"] = "%s'den diplomatik mektup" % Game.village(v).get("name", v)
			var ks := ["devriye", "sinav"]
			var oteki: Array = GREAT.filter(func(x): return x != home and x != v and not WR.at_war(x, home))
			if not oteki.is_empty():
				ks.append("parsomen")
			ev["k"] = ks.pick_random()
			match String(ev["k"]):
				"devriye":
					ev["text"] = "Ortak sınırımızda bir kaçakçı çetesi türedi. Bir takımınız bizimkilerle birlikte devriyeye çıkarsa ikimiz de rahat uyuruz."
				"sinav":
					ev["text"] = "Bu yılın Chūnin Sınavı'nı köyümüzde yapmak istiyoruz. Geninlerinizi ve masrafın bir bölümünü gönderir misiniz?"
				"parsomen":
					var o: String = oteki.pick_random()
					ev["v2"] = o
					ev["text"] = L.t("%s arşivimizden bir parşömen çaldı ve inkâr ediyor. Sözü iki tarafta da geçen bir Kage'nin hakemliğini istiyoruz.") % WR.vn(o)
		"festival":
			ev["title"] = "Bahar Festivali"
			ev["text"] = "Halk festival istiyor. Masrafı köy karşılarsa moral ve itibar artar."
		"afet":
			ev["title"] = (["Kum fırtınası", "Sel baskını"] if home == "suna" else ["Sel baskını", "Orman yangını"]).pick_random()   # kum fırtınası yalnız çölde
			ev["text"] = "Mahalleler zarar gördü. Yardım ekibi ve para gerekiyor."
		"baskin":
			ev["title"] = "Mezraya haydut baskını"
			ev["text"] = "Köyün dışındaki bir mezra haydutların saldırısı altında."
		"istila":
			ev["village"] = worst
			ev["title"] = "%s ordusu sınırda!" % Game.village(worst).get("name", worst)
			ev["text"] = "Cephe yarıldı. Öncü birlikler köy kapısına ilerliyor." if WR.at_war(home, worst) else "Savaş ilan etmeden sınırı geçtiler. Öncü birlikler köy kapısına ilerliyor."
	k["events"].append(ev)
	LazyFx.g("KageOffice").event_arrived(ev)   # haberi getiren kişi oyuncuyu bulur; olayı makamda kendisi anlatır


## Gün döndü: süresi dolan olaylar kendi sonucunu bulur
func _olay_suresi() -> void:
	var gun := int(st()["day"])
	for ev in (st()["events"] as Array).duplicate():
		if not ev.has("son"):
			ev["son"] = gun + 2   # eski kayıt
		if gun <= int(ev["son"]) or String(ev["type"]) == "darbe":
			continue
		var out := resolve_event(int(ev["id"]), "takim" if String(ev["type"]) in ["baskin", "istila"] else "ret", true)
		Hud.msg("%s — %s" % [LazyFx.g("Lang").t(String(ev["title"])), LazyFx.g("Lang").t(out)], Color(1.0, 0.8, 0.55), 7.0)


func olay_bedeli(ev: Dictionary, choice: String) -> int:
	match String(ev["type"]):
		"mektup":
			return 5000 if (choice == "kabul" and String(ev.get("k", "")) != "devriye") or choice == "arabul" else 0
		"festival":
			return 12000 if choice == "kabul" else 0
		"afet":
			return 15000 if choice == "kabul" else 0
	return 0


## kendi: süre doldu, karar oyuncunun değil (Savunma Komutanı gönderdi / mektup cevapsız kaldı)
func resolve_event(ev_id: int, choice: String, kendi := false) -> String:
	var k = st()
	var L = LazyFx.g("Lang")
	var home := Progress.home()
	var ev = {}
	for e in k["events"]:
		if int(e["id"]) == ev_id:
			ev = e
	if ev.is_empty():
		return ""
	# para yoksa yapılamaz: olay bekler, hazine dolunca yeniden konuşulur
	var cost := olay_bedeli(ev, choice)
	if cost > 0 and int(k["funds"]) < cost:
		return L.t("Hazinede yeterli para yok (%s Ryō gerekiyor, hazinede %s). Karar bekliyor.") % [cost, int(k["funds"])]
	var takim = _hazir_en_guclu()
	if takim == null and not kendi and (choice == "takim" or (choice == "kabul" and String(ev.get("k", "")) == "devriye")):
		return L.t("Hazır takım yok. Karar bekliyor; biri dönünce yine konuşalım.")
	if choice == "kabul" and String(ev["type"]) in ["baskin", "istila"] and not Missions.active().is_empty():
		return L.t("Elinizde yarım bir görev var. Önce onu bitirin ya da bir takım gönderin, Kage-sama.")
	k["events"].erase(ev)
	k["funds"] = int(k["funds"]) - cost
	var out = ""
	if String(ev["type"]) == "darbe":
		out = LazyFx.g("ClanPolitics").resolve(ev, choice)
		add_log("%s: %s" % [ev["title"], out])
		return out
	match [ev["type"], choice]:
		["mektup", "kabul"]:
			var v := String(ev["village"])
			if String(ev.get("k", "")) == "devriye":
				_yola(takim, {"id": randi(), "devriye": v, "title": L.t("%s ile ortak sınır devriyesi") % LazyFx.g("WorldRelations").vn(v), "rank": "C", "client": "Köy", "pay": 0, "diff": 50, "days": 1}, 1.0)
				out = L.t("%s ortak devriyeye çıktı. Dönünce ilişkiler ısınacak.") % tad(takim)
			else:
				change_relation(v, 15)
				out = L.t("Teklif kabul edildi (+15 ilişki, −5.000 Ryō).")
				if String(ev.get("k", "")) == "sinav" or "Chūnin" in String(ev.get("text", "")):   # gerçek etki: sınav bu yıl teklif eden köyde
					ChuninExam.set_host(v, "ortak sınav anlaşması")
					out += " " + L.t("Bu yılın Chūnin Sınavı orada yapılacak.")
		["mektup", "arabul"]:
			var a := String(ev["village"])
			var b := String(ev["v2"])
			var sans := clampf(0.5 + relation(b) / 200.0 + int(k["upg"].get("istihbarat", 0)) * 0.1, 0.15, 0.95)
			if randf() < sans:
				change_relation(a, 12)
				change_relation(b, 8)
				LazyFx.g("WorldRelations").change(a, b, 12)
				out = L.t("%s parşömeni geri verdi; iki köy de hakemliğini unutmayacak (+12, +8 ilişki).") % LazyFx.g("WorldRelations").vn(b)
			else:
				change_relation(a, 3)
				change_relation(b, -5)
				out = L.t("%s suçlamayı kabul etmedi, masadan kalktı (+3, −5 ilişki).") % LazyFx.g("WorldRelations").vn(b)
		["mektup", "yan"]:
			change_relation(String(ev["village"]), 15)
			change_relation(String(ev["v2"]), -15)
			out = L.t("%s'nin yanında durdun; %s bunu yazdı (+15, −15 ilişki).") % [LazyFx.g("WorldRelations").vn(String(ev["village"])), LazyFx.g("WorldRelations").vn(String(ev["v2"]))]
		["mektup", "ret"]:
			change_relation(String(ev["village"]), -8 if kendi else -12)
			out = L.t("Mektup cevapsız kaldı (−8 ilişki).") if kendi else L.t("Teklif reddedildi (−12 ilişki).")
		["festival", "kabul"]:
			Missions._rep(home, 12)
			for sq in k["squads"]:
				sq["morale"] = mini(100, int(sq["morale"]) + 15)
			for c in LazyFx.g("ClanPolitics").clans_of(home):
				LazyFx.g("ClanPolitics").change(home, c, 2, L.t("Bahar Festivali"))
			out = L.t("Festival düzenlendi! Moral ve itibar arttı.")
			LazyFx.g("ClanScene").add_village(home, "toren", "festival")   # meydanda gerçek festival (fener, tezgâh, davul, dans)
		["festival", "ret"]:
			Missions._rep(home, -4)
			out = L.t("Festival iptal edildi. Halk biraz kırgın.")
			LazyFx.g("ClanScene").add_village(home, "protesto", "")
		["afet", "kabul"]:
			Missions._rep(home, 10)
			out = L.t("Yardım ekipleri gönderildi; halk minnettar.")
			LazyFx.g("ClanScene").add_village(home, "teslim", "pirinc")   # yardım ekibi erzak taşır (dünyada görülür)
		["afet", "ret"]:
			Missions._rep(home, -15)
			out = L.t("Yardım gönderilmedi. Halk öfkeli (−15 itibar).")
			LazyFx.g("ClanScene").add_village(home, "protesto", "")
		["baskin", "kabul"], ["istila", "kabul"]:
			_personal_defense(ev)
			out = L.t("Bizzat savunmaya gidiyorsun!")
		["baskin", "takim"], ["istila", "takim"]:
			var ist: bool = String(ev["type"]) == "istila"
			var job := {"id": randi(), "sav": String(ev["type"]), "foe": String(ev.get("village", "")), "rank": "S" if ist else "B", "title": ev["title"], "client": "Köy", "pay": 0,
				"diff": (200 - int(k["upg"].get("savunma", 0)) * 35) if ist else 90, "days": 1}
			if takim == null:
				out = L.t("Köyde hazır takım yoktu.") + " " + _savunma_sonucu(job, false)
			else:
				_yola(takim, job, 0.5)
				out = (L.t("Savunma Komutanı kendi kararını verdi: %s savunmaya çıktı.") if kendi else L.t("%s savunmaya gönderildi.")) % tad(takim)
	add_log("%s: %s" % [ev["title"], out])
	return out


func _personal_defense(ev: Dictionary) -> void:
	var vid = Progress.home()
	var kind = String(ev.get("village", "")) if String(ev.get("village", "")) in ["kumo", "kiri", "iwa", "suna", "konoha"] else "bandit"
	var at = Missions._inside(vid, 0.85, 0.95) if ev["type"] == "istila" else Missions._spot(vid, 250, 600)
	var waves = [5, 6, 7] if ev["type"] == "istila" else [3, 4]
	Missions.accept({"title": ev["title"], "rank": "S" if ev["type"] == "istila" else "B", "village": vid, "giver": "Kage", "brief": ev["text"],
		"hook": "Kage.savunma_bitti", "sav": String(ev["type"]), "foe": String(ev.get("village", "")),
		"steps": [{"kind": "defend", "at": at, "enemy": kind, "waves": waves, "text": "Saldırıyı püskürt."}]})


# ================================================================== Beş Kage Zirvesi
func summit_ready() -> bool:
	# kanon Beş Kage Zirvesi (Demir): yalnız kriz — Akatsuki kuyruklu canavarları toplamaya başlamışsa
	return is_kage() and String(st().get("summit", "none")) == "none" and Orgs.is_hunting() and Orgs.captured().size() >= 2


func start_summit() -> void:
	st()["summit"] = "active"
	LazyFx.g("KageSummit").kriz_cagir()   # aynı masa, aynı salon: gündemin başında birleşik ordu (2026-12-25 oyuncu: "bu zirvede niye oturmuyoruz")


## Eski sürümde kabul edilen "Kage'leri tek tek gez" görevi: görev kalkar, zirve masaya çağrılır
func eski_zirve() -> void:
	if String(Missions.active().get("hook", "")) != "Kage.summit_done":
		return
	Missions._cleanup()
	Game.profile["active_mission"] = {}
	Hud.objective_changed()
	st()["summit"] = "none"
	if is_kage() and Orgs.is_hunting():
		start_summit()


func summit_done(m: Dictionary, ok: bool) -> void:
	if not ok:
		st()["summit"] = "none"
		return
	var votes = int(m.get("flags", {}).get("votes", 0))
	st()["summit"] = "done"
	Orgs.state()["summit"] = true
	var gain = 30 if votes >= 3 else (15 if votes >= 2 else 5)
	for v in GREAT:
		change_relation(v, gain)
	add_log("Beş Kage Zirvesi: %s (ilişkiler +%d)" % ["Müttefik Shinobi Kuvvetleri kuruldu" if votes >= 3 else "kısmi uzlaşı", gain])
	Hud.banner("BEŞ KAGE ZİRVESİ", "Müttefik Shinobi Kuvvetleri kuruldu!" if votes >= 3 else "Kısmi bir uzlaşı sağlandı.", Color(1, 0.8, 0.4))


# ================================================================== köyde görünür değişiklikler
## Kage geliştirmelerinin köydeki karşılığı. 2026-12-27 Discord: "önceki haritanın Kage yapıları yeni haritanın üstünde duruyor":
## eskiden kod kutularıyla köy yarıçapından hesaplanan yerlere (evlerin içine, sur dışına) dikiliyordu. Artık köy yüklüyken boş arsa
## bulunur (KageInvest.find_spot_near), Blender modeli konur, köyle birlikte silinir; yer yoksa konmaz.
const DEKOR := {"savunma": ["kusa2:ks_gozcu", 8.0, 8.0, 2], 
	"hastane": ["konoha2:k2_kamp_cadir_a", 4.6, 3.4, 2], "pazar": ["konoha2:k2_esya_tezgah", 2.8, 1.8, 3]}


func decorate() -> void:
	if Game.profile.is_empty() or not is_kage() or Game.world == null:
		return
	var KI = LazyFx.g("KageInvest")
	var vid = Progress.home()
	var par: Node = KI._village_node(vid)
	if par == null:
		return
	var k = st()
	var sig = str(k["upg"])
	if sig == _decor_sig and is_instance_valid(_decor):
		return
	_decor_sig = sig
	if is_instance_valid(_decor):
		_decor.queue_free()
	var kok := Node3D.new()
	_decor = kok
	kok.name = "KageDecor"
	par.add_child(kok)
	kok.global_transform = Transform3D.IDENTITY
	var v = Game.village(vid)
	var c := Vector2(float(v["x"]), float(v["y"]))
	var VBL = load("res://scripts/world/villages_bl.gd")
	var dolu: Array = []
	for id in DEKOR:
		var t: Array = DEKOR[id]
		var n := int(k["upg"].get(id, 0)) * int(t[3])
		for i in n:
			var o: Vector3
			match id:
				"savunma": o = Game.from_map(c + Vector2.from_angle(TAU * i / n + 0.4) * float(v["r"]) * 0.7)
				"hastane": o = Exams.find_point(["hospital"])
				_: o = Exams.find_point(["mission_board"])
			await get_tree().create_timer(0.3).timeout   # karede bir arsa araması; önceki modelin çarpışması da yerleşsin
			if not is_instance_valid(kok) or kok != _decor or Game.world == null:
				return
			var sp: Dictionary = KI.find_spot_near(vid, o, float(t[1]), float(t[2]))
			if sp.is_empty():
				continue
			var q: Vector3 = Game.from_map(c + Vector2(float(sp["x"]), float(sp["n"])))
			q.y = Game.ground_height(q.x, q.z)
			if dolu.any(func(d): return Vector2(d.x - q.x, d.z - q.z).length() < float(t[1]) + 3.0):
				continue
			dolu.append(q)
			var md: Node3D = VBL._inst(String(t[0]))
			if md == null:
				continue
			for m in md.find_children("*", "MeshInstance3D", true, false):
				if String(m.name).begins_with("uzak"):
					(m as Node3D).visible = false
			kok.add_child(md)
			md.global_transform = Transform3D(Basis(Vector3.UP, PI - deg_to_rad(float(sp["yaw"]))), q)
			var g := StaticBody3D.new()
			md.add_child(g)
			for cs in VBL._col.get(String(t[0]), []):
				var cn := CollisionShape3D.new()
				cn.shape = cs[0]
				cn.transform = cs[1]
				g.add_child(cn)


# ================================================================== güncelleme
func _process(dt: float) -> void:
	if Game.player == null or Game.profile.is_empty() or Game.paused:
		return
	var __k0 := Time.get_ticks_usec()  # HPROF
	_reign_tick(dt)
	if Time.get_ticks_usec() - __k0 > 20000: print("HP _reign_tick(dt) %.0f" % ((Time.get_ticks_usec() - __k0) / 1000.0))  # HPROF
	var __k1 := Time.get_ticks_usec()  # HPROF
	LazyFx.g("ClanPolitics").tick(dt)   # klan bağlılığı, darbe (dünyanın tüm büyük köyleri)
	if Time.get_ticks_usec() - __k1 > 20000: print("HP LazyFx.g('ClanPolitics').tick(dt) %.0f" % ((Time.get_ticks_usec() - __k1) / 1000.0))  # HPROF
	var __k2 := Time.get_ticks_usec()  # HPROF
	LazyFx.g("ClanFolk").tick(dt)       # klan nüfusu: evlilik, doğum, terfi, yaşlılık
	if Time.get_ticks_usec() - __k2 > 20000: print("HP LazyFx.g('ClanFolk').tick(dt) %.0f" % ((Time.get_ticks_usec() - __k2) / 1000.0))  # HPROF
	var __k3 := Time.get_ticks_usec()  # HPROF
	LazyFx.g("KageSummit").tick(dt)     # dönen Kage Zirvesi (köyler sırayla ev sahibi)
	if Time.get_ticks_usec() - __k3 > 20000: print("HP LazyFx.g('KageSummit').tick(dt) %.0f" % ((Time.get_ticks_usec() - __k3) / 1000.0))  # HPROF
	var __k4 := Time.get_ticks_usec()  # HPROF
	LazyFx.g("KageGuard").tick(dt)      # Kage'nin iki koruması (yanından ayrılmaz)
	if Time.get_ticks_usec() - __k4 > 20000: print("HP LazyFx.g('KageGuard').tick(dt) %.0f" % ((Time.get_ticks_usec() - __k4) / 1000.0))  # HPROF
	var __k5 := Time.get_ticks_usec()  # HPROF
	LazyFx.g("KageOrders").tick(dt)     # Akatsuki'nin peşine yollanan jōnin'in dönüşü
	LazyFx.g("KageInvest").tick(dt)     # köy yatırımlarının yapıları (yüklü köyde)
	LazyFx.g("Mulk").tick(dt)           # oyuncunun dükkânları: günlük hesap, kapıdaki haraççılar
	if Time.get_ticks_usec() - __k5 > 20000: print("HP LazyFx.g('KageInvest').tick(dt) %.0f" % ((Time.get_ticks_usec() - __k5) / 1000.0))  # HPROF
	var __k6 := Time.get_ticks_usec()  # HPROF
	LazyFx.g("ClanScene").tick(dt)      # klan kararlarının dünyadaki sahneleri (tören, takım, devriye...)
	if Time.get_ticks_usec() - __k6 > 20000: print("HP LazyFx.g('ClanScene').tick(dt) %.0f" % ((Time.get_ticks_usec() - __k6) / 1000.0))  # HPROF
	var __k7 := Time.get_ticks_usec()  # HPROF
	LazyFx.g("Epithet").tick(dt)        # dünyanın sana taktığı lakap
	if Time.get_ticks_usec() - __k7 > 20000: print("HP LazyFx.g('Epithet').tick(dt) %.0f" % ((Time.get_ticks_usec() - __k7) / 1000.0))  # HPROF
	var __k8 := Time.get_ticks_usec()  # HPROF
	LazyFx.g("Kidnap").tick(dt)         # rehine peşinden yürür, fidye cevapları
	if Time.get_ticks_usec() - __k8 > 20000: print("HP LazyFx.g('Kidnap').tick(dt) %.0f" % ((Time.get_ticks_usec() - __k8) / 1000.0))  # HPROF
	var __k9 := Time.get_ticks_usec()  # HPROF
	LazyFx.g("AkatsukiPanel").tick(dt)  # Akatsuki ortağın takımdaysa yanında yürür
	if Time.get_ticks_usec() - __k9 > 20000: print("HP LazyFx.g('AkatsukiPanel').tick(dt) %.0f" % ((Time.get_ticks_usec() - __k9) / 1000.0))  # HPROF
	var __k10 := Time.get_ticks_usec()  # HPROF
	LazyFx.g("Capture").tick(dt)  # kaçak yakalanma / taşıma / hücre
	if Time.get_ticks_usec() - __k10 > 20000: print("HP LazyFx.g('Capture').tick(dt) %.0f" % ((Time.get_ticks_usec() - __k10) / 1000.0))  # HPROF
	var __k11 := Time.get_ticks_usec()  # HPROF
	WorldAkatsuki.heir_tick(dt)  # Amegakure'nin Rinnegan'lı yetimi (gerçek kişi: tanış, arkadaş ol ya da kehaneti durdur)
	if Time.get_ticks_usec() - __k11 > 20000: print("HP WorldAkatsuki.heir_tick(dt) %.0f" % ((Time.get_ticks_usec() - __k11) / 1000.0))  # HPROF
	var __k12 := Time.get_ticks_usec()  # HPROF
	LazyFx.g("AkaRecruit").tick(dt)  # Akatsuki lideri: Gedō Mazō'nun bulduğu aday (izci, süreli dövüş, takım gönderme)
	if Time.get_ticks_usec() - __k12 > 20000: print("HP LazyFx.g('AkaRecruit').tick(dt) %.0f" % ((Time.get_ticks_usec() - __k12) / 1000.0))  # HPROF
	var __k13 := Time.get_ticks_usec()  # HPROF
	Orgs.anbu_call(dt)                  # oyuncu ANBU iken Kage'den özel emir
	if Time.get_ticks_usec() - __k13 > 20000: print("HP Orgs.anbu_call(dt) %.0f" % ((Time.get_ticks_usec() - __k13) / 1000.0))  # HPROF
	var __k14 := Time.get_ticks_usec()  # HPROF
	LazyFx.g("PlayerOrg").tick(dt)      # kendi örgütün (amacına göre iş, gelir)
	if Game.profile.get("orphan_start", false):
		LazyFx.g("OrphanPath").tick(dt)  # Ame yetiminin çocukluğu: barınak, hayatta kalma işleri, gezgin sennin
	if Time.get_ticks_usec() - __k14 > 20000: print("HP LazyFx.g('PlayerOrg').tick(dt) %.0f" % ((Time.get_ticks_usec() - __k14) / 1000.0))  # HPROF
	var __k15 := Time.get_ticks_usec()  # HPROF
	LazyFx.g("Renown").tick(dt)         # ün: yolda katılmak isteyen / öldürmeye gelen
	if Time.get_ticks_usec() - __k15 > 20000: print("HP LazyFx.g('Renown').tick(dt) %.0f" % ((Time.get_ticks_usec() - __k15) / 1000.0))  # HPROF
	var __k16 := Time.get_ticks_usec()  # HPROF
	_raid_tick(dt)
	if Time.get_ticks_usec() - __k16 > 20000: print("HP _raid_tick(dt) %.0f" % ((Time.get_ticks_usec() - __k16) / 1000.0))  # HPROF
	var __k17 := Time.get_ticks_usec()  # HPROF
	_assist_tick(dt)
	if Time.get_ticks_usec() - __k17 > 20000: print("HP _assist_tick(dt) %.0f" % ((Time.get_ticks_usec() - __k17) / 1000.0))  # HPROF
	if not is_kage():
		if Exams.flags().get("kage_elect", false) and int(p().get("level", 1)) >= 200:
			Exams.flags().erase("kage_elect")
			inaugurate()
		return
	var k = st()
	_ensure_squads()
	_decor_t -= dt
	if _decor_t <= 0.0:
		_decor_t = 2.0
		if not is_instance_valid(_decor):
			decorate()
	k["t"] = float(k["t"]) + dt
	for sq in k["squads"]:
		if sq["status"] == "hazır":
			continue
		sq["busy"] = float(sq["busy"]) - dt
		if float(sq["busy"]) > 0.0:
			continue
		if sq["status"] == "görevde":
			_finish_job(sq)
		else:
			sq["status"] = "hazır"
	if float(k["t"]) >= DAY_LEN:
		k["t"] = 0.0
		k["day"] = int(k["day"]) + 1
		k["funds"] = int(k["funds"]) + daily_income()
		if int(k["funds"]) < 0:   # maaşlar ödenemedi: takımların morali düşer, köy söylenir (hazine eksiye düşüyor ama bedeli yoktu)
			k["funds"] = 0
			for sq in k["squads"]:
				sq["morale"] = maxi(10, int(sq["morale"]) - 8)
			Missions._rep(Progress.home(), -2)
			add_log(LazyFx.g("Lang").t("Hazine boş: ninjaların maaşı ödenemedi. Takımların morali düştü."))
			Hud.msg(LazyFx.g("Lang").t("Hazine boş: maaşlar ödenemedi, takımların morali düşüyor."), Color(1, 0.5, 0.4), 6.0)
		LazyFx.g("KageInvest").day()   # inşaatlar ilerler
		_olay_suresi()
		_gen_requests()
		# makamda bekleyen (olay habercisi + klan sözcüsü) en çok 3 kişi, yeni olay en erken 3 günde bir (2026-11-30 kullanıcı:
		# "dışarı adım atıyorum, içeri giriyorum 10 kişi var; tek tek ya da en çok 3, her an gelmesin")
		var waiting: int = (k["events"] as Array).size() + mini(LazyFx.g("ClanIssues").open_count(Progress.home()), 2)   # dinlenmeyen klanlar köyün olaylarını durdurmasın
		if randf() < 0.45 and waiting < 3 and int(k["day"]) - int(k.get("ev_day", -99)) >= 3:
			k["ev_day"] = int(k["day"])
			_gen_event()
		if summit_ready():
			Hud.msg("Demir Ülkesi'nden davet: Beş Kage Zirvesi! (Kage masası > Olaylar)", Color(1, 0.8, 0.4))
