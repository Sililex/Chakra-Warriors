class_name KinQuests
extends RefCounted
## Aileye özel görevler: her kaderin kendi hikâyesi (Kin.LOST sırasıyla), ömürde bir kez. Evi çeviren kişiyle konuşurken çıkar;
## evde kimse yoksa postacı kapına mektup bırakır (tick). Adımlar ve ödül genel görev sistemiyle (Missions), sonuç done().

const W := "Bahsetmek istediğin bir şey mi var?"
## kayıp -> kaçıncı yazı -> görev
const TALES := {
	"baba": [
		{"t": "Babanın Tuttuğu Köprü", "b": "Babanın son durduğu köprünün korkulukları hâlâ kırık. O gün geçen kervanın sürücüsü her yıl oraya döner.",
			"w": "plank", "n": 4, "l": "[F] Tahta getir ve çak", "x": "Köprünün kırık korkuluklarını onar (4).",
			"who": ["surucu", "Sürücü Rokuro", "merchant"], "ask": "Kervan sürücüsü Rokuro'yla konuş.",
			"say": "O gün dizginleri ben tutuyordum. Baban arkasına bakmadan bağırdı: 'Sür, durma!' Durmadım. Sekiz kişi yaşıyoruz. Kemerinden düşen kese bende kaldı, sahibini bekliyordu.",
			"end": "Bu keseyi ben dikmiştim ona... Dikişi hâlâ sağlam. Artık senin.", "g": {"kunai": 6}},
		{"t": "Üçüncü Çocuk", "b": "Babanın sel gecesi peşinden daldığı üçüncü çocuğun adını kimse bilmiyordu. Bir balıkçı, adının Isona olduğunu söylüyor.",
			"w": "fish", "n": 3, "l": "[F] Oltayı at", "x": "Isona'nın iskelesinde balık tut (3).", "water": true,
			"who": ["isona", "Balıkçı Isona", "civ"], "ask": "Balıkçı Isona'yla konuş.",
			"say": "Beni bir kütüğe bağladı, düğümü iki kez yokladı. Sonra su onu aldı. O düğümü hâlâ atarım, ağlarımın hepsinde o var. Gel, sana da öğreteyim.",
			"end": "Demek o çocuk yaşamış... Bunca yıl bunu bilmek isterdim. Otur, balıkları pişirelim.", "g": {"pill": 2}},
		{"t": "Sönmeyen Lamba", "b": "Babanın çalıştığı madenin lambaları yıllardır sönük. Eski ustabaşı, yolun yeniden aydınlanmasını istiyor.",
			"w": "lamp", "n": 3, "l": "[F] Feneri yak", "x": "Maden yolundaki fenerleri yak (3).",
			"who": ["usta", "Ustabaşı Gonta", "elder"], "ask": "Ustabaşı Gonta'yla konuş.",
			"say": "Baban her vardiyada en son çıkardı. 'İçeride biri kalmasın' derdi. Ciğeri bundan gitti. Şu merhem tarifini de o buldurdu bize, al, sende dursun.",
			"end": "Fenerler mi yandı? Pencereden gördüm. Bir an eve dönüyor sandım.", "g": {"salve": 4}}],
	"anne": [
		{"t": "Annenin Ot Defteri", "b": "Annenin salgın yılında tuttuğu defterde yarım kalmış bir ilaç var. Eksik ot köyün dışında yetişiyor.",
			"w": "herb", "n": 6, "l": "[F] Şifalı otu kes", "x": "Defterdeki otu topla (6).",
			"who": ["sifaci", "Şifacı Ofuku", "elder"], "ask": "Otları Şifacı Ofuku'ya götür.",
			"say": "Bu onun yazısı... Son sayfada durmuş. Bak, ölçüyü bulmuş da yazmaya gücü yetmemiş. Birlikte tamamladık evladım. İlk kaplar senin.",
			"end": "Defteri rafa değil, masaya koyalım. Artık bitmiş bir kitap o.", "g": {"salve": 6}},
		{"t": "Son Mektup", "b": "Çığdan kurtulan çantada bir mektup eksikti. Karlar eriyince dağ yolunda izler çıktı.",
			"w": "clue", "n": 3, "l": "[F] İzi incele", "x": "Dağ yolundaki izleri incele (3).",
			"who": ["alici", "Dokumacı Otsuru", "civ"], "ask": "Mektubu Dokumacı Otsuru'ya ver.",
			"say": "Yıllardır kardeşimin bana küstüğünü sanıyordum. Meğer 'Bahara geliyorum' yazmış... Annen bunu bana getirirken... Ah yavrum. Bu atkıyı onun için örmüştüm, içine biraz para diktim.",
			"end": "Demek çantası şimdi boşaldı. Artık rahat uyur.", "g": {}, "ryo": 160},
		{"t": "Adını Kim Koydu", "b": "Annenin mezarını otlar bastı. Seni doğurtan ebe her ay oraya uğruyormuş.",
			"w": "weed", "n": 6, "l": "[F] Otu kökünden sök", "x": "Mezarın çevresindeki otları sök (6).",
			"who": ["ebe", "Ebe Tome", "elder"], "ask": "Ebe Tome'yle konuş.",
			"say": "Seni kucağına verdiğimde bir kez baktı, hiç düşünmeden söyledi adını. 'Bu ad ona yakışacak' dedi. Haklıymış. Şu muskayı da beşiğine asmıştı, bende emanetti.",
			"end": "Ebe Tome'yi mi gördün? Adını anlattı demek... O gece ben de kapıdaydım.", "g": {"pill": 1, "salve": 2}}],
	"ikisi": [
		{"t": "İki Alın Bandı", "b": "Annenle babanın son görevinden köye yalnız alın bantları döndü. O geçitte hâlâ aynı çete yol kesiyor.",
			"kill": 3, "x": "Geçitteki çeteyi dağıt (3).",
			"who": ["izci", "Yaşlı İzci Torakichi", "ninja"], "ask": "Yaşlı izciyle konuş.",
			"say": "O gün yaralıydım, ikisi beni saklayıp çeteyi peşlerine taktılar. Yan yana koşuyorlardı, korkmuyorlardı. Bugün sen de öyle koştun. Kunailerini sakladım, al.",
			"end": "Geçit açılmış. Bütün köy bunu konuşuyor. Onlar da duymuştur.", "g": {"kunai": 5, "shuriken": 5}},
		{"t": "Yanık Ev", "b": "Yangından kalan arsa yıllardır boş. Mahalle, yerine herkesin kullanacağı bir ambar kurmak istiyor.",
			"w": "build", "n": 4, "l": "[F] Tomruk getir", "x": "Ambarı kur: direk, kiriş, duvar, çatı (4).",
			"who": ["komsu", "Komşu Kiku", "elder"], "ask": "Komşu Kiku'yla konuş.",
			"say": "Seni o pencereden ben aldım. Annen 'sıkı tut' dedi, baban gülümsedi. Bunca yıl sana bakınca o geceyi görürdüm. Bugün ilk kez başka bir şey gördüm.",
			"end": "Külün üstüne çatı kurdun. Bundan büyük görev yok.", "g": {}, "ryo": 140},
		{"t": "Kuzey Nöbeti", "b": "Annenle babanın kaldığı kuzey nöbet yerinde fenerler o geceden beri yanmadı.",
			"w": "lamp", "n": 3, "l": "[F] Feneri yak", "x": "Nöbet yerindeki fenerleri yak (3).",
			"who": ["nobetci", "Nöbetçi Heisuke", "ninja"], "ask": "Nöbetçi Heisuke'yle konuş.",
			"say": "O gece vardiyayı benimle değiştiler, kızım doğuyordu. Kızım şimdi senin yaşında. Her sabah bu direğe selam veririm. Bu hapları nöbet çantalarında buldum.",
			"end": "Fenerler yanınca sınırdan bile görünüyormuş. Nöbet tamamlandı.", "g": {"pill": 3}}],
	"tam": [
		{"t": "Babanın Unuttuğu Çanta", "b": "Evden biri sabah telaşında iş çantasını yolda düşürmüş. İçindekiler etrafa saçılmış, akşama kadar bulunmalı.",
			"w": "clue", "n": 3, "l": "[F] İzi incele", "x": "Yola saçılanları bul (3).",
			"who": ["bekci", "Yol Bekçisi Heita", "civ"], "ask": "Yol bekçisi Heita'yla konuş.",
			"say": "Çanta mı? Bir keçi sürüklüyordu, elinden zor aldım! İçindeki pirinç topunu yemiş ama, ona karışmam.",
			"end": "Keçi mi yemiş?! Bu akşam sofrada bunu anlatacaksın, herkes duysun!", "g": {"salve": 1}, "ryo": 60},
		{"t": "Bir Tabak Fazla", "b": "Evde kalabalık bir sofra kurulacak. Bir kap taze balık lazım.",
			"w": "fish", "n": 3, "l": "[F] Oltayı at", "x": "Akşam için balık tut (3).", "water": true,
			"who": ["ihtiyar", "Yalnız Balıkçı Mosuke", "elder"], "ask": "İskeledeki ihtiyarla konuş.",
			"say": "Sizin evde sofra mı kuruluyor? Güzel... Benimki hep tek tabaktır. Ne, ben de mi geleyim? Dur, üstümü değiştireyim bari!",
			"end": "Yanında misafir mi getirdin? İyi ki bir tabak fazla koymuşum.", "g": {"pill": 1}}],
}


static func L(): return LazyFx.g("Lang")


## Bu kaderin görevi: [anahtar, görev]; bitmişse / verilmişse []
static func tale() -> Array:
	var fa: Dictionary = Game.profile.get("kin_fate", {})
	if fa.is_empty() or fa.get("tale_done", false):
		return []
	var k: String = {"babasız": "baba", "annesiz": "anne", "yetim": "ikisi"}.get(String(fa.get("ev", "")), "tam")
	var i := 0
	if k == "tam":
		if not fa.has("tale_i"):
			fa["tale_i"] = randi() % (TALES["tam"] as Array).size()
		i = int(fa["tale_i"])
	else:
		i = maxi(0, (Kin.LOST[k] as Array).find(String(fa.get("lost", ""))))
	return [k, TALES[k][i]]


static func ready() -> bool:
	return int(Game.profile.get("rank", 0)) >= 1 and not Orgs.is_rogue() and Missions.active().is_empty() and not tale().is_empty()


static func opts(id: String) -> Array:
	if id != Kin.head() or not ready():
		return []
	return [{"label": W, "cb": func(): offer(id)}]


static func offer(id: String) -> void:
	var q: Array = tale()
	if q.is_empty():
		return
	var who: String = String(Friends.all()[id]["name"]) if id != "" and Friends.all().has(id) else L().t("Komşu Mektubu")
	Hud.dialog(who, L().t(String(q[1]["b"])), [
		{"label": "Ben hallederim", "cb": func(): start(id)},
		{"label": "Şimdi olmaz", "cb": func(): pass}])


static func start(id: String) -> void:
	var q: Array = tale()
	if q.is_empty() or not Missions.active().is_empty():
		return
	var t: Dictionary = q[1]
	var home := Progress.home()
	var at = Missions._place("water", home) if t.get("water", false) else null
	if at == null:
		at = Missions._spot(home, 120, 420)
	var w: Array = t["who"]
	var npc: Dictionary = Missions._npc(String(w[0]), String(w[1]), String(w[2]), home)
	var is1 := {"kind": "kill", "at": at, "enemy": "bandit", "n": int(t.get("kill", 3)), "camp": true, "text": t["x"]}
	if t.has("w"):
		is1 = {"kind": "collect" if String(t["w"]) in ["herb", "weed", "clue"] else "points", "at": at, "n": int(t["n"]), "spread": 12, "work": t["w"], "label": t["l"], "text": t["x"]}
		match String(t["w"]):
			"herb": is1["item"] = "herb"
			"weed": is1.merge({"item": "yabani ot", "pile": "weeds"})
			"clue": is1["item"] = "ipucu"
	Missions.accept({"title": t["t"], "rank": "D", "village": home, "giver": String(Friends.all()[id]["name"]) if id != "" and Friends.all().has(id) else "Komşu Mektubu",
		"brief": t["b"], "hook": "KinQuests.done", "fid": id, "steps": [is1, {"kind": "talk", "at": Missions._near_spot(at, 14, 24), "npc": npc, "text": t["ask"], "say": t["say"]}]})


## Missions._call_hook: hikâye bitti; hatıra eşyası, para, evdekinin sözü. Yarım kalırsa yeniden istenebilir.
static func done(m: Dictionary, ok: bool) -> void:
	var q: Array = tale()
	if not ok or q.is_empty():
		return
	var t: Dictionary = q[1]
	Game.profile["kin_fate"]["tale_done"] = true
	var inv: Dictionary = Game.profile["inventory"]
	for k in t["g"]:
		inv[k] = int(inv.get(k, 0)) + int(t["g"][k])
	if int(t.get("ryo", 0)) > 0:
		Progress.add_ryo(int(t["ryo"]))
	LazyFx.g("Journal").add(L().t(String(t["t"])) + ": " + L().t(String(t["b"])), "milestone")
	var id := String(m.get("fid", ""))
	if id != "" and Friends.all().has(id) and String(Friends.all()[id].get("status", "")) == "":
		Friends.add_bond(id, 12)
		Friends.log_event(Friends.all()[id], String(t["t"]))
		Hud.dialog(String(Friends.all()[id]["name"]), L().t(String(t["end"])), [])


## Evde kimsesi olmayan: mektup, köydeyken bir kez kapıya bırakılır (Kin.tick)
static var _t := 0.0
static func tick(dt: float) -> void:
	_t -= dt
	if _t > 0.0:
		return
	_t = 20.0
	if Kin.head() != "" or not ready() or Hud.dialog_open() or Game.ui_open or Game.player == null or Game.now() < float(Game.player.fight_until):
		return
	var v: Dictionary = Game.village(Progress.home())
	var pm: Vector2 = Game.to_map(Game.player.global_position)
	if v.is_empty() or pm.distance_to(Vector2(v["x"], v["y"])) > float(v.get("r", 200)) or String(Interiors.inst.inside if Interiors.inst else "") != "":
		return
	_t = 900.0   # reddedersen mektup bir süre sonra yeniden gelir
	offer("")
