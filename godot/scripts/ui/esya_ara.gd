extends RefCounted
## Eşya / kıyafet arama kutusu: envanter, ekipman çekmecesi ve dükkân aynı kutuyu kullanır (2027-01-01 oyuncu: "o kadar çok kıyafet
## var ki aradığımı bulamıyorum"). Yazarken süzer; ad iki dilde, açıklama, nadirlik ve klan aranır; küçük harf hatası bağışlanır.
## Yazı, aynı sayfa yeniden kurulunca (kıyafet denerken) durur.

static var _yazi := {}   # sayfa -> aranan


static func metin(x: Dictionary) -> String:
	var JA = LazyFx.g("JutsuAra")
	var o := []
	for s in x.get("aran", []):
		o.append(String(s))
		var c: String = Lang.t(String(s))
		if c != String(s):
			o.append(c)
	return JA.sade(" ".join(o))


static func gear_metni(id: String) -> Array:
	var G = LazyFx.g("Gear")
	var it: Dictionary = G.item(id)
	var o := [String(it.get("name", "")), String(it.get("desc", "")), String(LazyFx.g("UI").RARITY_NAMES[LazyFx.g("UI").rarity_of_gear(id)])]
	if String(it.get("clan", "")) != "":
		o.append(String(Data.clans.get(String(it["clan"]), {}).get("name", it["clan"])))
	return o


static func uyar(q: String, m: String) -> bool:
	var JA = LazyFx.g("JutsuAra")
	var ks: PackedStringArray = m.split(" ", false)
	for w in JA.sade(q).split(" ", false):
		if (" " + m).contains(" " + w) or (w.length() >= 4 and w in m):   # kısa kelime yalnız kelime başında ("red", "layered"i bulmasın)
			continue
		if w.length() < 4:
			return false
		var tuttu := false
		for k in ks:   # bir harf yanlış / eksik / yer değişmiş
			if absi(k.length() - w.length()) <= 1 and JA._fark(w, k, 1) <= 1:
				tuttu = true
				break
		if not tuttu:
			return false
	return true


## parent'a kutuyu ekler. ogeler: [{"n": Control, "aran": [yazılar]}] ya da bölüm başlığı {"n": Control, "baslik": true}
static func kutu(parent: Node, sayfa: String, ogeler: Array) -> LineEdit:
	var le := LineEdit.new()
	le.name = "EsyaAra"
	le.placeholder_text = "Ara: ad, renk, klan, nadirlik..."
	le.text = String(_yazi.get(sayfa, ""))
	le.clear_button_enabled = true
	le.custom_minimum_size = Vector2(240, 42)
	le.add_theme_font_size_override("font_size", 17)
	le.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	parent.add_child(le)
	var yok: Label = LazyFx.g("UI").label("Aramana uyan eşya yok.", 15, LazyFx.g("UI").MUTED)
	yok.visible = false
	parent.add_child(yok)
	var suz := func(q: String) -> void:
		_yazi[sayfa] = q
		var n := 0
		var bas: Control = null
		for x in ogeler:
			if not is_instance_valid(x["n"]):
				continue
			if x.get("baslik", false):
				bas = x["n"]
				bas.visible = false
				continue
			if not x.has("m"):
				x["m"] = metin(x)
			var g: bool = q.strip_edges() == "" or uyar(q, x["m"])
			x["n"].visible = g
			if g:
				n += 1
				if bas != null:
					bas.visible = true
		yok.visible = n == 0 and not ogeler.is_empty()
	le.text_changed.connect(suz)
	if le.text != "":
		suz.call(le.text)
	return le
