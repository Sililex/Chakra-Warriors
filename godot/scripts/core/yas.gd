extends RefCounted
## Yas ve intikam zinciri (2027-01-01): tanıdık biri ölünce onu gerçekten sevenler (ailesi, eşi, takım arkadaşı) yas tutar. Katil dünyada
## yaşıyorsa biri peşine düşmek ister: birlikte gidersin, vazgeçirirsin ya da yalnız gider (Tehlike: gerçek yerde, gerçek dövüş).
## Katil ölünce (kimin elinden olursa olsun) yas kapanır; katil yoksa zamanla diner.
## Kayıt: f["yas"] = {kim, ad, katil (bingo, -1: yok), t}

const DINME := 5400.0        # katili olmayan / vazgeçilen yas (gerçek sn)

static var _t := 0.0


static func _f(id: String) -> Dictionary:
	return Friends.all().get(id, {})


## Öleni sevenler: aile kaydı karşılıklı bakılır, aynı takımın üyeleri eklenir
static func sevenler(olen: String) -> Array:
	var o := _f(olen)
	var out := []
	for id in Friends.all():
		var f := _f(id)
		if id == olen or String(f.get("status", "")) != "":
			continue
		var aile: bool = (f.get("family", []) as Array).any(func(m): return String(m.get("fid", "")) == olen or String(m.get("name", "")) == String(o["name"])) \
			or (o.get("family", []) as Array).any(func(m): return String(m.get("fid", "")) == id or String(m.get("name", "")) == String(f["name"]))
		if aile or (String(o.get("squad_key", "")) != "" and String(f.get("squad_key", "")) != ""):
			out.append(id)
	return out


static func adim() -> void:
	var now := Time.get_unix_time_from_system()
	if now - _t < 5.0 and now >= _t:
		return
	_t = now
	var ilk: bool = not Game.profile.has("yas_kuruldu")   # eski kayıttaki eski ölümler yeniden yaşanmaz
	Game.profile["yas_kuruldu"] = true
	for id in Friends.all():
		var f := _f(id)
		if String(f.get("status", "")) == "öldü" and not f.get("yas_ok", false):
			f["yas_ok"] = true
			if ilk:
				continue
			for s in sevenler(id):
				_basla(s, id)
		elif String(f.get("status", "")) == "" and f.get("grief", false):
			if not f.has("yas"):
				f["yas"] = {"kim": "", "ad": "", "katil": -1, "t": now}
			_surer(id, f, now)


static func _basla(id: String, olen: String) -> void:
	var f := _f(id)
	var o := _f(olen)
	for m in f.get("family", []):
		if String(m.get("fid", "")) == olen or String(m.get("name", "")) == String(o["name"]):
			m["alive"] = false
	f["grief"] = true
	f["yas"] = {"kim": olen, "ad": String(o["name"]), "katil": int(o.get("killer", -1)) if not o.get("avenged", false) else -1, "t": Time.get_unix_time_from_system()}
	Friends.log_event(f, "%s için yas tutuyor" % o["name"])
	f["news"] = "%s öldü. Hâlâ kapıdan girecekmiş gibi geliyor." % o["name"]


static func _surer(id: String, f: Dictionary, now: float) -> void:
	var y: Dictionary = f["yas"]
	var kid := int(y.get("katil", -1))
	if kid > 0:
		var e: Dictionary = LazyFx.g("Tehlike").kayit_bingo(kid)
		if e.is_empty() or String(e.get("status", "")) != "alive":
			var sen: bool = (_f(String(y["kim"])).get("log", []) as Array).has("Katili senin elinle öldü")
			_bitir(f)
			Friends.log_event(f, "%s için yası kapandı: katili öldü" % y["ad"])
			if sen:
				Friends.add_bond(id, 15)
				f["news"] = "%s'in katilini bulmuşsun. Artık uyuyabiliyorum. Sağ ol." % y["ad"]
			else:
				f["news"] = "%s'in katili ölmüş. Geri getirmiyor ama... bitti." % y["ad"]
			return
		if not y.get("vazgecti", false):
			return   # katil yaşıyor: bu yas kendiliğinden dinmez
	if now - float(y["t"]) > DINME:
		_bitir(f)


static func _bitir(f: Dictionary) -> void:
	f["grief"] = false
	f.erase("yas")


## Peşine düşebilir mi (YasamOlay şartı)
static func ister(f: Dictionary) -> bool:
	var y: Dictionary = f.get("yas", {})
	if y.is_empty() or int(y.get("katil", -1)) < 0 or y.get("soruldu", false) or not f.get("ninja", true) or f.get("child", false) or Aging.person_years(f) < 14.0:
		return false
	return Time.get_unix_time_from_system() - float(y["t"]) > 240.0 and String(LazyFx.g("Tehlike").kayit_bingo(int(y["katil"])).get("status", "")) == "alive"


static func intikam(id: String) -> void:
	var f := _f(id)
	var y: Dictionary = f["yas"]
	var kid := int(y["katil"])
	var e: Dictionary = LazyFx.g("Tehlike").kayit_bingo(kid)
	if int(f.get("bond", 0)) < 20 and not LazyFx.g("KinDrama").is_family(id):
		y["soruldu"] = true
		_yalniz(id, kid)   # sana danışacak kadar yakın değil: kendi yoluna gider
		return
	if Hud.dialog_open() or Missions.quiet() or Game.now() < Game.player.fight_until:
		return   # uygun an değil: sonraki olayda yeniden gelir
	# cevap verilmeden sorulmuş sayılmaz: pencere kapanır / cenaze haberi üstüne gelirse sonra yeniden sorar
	Hud.dialog(String(f["name"]), LazyFx.g("Lang").t("%s'i öldüren «%s» %s hâlâ yaşıyor. Saklandığı yeri buldum. Bu gece yola çıkıyorum; seninle ya da sensiz.") % [y["ad"], e["alias"], e["name"]], [
		{"label": "Birlikte gidelim", "cb": func():
			y["soruldu"] = true
			Hud.close_dialog()
			Missions.set_tracked(kid)
			if not f.get("party", false) and not Friends.set_party(id, true):
				y["soruldu"] = false   # takım dolu: yer açılınca yeniden sorar
				return
			Friends.log_event(f, "%s'in katilinin peşine birlikte düştünüz" % y["ad"])},
		{"label": "Yapma. Seni de kaybetmeyelim.", "cb": func():
			y["soruldu"] = true
			if LazyFx.g("Zincir").inat(id, "intikam") < clampf(int(f.get("bond", 0)) * 0.004, 0.05, 0.4):
				y["vazgecti"] = true
				Friends.log_event(f, "İntikamdan vazgeçti; onu sen durdurdun")
				Hud.dialog(String(f["name"]), "...O da bunu söylerdi. Tamam. Ama adını unutmayacağım.", [])
			else:
				Hud.dialog(String(f["name"]), "Sen olsan dururdun, öyle mi? Ben duramam.", [])
				_yalniz(id, kid)},
		{"label": "Bu senin yolun.", "cb": func():
			y["soruldu"] = true
			Hud.close_dialog()
			_yalniz(id, kid)}])


static func _yalniz(id: String, kid: int) -> void:
	var f := _f(id)
	if f.get("party", false):
		f["party"] = false
	if LazyFx.g("Tehlike").basla(id, kid):
		Friends.log_event(f, "%s'in katilinin peşine tek başına düştü" % f["yas"]["ad"])
