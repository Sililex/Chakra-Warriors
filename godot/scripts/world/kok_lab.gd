extends Node
## Kök'ün Terk Edilmiş Laboratuvarı (2026-12-31 oyuncular: işaret kayboluyor, dövüş araya girince bir daha başlamıyor).
## Artık görev değil, içine girilen gerçek bir yer: kapısı herkese açık, ilerleme kayıtta durur (ölüm, kaçış, başka görev silmez).
## Akış: 5 deney kaydı -> Kırk Yedi Numara uyanır -> hücre kabı -> nakil, laboratuvarı basan Kök ajanlarına dayan.
## Model: plan/blender/kok_lab (iç, dış, hücre kabı). Kayıt: Game.profile["kok_lab"] = {kayit: [no], denek: bool, bildi: bool, tamam: bool}
const D := "res://assets/world_bl/kok_lab/"
const AD := "Kök'ün Terk Edilmiş Laboratuvarı"
const YESIL := Color(0.45, 0.95, 0.62)
const KAP := Vector3(0.0, 1.13, 44.8)
const KIRK_YEDI := Vector3(8.0, 0.1, 36.8)   # tüpünün önü
const DALGA := [2, 3, 3]
## [x, yükseklik, derinlik, etkileşim yarıçapı, başlık, yazı]
const KAYIT := [
	[1.55, 0.95, 10.2, 1.9, "Deney kaydı 1: Emir", "Bu yer köyün hiçbir haritasında yok. Kök'ün emriyle açıldı, Hokage'ye söylenmeyecek. Amaç: Shodai'nin hücrelerini yabancı bir bedende yaşatmak ve Mokuton'u köye geri getirmek."],
	[-20.5, 0.95, 26.3, 2.4, "Deney kaydı 2: Liste", "Altmış satır, altmış numara. Hiçbirinin adı yazılmamış. Elli dokuz satırın üstü çizili. Son satırın yanında tek kelime var: «yaşıyor»."],
	[20.5, 0.95, 30.8, 2.4, "Deney kaydı 3: Nakil", "Hücre bedene girince önce bedenle savaşır. Zayıf beden ağaca döner. Dayanan bedende Mokuton uyanır ama chakra bedeli hiç geçmez."],
	[-7.5, 0.06, 32.4, 2.0, "Deney kaydı 4: Kırık tüp", "Camlar içeriden kırıldı. Bekçi, Kırk Yedi Numara'nın öldüğünü yazmış. Kimse tüpü açıp bakmamış."],
	[-4.4, 1.2, 45.4, 2.4, "Deney kaydı 5: Son gün", "Yeri boşaltıyoruz. Kalan tek hücre kabını taşıyacak vakit yok, kaidesinde bırakıldı. Kırk Yedi Numara'nın tüpünden ses geliyor. Dönmeyeceğiz."],
]

static var _dis: Node3D = null    # dağdaki giriş
static var _kapi := {}            # giriş kapısının etkileşim kaydı
static var _oda = null    # içerideyken

var it: Interiors
var denek: Enemy = null
var ajan: Array = []
var dalga := -1        # -1: dayanma başlamadı
var ara := 0.0
var kap: Node3D
var _nakil := false
var _yaprak: Array = []   # okunmamış kayıtların parşömenleri


static func T(s: String) -> String:
	return LazyFx.g("Lang").t(s)


static func kayit() -> Dictionary:
	if not Game.profile.get("kok_lab") is Dictionary:
		Game.profile["kok_lab"] = {"kayit": [], "denek": false, "bildi": false, "tamam": false}
	return Game.profile["kok_lab"]


static func okunan() -> Array:   # kayıttan ondalık döner: tam sayıya çevrilir
	return (kayit()["kayit"] as Array).map(func(v): return int(v))


static func bitti() -> bool:
	return bool(kayit().get("tamam", false)) or Progress.has_nature("mokuton")


# ------------------------------------------------------------------ dünya
## Dağın eteğindeki giriş: tek model, önü güneye (Builder yereli: kuzey = model arkası)
static func dis_kur(b: Builder, g: Callable) -> void:
	var y := INF
	for q in [Vector2(0, -1), Vector2(-4, -3), Vector2(4, -3), Vector2(-7, -2), Vector2(7, -2)]:
		y = minf(y, float(g.call(q.x, q.y)))
	y += 0.45
	var n: Node3D = (load(D + "kl_dis.glb") as PackedScene).instantiate()
	b.root.add_child(n)
	n.global_position = b.w(Vector3(0, y, 0))
	_dis = n
	b._grass_clear(b.w(Vector3(0, y, 1.0)), Vector3(8.0, 0.1, 10.0), 0.0)
	for s in [-1.0, 1.0]:
		var l := OmniLight3D.new()
		l.light_color = Color(1.0, 0.72, 0.40)
		l.light_energy = 1.6
		l.omni_range = 8.0
		l.distance_fade_enabled = true
		l.distance_fade_begin = 60.0
		l.distance_fade_length = 20.0
		b.root.add_child(l)
		l.global_position = b.w(Vector3(3.4 * s, y + 1.9, -2.9))
	var onu := b.w(Vector3(0, 0, -5.2))
	onu.y = Game.ground_height(onu.x, onu.z) + 0.2
	_kapi = {"pos": b.w(Vector3(0, y + 0.3, -0.6)), "radius": 4.5, "kind": "enter", "label": "[F] Laboratuvara gir", "room": "kok_lab", "vid": "", "out": onu}
	Interact.add(_kapi)


static func kapi_yeri() -> Vector3:
	return _kapi.get("pos", Vector3.INF)


## LegendPaths._process, 2 saniyede bir
static func tik() -> void:
	if _kapi.is_empty() or Game.player == null:
		return
	if is_instance_valid(_dis) and not Interact.items.any(func(x): return is_same(x, _kapi)):
		Interact.add(_kapi)   # kapı bir başka yer silinirken listeden düştüyse geri gelir
	_eski_gorev()
	var k := kayit()
	if bool(k["bildi"]) or bitti():
		return
	var pl = Game.player
	var u := Vector2(pl.global_position.x - _kapi["pos"].x, pl.global_position.z - _kapi["pos"].z).length()
	if u < 140.0 and (Interiors.inst == null or Interiors.inst.inside == ""):
		k["bildi"] = true
		Hud.msg(T("Kök'ün terk edilmiş laboratuvarını buldun. Haritana işlendi; L tuşuyla yine takip edebilirsin."), YESIL, 6.0)
	elif int(Game.profile.get("level", 1)) >= KgPaths.LAB_LEVEL and String(Game.profile.get("clan", "")) != "senju" and Missions.active().is_empty() and not Hud.dialog_open() and not Game.ui_open:
		k["bildi"] = true
		Hud.msg(T("Bir söylenti duydun: Kök'ün Ateş Ülkesi'nde terk ettiği laboratuvarda Shodai'nin hücreleri duruyormuş. L tuşuyla takip edebilirsin."), YESIL, 8.0)
		LazyFx.g("Journal").add("Kök'ün Ateş Ülkesi'ndeki terk edilmiş laboratuvarını duydum.", "milestone")


## Eski sürümde bu iş bir görevdi: yarım kalan görev kapanır, yapılan kısmı laboratuvarın kendi kaydına geçer (itibar kaybı yok)
static func _eski_gorev() -> void:
	var m: Dictionary = Missions.active()
	if String(m.get("kg", "")) != "mokuton_nakil":
		return
	var a := int(m.get("step", 0))
	var k := kayit()
	if a >= 2:
		k["kayit"] = [0, 1, 2, 3, 4]
	if a >= 3:
		k["denek"] = true
	k["bildi"] = true
	Missions._cleanup()
	Game.profile["active_mission"] = {}
	Game.profile["track"] = "lab"
	Hud.objective_changed()
	Hud.msg(T("Senju Hücresi işi artık görev değil: laboratuvarın içine gir, kaldığın yerden sürer."), YESIL, 7.0)


## Takip satırı (L tuşu / harita): biliniyor ve bitmemişse
static func takipte() -> bool:
	return not Game.profile.is_empty() and bool(kayit()["bildi"]) and not bitti() and not _kapi.is_empty()


static func hedef() -> Dictionary:
	if not takipte():
		return {}
	if is_instance_valid(_oda):
		return {"pos": _oda._siradaki(), "name": T(_oda._is())}
	return {"pos": _kapi["pos"], "name": T(AD)}


static func isaretle() -> void:
	kayit()["bildi"] = true
	Game.profile["track"] = "lab"
	Hud.objective_changed()


# ------------------------------------------------------------------ oda
static func kur(o: Interiors) -> void:
	var n: Node3D = (load(D + "kl_ic.glb") as PackedScene).instantiate()
	o.room.add_child(n)
	n.global_position = o.origin
	o.act(0, 1.0, 2.4, "exit", "[F] Dışarı çık")
	var sari := Color(1.0, 0.80, 0.52)
	o.lamp(0, 3.2, 6.6, sari, 1.5, 7.5, false)
	o.lamp(0, 3.0, 13.2, sari, 1.2, 7.0, false)
	for d in [22.0, 31.0, 40.0]:
		o.lamp(0, 7.0, d, sari, 3.0, 17.0, false)   # gölge yok: tavan borularının gölgesi bütün duvarı kesiyordu
	for q in [Vector2(-9.7, 22.0), Vector2(9.7, 31.0), Vector2(-9.7, 38.6), Vector2(9.7, 42.4), Vector2(9.7, 18.6)]:
		o.lamp(q.x * 0.76, 2.4, q.y, YESIL, 1.8, 8.0, false)
	o.lamp(0, 3.2, 47.0, YESIL, 2.4, 13.0, false)
	o.lamp(0, 8.0, 48.5, YESIL, 1.4, 10.0, false)
	o.lamp(-20.5, 3.1, 26.6, sari, 2.4, 11.0, false)
	o.lamp(20.5, 2.5, 26.6, Color(1.0, 0.95, 0.84), 2.6, 11.0, false)
	var c = new()
	c.it = o
	_oda = c
	o.room.add_child(c)
	c._kur()


func _kur() -> void:
	for i in KAYIT.size():
		var q: Array = KAYIT[i]
		it.act(q[0], q[2], q[3], "kg_site", "[F] Deney kaydını oku", {"site": "lab", "is": "kayit", "no": i})
		var p := _parsomen()
		it.room.add_child(p)
		p.global_position = it.L(q[0], q[1], q[2])
		p.rotation.y = i * 1.3
		p.visible = not i in okunan()
		_yaprak.append(p)
	it.act(KAP.x, KAP.z - 0.9, 2.6, "kg_site", "[F] Hücre kabına bak", {"site": "lab", "is": "kap"})
	if not bitti():
		kap = (load(D + "kl_kap.glb") as PackedScene).instantiate()
		it.room.add_child(kap)
		kap.global_position = it.L(KAP.x, KAP.y, KAP.z)
		it.lamp(KAP.x, KAP.y + 0.9, KAP.z - 0.5, YESIL, 1.2, 4.0, false)


## Okunmamış kaydın üstünde duran açık tomar: iki uçta kıvrım, ortada yazılı kâğıt
func _parsomen() -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var kg := Color(0.93, 0.86, 0.66)
	var dort := func(a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color):
		for v in [a, b, c, a, c, d]:
			st.set_color(col)
			st.add_vertex(v)
	dort.call(Vector3(-0.26, 0.015, -0.15), Vector3(0.26, 0.015, -0.15), Vector3(0.26, 0.015, 0.15), Vector3(-0.26, 0.015, 0.15), kg)
	for i in 7:
		var x := -0.2 + i * 0.065
		dort.call(Vector3(x, 0.018, -0.11), Vector3(x + 0.022, 0.018, -0.11), Vector3(x + 0.022, 0.018, 0.04 + 0.02 * (i % 4)), Vector3(x, 0.018, 0.04 + 0.02 * (i % 4)), Color(0.16, 0.12, 0.10))
	for s in [-1.0, 1.0]:
		for i in 10:
			var a0 := TAU * i / 10.0
			var a1 := TAU * (i + 1) / 10.0
			var m := Vector3(0.28 * s, 0.045, 0)
			var u0 := Vector3(cos(a0), sin(a0), 0) * 0.045
			var u1 := Vector3(cos(a1), sin(a1), 0) * 0.045
			dort.call(m + u0 - Vector3(0, 0, 0.16), m + u1 - Vector3(0, 0, 0.16), m + u1 + Vector3(0, 0, 0.16), m + u0 + Vector3(0, 0, 0.16), kg.darkened(0.12) if i % 2 else kg)
	st.generate_normals()
	var mt := StandardMaterial3D.new()
	mt.vertex_color_use_as_albedo = true
	mt.vertex_color_is_srgb = true
	mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	mt.emission_enabled = true
	mt.emission = Color(0.55, 0.42, 0.18)
	mt.emission_energy_multiplier = 0.5
	var n := MeshInstance3D.new()
	n.mesh = st.commit()
	n.material_override = mt
	return n


func _exit_tree() -> void:
	if _oda == self:
		_oda = null
	for e in ajan + [denek]:
		if is_instance_valid(e):
			e.queue_free()


## Şu an yapılacak iş ve yeri (takip oku içeride buna bakar)
func _is() -> String:
	if dalga >= 0:
		return "Kök ajanlarına dayan"
	if okunan().size() < KAYIT.size():
		return "Deney kayıtlarını oku"
	if not bool(kayit()["denek"]):
		return "Kırk Yedi Numara'yı durdur"
	return "Hücre kabını aç"


func _siradaki() -> Vector3:
	var ok := okunan()
	if dalga >= 0:
		for e in ajan:
			if is_instance_valid(e) and not e.dead:
				return e.global_position
	elif ok.size() < KAYIT.size():
		var iyi := Vector3.INF
		for i in KAYIT.size():
			var p := it.L(KAYIT[i][0], KAYIT[i][1], KAYIT[i][2])
			if not i in ok and (iyi == Vector3.INF or p.distance_to(Game.player.global_position) < iyi.distance_to(Game.player.global_position)):
				iyi = p
		return iyi
	elif not bool(kayit()["denek"]):
		return denek.global_position if is_instance_valid(denek) else it.L(KIRK_YEDI.x, KIRK_YEDI.y, KIRK_YEDI.z)
	return it.L(KAP.x, KAP.y, KAP.z)


func _process(dt: float) -> void:
	var pl = Game.player
	if pl == null or it.busy or it.inside != "kok_lab" or bitti():
		return
	# Kırk Yedi Numara: kayıtlar okununca, sen salondayken tüpünden çıkar. Kaçıp dönersen yine orada bekler
	if okunan().size() >= KAYIT.size() and not bool(kayit()["denek"]):
		if denek == null and not Hud.dialog_open() and it.origin.z - pl.global_position.z > 17.0:
			_denek_uyan()
		elif denek != null and (not is_instance_valid(denek) or denek.dead):
			kayit()["denek"] = true
			denek = null if not is_instance_valid(denek) else denek
			Hud.banner(T("KIRK YEDİ NUMARA DURDU"), T("Dipteki kaidede son hücre kabı duruyor."), YESIL)
			Hud.objective_changed()
			Game.save_soon()
	if dalga < 0:
		return
	ajan = ajan.filter(func(e): return is_instance_valid(e) and not e.dead)
	if not ajan.is_empty():
		return
	ara -= dt
	if ara > 0.0:
		return
	if dalga >= DALGA.size():
		_bitir()
		return
	var n: int = maxi(Combat.foe_count(int(DALGA[dalga])), 2 if dalga == DALGA.size() - 1 else 1)
	for i in n:
		ajan.append(_dusman(_ajan(i), Vector3((i - (n - 1) * 0.5) * 2.4, 0.1, 18.4)))
	dalga += 1
	ara = 2.5
	Hud.msg(T("Kök ajanları laboratuvarı bastı (%d / %d)") % [dalga, DALGA.size()], Color(1.0, 0.7, 0.5), 3.0)


func _dusman(a: Dictionary, yer: Vector3) -> Enemy:
	a["respawn"] = false
	a["no_world"] = true
	a["no_clan"] = true
	a["npc_curve"] = true
	a["hp"] = (180.0 + int(a["level"]) * 18.0) * float(a.get("can_kat", 1.0))
	a["power"] = LazyFx.g("Stats").npc_power(int(a["level"])) * float(a.get("guc_kat", 1.0))
	var e := Enemy.new()
	e.setup(a)
	e.team = "enemy"
	e.set_meta("respawn", false)
	Game.player.get_tree().current_scene.add_child(e)
	e.global_position = it.L(yer.x, yer.y, yer.z)
	e.home = e.global_position
	e.wander_to = e.global_position
	e.target = Game.player
	return e


func _ajan(i: int) -> Dictionary:
	var a := Enemy.archetype("rogue", i + dalga)
	Enemy.arm(a)
	a["name"] = "Kök Ajanı"
	a["level"] = 28 + dalga * 2
	a["look"] = Interiors.anbu_look(["anbu_kedi", "anbu_kurt", "anbu_kus"][(i + dalga) % 3], i + dalga * 3)
	return a


func _denek_uyan() -> void:
	var a := Enemy.archetype("rogue", 2)
	a["name"] = "Kaçak Denek: Kırk Yedi Numara"
	a["level"] = 34
	a["can_kat"] = 2.5
	a["guc_kat"] = 1.15
	a["guard"] = 0.35
	a["sub"] = 0.1
	a["senju_cells"] = true
	a["element"] = "doton"
	a["jutsu"] = ["mokuton_shichuka", "mokuton_renchuka", "mokuton_mokusatsu_shibari_no_jutsu", "mokuton_daisoju"]
	a.erase("auto_jutsu")
	var lk: Dictionary = a["look"]
	if lk.get("skin") is Color:
		lk["skin"] = (lk["skin"] as Color).lerp(Color(0.52, 0.50, 0.36), 0.6)
	lk["band"] = null
	denek = _dusman(a, KIRK_YEDI)
	Sfx.play("hurt", denek.global_position, 0.6)
	Hud.banner(T("KIRK YEDİ NUMARA"), T("Tüplerin arasından biri çıktı. Bedeninin yarısı ağaca dönmüş."), Color(1.0, 0.6, 0.45))
	Hud.objective_changed()


## Progress "kg_site" -> KgPaths.interact_site -> burası
static func etkiles(q: Dictionary) -> void:
	if not is_instance_valid(_oda):
		return
	if String(q.get("is", "")) == "kayit":
		_oda._oku(int(q["no"]))
	else:
		_oda._kaba_bak()


func _oku(i: int) -> void:
	var q: Array = KAYIT[i]
	var ok := okunan()
	if not i in ok:
		ok.append(i)
		kayit()["kayit"] = ok
		kayit()["bildi"] = true
		_yaprak[i].visible = false
		Game.save_soon()
		Hud.objective_changed()
	Hud.dialog(T(q[4]), T(q[5]) + "\n\n" + T("Okunan kayıt: %d / %d") % [ok.size(), KAYIT.size()], [])


## Nakle engel olan şey; yoksa ""
static func engel() -> String:
	var p: Dictionary = Game.profile
	if String(p.get("clan", "")) == "senju":
		return T("Senju kanı zaten bu hücreleri taşıyor.")
	if Gear.eff_rank(p) < 2:
		return T("Kayıtlara bakılırsa denekler en az Chūnin seviyesindeymiş. Bedenin henüz dayanamaz.")
	if int(p.get("level", 1)) < KgPaths.LAB_LEVEL:
		return T("Henüz hazır değilsin (Güç %d gerekli).") % KgPaths.LAB_LEVEL
	if okunan().size() < KAYIT.size():
		return T("Naklin nasıl yapıldığını bilmiyorsun: önce beş deney kaydını oku (%d / %d).") % [okunan().size(), KAYIT.size()]
	if not bool(kayit()["denek"]):
		return T("Kırk Yedi Numara hâlâ ayakta: önce onu durdur.")
	return ""


func _kaba_bak() -> void:
	if _nakil or dalga >= 0:
		return
	if bitti():
		Hud.dialog(T("Hücre Kabı"), T("Kaide boş. Kan ve hücre zaten bedeninde, ustalaşmaya devam et."), [])
		return
	var anlat := T("Yeşil sıvının içinde Shodai'nin hâlâ yaşayan hücreleri duruyor.") + "\n\n" + T("Nakil Mokuton'u açar ama bedenin hücrelerle savaşır: Mokuton teknikleri %30 fazla chakra yer, Hashirama seviyesi teknikler (Mokujin, Mokuryū, Shin Sūsenju...) hiç açılmaz.")
	var e := engel()
	if e != "":
		Hud.dialog(T("Hücre Kabı"), anlat + "\n\n" + e, [])
		return
	Hud.dialog(T("Hücre Kabı"), anlat + "\n\n" + T("Hücreler kök salarken Kök ajanları gelecek. Kaçar ya da düşersen kap kaidesinde kalır, yeniden denersin."), [{"label": T("Nakle gir"), "cb": _nakle_gir}])


func _nakle_gir() -> void:
	var pl = Game.player
	if _nakil or dalga >= 0 or engel() != "":
		return
	_nakil = true
	pl.input_locked = maxf(pl.input_locked, 2.6)
	pl.velocity = Vector3.ZERO
	pl.model.play("cast_out", 0.1, 0.6, true)
	Sfx.play("seal", pl.global_position, 0.8)
	var sar := _sarmal(pl)
	var t := 0.0
	while t < 2.6:
		await get_tree().process_frame
		if not is_instance_valid(self) or not is_inside_tree() or not is_instance_valid(sar):
			return
		t += get_process_delta_time()
		sar.global_position = pl.global_position
		(sar.material_override as ShaderMaterial).set_shader_parameter("ilerle", clampf(t / 1.7, 0.0, 1.0))
		(sar.material_override as ShaderMaterial).set_shader_parameter("sol", clampf((t - 1.9) / 0.7, 0.0, 1.0))
	sar.queue_free()
	kap.visible = false
	_nakil = false
	dalga = 0
	ara = 0.4
	Hud.banner(T("HÜCRELER KÖK SALIYOR"), T("Laboratuvarı basan Kök ajanlarına dayan."), YESIL)
	Hud.objective_changed()


## Yerden çıkıp bedeni saran canlı kökler: ilerledikçe uzar, sonunda bedene çekilip söner
func _sarmal(pl: Node3D) -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 7:
		var f := TAU * k / 7.0
		var yon := 1.0 if k % 2 == 0 else -1.0
		var orta := func(u: float) -> Vector3:
			var r := lerpf(1.25, 0.34, smoothstep(0.0, 0.35, u)) + 0.05 * sin(u * 19.0 + k)
			return Vector3(cos(f + yon * u * 4.6) * r, 0.03 + 1.55 * maxf(0.0, u - 0.18) / 0.82, sin(f + yon * u * 4.6) * r)
		for i in 34:
			var u0 := i / 34.0
			var u1 := (i + 1) / 34.0
			var a: Vector3 = orta.call(u0)
			var b: Vector3 = orta.call(u1)
			var d := (b - a).normalized()
			var x := d.cross(Vector3.UP).normalized()
			var y := x.cross(d)
			for q in 6:
				var g0 := TAU * q / 6.0
				var g1 := TAU * (q + 1) / 6.0
				var r0 := 0.050 * (1.0 - u0 * 0.8)
				var r1 := 0.050 * (1.0 - u1 * 0.8)
				var n0 := x * cos(g0) + y * sin(g0)
				var n1 := x * cos(g1) + y * sin(g1)
				for v in [[a + n0 * r0, n0, u0, g0], [b + n0 * r1, n0, u1, g0], [b + n1 * r1, n1, u1, g1], [a + n0 * r0, n0, u0, g0], [b + n1 * r1, n1, u1, g1], [a + n1 * r0, n1, u0, g1]]:
					st.set_normal(v[1])
					st.set_uv(Vector2(v[2], v[3] / TAU))
					st.add_vertex(v[0])
	var sh := Shader.new()
	sh.code = Game.sh("""shader_type spatial;
render_mode cull_disabled;
uniform float ilerle = 0.0;
uniform float sol = 0.0;
void fragment() {
	if (UV.x > ilerle || UV.x < sol) { discard; }
	float lif = 0.5 + 0.5 * sin(UV.y * 25.0 + UV.x * 60.0);
	float uc = smoothstep(ilerle - 0.12, ilerle, UV.x);
	ALBEDO = mix(vec3(0.20, 0.11, 0.05), vec3(0.42, 0.27, 0.14), lif);
	ROUGHNESS = 0.8;
	EMISSION = vec3(0.35, 1.0, 0.50) * (uc * 1.6 + 0.25 * step(0.86, lif));
}""")
	var m := ShaderMaterial.new()
	m.shader = sh
	var n := MeshInstance3D.new()
	n.mesh = st.commit()
	n.material_override = m
	it.room.add_child(n)
	n.global_position = pl.global_position
	return n


func _bitir() -> void:
	dalga = -1
	kayit()["tamam"] = true
	if String(Game.profile.get("track", "")) == "lab":
		Game.profile["track"] = ""
	LazyFx.g("KgPaths").quest_done({"kg": "mokuton_nakil"}, true)
	LazyFx.g("Journal").add("Kök'ün laboratuvarında Shodai'nin hücreleri bedenime kök saldı. Mokuton uyandı.", "milestone")
	Hud.objective_changed()
	Game.save_soon()
