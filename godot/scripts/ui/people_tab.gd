extends RefCounted
## FORK: Tab > People: everyone in the world, not only the people you know (LazyFx "PeopleTab", hooked in Menus.ninja_menu).
## READ ONLY: records are read straight from Game.profile, never through getters that create or repair them, and anything handed
## to a look / age helper is a copy. One person can have several records (world ninja, friend, Bingo entry, Kage, tailed beast
## host): they are merged by the ids the game itself stores; nobody is merged by guesswork.

const PER := 12
const RANK_KAGE := 4
const RANK_CIV := -1
const RANK_FILTER := [99, 4, 3, 2, 1, 0, -1]
const GROUPS := ["all", "known", "world", "bingo", "clan", "civil"]
const STATES := ["all", "alive", "dead", "rogue", "missing"]
const SORTS := ["power", "bond", "rank", "age_up", "age_down", "name"]
const EYES := ["", "Sharingan", "Byakugan", "Ketsuryūgan", "Mangekyō Sharingan", "Ebedi Mangekyō Sharingan", "Rinnegan", "Tenseigan", "Jōgan"]
const DEAD := Color(0.62, 0.58, 0.58)
const FACE_CACHE := 150

static var _sel := ""
static var _hist: Array = []
static var _text := ""
static var _f := {"village": "", "clan": "", "rank": 99, "state": "all", "group": "all", "sort": "power"}
static var _page := 0
static var _stamp := ""
static var _ents := {}          # key -> entry, see _add
static var _alias := {}         # "f:f12" -> "w144" (the same person)
static var _list_box: Control
static var _det_box: Control
static var _filter_box: Control
static var _faces := {}         # portrait key -> texture
static var _queue: Array = []   # [TextureRect, entry key, portrait key]
static var _busy := false


static func _U():
	return LazyFx.g("UI")


static func _t(s: String) -> String:
	return LazyFx.g("Lang").t(s)


static func _dict(v) -> Dictionary:
	return v if v is Dictionary else {}


static func _arr(v) -> Array:
	return v if v is Array else []


## Text that is already in the player's language (names must not go through the translation a second time)
static func _lbl(text: String, size: int, col: Color, bold := false, wrap := false) -> Label:
	var l: Label = _U().label("", size, col, HORIZONTAL_ALIGNMENT_LEFT, bold)
	l.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
	l.text = text
	if wrap:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	else:
		l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	return l


# ------------------------------------------------------------------ the people
static func _people() -> Dictionary:
	return _dict(_dict(Game.profile.get("world_people")).get("list"))


static func _friends() -> Dictionary:
	return _dict(Game.profile.get("friends"))


static func _years(born) -> float:
	return (Aging.aclock() - float(born)) / Aging.YEAR


static func _add(key: String, name: String, village: String, o := {}) -> Dictionary:
	var e := {"key": key, "name": name, "alias": "", "village": village, "clan": "", "rank": RANK_CIV, "lv": 0, "age": -1.0, "state": "alive",
		"known": false, "bond": 0, "group": "world", "els": [], "eye": [0, 0], "beast": "", "kage": "", "weapon": "",
		"p": {}, "fr": {}, "fid": "", "b": {}, "cf": [], "wf": {}, "kid": {}}
	e.merge(o, true)
	_ents[key] = e
	return e


static func entry(key: String) -> Dictionary:
	return _ents.get(_alias.get(key, key), {})


## Built once per opening of the menu (the world clock stands still while a menu is open)
static func index() -> Dictionary:
	var pr: Dictionary = Game.profile
	var st := "%s|%s|%s|%d|%d" % [pr.get("name", ""), pr.get("slot", ""), pr.get("clock", 0.0), _people().size(), _friends().size()]
	if st == _stamp and not _ents.is_empty():
		return _ents
	_stamp = st
	_ents = {}
	_alias = {}
	_add_world()
	_add_friends()
	_add_kage()
	_add_bingo()
	_add_hosts()
	_add_holders()
	_add_clans()
	_add_civilians()
	_add_kids()
	return _ents


static func _add_world() -> void:
	var ps := _people()
	for id in ps:
		var p: Dictionary = ps[id]
		var s := String(p.get("status", ""))
		_add(String(id), String(p.get("name", "?")), String(p.get("village", "")), {"p": p, "clan": String(p.get("clan", "")), "rank": int(p.get("rank", 0)),
			"lv": int(p.get("level", 0)), "age": _age_of(p), "els": _arr(p.get("els")) + _arr(p.get("nat")), "eye": _arr(p.get("eye", [0, 0])),
			"alias": String(p.get("alias", "")), "state": "dead" if s == "öldü" else ("rogue" if s == "kaçak" else ("missing" if p.get("missing", false) else "alive"))})


## Age now; people without a recorded birth get the same fixed age the game would give them, worked out on a copy
static func _age_of(p: Dictionary) -> float:
	if p.has("born_t"):
		return _years(p["born_t"])
	return Aging.person_years(p.duplicate()) if Game.profile.has("born_t") else -1.0


static func _add_friends() -> void:
	var fs := _friends()
	for id in fs:
		var f: Dictionary = fs[id]
		var s := String(f.get("status", ""))
		var fst: String = "dead" if s in ["öldü", "ölü"] else ("rogue" if LazyFx.g("Friends").is_rogue(f) else ("missing" if f.get("abducted", false) else "alive"))
		var wid := String(f.get("wid", ""))
		if wid != "" and _ents.has(wid):
			var e: Dictionary = _ents[wid]
			_alias["f:" + String(id)] = wid
			e["fr"] = f
			e["fid"] = String(id)
			e["known"] = true
			e["bond"] = int(f.get("bond", 0))
			if e["state"] == "alive":
				e["state"] = fst
			continue
		# acquaintances without a world record have no power of their own: they fight at the player's level (Friends.arch)
		var lv: int = int(f["pupil_lv"]) if f.has("pupil_lv") else maxi(5, int(Game.profile.get("level", 1)) - 2 + int(f.get("rank", 0)) * 4)
		_add("f:" + String(id), String(f.get("name", "?")), String(f.get("village", "")), {"fr": f, "fid": String(id), "known": true, "bond": int(f.get("bond", 0)),
			"clan": String(f.get("clan", "")), "rank": int(f.get("rank", 0)), "lv": lv, "age": _age_of(f), "state": fst, "eye": _arr(f.get("eye", [0, 0])),
			"els": [String(f["element"])] if String(f.get("element", "")) != "" else []})


static func _add_kage() -> void:
	var rs := _dict(Game.profile.get("reigns"))
	for vid in Kage.GREAT:
		if Kage.is_kage() and vid == Progress.home():
			continue
		var r := _dict(rs.get(vid))
		var e: Dictionary = entry(String(r.get("wid", "")))
		if e.is_empty() and String(r.get("friend", "")) != "":
			e = entry("f:" + String(r["friend"]))
		if e.is_empty():
			var nm := String(r.get("name", ""))
			if nm == "":   # nobody has succeeded yet: the first Kage ("Hokage Hōjō Akitsugu")
				var full := String(Kage.KAGE_NAMES.get(vid, ""))
				nm = full.substr(full.find(" ") + 1)
			if nm == "":
				continue
			e = _add("g:" + String(vid), nm, String(vid), {"clan": String(r.get("clan", "")),
				"state": "dead" if bool(_dict(_dict(Game.profile.get("fall")).get(vid)).get("kage", false)) else "alive"})
		if e["state"] != "dead" or String(e["key"]).begins_with("g:"):
			e["kage"] = String(vid)
			e["rank"] = RANK_KAGE


static func _add_bingo() -> void:
	for b in _arr(_dict(Game.profile.get("bingo")).get("list")):
		var gone: bool = String(b.get("status", "")) != "alive"
		var e: Dictionary = entry(String(b.get("person_id", "")))
		if not e.is_empty():
			if e["b"].is_empty() or not gone:
				e["b"] = b
			if e["alias"] == "":
				e["alias"] = String(b.get("alias", ""))
			continue
		_add("b:%d" % int(b.get("id", 0)), String(b.get("name", "?")), String(b.get("village", "")), {"b": b, "alias": String(b.get("alias", "")), "group": "bingo",
			"clan": String(b.get("clan", "")), "lv": int(b.get("level", 0)), "rank": -2, "els": ([String(b["element"])] if String(b.get("element", "")) != "" else []) + _arr(b.get("nat")),
			"eye": [int(b.get("eye", 0)), 0], "state": {"alive": "rogue", "dead": "dead"}.get(String(b.get("status", "")), "missing"),
			"weapon": String(b.get("mist_sword", b.get("legend_weapon", "")))})


## Tailed beast hosts: most are world people; the rest only exist as the beast's own record
static func _add_hosts() -> void:
	var bs := _dict(Game.profile.get("beasts"))
	for bid in bs:
		var h := _dict(_dict(bs[bid]).get("host"))
		if h.is_empty() or String(bs[bid].get("state", "")) != "host":
			continue
		var e: Dictionary = entry(String(h.get("wp", "")))
		if e.is_empty():
			var fid := ""
			for id in _friends():
				var f: Dictionary = _friends()[id]
				if String(f.get("beast", "")) == String(bid) and String(h.get("name", "")) in [String(f.get("name", "")), String(f.get("jin_name", ""))]:
					fid = String(id)
			e = entry("f:" + fid)
		if e.is_empty():
			if _arr(h.get("folk")).size() >= 2 or String(h.get("name", "")) in ["", String(Game.profile.get("name", ""))]:
				continue   # a clan member (marked in the clan record) or the player
			e = _add("h:" + String(bid), String(h["name"]), String(h.get("village", "")), {"lv": int(h.get("level", 0)), "rank": -2, "state": "rogue" if h.get("rogue", false) else "alive"})
		e["beast"] = String(bid)


## Holders of the Seven Swords / legendary weapons that are not in the Bingo Book
static func _add_holders() -> void:
	var have := {}
	for k in _ents:
		if _ents[k]["weapon"] != "":
			have[_ents[k]["weapon"]] = true
	for src in ["mist_swords", "legend_holders"]:
		var d := _dict(Game.profile.get(src))
		for id in d:
			var h := _dict(d[id])
			if have.has(String(id)) or String(h.get("name", "")) == "" or not String(h.get("state", "")) in ["kiri", "rogue", "holder"]:
				continue
			_add("s:" + String(id), String(h["name"]), String(h.get("village", "kiri")), {"lv": int(h.get("level", 0)), "rank": -2, "weapon": String(id),
				"alias": String(h.get("alias", "")), "state": "rogue" if h["state"] == "rogue" else "alive"})


static func _clan_key(vid: String, clan: String, id: String) -> String:
	return "c:%s:%s:%s" % [vid, clan, id]


## Clan and family members whose records exist (villages nobody has visited have none yet; they are not created here)
static func _add_clans() -> void:
	var d := _dict(Game.profile.get("clan_folk"))
	var CF = LazyFx.g("ClanFolk")
	for vid in d:
		for clan in _dict(d[vid]):
			var ms := _dict(_dict(d[vid][clan]).get("m"))
			for id in ms:
				var m: Dictionary = ms[id]
				_add(_clan_key(vid, clan, id), CF.pname(m, clan), String(vid), {"group": "clan", "cf": [String(vid), String(clan), m], "clan": String(clan),
					"rank": int(m.get("r", 0)) - 1, "lv": int(CF.level_of(m)), "age": _years(m.get("b", 0.0)), "eye": CF.eye_of(m, clan), "beast": String(m.get("beast", "")),
					"state": "dead" if m.get("d", false) else ("rogue" if m.get("rogue", false) else "alive")})


static func _add_civilians() -> void:
	var d := _dict(Game.profile.get("world_folk"))
	for vid in d:
		for id in _dict(d[vid]):
			var f: Dictionary = d[vid][id]
			_add("v:%s:%s" % [vid, id], String(f.get("name", "?")), String(vid), {"group": "civil", "wf": f, "age": _years(f["born_t"]) if f.has("born_t") else -1.0,
				"known": float(f.get("met", 0)) > 0.0})


static func _add_kids() -> void:
	var ks := _dict(_dict(Game.profile.get("world_people")).get("kids"))
	for id in ks:
		var k: Dictionary = ks[id]
		_add("k:" + String(id), String(k.get("name", "?")), String(k.get("village", "")), {"group": "civil", "kid": k, "clan": String(k.get("clan", "")),
			"age": float(k.get("age", 0.0)) / Aging.YEAR, "els": [String(k["el"])] if String(k.get("el", "")) != "" else []})


# ------------------------------------------------------------------ words
static func _vname(vid: String) -> String:
	return _t(WorldPeople.vname(vid)) if vid != "" else _t("Köysüz")


static func _clan_label(c: String) -> String:
	if c in ["", "none"]:
		return _t("Klansız")
	return _t("%s ailesi" if c.begins_with("fam_") else "%s klanı") % ClanWorld.clan_name(c)


static func _rank_label(e: Dictionary) -> String:
	var r := int(e["rank"])
	if r == RANK_KAGE:
		return _t(Progress.kage_title(String(e["kage"])))
	if r == -2:
		return _t("Bingo Kitabı: %s-rütbe") % String(e["b"]["rank"]) if not e["b"].is_empty() else _t("Ninja")
	if r == RANK_CIV:
		var job := String(e["cf"][2].get("j", "")).replace(" (evlilikle)", "") if not e["cf"].is_empty() else ""
		return _t(job).capitalize() if job != "" else _t("Çocuk" if float(e["age"]) >= 0.0 and float(e["age"]) < 12.0 else "Sivil")
	if e["fr"].get("anbu", false) and e["state"] != "rogue":
		return "ANBU"
	return _t(String(WorldPeople.RANK_NAMES[clampi(r, 0, 3)]))


static func _state_label(s: String) -> String:
	return _t({"all": "Tümü", "alive": "Yaşıyor", "dead": "Ölmüş", "rogue": "Kaçak", "missing": "Kayıp"}[s])


static func _state_color(s: String) -> Color:
	return {"alive": _U().GOOD, "dead": DEAD, "rogue": _U().BAD, "missing": Color(1, 0.72, 0.4)}[s]


static func _beast_name(bid: String) -> String:
	return String(_dict(LazyFx.g("BeastModels").INFO.get(bid)).get("name", bid)).split(" — ")[0]


static func _weapon_name(id: String) -> String:
	return String(LazyFx.g("Gear").item(id).get("name", id)).split(" (")[0]


## What the player is to this person ("Your father"...), "" if nothing
static func _to_me(e: Dictionary) -> String:
	var f: Dictionary = e["fr"]
	if f.is_empty():
		return ""
	if String(e["fid"]) == String(Game.profile.get("spouse", "")):
		return _t("Eşin")
	if String(f.get("romance", "")) == "sevgili":
		return _t("Sevgilin")
	if f.has("kin") or f.has("squad_key") or f.get("child", false) or f.get("adopted", false) or f.get("pupil", false):
		return _t(String(f.get("title", "")))
	return ""


# ------------------------------------------------------------------ list
static func _hit(e: Dictionary, q: String) -> bool:
	if q == "":
		return true
	var hay := "%s %s %s %s" % [e["name"], e["alias"], _t(String(e["alias"])), "" if e["clan"] == "" else ClanWorld.clan_name(e["clan"])]
	return LazyFx.g("JutsuNames")._fold(hay).contains(q)


static func _in_group(e: Dictionary) -> bool:
	match String(_f["group"]):
		"known": return e["known"]
		"world": return e["group"] == "world"
		"bingo": return not e["b"].is_empty()
		"clan": return e["group"] == "clan"
		"civil": return e["group"] == "civil"
	return true


static func results() -> Array:
	var q: String = LazyFx.g("JutsuNames")._fold(_text.strip_edges())
	var out: Array = []
	for k in index():
		var e: Dictionary = _ents[k]
		if _f["village"] != "" and e["village"] != _f["village"]:
			continue
		if _f["clan"] == "-":
			if e["clan"] != "" and not String(e["clan"]).begins_with("fam_"):
				continue
		elif _f["clan"] != "" and e["clan"] != _f["clan"]:
			continue
		if int(_f["rank"]) != 99 and int(e["rank"]) != int(_f["rank"]):
			continue
		if _f["state"] != "all" and e["state"] != _f["state"]:
			continue
		if _in_group(e) and _hit(e, q):
			out.append(e)
	var s := String(_f["sort"])
	out.sort_custom(func(a, b):
		var x = _sort_val(a, s)
		var y = _sort_val(b, s)
		if x != y:
			return x > y
		return a["name"] < b["name"] if a["name"] != b["name"] else a["key"] < b["key"])
	return out


static func _sort_val(e: Dictionary, s: String) -> float:
	match s:
		"power": return float(e["lv"])
		"bond": return float(e["bond"]) if e["known"] else -1000.0
		"rank": return float(e["rank"])
		"age_up": return -float(e["age"]) if _has_age(e) else -9999.0
		"age_down": return float(e["age"]) if _has_age(e) else -1.0
	return 0.0


## The game does not keep how old somebody was when they died, so the dead have no age
static func _has_age(e: Dictionary) -> bool:
	return float(e["age"]) >= 0.0 and e["state"] != "dead"


# ------------------------------------------------------------------ screen
static func build(_main: Node, body: Control) -> void:
	index()
	var h = _U().hbox(24)
	h.set_anchors_preset(Control.PRESET_FULL_RECT)
	body.add_child(h)
	var left = _U().vbox(10)
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(left)
	var search = LineEdit.new()
	search.placeholder_text = "İsim, lakap ya da klan ara..."
	search.text = _text
	search.custom_minimum_size = Vector2(320, 38)
	search.clear_button_enabled = true
	search.text_changed.connect(func(s):
		_text = s
		_page = 0
		_fill_list())
	left.add_child(search)
	_filter_box = _U().vbox(4)
	left.add_child(_filter_box)
	_list_box = _U().vbox(8)
	_list_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left.add_child(_list_box)
	_det_box = _U().card(_U().GOLD)
	_det_box.custom_minimum_size = Vector2(clampf(body.get_viewport_rect().size.x * 0.32, 420.0, 640.0), 0)
	h.add_child(_det_box)
	_fill_filters()
	_fill_list()
	_fill_detail()


static func _clear(box: Control) -> void:
	for c in box.get_children():
		c.visible = false
		c.queue_free()


static func _pick(k: String, v) -> void:
	_f[k] = v
	_page = 0
	if k in ["village", "clan"]:
		_fill_filters.call_deferred()   # the clans on offer depend on the village
	_fill_list.call_deferred()


static func _fill_filters() -> void:
	if not is_instance_valid(_filter_box):
		return
	_clear(_filter_box)
	var vs: Array = [""]
	var clans := {}
	var seen := {}
	for k in _ents:
		var e: Dictionary = _ents[k]
		seen[e["village"]] = true
		var c := String(e["clan"])
		if c != "" and not c.begins_with("fam_") and _f["village"] in ["", e["village"]]:
			clans[c] = true
	for v in WorldPeople.MAJOR + WorldPeople.MINOR:
		if seen.has(v):
			vs.append(v)
	for v in seen:
		if v != "" and not v in vs:
			vs.append(v)
	var cs: Array = clans.keys()
	cs.sort_custom(func(a, b): return ClanWorld.clan_name(a) < ClanWorld.clan_name(b))
	cs = ["", "-"] + cs
	if not _f["clan"] in cs:
		_f["clan"] = ""
	var sorts := {"power": "Güç", "bond": "Sana yakınlığı", "rank": "Rütbe", "age_up": "En genç", "age_down": "En yaşlı", "name": "Ad"}
	var groups := {"all": "Herkes", "known": "Tanıdıkların", "world": "Dünyanın ninjaları", "bingo": "Bingo Kitabı", "clan": "Klan ve aile üyeleri", "civil": "Köylüler"}
	var rows := [["Köy", "village", vs, vs.map(func(v): return _t("Tümü") if v == "" else _vname(v))],
		["Klan", "clan", cs, cs.map(func(c): return _t("Tümü") if c == "" else (_t("Klansız") if c == "-" else ClanWorld.clan_name(c)))],
		["Rütbe", "rank", RANK_FILTER, RANK_FILTER.map(func(r): return _t("Tümü") if r == 99 else ("Kage" if r == RANK_KAGE else (_t("Sivil") if r == RANK_CIV else _t(String(WorldPeople.RANK_NAMES[r])))))],
		["Durum", "state", STATES, STATES.map(_state_label)],
		["Kimler", "group", GROUPS, GROUPS.map(func(g): return _t(groups[g]))],
		["Sırala", "sort", SORTS, SORTS.map(func(s): return _t(sorts[s]))]]
	var hb: Control
	for i in rows.size():
		if i % 2 == 0:
			hb = _U().hbox(26)
			_filter_box.add_child(hb)
		var r: Array = rows[i]
		var row = Menus._arrow_row(r[0], r[3], maxi(0, r[2].find(_f[r[1]])), func(ix): _pick(r[1], r[2][ix]))
		row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		hb.add_child(row)


static func _fill_list() -> void:
	if not is_instance_valid(_list_box):
		return
	_clear(_list_box)
	var res := results()
	var pages := maxi(1, int(ceil(res.size() / float(PER))))
	_page = clampi(_page, 0, pages - 1)
	if _sel == "" and not res.is_empty():
		_sel = res[0]["key"]
	var sc = ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_list_box.add_child(sc)
	var v = _U().vbox(6)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(v)
	if res.is_empty():
		v.add_child(_lbl(_t("Bu ölçülere uyan kimse yok."), 16, _U().MUTED))
	for e in res.slice(_page * PER, (_page + 1) * PER):
		v.add_child(_row(e))
	var pg = _U().hbox(10)
	pg.alignment = BoxContainer.ALIGNMENT_CENTER
	_list_box.add_child(pg)
	var turn = func(d: int):
		_page = posmod(_page + d, pages)
		_fill_list()
	pg.add_child(_U().chip("◀", false, func(): turn.call(-1)))
	var pl := _lbl(_t("Sayfa %d / %d  (%d kişi)") % [_page + 1, pages, res.size()], 14, _U().MUTED)
	pl.text_overrun_behavior = TextServer.OVERRUN_NO_TRIMMING
	pg.add_child(pl)
	pg.add_child(_U().chip("▶", false, func(): turn.call(1)))


static func _row(e: Dictionary) -> Control:
	var dead: bool = e["state"] == "dead"
	var card = _U().card(_U().GOLD if e["key"] == _sel else Color(0, 0, 0, 0), 8, 6.0)
	card.mouse_filter = Control.MOUSE_FILTER_PASS
	card.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	card.set_meta("person", e["key"])
	var key := String(e["key"])
	card.gui_input.connect(func(ev):
		if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
			Sfx.play("click")
			show_person(key))
	var h = _U().hbox(12)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	card.add_child(h)
	h.add_child(_portrait(e, 48))
	var v = _U().vbox(0)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(v)
	v.add_child(_lbl(String(e["name"]) + ("  «%s»" % _t(e["alias"]) if e["alias"] != "" else ""), 16, DEAD if dead else _U().TEXT, true))
	v.add_child(_lbl("  •  ".join([_vname(e["village"]), _clan_label(e["clan"]), _rank_label(e)]), 13, _U().MUTED))
	var tags: Array = []
	if e["known"]:
		tags.append("★ " + (_to_me(e) if _to_me(e) != "" else _t("Tanışıyorsunuz")))
	if e["beast"] != "":
		tags.append("Jinchūriki")
	if e["state"] != "alive":
		tags.append(_state_label(e["state"]))
	var tl := _lbl("  •  ".join(tags), 13, _state_color(e["state"]) if e["state"] != "alive" else _U().GOLD)
	tl.custom_minimum_size = Vector2(190, 0)
	tl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	tl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(tl)
	for part in [[_t("%d yaş") % int(e["age"]) if _has_age(e) else "", 70, _U().MUTED], [_t("Güç %d") % int(e["lv"]) if int(e["lv"]) > 0 else "", 92, _U().TEXT]]:
		var l := _lbl(part[0], 14, part[2])
		l.custom_minimum_size = Vector2(part[1], 0)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(l)
	return card


## Opens a person's page; back: came from the Back button
static func show_person(key: String, back := false) -> void:
	var e := entry(key)
	if e.is_empty():
		return
	if not back and _sel != "" and _sel != e["key"]:
		_hist.append(_sel)
		if _hist.size() > 60:
			_hist.pop_front()
	_sel = e["key"]
	if is_instance_valid(_list_box):
		for c in _list_box.find_children("*", "PanelContainer", true, false):
			if c.has_meta("person") and c.visible:
				c.add_theme_stylebox_override("panel", _U().card(_U().GOLD if c.get_meta("person") == _sel else Color(0, 0, 0, 0), 8, 6.0).get_theme_stylebox("panel"))
	_fill_detail()


# ------------------------------------------------------------------ one person
static func _head(v: Control, text: String) -> void:
	v.add_child(_U().spacer(0, 4, false))
	v.add_child(_lbl(LazyFx.g("Lang").upper(_t(text)), 14, _U().GOLD, true))


static func _line(v: Control, text: String, size := 14, col = null) -> void:
	v.add_child(_lbl(text, size, _U().TEXT if col == null else col, false, true))


static func _fill_detail() -> void:
	if not is_instance_valid(_det_box):
		return
	_clear(_det_box)
	var e := entry(_sel)
	var out = _U().vbox(8)
	_det_box.add_child(out)
	if not _hist.is_empty():
		var bk = _U().chip("◀ Geri", false, func():
			show_person(String(_hist.pop_back()), true))
		bk.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		out.add_child(bk)
	if e.is_empty():
		out.add_child(_lbl(_t("Listeden birini seç."), 16, _U().MUTED))
		return
	var sc = ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	out.add_child(sc)
	var mg = MarginContainer.new()
	mg.add_theme_constant_override("margin_right", 12)
	mg.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(mg)
	var v = _U().vbox(6)
	mg.add_child(v)
	_facts(v, e)
	_feelings(v, e)
	_relations_box(v, e)
	_jutsu_box(v, e)
	_crimes_box(v, e)
	_history_box(v, e)


static func _facts(v: Control, e: Dictionary) -> void:
	var top = _U().hbox(16)
	v.add_child(top)
	top.add_child(_portrait(e, 150))
	var tv = _U().vbox(3)
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tv.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	top.add_child(tv)
	tv.add_child(_lbl(String(e["name"]), 23, _U().TEXT, true, true))
	if e["alias"] != "":
		_line(tv, "«%s»" % _t(e["alias"]), 15, _U().ACCENT.lightened(0.35))
	_line(tv, "%s  •  %s" % [_rank_label(e), _vname(e["village"])], 15)
	_line(tv, _clan_label(e["clan"]) + (_clan_place(e)), 14, _U().MUTED)
	_line(tv, _state_label(e["state"]) + _death_note(e), 14, _state_color(e["state"]))
	_line(tv, ("★ " + _t("Tanışıyorsunuz")) if e["known"] else _t("Henüz tanışmadınız"), 14, _U().GOLD if e["known"] else _U().MUTED)
	var facts: Array = []
	if _has_age(e):
		facts.append(_t("%d yaşında") % int(e["age"]))
	if int(e["lv"]) > 0:
		facts.append(_t("Güç %d") % int(e["lv"]))
	if not e["els"].is_empty():
		facts.append(_t("Doğası: %s") % ", ".join(e["els"].map(func(x): return _t(Menus._el_name(String(x))))))
	if not facts.is_empty():
		_line(v, "  •  ".join(facts), 15)
	if e["p"].is_empty() and not e["fr"].is_empty() and int(e["lv"]) > 0 and not e["fr"].has("pupil_lv"):
		_line(v, _t("Gücü seninkine göre hesaplanır; kendi kayıtlı gücü yok."), 12, _U().MUTED)
	var ey := _eye_text(e)
	if ey != "":
		_line(v, _t("Gözleri: %s") % ey)
	if e["beast"] != "":
		_line(v, _t("Jinchūriki: %s") % _t(_beast_name(e["beast"])), 14, Color(1, 0.6, 0.35))
	for bid in _dict(Game.profile.get("beasts")):   # beasts controlled by eye, not sealed inside
		if e["state"] != "dead" and not e["p"].is_empty() and String(_dict(Game.profile["beasts"][bid]).get("ctrl_by", "")) == e["key"]:
			_line(v, _t("Gözleriyle emrinde tuttuğu canavar: %s") % _t(_beast_name(bid)), 14, Color(1, 0.6, 0.35))
	if e["weapon"] != "":
		_line(v, _t("Efsanevi silahı: %s") % _t(_weapon_name(e["weapon"])))
	var pth := String(e["p"].get("path", ""))
	if WorldPeople.PATHS.has(pth):
		_line(v, _t("Yolu: %s") % _t(String(WorldPeople.PATHS[pth]["name"])))
	if _aka().has(e["key"]):
		_line(v, _t("Akatsuki üyesi") + ((" — " + _t("lider")) if String(_dict(Game.profile.get("aka")).get("leader", "")) == e["key"] else ""), 14, _U().BAD)
	if e["p"].has("loyalty") and e["state"] in ["alive", "missing"]:
		_line(v, _t("Köyüne bağlılığı: %d / 100") % int(e["p"]["loyalty"]))
	if _live_world(e):
		_line(v, "“%s”" % _t(WorldDay.dream_line(e["p"])), 14, _U().CREAM)


## Safe to ask the game's own "what does this person think" code (it creates missing tables when the world is not set up yet)
static func _live_world(e: Dictionary) -> bool:
	var d := _dict(Game.profile.get("world_people"))
	return not e["p"].is_empty() and e["state"] != "dead" and int(d.get("sig_clean", 0)) >= 1 and d.has("kids")


static func _aka() -> Array:
	var a := _dict(Game.profile.get("aka"))
	return _arr(a.get("slots")) if String(a.get("leader", "")) != "" else []


static func _clan_place(e: Dictionary) -> String:
	if e["cf"].is_empty():
		return ""
	var m: Dictionary = e["cf"][2]
	return ("  •  " + _t("Klan başı")) if m.get("hd", false) else (("  •  " + _t("Klan büyüğü")) if m.get("el", false) else "")


static func _death_note(e: Dictionary) -> String:
	if e["state"] != "dead":
		return ""
	if not e["cf"].is_empty() and String(e["cf"][2].get("w", "")) != "":
		return ": " + _t(String(e["cf"][2]["w"]))
	if e["p"].get("slain_by_player", false) or (not e["cf"].is_empty() and e["cf"][2].get("by_player", false)):
		return ": " + _t("senin elinden öldü")
	return ""


static func _eye_text(e: Dictionary) -> String:
	if e["p"].get("eye_lost", false):
		return _t("gözlerini kaybetti")
	var ey: Array = e["eye"]
	var k := int(ey[0]) if ey.size() > 0 else 0
	if k <= 0 or k >= EYES.size():
		return ""
	var lv := int(ey[1]) if ey.size() > 1 else 0
	return (_t(EYES[k]) if k == 5 else String(EYES[k])) + ("  (" + _t("%d tomoe") % clampi(lv, 1, 3) + ")" if k == 1 and lv > 0 else "")


static func _feelings(v: Control, e: Dictionary) -> void:
	var F = LazyFx.g("Friends")
	var f: Dictionary = e["fr"]
	var said := {}
	if e["state"] != "dead":
		if _live_world(e):
			said = WorldDay.regard(e["p"])
		elif not e["wf"].is_empty() and int(_dict(Game.profile.get("world_people")).get("sig_clean", 0)) >= 1:
			said = LazyFx.g("WorldFolk").regard(e["wf"])
	var rival: bool = _is_rival(e)
	if f.is_empty() and said.is_empty() and not rival:
		return
	_head(v, "Sana bakışı")
	if not f.is_empty():
		var b := int(f.get("bond", 0))
		var me := _to_me(e)
		_line(v, ((me + "  •  ") if me != "" else "") + _t("Bağınız: %s (%d)") % [_t(F.level_name(b)), b], 14, F.level_color(b))
		if F.TRAITS.has(String(f.get("trait", ""))):
			_line(v, _t("Kişilik: ") + _t(String(F.TRAITS[f["trait"]]["desc"])), 13, _U().MUTED)
	if rival:
		_line(v, _t("Senin rakibin"), 14, _U().BAD)
	if not said.is_empty():
		var w: String = {"nefret": "Senden nefret ediyor", "minnet": "Sana minnettar", "kage": "Kage'si olarak sana saygı duyuyor", "yabanci": "Seni yabancı köyden biri olarak görüyor",
			"ust": "Seni üstü olarak görüyor", "ast": "Seni astı olarak görüyor", "denk": "Seni dengi olarak görüyor"}.get(String(said.get("k", "")), "")
		if w != "":
			_line(v, _t(w), 14, _U().BAD if said["k"] == "nefret" else (_U().GOOD if said["k"] == "minnet" else _U().TEXT))
		_line(v, "“%s”" % _t(String(said.get("line", ""))), 14, _U().CREAM)


## The rival record only stores a name, so it counts only when exactly one person who could be meant has it
static func _is_rival(e: Dictionary) -> bool:
	var r := _dict(Game.profile.get("rival"))
	if not r.get("active", false) or String(r.get("name", "")) != e["name"]:
		return false
	var n := 0
	for k in _ents:
		if _ents[k]["name"] == e["name"]:
			n += 1
	return n == 1


# ------------------------------------------------------------------ relationships
## [label, key ("" = the game keeps only the name), name, note]; everything here is written in somebody's record
static func relations(e: Dictionary) -> Array:
	var o: Array = []
	var seen := {}
	var put = func(label: String, key: String, note := "") -> void:
		var q := entry(key)
		if q.is_empty() or q["key"] == e["key"] or seen.has(label + q["key"]):
			return
		seen[label + q["key"]] = true
		seen["n:" + String(q["name"])] = true
		o.append([label, q["key"], q["name"], note])
	var child = func(fem: bool) -> String: return "Kızı" if fem else "Oğlu"
	var parent = func(fem: bool) -> String: return "Annesi" if fem else "Babası"
	var p: Dictionary = e["p"]
	if not p.is_empty():
		_world_ties(e, put, child, parent)
	if not e["cf"].is_empty():
		var vid: String = e["cf"][0]
		var clan: String = e["cf"][1]
		var m: Dictionary = e["cf"][2]
		var ms := _dict(Game.profile["clan_folk"][vid][clan].get("m"))
		if String(m.get("s", "")) != "":
			put.call("Eşi", _clan_key(vid, clan, m["s"]))
		var ps := _arr(m.get("p"))
		for x in ps:
			put.call(parent.call(bool(_dict(ms.get(x)).get("f", false))), _clan_key(vid, clan, x))
		for id in ms:
			var q: Dictionary = ms[id]
			var qp := _arr(q.get("p"))
			if m["id"] in qp:
				put.call(child.call(bool(q.get("f", false))), _clan_key(vid, clan, id))
			elif String(id) != String(m["id"]) and ps.any(func(x): return x in qp):
				put.call("Kardeşi", _clan_key(vid, clan, id))
	if not e["wf"].is_empty() and String(e["wf"].get("kin", "")) != "":
		var k := String(e["wf"]["kin"])
		put.call(child.call(bool(_dict(_people().get(k)).get("female", false))) if String(e["wf"].get("rel", "")) == "parent" else "Kardeşi", k)
	if not e["kid"].is_empty():
		put.call("Babası", String(e["kid"].get("fa", "")))
		put.call("Annesi", String(e["kid"].get("mo", "")))
		var ks: Dictionary = Game.profile["world_people"]["kids"]
		for id in ks:
			if ks[id].get("fa") == e["kid"].get("fa") and ks[id].get("mo") == e["kid"].get("mo"):
				put.call("Kardeşi", "k:" + String(id))
	var f: Dictionary = e["fr"]
	if not f.is_empty():
		put.call("Ebeveyni", "f:" + String(f.get("parent_fid", "")))
		for x in _arr(f.get("family")):
			var nm := String(x.get("name", ""))
			if nm.ends_with("(sen)"):
				continue   # shown under "how they see you"
			if not seen.has("n:" + nm):   # not already linked through the world record
				o.append([String(x.get("rel", "")), "", nm, _t("Yaşıyor") if x.get("alive", true) else _t("Ölmüş")])
		if e["state"] == "dead" and String(f.get("killer_name", "")) != "":
			var kb := entry("b:%d" % int(f.get("killer", -1)))
			if kb.is_empty():
				o.append(["Katili", "", String(f["killer_name"]), ""])
			else:
				put.call("Katili", kb["key"])
	if String(e["b"].get("kin_victim", "")) != "" and e["b"].get("kin_victim") is String:
		put.call("Öldürdüğü yakının" if entry("f:" + String(e["b"]["kin_victim"])).get("state", "") == "dead" else "Saldırdığı yakının", "f:" + String(e["b"]["kin_victim"]))
	return o


static func _world_ties(e: Dictionary, put: Callable, child: Callable, parent: Callable) -> void:
	var p: Dictionary = e["p"]
	var id := String(e["key"])
	var ps := _people()
	put.call("Eşi", String(p.get("spouse", "")))
	for x in _arr(p.get("parents")):
		var q := _dict(ps.get(String(x)))
		put.call(parent.call(bool(q.get("female", false))), String(x))
		for s in _arr(q.get("children")):
			put.call("Kardeşi", String(s))
	for x in _arr(p.get("children")):
		put.call(child.call(bool(_dict(ps.get(String(x))).get("female", false))), String(x))
	var ks := _dict(Game.profile["world_people"].get("kids"))
	for k in ks:
		if id in [String(ks[k].get("fa", "")), String(ks[k].get("mo", ""))]:
			put.call(child.call(bool(ks[k].get("female", false))), "k:" + String(k))
	var wf := _dict(Game.profile.get("world_folk"))
	for vid in wf:
		for c in wf[vid]:
			var w: Dictionary = wf[vid][c]
			if String(w.get("kin", "")) == id:
				put.call(parent.call(bool(w.get("f", false))) if String(w.get("rel", "")) == "parent" else "Kardeşi", "v:%s:%s" % [vid, c])
	put.call("En yakını", String(p.get("close", "")))
	put.call("Hocası", String(p.get("sensei", "")))
	put.call("Eski hocası", String(p.get("sensei_old", "")))
	for x in _arr(p.get("students")):
		put.call("Öğrencisi", String(x))
	put.call("Rakibi", String(p.get("rival", "")))
	for x in ps:
		if String(ps[x].get("sensei_old", "")) == id:
			put.call("Eski öğrencisi", String(x))
		if String(ps[x].get("rival", "")) == id and String(p.get("rival", "")) != String(x):
			put.call("Onu rakip gören", String(x))
	var foe := String(p.get("vendetta", p.get("foe_of_player", "")))
	if foe != "":
		for x in ps:
			if ps[x].get("slain_by_player", false) and String(ps[x].get("name", "")) == foe:
				put.call("Senin öldürdüğün yakını", String(x))
	var sl := _aka()
	var at := sl.find(id)
	if at >= 0:
		var mate := at + 1 if at % 2 == 0 else at - 1
		if mate < sl.size():
			put.call("Akatsuki ortağı", String(sl[mate]))
	var ms := _dict(p.get("mates"))
	var ids: Array = ms.keys()
	ids.sort_custom(func(a, b): return int(ms[a]) > int(ms[b]) if int(ms[a]) != int(ms[b]) else String(a) < String(b))
	for x in ids:
		put.call("Görev arkadaşı", String(x), _t("birlikte görev: %d") % int(ms[x]))


static func _relations_box(v: Control, e: Dictionary) -> void:
	var rs := relations(e)
	_head(v, "İlişkileri")
	if rs.is_empty():
		_line(v, _t("Kayıtlı bir ilişkisi yok."), 13, _U().MUTED)
	for r in rs:
		var txt := "%s:  %s" % [_t(r[0]), r[2]]
		var q := entry(r[1]) if r[1] != "" else {}
		if r[3] != "":
			txt += "  •  " + r[3]
		if q.is_empty():
			_line(v, "   " + txt, 14, _U().MUTED)
			continue
		if q["state"] != "alive":
			txt += "  •  " + _state_label(q["state"])
		var key := String(r[1])
		var b = _U().chip("", false, func(): show_person(key))
		b.auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED
		b.text = txt + "  ▸"
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.clip_text = true
		b.tooltip_text = txt
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		if q["state"] == "dead":
			b.add_theme_color_override("font_color", DEAD)
		v.add_child(b)


# ------------------------------------------------------------------ jutsu, crimes, life
static func jutsu_of(e: Dictionary) -> Array:
	var js: Array = _arr(e["p"].get("jutsu")).duplicate()
	if js.is_empty():
		js = _arr(e["b"].get("jutsu")).duplicate()
	for j in _arr(e["fr"].get("taught")) + (["shousen"] if e["fr"].get("medic", false) else []):
		if not j in js:
			js.append(j)
	return js.filter(func(j): return Data.jutsu.has(String(j)))


static func _jutsu_box(v: Control, e: Dictionary) -> void:
	var js := jutsu_of(e)
	if js.is_empty() and int(e["rank"]) == RANK_CIV:
		return
	_head(v, "Jutsuları")
	if js.is_empty():
		_line(v, _t("Kayıtlı bir jutsusu yok."), 13, _U().MUTED)
		return
	var fl = HFlowContainer.new()
	fl.add_theme_constant_override("h_separation", 6)
	fl.add_theme_constant_override("v_separation", 6)
	v.add_child(fl)
	for id in js:
		var j: Dictionary = Data.jutsu[String(id)]
		var col: Color = _U().ELEMENT_COLORS.get(String(j.get("element", "")), _U().TEXT)
		var pc = PanelContainer.new()
		pc.add_theme_stylebox_override("panel", _U()._box(Color(col, 0.12), Color(col, 0.45), 1, 6, 6))
		pc.tooltip_text = _t(String(j.get("desc", "")))
		var rk := String(j.get("canon_rank", ""))
		var l := _lbl(LazyFx.g("JutsuNames").of(String(id), j) + ("  [%s]" % rk if rk != "" else ""), 13, _U().TEXT)
		l.text_overrun_behavior = TextServer.OVERRUN_NO_TRIMMING
		pc.add_child(l)
		fl.add_child(pc)


static func _crimes_box(v: Control, e: Dictionary) -> void:
	var b: Dictionary = e["b"]
	var cr: Array = _arr(b.get("crimes")).duplicate()
	for c in _arr(e["p"].get("crimes")):
		if not c in cr:
			cr.append(c)
	if b.is_empty() and cr.is_empty():
		return
	_head(v, "Bingo Kitabı" if not b.is_empty() else "Suçları")
	if not b.is_empty():
		var s := _t("%s-rütbe  •  Ödül: %d Ryō") % [String(b.get("rank", "?")), int(b.get("bounty", 0))]
		_line(v, s + ("" if String(b.get("status", "")) == "alive" else "  •  " + _t("Kaydı kapandı")), 14, _U().BAD)
	for c in cr:
		_line(v, "•  " + _t(String(c)), 13)


static func _history_box(v: Control, e: Dictionary) -> void:
	var lg: Array = _arr(e["p"].get("log")).duplicate()
	for x in _arr(e["fr"].get("log")):
		if not x in lg:
			lg.append(x)
	if lg.is_empty():
		return
	_head(v, "Hayatı")
	lg.reverse()   # newest first
	for x in lg:
		_line(v, "•  " + _t(String(x)), 13)


# ------------------------------------------------------------------ portraits (shot by FamilyTab from the person's own 3D model)
## Recorded appearance, always from a copy; {} when the game keeps none (clan residents are dressed anew at every visit)
static func look_of(e: Dictionary) -> Dictionary:
	if not e["fr"].is_empty():
		return LazyFx.g("Friends").look_of(e["fr"].duplicate(true))
	if e["p"].has("look"):
		return WorldPeople.look_of(e["p"].duplicate(true))
	if e["b"].has("look"):
		return Missions._bb_look(e["b"].duplicate(true))
	if e["wf"].has("look"):
		return LazyFx.g("WorldFolk").dress(e["wf"].duplicate(true))["look_extra"]
	return {}


static func _portrait(e: Dictionary, sz: int) -> Control:
	var frame = Panel.new()
	frame.custom_minimum_size = Vector2(sz, sz)
	frame.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var ring: StyleBoxFlat = _U()._box(Color(0.03, 0.027, 0.025, 0.9), Color(_state_color(e["state"]) if e["state"] != "alive" else _U().GOLD, 0.75), 2, 0, 0)
	ring.set_corner_radius_all(sz / 2)
	ring.corner_detail = 20
	frame.add_theme_stylebox_override("panel", ring)
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var ic: Control = LazyFx.g("Icons").view("person", sz * 0.5, Color(_U().MUTED, 0.6))
	ic.position = Vector2(sz, sz) * 0.25
	frame.add_child(ic)
	var src: Dictionary = {}
	for k in ["fr", "p", "b", "wf"]:
		if e[k].has("look"):
			src = e[k]["look"]
			break
	if src.is_empty():
		return frame
	var tr = TextureRect.new()
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	tr.set_anchors_preset(Control.PRESET_FULL_RECT)
	tr.offset_left = 2; tr.offset_top = 2; tr.offset_right = -2; tr.offset_bottom = -2
	tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if e["state"] == "dead":
		tr.modulate = Color(0.55, 0.55, 0.55)
	frame.add_child(tr)
	var fk := "%s|%d|%d|%d" % [e["key"], int(e["rank"]), int(e["age"]), str(src).hash()]
	tr.set_meta("icon", ic)
	if _faces.has(fk):
		_set_face(tr, _faces[fk])
	else:
		var job := [tr, String(e["key"]), fk]
		if sz > 100:
			_queue.push_front(job)   # the open page before the list
		else:
			_queue.append(job)
		_pump()
	return frame


static func _set_face(tr: TextureRect, tex: Texture2D) -> void:
	tr.texture = tex
	tr.get_meta("icon").visible = false


## One at a time; portraits of a page that has been turned meanwhile are skipped
static func _pump() -> void:
	if _busy:
		return
	_busy = true
	while not _queue.is_empty():
		await RenderingServer.frame_post_draw
		if _queue.is_empty():
			break
		var q: Array = _queue.pop_front()
		if not is_instance_valid(q[0]) or not q[0].is_visible_in_tree():
			continue
		if not _faces.has(q[2]):
			var e := entry(q[1])
			if e.is_empty():
				continue
			var tex = await LazyFx.g("FamilyTab")._shoot(look_of(e))
			if tex == null:
				continue
			if _faces.size() >= FACE_CACHE:
				_faces.erase(_faces.keys()[0])
			_faces[q[2]] = tex
		if is_instance_valid(q[0]):
			_set_face(q[0], _faces[q[2]])
	_busy = false
