extends RefCounted
## KUCHIYOSE — ana çağrı (sözleşme hayvanı), yoldaş ninken, Inuzuka birleşmesinin bulutu. Girişler KuchiFX üstünden.
## Oynanış Contracts.summon / Jutsu.j_ninken ile aynı; görünüş bu dosyanın kendi mührü ve bulutu.
const K = preload("res://scripts/combat/fx/kuchi_fx.gd")
const BL = preload("res://scripts/actors/summon_bl.gd")
const FPS := 30.0


## Sözleşme + kademe seçimi: chakra farkını alır, eski çağrıyı geri gönderir. Sözleşme yoksa boş döner
static func sec(c: Node3D, jd: Dictionary, buyuk: bool) -> Array:
	if not c is Player:
		var ni := String(c.get_meta("contract", ["kurbağa", "yılan", "köpek"].pick_random()))
		var ts: Dictionary = Contracts.DEFS[ni]["tiers"]
		var nt: int = 1 if ts.has(1) else int(ts.keys()[0])
		if c.has_meta("contract_tier") and ts.has(int(c.get_meta("contract_tier"))):
			nt = int(c.get_meta("contract_tier"))
		return [ni, nt]
	Contracts.ensure()
	var id: String = Contracts.active()
	if id == "":
		Hud.msg("Hiçbir hayvanla sözleşmen yok. Gizli bilgelerin yerlerini bul ya da köy sözleşme ustalarına danış.", Color(1, 0.7, 0.5))
		return []
	var tier := kademe(c, jd, id, buyuk)
	c.chakra = maxf(0.0, c.chakra - maxf(0.0, Contracts.TIER_COST[tier] - float(jd.get("cost", 0))))
	for s in c.get_tree().get_nodes_in_group("summons"):
		if s.owner_f == c:
			s.dismiss()
	return [id, tier]


static func kademe(c: Node3D, jd: Dictionary, id: String, buyuk: bool) -> int:
	var ts: Dictionary = Contracts.DEFS[id]["tiers"]
	var tier := Contracts.best_tier(id, c.chakra + float(jd.get("cost", 0)), buyuk)
	var tercih := int(Contracts.p()["contracts"].get(id, {}).get("tier_pref", -1))   # Tab > Kuchiyose: tercih edilen kademe
	if tercih >= 0 and ts.has(tercih) and not buyuk:
		tier = Contracts.smaller_tier(tier, tercih)
	if buyuk and ts.has(2) and Contracts.tier_ok(2) and c.chakra + float(jd.get("cost", 0)) >= Contracts.TIER_COST[2]:   # dev hayvanın chakrası yetmeden gelmez
		tier = 2
	return tier


## Atıştan önce yüklenecek hayvan dosyaları (hiçbir şeyi değiştirmez)
static func hayvan_yollari(c: Node3D, jid: String) -> Array:
	var id := ""
	var tier := 1
	if c is Player:
		Contracts.ensure()
		id = Contracts.active()
		if id == "":
			return []
		tier = kademe(c, Data.jutsu.get(jid, {}), id, jid.begins_with("zofuku"))
	elif c.has_meta("contract"):
		id = String(c.get_meta("contract"))
		tier = int(c.get_meta("contract_tier", 1))
	if id == "" or not Contracts.DEFS[id]["tiers"].has(tier):
		return []
	var m := String(Contracts.DEFS[id]["tiers"][tier].get("model", ""))
	if not BL.GLB.has(m):
		return []
	var d: Dictionary = BL.GLB[m]
	var r := [String(d["path"])]
	for w in d.get("paths", []):
		r.append(BL.DIR + "ninken_%s/ninken_%s.glb" % [w, w])
	return r


static func kuchiyose(pj, c: Node3D, _t: Node3D) -> void:
	var jd: Dictionary = Data.jutsu.get("kuchiyose", {"id": "kuchiyose"})
	var se := sec(c, jd, false)
	if se.is_empty():
		return
	var id: String = se[0]
	var tier: int = se[1]
	var tree := c.get_tree()
	var sd: Dictionary = Contracts.DEFS[id]["tiers"][tier]
	var h := float(sd["h"])
	var pos: Vector3 = Jutsu._aim_ground(c, null, 3.0 + h * 0.4, 6.0 + h * 0.6) if c is Player else c.global_position + c.face_dir() * (3.0 + h * 0.4)
	pos = pj.gp(pos)
	var a: Vector3 = K.avuc(pj, c)
	K.muhur(pj, a, c.facing, clampf(a.distance_to(pos) + maxf(1.2, h * 0.45), 2.6, 9.0), 0.45, 1.6, Contracts.DEFS[id]["color"])
	Sfx.play("earth", a, 1.3, 0.6)
	pj.shake(clampf(0.15 + h * 0.01, 0.15, 0.5))
	var n := int(sd.get("count", 1))
	pj.after(0.35, func():
		if not pj.live(c):
			return
		K.bulut(pj, "cagri", pos, c.facing, clampf(h / 10.0, 0.22, 2.6), Color(0.98, 0.97, 0.95), Color(0.66, 0.65, 0.74))
		Sfx.play("poof" if h < 3.0 else "boom", pos, clampf(1.6 - h * 0.04, 0.5, 1.6))
		pj.shake(clampf(h * 0.08, 0.1, 2.0)))
	for i in n:                                        # sürü karelere bölünür: her karede bir hayvan kurulur
		pj.after(0.4 + i * 0.034, func():
			if not pj.live(c):
				return
			var s := Summon.new()
			s.contract = id
			s.tier = tier
			s.def = sd
			s.owner_f = c
			s.team = c.team
			s.scale_m = 1.0 + clampf(Contracts.mastery(id) / 600.0, 0.0, 0.15)
			tree.current_scene.add_child(s)
			s.global_position = pos if n == 1 else pj.gp(pos + Vector3(cos(i * TAU / n), 0.3, sin(i * TAU / n)) * 1.6)
			s.facing = c.facing
			if i == 0 and not (sd.get("lines", []) as Array).is_empty():
				s.say(sd["lines"].pick_random(), 3.0))


## Inuzuka'nın yoldaş köpeği: pati mührü, alçak toprak rengi sis; köpek oyunun kendi ninkeni
static func ninken_yoldas(pj, c: Node3D, _t: Node3D) -> void:
	for n in c.get_tree().get_nodes_in_group("ninken"):
		if n.get("owner_f") != c:
			continue
		if n.has_meta("jujin"):                         # köpek şu an senin klonun: çağrı yeni köpek doğurmaz
			if c is Player:
				Hud.msg("Ninkenin şu an Jūjin Bunshin klonu; klon bitince yanına döner.", Color(0.95, 0.75, 0.6))
			return
		n.queue_free()
	var p: Vector3 = pj.gp(c.global_position + c.global_transform.basis.x * 2.0)
	K.muhur(pj, K.avuc(pj, c), c.facing, 2.2)
	K.bulut(pj, "tsuiga/belir", p, c.facing, 0.7, Color(0.95, 0.92, 0.86), Color(0.64, 0.6, 0.56))
	Sfx.play("poof", p, 1.1)
	var d = LazyFx.g("Ninken").new()
	d.owner_f = c
	c.get_tree().current_scene.add_child(d)
	d.global_position = p
	if c is Player:
		Hud.msg("Ninken yanında! Düşmanlara birlikte saldırırsınız.", Color(0.9, 0.8, 0.6))


## Sahip + ninken tek gövde olur: iki burgu kol ortada birleşir. klon: yanda üçüncü gövdenin küçük bulutu
static func birles(pj, at: Vector3, yon: float, klon: bool) -> void:
	var u := Color(0.95, 0.95, 0.94)
	var al := Color(0.6, 0.6, 0.66)
	K.bulut(pj, "birles", at, yon, 1.7, u, al)
	if klon:
		K.bulut(pj, "tsuiga/belir", pj.gp(at + Basis(Vector3.UP, yon).x * 1.5 + Vector3.UP * 0.5), yon, 0.6, u, al)
	Sfx.play("poof", at, 0.7)


static func dagil(pj, at: Vector3, yon: float) -> void:
	K.bulut(pj, "tsuiga/belir", at, yon, 1.5, Color(0.95, 0.95, 0.94), Color(0.6, 0.6, 0.66))
