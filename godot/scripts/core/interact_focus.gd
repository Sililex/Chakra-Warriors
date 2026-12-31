extends RefCounted
## One target for the F key. Everything F can do near the player goes into one list, one entry is chosen (where you look, how close
## it is, what it is), the HUD names and marks that entry, and F does exactly that entry. Before, the prompt and the key each
## searched on their own, and team / mount / eye handlers took F first whatever the prompt said.

const LOOT_R := 3.0
const TALK_R := 3.4
const QUEST_R := 4.0
const STICKY := 0.15        # the current target keeps a small lead: no flicker between two things side by side
const GRACE_MS := 150       # target changed just before the key went down: the one you were reading is used
const QUIET_MS := 900       # after searching a body, a second tap of F does not start a conversation

static var cur := {}
static var others: Array = []
static var _prev := {}
static var _switch_ms := -9999
static var _quiet_ms := -9999
static var _mark: Control = null
static var _more: Label = null


static func _t(s: String) -> String:
	return LazyFx.g("Lang").t(s)


## "[F] Enter: Hospital" -> translated, without the key (the dictionary holds some texts with it, some without)
static func _label(s: String) -> String:
	var r := _t(s)
	if r == s:
		r = _t(s.replace("[F] ", "").replace("[F]", "").strip_edges())
	return r.replace("[F] ", "").replace("[F]", "").strip_edges()


## Is this the thing F acts on now (asked by the handlers of party friends, squad, mounts, eyes)
static func on(n, k := "") -> bool:
	return n != null and not cur.is_empty() and is_instance_valid(cur.get("n")) and cur["n"] == n and (k == "" or cur["k"] == k)


static func _same(a: Dictionary, b: Dictionary) -> bool:
	if a.is_empty() or b.is_empty() or a["k"] != b["k"]:
		return false
	return is_same(a["it"], b["it"]) if a.has("it") else a["n"] == b["n"]


static func _ok(n) -> bool:
	return n != null and is_instance_valid(n) and not n.is_queued_for_deletion()


## Riding: F only gets you off
static func _riding(pl) -> Dictionary:
	var bc = pl.combat.modes.cloak if pl.combat and pl.combat.modes else null
	var w = LazyFx.g("GedoWalker").active
	if (bc != null and String(bc.ride_id) != "") or (w != null and is_instance_valid(w) and w.rider != null):
		return {"k": "off", "n": null, "p": pl.global_position, "text": _t("İn"), "b": 0.0}
	for s in pl.get_tree().get_nodes_in_group("summons"):
		if s.get("mounted") == true and s.get("owner_f") == pl:
			return {"k": "off", "n": s, "p": pl.global_position, "text": _t("İn"), "b": 0.0}
	return {}


## Everything in reach: k kind, n node (or "it" = interaction point), p where to look, text, b bias (lower = preferred)
static func _collect(pl) -> Array:
	var out: Array = []
	var pp: Vector3 = pl.global_position
	var tree: SceneTree = pl.get_tree()
	var eyes = pl.combat.modes.eyes if pl.combat and pl.combat.modes else null
	if eyes and _ok(eyes.steal_target):
		out.append({"k": "eyes", "n": eyes.steal_target, "p": eyes.steal_target.global_position, "text": _label("[F] Gözleri al"), "b": -0.6})
	if eyes and _ok(eyes.cell_target):
		out.append({"k": "cells", "n": eyes.cell_target, "p": eyes.cell_target.global_position, "text": _label("[F] Senju hücresi al"), "b": -0.6})
	var ct = LazyFx.g("SixPaths").corpse_target
	if _ok(ct):
		out.append({"k": "pain", "n": ct, "p": ct.global_position, "text": _label("[F] Kara alıcı sapla (bedeni al)"), "b": -0.35})
	for c in tree.get_nodes_in_group("catchables"):
		if not _ok(c) or c.global_position.distance_to(pp) > LOOT_R:
			continue
		var body: bool = c is Enemy
		var lb := String(c.get("catch_label")) if c.get("catch_label") != null else "Yakala!"
		out.append({"k": "loot", "n": c, "p": c.global_position + Vector3.UP * 0.3, "b": -0.45 if body else 0.1,
			"text": (_t("Üstünü ara: %s") % _t(String(c.display_name))) if body and String(c.display_name) != "" else _label(lb)})
	var qn = Missions.talk_target_near(pp, QUEST_R)
	if qn != null:
		out.append({"k": "quest", "n": qn, "p": qn.global_position + Vector3.UP * 1.4, "text": _t("Konuş: %s") % _t(String(qn.display)), "b": -0.4})
	_points(pp, out)
	if Time.get_ticks_msec() - _quiet_ms > QUIET_MS:
		_people(pl, qn, out)
	_rides(pl, out)
	return out


## Doors, shops, boards... (same rules as Interact.nearest, but all of them, not only the closest)
static func _points(pp: Vector3, out: Array) -> void:
	var VF = LazyFx.g("VillageFall")
	var fallen: bool = VF.any_down()
	for it in Interact.items:
		var r := float(it["radius"])
		if pp.distance_to(it["pos"]) >= maxf(r, Interact.DOOR_R):
			continue
		if String(it.get("kind", "")) == "enter":
			r = maxf(r, Interact.DOOR_R)
		if pp.distance_to(it["pos"]) >= r or String(it.get("label", "")) == "":
			continue
		if it.has("home_of") and String(it["home_of"]) != Progress.home():
			continue
		if fallen and String(it.get("room", "")) != "rogue_hideout" and VF.dead_at(it["pos"]):
			continue
		var who = it.get("npc")
		var p: Vector3 = who.global_position + Vector3.UP * 1.4 if _ok(who) else it["pos"] + Vector3.UP * 0.6
		out.append({"k": "point", "n": who if _ok(who) else null, "it": it, "p": p, "text": _label(String(it["label"])), "b": 9.0 if it.get("back", false) else 0.0})


static func _people(pl, qn, out: Array) -> void:
	var mates: Array = LazyFx.g("FieldTalk").near(pl)
	var cands: Array = pl.get_tree().get_nodes_in_group("talkers")
	for m in LazyFx.g("KageGuard").nodes:
		if _ok(m.get("node")):
			cands.append(m["node"])
	for am in [LazyFx.g("AkatsukiPanel").mate, WorldAkatsuki.mate, LazyFx.g("AkaRecruit").node]:
		if _ok(am) and am.has_meta("on_talk") and not am in cands:
			cands.append(am)
	cands.append_array(mates)
	var fs: Dictionary = LazyFx.g("Friends").all()
	var fight := -1   # asked only when somebody is in reach
	var pp: Vector3 = pl.global_position
	for c in cands:
		if not _ok(c) or c.global_position.distance_squared_to(pp) > 36.0 or c == qn or c.get("dead") == true or c.has_meta("corpse") or not c.is_visible_in_tree():
			continue
		if String(fs.get(String(c.get_meta("friend_id", "")), {}).get("status", "")) in ["öldü", "ölü"]:
			continue
		var mate: bool = c in mates
		if c.global_position.distance_to(pl.global_position) >= (LazyFx.g("FieldTalk").RANGE if mate else TALK_R):
			continue
		# people who walk with you are always around: only when you look straight at them, and never ahead of a body or a door
		var follows: bool = mate or c.has_meta("kage_guard") or c.has_meta("talk_face") or (c.get("follow") != null and is_instance_valid(c.get("follow")))
		if follows and _aim(pl, c.global_position) > deg_to_rad(28.0):
			continue
		if fight < 0:
			fight = 1 if pl.in_fight() else 0
		out.append({"k": "talk", "n": c, "p": c.global_position + Vector3.UP * 1.4, "text": _t("Konuş: %s") % _t(String(c.display)),
			"side": follows,
			"b": (0.6 if follows else 0.15) + 0.6 * fight})


static func _rides(pl, out: Array) -> void:
	var pp: Vector3 = pl.global_position
	for s in pl.get_tree().get_nodes_in_group("summons"):
		if _ok(s) and s.get("owner_f") == pl and not s.dead and s.def.get("mount", false) and pp.distance_to(s.global_position) < s.radius + 3.0 + s.height * 0.2:
			out.append({"k": "mount", "n": s, "p": s.global_position + Vector3.UP * s.height * 0.5, "text": _label("[F] Bin"), "b": 0.4, "d": 1.0})
	if pl.combat and pl.combat.modes and pl.combat.modes.cloak != null:
		for n in pl.get_tree().get_nodes_in_group("fighters"):
			if n is TailedBeast and n.ally_owner == pl and not n.dead and n.global_position.distance_to(pp) < float(n.height) * 0.6 + 8.0:
				out.append({"k": "beast", "n": n, "p": n.global_position + Vector3.UP * 3.0, "text": _label("[F] Bin"), "b": 0.6, "d": 1.0})
	var G = LazyFx.g("GedoWalker")
	var w = G.active
	if w == null or not is_instance_valid(w) or not is_instance_valid(w.g) or w.g.has_meta("leaving") or w.delay > 0.0 or w.owner_f != pl:
		return
	var d: Vector3 = pp - w.g.global_position
	d.y = 0.0
	if d.length() <= G.RIDE_REACH:
		out.append({"k": "gedo", "n": w.g, "p": w.g.global_position + Vector3.UP * 3.0, "text": _label("[F] Bin"), "b": 0.9, "d": 1.0})


## Angle between where the camera looks and the thing, seen from the player (flat)
static func _aim(pl, p: Vector3) -> float:
	var to: Vector3 = p - pl.global_position
	to.y = 0.0
	return 0.0 if to.length() < 0.3 else (pl.cam_forward() as Vector3).angle_to(to)


static func _score(pl, c: Dictionary) -> float:
	var to: Vector3 = c["p"] - pl.global_position
	to.y = 0.0
	var d := to.length()
	var a := _aim(pl, c["p"]) / deg_to_rad(40.0)
	if d < 1.2:
		a = minf(a, 0.25)   # standing on it: the look direction says little
	return a + float(c.get("d", d)) * 0.15 + float(c["b"]) - (STICKY if _same(c, cur) else 0.0)


## Once per frame from the HUD: chooses the target, returns the prompt text ("" = nothing)
static func tick(pl) -> String:
	var best := {}
	others = []
	if not Hud.dialog_open() and not Game.ui_open:
		best = _riding(pl)
		var td = LazyFx.g("Awareness").td_target
		if best.is_empty() and _ok(td) and not td.is_dead():
			best = {"k": "kill", "n": td, "p": td.global_position + Vector3.UP * 1.2, "text": _label("[F] Sessiz suikast"), "b": 0.0}
		if best.is_empty():
			var l := _collect(pl)
			for c in l:
				c["s"] = _score(pl, c)
			l.sort_custom(func(a, b): return a["s"] < b["s"])
			if not l.is_empty():
				best = l[0]
				others = l.slice(1).filter(func(c): return c["text"] != best["text"] and float(c["b"]) < 5.0 and not c.get("side", false))   # companions are always there: not worth listing
	if not _same(best, cur) and not (best.is_empty() and cur.is_empty()):
		_prev = cur
		_switch_ms = Time.get_ticks_msec()
	cur = best
	return String(cur.get("text", ""))


## F: does what the prompt says. False = nothing was offered
static func press(main) -> bool:
	var pl = main.player
	var c := cur
	if Time.get_ticks_msec() - _switch_ms < GRACE_MS and not _prev.is_empty() and _still(pl, _prev):
		c = _prev
	if c.is_empty():
		return Time.get_ticks_msec() - _quiet_ms < QUIET_MS
	var n = c["n"]
	if n != null and not is_instance_valid(n):
		return true
	match String(c["k"]):
		"off":
			if not TailedBeasts.ride_toggle(pl) and not LazyFx.g("GedoWalker").ride_toggle(pl) and n != null:
				n._dismount()
		"kill":
			LazyFx.g("Awareness").takedown(pl, n)
		"eyes":
			pl.combat.modes.eyes._steal(n)
		"cells":
			pl.combat.modes.eyes._take_cells(n)
		"pain":
			LazyFx.g("SixPaths").take(n)
		"loot":
			_quiet_ms = Time.get_ticks_msec()
			n.catch()
		"mount":
			n._mount(pl)
		"beast":
			TailedBeasts.ride_toggle(pl)
		"gedo":
			LazyFx.g("GedoWalker").ride_toggle(pl)
		"quest", "talk":
			_speak(n, func(): n.talk())
		"point":
			if n != null:   # a service run by a person: they turn to you
				var to: Vector3 = pl.global_position - n.global_position
				n.facing = atan2(-to.x, -to.z)
				n.wait = 4.0
				if n.model:
					n.model.rotation.y = n.facing
					n.model.play("talk", 0.2)
				pl.facing = atan2(to.x, to.z)
			_speak(n, func(): Progress.interact(c["it"]))
	return true


## The conversation camera goes to this person, not to whoever stands nearest
static func _speak(n, act: Callable) -> void:
	Hud.forced_speaker = n
	act.call()
	if Hud.forced_speaker == n:
		Hud.forced_speaker = null


static func _still(pl, c: Dictionary) -> bool:
	return _collect(pl).any(func(x): return _same(x, c))


## Marker over the target in the world + the other things in reach, small, under the prompt
static func draw(hud) -> void:
	if _mark == null or not is_instance_valid(_mark):
		_mark = LazyFx.g("UI").key_badge("F", 15)
		_mark.mouse_filter = Control.MOUSE_FILTER_IGNORE
		hud.game_hud.add_child(_mark)
		_more = LazyFx.g("UI").label("", 15, Color(0.85, 0.82, 0.74, 0.75), HORIZONTAL_ALIGNMENT_CENTER, true)
		_more.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
		_more.mouse_filter = Control.MOUSE_FILTER_IGNORE
		hud.game_hud.add_child(_more)
	var cam: Camera3D = hud.get_viewport().get_camera_3d()
	var show: bool = not cur.is_empty() and cur["k"] != "off" and float(cur["b"]) < 5.0 and cam != null and not cam.is_position_behind(cur["p"])
	_mark.visible = show
	if show:
		_mark.get_child(0).text = Keys.name("interact")
		var up: Vector3 = Vector3.UP * (0.75 if cur["k"] in ["talk", "quest"] else (0.1 if cur["k"] in ["loot", "eyes", "cells", "pain"] else 0.5))
		var s: Vector2 = hud.game_hud.get_global_transform().affine_inverse() * cam.unproject_position(cur["p"] + up)
		_mark.position = s - _mark.size * 0.5
	var names: Array = []
	for o in others:
		if not o["text"] in names and names.size() < 2:
			names.append(o["text"])
	_more.visible = not names.is_empty() and hud.prompt_box.visible
	if _more.visible:
		_more.text = "   ·   ".join(names)
		_more.reset_size()
		_more.offset_left = -_more.size.x * 0.5
		_more.offset_right = _more.size.x * 0.5
		_more.offset_top = -146.0
		_more.offset_bottom = -124.0
