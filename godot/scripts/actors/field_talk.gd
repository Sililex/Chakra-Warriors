extends RefCounted
## Talking to the people who travel with you (students, party friends, your genin team) while out in the field.
## They walk as fighters, not villagers, so F did nothing on them. Here: greeting, chat, teaching, gifts, weapons.
## What only works in the village (meals, training ground, dates) stays out of this menu.

const RANGE := 6.0      # they keep a place 3.5 m from you, just outside the usual 3.4 m
const STILL := 6.0      # player speed (m/s) above which no prompt shows: running in formation should not flash "Talk"


## Is this fighter a companion you can talk to right now
static func ok(e, pl: Node3D) -> bool:
	if not e is Enemy or not is_instance_valid(e) or not e.has_meta("teammate") or not e.has_meta("friend_id") or e.has_meta("on_talk"):
		return false
	if e.is_dead() or not e.visible or e.target != null or e.has_status("stun") or Exams.cur != "":
		return false
	return e.global_position.distance_to(pl.global_position) < RANGE and LazyFx.g("Friends").all().has(String(e.get_meta("friend_id")))


static func near(pl: Node3D) -> Array:
	var out := []
	if Vector2(pl.velocity.x, pl.velocity.z).length() > STILL:
		return out
	for e in pl.get_tree().get_nodes_in_group("fighters"):
		if ok(e, pl):
			_sync(e)
			out.append(e)
	return out


## A jutsu taught out here is usable at once, not only after the next mission
static func _sync(e) -> void:
	if not e.has_meta("ft_taught"):
		return
	var f: Dictionary = LazyFx.g("Friends").all()[String(e.get_meta("friend_id"))]
	var taught: Array = f.get("taught", [])
	var n0 := int(e.get_meta("ft_taught"))
	if taught.size() > n0:
		e.set_meta("ft_taught", taught.size())
		e.arch["jutsu"] = taught.slice(n0) + (e.arch.get("jutsu", []) as Array).filter(func(j): return not j in taught.slice(n0))


static func talk(e) -> void:
	var F = LazyFx.g("Friends")
	var id := String(e.get_meta("friend_id", ""))
	var pl = Game.player
	if pl == null or not F.all().has(id):
		return
	var f: Dictionary = F.all()[id]
	F._ensure_persona(f)
	e.set_meta("ft_taught", (f.get("taught", []) as Array).size())
	var to: Vector3 = pl.global_position - e.global_position
	e.facing = atan2(-to.x, -to.z)
	pl.facing = atan2(to.x, to.z)
	Hud.forced_speaker = e
	Hud.dialog(String(f["name"]), F.greeting(id), options(id, f))


static func options(id: String, f: Dictionary) -> Array:
	var F = LazyFx.g("Friends")
	var now := Time.get_unix_time_from_system()
	var b := int(f.get("bond", 0))
	var opts: Array = []
	if f.get("child", false):
		opts.append({"label": "Sana bir teknik öğreteyim... (Güç %d)" % int(f.get("pupil_lv", 6)), "cb": func(): PupilSquad._teach_menu(id)})
	opts.append_array(PupilSquad.options(id))
	if b >= 0 and now - float(f.get("last_talk", 0.0)) >= F.TALK_CD:
		opts.append({"label": "Sohbet et...", "cb": func(): F._topic_dialog(id)})
	if now - float(f.get("last_gift", 0.0)) >= F.GIFT_CD:
		opts.append({"label": "Hediye ver...", "cb": func(): F._gift_dialog(id)})
	if b >= 0 and (f.get("pupil", false) or f.get("party", false)):
		opts.append({"label": "Silah ver...", "cb": func(): F.weapon_dialog(String(f["name"]), f, func(): _regear(id))})
		opts.append({"label": "Aksesuar ver...", "cb": func(): F.accessory_dialog(String(f["name"]), f, func(): _regear(id))})
	if f.get("party", false):
		opts.append({"label": "Takımdan ayrıl (köyde bekle)", "cb": func(): F.set_party(id, false)})
	opts.append({"label": "Devam edin", "cb": func(): pass})
	return opts


## New weapon / accessory: the student is rebuilt on the spot wearing it (party friends have their own way), wounds kept
static func _regear(id: String) -> void:
	LazyFx.g("Friends")._rearm(id)
	var sq = Game.get_tree().current_scene.find_child("PupilSquad", true, false)
	if sq == null:
		return
	for m in sq.members:
		var n = m.get("node")
		if String(m["id"]) != id or n == null or not is_instance_valid(n) or n.is_dead():
			continue
		var at: Vector3 = n.global_position
		var part: float = n.hp / maxf(1.0, n.max_hp)
		n.queue_free()
		var e = sq._spawn(id)
		e.global_position = at
		e.hp = maxf(1.0, e.max_hp * part)
		m["node"] = e
