extends "res://scripts/actors/enemy.gd"
## Göreve seninle giden takım arkadaşı: haritada kendi yolunu bulur (engelin üstünden atlar, duvara tırmanır, dev sıçrayış yapar), iş yaparken
## görev pozlarını kullanır. Dövüşü oyunun kendi dövüşçüsü yürütür.
## Temel: topluluk modu "Better Team Missions" 1.3.0; oyunun güncel takım düzeni, tören ve kayıt sistemine göre düzeltildi (2026-12-31).

const CLIMB = 15.0
var climbing = false
var climb_n = Vector3.ZERO
var climb_xf = Transform3D()
var probe_t = 0.0
var climbs = 0
var tops = {}
var run_dir = Vector3.ZERO
var run_from = Vector3.ZERO
var run_s = 0.0
var run_y = 0.0
var run_vy = 0.0
var run_off = 0.0
var jump_v = 0.0
var jump_t = 2.0
var big_jumps = 0
var unstuck = 0
var watch_t = 0.0
var watch_d = 0.0
var watch_aim = Vector3.INF
var stuck_at = Vector3.INF
var post = Vector3.ZERO
var post_t = 0.0
var goal = Vector3.INF
var route = []
var stop_r = 2.5
var hold = false
var stuck_n = 0
var hop_t = 2.0
var look_at_player = true
var task_rest = 0.0
var posed = false


func _init() -> void:
	speed = 17.0   # speed ve nav artık Enemy'de (yol bulma ortak)

# Working: the game's own mission poses, held until the job ends or something happens.
func pose(kind, extra):
	stop_climb()
	goal = Vector3.INF
	model.overlay.set_pose("ninja_run", 0.0)
	MissionWork.I()._pose(self, kind, extra)
	posed = true

func unpose():
	if not posed: return
	posed = false
	if is_instance_valid(MissionWork.inst): MissionWork.inst._clear_pose(self)

func face(p):
	var v = p - global_position
	if Vector2(v.x, v.z).length() < 0.05: return
	facing = atan2(-v.x, -v.z)
	model.rotation.y = facing

func go(to, radius = 2.5):
	stop_r = radius
	hold = false
	if goal != Vector3.INF and goal.distance_to(to) < 4.0:
		goal = to
		if route.size() > 0: route[route.size() - 1] = to
		return
	goal = to
	route = []
	stuck_n = 0
	route = [to]
	LazyFx.g("NpcNav").reset(self)

func arrived():
	return goal == Vector3.INF or Vector2(goal.x - global_position.x, goal.z - global_position.z).length() <= stop_r + 0.5

func rest(dt):
	step_move(Vector3.ZERO, dt, false)
	model.overlay.set_pose("ninja_run", 0.0)
	model.play("idle", 0.25)
	if look_at_player and Game.player != null:
		var v = Game.player.global_position - global_position
		facing = lerp_angle(facing, atan2(-v.x, -v.z), minf(1.0, dt * 4.0))
		model.rotation.y = facing

func _physics_process(dt):
	if posed and (dead or state != "idle" or target != null): unpose()
	if climbing and has_meta("dal_ucus"): stop_climb()
	if climbing and not Game.paused:
		if dead or state != "idle" or target != null: stop_climb()
		else:
			climb(dt)
			return
	super._physics_process(dt)

func _patrol(dt):
	if has_meta("takim_gizli"):   # takım düzeni "Beni izle": oyuncu siniyor, arkadaş da siner (yeri squad verir)
		if posed: unpose()
		super._patrol(dt)
		return
	home = global_position
	wander_to = home
	if posed:
		step_move(Vector3.ZERO, dt, false)
		return
	if hold or arrived():
		rest(dt)
		return
	var aim = route[0]
	var v = aim - global_position
	v.y = 0.0
	while route.size() > 1 and v.length() < 6.0:
		route.pop_front()
		LazyFx.g("NpcNav").reset(self)
		aim = route[0]
		v = aim - global_position
		v.y = 0.0
	if v.length() < 0.3:
		rest(dt)
		return
	var dir = v.normalized()
	probe_t -= dt
	if probe_t <= 0.0 and speed > 5.0:
		probe_t = 0.08
		if obstacle(dir, v.length()): return
	dir = LazyFx.g("NpcNav").steer(self, dir, dt)
	if unstick(v, dt): return
	var pace = minf(speed, 2.0 + v.length() * 1.5) if route.size() == 1 else speed
	step_move(dir * pace, dt)
	var sprint = pace > 12.0
	model.play("run" if pace > 5.0 else "walk", 0.15, clampf(pace / (16.0 if sprint else 10.0), 0.7, 1.6) if pace > 5.0 else 1.0)
	model.overlay.set_pose("ninja_run", 1.0 if sprint else 0.0)
	jump_t -= dt
	if jump_t <= 0.0 and sprint and grounded: chakra_jump(dir, v.length())

# No real progress for a moment: go over whatever is there. Teleport only if that keeps failing.
func unstick(v, dt):
	if speed < 4.0 or v.length() < 4.0: return false
	watch_t += dt
	if watch_t < 0.7: return false
	var gain = watch_d - v.length()
	var fresh = watch_t < 1.5 and watch_aim.distance_to(goal) < 4.0
	watch_t = 0.0
	watch_d = v.length()
	watch_aim = goal
	if not fresh or gain > minf(speed, 8.0) * 0.2: return false
	unstuck += 1
	stuck_n = stuck_n + 1 if global_position.distance_to(stuck_at) < 12.0 else 1
	stuck_at = global_position
	if stuck_n >= 3:
		stuck_n = 0
		blink(v.normalized() * minf(12.0, v.length()))
	else: start_climb(-v.normalized())
	return true

# The player's big chakra leap, over whatever is in the way.
func chakra_jump(dir, left):
	jump_t = randf_range(2.5, 5.5)
	var k = randf_range(0.2, 0.8)
	var up = lerpf(15.0, 25.0, k)
	var fast = lerpf(28.0, 46.0, k)
	var far = fast * up / 16.0
	if left < far + 8.0: return false
	var pp = Game.player.global_position
	var land = global_position + dir * far
	var gap = Vector2(land.x - pp.x, land.z - pp.z).length()
	if gap > 130.0 and gap > global_position.distance_to(pp): return false
	if not climbing:
		var head = global_position + Vector3.UP * 1.5
		if not hit(head, head + Vector3.UP * 12.0).is_empty(): return false
		start_climb(-dir)
	run_vy = up
	jump_v = fast
	big_jumps += 1
	FX.dust(global_position, 0.9)
	FX.speed_lines(global_position + Vector3.UP, dir)
	Sfx.play("whoosh", global_position, 0.8, 0.6)
	return true

func hit(from, to):
	var q = PhysicsRayQueryParameters3D.create(from, to, 1)
	q.exclude = [get_rid()]
	return get_world_3d().direct_space_state.intersect_ray(q)

# Jump low things, run up tall ones. Trees and posts are left to the game's steering.
func obstacle(dir, left):
	if not grounded: return false
	var p = global_position
	var reach = radius + 1.4
	if left < reach + 1.0: return false
	if Game.terrain_height(p.x + dir.x * 1.2, p.z + dir.z * 1.2) - p.y > 1.5:
		start_climb(-dir)
		return true
	var h = hit(p + Vector3.UP * 0.9, p + Vector3.UP * 0.9 + dir * reach)
	if h.is_empty() or h["normal"].y > 0.72: return false
	var n = Vector3(h["normal"].x, 0, h["normal"].z)
	if n.length() < 0.1: return false
	n = n.normalized()
	if n.dot(dir) > -0.3: return false
	var side = Vector3(dir.z, 0, -dir.x) * 1.6
	var wide = 0
	for o in [side, -side]:
		if not hit(p + o + Vector3.UP * 0.9, p + o + Vector3.UP * 0.9 + dir * (reach + 2.0)).is_empty(): wide += 1
	if wide == 0: return false
	if hit(p + Vector3.UP * 3.0, p + Vector3.UP * 3.0 + dir * (reach + 2.0)).is_empty():
		hop(dir, 9.0, 14.5)
		return true
	start_climb(-dir)
	return true

func start_climb(n):
	climbing = true
	climbs += 1
	run_dir = -n
	run_from = global_position
	run_s = 0.0
	run_y = global_position.y
	run_vy = 0.0
	run_off = 0.0
	jump_v = 0.0
	tops.clear()
	climb_xf = model.transform
	velocity = Vector3.ZERO
	grounded = false

func stop_climb():
	if not climbing: return
	climbing = false
	model.transform = climb_xf
	model.rotation = Vector3(0, facing, 0)
	model.overlay.set_pose("ninja_run", 0.0)
	model.overlay.set_pose("leap", 0.0)
	LazyFx.g("NpcNav").reset(self)

# Height of whatever is on top (roof, wall, cliff, ground) at a step of the straight line.
func top_at(i):
	if not tops.has(i):
		var q = run_from + run_dir * (i * 0.5)
		var g = Game.ground_height(q.x, q.z)
		var h = hit(Vector3(q.x, maxf(g, run_from.y) + 160.0, q.z), Vector3(q.x, g - 0.5, q.z))
		tops[i] = [g if h.is_empty() else maxf(g, h["position"].y), g]
	return tops[i]

func open_ahead(i):
	for k in 6:
		var t = top_at(i + k)
		if t[0] - t[1] > 0.4 or absf(top_at(i + k + 1)[1] - t[1]) > 0.7: return false
	return true

# Goes straight over what is in the way: up the wall, across the roof, down the other side.
func climb(dt):
	# The destination moved or was passed on the way: turn toward it instead of running on.
	var to = Vector3(goal.x - global_position.x, 0, goal.z - global_position.z)
	if goal == Vector3.INF or to.length() < stop_r + 1.0:
		stop_climb()
		return
	if to.normalized().dot(run_dir) < 0.5:
		run_dir = to.normalized()
		run_from = Vector3(global_position.x, run_from.y, global_position.z)
		run_s = 0.0
		run_off = 0.0
		tops.clear()
	var i = int(run_s * 2.0)
	var floor_y = top_at(i)[0]
	var on_top = run_y <= floor_y + 0.05 and run_vy <= 0.0
	if on_top and run_s > 0.5 and (open_ahead(i) or run_s > 250.0):
		stop_climb()
		global_position.y = floor_y + 0.02
		velocity = run_dir * speed
		grounded = true
		return
	if hold and on_top:
		rest_pose()
		return
	if on_top:
		jump_v = 0.0
		jump_t -= dt
		if jump_t <= 0.0 and speed > 12.0: on_top = not chakra_jump(run_dir, Vector2(goal.x - global_position.x, goal.z - global_position.z).length())
	var front = maxf(top_at(i + 1)[0], top_at(i + 2)[0])
	var wall = front > run_y + 0.7
	if wall:
		run_vy = 0.0
		jump_v = 0.0
		run_y = minf(run_y + CLIMB * dt, front)
		# Hug the real wall when the roof sticks out above it.
		var c = run_from + run_dir * run_s
		c.y = run_y + 0.9
		var h = hit(c, c + run_dir * 3.5)
		var n = -run_dir
		var gap = 0.0
		if not h.is_empty():
			gap = clampf(Vector2(h["position"].x - c.x, h["position"].z - c.z).length() - radius, 0.0, 3.0)
			var hn = Vector3(h["normal"].x, 0, h["normal"].z)
			if hn.length() > 0.3: n = hn.normalized()
		run_off = move_toward(run_off, gap, 10.0 * dt)
		climb_n = n
	else:
		run_s += (speed if on_top else maxf(jump_v, maxf(speed * 0.75, 9.0))) * dt
		run_off = move_toward(run_off, 0.0, 10.0 * dt)
		var y = top_at(int(run_s * 2.0))[0]
		if on_top and run_y - y > 1.5: run_vy = 6.0
		if on_top and run_vy <= 0.0 and run_y - y <= 1.5: run_y = y
		else:
			run_vy -= 32.0 * dt
			run_y += run_vy * dt
			if run_y <= y:
				run_y = y
				run_vy = 0.0
	var p = run_from + run_dir * (run_s + run_off)
	p.y = run_y
	global_position = p
	velocity = Vector3.ZERO
	facing = atan2(-run_dir.x, -run_dir.z)
	var size = climb_xf.basis.get_scale().x
	model.overlay.set_pose("leap", 1.0 if not wall and run_vy != 0.0 else 0.0)
	if wall:
		var right = Vector3.UP.cross(climb_n).normalized()
		var fwd = climb_n.cross(right).normalized()
		model.global_transform = Transform3D(Basis(right, climb_n, -fwd).scaled(Vector3.ONE * size), p + Vector3.UP * 0.9 - climb_n * (radius - 0.02))
		model.play("run", 0.12, 1.4)
		model.overlay.set_pose("ninja_run", 1.0)
		return
	model.transform = climb_xf
	model.rotation = Vector3(0, facing, 0)
	if run_vy != 0.0: model.play("jump", 0.08, 1.4)
	else:
		model.play("run", 0.12, 1.1)
		model.overlay.set_pose("ninja_run", 1.0)

func rest_pose():
	model.play("idle", 0.2)
	model.overlay.set_pose("ninja_run", 0.0)

func hop(dir, forward, up):
	velocity = dir * forward + Vector3.UP * up
	_climb_on = false
	grounded = false
	state = "leap"
	state_t = 0.0
	model.play("jump", 0.05, 1.5, true)
	model.overlay.set_pose("leap", 1.0)

# Last resort when an obstacle cannot be walked around or jumped.
func blink(off):
	var q = Missions.open_ground(global_position + off, 8.0)
	FX.smoke_puff(global_position + Vector3.UP, 0.6, 8)
	place(q)
	FX.smoke_puff(q + Vector3.UP, 0.6, 8)

func place(q):
	stop_climb()
	global_position = q
	velocity = Vector3.ZERO
	target = null
	if state != "idle":
		state = "idle"
		model.overlay.set_pose("leap", 0.0)
	var g = goal
	goal = Vector3.INF
	if g != Vector3.INF: go(g, stop_r)
