extends RefCounted
## YAŞAM OLAYLARI TEK LİSTEDE (2027-01-01 oyuncu: "bir kişi seçip zar atıyor, listeden denk geleni veriyor; olayların şartları
## olmalı"). Her olay: şans (binde), ŞART, sonuç. Önce kişi uygun mu bakılır (Friends.yaninda / WorldPeople.uygun), sonra yalnız
## şartı tutan olaylar arasından çekilir. Şartı tutmayan olayın şansı başka olaya GEÇMEZ: o gün sakin geçer.
## Yeni yaşam olayı buraya satır olarak eklenir, koda zar yazılmaz.

static var _dost: Array = []
static var _dunya: Array = []
static var _kacak: Array = []


## Zar yok: şartı tutan her olay kişide ağırlığı kadar birikir; ilk dolan olur. Şart kalkınca birikim söner.
static func sec(liste: Array, k: Dictionary) -> Dictionary:
	var d: Dictionary = k["f"] if k.get("f") is Dictionary else k
	var en := {}
	var en_s := 0.0
	for o in liste:
		if k.get("yaninda", false) and not o.get("yanda", false):
			continue   # yanındayken yalnız yüzüne söyleyebileceği olaylar; göreve gitme, yara, ölüm, kaçış uzaktan yazılmaz
		var ad := String(o["ad"])
		if not o["sart"].call(k):
			d.erase("zb_" + ad)
			continue
		var s: float = o["sans"].call(k) if o["sans"] is Callable else float(o["sans"])
		if s > en_s and LazyFx.g("Zincir").birik(d, ad, s / 1000.0):
			if not en.is_empty():
				d["zb_" + String(en["ad"])] = 0.98   # aynı turda iki olay dolduysa öbürü sıradaki turda
			en = o
			en_s = s
	return en


# ------------------------------------------------------------------ tanıdıkların
## k: id, f, yas, rutbe, bag, sadakat, es (evli mi), yakin (ailen / eşin), hoca, son (son büyük olaydan beri sn)
static func dost_kosul(id: String) -> Dictionary:
	var f: Dictionary = Friends.all()[id]
	var fam: Array = f.get("family", [])
	return {"id": id, "f": f, "yas": Aging.person_years(f), "rutbe": int(f.get("rank", 0)), "bag": int(f.get("bond", 0)), "sadakat": int(f.get("loyalty", 50)),
		"nisan": LazyFx.g("DostDugun").nisanli(id),
		"es": fam.any(func(m): return String(m["rel"]) in ["Karısı", "Kocası"] and m.get("alive", true)),
		"yakin": LazyFx.g("KinDrama").is_family(id), "hoca": String(f.get("role", "")) == "teacher",
		"son": Time.get_unix_time_from_system() - float(f.get("olay_t", 0.0)),
		"ebeveyn": String(f.get("kin", "")) in ["baba", "anne"], "takim": String(f.get("squad_key", "")) != ""}


## Tek başına köy dışına çıkabilir mi: ninja, yaşı tutuyor, köy dışı işi olan biri (Genin takımın ve çocuklar yalnız gitmez)
static func _sahaci(k: Dictionary) -> bool:
	return k["f"].get("ninja", true) and not k["takim"] and not k["f"].get("child", false) and not k["f"].get("pupil", false) \
		and not String(k["f"].get("role", "")) in ["nurse", "shop", "villager"] and k["yas"] >= 12.0 and k["son"] > 600.0


static func _kacar(k: Dictionary) -> float:
	return 8.0 + (40.0 if k["bag"] < 0 else 0.0) + (30.0 if k["f"].get("grief", false) else 0.0) - (8.0 if k["bag"] >= 60 else 0.0)


static func _kucuk_cocuk(f: Dictionary) -> bool:
	return (f.get("family", []) as Array).any(func(m): return m.has("born") and Time.get_unix_time_from_system() - float(m["born"]) < 3600.0)


static func _olen_ebeveyn(f: Dictionary) -> Array:
	return (f.get("family", []) as Array).filter(func(m): return m.get("alive", true) and String(m["rel"]) in ["Babası", "Annesi"] and String(m.get("fid", "")) == "")


static func dost() -> Array:
	if _dost.is_empty():
		_dost = [
			{"ad": "ihanet", "sans": 300.0, "sart": func(k): return not k["hoca"] and not k["yakin"] and k["sadakat"] < 30 and k["bag"] < 70},
			{"ad": "kacis", "sans": _kacar, "sart": func(k): return not k["nisan"] and not k["f"].has("sinav") and not k["f"].has("kacacak") and Time.get_unix_time_from_system() - float(k["f"].get("kalma_t", 0.0)) > 7200.0 and not k["hoca"] and not k["yakin"] and not k["takim"] and not k["f"].get("child", false) and k["yas"] >= 13.0 \
				and k["son"] > 600.0 and not _kucuk_cocuk(k["f"]) and not (Orgs.is_rogue() and not Friends.is_rogue(k["f"]))},
			{"ad": "terfi", "yanda": true, "sans": func(k): return 300.0 * [0.9, 0.6, 0.35][k["rutbe"]], "sart": func(k): return k["rutbe"] < 3 and LazyFx.g("Sinav").girer(k["f"]) and k["rutbe"] < Friends.yas_rutbe(k["f"]) and k["f"].get("ninja", true) \
				and (not k["f"].get("child", false) or float(k["f"].get("pupil_lv", 6.0)) >= [30.0, 90.0, 150.0][k["rutbe"]])},
			{"ad": "evlilik", "sans": 12.0, "sart": func(k): return not k["es"] and not k["nisan"] and Time.get_unix_time_from_system() - float(k["f"].get("dugun_bozuk", 0.0)) > 7200.0 and k["rutbe"] >= 1 and not k["ebeveyn"] and not k["f"].get("grief", false) and not k["f"].get("rogue", false) \
				and Friends.romance_of(k["id"]) == "" and not Friends.likes_you(k["f"]) and LazyFx.g("Lineage").gen_of(k["f"]) == 0 and k["yas"] >= LazyFx.g("Lineage").WED_AGE},
			{"ad": "cocuk", "yanda": true, "sans": 190.0, "sart": func(k): return k["es"] and not k["ebeveyn"] and k["yas"] >= 18.0 and k["yas"] < 46.0 and not k["f"].get("rogue", false) and not _kucuk_cocuk(k["f"]) \
				and (k["f"].get("family", []) as Array).filter(func(m): return String(m["rel"]) in ["Oğlu", "Kızı"]).size() < 3},
			{"ad": "uzun_gorev", "sans": 180.0, "sart": func(k): return not k["nisan"] and _sahaci(k) and not k["f"].get("rogue", false)},
			{"ad": "yaralanma", "sans": 100.0, "sart": func(k): return _sahaci(k) and not k["f"].get("rogue", false)},
			{"ad": "intikam", "yanda": true, "sans": 500.0, "sart": func(k): return LazyFx.g("Yas").ister(k["f"])},
			{"ad": "saldiri", "sans": 25.0, "sart": func(k): return not k["nisan"] and _sahaci(k) and not k["yakin"] and not k["hoca"]},
			{"ad": "ebeveyn_kaybi", "yanda": true, "sans": 25.0, "sart": func(k): return not k["yakin"] and not k["f"].get("grief", false) and k["son"] > 600.0 and not _olen_ebeveyn(k["f"]).is_empty()},
		]
	return _dost


# ------------------------------------------------------------------ dünyadaki ninjalar
static func dunya() -> Array:
	if _dunya.is_empty():
		var W = WorldPeople
		_dunya = [
			{"ad": "terfi", "sans": 220.0, "sart": func(p): return int(p["rank"]) < 3 and int(p["level"]) >= int(W.RANK_LV[int(p["rank"]) + 1][0]), "yap": W._ol_terfi},
			{"ad": "ogrenme", "sans": 80.0, "sart": func(_p): return true, "yap": W._ol_ogren},
			{"ad": "kacis", "sans": func(p): return W._defect_p(p) * 1000.0, "sart": func(p): return not p.has("kage") and int(p["rank"]) >= 1, "yap": func(p): W.defect(p, W._defect_reason(p))},
			{"ad": "yol", "sans": 70.0, "sart": func(_p): return true, "yap": func(p): W._try_path(p)},
			{"ad": "goz", "sans": 50.0, "sart": func(p): return int((p.get("eye", [0, 0]) as Array)[0]) > 0, "yap": func(p): W._grow_eye(p)},
			{"ad": "aile", "sans": 200.0, "sart": func(p): return not p.get("grief", false), "yap": func(p): LazyFx.g("WorldKin").life(p)},   # yastaki evlenmez
		]
	return _dunya


# ------------------------------------------------------------------ kaçaklar
static func kacak() -> Array:
	if _kacak.is_empty():
		var W = WorldPeople
		_kacak = [
			{"ad": "suc", "sans": 400.0, "sart": func(p): return not p.get("at_peace", false), "yap": W._ol_suc},
			{"ad": "yol", "sans": 70.0, "sart": func(_p): return true, "yap": func(p): if W._try_path(p) or W._kinjutsu(p): W._ol_defter(p)},
			{"ad": "goz", "sans": 30.0, "sart": func(p): return int((p.get("eye", [0, 0]) as Array)[0]) > 0, "yap": func(p): if W._grow_eye(p): W._ol_defter(p)},
			{"ad": "yakalanma", "sans": func(p): return 30.0 * clampf(1.2 - float(p["level"]) / 150.0, 0.15, 0.9), "sart": func(p): return not p.get("at_peace", false) and not WorldAkatsuki.lider_mi(p),
				"yap": func(p): LazyFx.g("Capture").npc_jail(p, LazyFx.g("Capture")._npc_where(p, false), "Av ninjalarınca yakalandı")},
			{"ad": "ogrenme", "sans": 50.0, "sart": func(_p): return true, "yap": func(p):
				W._learn(p)
				W._ol_defter(p)},
		]
	return _kacak
