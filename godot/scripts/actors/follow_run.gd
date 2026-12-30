extends RefCounted
## Teammates keep pace with the player: they hold their place beside you at whatever speed you travel (jog, ninja run, full speed).
## Before, a follower ran at a fixed 7.5 m/s while the player jogs at 11 and sprints at 17-23: it fell behind and teleported.

const NEAR := 12.0      # a "home" further than this from the player is a post or a rest spot, not a place beside the player
const MOVING := 4.0     # player speed (m/s) from which the formation runs along
const CATCH_UP := 10.0  # how much faster than the player a follower may run to close a gap


## Called while the follower has no target. True = moved here; false = the usual walk / stand.
static func step(e, dt: float) -> bool:
	var pl = Game.player
	if pl == null or not is_instance_valid(pl) or not e.has_meta("teammate"):
		return false
	var pp: Vector3 = pl.global_position
	if e.get_meta("fr_home", Vector3.INF) != e.home:   # the follow loops move "home" every 0.4 s: remember the place relative to the player
		e.set_meta("fr_home", e.home)
		e.set_meta("fr_off", e.home - pp)
	var off: Vector3 = e.get_meta("fr_off")
	off.y = 0.0
	if off.length() > NEAR:
		stop(e)
		return false
	var pv := Vector3(pl.velocity.x, 0.0, pl.velocity.z)
	var gap: Vector3 = pp + off - e.global_position
	gap.y = 0.0
	if pv.length() < MOVING and gap.length() < 9.0:
		stop(e)
		return false
	var v := (pv + gap * 1.5).limit_length(maxf(pv.length(), 6.0) + CATCH_UP)
	if e._ledge_ahead(v):
		return false
	v = _around(e, v, gap, dt)
	if v == Vector3.ZERO:
		return true
	e.step_move(v, dt)
	e.model.play("run", 0.2)
	var fast := v.length() > 13.0
	if fast != bool(e.get_meta("fr_fast", false)):
		e.set_meta("fr_fast", fast)
		e.model.overlay.set_pose("ninja_run", 1.0 if fast else 0.0)
	return true


## Caught on a trunk, rock or wall: run along it, the other way if that does not help; still stuck and left behind = rejoin in a puff of smoke
static func _around(e, v: Vector3, gap: Vector3, dt: float) -> Vector3:
	var p: Vector3 = e.global_position
	var st: Dictionary = e.get_meta("fr_st", {})
	if st.is_empty():
		st = {"p": p, "t": 0.0, "stuck": 0.0, "turn": 0.0, "side": 1.0 if randf() < 0.5 else -1.0}
		e.set_meta("fr_st", st)
	st["t"] += dt
	st["turn"] = maxf(0.0, float(st["turn"]) - dt)
	if st["t"] >= 0.25:
		var made: float = Vector2(p.x - st["p"].x, p.z - st["p"].z).length() / float(st["t"])
		if made < v.length() * 0.3:
			st["stuck"] += st["t"]
			if st["turn"] <= 0.0 or made < 1.0:
				st["side"] = -float(st["side"])
				st["turn"] = 0.9
		else:
			st["stuck"] = maxf(0.0, float(st["stuck"]) - float(st["t"]) * 0.5)
		st["p"] = p
		st["t"] = 0.0
	if st["stuck"] > 2.0 and gap.length() > 18.0:
		st["stuck"] = 0.0
		var q := p + gap
		q.y = Game.jutsu_floor_at(Vector3(q.x, Game.player.global_position.y + 1.0, q.z)).y
		FX.smoke_puff(p + Vector3.UP, 0.6, 8)
		e.global_position = q
		FX.smoke_puff(q + Vector3.UP, 0.6, 8)
		st["p"] = q
		return Vector3.ZERO
	if st["turn"] > 0.0:
		return v.rotated(Vector3.UP, deg_to_rad(75.0) * float(st["side"]))
	return v


## Out of the ninja run pose (arrived, or a fight began)
static func stop(e) -> void:
	if bool(e.get_meta("fr_fast", false)):
		e.set_meta("fr_fast", false)
		e.model.overlay.set_pose("ninja_run", 0.0)
