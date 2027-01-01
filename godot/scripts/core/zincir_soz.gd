class_name ZincirSoz
extends RefCounted
## Zincirin sesi (kullanıcı 2027-01-01: "bunları diyaloglarla zenginleştir"): birikmekte olan sebep olaydan ÖNCE konuşulur.
## Dost derdini açar, verdiğin cevap birikimi gerçekten azaltır / artırır; köylü köyde olacakları sezdirir; hayır diyen nedenini söyler.
const ESIK := 0.45
const ARA := 900.0   # aynı dostla iki dert konuşması arası (sn)

## olay -> sözler + cevaplar [yazı, birikime etki, bağ, sadakat, karşılık]
const DERT := {
	"ihanet": {"s": ["Burada kime yarandıysam boşa. Başka bir kapı aralanınca insan bakıyor.", "Son günlerde bana güzel teklifler geliyor. Kimden, sorma."],
		"c": [["Sana ihtiyacım var. Burada kal.", -0.5, 3, 12, "Bunu senden duymayı beklemiyordum. Kapıyı şimdilik kapatıyorum."],
			["Ne istiyorsan açık söyle, birlikte çözelim.", -0.35, 2, 8, "Biraz saygı. O kadar. Dinlediğin için sağ ol."],
			["Köyüne sırt çevireni affetmem.", 0.3, -6, -6, "Güzel. Nerede durduğunu öğrenmiş oldum."]]},
	"kacis": {"s": ["Geceleri kapıya kadar yürüyüp dönüyorum. Neden, ben de bilmiyorum.", "Bu duvarların dışında nasıl bir hayat var, hiç düşündün mü?"],
		"c": [["Gel, biraz yürüyelim. Anlat.", -0.5, 4, 8, "...Anlatınca küçüldü sanki. Sağ ol."],
			["Herkesin böyle geceleri olur. Geçer.", -0.2, 1, 2, "Belki. Umarım geçer."],
			["Gitmek istiyorsan kimse seni tutmaz.", 0.35, -4, -5, "Haklısın. Kimse tutmaz."]]},
	"evlilik": {"s": ["Biri var... Onu görünce söyleyeceğimi unutuyorum. Gülme.", "Sence bir ninja yuva kurabilir mi?"],
		"c": [["Ona söyle. Yarın geç olabilir.", 0.4, 3, 0, "Söyleyeceğim. Bu sefer gerçekten söyleyeceğim!"],
			["Acele etme, önce iyice tanı.", -0.3, 1, 0, "Haklısın. Biraz daha bekleyeyim."]]},
	"cocuk": {"s": ["Evde bir beşik yapmaya başladım. Daha kimseye söyleme.", "Eşimle konuşuyoruz... Ev fazla sessiz geliyor artık."],
		"c": [["Harika bir ebeveyn olursun.", 0.35, 4, 0, "Öyle mi dersin? İçim rahatladı."],
			["Önce yoluna koyacak işlerin yok mu?", -0.3, 0, 0, "Var, doğru. Biraz daha bekleyelim."]]},
	"terfi": {"s": ["Bir sonraki rütbe için hazır mıyım, emin değilim.", "Hocalar beni izliyor. Sınav yaklaşıyor sanki."],
		"c": [["Hazırsın. Gördüklerim yeter.", 0.35, 3, 4, "O zaman adımı yazdırıyorum. Gelip izle!"],
			["Biraz daha çalış, sonra gir.", -0.25, 1, 2, "Tamam. Yarım hazırlıkla girmek istemem."]]},
	"saldiri": {"s": ["Üç gündür aynı ayak izini görüyorum. Benimkinin yanında.", "Biri beni izliyor. Dönüp bakınca kimse yok."],
		"c": [["Bir süre yalnız dolaşma, yanımda kal.", -0.6, 4, 4, "Tamam. Yanında olunca sırtım üşümüyor."],
			["Sen güçlüsün, başa çıkarsın.", 0.0, 1, 0, "Çıkarım. Yine de gözüm arkada."]]},
	"intikam": {"s": ["Onu öldürenin yüzünü her gece görüyorum.", "Katili bir yerlerde yemek yiyor, gülüyor. Bunu düşünmeden duramıyorum."],
		"c": [["Tek başına gitme. Zamanı gelince birlikte gideriz.", -0.4, 4, 4, "Söz mü? ...Söz. O zamana kadar bileniyorum."],
			["O olsa senin yaşamanı isterdi.", -0.3, 2, 2, "Biliyorum. En zoru da bu."],
			["Git ve hesabını sor.", 0.4, 2, 0, "Bunu duymam gerekiyordu."]]}}


static func _f(id: String) -> Dictionary:
	return Friends.all().get(id, {})


## Dostun en çok biriken derdi ("" = yok)
static func derdi(f: Dictionary) -> String:
	if String(f.get("status", "")) != "" or f.has("kacacak") or f.get("child", false) or int(f.get("bond", 0)) < 15:
		return ""   # yabancıya / sevmediğine açılmaz
	var en := ""
	var v := ESIK
	for k in DERT:
		var x := float(f.get("zb_" + String(k), 0.0))
		if x >= v:
			v = x
			en = String(k)
	return en


## Dost menüsü: derdi varsa sorabilirsin
static func secenek(id: String) -> Array:
	var f := _f(id)
	var ne := derdi(f)
	if ne == "" or Time.get_unix_time_from_system() - float(f.get("dert_t", 0.0)) < ARA:
		return []
	return [{"label": "Aklını kurcalayan bir şey var gibi.", "cb": func(): _konus(id, ne)}]


static func _konus(id: String, ne: String) -> void:
	var f := _f(id)
	f["dert_t"] = Time.get_unix_time_from_system()
	var o := []
	for c in DERT[ne]["c"]:
		o.append({"label": String(c[0]), "cb": func():
			var k := "zb_" + ne
			f[k] = clampf(float(f.get(k, 0.0)) + float(c[1]), 0.0, 0.98)
			if int(c[2]) != 0:
				Friends.add_bond(id, int(c[2]))
			if int(c[3]) != 0:
				f["loyalty"] = clampi(int(f.get("loyalty", 50)) + int(c[3]), 0, 100)
			Hud.dialog(String(f["name"]), String(c[4]), [])})
	Hud.dialog(String(f["name"]), String((DERT[ne]["s"] as Array).pick_random()), o)


## Hayır diyenin nedeni: zar değil, neyin eksik olduğu
static func neden(f: Dictionary, ne: String) -> String:
	var b := int(f.get("bond", 0))
	var l := int(f.get("love", 0))
	var s := "Aklıma koyduğumdan kolay dönmem, bilirsin. Beni biraz daha ikna etmen gerek."
	if ne in ["cikma", "evlilik"]:
		s = "Kalbim henüz o kadar emin değil. Birlikte biraz daha zaman geçirelim." if l < 90 else "Sana kalbim var. Yalnız ben ağır karar veririm."
	elif b < 50:
		s = "Bunu bana söyleyecek kadar yakın değiliz daha."
	elif b < 80:
		s = "Sana güveniyorum. Ama bu, güvenden fazlasını istiyor."
	return Lang.t(s)


## Köylünün ağzından köyde birikenler ("" = konuşulacak bir şey yok)
static func koy_sozu(vid: String) -> String:
	if vid == "":
		return ""
	var T := func(x: String) -> String: return Lang.t(x)
	var o := []
	var yg: Dictionary = LazyFx.g("KageZincir").D().get("yigin", {})
	if String(yg.get("home", "")) == vid and String(yg.get("v", "")) != "":
		o.append(T.call("Sınırdan gelenler anlatıyor: %s birlikleri toplanıyormuş. Çocukları erken yatırıyorum artık.") % WorldPeople.vname(String(yg["v"])))
	if vid in WorldPeople.MAJOR:
		if LazyFx.g("WarHome").weary(vid) >= 30.0:
			o.append(T.call("Oğlumdan iki aydır mektup yok. Bu savaş kimin için sürüyor?"))
		var org: Dictionary = LazyFx.g("Tokumu").koyde(vid)
		if not org.is_empty() and int(org.get("guc", 0)) >= 2:
			o.append(T.call("Geceleri kapımı iki kez kilitliyorum. Duvarlarda aynı işaret: %s.") % String(org["ad"]))
		var CP = LazyFx.g("ClanPolitics")
		for c in CP.clans_of(vid):
			var r: Dictionary = CP.rec(vid, c)
			if int(r.get("plot", 0)) >= 1:
				o.append(T.call("%s klanının evlerinde ışıklar sabaha dek yanıyor. Neyin toplantısıysa bu...") % CP.cn(c))
			elif r.get("watch", false):
				o.append(T.call("Çatılarda maskeliler var. Hep %s klanının sokağına bakıyorlar.") % CP.cn(c))
	for b in TailedBeasts.beasts().values():
		var h: Dictionary = b.get("host", {})
		if not h.is_empty() and String(h.get("village", "")) == vid and not h.get("rogue", false) and not h.get("control", true):
			o.append(T.call("%s dün gece yine bağırarak uyanmış. İçindeki şey rahat durmuyor diyorlar.") % String(h["name"]))
	var z: Dictionary = Game.profile.get("zincir", {})
	if float(z.get("zb_canavar_av", 0.0)) >= 0.6:
		o.append(T.call("Büyük köyler bir kuyruklu canavarın izindeymiş. Yakalanırsa kimin içine koyacaklar, onu düşünüyorum."))
	if float(z.get("zb_kacak", 0.0)) >= 0.6 and vid == Progress.home():
		o.append(T.call("Kapıdaki nöbet sıklaştı. Aramızdan biri gitmeye hazırlanıyormuş."))
	return "" if o.is_empty() else String(o.pick_random())
