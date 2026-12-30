extends RefCounted
## Hand-picked landing spots for map travel, for landmarks whose centre is no place to stand.
## id -> [landing, what to look at], both in metres east / north of the landmark centre.
## Valley of the End: the centre is the river, and the nearest dry ground lies behind the one-sided cliff face, i.e. inside the rock.

const SPOTS := {"valley_end": [Vector2(205.0, 330.0), Vector2(0.0, 480.0)]}


## Lands the player and turns the camera. False = no special spot for this place.
static func land(player: Node3D, mx: float, my: float) -> bool:
	for l in Game.world_info.get("landmarks", []):
		if not SPOTS.has(l["id"]) or Vector2(mx, my).distance_to(Vector2(l["x"], l["y"])) > 1.0:
			continue
		var c := Vector2(l["x"], l["y"])
		var s: Array = SPOTS[l["id"]]
		var q: Vector3 = Missions.open_ground(Game.from_map(c + s[0]), 25.0)
		q.y = Game.ground_height(q.x, q.z)
		player.respawn(q + Vector3.UP * 0.5)
		var d: Vector3 = Game.from_map(c + s[1]) - q
		player.yaw = rad_to_deg(atan2(-d.x, -d.z))
		player.facing = atan2(-d.x, -d.z)
		return true
	return false
