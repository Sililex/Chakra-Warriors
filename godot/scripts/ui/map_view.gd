extends Control
## Full-screen map (personal fork): one continuous map from the whole world down to single houses. Replaces the separate
## region / world pictures (Menus.region_map / world_map call open() and fall back to the old screens if it returns false).
## The ground is drawn by shaders/map_view.gdshader from the real terrain heights, roads / houses / ponds from the game's own
## data, icons from data/map_icons (CC BY 3.0, see LICENSE.txt there). Positions here are world metres: Vector2(x, z), north is up.

const MPP_MIN := 0.2             # closest zoom, metres per pixel
const DRAG_START := 6.0          # px before a press becomes a drag
const PAN_SPEED := 950.0         # px / s for keys and stick
const INK := Color(0.045, 0.04, 0.037)

## filter list = legend: [id, name, icon, colour, zoom limit in m/px (hidden when further out)]
const CATS := [
	["village", "Köyler", "village", Color(0.93, 0.81, 0.58), 1e9],
	["country", "Ülke adları", "compass", Color(0.9, 0.86, 0.76), 1e9],
	["landmark", "Önemli yerler", "peaks", Color(0.98, 0.72, 0.35), 1e9],
	["service", "Köy hizmetleri", "pagoda", Color(0.95, 0.75, 0.25), 3.4],
	["shop", "Dükkânlar", "shop", Color(0.45, 0.8, 0.95), 2.2],
	["clan", "Klan mahalleleri", "swords-emblem", Color(0.76, 0.6, 0.98), 2.8],
	["road", "Yol üstü yerler", "shinto-shrine", Color(0.72, 0.84, 0.62), 15.0],
	["people", "Kişiler ve düşmanlar", "person", Color(1.0, 0.5, 0.42), 1e9],
]
const VILLAGE_ICON := {"konoha": "falling-leaf", "suna": "sands-of-time", "kiri": "waves", "kumo": "lightning-storm", "iwa": "stone-pile",
	"ame": "raining", "kusa": "high-grass", "taki": "waterfall", "oto": "musical-notes", "yu": "water-splash", "shimo": "snowflake-1",
	"tani": "peaks", "nami": "big-wave", "uzushio": "swirl-ring", "tetsu": "samurai-helmet"}
const VILLAGE_COL := {"konoha": Color(0.72, 0.2, 0.14), "suna": Color(0.72, 0.52, 0.24), "kiri": Color(0.2, 0.44, 0.68), "kumo": Color(0.58, 0.5, 0.16),
	"iwa": Color(0.52, 0.34, 0.22), "ame": Color(0.3, 0.36, 0.5), "kusa": Color(0.36, 0.52, 0.2), "taki": Color(0.16, 0.5, 0.46), "oto": Color(0.42, 0.3, 0.56),
	"yu": Color(0.7, 0.4, 0.36), "shimo": Color(0.4, 0.58, 0.7), "tani": Color(0.46, 0.42, 0.34), "nami": Color(0.18, 0.46, 0.6), "uzushio": Color(0.7, 0.32, 0.2),
	"tetsu": Color(0.4, 0.43, 0.48)}
const LAND_ICON := {"valley_end": "waterfall", "forest_death": "forest", "nara_forest": "pine-tree", "sage_falls": "waterfall", "naruto_bridge": "stone-bridge",
	"hideout": "hood", "storm_canyon": "lightning-storm", "bandit_camp": "camping-tent", "border_post": "watchtower", "hozuki": "castle",
	"arena_wind": "crossed-swords", "arena_earth": "crossed-swords", "arena_lightning": "crossed-swords", "arena_water": "crossed-swords", "arena_north": "crossed-swords"}
## Interact.LANDMARKS key -> icon
const PLACE_ICON := {"weapon_shop": "crossed-swords", "shop_weapons": "crossed-swords", "pharmacy": "medicines", "shop_items": "medicines", "tailor": "kimono",
	"scrolls": "scroll-unfurled", "shop_scrolls": "scroll-unfurled", "bbq": "barbecue", "ramen": "noodles", "teahouse": "teapot", "inn": "night-sleep",
	"inn_sleep": "night-sleep", "hospital": "hospital-cross", "graveyard": "tombstone", "hokage": "pagoda", "kage": "pagoda", "mission_board": "scroll-quill",
	"bounty_board": "wanted-reward", "academy": "graduate-cap", "training": "archery-target", "trainer": "archery-target", "home_player": "family-house",
	"contract_keeper": "fox-head", "contract_hall": "fox-head", "chunin_exam": "laurels-trophy", "shrine": "shinto-shrine", "invest_site": "coins",
	"rogue_hideout": "mountain-cave", "gamble": "rolling-dices", "anbu": "ninja-mask", "aka_gate": "wax-seal", "aka_tag": "padlock"}
const SHOPS := ["weapon_shop", "shop_weapons", "pharmacy", "shop_items", "tailor", "scrolls", "shop_scrolls", "bbq", "ramen", "teahouse", "inn", "inn_sleep", "gamble"]
## world_info pois "t" -> [icon, kind]. Bandit camps are left out on purpose: the old maps did not give them away either.
const POI := {"inn": ["night-sleep", "Han"], "hamlet": ["village", "Yerleşim"], "checkpoint": ["barracks", "Sınır Karakolu"], "ruin": ["ancient-ruins", "Harabe"],
	"shrine": ["shinto-shrine", "Tapınak"], "onsen": ["hot-meal", "Kaplıca"], "monument": ["obelisk", "Anıt"], "tower": ["watchtower", "Gözetleme Kulesi"],
	"dock": ["harbor-dock", "İskele"]}
const MONUMENT := {"Dev Ağaç": "pine-tree", "Taş Muhafız": "samurai-helmet", "Kızıl Pagoda": "pagoda", "Büyük Torii": "shinto-shrine"}
const LISTS := ["Yerler", "Hızlı seyahat", "Klan mahalleleri", "Jinchūriki"]

static var _tex := {}            # icon name -> texture
static var _off := {}            # hidden categories (kept while the game runs)
static var _geo := {}            # houses / lanes / ponds as meshes, rebuilt when a village has been added
static var _list_i := 0

var main: Node
var UI
var L                             # Lang
# camera
var center := Vector2.ZERO
var mpp := 1.2
var _mpp_to := 1.2
var _anchor := Vector2.ZERO       # screen point that stays put while zooming
var _anchor_w := Vector2.ZERO
var _zooming := false
var _vel := Vector2.ZERO          # px / s, inertia after a drag
var _key_vel := Vector2.ZERO
var _fly := {}
var _press := false
var _drag := false
var _press_at := Vector2.ZERO
var _last_ms := 0
var _drag_ms := 0
var _pad := false                 # gamepad in use: show the centre crosshair
# content
var markers: Array = []
var _me := {}
var _tgt := {}                    # tracked target
var _pin := {}                    # the player's own marker
var _roads: Array = []            # [PackedVector2Array world, Rect2, kind]
var _lay_q := -1.0
var _hover := {}
var _sel := {}
var _mouse := Vector2(-1, -1)
var _dirty := true
var _boxes := {}                  # label layout: cell -> [Rect2]
# nodes
var _ground: ColorRect
var _mat: ShaderMaterial
var _vec: Control
var _marks: Control
var _tip: Control
var _card: PanelContainer
var _title: Label
var _where: Label
var _toast: Label
var _list_box: VBoxContainer
var _search: LineEdit
var _track_l: Label
var _font: Font
var _bold: Font
var _wide: FontVariation
var _box_cache := {}


## Opens the map. world: start with the whole world (and the tracked target) instead of the player's surroundings.
static func open(m: Node, world := false) -> bool:
	if Game.world_info.is_empty() or Game.height_tex == null:
		return false
	var v = load("res://scripts/ui/map_view.gd").new()
	v.main = m
	Menus.clear()
	Hud.dialog_layer.add_child(v)
	v._setup(world)
	return true


# ------------------------------------------------------------------ setup
func _setup(world: bool) -> void:
	UI = LazyFx.g("UI")
	L = LazyFx.g("Lang")
	name = "MapView"
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	clip_contents = true
	_font = UI.font()
	_bold = UI.font(true)
	_wide = FontVariation.new()
	_wide.base_font = UI.title_font()
	_wide.spacing_glyph = 7
	_load_icons()
	_ground = ColorRect.new()
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://shaders/map_view.gdshader")
	Game.setup_height_material(_mat)
	_mat.set_shader_parameter("albedo_map", Game.albedo_tex)
	_ground.material = _mat
	_vec = _layer(_ground)
	_vec = _layer(Control.new())
	_vec.draw.connect(_draw_vectors)
	_marks = _layer(Control.new())
	_marks.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_marks.draw.connect(_draw_marks)
	_collect()
	_build_ui()
	_tip = _layer(Control.new())
	_tip.draw.connect(_draw_tip)
	var fit: float = _mpp_max()
	if world or Game.player == null:
		mpp = fit
		center = _world_rect().get_center()
		if world and not _tgt.is_empty():
			_select(_tgt, false)
	else:
		mpp = clampf(1500.0 / size.y, MPP_MIN, fit)
		center = _me["w"]
	_mpp_to = mpp
	_clamp_center()
	_last_ms = Time.get_ticks_msec()
	for m in markers:   # first frame: everything already faded in
		m["ia"] = -1.0
	_big_names(false)   # a place / room name caught by the pause would stay on top of the map
	var vp := get_viewport()
	tree_exiting.connect(func():
		_big_names(true)
		vp.disable_3d = false)
	modulate.a = 0.0
	var tw := create_tween()
	tw.tween_property(self, "modulate:a", 1.0, 0.15)
	tw.tween_callback(func(): vp.disable_3d = true)   # the world behind the map is covered: drawing it only costs frames
	_place_layers()


static func _big_names(on: bool) -> void:
	for l in [Hud.banner_box, Hud.region_lbl, Interiors.inst.title_lbl if is_instance_valid(Interiors.inst) else null]:
		if is_instance_valid(l):
			l.visible = on


func _layer(c: Control) -> Control:
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(c)
	return c


static func _load_icons() -> void:
	if not _tex.is_empty():
		return
	var d = JSON.parse_string(FileAccess.get_file_as_string("res://data/map_icons/icons.json"))
	if not d is Dictionary:
		return
	for k in d:
		if not d[k] is Dictionary:
			continue
		var im := Image.new()
		if im.load_svg_from_string("<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 512 512\" width=\"512\" height=\"512\"><path fill=\"#fff\" d=\"%s\"/></svg>" % d[k]["d"], 0.1875) != OK:
			continue
		im.generate_mipmaps()
		_tex[k] = ImageTexture.create_from_image(im)


func _icon(k: String) -> Texture2D:
	return _tex.get(k, _tex.get("compass"))


static func _flat(p: Vector3) -> Vector2:
	return Vector2(p.x, p.z)


func _world_rect() -> Rect2:
	var r: Vector4 = Game.world_rect()
	return Rect2(r.x, r.y, r.z, r.w)


func _mpp_max() -> float:
	var r := _world_rect()
	return maxf(r.size.x / size.x, r.size.y / size.y) * 1.08


# ------------------------------------------------------------------ what is on the map
func _mk(cat: String, w: Vector2, nm: String, icon: String, col: Color, r: float, prio: float, kind: String, extra := {}) -> Dictionary:
	var m := {"cat": cat, "w": w, "name": nm, "icon": icon, "col": col, "r": r, "prio": prio, "kind": kind, "ia": 0.0, "la": 0.0, "on": false, "lab": false, "slot": 0, "n": []}
	m.merge(extra, true)
	return m


func _collect() -> void:
	markers.clear()
	var pr: Dictionary = Game.profile
	var pl = Game.player
	_me = {} if pl == null else _mk("me", _flat(pl.global_position), L.t("Sen"), "person", Color(0.35, 0.68, 1.0), 14.0, 1000.0, "")
	# villages
	for v in Game.world_info["villages"]:
		var vid := String(v["id"])
		var vis: bool = vid in pr.get("visited", [])
		var why := ""
		if not vis:
			why = "Hızlı seyahat için önce buraya kendin gitmelisin."
		elif Orgs.is_rogue() and vid in Orgs.ROGUE_BANNED and not Orgs.welcome(vid):
			why = "Kaçak ninjasın: bu köye ışınlanamazsın."
		var big: bool = v.get("kage", null) != null
		markers.append(_mk("village", Vector2(v["x"], -float(v["y"])), L.t(LazyFx.g("VillageFall").place_name(vid, String(v["name"]))), VILLAGE_ICON.get(vid, "pagoda"),
			VILLAGE_COL.get(vid, Color(0.4, 0.36, 0.3)), 23.0 if big else 18.0, 900.0 if big else 850.0, "Gizli köy" if big or String(v["name"]).ends_with("gakure") else "Yerleşim",
			{"visited": vis, "why": why, "travel": (func(): main.fast_travel(vid)) if why == "" else Callable()}))
	# countries: names only
	for c in Game.world_info.get("countries", []):
		var cx := float(c["x"]); var cy := float(c["y"]); var cn := String(c["name"])
		markers.append(_mk("country", Vector2(cx, -cy), L.t(cn), "compass", Color(1, 0.97, 0.9), 0.0, 400.0 + float(c["r"]) * 0.005, "Ülke",
			{"travel": func(): main.travel_to_map(cx, cy, cn), "size": 27 if float(c["r"]) > 8000.0 else 20}))
	for l in Game.world_info.get("landmarks", []):
		var lx := float(l["x"]); var ly := float(l["y"]); var ln := String(l["name"])
		markers.append(_mk("landmark", Vector2(lx, -ly), L.t(ln), LAND_ICON.get(String(l["id"]), "compass"), Color(0.98, 0.72, 0.35), 15.0, 600.0, "Önemli yer",
			{"travel": func(): main.travel_to_map(lx, ly, ln)}))
	# Akatsuki cave: only a member or someone in the trial knows it
	if WorldAkatsuki.exists() and (WorldAkatsuki.player_in() or String((WorldAkatsuki.D()["me"] as Dictionary).get("test", "")) != ""):
		markers.append(_mk("landmark", _flat(WorldAkatsuki.cave_pos()), L.t("Akatsuki Mağarası"), "mountain-cave", Color(0.9, 0.22, 0.2), 15.0, 650.0, "Gizli yer",
			{"travel": func():
				main.resume()
				Game.player.respawn(Missions.open_ground(AkatsukiCave.gate_pos(), 8.0))}))
	# own organisation / rogue hideout
	if LazyFx.g("PlayerOrg").exists() or Orgs.is_rogue():
		var hp: Vector3 = Orgs.hideout_pos()
		markers.append(_mk("landmark", _flat(hp), L.t("Örgütün sığınağı" if LazyFx.g("PlayerOrg").exists() else "Sığınak"), "hood", Color(0.95, 0.78, 0.42), 16.0, 700.0, "Gizli yer",
			{"y": hp.y, "travel": (func():
				main.resume()
				Game.player.respawn(Missions.open_ground(Orgs.hideout_spawn(), 6.0))) if Orgs.is_rogue() else Callable()}))
	# camps of the rogue friends you spared
	for fid in LazyFx.g("Friends").all():
		var ff: Dictionary = LazyFx.g("Friends").all()[fid]
		if String(ff.get("status", "")) == "kaçak" and ff.has("lair"):
			var fp: Vector3 = LazyFx.g("Friends").where(String(fid))
			var fw := _flat(fp) if fp != Vector3.INF else Vector2(float(ff["lair"][0]), -float(ff["lair"][1]))
			markers.append(_mk("people", fw, L.t("Kaçak kampı: %s") % String(ff["name"]), "campfire", Color(0.62, 0.86, 0.55), 15.0, 640.0, "Dost"))
	# services and shops of the villages built around the player
	var key_of := {}
	for k in Interact.LANDMARKS:
		key_of[Interact.LANDMARKS[k][0]] = k
	key_of["Köy Meclisi / Görevler"] = "kage"
	var at := pl.global_position as Vector3 if pl else Vector3.ZERO
	for lm in Interact.landmarks(at, 1e6):
		var key := String(key_of.get(lm["name"], ""))
		var shop: bool = key in SHOPS
		var imp: bool = lm.get("important", false)
		var p: Vector3 = lm["pos"]
		markers.append(_mk("shop" if shop else "service", _flat(p), L.t(String(lm["name"])), PLACE_ICON.get(key, "compass"), lm["col"], 14.0 if imp else 12.5,
			(560.0 if key in ["kage", "hokage", "home_player", "mission_board"] else 500.0) if imp else (300.0 if shop else 320.0), "Dükkân" if shop else "Köy hizmeti",
			{"y": p.y, "imp": imp, "src": String(lm["name"])}))
	# clan districts: the middle of the clan's real houses
	for v in Game.world_info["villages"]:
		var vid := String(v["id"])
		if (Builder.roof_points as Dictionary).get(vid.to_lower(), []).is_empty():
			continue
		for c in ClanWorld._clans_of(vid):
			if LazyFx.g("ClanFolk").is_fam(String(c)) or LazyFx.g("ClanFolk").clan_doors(vid, String(c)).is_empty():
				continue
			var dp: Vector3 = LazyFx.g("ClanScene").district(vid, String(c))
			markers.append(_mk("clan", _flat(dp), L.t("%s mahallesi") % L.t(ClanWorld.clan_name(String(c))), "swords-emblem", Color(0.76, 0.6, 0.98), 13.0, 420.0, "Klan mahallesi", {"y": dp.y}))
	# inns, shrines, ruins... along the roads
	for q in Game.pois:
		var t: Array = POI.get(String(q.get("t", "")), [])
		if t.is_empty():
			continue
		markers.append(_mk("road", Vector2(float(q["x"]), -float(q["y"])), L.t(String(q.get("name", t[1]))), MONUMENT.get(String(q.get("name", "")), t[0]), Color(0.8, 0.88, 0.7), 11.0,
			200.0 + (20.0 if String(q["t"]) in ["inn", "hamlet"] else 0.0), t[1]))
	# enemies you can sense (same rule as the small map)
	if pl:
		var sr: float = LazyFx.g("Stats").sense_radius(pr)
		for f in get_tree().get_nodes_in_group("fighters"):
			if Combat.hostile(pl, f) and f.get("team") != "dummy" and not f.is_dead() and f.global_position.distance_to(pl.global_position) <= sr:
				markers.append(_mk("people", _flat(f.global_position), L.t("Düşman"), "", Color(1, 0.27, 0.2), 5.0, 100.0, "Hissettiğin chakra", {"dot": true}))
	markers.sort_custom(func(a, b): return a["prio"] > b["prio"])
	for r in Game.roads:
		var pts := PackedVector2Array()
		for p in r["pts"]:
			pts.append(Vector2(p.x, -p.y))
		if pts.size() < 2:
			continue
		var bb := Rect2(pts[0], Vector2.ZERO)
		for p in pts:
			bb = bb.expand(p)
		_roads.append([pts, bb, String(r["kind"])])
	_refresh_target()
	_build_geo()


## Tracked target and the player's own marker, from the same place the arrow in the game world gets them
func _refresh_target() -> void:
	_tgt = {}
	_pin = {}
	var wp = Game.profile.get("waypoint")
	if wp is Array and wp.size() >= 4 and String(wp[3]) == "İşaret":
		_pin = _mk("pin", Vector2(float(wp[0]), float(wp[2])), L.t("İşaretin"), "position-marker", Color(0.96, 0.32, 0.26), 15.0, 1100.0, "Kendi işaretin", {"y": float(wp[1])})
	if Missions.has_marker:
		var tp: Vector3 = Missions.target_marker
		if _pin.is_empty() or _flat(tp).distance_to(_pin["w"]) > 1.0:
			_tgt = _mk("target", _flat(tp), L.t(Missions.target_name if Missions.target_name != "" else "Hedef"), "archery-target", UI.GOLD, 15.0, 1050.0, "Takip edilen hedef", {"y": tp.y})
	_dirty = true


## The mission system stands still while the menu is open: let it work out the new marker once
func _retrack() -> void:
	Missions._process(0.0)
	_refresh_target()
	_track_text()


## Houses, lanes and ponds of the built villages, once, as meshes in world metres (drawn scaled: sharp at every zoom)
func _build_geo() -> void:
	var lanes: Array = load("res://scripts/world/road_map.gd").lanes
	var stamp := "%d %d" % [lanes.size(), Game.water_list.size()]
	if _geo.get("stamp", "") == stamp:
		return
	var roofs := {}
	for vid in Builder.roof_points:
		for p in Builder.roof_points[vid]:
			roofs[Vector2i(floori(p.x / 6.0), floori(p.z / 6.0))] = vid
	var fl := [PackedVector3Array(), PackedColorArray()]
	var sh := [PackedVector3Array(), PackedColorArray()]
	var ho := [PackedVector3Array(), PackedColorArray()]
	for ln in lanes:
		var a: Vector2 = ln[0]
		var e: Vector2 = ln[1]
		var hw: float = ln[2]
		if a.distance_squared_to(e) < 0.01:
			continue
		if ln.size() > 3 and ln[3]:
			_quad(fl, a, e, hw * 0.8, Color(0.8, 0.69, 0.52, 0.42))
			continue
		var c := (a + e) * 0.5
		var ci := Vector2i(floori(c.x / 6.0), floori(c.y / 6.0))
		var vid := ""
		if hw > 2.0 and a.distance_to(e) > 3.0:
			for dx in [0, -1, 1]:
				for dy in [0, -1, 1]:
					if vid == "":
						vid = String(roofs.get(ci + Vector2i(dx, dy), ""))
		if vid == "":
			_quad(fl, a, e, hw, Color(0.84, 0.79, 0.69, 0.75))
			continue
		var d := (e - a).normalized()
		var s := Vector2(-d.y, d.x)
		var col: Color = {"suna": Color(0.86, 0.72, 0.5), "kiri": Color(0.5, 0.6, 0.68), "kumo": Color(0.8, 0.74, 0.62), "iwa": Color(0.66, 0.52, 0.42),
			"ame": Color(0.47, 0.52, 0.6)}.get(vid, Color(0.78, 0.42, 0.29))
		col = col.lerp(Color(0.86, 0.66, 0.44), fposmod(c.x * 0.37 + c.y * 0.21, 1.0) * 0.35)
		_quad(sh, a - d * 0.7, e + d * 0.7, hw + 0.7, Color(0.16, 0.11, 0.08, 0.85))
		_quad(ho, a - s * hw * 0.5, e - s * hw * 0.5, hw * 0.5, col.lightened(0.14))
		_quad(ho, a + s * hw * 0.5, e + s * hw * 0.5, hw * 0.5, col.darkened(0.14))
	var wa := [PackedVector3Array(), PackedColorArray()]
	var wc := Color(0.3, 0.56, 0.72)
	for w in Game.water_list:
		var c: Vector2 = w[1]
		var h: Vector2 = w[2]
		var yaw := -float(w[3])
		if w[5]:
			for i in 24:
				for q in [Vector2.ZERO, Vector2.from_angle(TAU * i / 24.0) * h, Vector2.from_angle(TAU * (i + 1) / 24.0) * h]:
					var p: Vector2 = c + (q as Vector2).rotated(yaw)
					wa[0].append(Vector3(p.x, p.y, 0)); wa[1].append(wc)
		else:
			var ax := Vector2(h.x, 0).rotated(yaw)
			_quad(wa, c - ax, c + ax, h.y, wc)
	_geo = {"stamp": stamp, "floor": _mesh(fl), "water": _mesh(wa), "edge": _mesh(sh), "house": _mesh(ho)}


static func _quad(o: Array, a: Vector2, e: Vector2, half: float, col: Color) -> void:
	var d := (e - a).normalized()
	var s := Vector2(-d.y, d.x) * half
	for q in [a - s, a + s, e + s, a - s, e + s, e - s]:
		o[0].append(Vector3(q.x, q.y, 0))
		o[1].append(col)


static func _mesh(o: Array) -> ArrayMesh:
	if o[0].is_empty():
		return null
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = o[0]
	arr[Mesh.ARRAY_COLOR] = o[1]
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m


# ------------------------------------------------------------------ camera
func w2s(w: Vector2) -> Vector2:
	return (w - center) / mpp + size * 0.5


func s2w(p: Vector2) -> Vector2:
	return center + (p - size * 0.5) * mpp


func _clamp_center() -> void:
	var r := _world_rect()
	center = center.clamp(r.position, r.end)


## Zoom by a factor (< 1 = closer) around a screen point
func zoom_at(p: Vector2, factor: float) -> void:
	_fly = {}
	_vel = Vector2.ZERO
	_anchor = p
	_anchor_w = s2w(p)
	_mpp_to = clampf(_mpp_to * factor, MPP_MIN, _mpp_max())
	_zooming = true


func fly_to(w: Vector2, to_mpp: float) -> void:
	_zooming = false
	_vel = Vector2.ZERO
	to_mpp = clampf(to_mpp, MPP_MIN, _mpp_max())
	var span := w.distance_to(center) / (size.x * maxf(mpp, to_mpp))
	_fly = {"t": 0.0, "a": center, "b": w, "za": log(mpp), "zb": log(to_mpp), "hop": clampf(log(maxf(span, 1.0)), 0.0, 3.0) * 0.8,
		"dur": clampf(0.45 + 0.15 * absf(log(to_mpp / mpp)) + 0.12 * span, 0.45, 1.1)}


func go_home() -> void:
	if not _me.is_empty():
		fly_to(_me["w"], minf(mpp, 1.6))


func go_world() -> void:
	fly_to(_world_rect().get_center(), _mpp_max())


func _typing() -> bool:
	return _search != null and _search.has_focus()


func _pan_input() -> Vector2:
	var v := Vector2.ZERO
	if not _typing():
		v = Input.get_vector("left", "right", "forward", "back")
		v.x += float(Input.is_physical_key_pressed(KEY_RIGHT)) - float(Input.is_physical_key_pressed(KEY_LEFT))
		v.y += float(Input.is_physical_key_pressed(KEY_DOWN)) - float(Input.is_physical_key_pressed(KEY_UP))
		v = v.limit_length(1.0) * (2.2 if Input.is_physical_key_pressed(KEY_SHIFT) else 1.0)
	var j := Vector2(Input.get_joy_axis(0, JOY_AXIS_LEFT_X), Input.get_joy_axis(0, JOY_AXIS_LEFT_Y))
	if j.length() > 0.2:
		_pad = true
		v += j * 1.3
	return v


func _process(_dt: float) -> void:
	var now := Time.get_ticks_msec()
	var dt := clampf((now - _last_ms) / 1000.0, 0.0, 0.1)   # real time: slow motion must not slow the map down
	_last_ms = now
	var c0 := center
	var z0 := mpp
	var kv := _pan_input()
	_key_vel = _key_vel.lerp(kv * PAN_SPEED, 1.0 - exp(-10.0 * dt))
	if kv != Vector2.ZERO:
		_fly = {}
	if _key_vel.length() > 2.0:
		center += _key_vel * mpp * dt
		_anchor_w += _key_vel * mpp * dt
	# keyboard / trigger zoom
	var z := Input.get_joy_axis(0, JOY_AXIS_TRIGGER_LEFT) - Input.get_joy_axis(0, JOY_AXIS_TRIGGER_RIGHT)
	if not _typing():
		z += float(Input.is_physical_key_pressed(KEY_Q)) - float(Input.is_physical_key_pressed(KEY_E))
	if absf(z) > 0.15:
		zoom_at(size * 0.5, exp(z * 1.9 * dt))
	if not _fly.is_empty():
		_fly["t"] = minf(1.0, float(_fly["t"]) + dt / float(_fly["dur"]))
		var t: float = _fly["t"]
		var e := t * t * (3.0 - 2.0 * t)
		mpp = clampf(exp(lerpf(_fly["za"], _fly["zb"], e) + sin(PI * t) * float(_fly["hop"])), MPP_MIN, _mpp_max())
		center = (_fly["a"] as Vector2).lerp(_fly["b"], e)
		_mpp_to = mpp
		if t >= 1.0:
			_fly = {}
	elif _zooming:
		mpp = exp(lerpf(log(mpp), log(_mpp_to), 1.0 - exp(-13.0 * dt)))
		if absf(mpp / _mpp_to - 1.0) < 0.001:
			mpp = _mpp_to
			_zooming = false
		center = _anchor_w - (_anchor - size * 0.5) * mpp
	if not _press and _vel.length() > 8.0:
		center -= _vel * mpp * dt
		_anchor_w -= _vel * mpp * dt
		_vel *= exp(-4.2 * dt)
	elif not _press:
		_vel = Vector2.ZERO
	_clamp_center()
	if center != c0 or mpp != z0:
		_dirty = true
		if _mouse.x >= 0.0 and not _drag:
			_hover = _pick(_mouse)
	_layout()
	if _fade(dt):
		_dirty = true
	if _dirty:
		_dirty = false
		_place_layers()


func _place_layers() -> void:
	_mat.set_shader_parameter("center", center)
	_mat.set_shader_parameter("mpp", mpp)
	_mat.set_shader_parameter("view_px", size)
	_vec.queue_redraw()
	_marks.queue_redraw()
	_tip.queue_redraw()


# ------------------------------------------------------------------ declutter: clusters and labels
func _limit(m: Dictionary) -> float:
	for c in CATS:
		if c[0] == m["cat"]:
			return c[4] * (1.5 if m.get("imp", false) else 1.0)
	return 1e9


## Which icons and names are shown. Worked out per zoom step in map space, so nothing flickers while panning.
func _layout() -> void:
	var q := pow(2.0, roundf(log(mpp) / log(2.0) * 6.0) / 6.0)
	if is_equal_approx(q, _lay_q):
		return
	_lay_q = q
	_boxes.clear()
	var icons := {}          # 64 px cell -> [marker]
	var shown: Array = []
	for m in markers:
		m["on"] = false
		m["lab"] = false
		m["n"] = []
		if _off.has(m["cat"]) or q > _limit(m):
			continue
		if m["cat"] == "country":
			if q > 7.0:
				shown.append(m)
			continue
		var p: Vector2 = (m["w"] as Vector2) / q
		var ce := Vector2i((p / 64.0).floor())
		var host = null
		for dx in [-1, 0, 1]:
			for dy in [-1, 0, 1]:
				for o in icons.get(ce + Vector2i(dx, dy), []):
					if host == null and ((o["w"] as Vector2) / q).distance_to(p) < (float(o["r"]) + float(m["r"])) * 0.85:
						host = o
		if host != null:
			if not m.has("dot"):
				host["n"].append(m)
			continue
		if not icons.has(ce):
			icons[ce] = []
		icons[ce].append(m)
		m["on"] = true
		shown.append(m)
		_put(Rect2(p - Vector2.ONE * float(m["r"]), Vector2.ONE * float(m["r"]) * 2.0))
	for m in shown:
		if m.has("dot"):
			continue
		var p: Vector2 = (m["w"] as Vector2) / q
		if m["cat"] == "country":
			var cs := _wide.get_string_size(L.upper(m["name"]), HORIZONTAL_ALIGNMENT_LEFT, -1, m["size"])
			for k in [0.0, 44.0, -44.0, 76.0, -76.0]:
				var cr := Rect2(p + Vector2(-cs.x * 0.5, k - cs.y * 0.5), cs)
				if _free(cr):
					_put(cr)
					m["on"] = true; m["lab"] = true; m["dy"] = k
					break
			continue
		if m["cat"] in ["service", "shop"] and q > (2.0 if m.get("imp", false) else 0.9) or m["cat"] == "road" and q > 7.0:
			continue
		var sz := _label_size(m)
		var order: Array = [m["slot"], 0, 1, 2, 3]
		for s in order:
			var lr := Rect2(p + _slot(m, s, sz), sz)
			if _free(lr):
				_put(lr)
				m["lab"] = true
				m["slot"] = s
				break


func _fsize(m: Dictionary) -> int:
	return 17 if m["cat"] == "village" else (15 if m["cat"] == "landmark" else 13)


func _label_size(m: Dictionary) -> Vector2:
	if not m.has("ls"):
		m["ls"] = _bold.get_string_size(m["name"], HORIZONTAL_ALIGNMENT_LEFT, -1, _fsize(m))
	return m["ls"]


## Label box (top left) relative to the icon: right, left, below, above
func _slot(m: Dictionary, s: int, sz: Vector2) -> Vector2:
	var r: float = float(m["r"]) + 6.0
	match s:
		0: return Vector2(r, -sz.y * 0.5)
		1: return Vector2(-r - sz.x, -sz.y * 0.5)
		2: return Vector2(-sz.x * 0.5, r - 2.0)
	return Vector2(-sz.x * 0.5, -r - sz.y + 2.0)


func _free(r: Rect2) -> bool:
	for cx in range(floori(r.position.x / 80.0), floori(r.end.x / 80.0) + 1):
		for cy in range(floori(r.position.y / 80.0), floori(r.end.y / 80.0) + 1):
			for o in _boxes.get(Vector2i(cx, cy), []):
				if (o as Rect2).intersects(r):
					return false
	return true


func _put(r: Rect2) -> void:
	for cx in range(floori(r.position.x / 80.0), floori(r.end.x / 80.0) + 1):
		for cy in range(floori(r.position.y / 80.0), floori(r.end.y / 80.0) + 1):
			var k := Vector2i(cx, cy)
			if not _boxes.has(k):
				_boxes[k] = []
			_boxes[k].append(r)


## Icons and names fade in and out. true = something still changes
func _fade(dt: float) -> bool:
	var ch := false
	for m in markers:
		for k in [["ia", "on"], ["la", "lab"]]:
			var to := 1.0 if m[k[1]] else 0.0
			var v: float = m[k[0]]
			if v < 0.0:
				m[k[0]] = to
				ch = true
			elif v != to:
				m[k[0]] = move_toward(v, to, dt * 6.0)
				ch = true
	return ch


# ------------------------------------------------------------------ drawing
func _view_world(margin := 60.0) -> Rect2:
	var h := (size * 0.5 + Vector2.ONE * margin) * mpp
	return Rect2(center - h, h * 2.0)


func _draw_vectors() -> void:
	var xf := Transform2D(0.0, Vector2.ONE / mpp, 0.0, size * 0.5 - center / mpp)
	var near := clampf((7.0 - mpp) / 3.0, 0.0, 1.0)
	var view := _view_world()
	if near > 0.0:
		for k in ["floor", "water"]:
			if _geo.get(k) != null:
				_vec.draw_mesh(_geo[k], null, xf, Color(1, 1, 1, near))
	var far := clampf((mpp - 20.0) / 12.0, 0.0, 1.0)
	if far > 0.0:   # rivers get thinner than a pixel far out
		for rv in Game.rivers:
			var pts := PackedVector2Array()
			for p in rv:
				pts.append(w2s(Vector2(p[0], -float(p[1]))))
			_vec.draw_polyline(pts, Color(0.33, 0.56, 0.7, far * 0.75), 2.2, true)
	for pass_i in 2:
		for r in _roads:
			var kind: String = r[2]
			if (kind != "road" and mpp > 9.0) or not view.intersects(r[1], true):
				continue
			var fade := 1.0 if kind == "road" else clampf((9.0 - mpp) / 3.0, 0.0, 1.0)
			var wd := maxf({"road": 10.0, "street": 9.0}.get(kind, 4.0) / mpp, 1.8 if kind == "road" else 1.0)
			var pts := PackedVector2Array()
			for p in r[0]:
				pts.append((p - center) / mpp + size * 0.5)
			if pass_i == 0:
				_vec.draw_polyline(pts, Color(0.2, 0.13, 0.08, 0.55 * fade), wd + 2.0, true)
			else:
				var col := Color(0.93, 0.8, 0.58, fade) if kind == "road" else Color(0.89, 0.81, 0.66, fade)
				_vec.draw_polyline(pts, col, wd, true)
				if wd > 6.0:
					for p in pts:
						_vec.draw_circle(p, wd * 0.5, col, true, -1.0, true)
	if near > 0.0:
		for k in ["edge", "house"]:
			if _geo.get(k) != null:
				_vec.draw_mesh(_geo[k], null, xf, Color(1, 1, 1, near))


func _box(col: Color, border: Color, bw: int, rad: int) -> StyleBoxFlat:
	var k := [col, border, bw, rad]
	if not _box_cache.has(k):
		var s := StyleBoxFlat.new()
		s.bg_color = col
		s.border_color = border
		s.set_border_width_all(bw)
		s.set_corner_radius_all(rad)
		_box_cache[k] = s
	return _box_cache[k]


func _draw_marks() -> void:
	var ci := _marks
	var view := _view_world(120.0)
	# search area of the tracked fugitive
	var tb: Dictionary = Missions._tracked_bounty()
	if not tb.is_empty() and not _tgt.is_empty():
		var bc := w2s(Vector2(tb["area"][0], -float(tb["area"][1])))
		var br := float(tb["known"]) / mpp
		ci.draw_circle(bc, br, Color(1, 0.4, 0.3, 0.12), true, -1.0, true)
		ci.draw_arc(bc, br, 0, TAU, 72, Color(1, 0.45, 0.35, 0.8), 2.0, true)
	var goal: Dictionary = _tgt if not _tgt.is_empty() else (_pin if String(Game.profile.get("track", "")) == "waypoint" else {})
	if not goal.is_empty() and not _me.is_empty():
		_dashes(ci, w2s(_me["w"]), w2s(goal["w"]))
	# names under icons
	for m in markers:
		if m["la"] > 0.01 and view.has_point(m["w"]):
			_draw_label(ci, m, w2s(m["w"]))
	for i in range(markers.size() - 1, -1, -1):   # important ones last = on top
		var m: Dictionary = markers[i]
		if m["ia"] > 0.01 and m["cat"] != "country" and view.has_point(m["w"]):
			_draw_icon(ci, m, w2s(m["w"]), m["ia"], 1.18 if m == _hover else 1.0)
	if not _sel.is_empty():
		var sp := w2s(_sel["w"])
		var sr := maxf(float(_sel["r"]), 10.0) + 7.0
		ci.draw_arc(sp, sr, 0, TAU, 48, Color(1, 1, 1, 0.95), 2.5, true)
		if _sel["cat"] == "point":
			ci.draw_circle(sp, 4.0, Color.WHITE, true, -1.0, true)
	for m in [_pin, _tgt]:
		if m.is_empty():
			continue
		var p := w2s(m["w"])
		if m == _pin:
			_pin_shape(ci, p)
		else:
			_glow_target(ci, p)
		_edge(ci, p, m["col"])
	if not _me.is_empty():
		_draw_me(ci, w2s(_me["w"]))
		_edge(ci, w2s(_me["w"]), _me["col"])
	if _pad:
		var c := size * 0.5
		for d in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
			ci.draw_line(c + d * 8.0, c + d * 20.0, Color(1, 1, 1, 0.9), 2.0, true)
	_draw_scale(ci)


func _draw_label(ci: Control, m: Dictionary, p: Vector2) -> void:
	var a: float = m["la"]
	if m["cat"] == "country":
		a *= clampf((mpp - 7.0) / 3.0, 0.0, 1.0)
		var s: String = L.upper(m["name"])
		var fs: int = m["size"]
		var cs := _wide.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs)
		var at := p + Vector2(-cs.x * 0.5, float(m.get("dy", 0.0)) - cs.y * 0.5 + _wide.get_ascent(fs))
		ci.draw_string_outline(_wide, at, s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 5, Color(0.1, 0.07, 0.04, 0.5 * a))
		ci.draw_string(_wide, at, s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(1, 0.96, 0.86, 0.9 * a))
		return
	var fz := _fsize(m)
	var pos := p + _slot(m, m["slot"], _label_size(m)) + Vector2(0, _bold.get_ascent(fz))
	var col := Color(1, 0.98, 0.93, a)
	if m["cat"] == "village" and not m["visited"]:
		col = Color(0.83, 0.8, 0.74, a)
	elif m["cat"] in ["landmark", "clan"]:
		col = (m["col"] as Color).lightened(0.45)
		col.a = a
	ci.draw_string_outline(_bold, pos, m["name"], HORIZONTAL_ALIGNMENT_LEFT, -1, fz, 6, Color(0.05, 0.035, 0.025, 0.82 * a))
	ci.draw_string(_bold, pos, m["name"], HORIZONTAL_ALIGNMENT_LEFT, -1, fz, col)


## Village: crest medallion. Service: square plate. Shop: disc. Landmark: diamond. Roadside: small dark disc.
func _draw_icon(ci: Control, m: Dictionary, p: Vector2, a: float, grow := 1.0) -> void:
	var r: float = float(m["r"]) * grow
	var col: Color = m["col"]
	var ink := Color(INK, 0.95 * a)
	if m.has("dot"):
		ci.draw_circle(p, r + 1.5, Color(0.15, 0, 0, a), true, -1.0, true)
		ci.draw_circle(p, r, Color(col, a), true, -1.0, true)
		return
	ci.draw_circle(p + Vector2(0, 2.5), r + 2.5, Color(0, 0, 0, 0.28 * a), true, -1.0, true)
	var gl := Color(1, 0.98, 0.94, a)
	var gs := r * 1.3
	match String(m["cat"]):
		"village":
			var vis: bool = m["visited"]
			ci.draw_circle(p, r + 2.0, ink, true, -1.0, true)
			ci.draw_circle(p, r, Color(UI.GOLD if vis else Color(0.5, 0.48, 0.45), a), true, -1.0, true)
			ci.draw_circle(p, r - 2.5, Color(col if vis else col.lerp(Color(0.3, 0.29, 0.28), 0.7), a), true, -1.0, true)
			if not vis:
				gl = Color(0.84, 0.82, 0.78, a)
		"landmark":
			var d := r * 1.28
			for k in [[d + 2.5, ink], [d, Color(col, a)], [d - 3.0, Color(col.darkened(0.72), a)]]:
				var e: float = k[0]
				ci.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -e), p + Vector2(e, 0), p + Vector2(0, e), p + Vector2(-e, 0)]), k[1])
			gs = r * 1.2
		"road":
			ci.draw_circle(p, r + 1.0, Color(col, 0.9 * a), true, -1.0, true)
			ci.draw_circle(p, r - 0.5, Color(0.13, 0.15, 0.11, a), true, -1.0, true)
			gl = Color(col.lightened(0.3), a)
		"shop":
			ci.draw_circle(p, r + 2.0, ink, true, -1.0, true)
			ci.draw_circle(p, r, Color(_plate(col), a), true, -1.0, true)
		_:
			ci.draw_style_box(_box(Color(_plate(col), a), ink, 2, 7), Rect2(p - Vector2.ONE * (r + 1.5), Vector2.ONE * (r * 2.0 + 3.0)))
	ci.draw_texture_rect(_icon(m["icon"]), Rect2(p - Vector2.ONE * gs * 0.5, Vector2.ONE * gs), false, gl)
	if m["cat"] != "village" and not (m["n"] as Array).is_empty():   # stands for several places
		var n := "+%d" % (m["n"] as Array).size()
		var ns := _bold.get_string_size(n, HORIZONTAL_ALIGNMENT_LEFT, -1, 11)
		var rc := Rect2(p + Vector2(r * 0.35, -r - 8.0), Vector2(ns.x + 8.0, 15.0))
		ci.draw_style_box(_box(Color(UI.ACCENT, a), ink, 1, 7), rc)
		ci.draw_string(_bold, rc.position + Vector2(4.0, 11.5), n, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Color(1, 1, 1, a))


## Plate colour from the place's own colour, dark enough for a white symbol
static func _plate(c: Color) -> Color:
	return Color.from_hsv(c.h, clampf(c.s * 1.15, 0.0, 0.85), minf(c.v, 0.58))


func _pin_shape(ci: Control, p: Vector2) -> void:
	var c: Color = _pin["col"]
	ci.draw_circle(p, 4.0, Color(0, 0, 0, 0.4), true, -1.0, true)
	ci.draw_texture_rect(_icon("position-marker"), Rect2(p + Vector2(-23, -45), Vector2(46, 46)), false, Color(0.1, 0.02, 0.02))
	ci.draw_texture_rect(_icon("position-marker"), Rect2(p + Vector2(-20, -41), Vector2(40, 40)), false, c)


func _glow_target(ci: Control, p: Vector2) -> void:
	var g: Color = UI.GOLD
	ci.draw_circle(p, 21.0, Color(g, 0.25), true, -1.0, true)
	ci.draw_circle(p, 14.0, INK, true, -1.0, true)
	ci.draw_arc(p, 14.0, 0, TAU, 40, Color(1.0, 0.84, 0.3), 3.0, true)
	ci.draw_circle(p, 5.5, Color(1.0, 0.84, 0.3), true, -1.0, true)


## Arrow = where the character faces, light cone = where the camera looks (same convention as the small map)
func _draw_me(ci: Control, p: Vector2) -> void:
	var pl = Game.player
	if pl == null:
		return
	var yaw := deg_to_rad(pl.yaw)
	var cone := PackedVector2Array([p])
	var cc := PackedColorArray([Color(0.5, 0.78, 1.0, 0.5)])
	for i in 13:
		cone.append(p + Vector2(0, -78).rotated(-yaw + lerpf(-0.55, 0.55, i / 12.0)))
		cc.append(Color(0.5, 0.78, 1.0, 0.0))
	ci.draw_polygon(cone, cc)
	ci.draw_circle(p, 19.0, Color(0.2, 0.55, 1.0, 0.28), true, -1.0, true)
	var f := -float(pl.facing)
	var tri := PackedVector2Array()
	for q in [Vector2(0, -16), Vector2(11, 12), Vector2(0, 6), Vector2(-11, 12)]:
		tri.append(p + (q as Vector2).rotated(f))
	ci.draw_colored_polygon(tri, Color(0.25, 0.62, 1.0))
	tri.append(tri[0])
	ci.draw_polyline(tri, Color.WHITE, 2.5, true)


func _dashes(ci: Control, a: Vector2, b: Vector2) -> void:
	var len := a.distance_to(b)
	if len < 30.0:
		return
	var d := (b - a) / len
	# only the part on the screen
	var t := 22.0
	var hw := size.length() * 0.5 + 40.0
	var mid := (size * 0.5 - a).dot(d)
	t = maxf(t, 22.0 + ceilf((mid - hw - 22.0) / 16.0) * 16.0)
	var end := minf(len - 18.0, mid + hw)
	while t < end:
		var e := minf(t + 9.0, end)
		ci.draw_line(a + d * t, a + d * e, Color(0.08, 0.05, 0.02, 0.6), 5.0, true)
		ci.draw_line(a + d * t, a + d * e, Color(1.0, 0.86, 0.4, 0.95), 2.6, true)
		t += 16.0


## Pointer at the border towards something outside the picture
func _edge(ci: Control, p: Vector2, col: Color) -> void:
	var r := Rect2(Vector2(270, 80), size - Vector2(270 + 372, 80 + 70))   # between the side panels
	if Rect2(Vector2.ZERO, size).has_point(p) or r.size.x < 100.0:
		return
	var c := r.get_center()
	var d := (p - c).normalized()
	var k := minf(r.size.x * 0.5 / maxf(absf(d.x), 0.001), r.size.y * 0.5 / maxf(absf(d.y), 0.001))
	var q := c + d * k
	var s := Vector2(-d.y, d.x)
	ci.draw_circle(q, 15.0, Color(INK, 0.85), true, -1.0, true)
	ci.draw_colored_polygon(PackedVector2Array([q + d * 11.0, q - d * 6.0 + s * 8.0, q - d * 6.0 - s * 8.0]), col)


func _draw_scale(ci: Control) -> void:
	var want := 170.0 * mpp
	var step := pow(10.0, floorf(log(want) / log(10.0)))
	for k in [5.0, 2.0]:
		if step * k <= want:
			step *= k
			break
	var o := Vector2(272.0, size.y - 26.0)
	var w := step / mpp
	for k in [[4.0, Color(0, 0, 0, 0.6)], [2.0, Color(1, 0.96, 0.88)]]:
		ci.draw_polyline(PackedVector2Array([o + Vector2(0, -7), o, o + Vector2(w, 0), o + Vector2(w, -7)]), k[1], k[0], true)
	var s := _dist_text(step)
	ci.draw_string_outline(_bold, o + Vector2(6, -6), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, 5, Color(0, 0, 0, 0.7))
	ci.draw_string(_bold, o + Vector2(6, -6), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(1, 0.96, 0.88))


static func _dist_text(d: float) -> String:
	return "%d m" % roundi(d) if d < 1000.0 else ("%.1f km" % (d / 1000.0) if d < 10000.0 and fmod(d, 1000.0) >= 50.0 else "%d km" % roundi(d / 1000.0))


func _my_dist(m: Dictionary) -> float:
	return -1.0 if _me.is_empty() else (m["w"] as Vector2).distance_to(_me["w"])


func _draw_tip() -> void:
	if _hover.is_empty() or _drag or _hover == _sel:
		return
	var lines: Array = [[_hover["name"], 16, Color(1, 0.97, 0.9)]]
	var sub: String = L.t(_hover["kind"])
	if _my_dist(_hover) >= 0.0 and _hover["cat"] != "me":
		sub += ("   ·   " if sub != "" else "") + _dist_text(_my_dist(_hover))
	lines.append([sub, 13, UI.MUTED])
	var kids: Array = _hover["n"] if _hover["cat"] != "village" else []
	for i in mini(kids.size(), 7):
		lines.append(["+ " + kids[i]["name"], 13, (kids[i]["col"] as Color).lightened(0.35)])
	if kids.size() > 7:
		lines.append([L.t("ve %d yer daha") % (kids.size() - 7), 13, UI.MUTED])
	if not kids.is_empty():
		lines.append([L.t("Tıkla: yakınlaştır"), 12, UI.GOLD])
	var w := 0.0
	var h := 12.0
	for l in lines:
		w = maxf(w, _bold.get_string_size(l[0], HORIZONTAL_ALIGNMENT_LEFT, -1, l[1]).x)
		h += float(l[1]) + 6.0
	var bx := Vector2(w + 26.0, h)
	var at := w2s(_hover["w"]) + Vector2(float(_hover["r"]) + 14.0, -h * 0.5)
	if at.x + bx.x > size.x - 372.0:
		at.x = w2s(_hover["w"]).x - float(_hover["r"]) - 14.0 - bx.x
	at = at.clamp(Vector2(8, 8), (size - bx - Vector2(8, 8)).max(Vector2(8, 8)))
	_tip.draw_style_box(_box(Color(INK, 0.94), Color(1, 0.95, 0.88, 0.18), 1, 5), Rect2(at, bx))
	_tip.draw_rect(Rect2(at + Vector2(0, 6), Vector2(3, h - 12.0)), (_hover["col"] as Color))
	var y := at.y + 6.0
	for l in lines:
		y += float(l[1]) + 1.0
		_tip.draw_string(_bold, Vector2(at.x + 14.0, y), l[0], HORIZONTAL_ALIGNMENT_LEFT, -1, l[1], l[2])
		y += 5.0


# ------------------------------------------------------------------ input
func _pick(p: Vector2) -> Dictionary:
	if not _pin.is_empty() and (w2s(_pin["w"]) - Vector2(0, 22)).distance_to(p) < 20.0:
		return _pin
	var best := {}
	var bd := 1e9
	for m in markers:
		if not m["on"]:
			continue
		var q := w2s(m["w"])
		var d := q.distance_to(p)
		var hit := d < float(m["r"]) + 5.0
		if m["cat"] == "country":
			var cs := _wide.get_string_size(L.upper(m["name"]), HORIZONTAL_ALIGNMENT_LEFT, -1, m["size"])
			hit = Rect2(q + Vector2(-cs.x * 0.5, float(m.get("dy", 0.0)) - cs.y * 0.5), cs).has_point(p)
			d += 1000.0
		elif not hit and m["lab"]:
			hit = Rect2(q + _slot(m, m["slot"], _label_size(m)), _label_size(m)).has_point(p)
		if hit and d < bd:
			bd = d
			best = m
	for m in [_tgt, _me]:   # a real place right under them wins: it has the travel / track buttons
		if not m.is_empty():
			var d := w2s(m["w"]).distance_to(p)
			if d < 17.0 and d < bd - 1.0:
				bd = d
				best = m
	return best


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		_pad = false
		if e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			var f: float = e.factor if e.factor > 0.0 else 1.0
			zoom_at(e.position, pow(0.8 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1.25, f))
		elif e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_MIDDLE]:
			if e.pressed:
				if _search:
					_search.release_focus()
				_press = true
				_drag = false
				_press_at = e.position
				_vel = Vector2.ZERO
				_fly = {}
				_drag_ms = Time.get_ticks_msec()
				if e.double_click and e.button_index == MOUSE_BUTTON_LEFT and _pick(e.position).is_empty():
					zoom_at(e.position, 0.45)
			elif _press:
				_press = false
				if _drag:
					_drag = false
					if Time.get_ticks_msec() - _drag_ms > 90:   # held still before letting go
						_vel = Vector2.ZERO
				elif e.button_index == MOUSE_BUTTON_LEFT:
					_click(e.position)
			mouse_default_cursor_shape = Control.CURSOR_ARROW
		elif e.button_index == MOUSE_BUTTON_RIGHT and e.pressed:
			var m := _pick(e.position)
			if not _pin.is_empty() and m == _pin:
				_remove_pin()
			else:
				_place_pin(s2w(e.position))
		accept_event()
	elif e is InputEventMouseMotion:
		_mouse = e.position
		if _press and not _drag and e.position.distance_to(_press_at) > DRAG_START:
			_drag = true
			_hover = {}
			mouse_default_cursor_shape = Control.CURSOR_DRAG
		if _drag:
			center -= e.relative * mpp
			_anchor_w -= e.relative * mpp
			_clamp_center()
			var now := Time.get_ticks_msec()
			var dt := maxf((now - _drag_ms) / 1000.0, 0.004)
			if dt > 0.004:
				_vel = _vel.lerp((e.relative / dt).limit_length(4500.0), 0.35)
				_drag_ms = now
			_dirty = true
		else:
			var h := _pick(e.position)
			if h != _hover:
				_hover = h
				_dirty = true
				mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND if not h.is_empty() else Control.CURSOR_ARROW
			_where_text(s2w(e.position))
		accept_event()
	elif e is InputEventMagnifyGesture:
		zoom_at(e.position, 1.0 / maxf(e.factor, 0.05))
		accept_event()
	elif e is InputEventPanGesture:
		center += e.delta * 24.0 * mpp
		_clamp_center()
		_dirty = true
		accept_event()


func _notification(what: int) -> void:
	if what == NOTIFICATION_MOUSE_EXIT and not _drag:
		_hover = {}
		_mouse = Vector2(-1, -1)
		_dirty = true
		if not _me.is_empty():
			_where_text(_me["w"])
	elif what == NOTIFICATION_RESIZED:
		_dirty = true


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo:
		match e.physical_keycode:
			KEY_SPACE: go_home()
			KEY_HOME: go_world()
			KEY_ENTER, KEY_KP_ENTER:
				if not _sel.is_empty():
					_track(_sel)
			KEY_EQUAL, KEY_KP_ADD: zoom_at(size * 0.5, 0.64)
			KEY_MINUS, KEY_KP_SUBTRACT: zoom_at(size * 0.5, 1.56)
			_: return
		get_viewport().set_input_as_handled()
	elif e is InputEventJoypadButton and e.pressed:
		_pad = true
		match e.button_index:
			JOY_BUTTON_A: _click(size * 0.5)
			JOY_BUTTON_B: main.resume()
			JOY_BUTTON_X:
				if _sel.is_empty():
					_place_pin(center)
				else:
					_track(_sel)
			JOY_BUTTON_Y: go_home()
			JOY_BUTTON_LEFT_SHOULDER: zoom_at(size * 0.5, 1.56)
			JOY_BUTTON_RIGHT_SHOULDER: zoom_at(size * 0.5, 0.64)
			_: return
		_dirty = true
		get_viewport().set_input_as_handled()


func _click(p: Vector2) -> void:
	var m := _pick(p)
	if m.is_empty():
		if not _sel.is_empty():
			_select({})
			return
		var w := s2w(p)
		if _world_rect().has_point(w):
			_select(_mk("point", w, L.t(Game.region_name(Vector3(w.x, 0, w.y))), "position-marker", Color(1, 1, 1), 4.0, 0.0, "Seçilen nokta"))
		return
	Sfx.play("click")
	if m["cat"] != "village" and not (m["n"] as Array).is_empty():   # open the group
		var bb := Rect2(m["w"], Vector2.ZERO)
		for k in m["n"]:
			bb = bb.expand(k["w"])
		var fit: float = maxf(bb.size.x / (size.x * 0.4), bb.size.y / (size.y * 0.5))
		fly_to(bb.get_center(), minf(maxf(fit, 0.35), mpp * 0.6))
		if mpp <= 0.36:
			_select(m)
		return
	_select(m)


# ------------------------------------------------------------------ actions
func _wp_is(m: Dictionary) -> bool:
	var wp = Game.profile.get("waypoint")
	return wp is Array and wp.size() >= 4 and String(Game.profile.get("track", "")) == "waypoint" and Vector2(float(wp[0]), float(wp[2])).distance_to(m["w"]) < 1.0


func _set_waypoint(w: Vector2, nm: String, y := NAN) -> void:
	Game.profile["waypoint"] = [w.x, Game.ground_height(w.x, w.y) if is_nan(y) else y, w.y, nm]
	Game.profile["track"] = "waypoint"
	_retrack()


func _track(m: Dictionary) -> void:
	if m["cat"] in ["target", "me"]:
		return
	if _wp_is(m):
		_untrack()
		return
	if m["cat"] == "point":
		_place_pin(m["w"])
		return
	if m["cat"] == "pin":
		Game.profile["track"] = "waypoint"
		_retrack()
	else:
		_set_waypoint(m["w"], m["name"], m.get("y", NAN))
	_say(L.t("Yol gösteriliyor: %s") % m["name"])
	_show_card()


func _untrack() -> void:
	Game.profile.erase("waypoint")
	if String(Game.profile.get("track", "")) == "waypoint":
		Game.profile["track"] = ""
	_retrack()
	_show_card()


func _place_pin(w: Vector2) -> void:
	if not _world_rect().has_point(w):
		return
	_set_waypoint(w, "İşaret")
	Sfx.play("click")
	_say(L.t("İşaret kondu (%d m) — sağ tık: kaldır") % int(maxf(0.0, _my_dist(_pin))) if not _pin.is_empty() else "")
	_select(_pin)


func _remove_pin() -> void:
	_untrack()
	_select({})
	_say(L.t("İşaret kaldırıldı"))


func _select(m: Dictionary, sound := true) -> void:
	_sel = m
	if sound and not m.is_empty():
		Sfx.play("click")
	_show_card()
	_dirty = true


func _say(t: String) -> void:
	_toast.text = t
	_toast.modulate.a = 1.0
	if _toast.has_meta("tw") and (_toast.get_meta("tw") as Tween).is_valid():
		(_toast.get_meta("tw") as Tween).kill()
	var tw := create_tween()
	tw.tween_interval(2.4)
	tw.tween_property(_toast, "modulate:a", 0.0, 0.5)
	_toast.set_meta("tw", tw)


# ------------------------------------------------------------------ panels
func _panel_box(margin := 14) -> StyleBoxFlat:
	var s: StyleBoxFlat = UI._box(Color(INK, 0.9), Color(1, 0.95, 0.88, 0.12), 1, 4, margin)
	s.shadow_color = Color(0, 0, 0, 0.35)
	s.shadow_size = 10
	return s


func _side(left: bool, w: float, bottom: float) -> VBoxContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", _panel_box())
	p.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(p)
	p.anchor_left = 0.0 if left else 1.0
	p.anchor_right = p.anchor_left
	p.offset_left = 20.0 if left else -20.0 - w
	p.offset_right = p.offset_left + w
	p.offset_top = 92.0
	p.anchor_bottom = 1.0 if bottom > 0.0 else 0.0
	p.offset_bottom = -bottom if bottom > 0.0 else 92.0
	var v: VBoxContainer = UI.vbox(6)
	p.add_child(v)
	return v


func _build_ui() -> void:
	# title
	_title = UI.label("", 28, UI.TEXT, HORIZONTAL_ALIGNMENT_LEFT, true)
	_title.position = Vector2(24, 18)
	add_child(_title)
	_where = UI.label("", 14, UI.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true)
	_where.position = Vector2(26, 56)
	add_child(_where)
	for l in [_title, _where]:
		l.add_theme_constant_override("outline_size", 7)
		l.add_theme_color_override("font_outline_color", Color(0.04, 0.03, 0.02, 0.75))
	_title.text = "HARİTA"
	_where_text(_me["w"] if not _me.is_empty() else Vector2.ZERO)
	# legend = filters
	var fv := _side(true, 226.0, 0.0)
	fv.add_child(UI.header("GÖSTER", 16))
	for c in CATS:
		var b := _row(c[1], c[2], c[3], "")
		var id: String = c[0]
		var paint := func():
			b.modulate.a = 0.38 if _off.has(id) else 1.0
		paint.call()
		b.pressed.connect(func():
			if _off.has(id):
				_off.erase(id)
			else:
				_off[id] = true
			paint.call()
			_lay_q = -1.0
			_dirty = true)
		fv.add_child(b)
	fv.add_child(UI.label("Tıkla: göster / gizle", 12, UI.MUTED))
	# tracked target
	var tv := _side(false, 340.0, 92.0)
	tv.add_child(UI.label("TAKİP", 12, UI.GOLD, HORIZONTAL_ALIGNMENT_LEFT, true))
	var tr: HBoxContainer = UI.hbox(6)
	tv.add_child(tr)
	tr.add_child(_small("◀", func(): _cycle_track(-1)))
	_track_l = UI.label("", 13, UI.CREAM, HORIZONTAL_ALIGNMENT_CENTER, true)
	_track_l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_track_l.clip_text = true
	_track_l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_track_l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	tr.add_child(_track_l)
	tr.add_child(_small("▶", func(): _cycle_track(1)))
	_track_text()
	# place lists
	var lr: HBoxContainer = UI.hbox(6)
	tv.add_child(lr)
	var ll: Label = UI.label(LISTS[_list_i], 17, UI.CREAM, HORIZONTAL_ALIGNMENT_CENTER, true)
	ll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ll.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var turn := func(d: int):
		_list_i = posmod(_list_i + d, LISTS.size())
		ll.text = LISTS[_list_i]
		_fill_list()
	lr.add_child(_small("◀", turn.bind(-1)))
	lr.add_child(ll)
	lr.add_child(_small("▶", turn.bind(1)))
	_search = LineEdit.new()
	_search.placeholder_text = "Yer ara..."
	_search.clear_button_enabled = true
	_search.add_theme_font_override("font", _bold)
	_search.add_theme_font_size_override("font_size", 15)
	_search.text_changed.connect(func(_t): _fill_list())
	_search.text_submitted.connect(func(_t): _search.release_focus())
	tv.add_child(_search)
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	tv.add_child(sc)
	_list_box = UI.vbox(1)
	_list_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(_list_box)
	_fill_list()
	# bottom right: zoom, me, world
	var br: HBoxContainer = UI.hbox(8)
	add_child(br)
	br.anchor_left = 1.0; br.anchor_right = 1.0; br.anchor_top = 1.0; br.anchor_bottom = 1.0
	br.offset_left = -360; br.offset_right = -20; br.offset_top = -70; br.offset_bottom = -26
	br.add_child(_small("−", func(): zoom_at(size * 0.5, 1.56), 44))
	br.add_child(_small("+", func(): zoom_at(size * 0.5, 0.64), 44))
	for q in [["Beni göster", go_home], ["Tüm dünya", go_world]]:
		var b := _small(q[0], q[1], 118)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		br.add_child(b)
	# hint line
	var hint: Label = UI.label("Sürükle / WASD: gez   •   Tekerlek: yakınlaş   •   Tık: ayrıntı   •   Sağ tık: işaret   •   Boşluk: beni göster", 13, UI.CREAM, HORIZONTAL_ALIGNMENT_CENTER, true)
	hint.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	hint.offset_left = 240; hint.offset_right = -370; hint.offset_top = -30; hint.offset_bottom = -8
	hint.add_theme_constant_override("outline_size", 6)
	hint.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.7))
	add_child(hint)
	var cr: Label = UI.label("Simgeler: Lorc, Delapouite — game-icons.net (CC BY 3.0)", 10, Color(1, 0.96, 0.88, 0.6))
	cr.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	cr.offset_left = 20; cr.offset_top = -20; cr.offset_bottom = -4
	cr.custom_minimum_size.x = 230
	cr.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	cr.grow_vertical = Control.GROW_DIRECTION_BEGIN
	add_child(cr)
	_toast = UI.label("", 18, Color(1, 0.88, 0.5), HORIZONTAL_ALIGNMENT_CENTER, true)
	_toast.set_anchors_preset(Control.PRESET_TOP_WIDE)
	_toast.offset_left = 300; _toast.offset_right = -380; _toast.offset_top = 26; _toast.offset_bottom = 54
	_toast.add_theme_constant_override("outline_size", 8)
	_toast.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	add_child(_toast)
	_card = PanelContainer.new()
	_card.add_theme_stylebox_override("panel", _panel_box(16))
	_card.visible = false
	add_child(_card)
	Menus._close_button(self, func(): main.resume()).focus_mode = Control.FOCUS_NONE


func _small(t: String, cb: Callable, w := 36) -> Button:
	var b: Button = Menus._arrow_btn(t, cb)
	b.custom_minimum_size = Vector2(w, 36 if w == 36 else 44)
	b.focus_mode = Control.FOCUS_NONE
	return b


## One flat line: icon, name, small text on the right
func _row(nm: String, icon: String, col: Color, right: String) -> Button:
	var b := Button.new()
	b.custom_minimum_size = Vector2(0, 33)
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_stylebox_override("normal", StyleBoxEmpty.new())
	b.add_theme_stylebox_override("hover", UI._box(Color(UI.ACCENT, 0.55), Color(0, 0, 0, 0), 0, 3, 2))
	b.add_theme_stylebox_override("pressed", UI._box(Color(UI.ACCENT, 0.8), Color(0, 0, 0, 0), 0, 3, 2))
	b.pressed.connect(func(): Sfx.play("click"))
	var h: HBoxContainer = UI.hbox(9)
	h.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	h.offset_left = 6; h.offset_right = -6
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(h)
	var t := TextureRect.new()
	t.texture = _icon(icon)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.custom_minimum_size = Vector2(22, 22)
	t.modulate = col.lightened(0.15)
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_child(t)
	var l: Label = UI.label(nm, 15, UI.TEXT)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.size_flags_vertical = Control.SIZE_FILL   # full row height: a tight box cuts the dots off capital Ü / Ö
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.clip_text = true
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	h.add_child(l)
	if right != "":
		var d: Label = UI.label(right, 13, UI.MUTED)
		d.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(d)
	return b


func _fill_list() -> void:
	for c in _list_box.get_children():
		_list_box.remove_child(c)
		c.queue_free()
	_list_box.add_child(UI.spacer(0, 5, false))   # room for the dots of the first heading
	var q := _search.text.strip_edges().to_lower()
	var by_d := func(a, b): return _my_dist(a) < _my_dist(b)
	var of := func(cats: Array) -> Array: return markers.filter(func(m): return m["cat"] in cats and not m.has("dot"))
	if q != "":   # search goes through everything
		var hits := markers.filter(func(m): return not m.has("dot") and (String(m["name"]).to_lower().contains(q) or String(m["name"]).to_ascii_buffer().get_string_from_ascii().to_lower().contains(q)))
		hits.sort_custom(by_d)
		_section("SONUÇLAR", hits.slice(0, 40))
		if hits.is_empty():
			_list_box.add_child(UI.label("Eşleşen yer yok.", 14, UI.MUTED))
		return
	match _list_i:
		0:
			_section("GİZLİ YERLER", markers.filter(func(m): return m["cat"] == "people" and not m.has("dot") or m["kind"] == "Gizli yer"))
			var near: Array = of.call(["service", "shop"])
			near.sort_custom(by_d)
			var seen := {}
			var imp := []
			for m in near:   # of several with the same name only the nearest
				if m["imp"] and not seen.has(m["src"]):
					seen[m["src"]] = true
					imp.append(m)
			_section("ÖNEMLİ YERLER", imp)
			_section("BU BÖLGEDE", near.filter(func(m): return not m["imp"]).slice(0, 24))
			var rd: Array = of.call(["road"])
			rd.sort_custom(by_d)
			_section("YOL ÜSTÜNDE", rd.slice(0, 16))
		1:
			if Orgs.is_rogue():
				var rl: Label = UI.label(L.t("Kaçak ninjasın: gizli köylere (%s dahil) ışınlanamazsın. Affedilmek için köy kapısındaki nöbetçiyle konuş.") % Game.village(String(Orgs.flags().get("rogue_from", Progress.home()))).get("name", ""), 13, Color(1, 0.5, 0.45))
				rl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
				_list_box.add_child(rl)
			var go := func(m): return (m.get("travel", Callable()) as Callable).is_valid()
			_section("KÖYLER", of.call(["village"]).filter(go))
			_section("YERLER", of.call(["landmark"]).filter(go))
			_section("BÖLGELER", of.call(["country"]))
		2:
			var cl: Array = of.call(["clan"])
			cl.sort_custom(func(a, b): return String(a["name"]) < String(b["name"]))
			_section("KLAN MAHALLELERİ", cl)
			if cl.is_empty():
				_list_box.add_child(UI.label("Yakında klan mahallesi yok.", 14, UI.MUTED))
		3:
			var hosts: Array = TailedBeasts.host_list()
			_list_box.add_child(UI.header("JİNCHŪRİKİ", 15))
			for row in hosts:
				var hv := String(row[3]); var hn := String(row[0])
				var b := _row("%s — %s" % [hn, L.t(String(row[1]))], "fox-head", Color(1.0, 0.7, 0.45), L.t(String(row[2])))
				b.pressed.connect(func():
					var at: Vector3 = Exams.find_point(["training"], hv)
					var m := _mk("people", _flat(at), "%s (%s)" % [hn, L.t(String(row[2]))], "fox-head", Color(1.0, 0.7, 0.45), 15.0, 660.0, "Jinchūriki", {"y": at.y})
					_show_on_map(m))
				_list_box.add_child(b)
			if hosts.is_empty():
				_list_box.add_child(UI.label("Bilinen jinchūriki yok.", 14, UI.MUTED))


func _section(title: String, ms: Array) -> void:
	if ms.is_empty():
		return
	_list_box.add_child(UI.header(title, 15))
	for m in ms:
		var d := _my_dist(m)
		var b := _row(m["name"], m["icon"], m["col"], _dist_text(d) if d >= 0.0 else "")
		b.pressed.connect(_show_on_map.bind(m))
		_list_box.add_child(b)


func _show_on_map(m: Dictionary) -> void:
	if _off.has(m["cat"]):
		_off.erase(m["cat"])
		_lay_q = -1.0
	var z: float = {"village": 1.6, "country": 14.0, "landmark": 2.6, "road": 2.0, "people": 1.6}.get(m["cat"], 0.6)
	fly_to(m["w"], z)
	_select(m, false)


func _track_text() -> void:
	var o: Array = Missions.track_options()
	var i: int = Missions.track_index(o)
	var t := String(o[i][1])
	_track_l.text = L.t("İşaretin") if t == "İşaret" else t


func _cycle_track(d: int) -> void:
	var o: Array = Missions.track_options()
	Missions.set_track(String(o[posmod(Missions.track_index(o) + d, o.size())][0]))
	_retrack()
	if not _tgt.is_empty():
		_show_on_map(_tgt)
	elif not _pin.is_empty() and String(Game.profile.get("track", "")) == "waypoint":
		_show_on_map(_pin)
	else:
		_select({}, false)


func _where_text(w: Vector2) -> void:
	if _where == null:
		return
	var t: String = L.t(Game.region_name(Vector3(w.x, 0, w.y))) if _world_rect().has_point(w) else ""
	if not _me.is_empty() and t != "":
		t += "   ·   " + _dist_text(w.distance_to(_me["w"]))
	_where.text = t


## Details of the selected place
func _show_card() -> void:
	for c in _card.get_children():
		_card.remove_child(c)
		c.queue_free()
	_card.visible = not _sel.is_empty()
	if _sel.is_empty():
		return
	var m := _sel
	var h: HBoxContainer = UI.hbox(14)
	_card.add_child(h)
	var ic := Control.new()
	ic.custom_minimum_size = Vector2(56, 56)
	ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ic.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	var big := m.duplicate()
	big["r"] = 22.0
	big["n"] = []
	ic.draw.connect(func(): _draw_icon(ic, big, Vector2(28, 28), 1.0))
	h.add_child(ic)
	var v: VBoxContainer = UI.vbox(3)
	v.custom_minimum_size.x = 250
	h.add_child(v)
	v.add_child(UI.label(m["name"], 20, UI.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true))
	var w: Vector2 = m["w"]
	var bits: Array = [L.t(m["kind"])]
	var rg: String = L.t(Game.region_name(Vector3(w.x, 0, w.y)))
	if rg != m["name"]:
		bits.append(rg)
	if _my_dist(m) >= 0.0 and m["cat"] != "me":
		bits.append(_dist_text(_my_dist(m)))
	v.add_child(UI.label("   ·   ".join(PackedStringArray(bits.filter(func(s): return s != ""))), 14, UI.MUTED))
	if String(m.get("why", "")) != "":
		var wl: Label = UI.label(m["why"], 13, Color(1, 0.66, 0.5))
		v.add_child(wl)
	var acts: VBoxContainer = UI.vbox(6)
	acts.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(acts)
	var btns := []
	var tr: Callable = m.get("travel", Callable())
	if tr.is_valid():
		btns.append(UI.primary("Hızlı seyahat", func(): tr.call(), 200))
	if m["cat"] == "pin":
		btns.append(UI.button("İşareti kaldır", _remove_pin, 200))
	elif m["cat"] == "point":
		btns.append(UI.primary("İşaret koy", func(): _place_pin(w), 200))
	elif not m["cat"] in ["me", "target"]:
		btns.append(UI.button("Takibi bırak" if _wp_is(m) else "Yol göster", func(): _track(m), 200))
	for b in btns:
		b.focus_mode = Control.FOCUS_NONE
		b.custom_minimum_size.y = 40
		acts.add_child(b)
	_card.reset_size()
	_card.anchor_left = 0.5; _card.anchor_right = 0.5; _card.anchor_top = 1.0; _card.anchor_bottom = 1.0
	_card.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_card.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_card.offset_left = -57; _card.offset_right = -57; _card.offset_top = -52; _card.offset_bottom = -52
