class_name KidLife
extends RefCounted
## Çocuk büyütme (veri tarafı). Sahneler HomeLife'ta oynanır.
## Evreler: bebek (beşikte) → çocuk (evde, ders verilir) → akademi öğrencisi (gündüz okulda, dersler daha verimli) → mezun (genin, dost kaydı).
## Kalıtım (doğumda bir kez): saç / ten / göz iki ebeveynden, klan iki klandan biri (baskın ebeveyn), doğa iki ebeveynin doğalarından biri.
## Eğitim: verdiğin dersler (shuriken / taijutsu / chakra) birikir; mezun olduğunda Gücünü belirler, göz kalıtımı klanına göre açılır.

const BABY := 1500.0      # ilk 25 dk: bebek
const ACADEMY := 3600.0   # 60. dk: akademiye başlar (mezuniyet Friends.CHILD_GROW)
const LESSON_CD := 300.0
const PLAY_CD := 120.0
const LESSONS := {"shuriken": "Shuriken", "taijutsu": "Taijutsu", "chakra": "Chakra kontrolü"}


static func pr() -> Dictionary:
	return Game.profile


static func age_of(kid: Dictionary) -> float:
	return Time.get_unix_time_from_system() - float(kid.get("born", 0.0))


static func stage(kid: Dictionary) -> String:
	if kid.get("grad", false):
		return "mezun"
	var a = age_of(kid)
	return "bebek" if a < BABY else ("çocuk" if a < ACADEMY else "akademi")


## Okul saatleri: sabahtan öğleden sonraya (2026-12-27 Discord: okul gün batımına dek sürüyordu, çocuk hiç evde görülmüyordu)
const OKUL_BAS := 0.3
const OKUL_SON := 0.56


static func saat() -> float:
	return float(Game.world.env.time_of_day) if Game.world and Game.world.get("env") else 0.4


## Akademi öğrencisi ders saatinde okuldadır; öğleden sonra ve gece evde. Kaçağın çocuğu akademi avlusunda beklemez
static func at_school(kid: Dictionary) -> bool:
	if stage(kid) != "akademi" or saat() < OKUL_BAS or saat() > OKUL_SON:
		return false
	return Time.get_unix_time_from_system() >= float(kid.get("izin", 0.0))


## Okuldan erken al: o günün dersi bitene kadar evdedir (ders, oyun, sofra)
static func izin_al(kid: Dictionary) -> void:
	kid["izin"] = Time.get_unix_time_from_system() + maxf(60.0, (OKUL_SON - saat()) * 1800.0 + 5.0)


static func _col(v, def: Color) -> Color:
	if v is Color:
		return v
	if v is Array and v.size() >= 3:
		return Color(float(v[0]), float(v[1]), float(v[2]))
	if v is String and String(v).begins_with("("):
		return str_to_var("Color" + v)
	return def


## Doğumda kalıtım (eski kayıtlardaki çocuklar için ilk bakışta tamamlanır)
static func ensure(kid: Dictionary) -> void:
	if kid.has("look"):
		return
	var sp: Dictionary = Friends.all().get(Friends.spouse_id(), {})
	var me: Dictionary = pr().get("look", {})
	var ot: Dictionary = sp.get("look", {})
	var fem = String(kid.get("gender", "m")) == "f"
	var my_clan = String(pr().get("clan", "none"))
	var sp_clan = String(sp.get("clan", ""))
	# baskın ebeveyn: klanı ve yüz hatlarının çoğu ondan
	var dom_me = randf() < 0.5
	if my_clan in ["", "none"] and sp_clan != "":
		dom_me = randf() < 0.3
	elif sp_clan == "" and not my_clan in ["", "none"]:
		dom_me = randf() < 0.7
	var cl: Array = []
	for c in ([my_clan, sp_clan] if dom_me else [sp_clan, my_clan]):
		if c != "" and c != "none" and not c in cl:
			cl.append(c)
	kid["clans"] = cl
	# 2026-12-13 kullanıcı: soyadı hep oyuncunun klanından geliyordu, çocuğun klanı (görünüş / göz) baskın ebeveynden: soyadı da ondan
	if not cl.is_empty() and not kid.has("adopted"):
		var parts := String(kid.get("name", "")).split(" ", false)
		if parts.size() >= 2:
			kid["name"] = "%s %s" % [ClanWorld.clan_name(String(cl[0])), parts[-1]]
	var a: Dictionary = me if dom_me else ot
	var b: Dictionary = ot if dom_me else me
	var d = CharacterModel.default_look()
	var pick = func(key: String, w: float) -> Color:
		var ca = _col(a.get(key), d[key])
		var cb = _col(b.get(key), d[key])
		var r = randf()
		return ca if r < w else (cb if r < w + (1.0 - w) * 0.7 else ca.lerp(cb, 0.5))
	var lk = {"gender": "f" if fem else "m"}
	var fsrc: Dictionary = a if randf() < 0.6 else b   # yüz hatları anne ya da babadan
	if fsrc.get("face_v") is Array:
		lk["face_v"] = fsrc["face_v"]
	else:
		lk["face_cut"] = CharacterModel.face_cut_of(fsrc)
	lk["hair"] = pick.call("hair", 0.6)
	for eb in [me, ot]:   # iki renkli saç ebeveynden %35 geçer
		if not lk.has("sac2") and String(eb.get("sac2", "yok")) != "yok" and randf() < 0.35:
			for s2 in CharacterModel.SAC2_KEYS:
				if eb.has(s2):
					lk[s2] = eb[s2]
	lk["eye"] = pick.call("eye", 0.6)
	lk["skin"] = _col(me.get("skin"), d["skin"]).lerp(_col(ot.get("skin"), d["skin"]), randf())
	# saç modeli: kendi cinsiyetindeki ebeveynden (yoksa klanın / köyün çocuk saçı)
	var same: Dictionary = me if String(me.get("gender", "m")) == lk["gender"] else ot
	if String(same.get("gender", "m")) == lk["gender"] and same.has("hair_style") and randf() < 0.6:
		lk["hair_style"] = String(same["hair_style"])
	else:
		lk["hair_style"] = String(ClanWorld.clan_look(String(cl[0]) if not cl.is_empty() else "", "genin", Progress.home(), fem, "child").get("hair_style", "diken"))
	kid["look"] = Friends._ser(lk)
	# doğa: temel doğa iki ebeveynin TEMEL doğalarından biri; kekkei genkai doğaları (kanon: kanla geçer) her ebeveynden ayrı ayrı
	# %50 — ikisi birden de geçebilir (eskiden tüm doğalardan tek zar: KG çıkınca temel doğa yoktu, çıkmazsa KG kayboluyordu)
	var els: Array = []
	var kgs: Array = []
	var par_els: Array = []
	for e in Legacy.blood_natures(pr()):   # temel doğalar + kanla gelen / klanın uyandırdığı kekkei genkai (edinilmişler geçmez)
		par_els.append(String(e))
	for e in sp.get("kg_els", []):
		par_els.append(String(e))
	if sp.has("element"):
		par_els.append(String(sp["element"]))
	for e in par_els:
		if e in KgPaths.BASE:
			els.append(e)
		elif not e in kgs and randf() < 0.5:
			kgs.append(e)
	kid["element"] = String(els.pick_random()) if not els.is_empty() else String(KgPaths.BASE.pick_random())
	kid["kg_els"] = kgs
	kid["from"] = "sana" if dom_me else ("annesine" if String(ot.get("gender", "m")) == "f" else "babasına")
	if not kid.has("tr"):
		kid["tr"] = {}


## Evdeki / köydeki görünüşü (age: "child" | "teen")
static func look(kid: Dictionary, age: String) -> Dictionary:
	ensure(kid)
	var cl: Array = kid.get("clans", [])
	var fem = String(kid.get("gender", "m")) == "f"
	var lk: Dictionary
	# kıyafet bir kez seçilir ve çocuğun kaydında durur (yaş dönemi başına): tohumla yeniden üretmek ortak rastgele sayı
	# kaynağına bağlıydı, aile ağacı her açılışta başka kıyafet gösterebiliyordu
	var worn: Dictionary = kid.get("worn", {})
	if worn.has(age):
		lk = Friends._look_raw({"look": worn[age]})
		lk.merge(Friends._look_raw(kid), true)
		lk["age"] = age
		lk["keep_hair"] = true
		return lk
	# 2026-12-09 Discord (23shot): "çocuklarım aile ağacına her bakışta değişiyor" — kıyafet/klan görünüşü zarla seçiliyordu:
	# çocuğun kimliğine bağlı sabit tohum (aynı çocuk, aynı yaşta hep aynı görünür)
	seed(hash("kid_" + str(kid.get("id", kid.get("name", ""))) + "_" + str(kid.get("born", "")) + "_" + age))
	if age == "child":
		lk = CharacterModel.default_look()
		lk.merge(Outfits.roll("kid", Progress.home()), true)
		if not cl.is_empty() and CharacterModel.CLAN_FACE_PAINT.has(String(cl[0])):
			lk["face_paint"] = CharacterModel.CLAN_FACE_PAINT[String(cl[0])]
	else:
		lk = ClanWorld.clan_look(String(cl[0]) if not cl.is_empty() else "", "genin", Progress.home(), fem, age)
	randomize()
	if int(lk.get("face_id", -1)) < 0:
		lk["face_id"] = absi(hash("yuz_" + str(kid.get("id", kid.get("name", ""))))) % 64   # yüz de sabit (belirsizse her modelde rastgele seçiliyordu)
	worn[age] = Friends._ser(lk)
	kid["worn"] = worn
	lk.merge(Friends._look_raw(kid), true)
	lk["age"] = age
	lk["keep_hair"] = true
	return lk


static func skill(kid: Dictionary, key: String) -> float:
	return float(kid.get("tr", {}).get(key, 0.0))


## Ders işlendi: akademi çağında daha çok şey kapar
static func train(kid: Dictionary, key: String, good: bool) -> float:
	if not kid.has("tr"):
		kid["tr"] = {}
	var amt = (1.5 if stage(kid) == "akademi" else 1.0) * (1.0 if good else 0.6)
	kid["tr"][key] = skill(kid, key) + amt
	if not kid.has("last"):
		kid["last"] = {}
	kid["last"]["lesson"] = Time.get_unix_time_from_system()
	return amt


static func cd_left(kid: Dictionary, what: String) -> float:
	var cd = float({"lesson": LESSON_CD, "bento": 600.0, "watch": 300.0}.get(what, PLAY_CD))
	return maxf(0.0, cd - (Time.get_unix_time_from_system() - float(kid.get("last", {}).get(what, 0.0))))


static func mark(kid: Dictionary, what: String) -> void:
	if not kid.has("last"):
		kid["last"] = {}
	kid["last"][what] = Time.get_unix_time_from_system()


## Mezun olduğunda Gücü: hiç ders almamış çocuk sıradan bir genin (6); her ders üstüne koyar
static func power(kid: Dictionary) -> float:
	return 6.0 + (skill(kid, "shuriken") + skill(kid, "taijutsu") + skill(kid, "chakra")) * 0.9 + skill(kid, "bond") * 0.2


static func stage_text(kid: Dictionary) -> String:
	ensure(kid)
	var s = stage(kid)
	var t = Lang.t({"bebek": "bebek (beşikte)", "çocuk": "evde, ders verebilirsin", "akademi": "akademi öğrencisi (şu an okulda, öğleden sonra evde)" if at_school(kid) else "akademi öğrencisi (evde, ders verebilirsin)"}.get(s, ""))
	var parts = []
	for k in LESSONS:
		if skill(kid, k) > 0.0:
			parts.append("%s %d" % [Lang.t(String(LESSONS[k])), int(skill(kid, k))])
	var el = Lang.t(String(Elements.NAMES.get(String(kid.get("element", "")), "")))
	var fr = Lang.t("evlatlığın") if kid.get("adopted", false) else Lang.t("%s benziyor") % Lang.t(String(kid.get("from", "sana")))
	return "%s%s%s  •  %s" % [t, (Lang.t("  •  doğası ") + el) if el != "" and s != "bebek" else "", ("  •  " + ", ".join(parts)) if not parts.is_empty() else "", fr]


## Çocuğa verilebilecek soyadları: senin klanın / adındaki sözcükler, eşinin klanı / soyadı (2026-12-31 oyuncu: "çocuklarım benim
## soyadımı taşısın"). Klan ve göz kalıtımı değişmez, yalnız ad
static func soyadlar(kid: Dictionary) -> Array:
	var o: Array = []
	var ekle := func(x: String) -> void:
		if x != "" and not x in o:
			o.append(x)
	var c := String(pr().get("clan", "none"))
	if not c in ["", "none"]:
		ekle.call(ClanWorld.clan_name(c))
	for w in String(pr().get("name", "")).split(" ", false):
		ekle.call(String(w))
	for cl in kid.get("clans", []):
		ekle.call(ClanWorld.clan_name(String(cl)))
	var sw := String((Friends.all().get(Friends.spouse_id(), {}) as Dictionary).get("name", "")).split(" ", false)
	if sw.size() >= 2:
		ekle.call(String(sw[0]))
	var p := String(kid.get("name", "")).split(" ", false)
	if p.size() >= 2:
		ekle.call(String(p[0]))
	return o


## Çocuk kaydı, mezun olduysa dost kaydı ve sahnedeki kişi birlikte değişir (kayıtlar adla eşleşiyor)
static func soyad_ver(eski: String, sur: String) -> void:
	var yeni := "%s %s" % [sur, eski.split(" ", false)[-1]]
	if yeni == eski:
		return
	for k in pr().get("children", []):
		if String(k.get("name", "")) == eski:
			k["name"] = yeni
	var fs: Dictionary = Friends.all()
	for id in fs:
		if String(fs[id].get("name", "")) == eski and (fs[id].get("child", false) or fs[id].get("adopted", false)):
			fs[id]["name"] = yeni
	if Game.is_inside_tree():
		for n in Game.get_tree().get_nodes_in_group("talkers") + Game.get_tree().get_nodes_in_group("fighters"):
			if "display_override" in n and String(n.display_override) == eski:
				n.display_override = yeni
			if "display" in n and String(n.display) == eski:
				n.display = yeni


## Doğum kimliği (eski kayıtta yoksa ilk istendiğinde verilir)
static func kid_id(kid: Dictionary) -> String:
	if String(kid.get("kid_id", "")) == "":
		kid["kid_id"] = "k%d_%d" % [int(float(kid.get("born", 0.0))), randi() % 1000000]
	return String(kid["kid_id"])


## Mezuniyet: dost kaydına kalıtım ve eğitim işlenir
static func graduate_into(kid: Dictionary, f: Dictionary) -> void:
	ensure(kid)
	f["element"] = String(kid.get("element", f.get("element", "katon")))
	f["kg_els"] = (kid.get("kg_els", []) as Array).duplicate()   # kanla geçen kekkei genkai doğaları (mirasçı olunca oyuncuya geçer)
	f["pupil_lv"] = power(kid)
	f["taught"] = []
	f["child"] = true
	f["kid_id"] = kid_id(kid)   # doğum kimliği: aynı adlı kardeşler mirasta karışmaz
	if kid.get("adopted", false):
		f["adopted"] = true   # evlatlık: soy ağacında "Evlatlığın", mirasçı olabilir
	var cl: Array = kid.get("clans", [])
	var kind = int(ClanWorld.EYE_KIND.get(String(cl[0]), 0)) if not cl.is_empty() else 0
	if kind == 2 or kind == 3:
		f["eye"] = [kind, 1]
	elif kind == 1 and skill(kid, "chakra") >= 3.0:
		f["eye"] = [1, 1]   # chakra çalışması iyi olan Uchiha çocuğu tek tomoe ile mezun olur


static func note_text() -> String:
	var o = ""
	for kid in pr().get("children", []):
		if at_school(kid):
			o += "\n\n%s akademide; öğleden sonra eve döner." % String(kid["name"]).split(" ")[-1]
	return o


## Çocuğun sana seslenişi: anne / baba; miras sonrası evdeki küçükler için abla / ağabey
static func parent_word(kid: Dictionary) -> String:
	var fem = String(pr().get("gender", "m")) == "f"
	if kid.get("sib", false):
		return "Abla" if fem else "Ağabey"
	if kid.has("aunt"):   # mirasçı torunsa evdeki küçükler teyze / amca kuşağı: adınla seslenir
		return String(pr().get("name", "")).split(" ")[-1]
	return "Anne" if fem else "Baba"
