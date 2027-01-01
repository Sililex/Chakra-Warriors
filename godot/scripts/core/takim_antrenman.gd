extends Node
## Sabah takım antrenmanı (oyuncu isteği 2026-12-25: "her sabah hocayla buluş, beceri menüden değil katılarak gelişsin; öğrenci, genin,
## chūnin arası boş kalmasın"). Her sabah hoca (öğrencide akademi hocası, geninde takım hocası, chūninde eski hocan) antrenman alanında
## bekler. O günkü çalışma sabit sıra değil: en az yaptığın konu. Günde bir kez; görev / sınav varken çağırmaz.
##   dovus  arkadaşınla (chūninde hocayla) dostça dövüş          → taijutsu
##   atis   yerden kalkan hedefler, yalnız kunai / shuriken       → shurikenjutsu
##   yaprak alındaki yaprağı chakrayla tut (A / D dengesi)        → chakra
##   gizli  hocanın omzundaki kurdeleyi görünmeden al             → gizlilik
##   takim  iki arkadaşınla hocaya karşı                          → dayanıklılık + bağ
##   yaban  köyün dışında kendi ateşini yak (Kamp sistemi)        → Kamp becerileri
##   ders   akademi sınıfında kısa yazılı                         → ninjutsu
const AD := {"dovus": "Dövüş idmanı", "atis": "Atış çalışması", "yaprak": "Yaprak çalışması", "gizli": "Gizlilik çalışması", "takim": "Takım çalışması", "yaban": "Yaban dersi", "ders": "Akademi dersi"}
const DAL := {"dovus": "taijutsu", "atis": "shurikenjutsu", "yaprak": "chakra", "gizli": "gizlilik", "takim": "dayaniklilik", "yaban": "hiz", "ders": "ninjutsu"}
const ANLAT := {
	"dovus": "Bugün yumruk konuşacak. Canı dörtte bire inen pes eder. Kızmak yok, öldürmek yok.",
	"atis": "Hedefler yerden kalkacak ve çok beklemeyecek. Yalnız kunai ve shuriken. Gözün hedefte, bileğin gevşek olsun.",
	"yaprak": "Otur. Bu yaprağı alnında tutacaksın. Chakran fazla kaçarsa bir yana kayar; karşı yana hafifçe bastır.",
	"gizli": "Omzumda bir kurdele var. Ben ağaçları dinlerken arkamdan gelip onu alacaksın. Döndüğümde kıpırdarsan görürüm, koşarsan duyarım.",
	"takim": "Üçünüz, bana karşı. Tek başına gelen yere düşer. Birbirinize alan açın.",
	"yaban": "Bugün ders köyde değil. Yabana çık, kampını kur, ateşini kendin yak. Dumanı buradan göreceğim.",
	"ders": "Bugün kâğıt kalem var. Akademide, sınıfta görüşelim."}
const SORULAR := [
	["Rüzgâr doğası hangi doğaya üstün gelir?", ["Şimşek", "Ateş", "Su"], 0],
	["Şimşek doğası hangi doğaya üstün gelir?", ["Toprak", "Ateş", "Rüzgâr"], 0],
	["Islak zeminde duran düşmana hangi doğa daha çok işler?", ["Şimşek", "Ateş", "Rüzgâr"], 0],
	["Genjutsu'ya yakalandığını anladın. İlk ne yaparsın?", ["Chakra akışını keser ya da canını yakarım", "Gözümü kapatıp koşarım", "Daha çok chakra yüklerim"], 0],
	["Keşifte bir ayak izi buldun, kenarları keskin ve nemli. Ne anlarsın?", ["İz tazedir", "İz günler öncesindendir", "İz bir hayvanındır"], 0],
	["Yabanda gece ateşi nereye yakılır?", ["Rüzgâr almayan, görünmeyen bir çukura", "Tepenin en üstüne", "Kuru otların içine"], 0],
	["Takımda yaralı var, düşman yakın. Önce ne yapılır?", ["Yaralı güvene alınır, sonra karşılık verilir", "Herkes ayrı yöne kaçar", "Yaralı bırakılır"], 0],
	["Rapor yazarken hangisi yazılmaz?", ["Tahminini kesinmiş gibi yazmak", "Saat ve yer", "Görülen kişi sayısı"], 0],
	["Eskortta müşteri görev dışına çıkmak istiyor. Ne yaparsın?", ["Takımla konuşur, köye bildiririm", "Müşteriyi bırakırım", "Kimseye söylemeden giderim"], 0],
	["Kibaku fuda ne zaman patlar?", ["Chakrayla tetiklenince ya da yanınca", "Suya düşünce", "Rüzgâr esince"], 0]]
const BAS := 0.235
const SON := 0.46

static var _i: Node
var hoca: Node3D
var esler: Array = []
var nokta: Dictionary = {}
var aktif := ""
var _t := 0.0
var _yer := Vector3.INF
var _kim := ""


static func I() -> Node:
	if not is_instance_valid(_i):
		_i = load("res://scripts/core/takim_antrenman.gd").new()
		_i.name = "TakimAntrenman"
		Game.player.get_tree().current_scene.add_child(_i)
	return _i


static func nabiz() -> void:
	if Game.player != null and Game.world != null and not Game.profile.is_empty():
		I()


static func T(s: String) -> String:
	return LazyFx.g("Lang").t(s)


static func kayit() -> Dictionary:
	if not Game.profile.has("talim"):
		Game.profile["talim"] = {"gun": 1, "son": 0, "soy": 0, "tod": 0.0, "sayi": {}}
	return Game.profile["talim"]


static func rutbe() -> int:
	return int(Game.profile.get("rank", 0))


static func _takim() -> bool:
	var sq: Dictionary = Game.profile.get("squad", {})
	return rutbe() in [1, 2] and not sq.is_empty() and String(sq.get("state", "")) in ["active", "disbanded"]


static func hoca_adi() -> String:
	return LazyFx.g("GeninSquad").sensei_name() if _takim() else String(Progress.home_info().get("s1", "Sensei"))


## Bugünün konusu: en az yapılan (eşitse gün numarasıyla döner). Takım çalışması yalnız takımı olanda.
static func konu() -> String:
	var k := kayit()
	if String(k.get("konu", "")) != "" and int(k.get("konu_gun", -1)) == int(k["gun"]):
		return k["konu"]
	var L: Array = ["dovus", "atis", "yaprak", "gizli", "ders", "yaban"]
	if _takim() and rutbe() == 1:
		L.append("takim")
	var en := 1 << 30
	for x in L:
		en = mini(en, int(k["sayi"].get(x, 0)))
	var az := L.filter(func(x): return int(k["sayi"].get(x, 0)) == en)
	k["konu"] = az[int(k["gun"]) % az.size()]
	k["konu_gun"] = k["gun"]
	return k["konu"]


# ------------------------------------------------------------------ sabah
func _process(dt: float) -> void:
	_t -= dt
	if _t > 0.0 or Game.paused or Game.player == null or Game.world == null:
		return
	_t = 0.7
	var kim := "%s|%s|%s" % [Game.profile.get("slot", 0), Game.profile.get("name", ""), Progress.home()]
	if kim != _kim:   # başka karaktere geçildi / köy değişti: önceki köyün talim yeri kalmasın (2026-12-31: Konohalı Senju Kumo'ya gönderiliyordu)
		if _kim != "":
			_dagil()
		_kim = kim
	var k := kayit()
	var tod: float = Game.world.env.time_of_day
	if tod < float(k["tod"]) - 0.25:   # gece yarısı geçti ya da sabaha kadar uyundu
		k["gun"] = int(k["gun"]) + 1
	k["tod"] = tod
	_yaban_bak()
	if aktif != "":
		return
	var olur: bool = tod >= BAS and tod < SON and rutbe() <= 2 and int(k["son"]) != int(k["gun"]) and not Missions.quiet() \
		and not k.has("yaban") and (rutbe() > 0 or not Exams.flags().get("academy_passed", false)) and _koyde()
	if not olur:
		if nokta.size() > 0 and Game.player.global_position.distance_to(_yer) > 25.0:
			_dagil()
		return
	if nokta.is_empty():   # köy sonradan kurulup noktalar taşınabiliyor (Kumo): bir kez okunan yer eski alanda, bulutun altında kalıyordu
		var y1: Vector3 = Exams.find_point(["academy"] if konu() == "ders" else ["training"])
		if y1 != Vector3.INF and y1 != _yer:
			_yer = y1
			var w1 = Game.profile.get("waypoint")
			if w1 is Array and w1.size() > 3 and String(w1[3]) == T("Sabah antrenmanı"):
				Game.profile["waypoint"] = [_yer.x, _yer.y, _yer.z, w1[3]]
	if int(k["soy"]) != int(k["gun"]) and not Hud.dialog_open():
		k["soy"] = k["gun"]
		var yn := T("akademi") if konu() == "ders" else T("antrenman alanı")
		Hud.msg(T("Sabah antrenmanı: %s seni bekliyor (%s).") % [hoca_adi(), yn], Color(0.75, 0.95, 1.0), 6.0)
		if not Game.profile.has("waypoint"):
			Game.profile["waypoint"] = [_yer.x, _yer.y, _yer.z, T("Sabah antrenmanı")]
			Game.profile["track"] = "waypoint"
	if konu() != "ders" and nokta.is_empty() and Game.player.global_position.distance_to(_yer) < 110.0:
		_topla()


static func _koyde() -> bool:
	if Interiors.inst != null and Interiors.inst.inside != "":
		return false
	var v: Dictionary = Game.village(Progress.home())
	return Game.to_map(Game.player.global_position).distance_to(Vector2(float(v.get("x", 0)), float(v.get("y", 0)))) < float(v.get("r", 200)) * 1.5


func _kisi(ad: String, bak: Dictionary, at: Vector3, fid := "") -> Node3D:
	var v := Villager.new()
	v.role = "nurse"
	v.look_extra = bak
	v.display_override = ad
	if fid != "":
		v.set_meta("friend_id", fid)
	get_tree().current_scene.add_child(v)
	v.global_position = at
	v.home = at
	v.goal = at
	v.stay = true
	v.set_meta("talimde", true)   # genin takımı bu kişiyi göreve / ziyarete çekip antrenmanı bozmasın
	return v


## Hoca (ve geninde takım arkadaşların) alanda bekler
func _topla() -> void:
	var GS = LazyFx.g("GeninSquad")
	var c: Vector3 = Missions.ceremony_site(_yer, 8.0, 84.0)   # düz, ağaçsız yer: idman ormanın içinde kütük ardında kalıyordu
	_yer = c
	var w0 = Game.profile.get("waypoint")
	if w0 is Array and w0.size() > 3 and String(w0[3]) == T("Sabah antrenmanı"):
		Game.profile["waypoint"] = [c.x, c.y, c.z, w0[3]]
	if _takim() and GS.alive_here("sensei"):
		hoca = _kisi(GS.sensei_name(), GS.sensei_arch(45)["look"], c, "sq_sensei")
		if rutbe() == 1 and not Game.profile["squad"].get("orphan", false):
			for i in 2:
				if GS.alive_here("m%d" % i):
					var q: Vector3 = Missions.open_ground(c + Vector3(-1.6 + 3.2 * i, 0, 2.2), 5.0)
					esler.append(_kisi(GS._name_of_static("m%d" % i), GS.mate_arch(i, 6)["look"], q, GS.fid("m%d" % i)))
	else:
		var L: Dictionary = Orgs._village_arch(Progress.home(), 0, "jonin")["look"]
		hoca = _kisi(hoca_adi(), L, c)
	for e in esler:
		e.stand_face = atan2(-(c.x - e.global_position.x), -(c.z - e.global_position.z))
		e.fixed_face = true
	nokta = {"pos": c, "radius": 3.0, "kind": "talim", "label": T("[F] Sabah antrenmanı"), "node": hoca}
	Interact.add(nokta)


func _dagil() -> void:
	Interact.items.erase(nokta)
	nokta = {}
	for n in esler + [hoca]:
		if n != null and is_instance_valid(n):
			n.queue_free()
	esler.clear()
	hoca = null
	_yer = Vector3.INF
	var w = Game.profile.get("waypoint")
	if w is Array and w.size() > 3 and String(w[3]) == T("Sabah antrenmanı"):
		Game.profile.erase("waypoint")


# ------------------------------------------------------------------ konuşma
func isle(_it: Dictionary) -> void:
	if aktif != "" or hoca == null or not is_instance_valid(hoca):
		return
	var k := konu()
	Hud.dialog(hoca_adi(), "%s\n\n%s" % [T(AD[k]).to_upper(), T(ANLAT[k])], [
		{"label": T("Hazırım"), "cb": func(): basla(k)},
		{"label": T("Bugün olmaz"), "cb": func():
			kayit()["son"] = kayit()["gun"]
			Hud.msg(T("%s başını salladı: \"Yarın sabah yine buradayım.\"") % hoca_adi(), Color(0.85, 0.85, 0.9))}])


func basla(k: String) -> void:
	aktif = k
	Interact.items.erase(nokta)
	var w = Game.profile.get("waypoint")
	if w is Array and w.size() > 3 and String(w[3]) == T("Sabah antrenmanı"):
		Game.profile.erase("waypoint")
	var p := -1.0
	match k:
		"dovus": p = await _dovus()
		"atis": p = await _atis()
		"yaprak": p = await _yaprak()
		"gizli": p = await _gizli()
		"takim": p = await _takimca()
		"yaban":
			_yaban_ver()
			aktif = ""
			return
	if p >= 0.0:
		_bitir(k, p)
	aktif = ""


## Katılım yetmez, nasıl yaptığın da sayılır. puan 0..1
func _bitir(k: String, puan: float) -> void:
	var r := kayit()
	r["son"] = r["gun"]
	r["sayi"][k] = int(r["sayi"].get(k, 0)) + 1
	Mastery.gain(Game.profile, DAL[k], 1.2 + 2.4 * puan)
	Progress.add_xp(int(20 + 35 * puan) * (1 + rutbe()))
	var F = LazyFx.g("Friends")
	if _takim():
		for key in ["m0", "m1", "sensei"]:
			if F.all().has(LazyFx.g("GeninSquad").fid(key)):
				F.add_bond(LazyFx.g("GeninSquad").fid(key), 3 if k == "takim" else 1, true, true)
				if key != "sensei":
					F.idman_gelis(LazyFx.g("GeninSquad").fid(key), 0.4)   # takım arkadaşların da aynı sabah çalıştı
	var s: String = ["Zor bir gündü. Yarın daha iyi olacak; önemli olan gelmen.", "Fena değil. Nerede takıldığını biliyorsun, oraya çalış.", "Çok iyi! Bunu iki kez göstermeme gerek kalmadı."][0 if puan < 0.4 else (1 if puan < 0.8 else 2)]
	Hud.banner(T("ANTRENMAN BİTTİ"), "%s  ·  %%%d" % [T(AD[k]), int(puan * 100)], Color(0.75, 0.95, 0.7))
	Hud.dialog(hoca_adi(), T(s), [])
	Game.save_soon()


# ------------------------------------------------------------------ dövüş
func _gizle(n: Node3D, on: bool) -> void:
	if n != null and is_instance_valid(n):
		n.visible = not on
		if n.get("model") != null and is_instance_valid(n.model):
			n.model.visible = not on


func _rakip(a: Dictionary, at: Vector3) -> Enemy:
	a["respawn"] = false
	a["xp"] = 0
	a["ryo"] = 0
	var e := Enemy.new()
	e.setup(a)
	get_tree().current_scene.add_child(e)
	e.global_position = at
	e.home = at
	e.team = "enemy"
	e.set_meta("faction", "duel")
	e.target = Game.player
	e.state = "chase"
	ClanTrait.duello(e)
	return e


## Düello bitene dek bekler; kazanırsa 1, kaybederse rakibin eriyen canı kadar
func _dovus_bekle(e: Enemy, sn: float) -> float:
	var d := {"son": -1.0, "en": 1.0}
	(e.get_node("ClanTrait") as ClanTrait).on_yield = func(won: bool): d["son"] = 1.0 if won else 0.2 + 0.5 * (1.0 - float(d["en"]))
	var t := 0.0
	while float(d["son"]) < 0.0 and t < sn:
		await get_tree().process_frame
		t += get_process_delta_time()
		if is_instance_valid(e) and e.max_hp > 0.0:
			d["en"] = minf(float(d["en"]), e.hp / e.max_hp)
	if float(d["son"]) < 0.0:   # süre doldu: hoca durdurur
		if is_instance_valid(e):
			e.queue_free()
		return 0.3 + 0.5 * (1.0 - float(d["en"]))
	return float(d["son"])


func _dovus() -> float:
	var GS = LazyFx.g("GeninSquad")
	var lv := int(Game.profile.get("level", 1))
	var kim: Node3D = hoca
	var a: Dictionary
	if rutbe() == 1 and not esler.is_empty():
		var i := int(kayit()["gun"]) % esler.size()
		kim = esler[i]
		a = GS.mate_arch(i, maxi(4, lv))
	elif rutbe() >= 2 and _takim():
		a = GS.sensei_arch(clampi(lv + 6, 20, 70))
	else:   # akademi: sınıf arkadaşı
		a = Enemy.archetype("genin_rival", int(kayit()["gun"]))
		a["no_clan"] = true
		a["level"] = maxi(2, lv)
		a["look"]["village"] = Progress.home()
		a["look"]["age"] = "child"
		a["look"]["band"] = null
		a["jutsu"] = []
	LazyFx.g("Stats").npc_ninja(a, maxi(3, int(a.get("level", lv))))
	var at: Vector3 = kim.global_position if kim != hoca else Missions.open_ground(hoca.global_position + Vector3(4, 0, 0), 8.0)
	if kim != hoca or rutbe() >= 2:
		_gizle(kim, true)
	Hud.banner(T("DÖVÜŞ İDMANI"), String(a["name"]).replace(" (takım)", "").replace(" (hoca)", ""), Color(0.9, 0.85, 0.55))
	var p := await _dovus_bekle(_rakip(a, at), 150.0)
	_gizle(kim, false)
	return p


func _takimca() -> float:
	var GS = LazyFx.g("GeninSquad")
	var lv := int(Game.profile.get("level", 1))
	var ds := []
	for i in esler.size():
		var a: Dictionary = GS.mate_arch(i, maxi(5, lv))
		LazyFx.g("Stats").npc_ninja(a, maxi(5, lv))
		a["hp"] = float(a["hp"]) * 2.0
		var e := Enemy.new()
		e.setup(a)
		e.team = "player"
		e.set_meta("teammate", true)
		e.set_meta("duello_yan", true)   # hoca onların da rakibi (Combat düşmanlık kuralı)
		get_tree().current_scene.add_child(e)
		e.global_position = esler[i].global_position
		e.home = e.global_position
		_gizle(esler[i], true)
		ds.append(e)
	var s: Dictionary = GS.sensei_arch(clampi(lv + 14, 25, 70))
	LazyFx.g("Stats").npc_ninja(s, clampi(lv + 14, 25, 70))
	_gizle(hoca, true)
	Hud.banner(T("ÜÇE KARŞI BİR"), GS.sensei_name(), Color(0.6, 0.85, 1.0))
	var p := await _dovus_bekle(_rakip(s, hoca.global_position), 170.0)
	var ayakta := 0
	for e in ds:
		if is_instance_valid(e):
			ayakta += 0 if e.is_dead() else 1
			e.queue_free()
	for n in esler + [hoca]:
		_gizle(n, false)
	return clampf(p * 0.8 + 0.1 * ayakta, 0.0, 1.0)


# ------------------------------------------------------------------ atış
func _atis() -> float:
	var inv: Dictionary = Game.profile["inventory"]
	inv["kunai"] = maxi(1, int(inv.get("kunai", 0)))
	inv["shuriken"] = maxi(1, int(inv.get("shuriken", 0)))
	const N := 10
	var isabet := 0
	var c: Vector3 = hoca.global_position
	var sure := 6.0 - 0.7 * rutbe()
	Hud.banner(T("ATIŞ ÇALIŞMASI"), T("%d hedef, kunai ya da shuriken [R at, T değiştir]") % N, Color(1, 0.8, 0.4))
	await get_tree().create_timer(1.6).timeout
	for i in N:
		var a := i * 2.4 + randf_range(-0.4, 0.4)
		var q: Vector3 = Missions.open_ground(c + Vector3(sin(a), 0, cos(a)) * randf_range(9.0, 15.0 + rutbe() * 3.0), 7.0)
		var d = LazyFx.g("TrainingDummy").new()
		d.set_meta("exam_target", true)
		d.set_meta("throw_only", true)
		get_tree().current_scene.add_child(d)
		d.global_position = q
		d.vis.scale.y = 0.05
		var tw: Tween = d.create_tween()
		tw.tween_property(d.vis, "scale:y", 1.0, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		Sfx.play("block", q, 0.9, 0.7)
		Missions.target_marker = q
		Hud.objective_progress(T("Hedef %d / %d   isabet %d") % [i + 1, N, isabet])
		var t := 0.0
		while t < sure and not d.has_meta("downed"):
			await get_tree().process_frame
			t += get_process_delta_time()
			if MissionWork.test_auto and t > 0.6:
				d.take_hit({"dmg": 50.0, "tool": "kunai", "attacker": Game.player, "dir": Vector3.FORWARD})
		var vurdu: bool = d.has_meta("downed")
		isabet += 1 if vurdu else 0
		Hud.float_text(T("İsabet!") if vurdu else T("Kaçtı"), Color(0.7, 1, 0.6) if vurdu else Color(1, 0.6, 0.5))
		await get_tree().create_timer(0.55 if vurdu else 0.1).timeout
		d.queue_free()
	Hud.objective_progress("")
	return isabet / float(N)


# ------------------------------------------------------------------ yaprak
func _yaprak() -> float:
	var W := MissionWork.I()
	var pl = Game.player
	W.busy_run = true
	W._lock(90.0)
	W._pose(pl, "seal", {"anim": "idle", "sit": "agura"})
	W._look_at(pl, hoca.global_position)
	var HY = load("res://scripts/combat/fx/klan_v2/hayatta.gd")
	var y: Node3D = HY.parca("sert_yaprak", "yaprak")
	var cam := Camera3D.new()
	get_tree().current_scene.add_child(cam)
	cam.fov = 38.0
	await W._wait(0.7)
	cam.current = true
	Hud.banner(T("YAPRAK ÇALIŞMASI"), T("Yaprak kayınca karşı yana bas [A / D]"), Color(0.6, 1.0, 0.65))
	const SURE := 16.0
	var x := 0.0
	var v := 0.0
	var t := 0.0
	var tutma := 0.0
	var dusme := 0
	var dus := -1.0
	var zor := 1.0 + 0.25 * rutbe()
	var ofs := randf() * 50.0
	while tutma < SURE and dusme < 3:
		await get_tree().process_frame
		var dt := get_process_delta_time()
		t += dt
		W._lock(5.0)
		var bas: Vector3 = W._bone(pl, "Head")
		var on: Vector3 = W._fd(pl)
		var yan: Vector3 = on.cross(Vector3.UP).normalized()
		var eg := _bas_egim(pl)   # baş eğilince alın da onunla gelir
		on = (eg * on).normalized()
		var ust: Vector3 = (eg * Vector3.UP).normalized()
		yan = on.cross(ust).normalized()
		var alin: Vector3 = bas + (ust * 0.165 + on * 0.162) * pl.model.age_scale
		var kd: Vector3 = W._fd(pl)
		cam.global_position = cam.global_position.lerp(alin + kd * 1.15 + Vector3.UP * 0.06 + yan * 0.25, 1.0 if t < 0.1 else 0.1)
		cam.look_at(alin - Vector3.UP * 0.12)
		if dus >= 0.0:   # yaprak süzülerek düşer, yenisi konur
			dus += dt
			y.global_position += (Vector3.DOWN * 0.45 + yan * sin(dus * 5.0) * 0.4) * dt
			y.rotate_object_local(Vector3.FORWARD, dt * 2.0)
			if dus > 1.4:
				dus = -1.0
				x = 0.0
				v = 0.0
			continue
		var g := Input.get_axis("left", "right")
		if MissionWork.test_auto:
			g = -signf(x + v * 0.35)
		# chakra dalgası: yavaş gezinen itme, yaprak kaydıkça hızlanır; oyuncunun karşı bastırması
		var it := (sin(t * 0.9 + ofs) + sin(t * 2.3 + ofs * 2.0) * 0.7) * 1.15 * zor * (0.6 + tutma / SURE)
		v += (it + x * 1.6 + g * 3.4) * dt
		v *= 1.0 - 0.9 * dt
		x += v * dt
		tutma += dt
		y.global_position = alin + yan * x * 0.07 * pl.model.age_scale - Vector3.UP * x * x * 0.03
		y.global_transform.basis = Basis(yan, on, yan.cross(on)).orthonormalized().rotated(on, -x * 0.5).scaled(Vector3.ONE * 0.085)
		y.set_instance_shader_parameter("ozu", 0.35 + 0.5 * (1.0 - absf(x)))
		Hud.objective_progress(T("Yaprağı tut  %d / %d sn") % [int(tutma), int(SURE)])
		if absf(x) > 1.0:
			dusme += 1
			dus = 0.0
			Sfx.play("poof", alin, 1.6, 0.3)
			Hud.float_text(T("Düştü! (%d / 3)") % dusme, Color(1, 0.7, 0.5))
	y.queue_free()
	Hud.objective_progress("")
	W._clear_pose(pl)
	W._release_player()
	W.busy_run = false
	cam.queue_free()
	pl.cam.current = true
	return clampf(tutma / SURE - 0.25 * dusme, 0.05, 1.0)


## Başın duruş pozundan şimdiki poza dönüşü (dünya ekseninde)
func _bas_egim(n: Node3D) -> Basis:
	var sk: Skeleton3D = n.model.skel
	var i := sk.find_bone("Head")
	if i < 0:
		return Basis()
	var s := sk.global_transform.basis.orthonormalized()
	return s * sk.get_bone_global_pose(i).basis.orthonormalized() * sk.get_bone_global_rest(i).basis.orthonormalized().inverse() * s.inverse()


# ------------------------------------------------------------------ gizlilik
func _gizli() -> float:
	var W := MissionWork.I()
	var pl = Game.player
	var h: Vector3 = Missions.open_ground(hoca.global_position, 10.0)
	var kur := MeshInstance3D.new()   # omuzdaki kırmızı kurdele
	var b := MB.new()
	b.add("box", Vector3(0, 0, 0), Vector3(0.07, 0.05, 0.03), Color(0.85, 0.16, 0.14))
	b.add("box", Vector3(-0.03, -0.12, 0), Vector3(0.045, 0.22, 0.008), Color(0.9, 0.2, 0.16), Vector3(0, 0, -7))
	b.add("box", Vector3(0.035, -0.1, 0), Vector3(0.045, 0.18, 0.008), Color(0.78, 0.13, 0.12), Vector3(0, 0, 9))
	kur.mesh = b.build(LazyFx.g("Props").toon())
	get_tree().current_scene.add_child(kur)
	Hud.banner(T("GİZLİLİK ÇALIŞMASI"), T("Önce uzaklaş, sonra sinerek ya da yürüyerek arkasından sokul. Döndüğünde kıpırdama."), Color(0.7, 0.8, 1.0))
	var yon := atan2(-(h.x - pl.global_position.x), -(h.z - pl.global_position.z))   # sırtı sana
	var hal := "bekle"   # bekle: uzaklaşmanı bekler | dinle | kuskulu | bak
	var kal := 1.0
	var hak := 3
	var t := 0.0
	var puan := 0.0
	var bak := yon
	var eski: Vector3 = pl.global_position
	hoca.fixed_face = true
	while hak > 0 and t < 150.0:
		await get_tree().process_frame
		var dt := get_process_delta_time()
		t += dt
		kal -= dt
		if not is_instance_valid(hoca):
			break
		var d: Vector3 = pl.global_position - hoca.global_position
		var uz := Vector2(d.x, d.z).length()
		var hiz: float = (pl.global_position - eski).length() / maxf(dt, 0.001)
		eski = pl.global_position
		hoca.stand_face = lerp_angle(hoca.stand_face, bak, minf(1.0, dt * 7.0))
		W._face(hoca, hoca.stand_face)
		var sirt: Vector3 = -Vector3(-sin(hoca.stand_face), 0, -cos(hoca.stand_face))
		kur.global_position = W._bone(hoca, "Head") + Vector3.DOWN * 0.24 + sirt * 0.17
		kur.rotation.y = atan2(sirt.x, sirt.z)
		var gor := false
		match hal:
			"bekle":
				if uz > 14.0:
					hal = "dinle"
					kal = randf_range(2.6, 4.2)
					yon = atan2(d.x, d.z)   # sırtını döner
					bak = yon
					Hud.msg(T("Hoca sırtını döndü. Şimdi!"), Color(0.75, 0.95, 1.0))
			"dinle":
				if uz < 11.0 and hiz > (4.6 if pl.get("lay_low") else 3.0):
					gor = true   # ayak sesi
				elif kal <= 0.0:
					hal = "kuskulu"
					kal = 0.75
					W._say(hoca, "...?", 0.9)
			"kuskulu":
				if kal <= 0.0:
					hal = "bak"
					kal = randf_range(1.4, 2.2)
					bak = atan2(-d.x, -d.z)
			"bak":
				if kal < 1.2 and hiz > 0.7 and _gorur(hoca, pl):
					gor = true
				elif kal <= 0.0:
					hal = "dinle"
					kal = randf_range(2.2, 4.4)
					bak = atan2(d.x, d.z)
		match hal:   # her aşamada ne yapılacağı yazar (yalnız "Kurdeleyi al" yazınca oyuncu dibinde bekleyip takılıyordu)
			"bekle":
				Hud.objective_progress(T("Önce hocadan uzaklaş   %d / 15 m   hak %d") % [mini(int(uz), 15), hak])
			"bak":
				Hud.objective_progress(T("Kıpırdama, hoca bakıyor!   mesafe %d m   hak %d") % [int(uz), hak])
			_:
				Hud.objective_progress(T("Kurdele için arkasından sokul: sin ya da yürü, koşma   mesafe %d m   hak %d") % [int(uz), hak])
		if gor:
			hak -= 1
			hal = "bekle"
			bak = atan2(-d.x, -d.z)
			W._say(hoca, T(["Gördüm seni. Baştan!", "Ayak seslerin köyü uyandırır. Baştan!", "Nefesini bile duydum. Baştan!"].pick_random()), 2.4)
			Hud.float_text(T("Yakalandın"), Color(1, 0.6, 0.5))
		elif hal in ["dinle", "kuskulu"] and uz < 1.7:
			puan = 0.4 + 0.2 * hak
			break
	if puan > 0.0:
		Sfx.play("pickup", pl.global_position, 1.2, 0.9)
		var tw := kur.create_tween()
		tw.tween_property(kur, "global_position", W._hand(pl, "R"), 0.25)
		await tw.finished
		bak = atan2(-(pl.global_position.x - hoca.global_position.x), -(pl.global_position.z - hoca.global_position.z))
		hoca.stand_face = bak
		W._face(hoca, bak)
		W._say(hoca, T("Ha?! Ne zaman..."), 2.0)
	kur.queue_free()
	Hud.objective_progress("")
	await get_tree().create_timer(0.8).timeout
	return maxf(puan, 0.1)


## Hocanın gözünden oyuncuya açık görüş var mı (kaya, ağaç, bina arkası görünmez)
func _gorur(h: Node3D, pl: Node3D) -> bool:
	var a := h.global_position + Vector3.UP * 1.5
	var b := pl.global_position + Vector3.UP * (0.6 if pl.get("lay_low") else 1.1)
	if a.distance_to(b) > 34.0:
		return false
	var q := PhysicsRayQueryParameters3D.create(a, b)
	q.exclude = [pl.get_rid()] if pl is CollisionObject3D else []
	var r := pl.get_world_3d().direct_space_state.intersect_ray(q)
	return r.is_empty() or (r["position"] as Vector3).distance_to(b) < 0.8


# ------------------------------------------------------------------ yaban dersi (Kamp sistemi)
func _yaban_ver() -> void:
	var inv: Dictionary = Game.profile["inventory"]
	if int(inv.get("kamp_takimi", 0)) <= 0 and Game.profile.get("kamp", {}).is_empty():
		inv["kamp_takimi"] = 1
		Hud.msg(T("%s sana bir Kamp Takımı verdi (Çanta).") % hoca_adi(), Color(0.85, 1, 0.75), 5.0)
	var s: Array = Missions._spot(Progress.home(), 60.0, 220.0)
	var q := Game.from_map(Vector2(float(s[0]), float(s[1])))
	kayit()["yaban"] = {"gun": kayit()["gun"]}
	kayit()["son"] = kayit()["gun"]
	Game.profile["waypoint"] = [q.x, q.y, q.z, T("Kamp için iyi bir yer")]
	Game.profile["track"] = "waypoint"
	Hud.objective_progress(T("Yabanda kamp kur ve ateşi yak"))


func _yaban_bak() -> void:
	var k := kayit()
	if not k.has("yaban"):
		return
	if float(Game.profile.get("kamp", {}).get("ates", 0.0)) > 0.0:
		k.erase("yaban")
		Hud.objective_progress("")
		var w = Game.profile.get("waypoint")
		if w is Array and w.size() > 3 and String(w[3]) == T("Kamp için iyi bir yer"):
			Game.profile.erase("waypoint")
		var LK = LazyFx.g("Kamp")
		LK.kazan("ates", 2.0)
		_bitir("yaban", 1.0)
	elif int(k["gun"]) > int(k["yaban"]["gun"]) + 1:
		k.erase("yaban")   # iki gün geçti: ders düştü
		Hud.objective_progress("")


# ------------------------------------------------------------------ akademi dersi (sınıfta)
## Akademi hocasının konuşmasına eklenir; ders günü değilse boş
static func ders_secenek() -> Array:
	var k := kayit()
	if rutbe() > 2 or int(k["son"]) == int(k["gun"]) or konu() != "ders" or Missions.quiet():
		return []
	return [{"label": T("Bugünkü derse gir"), "cb": func(): I().ders()}]


func ders() -> void:
	aktif = "ders"
	var W := MissionWork.I()
	var pl = Game.player
	W._pose(pl, "rest", {"anim": "idle", "sit": "seiza"})
	W._lock(4.0)
	await W._wait(1.2)
	var h: Array = (Exams.ACADEMY_Q if rutbe() == 0 else SORULAR + Exams.ACADEMY_Q.slice(8)).duplicate()
	h.shuffle()
	LazyFx.g("ExamUI").written({"title": T("Akademi Dersi"), "subtitle": T("5 soru • 75 saniye"), "questions": h.slice(0, 5), "time": 75.0}, func(r):
		W._clear_pose(pl)
		W._release_player()
		var w = Game.profile.get("waypoint")
		if w is Array and w.size() > 3 and String(w[3]) == T("Sabah antrenmanı"):
			Game.profile.erase("waypoint")
		_yer = Vector3.INF
		_bitir("ders", float(r["correct"]) / maxf(1.0, float(r["total"])))
		aktif = "")
