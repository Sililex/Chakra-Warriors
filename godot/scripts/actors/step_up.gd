extends RefCounted
## Walking onto low ledges: kerbs, terraces, plinths, rubble. Without this only a rounded capsule bottom (about 14 cm) got over an edge
## and wall running starts at about 2.2 m, so everything in between stopped the character dead.
## Up to LOW: any ledge. Up to HIGH: only if there is real floor behind the edge (a terrace, not a fence or a counter).

const LOW := 0.6
const HIGH := 1.0
const DEEP := 0.7        # floor needed behind a high edge (m)
const MIN_UP := 0.05
const FLOOR_Y := 0.64    # cos(50 deg), same as floor_max_angle


## Call right after move_and_slide. want = horizontal velocity before the slide. Returns the height climbed (0 = nothing done).
static func climb(b: CharacterBody3D, want: Vector3, dt: float, min_up := MIN_UP) -> float:
	want.y = 0.0
	if want.length() < 0.5 or not b.is_on_wall():
		return 0.0
	var dir := want.normalized()
	var hit := false
	for i in b.get_slide_collision_count():
		var c := b.get_slide_collision(i)
		var n := c.get_normal()
		if n.y < FLOOR_Y and n.y > -0.2 and n.dot(dir) < -0.3 and not c.get_collider() is CharacterBody3D:
			hit = true
			break
	if not hit:
		return 0.0
	var p := b.global_position
	var r: float = b.radius
	var top := _floor(b, p + dir * (r + 0.12), p.y)
	if is_nan(top):
		return 0.0
	var up := top - p.y
	if up < min_up or up > HIGH:
		return 0.0
	if up > LOW:
		var back := _floor(b, p + dir * (r + DEEP), p.y)
		if is_nan(back) or absf(back - top) > 0.2:
			return 0.0
	# room for the body: straight up, then onto the ledge
	var xf := b.global_transform
	var lift := Vector3.UP * (up + 0.03)
	if b.test_move(xf, lift):
		return 0.0
	xf.origin += lift
	var fwd := dir * maxf(want.length() * dt, 0.16)
	if b.test_move(xf, fwd):
		fwd = dir * 0.16
		if b.test_move(xf, fwd):
			return 0.0
	b.global_position = xf.origin + fwd
	b.velocity = Vector3(want.x, 0.0, want.z)
	b.apply_floor_snap()
	return up


static func _floor(b: CharacterBody3D, at: Vector3, y: float) -> float:
	var q := PhysicsRayQueryParameters3D.create(Vector3(at.x, y + HIGH + 0.1, at.z), Vector3(at.x, y + 0.02, at.z), b.collision_mask, [b.get_rid()])
	var h := b.get_world_3d().direct_space_state.intersect_ray(q)
	if h.is_empty() or h["normal"].y < FLOOR_Y or h["collider"] is CharacterBody3D:
		return NAN
	return h["position"].y
