extends RefCounted
## Yasak teknik laboratuvarı (yılan ininin tabakhanesi, yalnız inin sahibi): yenilen ninjanın bedeni ine gönderilir, dikiş masasında
## bildiği bir tekniğin izi çözülür. Tutarsa parşömeni çıkar (elle mühür çalışarak öğrenilir), tutmazsa denek ayaklanır, kuyudan dışarı kaçar.
## Kayıt: LegendPaths.st_of("yilan")["lab"] = {"beden": [{name, level, arch}], "n": deneme sayısı}
const D := "res://assets/world_bl/yilan_ini/"
const EN_COK := 3
const BEDEL := 0.4       # en yüksek chakranın bu kadarı
const MASA := Vector2(23.0, 31.2)   # tabakhanede (plan koordinatı)
const RENK := Color(0.80, 0.72, 0.94)
static var _askida: Array = []
static var _mesgul := false


static func T(s: String) -> String:
	return LazyFx.g("Lang").t(s)


static func kayit() -> Dictionary:
	var d = LegendPaths.st_of("yilan")
	if not d.get("lab") is Dictionary:
		d["lab"] = {"beden": [], "n": 0}
	return d["lab"]


## Bedenin bildiği, parşömene geçebilecek ve oyuncunun doğasına uyan yeni teknikler
static func teknikler(arch: Dictionary) -> Array:
	var o := []
	var JC = LazyFx.g("JutsuCalisma")
	for jid in arch.get("jutsu", []):
		var id := esya(String(jid))
		if id != "" and not JC.biliyor(jid) and JC.parsomen(jid) == "" and Progress.element_block(jid) == "" and not jid in o:
			o.append(String(jid))
	return o


static func esya(jid: String) -> String:
	if String(Data.items.get("scroll_" + jid, {}).get("jutsu", "")) == jid:
		return "scroll_" + jid
	for id in Data.items:
		if Data.items[id] is Dictionary and String(Data.items[id].get("kind", "")) == "scroll" and String(Data.items[id].get("jutsu", "")) == jid:
			return String(id)
	return ""


# ------------------------------------------------------------------ ceset
static func ister(e: Node) -> bool:
	if not LegendPaths.sahip() or not (e is Enemy) or e is ShadowClone or e.has_meta("ini_denek"):
		return false
	if float(e.size) >= 2.0 or e.arch.has("beast") or e.has_meta("teammate") or String(e.team) == "player":
		return false
	if e.has_meta("pain_path") or e.has_meta("summon") or e.has_meta("clone") or not (e.arch.get("look") is Dictionary):
		return false
	return not teknikler(e.arch).is_empty()


static func hedef() -> Node3D:
	if Game.player == null or not LegendPaths.sahip() or (kayit()["beden"] as Array).size() >= EN_COK:
		return null
	for f in Game.player.get_tree().get_nodes_in_group("ini_ceset"):
		if is_instance_valid(f) and not f.is_queued_for_deletion() and not f.has_meta("pain_taken") and f.global_position.distance_to(Game.player.global_position) < 3.5:
			return f
	return null


## LegendPaths._process: yaklaşınca bedenin üstünde yazı
static func tara() -> void:
	var f := hedef()
	if f != null and not f.has_meta("ini_yazi"):
		f.set_meta("ini_yazi", true)
		Combat.popup_text(f.global_position + Vector3.UP * 1.2, T("[F] Bedeni ine gönder"), RENK)


static func al(f: Node3D) -> void:
	if Eyes_pein(f):   # Rinnegan sahibi: iki kullanım da mümkün, seçim oyuncunun
		Hud.dialog(T("Bu beden"), T("Bedeni Pein yolu için mi alacaksın, yoksa inin tabakhanesine mi göndereceksin?"), [
			{"label": T("Kara alıcı sapla"), "cb": func(): LazyFx.g("SixPaths").take(f)},
			{"label": T("İne gönder"), "cb": func(): gonder(f)}])
		return
	gonder(f)


static func Eyes_pein(f: Node3D) -> bool:
	return f.is_in_group("pain_corpses") and not f.has_meta("pain_taken")


static func gonder(f: Node3D) -> void:
	if not is_instance_valid(f) or f.has_meta("pain_taken"):
		return
	f.set_meta("pain_taken", true)
	f.remove_from_group("ini_ceset")
	f.remove_from_group("pain_corpses")
	f.remove_from_group("catchables")
	var a: Dictionary = LazyFx.g("SixPaths")._clean(f.arch)
	for k in ["world_person", "bingo_id", "auto_jutsu", "auto_lv", "legend", "boss"]:
		a.erase(k)
	(kayit()["beden"] as Array).append({"name": String(f.display_name), "level": int(f.level), "arch": var_to_str(a)})
	LazyFx.g("Crime").on_eyes_taken(f, "ini")
	Game.player.model.play("cast_out", 0.05, 1.0, true)
	Sfx.play("seal", f.global_position, 0.8)
	var tw := f.create_tween()   # beden mühre çekilir: olduğu yerde küçülür
	tw.tween_interval(0.35)
	tw.tween_property(f, "scale", Vector3.ONE * 0.02, 0.4).set_ease(Tween.EASE_IN)
	tw.tween_callback(f.queue_free)
	Hud.msg(T("%s ine gönderildi (%d / %d). Tabakhanedeki dikiş masasında deneyebilirsin.") % [String(f.display_name), (kayit()["beden"] as Array).size(), EN_COK], RENK, 5.0)
	Game.save_soon()


# ------------------------------------------------------------------ oda
static func kur(it: Interiors) -> void:
	_mesgul = false
	_askida = []
	var m: Node3D = (load(D + "yi_masa.glb") as PackedScene).instantiate()
	it.room.add_child(m)
	m.global_position = it.L(MASA.x, 0.0, MASA.y - YilanIni.KAY)
	it.lamp(MASA.x, 2.5, MASA.y - YilanIni.KAY, Color(0.94, 0.89, 1.0), 1.7, 5.0, false)
	if not LegendPaths.sahip():
		return
	it.act(MASA.x, MASA.y - YilanIni.KAY, 2.2, "path_mentor", "[F] Dikiş masası", {"path": "yilan", "lab": true})
	_asilar(it)


## Bekleyen bedenler sarılı olarak duvar dibinde asılı durur
static func _asilar(it: Interiors) -> void:
	for n in _askida:
		if is_instance_valid(n):
			n.queue_free()
	_askida = []
	for i in (kayit()["beden"] as Array).size():
		var a := deg_to_rad([118.0, 130.0, 142.0][i % 3])
		var n: Node3D = (load(D + "yi_kefen.glb") as PackedScene).instantiate()
		it.room.add_child(n)
		n.global_position = it.L(21.0 + cos(a) * 6.0, 0.25, 33.0 + sin(a) * 6.0 - YilanIni.KAY)
		n.rotation.y = a - PI * 0.5
		_askida.append(n)


## Tutma ihtimali: kendinden güçlü beden zor, her deneme eli alıştırır
static func ihtimal(b: Dictionary) -> float:
	return clampf(0.55 + (int(Game.profile.get("level", 1)) - int(b["level"])) * 0.005 + mini(int(kayit()["n"]), 10) * 0.02, 0.2, 0.9)


static func ac() -> void:
	if _mesgul:
		return
	var L: Array = kayit()["beden"]
	if L.is_empty():
		Hud.dialog(T("Dikiş Masası"), T("Kancalar boş. Dışarıda yendiğin bir ninjanın bedenine yaklaşıp [F] ile ine gönderirsen, burada bildiği tekniklerden birini çözmeyi deneyebilirsin."), [])
		return
	var op := []
	for b in L:
		op.append({"label": T("%s (Güç %d)") % [b["name"], int(b["level"])], "cb": func(): _beden(b)})
	Hud.dialog(T("Dikiş Masası"), T("Sarılı bedenler sırasını bekliyor. Hangisini masaya yatıracaksın?"), op)


static func _beden(b: Dictionary) -> void:
	var a = str_to_var(String(b["arch"]))
	var tk: Array = teknikler(a) if a is Dictionary else []
	var gom := {"label": T("Bedeni göm"), "cb": func():
		(kayit()["beden"] as Array).erase(b)
		_asilar(Interiors.inst)
		Game.save_soon()}
	if tk.is_empty():
		Hud.dialog(String(b["name"]), T("Bu bedende çözebileceğin yeni bir teknik kalmamış."), [gom])
		return
	var ad := ", ".join(tk.map(func(j): return String(Data.jutsu[j]["name"]).split(" (")[0]))
	Hud.dialog(String(b["name"]), T("Bedende izi kalan teknikler: %s\n\nChakranı dikişten geçirip birini parşömene çekeceksin. Tutma ihtimali %%%d. Tutmazsa beden kendi chakrasıyla ayaklanır ve kuyudan dışarı kaçar.") % [ad, int(round(ihtimal(b) * 100.0))], [
		{"label": T("Dikişe başla (chakranın %%%d'ı)") % int(BEDEL * 100.0), "cb": func(): dene(b)}, gom])


## zorla: -1 zar, 0 başarısız, 1 başarılı (yalnız test)
static func dene(b: Dictionary, zorla := -1) -> void:
	var pl = Game.player
	var I = Interiors.inst
	if _mesgul or pl == null or I == null or I.inside != "snake_lab":
		return
	if pl.chakra < pl.max_chakra * BEDEL:
		Hud.msg(T("Dikiş için yeterli chakran yok."), Color(1, 0.6, 0.4))
		return
	var a = str_to_var(String(b["arch"]))
	if not a is Dictionary:
		return
	var tk := teknikler(a)
	if tk.is_empty():
		return
	_mesgul = true
	pl.chakra -= pl.max_chakra * BEDEL
	var tuttu: bool = not LazyFx.g("Zincir").genel("ini_deney", 1.0 - ihtimal(b)) if zorla < 0 else zorla == 1
	(kayit()["beden"] as Array).erase(b)
	kayit()["n"] = int(kayit()["n"]) + 1
	_asilar(I)
	var oda: Node3D = I.room
	var m := CharacterModel.new()
	oda.add_child(m)
	m.setup((a["look"] as Dictionary).duplicate(true))
	m.global_position = I.L(MASA.x, 0.9, MASA.y - YilanIni.KAY)
	m.rotation.y = PI * 0.5
	m.visible = false
	pl.input_locked = maxf(pl.input_locked, 3.4)
	var ip := _iplik(oda, I.L(MASA.x, 0.98, MASA.y - YilanIni.KAY))
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 3200:
		await pl.get_tree().process_frame
		if not is_instance_valid(oda) or not is_instance_valid(m) or I.inside != "snake_lab":
			_mesgul = false
			return
		if not m.visible and m.built and m.anim.has_animation(String(CharacterModel.ANIM.get("death", "death"))):
			m.fight_on = false
			m.play("death", 0.0)
			m.death_lock = true
			m.anim.seek(m.anim.current_animation_length - 0.02, true)
			m.visible = true
			_ortala(m, I.L(MASA.x, 0.9, MASA.y - YilanIni.KAY))
			pl.model.play("cast_out", 0.1, 0.6, true)
			Sfx.play("seal", pl.global_position, 0.6)
		var t := (Time.get_ticks_msec() - t0) / 3200.0
		for i in ip.size():   # dikişler baştan ayağa sırayla geçer
			ip[i].visible = t > 0.2 + 0.6 * i / ip.size()
		if not tuttu and t > 0.7 and m.visible:
			m.rotation.z = 0.05 * sin(t * 180.0) * (t - 0.7) * 3.0
	_mesgul = false
	for x in ip:
		x.queue_free()
	m.queue_free()
	Game.save_soon()
	if tuttu:
		var jid: String = tk.pick_random()
		LazyFx.g("JutsuCalisma").parsomen_ekle(esya(jid))
		Sfx.play("levelup", null, 0.8)
		Hud.banner(T("DİKİŞ TUTTU"), T("%s parşömene geçti: çantandan açıp çalış") % String(Data.jutsu[jid]["name"]), RENK)
		return
	Hud.banner(T("DİKİŞ ATTI"), T("Denek ipleri kopardı, kuyudan yukarı kaçıyor!"), Color(1.0, 0.55, 0.4))
	var kp: Dictionary = I.door
	var dis: Vector3 = (kp.get("out", kp["pos"]) - kp["pos"]) * Vector3(1, 0, 1)
	await I.exit()
	await pl.get_tree().create_timer(0.3).timeout
	denek(a, b, dis)


## Yatan bedenin kendi kemiklerinden ortası masanın ortasına gelir (klip gövdeyi kökten kaydırıyor)
static func _ortala(m: CharacterModel, orta: Vector3) -> void:
	m.skel.force_update_all_bone_transforms()
	var bas: Vector3 = (m.skel.global_transform * m.skel.get_bone_global_pose(m.skel.find_bone("Head"))).origin
	var kal: Vector3 = (m.skel.global_transform * m.skel.get_bone_global_pose(m.skel.find_bone("Hips"))).origin
	var ek := orta - kal
	ek.y = orta.y + 0.11 - minf(kal.y, bas.y)
	m.global_position += ek
	var yon := (bas - kal) * Vector3(1, 0, 1)
	m.global_position += yon.normalized() * 0.12


## Bedenin üstünden geçen dikişler: masa boyunca yan yana kemik rengi ilmekler
static func _iplik(oda: Node3D, orta: Vector3) -> Array:
	var mt := StandardMaterial3D.new()
	mt.albedo_color = Color(0.88, 0.82, 0.98)
	mt.emission_enabled = true
	mt.emission = Color(0.62, 0.42, 0.95)
	mt.emission_energy_multiplier = 1.6
	var o := []
	for i in 12:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for k in 10:   # masanın bir kenarından ötekine kavis
			var p := []
			for u in [k / 10.0, (k + 1) / 10.0]:
				p.append(Vector3(0.03 * sin(u * PI * 2.0), 0.3 * sin(u * PI), lerpf(-0.47, 0.47, u)))
			for v in [p[0] - Vector3(0.006, 0, 0), p[0] + Vector3(0.006, 0, 0), p[1] + Vector3(0.006, 0, 0), p[0] - Vector3(0.006, 0, 0), p[1] + Vector3(0.006, 0, 0), p[1] - Vector3(0.006, 0, 0)]:
				st.set_normal(Vector3.UP)
				st.add_vertex(v)
		var n := MeshInstance3D.new()
		n.mesh = st.commit()
		mt.cull_mode = BaseMaterial3D.CULL_DISABLED
		n.material_override = mt
		n.visible = false
		oda.add_child(n)
		n.global_position = orta + Vector3(-0.8 + i * 0.145, -0.04, 0)
		o.append(n)
	return o


## Ayaklanan denek: bedenin kendi gücü ve teknikleri, solgun ten; meydanda dövüşülür
static func denek(a: Dictionary, b: Dictionary, dis: Vector3) -> Node3D:
	var pl = Game.player
	if pl == null:
		return null
	a = a.duplicate(true)
	a["name"] = T("Dikilmiş Denek")
	a["respawn"] = false
	a["no_world"] = true
	a["xp"] = 0
	a["ryo"] = 0
	a["level"] = int(b["level"])
	if a["look"].get("skin") is Color:
		a["look"]["skin"] = (a["look"]["skin"] as Color).lerp(Color(0.62, 0.60, 0.68), 0.65)
	var e := Enemy.new()
	e.setup(a)
	e.team = "enemy"
	e.set_meta("respawn", false)
	e.set_meta("ini_denek", true)
	pl.get_tree().current_scene.add_child(e)
	# kuyudan sıçrayıp meydana inmiştir: kuyunun ters yönünde, açık zeminde
	var yn := dis.normalized() if dis.length() > 0.5 else Vector3.BACK
	var at: Vector3 = Missions.open_ground(pl.global_position + yn.rotated(Vector3.UP, 0.45) * 9.0, 4.0)
	at.y = Game.ground_height(at.x, at.z) + 0.1
	e.global_position = at
	e.home = at
	e.target = pl   # fark etmeyi beklemez: öfkesi dikene
	return e
