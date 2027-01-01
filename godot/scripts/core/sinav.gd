extends RefCounted
## Tanıdığının rütbe sınavı (2027-01-01): terfi zarla gelmez. Sınav günü bellidir; birlikte çalışabilir, gidip izleyebilirsin.
## İzlersen maç gerçekten önünde olur, sonucu dövüş belirler; gitmezsen gücü ve çalışması. Kalan, bir süre yeniden giremez.
## Kayıt: f["sinav"] = {t (maç saati), calis, haber}, f["sinav_kaldi"] = son kaldığı an

const HAZIRLIK := 600.0
const MAC := 150.0          # maç saatinden önce bu kadar süre alanda bekler
const MAC_MAX := 75.0
static var sahne := {}      # {id, dost, hoca, t}


static func girer(f: Dictionary) -> bool:
	return not f.has("sinav") and not f.has("kacacak") and not f.get("grief", false) and Time.get_unix_time_from_system() - float(f.get("sinav_kaldi", 0.0)) > 1800.0


## Yalnız senin köyündeki tanıdıkların sınavı sahnelidir; kaçağın, çocuğun ve uzak köydekinin terfisi kendi yolundan yürür
static func basla(id: String) -> bool:
	var f: Dictionary = Friends.all()[id]
	if f.get("rogue", false) or f.get("child", false) or f.get("pupil", false) or Orgs.is_rogue() or String(f.get("village", "")) != Progress.home() or int(f.get("bond", 0)) < 10:
		return false
	f["sinav"] = {"t": Time.get_unix_time_from_system() + HAZIRLIK, "calis": 0}
	f["news"] = LazyFx.g("Lang").t("%s sınavım yaklaşıyor. Ellerim terliyor.") % Friends.RANKS[int(f["rank"]) + 1]
	Hud.msg(LazyFx.g("Lang").t("%s yaklaşık 10 dakika sonra %s sınavına girecek. Birlikte çalışabilir, maçını antrenman alanında izleyebilirsin.") % [f["name"], Friends.RANKS[int(f["rank"]) + 1]], Color(0.7, 0.9, 1.0), 8.0)
	return true


static func alanda(f: Dictionary) -> bool:
	return f.has("sinav") and Time.get_unix_time_from_system() > float(f["sinav"]["t"]) - MAC


static func alan() -> Vector3:
	return Missions.open_ground(Exams.find_point(["training"]), 25.0)


## Birlikte idman yaptınız (Friends._spar_end): en çok iki kez işe yarar
static func calisti(id: String) -> void:
	var f: Dictionary = Friends.all()[id]
	if f.has("sinav") and int(f["sinav"]["calis"]) < 2:
		f["sinav"]["calis"] = int(f["sinav"]["calis"]) + 1
		Hud.msg(LazyFx.g("Lang").t("%s sınava daha hazır.") % f["name"], Color(0.7, 0.95, 0.7), 5.0)


static func sans(f: Dictionary) -> float:
	return clampf(0.3 + 0.12 * int(f["sinav"]["calis"]) + float(f.get("idman", 0.0)) / 150.0, 0.3, 0.65)


## Maçı sen izlemiyorken: çalışması ve önceki sınavların tecrübesi yetiyorsa geçer
static func gecer(f: Dictionary) -> bool:
	var t := float(f.get("sinav_tecrube", 0.0))
	f["sinav_tecrube"] = t + 0.1
	return sans(f) + t >= 0.6


static func adim() -> void:
	if not sahne.is_empty():
		_mac()
		return
	var now := Time.get_unix_time_from_system()
	for id in Friends.all():
		var f: Dictionary = Friends.all()[id]
		if not f.has("sinav"):
			continue
		if String(f.get("status", "")) != "" or f.has("kacacak"):
			f.erase("sinav")
			continue
		var k: Dictionary = f["sinav"]
		if float(f.get("away", 0.0)) > now or Friends.in_hospital(f) or Friends.on_duty(id) or f.get("party", false):
			k["t"] = maxf(float(k["t"]), now + MAC + 30.0)   # yaralı / görevde / takımında: sınav onun dönüşünü bekler
			continue
		if alanda(f) and not k.get("haber", false):
			k["haber"] = true
			Hud.msg(LazyFx.g("Lang").t("%s sınav için antrenman alanına geldi. Maç birazdan başlayacak.") % f["name"], Color(0.7, 0.9, 1.0), 7.0)
		if now < float(k["t"]):
			continue
		if Game.player != null and not Missions.quiet() and (Interiors.inst == null or Interiors.inst.inside == "") and alan().distance_to(Game.player.global_position) < 70.0:
			_kur(id)
		else:
			_bitti(id, gecer(f), false)
		return


static func _kur(id: String) -> void:
	var f: Dictionary = Friends.all()[id]
	var r := int(f["rank"])
	for n in Game.get_tree().get_nodes_in_group("talkers"):
		if String(n.get_meta("friend_id", "")) == id:
			n.queue_free()
	var p := alan()
	# iki taraf aynı sınıfta dövüşür: çalışmış aday öne geçer
	var g := int([30.0, 75.0, 130.0][clampi(r, 0, 2)])
	var n: Enemy = Friends.inst()._spawn(id, int(g * (1.0 + 0.12 * int(f["sinav"]["calis"])) + float(f.get("idman", 0.0))))
	var a: Dictionary = Orgs._village_arch(Progress.home(), r, "jonin")
	a["respawn"] = false
	a["name"] = "Sınav Hocası"
	a["xp"] = 0
	a["ryo"] = 0
	LazyFx.g("Stats").npc_ninja(a, int(g * 1.3))   # hoca adaydan önde (ölçüm: 1.15 iken çalışmamış aday bile yarı yarıya öndeydi)
	var h := Enemy.new()
	h.setup(a)
	Game.get_tree().current_scene.add_child(h)
	n.global_position = p + Vector3(-5, 0.1, 0)
	h.global_position = p + Vector3(5, 0.1, 0)
	for e in [n, h]:
		e.home = p
		e.set_meta("duello_yol", true)   # kimse karışmaz, oyuncuya dokunmazlar
		e.max_hp *= 2.0
		e.hp = e.max_hp
	n.target = h
	h.target = n
	sahne = {"id": id, "dost": n, "hoca": h, "t": Game.now()}
	Hud.banner("SINAV", LazyFx.g("Lang").t("%s sınav maçına çıktı. Karışma, izle.") % f["name"], Color(0.9, 0.85, 0.55))


static func _mac() -> void:
	var n = sahne["dost"]
	var h = sahne["hoca"]
	var id := String(sahne["id"])
	var f: Dictionary = Friends.all().get(id, {})
	var nk: float = n.hp / n.max_hp if is_instance_valid(n) and not n.is_dead() else 0.0
	var hk: float = h.hp / h.max_hp if is_instance_valid(h) and not h.is_dead() else 0.0
	var karisti: bool = is_instance_valid(h) and h.has_meta("karisti")
	if nk > 0.45 and hk > 0.45 and not karisti and Game.now() - float(sahne["t"]) < MAC_MAX:
		return
	var gecti: bool = nk >= hk + 0.05 and not karisti   # süre dolarsa ancak açıkça önde olan geçer
	for e in [n, h]:
		if is_instance_valid(e):
			FX.smoke_puff(e.global_position + Vector3.UP, 0.7, 8)
			e.queue_free()
	sahne = {}
	if f.is_empty() or String(f.get("status", "")) != "":
		return
	if karisti:
		Hud.msg("Maça karıştın: sınav geçersiz sayıldı.", Color(1, 0.7, 0.5), 6.0)
		Friends.add_bond(id, -10)
	_bitti(id, gecti, not karisti)


static func _bitti(id: String, gecti: bool, izledin: bool) -> void:
	var f: Dictionary = Friends.all()[id]
	var ne: String = Friends.RANKS[int(f["rank"]) + 1]
	f.erase("sinav")
	if izledin:
		Friends.add_bond(id, 6)
		Friends.log_event(f, "Sınav maçını izledin")
	if gecti:
		Friends.inst()._ol_terfi(id)
		return
	f["sinav_kaldi"] = Time.get_unix_time_from_system()
	f["loyalty"] = clampi(int(f.get("loyalty", 50)) - 5, 0, 100)
	Friends.log_event(f, LazyFx.g("Lang").t("%s sınavından kaldı") % ne)
	f["news"] = "Kaldım. Bir dahakine benimle çalışır mısın?"
	Hud.msg(LazyFx.g("Lang").t("%s %s sınavından kaldı.") % [f["name"], ne], Color(0.9, 0.75, 0.65), 6.0)


static func konusma(id: String) -> Array:
	var f: Dictionary = Friends.all()[id]
	if not f.has("sinav") or f["sinav"].get("moral", false):
		return []
	return [{"label": "Sınavın nasıl gidiyor?", "cb": func():
		f["sinav"]["moral"] = true
		Friends.add_bond(id, 2)
		var c := int(f["sinav"]["calis"])
		Hud.dialog(String(f["name"]), ["Hazır değilim. Antrenman alanında benimle idman yapar mısın?", "Son idman iyi geldi. Bir kez daha yapsak fena olmaz.", "Hazırım. Maçımı izlemeye gel, olur mu?"][c], [])}]
