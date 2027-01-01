class_name Zincir
extends RefCounted
## Zar yerine sebep (kullanıcı kararı 2027-01-01: "her şeyi zincir istiyorum"). Zar yalnız KİM (hedef) ve yolda başa gelenlerde.
##   birik: sebep her turda payı kadar birikir, dolunca olay olur (düşük pay = uzun hazırlık). Sebep kalkınca birikmez.
##   inat : kişinin o konudaki değişmez direnci 0..1. Aynı şartta hep aynı cevap; cevap ancak bağ / güç artınca değişir.


static func birik(d: Dictionary, ne: String, pay: float) -> bool:
	var k := "zb_" + ne
	# kişinin başlangıcı kendine özgü: herkes aynı turda evlenmez / yola çıkmaz
	d[k] = float(d.get(k, inat(String(d["id"]), ne) * 0.9 if d.get("id") is String else 0.0)) + maxf(0.0, pay)
	if float(d[k]) < 0.9999:
		return false
	d.erase(k)
	return true


## Kişiye ait olmayan birikimler (köy, örgüt, oyuncunun izi)
static func genel(ne: String, pay: float) -> bool:
	if not Game.profile.has("zincir"):
		Game.profile["zincir"] = {}
	return birik(Game.profile["zincir"], ne, pay)


static func inat(kim: String, konu: String) -> float:
	return float(absi(hash(kim + "|" + konu)) % 1000) / 1000.0
