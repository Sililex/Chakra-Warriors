extends RefCounted
## Eski karakterlerin izi (2026-12-30 oyuncu önerisi fkr4.png): bütün kayıtlardaki ve silinen / soyu biten karakterlerin özeti yeni oyunun
## dünyasında hatırlanır: köylüler anlatır. Yaratma ekranında akraba seçilirse insanlar seni onun yakını olarak tanır.
const BAG := ["", "cocuk", "kardes", "torun", "yegen"]
const BAG_AD := {"": "Akraba değilim", "cocuk": "Çocuğu", "kardes": "Kardeşi", "torun": "Torunu", "yegen": "Yeğeni"}
const BAG_SOZ := {"cocuk": "çocuğusun", "kardes": "kardeşisin", "torun": "torunusun", "yegen": "yeğenisin"}
const EN_COK := 24


static func L():
	return LazyFx.g("Lang")


static func _yol() -> String:
	return Game.save_dir() + "/atalar.json"


static func _oku() -> Array:
	var d = JSON.parse_string(FileAccess.get_file_as_string(_yol())) if FileAccess.file_exists(_yol()) else null
	return d if d is Array else []


static func ozet(p: Dictionary) -> Dictionary:
	var f: Dictionary = p.get("flags", {}) if p.get("flags") is Dictionary else {}
	return {"ad": String(p.get("name", "")), "klan": String(p.get("clan", "none")), "koy": String(p.get("village", "konoha")), "guc": int(p.get("level", 1)),
		"rutbe": int(p.get("rank", 0)), "kage": not str(f.get("kage", "")) in ["", "false", "<null>"], "kacak": bool(f.get("rogue", false)), "cins": String(p.get("gender", "m"))}


static func anilir(a: Dictionary) -> bool:
	return String(a.get("ad", "")) != "" and (bool(a.get("kage", false)) or bool(a.get("kacak", false)) or int(a.get("rutbe", 0)) >= 2 or int(a.get("guc", 1)) >= 60)


## Silinen kayıt ya da soyu geçen / ölen karakter deftere yazılır
static func yaz(p: Dictionary) -> void:
	var a := ozet(p)
	if not anilir(a):
		return
	var l := _oku().filter(func(x): return x is Dictionary and not (String(x.get("ad", "")) == a["ad"] and String(x.get("klan", "")) == a["klan"]))
	l.push_front(a)
	var f := FileAccess.open(_yol(), FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(l.slice(0, EN_COK)))


## Yeni oyunda anılacaklar: defter + öbür kayıt yuvaları (haric: bu yuva)
static func liste(haric := -1) -> Array:
	var out := []
	var gor := {}
	var ham := []
	for f in DirAccess.get_files_at(Game.save_dir()):
		var n := f.trim_prefix("save_").trim_suffix(".json")
		if f.begins_with("save_") and f.ends_with(".json") and n.is_valid_int() and int(n) != haric:
			var d = Game._slot_data(int(n))
			if d is Dictionary:
				ham.append(ozet(d))
	for a in ham + _oku():
		var k := "%s|%s" % [a.get("ad", ""), a.get("klan", "")]
		if a is Dictionary and anilir(a) and not gor.has(k):
			gor[k] = true
			out.append(a)
	out.sort_custom(func(x, y): return int(x["guc"]) > int(y["guc"]))
	return out.slice(0, 8)


## Yeni oyun başlarken: dünya bu kişileri tanır; akraba seçildiyse ününden pay kalır
static func basla(haric: int, ata: String, bag: String) -> void:
	var l := liste(haric)
	for a in l:
		if bag != "" and String(a["ad"]) == ata:
			a["bag"] = bag
			var koy := String(a["koy"])
			Missions._rep(koy, (-10 if a["kacak"] else 20 if a["kage"] else 10))
	Game.profile["atalar"] = l


static func _is(a: Dictionary) -> String:
	return L().t("Bu köyün Kage'siydi." if a["kage"] else "Bingo Kitabı'ndaydı; adını fısıldayarak söylerlerdi." if a["kacak"] else "Çok güçlü bir ninjaydı." if int(a["guc"]) >= 150 else "Köyün gururuydu.")


## Köylünün sözü: vid'de yaşamış eski karakter ("" = yok)
static func soz(vid: String) -> String:
	var l: Array = (Game.profile.get("atalar", []) as Array).filter(func(a): return String(a.get("koy", "")) == vid)
	if l.is_empty():
		return ""
	var a: Dictionary = l.pick_random()
	if a.has("bag"):
		return L().t("%s: %s'nin %s. Bunu bilmeyen yok burada.") % [String(Game.profile.get("name", "")), String(a["ad"]), L().t(String(BAG_SOZ[a["bag"]]))]
	return L().t("%s adını duydun mu? %s") % [String(a["ad"]), _is(a)]
