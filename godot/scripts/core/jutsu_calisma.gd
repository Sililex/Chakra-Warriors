class_name JutsuCalisma
extends RefCounted
## Elle çalışarak jutsu öğrenme (kullanıcı 2026-12-27): parşömen çantaya girer, hoca sırayı gösterir; jutsu ancak
## yeterince KUSURSUZ tekrardan sonra çubuğa konabilir. Kayıt: profile["calisma"] = {jid: {"ok": n, "hoca": bool}}

## 2026-12-31 oyuncu: "15 tekrar efsane jutsulara olur, normal jutsulara çok; çok zordu" (eskisi E 1, D 5, C 15, B 20, A 25, S 50)
const TEKRAR := {"E": 1, "D": 2, "C": 4, "B": 7, "A": 10, "S": 15}
const MUHURLER := ["Ne", "Ushi", "Tora", "U", "Tatsu", "Mi", "Uma", "Hitsuji", "Saru", "Tori", "Inu", "I"]
const TUS_YOLU := "user://muhur_tuslari.cfg"
const TUS_ILK := [KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_Q, KEY_W, KEY_E, KEY_R, KEY_T, KEY_Y]
static var _tus: Array = []


static func kayit() -> Dictionary:
	if not Game.profile.has("calisma"):
		Game.profile["calisma"] = {}
	return Game.profile["calisma"]


static func gerekli(jid: String) -> int:
	return int(TEKRAR.get(String(Data.jutsu.get(jid, {}).get("canon_rank", "C")), 4))


static func yapilan(jid: String) -> int:
	return mini(int((kayit().get(jid, {}) as Dictionary).get("ok", 0)), gerekli(jid) - 1)   # eski kayıtta yeni sınırı aşmış çalışma: bir kusursuz tekrar kalır


## Denemeyi bozmayan hata hakkı: A ve S rütbede yok
static func hata_hakki(jid: String) -> int:
	return 0 if String(Data.jutsu.get(jid, {}).get("canon_rank", "C")) in ["A", "S"] else 1


static func biliyor(jid: String) -> bool:
	return jid in Game.profile.get("learned", [])


## Çantadaki parşömenin eşya kimliği ("" = yok)
static func parsomen(jid: String) -> String:
	var inv: Dictionary = Game.profile.get("inventory", {})
	for id in inv:
		if int(inv[id]) > 0 and String(Data.items.get(id, {}).get("kind", "")) == "scroll" and String(Data.items[id].get("jutsu", "")) == jid:
			return String(id)
	return ""


## Parşömen çantaya girer; zaten bilinen ya da çantada olan alınmaz
static func parsomen_ekle(id: String) -> bool:
	var jid := String(Data.items.get(id, {}).get("jutsu", ""))
	if jid == "" or biliyor(jid) or parsomen(jid) != "":
		return false
	Game.profile["inventory"][id] = 1
	Game.save_soon()
	return true


## Hoca gösterdi: sıra deftere geçer, çalışması oyuncuya kalır. false = zaten biliyor / çalışıyor / doğası yok
static func ogret(jid: String) -> bool:
	if biliyor(jid) or (kayit().get(jid, {}) as Dictionary).get("hoca", false):
		return false
	var eb = Progress.element_block(jid)
	if eb != "":
		Hud.msg(eb, Color(1, 0.6, 0.4))
		return false
	var k: Dictionary = kayit().get(jid, {"ok": 0})
	k["hoca"] = true
	kayit()[jid] = k
	Hud.banner("YENİ ÇALIŞMA", LazyFx.g("Lang").t("%s: çantandan açıp çalış") % String(Data.jutsu[jid]["name"]), Color(0.95, 0.8, 0.45))
	Game.save_soon()
	return true


## Hocadan alınmış, bitmemiş çalışmalar
static func notlar() -> Array:
	return kayit().keys().filter(func(j): return kayit()[j].get("hoca", false) and not biliyor(j) and Data.jutsu.has(j))


## Boş metin = şimdi çalışılabilir
static func engel(jid: String) -> String:
	var pl = Game.player
	if pl == null or pl.is_dead():
		return "Şu an çalışamazsın."
	if biliyor(jid):
		return "Bunu zaten biliyorsun."
	var eb = Progress.element_block(jid)
	if eb != "":
		return eb
	var js: Dictionary = Data.jutsu.get(jid, {})
	if not Mastery.sart_var(Game.profile, js):
		return LazyFx.g("Lang").t(Mastery.sart_ad(js) + " %d gerekli") % Mastery.sart_sayi(js)
	if not pl.grounded:
		return "Önce yere in."
	return ""


static func bedel(jid: String) -> float:
	return Game.player.combat.jutsu_cost(Data.jutsu[jid]) * 0.35


## Bir deneme bitti. true = jutsu bu denemeyle öğrenildi
static func sonuc(jid: String, kusursuz: bool, bitti: bool) -> bool:
	var j: Dictionary = Data.jutsu[jid]
	var M = LazyFx.g("Mastery")
	var tier := int(j.get("tier", 2))
	M.gain(Game.profile, M.branch_of(j), (0.2 if kusursuz else (0.1 if bitti else 0.04)) * (1.0 + tier * 0.3))
	if not kusursuz:
		return false
	var k: Dictionary = kayit().get(jid, {"ok": 0})
	k["ok"] = int(k.get("ok", 0)) + 1
	kayit()[jid] = k
	if int(k["ok"]) < gerekli(jid):
		Game.save_soon()
		return false
	var ps := parsomen(jid)
	if not Progress.learn(jid):
		return false
	kayit().erase(jid)
	if ps != "":
		Game.profile["inventory"].erase(ps)   # sır ezberlendi: parşömenin işi bitti
	Game.save_soon()
	return true


# ------------------------------------------------------------------ mühür tuşları
static func tuslar() -> Array:
	if _tus.is_empty():
		_tus = TUS_ILK.duplicate()
		var cf := ConfigFile.new()
		if cf.load(TUS_YOLU) == OK:
			var v = cf.get_value("muhur", "tuslar", [])
			if v is Array and v.size() == 12:
				_tus = v.map(func(x): return int(x))
	return _tus


static func tus_ata(i: int, kod: int) -> void:
	var l := tuslar()
	var eski := l.find(kod)
	if eski >= 0:
		l[eski] = l[i]
	l[i] = kod
	var cf := ConfigFile.new()
	cf.set_value("muhur", "tuslar", l)
	cf.save(TUS_YOLU)


static func tus_adi(i: int) -> String:
	return OS.get_keycode_string(DisplayServer.keyboard_get_keycode_from_physical(tuslar()[i]))
