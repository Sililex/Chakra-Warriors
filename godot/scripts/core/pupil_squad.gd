class_name PupilSquad
extends Node
## Jōnin hoca olarak kendi genin takımın (kanon: Kakashi - Takım 7, Asuma - Takım 10). Jōnin olunca köy sana üç genin verir.
## Öğrencilerin kalıcı Friends kaydıdır (pu_0..pu_2): köyde görünürler, sohbet/hediye/idman (Friends sistemi) — rolleri "pupil".
## - Göreve götür: D/C/B görevlerinde peşinden gelir, yanında savaşırlar (GeninSquad'ın eşlik mantığı).
## - Gelişim: kendi seviyeleri (pupil_lv) birikir — görev (D+0.6, C+1.2, B+2), idman maçı (+0.8), öğrettiğin teknikler.
## - Teknik öğret: bildiğin, öğretilebilir (klan/göz/yasak/yol değil) ve onların seviyesine uygun bir tekniği verirsin; savaşta kullanırlar.
## - Seviye 22'yi geçen öğrenci Chūnin olur (rütbesi değişir, yelek giyer).

const MISSION_GAIN := {"D": 0.6, "C": 1.2, "B": 2.0}
const SPAR_GAIN := 0.8
const CHUNIN_LV := 22.0
const RETURN_T := 40.0
const Uye := preload("res://scripts/actors/takim_uyesi.gd")
const Isi := preload("res://scripts/core/takim_isi.gd")
const TD := preload("res://scripts/core/takim_duzen.gd")
const FAR = 155.0
const LOST = 165.0

var members: Array = []    # [{"id": "pu_0", "node": Enemy, "down": float}]
var t := 0.0
var _mkey := ""
var _mdone := 0
var crew = Isi.new()
var order = ""
var asked = false
var ask_t = 0.0
var calm_t = 0.0
var fight_at = Vector3.ZERO
var leaving = []


static func pr() -> Dictionary:
	return Game.profile


static func data() -> Dictionary:
	return pr().get("pupils", {}) if not pr().is_empty() else {}


static func ids() -> Array:
	var d = data()
	return (d.get("ids", ["pu_0", "pu_1", "pu_2"]) as Array) if d is Dictionary else ["pu_0", "pu_1", "pu_2"]


## Takımda hâlâ öğrenci olan (genin, yaşayan, köyde) üye mi
static func _in_team(f: Dictionary) -> bool:
	return not f.is_empty() and f.get("pupil", false) and int(f.get("rank", 0)) < 1 and String(f.get("status", "")) == ""


## Chūnin olan öğrenci takımdan ayrılır (kanon: Takım 7 / Takım 10 chūnin olunca dağılır); hepsi ayrılınca köy hocaya yeni üç genin verir.
## 2026-12-10 Discord: üç genin chūnin olduktan sonra da D/C görevlerine takım olarak gelmeye devam ediyordu
static func _check_grad() -> void:
	var d = data()
	if d.is_empty() or String(d.get("state", "")) != "active":
		return
	var fs: Dictionary = LazyFx.g("Friends").all()
	var left := 0
	for id in ids():
		var f: Dictionary = fs.get(id, {})
		if not f.is_empty() and f.get("pupil", false) and int(f.get("rank", 0)) >= 1:
			f["pupil"] = false
			f["ex_pupil"] = true
			f["title"] = "Eski öğrencin (Chūnin)"
		if _in_team(f):
			left += 1
	if left == 0:
		d["state"] = "graduated"
		d["gen"] = int(d.get("gen", 0)) + 1
		form(true)


## Şu an yanında öğrenci takımı var mı
static func active_team() -> bool:
	return not data().is_empty() and String(data().get("state", "")) == "active"


## Takımı bırak: öğrenciler köyde kalır, göreve gelmez; Kage'den ya da mezuniyetten yeni takım alınabilir
static func release() -> void:
	var fs: Dictionary = LazyFx.g("Friends").all()
	for id in ids():
		var f: Dictionary = fs.get(id, {})
		if f.get("pupil", false):
			f["pupil"] = false
			f["student"] = false
			f["ex_pupil"] = true
			f["title"] = "Eski öğrencin"
	pr()["sensei"] = false
	if not data().is_empty():
		data()["state"] = "released"


## Akademiden alınan mezunlar takımın olur (Friends._take_team): göreve gelen takım tek, eskisi ayrılır
static func adopt(nids: Array) -> void:
	if active_team():
		release()
	var fs: Dictionary = LazyFx.g("Friends").all()
	for id in nids:
		var f: Dictionary = fs[id]
		f["pupil"] = true
		f["role"] = "spar"
		if not f.has("pupil_lv"):
			f["pupil_lv"] = 6.0 + randf() * 2.0
		if not f.has("taught"):
			f["taught"] = []
	pr()["pupils"] = {"state": "active", "follow": true, "missions": 0, "ids": nids.duplicate(), "gen": int(data().get("gen", 0))}
	pr()["sensei"] = true


## Eski kayıt: akademiden alınıp boşta kalan son üç öğrenci takıma bağlanır (yalnız tanıdık listesine giriyorlardı)
static func _heal_old() -> void:
	var d := data()
	if d.is_empty() or d.has("bag") or not pr().get("sensei", false):
		return
	d["bag"] = true
	var fs: Dictionary = LazyFx.g("Friends").all()
	var bos := []
	for id in fs:
		var f: Dictionary = fs[id]
		if f.get("student", false) and not f.get("pupil", false) and int(f.get("rank", 0)) < 1 and String(f.get("status", "")) == "" and String(f.get("title", "")) == "Öğrencin":
			bos.append(id)
	if bos.size() >= 3:
		adopt(bos.slice(bos.size() - 3))
		data()["bag"] = true


## Takımı kur (Jōnin olunca; eski kayıtta Jōnin ama takımı yoksa yüklemede sessizce)
static func form(announce: bool) -> void:
	var p = pr()
	if p.is_empty() or int(p.get("rank", 0)) < 3 or Orgs.is_rogue():
		return
	var prev: Dictionary = p.get("pupils", {})
	if not prev.is_empty() and String(prev.get("state", "")) != "graduated":
		return
	var gen := int(prev.get("gen", 0))
	var nids: Array = ["pu_0", "pu_1", "pu_2"] if gen == 0 else ["pu_%d_0" % gen, "pu_%d_1" % gen, "pu_%d_2" % gen]
	var rng = RandomNumberGenerator.new()
	rng.randomize()
	var hairs = [Color(0.3, 0.2, 0.12), Color(0.08, 0.08, 0.1), Color(0.95, 0.8, 0.25), Color(0.75, 0.25, 0.15), Color(0.9, 0.55, 0.7), Color(0.2, 0.3, 0.6), Color(0.85, 0.85, 0.88)]
	var tops = [Color(0.3, 0.45, 0.35), Color(0.6, 0.25, 0.2), Color(0.2, 0.3, 0.55), Color(0.85, 0.55, 0.2), Color(0.45, 0.3, 0.55), Color(0.2, 0.2, 0.22)]
	var styles = ["kısa", "uzun", "kase", "dağınık", "topuz", "diken", "atkuyruğu"]
	var els = ["katon", "suiton", "fuuton", "doton", "raiton"]
	els.shuffle()
	var vid = Progress.home()
	var clans = []
	for cc in Data.clans:
		if cc != "none" and not cc in Progress.UNPLAYABLE_CLANS and vid in Data.clans[cc].get("villages", []) and not WorldPeople.clan_extinct(String(cc), vid):
			clans.append(cc)
	var fs = LazyFx.g("Friends").all()
	var names = []
	for i in 3:
		var female = rng.randf() < 0.45
		var nm = ChuninExam.gen_name(female, rng)
		var clan = String(clans[rng.randi() % clans.size()]) if not clans.is_empty() and rng.randf() < 0.5 else ""
		var look = {"gender": "f" if female else "m", "hair_style": styles[rng.randi() % styles.size()], "hair": hairs[rng.randi() % hairs.size()], "top": tops[rng.randi() % tops.size()], "age": "teen"}
		fs[nids[i]] = {"name": nm.split(" ")[-1], "role": "spar", "ninja": true, "look": LazyFx.g("Friends")._ser(look), "bond": 15, "village": vid, "party": false,
			"last_talk": 0.0, "element": els[i], "clan": clan, "eye": [0, 0], "rank": 0, "family": LazyFx.g("Friends")._family(clan, female, 0), "status": "", "log": [],
			"news": "", "title": "Öğrencin", "pupil": true, "pupil_lv": 6.0 + rng.randf_range(0.0, 2.0), "taught": []}
		names.append(nm.split(" ")[-1])
	p["pupils"] = {"state": "active", "follow": bool(prev.get("follow", true)), "missions": 0, "ids": nids, "gen": gen}
	if announce and gen > 0:
		Hud.dialog(Kage.sozcu(), "Öğrencilerinin hepsi Chūnin yeleğini giydi; takımın dağıldı, artık kendi yollarındalar. Akademiden yeni mezun üç genini sana veriyorum: %s, %s ve %s." % names, [])
	elif announce:
		Hud.dialog(Kage.sozcu(), "Artık bir Jōnin'sin. Akademiden yeni mezun üç genini sana veriyorum: %s, %s ve %s. Onları D ve C görevlerinde yanına al, idman yaptır, bildiklerini öğret. Bir gün Chūnin yeleğini giyecekler — senin sayende." % names, [])
	else:
		Hud.msg("Genin takımın: %s, %s, %s. Onları görevlere götürebilir, idman yaptırabilir, teknik öğretebilirsin." % names, Color(0.7, 0.95, 0.7), 7.0)


# ------------------------------------------------------------------ dost menüsü seçenekleri (Friends._friend_opts çağırır)
static func options(id: String) -> Array:
	var f: Dictionary = LazyFx.g("Friends").all().get(id, {})
	if not f.get("pupil", false) or String(f.get("status", "")) != "":
		return []
	var d = data()
	var opts = []
	var fol = bool(d.get("follow", true))
	opts.append({"label": "Takım: bundan sonra görevlere benimle gelin" if not fol else "Takım: görevlere tek başıma gideceğim, köyde kalın", "cb": func():
		d["follow"] = not fol
		Hud.msg("Öğrencilerin %s." % ("D/C/B görevlerinde seninle gelecek" if not fol else "köyde kalacak"), Color(0.7, 0.95, 0.7))})
	opts.append({"label": "Takımı bırakıyorum", "cb": func():
		release()
		Hud.dialog(String(f["name"]), "Bize öğrettiklerini unutmayacağız, hocam. Köyde hep görüşürüz.", [])})
	opts.append({"label": "Sana bir teknik öğreteyim...", "cb": func(): _teach_menu(id)})
	opts.append({"label": "Gelişimin nasıl? (Güç %d, %d teknik)" % [int(f.get("pupil_lv", 6)), (f.get("taught", []) as Array).size()], "cb": func():
		Hud.dialog(String(f["name"]), "Gücüm %d. %s Sizin sayenizde her görevde biraz daha güçleniyorum, hocam!" % [int(f.get("pupil_lv", 6)),
			("Chūnin oldum!" if int(f.get("rank", 0)) >= 1 else "Chūnin olmama %d Güç var." % maxi(0, int(CHUNIN_LV) - int(f.get("pupil_lv", 6))))], [])})
	return opts


static func _teach_menu(id: String) -> void:
	var f: Dictionary = LazyFx.g("Friends").all()[id]
	var taught: Array = f.get("taught", [])
	var lv = float(f.get("pupil_lv", 6.0))
	var opts = []
	for jid in pr().get("learned", []):
		if jid in taught or not LazyFx.g("GeninSquad")._teachable(String(jid)):
			continue
		var j: Dictionary = Data.jutsu.get(jid, {})
		if j.is_empty() or LazyFx.g("Mastery").guc(j) > int(lv) + 6:
			continue   # öğrencinin seviyesinin çok üstü: henüz kaldıramaz
		var jel = String(j.get("element", ""))
		if jel != "" and jel != String(f.get("element", "")):
			continue   # kendi doğası olmayan ninjutsu öğrenemez
		opts.append({"label": "%s [%s]" % [String(j["name"]), String(j.get("canon_rank", "?"))], "tip": String(j.get("desc", "")), "cb": func():
			taught.append(jid)
			f["taught"] = taught
			f["pupil_lv"] = lv + 0.3
			LazyFx.g("Friends").add_bond(id, 3, true)
			LazyFx.g("Journal").add("%s'e %s tekniğini öğrettin." % [f["name"], String(j["name"]).split(" (")[0]], "milestone")
			Hud.dialog(String(f["name"]), "İzledim hocam... bir kez daha! — Tamam, oldu! Bundan sonra savaşta kullanırım.", [])})
		if opts.size() >= 8:
			break
	if opts.is_empty():
		Hud.dialog(String(f["name"]), "Şu an öğretebileceğiniz bir şey yok hocam (benim doğam: %s, seviyem %d). Önce biraz daha gelişeyim." % [LazyFx.g("Elements").NAMES.get(String(f.get("element", "")), "—"), int(lv)], [])
		return
	opts.append({"label": "Sonra", "cb": func(): pass})
	Hud.dialog(String(f["name"]), "Hangi tekniği göstereceksiniz hocam?", opts)


## İdman maçı bitti (Friends._spar_end): öğrenci gelişir
static func on_spar(id: String, player_won: bool) -> void:
	var f: Dictionary = LazyFx.g("Friends").all().get(id, {})
	if not f.get("pupil", false) and not f.get("child", false) and not f.get("ex_pupil", false):   # eski öğrencin de idmanla gelişir
		return
	_grow(f, SPAR_GAIN + (0.2 if not player_won else 0.0))


static func _grow(f: Dictionary, amt: float) -> void:
	var before = float(f.get("pupil_lv", 6.0))
	var nv = before + amt
	f["pupil_lv"] = nv
	if int(nv) > int(before):
		Hud.msg("%s gelişti — Güç %d" % [f["name"], int(nv)], Color(0.7, 0.95, 0.7))
	chunin_check(f)


## Güç 22'yi NASIL geçtiyse geçsin Chūnin olur. Eskiden yalnız görev / idman anında bakılıyordu: teknik öğretirken geçen, ya da
## akademiden 22 üstü mezun olan çocuk 70 Güç'te bile Genin kalıyordu (2026-12-23 Discord). Eski kayıtlar da düzelir.
static func chunin_check(f: Dictionary) -> void:
	if not f.get("pupil", false) and not f.get("child", false):
		return
	if float(f.get("pupil_lv", 6.0)) >= CHUNIN_LV and int(f.get("rank", 0)) < 1 and String(f.get("status", "")) == "":
		f["rank"] = 1
		f["title"] = "Öğrencin (Chūnin)" if not f.get("child", false) else String(f.get("title", "")) + " (Chūnin)"
		Hud.banner("%s CHŪNİN OLDU" % String(f["name"]).to_upper(), "Senin öğrencin Chūnin yeleğini giydi." if not f.get("child", false) else "Çocuğun Chūnin yeleğini giydi.", Color(0.7, 0.95, 0.7))
		LazyFx.g("Journal").add("Öğrencim %s Chūnin oldu." % f["name"], "milestone")


## Savaşçı arketipi: Friends.arch öğrencinin kendi seviyesini (pupil_lv) ve öğrendiği teknikleri kullanır (idman maçıyla aynı)
static func arch_of(f: Dictionary) -> Dictionary:
	return LazyFx.g("Friends").arch(f)


# ------------------------------------------------------------------ dünyada eşlik
func _active() -> bool:
	var d = data()
	if d.is_empty() or d.get("state", "") != "active" or not bool(d.get("follow", true)):
		return false
	if Game.player == null or not is_instance_valid(Game.player) or int(pr().get("rank", 0)) < 3 or Orgs.is_rogue():
		return false
	var m = Missions.active()
	if m.is_empty() or not String(m.get("rank", "")) in MISSION_GAIN:
		return false   # yalnız D/C/B görevlerinde (öğrencileri A/S'ye götürmezsin)
	if Exams.cur != "" or int(ChuninExam.stage) != 0:
		return false
	if Interiors.inst and Interiors.inst.inside != "":
		return false
	return true


func _despawn_all() -> void:
	for m in members:
		var n = m.get("node")
		if n != null and is_instance_valid(n):
			n.queue_free()
	members.clear()


func alive(n):
	return n != null and is_instance_valid(n) and not n.is_dead()


func name_of(id):
	return String(LazyFx.g("Friends").all().get(id, {}).get("name", "Genin"))


## Bu öğrenci şu an seninle görevde mi (bedenini bu takım yürütür; Friends.on_duty)
func holds(id: String) -> bool:
	if members.any(func(m): return String(m["id"]) == id):
		return true
	return id in ids() and _active() and _in_team(LazyFx.g("Friends").all().get(id, {}))


func _spawn(id: String) -> Node:
	var e = Uye.new()
	e.setup(arch_of(LazyFx.g("Friends").all()[id]))
	e.team = "player"
	e.set_meta("teammate", true)
	e.set_meta("respawn", false)
	e.set_meta("friend_id", id)
	get_tree().current_scene.add_child(e)
	if e.nameplate: e.nameplate.modulate = Color(0.55, 1.0, 0.6)
	var pl = Game.player
	var q = pl.global_position - pl.face_dir() * 5.0 + Vector3(randf_range(-3, 3), 0, randf_range(-3, 3))
	q.y = Game.jutsu_floor_at(q).y
	e.global_position = q
	e.home = q
	e.wander_to = q
	FX.smoke_puff(q + Vector3.UP, 0.8, 10)
	return e


func free_leaving():
	for l in leaving:
		if is_instance_valid(l["node"]): l["node"].queue_free()
	leaving.clear()

# Mission over: they run off toward the village instead of vanishing next to you.

func see_off():
	var v = Game.village(Progress.home())
	var home_at = Game.from_map(Vector2(float(v["x"]), float(v["y"])))
	for m in members:
		var n = m["node"]
		if not alive(n): continue
		n.unpose()
		var way = home_at - n.global_position
		way.y = 0.0
		if way.length() < 60.0: way = n.global_position - Game.player.global_position
		way.y = 0.0
		if way.length() < 1.0: way = Vector3.FORWARD
		n.look_at_player = false
		n.speed = 13.0
		n.go(Missions.open_ground(n.global_position + way.normalized().rotated(Vector3.UP, randf_range(-0.4, 0.4)) * 130.0, 8.0))
		leaving.append({"node": n, "t": 40.0})
	members.clear()


func leaving_step(step):
	for l in leaving.duplicate():
		var n = l["node"]
		l["t"] -= step
		if alive(n) and l["t"] > 0.0 and not n.arrived() and n.global_position.distance_to(Game.player.global_position) < FAR: continue
		if is_instance_valid(n): n.queue_free()
		leaving.erase(l)


func _process(dt: float) -> void:
	if Game.paused or pr().is_empty() or Game.player == null or not is_instance_valid(Game.player): return
	t -= dt
	if t > 0.0: return
	var step = 0.25 - t
	t = 0.25
	leaving_step(step)
	if int(pr().get("rank", 0)) >= 3 and not pr().has("pupils"): form(false)
	_heal_old()
	_check_grad()
	_mission_end_tick()
	for m in members.duplicate():
		if _in_team(LazyFx.g("Friends").all().get(m["id"], {})): continue
		if alive(m["node"]):
			crew.drop(m["node"])
			FX.smoke_puff(m["node"].global_position + Vector3.UP, 0.8, 10)
			m["node"].queue_free()
		members.erase(m)
	if not _active():
		crew.stop()
		if not members.is_empty():
			if Missions.active().is_empty(): see_off()
			_despawn_all()
		return
	if members.is_empty():
		for id in ids():
			if _in_team(LazyFx.g("Friends").all().get(id, {})): members.append({"id": id, "node": null, "down": 0.0})
	var job = Missions.active()
	if not job.has("cw_pupils") and not members.is_empty():
		job["cw_pupils"] = true
		Isi.enlarge(job, members.size(), int(job.get("step", 0)) + 1)
	var pp = Game.player.global_position
	if calm_t > 0.0: calm_t -= step
	var foe = Isi.foe_near(pp, FAR)
	if foe != null:
		calm_t = 3.0
		fight_at = foe
	var fight = calm_t > 0.0
	if crew.started and crew.done > 0 and crew.key != Missions._key() and not job.is_empty(): Hud.msg("%s: \"Hepsi tamam, hocam!\"" % name_of(members.pick_random()["id"]), Color(0.7, 0.95, 0.7), 4.0)
	if crew.key != Missions._key() or not is_same(crew.st, Missions.st):
		order = ""
		asked = false
		ask_t = 0.0
	crew.sync()
	if not crew.started and not fight: consult(step, pp)
	var working = crew.busy()
	if working and not fight: crew.watch(step, name_of(members.pick_random()["id"]))
	var i = 0
	for m in members:
		var n = m["node"]
		var idx = i
		i += 1
		if n != null and (not is_instance_valid(n) or n.is_dead()):
			m["node"] = null
			m["down"] = RETURN_T
			Hud.msg("%s yaralandı ve geri çekildi. Biraz sonra yanına döner." % name_of(m["id"]), Color(1, 0.75, 0.5))
			continue
		if n == null:
			if float(m["down"]) > 0.0: m["down"] = float(m["down"]) - step
			elif LazyFx.g("Friends").make_room(String(m["id"])): m["node"] = _spawn(m["id"])
			continue
		var d = n.global_position.distance_to(pp)
		TD.adim(n, idx)
		if n.has_meta("dalda") or n.has_meta("dal_ucus"): continue
		if TD.duzen() != "serbest" and (fight or n.has_meta("takim_gizli") or not working):   # Tab > Takım düzeni emri
			crew.drop(n)
			if n.posed: n.unpose()
			if d > LOST: rejoin(n, pp, idx)
			var yer: Vector3 = pp + TD.yer(idx, ring(idx, 3.5))
			n.home = yer
			n.speed = 20.0 if fight or d > 12.0 else 9.0
			if n.has_meta("takim_gizli"): n.wander_to = yer
			else: n.go(yer, 1.2)
			continue
		if fight:
			crew.drop(n)
			if d > LOST: rejoin(n, pp, idx)
			n.speed = 20.0
			n.go(fight_at, 5.0)
			continue
		if working:
			if d > LOST: continue
			if crew.tick(n, name_of(m["id"]), step): continue
		if n.posed: n.unpose()
		# Left behind for a while: catch up out of sight.
		m["lag"] = float(m.get("lag", 0.0)) + step if d > 60.0 else 0.0
		if d > LOST or m["lag"] > 6.0:
			m["lag"] = 0.0
			rejoin(n, pp, idx)
		follow(n, pp, idx, d)


func ring(i, r):
	return Vector3(cos(i * 2.1 + 2.4), 0, sin(i * 2.1 + 2.4)) * r

# Loosely around you, without treading on your heels.

func follow(n, pp, i, d):
	var to = pp + ring(i, 5.0)
	var gap = Vector2(to.x - n.global_position.x, to.z - n.global_position.z).length()
	n.look_at_player = true
	n.speed = 26.0 if gap > 35.0 else (18.0 if gap > 12.0 else (8.0 if gap > 5.0 else 4.0))
	if gap > 3.5 or n.goal == Vector3.INF: n.go(to, 1.5)


func rejoin(n, pp, i):
	var back = -Game.player.face_dir()
	var q = Missions.open_ground(pp + back.rotated(Vector3.UP, (i - 1) * 0.4) * 28.0, 8.0)
	if absf(q.y - pp.y) > 40.0:
		q = pp + ring(i, 3.0)
		q.y = Game.jutsu_floor_at(q).y
	n.place(q)
	FX.smoke_puff(q + Vector3.UP, 0.6, 8)

# On site, you decide who does what. Closing the window means sharing the work.

func consult(step, pp):
	if members.is_empty() or not crew.possible() or crew.left() < 1: return
	if asked:
		if order == "" and not Hud.dialog_open(): decide("split")
		return
	var mark = Missions.target_marker
	if Vector2(mark.x - pp.x, mark.z - pp.z).length() > 25.0 or MissionWork.active(): return
	ask_t += step
	var late = members.any(func(m): return not alive(m["node"]) or m["node"].global_position.distance_to(pp) > 40.0)
	if (late and ask_t < 12.0) or Hud.dialog_open() or Game.ui_open: return
	asked = true
	var who = name_of(members[0]["id"])
	Hud.dialog(who, "Geldik hocam. Ne yapmamızı istersiniz?", [
		{"label": "Siz yapın, ben izliyorum.", "cb": decide.bind("alone")},
		{"label": "İşi paylaşalım.", "cb": decide.bind("split")},
		{"label": "Yanımda kalın, bunu ben yapacağım.", "cb": decide.bind("mine")}])


func decide(what):
	if crew.started or crew.key != Missions._key(): return
	order = what
	var s = Missions._cur()
	var amount = int(s["cw_all"]) - int(s["cw_own"]) if s.has("cw_own") else maxi(1, int(crew.left() * 0.6))
	if what != "split" and s.has("cw_own"): Isi.trim(s)
	if what == "alone": amount = crew.left()
	elif what == "mine": amount = 0
	var v = Game.village(Progress.home())
	var out = Game.to_map(Game.player.global_position).distance_to(Vector2(float(v["x"]), float(v["y"]))) > float(v.get("r", 300))
	crew.begin(amount, out and not s.has("guard"))
	if what == "split": Hud.msg("Senin payın yaklaşık %d / %d." % [crew.mine, crew.left()], Color(0.6, 0.85, 1.0), 5.0)
	elif what == "alone": Hud.msg("%s: \"Emredersiniz hocam! Bize bırakın.\"" % name_of(members.pick_random()["id"]), Color(0.7, 0.95, 0.7), 5.0)


## Öğrencilerle gidilen görev başarıyla bitince gelişirler (görev sayacı artmışsa başarı)
func _mission_end_tick() -> void:
	var m = Missions.active()
	var tot = 0
	for k in pr().get("missions_done", {}):
		tot += int(pr()["missions_done"][k])
	if not m.is_empty() and not members.is_empty():
		_mkey = String(m.get("rank", ""))
		if _mdone == 0:
			_mdone = tot + 1
		return
	if _mkey != "" and m.is_empty():
		if tot >= _mdone:
			var g = float(MISSION_GAIN.get(_mkey, 0.6))
			for id in ids():
				var f: Dictionary = LazyFx.g("Friends").all().get(id, {})
				if _in_team(f):
					_grow(f, g)
					LazyFx.g("Friends").add_bond(id, 3, true, true)
			data()["missions"] = int(data().get("missions", 0)) + 1
			Hud.msg("Öğrencilerin görevden tecrübeyle döndü.", Color(0.7, 0.95, 0.7), 4.0)
		_mkey = ""
		_mdone = 0
