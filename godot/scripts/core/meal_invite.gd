class_name MealInvite
extends RefCounted
## Hafif açlık (2026-12-14 Discord: "yemek yemeyince ceza olmasın; antrenmandayken kardeşin akşam yemeğine çağırsın,
## köyde yakın dostun 'gel bir şeyler yiyelim, en güçlü shinobi karnını tok tutar' desin"):
## · ceza yok. Yemek yiyince "Tok karın" (antrenman / ustalık kazancı +%10, 20 dk)
## · uzun süre yemeyince: antrenman alanındaysan kardeşin (yoksa annen / baban), köyde yürürken yakın bir dostun yanına gelir,
##   seni yemeğe çağırır; kabul edersen birlikte yemeğe gidilir (dostun ısmarlar)
## · kaçakken köy yok: sığınaktaki ateşin kazanından çorba içilir (Progress "rogue_stew")

const HUNGRY := 1500.0     # oyun saniyesi: bu kadar yemeyince acıkırsın (25 dk oynama)
const AGAIN := 900.0       # iki davet arası
const FED_BUFF := 1200.0

static var _t := 0.0
static var _who := ""      # davet eden dostun kimliği
static var _node: Node = null
static var _asked := false


static func pr() -> Dictionary:
	return Game.profile


## Yemek yendi (Aging.feed her sofradan çağrılır)
static func fed() -> void:
	if pr().is_empty():
		return
	pr()["ate_t"] = Aging.clock()
	_uyari = 0
	Buffs.add("tok", FED_BUFF * (0.5 if LazyFx.g("Limbs").organ_p(pr(), "stomach") else 1.0), {"_name": "Tok karın", "_desc": "karnın tok: antrenman ve ustalık kazancı +%10"})


## Hayatta kalma ayarı (2026-12-30 oyuncu önerisi yap7.png): hafif = eski kural, ceza yok (varsayılan) · gercek · zor.
## Aç ya da uykusuz gezen yavaşlar, chakrası ve nefesi geç toparlanır; açlıktan ölünmez. Kaçağın hayatı ağırdır: %25 daha çabuk acıkır.
static var _uyari := 0
static func zorluk() -> int:
	return {"gercek": 1, "zor": 2}.get(String(Game.settings.get("hayatta_kalma", "hafif")), 0)


## 0 tok/dinç … 1 bitkin
static func aclik() -> float:
	if zorluk() == 0 or pr().is_empty():
		return 0.0
	if Buffs.has("tok"):   # "Tok karın" sürerken acıkılmaz (2026-12-31 oyuncu OwObi: zor ayarda / kaçakta sayaç etkiden önce doluyordu)
		return 0.0
	hungry()
	var h := (Aging.clock() - float(pr()["ate_t"])) / HUNGRY * (1.6 if zorluk() == 2 else 1.0) * (1.25 if Orgs.is_rogue() else 1.0)
	return clampf((h * (1.8 if LazyFx.g("Limbs").organ_p(pr(), "stomach") else 1.0) - 1.0) / 1.6, 0.0, 1.0)


static func yorgun() -> float:
	if zorluk() == 0 or pr().is_empty():
		return 0.0
	if not pr().has("uyku_t"):
		pr()["uyku_t"] = Aging.clock()
	return clampf(((Aging.clock() - float(pr()["uyku_t"])) / 2400.0 * (1.5 if zorluk() == 2 else 1.0) - 1.0) / 1.2, 0.0, 1.0)


static func uyudu() -> void:
	if not pr().is_empty():
		pr()["uyku_t"] = Aging.clock()


## Toparlanma (chakra, nefes) çarpanı ve yürüyüş hızı çarpanı; saniyede bir yenilenir (Player okur)
static var topar := 1.0
static var hiz := 1.0
static func _durum() -> void:
	var a := aclik()
	var y := yorgun()
	topar = 1.0 - 0.4 * a - 0.35 * y
	hiz = 1.0 - 0.08 * a - 0.08 * y
	var k := (1 if a > 0.0 else 0) + (2 if y > 0.0 else 0) + (4 if a > 0.6 else 0) + (8 if y > 0.6 else 0)
	if k & ~_uyari:
		var yeni := k & ~_uyari
		var t: String = "Açlıktan elin ayağın titriyor: chakran çok yavaş toparlanıyor." if yeni & 4 else "Uykusuzluktan gözlerin kapanıyor: yavaşladın." if yeni & 8 \
			else "Karnın acıktı. Bir şeyler yemezsen chakran yavaş toparlanır." if yeni & 1 else "Yoruldun. Evde, handa ya da çadırda uyu."
		Hud.msg(LazyFx.g("Lang").t(t), Color(1, 0.8, 0.5), 5.0)
	_uyari = k


static func hungry() -> bool:
	if not pr().has("ate_t"):
		pr()["ate_t"] = Aging.clock()
	if Buffs.has("tok"):
		return false
	return Aging.clock() - float(pr()["ate_t"]) > HUNGRY


static func tick(dt: float) -> void:
	var pl = Game.player
	if pl == null or pr().is_empty():
		return
	var F = LazyFx.g("Friends")
	var me = F.inst()
	if me == null:
		return
	# yolda gelen davetçi: yanına varınca konuşur
	if is_instance_valid(_node) and not _asked:
		if _node != me.visitor:
			_node = null
		elif _node.global_position.distance_to(pl.global_position) < 3.4:
			_asked = true
			_ask()
		return
	_t -= dt
	if _t > 0.0:
		return
	_t = 5.0
	_durum()
	if not hungry() or Aging.clock() - float(pr().get("meal_inv_t", -9999.0)) < AGAIN:
		return
	if Missions.quiet() or (Interiors.inst and Interiors.inst.inside != "") or pl.in_fight() or not (me.act as Dictionary).is_empty():
		return
	if me.visitor != null and is_instance_valid(me.visitor):
		return
	if Orgs.is_rogue():
		pr()["meal_inv_t"] = Aging.clock()
		Hud.msg(LazyFx.g("Lang").t("Karnın guruldadı. Sığınaktaki ateşin kazanında hep bir şeyler kaynar."), Color(1.0, 0.85, 0.6), 5.0)
		return
	var v = Game.village(Progress.home())
	if v.is_empty() or Game.to_map(pl.global_position).distance_to(Vector2(v["x"], v["y"])) > float(v["r"]):
		return
	var id := ""
	var tp: Vector3 = Exams.find_point(["training"])
	var at_train = tp != Vector3.ZERO and pl.global_position.distance_to(tp) < 70.0
	if at_train:
		for rel in LazyFx.g("Kin").SIBS + ["anne", "baba", "bakıcı"]:
			var kid = String(LazyFx.g("Kin").id_of(rel))
			if kid != "" and _ok(kid):
				id = kid
				break
	else:
		var best := 49
		for k in F.all().keys():
			var f: Dictionary = F.all()[k]
			if int(f.get("bond", 0)) > best and _ok(String(k)) and String(f.get("kin", "")) == "":
				best = int(f["bond"])
				id = String(k)
	if id == "":
		return
	pr()["meal_inv_t"] = Aging.clock()
	var d = Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).normalized() * 18.0
	me.visitor = me._spawn_npc(id, pl.global_position + d, true)
	me.visit_t = 0.0
	_node = me.visitor
	_who = id
	_asked = false
	Hud.msg(LazyFx.g("Lang").t("%s seni arıyor, sana doğru geliyor.") % F.all()[id]["name"], Color(1, 0.85, 0.6))


static func _ok(id: String) -> bool:
	var F = LazyFx.g("Friends")
	if not F.all().has(id):
		return false
	var f: Dictionary = F.all()[id]
	return not f.get("dead", false) and not f.get("party", false) and F.available(f) and not f.get("rogue", false)


static func _ask() -> void:
	var F = LazyFx.g("Friends")
	if not F.all().has(_who) or not is_instance_valid(_node):
		return
	var f: Dictionary = F.all()[_who]
	var rel = String(f.get("kin", ""))
	var line: String
	match rel:
		"kardeş":
			line = ["Hâlâ mı antrenman? Annem akşam yemeğini hazırladı, eve gelmeyi unutma! Güçlenmek için yemek de lazım." if LazyFx.g("Kin").alive("anne") else "Hâlâ mı antrenman? Akşam yemeği ocakta, eve gelmeyi unutma! Güçlenmek için yemek de lazım.",
				"Bütün gün kukla dövdün, karnın zil çalıyordur. Hadi gel, birlikte bir şeyler yiyelim.",
				"Yemeği atlayan ninja ikinci turda yere serilir, hocam hep öyle der. Hadi, yemeğe!"].pick_random()
		"anne", "baba":
			line = ["Yine yemeği unuttun, değil mi? Aç karınla antrenman olmaz. Gel, bir şeyler yiyelim.",
				"Kollarındaki güç tabaktan gelir evlat. Hadi, önce karnını doyur."].pick_random()
		_:
			line = ["Hey! Gel benimle bir şeyler yiyelim. En güçlü shinobi karnını tok tutar!",
				"Yüzün solmuş. En son ne zaman yemek yedin? Hadi, bu sefer benden.",
				"Aç karınla jutsu da yarım çıkar. Gel, sıcak bir şeyler yiyelim; ben ısmarlıyorum."].pick_random()
	line = LazyFx.g("Lang").t(line)
	_node.wait = 8.0
	_node.say(line, 4.0)
	var id = _who
	Hud.dialog(String(f["name"]), line, [
		{"label": "Hadi gidelim", "cb": func():
			F.begin_activity(id, "meal")
			var me = F.inst()
			if me and not (me.act as Dictionary).is_empty():
				me.act["free"] = true},
		{"label": "Sonra, şimdi işim var", "cb": func():
			if is_instance_valid(_node):
				_node.say(LazyFx.g("Lang").t("Peki... ama unutma, aç karınla güçlenilmez."), 3.0)
			F.add_bond(id, -1)},
	])
