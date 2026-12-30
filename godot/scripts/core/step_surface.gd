extends RefCounted
## What is underfoot when it is not the painted ground: rubble, roof tiles, stone, wood, ice.
## Footsteps used to look only at the terrain and the height above it, so a crate, a wall or a collapsed house sounded like the
## grass below it. Broad categories from the collision shape that is really stood on:
##   collapsed building -> rubble        house roof -> tile (stone in Suna / Iwa)        tree, branch, root, log -> wood
##   terrace, paving, plinth, fountain -> stone        crate, bench, stall, deck -> wood        rock -> stone
## A body or shape can say it itself: set_meta("step", "ice").

const STONE_LAND := [5, 9, 13, 14]   # biomes whose buildings are clay / rock


## Sound name for what p stands on, "" = the ground itself (caller decides)
static func under(p: Vector3) -> String:
	var w = Game.world
	if w == null or not is_instance_valid(w) or not w.is_inside_tree():
		return ""
	var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.35, p + Vector3.DOWN * 0.45, 1)
	q.collide_with_areas = false
	var h: Dictionary = w.get_world_3d().direct_space_state.intersect_ray(q)
	if h.is_empty() or not h["collider"] is StaticBody3D:
		return ""
	var body: StaticBody3D = h["collider"]
	var cs = body.shape_owner_get_owner(body.shape_find_owner(int(h["shape"])))
	var kind := ""
	if cs is Node and (cs as Node).has_meta("step"):
		kind = String((cs as Node).get_meta("step"))
	elif body.has_meta("step"):
		kind = String(body.get_meta("step"))
	elif WorldDamage._body != null and body == WorldDamage._body:
		kind = "rubble"
	elif body.get_child_count() > 0 and body.get_child(0).has_meta("cyl"):
		kind = "wood"   # forest tree (trunk, branches, roots)
	else:
		var y: float = h["position"].y
		if y < Game.terrain_height(p.x, p.z) + 0.03:
			return ""
		kind = _guess(cs, h["normal"], y - Game.terrain_height(p.x, p.z), Game.biome_at(p.x, p.z))
	return "" if kind == "" else "step_" + kind


static func _guess(cs, n: Vector3, high: float, biome: int) -> String:
	if not cs is CollisionShape3D:
		return ""
	var sh: Shape3D = cs.shape
	var wood_land := "stone" if biome in STONE_LAND else "wood"
	if cs.has_meta("cyl") or cs.has_meta("limb") or sh is CapsuleShape3D:
		return "wood"      # trunk, branch, root
	if cs.has_meta("wd_h"):
		return ("stone" if biome in STONE_LAND else "tile") if high > 2.0 else wood_land   # roof / porch
	if sh is BoxShape3D:
		var s: Vector3 = sh.size
		var area := s.x * s.z
		if n.y < 0.97 and high > 2.0:
			return "stone" if biome in STONE_LAND else "tile"
		if area >= 150.0 or area >= 30.0 and (high < 2.0 or s.y > 6.0):
			return "stone"   # paving, terrace, flat roof of a big building
		if maxf(s.x, s.z) >= 6.0 and minf(s.x, s.z) >= 0.4 and high < 5.0 and s.y > 0.8:
			return "stone"   # garden / compound wall
		return wood_land       # crate, bench, stall, deck, beam
	if sh is CylinderShape3D:
		return "stone" if sh.radius > 0.6 else wood_land
	if sh is ConcavePolygonShape3D:
		return "stone"       # rock
	if sh is ConvexPolygonShape3D:
		return "tile" if n.y < 0.97 and high > 2.5 and not biome in STONE_LAND else "stone"
	return ""


## Categories without recordings of their own are layered from existing steps. Returns true if it played the step.
static func play(n: String, p: Vector3, pitch: float, vol: float) -> bool:
	match n:
		"step_rubble":   # stone crunch, with loose tiles and broken boards shifting now and then
			Sfx.play("step_stone", p, pitch * 0.9, vol)
			if randf() < 0.7:
				Sfx.play("step_tile" if randf() < 0.6 else "step_wood", p, pitch * randf_range(0.75, 0.95), vol * 0.6)
			return true
		"step_ice":
			Sfx.play("step_tile", p, pitch * 1.35, vol * 0.7)
			Sfx.play("step_snow", p, pitch * 1.2, vol * 0.45)
			return true
	return false
