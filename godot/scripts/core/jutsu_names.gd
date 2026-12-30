extends RefCounted
## FORK: English jutsu names (Settings > Game > "Jutsu names"). Display only: Data.jutsu "name" / "name_en" stay untouched,
## because combat code classifies jutsu by those strings. Only active while the game language is English.
## Menus and the HUD ask by id (of / short_of); every other text goes through Lang, which gets the names as extra entries.

const SETTING := "jutsu_en"

## Display fixes for names that are wrong, untranslated or shared by two jutsu in the upstream data
const FIXES := {
	"raiton_nagashi": "Lightning Release: Chidori Current",
	"iburi_kemuri_tai": "Iburi Clan: Smoke Body",
	"iburi_ibushimi": "Smoke Infiltration Technique",
	"hoshigaki_same": "Water Release: Five Feeding Sharks",
	"sarutobi_shuriken_tajuu": "Mass Shuriken Shadow Clone Technique",
	"cho_garoga": "Super Double Wolf Fang",
	"gatenga": "Rolling Fang",
	"ooiga_gatenga": "Great Wolf Rolling Fang",
	"inuzuka_santoro": "Human-Beast Combination Transformation: Triple-Headed Wolf",
	"jugo_balta_kol": "Axe Arm",
	"chidori_jinrai": "Chidori: Thunderclap",
	"doton_domu": "Earth Release: Earth Spear",
}

## One-word jutsu names that are also people, squads, weapons or hand seals: never swapped in free text (menus still do, by id)
const AMBIGUOUS := ["Raiden", "Kagerō", "Utakata", "Tsukikage", "Ido", "Kai", "Hana", "Sen", "Ryū", "Karura", "Suzaku", "Hiruko", "Goemon",
	"Tora", "Tori", "I", "Mi", "Tatsu"]

## Element names, by game id (labels) and by Japanese word (texts)
const ELEMENTS := {"katon": "Fire", "suiton": "Water", "fuuton": "Wind", "raiton": "Lightning", "doton": "Earth", "mokuton": "Wood", "hyoton": "Ice",
	"yoton": "Lava", "futton": "Boil", "ranton": "Storm", "bakuton": "Explosion", "jinton": "Dust", "shakuton": "Scorch", "jiton": "Magnet",
	"shoton": "Crystal", "koton": "Steel", "taiton": "Typhoon", "meiton": "Dark", "jinton_swift": "Swift", "deiton": "Mud"}
const EL_WORDS := {"Katon": "Fire", "Suiton": "Water", "Fūton": "Wind", "Raiton": "Lightning", "Doton": "Earth", "Mokuton": "Wood", "Hyōton": "Ice",
	"Yōton": "Lava", "Futton": "Boil", "Ranton": "Storm", "Bakuton": "Explosion", "Jinton": "Dust", "Shakuton": "Scorch", "Jiton": "Magnet",
	"Shōton": "Crystal", "Kōton": "Steel", "Taiton": "Typhoon", "Meiton": "Dark", "Deiton": "Mud"}

static var _el_texts := {}      # dictionary name -> {key: rewritten text}, worked out once
static var _el_templates := {}  # source template -> [upstream text, rewritten text]
static var _el_rx: RegEx
static var _gloss := {}
static var _old := {}   # dictionary name -> {key: previous value, or null if the key is ours}


static func on() -> bool:
	var ml = Engine.get_main_loop()
	var gm = ml.root.get_node_or_null("Game") if ml is SceneTree else null
	return gm != null and bool(gm.settings.get(SETTING, true)) and Lang.is_en()


## English name of a jutsu; "" if there is none
static func english(id: String, j: Dictionary) -> String:
	if FIXES.has(id):
		return FIXES[id]
	if j.has("virtual"):   # eye / beast slot abilities: their brackets say which eye, not what the name means
		return ""
	var e := String(j.get("name_en", ""))
	if e != "":
		return e
	# upstream's extra techniques have only "Romaji (gloss)": the translated gloss is the English name
	if not _gloss.has(id):
		var nm := String(j.get("name", ""))
		var tr := Lang.t(nm)
		var a := tr.find(" (")
		var g := tr.substr(a + 2).trim_suffix(")") if tr != nm and a > 0 and tr.ends_with(")") else ""
		if g == "":
			return ""
		_gloss[id] = g   # kept: once the names are swapped in, the translation no longer has the brackets
	return _gloss[id]


## Name to show in menus: English when the option is on, otherwise the original
static func of(id: String, j: Dictionary, def := "") -> String:
	var nm := String(j.get("name", def if def != "" else id))
	if not on():
		return nm
	var e := english(id, j)
	return e if e != "" else nm


## Without the "Fire Release:" part, for small tiles
static func short_of(id: String, j: Dictionary, def := "") -> String:
	return of(id, j, def).split(":")[-1].split("(")[0].strip_edges()


## Element label by id: "Fire" when the option is on, otherwise the given original
static func element(id: String, original: String) -> String:
	return String(ELEMENTS[id]) if ELEMENTS.has(id) and on() else original


## Element words inside an English text: "Doton jutsu" -> "Earth jutsu", "with Mokuton" -> "with Wood Release",
## "earth (Doton)" -> "earth", "Ranton (Storm)" -> "Storm"
static func element_text(s: String) -> String:
	if not s.contains("ton"):
		return s
	if _el_rx == null:
		var w := "|".join(EL_WORDS.keys())
		_el_rx = RegEx.create_from_string("(?<![\\p{L}])(" + w + ")(?![\\p{L}])(?: \\(([^()]*)\\))?((?:(?:, | and )(?:" + w + "))* (?:jutsu|natures?|heart|mastery|power)(?![\\p{L}]))?")
	var out := ""
	var pos := 0
	while pos <= s.length():
		var m := _el_rx.search(s, pos)
		if m == null:
			break
		var a := m.get_start(1)
		var b := m.get_end(1)
		var en := String(EL_WORDS[m.get_string(1)])
		if en == "Dust" and (s.contains("Swift") or s.contains("Speed")):   # two natures are both written "Jinton"
			en = "Swift"
		var before := s.substr(pos, a - pos)
		var g := m.get_string(2)
		var whole := a == 0 and m.get_end() == s.length()
		if before.to_lower().ends_with(en.to_lower() + " (") and s.substr(b, 1) == ")":
			out += before.trim_suffix(" (")
			pos = b + 1
			continue
		out += before
		if whole and g != "":
			out += en + (" (" + g.get_slice(" — ", 1) + ")" if g.contains(" — ") else "")
			b = m.get_end()
		elif whole or m.get_string(3) != "" and g == "":
			out += en
		else:
			out += en + " Release"
			if g == en + " Release":
				b = m.get_end(2) + 1
		pos = b
	out += s.substr(pos)
	for v in ["Earth", "Ice", "Explosion"]:
		out = out.replace(" a " + v + " ", " an " + v + " ")
	return out


static func _scan_elements(lang: Lang) -> void:
	for d in ["exact", "derived", "lower"]:
		var tb: Dictionary = lang.get(d)
		_el_texts[d] = {}
		for k in tb:
			var v := String(tb[k])
			var n := element_text(v)
			if n != v:
				_el_texts[d][k] = n
	for tp in lang.templates:
		var n := element_text(String(tp[1]))
		if n != tp[1]:
			_el_templates[tp[2]] = [tp[1], n]


## Does the search text match either name?
static func matches(id: String, j: Dictionary, q: String) -> bool:
	return _fold(String(j.get("name", id)) + "\n" + english(id, j)).contains(_fold(q))


## Lower case without long-vowel marks: "sozo" finds "Sōzō"
static func _fold(s: String) -> String:
	s = s.to_lower()
	for p in [["ā", "a"], ["ī", "i"], ["ū", "u"], ["ē", "e"], ["ō", "o"]]:
		s = s.replace(p[0], p[1])
	return s


## Called by Lang.apply: puts the names into the translation tables, or takes them out again
static func sync(lang: Lang) -> void:
	for d in _old:
		var tb: Dictionary = lang.get(d)
		for k in _old[d]:
			if _old[d][k] == null:
				tb.erase(k)
			else:
				tb[k] = _old[d][k]
	_old = {}
	for tp in lang.templates:
		if _el_templates.has(tp[2]):
			tp[1] = _el_templates[tp[2]][1 if on() else 0]
	lang._cache.clear()
	lang._pc_cache.clear()
	var ml = Engine.get_main_loop()
	var data = ml.root.get_node_or_null("Data") if ml is SceneTree else null
	if data == null or data.jutsu.is_empty() or not on():
		return
	if _el_texts.is_empty():   # first time: the tables still hold upstream's texts
		_scan_elements(lang)
		for tp in lang.templates:
			if _el_templates.has(tp[2]):
				tp[1] = _el_templates[tp[2]][1]
	for d in _el_texts:
		for k in _el_texts[d]:
			_swap(lang, d, k, _el_texts[d][k])
	for w in EL_WORDS:
		_put(lang, w, EL_WORDS[w])
	var full := {}
	var part := {}   # shortened spellings; "" = two jutsu disagree, leave it alone
	for id in data.jutsu:
		var j = data.jutsu[id]
		if not j is Dictionary or j.has("virtual") or not j.has("name"):
			continue
		var e := english(String(id), j)
		var nm := String(j["name"])
		if e == "" or e == nm:
			continue
		if not full.has(nm):
			full[nm] = e
		for pair in [[nm.split(" (")[0], e.split(" (")[0]], [nm.split(":")[-1].split("(")[0].strip_edges(), e.split(":")[-1].split("(")[0].strip_edges()]]:
			if " " in pair[0] and pair[0] != nm:
				part[pair[0]] = pair[1] if part.get(pair[0], pair[1]) == pair[1] else ""
	for nm in full:
		if not nm in AMBIGUOUS:
			_put(lang, nm, full[nm])
	for nm in part:
		if part[nm] != "" and not full.has(nm) and not lang.exact.has(nm):
			_put(lang, nm, part[nm])


static func _put(lang: Lang, key: String, val: String) -> void:
	_swap(lang, "exact", key, val)
	_swap(lang, "lower", Lang._low(key), val)


static func _swap(lang: Lang, d: String, key: String, val: String) -> void:
	var tb: Dictionary = lang.get(d)
	if not _old.has(d):
		_old[d] = {}
	if not _old[d].has(key):
		_old[d][key] = tb.get(key)
	tb[key] = val


## Generated scroll items keep the name they were created with: rebuild them, then redraw every text on screen
static func refresh() -> void:
	var ml = Engine.get_main_loop()
	var data = ml.root.get_node_or_null("Data") if ml is SceneTree else null
	if data == null:
		return
	for iid in data.items:
		var it = data.items[iid]
		if it is Dictionary and it.has("_auto") and data.jutsu.has(it.get("jutsu", "")):
			it["name"] = Lang.t("Parşömen: %s" % String(data.jutsu[it["jutsu"]]["name"]))
	ml.root.propagate_notification(Node.NOTIFICATION_TRANSLATION_CHANGED)
