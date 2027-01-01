extends Node
## Kuyruklu canavarlar yöneticisi (autoload "TailedBeasts"): inler, doğma/silinme, mühürleme,
## jinchūriki durumu, güven (bağ), zihin dünyası. Organizasyonlar için API:
##   player_jinchuriki() -> String, beast_state(id), extract_from_player(), signal beast_sealed(id, how), jinchuriki_changed(id)
const BijuBag := preload("res://scripts/core/biju_bag.gd")   # canavarla bağ

signal beast_sealed(id: String, how: String)
signal jinchuriki_changed(id: String)

## inler (harita x,y). 5 arena + bölgeye uygun yerler (Shukaku çölde, Isobu gölde, Saiken bataklıkta...)
const LAIRS := {
	"shukaku": Vector2(-27000, -14000),
	"isobu": Vector2(10768, -400),     # Konoha'nın doğusundaki deniz kıyısı (2026-12-25: eskiden karanın ortasındaydı)
	"son_goku": Vector2(-26000, 27000),
	"gyuki": Vector2(30000, 29000),
	"matatabi": Vector2(26500, 23500),
	"kokuo": Vector2(15900, -7100),     # açık çayır (eskiden denizin içindeydi)
	"saiken": Vector2(31440, -336),    # Mizu no Kuni bataklığı (2026-12-25: eskiden Kusa'nın dibindeydi)
	"chomei": Vector2(-4500, 17500),    # ormandan çıkarıldı, açık alan
	"kurama": Vector2(-9000, 33000),   # Donmuş Vadi arenası: en büyüğü için açık alan
}
const SPAWN_R := 1800.0
const DESPAWN_R := 2800.0
const MIN_LEVEL := 100

var spawned := {}        # id -> TailedBeast
var warned := {}
var tick = 0.0
var last_missions = -1
var mind: Node3D = null   # zihin dünyası sahnesi
var mind_return := Vector3.ZERO
var host_t := 900.0      # dünya olayı sayacı (gerçek sn)
var host_npcs := {}      # canavar id -> köyde duran jinchūriki karakteri
var host_fights := {}    # canavar id -> o taşıyıcının şu an dövüşen düşman hâli (dövüş sürerken köyde ikinci kopyası doğmaz)

## Dinamik jinchūriki: canavarlar köylerin taşıyıcılarında ("host") ya da inlerinde ("wild") olabilir; zamanla değişir.
## Köyün geleneksel canavarları (başlangıçta çoğunlukla taşıyıcıda):
const HOME_VILLAGE := {"shukaku": "suna", "isobu": "kiri", "saiken": "kiri", "son_goku": "iwa", "kokuo": "iwa",
	"matatabi": "kumo", "gyuki": "kumo", "chomei": "taki", "kurama": "konoha"}
const HOST_GIVEN := ["Hayate", "Rinka", "Sōma", "Akane", "Kairi", "Tōya", "Mizuki", "Raiga", "Fuyu", "Jinpachi", "Sayo", "Kōen", "Nagi", "Ibuki", "Tenma", "Yura"]
const HOST_FAMILY := ["Kazahana", "Mibu", "Kurenai", "Tsuchigumo", "Hōzuki", "Yotsuki", "Sakigake", "Kamizuru", "Shirogane", "Nanase", "Hagane", "Kirigaya"]
const HOST_EVENT_T := 3600.0   # ~saatte bir olay ihtimali (jinchūriki güçlüdür; her gün ölmez, el değiştirmez)


# ------------------------------------------------------------------ profil durumu
func beasts() -> Dictionary:
	var pr = Game.profile
	if pr.is_empty():
		return {}
	if not pr.has("beasts"):
		pr["beasts"] = {}
		for id in LAIRS:
			pr["beasts"][id] = {"state": "wild", "trust": 0.0}
	# eski Raijū jinchūriki kaydı
	# eski sürümde Raijū yenilince "jinchūriki" yapıyordu: gerçek bir kuyruklu canavar yoksa kaldır
	if String(pr.get("jinchuriki", "")) == "raiju":
		pr["jinchuriki"] = ""
		pr["beasts"].erase("raiju")
	if "jinchuriki" in pr.get("skills", []) and String(pr.get("jinchuriki", "")) == "":
		pr["skills"].erase("jinchuriki")
	if not pr.get("hosts_init", false):
		pr["hosts_init"] = true
		_init_hosts(pr["beasts"])
	if not pr.get("beast_free_v", false):
		pr["beast_free_v"] = true   # eski kayıt: oyuncunun bıraktığı canavar "free" kalıp inde hiç doğmuyordu -> inine ("wild")
		for bid in pr["beasts"]:
			if String(pr["beasts"][bid].get("state", "")) == "free":
				pr["beasts"][bid]["state"] = "wild"
	return pr["beasts"]


# ------------------------------------------------------------------ dinamik jinchūriki (köy taşıyıcıları, kaçaklar)
func _new_host(id: String, vid: String, rogue := false) -> Dictionary:
	var lv = randi_range(100, 140)   # kullanıcı: jinchūriki aşırı zayıftı (32-55) -> en az Güç 100
	var used: Array = (Game.profile.get("dead_hosts", []) as Array).duplicate()
	for oid in beasts():
		used.append(String(host_of(oid).get("name", "")))
	var nm := "%s %s" % [HOST_FAMILY.pick_random(), HOST_GIVEN.pick_random()]
	for _t in 40:   # ölmüş ya da şu an canavar taşıyan biriyle aynı ad yok (aynı adam geri dönmüş gibi görünüyordu)
		if not nm in used:
			break
		nm = "%s %s" % [HOST_FAMILY.pick_random(), HOST_GIVEN.pick_random()]
	var h := {"name": nm, "village": vid, "rogue": rogue, "level": lv,
		"gender": ["m", "f"].pick_random(), "will": randf(), "since": Aging.clock(), "ctl_v": 2}
	h["control"] = _control_chance(id, lv, float(h["will"])) >= 0.45
	return h


## Kontrol TAŞIYICININ başarısı, canavarın değil (2026-12-07 kullanıcı: "Bee'nin iyi olması diğer ninjaların Gyūki'yi kontrol
## edebileceği anlamına gelmez" — kanon: Bee'den önceki Gyūki taşıyıcıları kontrolü kaybetti). Belirleyen: taşıyıcının gücü, kendi
## iradesi (kişiye özgü "will" 0..1) ve canavarla geçirdiği yıllar (zamanla kontrolü kazanabilir: _host_train). Canavarın huyundan yalnız
## kanonda insana açıkça düşman olan ikisi (Kurama, Shukaku) biraz zorlaştırır.
const HOSTILE := {"kurama": 0.1, "shukaku": 0.1}


func _control_chance(id: String, lv: int, will := 0.5) -> float:
	return clampf(0.15 + (lv - 100) * 0.006 + will * 0.35 - float(HOSTILE.get(id, 0.0)), 0.03, 0.9)


## Kontrolsüz taşıyıcı canavarıyla geçen her oyun yılında kontrolü kazanmayı dener (iradesi ve gücüyle)
func _host_train() -> void:
	for id in beasts():
		var h: Dictionary = host_of(id)
		if h.is_empty():
			continue
		# bağ yıllar içinde güçlenir (iradesi kadar); dost olan canavar kafesini kendisi açar (oyuncuyla aynı kural)
		var bg := host_bond(id, h)
		var by: float = (Aging.clock() - float(h.get("bag_t", Aging.clock()))) / Aging.YEAR
		if not h.has("bag_t") or by >= 1.0:
			h["bag_t"] = Aging.clock()
			if by >= 1.0:
				h["bag"] = clampf(bg + (2.0 + float(h.get("will", 0.5)) * 7.0 - float(HOSTILE.get(id, 0.0)) * 20.0 + BijuBag.koy_keyfi(id, String(h.get("village", ""))) * 8.0) * by, 0.0, 100.0)
				if float(h["bag"]) >= BijuBag.DOST:
					h["control"] = true
		if host_controls(id, h):   # eski kayıt dönüşümü (ctl_v) antrenmandan ÖNCE bir kez: kazanılan kontrol yeniden zarlanmaz (#73)
			continue
		if not h.has("since"):
			h["since"] = Aging.clock()
		var yrs: float = (Aging.clock() - float(h.get("since_try", h["since"]))) / Aging.YEAR
		if yrs < 1.0:
			continue
		h["since_try"] = Aging.clock()
		var w: float = float(h.get("will", 0.5))
		if LazyFx.g("Zincir").birik(h, "kontrol", 0.03 + w * 0.07 + (int(h.get("level", 100)) - 100) * 0.002 - float(HOSTILE.get(id, 0.0)) * 0.3):
			h["control"] = true


## Taşıyıcı canavarını tam kontrol ediyor mu (eski kayıtta alan yoksa addan sabit türetilir: her açılışta aynı)
func host_controls(id: String, h: Dictionary) -> bool:
	if h.is_empty():
		return false
	if not h.has("control") or int(h.get("ctl_v", 1)) < 2:
		# eski kayıt (kontrol canavara göre atılmıştı): taşıyıcının kendisine göre bir kez yeniden belirlenir, addan sabit
		var r := float(absi(hash(String(h.get("name", "")) + id)) % 1000) / 1000.0
		if not h.has("will"):
			h["will"] = float(absi(hash(String(h.get("name", "")) + "#will")) % 1000) / 1000.0
		h["control"] = r < _control_chance(id, int(h.get("level", 100)), float(h["will"]))
		h["ctl_v"] = 2
	return bool(h["control"])


## NPC taşıyıcının canavarıyla bağı (0-100, oyuncuyla aynı ölçek: 60 Bağ Modu, 80 kusursuz): iradesinden ve kontrolünden doğar
func host_bond(id: String, h: Dictionary) -> float:
	if h.is_empty():
		return 0.0
	if not h.has("bag"):
		var c := host_controls(id, h)
		var w := float(h.get("will", 0.5))
		h["bag"] = clampf(55.0 + w * 45.0 if c else 5.0 + w * 35.0 - float(HOSTILE.get(id, 0.0)) * 60.0, 0.0, 100.0)
	return float(h["bag"])


## Yeni ya da eski kayıt: inde duran canavarların bir kısmı köylerin taşıyıcılarına geçer (Kurama hep inde başlar — en büyük av)
func _init_hosts(bs: Dictionary) -> void:
	for id in LAIRS:
		var b: Dictionary = bs.get(id, {})
		if String(b.get("state", "wild")) != "wild" or id == "kurama" or spawned.has(id):
			continue
		if randf() < 0.55:
			b["state"] = "host"
			b["host"] = _new_host(id, HOME_VILLAGE.get(id, "kumo"))
			bs[id] = b


func host_of(id: String) -> Dictionary:
	var b: Dictionary = beasts().get(id, {})
	return b.get("host", {}) if String(b.get("state", "")) == "host" else {}


func _bname(id: String) -> String:
	return String(LazyFx.g("BeastModels").INFO[id]["name"]).split(" — ")[0]


func _vname(vid: String) -> String:
	return String(Game.village(vid).get("name", vid.capitalize()))


func _news(title: String, text: String, col := Color(1, 0.6, 0.35)) -> void:
	if LazyFx.g("HaberAgi").beklet("canavar", text, col, title):
		return
	# ekranı doldurmasın: büyük başlık yok, kısa bir satır; tam metin haber listesinde
	Hud.msg(LazyFx.g("Lang").t("Haber: ") + LazyFx.g("Lang").t(text), col.lerp(Color.WHITE, 0.3), 4.0)
	var pr = Game.profile
	if not pr.has("beast_news"):
		pr["beast_news"] = []
	pr["beast_news"].append(text)
	if pr["beast_news"].size() > 12:
		pr["beast_news"].pop_front()


## Köyünden kaçabilecek taşıyıcılar (Bingo S-rank ve saatlik kaçış olayı ortak süzgeç, inceleme #70): köyünde yaşayan; dost
## kaydı olan (takımdaki dost dahil — kendi dost hayatıyla yaşar), dünya kişisi (kendi hikâyesi WorldPeople'da), şu an sahnede
## dövüşen ya da Bingo'da zaten canlı kaydı olan taşıyıcı seçilmez.
func rogue_candidates() -> Array:
	var out := []
	var FR = LazyFx.g("Friends")
	for id in LAIRS:
		var h: Dictionary = host_of(id)
		if h.is_empty() or h.get("rogue", false) or h.has("friend") or h.has("wp") or host_fighting(id) or Missions.bingo_host_spawned(id):
			continue
		var linked := false
		for fid in FR.all():   # eski kayıt: bağsız ama dost kaydında bu canavarı taşıyan biri (takımda olabilir)
			var f: Dictionary = FR.all()[fid]
			if String(f.get("beast", "")) == id and String(f.get("status", "")) == "" and (bool(f.get("party", false)) or String(f.get("jin_name", f.get("name", ""))) == String(h.get("name", ""))):
				linked = true
				break
		if not linked:
			out.append(id)
	return out


## Bingo Kitabı S-rank kaçak jinchūriki isterse: köyden kaçan bir taşıyıcı (yoksa "")
func take_rogue_host() -> Dictionary:
	var ids = rogue_candidates()
	if ids.is_empty():
		return {}
	var id: String = ids.pick_random()
	var h: Dictionary = host_of(id)
	h["rogue"] = true
	return {"id": id, "host": h}


## Kaçak jinchūriki yenildi: canavar bedeninden fışkırır ve yorgun düşüp diz çöker — mühürlemek için kısa fırsat
func release_from_host(id: String, at: Vector3) -> void:
	var h := free_host(id)
	if not h.is_empty():
		_spawn_freed(id, at, h)


## İnceleme 2026-12-17 (#66): taşıyıcı ölümü + ödül hemen kaydediliyor ama canavar 2.5 sn sonra çıkıyordu; arada kayıt alınınca
## hedef ölü, canavar hâlâ "host" kalıyordu. Kayıt değişikliği hemen (free_host), yalnız görünen fışkırma gecikir; gecikmeli adım
## aynı profilde, aynı serbest kalış anında (free_t) ve canavar hâlâ serbestken çalışır (başka kayıt / profil yüklendiyse hiçbir şey yapmaz).
func release_from_host_later(id: String, at: Vector3, delay := 2.5) -> void:
	var h := free_host(id)
	if h.is_empty():
		return
	var pr: Dictionary = Game.profile
	var ft = beasts().get(id, {}).get("free_t", 0.0)
	get_tree().create_timer(delay).timeout.connect(func():
		if not is_same(Game.profile, pr):
			return
		var b2: Dictionary = beasts().get(id, {})
		if String(b2.get("state", "")) != "wild" or b2.get("free_t", -1.0) != ft:
			return
		_spawn_freed(id, at, h))


## Taşıyıcıdan çıkış kaydı: canavar serbest, taşıyıcı (dost / köylü / dünya kişisi) ölür. Çıkarılan taşıyıcı kaydını döndürür ({} = taşıyıcı yoktu)
func free_host(id: String) -> Dictionary:
	var b: Dictionary = beasts().get(id, {})
	if String(b.get("state", "")) != "host":
		return {}
	var h: Dictionary = b.get("host", {})
	b["state"] = "wild"
	b["free_t"] = Time.get_unix_time_from_system()   # taşıyıcısı yeni öldü: köyler onu hemen yeniden yakalayamaz
	b.erase("host")
	LazyFx.g("BeastTransfer").on_extracted(h, _bname(id), "İçindeki %s bedeninden koptu" % _bname(id), false)   # katil oyuncu (uydurma Bingo katili yok); kanon: canavarı çekilen taşıyıcı ölür (dost / köylü kaydı da)
	return h if not h.is_empty() else {"name": ""}


func _spawn_freed(id: String, at: Vector3, h: Dictionary) -> void:
	if spawned.has(id) and is_instance_valid(spawned[id]):
		return
	var tb = TailedBeast.new()
	tb.setup(id)
	get_tree().current_scene.add_child(tb)
	var p = at + Vector3(randf_range(-6, 6), 0, randf_range(-6, 6))
	p.y = Game.ground_height(p.x, p.z)
	tb.global_position = p
	tb.home = p
	if LazyFx.g("VillageFall").vid_at(p, 1.1) != "":   # köyün içinde koptu: sakinleşince orada gezinmez, köyün dışına yürür
		var kv: Dictionary = Game.village(LazyFx.g("VillageFall").vid_at(p, 1.1))
		var km: Vector3 = Game.from_map(Vector2(float(kv["x"]), float(kv["y"])))
		var dis: Vector3 = (p - km) * Vector3(1, 0, 1)
		dis = dis.normalized() if dis.length() > 1.0 else Vector3.FORWARD
		tb.home = km + dis * (float(kv["r"]) * 1.5 + tb.height * 2.0)
		tb.home.y = Game.ground_height(tb.home.x, tb.home.z)
		tb.roam_goal = tb.home
	spawned[id] = tb
	FX.ring(p + Vector3.UP * 2.0, LazyFx.g("BeastModels").INFO[id]["chakra"], tb.height * 1.2, 1.0)
	FX.aura(tb, LazyFx.g("BeastModels").INFO[id]["chakra"], tb.height * 0.4, Vector3(0, tb.height * 0.4, 0), 3.0)
	if Game.world:
		Game.world.env.add_shake(1.5)
	# kanon: taşıyıcı düşünce canavar bitkin değil öfkeli fışkırır (Gaara / Yugito); boyun eğdirmek için onu da yenmek gerekir
	tb.hp = tb.max_hp * 0.5
	tb._start_fight()
	Hud.banner("%s SERBEST KALDI" % _bname(id).to_upper(), "%s yenildi; canavar bedeninden öfkeyle fışkırdı! Önce onu diz çöktür." % String(h.get("name", "Taşıyıcı")), LazyFx.g("BeastModels").INFO[id]["chakra"])


## Dünya olayları: köyler canavar yakalar, taşıyıcılar kaçar, kaçaklar avlanır, taşıyıcılar kontrolü kaybeder
## Kopmaya en yakın canavar: bağı en zayıf, köyünün hâlinden en mutsuz olan (zar yok)
func _kuskun(id: String) -> float:
	var h: Dictionary = host_of(id)
	return 100.0 - host_bond(id, h) - BijuBag.koy_keyfi(id, String(h.get("village", ""))) * 40.0


func _en_kuskun(l: Array) -> String:
	l.sort_custom(func(a, b): return _kuskun(a) > _kuskun(b))
	return String(l[0])


## Küskün canavar mührü daha çabuk zorlar: mutluysa pay yarıya iner, küskünse iki katına çıkar
func _kopma_payi(l: Array) -> float:
	return 0.007 * clampf(_kuskun(_en_kuskun(l)) / 70.0, 0.5, 2.0)


func _host_events() -> void:
	var bs = beasts()
	var wild = []
	var village_h = []
	var rogue_h = []
	for id in LAIRS:
		var st = String(bs.get(id, {}).get("state", "wild"))
		if st in ["wild", "free"] and not (spawned.has(id) and is_instance_valid(spawned[id])) \
				and Time.get_unix_time_from_system() - float(bs.get(id, {}).get("free_t", 0.0)) > 7200.0:   # serbest kalan canavar 2 saat yeniden yakalanmaz
			wild.append(id)
		elif st == "host":
			(rogue_h if bs[id]["host"].get("rogue", false) else village_h).append(id)
	# her olayın kendi birikimi var: sahipsiz canavar köyleri ava, kontrolsüz taşıyıcı felakete yaklaştırır
	var kontrolsuz: Array = village_h.filter(func(i): return not host_controls(i, bs[i]["host"]))
	if not wild.is_empty() and LazyFx.g("Zincir").genel("canavar_av", 0.2):
		var id: String = wild.pick_random()
		var vid: String = HOME_VILLAGE.get(id, "kumo")   # kendi köyü önce davranır; yıkılmışsa ya da zaten taşıyıcısı varsa taşıyıcısız köy
		if LazyFx.g("VillageFall").down(vid) or village_h.any(func(i): return String(bs[i]["host"].get("village", "")) == vid):
			var bos: Array = ["konoha", "suna", "kiri", "kumo", "iwa"].filter(func(v): return not LazyFx.g("VillageFall").down(v) and not village_h.any(func(i): return String(bs[i]["host"].get("village", "")) == v))
			if not bos.is_empty():
				vid = bos.pick_random()
		bs[id]["state"] = "host"
		bs[id]["host"] = _new_host(id, vid)
		_news("SÖYLENTİ", "%s yakalandı! %s onu yeni jinchūriki'sine mühürledi: %s." % [_bname(id), _vname(vid), bs[id]["host"]["name"]])
	elif not rogue_candidates().is_empty() and LazyFx.g("Zincir").genel("jin_kacis", 0.024):
		var id: String = rogue_candidates().pick_random()   # Bingo S-rank ile ortak süzgeç: dost / dünya kişisi / dövüşen taşıyıcı kaçmaz (dost kendi dost hayatıyla yaşar)
		var h: Dictionary = bs[id]["host"]
		Missions.add_rogue_jinchuriki(id, h)
		_news("KAÇAK JİNCHŪRİKİ", "%s köyünden %s kaçtı; içinde %s var. Bingo Kitabı'na girdi." % [_vname(String(h["village"])), h["name"], _bname(id)], Color(1, 0.4, 0.3))
	elif not rogue_h.is_empty() and LazyFx.g("Zincir").genel("jin_av", 0.027):
		var id: String = rogue_h.pick_random()
		var h: Dictionary = bs[id]["host"]
		if Missions.bingo_host_spawned(id):
			return
		Missions.remove_rogue_jinchuriki(id)
		bs[id]["state"] = "wild"
		bs[id].erase("host")
		LazyFx.g("BeastTransfer").on_extracted(h, _bname(id), "Avcı ninjalarca öldürüldü")
		_news("SÖYLENTİ", "Kaçak jinchūriki %s avcı ninjalarca öldürüldü; %s serbest kalıp inine döndü." % [h["name"], _bname(id)])
	elif not kontrolsuz.is_empty() and LazyFx.g("Zincir").genel("jin_kopma", _kopma_payi(kontrolsuz)):   # kontrol kaybı: çok nadir; tam kontrollü taşıyıcıda olmaz
		var id: String = _en_kuskun(kontrolsuz)
		var h: Dictionary = bs[id]["host"]
		bs[id]["state"] = "wild"
		bs[id].erase("host")
		LazyFx.g("BeastTransfer").on_extracted(h, _bname(id), "İçindeki %s kontrolden çıkıp bedeninden koptu" % _bname(id), false)   # katil yok: yalnız ölüm kaydı (#71)
		_news("SÖYLENTİ", "%s köyünün jinchūriki'si %s canavarın kontrolünü kaybetti; %s köyden kaçıp inine döndü." % [_vname(String(h["village"])), h["name"], _bname(id)], Color(1, 0.45, 0.3))


func beast_state(id: String) -> String:
	return String(beasts().get(id, {}).get("state", "wild"))


func player_jinchuriki() -> String:
	if Game.profile.is_empty():
		return ""
	beasts()
	return String(Game.profile.get("jinchuriki", ""))


## Oyuncunun içinde taşıdığı tüm canavarlar (biri aktif: pelerin/dönüşüm onunla)
func held() -> Array:
	var pr = Game.profile
	if pr.is_empty():
		return []
	if not pr.has("beasts_held"):
		pr["beasts_held"] = []
	var a = String(pr.get("jinchuriki", ""))
	if a != "" and not a in pr["beasts_held"]:
		pr["beasts_held"].append(a)
	return pr["beasts_held"]


## Mühür kabında/parşömeninde tutulan canavarlar
func jarred() -> Array:
	var out = []
	for id in beasts():
		if String(beasts()[id].get("state", "")) == "sealed_jar":
			out.append(id)
	return out


## Taşınan canavarlardan birini aktif yap (pelerin/dönüşüm/canavar topu artık onun)
func set_active(id: String) -> void:
	if not id in held() or id == player_jinchuriki():
		return
	if Game.player and Game.player.combat and Game.player.combat.modes and Game.player.combat.modes.cloak:
		Game.player.combat.modes.cloak.deactivate()
	Game.profile["jinchuriki"] = id
	Hud.msg("Aktif canavar: %s" % _bname(id), LazyFx.g("BeastModels").INFO[id]["chakra"])
	jinchuriki_changed.emit(id)
	Game.save_soon()


## Mühür kabındaki canavarı kendi içine aktar
## Mühür kabındaki canavarı Mangekyō'ya aktar (2026-12-09 kullanıcı: "mühür kabındaki bijuuları mangekyo varsa mangekyoya
## aktarıp summonlama"). Kanon: Obito / Madara kaptaki canavarı Sharingan'la dışarı çekip iradesine bağladı. Kaptan çıkar,
## Mangekyō'ya bağlanır ("MANGEKYŌ'YA BAĞLI"): Bijū Kuchiyose ile çağrılır; Mangekyō kör olsa / kapansa da bağ kalır.
func jar_to_ms(id: String) -> bool:
	if beast_state(id) != "sealed_jar":
		return false
	if not Progress.has_eye("mangekyo"):
		Hud.msg(LazyFx.g("Lang").t("Kaptaki canavarı gözüne bağlamak için Mangekyō Sharingan gerekli."), Color(1, 0.5, 0.45))
		return false
	beasts()[id]["state"] = "ms_bound"
	var pr: Dictionary = Game.profile
	if not pr.has("beast_ms"):
		pr["beast_ms"] = []
	if not id in pr["beast_ms"]:
		pr["beast_ms"].append(id)
	pr["beast_ms_pick"] = id
	Sfx.play("sharingan", null, 0.9)
	Sfx.play("seal", null, 0.6)
	Hud.banner(LazyFx.g("Lang").t("BOYUN EĞDİ"), LazyFx.g("Lang").t("%s mühür kabından çekildi ve Mangekyō'nun iradesine bağlandı. Jutsular (K) > «Bijū Kuchiyose» yuvaya koy; gözler açıkken çağır.") % _bname(id), Color(0.95, 0.15, 0.15))
	LazyFx.g("SpecialSlots").refresh(pr)
	Game.save_soon()
	return true


func transfer_from_jar(id: String) -> void:
	if beast_state(id) != "sealed_jar":
		return
	var tr = float(beasts()[id].get("trust", 0.0))
	beasts()[id] = {"state": "sealed_player", "trust": tr}
	held().append(id)
	if player_jinchuriki() == "":
		Game.profile["jinchuriki"] = id
	if not "jinchuriki" in Game.profile["skills"]:
		Game.profile["skills"].append("jinchuriki")
	Sfx.play("seal", null, 0.6)
	Hud.banner("AKTARILDI", "%s mühür kabından senin içine geçti. (Tab > Kuyruklu Canavarlar: aktif olanı seç)" % _bname(id), LazyFx.g("BeastModels").INFO[id]["chakra"])
	teach_beast_arts()
	jinchuriki_changed.emit(player_jinchuriki())
	Game.save_soon()


func trust(id := "") -> float:
	if id == "":
		id = player_jinchuriki()
	return BijuBag.deger(id)   # 2026-12-25: bağ geri geldi, yaşananlardan ve dileklerden (BijuBag); kontrol yine zihin dünyasında


## Oyuncu bu canavarın chakrasını iç dövüşte (zihin dünyası) kazanıp tam kontrolü aldı mı
func bound(id := "") -> bool:
	if id == "":
		id = player_jinchuriki()
	return id != "" and id == player_jinchuriki() and bool(beasts().get(id, {}).get("unbound", false))


func add_trust(amount: float, id := "") -> void:
	BijuBag.ekle(amount, id)


## Pelerin / chakra modu açıkken öldürmek canavarla birlikte savaşmaktır (BijuBag tartar)
func on_kill(e: Node) -> void:
	BijuBag.on_kill(e)


## Canavarın chakrasından gelen kekkei genkai doğası (Rōshi'nin lavı Son Gokū'dan, Han'ın buharı Kokuō'dan)
const BEAST_NATURE := {"son_goku": "yoton", "kokuo": "futton"}


## Canavara özgü teknikler (learn "beast:<id>"): o canavarın jinchūriki'si olunca ve seviye yetince öğrenilir
func teach_beast_arts() -> void:
	var pr = Game.profile
	if pr.is_empty():
		return
	for bid in held():
		if BEAST_NATURE.has(bid) and not Progress.has_nature(BEAST_NATURE[bid]):
			Progress.awaken_nature(BEAST_NATURE[bid])
			Hud.msg("%s chakrası bedenine karıştı: %s" % [_bname(bid), LazyFx.g("Elements").NAMES.get(BEAST_NATURE[bid], BEAST_NATURE[bid])], LazyFx.g("BeastModels").INFO.get(bid, {}).get("chakra", Color(1, 0.6, 0.3)), 4.0)
	for jid in Data.jutsu:
		var j = Data.jutsu[jid]
		if not j is Dictionary or jid in pr.get("learned", []):
			continue
		var lp = String(j.get("learn", ""))
		if not lp.begins_with("beast:") or not lp.substr(6) in held() or int(pr["level"]) < LazyFx.g("Mastery").guc(j):
			continue
		if String(j.get("need", "")) == "kurama_bound" and not bound(lp.substr(6)):   # Kyūbi Chakra Modu: iç dövüşü kazanınca
			continue
		Progress.learn(jid, false)
		Hud.msg("%s sana öğretti: %s" % [_bname(lp.substr(6)), String(j.get("name", jid))], LazyFx.g("BeastModels").INFO.get(lp.substr(6), {}).get("chakra", Color(1, 0.6, 0.3)))
	# kanon: canavarının chakrasını ele geçiren jinchūriki Bijūdama'yı canavarından öğrenir (Bee → Naruto); kademe şartı tekniğin
	# kendisinde ("beast": pelerin / Chakra / Bağ / Baryon modunda atılır — tam dönüşüm şart değil)
	if Data.jutsu.has("bijudama") and not "bijudama" in pr.get("learned", []):
		for bid in held():
			if bid != "raiju" and bound(bid):
				Progress.learn("bijudama", false)
				Hud.msg("%s sana öğretti: %s (canavar modundayken yuvadan atılır)" % [_bname(bid), String(Data.jutsu["bijudama"].get("name", "Bijūdama"))], LazyFx.g("BeastModels").INFO.get(bid, {}).get("chakra", Color(1, 0.6, 0.3)))
				break


## Doğuştan jinchūriki: yeni karakterin %1 ihtimalle bebekken içine bir canavar mühürlenmiştir (kanon: Naruto, Gaara, Yugito).
## Yalnız dünyada gerçekten serbest olan canavar (inde, taşıyıcısı / kabı / örgütü yok); köyünün geleneksel canavarı daha olası.
## force: test / ortam FORCE_JIN=1 (rastgele serbest canavar) ya da FORCE_JIN=<canavar id>
const BIRTH_CHANCE := 0.01


func free_beasts() -> Array:
	var bs = beasts()
	var out = []
	for id in LAIRS:
		var st = String(bs.get(id, {}).get("state", "wild"))
		if st in ["wild", "free"] and not (spawned.has(id) and is_instance_valid(spawned[id])):
			out.append(String(id))
	return out


func roll_birth_jinchuriki(force := "") -> String:
	if Game.profile.is_empty() or player_jinchuriki() != "":
		return ""
	if force == "":
		force = OS.get_environment("FORCE_JIN")
	if force == "" and randf() >= BIRTH_CHANCE:
		return ""
	var free = free_beasts()
	if free.is_empty():
		return ""
	var id = ""
	if force in free:
		id = force
	else:
		var home = String(Game.profile.get("village", "konoha"))
		var pool = []
		for b in free:
			for i in (4 if String(HOME_VILLAGE.get(b, "")) == home else 1):
				pool.append(b)
		id = String(pool.pick_random())
	make_jinchuriki(id, true)
	Game.profile["jin_birth"] = id
	return id


## Oyun başında, köy afişinden sonra
func birth_banner(id: String) -> void:
	if Game.profile.is_empty() or not id in held():
		return
	Sfx.play("seal", null, 0.6)
	Hud.banner("JİNCHŪRİKİ OLARAK DOĞDUN!", "Doğduğun gece %s içine mühürlendi. Köylüler sana uzaktan bakıyor." % LazyFx.g("BeastModels").INFO[id]["name"], LazyFx.g("BeastModels").INFO[id]["chakra"])
	Hud.msg("Tab > Modlar: pelerini seç, [B] ile aç • mod kapalıyken [B] basılı: zihin dünyası", LazyFx.g("BeastModels").INFO[id]["chakra"], 6.0)


func make_jinchuriki(id: String, quiet := false) -> void:
	var pr = Game.profile
	# birden çok canavar taşınabilir: eskisi serbest kalmaz, yeni gelen aktif olur
	if not id in held():
		held().append(id)
	pr["jinchuriki"] = id
	beasts()[id] = {"state": "sealed_player", "trust": float(beasts().get(id, {}).get("trust", 0.0))}
	if not "jinchuriki" in pr["skills"]:
		pr["skills"].append("jinchuriki")
	teach_beast_arts()
	if not quiet:
		Hud.banner("JİNCHŪRİKİ", "%s artık içinde mühürlü. [B] chakra pelerini (Tab > Modlar) • mod kapalıyken [B] basılı: zihin dünyası%s" % [LazyFx.g("BeastModels").INFO[id]["name"].split(" — ")[0], "  •  Tab > Kuyruklu Canavarlar: aktif olanı seç" if held().size() > 1 else ""], LazyFx.g("BeastModels").INFO[id]["chakra"])
	jinchuriki_changed.emit(id)
	Game.save_soon()


## Organizasyon (Akatsuki tarzı) canavarı söküp alırsa
func extract_from_player() -> String:
	var id = player_jinchuriki()
	if id == "":
		return ""
	beasts()[id]["state"] = "captured_org"
	var hl: Array = held()
	hl.erase(id)
	Game.profile["jinchuriki"] = ""   # önce boşalt: held() aktif canavarı listeye geri ekliyordu (sökülen canavar oyuncuda kalıyordu)
	Game.profile["jinchuriki"] = hl[0] if not hl.is_empty() else ""
	if held().is_empty():
		Game.profile["skills"].erase("jinchuriki")
	if Game.player and Game.player.combat and Game.player.combat.modes:
		var m = Game.player.combat.modes
		if m.cloak:
			m.cloak.deactivate()
	jinchuriki_changed.emit(String(Game.profile["jinchuriki"]))
	return id


# ------------------------------------------------------------------ doğma / silinme
func _process(dt: float) -> void:
	if Game.paused or Game.player == null or Game.world == null:
		return
	tick -= dt
	if tick > 0.0:
		return
	tick = 0.5
	_mind_guard()
	BijuBag.tick(0.5)
	if not Missions.quiet():
		host_t -= 0.5
	if host_t <= 0.0:
		host_t = HOST_EVENT_T * randf_range(0.7, 1.3)
		_host_events()
		_host_train()
	_host_npcs()
	_village_defends(0.5)
	var pp = Game.to_map(Game.player.global_position)
	for id in LAIRS:
		var st = beast_state(id)
		var lair: Vector2 = LAIRS[id]
		var d = pp.distance_to(lair)
		if _lair_hold.has(id) and d >= SPAWN_R:
			_lair_hold.erase(id)   # serbest bırakan inden uzaklaştı: dönüşünde canavar yine inde
		if st == "wild" and not _lair_hold.has(id):
			if d < SPAWN_R + 900.0 and not warned.has(id):
				warned[id] = true
				var lvl = int(Game.profile.get("level", 1))
				Hud.banner("DEVASA BİR CHAKRA", LazyFx.g("Lang").t("Yakında bir Kuyruklu Canavar var: %s%s") % [LazyFx.g("BeastModels").INFO[id]["name"], LazyFx.g("Lang").t("  (Güç %d+ önerilir)") % MIN_LEVEL if lvl < MIN_LEVEL else ""], Color(1, 0.4, 0.3))
			if d < SPAWN_R and not (spawned.has(id) and is_instance_valid(spawned[id])):
				_spawn(id, lair)
		# (uzaklık canavarın bulunduğu yerden: taşıyıcıdan fışkıran canavar inden uzakta olabilir)
		if spawned.has(id) and is_instance_valid(spawned[id]) and pp.distance_to(Game.to_map(spawned[id].global_position)) > DESPAWN_R and not spawned[id].aggro and not spawned[id].subdued:
			spawned[id].queue_free()
			spawned.erase(id)
	_ms_holder_sense()
	# görev tamamlandıkça canavarla bağ güçlenir
	var md: Dictionary = Game.profile.get("missions_done", {})
	var tot = 0
	for k in md:
		tot += int(md[k])
	if last_missions >= 0 and tot > last_missions:
		BijuBag.olay("gorev", float(tot - last_missions))
	last_missions = tot


func _spawn(id: String, lair: Vector2) -> void:
	var b = TailedBeast.new()
	b.setup(id)
	var p = Game.from_map(lair)
	p.y = Game.ground_height(p.x, p.z)
	get_tree().current_scene.add_child(b)
	b.global_position = p
	b.home = p
	spawned[id] = b


## Gözleriyle kuyruklu canavarı emrine almış biri yakınındaysa (sahada, 70 m) kişi başına bir kez "devasa chakra" uyarısı
## (2026-12-14 Discord: haritanın jinchūriki listesinde değiller, yaklaşınca yine de hissedilsin)
func _ms_holder_sense() -> void:
	var pp: Vector3 = Game.player.global_position
	for pid in WorldPeople._active.keys():
		var wr = WorldPeople._active[pid]
		var e = wr.get_ref() if wr is WeakRef else null
		if e == null or not is_instance_valid(e) or warned.has("ms:" + String(pid)):
			continue
		if (e as Node3D).global_position.distance_to(pp) > 70.0:
			continue
		var p: Dictionary = WorldPeople.get_p(String(pid))
		var cl: Array = LazyFx.g("WorldAmbition").ctrl_of(p) if not p.is_empty() else []
		if cl.is_empty():
			continue
		warned["ms:" + String(pid)] = true
		var nm = String(LazyFx.g("BeastModels").INFO.get(String(cl[0]), {}).get("name", cl[0])).split(" — ")[0]
		Hud.banner("DEVASA BİR CHAKRA", LazyFx.g("Lang").t("Yakında, gözleriyle bir Kuyruklu Canavarı emrine almış biri var: %s (%s)") % [String(p.get("name", "?")), nm], Color(1, 0.4, 0.3))


## Mangekyō ile bağlı canavarı müttefik olarak çağır (40 sn); birden çoksa sırayla
var _ms_idx := 0
## Mangekyō ile çağrılabilecek canavarlar: Sharingan'la boyun eğdirdiklerin + Mangekyō / Ebedi Mangekyō varsa mühür kabındakiler
## (kanon: Obito kaptaki / Gedō Mazō'daki canavarları Sharingan'la dışarı çağırıp yönetti)
func ms_pool() -> Array:
	var out: Array = (Game.profile.get("beast_ms", []) as Array).duplicate()
	if Progress.has_eye("mangekyo"):
		for id in jarred():
			if not id in out:
				out.append(id)
	return out


## Oyuncunun serbest bıraktığı canavar (mühür penceresi / Tab menüsü, tek ortak geçiş): inlerin doğma kuralıyla aynı durum
## ("wild": haritada işaretli, inde doğar), 2 saat köylerce yakalanmaz (taşıyıcıdan kopmayla aynı koruma). Bırakıldığı an
## oyuncu inin yanındaysa in, oyuncu uzaklaşana dek boş kalır (gömülen canavarın yerine hemen ikincisi doğmasın).
var _lair_hold := {}


func set_released(id: String) -> void:
	var bs := beasts()
	var b: Dictionary = bs.get(id, {})
	b["state"] = "wild"
	b["free_t"] = Time.get_unix_time_from_system()
	b.erase("ctrl_by")
	b.erase("host")
	bs[id] = b
	_lair_hold[id] = true


## Mangekyō'yla boyun eğdirilmiş ya da mühür kabındaki canavarı serbest bırak (2026-12-03 Discord: bırakmanın yolu yoktu).
## Kanon: Obito'nun Sharingan bağı kalkınca canavar kendi başına kalır; inine döner, yeniden yakalanabilir.
func release_owned(id: String) -> bool:
	var b: Dictionary = beasts().get(id, {})
	var st := String(b.get("state", ""))
	var inside: bool = id in held()
	if not inside and not st in ["ms_bound", "sealed_jar"]:
		return false
	if mind != null or Interiors.inst.inside != "" or Interiors.inst.busy:
		Hud.msg("Canavar buraya sığmaz; önce açık alana çık.", Color(0.9, 0.8, 0.6))
		return false
	if spawned.has(id) and is_instance_valid(spawned[id]):
		Hud.msg("Canavar şu an dışarıda; önce geri dönmesini bekle.", Color(0.9, 0.8, 0.6))
		return false
	# çağrılmış (Bijū Kuchiyose) ya da sırtına binilmiş hâli varsa o da gider: aynı canavar hem inde hem sahada olmasın
	var cl = Game.player.combat.modes.cloak if Game.player and Game.player.combat and Game.player.combat.modes else null
	if cl != null and String(cl.ride_id) == id:
		cl.ride_end(false)
	for n in get_tree().get_nodes_in_group("fighters"):
		if n is TailedBeast and String(n.id) == id and n.ally_owner != null and n.ally_owner == Game.player and not n.dead:
			n.ally_life = 0.0   # bir sonraki karede dağılır
	(Game.profile.get("beast_ms", []) as Array).erase(id)
	if String(Game.profile.get("beast_ms_pick", "")) == id:
		Game.profile.erase("beast_ms_pick")
	if inside:
		_drop_held(id)
	set_released(id)
	_spawn_released(id)
	LazyFx.g("SpecialSlots").refresh(Game.profile)
	Hud.banner("SERBEST", LazyFx.g("Lang").t("%s artık özgür.") % String(LazyFx.g("BeastModels").INFO.get(id, {}).get("name", id)).split(" — ")[0], Color(0.7, 0.9, 1.0))
	Game.save_soon()
	return true


## İçteki canavarın kaydı silinir (örgütün sökmesiyle ortak): başka canavar taşınıyorsa o aktif olur, pelerin kapanır
func _drop_held(id: String) -> void:
	var pr: Dictionary = Game.profile
	var was := String(pr.get("jinchuriki", "")) == id
	var hl: Array = held()
	hl.erase(id)
	if not was:
		return
	pr["jinchuriki"] = ""   # önce boşalt: held() aktif canavarı listeye geri ekliyor
	pr["jinchuriki"] = hl[0] if not hl.is_empty() else ""
	if hl.is_empty():
		pr["skills"].erase("jinchuriki")
	if Game.player and Game.player.combat and Game.player.combat.modes and Game.player.combat.modes.cloak:
		Game.player.combat.modes.cloak.deactivate()
	jinchuriki_changed.emit(String(pr["jinchuriki"]))


## Bırakılan canavar hemen oyuncunun önünde, gövdesi ona değmeyecek uzaklıkta belirir (2026-12-19: "olduğu yere bıraksın")
func _spawn_released(id: String) -> void:
	beasts()[id].erase("unbound")   # bağ koptu: yeniden mühürlenirse kontrol yeniden kazanılır
	var pl = Game.player
	var b = TailedBeast.new()
	b.setup(id)
	get_tree().current_scene.add_child(b)
	var p: Vector3 = pl.global_position + pl.face_dir() * (float(b.height) * 0.6 + 8.0)
	p.y = Game.ground_height(p.x, p.z)
	b.global_position = p
	b.home = p
	spawned[id] = b
	FX.ring(p + Vector3.UP * 2.0, LazyFx.g("BeastModels").INFO[id]["chakra"], b.height * 1.2, 1.0)
	if Game.world:
		Game.world.env.add_shake(1.2)
	Sfx.play("roar", p, 0.7)


## Çağrılacak canavar (menüden seçilir); seçili değilse / artık yoksa sırayla
func ms_pick() -> String:
	var lst = ms_pool()
	if lst.is_empty():
		return ""
	var pk = String(Game.profile.get("beast_ms_pick", ""))
	if pk in lst:
		return pk
	var id = String(lst[_ms_idx % lst.size()])
	_ms_idx += 1
	return id


func summon_ms_beast(c: Node3D) -> bool:
	var id = ms_pick()
	if id == "":
		return false
	for n in get_tree().get_nodes_in_group("fighters"):
		if n is TailedBeast and n.ally_owner == c:
			n.ally_life = 0.0   # eskisi geri döner
	var b = TailedBeast.new()
	b.setup(id)
	var p = Missions.open_ground(c.global_position + c.face_dir() * 18.0, 20.0)
	get_tree().current_scene.add_child(b)
	b.global_position = p
	b.home = p
	b.make_ally(c, 40.0)
	b.rig.scale = Vector3.ONE * 0.05
	b.rig.create_tween().tween_property(b.rig, "scale", Vector3.ONE, 0.7).set_trans(Tween.TRANS_BACK)
	FX.smoke_puff(p + Vector3.UP * b.height * 0.5, b.height * 0.5, 60)
	if Game.world:
		Game.world.env.add_shake(1.2)
	Sfx.play("roar", p, 0.7)
	Hud.banner("BİJŪ KUCHİYOSE", "%s Sharingan'ın emrinde! (40 sn)  •  Yanına gidip [F]: bin ve kendin yönet" % LazyFx.g("BeastModels").INFO[id]["name"].split(" — ")[0], LazyFx.g("BeastModels").INFO[id]["chakra"])
	return true


## F: Mangekyō ile çağrılmış kendi canavarına bin / in (BeastCloak.ride_start). Yakında canavar yoksa false (F başka işe gider).
func ride_toggle(pl) -> bool:
	if pl == null or not pl.combat or not pl.combat.modes or pl.combat.modes.cloak == null:
		return false
	var cl = pl.combat.modes.cloak
	if cl.ride_id != "":
		cl.ride_end(true)
		return true
	# 2026-12-03 Discord: çağrılan hayvanın sırtındayken canavara da biniliyordu (canavar hayvanın üstünde, sen canavarın)
	if pl.has_meta("riding") and is_instance_valid(pl.get_meta("riding")):
		return false   # F hayvandan inmeye gider
	for n in get_tree().get_nodes_in_group("fighters"):
		if n is TailedBeast and n.ally_owner == pl and not n.dead and n.global_position.distance_to(pl.global_position) < float(n.height) * 0.6 + 8.0:
			cl.ride_start(n)
			return true
	return false


## Dünya haritası için: canavarların bilinen yerleri
## Canavarın ŞU AN bulunduğu gerçek yer (hedef oku için; 2026-12-14 kullanıcı: "gittiğin hedef orada olmuyor"):
## sahnedeyse kendisi; inde ise ini; köyün taşıyıcısındaysa o kişi (sahnedeyse) ya da köyünün antrenman alanı;
## kaçak taşıyıcıdaysa Bingo'daki saklanma yeri. Ulaşılamıyorsa (mühürlü / örgütte) Vector3.INF
func where_is(id: String) -> Vector3:
	if spawned.has(id) and is_instance_valid(spawned[id]):
		return spawned[id].global_position
	if host_fighting(id):
		return (host_fights[id] as Node3D).global_position   # taşıyıcı dövüşüyor: ok köydeki eski yerini değil kendisini gösterir
	var st = beast_state(id)
	if st in ["wild", "free"]:
		return Game.from_map(LAIRS[id]) if LAIRS.has(id) else Vector3.INF
	if st == "host":
		var npc = host_npcs.get(id)
		if npc != null and is_instance_valid(npc):
			return npc.global_position
		for e in Missions._bingo()["list"]:
			if String(e.get("beast", "")) == id and String(e.get("status", "")) == "alive":
				var bp = Missions._bb_spawned.get(int(e["id"]))
				if bp != null and not (bp as Array).is_empty() and is_instance_valid(bp[0]):
					return bp[0].global_position
				return Game.from_map(Vector2(e["hide"][0], e["hide"][1]))
		var h: Dictionary = host_of(id)
		var vid = String(h.get("village", ""))
		if vid != "" and not Game.village(vid).is_empty():
			var gy: Dictionary = LazyFx.g("HaberAgi").yer(id, h)   # köyünde ya da yolda (gezer)
			return Vector3(float(gy["x"]), Game.ground_height(float(gy["x"]), float(gy["z"])), float(gy["z"]))
	return Vector3.INF


func lair_markers() -> Array:
	var out = []
	for id in LAIRS:
		if beast_state(id) == "wild":
			out.append({"id": id, "name": LazyFx.g("BeastModels").INFO[id]["name"], "x": LAIRS[id].x, "y": LAIRS[id].y})
	return out


# ------------------------------------------------------------------ ortak: Kuyruklu Canavar Topu
func fire_ball(owner_f: Node3D, from: Vector3, dir: Vector3, size: float, col: Color, dmg: float, spd := 70.0, bid := "") -> Projectile:
	var BL = load("res://scripts/actors/beast_bl.gd")
	var own: bool = bid != "" and BL.fx_has(bid, "bijudama_shot")   # canavarın kendi Bijūdama'sı (Blender: top, iz, patlama)
	var pr = Projectile.new()
	pr.shooter = owner_f
	pr.vel = dir.normalized() * spd
	pr.radius = maxf(1.2, size)
	pr.life = 12.0   # dev canavar uzağa (zemine) atar: 5 sn yetmeyip top havada sönüyordu
	pr.blockable = false
	pr.info = {"dmg": dmg, "knock": 40.0, "launch": 14.0, "kind": "heavy", "hitstop": 0.15}
	# anime Bijūdama (BijudamaFX): koyu girdaplı top, atışta şok halkaları + iz, çarpınca parlama + kubbe + dev zemin halkası
	if not own:
		var vis = LazyFx.g("BijudamaFX").ball(maxf(1.0, size * 2.0))
		pr.add_child(vis)
	var nuk: bool = size >= 4.0   # tam canavarın topu (pelerindeki küçük toplar değil): 2026-12-30 oyuncu + kullanıcı, nükleer gibi olsun
	if nuk:
		dmg *= 1.6
		pr.info["dmg"] = dmg
	var boom = maxf(8.0, size * (16.0 if nuk else 6.5))   # 2027-01-01 oyuncu: alan büyüsün (canavar %30 küçüldü, top da küçülmüştü)   # 2026-12-18 kullanıcı: "koskoca Bijūdama küçücük alanı etkiliyor" (eskiden 6 kat; 8.5 fazla geldi)
	pr.on_hit = func(pos: Vector3, _t: Node3D) -> void:
		if own:
			var gp := Vector3(pos.x, Game.ground_height(pos.x, pos.z), pos.z)
			BL.fx(bid, "bijudama_blast", gp if absf(pos.y - gp.y) < boom * 0.5 else pos, Vector3(dir.x, 0.0, dir.z), 1.0, boom / (48.0 * BL.fx_k(bid, 1.0)))
		else:
			LazyFx.g("BijudamaFX").explode(pos, boom)
		var sahip = owner_f if is_instance_valid(owner_f) else null
		if sahip == null:
			return
		Combat.hit_sphere(sahip, pos, boom, {"dmg": dmg * 0.6, "knock": 44.0, "launch": 16.0, "kind": "heavy", "attacker": sahip}, pr.hit_list)
		if nuk and Game.world and Game.player and Game.player.global_position.distance_to(pos) < 700.0:
			Game.world.env.add_shake(2.2)
			Game.world.env.screen_flash(0.35)
	get_tree().current_scene.add_child(pr)
	pr.global_position = from
	if own:
		BL.fx(bid, "bijudama_shot", from, dir, 1.0, size / (7.0 * BL.fx_k(bid, 1.0)), pr, true)   # top toplanmadaki boyunda (eskiden yarısıydı)
	else:
		LazyFx.g("BijudamaFX").launch(from, dir.normalized(), maxf(1.0, size * 2.0), pr)
	Sfx.play("roar", from, 0.7)
	return pr


## Dev canavarın adımı: bastığı yerdeki bina yıkılır, ağaç devrilir (kişilere hasar yok; onu pençe / tekme verir)
func ez(kim: Node3D, at: Vector3, boy: float) -> void:
	WorldDamage.impact(Vector3(at.x, Game.ground_height(at.x, at.z) + 1.0, at.z), boy * 0.16, {"dmg": 90.0, "kind": "heavy", "attacker": kim})


# ------------------------------------------------------------------ etkileşimler (Progress.interact yönlendirir)
func interact(it: Dictionary) -> void:
	match String(it.get("kind", "")):
		"beast_seal":
			_seal_dialog(it.get("beast"))
		"jubi_revive":
			LazyFx.g("WorldJubi").player_revive(it)
		"beast_talk":
			_mind_dialog()
		"mind_exit":
			exit_mindscape()


func _seal_dialog(b) -> void:
	if b == null or not is_instance_valid(b):
		return
	if String(b.id) == "jubi":   # On Kuyruk kaba / bedene sığmaz: kendi penceresi
		LazyFx.g("WorldJubi").seal_dialog(b)
		return
	var pl = Game.player
	# kanon: canavarı ancak canavar mühürü bilen mühürler (Minato, Kushina, Akatsuki); chakra bedeli kuyruk sayısıyla büyür
	var can_seal: bool = LazyFx.g("BeastTransfer").can_seal_beast()
	var cost = 40.0 + 12.0 * float(b.num)
	var nm = String(b.display_name).split(" — ")[0]
	var opts = []
	# 2026-12-17 inceleme: chakra yetmese de pencere açılır (bedava «Serbest bırak» hep seçilebilir); bedelli her seçenek
	# kendi bedelini seçildiği an denetler (Mangekyō yolu mühür bilmeyende bedelsiz geçiyor, chakra eksiye düşüyordu)
	if not can_seal:
		Hud.msg("Kuyruklu canavar mühürlemeyi bilmiyorsun (Shiki Fūjin, Shishō Fūin, Hakke no Fūin Shiki, Bijū Fūin, Genryū Kyū Fūjin ya da Uzumaki mühürleri).", Color(1, 0.6, 0.4))
	if can_seal:
		opts.append({"label": "İçime mühürle — Jinchūriki ol", "tip": "Canavar seninle yaşar: chakra pelerini, dönüşüm, Kuyruklu Canavar Topu. Zihin dünyasında onu yenene dek kontrolü kaybedebilirsin.", "cb": func():
			if _pay_seal(pl, b, cost):
				_finish_seal(b, "player")})
	if can_seal:
		opts.append({"label": "Mühür kabına hapset", "tip": "Büyük ödül; canavar kabda saklanır, dilediğinde Tab > Kuyruklu Canavarlar'dan içine aktarabilirsin.", "cb": func():
			if _pay_seal(pl, b, cost):
				_finish_seal(b, "jar")})
	if Progress.has_eye("mangekyo"):
		opts.append({"label": "Sharingan ile boyun eğdir (Mangekyō)", "tip": "Canavar iradeni taşır: sonra jutsu yuvasından «Bijū Kuchiyose» ile savaşa çağırırsın (gözler açıkken).", "cb": func():
			if _pay_seal(pl, b, cost):
				_finish_seal(b, "ms")})
	opts.append({"label": "Serbest bırak", "tip": "Canavar inine döner; bağ kurmaz, onu yeniden bulup yenebilirsin.", "cb": func(): _finish_seal(b, "free")})
	# Discord 2026-12-14: kavanoz / jinchūriki seçeneği neden yok — şart pencerenin kendisinde yazsın (bildirim gözden kaçıyordu)
	var body: String = Lang.t("Canavar diz çökmüş, chakrası dağılıyor. Ne yapacaksın?")
	if not can_seal:
		body += "\n\n" + Lang.t("Mühür kabına hapsetmek ya da içine mühürlemek için bir canavar mühürleme tekniği gerekir (Shiki Fūjin, Shishō Fūin, Hakke no Fūin Shiki, Bijū Fūin, Genryū Kyū Fūjin ya da Uzumaki mühürleri).")
	if opts.size() > 1 and pl.chakra < cost:
		body += "\n\n" + Lang.t("Mühürlemek için %d chakra gerekli! (C basılı: chakra topla)") % int(cost)
	Hud.dialog("%s — Mühürleme" % nm, body, opts)


## Bedelli mühür seçeneği: chakra seçildiği an denetlenir (pencere açıkken chakra değişebilir); yetmezse hiçbir şey olmaz
func _pay_seal(pl, b, cost: float) -> bool:
	if pl == null or not is_instance_valid(pl) or b == null or not is_instance_valid(b):
		return false
	if float(pl.chakra) < cost:
		Hud.msg(Lang.t("Mühürlemek için %d chakra gerekli! (C basılı: chakra topla)") % int(cost), Color(0.6, 0.8, 1))
		return false
	pl.chakra -= cost
	return true


func _finish_seal(b, how: String) -> void:
	if b == null or not is_instance_valid(b):
		return
	var id: String = b.id
	var pr = Game.profile
	Sfx.play("seal", Game.player.global_position, 0.6)
	match how:
		"player":
			b.absorbed_into(Game.player)   # ruhu emilerek içine çekilir
			make_jinchuriki(id)
		"jar":
			b.sealed_away(null)
			beasts()[id]["state"] = "sealed_jar"
			Progress.add_xp(4000 + 800 * int(LazyFx.g("BeastModels").INFO[id]["num"]))
			Progress.add_ryo(20000 + 5000 * int(LazyFx.g("BeastModels").INFO[id]["num"]))
			var lg = LazyFx.g("Gear").random_legendary()
			if lg != "":
				LazyFx.g("Gear").grant(pr, lg)
				Hud.msg("Efsanevi ödül: %s" % LazyFx.g("Gear").item(lg).get("name", lg), Color(1, 0.8, 0.3))
			Hud.banner("MÜHÜRLENDİ", "%s mühür kabına hapsedildi. İstersen sonra kendi içine aktarabilirsin: Tab > Kuyruklu Canavarlar" % LazyFx.g("BeastModels").INFO[id]["name"], Color(1, 0.8, 0.4))
		"ms":
			b.sealed_away(null)
			beasts()[id]["state"] = "ms_bound"
			if not pr.has("beast_ms"):
				pr["beast_ms"] = []
			if not id in pr["beast_ms"]:
				pr["beast_ms"].append(id)
			pr["beast_ms_pick"] = id
			LazyFx.g("SpecialSlots").refresh(pr)   # «Bijū Kuchiyose» hemen Jutsular listesine girsin (2026-12-16 Discord: zapt edince gelmiyordu)
			Hud.banner("BOYUN EĞDİ", "%s Mangekyō'nun iradesine bağlandı. Jutsular (K) > «Bijū Kuchiyose» yuvaya koy; gözler açıkken çağır." % LazyFx.g("BeastModels").INFO[id]["name"].split(" — ")[0], Color(0.95, 0.15, 0.15))
		"free":
			set_released(id)
			Progress.add_xp(2500)
			b.subdued = false
			b._end_fight()
			b.dead = true
			var tw = b.create_tween()
			tw.tween_property(b, "global_position", b.global_position + Vector3.DOWN * b.height * 1.2, 4.0)
			tw.tween_callback(b.queue_free)
			Interact.items.erase(b.seal_item)
			Hud.banner("SERBEST", "%s sana uzun uzun baktı ve toprağa gömülüp kayboldu." % LazyFx.g("BeastModels").INFO[id]["name"].split(" — ")[0], Color(0.8, 0.9, 1))
	beast_sealed.emit(id, how)
	spawned.erase(id)
	Game.save_soon()


# ------------------------------------------------------------------ zihin dünyası (kafes, kanalizasyon)
## Güvenlik ağı: zihin dünyası açıkken oyuncu koridorun dışına / altına düştüyse girişe geri konur; dünyaya kadar düşmüşse
## (eski kayıt / ışınlanma) zihin dünyası kapanır ve güçler geri gelir (Discord 2026-11-29: "platformdan düştüm, güç kullanamıyorum")
func _mind_guard() -> void:
	if mind == null:
		return
	if not is_instance_valid(mind):
		mind = null
		return
	if not mind.has_meta("arrived"):
		return
	var pp: Vector3 = Game.player.global_position
	var mp: Vector3 = mind.global_position
	if pp.y < mp.y - 200.0:
		Interact.items.erase(mind.talk_item)
		Interact.items.erase(mind.exit_item)
		_rain(true)
		if Game.player.cam:
			Game.player.cam.environment = null
		mind.queue_free()
		mind = null
		if pp.y > mind_return.y + 60.0:
			Game.player.respawn(mind_return)   # hâlâ havada düşüyorsa (7000 m) zihne girdiği yere geri konur: dakikalarca düşüş / kilit yok
		return
	var lp: Vector3 = pp - mp
	if mind.get("_arena") != null:   # kontrol dövüşünün geniş arenası (Mindscape.build_arena)
		var al: Vector3 = pp - mind.arena_center()
		if Vector2(al.x, al.z).length() < mind.ARENA_R * 8.0:
			if al.y < -6.0:   # arenada zeminin altına düştü: arenaya geri (koridora değil)
				var keep_hp: float = Game.player.hp
				Game.player.respawn(Vector3(pp.x, mind.arena_center().y + 1.0, pp.z))
				Game.player.hp = keep_hp
			return
	if lp.y < -6.0 or absf(lp.x) > 24.0 or lp.z > 68.0 or lp.z < -66.0:
		Game.player.respawn(mind.spawn_point())


func enter_mindscape() -> void:
	var id = player_jinchuriki()
	if id == "" or mind != null:
		return
	var pl = Game.player
	mind_return = pl.global_position
	mind = LazyFx.g("Mindscape").new()
	mind.beast_id = id
	mind.position = Vector3(0, 7000, 0)
	get_tree().current_scene.add_child(mind)
	Interact.add(mind.talk_item)
	Interact.add(mind.exit_item)
	_fade(func():
		pl.respawn(mind.spawn_point())
		mind.set_meta("arrived", true)   # güvenlik ağı ancak oyuncu vardıktan sonra (kararma süresince oyuncu hâlâ yerde)
		if pl.cam:
			pl.cam.environment = LazyFx.g("Mindscape").env()   # göksüz karanlık kanalizasyon (kanon)
			Game.world.env.refresh_look()   # parlaklık ayarı burada da geçerli
		_rain(false))
	Hud.banner("ZİHİN DÜNYASI", "Kafese yaklaş ve [F] ile konuş. Çıkmak için arkadaki ışığa git.", Color(0.6, 0.8, 0.9))


func exit_mindscape() -> void:
	if mind == null:
		return
	var pl = Game.player
	Interact.items.erase(mind.talk_item)
	Interact.items.erase(mind.exit_item)
	_fade(func():
		pl.respawn(mind_return)
		if pl.cam:
			pl.cam.environment = null
		_rain(true)
		if mind:
			mind.queue_free()
		mind = null)


func _rain(on: bool) -> void:
	if Game.world and Game.world.env and Game.world.env.rain:
		Game.world.env.rain.visible = on
	if Game.world and Game.world.env and is_instance_valid(Game.world.env.clouds_bl):   # zihin dünyasında gök yok: dünyanın bulutları dövüş alanında görünüyordu
		Game.world.env.clouds_bl.visible = on


func _fade(mid: Callable) -> void:
	var cl = CanvasLayer.new()
	cl.layer = 90
	add_child(cl)
	var r = ColorRect.new()
	r.color = Color(0, 0, 0, 0)
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cl.add_child(r)
	var tw = r.create_tween()
	tw.tween_property(r, "color:a", 1.0, 0.45)
	tw.tween_callback(mid)
	tw.tween_property(r, "color:a", 0.0, 0.6)
	tw.tween_callback(cl.queue_free)


const LINES := {
	"kurama": ["Kafesin önünde ne arıyorsun, velet?", "Gücümü istiyorsan önce bana kim olduğunu göster.", "İnsanların nefreti... hepsini hissedebiliyorum."],
	"shukaku": ["Uyu da kontrolü bana bırak, hehehe!", "Kum her şeyi örter... seni de.", "Beni rahatsız etmesen iyi edersin!"],
	"matatabi": ["Alevlerim seni yakmaz, eğer bana saygı duyarsan.", "Sakin ol. Kediler sabırlıdır."],
	"isobu": ["...Ben... kalabalıktan hoşlanmam.", "Su sakin olduğunda derinlik görünür."],
	"son_goku": ["Ben Su Bilgesi Son Gokū'yum! Bana adımla seslen!", "Lavım kadar sıcak bir yüreğin var mı bakalım?"],
	"kokuo": ["Buharım öfkemi değil, gücümü taşır.", "Sessizce gözlemliyorum seni."],
	"saiken": ["Hey hey, kavga etmeyelim, olur mu?", "Sümüğüm zararsız... düşmanlarına değil ama!"],
	"chomei": ["Kanatlarım seni uçurur, şansın varsa!", "Bugün şanslı bir gün, değil mi?"],
	"gyuki": ["Yo! Ritmi hisset, birlikte vuralım!", "Bir canavar ve bir ninja: iyi bir ikili oluruz."],
	"raiju": ["Gökgürültüsü... içinde kükrüyor."],
}


func _mind_dialog() -> void:
	var id = player_jinchuriki()
	var b: Dictionary = beasts().get(id, {})
	var nm = LazyFx.g("BeastModels").INFO.get(id, {}).get("name", id).split(" — ")[0]
	var bound_ok := bool(b.get("unbound", false))
	# kontrol: zihin dünyasında yenersin ya da güven 80 olunca kafesi kendisi açar. Konuşmak güven vermez, ne düşündüğünü söyler.
	# Her cevap penceresinde "Geri dön" durur (oyuncu zihin dünyasında mahsur kalmasın)
	var L = LazyFx.g("Lang")
	var g := BijuBag.deger(id)
	var back := [{"label": "Devam", "cb": func(): _mind_dialog()}, {"label": "Geri dön", "cb": func(): exit_mindscape()}]
	var opts = []
	opts.append({"label": "Geri dön", "tip": "Zihin dünyasından çık.", "cb": func(): exit_mindscape()})
	if not bound_ok and g >= BijuBag.DOST:
		opts.append({"label": "Kafesi birlikte açın", "tip": "Sana güveniyor: savaşmadan tam kontrol.", "cb": func():
			b["unbound"] = true
			teach_beast_arts()
			Sfx.play("roar", null, 1.0, 0.9)
			Hud.banner("KAFES AÇILDI", L.t("%s kapıyı içeriden itti. Artık onu tutan bir mühür yok, yanında duran bir ortağın var.") % nm, BijuBag.renk(id))
			Game.save_soon()
			Hud.dialog(nm, BijuBag.konusma(id), back)})
	opts.append({"label": "Konuş", "tip": "Hakkında ne düşündüğünü söyler. Güven konuşmayla değil, yaşananlarla gelir.", "cb": func():
		Hud.dialog(nm, L.t(String(LINES.get(id, LINES["kurama"]).pick_random())) if g < 40.0 and randf() < 0.5 else BijuBag.konusma(id), back)})
	var dk := BijuBag.dilek(id)
	if not dk.is_empty():
		if String(dk["tur"]) == "ad":
			opts.append({"label": "Ona adıyla seslen", "tip": "Gerçek adını biliyor musun?", "cb": func(): _ad_sor(id, nm, back)})
		opts.append({"label": "Bunu yapamam", "tip": "Dileğini geri çevir: biraz kırılır, sonra başka bir şey ister.", "cb": func():
			BijuBag.reddet(id)
			Hud.dialog(nm, L.t("Tahmin etmiştim."), back)})
	elif g < BijuBag.TAM:
		opts.append({"label": "Benden ne istiyorsun?", "tip": "Bir dileğini söyler. Güveni en çok dilekleri yerine getirmek artırır.", "cb": func():
			var cv: String = BijuBag.sor(id)
			if cv == "":
				_mind_dialog()
			else:
				Hud.dialog(nm, cv, back)})
	opts.append({"label": "Gücünü iste", "tip": "Chakran dolar. Sana saygı duyuyorsa (güven 40) arada bir gönülden verir ve yaralarını da kapatır; yoksa zorla almış olursun, güveni düşer.", "cb": func():
		Hud.dialog(nm, BijuBag.guc_iste(id), back)})
	if not bound_ok:
		var MB = load("res://scripts/world/mind_battle.gd")
		var why: String = MB.can_try(id)
		opts.append({"label": "Kontrol için savaş", "tip": "Kafesin ardındaki canavarla dövüş (Kurama'da önce kılığına girmiş nefretin), sonra chakrasını kafesten çek. Yenersen kontrol sende; kaybedersen güveni düşer ve bir süre deneyemezsin.", "cb": func():
			if why.begins_with("wait:"):
				Hud.dialog(nm, L.t("Hâlâ yaralısın... (%s dakika sonra tekrar dene)") % why.substr(5), back)
				return
			var mbn = MB.new()
			mind.add_child(mbn)
			mbn.start(id, mind)})
	var yz: String = L.t("Kafesin ardından devasa gözler sana bakıyor." if not bound_ok else "Kafesin kapısı açık. Devasa gözler sana bakıyor.")
	yz += "\n\n" + L.t("Güven: %d — %s") % [int(g), L.t(BijuBag.kademe_adi(g))]
	if not dk.is_empty():
		yz += "\n«" + BijuBag.dilek_soz(id) + "»\n" + BijuBag.dilek_yazi(id)
	elif g < BijuBag.TAM:
		yz += "\n" + BijuBag.dilek_durumu(id)
	if dk.is_empty() and not bound_ok:
		yz += "\n" + L.t("Kontrol için onu burada yenmeli ya da güvenini kazanmalısın." if g < BijuBag.DOST else "Kapıyı birlikte açmanızı bekliyor.")
	Hud.dialog(nm, yz, opts)


## "Bana adımla seslen" dileği: doğru ad güven kazandırır, unvanla seslenmek geri çevirmek sayılır
func _ad_sor(id: String, nm: String, back: Array) -> void:
	var L = LazyFx.g("Lang")
	var adlar := [nm, "Yonbi", "Enkō no Ō"]
	adlar.shuffle()
	var o := []
	for a in adlar:
		var dogru: bool = a == nm
		o.append({"label": String(a), "cb": func():
			if dogru:
				BijuBag.kayit(id)["adi_bildi"] = true
				BijuBag.ilerle(id, 1.0)
				Hud.dialog(nm, L.t("Evet! Babamızın bana verdiği ad bu. Onu bir insandan duymayalı ne kadar oldu..."), back)
			else:
				BijuBag.reddet(id)
				Hud.dialog(nm, L.t("O benim adım değil. Sen de ötekiler gibisin."), back)})
	Hud.dialog(nm, L.t("Söyle bakalım: ben kimim?"), o)


## Menüye dönüş: dünyadaki canavarlar ve taşıyıcı bedenleri o oyuna aitti. Serbest kalmış canavar sonraki oyunda da ortalıkta
## kalıyor, yenilen taşıyıcının cesedi yüzünden aynı jinchūriki yeni oyunda "dövüşüyor" sanılıp köyde çıkmıyordu.
func clear_session() -> void:
	for n in get_tree().get_nodes_in_group("fighters"):
		if n is TailedBeast or n.has_meta("host_beast"):
			n.queue_free()
	for d in [spawned, host_npcs]:
		for id in d:
			if is_instance_valid(d[id]):
				d[id].queue_free()
		d.clear()
	host_fights.clear()
	warned.clear()
	_lair_hold.clear()


## Köydeki jinchūriki'ler köylerinde yaşar: köye yaklaşınca antrenman alanının yanında durur (adı + canavarı başında).
## Gidip bulunabilir; liste dünya haritasında (Menus) — "kim nerede".
func _host_npcs() -> void:
	var pp: Vector3 = Game.player.global_position
	for id in LAIRS:
		var h: Dictionary = host_of(id)
		if host_fighting(id):
			continue   # 2026-12-09 kullanıcı: "jinchūriki ile dövüştüm, yedi tane çıktı" — dövüşen taşıyıcının yerine 0.5 sn'de yenisi doğuyor, vuruş ona da değip yeni bir jinchūriki daha açıyordu
		var npc = host_npcs.get(id)
		var vid = String(h.get("village", ""))
		var ok = not h.is_empty() and not LazyFx.g("Kidnap").holds_host(id, String(h.get("name", ""))) and not h.get("rogue", false) and vid != "" and not LazyFx.g("BeastTransfer").folk_dead(h)   # ölmüş klan üyesi taşıyıcı doğmaz (#69)
		var F = LazyFx.g("Friends")
		var fid := String(h.get("friend", ""))
		if ok and fid != "" and F.all().has(fid):
			# 2026-12-30 Discord: "jinchūriki ile konuşunca kayboluyor" — tanışma dost bağını yazar yazmaz köydeki bedeni siliniyordu.
			# Köyünde tanıştığın taşıyıcı yerinde kalır; yalnız gerçekten başka yerdeyken çekilir (ikinci kopya yok)
			var ps: String = F.post_state(fid) if F.host_beast(F.all()[fid]) != "" else "gone"   # sonradan mühürlenen dost: kendi dost hayatında
			var standing: bool = npc != null and is_instance_valid(npc)
			if ps == "act":
				continue   # seninle etkinlikte: yerindeki bedeni o sahne gizler, bitince geri getirir
			if ps == "away" and standing and (Hud.dialog_open() or npc.global_position.distance_to(pp) < 40.0):
				ps = ""   # gözünün önünde yok olmaz: sen uzaklaşınca yola çıkar
			if ps == "gone" and standing:
				npc.vanish()
				host_npcs.erase(id)
				continue
			ok = ps == "" and (standing or not F._on_stage(fid))
			if ok and LazyFx.g("PlayerOrg").exists() and LazyFx.g("PlayerOrg").members().any(func(q): return String(q["name"]) == String(h.get("name", ""))):
				ok = false   # senin örgütünde: köyde kopyası durmasın
		else:
			fid = ""
			if ok and LazyFx.g("BeastTransfer").unique_name_match(id, h) == "" and LazyFx.g("HaberAgi").tanidik(id, h):   # takımında / örgütünde: köyde kopyası durmasın
				ok = false
			if ok and not F.inst().act.is_empty():   # yemek / idman / yürüyüşteyse zaten yanında: antrenman alanında kopyası durmasın
				ok = LazyFx.g("BeastTransfer").unique_name_match(id, h) != String(F.inst().act["id"])
		var v = Game.village(vid) if ok else {}
		var gy: Dictionary = LazyFx.g("HaberAgi").yer(id, h) if ok and not v.is_empty() else {}
		var near = false
		if not gy.is_empty():
			near = Game.to_map(pp).distance_to(Vector2(float(v["x"]), float(v["y"]))) < float(v.get("r", 300)) * 1.2 if bool(gy["koy"]) \
				else Vector2(pp.x - float(gy["x"]), pp.z - float(gy["z"])).length() < (260.0 if npc == null else 380.0)
		if npc != null and is_instance_valid(npc) and not gy.is_empty() and String(npc.get_meta("gez_yer", "")) != String(gy["ad"]):
			near = false   # başka yere geçti
		if near and (npc == null or not is_instance_valid(npc)):
			var at = Exams.find_point(["training"], vid) if bool(gy["koy"]) else Vector3(float(gy["x"]), 0, float(gy["z"]))
			var off = Vector3(cos(LAIRS.keys().find(id) * 0.8), 0, sin(LAIRS.keys().find(id) * 0.8)) * 9.0
			at = Missions.open_ground(at + off, 12.0)
			var vg = Villager.new()
			vg.role = "spar"
			vg.display_override = "%s (%s jinchūriki)" % [String(h["name"]), _bname(id)]
			vg.lines_override = ["İçimdeki %s'i kontrol etmek ömür boyu süren bir antrenman." % _bname(id), "Köyüm beni silah olarak görüyor... ama ben onu korumayı seçtim.",
				"Bana bakan gözlerden korku okuyorum. Alıştım."]
			# tanışılmış taşıyıcı: yeniden kurulunca da aynı dost (yeniden tanışma istemez). Yalnız doğrulanabilir tek eşleşme: aynı adlı
			# başka bir dost bu taşıyıcıya dönüşmez (#77)
			var known_fid: String = fid if fid != "" else LazyFx.g("BeastTransfer").unique_name_match(id, h)
			# 2026-12-09 Discord (Cottos): "jinchūriki yemeğe davet edince görünüşü değişiyor" — kıyafet her doğuşta zarla seçiliyordu.
			# Tanışılmışsa kayıtlı görünüşü (yemek / ziyaret ile aynı), değilse adına bağlı sabit görünüş (her gelişte aynı kişi)
			if known_fid != "":
				vg.look_extra = LazyFx.g("Friends").look_of(LazyFx.g("Friends").all()[known_fid])
			else:
				seed(hash("jin_" + id + String(h["name"])))
				# kendi köyünün ninja kıyafeti (yalnız cinsiyet/yaş verilince köylü kıyafet kurmuyordu: her köyde varsayılan Konoha yeleği)
				var jl = LazyFx.g("Outfits").roll("jonin", vid)
				jl.merge({"gender": String(h.get("gender", "m")), "age": "adult", "village": vid, "npc": true}, true)
				vg.look_extra = jl
			if known_fid != "":
				vg.set_meta("friend_id", known_fid)   # sahneye girmeden: isim etiketi de dostunki
			get_tree().current_scene.add_child(vg)
			randomize()
			vg.global_position = at
			vg.home = at
			vg.goal = at
			vg.set_meta("jinchuriki_of", id)
			vg.set_meta("gez_yer", String(gy["ad"]))
			if not bool(gy["koy"]):
				vg.lines_override = [LazyFx.g("Lang").t("Bir yerde uzun kalmam. Beni arayanlar hep vardır."), LazyFx.g("Lang").t("Köyde herkes bana bakıyor. Yolda kimse kim olduğumu bilmiyor."), LazyFx.g("Lang").t("İçimdeki %s de yolculuğu seviyor galiba.") % _bname(id)]
			host_npcs[id] = vg
		elif not near and npc != null and is_instance_valid(npc):
			npc.queue_free()
			host_npcs.erase(id)


## Köyün içinde kuduran canavar (vahşi ya da kontrolünü yitirmiş jinchūriki): köyün gerçek ninjaları ve Kage'si savunmaya çıkar.
## Canlı köy saldırısıyla aynı kişiler (WorldDay.war_party); canavar başına bir kez, uzakta kurulmaz.
var _def_t := 0.0
func _village_defends(dt: float) -> void:
	_def_t -= dt
	if _def_t > 0.0 or Game.player == null:
		return
	_def_t = 2.0
	for b in get_tree().get_nodes_in_group("tailed_beasts"):
		if not b is TailedBeast or b.dead or b.subdued or b.ally_owner != null:
			continue
		# köyün içindeki serbest canavar: halk kaçışır (canavar o an dövüşmese de), savunma düşerse yenisi gelir
		if b.global_position.distance_to(Game.player.global_position) < 320.0 and LazyFx.g("VillageFall").vid_at(b.global_position, 1.1) != "":
			for k in get_tree().get_nodes_in_group("kalabalik"):
				k._korkut(b.global_position, 70.0 + b.height, 8.0)
			LazyFx.g("Friends").toren_dagit(b.global_position)
		if Orgs.is_rogue():
			continue   # kaçaksan köy ninjaları zaten alarmla sahnede
		if b.has_meta("defended"):
			var kalan := 0
			for d0 in b.get_meta("defended"):
				if is_instance_valid(d0) and not d0.is_dead():
					kalan += 1
			if kalan > 1 or Time.get_ticks_msec() < int(b.get_meta("def_ms", 0)) + 45000:
				continue
		var vid: String = LazyFx.g("VillageFall").vid_at(b.global_position, 1.1)
		if vid == "" or b.global_position.distance_to(Game.player.global_position) > 320.0:
			continue
		var gelen := []
		b.set_meta("def_ms", Time.get_ticks_msec())
		for wp in WorldDay.war_party(vid, 6, false):
			var d: Enemy = Kage._real_ninja(wp, "player")
			get_tree().current_scene.add_child(d)
			var a := randf() * TAU
			d.global_position = Missions.open_ground(b.global_position + Vector3(cos(a), 0, sin(a)) * (b.height * 0.8 + 25.0), 25.0)
			d.home = d.global_position
			d.target = b
			d.state = "chase"
			gelen.append(d)
		b.set_meta("defended", gelen)
		Hud.banner(LazyFx.g("Lang").t("KÖY SAVUNMADA"), LazyFx.g("Lang").t("Köyün ninjaları canavarı durdurmaya geldi!"), Color(0.6, 0.85, 1.0))


## Köydeki jinchūriki'ye saldırı: köylü NPC gerçek jinchūriki düşmanına döner (canavarının teknikleri, pelerin aşamaları —
## Bingo kaçak jinchūriki'siyle aynı kurulum). Yenilince release_from_host: canavar fışkırır, mühürle ya da salıver [F].
func attack_host(vg: Node3D, alarm := false) -> Enemy:   # alarm: köy alarmıyla kendisi saldırdı (dostluk cezası yok)
	if vg == null or not is_instance_valid(vg) or vg.is_queued_for_deletion():
		return null
	var id = String(vg.get_meta("jinchuriki_of", ""))
	if host_fighting(id):   # aynı taşıyıcı zaten dövüşüyor: ikinci kopya düşman açılmaz (kalan köylü kopyası silinir)
		if host_npcs.get(id) == vg:
			host_npcs.erase(id)
		vg.queue_free()
		return host_fights[id]
	var h: Dictionary = host_of(id)
	if id == "" or h.is_empty():
		return null
	var at = vg.global_position
	var vid = String(h.get("village", "konoha"))
	var a = Enemy.archetype("jinchuriki", 0)
	var lv = maxi(int(h.get("level", 100 + LAIRS.keys().find(id) * 8)), 100)   # eski kayıtların zayıf taşıyıcıları da en az Güç 100
	LazyFx.g("Stats").npc_ninja(a, lv, 1.6)
	a["name"] = "%s (%s jinchūriki)" % [String(h.get("name", "Jinchūriki")), _bname(id)]
	a["beast"] = id
	a["respawn"] = false
	a["no_clan"] = true
	a["skill"] = clampf(0.25 + lv * 0.005, 0.3, 0.85)
	a["look"]["gender"] = String(h.get("gender", "m"))
	a["look"]["village"] = vid
	var e = Enemy.new()
	e.setup(a)
	e.adopt_model(vg)
	get_tree().current_scene.add_child(e)
	e.global_position = at
	e.home = at
	e.team = "enemy"
	e.target = Game.player
	e.state = "chase"
	e.set_meta("host_beast", id)
	var fid := String(vg.get_meta("friend_id", ""))
	var F = LazyFx.g("Friends")
	if fid != "" and F.all().has(fid):   # tanıdığın jinchūriki: öteki dostlara saldırmakla aynı sonuç
		e.set_meta("slain_fid", fid)
		if not alarm:
			F.keep_peak(F.all()[fid])
			F.all()[fid]["bond"] = -100
			F.all()[fid]["party"] = false
			F.log_event(F.all()[fid], "Ona saldırdın")
	host_fights[id] = e
	host_npcs.erase(id)
	vg.queue_free()
	Hud.banner("JINCHŪRIKI", "%s içindeki %s'in gücünü serbest bırakıyor!" % [String(h.get("name", "")), _bname(id)], LazyFx.g("BeastModels").INFO.get(id, {}).get("chakra", Color(1, 0.6, 0.3)))
	if not Orgs.is_rogue():
		LazyFx.g("Crime").isle(LazyFx.g("Crime").ATTACK, "Köyün jinchūriki'sine saldırdın", at, vid, String(h.get("name", "")), 0.8)
	return e


## Bu canavarın köydeki taşıyıcısı şu an düşman olarak dövüşüyor mu (attack_host)
func host_fighting(id: String) -> bool:
	var fe = host_fights.get(id)
	if fe != null and is_instance_valid(fe) and not fe.is_queued_for_deletion():   # ölmüş olsa da: canavar 2.5 sn sonra fışkırana dek yerine yenisi doğmasın
		return true
	host_fights.erase(id)
	return false


## Dünya haritası listesi: [ad, canavar, köy adı, köy id] (yalnız köyünde yaşayan taşıyıcılar)
func host_list() -> Array:
	var out = []
	for id in LAIRS:
		var h: Dictionary = host_of(id)
		if h.is_empty() or h.get("rogue", false):
			continue
		out.append([String(h["name"]), _bname(id), _vname(String(h["village"])), String(h["village"])])
	return out
