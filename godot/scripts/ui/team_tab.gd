extends RefCounted
## Tab > Takım: takımındakiler, öğrencilerin ve çağırabileceğin ninjalar; kim neyde iyi, hangi jutsuları biliyor (Discord 2026-12-14).
## Gösterilen teknikler kişinin dövüşte gerçekten kullandıklarıdır (Friends.arch, kayıtlı).

const SKILLS := [["tai", "Taijutsu"], ["nin", "Ninjutsu"], ["gen", "Genjutsu"], ["med", "Şifa"], ["fuin", "Mühür / çağırma"]]
const CAT := {"taijutsu": "tai", "kenjutsu": "tai", "bukijutsu": "tai", "genjutsu": "gen", "dojutsu": "gen", "medical": "med",
	"fuinjutsu": "fuin", "summoning": "fuin", "space_time": "fuin"}   # geri kalan (doğa, kan bağı, klan tekniği) ninjutsu
const ROLE := {"tai": "Ön saf (yakın dövüş)", "nin": "Hasar (ninjutsu)", "gen": "Kontrol (genjutsu)", "med": "Şifacı", "fuin": "Destek (mühür)"}
const RANK_W := {"E": 1.0, "D": 1.5, "C": 2.0, "B": 3.0, "A": 4.0, "S": 5.0}


static func T(s: String) -> String:
	return LazyFx.g("Lang").t(s)


## {lv, jutsu: [id], sk: {tai, nin, gen, med, fuin: 0..100}, role}
static func sheet(f: Dictionary) -> Dictionary:
	var a: Dictionary = LazyFx.g("Friends").arch(f)
	var lv := int(a.get("level", 5))
	var w := {"tai": 1.5, "nin": 0.0, "gen": 0.0, "med": 0.0, "fuin": 0.0}   # her ninja temel taijutsu bilir
	var js: Array = (a.get("jutsu", []) as Array).filter(func(x): return Data.jutsu.has(x))
	for id in js:
		var j: Dictionary = Data.jutsu[id]
		var k: String = CAT.get(String(j.get("category", "")), "nin")
		w[k] += float(RANK_W.get(String(j.get("canon_rank", "")), 2.0))
	if a.get("medic", false):
		w["med"] += 4.0
	var base := clampf(lv / 100.0, 0.08, 1.0)
	var sk := {}
	var role := "tai"
	for k in w:
		sk[k] = int(round(100.0 * base * clampf(float(w[k]) / 8.0, 0.0, 1.0)))
		if float(w[k]) > float(w[role]):
			role = k
	if a.get("medic", false):
		role = "med"
	return {"lv": lv, "jutsu": js, "sk": sk, "role": role, "element": String(a.get("element", ""))}


static func build(_main: Node, body: Control) -> void:
	var U = LazyFx.g("UI")
	var F = LazyFx.g("Friends")
	var sc := ScrollContainer.new()
	sc.set_anchors_preset(Control.PRESET_FULL_RECT)
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	body.add_child(sc)
	var col = U.vbox(12)
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(col)
	var fs: Dictionary = F.all()
	var party: Array = F.party_ids()
	var pup: Array = fs.keys().filter(func(i): return fs[i].get("pupil", false) and String(fs[i].get("status", "")) == "" and not i in party)
	var rest: Array = fs.keys().filter(func(i): return bool(fs[i].get("ninja", false)) and String(fs[i].get("status", "")) == "" and not i in party and not i in pup and int(fs[i].get("bond", 0)) > 0)
	rest.sort_custom(func(x, y): return int(fs[x].get("bond", 0)) > int(fs[y].get("bond", 0)))
	if party.is_empty() and pup.is_empty() and rest.is_empty():
		col.add_child(U.label(T("Henüz tanıdığın bir ninja yok. Köyde ninjalarla tanış; takımına alabileceklerin burada becerileriyle görünür."), 17, U.MUTED))
		return
	if not party.is_empty():
		var have := {}
		for i in party:
			have[sheet(fs[i])["role"]] = true
		var miss: Array = ["tai", "gen", "med"].filter(func(r): return not have.has(r)).map(func(r): return T(ROLE[r]))
		col.add_child(U.label(T("Takım dengeli: ön saf, kontrol ve şifacı var.") if miss.is_empty() else T("Takımında eksik: %s") % ", ".join(miss), 16, U.GOOD if miss.is_empty() else U.GOLD))
	col.add_child(LazyFx.g("TakimDuzen").secici())
	for g in [["Takımın", party], ["Öğrencilerin", pup], ["Tanıdığın ninjalar", rest.slice(0, 24)]]:
		if (g[1] as Array).is_empty():
			continue
		col.add_child(U.label(T(g[0]), 20, U.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true))
		for i in g[1]:
			col.add_child(_card(fs[i]))


static func _card(f: Dictionary) -> Control:
	var U = LazyFx.g("UI")
	var s := sheet(f)
	var card = U.card(U.ACCENT if f.get("party", false) else Color(1, 1, 1, 0.12))
	var h = U.hbox(26)
	card.add_child(h)
	var l = U.vbox(4)
	l.custom_minimum_size = Vector2(300, 0)
	h.add_child(l)
	l.add_child(U.label(String(f["name"]), 20, U.CREAM, HORIZONTAL_ALIGNMENT_LEFT, true))
	l.add_child(U.label("%s  •  %s" % [T(LazyFx.g("Friends").rank_label(f)), T("Güç %d") % int(s["lv"])], 14, U.MUTED))
	l.add_child(U.label(T(ROLE[s["role"]]), 16, U.GOLD))
	var m = U.vbox(3)
	h.add_child(m)
	for k in SKILLS:
		var r = U.hbox(10)
		var n = U.label(T(k[1]), 13, U.TEXT)
		n.custom_minimum_size = Vector2(130, 0)
		r.add_child(n)
		var b = U.bar(Color(0.95, 0.6, 0.25), 190, 7)
		b.max_value = 100
		b.value = int(s["sk"][k[0]])
		b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		r.add_child(b)
		r.add_child(U.label(str(int(s["sk"][k[0]])), 13, U.MUTED))
		m.add_child(r)
	var jv = U.vbox(3)
	jv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(jv)
	jv.add_child(U.label(T("Bildiği jutsular"), 13, U.GOLD))
	for id in s["jutsu"]:
		var j: Dictionary = Data.jutsu[id]
		var jl = U.label("%s  [%s]" % [String(j.get("name", id)), String(j.get("canon_rank", "?"))], 14, U.TEXT)
		jl.tooltip_text = T(String(j.get("desc", "")))
		jl.mouse_filter = Control.MOUSE_FILTER_PASS
		jv.add_child(jl)
	if (s["jutsu"] as Array).is_empty():
		jv.add_child(U.label(T("Yalnız taijutsu"), 14, U.MUTED))
	return card
