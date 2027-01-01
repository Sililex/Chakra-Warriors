extends RefCounted
## TAİJUTSU TARZLARI (2026-12-09, kullanıcı: "bunlar taijutsu tarzı olacak artık, jutsu atma yok"): dövüş tarzlarının silahsız
## komboları saf taijutsu — kombo içinde jutsu / efekt / mermi YOK. Her tarz animedeki karakterin dövüşüne göre (denk gelen yoksa
## kendi tasarımım): gerçek dövüş sanatı kayıtlarından ölçülmüş gövde mekaniği adımları (BodyMech, data/anim/<ad>.json) + tarzın
## gövde kuralı (yılan kıvrımı, ağır, alçak, dik...) + kendi savaş duruşu. Veri: data/anim/tai_styles.json (üretici
## tools/anim/mkstyles.py). Oyuncu ve düşman aynı yol (KeyedCombos.steps / mods / başlangıç / vuruş kancaları buraya döner).

const TemelBM = preload("res://scripts/combat/temel_bm.gd")
static var _d := {}
static var _loaded := false
static var _steps := {}
static var _st := {}


static func _load() -> void:
	if _loaded:
		return
	_loaded = true
	var f := FileAccess.open("res://data/anim/tai_styles.json", FileAccess.READ)
	if f == null:
		return
	var j = JSON.parse_string(f.get_as_text())
	if j is Dictionary:
		_d = j


static func has(id: String) -> bool:
	_load()
	return _d.has(id)


## Son vuruşun sırası (tarzların vuruş sayısı 3-9 arası; tarz değilse eski altılı düzen)
static func son(id: String) -> int:
	return (_d[id]["names"] as Array).size() - 1 if has(id) else 5


## Tarzın temeli: seri / agir / tekme / gures / karsi ("" = tarz değil)
static func temel(id: String) -> String:
	return String(_d[id].get("temel", "")) if has(id) else ""


## Havada sürdürme: çakmadan önceki vuruş sayısı
const HAVA := {"seri": 4, "agir": 1, "tekme": 5, "gures": 2, "karsi": 3}


## hiz: tarzın oynatma çarpanı. En hızlı tarzlar bile insan temposunda kalır: iki vuruş arası en az ~0.29 sn, hız sırası korunur
static func steps(id: String, hiz := 1.0) -> Array:
	if _steps.has(id):
		return _steps[id]
	var out := []
	var ham := 0.0
	var acik := 0.0
	for nm in (_d[id]["names"] as Array):
		var s := TemelBM.measured(String(nm))
		if s.is_empty():
			push_error("Taijutsu adımı yok: " + String(nm))
			return []
		out.append(s if String(nm).begins_with("tai_bar_") or String(nm).begins_with("tai_kapi_") or String(nm).begins_with("tai_juin_") or String(nm).begins_with("tai_mod_") else TemelBM.yay(s, temel(id)))   # Baryon vuruşları kendi temposunda yazıldı
		ham += float(s.get("chain", s["len"])) / hiz
		acik += float(out[-1].get("chain", out[-1]["len"])) / hiz
	ham /= maxf(1.0, out.size())
	acik /= maxf(1.0, out.size())
	var r := (0.22 + 0.7 * ham) / maxf(0.05, acik)
	if not id.begins_with("style_bar_") and not id.begins_with("style_kapi_") and not id.begins_with("style_juin_") and not id.begins_with("style_mod_") and r > 1.02 and TemelBM.tempo and TemelBM.TEMPO.has(temel(id)):
		var k: Array = TemelBM.TEMPO[temel(id)]
		out.clear()
		for nm in (_d[id]["names"] as Array):
			out.append(TemelBM.yay_k(TemelBM.measured(String(nm)), [float(k[0]) * r, minf(float(k[1]) * r, 1.35), float(k[2]) * r]))
	_steps[id] = out
	return out


## Adım değiştiricileri (oyuncu = düşman): knock / stun / launch / heavy; yakın temaslı vuruş (lunge ölçülmüş yaklaşmadan)
static func mods(id: String, i: int) -> Dictionary:
	var m := {"special": "", "knock": 1.0}
	var ms: Array = _d[id].get("mods", [])
	if i < ms.size() and ms[i] is Dictionary:
		m.merge(ms[i], true)
	return m


## Adım başı: el şekli (yumruk / açık avuç / pençe); "blink" adımlarında rakibin arkasına / yanına anlık geçiş (Minato: Hiraishin
## tarzı ışınlanma, bıçak atmadan). Efekt yok.
static func start(id: String, i: int, who: Node3D, ov) -> void:
	var e: Dictionary = _d[id]
	var fs: Array = e.get("fist", [])
	var fv: Array = fs[i] if i < fs.size() else [1.0, 1.0]
	ov.fist = {"Right": float(fv[0]), "Left": float(fv[1])}
	if int(i) in (e.get("blink", []) as Array):
		var K = load("res://scripts/combat/keyed_combos.gd")
		var tg = K._near_foe(who, 9.0)
		if tg == null:
			return
		var away: Vector3 = tg.global_position - who.global_position
		away.y = 0.0
		away = away.normalized() if away.length() > 0.05 else Vector3.FORWARD
		var sd := Vector3.UP.cross(away)
		var off: Vector3 = away * 1.15 if i % 2 == 1 else sd * (1.15 if randf() < 0.5 else -1.15)   # arkasına ya da yanına
		var to: Vector3 = tg.global_position + off
		to.y = Game.ayak_yeri(to)
		who.global_position = to
		if who is CharacterBody3D:
			who.velocity = Vector3.ZERO
		if who is Player:
			who.combat.face_to(tg)
		elif "facing" in who:
			var dd: Vector3 = tg.global_position - to
			who.facing = atan2(-dd.x, -dd.z)
		Sfx.play("whoosh", to + Vector3.UP, 1.4, 0.45)


## Vuruş anı: yalnız tarzın darbe sesi (görsel / alan etkisi yok — temas tepkisi ortak darbe sisteminden)
static func strike(id: String, i: int, who: Node3D, at: Vector3) -> void:
	var snd: Array = _d[id].get("sound", ["punch", 1.0])
	var fin := i >= son(id)
	Sfx.play(String(snd[0]), at, float(snd[1]) * (0.88 if fin else randf_range(0.96, 1.08)), 0.9 if fin else 0.5)


## Savaş duruşu el şekli (PoseOverlay: açık / yumruk)
static func hands(fid: String) -> Dictionary:
	_load()
	var id := "style_" + fid
	if fid.begins_with("bek_"):   # modun sakin bekleyişi / pelerin yürüyüşü: gevşek el
		return {"fist": {"Left": 0.22, "Right": 0.22}}
	if not _d.has(id):
		return {}
	return _d[id].get("hands", {})


## Tarz savaş duruşu: ölçülmüş sekme ritmi + tarzın gövde / kol / ayak yerleşimi (tai_styles.json "stance")
static func stance(fid: String) -> Array:
	var id := "style_" + fid
	if _st.has(id):
		return _st[id]
	if fid.begins_with("bek_"):   # doğrudan kayıt: data/anim/tai_mod_<ad>.json
		_st[id] = TemelBM.measured("tai_mod_" + fid.trim_prefix("bek_")).get("keys", [])
		return _st[id]
	_load()
	if not _d.has(id):
		return []
	var p: Dictionary = _d[id].get("stance", {})
	if p.has("kayit"):   # Blender'da yapılmış bekleyiş döngüsü (Sekiz Kapı)
		_st[id] = TemelBM.measured(p["kayit"]).get("keys", [])
		return _st[id]
	var base := TemelBM.idle_keys()
	var out := []
	var tl := maxf(0.01, float(base[base.size() - 1]["t"]))
	for kk in base:
		var q: Dictionary = kk.duplicate(true)
		var ph := TAU * float(q["t"]) / tl
		var sw: Array = p.get("sway", [0.0, 0.0, 0.0])   # göğüs dönüşü / yana yatma / kalça iniş salınımı
		q["hy"] = float(q.get("hy", -30.0)) + float(p.get("hy", 0.0))
		q["cy"] = float(q.get("cy", -38.0)) + float(p.get("cy", 0.0)) + float(sw[0]) * sin(ph)
		q["rl"] = float(q.get("rl", 0.0)) + float(sw[1]) * sin(ph - 1.0)
		q["ln"] = float(q.get("ln", 7.0)) + float(p.get("ln", 0.0))
		q["hdy"] = float(q.get("hdy", 0.0)) + float(p.get("hdy", 0.0)) - 0.7 * float(sw[0]) * sin(ph)
		q["hdp"] = float(q.get("hdp", 0.0)) + float(p.get("hdp", 0.0))
		var hp: Vector3 = q.get("hip", Vector3.ZERO)
		q["hip"] = hp + Vector3(0.0, float(p.get("hip", 0.0)) + float(sw[2]) * sin(ph * 2.0), 0.0)
		var wd := float(p.get("wide", 0.0))
		if wd != 0.0:
			var lf: Vector3 = q.get("lf", Vector3(0.11, 0, 0.29))
			var rf: Vector3 = q.get("rf", Vector3(-0.11, 0, -0.48))
			q["lf"] = Vector3(lf.x + wd, lf.y, lf.z + wd * 0.5)
			q["rf"] = Vector3(rf.x - wd, rf.y, rf.z - wd * 0.3)
		for hs in ["lh", "rh"]:
			if p.has(hs):
				q[hs] = _hand(p[hs], ph)
				q.erase(hs.left(1) + "sp")
				q.erase(hs.left(1) + "se")
		out.append(q)
	_st[id] = out
	return out


static func _v(a) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2])) if a is Array and a.size() >= 3 else Vector3.ZERO


static func _hand(h: Dictionary, ph: float) -> Dictionary:
	var o := {}
	if h.has("c"):
		o["c"] = _v(h["c"]) + Vector3(0, 0.008 * sin(ph), 0)
	if h.has("r"):
		o["r"] = _v(h["r"]) + Vector3(0, 0.02 * sin(ph - 1.5), 0)
		o["e"] = float(h.get("e", 0.8))
	if h.has("em"):
		o["em"] = _v(h["em"])
	return o
