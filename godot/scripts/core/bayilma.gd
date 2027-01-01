extends RefCounted
## Bayılma (2026-12-30 oyuncu önerisi yap4.png: "canı biten herkes ölmesin; vuruş ölümcül değilse bayılsın, infaz edilene ya da
## kaçırılana kadar yerde kalsın"). Canı biten NPC son darbenin türüne göre ölür ya da bayılır: yumruk çoğunlukla bayıltır, keskin
## silah ve ağır jutsu çoğunlukla öldürür. Kural kimin vurduğuna bakmaz (oyuncu, takım, NPC aynı).
## Bayılan kişi yenilmiş sayılır (görev, deneyim) ama dünyadaki kaydı yaşar. Yanında [F]: üstünü ara / kaçır / infaz et / bırak.
const YAT := 90.0   # bu süre sonunda ayılıp uzaklaşır


static func L():
	return LazyFx.g("Lang")


static func olur_mu(e: Node, info: Dictionary) -> bool:
	if e.dead or info.get("execute", false) or info.get("olumcul", false) or info.get("kamui", false) or e is Boss or e is ShadowClone:
		return false
	if float(e.get("size") if e.get("size") != null else 1.0) >= 1.8 or e.is_in_group("tailed_beasts") or String(e.get_meta("faction", "")) == "beast":
		return false
	for m in ["teammate", "bingo_id", "host_beast", "kage_of", "pain_path", "edo_id", "clone", "boss_q", "elite_boss", "beast"]:
		if e.has_meta(m):
			return false
	var mh := maxf(1.0, float(e.max_hp))
	var dmg := float(info.get("dmg", 0.0))
	var atk = info.get("attacker")
	if not atk is Node3D or not is_instance_valid(atk) or dmg > mh * 0.6:
		return false   # yanık, zehir, düşme ya da ezici darbe: ölümcül
	if info.get("melee", false):
		var st := String(LazyFx.g("Gear").weapon_of(atk).get("style", "fist"))
		if atk is Player and not bool(Game.profile.get("weapon_drawn", false)):
			st = "fist"
		return randf() < (0.65 if st == "fist" else 0.35 if st == "staff" else 0.12)
	return randf() < (0.08 if String(info.get("element", "")) in ["katon", "raiton", "jinton", "bakuton", "amaterasu", "enton"] else 0.2)


static func yere_ser(e: Node) -> void:
	Combat.popup_text((e as Node3D).global_position + Vector3.UP * 2.2, L().t("BAYILDI"), Color(0.75, 0.85, 1.0))
	e.set_meta("bayin", true)
	e.add_to_group("catchables")
	e.catch_label = L().t("Baygın: ne yapacaksın?")


static func sor(e: Node) -> void:
	if not is_instance_valid(e) or not e.has_meta("bayin"):
		return
	var o := []
	if e.has_meta("loot"):
		o.append({"label": L().t("Üstünü ara"), "cb": func():
			if is_instance_valid(e): e.ara()})
	var lk: Dictionary = e.arch.get("look", {})
	if (LazyFx.g("Kidnap").D()["carry"] as Dictionary).is_empty() and String(lk.get("age", "adult")) != "child":
		o.append({"label": L().t("Bağla ve kaçır"), "cb": func():
			if is_instance_valid(e): LazyFx.g("Kidnap").baygin(e)})
	o.append({"label": L().t("İnfaz et"), "cb": func(): infaz(e)})
	o.append({"label": L().t("Öylece bırak"), "cb": func(): pass})
	Hud.dialog(String(e.display_name), L().t("Kendinde değil, ama nefes alıyor. Birazdan ayılır."), o)


static func infaz(e: Node) -> void:
	if not is_instance_valid(e) or not e.has_meta("bayin"):
		return
	e.remove_meta("bayin")   # Crime artık öldürme olarak görür
	var info := {"attacker": Game.player, "execute": true, "dmg": 1.0}
	WorldPeople.on_enemy_died(e, info)
	LazyFx.g("ClanFolk").on_enemy_died(e, info)
	if e.has_method("yakin_oldu"):
		e.yakin_oldu()
	if e.has_meta("village_guard"):
		LazyFx.g("VillageFall").on_kill(String(e.get_meta("village_guard")))
	var at: Vector3 = e.global_position
	FX.blood(at + Vector3.UP * 0.4, Vector3.UP, 0.4)
	FX.blood_pool(e, 1.2)
	Sfx.play("hurt", at, 0.8)
	if not e.has_meta("loot"):
		e.remove_from_group("catchables")
	e.catch_label = L().t("Üstünü ara")
