extends RefCounted
## Köyden kaçış zinciri (2027-01-01): kaçmak bir anlık haber değil. Dostun bir sebepten karar verir, günlerce dalgın dolaşır, son gece
## köy kapısına gider. Fark edip konuşursan kalabilir; etmezsen ya da ikna edemezsen gider (eski kaçış yolu: Friends._defect).
## Kayıt: f["kacacak"] = {t (gidiş), neden, denendi, kapida_denendi, sorun}

const HAZIRLIK := 900.0      # karardan gidişe (gerçek sn)
const KAPI := 240.0          # son bu kadar süre köy kapısında
const NEDEN := {
	"yas": ["Onu koruyamayan bir köy için neden savaşayım? Her sokakta onu görüyorum.", "Dalgın. Adını üç kez söylemen gerekiyor."],
	"kirgin": ["Burada kimse yüzüme bakmıyor. Sen de dahil. Gitsem fark eden olmaz.", "Gözlerini kaçırıyor, kısa kesiyor."],
	"sadakat": ["Köy bizi harcıyor. Emir, görev, emir... Kimin için? Ben artık inanmıyorum.", "Alın bandını çıkarmış, parmağında çeviriyor."],
	"guc": ["Burada varabileceğim yere vardım. Daha güçlü olmak için bu duvarların dışına çıkmam gerek.", "Sürekli ufka bakıyor."]}


static func sebep(f: Dictionary) -> String:
	if f.get("grief", false):
		return "yas"
	if int(f.get("bond", 0)) < 0:
		return "kirgin"
	if int(f.get("loyalty", 50)) < 45:
		return "sadakat"
	return "guc"


static func basla(id: String) -> void:
	var f: Dictionary = Friends.all()[id]
	var n := sebep(f)
	f["kacacak"] = {"t": Time.get_unix_time_from_system() + HAZIRLIK, "neden": n}
	if int(f.get("bond", 0)) >= 10:   # yalnız onu tanıyan fark eder
		Hud.msg(LazyFx.g("Lang").t("%s son günlerde tuhaf.") % f["name"] + " " + LazyFx.g("Lang").t(String(NEDEN[n][1])), Color(0.85, 0.85, 0.95), 7.0)


static func kapida(f: Dictionary) -> bool:
	return f.has("kacacak") and Time.get_unix_time_from_system() > float(f["kacacak"]["t"]) - KAPI


## Köyünün ANA kapısının içi (listede ilk açı; Konoha'nın yan kapıları yeni köyde yok, Kumo'nunki köy planında). Kişiler yan yana durur.
static func kapi(f: Dictionary) -> Vector3:
	var v: Dictionary = Game.village(String(f.get("village", Progress.home())))
	if v.is_empty():
		return Vector3.INF
	var gates: Array = v.get("gates", [])
	var c := Vector2(float(v["x"]), float(v["y"]))
	var g := deg_to_rad(float(gates[0]) if not gates.is_empty() else 180.0)
	var u := Vector2(sin(g), cos(g))
	var p := c + u * float(v["r"]) * 0.9
	if String(v.get("id", "")) == "kumo" and Game.kumo_bl != null:
		var kg: Array = Game.kumo_bl.P["gate"]["from"]
		u = Vector2(float(kg[0]), -float(kg[1])).normalized()
		p = c + Vector2(float(kg[0]), -float(kg[1])) - u * 14.0
	var s := float(absi(hash(String(f.get("name", "")))) % 100) / 100.0
	return Game.from_map(p + Vector2(u.y, -u.x) * (3.0 + 4.0 * s) * (1.0 if s > 0.5 else -1.0))


static func adim() -> void:
	var now := Time.get_unix_time_from_system()
	for id in Friends.all():
		var f: Dictionary = Friends.all()[id]
		if not f.has("kacacak"):
			continue
		var k: Dictionary = f["kacacak"]
		if String(f.get("status", "")) != "" or LazyFx.g("DostDugun").nisanli(id):
			f.erase("kacacak")
			continue
		if float(f.get("away", 0.0)) > now or f.get("party", false):   # hastanede / görevde / takımında: o dönene dek bekler
			k["t"] = maxf(float(k["t"]), now + KAPI + 60.0)
			continue
		if kapida(f) and not k.get("kapida", false):
			k["kapida"] = true
			for n in Game.get_tree().get_nodes_in_group("talkers"):   # köydeki bedeni yola çıkar
				if String(n.get_meta("friend_id", "")) == id and n.has_method("vanish"):
					n.vanish()
			if int(f.get("bond", 0)) >= 30 and not k.get("biliyorsun", false):
				Hud.msg("Haber: %s sırtında çantasıyla köy kapısına doğru yürürken görülmüş." % f["name"], Color(1, 0.8, 0.5), 7.0)
			elif k.get("biliyorsun", false):
				Hud.msg(LazyFx.g("Lang").t("%s köy kapısında. Gitmeden önce son bir şansın var.") % f["name"], Color(1, 0.8, 0.5), 7.0)
		if now >= float(k["t"]):
			var sessiz: bool = k.get("sir", false)
			f.erase("kacacak")
			for n in Game.get_tree().get_nodes_in_group("talkers"):
				if String(n.get_meta("friend_id", "")) == id and n.has_method("vanish"):
					n.vanish()
			Friends.inst()._defect(id)
			if sessiz:
				Friends.log_event(f, "Gidişini kimseye söylemedin")
			return


static func sans(f: Dictionary) -> float:
	# 2027-01-01 kullanıcı: bağı 100 yapmak kolay, %90 çok. Bağ tek başına yetmez; derdi ağır olanı durdurmak daha zor
	var zor: float = {"yas": 0.7, "sadakat": 0.8, "kirgin": 0.9}.get(String(f.get("kacacak", {}).get("neden", "")), 1.0)
	return clampf((int(f.get("bond", 0)) * 0.0045 + int(f.get("love", 0)) * 0.001) * zor, 0.03, 0.55)


static func _kaldi(id: String) -> void:
	var f: Dictionary = Friends.all()[id]
	f.erase("kacacak")
	f["kalma_t"] = Time.get_unix_time_from_system()
	f["loyalty"] = clampi(int(f.get("loyalty", 50)) + 25, 0, 100)
	Friends.add_bond(id, 10)
	Friends.log_event(f, "Köyden kaçacaktı; onu sen durdurdun")
	f["news"] = "O gece kapıdan çıksaydım... Neyse. İyi ki oradaydın."
	Hud.banner("KALDI", "%s köyde kalıyor." % f["name"], Color(0.7, 1, 0.75))
	Game.save_soon()


## Dostla konuşma seçenekleri: önce derdini dinlersin, sonra karar
static func konusma(id: String) -> Array:
	var f: Dictionary = Friends.all()[id]
	if not f.has("kacacak"):
		return []
	var son := kapida(f)
	if f["kacacak"].get("son_denendi" if son else "denendi", false):
		return []
	return [{"label": "Nereye gidiyorsun?" if son else "Bir derdin var. Anlat.", "cb": func(): _dert(id)}]


static func _dert(id: String) -> void:
	var f: Dictionary = Friends.all()[id]
	if not f.has("kacacak"):
		return
	var k: Dictionary = f["kacacak"]
	var ad := String(f["name"])
	if int(f.get("bond", 0)) < 0 and not kapida(f):
		k["denendi"] = true
		Hud.dialog(ad, "Derdim seni ilgilendirmez.", [])
		return
	k["biliyorsun"] = true
	var son := kapida(f)
	Hud.dialog(ad, LazyFx.g("Lang").t(String(NEDEN[String(k["neden"])][0])) + " " + LazyFx.g("Lang").t("Gidiyorum."), [
		{"label": "Kal. Bu yükü birlikte taşırız.", "cb": func():
			k["son_denendi" if son else "denendi"] = true
			if LazyFx.g("Zincir").inat(id, "kal_" + String(k["neden"])) < sans(f) + (0.08 if son else 0.0):
				_kaldi(id)
				Hud.dialog(ad, "...Kahretsin. Gitmeyi kolaylaştırmıyorsun. Tamam. Kalıyorum.", [])
			else:
				Hud.dialog(ad, "Sesin güzel, ama kararım karar. Beni unutma." if son else Lang.t("Keşke o kadar kolay olsaydı. Biraz yalnız kalmam gerek.") + "\n\n" + LazyFx.g("ZincirSoz").neden(f, "kacis"), [])},
		{"label": "Git. Kimseye söylemem.", "cb": func():
			k["son_denendi"] = true
			k["denendi"] = true
			k["sir"] = true
			Friends.add_bond(id, 12)
			Hud.dialog(ad, "Bunu unutmam. Yollarımız kesişirse kılıcım sana kalkmaz.", [])},
		{"label": "Kage'ye haber vereceğim.", "cb": func():
			k["son_denendi"] = true
			k["denendi"] = true
			Friends.add_bond(id, -45)
			Friends.log_event(f, "Kaçacağını Kage'ye haber verdin")
			if int(f.get("rank", 0)) < (1 if son else 2):   # usta ninja ANBU'dan sıyrılır;   # ANBU yetişir: gözetim altında köyde kalır
				f.erase("kacacak")
				f["kalma_t"] = Time.get_unix_time_from_system()
				f["loyalty"] = clampi(int(f.get("loyalty", 50)) - 20, 0, 100)
				f["news"] = "ANBU kapımda bekliyor. Senin yüzünden."
				Missions._rep(Progress.home(), 5)
				Hud.dialog(ad, "Demek öyle. Artık senden uzak duracağım.", [])
			else:
				k["t"] = Time.get_unix_time_from_system()
				Hud.dialog(ad, "O hâlde beklememe gerek kalmadı.", [])}])
