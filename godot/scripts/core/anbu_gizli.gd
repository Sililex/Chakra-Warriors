extends Node
## ANBU ile klan düzeni arasındaki gerçek bağ + başka köye gerçek sızma (oyuncu isteği 2026-12-25):
## · SIZMA: köylerin gerçek ilişkisinden doğar (savaş / gerginlik / soğuk barış). Hedef köyün gerçek Kage binasına gece girilir,
##   masadaki belge kopyalanır (uzun, iz bırakmaz) ya da alınır (çabuk, sabah fark edilir). İçeride devriye geçer: saklanılır.
##   Rapor dünyanın o anki durumudur; yakalanırsan iki köyün ilişkisi gerçekten bozulur, antlaşma varsa çöker.
## · GÖZETİM: klanın kendi büyükleri gece mahallelerinde toplanır; saklanıp dinlersin. Sözleri klanın gerçek hâlinden gelir
##   (bağlılık, dertler, komşu klanlar, darbe planı). Ne duyduysan Kage'ye sen anlatırsın: doğru, yumuşatılmış ya da abartılmış.
## · KENDİ KLANIN: ANBU'dayken klanın senden haber bekler, Kage de klanını gözetmeni ister. Uyarırsan gözetim düşer ama şüphe birikir;
##   şüphe dolarsa ANBU'dan atılırsın.
## · Aynı işleyiş senin dışında da sürer: Kage'ler öfkeli klanı gözetime alır, ANBU planı ortaya çıkarır; gergin köyler bizim makama da casus yollar.

const DOLU := 3            # bu kadar şüphe: birlikten atılma
const DUY := 12.5          # sözlerin seçildiği uzaklık
const SAYFA := 3

static var _i: Node
var m_id := ""             # süren adım (görev kimliği:adım)
var tur := ""              # "sizma" / "kulak"
var foe := ""
var klan := ""
var evre := 0              # sızma: 0 binaya gir, 1 belgeyi al, 2 köyden çık
var sayfa := 0
var belge: Dictionary = {}
var devriye: Node3D = null
var devriye_oldu := false
var mesgul := false
var kisiler: Array = []
var sozler: Array = []
var soz_i := 0
var plan_var := false
var soz_t := 0.0
var bak_t := 0.0
var bakan := -1
var fark := 0.0
var orta := Vector3.ZERO
var fener: Node3D = null


static func I() -> Node:
	if not is_instance_valid(_i):
		_i = load("res://scripts/core/anbu_gizli.gd").new()
		_i.name = "AnbuGizli"
		Game.get_tree().current_scene.add_child(_i)
	return _i


static func T(s: String) -> String:
	return LazyFx.g("Lang").t(s)


static func CP():
	return LazyFx.g("ClanPolitics")


static func CF():
	return LazyFx.g("ClanFolk")


static func WR():
	return LazyFx.g("WorldRelations")


static func CL():
	return LazyFx.g("ClanLead")


static func W() -> MissionWork:
	return MissionWork.I()


static func anbu() -> bool:
	return int(Game.profile.get("rank", 0)) == 4 and not Kage.is_kage() and not Orgs.is_rogue()


# ====================================================================== görevler
## Hedef köyler: gerçek ilişkiye göre sıralı (en kötüden iyiye); müttefike casus gitmez
static func hedefler(vid: String) -> Array:
	var out := []
	for v in WR().GREAT + WR().MINOR:
		if v == vid or Game.village(v).is_empty() or LazyFx.g("VillageFall").down(v) or (v in WR().MINOR and vid in WR().MINOR):
			continue
		if WR().pact(vid, v) == "ittifak" or WR().rel(vid, v) >= 30:
			continue
		out.append(v)
	out.sort_custom(func(a, b): return WR().rel(vid, a) - (100 if WR().at_war(vid, a) else 0) < WR().rel(vid, b) - (100 if WR().at_war(vid, b) else 0))
	return out


static func sizma_gorevi(vid: String, f: String) -> Dictionary:
	var v: Dictionary = Game.village(f)
	var h: Dictionary = Game.village(vid)
	var c := Vector2(float(v["x"]), float(v["y"]))
	var yon := (Vector2(float(h["x"]), float(h["y"])) - c).normalized()
	var dis: Array = Missions._near_spot([c.x + yon.x * float(v["r"]) * 1.25, c.y + yon.y * float(v["r"]) * 1.25], 4, 30)
	var kapi = LazyFx.g("ClanIssues").office_pos(f)
	var at: Array = [c.x, c.y]
	if kapi != null:
		var km: Vector2 = Game.to_map(kapi)
		at = [km.x, km.y]
	var b: String
	if WR().at_war(vid, f):
		b = T("%s ile savaştayız ve cepheyi nereden yaracaklarını bilmiyoruz. Plan, Kage'lerinin masasında duruyor. Gece gir, öğren, görünmeden çık.") % WR().vn(f)
	elif WR().rel(vid, f) <= WR().TENSE_AT:
		b = T("%s sınıra asker kaydırıyor ama elçileri gülümsüyor. Hangisi yalan, Kage'lerinin yazışmasından anlaşılır. Gece gir, kopyala, iz bırakma.") % WR().vn(f)
	else:
		b = T("%s ile aramız ne sıcak ne soğuk. Böyle köyler en kötü günde şaşırtır. Kage makamlarındaki defteri gör; ama yakalanırsan bu sükûnet de biter.") % WR().vn(f)
	return {"title": T("ANBU: Gece Sızması — %s") % WR().vn(f), "rank": "S", "village": vid, "giver": "Kage", "hook": "Orgs.anbu_done", "anbu": "sizma", "foe": f, "brief": b,
		"steps": [{"kind": "goto", "at": dis, "r": 16.0, "night": true, "name": T("%s sınırı") % WR().vn(f), "text": T("Gece %s köyünün dışına var.") % WR().vn(f)},
			{"kind": "points", "work": "sizma", "at": at, "n": 1, "label": "", "name": T("%s Kage binası") % WR().vn(f), "text": T("Kage binasına gir, belgeyi al ve görünmeden köyden çık.")},
			{"kind": "goto", "at": Missions._inside(vid, 0.0, 0.2), "r": 18.0, "name": "Kage Kulesi", "text": "Kage'ye rapor ver."}]}


static func gozetim_gorevi(vid: String, c: String) -> Dictionary:
	var kapilar: Array = CF().clan_doors(vid, c)
	var at: Array
	if kapilar.is_empty():
		at = Missions._inside(vid, 0.3, 0.6)
	else:
		var k: Vector2 = Game.to_map(kapilar[0])
		at = [k.x, k.y]
	var benim: bool = c == CL().mine()
	return {"title": T("ANBU: %s Gözetimi") % CP().cn(c), "rank": "A", "village": vid, "giver": "Kage", "hook": "Orgs.anbu_done", "anbu": "gozetim", "clan": c,
		"brief": (T("Kendi klanını gözetmeni istiyorum. Kolay bir emir değil, biliyorum; bu yüzden başkasını yollamadım. Bu gece toplanacaklar. Dinle ve bana gerçeği getir.") if benim
			else T("%s klanının büyükleri geceleri mahallelerinde toplanıyor. Görünmeden yaklaş, konuştuklarını dinle, ne duyduysan bana getir.") % CP().cn(c)),
		"steps": [{"kind": "goto", "at": Missions._near_spot(at, 18, 30), "r": 10.0, "night": true, "name": T("%s mahallesi") % CP().cn(c), "text": "Gece klanın mahallesine git."},
			{"kind": "points", "work": "kulak", "at": at, "n": 1, "label": "", "name": T("Gece toplantısı"), "text": T("Saklan ve toplantıyı dinle. Lay Low ile sin [Z].")},
			{"kind": "goto", "at": Missions._inside(vid, 0.0, 0.2), "r": 18.0, "name": "Kage Kulesi", "text": "Kage'ye rapor ver."}]}


## Görev adımı başladı (Missions "points" / work = sizma | kulak). Dönen: hedef işareti
func adim_basla(c: Vector3, m: Dictionary, s: Dictionary) -> Vector3:
	_sok()
	m_id = Missions._key()
	tur = String(s["work"])
	foe = String(m.get("foe", ""))
	klan = String(m.get("clan", ""))
	evre = 0
	sayfa = 0
	devriye_oldu = false
	fark = 0.0
	if tur == "sizma":
		var kapi = LazyFx.g("ClanIssues").office_pos(foe)
		orta = kapi if kapi != null else c
		_nobetciler()
		return orta
	return _toplanti(c, String(m.get("village", Progress.home())))


func _sok() -> void:
	tur = ""
	if not belge.is_empty():
		Interact.items.erase(belge)
		if Interiors.inst != null:
			Interiors.inst.items.erase(belge)
	belge = {}
	for k in kisiler:
		if is_instance_valid(k):
			k.queue_free()
	kisiler.clear()
	if is_instance_valid(fener):
		fener.queue_free()
	fener = null
	if is_instance_valid(devriye):
		devriye.queue_free()
	devriye = null
	if mesgul:
		W()._release_player()
	mesgul = false


# ====================================================================== sızma
func _nobetci(at: Vector3, i: int, serbest := true) -> Enemy:
	var e := Enemy.new()
	var a: Dictionary = Orgs._village_arch(foe, i, "anbu" if i % 3 == 0 else "jonin")
	Enemy.arm(a)
	a["respawn"] = false
	a["name"] = T("%s Nöbetçisi") % WR().vn(foe)
	Missions._rank_scale(a, "A")
	e.setup(a)
	e.set_meta("mission", true)
	e.set_meta("q", Missions._key())
	e.set_meta("faction", foe)   # o köyün kıyafetiyle aralarına karışılır
	get_tree().current_scene.add_child(e)
	e.global_position = at
	e.home = at
	e.wander_to = at
	e.blind_t = 1e9
	e.set_physics_process(serbest)
	Missions.step_nodes.append(e)
	var koni: MeshInstance3D = Missions._cone_mesh()
	get_tree().current_scene.add_child(koni)
	Missions.step_nodes.append(koni)
	Missions.st["guards"].append(e)
	Missions.st["cones"].append(koni)
	return e


## Kage kapısı köy yüklenince doğar / binanın önüne taşınır: görev köy daha yüklenmeden başlayınca işaret ve nöbetçiler köyün
## ortasında kalıyor, makamın kapısı hiç gösterilmiyordu (Discord 2026-12-29, Kumo)
var _kapi_t := 0.0
func _kapi_izle(dt: float) -> void:
	_kapi_t -= dt
	if _kapi_t > 0.0:
		return
	_kapi_t = 1.0
	var kp = LazyFx.g("ClanIssues").office_pos(foe)
	if kp == null or orta.distance_to(kp) < 3.0:
		return
	orta = kp
	for n in (Missions.st.get("guards", []) as Array) + (Missions.st.get("cones", []) as Array):
		if is_instance_valid(n):
			Missions.step_nodes.erase(n)
			n.queue_free()
	_nobetciler()


## Binanın çevresinde gerçek nöbet: ikisi kapının iki yanında, üçü çevrede dolaşır
func _nobetciler() -> void:
	Missions.st["guards"] = []
	Missions.st["cones"] = []
	Missions.st["detect"] = 0.0
	Missions.st["alarm"] = false
	var v: Dictionary = Game.village(foe)
	var mer: Vector3 = Game.from_map(Vector2(float(v["x"]), float(v["y"])))
	var d := mer - orta
	d.y = 0.0
	d = d.normalized() if d.length() > 1.0 else Vector3.FORWARD
	for i in 5:
		var a := TAU * (i / 5.0) + randf_range(-0.25, 0.25)
		var u := 9.0 if i < 2 else randf_range(18.0, 30.0)
		var q: Vector3 = Missions.open_ground(orta + d.rotated(Vector3.UP, (0.75 if i == 0 else -0.75) if i < 2 else a) * u, 12.0)
		_nobetci(q, i)


## Gece Kage makamı boştur: kapıda nöbet, içeride yalnız devriye (Interiors sorar)
static func gece_bos(vid: String, oda: String) -> bool:
	return is_instance_valid(_i) and _i.tur == "sizma" and _i.foe == vid and oda.begins_with("kage") or (is_instance_valid(_i) and _i.tur == "sizma" and _i.foe == vid and oda == "hokage")


func _icerde() -> bool:
	var II = Interiors.inst
	return II != null and II.inside in ["kage", "hokage"] and String(II.door.get("vid", foe)) == foe and II.office_seat != Vector3.INF


func _belge_koy() -> void:
	var II = Interiors.inst
	# kâğıt masanın üstünde: yüksekliği gerçek masadan ölçülür
	var masa: Vector3 = II.office_seat + Vector3(0, 0, 1.3)
	var sp := get_viewport().world_3d.direct_space_state
	var h := sp.intersect_ray(PhysicsRayQueryParameters3D.create(masa + Vector3.UP * 1.9, masa + Vector3.UP * 0.1, 1))
	if not h.is_empty():
		masa.y = (h["position"] as Vector3).y
	belge = {"pos": masa, "radius": 2.4, "kind": "gizli", "label": T("[F] Mühürlü belgelere bak"), "interior": true}
	Interact.items.append(belge)
	II.items.append(belge)
	orta = masa


func f(_it: Dictionary) -> void:
	if mesgul or tur != "sizma" or evre != 1:
		return
	if sayfa > 0:
		_kopyala()
		return
	Hud.dialog(T("Kage'nin masası"), T("Mühür henüz kurumamış. Üç sayfa. Dışarıda bir tahta gıcırdıyor."), [
		{"label": T("Kopyala (uzun sürer, iz bırakmaz)"), "cb": func(): _kopyala()},
		{"label": T("Belgeyi al (çabuk, sabah fark edilir)"), "cb": func():
			Missions.active()["flags"]["aldi"] = true
			Sfx.play("pickup", Game.player.global_position, 0.7, 1.1)
			_aldi()},
		{"label": T("Dokunma"), "cb": func(): pass}])


func _kopyala() -> void:
	var pl = Game.player
	mesgul = true
	W()._lock(999.0)
	W()._pose(pl, "examine", {"anim": "idle", "at": orta})
	var bitis := sayfa + 1
	while sayfa < SAYFA and mesgul and tur == "sizma":
		Hud.objective_progress(T("Kopyalanan sayfa %d/%d") % [sayfa, SAYFA])
		Sfx.play("pickup", pl.global_position, 0.25, 1.6)
		await get_tree().create_timer(2.4, false).timeout
		if tur != "sizma" or not is_instance_valid(pl) or pl.is_dead():
			return
		sayfa += 1
		if sayfa >= bitis and not devriye_oldu:
			break
	W()._clear_pose(pl)
	W()._release_player()
	mesgul = false
	if sayfa >= SAYFA:
		_aldi()
	elif not devriye_oldu:
		_devriye()


func _aldi() -> void:
	evre = 2
	if not belge.is_empty():
		Interact.items.erase(belge)
		Interiors.inst.items.erase(belge)
		belge = {}
	Hud.msg(T("Belge sende. Şimdi görünmeden köyden çık."), Color(0.75, 0.9, 1.0), 5.0)
	Hud.objective_progress("")


## Makamı dolaşan devriye: ayak sesi önce duyulur (saklanmaya birkaç saniye), masaya kadar yürür, iki yana bakar, döner
func _devriye() -> void:
	devriye_oldu = true
	var II = Interiors.inst
	Hud.msg(T("Ayak sesleri! Saklan, masanın arkasına sin."), Color(1, 0.8, 0.5), 4.0)
	var on := Vector3(0, 0, 1)   # koltuktan kapıya doğru (oda düzeni: derinlik −Z)
	var masa: Vector3 = II.office_stand
	var bas_ := masa + on * 3.0
	var sp := get_viewport().world_3d.direct_space_state
	for i in range(3, 13):   # aynı katta, önü açık en uzak nokta
		var q := masa + on * float(i)
		var h := sp.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3.UP * 1.2, q - Vector3.UP * 0.8, 1))
		if h.is_empty() or absf((h["position"] as Vector3).y - (masa.y - 0.05)) > 0.35:
			break
		if not sp.intersect_ray(PhysicsRayQueryParameters3D.create(masa + Vector3.UP * 1.0, q + Vector3.UP * 1.0, 1)).is_empty():
			break
		bas_ = q
	for i in 6:
		Sfx.play("step", bas_, 0.35 + 0.1 * i, 0.85)
		await get_tree().create_timer(0.62, false).timeout
		if tur != "sizma" or not _icerde():
			devriye_oldu = false   # odadan çıktı: dönünce devriye yine geçer
			return
	var e := _nobetci(bas_, 1, false)
	devriye = e
	W()._face(e, PI if on.z < 0 else 0.0)
	await W()._go_w(e, masa + on * 1.6, 1.7)
	for a in [0.9, -0.9, 0.0]:
		if not _dolasiyor(e):
			return
		e.model.play("idle", 0.2)
		var t := 0.0
		while t < 1.7 and _dolasiyor(e):
			W()._turn(e, a, get_process_delta_time() * 3.0)
			t += get_process_delta_time()
			await get_tree().process_frame
	if not _dolasiyor(e):
		return
	await W()._go_w(e, bas_, 1.7)
	if not _dolasiyor(e):
		return
	var i := (Missions.st["guards"] as Array).find(e)
	if i >= 0:
		(Missions.st["guards"] as Array).remove_at(i)
		var kn = Missions.st["cones"][i]
		(Missions.st["cones"] as Array).remove_at(i)
		if is_instance_valid(kn):
			kn.queue_free()
	e.queue_free()
	devriye = null
	Hud.msg(T("Uzaklaştı. Kalan sayfaları bitir."), Color(0.75, 0.9, 1.0), 3.0)


func _dolasiyor(e: Node) -> bool:
	if tur != "sizma" or not is_instance_valid(e) or e.dead:
		return false
	if bool(Missions.st.get("alarm", false)):   # gördü: artık dövüş (Missions alarmı hedefi verdi)
		e.set_physics_process(true)
		return false
	return true


# ====================================================================== klan toplantısı
func _toplanti(c: Vector3, vid: String) -> Vector3:
	orta = Missions.open_ground(c, 14.0)
	orta.y = Game.ground_height(orta.x, orta.z)
	var ps: Array = CF().members(vid, klan).filter(func(p): return CF().years(p) >= 18.0)
	ps.sort_custom(func(a, b): return _agirlik(a) > _agirlik(b))
	for i in mini(3, ps.size()):
		var p: Dictionary = ps[i]
		var v := Villager.new()
		v.role = "walker"
		v.stay = true
		v.fixed_face = true
		v.display_override = CF().pname(p, klan)
		v.set_meta("clan_folk", [vid, klan, String(p["id"])])
		v.look_extra = ClanWorld.clan_look(klan, "chunin" if int(p["r"]) > 0 else "civ", vid, bool(p["f"]), Aging.stage(CF().years(p)))
		get_tree().current_scene.add_child(v)
		var a := TAU * i / 3.0
		var q := orta + Vector3(sin(a), 0, cos(a)) * 1.15
		q.y = Game.ground_height(q.x, q.z)
		v.global_position = q
		v.home = q
		v.set_physics_process(false)
		v.set_meta("yuz", atan2(-(orta - q).x, -(orta - q).z))
		W()._face(v, float(v.get_meta("yuz")))
		v.model.play("idle", 0.0)
		kisiler.append(v)
	var fy := "res://assets/world_bl/konoha/konoha_meydan_andon.glb"
	fener = Node3D.new()
	get_tree().current_scene.add_child(fener)
	fener.global_position = orta
	if ResourceLoader.exists(fy):
		var fn: Node3D = (load(fy) as PackedScene).instantiate()
		fener.add_child(fn)
	var li := OmniLight3D.new()
	li.light_color = Color(1.0, 0.72, 0.42)
	li.light_energy = 1.1
	li.omni_range = 6.0
	li.position.y = 0.7
	fener.add_child(li)
	sozler = soylesi(vid, klan)
	plan_var = int(CP().rec(vid, klan).get("plot", 0)) == 1   # rapor, o gece konuşulana göre
	soz_i = 0
	soz_t = 1.5
	bak_t = 7.0
	bakan = -1
	return orta


static func _agirlik(p: Dictionary) -> int:
	return (100 if p.get("hd", false) else 0) + (50 if p.get("el", false) else 0) + int(p.get("r", 0)) * 5


## Toplantının sözleri: hepsi klanın o anki gerçek hâlinden [konuşan, söz]
static func soylesi(vid: String, c: String) -> Array:
	var r: Dictionary = CP().rec(vid, c)
	var rel := int(r["rel"])
	var out := []
	if rel >= 10:
		out.append([0, T("Kage kapımızı çalmadan karar almıyor. Bu, eskiden böyle değildi.")])
	elif rel >= -20:
		out.append([0, T("Söz verildi, yine unutuldu. Kapıda beklemekten dizlerim tutuldu.")])
	else:
		out.append([0, T("Bu köyü kuranların kanı bizde de var. Yine de kapıda bekletilen hep biziz.")])
	var dert: Array = LazyFx.g("ClanIssues").issues(vid, c)
	if not dert.is_empty():
		out.append([1, T("«%s» hâlâ çözülmedi. Çocuklar bile soruyor artık.") % T(LazyFx.g("ClanIssues").title(vid, c, dert[0]))])
	else:
		out.append([1, T("Ambar dolu, evler sağlam. Kızgınlığımız açlıktan değil, gururdan.")])
	var en := ""
	var ek := ""
	for c2 in CP().clans_of(vid):
		if c2 == c:
			continue
		if en == "" or CP().tie(vid, c, c2) > CP().tie(vid, c, en):
			en = c2
		if ek == "" or CP().tie(vid, c, c2) < CP().tie(vid, c, ek):
			ek = c2
	if en != "" and CP().tie(vid, c, en) >= 15:
		out.append([2, T("%s klanı bize sırtını dönmez. Zor günde ilk onların kapısını çalarım.") % CP().cn(en)])
	elif ek != "" and CP().tie(vid, c, ek) <= -10:
		out.append([2, T("%s klanına güvenmem. Bizden duyduklarını sabaha kalmaz kuleye taşırlar.") % CP().cn(ek)])
	else:
		out.append([2, T("Öbür klanlar uzaktan bakıyor. Ne dostlar, ne düşman.")])
	if int(r.get("plot", 0)) == 1:
		out.append([0, T("Öyleyse karar verildi. %d kılıcımız var. Vakti gelince kule bizim olacak.") % CF().ninjas(vid, c).size()])
	elif rel < -20:
		out.append([0, T("Kızmak başka, köye kılıç çekmek başka. O sözü burada kimse ağzına almasın.")])
	else:
		out.append([0, T("Kimse köye kılıç çekmeyecek. Biz yalnız duyulmak istiyoruz.")])
	out.append([1, T("Dağılalım. Çatılarda bazen bir gölge fazla sayıyorum.") if r.get("watch", false) else T("Geç oldu. Çocuklar uyanmadan dağılalım.")])
	return out


## Toplanan birinin seni fark etme hızı (düşman nöbetçisiyle aynı ilke: bakış yönü, duvar, uzaklık, gürültü, Lay Low, gizlilik)
func _gorur(n: Node3D, pl: Node3D) -> float:
	var to := pl.global_position - n.global_position
	to.y = 0.0
	var d := to.length()
	if d > 15.0:
		return 0.0
	var hiz := Vector2(pl.velocity.x, pl.velocity.z).length()
	var r := 0.0
	if d < 1.0 or W()._fd(n).dot(to / maxf(d, 0.01)) > 0.4:
		var q := PhysicsRayQueryParameters3D.create(n.global_position + Vector3.UP * 1.5, pl.global_position + Vector3.UP * (0.6 if pl.lay_low else 1.1), 1)
		q.exclude = [pl.get_rid()]
		if n is CollisionObject3D:
			q.exclude = [pl.get_rid(), (n as CollisionObject3D).get_rid()]
		if n.get_world_3d().direct_space_state.intersect_ray(q).is_empty():
			r = 0.08 + 1.5 * pow(1.0 - d / 15.0, 2.0)
	if r <= 0.0 and d < 6.0:
		r = 0.45 * (1.0 - d / 6.0)
	if pl.lay_low:
		r *= 0.4 * LazyFx.g("Awareness").low_mult()
	elif hiz > 6.0:
		r *= 1.8
	elif hiz < 0.5:
		r *= 0.6
	return r * maxf(0.35, 1.0 - LazyFx.g("Stats").skill(Game.profile, "stealth"))


func _dinle(dt: float) -> void:
	var pl = Game.player
	var d: float = pl.global_position.distance_to(orta)
	# arada biri doğrulup karanlığa bakar
	bak_t -= dt
	if bak_t <= 0.0:
		if bakan >= 0:
			bakan = -1
			bak_t = randf_range(6.0, 9.0)
		elif not kisiler.is_empty():
			bakan = randi() % kisiler.size()
			bak_t = 2.6
	var g := 0.0
	for i in kisiler.size():
		var n = kisiler[i]
		if not is_instance_valid(n):
			continue
		var yuz := float(n.get_meta("yuz"))
		if i == bakan:
			yuz += PI + sin(bak_t * 2.2) * 0.7
		W()._turn(n, yuz, dt * 4.0)
		g = maxf(g, _gorur(n, pl) * (1.0 if i == bakan else 0.25))   # fenerin başında birbirine bakan, karanlıktakini zor seçer
	fark = clampf(fark + (g if g > 0.02 else -0.35) * dt, 0.0, 1.0)
	var cub := int(fark * 10.0)
	var bil := T("Uzaktasın, sözler seçilmiyor.") if d > DUY else T("Duyulan söz %d/%d") % [soz_i, sozler.size()]
	Hud.objective_progress(bil + ("   [%s%s]" % ["█".repeat(cub), "·".repeat(10 - cub)] if fark > 0.01 else ""))
	if fark >= 1.0:
		_yakalandi()
		return
	if d > DUY:
		return
	soz_t -= dt
	if soz_t > 0.0:
		return
	if soz_i >= sozler.size():
		_dagil(false)
		return
	var s: Array = sozler[soz_i]
	var kim = kisiler[int(s[0]) % maxi(1, kisiler.size())] if not kisiler.is_empty() else null
	var sure := 2.4 + String(s[1]).length() * 0.042
	if kim != null and is_instance_valid(kim):
		kim.model.play("talk", 0.2)
		W()._say(kim, String(s[1]), sure)
		Hud.msg("%s: %s" % [String(kim.display), String(s[1])], Color(0.95, 0.9, 0.75), sure)
		get_tree().create_timer(sure * 0.8, false).timeout.connect(func():
			if is_instance_valid(kim) and tur == "kulak":
				kim.model.play("idle", 0.3))
	soz_i += 1
	soz_t = sure + 0.5


func _yakalandi() -> void:
	Missions.active()["flags"]["detected"] = true
	for n in kisiler:
		if is_instance_valid(n):
			var to: Vector3 = Game.player.global_position - n.global_position
			W()._face(n, atan2(-to.x, -to.z))
	if not kisiler.is_empty() and is_instance_valid(kisiler[0]):
		W()._say(kisiler[0], T("Kim var orada? ...Dağılın!"), 3.0)
	Hud.banner(T("FARK EDİLDİN"), T("Toplantı dağıldı. Elindekiyle yetineceksin."), Color(1, 0.55, 0.4))
	_dagil(true)


func _dagil(_kacti: bool) -> void:
	tur = ""
	var vid := String(Missions.active().get("village", Progress.home()))
	var r: Dictionary = CP().rec(vid, klan)
	# son iki sözden önce kaçırırsan darbeyi duymamış olursun
	r["dosya"] = {"t": Aging.clock(), "rel": int(r["rel"]), "plot": plan_var and soz_i >= 4, "n": CF().ninjas(vid, klan).size(), "soz": soz_i, "tum": sozler.size()}
	var l := kisiler.duplicate()
	kisiler.clear()
	for i in l.size():
		var n = l[i]
		if is_instance_valid(n):
			_yuru_git(n, orta + Vector3(sin(TAU * i / 3.0 + 0.3), 0, cos(TAU * i / 3.0 + 0.3)) * 14.0)
	if is_instance_valid(fener):
		var fn := fener
		fener = null
		get_tree().create_timer(1.2, false).timeout.connect(func(): if is_instance_valid(fn): fn.queue_free())
	LazyFx.g("Mastery").gain(Game.profile, "gizlilik", 2.0 if not _kacti else 0.5)
	Missions.work_done({"qkey": m_id})


func _yuru_git(n: Node3D, q: Vector3) -> void:
	await W()._go_w(n, q, 2.4)
	if is_instance_valid(n):
		if n.has_method("vanish"):
			n.vanish()
		else:
			n.queue_free()


# ====================================================================== akış
func _process(dt: float) -> void:
	if tur == "" or Game.player == null or Game.paused:
		return
	if Missions.active().is_empty() or Missions._key() != m_id:
		_sok()
		return
	if tur == "kulak":
		_dinle(dt)
		return
	var ic := _icerde()
	if evre == 0 and not ic:
		_kapi_izle(dt)
	match evre:
		0:
			Missions.target_marker = orta
			if ic and not Interiors.inst.busy:
				evre = 1
				_belge_koy()
				Hud.msg(T("Makam boş. Belgeler masada; ses çıkarma."), Color(0.75, 0.9, 1.0), 4.0)
		1:
			Missions.target_marker = orta
			if not ic and not Interiors.inst.busy:
				evre = 0
				belge = {}
				var kp = LazyFx.g("ClanIssues").office_pos(foe)
				if kp != null:
					orta = kp
		2:
			var v: Dictionary = Game.village(foe)
			var mer := Vector2(float(v["x"]), float(v["y"]))
			var pm: Vector2 = Game.to_map(Game.player.global_position)
			var y := (pm - mer).normalized() if pm.distance_to(mer) > 1.0 else Vector2(0, 1)
			var cq := mer + y * float(v["r"]) * 1.15
			Missions.target_marker = Game.from_map(cq)
			if not ic and pm.distance_to(mer) > float(v["r"]) * 1.1:
				var k := m_id
				tur = ""
				Missions.work_done({"qkey": k})


# ====================================================================== rapor (Orgs.anbu_done)
static func rapor(m: Dictionary) -> void:
	match String(m.get("anbu", "")):
		"sizma":
			_rapor_sizma(m)
		"gozetim":
			_rapor_gozetim(m)


static func _rapor_sizma(m: Dictionary) -> void:
	var vid := Progress.home()
	var f := String(m["foe"])
	var fl: Dictionary = m.get("flags", {})
	var KO = LazyFx.g("KageOrders")
	var tx: String = KO._intel_report(f)
	if fl.get("detected", false):
		if WR().treaty(vid, f) != "":
			WR().break_treaty(vid, f)
		WR().change(vid, f, -15)
		tx += "\n\n" + T("Seni gördüler. %s bunu kimin yaptığını biliyor (ilişki −15).") % WR().vn(f)
	elif fl.get("aldi", false):
		WR().change(vid, f, -8)
		tx += "\n\n" + T("Sabah masalarında eksik kâğıdı buldular; kimden şüphelendiklerini tahmin edersin (ilişki −8).")
	else:
		tx += "\n\n" + T("Orada olduğunu kimse bilmiyor.")
	var ver := func(kopya: bool):
		KO.D()["intel"][f] = Aging.clock() + Aging.YEAR
		Missions._rep(vid, 4 if fl.get("detected", false) else 14)
		if kopya:
			var c: String = CL().mine()
			CL().say_add(c, 12)
			CP().change(vid, c, 3)
			Hud.msg(T("%s klanında sözün arttı (%d / 100).") % [CP().cn(c), CL().say(c)], Color(0.7, 0.95, 0.7), 4.0)
			if LazyFx.g("Zincir").genel("anbu_iz", 0.3):
				suphe(1, T("Makamdaki belgenin bir kopyası klanının evinde bulundu."))
		else:
			suphe(-1, "")
	var o := [{"label": T("Hepsini Kage'ye bırak"), "cb": func(): ver.call(false)}]
	if CL().mine() != "" and CP().clans_of(vid).has(CL().mine()):
		o.append({"label": T("Bir kopyasını klanımın büyüklerine de ulaştır"), "cb": func(): ver.call(true)})
	for c in CP().clans_of(f):
		if int(CP().rec(f, c)["rel"]) <= -20 and not CP().clans_of(vid, true).has(c):
			var cc: String = c
			o.append({"label": T("%s klanı Kage'sine küsmüş; onlara kapımızı açalım de") % CP().cn(cc), "cb": func():
				ver.call(false)
				_davet(vid, f, cc)})
			break
	Hud.dialog(Kage.kage_name(vid), tx, o)


## Küskün klana gizli davet: kabul ederse gerçekten taşınır (Kage'nin sığınma işleyişiyle aynı sonuç)
static func _davet(vid: String, f: String, c: String) -> void:
	if LazyFx.g("Zincir").inat(c, "goc_" + vid) > 0.35 + absf(float(CP().rec(f, c)["rel"])) / 200.0:
		Hud.msg(T("%s klanı mektubu açmadan yaktı. Köylerini bırakmayacaklar.") % CP().cn(c), Color(0.9, 0.85, 0.7), 5.0)
		return
	var n: int = CP().pop(f, c)
	CF().move_clan(c, f, vid)
	(CP().D().get(f, {}) as Dictionary).erase(c)
	CP().rec(vid, c)["rel"] = 25
	WR().change(vid, f, -15)
	WR()._news(T("%s klanı %s'yi terk edip %s'ye sığındı.") % [CP().cn(c), WR().vn(f), WR().vn(vid)])
	Hud.banner(T("YENİ KLAN"), T("%s klanı köye yerleşti: %d kişi. %s bunu unutmayacak.") % [CP().cn(c), n, WR().vn(f)], Color(0.95, 0.85, 0.5))


static func _rapor_gozetim(m: Dictionary) -> void:
	var vid := Progress.home()
	var c := String(m["clan"])
	var r: Dictionary = CP().rec(vid, c)
	var d: Dictionary = r.get("dosya", {})
	var benim: String = CL().mine()
	if m.get("flags", {}).get("detected", false):
		CP().change(vid, c, -8)
		if benim == c:
			CL().say_add(c, -10)
		elif benim != "" and CP().clans_of(vid).has(benim):
			CP().tie_add(vid, benim, c, -10)   # maskenin altındakinin hangi klandan olduğunu tahmin ettiler
	var plan: bool = bool(d.get("plot", false))
	var tx: String = T("%s klanı ne konuşuyor? Senden duymak istiyorum, kâğıttan değil.") % CP().cn(c)
	tx += "\n\n" + (T("(Duydun: kuleyi almaya karar vermişler.)") if plan else (T("(Duydun: öfkeliler, ama darbe sözü yok.)") if int(d.get("soz", 0)) >= 4 else T("(Yarısını duydun. Gerisini bilmiyorsun.)")))
	var o := [{"label": T("Duyduğunu olduğu gibi anlat"), "cb": func():
		r["watch"] = true
		Missions._rep(vid, 8)
		suphe(-1, "")
		if c == benim:
			CL().say_add(c, -6)
		if plan:
			r["told"] = true
			kage_tepki(vid, c)
		else:
			Hud.dialog(Kage.kage_name(vid), T("Kızgın insan konuşur, tehlikeli insan susar. Yine de gözümüz üstlerinde olsun."), [])}]
	o.append({"label": T("Yumuşat: yalnız dertleşiyorlar"), "cb": func():
		r["watch"] = false
		if plan:
			r["yalan"] = true
		if c == benim:
			CL().say_add(c, 10)
		Hud.dialog(Kage.kage_name(vid), T("Öyle diyorsan öyledir. Sözüne güveniyorum."), [])})
	if not plan:
		o.append({"label": T("Abart: darbe hazırlığındalar de"), "cb": func():
			r["watch"] = true
			r["seat"] = false
			CP().change(vid, c, -25)
			Missions._rep(vid, 10)
			if c == benim:
				CL().say_add(c, -25)
			if LazyFx.g("Zincir").genel("anbu_iz", 0.4):
				suphe(1, T("%s klanı hakkında uydurduğun rapor ortaya çıktı.") % CP().cn(c))
			else:
				Hud.dialog(Kage.kage_name(vid), T("Konseydeki koltuklarını geri alıyorum. Nöbeti iki katına çıkar."), [])})
	Hud.dialog(Kage.kage_name(vid), tx, o)


## Kage darbe planını öğrendi: huyuna göre uzlaşır ya da önce davranır (oyuncu Kage ise kararı masasında kendisi verir)
static func kage_tepki(vid: String, c: String) -> void:
	var r: Dictionary = CP().rec(vid, c)
	var yer: bool = Progress.home() == vid
	if WR().leader(vid).y > -0.2:   # soğuk Kage konuşmaz, önce davranır
		r["plot"] = 0
		r["rel"] = maxi(int(r["rel"]) + 35, CP().CALM + 5)
		WR()._news(T("%s, %s klanının büyükleriyle sabaha kadar konuştu; klan kılıcını indirdi.") % [Kage.kage_name(vid), CP().cn(c)])
		if yer:
			Hud.dialog(Kage.kage_name(vid), T("Kılıç çekmeden önce kapılarını ben çalacağım. Verilmemiş sözlerimiz varmış."), [])
	else:
		CP()._purge(vid, c, 0.5, "darbe planı ANBU raporuyla ortaya çıkınca düzenlenen baskında öldürüldü")
		if yer:
			Hud.dialog(Kage.kage_name(vid), T("Bu gece bitecek. Sabaha bu köyde darbe konuşan kimse kalmayacak."), [])


# ====================================================================== şüphe
static func suphe(n: int, neden: String) -> void:
	var x := clampi(int(Game.profile.get("anbu_suphe", 0)) + n, 0, DOLU)
	Game.profile["anbu_suphe"] = x
	if n <= 0:
		return
	Missions._rep(Progress.home(), -10)
	if x < DOLU or not anbu():
		Hud.banner(T("ANBU ŞÜPHELENİYOR"), neden + " " + T("Şüphe %d/%d.") % [x, DOLU], Color(1, 0.6, 0.45))
		return
	Game.profile["anbu_suphe"] = 0
	Game.profile["rank"] = 3
	Missions._rep(Progress.home(), -20)
	LazyFx.g("Journal").add(T("Sadakatim sorgulandı: ANBU maskemi teslim ettim."), "milestone")
	Hud.banner(T("MASKENİ TESLİM ET"), neden + " " + T("%s seni ANBU'dan çıkardı. Yeniden jōnin'sin.") % Kage.kage_name(Progress.home()), Color(1, 0.45, 0.35))
	Game.save_soon()


## Gizlediğin plan patladı (darbe günü): rapora yalan yazdığın anlaşılır
static func yalan_cikti(vid: String, c: String) -> void:
	CP().rec(vid, c).erase("yalan")
	if Progress.home() == vid and anbu():
		suphe(2, T("%s klanının planını duyup sustuğun anlaşıldı.") % CP().cn(c))


## Klanını uyarmak: gözetim düşer (izleyenleri tanırlar), klanda sözün artar; ANBU'nun haberi olabilir
static func uyar(vid: String, c: String) -> void:
	var r: Dictionary = CP().rec(vid, c)
	r["watch"] = false
	CL().say_add(c, 15)
	CP().change(vid, c, 5)
	Hud.msg(T("%s klanında sözün arttı (%d / 100).") % [CP().cn(c), CL().say(c)], Color(0.7, 0.95, 0.7), 4.0)
	if LazyFx.g("Zincir").genel("anbu_iz", 0.35):
		suphe(1, T("Gözetimin klanına sızdığı anlaşıldı; çatıdaki nöbeti yalnız sen biliyordun."))


## Klan başıyla konuşma (ClanLead.folk_opts ekler)
static func bas_secenek(r: Node, vid: String, c: String) -> Array:
	if not anbu() or c != CL().mine():
		return []
	var rr: Dictionary = CP().rec(vid, c)
	var kim := String(r.display)
	if rr.get("watch", false):
		return [{"label": T("Kage sizi gözetletiyor. Dikkatli olun."), "cb": func():
			uyar(vid, c)
			Hud.dialog(kim, T("Demek çatıdaki gölge gerçekmiş. Bunu söylemen sana pahalıya patlayabilir; unutmayacağız."), [])}]
	return []


# ====================================================================== dünya saati (Kage sürecinden)
static var _t := 90.0
static func tick(dt: float) -> void:
	_t -= dt
	if _t > 0.0 or Game.player == null or Game.profile.is_empty():
		return
	_t = 60.0
	if not anbu() or Missions.quiet() or not HomeLife.night() or Hud.dialog_open():
		return
	var vid := Progress.home()
	var c: String = CL().mine()
	if c == "" or CL().is_head() or not CP().clans_of(vid).has(c):
		return
	var r: Dictionary = CP().rec(vid, c)
	if int(r["rel"]) > 0 or Aging.clock() < float(r.get("soru_at", 0.0)) or LazyFx.g("VillageFall").vid_at(Game.player.global_position, 1.0) != vid:
		return
	r["soru_at"] = Aging.clock() + Aging.YEAR
	var iz: bool = r.get("watch", false)
	LazyFx.g("ClanIssues").messenger(vid, c, T("Seni bu saatte rahatsız etmezdim. Büyükler soruyor: Kage bizi izletiyor mu? Maskenin altında olsan da kanın bizden."), false, "klan", "", {}, [
		{"label": T("Evet. Bir süre sessiz durun.") if iz else T("Hayır. İçiniz rahat olsun."), "cb": func():
			if iz:
				uyar(vid, c)
			else:
				CL().say_add(c, 5)},
		{"label": T("Bunu bana sorma."), "cb": func(): CL().say_add(c, -3)},
		{"label": T("Bir daha sorarsan bunu Kage'ye yazarım."), "cb": func():
			CL().say_add(c, -12)
			Missions._rep(vid, 6)}])


## NPC Kage'nin gözetimi (ClanPolitics klan turu): öfkeli klanı izletir, sakinleşince bırakır; izlenen klanın planı ortaya çıkabilir
static func npc_gozetim(vid: String, r: Dictionary, c: String) -> void:
	if CP().player_kage_of(vid):
		return
	var rel := int(r["rel"])
	if not r.get("watch", false):
		if rel < -20 and c != Kage.kage_clan(vid) and LazyFx.g("Zincir").birik(r, "gozetim", 0.25):
			r["watch"] = true
		return
	if rel > 5 and int(r.get("plot", 0)) == 0 and LazyFx.g("Zincir").birik(r, "gozetim_son", 0.35):
		r["watch"] = false
		return
	if int(r.get("plot", 0)) == 1 and LazyFx.g("Zincir").birik(r, "ifsa", 0.1):
		kage_tepki_sessiz(vid, c)


static func kage_tepki_sessiz(vid: String, c: String) -> void:
	var r: Dictionary = CP().rec(vid, c)
	if WR().leader(vid).y > -0.2:   # soğuk Kage konuşmaz, önce davranır
		r["plot"] = 0
		r["rel"] = maxi(int(r["rel"]) + 35, CP().CALM + 5)
		WR()._news(T("%s, %s klanının büyükleriyle sabaha kadar konuştu; klan kılıcını indirdi.") % [Kage.kage_name(vid), CP().cn(c)])
	else:
		CP()._purge(vid, c, 0.5, "darbe planı ANBU raporuyla ortaya çıkınca düzenlenen baskında öldürüldü")


# ====================================================================== klan sayfası
## Dosyanın sözü: ne zaman, ne öğrenildi (bilinmeyen bilinmiyor yazılır)
static func dosya_yazi(vid: String, c: String) -> String:
	var r: Dictionary = CP().rec(vid, c)
	var d: Dictionary = r.get("dosya", {})
	var t: String = T("ANBU gözetiminde") if r.get("watch", false) else T("gözetim yok")
	if d.is_empty():
		return T("ANBU dosyası: %s. Klanın ne konuştuğu bilinmiyor.") % t
	var gun := maxi(0, int((Aging.clock() - float(d["t"])) / Aging.YEAR * 12.0))
	return T("ANBU dosyası: %s. Son dinleme %d ay önce: %s, %d ninja, %s.") % [t, gun, CP().loyalty_word(int(d["rel"])), int(d["n"]),
		T("darbe planı var") if d.get("plot", false) else (T("darbe sözü yok") if int(d.get("soz", 0)) >= 4 else T("yarım rapor"))]


static func kart(main: Node, v: Control, vid: String, c: String) -> void:
	if not anbu():
		return
	var U = LazyFx.g("UI")
	v.add_child(U.label(dosya_yazi(vid, c), 14, Color(0.72, 0.8, 0.95)))
	var h = U.hbox(10)
	v.add_child(h)
	h.add_child(U.button(T("Bu gece toplantılarını dinle"), func():
		if not Missions.active().is_empty():
			Hud.msg(T("Elindeki görevi bitir, sonra."), Color(1, 0.8, 0.5))
			return
		main.resume()
		Missions.accept(gozetim_gorevi(vid, c)), 290))
	if c == CL().mine():
		if CP().rec(vid, c).get("watch", false):
			h.add_child(U.button(T("Klan başına git ve uyar"), func():
				var k: Array = CF().clan_doors(vid, c)
				if k.is_empty():
					return
				Game.profile["waypoint"] = [k[0].x, k[0].y, k[0].z, T("Klan başı")]
				Game.profile["track"] = "waypoint"
				main.resume(), 250))
		var s := int(Game.profile.get("anbu_suphe", 0))
		if s > 0:
			v.add_child(U.label(T("ANBU'nun sana duyduğu şüphe: %d/%d") % [s, DOLU], 14, Color(1, 0.6, 0.45)))
