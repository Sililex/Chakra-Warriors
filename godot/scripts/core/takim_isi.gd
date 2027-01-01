extends RefCounted
## Görevdeki el işini (toplama, iz arama, boyama, fener yakma...) takımla paylaştırır. Genin takımı ve jōnin'in öğrencileri aynı kodu kullanır.
## Temel: topluluk modu "Better Team Missions" 1.3.0; oyunun güncel takım düzeni, tören ve kayıt sistemine göre düzeltildi (2026-12-31).

const CARRY = ["", "item", "herb", "weed", "clue"]
const TASKS = ["paint", "lamp", "tag"]
const GOT = ["Buldum!", "Aldım.", "Burada bir tane daha.", "Bir tane daha tamam.", "Bu benim."]
const LENGTH = {"clue": 2.6, "paint": 4.2, "lamp": 1.5, "tag": 1.3, "herb": 1.9, "weed": 2.0, "spot": 1.5, "": 1.2}
var key = ""
var st = null
var started = false
var share = 0       # how many the team does
var done = 0        # how many it has done
var mine = 0        # the player's part
var jobs = {}
var skip = {}
var told = false
var mishap = ""
var mishap_at = 0
var idle_t = 0.0
var rush = false

static func num(t, a, b):
	return String(t).replace("(%d)" % a, "(%d)" % b)

# More to gather and more lying around, so the player still gathers about as much as before.
static func enlarge(m, workers, from):
	if workers < 1 or not m.has("steps"): return
	for i in range(from, m["steps"].size()):
		var s = m["steps"][i]
		if s.get("kind", "") != "collect" or s.has("cw_own") or not String(s.get("work", "")) in CARRY: continue
		var own = int(s["n"])
		if own < 2: continue
		var total = mini(own + clampi(roundi(own * 0.5), 1, 4) * workers, 14 if String(s.get("work", "")) == "weed" else 20)
		if total <= own: continue
		s["cw_own"] = own
		s["cw_all"] = total
		s["n"] = total
		s["text"] = num(s["text"], own, total)

# Gives a mission its normal size back when the mod is turned off.
static func shrink(m):
	if not m.has("steps"): return
	var now = int(m.get("step", 0))
	for i in m["steps"].size():
		var s = m["steps"][i]
		if not s.has("cw_own"): continue
		if i >= now:
			var all = int(s["n"])
			var n = int(s["cw_own"])
			if i == now: n = clampi(n, int(Missions.st.get("n", 0)) + 1, all)
			s["n"] = n
			s["text"] = num(s["text"], all, n)
		s.erase("cw_own")
		s.erase("cw_all")

# Back to the normal amount for the step under way.
static func trim(s):
	var all = int(s["n"])
	var n = clampi(int(s["cw_own"]), int(Missions.st.get("n", 0)) + 1, all)
	s["n"] = n
	s["text"] = num(s["text"], all, n)
	s.erase("cw_own")
	s.erase("cw_all")
	Missions.active()["desc"] = s["text"]
	Hud.objective_changed()

func sync():
	if key == Missions._key() and is_same(st, Missions.st): return
	stop()
	key = Missions._key()
	st = Missions.st
	started = false
	share = 0
	done = 0
	told = false
	skip.clear()
	mishap = ""
	idle_t = 0.0

func stop():
	for n in jobs.keys(): drop(n)
	jobs.clear()

# Only work that can be split: never while guards must not notice anyone.
func possible():
	var s = Missions._cur()
	var k = String(s.get("kind", ""))
	var w = String(s.get("work", ""))
	if k == "collect": return w in CARRY and int(s.get("n", 1)) > 1
	return k == "points" and int(s.get("n", 1)) > 1 and (w == "" or w in TASKS) and not s.has("guards")

# The nearest enemy involved with the player or a teammate, or null.
static func foe_near(pp, reach):
	var best = null
	var close = reach
	for f in Engine.get_main_loop().get_nodes_in_group("fighters"):
		if not is_instance_valid(f) or not f is Enemy or f.is_dead() or f.team == "player" or f.target == null or not is_instance_valid(f.target): continue
		var d = f.global_position.distance_to(pp)
		if d > close or not Combat.hostile(f, Game.player): continue
		if f.target == Game.player or f.target.has_meta("teammate"):
			close = d
			best = f.global_position
	return best

func total():
	return int(Missions._cur().get("n", 0))

func left():
	return total() - int(Missions.st.get("n", 0))

func begin(amount, danger):
	started = true
	share = clampi(amount, 0, left())
	mine = left() - share
	if share < 2: return
	var r = randf()
	mishap_at = randi_range(1, maxi(1, share - 2))
	if r < 0.1: mishap = "slip"
	elif r < 0.2 and danger: mishap = "foe"

func busy():
	return started and share > 0 and left() > 0

func finished():
	return done >= share

func targets():
	var out = []
	for n in Missions.step_nodes:
		if is_instance_valid(n) and n is Pickup and not n.is_queued_for_deletion(): out.append({"node": n, "pos": n.global_position, "work": ""})
	for it in Interact.items:
		if it.get("kind", "") != "quest" or it.get("qkey", "") != key: continue
		var w = String(it.get("work", ""))
		if w == "":
			if it.has("node"): continue
			for n in Missions.step_nodes:
				if is_instance_valid(n) and n.has_meta("qp") and is_same(n.get_meta("qp"), it): out.append({"node": n, "pos": it["pos"], "work": "", "it": it})
		elif is_instance_valid(it.get("node")): out.append({"node": it["node"], "pos": it["pos"], "work": w, "it": it})
	return out

# The closest free one, leaving the ones next to the player to the player.
func choose(n):
	var best = null
	var score = INF
	var pp = Game.player.global_position
	for g in targets():
		if skip.has(g["node"]) or jobs.values().any(func(j): return j["node"] == g["node"]): continue
		var d = n.global_position.distance_to(g["pos"])
		var near = pp.distance_to(g["pos"])
		if near < 7.0 and not rush: d += 60.0 - near * 4.0
		if d < score:
			score = d
			best = g
	return best

# Returns false when this teammate has nothing to do.
func tick(n, who, step, careful = false):
	if jobs.has(n):
		var j = jobs[n]
		if not is_instance_valid(j["node"]) or j["node"].is_queued_for_deletion():
			drop(n)
			return true
		j["t"] += step
		if j["act"]:
			if j["t"] >= j["len"]: finish(n, who)
		else: approach(n, j)
		return true
	n.task_rest -= step
	if done + jobs.size() >= share: return false
	if n.task_rest > 0.0:
		if n.arrived(): return true
		n.speed = 4.0
		return true
	var g = choose(n)
	if g == null: return false
	g["t"] = 0.0
	g["act"] = false
	g["len"] = LENGTH.get(g["work"], 1.4)
	jobs[n] = g
	if mishap == "foe" and done >= mishap_at and not careful: ambush(n, who)
	return true

func approach(n, j):
	var to = j["node"].global_position
	var away = n.global_position - to
	away.y = 0.0
	var gap = 0.6
	if j["work"] in ["", "tag"] and j.has("it"): gap = 1.0
	if j["work"] == "spot" or j["work"] == "tag": away = j["node"].global_transform.basis.z
	elif j["work"] == "paint": away = j["it"]["nrm"]
	elif j["work"] == "lamp":
		to = j["node"].get_meta("paper").global_position
		away = n.global_position - to
		away.y = 0.0
	if away.length() < 0.05: away = Vector3.BACK
	var at = to + away.normalized() * gap
	var d = Vector2(at.x - n.global_position.x, at.z - n.global_position.z).length()
	n.look_at_player = false
	n.speed = 17.0 if d > 25.0 else (8.0 if d > 10.0 else 4.5)
	n.go(at, 0.0)
	if d > 0.8 and j["t"] < 14.0: return
	if d > 6.0:
		# Out of reach from here: leave it to someone else.
		skip[j["node"]] = true
		jobs.erase(n)
		return
	if j.has("it"):
		if not Interact.items.has(j["it"]):
			jobs.erase(n)
			return
		Interact.items.erase(j["it"])
	# The last half step, so the hands really reach it.
	if d < 1.5:
		at.y = maxf(Game.ground_height(at.x, at.z), n.global_position.y - 0.4)
		n.create_tween().tween_property(n, "global_position", at, 0.3)
	j["act"] = true
	j["t"] = 0.0
	pose(n, j)

func pose(n, j):
	var w = j["work"]
	var to = j["node"].global_position
	var low = {"sit": "seiza", "anim": "idle", "at": to, "lift": 0.0}
	n.face(to if w != "lamp" else j["node"].get_meta("paper").global_position)
	match w:
		"clue": n.pose("examine", low)
		"weed": n.pose("pull", low)
		"herb": n.pose("cut", low)
		"item": n.pose("cut" if String(j["it"].get("act", "")) == "cut" else "grab_low", low)
		"paint": paint(n, j)
		"lamp": n.pose("slap", {"anim": "idle", "at": j["node"].get_meta("paper").global_position - Vector3.UP * 0.28})
		"spot", "tag": n.pose("slap", {"anim": "idle", "at": to + j["node"].global_transform.basis.z.normalized() * 0.4 + Vector3.UP * 0.62})
		_:
			if j.has("it"): n.pose("slap", {"anim": "idle", "at": to + Vector3.UP * 0.9})
			else: n.pose("grab_low", low)

func paint(n, j):
	var p = j["node"]
	var nrm = j["it"]["nrm"]
	var side = Vector3(nrm.z, 0, -nrm.x)
	var mid = p.global_position + nrm * 0.03
	n.pose("paint", {"anim": "idle", "nrm": nrm, "tip": mid + Vector3.UP * 1.05 - side * 0.5})
	var s = MissionWork.I().st.get(n)
	var tw = p.create_tween()
	var k = 0
	for b in p.get_meta("boards"):
		var x = side * ((k - 1) * 0.5)
		var mat = b.material_override
		tw.tween_method(func(v): s["tip"] = mid + x + Vector3.UP * lerpf(1.05, 0.4, absf(1.0 - v)), 0.0, 2.0, 1.3)
		tw.parallel().tween_property(mat, "shader_parameter/tint", MissionWork.I().paint_col.darkened(0.04 * (k % 2)), 1.2)
		k += 1
	j["tween"] = tw

func finish(n, who):
	var j = jobs[n]
	var node = j["node"]
	var w = j["work"]
	if mishap == "slip" and done >= mishap_at and w != "paint":
		mishap = ""
		slip(n, who, j)
		return
	jobs.erase(n)
	n.unpose()
	n.task_rest = randf_range(0.3, 0.9) if rush else randf_range(0.9, 2.6)
	if Missions._key() != key: return
	done += 1
	idle_t = 0.0
	var top = node.get_node_or_null("top") if w in ["herb", "weed", "item"] else null
	if top != null:
		var W = MissionWork.I()
		var keep = top.global_transform
		node.remove_child(top)
		var to = n
		if w == "weed": to = W.pile(String(j["it"].get("pile", "weeds")), j["it"].get("pile_at", node.global_position))
		to.add_child(top)
		top.global_transform = keep
		if w == "weed" and top.has_node("root"): top.get_node("root").visible = true
		var tw = top.create_tween()
		tw.tween_property(top, "position", Vector3(randf_range(-0.14, 0.14), 0.3 + to.get_child_count() * 0.03, randf_range(-0.14, 0.14)) if w == "weed" else Vector3(0.0, 0.8, 0.0), 0.45)
		if w != "weed":
			tw.parallel().tween_property(top, "scale", top.scale * 0.2, 0.45)
			tw.tween_callback(top.queue_free)
	var at = n.global_position + Vector3.UP * 1.9
	if w == "clue": Combat.popup_text(at, String(j["it"].get("find", "Bir iz...")), Color(0.85, 0.95, 1.0))
	elif randf() < 0.4: Combat.popup_text(at, GOT.pick_random(), Color(1.0, 0.9, 0.7))
	Sfx.play("seal" if w in ["spot", "tag"] else "pickup", node.global_position, 0.6, 1.2)
	match w:
		"paint": node.set_meta("done", true)
		"lamp": light(node)
		"tag":
			var tag = MissionWork.I()._tag_mesh()
			node.add_child(tag)
			tag.position = Vector3(0, 0.62, 0.46)
			MissionWork.I().tagged.append(node)
		"spot":
			var glow = node.get_node_or_null("glow")
			if glow != null: glow.visible = true
		_: node.queue_free()
	if w == "" and not j.has("it"): Missions.on_pickup(node.item)
	else: Missions.work_done(j["it"])

func light(node):
	var paper = node.get_meta("paper")
	var mat = paper.material_override
	mat.emission_enabled = true
	mat.emission = Color(1.0, 0.72, 0.36)
	mat.emission_energy_multiplier = 2.4
	mat.albedo_color = Color(1.0, 0.86, 0.6)
	var l = OmniLight3D.new()
	l.light_color = Color(1.0, 0.72, 0.4)
	l.light_energy = 1.6
	l.omni_range = 9.0
	paper.add_child(l)

# Interrupted (fight, step over): whatever was being handled is free again.
func drop(n):
	var j = jobs.get(n)
	jobs.erase(n)
	if is_instance_valid(n): n.unpose()
	if j == null: return
	if j.has("tween") and j["tween"].is_valid(): j["tween"].kill()
	if j["act"] and j.has("it") and is_instance_valid(j["node"]) and Missions._key() == key and not Interact.items.has(j["it"]): Interact.add(j["it"])

# Sometimes a teammate ruins one. There are spares on the ground, otherwise it only costs time.
func slip(n, who, j):
	Hud.msg("%s: \"%s\"" % [who, "Dur, izlerin üstüne bastım. Bir saniye." if j["work"] == "clue" else "Ah! Bunu mahvettim. Bir daha deneyeyim."], Color(1.0, 0.85, 0.5), 5.0)
	if not j["work"] in ["", "item", "herb", "weed"] or (j.has("it") and j["work"] == "") or targets().size() <= left():
		j["t"] = -1.5
		pose(n, j)
		return
	jobs.erase(n)
	n.unpose()
	n.task_rest = 1.5
	FX.dust(j["node"].global_position, 0.6)
	j["node"].queue_free()

func ambush(n, who):
	mishap = ""
	var rank = String(Missions.active().get("rank", "D"))
	var dir = n.global_position - Game.player.global_position
	dir.y = 0.0
	if dir.length() < 1.0: dir = Vector3.FORWARD
	for i in (1 if rank == "D" else 2):
		var a = Enemy.archetype("bandit", i)   # pusu: yakındaki haydut; görev bitince onunla birlikte kalkar
		Enemy.arm(a)
		a["respawn"] = false
		Missions._rank_scale(a, rank)
		var e = Enemy.new()
		e.setup(a)
		e.set_meta("mission", true)
		n.get_tree().current_scene.add_child(e)
		var q = Missions.open_ground(n.global_position + dir.normalized().rotated(Vector3.UP, i * 0.6 - 0.3) * 13.0, 10.0)
		e.global_position = q
		e.home = q
		e.wander_to = q
		e.target = n
		e.state = "chase"
		Missions.step_nodes.append(e)
	Combat.popup_text(n.global_position + Vector3.UP * 2.0, "Yardım!", Color(1.0, 0.5, 0.4))
	Hud.msg("%s: \"Burada düşman var! Yardım edin!\"" % who, Color(1.0, 0.55, 0.45), 6.0)

# Keeps the player informed, and never lets a stuck teammate block the mission.
func watch(step, someone):
	if not busy(): return
	for n in jobs.keys():
		if not is_instance_valid(n) or n.is_dead(): drop(n)
	var own = int(Missions.st.get("n", 0)) - done
	if not told and share > 0:
		if finished():
			told = true
			if someone != "": Hud.msg("%s: \"Bizim payımız bitti. Acele etme.\"" % someone, Color(0.6, 1.0, 0.7), 5.0)
		elif mine > 0 and own >= mine:
			told = true
			rush = true
			Hud.msg("Senin payın bitti. Diğerleri kendi işlerini bitiriyor.", Color(0.6, 0.85, 1.0), 5.0)
	idle_t += step
	if idle_t < 45.0 or finished() or own < mine: return
	idle_t = 30.0
	skip.clear()
	for g in targets():
		if jobs.values().any(func(j): return j["node"] == g["node"]): continue
		done += 1
		if g.has("it"):
			Interact.items.erase(g["it"])
			if not g["work"] in ["paint", "lamp", "tag", "spot"]: g["node"].queue_free()
			Missions.work_done(g["it"])
		else:
			var esya = g["node"].item
			g["node"].queue_free()
			Missions.on_pickup(esya)
		return
