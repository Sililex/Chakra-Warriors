class_name KinEyes
extends RefCounted
## Your own family's clan eyes (fork). Family live only in the Friends record, so the world's eye rules (WorldPeople._grow_eye,
## WorldKin.on_death) never reached them: an Uchiha parent or sibling could never awaken anything.
## · Byakugan / Ketsuryugan: born with it. Sharingan: parents may already have it, a sibling starts without
## · Growth: a chance now and then, a much better one when badly wounded; same power thresholds as world ninja (25, 55, 80)
## · Grief: losing close family awakens it or adds a tomoe; three tomoe and SEEING it happen awakens the Mangekyo

const FIRST := "%s'nin ölümünün acısıyla Sharingan'ı uyandı"
const EVERY := Vector2(240.0, 480.0)   # same rhythm as Friends._life_event
const P_TIME := 0.08
const P_HURT := 0.35
const SEE_R := 40.0                     # same distance as the player's own awakening (Eyes.on_ally_died)

static var _t := 0.0
static var _grow_t := 300.0


static func tick(dt: float) -> void:
	_grow_t -= dt
	_t -= dt
	if _t > 0.0:
		return
	_t = 3.0
	var grow := _grow_t <= 0.0
	if grow:
		_grow_t = randf_range(EVERY.x, EVERY.y)
	for id in Friends.all():
		var f: Dictionary = Friends.all()[id]
		if not _alive(f) or not Friends.is_family(String(id)):
			continue
		_birth(f)
		_from_world(f)
		if grow and randf() < P_TIME:
			_grow(String(id), "")


static func _alive(f: Dictionary) -> bool:
	return not String(f.get("status", "")) in ["öldü", "ölü"]


## Fighting power, as Friends.arch works it out (without its random step)
static func level_of(f: Dictionary) -> int:
	if f.has("pupil_lv"):
		return int(f["pupil_lv"])
	return maxi(5, int(Game.profile.get("level", 1)) - 2 + int(f.get("rank", 0)) * 4)


## Eyes they should have had from the start: once per person, also for saves made before this rule. Children get theirs in KidLife
static func _birth(f: Dictionary) -> void:
	if f.get("kin_eye_ck", false) or not String(f.get("kin", "")) in ["baba", "anne", "kardeş"]:
		return
	f["kin_eye_ck"] = true
	if int((f.get("eye", [0, 0]) as Array)[0]) > 0 or f.has("eye_sides"):
		return
	var kind := int(ClanWorld.EYE_KIND.get(String(f.get("clan", "")), 0))
	var lv := level_of(f)
	if kind in [2, 3]:
		f["eye"] = [kind, clampi(1 + lv / 50, 1, 3)]
	elif kind == 1 and String(f["kin"]) != "kardeş" and randf() < 0.35 + int(f.get("rank", 0)) * 0.18:   # odds of WorldPeople
		f["eye"] = [1, clampi(1 + lv / 45, 1, 3)]


## Family who are also in the world list (a spouse you met): the world grows their eyes, the Friends copy follows
static func _from_world(f: Dictionary) -> void:
	if String(f.get("wid", "")) == "" or f.has("eye_sides"):
		return
	var we: Array = WorldPeople.get_p(String(f["wid"])).get("eye", [])
	if we.size() == 2 and int(we[0]) > 0 and we != f.get("eye", [0, 0]):
		f["eye"] = we.duplicate()


## One step of the Sharingan. dead: whose loss caused it ("" = growth through battle and training, needs the power for it)
static func _grow(id: String, dead: String) -> bool:
	var f: Dictionary = Friends.all()[id]
	if String(f.get("clan", "")) != "uchiha" or f.has("eye_sides"):   # transplanted eyes don't grow by themselves
		return false
	if dead == "" and String(f.get("wid", "")) != "":
		return false   # grows in the world list
	var e: Array = f.get("eye", [0, 0])
	var kind := int(e[0])
	var tomoe := int(e[1])
	var lv := level_of(f)
	if kind == 0 and (dead != "" or lv >= 25):
		_put(f, [1, 1])
		Friends.log_event(f, FIRST % dead if dead != "" else "Zorlu bir çarpışmada Sharingan'ı uyandı")
		Hud.banner("SHARINGAN UYANDI", String(f["name"]), Color(1, 0.3, 0.3))
	elif kind == 1 and tomoe < 3 and (dead != "" or lv >= 30 + tomoe * 25):
		_put(f, [1, tomoe + 1])
		Friends.log_event(f, "%s'nin ölümünün acısıyla Sharingan'ı bir tomoe güçlendi" % dead if dead != "" else "Sharingan'ı %d tomoe oldu" % (tomoe + 1))
		Hud.banner("SHARINGAN GELİŞTİ", "%s, %d tomoe" % [String(f["name"]), tomoe + 1], Color(1, 0.3, 0.3))
	else:
		return false
	_show(id, f)
	return true


static func _put(f: Dictionary, eye: Array) -> void:
	f["eye"] = eye
	if String(f.get("wid", "")) != "":
		var wp: Dictionary = WorldPeople.get_p(String(f["wid"]))
		if not wp.is_empty():
			wp["eye"] = eye.duplicate()


## The body fighting beside you gets the new eyes at once
static func _show(id: String, f: Dictionary) -> void:
	var n = EyeSurgery.friend_node(id)
	if n == null:
		return
	EyeSurgery.apply_friend_eyes(n, f)
	var tr = n.get_node_or_null("ClanTrait")
	if tr:
		tr.eye_kind = int(f["eye"][0])


## Friends.injure: life and death moments open the eye
static func on_hurt(id: String) -> void:
	if Friends.is_family(id) and _alive(Friends.all()[id]) and randf() < P_HURT:
		_grow(id, "")


## How close the mourner was to the dead (weights of WorldKin.on_death); 0 = not close enough
static func bond_of(dead: Dictionary, mourner: Dictionary) -> float:
	var d := _place(dead)
	var m := _place(mourner)
	match [d, m]:
		["parent", "parent"], ["sibling", "sibling"], ["child", "child"]: return 0.9
		["parent", "sibling"], ["spouse", "child"], ["child", "parent"]: return 0.8
		["sibling", "parent"], ["child", "spouse"]: return 1.0
	return 0.0


static func _place(f: Dictionary) -> String:
	match String(f.get("kin", "")):
		"baba", "anne": return "parent"
		"kardeş": return "sibling"
	return "child" if f.get("child", false) else "spouse"


## KinDrama: someone in the family died. at: where they fell, INF = far away (nobody saw it)
static func on_death(dead_id: String, at := Vector3.INF) -> void:
	if not Friends.is_family(dead_id):
		return
	var dead: Dictionary = Friends.all()[dead_id]
	var nm := String(dead["name"])
	for k in Friends.all():
		var id := String(k)
		var f: Dictionary = Friends.all()[id]
		if id == dead_id or not _alive(f) or not Friends.is_family(id):
			continue
		var w := bond_of(dead, f)
		if w <= 0.0:
			continue
		if at != Vector3.INF:
			var n = EyeSurgery.friend_node(id)
			if n != null and n.global_position.distance_to(at) <= SEE_R and _mangekyo(id, f, nm):
				continue
		var fresh := int((f.get("eye", [0, 0]) as Array)[0]) == 0
		if (randf() < w) if fresh else (w >= 0.9):
			_grow(id, nm)


## Same rule as the player's: every three-tomoe Sharingan they carry turns, both in one style
static func _mangekyo(id: String, f: Dictionary, dead: String) -> bool:
	var sides: Array = EyeSurgery.friend_sides_of(f)
	var hit := false
	for i in 2:
		if int(sides[i][0]) == 1 and int(sides[i][1]) >= 3:
			sides[i] = [4, 3]
			hit = true
	if not hit:
		return false
	if f.has("eye_sides"):
		f["eye_sides"] = sides
	if not f.has("ms_style"):
		f["ms_style"] = Eyes.MS_STYLES.keys().pick_random()
	_put(f, [4, 3])
	Friends.log_event(f, "%s'nin ölümüyle Mangekyō Sharingan'ı uyandı" % dead)
	Journal.add("%s, %s gözlerinin önünde ölünce Mangekyō Sharingan'ı uyandırdı." % [String(f["name"]), dead], "milestone")
	Hud.banner("MANGEKYŌ SHARINGAN", String(f["name"]), Color(0.8, 0.05, 0.1))
	_show(id, f)
	return true
