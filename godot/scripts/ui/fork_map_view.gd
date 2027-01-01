extends "res://scripts/ui/map_view.gd"
## Picture icons for upstream's map, its side list and the minimap (fork). Everything else stays upstream's: a place without an
## icon here keeps the letter they draw. Icons: data/map_icons (CC BY 3.0, see LICENSE.txt there).

const VILLAGE_ICON := {"konoha": "falling-leaf", "suna": "sands-of-time", "kiri": "waves", "kumo": "lightning-storm", "iwa": "stone-pile",
	"ame": "raining", "kusa": "high-grass", "taki": "waterfall", "oto": "musical-notes", "yu": "water-splash", "shimo": "snowflake-1",
	"tani": "peaks", "nami": "big-wave", "uzushio": "swirl-ring", "tetsu": "samurai-helmet"}
const VILLAGE_COL := {"konoha": Color(0.72, 0.2, 0.14), "suna": Color(0.72, 0.52, 0.24), "kiri": Color(0.2, 0.44, 0.68), "kumo": Color(0.58, 0.5, 0.16),
	"iwa": Color(0.52, 0.34, 0.22), "ame": Color(0.3, 0.36, 0.5), "kusa": Color(0.36, 0.52, 0.2), "taki": Color(0.16, 0.5, 0.46), "oto": Color(0.42, 0.3, 0.56),
	"yu": Color(0.7, 0.4, 0.36), "shimo": Color(0.4, 0.58, 0.7), "tani": Color(0.46, 0.42, 0.34), "nami": Color(0.18, 0.46, 0.6), "uzushio": Color(0.7, 0.32, 0.2),
	"tetsu": Color(0.4, 0.43, 0.48)}
const LAND_ICON := {"valley_end": "waterfall", "truth_falls": "waterfall", "forest_death": "forest", "arena_north": "snowflake-1", "kage_summit": "pagoda",
	"war_field": "crossed-swords", "snake_north": "hood", "snake_south": "hood", "fan_hideout": "hood", "sora": "ancient-ruins", "fire_temple": "shinto-shrine",
	"tanzaku": "castle", "hozuki": "castle", "turtle_island": "big-wave", "crashing_waves": "big-wave", "bone_yard": "tombstone", "ryuchi": "mountain-cave",
	"sinav_suna": "sands-of-time", "sinav_kiri": "high-grass", "sinav_kumo": "peaks", "sinav_iwa": "stone-pile"}
## Interact.LANDMARKS key -> icon
const PLACE_ICON := {"weapon_shop": "crossed-swords", "shop_weapons": "crossed-swords", "pharmacy": "medicines", "shop_items": "medicines", "tailor": "kimono", "berber": "scissors", "kok_lab": "mountain-cave",
	"scrolls": "scroll-unfurled", "shop_scrolls": "scroll-unfurled", "bbq": "barbecue", "ramen": "noodles", "teahouse": "teapot", "inn": "night-sleep",
	"inn_sleep": "night-sleep", "hospital": "hospital-cross", "graveyard": "tombstone", "hokage": "pagoda", "kage": "pagoda", "mission_board": "scroll-quill",
	"bounty_board": "wanted-reward", "academy": "graduate-cap", "training": "archery-target", "trainer": "archery-target", "home_player": "family-house",
	"contract_keeper": "fox-head", "contract_hall": "fox-head", "chunin_exam": "laurels-trophy", "shrine": "shinto-shrine", "invest_site": "coins",
	"rogue_hideout": "mountain-cave", "gamble": "rolling-dices", "anbu": "ninja-mask", "aka_gate": "wax-seal", "aka_tag": "padlock"}
const SHOPS := ["weapon_shop", "shop_weapons", "pharmacy", "shop_items", "tailor", "scrolls", "shop_scrolls", "bbq", "ramen", "teahouse", "inn", "inn_sleep", "gamble"]
const INK := Color(0.045, 0.04, 0.037)
const GLYPH := Color(1, 0.98, 0.94)
const CREDIT := "Icons: Lorc, Delapouite / game-icons.net (CC BY 3.0)"

static var _svg := {}        # icon name -> shape
static var _tex := {}        # icon name -> texture, made when first drawn
static var _by_name := {}    # place name as in Interact.LANDMARKS -> icon
static var _shop := {}       # names of the shops: round badges
static var _plates := {}     # colour -> badge


static func tex(k: String) -> Texture2D:
	if _tex.has(k):
		return _tex[k]
	if _svg.is_empty():
		var d = JSON.parse_string(FileAccess.get_file_as_string("res://data/map_icons/icons.json"))
		_svg = d if d is Dictionary else {"_": ""}
	var t: Texture2D = null
	if _svg.get(k) is Dictionary:
		var im := Image.new()
		if im.load_svg_from_string("<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 512 512\" width=\"512\" height=\"512\"><path fill=\"#fff\" d=\"%s\"/></svg>" % _svg[k]["d"], 0.1875) == OK:
			im.generate_mipmaps()
			t = ImageTexture.create_from_image(im)
	_tex[k] = t
	return t


## icon of a place from Interact.landmarks / the map list; null: keep the letter
static func place(l: Dictionary) -> Texture2D:
	if _by_name.is_empty():
		for k in Interact.LANDMARKS:
			if PLACE_ICON.has(k):
				_by_name[Interact.LANDMARKS[k][0]] = PLACE_ICON[k]
				if k in SHOPS:
					_shop[Interact.LANDMARKS[k][0]] = true
		_by_name["Köy Meclisi / Görevler"] = "pagoda"
	var n: String = _by_name.get(String(l["name"]), "")
	if n == "":
		n = {"⌂": "swords-emblem", "▲": "campfire", "◆": "mountain-cave"}.get(String(l["glyph"]), "")
	return tex(n) if n != "" else null


## minimap: pushes badges closer than d metres apart (at most 0.9 d from the real spot); works in world space, so they don't jump when it turns
static func spread(l: Array, d: float) -> Array:
	var at: Array[Vector2] = []
	for m in l:
		at.append(Vector2(m["pos"].x, m["pos"].z))
	var org := at.duplicate()
	for _n in 24:
		for i in at.size():
			for j in range(i + 1, at.size()):
				var v := at[j] - at[i]
				var s := v.length()
				if s < d:
					# shops stand in a straight line: a fixed sideways lean lets them form two columns
					var u := (v / maxf(s, 0.01) + v.orthogonal().normalized() * (0.6 if (i + j) % 2 == 0 else -0.6)).normalized() if s > 0.5 else Vector2.RIGHT.rotated(i)
					at[i] -= u * (d - s) * 0.25
					at[j] += u * (d - s) * 0.25
		for i in at.size():
			at[i] = org[i] + (at[i] - org[i]).limit_length(d * 0.9)
	var out := []
	for i in l.size():
		var m: Dictionary = l[i].duplicate()
		m["at"] = m["pos"]   # real spot
		m["pos"] = Vector3(at[i].x, m["pos"].y, at[i].y)
		out.append(m)
	return out


static func plate(c: Color) -> Color:
	return Color.from_hsv(c.h, clampf(c.s * 1.15, 0.0, 0.85), minf(c.v, 0.58))


func _ready() -> void:
	super()
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


func _put(t: Texture2D, p: Vector2, s: float, c := GLYPH) -> void:
	draw_texture_rect(t, Rect2(p - Vector2.ONE * s * 0.5, Vector2.ONE * s), false, c)


func _koy_simge(p: Vector2, r: float, k: String, gidildi: bool) -> void:
	var id = KANJI.find_key(k)
	var t := tex(VILLAGE_ICON[id]) if VILLAGE_ICON.has(id) else null
	if t == null:
		super(p, r, k, gidildi)
		return
	var c: Color = VILLAGE_COL[id]
	draw_circle(p + Vector2(0, 2), r + 2.5, Color(0, 0, 0, 0.35), true, -1.0, true)
	draw_circle(p, r + 1.5, INK, true, -1.0, true)
	draw_circle(p, r, LazyFx.g("UI").GOLD if gidildi else Color(0.5, 0.48, 0.45), true, -1.0, true)
	draw_circle(p, r - 2.5, c if gidildi else c.lerp(Color(0.3, 0.29, 0.28), 0.7), true, -1.0, true)
	_put(t, p, r * 1.3, GLYPH if gidildi else Color(0.84, 0.82, 0.78))


func _yer_simge(p: Vector2, l: Dictionary, r: float, f: Font) -> void:
	var t := place(l)
	if t == null:
		super(p, l, r, f)
		return
	r += 1.5
	var c := plate(l["col"])
	draw_circle(p + Vector2(0, 2), r + 2.0, Color(0, 0, 0, 0.3), true, -1.0, true)
	if _shop.has(l["name"]):
		draw_circle(p, r + 1.5, INK, true, -1.0, true)
		draw_circle(p, r, c, true, -1.0, true)
	else:
		if not _plates.has(c):
			_plates[c] = LazyFx.g("UI")._box(c, INK, 2, 6, 0)
		draw_style_box(_plates[c], Rect2(p - Vector2.ONE * (r + 1.0), Vector2.ONE * (r * 2.0 + 2.0)))
	_put(t, p, r * 1.45)


func _bilinen_simge(p: Vector2, l: Dictionary) -> void:
	var t := tex(LAND_ICON.get(String(l["id"]), "compass"))
	if t == null:
		return
	for k in [[14.5, INK], [12.5, Color(0.98, 0.72, 0.35)], [10.0, Color(0.27, 0.19, 0.08)]]:
		var e: float = k[0]
		draw_colored_polygon(PackedVector2Array([p + Vector2(0, -e), p + Vector2(e, 0), p + Vector2(0, e), p + Vector2(-e, 0)]), k[1])
	_put(t, p, 13.0)


func _cetvel(f: Font) -> void:
	super(f)
	draw_string(f, Vector2(size.x - 330.0, size.y - 8.0), CREDIT, HORIZONTAL_ALIGNMENT_LEFT, -1, 10, Color(1, 1, 1, 0.4))
