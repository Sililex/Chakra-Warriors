extends Node
## Köy turnuvası (2026-12-25 kullanıcı: "turnuva mantığı Mount & Blade Bannerlord gibi olsun, düşmanları da köyden seç").
## Köyün gerçek ninjalarından on altı kişi köyün kendi arenasında: önce takım ya da dörtlü maçlar, yarı final ve final teke tek.
## Her maçından önce kendine bahis yatırılır (oran karşındakilerin gücünden), ötekilerin maçı izlenir ya da atlanır, ödül baştan bellidir.
## Dövüş dostça: canı dörtte bire inen pes eder, kimse ölmez. "Mühürlü" turda hakem herkesin chakrasını kapatır, yalnız taijutsu.
## Kimin kime vurduğu: "mac_takim" işareti (Combat._hostile); arenadakiler dışında kimse karışmaz.
const RENK := [Color(0.93, 0.33, 0.27), Color(0.38, 0.62, 1.0), Color(0.47, 0.84, 0.43), Color(0.98, 0.8, 0.32)]
const TAKIM := ["Kızıl", "Mavi", "Yeşil", "Sarı"]
const TUR := {16: "Birinci tur", 8: "Çeyrek final", 4: "Yarı final", 2: "Final"}
const BAHIS := [0, 50, 100, 200, 400]
const SURE := 150.0
const BEN := "ben"

var E: Node                 # KoyEtkinlik
var vid := ""
var L: Array = []           # turnuvada kalanlar (kişi kimliği ya da BEN)
var maclar: Array = []      # bu turun maçları: {"tip","kural","taraf":[[kimlik...],...],"kazanan":[]}
var sira := 0
var gecen: Array = []       # bitmiş turlar (pano)
var odul := ""
var yatan := 0
var kazanc := 0
var galibiyet := 0
var oynadi_ben := false     # kayıt oldu mu
var sec := {}
var savas := {}             # sahadakiler: düğüm -> {"id","takim","dis"}


static func T(s: String) -> String:
	return LazyFx.g("Lang").t(s)


static func ad(id: String) -> String:
	return String(Game.profile.get("name", "Sen")) if id == BEN else String(WorldPeople.get_p(id).get("name", "?"))


static func guc(id: String) -> int:
	return int(Game.profile.get("level", 1)) if id == BEN else int(WorldPeople.get_p(id).get("level", 1))


## Günün ödülü köye ve güne göre bellidir; kayıttan önce görülür
static func gun_odulu(v: String, gun: int, sinif: int) -> String:
	var G = LazyFx.g("Gear")
	var hz: Array = G.REWARD_POOL.filter(func(id): return G.ITEMS.has(id) and not G.is_legacy_piece(id) and int(G.ITEMS[id].get("rank", 0)) <= sinif + 2 and int(G.ITEMS[id].get("rank", 0)) >= mini(sinif, 2))
	if hz.is_empty():
		return ""
	return String(hz[absi(hash("%s|odul%d" % [v, gun])) % hz.size()])


## Şampiyonlar: köy -> {kimlik: kaç kez}
static func zafer(v: String) -> Dictionary:
	var k: Dictionary = LazyFx.g("KoyEtkinlik").kayit()
	if not k.has("zafer"):
		k["zafer"] = {}
	if not k["zafer"].has(v):
		k["zafer"][v] = {}
	return k["zafer"][v]


static func zafer_yaz(v: String, id: String) -> void:
	var z := zafer(v)
	z[id] = int(z.get(id, 0)) + 1


static func sampiyonlar(v: String) -> String:
	var z := zafer(v)
	var ls: Array = z.keys().filter(func(id): return id == BEN or not WorldPeople.get_p(String(id)).is_empty())
	ls.sort_custom(func(a, b): return int(z[a]) > int(z[b]))
	if ls.is_empty():
		return T("Bu köyde henüz kimse turnuva kazanmadı.")
	var s: Array = []
	for i in mini(8, ls.size()):
		s.append("%d.  %s  ·  %s" % [i + 1, ad(String(ls[i])), T("%d kez birinci") % int(z[ls[i]])])
	return "\n".join(s)


# ------------------------------------------------------------------ eşleşme ve hesap
func _esle() -> void:
	var s: Array = L.duplicate()
	s.shuffle()
	maclar = []
	sira = 0
	var dort := s.size() > 4
	var tip := "tek" if not dort else (["takim", "dortlu"].pick_random() as String)
	var kural := "serbest" if s.size() <= 2 else (["serbest", "serbest", "muhurlu"].pick_random() as String)
	var n := 4 if dort else 2
	for i in range(0, s.size(), n):
		var g: Array = s.slice(i, i + n)
		var taraf: Array = [g.slice(0, 2), g.slice(2, 4)] if tip == "takim" else g.map(func(x): return [x])
		maclar.append({"tip": tip, "kural": kural, "taraf": taraf, "kazanan": []})


static func _icinde(m: Dictionary, id: String) -> bool:
	return (m["taraf"] as Array).any(func(t): return id in t)


## Maçın sonucu güçlerden (izlenmeyen maç): iki güç farkı 14 olunca güçlü olan on kerede dokuz kazanır
static func _hesap(m: Dictionary) -> Array:
	var p: Array = []
	for t in m["taraf"]:
		var g := 0.0
		for id in t:
			g += guc(String(id)) / float((t as Array).size())
		p.append([g - 6.08 * log(-log(clampf(randf(), 0.0001, 0.9999))), t])
	p.sort_custom(func(a, b): return a[0] > b[0])
	return (p[0][1] as Array) + (p[1][1] as Array) if m["tip"] == "dortlu" else (p[0][1] as Array).duplicate()


## Bahis oranı: aynı hesapla bu maçı yüzlerce kez oynatınca kaçında tur atladığın
static func oran(m: Dictionary) -> float:
	var n := 0
	for i in 300:
		if BEN in _hesap(m):
			n += 1
	return snappedf(clampf(0.95 / maxf(n / 300.0, 0.05), 1.05, 5.0), 0.05)


# ------------------------------------------------------------------ akış
func baslat(v: String, rakip: Array, katil: bool) -> void:
	vid = v
	oynadi_ben = katil
	L = rakip.map(func(p): return String(p["id"]))
	if katil:
		L.append(BEN)
	E._basla()
	E.kayit()["oynadi"][vid] = str(E.kayit()["gun"])
	E.arenada = L.duplicate()
	for id in L:
		if id != BEN:
			WorldDay.clear_person(id)
	var hy: Vector3 = E.c
	if is_instance_valid(E.hakem):   # dövüş boyunca sahanın kenarında durur
		hy = E.hakem.global_position
		E.hakem.global_position = E._nk(PI * 0.5, 21.0)
		E._look_at(E.hakem, E.c)
	_kenara()
	var cikti := false
	while L.size() > 1 and not cikti:
		_esle()
		while sira < maclar.size():
			var m: Dictionary = maclar[sira]
			var benim := _icinde(m, BEN)
			sec = {} if not cikti else {"is": "atla"}
			if not cikti:
				LazyFx.g("TurnuvaPanel").ac(self)
				await _sec_bekle()
				if not is_instance_valid(E.kok):
					cikti = true
			match String(sec["is"]):
				"oyna":
					yatan = mini(int(sec.get("bahis", 0)), int(Game.profile["ryo"]))
					Game.profile["ryo"] = int(Game.profile["ryo"]) - yatan
					var o := oran(m)
					m["kazanan"] = await _dovus(m)
					if BEN in m["kazanan"]:
						galibiyet += 1
						var g := int(yatan * o)
						kazanc += g - yatan
						Game.profile["ryo"] = int(Game.profile["ryo"]) + g
						if yatan > 0:
							Hud.msg(T("Bahis tuttu: +%d Ryō") % g, Color(1.0, 0.85, 0.5), 5.0)
					else:
						kazanc -= yatan
					yatan = 0
				"izle":
					m["kazanan"] = await _dovus(m)
				"cik":
					cikti = true
					m["kazanan"] = _hesap(m) if not benim else (m["taraf"] as Array).filter(func(t): return not BEN in t)[0]
				_:
					m["kazanan"] = _hesap(m)
			sira += 1
			if not is_instance_valid(E.kok):
				cikti = true
		gecen.append(maclar)
		var yeni: Array = []
		for m in maclar:
			yeni.append_array(m["kazanan"])
		if cikti:
			yeni.erase(BEN)
		L = yeni
	_bitir(hy, cikti)


func _sec_bekle() -> void:
	var t := 0.0
	while sec.is_empty():
		await get_tree().process_frame
		t += get_process_delta_time()
		if MissionWork.test_auto and t > 1.2:
			var benim := _icinde(maclar[sira], BEN)
			sec = {"is": "oyna", "bahis": 100} if benim else {"is": "izle" if has_meta("test_izle") else "atla"}
			remove_meta("test_izle")
		elif t > 0.5 and not Hud.dialog_open():   # Esc: çekilmek mi istiyor
			if not BEN in L:
				sec = {"is": "cik"}
				break
			var d := {"k": ""}
			Hud.dialog(T("Hakem"), T("Turnuvadan çekiliyor musun?"), [{"label": T("Çekiliyorum"), "cb": func(): d["k"] = "cik"}, {"label": T("Hayır, devam"), "cb": func(): d["k"] = "don"}])
			while d["k"] == "" and Hud.dialog_open():
				await get_tree().process_frame
			if d["k"] == "cik":
				sec = {"is": "cik"}
			else:
				Hud.close_dialog()
				LazyFx.g("TurnuvaPanel").ac(self)
				t = 0.0
	Hud.close_dialog()


func _kenara() -> void:
	var pl = Game.player
	pl.global_position = E._nk(PI * 0.5 + 0.12, 21.0) + Vector3.UP * 0.05
	pl.velocity = Vector3.ZERO
	_bak(pl, E.c)


static func _bak(n: Node3D, h: Vector3) -> void:
	var d := h - n.global_position
	n.facing = atan2(-d.x, -d.z) if n is Player else atan2(d.x, d.z)
	if n is Player:
		n.yaw = rad_to_deg(n.facing)


func _dovus(m: Dictionary) -> Array:
	var pl = Game.player
	var benim := _icinde(m, BEN)
	var yer: Array = []
	for i in (m["taraf"] as Array).size():
		var t: Array = m["taraf"][i]
		for j in t.size():
			var a: float = (PI * i if m["tip"] != "dortlu" else TAU * (i + 0.5) / 4.0) + (0.0 if t.size() == 1 else (j - 0.5) * 0.55)
			yer.append([String(t[j]), i, E._nk(a, 9.0)])
	savas = {}
	Combat.mac_var = true
	for y in yer:
		var n: Node3D
		if y[0] == BEN:
			n = pl
			pl.hp = pl.max_hp
			pl.chakra = pl.max_chakra
			pl.global_position = y[2] + Vector3.UP * 0.05
			pl.velocity = Vector3.ZERO
		else:
			n = _savasci(WorldPeople.get_p(y[0]), y[2])
		n.set_meta("mac_takim", int(y[1]))
		_bak(n, E.c)
		savas[n] = {"id": y[0], "takim": int(y[1]), "dis": 0.0}
		if n is Enemy:
			n.set_physics_process(false)
			var ben_tk: int = pl.get_meta("mac_takim", -1) if benim else -1
			n.nameplate.modulate = RENK[int(y[1])]
			if benim and int(y[1]) == ben_tk:
				n.team = "player"
	if benim:   # oyuncu sonra eklendiyse takım arkadaşının tarafı da işlenir
		for n in savas:
			if n is Enemy and int(savas[n]["takim"]) == int(pl.get_meta("mac_takim")):
				n.team = "player"
	var cam: Camera3D = null
	if not benim:
		_kenara()
		cam = Camera3D.new()
		get_tree().current_scene.add_child(cam)
		cam.fov = 48.0
		_kamera(cam, 0.0, 1.0)
		cam.current = true
	Hud.banner(T(TUR[L.size()]) if TUR.has(L.size()) else "", _baslik(m), Color(1.0, 0.82, 0.48))
	Sfx.play("crowd", E.c, 1.0, 0.8)
	var t0 := 0.0
	while t0 < 2.4:
		await get_tree().process_frame
		var dt0 := get_process_delta_time()
		t0 += dt0
		E._lock(0.3)
		if cam != null:
			_kamera(cam, t0, dt0)
		if not is_instance_valid(E.kok):
			break
	if not benim:
		Hud.objective_progress(T("[F] Maçı atla"))
	Hud.float_text(T("BAŞLA!"), Color(1.0, 0.9, 0.5))
	for n in savas:
		if is_instance_valid(n):
			n.set_physics_process(true)
			if m["kural"] == "muhurlu":
				n.statuses["sealed"] = SURE + 60.0
	var t := 0.0
	var tk := 0.0
	var atla := false
	while t < SURE and is_instance_valid(E.kok):
		await get_tree().process_frame
		var dt := get_process_delta_time()
		t += dt
		tk -= dt
		if cam != null:
			E._lock(0.3)
			_kamera(cam, 2.4 + t, dt)
			if t > 0.6 and Input.is_action_just_pressed("interact"):
				atla = true
				break
		_saha(dt)
		if tk <= 0.0:
			tk = 0.4
			_hedefler()
		if _kalan_taraf().size() <= (2 if m["tip"] == "dortlu" else 1):
			break
	var kaz := _sonuc(m, atla or t >= SURE)
	Hud.objective_progress("")
	if t >= SURE:
		Hud.msg(T("Süre doldu, hakem karar verdi."), Color(1, 0.85, 0.6), 4.0)
	Sfx.play("applause", E.c, randf_range(0.95, 1.05), 0.95)
	Sfx.play("crowd", E.c, 1.05, 0.8)
	for n in savas:
		if is_instance_valid(n) and n is Enemy and not n.dead:
			n.target = null
			n.set_physics_process(false)
			n.model.play("idle", 0.25)
	if benim:
		Hud.banner(T("TUR ATLADIN") if BEN in kaz else T("ELENDİN"), ", ".join(kaz.map(func(x): return ad(String(x)))), Color(0.7, 1.0, 0.7) if BEN in kaz else Color(1.0, 0.65, 0.5))
	else:
		Hud.banner(T("Kazanan"), ", ".join(kaz.map(func(x): return ad(String(x)))), Color(1.0, 0.85, 0.5))
	if not atla:
		var tb := 0.0
		while tb < 2.2:
			await get_tree().process_frame
			tb += get_process_delta_time()
			if cam != null:
				_kamera(cam, 2.4 + t + tb, get_process_delta_time())
	for n in savas:
		if is_instance_valid(n) and n is Enemy:
			n.queue_free()
	Combat.mac_var = false
	if pl.has_meta("mac_takim"):
		pl.remove_meta("mac_takim")
	pl.statuses.erase("sealed")
	pl.hp = maxf(pl.hp, pl.max_hp * 0.6)
	if cam != null:
		cam.queue_free()
		E._release_player()
		if pl.cam != null:
			pl.cam.current = true
	if is_instance_valid(E.kok):
		_kenara()
	savas = {}
	if benim:
		for y in yer:
			if y[0] != BEN:
				var p: Dictionary = WorldPeople.get_p(y[0])
				WorldPeople.log_event(p, "Köy turnuvasında %s ile aynı sahaya çıktı" % ad(BEN))
				var fid: String = WorldDay.friend_of(y[0])
				if fid != "":
					LazyFx.g("Friends").add_bond(fid, 2, true)
	return kaz


func _savasci(p: Dictionary, at: Vector3) -> Enemy:
	var a: Dictionary = WorldPeople.arch_of(p)
	a["respawn"] = false
	a["xp"] = 0
	a["ryo"] = 0
	var e := Enemy.new()
	e.setup(a)
	get_tree().current_scene.add_child(e)
	e.global_position = at
	e.home = at
	e.wander_to = at
	e.team = "enemy"
	e.set_meta("faction", "duel")
	WorldPeople.after_spawn(e, p)
	ClanTrait.duello(e).arena = true
	return e


## Kalan taraflar (takım numaraları)
func _kalan_taraf() -> Array:
	var k := {}
	for n in savas:
		if is_instance_valid(n) and not savas[n].get("cikti", false) and not n.is_dead():
			k[savas[n]["takim"]] = true
	return k.keys()


## Pes edenler, sahadan çıkanlar, oyuncunun düşmesi
func _saha(dt: float) -> void:
	var pl = Game.player
	for n in savas:
		if not is_instance_valid(n) or savas[n].get("cikti", false) or n.is_dead():
			continue
		var d := Vector2(n.global_position.x - E.c.x, n.global_position.z - E.c.z).length()
		savas[n]["dis"] = float(savas[n]["dis"]) + dt if d > E.R_SAHA + 5.0 else 0.0
		var dis: float = savas[n]["dis"]
		if n == pl:
			if dis > 0.0 and dis - dt <= 0.0:
				Hud.msg(T("Hakem: sahaya dön! Altı saniyen var."), Color(1, 0.7, 0.5), 4.0)
			if dis > 6.0 or pl.hp < pl.max_hp * 0.25:
				savas[n]["cikti"] = true
				pl.remove_meta("mac_takim")
				pl.hp = maxf(pl.hp, pl.max_hp * 0.3)
				Sfx.play("crowd", E.c, 0.9, 0.9)
				if _kalan_taraf().size() > 1:
					Hud.msg(T("Yere serildin. Takım arkadaşın hâlâ dövüşüyor.") if (savas.keys() as Array).any(func(x): return is_instance_valid(x) and x != pl and savas[x]["takim"] == savas[pl]["takim"] and not x.is_dead()) else T("Yere serildin."), Color(1, 0.75, 0.55), 5.0)
					_kenara()
		elif dis > 6.0:
			savas[n]["cikti"] = true
			n.queue_free()


## Boşta kalana en yakın rakip verilir
func _hedefler() -> void:
	for n in savas:
		if not is_instance_valid(n) or not n is Enemy or n.dead:
			continue
		if n.target != null and is_instance_valid(n.target) and not n.target.is_dead() and Combat.hostile(n, n.target):
			continue
		var en := INF
		for q in savas:
			if is_instance_valid(q) and q != n and not savas[q].get("cikti", false) and not q.is_dead() and savas[q]["takim"] != savas[n]["takim"]:
				var d: float = n.global_position.distance_squared_to(q.global_position)
				if d < en:
					en = d
					n.target = q
		if en < INF and n.state == "idle":
			n.state = "chase"


func _sonuc(m: Dictionary, karar: bool) -> Array:
	var kt := _kalan_taraf()
	var al := 2 if m["tip"] == "dortlu" else 1
	if karar and kt.size() > al:   # süre doldu / atlandı: kalan cana göre
		var can := {}
		for n in savas:
			if is_instance_valid(n) and not savas[n].get("cikti", false) and not n.is_dead():
				var tk: int = savas[n]["takim"]
				can[tk] = float(can.get(tk, 0.0)) + n.hp / n.max_hp + guc(String(savas[n]["id"])) * 0.01
		kt.sort_custom(func(a, b): return can[a] > can[b])
	kt = kt.slice(0, al)
	for i in (m["taraf"] as Array).size():   # iki taraf aynı anda düştüyse
		if kt.size() < al and not i in kt:
			kt.append(i)
	var o: Array = []
	for i in kt:
		o.append_array(m["taraf"][i])
	return o


func _baslik(m: Dictionary) -> String:
	var s := "  –  ".join((m["taraf"] as Array).map(func(t): return " + ".join((t as Array).map(func(x): return ad(String(x))))))
	return s + ("\n" + T("Mühürlü tur: yalnız taijutsu") if m["kural"] == "muhurlu" else "")


## İzleme kamerası: sahanın kenarından, dövüşenlerin ortasına; yavaşça döner
var _orta := Vector3.INF
func _kamera(cam: Camera3D, t: float, dt: float) -> void:
	var o := Vector3.ZERO
	var k := 0
	var en := 4.0
	for n in savas:
		if is_instance_valid(n) and not n.is_dead() and not savas[n].get("cikti", false):
			o += n.global_position
			k += 1
	o = o / k if k > 0 else E.c
	for n in savas:
		if is_instance_valid(n) and not n.is_dead():
			en = maxf(en, n.global_position.distance_to(o))
	if _orta == Vector3.INF or t < 0.1:
		_orta = o
	_orta = _orta.lerp(o, 1.0 - exp(-2.4 * dt))
	var a: float = E.yaw + 1.3 + t * 0.07
	var r := clampf(9.0 + en * 1.25, 12.0, 22.0)
	var hd := _orta + Vector3(sin(a), 0, cos(a)) * r + Vector3.UP * (3.2 + r * 0.2)
	cam.global_position = hd if t < 0.1 else cam.global_position.lerp(hd, 1.0 - exp(-2.0 * dt))
	cam.look_at(_orta + Vector3.UP * 1.1)


func _bitir(hy: Vector3, cikti: bool) -> void:
	var pl = Game.player
	var bir := String(L[0]) if not L.is_empty() else ""
	Combat.mac_var = false
	if is_instance_valid(E.hakem):
		E.hakem.global_position = hy
		E._look_at(E.hakem, E._nk(0.0, 6.0))
	E.arenada = []
	E._bitti()
	if bir != "":
		zafer_yaz(vid, bir)
	if bir == BEN:
		E.kayit()["sampiyon"][vid] = {"ad": ad(BEN), "gun": int(E.kayit()["gun"])}
	elif bir != "":
		E._birinci(vid, WorldPeople.get_p(bir))
	var sn: int = E._sinif() + 1
	if oynadi_ben:
		Progress.add_xp((20 + 40 * galibiyet) * sn)
		Missions._rep(vid, [0, 1, 2, 3, 6][mini(galibiyet, 4)])
		LazyFx.g("Mastery").gain(Game.profile, "taijutsu", 0.8 + 0.8 * galibiyet)
	if bir == BEN:
		var od: int = 500 * sn
		Game.profile["ryo"] = int(Game.profile["ryo"]) + od
		var od_ad := ""
		if odul != "":
			LazyFx.g("Gear").grant(Game.profile, odul)
			od_ad = T(String(LazyFx.g("Gear").item(odul)["name"]))
		Hud.banner(T("TURNUVA BİRİNCİSİ"), T("Tribünler adını haykırıyor. Ödülün: %s, +%d Ryō") % [od_ad, od], Color(1.0, 0.85, 0.4))
		Sfx.play("crowd", E.c, 1.0, 1.0)
		Sfx.play("applause", E.c, 1.0, 0.9)
		LazyFx.g("Journal").add(T("%s turnuvasında birinci oldum.") % WorldPeople.vname(vid), "milestone")
	elif bir != "" and not cikti:
		Hud.banner(T("TURNUVA BİTTİ"), T("Birinci: %s") % ad(bir), Color(1.0, 0.85, 0.55))
		Sfx.play("applause", E.c, 1.0, 0.9)
	pl.hp = maxf(pl.hp, pl.max_hp * 0.6)
	Game.save_soon()
	queue_free()
