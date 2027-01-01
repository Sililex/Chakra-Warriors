extends RefCounted
## Kendi örgütün (2026-11-30; kullanıcı istek.png "making your own organization": "amacını biz belirleyelim, alım da amaca göre").
## Evindeki ya da kaçak sığınağındaki masada [F] Örgüt masası. Kurarken amacı seçersin; aday havuzu, gelir ve örgütün dünyada
## yaptığı iş amaca göre değişir. Üyeler dünyanın gerçek ninjalarıdır (WorldPeople, porg bayrağı): ölürler, ihanet edebilirler,
## Akatsuki onları alamaz. Örgüt yokken güçlü bir kaçak isen Akatsuki'yi de buradan kurabilirsin.
const GOALS := {
	"yohei": {"name": "Yōheidan", "desc": "Paralı askerler: kervan korur, köy savunur, çete dağıtır. Her sözleşmeyi adamlarınla birlikte sen yürütürsün.", "min": 60},
	"kariudo": {"name": "Bijū Kariudo", "desc": "Kuyruklu canavar avcıları: izini sürer, zincir kapanı kurar, gerçek canavarla birlikte dövüşür, mührü sen vurursun.", "min": 90},
	"kakurega": {"name": "Kakurega", "desc": "Sığınak: av ninjalarının kovaladığı kaçakları kurtarıp getirirsin; burada yaşar, kimi sana katılır. Başındaki ödül yavaşça söner.", "min": 0},
	"kekkei": {"name": "Kekkei no Mori", "desc": "Kan soyu koruyucuları: avlanan kekkei genkai ve dōjutsu taşıyanları kurtarır, çalınan gözleri geri alır.", "min": 30},
	"joho": {"name": "Kage no Me", "desc": "Bilgi ağı: köylere kılık değiştirmiş ajan yerleştirir; haberi satar ya da kullanırsın. Yakalanan ajanı kurtarmak sana düşer.", "min": 30},
	"kakumei": {"name": "Kakumei", "desc": "İhtilal: bir köyde gizlice destek toplar, sonra makamının kapısında Kage'yi gerçek bir savaşta devirirsin.", "min": 70},
}
const SENSE := ["yamanaka", "aburame", "hyuga", "inuzuka", "nara", "kurama", "uchiha"]
const MAX := 10
const TICK := 300.0   # gerçek sn: örgütün bir "günü"

static var _t := 60.0


static func D() -> Dictionary:
	return Game.profile.get("porg", {})


static func exists() -> bool:
	return not Game.profile.is_empty() and not D().is_empty()


static func L():
	return LazyFx.g("Lang")


static func members() -> Array:
	var out := []
	for id in D().get("members", []):
		var p: Dictionary = WorldPeople.get_p(String(id))
		if not p.is_empty() and WorldPeople.alive(p):
			out.append(p)
	return out


# ------------------------------------------------------------------ forma
## Örgüt forması (2026-11-30 kullanıcı: "örgütü kurunca herkesin aynı giyeceği kıyafeti seçebilelim"). Kanonda örgütün tek
## kıyafeti vardır (Akatsuki pelerini, Kara Ajan Ne'nin zırhı, Otogakure'nin mor kuşağı). Pano "Forma" sekmesinde set + üst / alt
## rengi seçilir; üyeler (WorldPeople.look_of, porg) giyer, oyuncu "Ben de giyeyim" ile set yuvasına alır.
## Boya oyunun set boyası (set_dye: SetEl üst / alt rengi çevirir): ayrı giydirme yolu yok.
const UNI_COLORS := [["Setin kendi rengi", null], ["Gece siyahı", Color(0.07, 0.07, 0.09)], ["Lacivert", Color(0.1, 0.12, 0.26)],
	["Kan kırmızısı", Color(0.55, 0.06, 0.08)], ["Kül grisi", Color(0.38, 0.38, 0.4)], ["Kemik beyazı", Color(0.88, 0.86, 0.8)],
	["Orman yeşili", Color(0.13, 0.3, 0.16)], ["Gece moru", Color(0.28, 0.14, 0.38)], ["Toprak kahvesi", Color(0.32, 0.21, 0.12)],
	["Çöl kumu", Color(0.72, 0.6, 0.4)], ["Deniz mavisi", Color(0.12, 0.35, 0.55)], ["Kızıl turuncu", Color(0.85, 0.35, 0.1)], ["Altın", Color(0.78, 0.6, 0.2)]]
static var _sets: Array = []


## Seçilebilen setler: YALNIZ sahip olduğun setler (2026-12-09 kullanıcı: "sahip olunmayan kıyafeti organizasyon kısmından
## giyebiliyoruz, oyunun kıyafet mantığını bozuyor"). Elle yapılmış, klana / cinsiyete bağlı olmayan setler; şu anki forma listede kalır.
static func uniform_sets() -> Array:
	var G = LazyFx.g("Gear")
	var out: Array = []
	var cur := String(uniform().get("set", ""))
	var ids: Array = G.owned_ids(Game.profile)
	if cur != "":
		ids.append(cur)
	for id in ids:
		if id in out or String(G.item(id).get("slot", "")) != "set":
			continue
		if id == cur or (CharacterModel.SetEl.has(id) and G.clan_req(id) == "" and String(G.item(id).get("sex", "")) == "" and not G.REMOVED_SETS.has(id)):
			out.append(id)
	out.sort()
	return out


static func uniform() -> Dictionary:
	return D().get("uni", {})


static func _hex(c) -> String:
	return "" if c == null else (c as Color).to_html(false)


## Bir görünüşe örgüt formasını giydirir (saç / yüz / yaş kalır)
static func dress(lk: Dictionary, u := {}) -> Dictionary:
	if u.is_empty():
		u = uniform()
	var sid := String(u.get("set", ""))
	if sid == "" or LazyFx.g("Gear").item(sid).is_empty():
		return lk
	var out: Dictionary = LazyFx.g("Outfits").wear_set(lk, sid)
	out["set_dye"] = [String(u.get("c1", "")), String(u.get("c2", ""))]
	out["keep_hair"] = true
	return out


static func set_uniform(sid: String, c1, c2) -> void:
	D()["uni"] = {"set": sid, "c1": _hex(c1), "c2": _hex(c2)}
	_redress_spawned()
	Hud.msg(L().t("Örgütün forması belirlendi: %s. Üyeler bundan sonra bunu giyer.") % L().t(String(LazyFx.g("Gear").item(sid).get("name", sid))), Color(0.95, 0.8, 0.5), 6.0)


## Forma değişince o an dünyada duran üyeler (kapı nöbetçileri dahil) yeni formayı giyer (2026-12-09 kullanıcı: "dışarıdaki
## korumaların kıyafeti değişmiyor"): görünüş yalnız doğarken kuruluyordu
static func _redress_spawned() -> void:
	if not Game.player:
		return
	for e in Game.player.get_tree().get_nodes_in_group("fighters"):
		if not is_instance_valid(e) or e == Game.player or not (e.get("model") is CharacterModel):
			continue
		var pid := String(e.get_meta("porg_guard", e.get_meta("world_person", "")))
		if pid == "":
			continue
		var wp = WorldPeople.get_p(pid)
		if not (wp is Dictionary) or not wp.get("porg", false):
			continue
		var lk: Dictionary = WorldPeople.look_of(wp)
		var old: CharacterModel = e.model
		var m := CharacterModel.new()
		e.add_child(m)
		m.setup(lk)
		m.scale = old.scale
		m.rotation = old.rotation
		m.position = old.position
		e.model = m
		e.look = lk
		old.queue_free()


## Oyuncu formayı giyer: setin boyalı kopyası set yuvasına (eskiden verilen örgüt forması yenisiyle değişir)
static func wear_uniform() -> void:
	var u := uniform()
	if u.is_empty():
		return
	var G = LazyFx.g("Gear")
	var p: Dictionary = Game.profile
	p["gear"] = (p.get("gear", []) as Array).filter(func(g): return not g.get("porg_uni", false))
	var c1 = Color.html(String(u["c1"])) if String(u.get("c1", "")) != "" else null
	var c2 = Color.html(String(u["c2"])) if String(u.get("c2", "")) != "" else null
	G.grant(p, String(u["set"]), "set", c1, c2, {"dyed_c1": c1 != null, "dyed_c2": c2 != null, "porg_uni": true})
	G.apply_look(p)
	if Game.player:
		Game.player.rebuild_model()
	Hud.msg(L().t("Örgütün formasını giydin."), Color(0.95, 0.8, 0.5), 5.0)


static func power() -> int:
	var s := int(Game.profile.get("level", 1))
	for p in members():
		s += int(p["level"])
	return s


# ------------------------------------------------------------------ masa
static func table() -> void:
	LazyFx.g("OrgPanel").open()


static func _create(goal: String, target: String, ad := "", renk := "kan") -> void:
	var nm := ad.strip_edges() if ad.strip_edges() != "" else String(GOALS[goal]["name"])
	Game.profile["porg"] = {"name": nm, "goal": goal, "target": target, "members": [], "funds": 0, "founded": Aging.clock(), "renk": renk, "un": 0, "karar_t": Aging.clock() + 900.0}
	Journal.add(L().t("%s örgütünü kurdum.") % nm, "milestone")
	Hud.banner(L().t("ÖRGÜT KURULDU"), L().t("%s. Sancağın sığınağın önüne dikildi; masadan üye aramaya başla.") % nm, Color(0.9, 0.75, 0.4))
	# örgütün sığınağı (Orgs.hideout_pos: köyün dışında harabe / kamp yeri): üyeler orada, masası orada; haritada işaretli
	var hp: Vector3 = Orgs.hideout_pos()
	Game.profile["waypoint"] = [hp.x, hp.y, hp.z, L().t("Örgütün sığınağı")]
	Game.profile["track"] = "waypoint"
	if is_instance_valid(Orgs._hideout_node):   # kaçak sığınağı zaten kuruluysa sancakla yeniden kurulur
		Orgs._hideout_node.queue_free()
		Orgs._hideout_node = null
	Hud.msg(L().t("Örgütünün sığınağı köyün dışında, haritada işaretlendi. Üyelerin orada toplanır."), Color(0.9, 0.75, 0.4), 7.0)


# ------------------------------------------------------------------ alım
## Amaca göre aday havuzu: dünyanın gerçek ninjaları
static func candidates() -> Array:
	var d := D()
	var goal := String(d["goal"])
	var minlv: int = int(GOALS[goal]["min"])
	var out := []
	for p in WorldPeople.all().values():
		if not WorldPeople.alive(p) or p.get("missing", false) or p.get("porg", false) or WorldAkatsuki.is_member(p) or String(p.get("kage", "")) != "":
			continue
		if refused(p):
			continue
		if int(p["level"]) < minlv or int(p["level"]) > reach_lv():
			continue   # örgütün ününün yetmediği güçlüler davete kulak asmaz (örgüt büyüdükçe daha güçlüleri gelir)
		var rogue: bool = WorldPeople.is_rogue(p)
		var c := String(p.get("clan", ""))
		var ok := false
		var loyal := int(p.get("loyalty", 50))
		match goal:
			"yohei", "kariudo":
				ok = rogue or loyal < 50   # köyüne bağı zayıf olan da ikna olup kaçabilir (Akatsuki gibi)
			"kakurega":
				ok = rogue or loyal < 35 or p.get("grief", false)
			"kekkei":
				ok = int(ClanWorld.EYE_KIND.get(c, 0)) > 0 or not (p.get("nat", []) as Array).is_empty()
			"joho":
				ok = c in SENSE
			"kakumei":
				ok = rogue or (String(p["village"]) == String(d.get("target", "")) and int(p.get("loyalty", 50)) < 45)
		if ok:
			out.append(p)
	out.sort_custom(func(a, b): return int(a["level"]) > int(b["level"]))   # ulaşılabilenlerin en güçlüsü önce
	if goal == "kakurega":
		out.reverse()   # sığınak en çaresizleri arar
	# önce gelebilecekler, sonra adını henüz duymamış olanlar (hedef olarak görünsün)
	var AL = LazyFx.g("OrgAlim")
	var acik := out.filter(func(p): return AL.sart(p)["tur"] != "ad")
	var kolay := acik.filter(func(p): return AL.sart(p)["tur"] != "duello")   # yalnız dövüşerek gelenler listeyi doldurmasın
	var secme := acik.slice(0, 6 - mini(3, kolay.size()))
	for p in kolay:
		if secme.size() < 6 and not p in secme:
			secme.append(p)
	return secme + out.filter(func(p): return AL.sart(p)["tur"] == "ad").slice(-3)


## Örgütün ulaşabildiği en güçlü aday: kurucunun gücü + üye başına büyüme (oyuncu bildirimi: Güç 30'da kurulan örgüte
## hep 190+ adaylar çıkıyordu). Dünya ölçeklenmez, yalnız kimin davete uyacağı örgütün gücüne bağlı.
static func reach_lv() -> int:
	return int(Game.profile.get("level", 1)) + 60   # üyenin gücü sayılmaz: güçlü üye daha güçlüsünü çekip çığ gibi büyütüyordu (2026-12-30)


## Daveti reddeden aday bir yıl (oyun yılı) yeniden çağrılamaz: "ulak gönder"e art arda basınca zar yeniden atılıyor, reddeden
## eninde sonunda katılıyordu (Discord 2026-12-18)
const REFUSE_T := 450.0
static func refused(p: Dictionary) -> bool:
	return Aging.clock() < float(p.get("porg_no", -1.0))


## Davet: şart baştan belli, zar yok (OrgAlim)
static func _invite(pid: String) -> void:
	LazyFx.g("OrgAlim").davet(pid)


const TRIBUTE := 1500
static func _need(vid: String) -> int:
	var kw: Dictionary = LazyFx.g("ClanPolitics")._kage_person(vid)
	return int(kw.get("level", 220)) * 3


## Darbe kazanıldı (OrgSefer): makama kimin oturacağını oyuncu seçti. Üyeyse kuklandır (haraç); köyün kendi evladıysa haraç yok, dostluk büyük;
## kimse seçilmezse köy kendi Kage'sini seçer.
static func tahta(tgt: String, pid: String) -> void:
	var nk: Dictionary = WorldPeople.get_p(pid)
	var neden := "%s örgütünün darbesiyle devrildi" % String(D()["name"])
	var loot: int = _need(tgt) * 40
	Progress.add_ryo(loot / 2)
	D()["funds"] = int(D().get("funds", 0)) + loot / 2
	if nk.is_empty():
		WorldDay.kage_leave(tgt, neden)
	else:
		var bizden: bool = nk.get("porg", false)
		LazyFx.g("ClanPolitics")._crown(tgt, nk, neden)
		if bizden:
			(D()["members"] as Array).erase(pid)
			nk.erase("porg")
			var r: Dictionary = Kage.reign(tgt)
			r["puppet"] = pid
		if tgt != Progress.home():
			Kage.change_relation(tgt, 60 if bizden else 90)
	var fd = Game.profile.get("kage_feud", {})
	if fd is Dictionary:
		fd.erase(tgt)
	Orgs.village_pardon(tgt)   # süren alarm söner, dalgalar çekilir
	var rp: Dictionary = Game.profile.get_or_add("rep", {})
	rp[tgt] = maxi(int(rp.get(tgt, 0)), 0)
	D()["target"] = ""
	D().erase("icerden")
	Hud.banner(L().t("İHTİLAL"), L().t("%s düştü! Makamda artık %s oturuyor. Köy hazinesinden %d Ryō (yarısı örgüt kasasına); köy sana kapılarını açtı.") % [WorldPeople.vname(tgt), String(nk.get("name", "?")) if not nk.is_empty() else L().t("köyün seçtiği biri"), loot], Color(0.95, 0.4, 0.3))
	Journal.add(L().t("%s örgütü %s'nin Kage'sini devirdi.") % [String(D()["name"]), WorldPeople.vname(tgt)], "milestone")


## Bu köyün Kage'si senin kuklan mı (kaçak olsan da köy seni avlamaz)
static func is_puppet(vid: String) -> bool:
	var r = Game.profile.get("reigns", {}).get(vid)
	if not r is Dictionary or not r.has("puppet"):
		return false
	var wp = WorldPeople.get_p(String(r["puppet"]))
	return not wp.is_empty() and String(wp.get("status", "")) != "öldü" and String(wp.get("kage", "")) == vid


## Kuklan olan Kage'ler: [köy, kişi]; kukla ölmüş ya da tahttan inmişse bağ düşer
static func puppets() -> Array:
	var out := []
	for vid in Game.profile.get("reigns", {}):
		var r: Dictionary = Game.profile["reigns"][vid]
		if not r.has("puppet"):
			continue
		var wp = WorldPeople.get_p(String(r["puppet"]))
		if wp.is_empty() or String(wp.get("status", "")) == "öldü" or String(wp.get("kage", "")) != String(vid):
			r.erase("puppet")
			continue
		out.append([String(vid), wp])
	return out


static func dissolve() -> void:
	for p in members():
		p.erase("porg")
	Game.profile.erase("porg")
	Hud.msg(L().t("Örgüt dağıldı."), Color(0.8, 0.8, 0.85))


## Örgütün dünyadaki işi (Kage._process üzerinden)
# ------------------------------------------------------------------ sığınak kurma (2026-12-03 Discord önerisi: "örgütün için her yere sığınak")
## Örgüt panosunda "Yeni sığınak kur": dünyada istediğin yere gidersin (köylerin ve iç mekânların dışında), [F] ile kurarsın.
## Bedel önce örgüt kasasından, yetmezse cebinden. Üyelerin kayayı oyar; eski sığınak boşalır, mağara ağzı, ateş, çadırlar,
## antrenman kuklaları yeni yere taşınır (Orgs._ensure_hideout aynı sistemi kurar). Sığınağın lideri sensin.
const BUILD_COST := 8000
static var _build_item := {}
static func build_start() -> void:
	D()["build"] = true
	Hud.msg(L().t("Sığınak için bir yer seç: köylerin dışında istediğin yere git, [F] ile kur (%d Ryō).") % BUILD_COST, Color(0.95, 0.8, 0.5), 8.0)


static func build_cancel() -> void:
	D().erase("build")
	_build_item_off()


static func _build_item_off() -> void:
	if not _build_item.is_empty():
		Interact.items.erase(_build_item)
		_build_item = {}


static func build_ok(pos: Vector3) -> String:
	if LazyFx.g("VillageFall").vid_at(pos, 1.15) != "":
		return L().t("Köyün bu kadar yakınında gizli sığınak olmaz.")
	if Interiors.inst != null and Interiors.inst.inside != "":
		return L().t("Önce dışarı çık.")
	# yalnız sınav / büyük dövüş sırasında kurulmaz: süren uzun görev (kaçağın Kefaret görevi vb.) engellemez
	# (oyuncu bildirimi 2026-12-05: kaçak ninja görevini bitiremeyince sığınak hiç kurulamıyordu)
	if int(ChuninExam.stage) != 0 or Exams.cur != "" or Game.has_meta("arena") or (Hud.boss != null and is_instance_valid(Hud.boss)):
		return L().t("Sınav ya da büyük dövüş sürerken sığınak kurulmaz.")
	if Orgs.hideout_pos().distance_to(pos) < 60.0:
		return L().t("Sığınağın zaten burada.")
	if int(D().get("funds", 0)) + int(Game.profile.get("ryo", 0)) < BUILD_COST:
		return L().t("Yeterli para yok (%d Ryō gerekli; kasa + cebin).") % BUILD_COST
	return ""


static func _build_tick() -> void:
	var pl = Game.player
	if not D().get("build", false) or pl == null or not is_instance_valid(pl):
		_build_item_off()
		return
	if _build_item.is_empty():
		# "back": oyuncunun ayağının dibinde yürüdüğü için en yakın hep oydu, kurma modunda F hiçbir binaya / kişiye gitmiyordu
		# (oyuncu bildirimi 2026-12-05); artık yakında başka etkileşim yoksa seçilir
		_build_item = {"pos": pl.global_position, "radius": 2.5, "kind": "porg_build", "back": true, "label": L().t("[F] Örgüt sığınağını buraya kur")}
		Interact.add(_build_item)
	_build_item["pos"] = pl.global_position


static func build_here() -> void:
	var pl = Game.player
	if pl == null:
		return
	var why := build_ok(pl.global_position)
	if why != "":
		# kurulamıyorsa kurma modu kapanır: [F] yazısı oyuncunun peşinde takılı kalmaz, F başka işe yarar
		build_cancel()
		Hud.msg(why + " " + L().t("Sığınak kurma iptal edildi; örgüt panosundan yeniden başlatabilirsin."), Color(1, 0.6, 0.5), 6.0)
		return
	var d := D()
	var from_funds: int = mini(int(d.get("funds", 0)), BUILD_COST)
	d["funds"] = int(d.get("funds", 0)) - from_funds
	if BUILD_COST - from_funds > 0:
		Progress.add_ryo(-(BUILD_COST - from_funds))
	build_cancel()
	await _build_scene(pl)
	var m := Game.to_map(pl.global_position + pl.face_dir() * 10.0)   # mağara ağzı önüne (hideout_pos 10 m geri çekilir)
	Orgs.flags()["hideout"] = [m.x, m.y, 2]
	D()["hq"] = [m.x, m.y, 2]   # örgütün kendi kaydı (Orgs.hideout_pos): kaçak sığınağı kaydı silinse de yer değişmez
	if is_instance_valid(Orgs._hideout_node):
		Orgs._hideout_node.queue_free()
	Orgs._hideout_node = null
	await pl.get_tree().process_frame
	Orgs._ensure_hideout()
	var wp = Game.profile.get("waypoint", [])
	if wp is Array and wp.size() >= 4 and String(wp[3]) == L().t("Örgütün sığınağı"):
		var hp: Vector3 = Orgs.hideout_pos()
		Game.profile["waypoint"] = [hp.x, hp.y, hp.z, wp[3]]   # yön oku eski sığınağı göstermesin
	d["hideouts_built"] = int(d.get("hideouts_built", 0)) + 1
	Hud.banner(L().t("YENİ SIĞINAK"), L().t("%s artık burada saklanıyor. Lideri sensin.") % String(d["name"]), Color(0.95, 0.75, 0.45))
	Journal.add(L().t("%s için yeni bir sığınak kurdum.") % String(d["name"]), "milestone")
	Game.save_soon()


## Kurulum: üyelerin (yoksa sen) kayayı oyar; kısa sahne, kazma sesleri, toz
static func _build_scene(pl: Node3D) -> void:
	var tree := pl.get_tree()
	var ms := members()
	Hud.msg(L().t("Üyelerin kayayı oyup sığınağı kuruyor...") if not ms.is_empty() else L().t("Kayayı tek başına oyuyorsun..."), Color(0.95, 0.8, 0.5), 4.0)
	pl.model.play("jab", 0.1, 1.0, true)
	var at: Vector3 = pl.global_position + pl.face_dir() * 6.0
	for k in 6:
		Sfx.play("punch", at, randf_range(0.6, 0.8), 0.6)
		VFX.debris(at + Vector3(randf_range(-2, 2), 0.6, randf_range(-2, 2)), Color(0.46, 0.43, 0.39), 6, 4.0, 0.25)
		await tree.create_timer(0.45, false).timeout
	if Interiors.inst != null:
		await Interiors.inst._fade(1.0, 0.5)
		await tree.create_timer(0.6, false).timeout
		Interiors.inst._fade(0.0, 0.8)


static func tick(dt: float) -> void:
	if not exists():
		return
	_build_tick()
	LazyFx.g("OrgSefer").tick(dt)
	LazyFx.g("OrgHayat").tick(dt)
	LazyFx.g("OrgAlim").tick()
	_t -= dt
	if _t > 0.0:
		return
	_t = TICK
	var d := D()
	d["members"] = members().map(func(p): return String(p["id"]))
	if String(d["goal"]) == "kakurega":   # sığınak: izin soğur, başındaki ödül söner
		var st = Orgs.state()
		st["bounty"] = maxi(0, int(st.get("bounty", 0)) - 500)
	for pp in puppets():   # kukla Kage'lerin haracı (amaçtan bağımsız: tahttaki adamın köy hazinesinden örgüte akar)
		d["funds"] = int(d.get("funds", 0)) + TRIBUTE
	LazyFx.g("OrgHayat").gun()   # ücret, bağlılık, yaralılar, eğitim, haber, karar, baskın
