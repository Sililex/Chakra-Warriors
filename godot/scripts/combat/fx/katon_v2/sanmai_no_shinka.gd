extends RefCounted
## Sanmai no Shinka v2 (Katon rehberi kart 58): göğüste nefesle büyüyen iç ateş + dirsek ve ayak bileklerinde kısa alev kuşakları.
## Oynanış eskisiyle birebir (katon_g10.sanmai): meşguliyet 0.6, Buffs "sanmai_no_shinka" 12 sn {melee 1.2, katon 1.3} (düşman atınca ona).
## Görünüş durumun GERÇEK kalan süresini izler (oyuncu: Buffs, düşman: kendi buff kaydı); durum kalkınca (süre, B ile kapatma, ölüm)
## kuşaklar göğse çekilir, son kor göğüste söner. Yenilemede ikinci aura kurulmaz, var olan bir an parlar.
## Hazırlık: ısı göğüsten dirseklere, sonra ayaklara yürür. Beklemede ince kuşak; gerçek saldırıda o uzuv (en hızlı el / ayak) bir an parlar.
## Görsel: plan/blender/katon/v2/sanmai_no_shinka.py → data/fx_sanmai_no_shinka.bin (palet F).

const ID := "sanmai_no_shinka"
const BOYA := {
	"kusak": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(0.9, 5), "kontrast": 1.7, "yirt": 0.6, "delik": 0.08, "kontur": 0.12}],
	"kalp": [Vector3(0.45, 0.035, 0.02), Vector3(2, 0.42, 0.02), Vector3(3.2, 1.6, 0.08), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1.6, 3), "kontrast": 1.2, "yirt": 0.25, "kontur": 0.08}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
## kuşak yerleri: [kuşak kemiği, hız ölçülen uç kemik, yarıçap (m, 1.8 m boyda), ısının varış gecikmesi (sn)]
const KUSAK := [["LeftLowerArm", "LeftHand", 0.075, 0.14], ["RightLowerArm", "RightHand", 0.075, 0.14],
	["LeftFoot", "LeftFoot", 0.085, 0.3], ["RightFoot", "RightFoot", 0.085, 0.3]]
const NEFES := 2.4   # nefes aralığı (sn): göğüs ateşi büyür / söner, düşük nabız sesi


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	LazyFx.g("ModlarV3").sanmai(pj, c)   # görünüş 2026-12-31: Blender modu


## Durumun kalan süresi (sn); kayıt yoksa -1
static func _kalan(c: Node3D) -> float:
	if c is Player:
		var b = Buffs.active.get(ID)
		return float(b["t"]) if b is Dictionary else -1.0
	var bs = c.get("buffs")
	if bs is Dictionary and bs.has(ID):
		return float(bs[ID].get("t", 0.0))
	return -1.0


static func _saldiriyor(c: Node3D) -> bool:
	var cb = c.get("combat")
	if cb != null and is_instance_valid(cb):
		return String(cb.get("action")) in ["attack", "charge"]
	return String(c.get("state")) in ["attack", "pounce", "leap"]


static func _aura(c: Node3D, v: Dictionary) -> void:
	var F := _boya("kusak")
	var kok := Node3D.new()
	kok.top_level = true
	O.sahne().add_child(kok)
	c.set_meta("sanmai_v2", kok)
	var hs: float = clampf(float(c.get("height")) / 1.8 if c.get("height") != null else 1.0, 0.4, 6.0)
	# göğüs ateşi (gövde + iç kor) ve son kor
	var gn := Node3D.new()
	kok.add_child(gn)
	var gg := O.mi(v, "gogus", F, {"dalga": 0.012, "salinim": 0.03, "akis": 3.0})
	var gk := O.mi(v, "kalp", _boya("kalp"), {"dalga": 0.006, "salinim": 0.0, "akis": 4.0, "ton_kay": 0.2})
	gn.add_child(gg)
	gn.add_child(gk)
	gn.scale = Vector3.ONE * 0.01
	var isik := O.isik(gn, 0.0, 3.2 * hs)
	var kr := O.kor(10, 0.08 * hs, Vector3.UP, 25.0, 0.6, 1.6)
	(kr.process_material as ParticleProcessMaterial).scale_min = 0.4
	(kr.process_material as ParticleProcessMaterial).scale_max = 0.8
	kok.add_child(kr)
	# eklem kuşakları
	var ks: Array = []
	for i in KUSAK.size():
		var e: Array = KUSAK[i]
		var n := Node3D.new()
		kok.add_child(n)
		var m := O.mi(v, "kusak%d" % (i % 2), F, {"dalga": 0.02, "salinim": 0.05, "akis": 3.4})
		n.add_child(m)
		n.scale = Vector3.ONE * 0.001
		ks.append({"n": n, "m": m, "kb": String(e[0]), "ub": String(e[1]), "r": float(e[2]) * hs, "gec": float(e[3]),
			"par": 0.0, "eski": Vector3.INF, "don": randf() * TAU, "hiz": randf_range(-1.2, 1.2)})
	var st := {"t": 0.0, "son": -1.0, "nefes": 0.0, "gp": Vector3.ZERO, "skel": null, "bi": {}}
	var cw = O.zb(c)   # aura 15 dk'ya dek sürebilir, kişi ölüp silinebilir: doğrudan yakalanmaz
	var fn := func(x: float) -> void:
		var dt: float = maxf(0.0, x - float(st["t"]))
		st["t"] = x
		_kare(cw.get_ref(), kok, v, st, gn, gg, gk, isik, kr, ks, hs, dt)
	var tw := kok.create_tween()
	tw.tween_method(fn, 0.0, 900.0, 900.0)
	tw.tween_callback(kok.queue_free)


## Kemiğin dünya konumu (bulunamazsa null)
static func _kemik(c: Node3D, st: Dictionary, ad: String):
	var m = c.get("model")
	if m == null or not is_instance_valid(m) or m.get("skel") == null:
		return null
	var sk: Skeleton3D = m.skel
	if not is_instance_valid(sk):
		return null
	var bi: Dictionary = st["bi"]
	if not bi.has(ad):
		bi[ad] = sk.find_bone(ad)
	var i: int = bi[ad]
	if i < 0:
		return null
	return sk.global_transform * sk.get_bone_global_pose(i).origin


static func _kare(c: Node3D, kok: Node3D, v: Dictionary, st: Dictionary, gn: Node3D, gg: MeshInstance3D, gk: MeshInstance3D, isik: OmniLight3D,
		kr: GPUParticles3D, ks: Array, hs: float, dt: float) -> void:
	var t: float = st["t"]
	var canli: bool = is_instance_valid(c) and not c.is_dead()
	# durum bitti mi: gerçek kalan süre (ilk anlarda kayıt yazılmamış olabilir: 12 sn yedek)
	if float(st["son"]) < 0.0:
		var k := _kalan(c) if canli else -1.0
		if k >= 0.0:
			st["gordu"] = true
		var bitti := not canli or (st.has("gordu") and k <= 0.05) or (not st.has("gordu") and t > 12.0)
		if bitti:
			st["son"] = t
			if canli and c.has_meta("sanmai_v2") and c.get_meta("sanmai_v2") == kok:
				c.remove_meta("sanmai_v2")
			Sfx.play("fire", st["gp"], 0.55, 0.35)
	var uzak := O.kamera_uzak(st["gp"])
	# göğüs: göğüs kemiğinin önünde (beden örtmesin), bakış yönüne dönük
	if canli:
		var g = _kemik(c, st, "UpperChest")
		if g == null:
			g = _kemik(c, st, "Chest")
		if g == null:
			g = c.global_position + Vector3.UP * 1.25 * hs
		var f: Vector3 = c.face_dir() if c.has_method("face_dir") else -c.global_basis.z
		st["gp"] = g + f * 0.16 * hs - Vector3.UP * 0.05 * hs
		gn.global_position = st["gp"]
		gn.rotation.y = atan2(-f.x, -f.z)
	kr.global_position = gn.global_position
	# nefes: NEFES aralığında büyüyüp söner; yenileme / saldırı göğsü de parlatır
	var nef := 0.5 - 0.5 * cos(t / NEFES * TAU)
	if t - float(st["nefes"]) >= NEFES and float(st["son"]) < 0.0:
		st["nefes"] = t
		Sfx.play("heartbeat", gn.global_position, 0.6, 0.22)
	var yen := 0.0
	if kok.has_meta("yenile"):
		kok.remove_meta("yenile")
		st["yen"] = t
		Sfx.play("fire", gn.global_position, 0.9, 0.5)
	if st.has("yen"):
		yen = clampf(1.0 - (t - float(st["yen"])) / 0.5, 0.0, 1.0)
	var dogus := clampf(t / 0.16, 0.0, 1.0)
	dogus = 1.0 - pow(1.0 - dogus, 3.0)
	var sonu := 0.0 if float(st["son"]) < 0.0 else clampf((t - float(st["son"])) / 0.9, 0.0, 1.0)
	var saldiri := canli and _saldiriyor(c)
	# kuşaklar: ısı varınca açılır; uç kemiğin bedene göre hızı en yüksekse (gerçek saldırıda) o uzuv parlar
	var cv = c.get("velocity") if canli else Vector3.ZERO
	var govde_v: Vector3 = cv if cv is Vector3 else Vector3.ZERO
	var en_hiz := 0.0
	var en_i := -1
	for i in ks.size():
		var e: Dictionary = ks[i]
		var ucp = _kemik(c, st, e["ub"]) if canli else null
		if ucp != null and dt > 0.0 and e["eski"] != Vector3.INF:
			var h: float = ((ucp - e["eski"]) / dt - govde_v).length()
			if h > en_hiz:
				en_hiz = h
				en_i = i
		e["eski"] = ucp if ucp != null else Vector3.INF
	if saldiri and en_i >= 0 and en_hiz > 3.5 * hs:
		ks[en_i]["par"] = 1.0
	for e in ks:
		var n = e["n"]
		var m = e["m"]
		e["par"] = maxf(0.0, float(e["par"]) - dt / 0.35)   # parlama 0.35 sn'de taban şiddetine döner
		var par: float = e["par"]
		var ac := clampf((t - float(e["gec"])) / 0.18, 0.0, 1.0)
		ac = ac * ac * (3.0 - 2.0 * ac)
		var p = _kemik(c, st, e["kb"]) if canli else null
		if p != null:
			n.global_position = p
		if sonu > 0.0:   # sönüş: kuşak göğse çekilir ve küçülür
			var u := clampf(sonu / 0.55, 0.0, 1.0)
			n.global_position = n.global_position.lerp(gn.global_position, u * u)
			ac *= 1.0 - u
		e["don"] = float(e["don"]) + float(e["hiz"]) * dt
		n.rotation = Vector3(0, float(e["don"]), 0)
		var r: float = e["r"]
		# bekleme: ince, alçak kuşak (dilleri kısa); parlama: dil boyu ve ton yükselir
		n.scale = Vector3(r, r * (0.45 + 0.55 * par + 0.25 * yen), r) * maxf(0.001, ac) * (1.0 + 0.35 * par)
		n.visible = uzak < 40.0 or par > 0.0
		m.set_instance_shader_parameter("ton_kay", 0.05 + 0.45 * par + 0.3 * yen)
		m.set_instance_shader_parameter("isi", 0.75 + 0.25 * maxf(par, yen))
		m.set_instance_shader_parameter("salinim", 0.04 + 0.12 * par)
	# göğüs ateşi: nefesle büyür; sönerken önce kuşaklar gelir, sonra son kor kalır
	var gs := 0.85 + 0.22 * nef + 0.2 * yen
	if sonu > 0.0:
		gs *= 1.0 + 0.25 * clampf(sonu / 0.5, 0.0, 1.0) - 1.25 * clampf((sonu - 0.5) / 0.4, 0.0, 1.0)
	gn.scale = Vector3.ONE * hs * maxf(0.001, gs * dogus)
	gg.set_instance_shader_parameter("ton_kay", 0.05 + 0.2 * nef + 0.4 * yen)
	gk.set_instance_shader_parameter("ton_kay", 0.25 + 0.3 * nef + 0.4 * yen)
	gk.scale = Vector3.ONE * (0.9 + 0.2 * nef)
	if isik:
		isik.light_energy = (0.9 + 0.7 * nef + 1.2 * yen) * dogus * (1.0 - sonu)
	kr.emitting = sonu <= 0.0 and uzak < 15.0
	if sonu >= 1.0 and not kok.has_meta("bitti"):
		kok.set_meta("bitti", true)
		# son kor: göğüste kalan tek küçük dil kısa sürede kesik kenarla erir
		var sk := O.mi(v, "son", _boya("kalp"), {"salinim": 0.02, "dalga": 0.005, "ton_kay": 0.3})
		O.sahne().add_child(sk)
		sk.global_position = gn.global_position
		sk.scale = Vector3.ONE * hs
		O.surec(sk, 0.6, func(x: float):
			sk.set_instance_shader_parameter("isi", 1.0 - x / 0.6)
			sk.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.45, 0.0, 1.0)))
		kr.emitting = false
		gn.visible = false
		for e in ks:
			(e["n"] as Node3D).visible = false
		var tw := kok.create_tween()
		tw.tween_interval(0.7)
		tw.tween_callback(kok.queue_free)
